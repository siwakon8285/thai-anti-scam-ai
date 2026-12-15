"""Immutable recognition-only vocabulary and bounded orthographic diagnostics."""

from bisect import bisect_left
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from threading import Lock
from unicodedata import category, normalize

from .orthography import Evidence

DIRECTORY = Path(__file__).parent / "third_party"
WORD_LIST = DIRECTORY / "words_th.txt"
MANIFEST = DIRECTORY / "manifest.json"
SOURCE = "PYTHAINLP_WORDS_TH"
_ALPHABET = tuple(chr(cp) for cp in range(0x0E01, 0x0E4F)
                  if category(chr(cp))[0] in "LM")
_THAI_LETTERS_AND_MARKS = frozenset(_ALPHABET)
_LETTERS = frozenset(char for char in _ALPHABET if category(char)[0] == "L")
# Recognition should leave these self-identifications opaque even when the
# existing semantic lexer has no matching construction.
_SELF_NAME = re.compile(r"^\s*(?:หนู|ข้าพเจ้า|กระผม|ผม|ฉัน|ดิฉัน|เรา)?\s*ชื่อ")


@dataclass(frozen=True, slots=True)
class WordList:
    words: tuple[str, ...]
    records: int
    empty: int
    rejected: int
    duplicates: int

    def index(self):
        return Vocabulary(self.words, max(map(len, self.words), default=0))


def parse_word_list(data):
    lines = data.decode("utf-8", errors="strict").split("\n")
    if not lines[-1]:
        lines.pop()
    words = set()
    empty = rejected = duplicates = 0
    for line in lines:
        word = normalize("NFC", line.removesuffix("\r").strip(" "))
        if not word:
            empty += 1
        elif not _THAI_LETTERS_AND_MARKS.issuperset(word) or _LETTERS.isdisjoint(word):
            rejected += 1
        elif word in words:
            duplicates += 1
        else:
            words.add(word)
    return WordList(tuple(sorted(words)), len(lines), empty, rejected, duplicates)


def index_sha256(words):
    digest = sha256()
    for word in words:
        digest.update((word + "\n").encode("utf-8"))
    return digest.hexdigest()


def validate_word_list(data):
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if (manifest["schema"], manifest["source_id"], manifest["license"], manifest["level"]) != (
        "thai-word-list.1", SOURCE, "CC0-1.0", "L1"
    ):
        raise ValueError("invalid_word_list_manifest")
    if (len(data), sha256(data).hexdigest()) != (manifest["bytes"], manifest["sha256"]):
        raise ValueError("word_list_source_mismatch")
    resource = parse_word_list(data)
    if any(getattr(resource, key) != manifest["counts"][key]
           for key in ("records", "empty", "rejected", "duplicates")):
        raise ValueError("word_list_counts_mismatch")
    if len(resource.words) != manifest["counts"]["accepted"] or (
        index_sha256(resource.words) != manifest["index_sha256"]
    ):
        raise ValueError("word_list_index_mismatch")
    return resource


@dataclass(frozen=True, slots=True)
class Vocabulary:
    words: tuple[str, ...]
    max_length: int

    def contains(self, word):
        index = bisect_left(self.words, word)
        return index < len(self.words) and self.words[index] == word

    def prefix(self, text, *, limit=None):
        if limit is not None and (type(limit) is not int or limit < 0):
            raise ValueError("invalid_prefix_limit")
        text = normalize("NFC", text)
        start = bisect_left(self.words, text)
        end = bisect_left(self.words, text + "\U0010ffff", start)
        if limit is not None:
            end = min(end, start + limit)
        return self.words[start:end]


@dataclass(frozen=True, slots=True)
class Recognition:
    surface: str
    evidence: Evidence
    source: str = SOURCE
    level: str = "L1"
    reason: str = "RECOGNIZED_SURFACE_ONLY"


@dataclass(frozen=True, slots=True)
class Hint:
    surface: str
    operation: str
    before: str
    after: str
    evidence: Evidence
    source: str = SOURCE
    level: str = "L1"
    reason: str = "UNVERIFIED_MEANING"


class VocabularyLimit(Exception):
    pass


def _edits(source):
    word = source.nfc
    for index, char in enumerate(word):
        yield "DELETE", index, index + 1, char, ""
        if index + 1 < len(word) and char != word[index + 1]:
            pair = word[index:index + 2]
            yield "TRANSPOSE", index, index + 2, pair, pair[::-1]
        for alternative in _ALPHABET:
            if char != alternative:
                yield "SUBSTITUTE", index, index + 1, char, alternative
    for cluster in source.clusters:
        start, end = cluster.span
        if end - start > 1:
            yield "DELETE_CLUSTER", start, end, cluster.text, ""
    for index in range(len(word) + 1):
        for char in _ALPHABET:
            yield "INSERT", index, index, "", char


def inspect_vocabulary(source, index, opaque, project_spans, *, unresolved, max_steps):
    def spend():
        nonlocal max_steps
        max_steps -= 1
        if max_steps < 0:
            raise VocabularyLimit

    clusters = source.clusters
    text = source.nfc
    if _SELF_NAME.match(text):
        return (), ()
    blocked = bytearray(len(text))
    for start, end in opaque:
        blocked[start:end] = b"\x01" * (end - start)
    matches = []
    full_match = False
    for i, cluster in enumerate(clusters):
        start = cluster.span[0]
        low, high = 0, len(index.words)
        for j in range(i, len(clusters)):
            spend()
            left, end = clusters[j].span
            if end - start > index.max_length or any(blocked[left:end]):
                break
            piece = text[start:end]
            low = bisect_left(index.words, piece, low, high)
            high = bisect_left(index.words, piece + "\U0010ffff", low, high)
            if low == high:
                break
            if index.words[low] == piece:
                full_match |= start == 0 and end == len(text)
                if (start, end) not in project_spans:
                    matches.append(Recognition(piece, source.span(start, end)))

    hints = {}
    if (unresolved and not full_match and not opaque and 3 <= len(text) <= index.max_length + 2
            and _THAI_LETTERS_AND_MARKS.issuperset(text)):
        for operation, start, end, before, after in _edits(source):
            spend()
            candidate = normalize("NFC", text[:start] + after + text[end:])
            if candidate != text and candidate not in hints and index.contains(candidate):
                hints[candidate] = Hint(candidate, operation, before, after, source.span(start, end))
    return tuple(matches), tuple(hints[word] for word in sorted(hints))


_bundle = None
_lock = Lock()


def bundled_vocabulary():
    global _bundle
    if _bundle is None:
        with _lock:
            if _bundle is None:
                _bundle = validate_word_list(WORD_LIST.read_bytes()).index()
    return _bundle
