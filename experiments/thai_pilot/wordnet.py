"""Read the pinned Thai OMW lemma table as association evidence."""

from array import array
from bisect import bisect_left
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO, TextIOWrapper
from itertools import accumulate, groupby, repeat
import json
from pathlib import Path
import re
from threading import Lock
from unicodedata import category, normalize

from .orthography import Evidence


DIRECTORY = Path(__file__).parent / "third_party" / "thai_wordnet"
SOURCE = DIRECTORY / "wn-data-tha.tab"
NOTICE = DIRECTORY / "LICENSE"
CITATION = DIRECTORY / "citation.bib"
MANIFEST = DIRECTORY / "manifest.json"
SOURCE_ID = "OMW_THA_NICT"
VERSION = "3.0"
_PREFIX = f"pwn:{VERSION}:"
_SYNSET = re.compile(r"[0-9]{8}-[anrv]")
REVIEW = "EXTERNAL_ASSOCIATION"


class WordNetLimit(Exception):
    """Association lookup exhausted its budget before yielding a complete answer."""


def synset_id(offset):
    if not _SYNSET.fullmatch(offset):
        raise ValueError("invalid_omw_offset")
    return _PREFIX + offset


@dataclass(frozen=True, slots=True)
class WordNet:
    words: tuple[str, ...]
    _synsets: tuple[str, ...]
    _word_starts: memoryview
    _word_to_synset: memoryview
    _synset_starts: memoryview
    _synset_to_word: memoryview

    @property
    def synsets(self):
        return self._synsets

    def has_prefix(self, prefix):
        index = bisect_left(self.words, prefix)
        return index < len(self.words) and self.words[index].startswith(prefix)

    def exact(self, lemma, *, max_steps=4096):
        if type(max_steps) is not int or max_steps < 1:
            raise ValueError("invalid_wordnet_budget")
        lemma = normalize("NFC", lemma)
        index = bisect_left(self.words, lemma)
        if index == len(self.words) or self.words[index] != lemma:
            return ()
        left, right = self._word_starts[index], self._word_starts[index + 1]
        if right - left > max_steps:
            raise WordNetLimit
        return tuple(self._synsets[self._word_to_synset[i]] for i in range(left, right))

    def members(self, id, *, max_steps=4096):
        """Return same-synset lemmas. Each result supports co-membership only."""
        if not id.startswith(_PREFIX) or synset_id(id[len(_PREFIX):]) != id:
            raise ValueError("invalid_synset_namespace")
        if type(max_steps) is not int or max_steps < 1:
            raise ValueError("invalid_wordnet_budget")
        offset = id[len(_PREFIX):]
        index = bisect_left(self._synsets, offset)
        if index == len(self._synsets) or self._synsets[index] != offset:
            return ()
        left, right = self._synset_starts[index], self._synset_starts[index + 1]
        if right - left > max_steps:
            raise WordNetLimit
        return tuple(self.words[self._synset_to_word[i]] for i in range(left, right))

    @property
    def synset_count(self):
        return len(self._synsets)

    @property
    def sense_count(self):
        return len(self._word_to_synset)

    @property
    def packed_index_bytes(self):
        return sum(view.nbytes for view in (self._word_starts, self._word_to_synset,
                                            self._synset_starts, self._synset_to_word))

    def digest(self):
        checksum = sha256()
        for index, word in enumerate(self.words):
            for i in range(self._word_starts[index], self._word_starts[index + 1]):
                offset = self._synsets[self._word_to_synset[i]]
                checksum.update(f"{offset}\tlemma\t{word}\n".encode())
        return checksum.hexdigest()


def _readonly(values):
    return memoryview(values.tobytes()).cast(values.typecode)


