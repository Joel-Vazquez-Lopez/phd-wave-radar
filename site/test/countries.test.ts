import { describe, expect, it } from "vitest";
import { coverage, headlineWhere, sourceName, issueLinks } from "../src/countries";

describe("countries", () => {
  it("names the places the headline covers", () => {
    expect(headlineWhere([], ["SE", "US"])).toBe("Sweden and the United States");
    expect(headlineWhere(["GB"], ["SE", "US"])).toBe("the United Kingdom");
    expect(headlineWhere([], ["SE", "NO", "US"])).toBe("Sweden, Norway and the United States");
  });

  it("explains coverage per country in plain words", () => {
    expect(coverage("SE")).toMatch(/Platsbanken/);
    expect(coverage("US")).toMatch(/admissions pages/);
    expect(coverage("FR")).toMatch(/added by visitors/);
  });

  it("names sources for the card", () => {
    expect(sourceName("jobtech")).toBe("Platsbanken (Arbetsförmedlingen)");
    expect(sourceName("us_programs")).toBe("The department's admissions page");
    expect(sourceName("user")).toBe("Added by a visitor");
  });

  it("builds issue links with the position id, encoded", () => {
    const { report } = issueLinks("o/r", "user:12 &x");
    expect(report).toBe("https://github.com/o/r/issues/new?template=report-position.yml&position=user%3A12%20%26x");
  });
});

describe("Norway", () => {
  it("is described as NAV's feed", () => {
    expect(coverage("NO")).toMatch(/NAV/);
    expect(sourceName("nav")).toBe("arbeidsplassen.no (NAV)");
  });
});
