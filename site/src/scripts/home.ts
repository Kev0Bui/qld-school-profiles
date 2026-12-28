/**
 * Home-page client-side behaviour:
 * - Reads the schools payload baked into the page
 * - Filters the list by name/suburb/sector/type/region, and says how many match
 * - Renders a Leaflet + OpenStreetMap map that reflects the active filter
 */

import L from "leaflet";
import "leaflet/dist/leaflet.css";

interface Entry {
  centre_code: string;
  slug: string;
  name: string;
  sector: string;
  phase: string;
  suburb: string | null;
  region: string | null;
  lat: number | null;
  lng: number | null;
  website: string | null;
  has_reports: boolean;
}

const payloadEl = document.getElementById("schools-data");
if (!payloadEl) throw new Error("schools-data payload missing");
const entries = JSON.parse(payloadEl.textContent ?? "[]") as Entry[];

const form = document.getElementById("filter-form") as HTMLFormElement;
const qInput = document.getElementById("q") as HTMLInputElement;
const sectorSelect = document.getElementById("sector") as HTMLSelectElement;
const phaseSelect = document.getElementById("phase") as HTMLSelectElement;
const regionSelect = document.getElementById("region") as HTMLSelectElement;
const listHeading = document.getElementById("list-heading")!;
const listCount = document.getElementById("list-count")!;
const mapCount = document.getElementById("map-count")!;
const status = document.getElementById("filter-status")!;
const listItems = new Map(
  Array.from(document.querySelectorAll<HTMLLIElement>("#school-list > li")).map(
    (li) => [li.dataset.name, li],
  ),
);
const number = new Intl.NumberFormat("en-AU");

const isTouch = matchMedia("(pointer: coarse)").matches;

// Initialise map
const map = L.map("map", {
  // Rough bounding box for Queensland
  center: [-23.5, 146],
  zoom: 5,
  scrollWheelZoom: false,
  // On a touch screen, one finger scrolls the page and two move the map. Otherwise the
  // map traps anyone trying to scroll past it.
  dragging: !isTouch,
});
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution:
    '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  maxZoom: 18,
}).addTo(map);

const markerLayer = L.layerGroup().addTo(map);

// One canvas holds every school. About 1,800 separate pins froze Safari on an iPhone, and
// each was a stop for the Tab key. The list under the map has the same schools and links.
const renderer = L.canvas({ tolerance: isTouch ? 10 : 2 });
const markers = new Map<Entry, L.CircleMarker>();
for (const entry of entries) {
  if (entry.lat === null || entry.lng === null) continue;
  const marker = L.circleMarker([entry.lat, entry.lng], {
    renderer,
    radius: 6,
    weight: 1.5,
    color: "#ffffff",
    fillColor: "#1a5bb8",
    fillOpacity: 0.9,
  });
  marker.bindPopup(
    `<a href="/schools/${entry.slug}/">${entry.name}</a><br />${entry.suburb ?? ""}`,
  );
  markers.set(entry, marker);
}

function matches(entry: Entry): boolean {
  const q = qInput.value.trim().toLowerCase();
  if (q) {
    const hay = `${entry.name} ${entry.suburb ?? ""}`.toLowerCase();
    if (!hay.includes(q)) return false;
  }
  if (sectorSelect.value && entry.sector !== sectorSelect.value) return false;
  if (phaseSelect.value && entry.phase !== phaseSelect.value) return false;
  if (regionSelect.value && entry.region !== regionSelect.value) return false;
  return true;
}

function applyFilter() {
  let visible = 0;
  const bounds: L.LatLngTuple[] = [];
  for (const entry of entries) {
    const ok = matches(entry);
    const li = listItems.get(entry.name.toLowerCase());
    if (li) li.hidden = !ok;
    if (ok) visible++;
    const marker = markers.get(entry);
    if (!marker) continue;
    // Only touch the dots that change.
    if (ok !== markerLayer.hasLayer(marker)) {
      if (ok) markerLayer.addLayer(marker);
      else markerLayer.removeLayer(marker);
    }
    if (ok) bounds.push([entry.lat!, entry.lng!]);
  }
  listCount.textContent = `(${number.format(visible)} matching)`;
  mapCount.textContent = number.format(visible);
  const message =
    visible === 0
      ? "No schools match. Try fewer letters, or change a filter."
      : `${number.format(visible)} ${visible === 1 ? "school matches" : "schools match"}.`;
  // Setting it again, even to the same words, can make a screen reader repeat it.
  if (status.textContent !== message) status.textContent = message;
  if (bounds.length > 0) {
    // Without animation, because Leaflet ignores a move made while it's still zooming.
    map.fitBounds(bounds, { padding: [24, 24], maxZoom: 11, animate: false });
  }
}

// Wait for a pause in typing, so the count is read out once and not after every letter.
let pending: number | undefined;
form.addEventListener("input", () => {
  clearTimeout(pending);
  pending = window.setTimeout(applyFilter, 250);
});

// Enter would otherwise reload the page and clear the search. Go to the results instead.
form.addEventListener("submit", (event) => {
  event.preventDefault();
  clearTimeout(pending);
  applyFilter();
  listHeading.focus();
});

applyFilter();
