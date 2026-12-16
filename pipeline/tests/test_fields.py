from pathlib import Path

from radar.extract.fields import classify_rules, load_taxonomy, pick

TAX = load_taxonomy(Path(__file__).parents[2] / "data" / "reference" / "fields.yaml")


def fields_of(title, text=""):
    return pick(classify_rules(title, text, TAX))


def test_chemistry():
    assert fields_of("Doktorand i fysikalisk kemi") == ("chemistry",)


def test_nlp_english():
    assert fields_of("PhD student in natural language processing") == ("cs-ai", "nlp")


def test_comp_ling_swedish():
    f = fields_of("Doktorand i datorlingvistik")
    assert "language" in f and "comp-ling" in f


def test_speech():
    assert "speech" in fields_of("Doktorand i taligenkänning")


def test_nothing_matches():
    assert fields_of("Doktorand", "Vi söker en doktorand till vår grupp.") == ()


def test_second_top_level_when_close():
    f = fields_of("PhD student in machine learning for cancer imaging")
    assert "cs-ai" in f and "medicine" in f
