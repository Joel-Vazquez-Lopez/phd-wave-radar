import { toDays } from "./dates";
import type { HistoryItem } from "./types";

/** Day of a non-leap reference year, 0..364, for calendar comparisons across years. */
const calDay = (iso: string) => {
  const md = iso.slice(5) === "02-29" ? "02-28" : iso.slice(5);
  return toDays(`2001-${md}`) - toDays("2001-01-01");
};

export function busiestMonths(items: HistoryItem[], n = 3): number[] {
  const c = new Array(12).fill(0);
  items.forEach((it) => c[+it.date.slice(5, 7) - 1]++);
  return c.map((v, m) => [v, m]).filter(([v]) => v > 0)
    .sort((a, b) => b[0] - a[0] || a[1] - b[1]).slice(0, n).map(([, m]) => m);
}

export function medianLead(items: HistoryItem[]): number | null {
  const v = items.map((i) => i.lead).filter((x): x is number => x !== null).sort((a, b) => a - b);
  if (!v.length) return null;
  const m = v.length >> 1;
  return v.length % 2 ? v[m] : Math.round((v[m - 1] + v[m]) / 2);
}

/** Share of past positions whose calendar day falls in (today, today + days], wrapping the year. */
export function shareAhead(items: HistoryItem[], today: string, days: number): number {
  if (!items.length) return 0;
  const t = calDay(today);
  const ahead = items.filter((it) => {
    const d = (calDay(it.date) - t + 365) % 365;
    return d > 0 && d <= days;
  }).length;
  return ahead / items.length;
}

const STABLE_SHARE = 0.7, STABLE_DAYS = 14, MIN_YEARS = 3;

export function deadlinePattern(items: HistoryItem[]): "stable" | "varies" | null {
  const withDl = items.filter((i) => i.hasDeadline);
  if (new Set(withDl.map((i) => i.year)).size < MIN_YEARS) return null;
  const days = withDl.map((i) => calDay(i.date));
  const best = Math.max(...days.map((c) => days.filter((d) => {
    const gap = Math.abs(d - c);
    return Math.min(gap, 365 - gap) <= STABLE_DAYS;
  }).length));
  return best / days.length >= STABLE_SHARE ? "stable" : "varies";
}

const ACTIVE_DAYS = 120;

/** Whether an employer has posted on this source recently enough to forecast from it. */
export function stillPosting(postedDates: string[], today: string): boolean {
  return postedDates.some((d) => toDays(today) - toDays(d) <= ACTIVE_DAYS);
}
