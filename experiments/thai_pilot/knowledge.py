"""Validated lexical resources and immutable, reusable lookup snapshots."""

from bisect import bisect_left
from collections import defaultdict, deque
from dataclasses import asdict, dataclass, fields
from hashlib import sha256
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path
from threading import Lock
import re
from types import MappingProxyType
from unicodedata import normalize
from weakref import WeakKeyDictionary

from thai_ai.normalization import normalize_text

from .resources import Entry
from .concept_graph import ConceptGraph


SCHEMA = "thai-lexical-kb.1"
BUNDLED = Path(__file__).with_name("project_lexicon.jsonl")
SUPPLEMENT = BUNDLED.with_name("semantic_r13.jsonl")
SEMANTIC = BUNDLED.with_name("semantic_r14.jsonl")
PLACE_CLASS = "@PLACE"
_ID = re.compile(r"[A-Za-z0-9_.:-]+")
_CLASS = re.compile(r"[A-Z][A-Z_0-9]*")
_REGISTERS = frozenset(("UNMARKED", "POLITE", "CASUAL", "EXPRESSIVE", "FAMILIAR", "VULGAR"))
_REVIEW = frozenset(("PROJECT_REVIEWED", "OWNER_APPROVED", "SYNTHETIC"))


@dataclass(frozen=True, slots=True)
class Source:
    id: str
    version: str
    license: str
    origin: str
    review: str
    review_ref: str = ""
    sha256: str = ""


@dataclass(frozen=True, slots=True)
class Word:
    id: str
    canonical: str
    kind: str
    source: str


@dataclass(frozen=True, slots=True)
class Sense:
    id: str
    lexeme: str
    status: str
    concept: str = ""
    definition: str = ""
    arguments: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Form:
    surface: str
    sense: str
    register: str
    variant: str | None = None
    source: str = ""


@dataclass(frozen=True, slots=True)
class ConceptRelation:
    concept: str
    relation: str
    target: str


class ConceptLimit(Exception):
    """The traversal budget could not cover all reachable IS_A edges."""


def _ancestor_paths(relations, concept, max_steps=None):
    queue = deque([(concept, ())])
    found = {concept}
    while queue:
        current, path = queue.popleft()
        for relation in relations.get(current, ()):
            if max_steps is not None:
                max_steps -= 1
                if max_steps < 0:
                    raise ConceptLimit
            if relation.relation != "IS_A":
                continue
            if relation.target not in found:
                found.add(relation.target)
                next_path = (*path, relation)
                queue.append((relation.target, next_path))
                yield relation.target, next_path


@dataclass(frozen=True, slots=True)
class Complement:
    predicate: str
    theme: str
    result: str


@dataclass(frozen=True, slots=True)
class Place:
    concept: str


_TYPES = {"source": Source, "lexeme": Word, "sense": Sense, "form": Form,
          "relation": ConceptRelation, "complement": Complement, "place": Place}


@dataclass(frozen=True, slots=True)
class Resource:
    version: str
    sources: tuple[Source, ...]
    lexemes: tuple[Word, ...]
    senses: tuple[Sense, ...]
    forms: tuple[Form, ...]
    relations: tuple[ConceptRelation, ...]
    complements: tuple[Complement, ...]
    places: tuple[Place, ...]

    def iter_jsonl(self):
        def encode(row):
            return json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"

        yield encode({"type": "manifest", "schema": SCHEMA, "version": self.version})
        for kind, records in (("source", self.sources), ("lexeme", self.lexemes), ("sense", self.senses),
                              ("form", self.forms), ("relation", self.relations),
                              ("complement", self.complements), ("place", self.places)):
            names = tuple(field.name for field in fields(_TYPES[kind]))
            for record in records:
                yield encode({"type": kind, **{name: getattr(record, name) for name in names}})

    def to_jsonl(self):
        return "".join(self.iter_jsonl())


def _checked_id(value):
    if type(value) is not str or not _ID.fullmatch(value):
        raise ValueError("invalid_id")
    return value


