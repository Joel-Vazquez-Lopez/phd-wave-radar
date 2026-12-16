export const REPO = "Joel-Vazquez-Lopez/phd-wave-radar";

export const COUNTRY_NAMES: Record<string, string> = {
  SE: "Sweden", NO: "Norway", DK: "Denmark", FI: "Finland", IS: "Iceland", GB: "the United Kingdom",
  IE: "Ireland", US: "the United States", NL: "the Netherlands", DE: "Germany", FR: "France", BE: "Belgium",
  CH: "Switzerland", AT: "Austria", ES: "Spain", PT: "Portugal", IT: "Italy", PL: "Poland", CZ: "Czechia",
  EE: "Estonia", LU: "Luxembourg", GR: "Greece",
};
const ORDER = ["SE", "NO", "DK", "FI", "IS", "GB", "IE", "NL", "BE", "DE", "AT", "CH", "FR", "ES", "PT", "IT", "PL", "CZ", "EE", "LU", "GR", "US"];

export const countryName = (c: string): string => COUNTRY_NAMES[c] ?? c;
/** For pickers and row labels: no leading "the". */
export const countryLabel = (c: string): string => countryName(c).replace(/^the /, "").replace(/^./, (x) => x.toUpperCase());

export function sortCountries(cs: string[]): string[] {
  const rank = (c: string) => (ORDER.indexOf(c) + 1 || 999);
  return [...cs].sort((a, b) => rank(a) - rank(b) || a.localeCompare(b));
}

function andList(xs: string[]): string {
  return xs.length <= 1 ? xs.join("") : `${xs.slice(0, -1).join(", ")} and ${xs[xs.length - 1]}`;
}

export function headlineWhere(picked: string[], available: string[]): string {
  return andList(sortCountries(picked.length ? picked : available).map(countryName));
}

const COVERAGE: Record<string, string> = {
  SE: "Every PhD position advertised on Platsbanken, Sweden's public job board, since 2016.",
  NO: "PhD positions open now on arbeidsplassen.no, NAV's public job board. Closed ads are removed each week.",
  US: "Application deadlines read on each department's admissions pages. US programs take one intake a year.",
};

export function coverage(c: string): string {
  return COVERAGE[c] ?? "Only positions added by visitors so far.";
}

const SOURCES: Record<string, string> = {
  jobtech: "Platsbanken (Arbetsförmedlingen)",
  us_programs: "The department's admissions page",
  nav: "arbeidsplassen.no (NAV)",
  user: "Added by a visitor",
};
export const sourceName = (s: string): string => SOURCES[s] ?? s;

export function issueLinks(repo: string, positionId?: string): { add: string; report: string } {
  const base = `https://github.com/${repo}/issues/new?template=`;
  return {
    add: base + "add-position.yml",
    report: base + "report-position.yml" + (positionId ? "&position=" + encodeURIComponent(positionId) : ""),
  };
}
