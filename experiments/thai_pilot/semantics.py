"""Inspect WordNet associations and trace project-grounded compatibility."""

from bisect import bisect_right
from dataclasses import dataclass
import json
from pathlib import Path
from threading import Lock
from types import MappingProxyType
from unicodedata import normalize

from .knowledge import _load_object, semantic_knowledge
from .knowledge_r15 import MAPPINGS as R15_MAPPINGS, grounded_knowledge
from .vocabulary import _SELF_NAME
from .wordnet import Association, SOURCE_ID, VERSION, WordNetLimit, bundled_wordnet, synset_id


MAPPINGS = Path(__file__).with_name("concept_mappings_r14.json")


@dataclass(frozen=True, slots=True)
class Mapping:
    sense: str
    concept: str
    kind: str


def read_mappings(stream, wordnet, knowledge, *, version="project.r14"):
    resource = json.load(stream, object_pairs_hook=_load_object)
    if (type(resource) is not dict or set(resource) != {
            "schema", "version", "source", "wordnet_version", "review", "mappings"}
            or tuple(resource[key] for key in ("schema", "version", "source", "wordnet_version", "review"))
            != ("thai-concept-mapping.1", version, SOURCE_ID, VERSION, "PROJECT_REVIEWED")
            or type(resource["mappings"]) is not list):
        raise ValueError("invalid_concept_mapping_manifest")
    mappings = {}
    for row in resource["mappings"]:
        if type(row) is not dict or set(row) != {"lemma", "offset", "sense", "kind"} or any(
                type(value) is not str for value in row.values()):
            raise ValueError("invalid_concept_mapping_record")
        lemma = normalize("NFC", row["lemma"])
        offset, sense, kind = row["offset"], row["sense"], row["kind"]
        if kind not in ("EXACT", "BROADER") or offset not in wordnet.exact(lemma):
            raise ValueError("unknown_association_or_mapping_kind")
        bindings = knowledge.sense(sense)
        if (not bindings or bindings[0].entry.status != "GROUNDED"
                or kind == "EXACT" and not any(binding.surface == lemma for binding in bindings)):
            raise ValueError("invalid_grounded_mapping_target")
        entry = bindings[0].entry
        if entry.kind != "NOUN" or not offset.endswith("-n"):
            raise ValueError("unsupported_mapping_pos")
        key = lemma, offset
        if key in mappings:
            raise ValueError("conflicting_concept_mapping")
        mappings[key] = Mapping(sense, entry.concept, kind)
    return MappingProxyType(mappings)


_mappings = None
_expanded = None
_mapping_lock = Lock()


def bundled_mappings():
    global _mappings
    if _mappings is None:
        wordnet, knowledge = bundled_wordnet(), semantic_knowledge()
        with _mapping_lock:
            if _mappings is None:
                with MAPPINGS.open(encoding="utf-8") as stream:
                    _mappings = read_mappings(stream, wordnet, knowledge)
    return _mappings


def expanded_mappings():
    global _expanded
    if _expanded is None:
        existing = bundled_mappings()
        wordnet, knowledge = bundled_wordnet(), grounded_knowledge(graph=False)
        with _mapping_lock:
            if _expanded is None:
                with R15_MAPPINGS.open(encoding="utf-8") as stream:
                    added = read_mappings(stream, wordnet, knowledge, version="project.r15")
                if existing.keys() & added.keys():
                    raise ValueError("conflicting_concept_mapping")
                _expanded = MappingProxyType({**existing, **added})
    return _expanded


def _selected_senses(result):
    selected = None
    for index in result.selected_indices:
        edges = {(edge.start, edge.end, edge.entry.sense_id)
                 for edge in result.candidates[index].lexical_path if edge.entry.sense_id}
        selected = edges if selected is None else selected & edges
    return selected or set()


def inspect_associations(result, wordnet, mappings, max_steps):
    text = result.view.nfc
    if _SELF_NAME.match(text):
        return ()
    blocked = bytearray(len(text))
    spans = {(0, len(text)), *result.unknown}
    starts = dict(result.unknown)
    for edge in result.lexemes:
        if edge.entry.kind == "OPAQUE":
            blocked[edge.start:edge.end] = b"\x01" * (edge.end - edge.start)
        elif edge.entry.sense_id:
            spans.add((edge.start, edge.end))
            if edge.entry.kind in ("NOUN", "VERB", "AFFECT"):
                starts[edge.start] = min(edge.end, starts.get(edge.start, edge.end))

    def spend(count=1):
        nonlocal max_steps
        max_steps -= count
        if max_steps < 0:
            raise WordNetLimit

    ends = [cluster.span[1] for cluster in result.view.clusters]
    for start, first_end in starts.items():
        if any(blocked[start:first_end]):
            continue
        for i in range(bisect_right(ends, first_end), len(ends)):
            spend()
            end = ends[i]
            left = ends[i - 1]
            if text[left:end].isspace() or any(blocked[left:end]):
                break
            if not wordnet.has_prefix(text[start:end]):
                break
            spans.add((start, end))
    targets = {(start, end, text[start:end]): "EXACT_SURFACE" for start, end in spans if start < end}
    for item in result.spelling:
        if item.decision == "ACCEPTED" and item.kind != "BOUNDARY":
            targets.setdefault((*item.evidence.nfc_span, item.canonical), "ACCEPTED_SPELLING")
    selected = _selected_senses(result)
    inferred = {(proof.evidence.nfc_span, proof.synset) for proof in result.graph_inferences}
    observations = []
    for (start, end, lemma), basis in sorted(targets.items()):
        if any(blocked[start:end]):
            continue
        # Charge for the lookup and every returned association.
        spend()
        offsets = wordnet.exact(lemma, max_steps=max(1, max_steps))
        spend(len(offsets))
        if not offsets:
            continue
        evidence = result.view.span(start, end)
        for offset in offsets:
            mapping = mappings.get((lemma, offset))
            decision = "ASSOCIATED_ONLY"
            if mapping is not None and mapping.kind == "EXACT" and (start, end, mapping.sense) in selected:
                decision = "SELECTED_PROJECT_SENSE"
            elif ((start, end), synset_id(offset)) in inferred:
                decision = "SELECTED_GRAPH_SENSE"
            observations.append(Association(
                lemma, synset_id(offset), offset[-1], evidence,
                mapping.kind if mapping else "UNRESOLVED", decision,
                f"omw-tha:pwn{VERSION}:{offset}:{lemma}",
                mapping.sense if mapping else None, mapping.concept if mapping else None, basis=basis,
            ))
    return tuple(observations)


def used_class_relations(result):
    selected = tuple(result.candidates[index].concept_evidence for index in result.selected_indices)
    if not selected:
        return ()
    first, *others = selected
    return tuple(relation for relation in first if all(relation in path for path in others))
