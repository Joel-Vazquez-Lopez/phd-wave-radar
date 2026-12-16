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


def test_same_title_different_project_kept():
    a = make(id="jobtech:1", snippet="Projektet handlar om betande fåglar och deras födosök i jordbrukslandskapet.")
    b = make(id="jobtech:2", snippet="Projektet handlar om spridningsmönster hos invasiva arter i Östersjön och dess kuster.")
    assert len(dedupe([a, b])) == 2


def test_no_deadline_same_title_different_years_kept():
    a = make(id="jobtech:1", deadline=None, posted="2018-03-01")
    b = make(id="jobtech:2", deadline=None, posted="2021-03-01")
    assert len(dedupe([a, b])) == 2
