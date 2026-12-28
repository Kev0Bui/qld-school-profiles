/**
 * One marker shape per chart line, so nobody has to rely on colour. `shape` is Chart.js's
 * name for it, and `path` draws the same thing in the key, in a 14 by 14 box. Line N uses
 * the colour --series-N in global.css.
 */
export const MARKERS = [
  { shape: "circle", path: "M2 7a5 5 0 1 0 10 0a5 5 0 1 0-10 0z" },
  { shape: "rect", path: "M2.5 2.5h9v9h-9z" },
  { shape: "triangle", path: "M7 1.5 12.5 12h-11z" },
  { shape: "rectRot", path: "M7 1l6 6-6 6-6-6z" },
  { shape: "crossRot", path: "M3 3l8 8M11 3l-8 8" },
  { shape: "star", path: "M7 1.5v11M1.5 7h11M3 3l8 8M11 3l-8 8" },
] as const;
