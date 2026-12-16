import "@fontsource/familjen-grotesk/500.css";
import "@fontsource/familjen-grotesk/600.css";
import "@fontsource/atkinson-hyperlegible-next/400.css";
import "@fontsource/atkinson-hyperlegible-next/600.css";
import "./styles.css";

import { renderCard } from "./card";
import { colourFor, COLOURS } from "./colour";
import { addDays } from "./dates";
import { loadData, type Data } from "./data";
import { parseFilters, writeFilters } from "./filters";
import { foldHistory, realDots } from "./fold";
import { forecast } from "./forecast";
import { parseDetail, visibleDots } from "./visible";
import { embedQuery } from "./embedder";
import { REPO, countryLabel, coverage, headlineWhere, issueLinks, sortCountries } from "./countries";
import { fitLabel, nearestFields, interestHash, rank, readInterestHash, safeReadEmbeddings, resultsMessage, type Embeddings } from "./interest";
import { matches } from "./match";
import { busiestMonths, deadlinePattern, medianLead, shareAhead, stillPosting } from "./stats";
import { MONTH_PX, renderTimeline, scrollToDate, type Row } from "./timeline";
import type { Dot, Filters, HistoryItem } from "./types";

const MAX_INST_ROWS = 25;
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const today = new Date().toISOString().slice(0, 10);
const windowStart = addDays(today, -183);
const windowEnd = addDays(today, 548);

let data: Data;
let filters: Filters;
let rowsMode: "institution" | "country" = "institution";
let showDetail = false;
let emb: Embeddings | null = null;
let fieldVecs: Record<string, number[]> = {};
let interest = "";
let interestState: "idle" | "loading" | "ready" | "failed" = "idle";
let scores: Map<string, number> | null = null;   // position id -> fit score
let interestFields: string[] = [];

const andList = (xs: string[]) => (xs.length < 2 ? xs.join("") : `${xs.slice(0, -1).join(", ")} and ${xs[xs.length - 1]}`);
const pct = (x: number) => `${Math.round(x * 100)}%`;

function describe(d: Dot): string {
  const fmt = (iso: string) => new Date(iso + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "short", timeZone: "UTC" });
  if (d.state === "expected") return `Expected around ${fmt(d.date)}, based on ${d.basis} past years`;
  if (d.position) {
    const inst = data.institutions.find((i) => i.id === d.position!.institution_id)?.short ?? d.position.institution_name;
    const when = d.noDeadline ? `posted ${fmt(d.date)}, no deadline given` : `deadline ${fmt(d.date)}`;
    return `${d.position.title_en ?? d.position.title}, ${inst}, ${when}`;
  }
  return `A position from ${d.ghostYear}, deadline ${fmt(d.date)} that year`;
}

function inFilter(items: HistoryItem[], f: Filters = filters): HistoryItem[] {
  return items.filter((it) => it.year >= f.years[0] && it.year <= f.years[1] && matches(it.country, it.fields, f));
}

function buildRows(open: Dot[], all: Dot[]): { rows: Row[]; insufficient: boolean } {
  const hist = inFilter(data.history.items);
  // the wave follows the visitor's interests when no field is picked
  const waveHist = !filters.fields.length && interestFields.length
    ? inFilter(data.history.items, { ...filters, fields: interestFields }) : hist;
  let insufficient = false;
  const make = (id: string, label: string, keep: (c: string, inst: string | null) => boolean, tagged: boolean): Row => {
    const items = data.history.items.filter((it) => keep(it.country, it.inst));
    const posted = data.positions.filter((p) => keep(p.country, p.institution_id)).map((p) => p.posted);
    const fc = !stillPosting(posted, today) ? { dots: [], insufficient: false } : forecast({ ...data.history, items }, filters, today, windowEnd, open.filter((d) => keep(d.country, d.inst)));
    if (fc.insufficient && rowsMode === "country") insufficient = true;
    const rowHist = hist.filter((it) => keep(it.country, it.inst));
    const rowWave = waveHist.filter((it) => keep(it.country, it.inst));
    const tag = tagged && !stillPosting(posted, today) ? "quiet" : tagged ? deadlinePattern(rowHist) : null;
    return { id, label, tag, history: rowWave,
             dots: [...all.filter((d) => keep(d.country, d.inst)), ...fc.dots.map((x) => ({ ...x, inst: id }))] };
  };
  if (rowsMode === "country") {
    const cs = filters.countries.length ? filters.countries : available();
    return { rows: cs.map((c) => make(c, countryLabel(c), (cc) => cc === c, false)), insufficient };
  }
  const counts = new Map<string, number>();
  hist.forEach((it) => it.inst && counts.set(it.inst, (counts.get(it.inst) ?? 0) + 1));
  const top = [...counts.entries()].sort((a, b) => b[1] - a[1]).slice(0, MAX_INST_ROWS).map(([id]) => id);
  const rows = top.map((id) => {
    const inst = data.institutions.find((i) => i.id === id)!;
    return make(id, inst.short, (_, i) => i === id, true);
  });
  const rest = new Set(top);
  rows.push({ ...make("other", "Other employers", (_, i) => !i || !rest.has(i), false), dots:
    all.filter((d) => !d.inst || !rest.has(d.inst)) });
  // a forecast for a whole country is the honest one when rows are universities
  const fc = forecast(data.history, filters, today, windowEnd, open);
  insufficient = fc.insufficient;
  return { rows, insufficient };
}

