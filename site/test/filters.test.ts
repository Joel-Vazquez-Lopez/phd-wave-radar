import { describe, expect, it } from "vitest";
import { colourFor, COLOURS } from "../src/colour";
import { parseFilters, writeFilters } from "../src/filters";
import type { Dot } from "../src/types";

const dot = (state: Dot["state"], fieldIds: string[]): Dot =>
  ({ key: "k", date: "2027-01-01", country: "SE", inst: null, fieldIds, state });

describe("filters in the URL", () => {
  it("round-trips", () => {
    const f = { countries: ["SE"], fields: ["nlp", "speech"], years: [2023, 2025] as [number, number] };
    const url = new URL("https://x.org/?" + writeFilters(f));
    expect(parseFilters(url, [2016, 2026])).toEqual(f);
  });

  it("defaults to all countries, all fields and the last three complete years", () => {
    expect(parseFilters(new URL("https://x.org/"), [2016, 2026], "2026-12-16"))
      .toEqual({ countries: [], fields: [], years: [2023, 2025] });
  });
});

describe("colourFor", () => {
  it("uses the single open colour with 0, 1 or 4 selected fields", () => {
    for (const sel of [[], ["nlp"], ["nlp", "speech", "vision", "ml"]]) {
      expect(colourFor(dot("open", ["nlp"]), sel)).toBe("#5b8fdb");
    }
  });

  it("uses topic slots in selection order with 2-3 fields", () => {
    expect(colourFor(dot("open", ["cs-ai", "speech"]), ["nlp", "speech"])).toBe("#e8895a");
    expect(colourFor(dot("expected", ["nlp"]), ["nlp", "speech"])).toBe("#5b8fdb");
  });

  it("closed dots are always grey", () => {
    expect(colourFor(dot("closed", ["speech"]), ["nlp", "speech"])).toBe(COLOURS.closed);
    expect(COLOURS.closed).toBe("#b9b6ae");
  });
});

describe("untrusted URL input", () => {
  it("drops unknown field ids so nothing from the URL reaches the page as markup", () => {
    const url = new URL("https://x.org/?f=nlp,<img src=x onerror=alert(1)>&y=2023-2025");
    expect(parseFilters(url, [2016, 2026], "2026-12-16", ["nlp", "speech"]).fields).toEqual(["nlp"]);
  });

  it("puts reversed years in order", () => {
    expect(parseFilters(new URL("https://x.org/?y=2025-2020"), [2016, 2026], "2026-12-16", []).years).toEqual([2020, 2025]);
  });
});
