"""JobTech hit → Position."""
from __future__ import annotations

import re

from radar.extract.deadline import extract_deadline
from radar.extract.fields import classify_rules, pick
from radar.extract.language import detect_lang
from radar.institutions import InstitutionIndex
from radar.schema import Position


def _web_url(u: str | None) -> str | None:
    """http(s) links only; employer-typed links like "www.x.se/a" get https://."""
    u = (u or "").strip()
    if not u:
        return None
    if re.match(r"https?://", u, re.I):
        return u
    if re.match(r"^[\w-]+(\.[\w-]+)+(/|$)", u):
        return "https://" + u
    return None


def normalize(hit: dict, inst: InstitutionIndex, taxonomy: list[dict]) -> Position:
    employer = hit.get("employer") or {}
    text = ((hit.get("description") or {}).get("text") or "").strip()
    title = " ".join((hit.get("headline") or "").split())
    posted = (hit.get("publication_date") or "")[:10]
    iid = inst.link(employer.get("name") or "", employer.get("organization_number"))
    row = inst.get(iid) if iid else None
    return Position(
        id=f"jobtech:{hit['id']}",
        source="jobtech",
        kind="ad",
        title=title,
        institution_id=iid,
        institution_name=(employer.get("name") or "").strip(),
        country=(row or {}).get("country") or "SE",
        fields=pick(classify_rules(title, text, taxonomy)),
        lang=detect_lang(title + " " + text),
        posted=posted,
        # 2017 records lack application_deadline; their last_publication_date is the deadline
        deadline=extract_deadline(hit.get("application_deadline") or hit.get("last_publication_date"), text, posted),
        url=hit.get("webpage_url") or "",
        apply_url=_web_url((hit.get("application_details") or {}).get("url")),
        n_positions=hit.get("number_of_vacancies") or 1,
        snippet=text[:300],
    )
