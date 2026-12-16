"""Every source turns its data into Positions."""
from __future__ import annotations

from datetime import date
from typing import Protocol

import httpx

from radar.schema import Position

CHILD_PARENT = {"nlp": "cs-ai", "speech": "cs-ai", "vision": "cs-ai", "ml": "cs-ai",
                "comp-ling": "language", "linguistics": "language"}


def with_parent(field: str) -> tuple[str, ...]:
    return (CHILD_PARENT[field], field) if field in CHILD_PARENT else (field,)


class Source(Protocol):
    name: str

    def fetch(self, client: httpx.Client, today: date) -> list[Position]: ...
