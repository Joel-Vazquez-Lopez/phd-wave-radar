import { REPO, issueLinks, sourceName } from "./countries";
import { toDays } from "./dates";
import type { Dot, Field, Institution } from "./types";

const LANG_NAMES: Record<string, string> = { sv: "Swedish", de: "German", nl: "Dutch", da: "Danish", no: "Norwegian", fi: "Finnish" };

const fmt = (iso: string) =>
  new Date(iso + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls: string | null, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

export function statusText(state: string, deadline: string | null, _today?: string): string {
  if (state === "open") return deadline ? `Open until ${fmt(deadline)}` : "Open, no deadline given";
  if (state === "expected") return deadline ? `Expected around ${fmt(deadline)} (last year's date)` : "Expected";
  return deadline ? `Closed ${fmt(deadline)}` : "Closed";
}

export function renderCard(root: HTMLElement, d: Dot, fields: Field[], insts: Institution[], onClose: () => void): void {
  const p = d.position!;
  const inst = insts.find((i) => i.id === p.institution_id);
  const labels = p.fields.map((id) => fields.find((f) => f.id === id)?.label).filter(Boolean) as string[];
  root.replaceChildren();

  const close = el("button", "card-close", "Close");
  close.type = "button";
  close.addEventListener("click", onClose);

  const status = statusText(d.state, p.deadline);
  const facts = el("dl", "card-facts");
  const add = (k: string, v: string) => { facts.append(el("dt", null, k), el("dd", null, v)); };
  add("University", inst ? inst.name : p.institution_name);
  if (labels.length) add("Field", labels.join(", "));
  add("Posted", fmt(p.posted));
  if (p.deadline) add("Open for", `${toDays(p.deadline) - toDays(p.posted)} days`);
  if (p.n_positions > 1) add("Positions", String(p.n_positions));
  add("Found on", sourceName(p.source));
  if (p.kind === "program") add("Deadline", p.verified === false
    ? "Not yet confirmed for this year; last year's date shown"
    : "Confirmed on the admissions page");

  const actions = el("div", "card-actions");
  if (d.state === "open") {
    const a = el("a", "apply", "Apply");
    a.href = p.apply_url ?? p.url;
    a.target = "_blank";
    a.rel = "noopener";
    actions.append(a);
  }
  const orig = el("a", "original", "Read the original ad");
  orig.href = p.url;
  orig.target = "_blank";
  orig.rel = "noopener";
  actions.append(orig);
  const report = el("a", "original", "Report a problem");
  report.href = issueLinks(REPO, p.id).report;
  report.target = "_blank";
  report.rel = "noopener";
  actions.append(report);

  const translated = p.title_en && p.title_en !== p.title;
  const title = el("h2", "card-title", p.title_en || p.title);
  const lang = el("p", "muted", translated ? `Translated from ${LANG_NAMES[p.lang.split("+")[0]] ?? "the original language"}. Original title: ${p.title}` : "");
  if (d.fit) add("Fit", `${d.fit} fit with your interests`);
  root.append(close, el("p", `card-status card-status-${d.state}`, status), title, ...(translated ? [lang] : []),
              facts, (p.snippet_en || p.snippet) ? el("p", "card-snippet", p.snippet_en || p.snippet) : "", actions);
  root.hidden = false;
  close.focus();
}
