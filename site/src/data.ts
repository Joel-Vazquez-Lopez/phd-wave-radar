import { fromDoy } from "./dates";
import type { Field, History, Institution, Position, RawHistory } from "./types";

export interface Data { positions: Position[]; history: History; fields: Field[]; institutions: Institution[]; generated: string }

export function resolveHistory(raw: RawHistory, fields: Field[], insts: Institution[]): History {
  return {
    years: raw.years,
    countries: raw.countries,
    items: raw.rows.map(([doy, year, ii, fis, ci, hasDl, lead]) => ({
      date: fromDoy(year, doy), year, inst: ii >= 0 ? insts[ii].id : null,
      fields: fis.map((i) => fields[i].id), country: raw.countries[ci],
      hasDeadline: hasDl === 1, lead: lead >= 0 ? lead : null,
    })),
  };
}

export async function loadData(base: string): Promise<Data> {
  const [p, h] = await Promise.all([
    fetch(`${base}/positions.json`).then((r) => r.json()),
    fetch(`${base}/history.json`).then((r) => r.json()),
  ]);
  return { positions: p.positions, fields: p.fields, institutions: p.institutions, generated: p.generated,
           history: resolveHistory(h, p.fields, p.institutions) };
}
