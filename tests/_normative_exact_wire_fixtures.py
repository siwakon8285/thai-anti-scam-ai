"""Non-Frozen inputs for normative Exact Wire conformance."""

from dataclasses import replace
from io import StringIO

from experiments.thai_pilot import Budget
from experiments.thai_pilot.assessment_binding import AssessmentProposal
from experiments.thai_pilot.grammar import parse
from experiments.thai_pilot.knowledge import (
    Complement, Form, Resource, Sense, Source, Word, _build_snapshot, read_resource,
)
from experiments.thai_pilot.lexicon import Lexeme, build_lattice, paths
from experiments.thai_pilot.model import Act, Relation, UnresolvedReference
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.resources import Entry

from .test_thai_pilot_r36_s2_p0_nonfrozen_fixtures import FOCUS, FixtureError, public


BARE = "เขาไม่ดี.ซซซ"
NOVEL_FRAGMENT = "ผมตึมปุ้มมา"


def selected_owner(result):
    if result._sources is None or len(result.selected_indices) != 1:
        raise FixtureError(f"Expected one registered owner, got {result.status}")
    record = result.candidates[result.selected_indices[0]]
    owner = result._sources.registered_owner(record)
    if owner is None:
        raise FixtureError("Selected record has no registered owner")
    return owner


def assessment_proposal(owner, frame=None):
    candidate = owner.candidate
    if frame is None:
        frame, = candidate.frames
    boundary = next((rel for rel in candidate.relations if rel.qualifier == "INDEPENDENT"), None)
    return AssessmentProposal(owner, frame, candidate.acts, candidate.relations, boundary)


def bare_record(snapshot):
    """A negative fixture. The fragment has no compiler-issued predicate or role license."""
    seed = selected_owner(public(FOCUS, snapshot)).candidate
    source = view(BARE)
    boundary = Lexeme(".", Entry(".", "PUNCTUATION", "."), source.span(8, 9))
    unknown = Lexeme("ซซซ", Entry("", "UNKNOWN", ""), source.span(9, 12))
    record = replace(
        seed,
        acts=(*seed.acts, Act("PARTIAL_ARGUMENT", (9, 12))),
        relations=(Relation("DISCOURSE_BOUNDARY", 0, 1, boundary.evidence, "INDEPENDENT"),),
        lexical_path=(*seed.lexical_path, boundary, unknown),
        unknown=((9, 12),),
        references=(UnresolvedReference("THEME", (unknown.evidence,)),),
    )
    return source, record


def role_snapshot(base, *, valency, complement):
    source = Source("wire.test", "1", "test-fixture", "Exact Wire license contrast", "SYNTHETIC")
    word = Word("wire.verb", "ตึม", "VERB", source.id)
    arguments = ("ACTOR", "THEME_REQUIRED") if valency else ("ACTOR",)
    sense = Sense("wire.verb.sense", word.id, "GROUNDED", "WIRE_ACTIVITY", arguments=arguments)
    licenses = (Complement("WIRE_ACTIVITY", "หนังสือ", "WIRE_ACTIVITY"),) if complement else ()
    resource = Resource("1", (source,), (word,), (sense,), (Form(word.canonical, sense.id, "UNMARKED"),),
                        relations=(), complements=licenses, places=())
    return _build_snapshot((*base.resources, read_resource(StringIO(resource.to_jsonl()))))


def ambiguous_snapshot(base):
    source = Source("wire.ambiguity", "1", "test-fixture", "Two licensed fragment roles", "SYNTHETIC")
    words = (Word("wire.motion", "ลูม", "MOVE", source.id),
             Word("wire.theme", "ลูมจาก", "VERB", source.id))
    senses = (Sense("wire.motion.sense", words[0].id, "GROUNDED", "ORIGIN", arguments=("ACTOR", "THEME")),
              Sense("wire.theme.sense", words[1].id, "GROUNDED", "WIRE_THEME",
                    arguments=("ACTOR", "THEME_REQUIRED")))
    forms = tuple(Form(word.canonical, sense.id, "UNMARKED") for word, sense in zip(words, senses, strict=True))
    resource = Resource("1", (source,), words, senses, forms, relations=(), complements=(), places=())
    return _build_snapshot((*base.resources, read_resource(StringIO(resource.to_jsonl()))))


def reissue_path(source, record, snapshot):
    """Reissue lexical edges in the target snapshot while leaving the old role claim unchanged."""
    graph, _ = build_lattice(source, Budget().max_edges, snapshot)
    edges = {}
    for old in record.lexical_path:
        matches = tuple(edge for edge in graph.get(old.start, ()) if edge == old)
        if len(matches) != 1 or matches[0] is old:
            raise FixtureError("Expected one newly issued, equal-valued lexical edge")
        edges[id(old)] = matches[0]
    evidence = {id(old.evidence): edges[id(old)].evidence for old in record.lexical_path}

    def reissued(piece):
        if id(piece) not in evidence:
            raise FixtureError("Expected a proof piece owned by the original lexical path")
        return evidence[id(piece)]

    reference, = record.references
    phrase = reference.phrase
    if phrase is not None:
        if phrase.head is not None or phrase.constituents:
            raise FixtureError("The resource contrast requires a flat unresolved phrase")
        phrase = replace(phrase, parts=tuple(replace(part, lexemes=tuple(edges[id(edge)] for edge in part.lexemes))
                                             for part in phrase.parts))
    return replace(
        record,
        lexical_path=tuple(edges[id(edge)] for edge in record.lexical_path),
        frames=tuple(replace(frame, evidence=tuple(map(reissued, frame.evidence))) for frame in record.frames),
        relations=tuple(replace(rel, evidence=reissued(rel.evidence)) for rel in record.relations),
        references=(replace(reference, evidence=tuple(map(reissued, reference.evidence)), phrase=phrase),),
    )


def quoted_path(text, allowed, denied=None):
    source = view(text)
    graph, _ = build_lattice(source, Budget().max_edges, allowed)
    for path in paths(graph, len(source.nfc), Budget().max_paths):
        if parse_clause(path, allowed) and (denied is None or not parse_clause(path, denied)):
            return path
    raise FixtureError("Expected a quoted lexical path with the requested license contrast")


def parse_clause(path, snapshot, **options):
    return parse(path, None, 200, snapshot, conversation_foundation=True, compositional=True, **options)

