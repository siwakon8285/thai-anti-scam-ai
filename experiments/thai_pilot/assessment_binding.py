"""Validate an assessment against the lexical proof and clause of its selected owner."""

from dataclasses import dataclass, fields

from .admission import AdmissionReport, Check, RoleCheck, RoleReport, SnapshotEnvelope
from .concept_graph import GraphEdge
from .evidence_validation import inline_layout, phrase_is_owned, role_authorities, source_coverage
from .features import (EventAttachment, EventComposition, Modifier, Operator, SituatedEvent, TemporalAttachment,
                       event_modifier, licenses_operator)
from .grammar import Cursor, clause_link_allowed, fragment_slots
from .knowledge import ConceptRelation
from .lexicon import Lexeme
from .model import (
    Act, AssessedFrame, AssessmentEvidenceRefs, Candidate, Frame, QualityAssessment, Relation, UnresolvedReference,
    candidate_structure_issue,
)
from .noun_graph import NounRelation
from .noun_inference import Anchor, NounProof
from .orthography import Cluster, Evidence, TextView, is_nonempty_span
from .phrases import NUMERAL_KINDS, NominalPhrase, PhrasePart, quantity_part
from .pragmatics import PragmaticEvidence
from .resources import Entry
from .source_binding import CandidateOwner, CandidateValidation, SourceSelection, owner_invocation, path_deletions
from .sufficiency import independent_reading


_PERSONS = frozenset(("SPEAKER", "ADDRESSEE", "THIRD_PARTY"))
_REFS = {
    "subject": ("PERSON", "NOUN"), "quality": ("QUALITY",), "negation": ("NEG",),
    "copula": ("COPULA",), "role_head": ("ROLE_NOUN",),
}
_EVIDENCE_PATH = "assessment.evidence_refs."
_CLAUSE_LINKS = frozenset(("COORDINATION", "CONTRAST", "CORRECTION", "CAUSE", "TEMPORAL", "ELABORATION"))
_IMMUTABLE_RECORDS = frozenset((
    Act, Anchor, AssessedFrame, AssessmentEvidenceRefs, Candidate, Cluster, ConceptRelation, Entry,
    EventAttachment, EventComposition, Evidence, Frame, GraphEdge, Lexeme, Modifier, NominalPhrase, NounProof, SituatedEvent,
    NounRelation, Operator, PhrasePart, PragmaticEvidence, QualityAssessment, Relation, TextView,
    TemporalAttachment, UnresolvedReference,
))


@dataclass(frozen=True, slots=True)
class AssessmentProposal:
    owner: CandidateOwner | None
    frame: AssessedFrame
    acts: tuple[Act, ...]
    relations: tuple[Relation, ...]
    independent_boundary: Relation | None = None


@dataclass(frozen=True, slots=True)
class RelationProof:
    relation: Relation
    source: Act
    target: Act
    cue: Lexeme


@dataclass(frozen=True, slots=True)
class AssessmentProof:
    owner: CandidateOwner
    frame: AssessedFrame
    clause: Act
    relation_bindings: tuple[RelationProof, ...]
    slots: tuple[tuple[str, Lexeme], ...]
    role_proofs: tuple = ()

    @property
    def relations(self):
        return tuple(binding.relation for binding in self.relation_bindings)

    @property
    def paths(self):
        paths = assessment_paths(self.frame, (name for name, _ in self.slots))
        if self.relations:
            paths = (*paths, "owner.relations")
        if any(relation.qualifier == "INDEPENDENT" for relation in self.relations):
            paths = (*paths, "knowledge.snapshot", "knowledge.snapshot_digest")
        return paths

    def resolve(self, path):
        if path == "owner.acts":
            return (self.clause,)
        if path == "owner.relations" and self.relations:
            return self.relations
        if path == "frame.polarity":
            return self.frame.polarity
        if path == "assessment.attachment":
            return self.frame.assessment.attachment
        if path == "assessment.modifier_polarity":
            return self.frame.assessment.modifier_polarity
        if path.startswith(_EVIDENCE_PATH):
            return dict(self.slots)[path.removeprefix(_EVIDENCE_PATH)]
        if path in ("knowledge.snapshot", "knowledge.snapshot_digest"):
            snapshot = owner_invocation(self.owner).snapshot
            return snapshot if path == "knowledge.snapshot" else snapshot.digest
        if len(self.role_proofs) == 1:
            role, = self.role_proofs
            if path == "fragment.authority.snapshot":
                return owner_invocation(self.owner).snapshot.digest
            role_paths = {
                "fragment.authority.predicate": role.predicate,
                "fragment.authority.license": role.license_kind,
                "fragment.authority.valency": role.predicate.entry.arguments,
                "fragment.authority.complements": role.complements,
                "fragment.argument.reference": role.reference,
            }
            return role_paths[path]
        raise KeyError(path)


