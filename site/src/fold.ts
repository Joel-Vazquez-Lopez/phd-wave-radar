import { addDays, inYear, yearOf } from "./dates";
import { matches } from "./match";
import type { Dot, Filters, History, Position } from "./types";

const OPEN_NO_DEADLINE_DAYS = 30;

/** Past years' positions as faint dots on the same calendar days in [windowStart, today]. */
export function foldHistory(h: History, f: Filters, windowStart: string, today: string): Dot[] {
  const dots: Dot[] = [];
  h.items.forEach((it, i) => {
    if (it.date >= windowStart || it.year < f.years[0] || it.year > f.years[1]) return;
    if (!matches(it.country, it.fields, f)) return;
    for (let y = yearOf(windowStart); y <= yearOf(today); y++) {
      const d = inYear(it.date, y);
      if (d >= windowStart && d <= today) {
        dots.push({ key: `ghost:${i}:${y}`, date: d, country: it.country, inst: it.inst,
                    fieldIds: it.fields, state: "closed", ghostYear: it.year, noDeadline: !it.hasDeadline });
      }
    }
  });
  return dots;
}

/** This and last season's real positions. */
export function realDots(ps: Position[], f: Filters, today: string): Dot[] {
  return ps.filter((p) => matches(p.country, p.fields, f)).map((p) => {
    const open = p.deadline ? p.deadline >= today : p.posted >= addDays(today, -OPEN_NO_DEADLINE_DAYS);
    // a US program deadline not re-checked for this cycle is a forecast, not an announcement
    const state = p.kind === "program" && p.verified === false ? "expected" : open ? "open" : "closed";
    return { key: p.id, date: p.deadline ?? p.posted, country: p.country, inst: p.institution_id,
             fieldIds: p.fields, state, position: p, noDeadline: !p.deadline };
  });
}
