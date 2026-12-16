import { describe, expect, it } from "vitest";
import { parseDetail, visibleDots } from "../src/visible";
import type { Dot } from "../src/types";
import { pos } from "./helpers";

const d = (state: Dot["state"], extra: Partial<Dot> = {}): Dot =>
  ({ key: state + Math.random(), date: "2027-01-01", country: "SE", inst: null, fieldIds: [], state, ...extra });

describe("visibleDots", () => {
  const dots = [d("open", { position: pos() }), d("closed", { position: pos() }), d("closed", { ghostYear: 2020 }), d("expected")];
  it("shows only open positions by default", () => {
    expect(visibleDots(dots, false).map((x) => x.state)).toEqual(["open"]);
  });
  it("shows everything with detail on", () => {
    expect(visibleDots(dots, true)).toHaveLength(4);
  });
  it("reads d=1 from the URL", () => {
    expect(parseDetail(new URL("https://x.org/?d=1"))).toBe(true);
    expect(parseDetail(new URL("https://x.org/"))).toBe(false);
  });
});
