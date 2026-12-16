from radar.schema import Position, to_json, from_json


def make(**kw):
    base = dict(id="jobtech:abc", source="jobtech", kind="ad", title="Doktorand i kemi",
                institution_id="lu", institution_name="Lunds universitet", country="SE",
                fields=("chemistry",), lang="sv", posted="2016-03-31", deadline="2016-04-21",
                url="https://example.org/ad", apply_url=None, n_positions=1, snippet="kort text")
    base.update(kw)
    return Position(**base)


def test_roundtrip():
    p = make()
    d = to_json(p)
    assert isinstance(d["fields"], list)
    assert from_json(d) == p


def test_snippet_truncated():
    d = to_json(make(snippet="x" * 500))
    assert len(d["snippet"]) <= 300
    assert d["snippet"].endswith("…")


def test_old_json_without_v2_fields_loads():
    d = to_json(make())
    for k in ("title_en", "snippet_en", "verified"):
        d.pop(k, None)
    p = from_json(d)
    assert p.title_en == p.title and p.snippet_en == p.snippet and p.verified is True