@dataclass(frozen=True, slots=True)
class AssessmentAdmission:
    reason: str
    proof: AssessmentProof | None = None
    report: AdmissionReport | None = None

    @property
    def semantic_proof(self):
        return self.report.S.witness if self.report is not None else None


def assessment_paths(frame, slots):
    polarity = ("assessment.modifier_polarity" if frame.assessment.attachment == "ROLE_COMPLEMENT"
                else "frame.polarity")
    return ("owner.acts", "assessment.attachment", polarity, *(_EVIDENCE_PATH + name for name in slots))


def _owns(items, record):
    return any(item is record for item in items)


def _contains(act, evidence):
    start, end = evidence.nfc_span
    return act.span[0] <= start < end <= act.span[1]


def _immutable(value):
    """Check just the records consumed by assessment, without copying owner records."""
    kind = type(value)
    if value is None or kind in (str, int, bool):
        return True
    if kind in (tuple, frozenset):
        return all(_immutable(item) for item in value)
    return kind in _IMMUTABLE_RECORDS and all(_immutable(getattr(value, f.name)) for f in fields(kind))


def _candidate_evidence_is_immutable(candidate):
    return (type(candidate) is Candidate and type(candidate.frames) is tuple
            and all(type(frame) in (Frame, AssessedFrame) and type(frame.evidence) is tuple
                    and all(type(piece) is Evidence and is_nonempty_span(piece.nfc_span) for piece in frame.evidence)
                    for frame in candidate.frames)
            and type(candidate.references) is tuple
            and all(type(ref) is UnresolvedReference and type(ref.evidence) is tuple
                    and all(type(piece) is Evidence and is_nonempty_span(piece.nfc_span) for piece in ref.evidence)
                    for ref in candidate.references)
            and _immutable(candidate))


def assessment_shape(frame):
    """Return licensed slot order for a direct assessment construction."""
    assessment = frame.assessment
    if (assessment is None or frame.predicate != "ATTRIBUTE" or frame.scope != "DIRECT"
            or frame.modality != "ASSERTED" or frame.embedded_modality is not None
            or frame.time is not None or frame.aspect is not None or frame.degree is not None
            or not assessment.quality_sense_id or not assessment.quality_label):
        return ()
    if assessment.attachment == "CLAUSE_PREDICATE":
        if (frame.concept != "QUALITY" or frame.actor is not None or assessment.modifier_polarity is not None
                or assessment.person is None and not frame.object
                or assessment.person is not None and (assessment.person not in _PERSONS or frame.object is not None)
                or (frame.polarity, frame.negates) not in (("POSITIVE", None), ("NEGATIVE", "PREDICATE"))):
            return ()
        head = ("subject",)
        negative = frame.polarity == "NEGATIVE"
    elif assessment.attachment == "ROLE_COMPLEMENT":
        if (frame.concept != "ROLE" or frame.actor not in _PERSONS or not frame.object or assessment.person is not None
                or assessment.modifier_polarity not in ("POSITIVE", "NEGATIVE")
                or (frame.polarity, frame.negates) != ("POSITIVE", None)):
            return ()
        head = ("subject", "copula", "role_head")
        negative = assessment.modifier_polarity == "NEGATIVE"
    else:
        return ()
    return (*head, "negation", "quality") if negative else (*head, "quality")


