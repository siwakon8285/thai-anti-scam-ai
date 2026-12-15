"""Compile reviewed project graph edges and reusable argument policies."""

from collections import defaultdict
from dataclasses import replace
from pathlib import Path
from threading import Lock
from types import MappingProxyType
from unicodedata import normalize
import json

from .concept_graph import RELATION_TYPES, ConceptGraph, GraphEdge, GraphLimit
from .knowledge import PLACE_CLASS, _build_snapshot, _finalize_snapshot, _load_object, read_resource, semantic_knowledge


LEXICAL = Path(__file__).with_name("semantic_r15.jsonl")
GRAPH = LEXICAL.with_name("concept_graph_r15.json")
MAPPINGS = LEXICAL.with_name("concept_mappings_r15.json")
LEXICAL_SOURCE = "R15_PROJECT_RESOURCE" 


def read_project_graph(stream, knowledge):
    resource = json.load(stream, object_pairs_hook=_load_object)
    if (type(resource) is not dict or set(resource) != {
            "schema", "version", "provenance", "review", "edges", "slots"}
            or (resource["schema"], resource["version"], resource["provenance"], resource["review"]) != (
                "thai-project-concept-graph.1", "r15.1", "R15_PROJECT_GRAPH", "PROJECT_REVIEWED")
            or type(resource["edges"]) is not list or type(resource["slots"]) is not list):
        raise ValueError("invalid_project_graph_manifest")
    nouns = {row.entry.concept for row in knowledge.lexical_class("NOUN") if row.entry.status == "GROUNDED"}
    transitive = {row.entry.concept for row in knowledge.lexical_class("VERB")
                  if row.entry.status == "GROUNDED" and (
                      {"THEME", "THEME_REQUIRED"} & set(row.entry.arguments))}
    grounded = {row.entry.concept for row in knowledge.entries if row.entry.status == "GROUNDED"}
    edges = [GraphEdge(row.concept, row.relation, row.target, part.version)
             for part in knowledge.resources for row in part.relations if row.relation in RELATION_TYPES]
    for row in resource["edges"]:
        if type(row) is not dict or set(row) != {"concept", "relation", "target"} or any(
                type(value) is not str for value in row.values()):
            raise ValueError("invalid_project_edge")
        concept, relation, target = (normalize("NFC", row[key]) for key in ("concept", "relation", "target"))
        if relation in ("IS_A", "INSTANCE_OF") and {concept, target} - nouns:
            raise ValueError("ungrounded_hierarchy_endpoint")
        edges.append(GraphEdge(concept, relation, target, resource["provenance"]))
    graph = ConceptGraph.build(grounded, edges)

    roles = defaultdict(set)
    for row in resource["slots"]:
        if type(row) is not dict or set(row) != {"predicate", "role", "concept"} or any(
                type(value) is not str for value in row.values()):
            raise ValueError("invalid_project_slot")
        predicate, role, root = (normalize("NFC", row[key]) for key in ("predicate", "role", "concept"))
        if (root not in nouns or not ((role == "THEME" and predicate in transitive and predicate != "DO")
                                    or (role == "DESTINATION" and predicate == "MOVE"))):
            raise ValueError("invalid_grounded_slot")
        key = PLACE_CLASS if role == "DESTINATION" else predicate
        if key in roles[root]:
            raise ValueError("duplicate_grounded_slot")
        roles[root].add(key)
    return graph, roles, nouns


def attach_project_graph(knowledge):
    with GRAPH.open(encoding="utf-8") as stream:
        graph, roles, nouns = read_project_graph(stream, knowledge)
    complements = defaultdict(dict, {key: dict(values) for key, values in knowledge.complements.items()})
    places = set(knowledge.places)
    paths = dict(knowledge.class_paths)
    try:
        for noun in sorted(nouns):
            # Authored grounded nouns enter only explicitly declared slots.
            for root, path in ((noun, ()), *graph.ancestors(noun)):
                for predicate in sorted(roles.get(root, ())):
                    if predicate == PLACE_CLASS:
                        if noun in places:
                            continue
                        places.add(noun)
                    else:
                        if noun in complements[predicate]:
                            continue
                        complements[predicate][noun] = predicate
                    if path:
                        paths[predicate, noun] = path
    except GraphLimit as error:
        raise ValueError("concept_slot_build_limit") from error
    return _finalize_snapshot(replace(
        knowledge, concept_graph=graph, places=frozenset(places), class_paths=MappingProxyType(paths),
        complements=MappingProxyType({key: MappingProxyType(values) for key, values in complements.items()}),
    ))


_lexical = _full = None
_lock = Lock()


def grounded_knowledge(*, graph=True):
    global _lexical, _full
    if _lexical is None or graph and _full is None:
        legacy = semantic_knowledge()
        with _lock:
            if _lexical is None:
                with LEXICAL.open(encoding="utf-8") as stream:
                    resource = read_resource(stream)
                # This path is the bundled reviewed project resource.
                _lexical = _build_snapshot((*legacy.resources, resource))
            if graph and _full is None:
                _full = attach_project_graph(_lexical)
    return _full if graph else _lexical