function summary(open: Dot[]): void {
  const n = open.length;
  const where = headlineWhere(filters.countries, available());
  const fieldNames = filters.fields.map((f) => data.fields.find((x) => x.id === f)?.label ?? f);
  const what = fieldNames.length ? `${andList(fieldNames)} PhD positions` : "PhD positions";
  $("headline").textContent = n
    ? `${n.toLocaleString("en-GB")} ${n === 1 ? what.replace(/s$/, "") + " is" : what + " are"} open in ${where} right now.`
    : `No ${what} matching these filters are open in ${where} right now.`;

  const hist = inFilter(data.history.items);
  const notes: string[] = [];
  if (hist.length) {
    const share = shareAhead(hist, today, 182);
    notes.push(`In a typical year, ${pct(share)} of these positions close in the next six months.`);
    const months = busiestMonths(hist, 3).map((m) => MONTHS[m]);
    const lead = medianLead(hist);
    notes.push(`The busiest months are ${andList(months)}` + (lead !== null ? `, and an ad usually stays open for ${lead} days.` : "."));
  }
  $("standfirst").textContent = notes.join(" ");
}

function legend(): void {
  const sel = filters.fields;
  const items: [string, string, string][] = [
    ...(showDetail ? [["closed", COLOURS.closed, "Closed position"] as [string, string, string]] : []),
    ["open", COLOURS.open, "Open now, select to apply"],
    ...(showDetail ? [["expected", COLOURS.open, "Expected, from past years"] as [string, string, string]] : []),
  ];
  const parts = items.map(([k, c, t]) => `<span class="key key-${k}"><svg width="20" height="20" aria-hidden="true"><circle cx="10" cy="10" r="${k === "open" ? 5 : 4}" ${k === "expected" ? `fill="none" stroke="${c}" stroke-width="1.5" stroke-dasharray="2 2"` : `fill="${c}"`}/>${k === "open" ? `<circle cx="10" cy="10" r="8" fill="none" stroke="${c}" stroke-width="1.5"/>` : ""}</svg>${t}</span>`);
  parts.push(`<span class="key"><svg width="26" height="14" aria-hidden="true"><path d="M0 14 C6 14 8 3 13 3 S20 14 26 14Z" fill="#dbe6f4"/></svg>Usual activity in past years</span>`);
  $("legend").innerHTML = parts.join(""); // static markup only
  if (sel.length >= 2 && sel.length <= 3) {
    sel.forEach((f, i) => {
      const key = document.createElement("span");
      key.className = "key";
      key.innerHTML = `<svg width="20" height="20" aria-hidden="true"><circle cx="10" cy="10" r="5" fill="${COLOURS.topics[i]}"/></svg>`;
      key.append(data.fields.find((x) => x.id === f)?.label ?? "");
      $("legend").append(key);
    });
  }
}

function render(): void {
  const real = realDots(data.positions, filters, today);
  if (scores) {
    for (const d of real) {
      const sc = d.position ? scores.get(d.position.id) : undefined;
      if (sc === undefined) continue;
      d.fit = fitLabel(sc);
      if (d.state === "open") d.dim = d.fit === "weak";
    }
  }
  const open = real.filter((d) => d.state === "open");
  const ghosts = foldHistory(data.history, filters, windowStart, today);
  const built = buildRows(open, [...ghosts, ...real]);
  const rows = built.rows.map((r) => ({ ...r, dots: visibleDots(r.dots, showDetail) }));
  const insufficient = built.insufficient && showDetail;
  summary(open);
  legend();
  $("note").hidden = !insufficient;
  renderTimeline($("labels"), $("plot"), rows, {
    today, windowStart, windowEnd, describe,
    colourFor: (d) => colourFor(d, filters.fields),
    onOpen: openCard,
  });
}