def _assessment_slots(frame, lexical_edges):
    order = assessment_shape(frame)
    if not order:
        return ()
    assessment = frame.assessment
    refs = assessment.evidence_refs
    if len(lexical_edges) < len(order) or any(
        getattr(refs, name) is not None for name in _REFS if name not in order
    ):
        return ()
    for index, name in enumerate(order):
        ref = getattr(refs, name)
        if (type(ref) is not int or ref != index or lexical_edges[index].entry.kind not in _REFS[name]
                or lexical_edges[index].entry.status != "GROUNDED" or not lexical_edges[index].entry.sense_id
                or lexical_edges[index].inference is not None
                or lexical_edges[index].transform in ("SPELLING_EDIT", "RESEGMENTED_EDIT")):
            return ()
    tail = lexical_edges[len(order):]
    if (tuple(edge.entry.kind for edge in tail) not in ((), ("PARTICLE",), ("PUNCTUATION",), ("PARTICLE", "PUNCTUATION"))
            or any(edge.surface == "?" for edge in tail)):
        return ()
    slots = dict(zip(order, lexical_edges))
    subject, quality = slots["subject"].entry, slots["quality"].entry
    if (assessment.quality_sense_id, assessment.quality_label) != (quality.sense_id, quality.canonical):
        return ()
    if "role_head" in slots:
        if (subject.kind, subject.concept, slots["copula"].entry.concept, slots["role_head"].entry.concept) != (
            "PERSON", frame.actor, "ROLE", frame.object
        ):
            return ()
    elif (subject.kind, subject.concept) != (
        ("PERSON", assessment.person) if assessment.person else ("NOUN", frame.object)
    ):
        return ()
    if "negation" in slots and slots["negation"].entry.concept != "NEGATIVE":
        return ()
    return tuple(slots.items())


def _assessment_clause(view, candidate, path, frame, acts):
    if (type(frame) is not AssessedFrame or type(frame.assessment) is not QualityAssessment
            or type(frame.assessment.evidence_refs) is not AssessmentEvidenceRefs
            or not _immutable(frame)
            or any(type(items) is not tuple for items in (candidate.acts, candidate.unknown, path, acts))):
        return "INVALID_EVIDENCE_RECORD", None, ()
    if (type(frame.evidence) is not tuple
            or any(type(piece) is not Evidence or not is_nonempty_span(piece.nfc_span) for piece in frame.evidence)
            or any(type(act) is not Act or not is_nonempty_span(act.span) for act in candidate.acts)
            or not all(is_nonempty_span(span) for span in candidate.unknown)
            or any(type(edge) is not Lexeme or type(edge.entry) is not Entry or type(edge.evidence) is not Evidence
                   or not is_nonempty_span(edge.evidence.nfc_span) for edge in path)):
        return "INVALID_EVIDENCE_RECORD", None, ()
    if not frame.evidence:
        return "MISSING_LEXICAL_EVIDENCE", None, ()
    if any(not _owns(candidate.acts, act) for act in acts):
        return "FOREIGN_ACT", None, ()
    clauses = [act for act in acts if act.function == "STATE" and act.antecedent_turn_id is None
               and all(_contains(act, piece) for piece in frame.evidence)]
    if len(clauses) != 1:
        return "CROSS_CLAUSE_EVIDENCE", None, ()
    clause, = clauses
    start, end = clause.span
    if any(left < end and start < right for left, right in candidate.unknown):
        return "INCOMPLETE_CLAUSE", None, ()
    clause_path = tuple(edge for edge in path if _contains(clause, edge.evidence))
    if (not clause_path or (clause_path[0].start, clause_path[-1].end) != clause.span
            or any(left.end != right.start and not inline_layout(view, left.end, right.start)
                   for left, right in zip(clause_path, clause_path[1:]))):
        return "INCOMPLETE_LEXICAL_PATH", None, ()
    if not 0 <= start < end <= len(view.nfc) or any(
        edge.evidence != view.span(edge.start, edge.end) or edge.surface != view.nfc[edge.start:edge.end]
        for edge in clause_path
    ):
        return "INVALID_RAW_NFC_EVIDENCE", None, ()
    lexical_edges = tuple(edge for edge in clause_path if edge.entry.kind != "SPACE")
    if len(lexical_edges) != len(frame.evidence) or any(
        edge.evidence is not piece for edge, piece in zip(lexical_edges, frame.evidence)
    ):
        return "FOREIGN_LEXICAL_EVIDENCE", None, ()
    slots = _assessment_slots(frame, lexical_edges)
    if not slots:
        return "INCONSISTENT_ASSESSMENT", None, ()
    if any(edge.evidence.mapping == "UNAVAILABLE" for _, edge in slots):
        return "INVALID_RAW_NFC_EVIDENCE", None, ()
    return None, clause, slots


