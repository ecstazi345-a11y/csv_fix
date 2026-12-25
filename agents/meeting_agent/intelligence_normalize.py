"""Normalization helpers for spoken Russian meeting text."""

from __future__ import annotations

import re

_LATIN_O = str.maketrans({"O": "О", "o": "о", "A": "А", "a": "а", "E": "Е", "e": "е"})

_DAY_WORDS = {
    "первое": 1,
    "второе": 2,
    "третье": 3,
    "четвертое": 4,
    "четвёртое": 4,
    "пятое": 5,
    "шестое": 6,
    "седьмое": 7,
    "восьмое": 8,
    "девятое": 9,
    "десятое": 10,
    "одиннадцатое": 11,
    "двенадцатое": 12,
    "тринадцатое": 13,
    "четырнадцатое": 14,
    "пятнадцатое": 15,
    "шестнадцатое": 16,
    "семнадцатое": 17,
    "восемнадцатое": 18,
    "девятнадцатое": 19,
    "двадцатое": 20,
    "двадцать первое": 21,
    "двадцать второе": 22,
    "двадцать третье": 23,
    "двадцать четвертое": 24,
    "двадцать четвёртое": 24,
    "двадцать пятое": 25,
    "двадцать шестое": 26,
    "двадцать седьмое": 27,
    "двадцать восьмое": 28,
    "двадцать девятое": 29,
    "тридцатое": 30,
    "тридцать первое": 31,
}
_MONTH_WORDS = {
    "ноль первое": 1,
    "ноль, первое": 1,
    "ноль первое": 1,
    "первое": 1,
    "второе": 2,
    "третье": 3,
    "четвертое": 4,
    "пятое": 5,
    "шестое": 6,
    "седьмое": 7,
    "восьмое": 8,
    "девятое": 9,
    "десятое": 10,
    "одиннадцатое": 11,
    "двенадцатое": 12,
}
_YEAR_WORDS = {
    "две тысячи двадцать шестой": 2026,
    "две тысячи двадцать шесть": 2026,
    "две тысячи двадцать седьмой": 2027,
    "две тысячи двадцать семь": 2027,
}

_DOT_DATE_RE = re.compile(r"\b(\d{1,2})[./](\d{1,2})[./](\d{2,4})\b")


def normalize_text(value: str) -> str:
    text = (value or "").translate(_LATIN_O).lower().replace("ё", "е")
    text = re.sub(r"[^a-zа-я0-9.]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def surname(name: str) -> str:
    parts = normalize_text(name).split()
    return parts[0] if parts else ""


def parse_spoken_or_numeric_date(text: str) -> str:
    raw = text or ""
    dotted = _DOT_DATE_RE.search(raw)
    if dotted:
        year = int(dotted.group(3))
        if year < 100:
            year += 2000
        return f"{int(dotted.group(1)):02d}.{int(dotted.group(2)):02d}.{year}"
    normalized = normalize_text(raw)
    day = _find_day(normalized)
    month = _find_month(normalized)
    year = _find_year(normalized)
    if day and month and year:
        return f"{day:02d}.{month:02d}.{year}"
    return ""


def _find_day(text: str) -> int | None:
    for word, value in sorted(_DAY_WORDS.items(), key=lambda item: -len(item[0])):
        if word in text:
            return value
    return None


def _find_month(text: str) -> int | None:
    if "ноль первое" in text or "ноль, первое" in text or "ноль  первое" in text:
        return 1
    if re.search(r"\bноль\b.*\bпервое\b", text):
        return 1
    for word, value in sorted(_MONTH_WORDS.items(), key=lambda item: -len(item[0])):
        if word != "первое" and word in text:
            return value
    return None


def _find_year(text: str) -> int | None:
    for word, value in _YEAR_WORDS.items():
        if word in text:
            return value
    match = re.search(r"\b(20\d{2})\b", text)
    if match:
        return int(match.group(1))
    return None
