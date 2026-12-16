"""Doktorand ads from JobTech (Arbetsförmedlingen open data).

Historical: one request window per calendar month. Live: the current
JobSearch index. Raw hit dicts are returned unchanged.
"""
from __future__ import annotations

import calendar
import os
import time
from datetime import date

import httpx

DOKTORAND = "Pgpp_B8P_wot"
HISTORICAL_URL = "https://historical.api.jobtechdev.se/search"
LIVE_URL = "https://jobsearch.api.jobtechdev.se/search"
PAGE = 100
BACKOFF = (2, 4, 8)
SLEEP = time.sleep  # swapped out in tests
HEADERS = {
    "accept": "application/json",
    "User-Agent": "phd-wave-radar " + os.environ.get("RADAR_CONTACT_URL", "(open-source research tool)"),
}


def months(start: date, end: date) -> list[tuple[int, int]]:
    out, y, m = [], start.year, start.month
    while (y, m) <= (end.year, end.month):
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def _get(client: httpx.Client, url: str, params: dict) -> dict:
    for i, wait in enumerate((*BACKOFF, None)):
        try:
            r = client.get(url, params=params, headers=HEADERS)
            if r.status_code < 500:
                r.raise_for_status()
                return r.json()
        except (httpx.TimeoutException, httpx.TransportError):
            if wait is None:
                raise
        if wait is None:
            r.raise_for_status()
        SLEEP(wait)
    raise RuntimeError("unreachable")


def _paged(client: httpx.Client, url: str, params: dict) -> list[dict]:
    hits, offset = [], 0
    while True:
        data = _get(client, url, {**params, "limit": PAGE, "offset": offset})
        hits.extend(data["hits"])
        offset += PAGE
        if offset >= data["total"]["value"] or not data["hits"]:
            return hits
        SLEEP(0.5)


def fetch_historical(year: int, month: int, client: httpx.Client) -> list[dict]:
    last = calendar.monthrange(year, month)[1]
    return _paged(client, HISTORICAL_URL, {
        "occupation-name": DOKTORAND,
        "historical-from": f"{year:04d}-{month:02d}-01T00:00:00",
        "historical-to": f"{year:04d}-{month:02d}-{last:02d}T23:59:59",
    })


def fetch_live(client: httpx.Client) -> list[dict]:
    return _paged(client, LIVE_URL, {"occupation-name": DOKTORAND})


def cached_month(year: int, month: int, client: httpx.Client, cache_dir, refresh: bool) -> list[dict]:
    """fetch_historical with an on-disk JSON cache per month."""
    import json
    from pathlib import Path

    path = Path(cache_dir) / f"{year:04d}-{month:02d}.json"
    if path.exists() and not refresh:
        return json.loads(path.read_text())
    hits = fetch_historical(year, month, client)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(hits, ensure_ascii=False))
    return hits