def _event_evidence_issue(frame, path_evidence, knowledge):
    """Bind the compositional Event's roles and operators to its lexical clause."""
    event = frame.event
    clause = {id(piece): path_evidence[id(piece)] for piece in frame.evidence}
    if any(id(item.evidence) not in clause for item in (*event.operators, *event.modifiers)):
        return "FOREIGN_EVENT_EVIDENCE"
    if any(id(item.head) not in clause or item.cue is not None and id(item.cue) not in clause
           for item in getattr(event, "attachments", ())):
        return "FOREIGN_EVENT_EVIDENCE"
    themes = tuple(edge.entry for edge in clause.values()
                   if edge.entry.kind == "NOUN" and edge.entry.canonical == event.theme)
    if ((event.theme is not None and not themes)
            or (frame.object is not None and not any(theme.concept == frame.object for theme in themes))):
        return "UNLICENSED_EVENT_COMPONENT"
    specialized = knowledge.complements.get("DO", {})
    if not any(edge.entry.kind == "VERB" and edge.entry.canonical == event.verb
               and (edge.entry.concept == frame.concept
                    or edge.entry.concept == "DO" and frame.object is None
                    and any(specialized.get(theme.concept) == frame.concept for theme in themes))
               for edge in clause.values()):
        return "UNLICENSED_EVENT_COMPONENT"
    for index, operator in enumerate(event.operators):
        following = event.operators[index + 1:index + 2]
        outer = bool(following and following[0].kind == "MODAL"
                     and operator.evidence.nfc_span[1] <= following[0].evidence.nfc_span[0])
        if not licenses_operator(clause[id(operator.evidence)].entry, operator, outer_negation=outer):
            return "UNLICENSED_EVENT_COMPONENT"
    for modifier in event.modifiers:
        licensed = event_modifier(clause[id(modifier.evidence)].entry, modifier.evidence)
        if licensed is None or (modifier.kind, modifier.value, modifier.surface) != (
                licensed.kind, licensed.value, licensed.surface):
            return "UNLICENSED_EVENT_COMPONENT"
    return None


def _quantity_evidence_issue(frame, path_evidence, knowledge):
    phrase = frame.argument_phrase
    quantities = tuple(part for part in phrase.parts if part.kind == "QUANTITY") if phrase else ()
    if phrase is not None and any(part.kind == "QUANTITY" for node in phrase.constituents for part in node.parts):
        return "FOREIGN_CLASSIFIER_EVIDENCE"
    if frame.quantity is None and not quantities:
        return None
    if frame.quantity is None or len(quantities) != 1:
        return "FOREIGN_CLASSIFIER_EVIDENCE"
    part, = quantities
    head = phrase.head
    cursor = Cursor(part.lexemes)
    expected = quantity_part(cursor, head, knowledge)
    if (expected is None or cursor.rest or frame.quantity != expected.quantity or part.quantity != expected.quantity
            or type(frame.quantity[0]) is not int or type(part.quantity[0]) is not int
            or len(part.class_evidence) != len(expected.class_evidence)
            or any(actual is not canonical for actual, canonical in zip(part.class_evidence, expected.class_evidence))):
        return "FOREIGN_CLASSIFIER_EVIDENCE"

    owned = {id(piece) for piece in frame.evidence}
    if any(id(edge.evidence) not in owned for edge in (head, *part.lexemes)):
        return "FOREIGN_CLASSIFIER_EVIDENCE"
    # Check the complete cardinal run on the issued path. A suffix of a
    # multi-word cardinal can itself be a valid cardinal with another value.
    path = tuple(edge for edge in path_evidence.values() if edge.entry.kind != "SPACE")
    start = next((index for index, edge in enumerate(path) if edge is part.lexemes[0]), -1)
    if (start < 0 or head.end > part.lexemes[0].start
            or start > 0 and path[start - 1].entry.kind in NUMERAL_KINDS
            or tuple(map(id, path[start:start + len(part.lexemes)])) != tuple(map(id, part.lexemes))):
        return "FOREIGN_CLASSIFIER_EVIDENCE"
    theme = head.entry.concept
    if frame.object != theme:
        # Generic DO can lower a licensed noun theme to an activity concept.
        if (frame.object is not None or knowledge.complements.get("DO", {}).get(theme) != frame.concept
                or not any(edge.entry.kind == "VERB" and edge.entry.concept == "DO"
                           and edge.end <= head.start and id(edge.evidence) in owned for edge in path)):
            return "FOREIGN_CLASSIFIER_EVIDENCE"
    return None


