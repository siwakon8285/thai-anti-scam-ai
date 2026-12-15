"""Immutable pilot results and limits."""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal

from .features import EventAttachment, EventComposition, Modifier, Operator, SituatedEvent, TemporalAttachment
from .knowledge import ConceptRelation
from .concept_graph import GraphEdge
from .lexical_evidence import LexicalNote, lexical_notes as inspect_lexical_notes
from .lexicon import Lexeme
from .orthography import Evidence, TextView, is_nonempty_span
from .pragmatics import PragmaticEvidence
from .phrases import NominalPhrase, PhrasePart
from .resources import Entry
from .noun_inference import GraphObservation, NounProof
from .spelling import Spelling
from .vocabulary import Hint, Recognition
from .wordnet import Association

if TYPE_CHECKING:
    from .admission import PublicationDecision
    from .assessment_binding import AssessmentAdmission
    from .source_binding import AnalysisSources


@dataclass(frozen=True, slots=True)
class Budget:
    max_chars: int = 2048
    max_edges: int = 8192
    max_paths: int = 128
    max_composition_steps: int = 256
    max_spelling_steps: int = 4096
    max_vocabulary_steps: int = 4096
    max_semantic_steps: int = 4096
    max_graph_steps: int = 4096
    max_reattach: int = 128

    def __post_init__(self):
        if any(type(value) is not int or value < 1
               for value in (self.max_chars, self.max_edges, self.max_paths,
                             self.max_composition_steps, self.max_spelling_steps,
                             self.max_vocabulary_steps, self.max_semantic_steps, self.max_graph_steps,
                             self.max_reattach)):
            raise ValueError("invalid_budget")


@dataclass(frozen=True, slots=True)
class ContextCue:
    predicate: str
    role: str
    turn_id: str

    def __post_init__(self):
        if any(type(value) is not str or not value for value in (self.predicate, self.role, self.turn_id)):
            raise ValueError("invalid_context_cue")


@dataclass(frozen=True, slots=True)
class AssessmentEvidenceRefs:
    """Indices into the owning Frame's evidence in lexical-path order."""

    subject: int
    quality: int
    negation: int | None = None
    copula: int | None = None
    role_head: int | None = None


@dataclass(frozen=True, slots=True)
class QualityAssessment:
    attachment: Literal["CLAUSE_PREDICATE", "ROLE_COMPLEMENT"]
    person: Literal["SPEAKER", "ADDRESSEE", "THIRD_PARTY"] | None
    quality_sense_id: str
    quality_label: str
    modifier_polarity: Literal["POSITIVE", "NEGATIVE"] | None
    evidence_refs: AssessmentEvidenceRefs


@dataclass(frozen=True, slots=True)
class Frame:
    predicate: str
    concept: str
    actor: str | None = None
    object: str | None = None
    time: str | None = None
    aspect: str | None = None
    polarity: str = "POSITIVE"
    modality: str = "ASSERTED"
    degree: str | None = None
    negates: str | None = None
    scope: str = "DIRECT"
    requested_role: str | None = None
    evidence: tuple[Evidence, ...] = ()
    direction: str | None = None
    register: str = "UNMARKED"
    expressive: bool = False
    ability: bool = False
    requested_roles: tuple[str, ...] = ()
    outcome: str | None = None
    embedded_modality: str | None = None
    recipient_label: str | None = None
    event: EventComposition | None = None
    quantity: tuple[int, str] | None = None
    question_range: str | None = None
    argument_phrase: NominalPhrase | None = None
    temporal: tuple[TemporalAttachment, ...] = field(default=(), kw_only=True, repr=False)

    @property
    def assessment(self) -> QualityAssessment | None:
        return None


@dataclass(frozen=True, slots=True)
class AssessedFrame(Frame):
    # A separate dataclass field keeps the legacy Frame's diagnostic keys intact.
    assessment: QualityAssessment = field(kw_only=True)


@dataclass(frozen=True, slots=True)
class Act:
    function: str
    span: tuple[int, int]
    antecedent_turn_id: str | None = None


@dataclass(frozen=True, slots=True)
class Relation:
    kind: str
    source: int | None
    target: int
    evidence: Evidence
    qualifier: str | None = None


@dataclass(frozen=True, slots=True)
class UnresolvedReference:
    role: str
    evidence: tuple[Evidence, ...]
    lexical_class: str | None = None
    status: str = "UNRESOLVED"
    phrase: NominalPhrase | None = None


@dataclass(frozen=True, slots=True)
class Candidate:
    frames: tuple[Frame, ...]
    acts: tuple[Act, ...]
    unknown: tuple[tuple[int, int], ...] = ()
    rules: tuple[str, ...] = ()
    relations: tuple[Relation, ...] = ()
    spelling_variants: tuple[tuple[int, ...], ...] = ()
    lexical_path: tuple[Lexeme, ...] = ()
    concept_evidence: tuple[ConceptRelation | GraphEdge, ...] = ()
    graph_inferences: tuple[NounProof, ...] = ()
    pragmatics: tuple[PragmaticEvidence, ...] = ()
    references: tuple[UnresolvedReference, ...] = ()


