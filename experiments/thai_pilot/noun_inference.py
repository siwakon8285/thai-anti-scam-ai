"""Role-scoped, exact-surface hypotheses backed by the licensed noun graph."""

from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path
import json
from weakref import ref

from .knowledge import _load_object
from .knowledge_r15 import grounded_knowledge
from .lexicon import Lexeme
from .noun_graph import SOURCE, NounGraph, NounRelation, bundled_noun_graph
from .orthography import Evidence
from .phrases import NUMERAL_KINDS, cardinal, classifier_classes, counted_part
from .resources import Entry
from .vocabulary import _SELF_NAME
from .wordnet import WordNetLimit, synset_id


ANCHORS = Path(__file__).with_name("noun_anchors_r16.json")
COUNTED_PREDICATES = frozenset(("POSSESS", "ACQUIRE"))
_CUES = frozenset(("OPAQUE", "QUOTE", "PUNCTUATION", "PERSON", "RELATION", "NEG",
                   "WH", "POLAR_OPEN", "POLAR_QUESTION", "QUESTION", "MODAL", "ABILITY"))


@dataclass(frozen=True, slots=True)
class Anchor:
    label: str
    synset: str
    source_lemma: str
    concept: str = ""
    predicate: str = ""
    role: str = ""
    competing_domain: str = ""


@dataclass(frozen=True, slots=True)
class NounProof:
    surface: str
    evidence: Evidence
    synset: str
    anchor: Anchor
    path: tuple[NounRelation, ...]
    head_span: tuple[int, int]

    def licenses(self, edge, predicate, role, scope):
        return (scope == "DIRECT" and edge.evidence.nfc_span == self.head_span
                and (predicate, role) == (self.anchor.predicate, self.anchor.role))


@dataclass(frozen=True, slots=True, weakref_slot=True)
class GraphEdgeWitness:
    """The exact operands and graph records used to derive an inferred edge."""

    edge: Lexeme
    head: Lexeme
    proof: NounProof
    evidence: Evidence
    head_evidence: Evidence
    anchor: Anchor
    path: tuple[NounRelation, ...]
    graph: NounGraph

    def matches(self):
        synset = self.path[0].concept if self.path else self.anchor.synset
        return (self.edge.inference is self.proof
                and self.edge.evidence is self.proof.evidence is self.evidence
                and self.head.evidence is self.head_evidence
                and self.proof.anchor is self.anchor and self.proof.path is self.path
                and self.proof.synset == synset and self.proof.surface == self.edge.surface
                and self.proof.head_span == self.head_evidence.nfc_span)

    def supports(self, frame):
        predicate = frame.concept if self.head.entry.kind == "VERB" else frame.predicate
        evidence_ids = {id(piece) for piece in frame.evidence}
        if (not self.proof.licenses(self.head, predicate, self.anchor.role, frame.scope)
                or id(self.evidence) not in evidence_ids or id(self.head_evidence) not in evidence_ids):
            return False
        if predicate == "PREFER":
            return self.anchor.role == "THEME" and frame.object == self.edge.entry.concept
        if predicate not in COUNTED_PREDICATES:
            return True

        # The counted witness licenses the inferred noun as THEME. Recover
        # the amount from the owned lexical operands rather than trusting the
        # redundant quantity values on the Frame and the nominal phrase.
        phrase = frame.argument_phrase
        if (self.anchor.role != "THEME" or phrase is None or phrase.head is not self.edge
                or frame.object != self.edge.entry.concept):
            return False
        quantities = tuple(part for part in phrase.parts if part.kind == "QUANTITY")
        if len(quantities) != 1:
            return False
        part, = quantities
        if len(part.lexemes) < 2 or any(id(edge.evidence) not in evidence_ids for edge in part.lexemes):
            return False
        unit = part.lexemes[-1]
        if self.anchor.label not in classifier_classes(unit):
            return False
        lexical = counted_part(part.lexemes[:-1], unit)
        return lexical is not None and lexical.quantity == part.quantity == frame.quantity


@dataclass(frozen=True, slots=True)
class GraphObservation:
    surface: str
    synset: str
    evidence: Evidence
    direct: tuple[NounRelation, ...]
    classes: tuple[str, ...]