def validate_candidate_evidence(owner):
    """Keep the evidence from preflight with the owner it was checked for."""
    candidate = owner.candidate
    frames = tuple(frame for frame in candidate.frames if frame.assessment is not None)
    if candidate.rules.count("S1_QUALITY_ASSESSMENT") != len(frames):
        return "MISSING_ASSESSMENT", None
    if not _candidate_evidence_is_immutable(candidate):
        return "INVALID_EVIDENCE_RECORD", None
    invocation = owner_invocation(owner)
    if invocation is None:
        return "SNAPSHOT_BINDING_MISSING", None
    owned = {id(edge) for edge in candidate.lexical_path}
    if any(not phrase_is_owned(frame.argument_phrase, owned) for frame in candidate.frames):
        return "FOREIGN_NOMINAL_EVIDENCE", None
    if not invocation.owns_event_source and any(frame.assessment is None or frame.event is not None
                                               for frame in candidate.frames):
        return "FOREIGN_EVENT_SOURCE", None
    if not frames:
        reason, coverage = source_coverage(owner.origin.view, invocation.canonical_view, candidate,
                                           path_deletions(invocation, candidate.lexical_path))
        if reason is not None:
            return reason, None
    # Both the Frame and its Event components must cite objects held by the
    # issued path. Coverage above checks their coordinates independently.
    path_evidence = {id(edge.evidence): edge for edge in candidate.lexical_path}
    for frame in candidate.frames:
        if (frame.assessment is None or frame.event is not None) and any(id(piece) not in path_evidence
                                                                         for piece in frame.evidence):
            return "FOREIGN_EVENT_EVIDENCE", None
        if frame.event is not None and (issue := _event_evidence_issue(frame, path_evidence, invocation.snapshot)):
            return issue, None
        if issue := _quantity_evidence_issue(frame, path_evidence, invocation.snapshot):
            return issue, None
    if not frames:
        roles = role_authorities(owner, invocation.snapshot)
        if any(proof is None for proof in roles):
            return "ROLE_NOT_LICENSED", None
        return None, CandidateValidation(owner, coverage, roles)
    selection = SourceSelection(owner.origin, (owner,), phase="PREFLIGHT")
    focus = selection.independent_assessment(owner) if candidate.unknown else None
    if candidate.unknown and focus is None:
        return "INCOMPLETE_ASSESSMENT_FOCUS", None
    admissions = tuple(admit_assessment(owner.origin.view, selection, AssessmentProposal(
        owner, frame, candidate.acts, candidate.relations, focus.boundary if focus else None,
    )) for frame in frames)
    denied = next((item for item in admissions if item.proof is None), None)
    if denied is not None:
        invocation.rejected_assessments.extend(item.report for item in admissions)
        return denied.reason, None
    return None, CandidateValidation(owner, assessments=admissions)


