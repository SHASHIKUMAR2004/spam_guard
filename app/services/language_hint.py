import re


def detect_language_hint(text: str) -> str:
    if not text or not text.strip():
        return "unknown"

    has_devanagari = bool(re.search(r"[\u0900-\u097F]", text))
    has_telugu = bool(re.search(r"[\u0C00-\u0C7F]", text))
    has_latin = bool(re.search(r"[A-Za-z]", text))

    if has_devanagari and has_telugu and has_latin:
        return "mixed (hindi + telugu + english)"
    if has_devanagari and has_latin:
        return "mixed (hindi + english)"
    if has_telugu and has_latin:
        return "mixed (telugu + english)"
    if has_devanagari and has_telugu:
        return "mixed (hindi + telugu)"
    if has_devanagari:
        return "hindi"
    if has_telugu:
        return "telugu"
    if has_latin:
        return "english / transliterated"
    return "unknown"