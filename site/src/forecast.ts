import { inYear, toDays, yearOf } from "./dates";
import type { Dot, Filters, History } from "./types";

const MIN_YEARS = 3;
const REPLACE_WITHIN_DAYS = 21;

/**
 * Expected positions for the coming season, per (country, selected field).
 * The "average year": all past calendar days of the group, sorted, every k-th
 * kept (k = number of past years), placed on the same days after today.
 */
export function forecast(h: History, f: Filters, today: string, windowEnd: string, realOpen: Dot[]):
  { dots: Dot[]; insufficient: boolean } {
  const thisYear = yearOf(today);
  const first = Math.max(f.years[0], h.years[0]);
  const last = Math.min(f.years[1], h.years[1], thisYear - 1);
  const k = last - first + 1;
  const countries = f.countries.length ? f.countries : h.countries;
  const groups: (string | null)[] = f.fields.length ? f.fields : [null];
  let insufficient = false;
  const dots: Dot[] = [];

  for (const country of countries) {
    for (const g of groups) {
      const inGroup = (c: string, fields: string[]) => c === country && (g === null || fields.includes(g));
      const items = h.items.filter((it) => it.year >= first && it.year <= last && inGroup(it.country, it.fields));
      if (k < MIN_YEARS || new Set(items.map((it) => it.year)).size < MIN_YEARS) {
        insufficient = true;
        continue;
      }
      const mds = items.map((it) => it.date.slice(5)).sort();
      const avg = mds.filter((_, i) => (i + 1) % k === 0);
      const expected: Dot[] = [];
      avg.forEach((md, i) => {
        for (let y = thisYear; y <= yearOf(windowEnd); y++) {
          const d = inYear(`2000-${md}`, y);
          if (d > today && d <= windowEnd) {
            expected.push({ key: `exp:${country}:${g ?? "all"}:${i}:${y}`, date: d, country, inst: null,
                            fieldIds: g ? [g] : [], state: "expected", basis: k });
          }
        }
      });
      for (const r of realOpen) {
        if (!inGroup(r.country, r.fieldIds)) continue;
        let best = -1, bestGap = Infinity;
        expected.forEach((e, i) => {
          const gap = Math.abs(toDays(e.date) - toDays(r.date));
          if (gap <= REPLACE_WITHIN_DAYS && gap < bestGap) { best = i; bestGap = gap; }
        });
        if (best >= 0) expected.splice(best, 1);
      }
      dots.push(...expected);
    }
  }
  return { dots, insufficient };
}
