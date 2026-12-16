"""Rules classifier: sv/en keyword stems from fields.yaml."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

TITLE_W, TEXT_W, TEXT_CHARS = 3, 1, 1500
SECOND_RATIO = 0.8


@dataclass
class FieldScores:
    scores: dict[str, float]
    taxonomy: list[dict]


def load_taxonomy(path: Path) -> list[dict]:
    tax = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    for f in tax:
        kws = sorted({k.lower() for lang in ("sv", "en") for k in f["keywords"].get(lang, [])})
        f["_re"] = [re.compile(r"\b" + re.escape(k.lower()), re.I) for k in kws]
    return tax


def _hits(rxs: list[re.Pattern], text: str) -> int:
    """Number of distinct keywords present (overlaps allowed, so "fysikalisk kemi" also counts "kemi")."""
    return sum(1 for rx in rxs if rx.search(text))


def classify_rules(title: str, text: str, taxonomy: list[dict]) -> FieldScores:
    head = (text or "")[:TEXT_CHARS]
    own = {f["id"]: TITLE_W * _hits(f["_re"], title or "") + TEXT_W * _hits(f["_re"], head) for f in taxonomy}
    scores = dict(own)
    for f in taxonomy:  # a parent is at least as strong as its best child
        if f["parent"]:
            scores[f["parent"]] = max(scores[f["parent"]], own[f["id"]])
    return FieldScores(scores, taxonomy)


def pick(fs: FieldScores, min_score: float = 2.0) -> tuple[str, ...]:
    tops = [f["id"] for f in fs.taxonomy if not f["parent"]]
    ranked = sorted(tops, key=lambda i: (-fs.scores[i], tops.index(i)))
    best = ranked[0]
    if fs.scores[best] < min_score:
        return ()
    chosen = [best]
    if len(ranked) > 1 and fs.scores[ranked[1]] >= max(min_score, SECOND_RATIO * fs.scores[best]):
        chosen.append(ranked[1])
    out = []
    for top in chosen:
        out.append(top)
        out += [f["id"] for f in fs.taxonomy if f["parent"] == top and fs.scores[f["id"]] >= min_score]
    return tuple(out)
