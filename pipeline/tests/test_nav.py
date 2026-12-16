import json
from datetime import date
from pathlib import Path

import httpx

from radar.extract.fields import load_taxonomy
from radar.institutions import InstitutionIndex
from radar.sources import nav

ROOT = Path(__file__).resolve().parents[2]
ENTRY = json.loads((Path(__file__).parent / "fixtures/nav_entry.json").read_text())
UUID = ENTRY["uuid"]


def item(uuid, title, status, modified="2026-12-07T01:00:00+01:00"):
    return {"id": uuid, "url": f"/api/v1/feedentry/{uuid}", "title": title, "date_modified": modified,
            "_feed_entry": {"uuid": uuid, "status": status, "title": title, "businessName": "X"}}


def handler(seen):
    def h(req: httpx.Request):
        seen.append(req)
        p = req.url.path
        if p == "/api/publicToken":
            return httpx.Response(200, text="Current public token:\neyJpublic.token.x\n")
        if p == "/api/v1/feed":
            return httpx.Response(200, json={"items": [
                item(UUID, "PhD Fellow in Arctic Microbial Ecology", "ACTIVE"),
                item("gone", "Ph.d.-stipendiat i historie", "ACTIVE"),
                item("gone", "Ph.d.-stipendiat i historie", "INACTIVE", "2026-12-08T00:00:00+01:00"),
                item("cook", "Kokk", "ACTIVE"),
            ], "next_url": "/api/v1/feed/p2", "next_id": "p2"})
        if p == "/api/v1/feed/p2":
            return httpx.Response(200, json={"items": [], "next_url": None, "next_id": None})
        if p == f"/api/v1/feedentry/{UUID}":
            return httpx.Response(200, json=ENTRY)
        return httpx.Response(404)
    return h


def test_active_phd_ads_only():
    seen = []
    client = httpx.Client(transport=httpx.MockTransport(handler(seen)))
    tax = load_taxonomy(ROOT / "data/reference/fields.yaml")
    inst = InstitutionIndex.load(ROOT / "data/reference/institutions_se.csv")
    ps = nav.NAV(inst, tax, token=None, sleep=lambda s: None).fetch(client, date(2026, 12, 16))
    assert [p.id for p in ps] == [f"nav:{UUID}"]
    p = ps[0]
    assert (p.country, p.posted, p.deadline, p.source, p.lang) == ("NO", "2026-12-04", "2027-01-03", "nav", "en")
    assert p.apply_url == "https://jobseeker.jobbnorge.no/apply/311700"
    assert p.url == "https://arbeidsplassen.nav.no/stillinger/stilling/" + UUID
    assert p.institution_name == "UiT The Arctic University of Norway"
    assert "<p>" not in p.snippet and p.snippet.startswith("We seek")
    feed = [r for r in seen if r.url.path == "/api/v1/feed"][0]
    assert feed.headers["Authorization"] == "Bearer eyJpublic.token.x"
    assert feed.headers["If-Modified-Since"] == "Thu, 20 Aug 2026 00:00:00 GMT"


def test_private_token_preferred():
    seen = []
    client = httpx.Client(transport=httpx.MockTransport(handler(seen)))
    tax = load_taxonomy(ROOT / "data/reference/fields.yaml")
    inst = InstitutionIndex.load(ROOT / "data/reference/institutions_se.csv")
    nav.NAV(inst, tax, token="mine", sleep=lambda s: None).fetch(client, date(2026, 12, 16))
    assert not any(r.url.path == "/api/publicToken" for r in seen)
    assert seen[0].headers["Authorization"] == "Bearer mine"
