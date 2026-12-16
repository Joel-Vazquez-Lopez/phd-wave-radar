"""sv / en / sv+en from stopword shares."""
from __future__ import annotations

import re

SV = set("och att det som en på är av för med till den har de inte om ett vi du kan ska vid från eller även vara oss vår våra din dig samt inom under efter mot hos".split())
EN = set("the and to of a in is for with on that as are be this will you we our or an at by from your have it which can should within".split())
BOTH_MIN = 0.25


def detect_lang(text: str) -> str:
    words = re.findall(r"[a-zåäöé']+", text.lower())
    sv = sum(w in SV for w in words)
    en = sum(w in EN for w in words)
    total = sv + en
    if total == 0:
        return "sv"
    if sv / total >= BOTH_MIN and en / total >= BOTH_MIN:
        return "sv+en"
    return "sv" if sv > en else "en"
