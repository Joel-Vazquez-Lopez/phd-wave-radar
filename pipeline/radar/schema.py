"""The one record type every source is normalized into."""
from __future__ import annotations

from dataclasses import asdict, dataclass

SNIPPET_MAX = 300


@dataclass(frozen=True)
class Position:
    id: str
    source: str
    kind: str  # "ad" | "program" | "professor"
    title: str
    institution_id: str | None
    institution_name: str
    country: str  # ISO 3166 alpha-2
    fields: tuple[str, ...]
    lang: str  # "sv" | "en" | "sv+en"
    posted: str  # YYYY-MM-DD
    deadline: str | None  # YYYY-MM-DD
    url: str
    apply_url: str | None
    n_positions: int
    snippet: str
    title_en: str = ""      # English title (machine-translated when lang is not English)
    snippet_en: str = ""
    verified: bool = True   # False: user submission, or a program deadline not checked this cycle

    def __post_init__(self):
        if not self.title_en:
            object.__setattr__(self, "title_en", self.title)
        if not self.snippet_en:
            object.__setattr__(self, "snippet_en", self.snippet)


def _truncate(text: str) -> str:
    if len(text) <= SNIPPET_MAX:
        return text
    return text[: SNIPPET_MAX - 1].rstrip() + "…"


def to_json(p: Position) -> dict:
    d = asdict(p)
    d["fields"] = list(p.fields)
    d["snippet"] = _truncate(p.snippet)
    d["snippet_en"] = _truncate(p.snippet_en)
    return d


def from_json(d: dict) -> Position:
    return Position(**{**d, "fields": tuple(d["fields"])})
