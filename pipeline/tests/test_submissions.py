from radar.sources.submissions import auto_ok, parse_issue, submissions_to_positions

BODY = """### Link to the ad

https://uu.varbi.com/se/what:job/jobID:1/

### Title

PhD in speech technology

### University or institute

Uppsala University

### Country

Sweden

### Application deadline

2027-02-15

### Field (optional)

_No response_

### Ad text (optional)

We are looking for a PhD student.
"""
DOMAINS = {"uu.se", "varbi.com"}


def issue(n=1, body=BODY, labels=(), title="Add: x"):
    return {"number": n, "body": body, "labels": [{"name": l} for l in ("position", *labels)], "title": title,
            "created_at": "2026-12-10T10:00:00Z", "state": "open"}


def test_parse_issue_form():
    s = parse_issue(BODY)
    assert s["link"].startswith("https://uu.varbi.com") and s["title"] == "PhD in speech technology"
    assert s["deadline"] == "2027-02-15" and s["country"] == "SE" and s["field"] is None


def test_auto_ok_needs_academic_domain_and_safe_url():
    s = parse_issue(BODY)
    assert auto_ok(s, DOMAINS)
    assert not auto_ok({**s, "link": "http://example.com/x"}, DOMAINS)
    assert not auto_ok({**s, "link": "javascript:alert(1)"}, DOMAINS)
    assert auto_ok({**s, "link": "https://www.ox.ac.uk/phd"}, DOMAINS)
    assert not auto_ok({**s, "deadline": None}, DOMAINS)


def test_non_academic_needs_approved_label():
    body = BODY.replace("https://uu.varbi.com/se/what:job/jobID:1/", "https://example.com/phd")
    assert submissions_to_positions([issue(body=body)], DOMAINS, {}) == []
    [p] = submissions_to_positions([issue(body=body, labels=("approved",))], DOMAINS, {})
    assert p.source == "user" and p.verified is False and p.id == "user:1"


def test_three_reports_hide():
    assert len(submissions_to_positions([issue()], DOMAINS, {"user:1": 2})) == 1
    assert submissions_to_positions([issue()], DOMAINS, {"user:1": 3}) == []


def test_impossible_deadline_dropped():
    assert parse_issue(BODY.replace("2027-02-15", "2027-02-30"))["deadline"] is None


def test_approved_submission_edited_later_is_dropped():
    from radar.sources.submissions import Submissions
    body = BODY.replace("https://uu.varbi.com/se/what:job/jobID:1/", "https://example.com/phd")
    snap = {}
    [p] = submissions_to_positions([issue(body=body, labels=("approved",))], DOMAINS, {}, snap)
    assert snap == {"1": snap["1"]} and len(snap["1"]) == 64
    edited = body.replace("https://example.com/phd", "https://evil.example/x")
    assert submissions_to_positions([issue(body=edited, labels=("approved",))], DOMAINS, {}, snap) == []


def test_reports_count_distinct_authors():
    from radar.sources.submissions import count_reports
    rep = lambda who: {"labels": [{"name": "report"}], "user": {"login": who},
                       "body": "### Position id\n\nuser:1\n\n### What is wrong?\n\nspam"}
    assert count_reports([rep("a"), rep("a"), rep("a")]) == {"user:1": 1}
    assert count_reports([rep("a"), rep("b"), rep("c")]) == {"user:1": 3}
