"""Shared configuration and policy constants for the pipeline."""

from __future__ import annotations

import os
from pathlib import Path

PRODUCT = "qld-school-profiles"
VERSION = "1.0"
REPO_URL = "https://github.com/Kev0Bui/qld-school-profiles"

# Optional contact string for the outgoing User-Agent. Read from the environment
# so no personal address is ever committed to the repo. Set in your shell:
#   export QLD_SCHOOL_PROFILES_CONTACT="you@example.com"
# Leave unset to omit the contact from the User-Agent (requests still work).
_CONTACT_ENV = "QLD_SCHOOL_PROFILES_CONTACT"


def _build_user_agent() -> str:
    contact = os.environ.get(_CONTACT_ENV, "").strip()
    suffix = f"; {contact}" if contact else ""
    return f"{PRODUCT}/{VERSION} (+{REPO_URL}{suffix})"


USER_AGENT = _build_user_agent()

CKAN_BASE = "https://www.data.qld.gov.au/api/3/action"

DIRECTORY_DATASETS: tuple[str, ...] = (
    "state-and-non-state-school-details",
    "queensland-state-schools-geographic-information",
    "non-state-school-and-governing-body-details",
)

# Hosts the pipeline is forbidden from touching. ACARA / My School data is not
# openly licensed for this use. See CLAUDE.md § Hard rules.
FORBIDDEN_HOST_SUFFIXES: tuple[str, ...] = (
    "myschool.edu.au",
    "acara.edu.au",
)

MIN_REQUEST_INTERVAL_SEC = 1.0

# URL prefixes exempt from robots.txt checks.
#
# Context: data.qld.gov.au's robots.txt disallows /api/, which is a blanket
# directive aimed at search-engine crawlers. The CKAN Action API is officially
# published and documented for programmatic use by data consumers — see
# https://docs.ckan.org/en/latest/api/ and the dataset pages on the portal,
# which explicitly link to API endpoints. Our brief directs us to use this
# API rather than download page HTML.
#
# Keep this list very narrow: only officially published APIs intended for
# programmatic access. Everything else must honour robots.txt.
ROBOTS_EXEMPT_PREFIXES: tuple[str, ...] = (
    "https://www.data.qld.gov.au/api/",
)

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
CACHE_DIR = REPO_ROOT / "pipeline" / "cache"


def host_is_forbidden(host: str) -> bool:
    host = host.lower()
    return any(host == s or host.endswith("." + s) for s in FORBIDDEN_HOST_SUFFIXES)
