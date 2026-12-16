import { describe, expect, it } from "vitest";
import { statusText } from "../src/card";

describe("card status", () => {
  it("an unconfirmed program deadline reads as expected, not closed", () => {
    expect(statusText("expected", "2027-12-15", "2026-12-16")).toBe("Expected around 15 December 2027 (last year's date)");
  });
});
