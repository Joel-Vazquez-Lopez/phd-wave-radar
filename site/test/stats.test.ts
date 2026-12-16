import { describe, expect, it } from "vitest";
import { busiestMonths, deadlinePattern, medianLead, shareAhead } from "../src/stats";
import { item } from "./helpers";

describe("stats", () => {
  it("busiest months by count", () => {
    const its = [item("2020-03-01"), item("2021-03-05"), item("2020-04-01"), item("2022-04-09"), item("2022-04-10"), item("2020-09-01")];
    expect(busiestMonths(its, 2)).toEqual([3, 2]); // April, March (0-based months)
  });

  it("median lead ignores items without a deadline", () => {
    expect(medianLead([item("2020-01-01", { lead: 10 }), item("2020-01-02", { lead: 30 }), item("2020-01-03", { lead: null }), item("2020-01-04", { lead: 20 })])).toBe(20);
  });

  it("share of a typical year closing in the next 6 months wraps over new year", () => {
    const its = [item("2020-01-15"), item("2020-03-01"), item("2020-08-01"), item("2020-11-01")];
    expect(shareAhead(its, "2026-12-16", 182)).toBe(0.5);
  });

  it("stable when 70% of deadlines sit within 14 days of one date over 3+ years", () => {
    const its = [item("2020-12-01"), item("2021-12-10"), item("2022-11-25"), item("2023-12-05"), item("2023-05-01")];
    expect(deadlinePattern(its)).toBe("stable");
  });

  it("varies when spread out; null with under 3 years", () => {
    const spread = [item("2020-02-01"), item("2021-05-01"), item("2022-09-01"), item("2022-11-15")];
    expect(deadlinePattern(spread)).toBe("varies");
    expect(deadlinePattern([item("2020-12-01"), item("2021-12-01")])).toBeNull();
  });
});

import { stillPosting } from "../src/stats";
describe("stillPosting", () => {
  it("is false when the source has had nothing from them for 4 months", () => {
    expect(stillPosting(["2026-07-03", "2026-05-01"], "2026-12-16")).toBe(false);
    expect(stillPosting(["2026-07-03", "2026-10-01"], "2026-12-16")).toBe(true);
  });
});