def _relation_cue_matches(view, kind, qualifier, first, second, cue):
    if (cue.entry.status != "GROUNDED" or cue.inference is not None or cue.evidence.mapping == "UNAVAILABLE"
            or cue.transform in ("SPELLING_EDIT", "RESEGMENTED_EDIT")):
        return False
    if cue.entry.kind == "LINK":
        return (kind in _CLAUSE_LINKS and cue.entry.concept == kind and bool(cue.entry.sense_id)
                and (qualifier is None or (qualifier == "UNRESOLVED_DEPENDENCY" and kind in ("COORDINATION", "CONTRAST")))
                and first.span[1] <= cue.start <= cue.end <= second.span[0]
                and not (view.nfc[first.span[1]:cue.start].strip() or view.nfc[cue.end:second.span[0]].strip()))
    if cue.entry.kind != "PUNCTUATION" or cue.entry.concept != cue.surface:
        return False
    if kind == "DISCOURSE_BOUNDARY":
        if cue.surface != "." or qualifier not in (None, "INDEPENDENT", "UNRESOLVED_DEPENDENCY"):
            return False
    elif kind != "COORDINATION" or qualifier is not None or cue.surface not in ("?", "!", ".", ","):
        return False
    # Grammar retains a punctuation separator at the end of the left clause.
    # A projection can also leave the separator immediately outside that clause.
    left_end = first.span[1]
    left_boundary = (cue.end == left_end and first.span[0] < cue.start
                     or left_end <= cue.start and not view.nfc[left_end:cue.start].strip())
    return left_boundary and cue.end <= second.span[0] and not view.nfc[cue.end:second.span[0]].strip()


def _relation_endpoints(candidate, relation):
    pointers = (relation.source, relation.target)
    if any(type(index) is not int or not 0 <= index < len(candidate.acts) for index in pointers):
        return ()
    return tuple(candidate.acts[index] for index in pointers)


def _endpoint_frame(candidate, act, *, last):
    frames = reversed(candidate.frames) if last else candidate.frames
    return next((frame for frame in frames if frame.evidence
                 and all(_contains(act, evidence) for evidence in frame.evidence)), None)


def _missing_clause_connection(view, candidate, acts, clause, bindings):
    """A licensed separator between projected clauses requires its owned Relation."""
    for left, right in zip(candidate.acts, candidate.acts[1:]):
        if (clause is not left and clause is not right or left.span[1] > right.span[0]
                or not all(_owns(acts, endpoint) for endpoint in (left, right))):
            continue
        if any((binding.source is left and binding.target is right)
               or (binding.target is left and binding.source is right) for binding in bindings):
            continue
        for cue in candidate.lexical_path:
            kind = cue.entry.concept if cue.entry.kind == "LINK" else "COORDINATION"
            if (cue.end <= len(view.nfc) and cue.surface == view.nfc[cue.start:cue.end]
                    and _relation_cue_matches(view, kind, None, left, right, cue)):
                return True
    return False