def _index(rows, synsets):
    # Two adjacency indexes over shared strings, using native unsigned arrays
    # in memory. The on-disk order and digest use UTF-8 and do not depend on them.
    numbers = {offset: i for i, offset in enumerate(synsets)}
    counts = array("I", repeat(0, len(synsets)))
    words, forward = [], array("I")
    word_starts = array("I", [0])
    duplicates = 0
    rows.sort()
    for word, group in groupby(rows, key=lambda row: row[0]):
        words.append(word)
        previous = None
        for _, offset in group:
            if offset == previous:
                duplicates += 1
                continue
            number = numbers[offset]
            forward.append(number)
            counts[number] += 1
            previous = offset
        word_starts.append(len(forward))
    rows.clear()
    synset_starts = array("I", accumulate(counts, initial=0))
    positions = array("I", synset_starts)
    reverse = array("I", repeat(0, len(forward)))
    for word_index in range(len(words)):
        for row in range(word_starts[word_index], word_starts[word_index + 1]):
            number = forward[row]
            reverse[positions[number]] = word_index
            positions[number] += 1
    return (WordNet(tuple(words), synsets, _readonly(word_starts), _readonly(forward),
                    _readonly(synset_starts), _readonly(reverse)), duplicates)


@dataclass(frozen=True, slots=True)
class WordNetImport:
    snapshot: WordNet
    records: int
    rejected: int
    duplicates: int


def read_wordnet(stream, *, wordnet_version=VERSION):
    if wordnet_version != VERSION:
        raise ValueError("unsupported_wordnet_version")
    header = stream.readline().rstrip("\r\n").split("\t")
    if len(header) != 4 or header[0].casefold() != "# thai wordnet" or header[1] != "tha":
        raise ValueError("invalid_thai_omw_header")
    offsets = {}
    rows = []
    records = rejected = 0
    for records, line in enumerate(stream, 1):
        columns = line.rstrip("\r\n").split("\t")
        if len(columns) != 3 or columns[1] != "lemma" or not _SYNSET.fullmatch(columns[0]):
            raise ValueError(f"invalid OMW lemma at line {records + 1}")
        offset, _, raw = columns
        if not raw.strip() or any(category(char).startswith("C") for char in raw):
            rejected += 1
            continue
        word = normalize("NFC", raw.strip())
        offset = offsets.setdefault(offset, offset)  # Share identifiers across both indexes.
        rows.append((word, offset))
    if not rows:
        raise ValueError("empty_thai_omw")
    synsets = tuple(sorted(offsets))
    del offsets
    index, duplicates = _index(rows, synsets)
    return WordNetImport(index, records, rejected, duplicates)


def verified_wordnet(source=SOURCE, *, notice=NOTICE, citation=CITATION):
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if (manifest["schema"], manifest["source_id"], manifest["wordnet_version"]) != (
        "thai-omw-lemmas.1", SOURCE_ID, VERSION
    ):
        raise ValueError("invalid_wordnet_manifest")
    raw = Path(source).read_bytes()
    for name, data in ((SOURCE.name, raw), (NOTICE.name, Path(notice).read_bytes()),
                       (CITATION.name, Path(citation).read_bytes())):
        artifact = manifest["artifacts"][name]
        if (len(data), sha256(data).hexdigest()) != (artifact["bytes"], artifact["sha256"]):
            raise ValueError(f"wordnet_source_mismatch: {name}")
    with TextIOWrapper(BytesIO(raw), encoding="utf-8", errors="strict") as stream:
        result = read_wordnet(stream)
    summary = dict(records=result.records, rejected=result.rejected, duplicates=result.duplicates,
                   senses=result.snapshot.sense_count, words=len(result.snapshot.words),
                   synsets=result.snapshot.synset_count, explicit_relations=0)
    if summary != manifest["counts"] or result.snapshot.digest() != manifest["index_sha256"]:
        raise ValueError("wordnet_index_mismatch")
    return result


@dataclass(frozen=True, slots=True)
class Association:
    surface: str
    synset_id: str
    pos: str
    evidence: Evidence
    mapping: str
    decision: str
    sense_id: str
    project_sense_id: str | None = None
    concept: str | None = None
    source: str = SOURCE_ID
    review: str = REVIEW
    basis: str = "EXACT_SURFACE"


_snapshot = None
_lock = Lock()


def bundled_wordnet():
    global _snapshot
    if _snapshot is None:
        with _lock:
            if _snapshot is None:
                _snapshot = verified_wordnet().snapshot
    return _snapshot
