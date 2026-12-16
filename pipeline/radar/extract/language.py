"""Language of an ad from stopword shares: sv, en, de, nl, da, no, fi, or "<xx>+en"."""
from __future__ import annotations

import re

STOP = {
    "sv": "och att det som en på är av för med till den har inte om ett vi du kan ska vid från eller även vara oss vår våra din dig samt inom under efter mot hos söker".split(),
    "en": "the and to of a in is for with on that as are be this will you we our or an at by from your have it which can should within".split(),
    "de": "und der die das ist nicht mit für auf wir sie ein eine den dem des zu im sich auch werden bei oder sind wird über unser unsere ihre".split(),
    "nl": "en de het een van is dat op te in voor met wij je zijn niet ook bij aan worden heeft hebt ons onze naar door kun".split(),
    "da": "og at det er en til af på med som vi har ikke den for de du skal være vores søger kandidatgrad ph.d.-studerende også eller".split(),
    "no": "og at det er en til av på med som vi har ikke den for de du skal være våre søker stillingen ph.d.-kandidat også eller".split(),
    "fi": "ja on että ei se hän olla tai sekä myös tutkimus tehtävä haemme hakijalla tulee ryhmä yliopisto vuotta kesto".split(),
}
STOP = {k: set(v) for k, v in STOP.items()}
# a word that is also English ("in", "is", "over") says nothing about the other language
STOP = {k: (v if k == "en" else v - STOP["en"]) for k, v in STOP.items()}
BOTH_MIN = 0.25


def detect_lang(text: str) -> str:
    words = re.findall(r"[a-zåäöæøéüß.\-']+", text.lower())
    counts = {lang: sum(w in s for w in words) for lang, s in STOP.items()}
    best = max((l for l in counts if l != "en"), key=lambda l: counts[l])
    total = counts[best] + counts["en"]
    if total == 0:
        return "en"
    if counts[best] / total >= BOTH_MIN and counts["en"] / total >= BOTH_MIN:
        return f"{best}+en"
    return best if counts[best] > counts["en"] else "en"