def candidate_structure_issue(candidate, source=None):
    """Check record shapes before using spans, indexes or nested evidence."""
    if type(candidate) is not Candidate:
        return "INVALID_CANDIDATE_RECORD"
    if any(type(records) is not tuple for records in (
        candidate.frames, candidate.acts, candidate.relations, candidate.unknown, candidate.lexical_path,
        candidate.references, candidate.rules, candidate.graph_inferences, candidate.pragmatics, candidate.concept_evidence,
    )):
        return "INVALID_CANDIDATE_RECORD"
    if any(type(rule) is not str for rule in candidate.rules):
        return "INVALID_CANDIDATE_RECORD"

    def nfc_span(span):
        return is_nonempty_span(span) and (source is None or span[1] <= len(source.nfc))

    def coordinates(piece):
        if type(piece) is not Evidence or not nfc_span(piece.nfc_span):
            return False
        if piece.mapping == "UNAVAILABLE":
            return piece.raw_span is None
        return (piece.mapping in ("EXACT", "COVERING") and is_nonempty_span(piece.raw_span)
                and (source is None or piece.raw_span[1] <= len(source.raw)))

    def evidence(pieces):
        return type(pieces) is tuple and all(coordinates(piece) for piece in pieces)

    def lexical_edge(edge):
        return (type(edge) is Lexeme and type(edge.entry) is Entry and type(edge.surface) is str
                and coordinates(edge.evidence))

    def nominal_phrase(phrase):
        pending = [(phrase, None)]
        while pending:
            node, preceding = pending.pop()
            if (type(node) is not NominalPhrase or type(node.parts) is not tuple
                    or type(node.constituents) is not tuple or node.head is not None and not lexical_edge(node.head)):
                return False
            for part in node.parts:
                if (type(part) is not PhrasePart or type(part.lexemes) is not tuple
                        or part.kind == "PROPERTY" and not part.lexemes
                        or part.child is not None and (type(part.child) is not int
                            or not 0 <= part.child < (len(node.constituents) if preceding is None else preceding))
                        or not all(lexical_edge(edge) for edge in part.lexemes)):
                    return False
            pending.extend((child, index) for index, child in enumerate(node.constituents))
        return True

    for act in candidate.acts:
        if type(act) is not Act or type(act.function) is not str or not nfc_span(act.span):
            return "INVALID_ACT_SPAN"
    if not all(nfc_span(span) for span in candidate.unknown):
        return "INVALID_UNKNOWN_SPAN"
    if not all(lexical_edge(edge) for edge in candidate.lexical_path):
        return "INVALID_LEXICAL_EVIDENCE"
    for frame in candidate.frames:
        if (type(frame) not in (Frame, AssessedFrame) or type(frame.predicate) is not str
                or type(frame.concept) is not str or not evidence(frame.evidence)):
            return "INVALID_FRAME_EVIDENCE"
        if frame.argument_phrase is not None and not nominal_phrase(frame.argument_phrase):
            return "INVALID_NOMINAL_EVIDENCE"
        if type(frame.temporal) is not tuple or any(
                type(cue) is not TemporalAttachment or cue.kind not in ("REFERENCE_TIME", "EVENT_ASPECT")
                or type(cue.value) is not str or type(cue.label) is not str or not coordinates(cue.evidence)
                for cue in frame.temporal):
            return "INVALID_TEMPORAL_EVIDENCE"
        if frame.event is not None:
            event = frame.event
            if (type(event) not in (EventComposition, SituatedEvent) or type(event.modifiers) is not tuple
                    or type(event.operators) is not tuple
                    or any(type(item) is not Modifier or item.evidence is not None and not coordinates(item.evidence)
                           for item in event.modifiers)
                    or any(type(item) is not Operator or item.evidence is not None and not coordinates(item.evidence)
                           for item in event.operators)):
                return "INVALID_EVENT_EVIDENCE"
            if type(event) is SituatedEvent and (
                    type(event.attachments) is not tuple
                    or any(type(item) is not EventAttachment or type(item.label) is not str or type(item.concept) is not str
                           or item.role not in ("DESTINATION", "LOCATION", "COMPANION")
                           or not coordinates(item.head) or item.cue is not None and not coordinates(item.cue)
                           for item in event.attachments)):
                return "INVALID_EVENT_ATTACHMENT"
    for relation in candidate.relations:
        if (type(relation) is not Relation or type(relation.kind) is not str
                or relation.qualifier is not None and type(relation.qualifier) is not str
                or not coordinates(relation.evidence)):
            return "INVALID_RELATION_EVIDENCE"
        endpoints = (relation.target,) if relation.source is None else (relation.source, relation.target)
        if (any(type(index) is not int or not 0 <= index < len(candidate.acts) for index in endpoints)
                or relation.source == relation.target):
            return "INVALID_RELATION_ENDPOINT"
    for reference in candidate.references:
        if (type(reference) is not UnresolvedReference or type(reference.role) is not str
                or not evidence(reference.evidence) or not reference.evidence):
            return "INVALID_REFERENCE_EVIDENCE"
        if reference.phrase is not None and not nominal_phrase(reference.phrase):
            return "INVALID_NOMINAL_EVIDENCE"
    if any(type(proof) is not NounProof or not nfc_span(proof.head_span) or not coordinates(proof.evidence)
           for proof in candidate.graph_inferences):
        return "INVALID_GRAPH_EVIDENCE"
    return None


