import type { Filters } from "./types";

export function matches(country: string, fields: string[], f: Filters): boolean {
  if (f.countries.length && !f.countries.includes(country)) return false;
  if (f.fields.length && !fields.some((x) => f.fields.includes(x))) return false;
  return true;
}
