import type { Dot } from "./types";

/** The calm default: only positions open now. Detail adds past and expected positions. */
export function visibleDots(dots: Dot[], showDetail: boolean): Dot[] {
  return showDetail ? dots : dots.filter((d) => d.state === "open");
}

export function parseDetail(url: URL): boolean {
  return url.searchParams.get("d") === "1";
}
