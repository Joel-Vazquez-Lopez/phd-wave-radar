"""Norway: NAV's public job-ad feed (pam-stilling-feed, arbeidsplassen.no).

Terms (https://arbeidsplassen.nav.no/vilkar-api, checked 2026-12-16): anyone may
republish the ads and use them for statistics; an ad must be removed when it becomes
inactive and updated when it changes, and "apply" must deep-link to the source.
So only ads that are ACTIVE at build time are returned, and the weekly build replaces
them all. NAV_FEED_TOKEN is the registered consumer token; without one the feed's
rotating public token is used.
"""
from __future__ import annotations

import html
import re
import time
from datetime import date, timedelta
from email.utils import format_datetime
from datetime import datetime, timezone

import httpx

from radar.extract.deadline import extract_deadline
from radar.extract.fields import classify_rules, pick
from radar.extract.language import detect_lang
from radar.institutions import InstitutionIndex
from radar.schema import Position

BASE = "https://pam-stilling-feed.nav.no"
PHD = re.compile(r"stipendiat|ph\.?\s?d|doktorgrad|doctoral", re.I)
NOT_PHD = re.compile(r"post-?do[ck]|professor|forsker\b|researcher|lektor", re.I)
LOOKBACK_DAYS = 118
MAX_PAGES = 2000


def _text(h: str) -> str:
    h = re.sub(r"<(br|/p|/li|/h\d)\s*/?>", "\n", h or "", flags=re.I)
    return re.sub(r"[ \t]+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


class NAV:
    name = "nav"

    def __init__(self, inst: InstitutionIndex, taxonomy: list[dict], token: str | None, sleep=time.sleep):
        self.inst, self.taxonomy, self.token, self.sleep = inst, taxonomy, token, sleep

    def _token(self, client: httpx.Client) -> str:
        if self.token:
            return self.token
        r = client.get(BASE + "/api/publicToken")
        r.raise_for_status()
        return re.search(r"eyJ[\w.-]+", r.text).group(0)

    def fetch(self, client: httpx.Client, today: date) -> list[Position]:
        headers = {"Authorization": f"Bearer {self._token(client)}", "Accept": "application/json"}
        since = datetime.combine(today - timedelta(days=LOOKBACK_DAYS), datetime.min.time(), timezone.utc)
        latest: dict[str, dict] = {}
        url, first = "/api/v1/feed", True
        for _ in range(MAX_PAGES):
            h = {**headers, "If-Modified-Since": format_datetime(since, usegmt=True)} if first else headers
            r = client.get(BASE + url, headers=h, timeout=60)
            r.raise_for_status()
            page = r.json()
            for it in page.get("items", []):
                latest[it["_feed_entry"]["uuid"]] = it  # the feed is in time order: last entry wins
            url, first = page.get("next_url"), False
            if not page.get("items") or not url:
                break
            self.sleep(0.2)
        out = []
        for uuid, it in latest.items():
            t = it["_feed_entry"].get("title") or it.get("title") or ""
            if it["_feed_entry"].get("status") != "ACTIVE" or not PHD.search(t) or NOT_PHD.search(t) and not re.search(r"stipendiat|ph\.?\s?d", t, re.I):
                continue
            r = client.get(BASE + it["url"], headers=headers, timeout=60)
            if r.status_code != 200:
                continue
            e = r.json()
            if e.get("status") != "ACTIVE" or not e.get("ad_content"):
                continue
            out.append(self._position(e["ad_content"]))
            self.sleep(0.2)
        return out

    def _position(self, ad: dict) -> Position:
        title = " ".join((ad.get("title") or "").split())
        text = _text(ad.get("description") or "")
        emp = ad.get("employer") or {}
        posted = (ad.get("published") or "")[:10]
        iid = self.inst.link(emp.get("name") or "", emp.get("orgnr"))
        apply = ad.get("applicationUrl") or ad.get("sourceurl")
        return Position(
            id=f"nav:{ad['uuid']}", source="nav", kind="ad", title=title, institution_id=iid,
            institution_name=(emp.get("name") or "").strip(), country="NO",
            fields=pick(classify_rules(title, text, self.taxonomy)), lang=detect_lang(title + " " + text),
            posted=posted, deadline=extract_deadline((ad.get("applicationDue") or "")[:10] or None, text, posted),
            url=ad.get("link") or "", apply_url=apply if apply and apply.startswith("http") else None,
            n_positions=int(ad.get("positioncount") or 1) if str(ad.get("positioncount") or "1").isdigit() else 1,
            snippet=text[:300],
        )