function closeCard(): void { $("card").hidden = true; }
function openCard(d: Dot): void { renderCard($("card"), d, data.fields, data.institutions, closeCard); }

function renderMatches(): void {
  const box = $("matches");
  box.replaceChildren();
  ($("interest-clear") as HTMLButtonElement).hidden = !interest;
  if (interestState === "idle") return;
  const head = document.createElement("p");
  head.className = "matches-head";
  if (interestState !== "ready" || !scores) {
    head.textContent = resultsMessage({ state: interestState === "failed" ? "failed" : "loading", strong: 0, some: 0 });
    box.append(head);
    return;
  }
  const open = realDots(data.positions, filters, today).filter((d) => d.state === "open" && d.position);
  const scored = open.map((d) => ({ d, s: scores!.get(d.position!.id) ?? 0 })).sort((a, b) => b.s - a.s);
  const strong = scored.filter((x) => fitLabel(x.s) === "strong");
  const some = scored.filter((x) => fitLabel(x.s) === "some");
  const shown = strong.length ? [...strong, ...some].slice(0, 12) : scored.slice(0, 5);
  head.textContent = resultsMessage({ state: "ready", strong: strong.length, some: some.length });
  const list = document.createElement("ol");
  list.className = "matches";
  for (const { d, s } of shown) {
    const p = d.position!;
    const li = document.createElement("li");
    const t = document.createElement("button");
    t.type = "button";
    t.className = "match-title";
    t.textContent = p.title_en ?? p.title;
    t.addEventListener("click", () => openCard({ ...d, fit: fitLabel(s) }));
    const fit = document.createElement("span");
    fit.className = "fit";
    fit.textContent = `${fitLabel(s)} fit`;
    const title = document.createElement("div");
    title.append(t, fit);
    const meta = document.createElement("div");
    meta.className = "meta";
    const inst = data.institutions.find((i) => i.id === p.institution_id);
    meta.textContent = `${inst?.name ?? p.institution_name}, ${countryLabel(p.country)}`;
    const closes = document.createElement("div");
    closes.className = "closes";
    closes.textContent = p.deadline
      ? "Closes " + new Date(p.deadline + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "short", timeZone: "UTC" })
      : "No deadline given";
    li.append(title, meta, closes);
    list.append(li);
  }
  box.append(head, list);
}

async function runInterest(text: string): Promise<void> {
  interest = text.trim();
  ($("interest") as HTMLInputElement).value = interest;
  if (!interest) {
    interestState = "idle"; scores = null; interestFields = [];
    update({});
    renderMatches();
    return;
  }
  interestState = emb ? "loading" : "failed";
  renderMatches();
  if (!emb) return;
  try {
    const q = await embedQuery(interest);
    const ranked = rank(q, emb, data.positions.map((_, i) => i));
    scores = new Map(ranked.map(({ i, score }) => [data.positions[i].id, score]));
    const tops = Object.fromEntries(Object.entries(fieldVecs).filter(([id]) => !data.fields.find((f) => f.id === id)?.parent));
    interestFields = nearestFields(q, tops, 2);
    interestState = "ready";
  } catch {
    interestState = "failed"; scores = null; interestFields = [];
  }
  update({});
  renderMatches();
}

function update(next: Partial<Filters>): void {
  filters = { ...filters, ...next };
  const extra = new URLSearchParams();
  if (rowsMode === "country") extra.set("rows", "country");
  if (showDetail) extra.set("d", "1");
  history.replaceState(null, "", "?" + writeFilters(filters) + (extra.toString() ? "&" + extra.toString() : "") + interestHash(interest));
  syncControls();
  render();
}

function available(): string[] {
  return sortCountries([...new Set([...data.history.countries, ...data.positions.map((p) => p.country)])].filter(Boolean));
}

function syncControls(): void {
  document.querySelectorAll<HTMLInputElement>("#countries input").forEach((i) => { i.checked = filters.countries.includes(i.value); });
  $("countries-summary").textContent = filters.countries.length ? andList(sortCountries(filters.countries).map(countryLabel)) : "All countries";
  document.querySelectorAll<HTMLInputElement>("#fields input").forEach((i) => { i.checked = filters.fields.includes(i.value); });
  $("fields-summary").textContent = filters.fields.length
    ? andList(filters.fields.map((f) => data.fields.find((x) => x.id === f)?.label ?? f)) : "All fields";
  ($("year-from") as HTMLSelectElement).value = String(filters.years[0]);
  ($("year-to") as HTMLSelectElement).value = String(filters.years[1]);
  document.querySelectorAll<HTMLInputElement>("input[name=rows]").forEach((i) => { i.checked = i.value === rowsMode; });
  ($("detail") as HTMLInputElement).checked = showDetail;
}

