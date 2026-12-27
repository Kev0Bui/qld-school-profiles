/**
 * Home-page client-side behaviour:
 * - Reads the schools payload baked into the page
 * - Filters the list by name/suburb/sector/phase/region
 * - Renders a Leaflet + OpenStreetMap map that reflects the active filter
 */

import L from "leaflet";
import "leaflet/dist/leaflet.css";

// Fix Leaflet's default marker icon paths under Vite bundling.
// `?url` makes Vite return a plain URL string instead of a module object.
// We replace the default marker icon entirely so Leaflet doesn't prepend
// its default imagePath to the URL we pass.
import iconUrl from "leaflet/dist/images/marker-icon.png?url";
import iconRetinaUrl from "leaflet/dist/images/marker-icon-2x.png?url";
import shadowUrl from "leaflet/dist/images/marker-shadow.png?url";
const defaultIcon = L.icon({
  iconUrl,
  iconRetinaUrl,
  shadowUrl,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});
L.Marker.prototype.options.icon = defaultIcon;

interface Entry {
  centre_code: string;
  slug: string;
  name: string;
  sector: string;
  phase: string;
  suburb: string | null;
  filter_region: string | null;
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
const listCount = document.getElementById("list-count")!;
const mapCount = document.getElementById("map-count")!;
const listItems = Array.from(
  document.querySelectorAll<HTMLLIElement>("#school-list > li"),
);

// Initialise map
const map = L.map("map", {
  // Rough bounding box for Queensland
  center: [-23.5, 146],
  zoom: 5,
  scrollWheelZoom: false,
});
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution:
    '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  maxZoom: 18,
}).addTo(map);

const markerLayer = L.layerGroup().addTo(map);

function matches(entry: Entry): boolean {
  const q = qInput.value.trim().toLowerCase();
  if (q) {
    const hay = `${entry.name} ${entry.suburb ?? ""}`.toLowerCase();
    if (!hay.includes(q)) return false;
  }
  if (sectorSelect.value && entry.sector !== sectorSelect.value) return false;
  if (phaseSelect.value && entry.phase !== phaseSelect.value) return false;
  if (regionSelect.value && entry.filter_region !== regionSelect.value) return false;
  return true;
}

function applyFilter() {
  markerLayer.clearLayers();
  let visible = 0;
  const bounds: L.LatLngTuple[] = [];
  for (const entry of entries) {
    const ok = matches(entry);
    const li = listItems.find((n) => n.dataset.name === entry.name.toLowerCase());
    if (li) li.hidden = !ok;
    if (ok) {
      visible++;
      if (entry.lat !== null && entry.lng !== null) {
        const marker = L.marker([entry.lat, entry.lng]).bindPopup(
          `<a href="/schools/${entry.slug}/">${entry.name}</a><br />${
            entry.suburb ?? ""
          }`,
        );
        marker.addTo(markerLayer);
        bounds.push([entry.lat, entry.lng]);
      }
    }
  }
  listCount.textContent = `(${visible} matching)`;
  mapCount.textContent = String(visible);
  if (bounds.length > 0) {
    map.fitBounds(bounds, { padding: [24, 24], maxZoom: 11 });
  }
}

form.addEventListener("input", applyFilter);
applyFilter();
