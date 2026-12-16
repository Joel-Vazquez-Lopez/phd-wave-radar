"""Fetch → normalize → dedupe → write the dataset and the site's data files.

  python -m radar.build --from 2016-01 --to 2026-12 --live
"""
from __future__ import annotations

import argparse
import re
import json
from datetime import date, timedelta
from pathlib import Path

import httpx

from radar.dedupe import dedupe
from radar.extract.fields import load_taxonomy
from radar.institutions import InstitutionIndex
from radar.normalize import normalize
from radar.schema import Position, to_json
from radar.sources import jobtech

ROOT = Path(__file__).resolve().parents[2]
RECENT_DAYS = 548  # ~18 months of full records for the site
REFRESH_MONTHS = 2


PHD_RE = re.compile(r"ph\.?d|doktorand|doctoral|forskarutbild|forskarstuderande|licentiat", re.I)
OTHER_RE = re.compile(r"post-?do[ck]|lektor|forskare|researcher|analytiker|adjunkt|professor|ingenjör|engineer", re.I)


def is_phd(title: str) -> bool:
    """JobTech's doktorand tag also catches some postdoc/lecturer ads; drop those."""
    return bool(PHD_RE.search(title)) or not OTHER_RE.search(title)


def default_sources(root: Path, inst=None, taxonomy=None) -> list:
    from radar.sources.us_programs import USPrograms

    import os

    from radar.sources.submissions import Submissions

    from radar.sources.nav import NAV

    srcs = []
    if inst is not None and os.environ.get("RADAR_NAV", "1") != "0":
        srcs.append(NAV(inst, taxonomy, token=os.environ.get("NAV_FEED_TOKEN")))
    if (root / "data/reference/us_programs.csv").exists():
        srcs.append(USPrograms(root / "data/reference/us_programs.csv"))
    repo = os.environ.get("RADAR_REPO") or os.environ.get("GITHUB_REPOSITORY")
    if repo:
        doms = root / "data/reference/academic_domains.txt"
        domains = {l.strip() for l in doms.read_text().splitlines() if l.strip() and not l.startswith("#")} if doms.exists() else set()
        srcs.append(Submissions(repo, os.environ.get("GITHUB_TOKEN"), domains,
                                root / "data/processed/approved_submissions.json"))
    return srcs


def extra_sources(root: Path, inst=None, taxonomy=None) -> list:
    """Sources besides JobTech. Replaced in tests."""
    return default_sources(root, inst, taxonomy)


def _ym(s: str) -> date:
    y, m = s.split("-")
    return date(int(y), int(m), 1)


def _when(p: Position) -> str:
    return p.deadline or p.posted


def _valid(s: str | None) -> bool:
    try:
        date.fromisoformat(s or "")
        return True
    except ValueError:
        return False


def _dates_ok(p: Position) -> bool:
    """A position from any source with an unreadable date is skipped, never allowed to stop the build."""
    ok = _valid(p.posted) and (p.deadline is None or _valid(p.deadline))
    if not ok:
        print(f"skipped {p.id}: bad date (posted={p.posted!r}, deadline={p.deadline!r})")
    return ok


def _history(ps: list[Position], fields: list[dict], insts: list[dict]) -> dict:
    fidx = {f["id"]: i for i, f in enumerate(fields)}
    iidx = {r["id"]: i for i, r in enumerate(insts)}
    countries = sorted({p.country for p in ps}, key=lambda c: (c != "SE", c))
    cidx = {c: i for i, c in enumerate(countries)}
    rows = []
    for p in ps:
        d = date.fromisoformat(_when(p))
        lead = (d - date.fromisoformat(p.posted)).days if p.deadline else -1
        rows.append([d.timetuple().tm_yday, d.year, iidx.get(p.institution_id, -1),
                     [fidx[f] for f in p.fields], cidx[p.country], int(bool(p.deadline)), lead])
    years = [min(r[1] for r in rows), max(r[1] for r in rows)] if rows else []
    return {"years": years, "rows": rows, "countries": countries}


