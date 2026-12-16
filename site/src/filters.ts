import type { Filters } from "./types";

const list = (s: string | null) => (s ? s.split(",").filter(Boolean) : []);

export function defaultYears(dataYears: [number, number], today: string): [number, number] {
  const y = +today.slice(0, 4);
  return [Math.max(dataYears[0], y - 3), Math.min(dataYears[1], y - 1)];
}

/** Reads filters from the query string. Unknown field ids are dropped when knownFields is given. */
export function parseFilters(url: URL, dataYears: [number, number],
                             today = new Date().toISOString().slice(0, 10), knownFields?: string[]): Filters {
  const q = url.searchParams;
  const y = q.get("y")?.match(/^(\d{4})-(\d{4})$/);
  const fields = list(q.get("f"));
  return {
    countries: list(q.get("c")).filter((c) => /^[A-Z]{2}$/.test(c)),
    fields: knownFields ? fields.filter((f) => knownFields.includes(f)) : fields,
    years: y ? [Math.min(+y[1], +y[2]), Math.max(+y[1], +y[2])] : defaultYears(dataYears, today),
  };
}

export function writeFilters(f: Filters): string {
  const q = new URLSearchParams();
  if (f.countries.length) q.set("c", f.countries.join(","));
  if (f.fields.length) q.set("f", f.fields.join(","));
  q.set("y", `${f.years[0]}-${f.years[1]}`);
  return q.toString().replace(/%2C/g, ",");
}
