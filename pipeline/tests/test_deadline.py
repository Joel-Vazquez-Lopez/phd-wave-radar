from radar.extract.deadline import extract_deadline


def test_structured_used():
    assert extract_deadline("2016-04-21T23:59:59", "", "2016-03-31") == "2016-04-21"


def test_swedish_text_date():
    assert extract_deadline(None, "Ansök senast den 15 mars 2024.", "2024-02-20") == "2024-03-15"


def test_iso_text_date():
    assert extract_deadline(None, "Last day to apply: 2024-03-15", "2024-02-20") == "2024-03-15"


def test_english_text_date():
    assert extract_deadline(None, "Deadline: 15 March 2024", "2024-02-20") == "2024-03-15"


def test_day_month_year_inferred():
    assert extract_deadline(None, "Ansökan ska vara inne senast 15/3", "2024-02-20") == "2024-03-15"


def test_day_month_rolls_to_next_year():
    assert extract_deadline(None, "senast 10 januari", "2024-12-01") == "2025-01-10"


def test_structured_before_posted_falls_through():
    assert extract_deadline("2024-01-01T23:59:59", "inget datum här", "2024-02-20") is None


def test_too_far_in_future_rejected():
    assert extract_deadline(None, "Deadline: 15 March 2026", "2024-02-20") is None


def test_date_without_cue_ignored():
    assert extract_deadline(None, "Projektet startade 2024-03-15.", "2024-02-20") is None
