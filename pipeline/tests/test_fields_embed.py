from pathlib import Path

import pytest

from radar.extract.fields import load_taxonomy

TAX = load_taxonomy(Path(__file__).parents[2] / "data" / "reference" / "fields.yaml")


@pytest.fixture(scope="module")
def clf():
    from radar.extract.fields_embed import EmbedClassifier
    return EmbedClassifier(TAX)


@pytest.mark.slow
def test_protein_folding(clf):
    assert clf.classify("Doktorand i proteinveckning", "") in (("biology",), ("chemistry",))


@pytest.mark.slow
def test_hydrogeology(clf):
    assert clf.classify("Doktorand i hydrogeologi", "") == ("earth-env",)


@pytest.mark.slow
def test_many_matches_single(clf):
    items = [("Doktorand i proteinveckning", ""), ("Doktorand i hydrogeologi", "")]
    assert clf.classify_many(items) == [clf.classify(*items[0]), clf.classify(*items[1])]


@pytest.mark.slow
def test_generic_title_gets_nothing(clf):
    assert clf.classify("Doktorand", "") == ()
