import type { History, HistoryItem, Position } from "../src/types";

export function item(date: string, o: Partial<HistoryItem> = {}): HistoryItem {
  return { date, year: +date.slice(0, 4), inst: "uu", fields: ["cs-ai"], country: "SE", hasDeadline: true, lead: 21, ...o };
}
export function hist(items: HistoryItem[]): History {
  const ys = items.map((i) => i.year);
  return { years: [Math.min(...ys), Math.max(...ys)], items, countries: ["SE"] };
}
export function pos(o: Partial<Position> = {}): Position {
  return {
    id: "jobtech:1", source: "jobtech", kind: "ad", title: "Doktorand i NLP", institution_id: "uu",
    institution_name: "Uppsala universitet", country: "SE", fields: ["cs-ai", "nlp"], lang: "sv",
    posted: "2026-12-01", deadline: "2027-01-10", url: "https://example.org/a", apply_url: null,
    n_positions: 1, snippet: "", ...o,
  };
}
