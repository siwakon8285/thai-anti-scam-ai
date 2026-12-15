"""Build evidence-bearing lattice paths from a compiled lexical snapshot."""

from dataclasses import dataclass, field, replace
import re
from typing import TYPE_CHECKING
from weakref import ref

from .orthography import Evidence, _class
from .resources import Entry
from .vocabulary import SOURCE as WORD_LIST_SOURCE
from .wordnet import WordNetLimit, synset_id

if TYPE_CHECKING:
    from .noun_inference import NounProof


@dataclass(frozen=True, slots=True, weakref_slot=True)
class Lexeme:
    surface: str = field(repr=False)
    entry: Entry
    evidence: Evidence
    transform: str | None = None
    inference: "NounProof | None" = None

    @property
    def start(self):
        return self.evidence.nfc_span[0]

    @property
    def end(self):
        return self.evidence.nfc_span[1]


_issued_edges = {}
_lattices = {}


def _issue_edges(source, knowledge, edges):
    """Bind exact producer-owned edges without serializing live authority."""
    for edge in edges:
        key = id(edge)
        _issued_edges[key] = (ref(edge, lambda _, key=key: _issued_edges.pop(key, None)), source, knowledge)


def edge_is_issued(edge, source, knowledge):
    record = _issued_edges.get(id(edge))
    return record is not None and record[0]() is edge and record[1] is source and record[2] is knowledge


def lattice_snapshot(source):
    record = _lattices.get(id(source))
    return record[1] if record is not None and record[0]() is source else None


_LEGACY_ELONGATION = frozenset(("มาก", "เหนื่อย", "สนุก", "เบื่อ"))
_EXPRESSIVE_CLASSES = {"AFFECT": "ELONGATED_AFFECT", "DEGREE": "ELONGATED_DEGREE"}
_OPAQUE = re.compile(r'https?://[^\s“”"]+|[a-zA-Z_][a-zA-Z_0-9.-]*|[0-9๐-๙]+(?:[.,:/-][0-9๐-๙]+)*')
_NAME_SLOT = re.compile(r'(?:^|["“]\s*|(?:ผม|ฉัน|ดิฉัน|เรา)\s*)ชื่อ')


class CapacityLimit(Exception):
    """A complete set of readings could not be enumerated within the budget."""

    def __init__(self, *, partial_lattice=None):
        super().__init__()
        self.partial_lattice = partial_lattice


def _protect(text):
    name = _NAME_SLOT.search(text)
    protected = {m.start(): m.end() for m in _OPAQUE.finditer(text)}
    if name:
        # The experimental grammar has no authority to interpret name payloads.
        return {0: len(text)}
    return protected


def _elongated(text, end, entry, transform, boundaries, knowledge):
    rule = _EXPRESSIVE_CLASSES.get(entry.kind)
    final = entry.canonical[-1]
    if transform or not rule or end == len(text) or text[end] != final:
        return None
    if _class(final) not in ("CONSONANT", "VOWEL"):
        return None
    stop = end + 1
    while stop < len(text) and text[stop] == final:
        stop += 1
    if stop not in boundaries:
        return None
    before_degree = entry.kind == "AFFECT" and any(
        end in boundaries and any(row.entry.kind == "DEGREE" and row.entry.status == "GROUNDED"
                                  for row in rows)
        for end, rows in knowledge.matches(text, stop)
    )
    if stop - end >= 2 or entry.canonical in _LEGACY_ELONGATION or before_degree:
        return stop, replace(entry, register="EXPRESSIVE"), rule
    return None


