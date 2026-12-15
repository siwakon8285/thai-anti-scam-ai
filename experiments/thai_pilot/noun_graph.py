"""Validated, packed Princeton WordNet 3.0 noun pointers."""

from array import array
from bisect import bisect_left
from collections import Counter, deque
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from threading import Lock


DIRECTORY = Path(__file__).parent / "third_party" / "princeton_wordnet"
SOURCE = DIRECTORY / "data.noun"
NOTICE = DIRECTORY / "LICENSE"
MANIFEST = DIRECTORY / "manifest.json"
PROVENANCE = "PRINCETON_WORDNET_3.0_DATA_NOUN"
_ID = re.compile(r"pwn:3\.0:([0-9]{8})-([anrv])")
_OFFSET = re.compile(rb"[0-9]{8}")
_WORD_SLOTS = re.compile(rb"[0-9a-fA-F]{4}")
_SYMBOLS = ("@", "~", "@i", "~i", "#m", "%m", "#s", "%s", "#p", "%p")
_CODES = {symbol.encode(): i for i, symbol in enumerate(_SYMBOLS)}
_ORDER = (0, 2, 1, 3, 4, 5, 6, 7, 8, 9)


class NounLimit(Exception):
    """A complete noun graph search did not fit its budget."""


def identifier(offset):
    return f"pwn:3.0:{offset:08d}-n"


@dataclass(frozen=True, slots=True)
class NounRelation:
    concept: str
    symbol: str
    target: str
    provenance: str = PROVENANCE


@dataclass(frozen=True, slots=True)
class NounGraph:
    offsets: memoryview
    _starts: memoryview
    _targets: memoryview
    _types: memoryview
    _up_ends: memoryview
    _down_ends: memoryview
    skipped_lexical: int
    skipped_semantic: int

    def index(self, synset):
        match = _ID.fullmatch(synset)
        if not match:
            raise ValueError("invalid_princeton_namespace")
        if match[2] != "n":
            return None
        offset = int(match[1])
        index = bisect_left(self.offsets, offset)
        return index if index < len(self.offsets) and self.offsets[index] == offset else None

    def _indices(self, index):
        return range(self._starts[index], self._starts[index + 1])

    def _taxonomy(self, index, descendants):
        if descendants:
            return range(self._up_ends[index], self._down_ends[index])
        return range(self._starts[index], self._up_ends[index])

    def _relation(self, source, i):
        return NounRelation(identifier(self.offsets[source]), _SYMBOLS[self._types[i]],
                            identifier(self.offsets[self._targets[i]]))

    def direct(self, synset):
        index = self.index(synset)
        return () if index is None else tuple(self._relation(index, i) for i in self._indices(index))

    def paths(self, synset, *, max_steps=4096, max_depth=64, descendants=False, allow_instance=False):
        search = NounSearch(self, max_steps, max_depth=max_depth)
        return search.paths(synset, descendants=descendants, allow_instance=allow_instance)

    def digest(self):
        digest = sha256()
        for source, offset in enumerate(self.offsets):
            digest.update(f"{offset:08d}\n".encode())
            for i in self._indices(source):
                target = self.offsets[self._targets[i]]
                digest.update(f"{_SYMBOLS[self._types[i]]} {target:08d}\n".encode())
        return digest.hexdigest()

    @property
    def relation_counts(self):
        counts = Counter(self._types)
        return {name: counts[i] for i, name in enumerate(_SYMBOLS)}

    @property
    def packed_bytes(self):
        return sum(a.nbytes for a in (self.offsets, self._starts, self._targets, self._types,
                                       self._up_ends, self._down_ends))


class NounSearch:
    def __init__(self, graph, max_steps, *, max_depth=64):
        if (type(max_steps) is not int or type(max_depth) is not int
                or min(max_steps, max_depth) < 1):
            raise ValueError("invalid_noun_graph_budget")
        self.graph = graph
        self.remaining = max_steps
        self.depth = max_depth
        self.visits = 0
        self._cache = {}

    def spend(self, count=1):
        self.remaining -= count
        if self.remaining < 0:
            raise NounLimit

    def paths(self, synset, *, descendants=False, allow_instance=False):
        key = synset, descendants, allow_instance
        if key in self._cache:
            return self._cache[key]
        index = self.graph.index(synset)
        if index is None:
            return ()
        regular, instance = (1, 3) if descendants else (0, 2)
        pending = deque(((index, ()),))
        seen = {index}
        result = []
        while pending:
            node, path = pending.popleft()
            self.visits += 1
            for i in self.graph._taxonomy(node, descendants):
                self.spend()
                kind = self.graph._types[i]
                if kind != regular and not (kind == instance and allow_instance
                                            and (descendants or not path)):
                    continue
                if descendants and path and path[-1].symbol == "~i":
                    continue
                target = self.graph._targets[i]
                if target in seen:
                    continue
                if len(path) >= self.depth:
                    raise NounLimit
                seen.add(target)
                proof = (*path, self.graph._relation(node, i))
                pending.append((target, proof))
                result.append((proof[-1].target, proof))
        self._cache[key] = tuple(result)
        return self._cache[key]


def _readonly(values):
    return memoryview(values.tobytes()).cast(values.typecode)


