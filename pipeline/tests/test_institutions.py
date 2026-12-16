from pathlib import Path

from radar.institutions import InstitutionIndex

CSV = Path(__file__).parents[2] / "data" / "reference" / "institutions_se.csv"


def idx():
    return InstitutionIndex.load(CSV)


def test_name_prefix_before_comma():
    assert idx().link("Lunds universitet, Naturvetenskapliga fakulteten, kemiska institutionen", None) == "lu"


def test_orgnr_wins():
    assert idx().link("anything", "2021002817") == "slu"


def test_alias():
    assert idx().link("KTH Royal Institute of Technology", None) == "kth"


def test_unknown_employer():
    assert idx().link("Volvo Cars", None) is None