@dataclass(frozen=True, slots=True)
class SemanticAuthorization:
    kind: str = "NO_SEMANTIC_GRANT"
    claims: tuple[str, ...] = ()
    question_span: tuple[int, int] | None = None


@dataclass(frozen=True, slots=True)
class Plan:
    strategy: str
    text: str
    basis: tuple[str, ...] = ()
    goal: str | None = None
    answer_availability: str | None = None
    answer_source: str | None = None
    _assessments: "tuple[AssessmentAdmission, ...]" = field(default=(), kw_only=True, repr=False, compare=False)
    _publication: "PublicationDecision | None" = field(default=None, kw_only=True, repr=False, compare=False)
    semantic_authorization: SemanticAuthorization = field(default_factory=SemanticAuthorization,
                                                            kw_only=True, compare=False)

    @property
    def publication_decision(self):
        return self._publication


@dataclass(frozen=True, slots=True)
class SearchStage:
    stage: str
    reason: str
    attempts: int
    readings: int
    limit: bool = False


@dataclass(frozen=True, slots=True)
class SearchDomain:
    status: str
    snapshot_fingerprint: str
    snapshot_digest: str
    resources: tuple[tuple[str, str, str], ...]
    producers: tuple[SearchStage, ...]
    path_scope: tuple[tuple[int, int], ...]
    path_policy: str
    role_hypotheses: tuple[str, ...]
    budgets: tuple[tuple[str, int], ...]
    consumed: tuple[tuple[str, int], ...]
    frontier: str
    paths_enumerated: int
    paths_attempted: int
    paths_completed: int
    grammar_readings: int
    admitted_owners: int
    semantic_groups: int
    rejections: tuple[tuple[str, int], ...]


@dataclass(frozen=True, slots=True)
class SemanticSufficiency:
    search: str
    lexical: str
    grammar: str
    semantics: str
    intent_resolution: str
    intents: tuple[str, ...]
    unresolved: str | None
    answer: str
    response: str


@dataclass(frozen=True, slots=True)
class ClauseDiagnostic:
    """A local grammar reading with source evidence and no publication authority."""

    span: Evidence
    boundary: Lexeme
    frames: tuple[Frame, ...]
    acts: tuple[Act, ...]
    unknown: tuple[Evidence, ...]
    lexical_path: tuple[Lexeme, ...] = field(compare=False, repr=False)


@dataclass(frozen=True, slots=True)
class Analysis:
    view: TextView
    status: str
    lexemes: tuple[Lexeme, ...]
    candidates: tuple[Candidate, ...]
    frames: tuple[Frame, ...]
    acts: tuple[Act, ...]
    issues: tuple[str, ...]
    unknown: tuple[tuple[int, int], ...]
    truncated: bool
    plan: Plan
    relations: tuple[Relation, ...] = ()
    spelling: tuple[Spelling, ...] = ()
    selected_indices: tuple[int, ...] = ()
    vocabulary: tuple[Recognition, ...] = ()
    vocabulary_hints: tuple[Hint, ...] = ()
    vocabulary_limited: bool = False
    semantic_associations: tuple[Association, ...] = ()
    concept_evidence: tuple[ConceptRelation | GraphEdge, ...] = ()
    semantic_limited: bool = False
    graph_observations: tuple[GraphObservation, ...] = ()
    graph_inferences: tuple[NounProof, ...] = ()
    graph_limited: bool = False
    graph_steps: int = 0
    graph_nodes_visited: int = 0
    recovery: tuple[SearchStage, ...] = field(default=(), compare=False)
    sufficiency: SemanticSufficiency | None = field(default=None, compare=False)
    clause_cache_hits: int = field(default=0, compare=False)
    clause_diagnostics: tuple[ClauseDiagnostic, ...] = field(default=(), kw_only=True)
    _sources: "AnalysisSources | None" = field(default=None, kw_only=True, repr=False, compare=False)
    search_domain: SearchDomain | None = field(default=None, kw_only=True, compare=False)

    @property
    def resource_boundaries(self) -> tuple[Lexeme, ...]:
        """Exact L1/L2 spans considered during lexical recovery."""
        return self._sources.resource_boundaries if self._sources is not None else ()

    @property
    def lexical_notes(self) -> tuple[LexicalNote, ...]:
        """Derive notes from the evidence available in this analysis."""
        return inspect_lexical_notes(self)

    @property
    def pragmatic_evidence(self) -> tuple[PragmaticEvidence, ...]:
        return tuple(dict.fromkeys(mark for i in self.selected_indices for mark in self.candidates[i].pragmatics))