def _text(value, *, optional=False):
    if type(value) is not str:
        raise ValueError("invalid_text")
    clean = normalize_text(value).matching_text
    if not clean and not optional:
        raise ValueError("empty_text")
    return clean


def _token(value):
    word = _text(value)
    if any(char.isspace() for char in word):
        raise ValueError("invalid_surface")
    return word


def _load_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate_json_field")
        obj[key] = value
    return obj


def _record(kind, row):
    if kind in ("source", "lexeme", "sense"):
        row["id"] = _checked_id(row["id"])
    if kind == "source":
        row["version"] = _checked_id(row["version"])
        if row["review"] not in _REVIEW:
            raise ValueError("source_review_required")
        for key in ("license", "origin"):
            row[key] = _text(row[key])
        for key in ("review_ref", "sha256"):
            row[key] = _text(row.get(key, ""), optional=True)
        if row["sha256"] and not re.fullmatch(r"[a-f0-9]{64}", row["sha256"]):
            raise ValueError("invalid_source_digest")
        if row["review"] == "OWNER_APPROVED" and (
                not row["review_ref"] or not row["sha256"] or not row["origin"].startswith("https://")):
            raise ValueError("external_provenance_required")
    elif kind == "lexeme":
        row["canonical"] = _token(row["canonical"])
        row["source"] = _checked_id(row["source"])
        if type(row["kind"]) is not str or not _CLASS.fullmatch(row["kind"]):
            raise ValueError("invalid_lexical_class")
    elif kind == "sense":
        row["lexeme"] = _checked_id(row["lexeme"])
        row["definition"] = _text(row.get("definition", ""), optional=True)
        row["concept"] = _text(row.get("concept", ""), optional=True)
        args = row.get("arguments", [])
        if type(args) is not list:
            raise ValueError("invalid_arguments")
        row["arguments"] = tuple(map(_checked_id, args))
        if len(set(args)) != len(args):
            raise ValueError("duplicate_argument")
        status = row["status"]
        if status == "LEXICAL_ONLY":
            if row["concept"] or row["arguments"]:
                raise ValueError("lexical_only_has_semantics")
        elif status != "GROUNDED" or not row["concept"]:
            raise ValueError("invalid_grounded_sense")
    elif kind == "form":
        row["surface"] = _token(row["surface"])
        row["sense"] = _checked_id(row["sense"])
        if row["register"] not in _REGISTERS:
            raise ValueError("unknown_register")
        if row.get("variant") is not None:
            row["variant"] = _checked_id(row["variant"])
        if row.get("source", "") != "":
            row["source"] = _checked_id(row["source"])
    else:
        row = {field: _text(value) for field, value in row.items()}
    return _TYPES[kind](**row)


def read_resource(stream):
    """Read local JSONL. Reject malformed rows without emitting their text."""
    records = defaultdict(list)
    version = None
    for line_number, line in enumerate(stream, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, object_pairs_hook=_load_object)
            if type(row) is not dict:
                raise ValueError("expected_record")
            kind = row.pop("type")
            if version is None:
                if kind != "manifest" or set(row) != {"schema", "version"} or row["schema"] != SCHEMA:
                    raise ValueError("invalid_manifest")
                version = _checked_id(row["version"])
            else:
                records[kind].append(_record(kind, row))
        except (ValueError, TypeError, KeyError, RecursionError) as error:
            raise ValueError(f"invalid lexical resource at line {line_number}") from error
    if version is None or not records["source"] or not records["form"]:
        raise ValueError("empty_lexical_resource")
    return Resource(version, *(tuple(records[kind]) for kind in _TYPES))


@dataclass(frozen=True, slots=True)
class Binding:
    surface: str
    entry: Entry
    variant: str | None


def _group(items, key):
    groups = defaultdict(list)
    for item in items:
        groups[key(item)].append(item)
    return MappingProxyType({value: tuple(rows) for value, rows in groups.items()})


def _unique(index, key, value, reason):
    if key in index:
        raise ValueError(reason)
    index[key] = value