def _verify_acyclic(starts, targets, kinds, taxonomy):
    counts = array("I", [0]) * (len(starts) - 1)
    for target, kind in zip(targets, kinds, strict=True):
        if kind in taxonomy:
            counts[target] += 1
    pending = deque(i for i, n in enumerate(counts) if not n)
    seen = 0
    while pending:
        node = pending.popleft()
        seen += 1
        for i in range(starts[node], starts[node + 1]):
            if kinds[i] in taxonomy:
                target = targets[i]
                counts[target] -= 1
                if not counts[target]:
                    pending.append(target)
    if seen != len(counts):
        raise ValueError("cyclic_princeton_noun_taxonomy")


def parse_noun_data(data):
    if not data.isascii():
        raise ValueError("non_ascii_princeton_nouns")
    offsets, starts, targets, counts = array("I"), array("I", [0]), array("I"), array("I")
    kinds = array("B")
    up_ends, down_ends = array("I"), array("I")
    lexical_refs = array("I")
    lexical_slots = array("B")
    semantic_refs = array("I")
    byte_offset = 0
    skipped_lexical = skipped_semantic = 0
    for line in BytesIO(data):
        line_offset = byte_offset
        byte_offset += len(line)
        if line.startswith(b"  ") and not offsets:
            continue
        header, divider, _ = line.partition(b"|")
        row = header.split()
        if (not divider or len(row) < 5 or not _OFFSET.fullmatch(row[0])
                or int(row[0]) != line_offset or row[2] != b"n"):
            raise ValueError(f"invalid_princeton_noun_header at byte {line_offset}")
        words = int(row[3], 16)
        at = 4 + 2 * words
        if not words or at >= len(row) or len(row) != at + 1 + 4 * int(row[at]):
            raise ValueError(f"invalid_princeton_pointer_count at byte {line_offset}")
        offsets.append(line_offset)
        counts.append(words)
        unique = set()
        for i in range(at + 1, len(row), 4):
            kind, target, pos, scope = row[i:i + 4]
            if (not _OFFSET.fullmatch(target) or pos not in (b"n", b"v", b"a", b"r")
                    or not _WORD_SLOTS.fullmatch(scope)):
                raise ValueError("invalid_princeton_pointer")
            dest = int(target)
            left, right = int(scope[:2], 16), int(scope[2:], 16)
            if left or right:
                if not 1 <= left <= words or not right:
                    raise ValueError("invalid_princeton_word_slot")
                if pos == b"n":
                    lexical_refs.append(dest)
                    lexical_slots.append(right)
                skipped_lexical += 1
                continue
            if pos != b"n" or kind not in _CODES:
                if pos == b"n":
                    semantic_refs.append(dest)
                if kind in _CODES:
                    raise ValueError("non_noun_taxonomy_pointer")
                skipped_semantic += 1
                continue
            pair = _CODES[kind], dest
            if pair in unique or dest == line_offset:
                raise ValueError("duplicate_or_reflexive_noun_pointer")
            unique.add(pair)
        for kind, dest in sorted(unique, key=lambda pair: (_ORDER[pair[0]], pair[1])):
            kinds.append(kind)
            targets.append(dest)
        up_ends.append(starts[-1] + sum(kind in (0, 2) for kind, _ in unique))
        down_ends.append(starts[-1] + sum(kind < 4 for kind, _ in unique))
        starts.append(len(targets))
    if not offsets:
        raise ValueError("empty_princeton_noun_data")
    index = {offset: i for i, offset in enumerate(offsets)}
    try:
        for dest in semantic_refs:
            index[dest]
        for dest, slot in zip(lexical_refs, lexical_slots, strict=True):
            if slot > counts[index[dest]]:
                raise ValueError("invalid_princeton_target_word_slot")
        for i, dest in enumerate(targets):
            targets[i] = index[dest]
    except KeyError as error:
        raise ValueError("dangling_princeton_noun_pointer") from error
    _verify_acyclic(starts, targets, kinds, (0, 2))
    _verify_acyclic(starts, targets, kinds, (1, 3))
    return NounGraph(*map(_readonly, (offsets, starts, targets, kinds, up_ends, down_ends)),
                     skipped_lexical, skipped_semantic)


def verified_noun_graph():
    meta = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if (meta["schema"], meta["release"], meta["source"]) != ("pwn-noun-taxonomy.1", "3.0", PROVENANCE):
        raise ValueError("invalid_princeton_manifest")
    raw, license_bytes = SOURCE.read_bytes(), NOTICE.read_bytes()
    for file, data in ((SOURCE, raw), (NOTICE, license_bytes)):
        item = meta["artifacts"][file.name]
        if (len(data), sha256(data).hexdigest()) != (item["bytes"], item["sha256"]):
            raise ValueError(f"princeton_artifact_mismatch: {file.name}")
    graph = parse_noun_data(raw)
    if graph.digest() != meta["index_sha256"]:
        raise ValueError("princeton_index_mismatch")
    return graph


_graph = None
_lock = Lock()


def bundled_noun_graph():
    global _graph
    if _graph is None:
        with _lock:
            if _graph is None:
                _graph = verified_noun_graph()
    return _graph
