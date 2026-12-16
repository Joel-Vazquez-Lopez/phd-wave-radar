import json
from datetime import date
from pathlib import Path

import httpx

from radar.sources import jobtech
from radar.sources.jobtech import fetch_historical, fetch_live, months

FIX = Path(__file__).parent / "fixtures"


def paged_transport(seen):
    pages = [json.loads((FIX / f"jobtech_page{i}.json").read_text()) for i in (1, 2)]

    def handler(request):
        seen.append(request)
        off = int(request.url.params.get("offset", "0"))
        return httpx.Response(200, json=pages[0] if off == 0 else pages[1])
    return httpx.MockTransport(handler)


def setup_function():
    jobtech.SLEEP = lambda s: None


def test_pages_until_total():
    seen = []
    hits = fetch_historical(2016, 3, httpx.Client(transport=paged_transport(seen)))
    assert len(hits) == 3
    assert seen[1].url.params["offset"] == "100"
    assert len(seen) == 2


def test_month_window_params():
    seen = []
    fetch_historical(2016, 2, httpx.Client(transport=paged_transport(seen)))
    p = seen[0].url.params
    assert p["historical-from"] == "2016-02-01T00:00:00"
    assert p["historical-to"] == "2016-02-29T23:59:59"
    assert p["occupation-name"] == "Pgpp_B8P_wot"
    assert seen[0].url.host == "historical.api.jobtechdev.se"


def test_live_uses_jobsearch_host():
    seen = []
    hits = fetch_live(httpx.Client(transport=paged_transport(seen)))
    assert len(hits) == 3
    assert seen[0].url.host == "jobsearch.api.jobtechdev.se"


def test_months_inclusive():
    assert months(date(2025, 11, 5), date(2026, 1, 1)) == [(2025, 11), (2025, 12), (2026, 1)]


def test_retries_on_503():
    calls = []
    page = json.loads((FIX / "jobtech_page1.json").read_text())
    page["total"]["value"] = 2

    def handler(request):
        calls.append(1)
        return httpx.Response(503) if len(calls) == 1 else httpx.Response(200, json=page)
    hits = fetch_historical(2016, 3, httpx.Client(transport=httpx.MockTransport(handler)))
    assert len(hits) == 2 and len(calls) == 2


def test_cached_month_reads_cache_without_network(tmp_path):
    (tmp_path / "2016-03.json").write_text('[{"id": "x"}]')

    def boom(request):
        raise AssertionError("network used")
    hits = jobtech.cached_month(2016, 3, httpx.Client(transport=httpx.MockTransport(boom)), tmp_path, refresh=False)
    assert hits == [{"id": "x"}]


def test_cached_month_writes_cache(tmp_path):
    seen = []
    hits = jobtech.cached_month(2016, 3, httpx.Client(transport=paged_transport(seen)), tmp_path, refresh=False)
    assert len(hits) == 3 and (tmp_path / "2016-03.json").exists()