def _trie(surfaces):
    transitions = [{}]
    terminals = [()]
    for surface, entries in surfaces.items():
        index = 0
        for char in surface:
            node = transitions[index]
            if char not in node:
                node[char] = len(transitions)
                transitions.append({})
                terminals.append(())
            index = node[char]
        terminals[index] = entries
    return tuple(map(MappingProxyType, transitions)), tuple(terminals)


@dataclass(frozen=True, slots=True, eq=False, weakref_slot=True)
class KnowledgeBase:
    resources: tuple[Resource, ...]
    digest: str
    entries: tuple[Binding, ...]
    complements: MappingProxyType
    places: frozenset[str]
    class_paths: MappingProxyType
    _surface: MappingProxyType
    _canonical: MappingProxyType
    _classes: MappingProxyType
    _senses: MappingProxyType
    _concepts: MappingProxyType
    _relations: MappingProxyType
    _sorted_surfaces: tuple[str, ...]
    _transitions: tuple[MappingProxyType, ...]
    _terminals: tuple[tuple[Binding, ...], ...]
    concept_graph: ConceptGraph | None = None

    def exact(self, surface):
        return self._surface.get(normalize("NFC", surface), ())

    def canonical(self, word):
        return self._canonical.get(normalize("NFC", word), ())

    def lexical_class(self, kind):
        return self._classes.get(kind, ())

    def sense(self, id):
        return self._senses.get(id, ())

    def semantic_concept(self, id):
        return self._concepts.get(normalize("NFC", id), ())

    def related_concepts(self, id):
        return self._relations.get(normalize("NFC", id), ())

    def ancestor_paths(self, concept, *, max_steps=4096):
        if type(max_steps) is not int or max_steps < 1:
            raise ValueError("invalid_concept_budget")
        return _ancestor_paths(self._relations, normalize("NFC", concept), max_steps)

    def ancestors(self, concept, *, max_steps=4096):
        return tuple(target for target, _ in self.ancestor_paths(concept, max_steps=max_steps))

    def prefix(self, text, *, limit=None):
        if limit is not None and (type(limit) is not int or limit < 0):
            raise ValueError("invalid_prefix_limit")
        text = normalize("NFC", text)
        index = bisect_left(self._sorted_surfaces, text)
        results = []
        while index < len(self._sorted_surfaces) and (limit is None or len(results) < limit):
            word = self._sorted_surfaces[index]
            if not word.startswith(text):
                break
            results.extend(self._surface[word] if limit is None else self._surface[word][:limit - len(results)])
            index += 1
        return tuple(results)

    def orthographic_alternatives(self, surface):
        seen = dict.fromkeys(row.entry.sense_id for row in self.exact(surface))
        surface = normalize("NFC", surface)
        return tuple(row for id in seen for row in self.sense(id) if row.surface != surface)

    def matches(self, text, start):
        """Yield successive end offsets and terminal edges for normalized input."""
        index = 0
        for offset in range(start, len(text)):
            index = self._transitions[index].get(text[offset])
            if index is None:
                break
            if rows := self._terminals[index]:
                yield offset + 1, rows


