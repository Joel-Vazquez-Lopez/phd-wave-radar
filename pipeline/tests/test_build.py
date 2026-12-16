import json
from pathlib import Path

import httpx

from radar import build
from radar.sources import jobtech

FIX = Path(__file__).parent / "fixtures"
ROOT = Path(__file__).parents[2]


def client():
    pages = [json.loads((FIX / f"jobtech_page{i}.json").read_text()) for i in (1, 2)]

    def handler(request):
        off = int(request.url.params.get("offset", "0"))
        return httpx.Response(200, json=pages[0] if off == 0 else pages[1])
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_build_writes_outputs(tmp_path):
    jobtech.SLEEP = lambda s: None
    (tmp_path / "data/reference").mkdir(parents=True)
    for f in ("fields.yaml", "institutions_se.csv"):
        (tmp_path / "data/reference" / f).write_text((ROOT / "data/reference" / f).read_text())
    rc = build.main(["--from", "2016-03", "--to", "2016-03", "--live", "--today", "2016-04-01",
                     "--out-root", str(tmp_path), "--cache", str(tmp_path / "cache"), "--no-embed", "--no-translate"],
                    client=client())
    assert rc == 0
    pos = json.loads((tmp_path / "site/public/data/positions.json").read_text())
    hist = json.loads((tmp_path / "site/public/data/history.json").read_text())
    lines = (tmp_path / "data/processed/positions.jsonl").read_text().splitlines()
    assert len(lines) == 3  # live + historical overlap deduped
    assert pos["generated"] == "2016-04-01" and len(pos["positions"]) == 3
    assert {f["id"] for f in pos["fields"]} >= {"chemistry", "nlp"}
    assert all(len(r) == 7 for r in hist["rows"]) and hist["countries"] == ["SE"]
    assert hist["years"] == [2016, 2016]


def test_is_phd_filters_other_roles():
    assert build.is_phd("Doktorand i kemi")
    assert build.is_phd("Two PhD positions")
    assert build.is_phd("Forskarutbildning mot lic för verksamma lärare")
    assert not build.is_phd("PostDoc position in AM alloy performance")
    assert not build.is_phd("Lektor till Akalla Grundskola")
    assert not build.is_phd("Forskare eller senior analytiker inom strategisk cyber")


def test_is_phd_drops_swedish_postdoc():
    assert not build.is_phd("POSTDOKTOR I CIVILRÄTT")
    assert not build.is_phd("Postdoktor i fysik")


def test_build_skips_failing_source(tmp_path, monkeypatch):
    jobtech.SLEEP = lambda s: None
    (tmp_path / "data/reference").mkdir(parents=True)
    for f in ("fields.yaml", "institutions_se.csv", "us_programs.csv"):
        (tmp_path / "data/reference" / f).write_text((ROOT / "data/reference" / f).read_text())

    class Boom:
        name = "boom"

        def fetch(self, client, today):
            raise RuntimeError("site down")
    monkeypatch.setattr(build, "extra_sources", lambda root, inst=None, tax=None: [Boom(), *build.default_sources(root)])
    rc = build.main(["--from", "2016-03", "--to", "2016-03", "--today", "2026-12-01", "--out-root", str(tmp_path),
                     "--cache", str(tmp_path / "cache"), "--no-embed", "--no-translate"], client=client())
    assert rc == 0
    pos = json.loads((tmp_path / "site/public/data/positions.json").read_text())
    assert any(p["kind"] == "program" and p["country"] == "US" for p in pos["positions"])


def test_build_survives_position_with_bad_dates(tmp_path, monkeypatch):
    from radar.schema import Position
    jobtech.SLEEP = lambda s: None
    (tmp_path / "data/reference").mkdir(parents=True)
    for f in ("fields.yaml", "institutions_se.csv"):
        (tmp_path / "data/reference" / f).write_text((ROOT / "data/reference" / f).read_text())
    bad = Position(id="user:9", source="user", kind="ad", title="PhD x", institution_id=None, institution_name="U",
                   country="US", fields=(), lang="en", posted="", deadline="2027-02-30", url="https://x.edu",
                   apply_url=None, n_positions=1, snippet="")

    class Bad:
        name = "bad"

        def fetch(self, client, today):
            return [bad]
    monkeypatch.setattr(build, "extra_sources", lambda root, inst=None, tax=None: [Bad()])
    rc = build.main(["--from", "2016-03", "--to", "2016-03", "--today", "2026-12-01", "--out-root", str(tmp_path),
                     "--cache", str(tmp_path / "cache"), "--no-embed", "--no-translate"], client=client())
    assert rc == 0