def _clause_relations(view, candidate, proposal, clause):
    if (type(candidate.relations) is not tuple or type(proposal.relations) is not tuple
            or not _immutable(candidate.relations) or not _immutable(proposal.relations)):
        return "INVALID_EVIDENCE_RECORD", ()
    related = []
    for relation in proposal.relations:
        if type(relation) is not Relation or not _owns(candidate.relations, relation):
            return "FOREIGN_RELATION", ()
        endpoints = _relation_endpoints(candidate, relation)
        if not endpoints:
            return "INVALID_RELATION_ENDPOINT", ()
        source, target = endpoints
        first, second = (target, source) if relation.kind == "CAUSE" else (source, target)
        if (abs(relation.source - relation.target) != 1 or first.span[1] > second.span[0]
                or not all(_owns(proposal.acts, act) for act in (source, target))):
            return "INVALID_RELATION_ENDPOINT", ()
        if type(relation.evidence) is not Evidence or not is_nonempty_span(relation.evidence.nfc_span):
            return "INVALID_RELATION_EVIDENCE", ()
        start, end = relation.evidence.nfc_span
        if end > len(view.nfc):
            return "INVALID_RELATION_EVIDENCE", ()
        cues = tuple(edge for edge in candidate.lexical_path if edge.evidence is relation.evidence)
        if len(cues) != 1 or relation.evidence != view.span(start, end):
            return "FOREIGN_RELATION_EVIDENCE", ()
        cue, = cues
        if (cue.surface != view.nfc[start:end]
                or not _relation_cue_matches(view, relation.kind, relation.qualifier, first, second, cue)):
            return "INVALID_RELATION_EVIDENCE", ()
        if relation.kind in ("CAUSE", "CORRECTION") and not clause_link_allowed(
            relation.kind, _endpoint_frame(candidate, first, last=True), _endpoint_frame(candidate, second, last=False),
        ):
            return "INVALID_RELATION_SEMANTICS", ()
        if relation.kind == "COORDINATION" and relation.qualifier is None:
            endpoints_frames = (_endpoint_frame(candidate, first, last=True),
                                _endpoint_frame(candidate, second, last=False))
            if any(frame is None or frame.scope != "DIRECT" or frame.modality != "ASSERTED"
                   for frame in endpoints_frames):
                return "INVALID_RELATION_SEMANTICS", ()
        if relation.qualifier == "INDEPENDENT":
            focus = independent_reading(candidate)
            if (focus is None or focus.boundary is not relation or focus.act is not clause
                    or not _owns(focus.frames, proposal.frame) or not candidate.unknown):
                return "INVALID_INDEPENDENT_BOUNDARY", ()
            fragment = target if clause is source else source
            if any(not fragment.span[0] <= left < right <= fragment.span[1] or left < end and start < right
                   for left, right in candidate.unknown):
                return "INVALID_INDEPENDENT_BOUNDARY", ()
            if any(not ref.evidence
                   or any(not _contains(fragment, piece)
                          or piece.nfc_span[0] < end and start < piece.nfc_span[1]
                          or not any(edge.evidence is piece for edge in candidate.lexical_path)
                          for piece in ref.evidence) for ref in candidate.references):
                return "INVALID_INDEPENDENT_BOUNDARY", ()
        if clause is source or clause is target:
            related.append(RelationProof(relation, source, target, cue))
    for relation in candidate.relations:
        if _owns(proposal.relations, relation):
            continue
        endpoints = _relation_endpoints(candidate, relation) if type(relation) is Relation else ()
        if not endpoints and len(proposal.acts) > 1:
            return "INVALID_RELATION_ENDPOINT", ()
        if _owns(endpoints, clause) and all(_owns(proposal.acts, act) for act in endpoints):
            return "MISSING_RELATION", ()
    if _missing_clause_connection(view, candidate, proposal.acts, clause, related):
        return "MISSING_RELATION", ()
    return None, tuple(related)


def _independence(view, selection, proposal, clause):
    owner, frame = proposal.owner, proposal.frame
    candidate = owner.candidate
    reason, relations = _clause_relations(view, candidate, proposal, clause)
    if reason:
        return reason, (), None
    boundary = proposal.independent_boundary
    if candidate.unknown:
        focus = selection.independent_assessment(owner)
        if (focus is None or focus.act is not clause or not _owns(focus.frames, frame)
                or boundary is not focus.boundary):
            return "INVALID_INDEPENDENT_BOUNDARY", (), None
    witness = None
    if boundary is not None:
        witness = next((binding for binding in relations if binding.relation is boundary
                        and binding.relation.qualifier == "INDEPENDENT"), None)
        if witness is None:
            return "INVALID_INDEPENDENT_BOUNDARY", (), None
    return None, relations, witness


def _blocked_report(selection, proposal, provenance, dependency="provenance"):
    blocked = Check.waiting(dependency)
    return AdmissionReport(selection.phase, proposal, provenance, blocked, RoleReport((), blocked), blocked, blocked)


