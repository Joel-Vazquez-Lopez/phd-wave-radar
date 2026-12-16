from radar.dedupe import dedupe
from tests.test_schema import make


def test_same_id_kept_once():
    assert len(dedupe([make(), make()])) == 1


def test_same_ad_different_ids_prefers_apply_url():
    a = make(id="jobtech:1", title="Doktorand i kemi ")
    b = make(id="jobtech:2", title="doktorand i KEMI", apply_url="https://apply.example")
    out = dedupe([a, b])
    assert len(out) == 1 and out[0].apply_url == "https://apply.example"


def test_different_deadline_kept():
    assert len(dedupe([make(id="jobtech:1"), make(id="jobtech:2", deadline="2016-05-01")])) == 2
