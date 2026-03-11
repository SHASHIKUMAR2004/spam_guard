import re

LANG_CHAR_PATTERN = r"[^a-zA-Z\u0900-\u097F\u0C00-\u0C7F\s]"
MULTISPACE_PATTERN = r"\s+"


def basic_clean_text(text: str) -> str:
    if text is None:
        return ""

    text = text.strip().lower()
    text = re.sub(LANG_CHAR_PATTERN, " ", text)
    text = re.sub(MULTISPACE_PATTERN, " ", text).strip()
    return text


def normalize_text(text: str) -> str:
    return basic_clean_text(text)