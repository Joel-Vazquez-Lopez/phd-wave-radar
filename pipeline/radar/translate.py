"""Titles and snippets into English with free open MarianMT (opus-mt) models.

Results are cached by position id in a JSONL file, so each ad is translated once.
English and bilingual ("xx+en") ads keep their text; only a title left in another
language is translated.
"""
from __future__ import annotations

import json
import re
from dataclasses import replace
from pathlib import Path
from typing import Callable

from radar.extract.language import detect_lang
from radar.schema import Position

LANG_NAMES = {"sv": "Swedish", "de": "German", "nl": "Dutch", "da": "Danish", "no": "Norwegian", "fi": "Finnish"}
DIRECT = {"sv", "de", "nl", "da", "fi"}
BATCH = 32


def default_model(lang: str) -> str:
    return f"Helsinki-NLP/opus-mt-{lang}-en" if lang in DIRECT else "Helsinki-NLP/opus-mt-mul-en"


class _Marian:
    """Loads one model per language on first use and translates batches on CPU."""

    def __init__(self):
        self.models = {}

    def __call__(self, lang: str, texts: list[str]) -> list[str]:
        from transformers import MarianMTModel, MarianTokenizer

        name = default_model(lang)
        if name not in self.models:
            self.models[name] = (MarianTokenizer.from_pretrained(name), MarianMTModel.from_pretrained(name))
        tok, model = self.models[name]
        out = []
        for i in range(0, len(texts), BATCH):
            batch = tok(texts[i:i + BATCH], return_tensors="pt", padding=True, truncation=True, max_length=512)
            gen = model.generate(**batch, max_new_tokens=400)
            out += tok.batch_decode(gen, skip_special_tokens=True)
        return out


def needs_translation(p: Position) -> bool:
    return p.lang != "en" and not p.lang.endswith("+en")


ENGLISH_TITLE = re.compile(r"\b(phd|ph\.d|doctoral|doctorate|student|students|position|positions|candidate|fellow|in|of|and|for|the|with|on)\b", re.I)


def title_source(p: Position) -> str | None:
    """Language to translate just the title from, for ads whose body is (partly) English."""
    if needs_translation(p):
        return None
    if p.lang.endswith("+en"):
        return None if ENGLISH_TITLE.search(p.title) else p.lang.split("+")[0]
    lang = detect_lang(p.title)
    return None if lang.endswith("en") else lang


class Translator:
    def __init__(self, cache_path: Path, run: Callable[[str, list[str]], list[str]] | None = None):
        self.cache_path = Path(cache_path)
        self.run = run or _Marian()
        self.cache: dict[str, dict] = {}
        if self.cache_path.exists():
            for line in self.cache_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    r = json.loads(line)
                    self.cache[r["id"]] = r

    def translate(self, ps: list[Position]) -> list[Position]:
        todo: dict[str, list[Position]] = {}
        title_only: dict[str, list[Position]] = {}
        for p in ps:
            if p.id in self.cache:
                continue
            if needs_translation(p):
                todo.setdefault(p.lang, []).append(p)
            elif src := title_source(p):
                title_only.setdefault(src, []).append(p)
        new = []
        for lang, group in title_only.items():
            for p, t in zip(group, self.run(lang, [p.title for p in group])):
                r = {"id": p.id, "title_en": t, "snippet_en": "", "from": lang}
                self.cache[p.id] = r
                new.append(r)
        for lang, group in todo.items():
            titles = self.run(lang, [p.title for p in group])
            snippets = self.run(lang, [p.snippet or "" for p in group])
            for p, t, s in zip(group, titles, snippets):
                r = {"id": p.id, "title_en": t, "snippet_en": s if p.snippet else "", "from": lang}
                self.cache[p.id] = r
                new.append(r)
        # keep only ads still in the data: closed NAV ads must not linger (NAV terms)
        keep = {p.id for p in ps}
        pruned = {k: v for k, v in self.cache.items() if k in keep}
        if new or len(pruned) != len(self.cache):
            self.cache = pruned
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.cache_path.with_suffix(".tmp")
            tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in pruned.values()), encoding="utf-8")
            tmp.replace(self.cache_path)
        out = []
        for p in ps:
            r = self.cache.get(p.id) if needs_translation(p) or title_source(p) else None
            out.append(replace(p, title_en=r["title_en"], snippet_en=r["snippet_en"] or p.snippet) if r
                       else replace(p, title_en=p.title, snippet_en=p.snippet))
        return out