def _bindings(resources, base):
    sources, words, senses, word_keys, sense_keys, seen_forms = {}, {}, {}, {}, {}, {}
    entries = []
    canonical_forms = set()
    for resource in resources:
        local_sources = frozenset(source.id for source in resource.sources)
        for source in resource.sources:
            _unique(sources, source.id, source, "duplicate_source")
        for word in resource.lexemes:
            if word.source not in sources:
                raise ValueError("unknown_lexical_source")
            _unique(words, word.id, word, "duplicate_lexeme")
            _unique(word_keys, (word.canonical, word.kind), word.id, "conflicting_lexeme")
        for sense in resource.senses:
            if sense.lexeme not in words:
                raise ValueError("unknown_sense_lexeme")
            _unique(senses, sense.id, sense, "duplicate_sense")
            signature = (sense.lexeme, sense.status, sense.concept,
                         sense.definition if sense.status == "LEXICAL_ONLY" else "")
            _unique(sense_keys, signature, sense.id, "conflicting_sense")
        for form in resource.forms:
            if form.sense not in senses:
                raise ValueError("unknown_form_sense")
            sense = senses[form.sense]
            word = words[sense.lexeme]
            source_id = form.source or word.source
            if source_id not in sources:
                raise ValueError("unknown_form_source")
            source = sources[source_id]
            if form.variant is None:
                if form.surface != word.canonical:
                    raise ValueError("noncanonical_form_requires_variant")
                canonical_forms.add(sense.id)
            _unique(seen_forms, (form.surface, form.sense), True, "duplicate_normalized_form")
            if base is not None and resource is resources[-1]:
                _check_supplement(form, word, sense, source, local_sources, base)
            entries.append(Binding(
                form.surface, Entry(word.canonical, word.kind, sense.concept, form.register, source.id,
                                    sense.arguments, word.id, sense.id, sense.status, sense.definition, source.version,
                                    source.license, source.origin, source.review, source.review_ref, source.sha256),
                form.variant))
    if canonical_forms != senses.keys() or {s.lexeme for s in senses.values()} != words.keys():
        raise ValueError("missing_canonical_form_or_sense")
    return tuple(entries)


def _check_supplement(form, word, sense, source, local_sources, base):
    if source.id not in local_sources:
        raise ValueError("supplement_requires_source")
    if sense.status != "GROUNDED":
        return
    if any(row.entry.status == "GROUNDED" for row in base.exact(form.surface)):
        raise ValueError("supplement_conflicts_with_base")
    if form.variant and word.kind in ("PARTICLE", "PERSON") and base.sense(sense.id):
        return  # A local form may inherit an existing closed-class sense.
    if word.kind == "NOUN" and sense.concept == word.canonical and not sense.arguments:
        return
    if (word.kind not in ("AFFECT", "VERB", "NOUN") or not any(
            row.entry.kind == word.kind and row.entry.arguments == sense.arguments
            for row in base.semantic_concept(sense.concept))):
        raise ValueError("unreviewed_supplement_grounding")


def _semantic_indexes(resources, entries):
    concepts = _group((row for row in entries if row.entry.status == "GROUNDED"), lambda row: row.entry.concept)
    nouns = {row.entry.concept for row in entries if row.entry.status == "GROUNDED" and row.entry.kind == "NOUN"}
    verbs = {row.entry.concept for row in entries if row.entry.status == "GROUNDED" and row.entry.kind == "VERB"}
    relations, complements, places = {}, defaultdict(dict), {}
    for part in resources:
        for relation in part.relations:
            if relation.concept not in concepts or relation.target not in concepts or relation.target == relation.concept:
                raise ValueError("invalid_concept_relation")
            if relation.relation == "IS_A" and {relation.concept, relation.target} - nouns:
                raise ValueError("invalid_class_reference")
            _unique(relations, (relation.concept, relation.relation, relation.target), relation, "duplicate_relation")
        for item in part.complements:
            if item.predicate not in verbs or item.theme not in nouns or item.result not in verbs:
                raise ValueError("invalid_complement_reference")
            if item.result != item.predicate and item.predicate != "DO":
                raise ValueError("unsupported_complement_lowering")
            _unique(complements[item.predicate], item.theme, item.result, "conflicting_complement")
        for place in part.places:
            if place.concept not in nouns:
                raise ValueError("invalid_place_reference")
            _unique(places, place.concept, True, "duplicate_place")
    by_concept = _group(relations.values(), lambda item: item.concept)
    class_paths = _inherit_classes(by_concept, complements, places)
    immutable_complements = MappingProxyType({key: MappingProxyType(value) for key, value in complements.items()})
    return concepts, by_concept, immutable_complements, frozenset(places), class_paths


