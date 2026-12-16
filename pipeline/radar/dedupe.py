"""One record per position: by id, then by (institution, title, deadline)."""
from __future__ import annotations

from typing import Iterable

from radar.schema import Position


def _better(a: Position, b: Position) -> Position:
    return b if (b.apply_url and not a.apply_url) else a


def dedupe(ps: Iterable[Position]) -> list[Position]:
    by_id: dict[str, Position] = {}
    for p in ps:
        by_id[p.id] = _better(by_id[p.id], p) if p.id in by_id else p
    by_key: dict[tuple, Position] = {}
    for p in by_id.values():
        # the opening of the ad text separates different projects that share a generic title;
        # the posting year keeps undated repeats from different years apart
        key = (p.institution_id or p.institution_name.casefold(), p.title.casefold().strip(), p.deadline,
               " ".join(p.snippet.split())[:100].casefold(), p.posted[:4] if not p.deadline else "")
        by_key[key] = _better(by_key[key], p) if key in by_key else p
    return list(by_key.values())
