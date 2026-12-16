import { describe, expect, it } from "vitest";
import { forecast } from "../src/forecast";
import type { Dot } from "../src/types";
import { hist, item } from "./helpers";

const F = { countries: ["SE"], fields: [], years: [2016, 2026] as [number, number] };
const days = (y: number, n: number) =>
  Array.from({ length: n }, (_, i) => item(`${y}-${String(1 + (i % 12)).padStart(2, "0")}-15`));

describe("forecast", () => {
  it("is insufficient with fewer than 3 years", () => {
    const r = forecast(hist([...days(2024, 6), ...days(2025, 6)]), F, "2026-12-31", "2027-12-31", []);
    expect(r).toEqual({ dots: [], insufficient: true });
  });

  it("gives the average year: 6+6+9 rows over 3 years -> 7 dots", () => {
    const h = hist([...days(2023, 6), ...days(2024, 6), ...days(2025, 9)]);
    const r = forecast(h, F, "2026-12-31", "2027-12-31", []);
    expect(r.insufficient).toBe(false);
    expect(r.dots).toHaveLength(7);
    expect(r.dots.every((d) => d.state === "expected" && d.date > "2026-12-31" && d.date <= "2027-12-31")).toBe(true);
    expect(r.dots[0].basis).toBe(3);
  });

  it("a real open dot replaces the nearest expected dot within 21 days", () => {
    const h = hist([...days(2023, 6), ...days(2024, 6), ...days(2025, 9)]);
    const before = forecast(h, F, "2026-12-31", "2027-12-31", []).dots;
    const target = before[0];
    const near = new Date(Date.parse(target.date) + 10 * 864e5).toISOString().slice(0, 10);
    const real: Dot = { key: "r", date: near, country: "SE", inst: "uu", fieldIds: ["cs-ai"], state: "open" };
    const after = forecast(h, F, "2026-12-31", "2027-12-31", [real]).dots;
    expect(after).toHaveLength(6);
    expect(after.find((d) => d.key === target.key)).toBeUndefined();
  });

  it("forecasts per selected field and flags fields without history", () => {
    const h = hist([...days(2023, 3), ...days(2024, 3), ...days(2025, 3)]);
    const r = forecast(h, { ...F, fields: ["cs-ai", "law"] }, "2026-12-31", "2027-12-31", []);
    expect(r.insufficient).toBe(true);
    expect(r.dots).toHaveLength(3);
    expect(r.dots.every((d) => d.fieldIds[0] === "cs-ai")).toBe(true);
  });
});
