"""Conservative RAW/NFC evidence and a bounded Thai written-unit heuristic."""

from dataclasses import dataclass, field
from unicodedata import category, combining, normalize

from thai_ai.normalization import normalize_text


_LEADING = "เแโใไ"
_TRAILING = "ะาำๅ"
_TONES = "่้๊๋"


def _thai_base(char):
    return "\u0e01" <= char <= "\u0e2e"


def _class(char):
    if char in _TONES:
        return "TONE"
    if char in _LEADING or char in _TRAILING or char in "ัิีึืุู็":
        return "VOWEL" if char != "็" else "MARK"
    if _thai_base(char):
        return "CONSONANT"
    if category(char).startswith("M"):
        return "MARK"
    if char.isspace():
        return "SPACE"
    if category(char).startswith("P"):
        return "PUNCTUATION"
    return "OTHER"


@dataclass(frozen=True, slots=True)
class Evidence:
    nfc_span: tuple[int, int]
    raw_span: tuple[int, int] | None
    mapping: str


def is_nonempty_span(span):
    return (type(span) is tuple and len(span) == 2
            and all(type(endpoint) is int for endpoint in span) and 0 <= span[0] < span[1])


@dataclass(frozen=True, slots=True)
class Cluster:
    text: str = field(repr=False)
    span: tuple[int, int]
    classes: tuple[str, ...]


@dataclass(frozen=True, slots=True, weakref_slot=True)
class TextView:
    raw: str = field(repr=False)
    nfc: str = field(repr=False)
    clusters: tuple[Cluster, ...]
    _sources: tuple[tuple[int, ...], ...] = field(repr=False)
    _shared_sources: frozenset[int] = field(repr=False)

    def span(self, start, end):
        if type(start) is not int or type(end) is not int or not 0 <= start <= end <= len(self.nfc):
            raise ValueError("invalid_nfc_span")
        nfc_span = start, end
        if start == end or not self._sources:
            return Evidence(nfc_span, None, "UNAVAILABLE")
        positions = {index for origins in self._sources[start:end] for index in origins}
        if positions & self._shared_sources:
            outside = (*self._sources[:start], *self._sources[end:])
            if any(positions.intersection(origins) for origins in outside):
                return Evidence(nfc_span, None, "UNAVAILABLE")
        left, right = min(positions), max(positions) + 1
        exact = len(positions) == right - left and self.raw[left:right] == self.nfc[start:end]
        return Evidence(nfc_span, (left, right), "EXACT" if exact else "COVERING")


def _clusters(text):
    start = 0
    while start < len(text):
        end = start + 1
        if text[start] in _LEADING and end < len(text) and _thai_base(text[end]):
            end += 1
        thai_base = _thai_base(text[end - 1])
        if thai_base:
            while end < len(text) and category(text[end]).startswith("M"):
                end += 1
            if end < len(text) and text[end] in _TRAILING:
                end += 1
        piece = text[start:end]
        yield Cluster(piece, (start, end), tuple(_class(char) for char in piece))
        start = end


def _decomposed_with_positions(text, offset=0):
    """Canonically order NFD components without losing their input code-point labels."""
    marks = []
    for index, char in enumerate(text, offset):
        for part in normalize("NFD", char):
            if combining(part):
                marks.append((part, index))
            else:
                yield from sorted(marks, key=lambda item: combining(item[0]))
                marks.clear()
                yield part, index
    yield from sorted(marks, key=lambda item: combining(item[0]))


def view(text, *, max_chars=None):
    normalized = normalize_text(text)
    nfc = normalized.matching_text
    if not nfc or max_chars is not None and (len(text) > max_chars or len(nfc) > max_chars):
        return TextView(text, nfc, (), (), frozenset())
    trimmed = text.strip()
    offset = len(text) - len(text.lstrip())
    clusters = tuple(_clusters(nfc))
    if trimmed == nfc:
        return TextView(text, nfc, clusters, tuple((offset + i,) for i in range(len(nfc))), frozenset())

    raw_nfd = tuple(_decomposed_with_positions(trimmed, offset))
    nfc_nfd = tuple(_decomposed_with_positions(nfc))
    if tuple(char for char, _ in raw_nfd) != tuple(char for char, _ in nfc_nfd):
        return TextView(text, nfc, clusters, (), frozenset())
    origins = [set() for _ in nfc]
    raw_to_nfc = {}
    for (_, raw_index), (_, nfc_index) in zip(raw_nfd, nfc_nfd, strict=True):
        origins[nfc_index].add(raw_index)
        raw_to_nfc.setdefault(raw_index, set()).add(nfc_index)
    shared = frozenset(index for index, positions in raw_to_nfc.items() if len(positions) > 1)
    return TextView(text, nfc, clusters, tuple(tuple(sorted(group)) for group in origins), shared)