@lru_cache(maxsize=1)
def reviewed_anchors():
    graph = bundled_noun_graph()
    knowledge = grounded_knowledge()
    with ANCHORS.open(encoding="utf-8") as stream:
        doc = json.load(stream, object_pairs_hook=_load_object)
    if (doc["schema"], doc["release"], doc["review"], doc["notice"]) != (
        "thai-pwn-noun-anchors.1", "3.0", "PROJECT_REVIEWED", "third_party/princeton_wordnet/LICENSE"
    ):
        raise ValueError("invalid_noun_anchor_manifest")
    anchors = tuple(Anchor(**row) for row in doc["anchors"])
    labels = {a.label: a for a in anchors}
    if len(anchors) != len(labels):
        raise ValueError("duplicate_noun_anchor")
    with SOURCE.open("rb") as stream:
        for anchor in anchors:
            index = graph.index(anchor.synset)
            if index is None:
                raise ValueError("invalid_anchor_synset")
            stream.seek(graph.offsets[index])
            row = stream.readline().partition(b"|")[0].split()
            end = 4 + 2 * int(row[3], 16)
            if anchor.source_lemma.encode() not in row[4:end:2]:
                raise ValueError("anchor_source_lemma_mismatch")
            if anchor.predicate:
                if anchor.role == "THEME":
                    licensed = knowledge.complements.get(anchor.predicate, {}).get(anchor.concept) == anchor.predicate
                else:
                    licensed = (anchor.role == "DESTINATION" and anchor.predicate == "MOVE"
                                and anchor.concept in knowledge.places)
                if not licensed:
                    raise ValueError("invalid_anchor_role")
                if anchor.competing_domain and (
                        anchor.competing_domain not in labels or labels[anchor.competing_domain].role):
                    raise ValueError("invalid_competing_noun_domain")
            elif anchor.role or anchor.concept or anchor.competing_domain:
                raise ValueError("unsupported_anchor_metadata")
    return anchors


def _classes(search, sid, anchors, *, diagnostic=False):
    paths = {sid: (), **dict(search.paths(sid, allow_instance=diagnostic))}
    return tuple((anchor, paths[anchor.synset]) for anchor in anchors if anchor.synset in paths)


def _counted_anchors(text, lexemes, anchors, search):
    """Find existing numeral/classifier seams, with an optional prior cue for acquisition."""
    opaque = tuple(edge for edge in lexemes if edge.entry.kind == "OPAQUE")
    if opaque and (len(opaque) != 1 or cardinal(opaque[0].surface) is None):
        return {}

    def before(position):
        while position and text[position - 1].isspace():
            position -= 1
        return position

    by_end = defaultdict(list)
    for edge in lexemes:
        by_end[edge.end].append(edge)
    seams = defaultdict(set)
    for unit in lexemes:
        if unit.entry.kind != "CLASSIFIER" or not (labels := classifier_classes(unit)):
            continue
        frontier = [(before(unit.start), ())]
        while frontier:
            right, suffix = frontier.pop()
            for edge in by_end[right]:
                if edge.entry.kind not in NUMERAL_KINDS:
                    continue
                # Charge the whole candidate numeral scanned by counted_part.
                search.spend(1 + len(suffix))
                numbers = (edge, *suffix)
                left = before(edge.start)
                if edge.entry.kind == "CARDINAL_WORD" and not opaque:
                    frontier.append((left, numbers))
                if (not opaque or numbers == opaque) and counted_part(numbers, unit):
                    seams["POSSESS", left].update(labels)
                    seams["ACQUIRE", left].update(labels)
                    for cue in by_end[left]:
                        if cue.entry.kind == "ASPECT" and cue.entry.concept == "PRIOR":
                            search.spend()
                            seams["ACQUIRE", before(cue.start)].update(labels)
    return {key: tuple(replace(anchor, predicate=key[0], role="THEME")
                       for anchor in anchors if (not anchor.role or anchor.label == "DRINK") and anchor.label in labels)
            for key, labels in seams.items()}


_produced_witnesses = {}


def graph_witness_is_produced(witness, origin, snapshot):
    binding = _produced_witnesses.get(id(witness))
    return (binding is not None and binding[0]() is witness and binding[1]() is origin
            and binding[2] is origin.view and binding[3] is snapshot)


