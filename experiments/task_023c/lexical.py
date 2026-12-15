"""Bounded lexing for two language adapters sharing the same token types."""

from dataclasses import dataclass
from functools import cache
import re


@dataclass(frozen=True, slots=True)
class Token:
    kind: str
    value: str
    span: tuple[int, int]


_NUMERIC = re.compile(r"\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4}|\d{1,2}:\d{2}|\d+(?:\.\d+)?")
_EN_WORD = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)*")
_PUNCTUATION = {
    "?": "QUESTION", ".": "STOP", ",": "COMMA", "«": "OPEN_QUOTE", "»": "CLOSE_QUOTE",
    "“": "OPEN_QUOTE", "”": "CLOSE_QUOTE", '"': "QUOTE",
}


@cache
def _forms(language):
    if language == "th":
        from .thai_lexicon import LEXEMES
    elif language == "en":
        from .english_lexicon import LEXEMES
    else:
        raise ValueError("unsupported language adapter")
    by_surface = {surface: kind_value for kind_value, forms in LEXEMES.items() for surface in forms}
    alternatives = "|".join(re.escape(form) for form in sorted(by_surface, key=lambda form: (-len(form), form)))
    if language == "en":
        alternatives = rf"(?:{alternatives})(?![A-Za-z'’])"
    return by_surface, re.compile(alternatives, flags=re.ASCII | re.I if language == "en" else 0)


def tokenize(text, language, limit):
    by_surface, forms = _forms(language)
    tokens = []
    offset = 0
    while offset < len(text):
        char = text[offset]
        if char.isspace():
            offset += 1
            continue
        if len(tokens) == limit:
            return tuple(tokens), True
        if match := _NUMERIC.match(text, offset):
            value, end = match[0], match.end()
            if "/" in value:
                kind = "SLASH_DATE"
            elif "-" in value:
                kind = "ISO_DATE"
            elif ":" in value:
                kind = "CLOCK"
            else:
                kind = "NUMBER"
        elif char.isascii() and char.isupper() and not (offset + 1 < len(text) and text[offset + 1].isascii()
                                                          and text[offset + 1].isalpha()):
            kind, value, end = ("PERSON", "SPEAKER", offset + 1) if language == "en" and char == "I" else (
                "PERSON", char, offset + 1
            )
        elif match := forms.match(text, offset):
            kind, value = by_surface[match[0].lower() if language == "en" else match[0]]
            end = match.end()
        elif language == "en" and (match := _EN_WORD.match(text, offset)):
            kind, value, end = "UNKNOWN", match[0], match.end()
        else:
            kind, value, end = _PUNCTUATION.get(char, "UNKNOWN"), char, offset + 1
        tokens.append(Token(kind, value, (offset, end)))
        offset = end
    return tuple(tokens), False
