"""Positions people add through the GitHub issue form ("Add a PhD position").

A submission is published automatically when its link is on a university or
university hiring domain and it has a title and a deadline; otherwise a maintainer
adds the `approved` label. Three "Report a position" issues hide an entry.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from datetime import date
from urllib.parse import urlparse

import httpx

from radar.schema import Position

HEADINGS = {
    "Link to the ad": "link", "Title": "title", "University or institute": "university",
    "Country": "country", "Application deadline": "deadline", "Field (optional)": "field",
    "Ad text (optional)": "text", "Position id": "position", "What is wrong?": "reason",
}
COUNTRIES = {
    "sweden": "SE", "united kingdom": "GB", "uk": "GB", "england": "GB", "scotland": "GB", "wales": "GB",
    "united states": "US", "usa": "US", "us": "US", "norway": "NO", "denmark": "DK", "finland": "FI",
    "netherlands": "NL", "the netherlands": "NL", "germany": "DE", "france": "FR", "spain": "ES", "italy": "IT",
    "switzerland": "CH", "austria": "AT", "belgium": "BE", "ireland": "IE", "portugal": "PT", "poland": "PL",
    "czechia": "CZ", "czech republic": "CZ", "estonia": "EE", "iceland": "IS", "luxembourg": "LU", "greece": "GR",
}
ACADEMIC_SUFFIXES = (".edu", ".ac.uk", ".ac.at", ".ac.be", ".uni-", ".edu.au")
EMPTY = {"", "_No response_"}
REPORTS_TO_HIDE = 3


def parse_issue(body: str) -> dict:
    out: dict = {v: None for v in HEADINGS.values()}
    for m in re.finditer(r"^### (.+?)\s*\n(.*?)(?=^### |\Z)", body or "", re.S | re.M):
        key = HEADINGS.get(m.group(1).strip())
        if key:
            val = m.group(2).strip()
            out[key] = None if val in EMPTY else val
    if out["country"]:
        c = out["country"].strip()
        out["country"] = COUNTRIES.get(c.lower(), c.upper() if len(c) == 2 else c)
    if out["deadline"]:
        try:
            out["deadline"] = date.fromisoformat(out["deadline"]).isoformat() if re.fullmatch(r"\d{4}-\d{2}-\d{2}", out["deadline"]) else None
        except ValueError:
            out["deadline"] = None
    return out


def _host(url: str | None) -> str | None:
    if not url:
        return None
    u = urlparse(url.strip())
    return u.hostname.lower() if u.scheme in ("http", "https") and u.hostname else None


def auto_ok(s: dict, domains: set[str]) -> bool:
    host = _host(s.get("link"))
    if not host or not s.get("title") or not s.get("deadline"):
        return False
    return any(host == d or host.endswith("." + d) for d in domains) or host.endswith(ACADEMIC_SUFFIXES)


def submissions_to_positions(issues: list[dict], domains: set[str], reports: dict[str, int],
                             approved_snapshots: dict[str, str] | None = None) -> list[Position]:
    """approved_snapshots: issue number -> sha256 of the body when it was first published on
    the `approved` label. A later edit (e.g. swapping the link) unpublishes it."""
    snaps = approved_snapshots if approved_snapshots is not None else {}
    out = []
    for it in issues:
        labels = {l["name"] for l in it.get("labels", [])}
        if "position" not in labels or it.get("state") == "closed" and "approved" not in labels:
            continue
        s = parse_issue(it.get("body", ""))
        if not _host(s["link"]) or not s["title"]:
            continue
        if not auto_ok(s, domains):
            if "approved" not in labels:
                continue
            digest = hashlib.sha256((it.get("body") or "").encode()).hexdigest()
            if snaps.setdefault(str(it["number"]), digest) != digest:
                continue
        pid = f"user:{it['number']}"
        if reports.get(pid, 0) >= REPORTS_TO_HIDE:
            continue
        out.append(Position(
            id=pid, source="user", kind="ad", title=s["title"], institution_id=None,
            institution_name=s["university"] or "", country=s["country"] or "", fields=(),
            lang="en", posted=it["created_at"][:10], deadline=s["deadline"], url=s["link"],
            apply_url=s["link"], n_positions=1, snippet=(s["text"] or "")[:300], verified=False,
        ))
    return out


def count_reports(issues: list[dict]) -> dict[str, int]:
    """Reports per position id, one per GitHub account."""
    who: dict[str, set] = {}
    for it in issues:
        if "report" in {l["name"] for l in it.get("labels", [])}:
            pid = parse_issue(it.get("body", "")).get("position")
            if pid:
                who.setdefault(pid.strip(), set()).add((it.get("user") or {}).get("login") or it.get("number"))
    return {k: len(v) for k, v in who.items()}


class Submissions:
    """Reads the repo's issues through the public GitHub API (GITHUB_REPOSITORY, GITHUB_TOKEN)."""
    name = "submissions"

    def __init__(self, repo: str, token: str | None, domains: set[str], snapshots: Path | None = None):
        self.repo, self.token, self.domains, self.snapshots = repo, token, domains, snapshots

    def _issues(self, client: httpx.Client, label: str) -> list[dict]:
        headers = {"Accept": "application/vnd.github+json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        out, page = [], 1
        while True:
            r = client.get(f"https://api.github.com/repos/{self.repo}/issues",
                           params={"labels": label, "state": "all", "per_page": 100, "page": page}, headers=headers)
            r.raise_for_status()
            batch = [i for i in r.json() if "pull_request" not in i]
            out += batch
            if len(r.json()) < 100:
                return out
            page += 1

    def fetch(self, client: httpx.Client, today: date) -> list[Position]:
        reports = count_reports(self._issues(client, "report"))
        snaps = json.loads(self.snapshots.read_text()) if self.snapshots and self.snapshots.exists() else {}
        out = submissions_to_positions(self._issues(client, "position"), self.domains, reports, snaps)
        if self.snapshots:
            self.snapshots.parent.mkdir(parents=True, exist_ok=True)
            self.snapshots.write_text(json.dumps(snaps, indent=1, sort_keys=True))
        return out
