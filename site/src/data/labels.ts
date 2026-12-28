/** Names for sectors and school types. Separate from `schools.ts`, which loads every
 * school's data, so browser scripts can use them too. */

export type Sector = "state" | "catholic" | "independent" | "other";
export type Phase = "primary" | "secondary" | "p-12" | "combined" | "special";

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
