/** Mirrors pipeline/radar/schema.py to_json and the build's JSON contract. */
export interface Position {
  id: string; source: string; kind: "ad" | "program" | "professor"; title: string;
  institution_id: string | null; institution_name: string; country: string;
  fields: string[]; lang: string; posted: string; deadline: string | null;
  url: string; apply_url: string | null; n_positions: number; snippet: string;
  title_en?: string; snippet_en?: string; verified?: boolean;
}
export interface Field { id: string; label: string; parent: string | null }
export interface Institution { id: string; name: string; short: string; country: string }

/** history.json row: [doy, year, instIdx|-1, fieldIdxs, countryIdx, hasDeadline, leadDays|-1] */
export type HistoryRow = [number, number, number, number[], number, number, number];
export interface RawHistory { years: [number, number]; rows: HistoryRow[]; countries: string[] }

/** A history row resolved to ids. */
export interface HistoryItem {
  date: string; year: number; inst: string | null; fields: string[];
  country: string; hasDeadline: boolean; lead: number | null;
}
export interface History { years: [number, number]; items: HistoryItem[]; countries: string[] }

export type DotState = "closed" | "open" | "expected";
export interface Dot {
  key: string; date: string; country: string; inst: string | null; fieldIds: string[];
  state: DotState; position?: Position; dim?: boolean; fit?: "strong" | "some" | "weak"; ghostYear?: number; noDeadline?: boolean; basis?: number;
}
export interface Filters { countries: string[]; fields: string[]; years: [number, number] }
