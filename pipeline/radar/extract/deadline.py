"""Application deadline: the structured field if plausible, else from ad text.

Only dates shortly after a cue word ("senast", "deadline", ...) count, and a
deadline must fall within a year after the posting date.
"""
from __future__ import annotations

import re
from datetime import date, timedelta

MONTHS = {
    "januari": 1, "january": 1, "jan": 1, "februari": 2, "february": 2, "feb": 2,
    "mars": 3, "march": 3, "mar": 3, "april": 4, "apr": 4, "maj": 5, "may": 5,
    "juni": 6, "june": 6, "jun": 6, "juli": 7, "july": 7, "jul": 7,
    "augusti": 8, "august": 8, "aug": 8, "september": 9, "sep": 9, "sept": 9,
    "oktober": 10, "october": 10, "okt": 10, "oct": 10, "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}
CUE = re.compile(
    r"senast|sista ansökningsdag|sista dag|ansökningstid|deadline|last day|apply by|no later than|closing date",
    re.I,
)
MONTH_RE = "|".join(sorted(MONTHS, key=len, reverse=True))
PATTERNS = [
    ("iso", re.compile(r"(\d{4})-(\d{1,2})-(\d{1,2})")),
    ("dmy_name", re.compile(rf"(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+)?({MONTH_RE})\.?,?\s+(\d{{4}})", re.I)),
    ("mdy_name", re.compile(rf"({MONTH_RE})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(\d{{4}})", re.I)),
    ("dm_name", re.compile(rf"(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+)?({MONTH_RE})\b", re.I)),
    ("dm_slash", re.compile(r"\b(\d{1,2})/(\d{1,2})\b")),
]
WINDOW = 80
MAX_DAYS = 365


def _valid(d: date, posted: date) -> bool:
    return posted <= d <= posted + timedelta(days=MAX_DAYS)


def _no_year(day: int, month: int, posted: date) -> date | None:
    for year in (posted.year, posted.year + 1):
        try:
            d = date(year, month, day)
        except ValueError:
            return None
        if d >= posted:
            return d
    return None


def _parse(kind: str, m: re.Match, posted: date) -> date | None:
    g = m.groups()
    try:
        if kind == "iso":
            return date(int(g[0]), int(g[1]), int(g[2]))
        if kind == "dmy_name":
            return date(int(g[2]), MONTHS[g[1].lower()], int(g[0]))
        if kind == "mdy_name":
            return date(int(g[2]), MONTHS[g[0].lower()], int(g[1]))
        if kind == "dm_name":
            return _no_year(int(g[0]), MONTHS[g[1].lower()], posted)
        if kind == "dm_slash":
            return _no_year(int(g[0]), int(g[1]), posted)
    except ValueError:
        return None
    return None


def _from_text(text: str, posted: date) -> date | None:
    for cue in CUE.finditer(text):
        window = text[cue.end(): cue.end() + WINDOW]
        found = []
        for prio, (kind, pat) in enumerate(PATTERNS):
            for m in pat.finditer(window):
                d = _parse(kind, m, posted)
                if d:
                    found.append((m.start(), prio, d))
        if found:
            # earliest mention wins; at the same spot a full date beats a partial one
            d = min(found)[2]
            if _valid(d, posted):
                return d
    return None


def extract_deadline(structured: str | None, text: str, posted: str) -> str | None:
    p = date.fromisoformat(posted[:10])
    if structured:
        try:
            d = date.fromisoformat(structured[:10])
            if _valid(d, p):
                return d.isoformat()
        except ValueError:
            pass
    d = _from_text(text or "", p)
    return d.isoformat() if d else None
