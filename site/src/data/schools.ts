/**
 * School data loader. Reads the per-school JSON files produced by
 * `pipeline/build_site_subset.py` at build time and exposes typed records.
 */

import indexJson from "./index.json";
import sourcesJson from "./sources.json";

// Vite's import.meta.glob pulls every school file into the bundle statically.
const schoolModules = import.meta.glob<SchoolRecord>(
  "./schools/*.json",
  { eager: true, import: "default" },
);

export type Sector = "state" | "catholic" | "independent" | "other";
export type Phase = "primary" | "secondary" | "p-12" | "combined" | "special";

export interface IndexEntry {
  centre_code: string;
  slug: string;
  name: string;
  sector: Sector;
  phase: Phase;
  suburb: string | null;
  postcode: string | null;
  region: string | null;
  lat: number | null;
  lng: number | null;
  website: string | null;
  has_reports: boolean;
}

export interface ContactDetails {
  postal_address: string | null;
  phone: string | null;
  fax: string | null;
  email: string | null;
  website: string | null;
}

export interface SchoolContext {
  coeducational_or_single_sex: string | null;
  independent_public_school: boolean | null;
  year_levels_offered: string | null;
}

export interface EnrolmentRow {
  year_level: string;
  february: (number | null)[];
  august: (number | null)[];
}

export interface ClassSizeRow {
  phase_range: string;
  values: (number | null)[];
}

export interface SurveyItem {
  statement: string;
  nationally_agreed: boolean;
  values: (number | null)[];
}

export interface SDARow {
  category: string;
  values: (number | null)[];
}

export interface WorkforceRow {
  measure: string;
  teaching: (number | string | null)[];
  non_teaching: (number | string | null)[];
  indigenous: (number | string | null)[];
}

export interface AttendanceRow {
  year_level: string;
  values: (number | null)[];
}

export interface ParsedReport {
  source_url: string;
  sha256: string;
  fetched_at: string;
  centre_code: string;
  school_name: string;
  year: number;
  census_years: number[];
  parse_status: "ok" | "partial" | "failed";
  parse_issues: string[];
  contact: ContactDetails;
  school_context: SchoolContext;
  enrolments: EnrolmentRow[];
  class_sizes: ClassSizeRow[];
  parent_survey: SurveyItem[];
  student_survey: SurveyItem[];
  staff_survey: SurveyItem[];
  sda: SDARow[];
  workforce: WorkforceRow[];
  overall_attendance: (number | null)[];
  attendance_by_year_level: AttendanceRow[];
}

/** Full-time students each February, from `pipeline/fetch_enrolments.py`. */
export interface Enrolments {
  years: number[];
  /** Counts of 1 to 4 are the string "<5". */
  total: (number | string)[];
  year_levels: { year_level: string; values: (number | string)[] }[];
  /** Suburbs of the school's other campuses, whose students are included. */
  other_campuses: string[];
  distance_education: boolean;
}

/** Rule-based summary of the latest figures, from `pipeline/insights.py`. */
export interface Insights {
  /** Null when the latest report couldn't be read or has too few figures to compare. */
  from_year: number | null;
  to_year: number | null;
  small_school: boolean;
  students_per_teacher: { first: number; latest: number } | null;
  items: {
    text: string;
    caveat: string | null;
    links: { anchor: string; label: string }[];
  }[];
  note: string;
}

export type LookIntoTopic =
  | "safety"
  | "behaviour"
  | "attendance"
  | "learning_needs"
  | "listening"
  | "class_size"
  | "staff_support";

/** Figures worth asking a state school about, from `pipeline/look_into.py`. */
export interface LookInto {
  year: number;
  /** The schools behind the typical ranges; null when there were too few. */
  similar: string | null;
  topics: {
    topic: LookIntoTopic;
    figures: { source: string; text: string; caveat: string | null }[];
  }[];
  /** Topics past the five shown. */
  more: LookIntoTopic[];
  unchecked: LookIntoTopic[];
}

export interface SchoolRecord {
  centre_code: string;
  name: string;
  slug: string;
  sector: Sector;
  sector_raw: string;
  centre_type: string;
  status: string;
  low_year: string;
  high_year: string;
  school_phase: Phase;
  website: string | null;
  phone: string | null;
  address_line1: string;
  address_line2: string;
  address_line3: string;
  postcode: string | null;
  region: string | null;
  local_government_area: string | null;
  latitude: number | null;
  longitude: number | null;
  remoteness: string | null;
  source_dataset: string;
  source_resource_id: string;
  reports: ParsedReport[];
  insights: Insights | null;
  /** Null for Catholic and independent schools, and state schools with no report. */
  look_into: LookInto | null;
  /** Catholic and independent schools only; null when there are no figures. */
  enrolments?: Enrolments | null;
}

const schoolsByCode = new Map<string, SchoolRecord>();
const schoolsBySlug = new Map<string, SchoolRecord>();

for (const mod of Object.values(schoolModules)) {
  schoolsByCode.set(mod.centre_code, mod);
  schoolsBySlug.set(mod.slug, mod);
}

export const index: IndexEntry[] = indexJson as IndexEntry[];
export const sources = sourcesJson as {
  generated_at: string;
  datasets: Record<
    string,
    {
      dataset_title: string;
      url: string;
      page_url?: string;
      last_modified: string | null;
      fetched_at: string | null;
      license_id: string | null;
      license_title: string | null;
      license_url: string | null;
    }
  >;
};

export function allSchools(): SchoolRecord[] {
  return Array.from(schoolsByCode.values()).sort((a, b) =>
    a.name.localeCompare(b.name),
  );
}

export function schoolBySlug(slug: string): SchoolRecord | undefined {
  return schoolsBySlug.get(slug);
}

export function formatAddress(school: SchoolRecord): string {
  return [
    school.address_line1,
    school.address_line2,
    school.address_line3,
    school.postcode,
  ]
    .filter((p) => p && p.length > 0)
    .join(", ");
}

export function latestReport(school: SchoolRecord): ParsedReport | null {
  if (!school.reports || school.reports.length === 0) return null;
  return [...school.reports].sort((a, b) => b.year - a.year)[0] ?? null;
}

export function sectorLabel(sector: Sector): string {
  switch (sector) {
    case "state":
      return "State";
    case "catholic":
      return "Catholic";
    case "independent":
      return "Independent";
    default:
      return "Other";
  }
}

export function phaseLabel(phase: Phase): string {
  switch (phase) {
    case "primary":
      return "Primary";
    case "secondary":
      return "Secondary";
    case "p-12":
      return "P–12";
    case "combined":
      return "Combined";
    case "special":
      return "Special";
    default:
      return String(phase);
  }
}
