"""US PhD program deadlines from a hand-checked list (data/reference/us_programs.csv).

US programs don't post job ads; they take applications once a year. Each row was read
on the department's admissions page (source_url, checked_on). A program's deadline is
"verified" only when it was checked for the cycle shown; otherwise the site treats it
as expected ("last year: Dec 15"), never as an announced deadline.
"""
from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

import httpx

from radar.schema import Position
from radar.sources.base import with_parent

OPENS_MD = "09-01"


def _deadline(md: str, cycle: int) -> date:
    m, d = (int(x) for x in md.split("-"))
    # autumn/winter deadlines fall in the year before the intake year
    y = cycle - 1 if m >= 9 else cycle
    if (m, d) == (2, 29) and not (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)):
        d = 28
    return date(y, m, d)


def program_positions(rows: list[dict], today: date) -> list[Position]:
    out = []
    for r in rows:
        cycle = today.year if _deadline(r["deadline_md"], today.year) >= today else today.year + 1
        while _deadline(r["deadline_md"], cycle) < today:
            cycle += 1
        dl = _deadline(r["deadline_md"], cycle)
        out.append(Position(
            id=f"program:{r['id']}:{cycle}", source="us_programs", kind="program",
            title=r["program"], institution_id=None, institution_name=r["university"], country="US",
            fields=with_parent(r["field"]), lang="en", posted=f"{dl.year if dl.month >= 9 else dl.year - 1}-{OPENS_MD}",
            deadline=dl.isoformat(), url=r["source_url"], apply_url=r["source_url"], n_positions=1,
            snippet=f"Application deadline for autumn {cycle} entry, read on the department's admissions page on {r['checked_on']}.",
            verified=int(r["checked_cycle"]) == cycle,
        ))
    return out


class USPrograms:
    name = "us_programs"

    def __init__(self, path: Path):
        self.path = Path(path)

    def fetch(self, client: httpx.Client, today: date) -> list[Position]:
        with open(self.path, newline="", encoding="utf-8") as f:
            return program_positions(list(csv.DictReader(f)), today)
