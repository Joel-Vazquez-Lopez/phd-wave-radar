"""Link a raw employer (name, orgnr) to a canonical institution id."""
from __future__ import annotations

import csv
from pathlib import Path


def _norm(s: str) -> str:
    return " ".join(s.lower().replace("–", "-").split())


class InstitutionIndex:
    def __init__(self, rows: list[dict]):
        self.rows = rows
        self.by_orgnr = {r["orgnr"]: r["id"] for r in rows if r["orgnr"]}
        self.by_name: dict[str, str] = {}
        for r in rows:
            names = [r["name"], r["short"], *[a for a in r["aliases"].split("|") if a]]
            for n in names:
                self.by_name[_norm(n)] = r["id"]

    @classmethod
    def load(cls, path: Path) -> "InstitutionIndex":
        with open(path, newline="", encoding="utf-8") as f:
            return cls(list(csv.DictReader(f)))

    def link(self, name: str, orgnr: str | None) -> str | None:
        if orgnr and orgnr.replace("-", "") in self.by_orgnr:
            return self.by_orgnr[orgnr.replace("-", "")]
        full = _norm(name or "")
        prefix = _norm(full.split(",")[0])
        for key in (full, prefix):
            if key in self.by_name:
                return self.by_name[key]
        # longest known name that the employer string starts with
        best = None
        for key, iid in self.by_name.items():
            if len(key) >= 3 and (prefix.startswith(key + " ") or prefix == key):
                if best is None or len(key) > len(best[0]):
                    best = (key, iid)
        return best[1] if best else None

    def get(self, iid: str) -> dict | None:
        return next((r for r in self.rows if r["id"] == iid), None)