function buildControls(): void {
  const box = $("fields");
  for (const top of data.fields.filter((f) => !f.parent)) {
    const group = document.createElement("div");
    group.className = "field-group";
    for (const f of [top, ...data.fields.filter((c) => c.parent === top.id)]) {
      const label = document.createElement("label");
      label.className = f.parent ? "field child" : "field";
      const input = document.createElement("input");
      input.type = "checkbox";
      input.value = f.id;
      input.addEventListener("change", () => update({
        fields: input.checked ? [...filters.fields, f.id] : filters.fields.filter((x) => x !== f.id),
      }));
      label.append(input, " " + f.label);
      group.append(label);
    }
    box.append(group);
  }
  $("clear-fields").addEventListener("click", () => update({ fields: [] }));
  const cbox = $("countries");
  for (const c of available()) {
    const label = document.createElement("label");
    label.className = "field";
    const input = document.createElement("input");
    input.type = "checkbox";
    input.value = c;
    input.addEventListener("change", () => update({
      countries: input.checked ? [...filters.countries, c] : filters.countries.filter((x) => x !== c),
    }));
    const note = document.createElement("span");
    note.className = "coverage";
    note.textContent = coverage(c);
    label.append(input, " " + countryLabel(c), note);
    cbox.append(label);
  }
  $("clear-countries").addEventListener("click", () => update({ countries: [] }));
  ($("add-link") as HTMLAnchorElement).href = issueLinks(REPO).add;

  for (const id of ["year-from", "year-to"]) {
    const s = $(id) as HTMLSelectElement;
    for (let y = data.history.years[0]; y <= data.history.years[1]; y++) s.add(new Option(String(y), String(y)));
    s.addEventListener("change", () => {
      const a = +($("year-from") as HTMLSelectElement).value, b = +($("year-to") as HTMLSelectElement).value;
      update({ years: [Math.min(a, b), Math.max(a, b)] });
    });
  }
  document.querySelectorAll<HTMLInputElement>("input[name=rows]").forEach((i) =>
    i.addEventListener("change", () => { rowsMode = i.value as typeof rowsMode; update({}); }));

  $("interest-form").addEventListener("submit", (e) => { e.preventDefault(); runInterest(($("interest") as HTMLInputElement).value); });
  $("interest-clear").addEventListener("click", () => runInterest(""));
  $("detail").addEventListener("change", (e) => { showDetail = (e.target as HTMLInputElement).checked; update({}); });

  const plot = $("plot");
  const smooth = !matchMedia("(prefers-reduced-motion: reduce)").matches;
  $("prev").addEventListener("click", () => plot.scrollBy({ left: -MONTH_PX, behavior: smooth ? "smooth" : "auto" }));
  $("next").addEventListener("click", () => plot.scrollBy({ left: MONTH_PX, behavior: smooth ? "smooth" : "auto" }));
  $("to-today").addEventListener("click", () => scrollToDate(plot, today, windowStart, smooth));
  plot.addEventListener("scroll", () => { $("labels").scrollTop = plot.scrollTop; });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeCard(); });
}

async function main(): Promise<void> {
  try {
    data = await loadData("./data");
  } catch {
    $("headline").textContent = "The position data didn't load. Reload the page to try again.";
    return;
  }
  const url = new URL(location.href);
  filters = parseFilters(url, data.history.years, today, data.fields.map((f) => f.id));
  rowsMode = url.searchParams.get("rows") === "country" ? "country" : "institution";
  showDetail = parseDetail(url);
  $("updated").textContent = new Date(data.generated + "T00:00:00Z")
    .toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
  $("since").textContent = String(data.history.years[0]);
  $("total").textContent = data.history.items.length.toLocaleString("en-GB");
  const [e, fv] = await Promise.all([
    fetch("./data/embeddings.bin").then((r) => (r.ok ? r.arrayBuffer() : null)).catch(() => null),
    fetch("./data/fields_emb.json").then((r) => (r.ok ? r.json() : null)).catch(() => null),
  ]);
  const parsed = e ? safeReadEmbeddings(e) : null;
  if (parsed && parsed.n === data.positions.length) emb = parsed;
  fieldVecs = fv?.fields ?? {};
  buildControls();
  syncControls();
  render();
  scrollToDate($("plot"), today, windowStart);
  const i = readInterestHash(location.hash);
  if (i) runInterest(i);
}

main();