def _inherit_classes(relations, complements, places):
    parents = {child: tuple(row.target for row in rows if row.relation == "IS_A")
               for child, rows in relations.items() if any(row.relation == "IS_A" for row in rows)}
    try:
        TopologicalSorter(parents).prepare()
    except CycleError as error:
        raise ValueError("cyclic_concept_class") from error
    # Always inherit from explicit licenses, so compile order cannot change the evidence.
    explicit_places = frozenset(places)
    declared = {predicate: frozenset(theme for theme, result in entries.items() if result == predicate)
                for predicate, entries in complements.items()}
    paths = {}
    for child in parents:
        for ancestor, path in _ancestor_paths(relations, child):
            if ancestor in explicit_places and child not in places:
                places[child] = True
                paths[PLACE_CLASS, child] = path
            for predicate, themes in declared.items():
                if ancestor in themes and child not in complements[predicate]:
                    complements[predicate][child] = predicate
                    paths[predicate, child] = path
    return MappingProxyType(paths)


def build_knowledge(resource, *, base=None):
    """Validate references and publish the complete snapshot atomically by returning it."""
    if type(resource) is not Resource or base is not None and type(base) is not KnowledgeBase:
        raise TypeError("invalid_knowledge_resource")
    resources = (*base.resources, resource) if base is not None else (resource,)
    snapshot = _build_snapshot(resources, base)
    if base is not None and base.concept_graph is not None:
        from .knowledge_r15 import attach_project_graph
        return attach_project_graph(snapshot)
    return snapshot


@dataclass(frozen=True, slots=True, eq=False)
class SnapshotAuthority:
    graph_fingerprint: str


_authorities = WeakKeyDictionary()
_authority_lock = Lock()


def snapshot_authority(knowledge):
    with _authority_lock:
        return _authorities.get(knowledge)


def _finalize_snapshot(snapshot):
    graph = snapshot.concept_graph
    manifest = {
        "policy": "thai-pilot-effective-graph.1",
        # Keep compiler binding precedence and the paths that justified permissions.
        "entries": [(row.surface, asdict(row.entry), row.variant) for row in snapshot.entries],
        "complements": {key: dict(values) for key, values in snapshot.complements.items()},
        "places": sorted(snapshot.places),
        "class_paths": [(key, [asdict(edge) for edge in path]) for key, path in sorted(snapshot.class_paths.items())],
        "relations": {key: [asdict(edge) for edge in values] for key, values in snapshot._relations.items()},
        "graph": None if graph is None else [sorted(graph.nodes),
                [asdict(edge) for node in sorted(graph.nodes) for edge in graph.direct(node)]],
    }
    encoded = json.dumps(manifest, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    with _authority_lock:
        _authorities.setdefault(snapshot, SnapshotAuthority(sha256(encoded).hexdigest()))
    return snapshot


def _build_snapshot(resources, base=None):
    entries = _bindings(resources, base)
    concepts, relations, complements, places, class_paths = _semantic_indexes(resources, entries)
    surfaces = _group(entries, lambda row: row.surface)
    transitions, terminals = _trie(surfaces)
    digest = sha256()
    for part in resources:
        for line in part.iter_jsonl():
            digest.update(line.encode("utf-8"))
    return _finalize_snapshot(KnowledgeBase(
        resources, digest.hexdigest(), entries, complements, places, class_paths, surfaces,
        _group(entries, lambda row: row.entry.canonical), _group(entries, lambda row: row.entry.kind),
        _group(entries, lambda row: row.entry.sense_id), concepts, relations,
        tuple(sorted(surfaces)), transitions, terminals,
    ))


def load_knowledge(path, *, base=None):
    with Path(path).open(encoding="utf-8") as stream:
        return build_knowledge(read_resource(stream), base=base)


_default = None
_pilot = None
_semantic = None
_default_lock = Lock()


def default_knowledge():
    global _default
    if _default is None:
        with _default_lock:
            if _default is None:
                _default = load_knowledge(BUNDLED)
    return _default


def pilot_knowledge():
    global _pilot
    if _pilot is None:
        base = default_knowledge()
        with _default_lock:
            if _pilot is None:
                _pilot = load_knowledge(SUPPLEMENT, base=base)
    return _pilot


def semantic_knowledge():
    global _semantic
    if _semantic is None:
        base = pilot_knowledge()
        with _default_lock:
            if _semantic is None:
                _semantic = load_knowledge(SEMANTIC, base=base)
    return _semantic
