import * as d3 from "d3";
import { addDays, toDays, yearOf } from "./dates";
import type { Dot, HistoryItem } from "./types";

export interface Row { id: string; label: string; tag?: string | null; dots: Dot[]; history: HistoryItem[] }

export interface TimelineOpts {
  today: string; windowStart: string; windowEnd: string;
  colourFor(d: Dot): string;
  onOpen(d: Dot): void;
  describe(d: Dot): string;
}

const MONTH_W = 120, ROW_H = 60, AXIS_H = 34, PAD_Y = 10;
const WEEKS = 53;

const hash = (s: string) => {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  return ((h >>> 0) % 1000) / 1000;
};
const date = (iso: string) => new Date(iso + "T00:00:00Z");

/** Weekly counts of past positions by calendar week, lightly smoothed and scaled 0..1. */
function wave(items: HistoryItem[]): number[] {
  const c = new Array(WEEKS).fill(0);
  items.forEach((it) => c[Math.min(WEEKS - 1, Math.floor((toDays(it.date) - toDays(`${it.year}-01-01`)) / 7))]++);
  const s = c.map((_, i) => (c[(i + WEEKS - 1) % WEEKS] + 2 * c[i] + c[(i + 1) % WEEKS]) / 4);
  const max = Math.max(...s, 1);
  return s.map((v) => v / max);
}

