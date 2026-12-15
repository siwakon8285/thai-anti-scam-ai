"""Immutable directed relations over identified concepts, with bounded paths."""

from collections import defaultdict, deque
from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter
from types import MappingProxyType


_HIERARCHY = frozenset(("IS_A", "INSTANCE_OF"))
RELATION_TYPES = _HIERARCHY | {"RELATED", "SYNONYM", "ANTONYM", "MERONYM", "ENTAILS", "BROADER", "CONTRAST"}


class GraphLimit(Exception):
    """A complete graph lookup could not be produced within its budget."""


@dataclass(frozen=True, slots=True)
class GraphEdge:
    concept: str
    relation: str
    target: str
    provenance: str


@dataclass(frozen=True, slots=True)
class ConceptGraph:
    nodes: frozenset[str]
    _outgoing: MappingProxyType
    _incoming: MappingProxyType
    _hierarchy: MappingProxyType

    @classmethod
    def build(cls, nodes, edges):
        nodes = frozenset(nodes)
        if any(type(node) is not str or not node for node in nodes):
            raise ValueError("invalid_concept_node")
        incoming, outgoing, hierarchy = defaultdict(list), defaultdict(list), defaultdict(list)
        seen = set()
        for edge in edges:
            if (type(edge) is not GraphEdge or edge.concept not in nodes or edge.target not in nodes
                    or edge.concept == edge.target or edge.relation not in RELATION_TYPES
                    or type(edge.provenance) is not str or not edge.provenance):
                raise ValueError("invalid_concept_edge")
            key = edge.concept, edge.relation, edge.target
            if key in seen:
                raise ValueError("duplicate_concept_edge")
            seen.add(key)
            incoming[edge.target].append(edge)
            outgoing[edge.concept].append(edge)
            if edge.relation in _HIERARCHY:
                hierarchy[edge.concept].append(edge)
        try:
            TopologicalSorter({node: tuple(edge.target for edge in values)
                               for node, values in hierarchy.items()}).prepare()
        except CycleError as error:
            raise ValueError("cyclic_concept_hierarchy") from error

        def freeze(index):
            return MappingProxyType({key: tuple(sorted(values, key=lambda edge: (
                edge.relation, edge.concept, edge.target, edge.provenance))) for key, values in index.items()})

        return cls(nodes, freeze(outgoing), freeze(incoming), freeze(hierarchy))

    def direct(self, concept, *, incoming=False):
        """Incoming edges retain the original direction and relation type."""
        return (self._incoming if incoming else self._outgoing).get(concept, ())

    def ancestors(self, concept, *, allow_instance=False, max_steps=4096, max_depth=64):
        """Return shortest deterministic paths. INSTANCE_OF first is opt-in."""
        if (type(max_steps) is not int or max_steps < 1 or type(max_depth) is not int or max_depth < 1
                or type(allow_instance) is not bool):
            raise ValueError("invalid_graph_lookup")
        queue = deque([(concept, ())])
        seen = {concept}
        results = []
        while queue:
            current, path = queue.popleft()
            for edge in self._hierarchy.get(current, ()):
                max_steps -= 1
                if max_steps < 0:
                    raise GraphLimit
                if edge.relation == "INSTANCE_OF" and (path or not allow_instance):
                    continue
                if edge.target in seen:
                    continue
                if len(path) >= max_depth:
                    raise GraphLimit
                seen.add(edge.target)
                proof = (*path, edge)
                results.append((edge.target, proof))
                queue.append((edge.target, proof))
        return tuple(results)
