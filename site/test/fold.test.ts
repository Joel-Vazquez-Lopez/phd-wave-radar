import { describe, expect, it } from "vitest";
import { foldHistory, realDots } from "../src/fold";
import { hist, item, pos } from "./helpers";

const F = { countries: [], fields: [], years: [2016, 2026] as [number, number] };

describe("foldHistory", () => {
  it("folds a leap day onto Feb 28 of a non-leap year", () => {
    const dots = foldHistory(hist([item("2024-02-29")]), F, "2027-01-01", "2027-06-01");
    expect(dots.map((d) => d.date)).toEqual(["2027-02-28"]);
    expect(dots[0].state).toBe("closed");
    expect(dots[0].ghostYear).toBe(2024);
  });

  it("respects the years filter", () => {
    const h = hist([item("2018-03-01"), item("2024-03-01")]);
    const dots = foldHistory(h, { ...F, years: [2020, 2026] }, "2027-01-01", "2027-06-01");
    expect(dots.map((d) => d.ghostYear)).toEqual([2024]);
  });

  it("skips rows already inside the window and dates outside the past part", () => {
    const h = hist([item("2027-02-01"), item("2020-09-01")]);
    expect(foldHistory(h, F, "2027-01-01", "2027-06-01")).toEqual([]);
  });

  it("keeps Dec 31 in December across the year boundary", () => {
    const dots = foldHistory(hist([item("2020-12-31")]), F, "2026-06-16", "2026-12-31");
    expect(dots[0].date).toBe("2026-12-31");
  });

  it("filters by country and field", () => {
    const h = hist([item("2020-03-01", { fields: ["medicine"] }), item("2020-03-02")]);
    const dots = foldHistory(h, { ...F, fields: ["cs-ai"] }, "2027-01-01", "2027-06-01");
    expect(dots).toHaveLength(1);
  });
});

describe("realDots", () => {
  it("deadline today is open", () => {
    const [d] = realDots([pos({ deadline: "2026-12-16" })], F, "2026-12-16");
    expect(d.state).toBe("open");
  });

  it("no deadline and posted 40 days ago is closed, placed at posted", () => {
    const [d] = realDots([pos({ deadline: null, posted: "2026-11-06" })], F, "2026-12-16");
    expect(d).toMatchObject({ state: "closed", noDeadline: true, date: "2026-11-06" });
  });

  it("no deadline and posted 10 days ago is open", () => {
    const [d] = realDots([pos({ deadline: null, posted: "2026-12-06" })], F, "2026-12-16");
    expect(d.state).toBe("open");
  });
});

import { resolveHistory } from "../src/data";
describe("resolveHistory", () => {
  it("turns compact rows into dated items with ids", () => {
    const h = resolveHistory({ years: [2024, 2024], countries: ["SE"], rows: [[60, 2024, 0, [1], 0, 1, 21]] },
      [{ id: "cs-ai", label: "", parent: null }, { id: "nlp", label: "", parent: "cs-ai" }],
      [{ id: "uu", name: "", short: "", country: "SE" }]);
    expect(h.items[0]).toEqual({ date: "2024-02-29", year: 2024, inst: "uu", fields: ["nlp"], country: "SE", hasDeadline: true, lead: 21 });
  });
});

describe("unverified positions", () => {
  it("a program deadline not checked for this cycle shows as expected, not open", () => {
    const [d] = realDots([pos({ kind: "program", verified: false, deadline: "2027-12-15" })], { countries: [], fields: [], years: [2016, 2026] }, "2027-01-10");
    expect(d.state).toBe("expected");
  });
});
