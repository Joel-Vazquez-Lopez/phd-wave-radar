import type { Dot } from "./types";

export const COLOURS = {
  open: "#5b8fdb",
  topics: ["#5b8fdb", "#e8895a", "#4fb38a"],
  closed: "#b9b6ae",
};

/** Topic colours only when 2-3 fields are selected, in selection order; otherwise one colour. */
export function colourFor(d: Dot, selectedFields: string[]): string {
  if (d.state === "closed") return COLOURS.closed;
  if (selectedFields.length >= 2 && selectedFields.length <= COLOURS.topics.length) {
    const i = selectedFields.findIndex((f) => d.fieldIds.includes(f));
    if (i >= 0) return COLOURS.topics[i];
  }
  return COLOURS.open;
}
