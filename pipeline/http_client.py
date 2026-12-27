"""Polite HTTP client: per-host rate limit, robots.txt, retries, on-disk cache.

- Honours robots.txt for every host, cached in-memory for the run.
- Enforces at least 1 second between requests to the same host.
- Retries transient errors with exponential backoff.
- Caches response bodies on disk keyed by URL + SHA-256 so reruns don't re-download.
- Refuses any URL on a forbidden host (ACARA / My School).
"""

from __future__ import annotations

import hashlib
import json
import logging
import time
import urllib.robotparser as robotparser
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import ParseResult, urlparse

import httpx
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from pipeline.config import (
    CACHE_DIR,
    MIN_REQUEST_INTERVAL_SEC,
    ROBOTS_EXEMPT_PREFIXES,
    USER_AGENT,
    host_is_forbidden,
)

log = logging.getLogger("pipeline.http")


class ForbiddenHostError(RuntimeError):
    """Raised when the URL host is on the hard-rule blocklist."""


class DisallowedByRobotsError(RuntimeError):
    """Raised when robots.txt disallows fetching the URL."""


@dataclass(slots=True)
class FetchResult:
    url: str
    status: int
    content: bytes
    sha256: str
    from_cache: bool
    content_type: str
    final_url: str
    # ISO-8601 UTC; stable across re-reads of the cache so parsed JSON doesn't
    # churn its `fetched_at` field when nothing actually changed.
    fetched_at: str


class PoliteClient:
    def __init__(
        self,
        cache_dir: Path = CACHE_DIR,
        user_agent: str = USER_AGENT,
        min_interval: float = MIN_REQUEST_INTERVAL_SEC,
        timeout: float = 30.0,
    ) -> None:
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.user_agent = user_agent
        self.min_interval = min_interval
        self._last_hit: dict[str, float] = {}
        self._robots: dict[str, robotparser.RobotFileParser | None] = {}
        self._client = httpx.Client(
            headers={"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"},
            timeout=timeout,
            follow_redirects=True,
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> PoliteClient:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    # --- cache helpers -----------------------------------------------------

    def _cache_paths(self, url: str) -> tuple[Path, Path]:
        key = hashlib.sha256(url.encode("utf-8")).hexdigest()
        subdir = self.cache_dir / key[:2]
        subdir.mkdir(parents=True, exist_ok=True)
        return subdir / f"{key}.bin", subdir / f"{key}.json"

    # --- robots.txt --------------------------------------------------------

    def _robots_for(self, host: str, scheme: str) -> robotparser.RobotFileParser | None:
        if host in self._robots:
            return self._robots[host]
        parser = robotparser.RobotFileParser()
        robots_url = f"{scheme}://{host}/robots.txt"
        try:
            self._rate_limit(host)
            resp = self._client.get(robots_url)
            if resp.status_code == 200:
                parser.parse(resp.text.splitlines())
            elif 400 <= resp.status_code < 500:
                parser = None  # no robots.txt → allowed
            else:
                parser = None
        except httpx.HTTPError as exc:
            log.warning("robots.txt fetch failed for %s: %s", host, exc)
            parser = None
        self._robots[host] = parser
        return parser

    def _rate_limit(self, host: str) -> None:
        now = time.monotonic()
        last = self._last_hit.get(host, 0.0)
        wait = self.min_interval - (now - last)
        if wait > 0:
            time.sleep(wait)
        self._last_hit[host] = time.monotonic()

    # --- policy ------------------------------------------------------------

    @staticmethod
    def _check_host(url: str) -> ParseResult:
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            raise ValueError(f"not an absolute URL: {url!r}")
        if host_is_forbidden(parsed.netloc):
            raise ForbiddenHostError(
                f"host {parsed.netloc!r} is on the forbidden list (ACARA / My School)"
            )
        return parsed

    def _wait_for_turn(self, url: str, parsed: ParseResult) -> None:
        """Check robots.txt, then hold until the host's rate limit allows a request."""
        if not any(url.startswith(p) for p in ROBOTS_EXEMPT_PREFIXES):
            rp = self._robots_for(parsed.netloc, parsed.scheme)
            if rp is not None and not rp.can_fetch(self.user_agent, url):
                raise DisallowedByRobotsError(f"robots.txt disallows {url}")
        self._rate_limit(parsed.netloc)

    # --- public API --------------------------------------------------------

    def post_form(self, url: str, data: dict[str, Any]) -> FetchResult:
        """POST a form, under the same rules as ``fetch``. Never cached."""
        self._wait_for_turn(url, self._check_host(url))
        resp = self._request_with_retry("POST", url, data=data)
        return FetchResult(
            url=url,
            status=resp.status_code,
            content=resp.content,
            sha256=hashlib.sha256(resp.content).hexdigest(),
            from_cache=False,
            content_type=resp.headers.get("content-type", ""),
            final_url=str(resp.url),
            fetched_at=datetime.now(timezone.utc).isoformat(),
        )

    def fetch(self, url: str, *, use_cache: bool = True) -> FetchResult:
        parsed = self._check_host(url)

        bin_path, meta_path = self._cache_paths(url)
        if use_cache and bin_path.exists() and meta_path.exists():
            meta = json.loads(meta_path.read_text())
            content = bin_path.read_bytes()
            return FetchResult(
                url=url,
                status=meta.get("status", 200),
                content=content,
                sha256=meta["sha256"],
                from_cache=True,
                content_type=meta.get("content_type", ""),
                final_url=meta.get("final_url", url),
                fetched_at=meta.get("fetched_at_iso")
                or _iso_from_epoch(meta.get("fetched_at")),
            )

        self._wait_for_turn(url, parsed)
        resp = self._request_with_retry("GET", url)
        content = resp.content
        sha256 = hashlib.sha256(content).hexdigest()
        now_iso = datetime.now(timezone.utc).isoformat()
        meta: dict[str, Any] = {
            "status": resp.status_code,
            "sha256": sha256,
            "content_type": resp.headers.get("content-type", ""),
            "final_url": str(resp.url),
            "fetched_at": time.time(),
            "fetched_at_iso": now_iso,
        }
        if resp.status_code == 200:
            bin_path.write_bytes(content)
            meta_path.write_text(json.dumps(meta))
        return FetchResult(
            url=url,
            status=resp.status_code,
            content=content,
            sha256=sha256,
            from_cache=False,
            content_type=meta["content_type"],
            final_url=meta["final_url"],
            fetched_at=now_iso,
        )

    # --- helpers -----------------------------------------------------------

    @retry(
        reraise=True,
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type(
            (httpx.TransportError, httpx.HTTPStatusError, httpx.ReadTimeout)
        ),
    )
    def _request_with_retry(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
        resp = self._client.request(method, url, **kwargs)
        if resp.status_code in {429, 500, 502, 503, 504}:
            resp.raise_for_status()
        return resp


def _iso_from_epoch(epoch: float | None) -> str:
    """Pre-ISO cache entries carry a float epoch; convert for forward compat."""
    if not epoch:
        return ""
    return datetime.fromtimestamp(epoch, tz=timezone.utc).isoformat()