def infer_edges(view, lexemes, knowledge, wordnet, mappings, search, anchors, *, origin, preference_spans=None):
    """Yield each completed graph witness with its deduplication key."""
    text = view.nfc
    if _SELF_NAME.match(text) or any(edge.entry.kind == "QUOTE" for edge in lexemes):
        return
    preference = preference_spans is not None
    if preference:
        # ANIMAL is the reviewed domain anchor. The new license is restricted
        # to its use as the theme of a direct preference statement.
        anchors = tuple(replace(anchor, predicate="PREFER", role="THEME")
                        for anchor in anchors if anchor.label == "ANIMAL" and not anchor.role)
    counted = (_counted_anchors(text, lexemes, anchors, search)
               if not preference and any(edge.entry.kind in COUNTED_PREDICATES for edge in lexemes) else {})
    opaque = any(edge.entry.kind == "OPAQUE" for edge in lexemes)
    if opaque and not counted:
        return
    counted_heads = {kind for kind, _ in counted}
    eligible = {anchor.predicate for anchor in anchors if anchor.role}
    domains = {anchor.label: anchor.synset for anchor in anchors if not anchor.role}
    heads = [edge for edge in lexemes if edge.entry.sense_id and edge.entry.status == "GROUNDED"
             and (edge.entry.kind in counted_heads
                  or not opaque and ((preference and edge.entry.kind == "PREFER")
                                     or (edge.entry.kind == "VERB" and edge.entry.concept in eligible)
                                     or (edge.entry.kind == "MOVE" and edge.entry.concept == "DESTINATION"
                                         and "MOVE" in eligible)))]
    forbidden = [(edge.start, edge.end) for edge in lexemes if edge.entry.kind in _CUES]
    boundaries = [cluster.span[1] for cluster in view.clusters]
    for head in heads:
        predicate = head.entry.kind if head.entry.kind in COUNTED_PREDICATES | {"MOVE", "PREFER"} else head.entry.concept
        active = tuple(a for a in anchors if a.predicate == predicate)
        start = head.end
        while start < len(text) and text[start].isspace():
            start += 1
        for i in range(bisect_right(boundaries, start), len(boundaries)):
            search.spend()
            end = boundaries[i]
            lemma = text[start:end]
            if not wordnet.has_prefix(lemma):
                break
            role_anchors = counted.get((predicate, end), ()) if predicate in COUNTED_PREDICATES else active
            if (not role_anchors or any(row.entry.status == "GROUNDED" for row in knowledge.exact(lemma))
                    or preference and (start, end) not in preference_spans
                    or any(start <= a and b <= end for a, b in forbidden)):
                continue
            try:
                offsets = wordnet.exact(lemma, max_steps=max(1, search.remaining))
            except WordNetLimit:
                search.spend(search.remaining + 1)
            search.spend(len(offsets))
            if any((lemma, offset) in mappings for offset in offsets):
                continue
            readings = {synset_id(offset) for offset in offsets if offset.endswith("-n")}
            classified = {sid: _classes(search, sid, role_anchors) for sid in sorted(readings)}
            unresolved = [sid for sid, matches in classified.items() if not matches]
            if preference and (len(readings) != len(offsets) or unresolved):
                continue
            for sid, matches in classified.items():
                offset = sid.rsplit(":", 1)[1]
                for anchor, path in matches:
                    if anchor.competing_domain and any(
                        domains[anchor.competing_domain] in {other, *(target for target, _ in search.paths(other))}
                        for other in unresolved
                    ):
                        continue
                    evidence = view.span(start, end)
                    head_evidence = head.evidence
                    proof = NounProof(lemma, evidence, sid, anchor, path, head_evidence.nfc_span)
                    entry = Entry(lemma, "NOUN", lemma, source="THAI_WORDNET_PRINCETON_ANCHOR",
                                  sense_id=f"omw-tha:pwn3.0:{offset}:{lemma}", status="GRAPH_INFERRED")
                    key = start, end, sid, anchor.label, head.evidence.nfc_span
                    edge = Lexeme(lemma, entry, evidence, inference=proof)
                    witness = GraphEdgeWitness(edge, head, proof, evidence, head_evidence, anchor, path, search.graph)
                    identity = id(witness)
                    _produced_witnesses[identity] = (
                        ref(witness, lambda _, identity=identity: _produced_witnesses.pop(identity, None)),
                        ref(origin), view, knowledge,
                    )
                    yield key, witness


def observations(associations, search, anchors=()):
    results = []
    for item in associations:
        if item.pos != "n":
            continue
        search.spend()
        if search.graph.index(item.synset_id) is None:
            continue
        direct = search.graph.direct(item.synset_id)
        search.spend(len(direct))
        categories = tuple(a.label for a, _ in _classes(search, item.synset_id, anchors, diagnostic=True)) if anchors else ()
        results.append(GraphObservation(item.surface, item.synset_id, item.evidence, direct, categories))
    return tuple(results)