export function renderTimeline(labels: HTMLElement, plot: HTMLElement, rows: Row[], o: TimelineOpts): void {
  const width = Math.round((toDays(o.windowEnd) - toDays(o.windowStart)) / 30.44 * MONTH_W);
  const height = AXIS_H + rows.length * ROW_H;
  const x = d3.scaleUtc().domain([date(o.windowStart), date(o.windowEnd)]).range([0, width]);

  labels.replaceChildren(...rows.map((r) => {
    const div = document.createElement("div");
    div.className = "row-label";
    div.style.height = ROW_H + "px";
    div.textContent = r.label;
    const tagText = { stable: "same deadline every year", quiet: "no recent ads on Platsbanken" }[r.tag ?? ""];
    if (tagText) {
      const t = document.createElement("span");
      t.className = "tag";
      t.textContent = tagText;
      div.append(t);
    }
    return div;
  }));
  labels.style.paddingTop = AXIS_H + "px";

  plot.replaceChildren();
  const svg = d3.select(plot).append("svg").attr("width", width).attr("height", height)
    .attr("role", "group").attr("aria-label", "Timeline of PhD positions by month. Open positions can be selected with Tab and Enter.");

  // month bands and labels
  const months = d3.utcMonths(date(o.windowStart), date(o.windowEnd));
  svg.append("g").selectAll("rect").data(months).join("rect")
    .attr("class", (d) => (d.getUTCMonth() % 2 ? "band band-odd" : "band"))
    .attr("x", (d) => x(d)).attr("y", AXIS_H)
    .attr("width", (d) => x(d3.utcMonth.offset(d, 1)) - x(d)).attr("height", height - AXIS_H);
  svg.append("g").selectAll("text").data(months).join("text")
    .attr("class", (d) => (d.getUTCMonth() === 0 ? "month month-jan" : "month"))
    .attr("x", (d) => x(d) + 8).attr("y", 22)
    .text((d) => d.toLocaleString("en-GB", { month: "short", timeZone: "UTC" }) + (d.getUTCMonth() === 0 ? ` ${d.getUTCFullYear()}` : ""));

  // future shading
  svg.append("rect").attr("class", "future").attr("x", x(date(o.today))).attr("y", AXIS_H)
    .attr("width", width - x(date(o.today))).attr("height", height - AXIS_H);

  const tip = d3.select(document.body).selectAll<HTMLDivElement, null>("div.tip").data([null]).join("div").attr("class", "tip");

  rows.forEach((r, ri) => {
    const top = AXIS_H + ri * ROW_H;
    const g = svg.append("g").attr("class", "row");
    g.append("line").attr("class", "row-rule").attr("x1", 0).attr("x2", width).attr("y1", top + ROW_H).attr("y2", top + ROW_H);

    // the wave: usual activity by calendar week, repeated for each year in view
    const w = wave(r.history);
    const pts: [number, number][] = [];
    for (let y = yearOf(o.windowStart); y <= yearOf(o.windowEnd); y++) {
      w.forEach((v, i) => pts.push([x(date(addDays(`${y}-01-01`, i * 7 + 3))), v]));
    }
    const area = d3.area<[number, number]>().curve(d3.curveBasis)
      .x((p) => p[0]).y0(top + ROW_H - 1).y1((p) => top + ROW_H - 1 - p[1] * (ROW_H - 8));
    g.append("path").attr("class", "wave").attr("d", area(pts));

    const span = ROW_H - 2 * PAD_Y;
    const order = (d: Dot) => (d.state === "closed" ? 0 : d.state === "expected" ? 1 : 2);
    const dots = [...r.dots].sort((a, b) => order(a) - order(b))
      .filter((d) => d.date >= o.windowStart && d.date <= o.windowEnd);

    const sel = g.selectAll<SVGGElement, Dot>("g.dot").data(dots, (d) => d.key).join("g")
      .attr("class", (d) => `dot dot-${d.state}${d.dim ? " dot-dim" : ""}`)
      .attr("transform", (d) => `translate(${x(date(d.date))},${top + PAD_Y + hash(d.key) * span})`);
    sel.filter((d) => d.state === "open").append("circle").attr("class", "ring").attr("r", 8)
      .attr("stroke", (d) => o.colourFor(d));
    sel.append("circle").attr("class", "core").attr("r", (d) => (d.state === "open" ? 5 : 4))
      .attr("fill", (d) => (d.state === "expected" ? "none" : o.colourFor(d)))
      .attr("stroke", (d) => (d.state === "expected" ? o.colourFor(d) : null));
    sel.append("circle").attr("class", "hit").attr("r", 11);

    sel.filter((d) => !!d.position)
      .attr("tabindex", (d) => (d.state === "open" ? 0 : null))
      .attr("role", (d) => (d.state === "open" ? "button" : null))
      .attr("aria-label", (d) => o.describe(d))
      .on("click", (_, d) => o.onOpen(d))
      .on("keydown", (e: KeyboardEvent, d) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); o.onOpen(d); } });

    sel.on("mouseenter focus", function (_e: Event, d) {
      const p = d.position;
      if (p?.deadline && p.posted) {
        const yy = top + PAD_Y + hash(d.key) * span;
        g.append("line").attr("class", "tail").attr("x1", x(date(p.posted))).attr("x2", x(date(d.date)))
          .attr("y1", yy).attr("y2", yy).attr("stroke", o.colourFor(d));
      }
      const box = (this as SVGGElement).getBoundingClientRect();
      tip.text(o.describe(d)).style("left", `${box.left + box.width / 2 + window.scrollX}px`)
        .style("top", `${box.top + window.scrollY - 8}px`).classed("on", true);
    }).on("mouseleave blur", () => { g.selectAll(".tail").remove(); tip.classed("on", false); });
  });

  // today
  const tx = x(date(o.today));
  svg.append("line").attr("class", "today").attr("x1", tx).attr("x2", tx).attr("y1", AXIS_H - 6).attr("y2", height);
  svg.append("text").attr("class", "today-label").attr("x", tx + 6).attr("y", AXIS_H - 2).text("Today");
}

export function scrollToDate(plot: HTMLElement, iso: string, windowStart: string, smooth = false): void {
  const px = (toDays(iso) - toDays(windowStart)) / 30.44 * MONTH_W;
  plot.scrollTo({ left: Math.max(0, px - plot.clientWidth / 2), behavior: smooth ? "smooth" : "auto" });
}

export const MONTH_PX = MONTH_W;