def main(argv: list[str] | None = None, client: httpx.Client | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="start", required=True)
    ap.add_argument("--to", dest="end", required=True)
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--out-root", default=str(ROOT))
    ap.add_argument("--cache", default=str(ROOT / "pipeline" / ".cache" / "jobtech"))
    ap.add_argument("--no-embed", action="store_true")
    ap.add_argument("--no-translate", action="store_true")
    a = ap.parse_args(argv)

    root, today = Path(a.out_root), date.fromisoformat(a.today)
    client = client or httpx.Client(timeout=60)
    taxonomy = load_taxonomy(root / "data/reference/fields.yaml")
    inst = InstitutionIndex.load(root / "data/reference/institutions_se.csv")

    refresh_from = (today.replace(day=1) - timedelta(days=31 * (REFRESH_MONTHS - 1))).replace(day=1)
    hits = []
    for y, m in jobtech.months(_ym(a.start), _ym(a.end)):
        if date(y, m, 1) > today:
            continue
        hits += jobtech.cached_month(y, m, client, a.cache, refresh=date(y, m, 1) >= refresh_from)
    if a.live:
        hits += jobtech.fetch_live(client)

    ps = [p for p in (normalize(h, inst, taxonomy) for h in hits if h.get("publication_date")) if is_phd(p.title)]
    for src in extra_sources(root, inst, taxonomy):
        try:
            got = src.fetch(client, today)
            print(f"{src.name}: {len(got)} positions")
            ps += got
        except Exception as e:  # one broken source must not stop the weekly update
            print(f"{src.name}: skipped ({type(e).__name__}: {e})")
    ps = [p for p in dedupe(ps) if _dates_ok(p)]
    missing = [i for i, p in enumerate(ps) if not p.fields]
    if missing and not a.no_embed:
        from dataclasses import replace

        from radar.extract.fields_embed import EmbedClassifier

        clf = EmbedClassifier(taxonomy)
        labels = clf.classify_many([(ps[i].title, ps[i].snippet) for i in missing])
        for i, lab in zip(missing, labels):
            ps[i] = replace(ps[i], fields=lab)
    if not a.no_translate:
        from radar.translate import Translator

        ps = Translator(root / "data/processed/translations.jsonl").translate(ps)
    ps.sort(key=lambda p: (p.posted, p.id))

    fields = [{"id": f["id"], "label": f["label"], "parent": f["parent"]} for f in taxonomy]
    insts = [{"id": r["id"], "name": r["name"], "short": r["short"], "country": r["country"]} for r in inst.rows]
    cutoff = (today - timedelta(days=RECENT_DAYS)).isoformat()

    out = root / "site/public/data"
    out.mkdir(parents=True, exist_ok=True)
    recent = [p for p in ps if _when(p) >= cutoff]
    (out / "positions.json").write_text(json.dumps({
        "generated": today.isoformat(), "fields": fields, "institutions": insts,
        "positions": [to_json(p) for p in recent],
    }, ensure_ascii=False, separators=(",", ":")))
    if not a.no_embed:
        from radar.embed import load_model, write_embeddings, write_field_embeddings

        model = load_model()
        write_embeddings(recent, out / "embeddings.bin", model)
        write_field_embeddings(taxonomy, out / "fields_emb.json", model)
    (out / "history.json").write_text(json.dumps(_history(ps, fields, insts), separators=(",", ":")))
    ds = root / "data/processed"
    ds.mkdir(parents=True, exist_ok=True)
    (ds / "positions.jsonl").write_text("".join(json.dumps(to_json(p), ensure_ascii=False) + "\n" for p in ps))

    nofield = sum(not p.fields for p in ps)
    nodl = sum(not p.deadline for p in ps)
    print(f"{len(ps)} positions · no field {nofield / max(len(ps), 1):.1%} · no deadline {nodl / max(len(ps), 1):.1%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