def build_lattice(view, max_edges, knowledge):
    text = view.nfc
    ends = {cluster.span[0]: cluster.span[1] for cluster in view.clusters}
    boundaries = {*ends, len(text)}
    protected = iter(_protect(text).items())
    left, right = next(protected, (len(text), len(text)))
    graph = {}
    exported = []

    def materialize(start, choices):
        return tuple(Lexeme(text[start:end], entry, view.span(start, end), transform)
                     for end, entry, transform in choices)

    def append(bucket, choice):
        if len(exported) + len(options) + len(observed) >= max_edges:
            partial = (*exported, *materialize(start, observed), *materialize(start, options))
            _issue_edges(view, knowledge, partial)
            raise CapacityLimit(partial_lattice=partial)
        bucket.append(choice)

    for start, cluster_end in ends.items():
        while right <= start and left < len(text):
            left, right = next(protected, (len(text), len(text)))
        if left < start < right:
            continue
        char = text[start]
        observed = []
        options = []
        if start == left:
            append(options, (right, Entry("", "OPAQUE", ""), None))
        elif char.isspace():
            append(options, (cluster_end, Entry("", "SPACE", ""), None))
        elif char in '"“”':
            append(options, (cluster_end, Entry(char, "QUOTE", char), None))
        elif char in "?!.," or char == "…":
            append(options, (cluster_end, Entry(char, "PUNCTUATION", char), None))
        else:
            for end, rows in knowledge.matches(text, start):
                if end > left:
                    break
                for row in rows:
                    entry, transform = row.entry, row.variant
                    if entry.status == "LEXICAL_ONLY":
                        if end in boundaries:
                            append(observed, (end, entry, transform))
                    else:
                        if end in boundaries:
                            append(options, (end, entry, transform))
                        if expanded := _elongated(text, end, entry, transform, boundaries, knowledge):
                            if expanded[0] <= left:
                                append(options, expanded)
            if not options:
                append(options, (cluster_end, Entry("", "UNKNOWN", ""), None))
        edges = materialize(start, options)
        exported.extend(materialize(start, observed))
        graph[start] = edges
        exported.extend(edges)
    _issue_edges(view, knowledge, exported)
    key = id(view)
    if key not in _lattices:
        _lattices[key] = (ref(view, lambda _: _lattices.pop(key, None)), knowledge)
    elif _lattices[key][1] is not knowledge:
        # A detached caller must specify its authority before building different
        # snapshots on the same view. A Candidate cannot choose the issuer later.
        _lattices[key] = (_lattices[key][0], None)
    return graph, tuple(exported)


def resource_boundaries(view, graph, gaps, knowledge, vocabulary, wordnet, *, max_edges, max_steps, usage=None):
    """Issue exact span observations without granting a lexical category."""
    evidence = []
    text = view.nfc
    step_limit = max_steps
    boundaries = (*graph, len(text))
    if any(edge.entry.kind in ("OPAQUE", "QUOTE") for edges in graph.values() for edge in edges):
        return ()
    try:
        for index, start in enumerate(boundaries[:-1]):
            for end_index in range(index + 1, len(boundaries)):
                stop = boundaries[end_index]
                if any(edge.entry.kind in ("SPACE", "PUNCTUATION") for edge in graph[boundaries[end_index - 1]]):
                    break
                if max_steps <= 0:
                    raise CapacityLimit
                max_steps -= 1
                left = text[start:stop]
                from_list = bool(vocabulary and vocabulary.prefix(left, limit=1))
                from_net = bool(wordnet and wordnet.has_prefix(left))
                if not from_list and not from_net:
                    break
                if (not any(start < end and lo < stop for lo, end in gaps)
                        or any(edge.end == stop and edge.entry.kind != "UNKNOWN" for edge in graph[start])):
                    continue
                listed = from_list and vocabulary.contains(left)
                if from_net and not max_steps:
                    raise CapacityLimit
                offsets = wordnet.exact(left, max_steps=max_steps) if from_net else ()
                max_steps -= len(offsets)
                if not listed and not offsets:
                    continue
                if len(evidence) >= max_edges:
                    raise CapacityLimit
                sources = [name for present, name in ((listed, WORD_LIST_SOURCE), (offsets, "OMW_THA_NICT")) if present]
                entry = Entry(left, "UNKNOWN", "", source=" + ".join(sources), status="LEXICAL_ONLY",
                              arguments=tuple(map(synset_id, offsets)), source_review="BOUNDARY_ONLY")
                evidence.append(Lexeme(left, entry, view.span(start, stop)))
    except (CapacityLimit, WordNetLimit):
        raise CapacityLimit(partial_lattice=tuple(evidence)) from None
    finally:
        if usage is not None:
            usage.update(boundary_steps=step_limit - max_steps, boundary_edges=len(evidence))
        _issue_edges(view, knowledge, evidence)
    return tuple(evidence)


def incorporate_boundaries(graph, evidence):
    """Retain alternate spans and enrich UNKNOWN edges covering identical spans."""
    merged = dict(graph)
    for edge in evidence:
        alternatives = merged[edge.start]
        merged[edge.start] = (*tuple(prior for prior in alternatives
                                    if not (prior.entry.kind == "UNKNOWN" and prior.end == edge.end)), edge)
    return merged


def paths(graph, end, max_paths):
    # Every edge advances. Linked paths avoid copying all prefixes at each step.
    stack = [(0, None)]
    completed = 0
    while stack:
        index, chain = stack.pop()
        if index == end:
            completed += 1
            if completed > max_paths:
                raise CapacityLimit
            sequence = []
            while chain is not None:
                item, chain = chain
                sequence.append(item)
            yield tuple(reversed(sequence))
        else:
            options = graph.get(index, ())
            if len(stack) + len(options) + completed > max_paths:
                raise CapacityLimit
            stack.extend((edge.end, (edge, chain)) for edge in reversed(options))