def admit_assessment(view, selection, proposal):
    """Verify local semantics separately from composition and publication prerequisites."""
    owner, frame = proposal.owner, proposal.frame
    if issue := selection.owner_issue(view, owner):
        provenance = (Check.missing(issue, selection.phase) if owner is None
                      else Check.rejected(issue, selection.phase))
        return AssessmentAdmission(issue, report=_blocked_report(selection, proposal, provenance))
    candidate = owner.candidate
    invocation = owner_invocation(owner)
    provenance = (Check.missing("SNAPSHOT_BINDING", selection.phase) if invocation is None else Check.accepted(
        SnapshotEnvelope(invocation.snapshot, owner, owner.origin, invocation.snapshot.digest,
                         invocation.authority.graph_fingerprint, invocation.authority)))
    structural_issue = ("INVALID_EVIDENCE_RECORD" if not _candidate_evidence_is_immutable(candidate)
                        or type(view) is not TextView or not _immutable(view) else candidate_structure_issue(candidate, view))
    if structural_issue:
        return AssessmentAdmission(structural_issue, report=_blocked_report(selection, proposal, provenance, "structure"))

    semantic_issue, clause, slots = _assessment_clause(view, candidate, candidate.lexical_path, frame, proposal.acts)
    if not semantic_issue and not _owns(candidate.frames, frame):
        semantic_issue = "FOREIGN_FRAME"
    if not semantic_issue and selection.assessment_focus is not None and selection.assessment_focus is not frame:
        semantic_issue = "OUTSIDE_ASSESSMENT_FOCUS"
    if not semantic_issue and invocation is not None:
        start, end = clause.span
        if view._sources[start:end] != invocation.canonical_view._sources[start:end]:
            semantic_issue = "INVALID_COMPONENT_ORIGIN"

    boundary_issue, relations, boundary = (None, (), None) if semantic_issue else _independence(
        view, selection, proposal, clause,
    )
    if invocation is None:
        reason = semantic_issue or boundary_issue or "SNAPSHOT_BINDING_MISSING"
        return AssessmentAdmission(reason, report=_blocked_report(selection, proposal, provenance))
    fragment_licenses = tuple(fragment_slots(candidate, invocation.snapshot, view)) if candidate.unknown else ()
    if boundary is not None:
        fragment = boundary.target if boundary.source is clause else boundary.source
        if not any(span == fragment.span for span, *_ in fragment_licenses):
            boundary_issue = "UNLICENSED_BOUNDARY_ENDPOINT"

    coverage_issue, coverage = source_coverage(view, invocation.canonical_view, candidate,
                                              path_deletions(invocation, candidate.lexical_path))
    coverage_result = Check.rejected(coverage_issue, selection.phase) if coverage_issue else Check.accepted(coverage)
    role_results = tuple(
        RoleCheck((reference.role, tuple(piece.nfc_span for piece in reference.evidence)),
                  Check.accepted(role) if role is not None
                  else Check.rejected("ROLE_NOT_LICENSED", selection.phase))
        for reference, role in zip(candidate.references, role_authorities(owner, invocation.snapshot,
                                                                         slots=fragment_licenses), strict=True)
    )
    semantic = (Check.rejected(semantic_issue, selection.phase) if semantic_issue
                else Check.accepted(AssessmentProof(owner, frame, clause, (), slots)))
    if semantic_issue:
        boundary_result = Check.waiting("S")
    elif boundary_issue == "MISSING_RELATION" or candidate.unknown and proposal.independent_boundary is None:
        boundary_result = Check.missing("BOUNDARY_RELATION", selection.phase)
    elif boundary_issue:
        boundary_result = Check.rejected(boundary_issue, selection.phase)
    else:
        boundary_result = Check.accepted(boundary) if boundary is not None else Check.inapplicable("DIRECT_ASSESSMENT")
    report = AdmissionReport(selection.phase, proposal, provenance, semantic,
                             RoleReport(role_results, Check.inapplicable("ASSESSMENT_WITHOUT_FRAGMENT_ROLE")),
                             boundary_result, coverage_result)
    role_issue = "ROLE_NOT_LICENSED" if any(item.result.status == "REJECTED" for item in role_results) else None
    reason = semantic_issue or boundary_issue or coverage_issue or role_issue
    if reason:
        return AssessmentAdmission(reason, report=report)
    role_proofs = tuple(item.result.witness for item in role_results if item.result.status == "ACCEPTED")
    return AssessmentAdmission("ACCEPTED", AssessmentProof(owner, frame, clause, relations, slots, role_proofs), report)
