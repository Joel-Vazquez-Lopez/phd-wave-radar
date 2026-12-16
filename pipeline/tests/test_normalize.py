import json
from pathlib import Path

from radar.extract.fields import load_taxonomy
from radar.institutions import InstitutionIndex
from radar.normalize import normalize

ROOT = Path(__file__).parents[2]
FIX = Path(__file__).parent / "fixtures"
INST = InstitutionIndex.load(ROOT / "data/reference/institutions_se.csv")
TAX = load_taxonomy(ROOT / "data/reference/fields.yaml")


def hit():
    return json.loads((FIX / "jobtech_page1.json").read_text())["hits"][0]


def test_normalize_fixture_hit():
    p = normalize(hit(), INST, TAX)
    assert p.id == "jobtech:3b864c9a3a75e368ca072a7c518b306536c149d5"
    assert p.country == "SE" and p.institution_id == "lu"
    assert p.posted == "2016-03-31" and p.deadline == "2016-04-21"
    assert p.fields == ("chemistry",)
    assert p.n_positions == 1 and p.kind == "ad" and p.source == "jobtech"
    assert p.snippet.startswith("Lunds universitet grundades")


def test_apply_url_and_defaults():
    h = hit()
    h["application_details"] = {"url": "https://apply.example/1"}
    h["number_of_vacancies"] = None
    p = normalize(h, INST, TAX)
    assert p.apply_url == "https://apply.example/1" and p.n_positions == 1


def test_country_from_institution():
    h = hit()
    h["employer"] = {"name": "Universitetet i Agder", "organization_number": None}
    assert normalize(h, INST, TAX).country == "NO"


def test_last_publication_date_used_when_deadline_missing():
    h = hit()
    h["application_deadline"] = None
    h["last_publication_date"] = "2016-04-20T23:59:59"
    assert normalize(h, INST, TAX).deadline == "2016-04-20"


def test_apply_url_without_scheme_gets_https():
    h = hit()
    h["application_details"] = {"url": "www.slu.se/ny-doktorand"}
    assert normalize(h, INST, TAX).apply_url == "https://www.slu.se/ny-doktorand"


def test_non_http_apply_url_dropped():
    h = hit()
    h["application_details"] = {"url": "javascript:alert(1)"}
    assert normalize(h, INST, TAX).apply_url is None
