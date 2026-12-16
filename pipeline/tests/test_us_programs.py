from datetime import date

from radar.sources.us_programs import program_positions

ROW = {"id": "cornell-cs", "university": "Cornell University", "program": "PhD in Computer Science", "field": "cs-ai",
       "deadline_md": "12-15", "checked_cycle": "2027", "source_url": "https://www.cs.cornell.edu/phd/admissions",
       "checked_on": "2026-12-16", "note": ""}


def test_checked_this_cycle_is_verified():
    [p] = program_positions([ROW], date(2026, 12, 1))
    assert (p.deadline, p.posted, p.verified, p.kind, p.country) == ("2026-12-15", "2026-09-01", True, "program", "US")
    assert p.id == "program:cornell-cs:2027" and p.fields == ("cs-ai",) and p.url == ROW["source_url"]


def test_not_rechecked_for_new_cycle_is_unverified():
    [p] = program_positions([{**ROW, "checked_cycle": "2026"}], date(2026, 12, 1))
    assert p.deadline == "2026-12-15" and p.verified is False


def test_after_deadline_rolls_to_next_cycle():
    [p] = program_positions([ROW], date(2027, 1, 10))
    assert p.deadline == "2027-12-15" and p.verified is False


def test_child_field_adds_parent():
    [p] = program_positions([{**ROW, "field": "nlp"}], date(2026, 12, 1))
    assert p.fields == ("cs-ai", "nlp")


def test_feb_29_deadline_does_not_crash():
    [p] = program_positions([{**ROW, "deadline_md": "02-29"}], date(2026, 12, 1))
    assert p.deadline == "2027-02-28"
