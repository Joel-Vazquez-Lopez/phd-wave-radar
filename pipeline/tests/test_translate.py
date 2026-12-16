import pytest

from radar.translate import Translator
from tests.test_schema import make


class FakeModels:
    def __init__(self):
        self.calls = []

    def __call__(self, lang, texts):
        self.calls.append((lang, list(texts)))
        return [f"EN({t})" for t in texts]


def test_english_and_bilingual_not_translated(tmp_path):
    fake = FakeModels()
    t = Translator(tmp_path / "tr.jsonl", run=fake)
    out = t.translate([make(id="a", lang="en", title="PhD in NLP"), make(id="b", lang="sv+en", title="PhD student in physics")])
    assert fake.calls == []
    assert [p.title_en for p in out] == ["PhD in NLP", "PhD student in physics"]


def test_bilingual_ad_with_swedish_title_gets_title_translated_only(tmp_path):
    fake = FakeModels()
    t = Translator(tmp_path / "tr.jsonl", run=fake)
    out = t.translate([make(id="b", lang="sv+en", title="Doktorand i Datavetenskap", snippet="We offer a position")])
    assert fake.calls == [("sv", ["Doktorand i Datavetenskap"])]
    assert out[0].title_en == "EN(Doktorand i Datavetenskap)"
    assert out[0].snippet_en == "We offer a position"


def test_english_ad_with_swedish_title_gets_title_translated(tmp_path):
    fake = FakeModels()
    t = Translator(tmp_path / "tr.jsonl", run=fake)
    out = t.translate([make(id="c", lang="en", title="Doktorand i kemi med fokus på analys", snippet="We offer")])
    assert out[0].title_en == "EN(Doktorand i kemi med fokus på analys)" and out[0].snippet_en == "We offer"


def test_swedish_translated_and_cached(tmp_path):
    fake = FakeModels()
    t = Translator(tmp_path / "tr.jsonl", run=fake)
    out = t.translate([make(id="a", lang="sv", title="Doktorand i kemi", snippet="Vi söker")])
    assert out[0].title_en == "EN(Doktorand i kemi)" and out[0].snippet_en == "EN(Vi söker)"
    fake2 = FakeModels()
    out2 = Translator(tmp_path / "tr.jsonl", run=fake2).translate([make(id="a", lang="sv", title="Doktorand i kemi", snippet="Vi söker")])
    assert fake2.calls == [] and out2[0].title_en == "EN(Doktorand i kemi)"


@pytest.mark.slow
def test_real_swedish_model(tmp_path):
    out = Translator(tmp_path / "tr.jsonl").translate([make(id="a", lang="sv", title="Doktorand i fysikalisk kemi", snippet="")])
    assert "chemistry" in out[0].title_en.lower()


def test_cache_pruned_to_current_positions(tmp_path):
    fake = FakeModels()
    t = Translator(tmp_path / "tr.jsonl", run=fake)
    t.translate([make(id="a", lang="no", title="Stipendiat"), make(id="b", lang="no", title="Stipendiat 2")])
    Translator(tmp_path / "tr.jsonl", run=fake).translate([make(id="b", lang="no", title="Stipendiat 2")])
    ids = [__import__("json").loads(l)["id"] for l in (tmp_path / "tr.jsonl").read_text().splitlines()]
    assert ids == ["b"]
