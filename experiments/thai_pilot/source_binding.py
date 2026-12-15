"""In-memory source identities for Pilot Arbitration and Planner."""

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING
from weakref import ReferenceType, WeakKeyDictionary, WeakSet, ref

from thai_ai.conversation import TurnKey

from .knowledge import snapshot_authority
from .features import SituatedEvent
from .lexicon import Lexeme, _issue_edges, edge_is_issued, lattice_snapshot
from .model import AssessedFrame, Candidate, Frame, QualityAssessment, candidate_structure_issue
from .noun_graph import NounGraph
from .noun_inference import GraphEdgeWitness, graph_witness_is_produced
from .orthography import TextView, view as text_view
from .sufficiency import independent_reading

if TYPE_CHECKING:
    from .assessment_binding import AssessmentAdmission
    from .evidence_validation import RoleAuthorityProof, SourceCoverageProof


@dataclass(frozen=True, slots=True, eq=False, weakref_slot=True)
class AnalysisOrigin:
    view: TextView
    turn: TurnKey | None


@dataclass(frozen=True, slots=True, eq=False, weakref_slot=True)
class CandidateOwner:
    origin: AnalysisOrigin
    candidate: Candidate
    identity: object = field(default_factory=object, repr=False)

    @classmethod
    def from_reading(cls, origin, candidate, path):
        return cls(origin, replace(candidate, lexical_path=path))


@dataclass(frozen=True, slots=True)
class CandidateValidation:
    owner: CandidateOwner
    coverage: "SourceCoverageProof | None" = None
    roles: "tuple[RoleAuthorityProof, ...]" = ()
    assessments: "tuple[AssessmentAdmission, ...]" = ()


@dataclass(slots=True, weakref_slot=True)
class SearchEvidence:
    """Keep work in progress within the analysis that can still return it."""

    registrations: list[CandidateValidation] = field(default_factory=list)
    validated_readings: dict[CandidateOwner, None] = field(default_factory=dict)
    derived_edges: dict[int, Lexeme] = field(default_factory=dict)
    stage_readings: int = 0
    recovery_attempts: int = 0

    def record_reading(self, owner: CandidateOwner, *, new: bool):
        self.validated_readings[owner] = None
        if new:
            self.stage_readings += 1


@dataclass(slots=True)
class _Invocation:
    snapshot: object
    authority: object
    canonical_view: TextView
    owns_event_source: bool
    noun_graph: NounGraph | None = None
    graph_edges: dict[int, GraphEdgeWitness] = field(default_factory=dict)
    owners: WeakSet = field(default_factory=WeakSet)
    admitted: WeakSet = field(default_factory=WeakSet)
    construction_readings: dict[tuple[Lexeme, ...], list[tuple[tuple[Lexeme, ...], Candidate]]] = field(
        default_factory=dict
    )
    temporal_readings: dict[tuple[Lexeme, ...], list[tuple[tuple[Lexeme, ...], Candidate]]] = field(
        default_factory=dict
    )
    repairs: dict = field(default_factory=dict)
    rejected_assessments: list = field(default_factory=list)
    progress: ReferenceType[SearchEvidence] | None = None
    search_incomplete: bool = False


_invocations = WeakKeyDictionary()
_source_bindings = {}


def _bind_origin(origin, snapshot, progress=None, *, noun_graph=None):
    stamp = snapshot_authority(snapshot) if snapshot is not None else None
    if stamp is None:
        return
    source = origin.view
    key = id(source)
    binding = _source_bindings.get(key)
    if binding is not None and binding[1] is not origin.turn:
        return
    if binding is None:
        _source_bindings[key] = (ref(source, lambda _: _source_bindings.pop(key, None)), origin.turn)
    # The accumulator holds owners that refer to the origin. The weak registry
    # must not keep it alive beyond the analyzer call.
    _invocations[origin] = _Invocation(snapshot, stamp, text_view(source.raw), owns_event_source=binding is None,
                                       noun_graph=noun_graph,
                                       progress=ref(progress) if progress is not None else None)


def begin_analysis(source, turn, snapshot, *, progress=None, noun_graph=None):
    origin = AnalysisOrigin(source, turn)
    _bind_origin(origin, snapshot, progress, noun_graph=noun_graph)
    return origin


def has_analysis_binding(origin):
    return origin in _invocations


def view_has_analysis_binding(view):
    binding = _source_bindings.get(id(view))
    return binding is not None and binding[0]() is view


def search_evidence(origin):
    invocation = _invocations.get(origin)
    return invocation.progress() if invocation is not None and invocation.progress is not None else None


def mark_search_incomplete(origin):
    invocation = _invocations.get(origin)
    if invocation is not None:
        invocation.search_incomplete = True


def search_is_incomplete(origin):
    invocation = _invocations.get(origin)
    return invocation is not None and invocation.search_incomplete


def graph_witness_is_owned(origin, snapshot, witness):
    invocation = _invocations.get(origin)
    return (invocation is not None and invocation.snapshot is snapshot
            and invocation.authority is snapshot_authority(snapshot)
            and type(witness) is GraphEdgeWitness and witness.graph is invocation.noun_graph
            and graph_witness_is_produced(witness, origin, snapshot)
            and edge_is_issued(witness.head, origin.view, snapshot) and witness.matches())


def issue_graph_edges(origin, snapshot, witnesses):
    """Issue producer-owned graph edges and preserve the canonical witness on replay."""
    issued = []
    for witness in witnesses:
        if not graph_witness_is_owned(origin, snapshot, witness):
            continue
        edge = witness.edge
        registry = _invocations[origin].graph_edges
        existing = registry.setdefault(id(edge), witness)
        if existing is witness:
            if not edge_is_issued(edge, origin.view, snapshot):
                _issue_edges(origin.view, snapshot, (edge,))
            issued.append(edge)
    return tuple(issued)


def _graph_path_issue(candidate, invocation):
    path = candidate.lexical_path
    inferred = tuple(edge for edge in path if edge.inference is not None or edge.entry.status == "GRAPH_INFERRED")
    claims = candidate.graph_inferences
    if not inferred and not claims:
        return None
    if (len(inferred) != len(claims)
            or {id(edge.inference) for edge in inferred} != {id(proof) for proof in claims}):
        return "FOREIGN_GRAPH_PROOF"
    owned = {id(edge) for edge in path}
    for edge in inferred:
        witness = invocation.graph_edges.get(id(edge))
        if (witness is None or witness.edge is not edge or witness.graph is not invocation.noun_graph
                or id(witness.head) not in owned or not witness.matches()):
            return "FOREIGN_GRAPH_PROOF"
        if not any(witness.supports(frame) for frame in candidate.frames):
            return "FOREIGN_GRAPH_EVIDENCE"
    return None


def issue_candidate(owner):
    """Registration can only bind paths issued for this source and compiler snapshot."""
    invocation = _invocations.get(owner.origin)
    if invocation is None:
        return "SNAPSHOT_BINDING_MISSING"
    if not all(edge_is_issued(edge, owner.origin.view, invocation.snapshot) for edge in owner.candidate.lexical_path):
        return "FOREIGN_LEXICAL_PATH"
    if issue := _graph_path_issue(owner.candidate, invocation):
        return issue
    invocation.owners.add(owner)
    return None


_HELP_CONSTRUCTION = "HELP_BENEFACTIVE"
_HELP_CLAIM_MISSING = "HELP_CLAIM_EVIDENCE_MISSING"
_HELP_CLAIM_MISMATCH = "HELP_CLAIM_EVIDENCE_MISMATCH"
_TEMPORAL_CLAIM_MISSING = "TEMPORAL_CLAIM_EVIDENCE_MISSING"
_TEMPORAL_CLAIM_MISMATCH = "TEMPORAL_CLAIM_EVIDENCE_MISMATCH"


def _has_temporal_claim(candidate):
    return (
        any(frame.temporal or (
            frame.predicate in ("DO_ACTIVITY", "EAT", "FEEL")
            and (frame.time is not None or frame.aspect not in (None, "QUANTIFIED_PROGRESS"))
        ) for frame in candidate.frames)
        or any(relation.kind == "TEMPORAL" for relation in candidate.relations)
    )


def _has_graph_preference(candidate):
    return any(proof.anchor.predicate == "PREFER" for proof in candidate.graph_inferences)


def _has_everyday_claim(candidate):
    return (any(isinstance(frame.event, SituatedEvent) for frame in candidate.frames)
            or any(act.function == "DECLINE" for act in candidate.acts))


def record_construction_readings(origin, snapshot, path, readings, *, resource_transfer=False):
    """Keep the readings actually produced for a path with a guarded construction."""
    protected_produced = resource_transfer or any(_HELP_CONSTRUCTION in reading.rules or _has_graph_preference(reading)
                             or _has_everyday_claim(reading)
                             for reading in readings)
    temporal_produced = any(_has_temporal_claim(reading) for reading in readings)
    if not (protected_produced or temporal_produced):
        return
    invocation = _invocations.get(origin)
    if invocation is None or invocation.snapshot is not snapshot:
        return
    # Equal-valued paths need the same check, but only exact producer edges
    # can authorize a reading.
    if protected_produced:
        invocation.construction_readings.setdefault(path, []).extend((path, reading) for reading in readings)
    if temporal_produced:
        invocation.temporal_readings.setdefault(path, []).extend((path, reading) for reading in readings)


def _construction_claim_issue(invocation, candidate):
    preference = _has_graph_preference(candidate)
    everyday = _has_everyday_claim(candidate)
    resource = any(edge.entry.source_review == "BOUNDARY_ONLY" for edge in candidate.lexical_path)
    protected = everyday or preference or resource or _HELP_CONSTRUCTION in candidate.rules
    if not invocation.construction_readings and not protected:
        return None
    path = tuple(edge for edge in candidate.lexical_path if edge.entry.kind != "SPACE")
    binding = invocation.construction_readings.get(path)
    if binding is None:
        if everyday:
            return "EVERYDAY_CLAIM_EVIDENCE_MISSING"
        if preference:
            return "PREFERENCE_CLAIM_EVIDENCE_MISSING"
        if resource:
            return "RESOURCE_CLAIM_EVIDENCE_MISSING"
        return _HELP_CLAIM_MISSING if _HELP_CONSTRUCTION in candidate.rules else None

    # Registration attaches the path. Spelling recovery can subsequently
    # attach diagnostic variant indices without altering the interpretation.
    proposed = replace(candidate, lexical_path=(), spelling_variants=())
    for issued_path, produced in binding:
        if proposed != produced or any(actual is not expected
                                       for actual, expected in zip(path, issued_path, strict=True)):
            continue
        if all(
            actual is expected
            for name in ("frames", "acts", "relations", "pragmatics")
            for actual, expected in zip(getattr(proposed, name), getattr(produced, name), strict=True)
        ):
            return None
    if everyday or any(_has_everyday_claim(produced) for _, produced in binding):
        return "EVERYDAY_CLAIM_EVIDENCE_MISMATCH"
    if resource:
        return "RESOURCE_CLAIM_EVIDENCE_MISMATCH"
    return "PREFERENCE_CLAIM_EVIDENCE_MISMATCH" if preference else _HELP_CLAIM_MISMATCH


def _temporal_claim_issue(invocation, candidate):
    if not invocation.temporal_readings and not _has_temporal_claim(candidate):
        return None
    path = tuple(edge for edge in candidate.lexical_path if edge.entry.kind != "SPACE")
    readings = invocation.temporal_readings.get(path)
    if readings is None:
        return _TEMPORAL_CLAIM_MISSING if _has_temporal_claim(candidate) else None
    # Exact producer records bind the attachment to its Frame and clause, and
    # the link to its endpoints. Equal-valued copies carry no authority.
    for issued_path, produced in readings:
        if (tuple(map(id, path)) == tuple(map(id, issued_path))
                and all(tuple(map(id, getattr(candidate, name))) == tuple(map(id, getattr(produced, name)))
                        for name in ("frames", "acts", "relations"))):
            return None
    return _TEMPORAL_CLAIM_MISMATCH


def owner_invocation(owner):
    invocation = _invocations.get(owner.origin)
    if invocation is not None and owner in invocation.owners:
        return invocation
    return None


def candidate_is_admitted(owner):
    if type(owner) is not CandidateOwner:
        return False
    invocation = owner_invocation(owner)
    return (invocation is not None and owner in invocation.admitted
            and invocation.authority is snapshot_authority(invocation.snapshot)
            and all(edge_is_issued(edge, owner.origin.view, invocation.snapshot)
                    for edge in owner.candidate.lexical_path))


def _valid_candidate(item, size):
    """Apply common guards even after the grammar returned just one candidate."""
    if any(not 0 <= a < b <= size for a, b in (*item.unknown, *(act.span for act in item.acts))):
        return False
    if any(not frame.evidence or frame.polarity == "NEGATIVE" and frame.negates is None for frame in item.frames):
        return False
    if any(not 0 <= r.target < len(item.acts) or r.source is not None
           and (not 0 <= r.source < len(item.acts) or r.source == r.target) for r in item.relations):
        return False
    if any(not reference.evidence or any(
            not 0 <= evidence.nfc_span[0] < evidence.nfc_span[1] <= size for evidence in reference.evidence)
            for reference in item.references):
        return False
    return not (any(frame.scope != "DIRECT" for frame in item.frames)
                and any(act.antecedent_turn_id is not None for act in item.acts))


def admit_candidate(owner):
    """Grant selection authority only after the existing Registration checks succeed."""
    from .assessment_binding import validate_candidate_evidence

    issue = candidate_structure_issue(owner.candidate, owner.origin.view) or issue_candidate(owner)
    if issue is None:
        issue, validation = validate_candidate_evidence(owner)
    if issue is not None:
        return issue, None
    invocation = _invocations[owner.origin]
    if issue := (_construction_claim_issue(invocation, owner.candidate)
                 or _temporal_claim_issue(invocation, owner.candidate)):
        return issue, None
    if not _valid_candidate(owner.candidate, len(owner.origin.view.nfc)):
        return "INCONSISTENT_CANDIDATE", None
    invocation.admitted.add(owner)
    return None, validation


def record_repair_path(origin, path, edits):
    invocation = _invocations.get(origin)
    if invocation is not None:
        deletions = tuple(edit for edit in edits if edit.before and not edit.after)
        if deletions:
            invocation.repairs[id(path)] = path, deletions


def path_deletions(invocation, path):
    registered = invocation.repairs.get(id(path))
    return registered[1] if registered is not None and registered[0] is path else ()


def take_rejected_assessments(origin):
    invocation = _invocations.get(origin)
    if invocation is None:
        return ()
    reports = tuple(invocation.rejected_assessments)
    invocation.rejected_assessments.clear()
    return reports


@dataclass(frozen=True, slots=True)
class AnalysisSources:
    origin: AnalysisOrigin
    owners: tuple[CandidateOwner, ...]
    # Each group starts with its projected owner. The remaining readings keep
    # their own evidence in the registry without acquiring the winner's authority.
    _equivalent_groups: tuple[tuple[CandidateOwner, ...], ...] = ()
    rejected_assessments: tuple = ()
    diagnostic_registrations: tuple[CandidateValidation, ...] = field(default=(), kw_only=True)
    validated_readings: tuple[CandidateOwner, ...] = field(default=(), kw_only=True)
    search_rejections: tuple[str, ...] = field(default=(), kw_only=True)
    resource_boundaries: tuple[Lexeme, ...] = field(default=(), kw_only=True, repr=False, compare=False)
    resource_paths: tuple[tuple[Lexeme, ...], ...] = field(default=(), kw_only=True, repr=False, compare=False)

    @classmethod
    def capture(cls, origin, candidates):
        # Detached analysis can start from a lattice that has exactly one
        # compiler issuer. Candidate payloads supply no snapshot or turn grants.
        if origin not in _invocations and not view_has_analysis_binding(origin.view):
            _bind_origin(origin, lattice_snapshot(origin.view))
        invocation = _invocations.get(origin)
        existing = {id(owner.candidate): owner for owner in invocation.admitted} if invocation else {}
        owners = []
        rejections = set()
        for candidate in candidates:
            owner = existing.get(id(candidate))
            if owner is None or not candidate_is_admitted(owner):
                owner = CandidateOwner(origin, candidate)
                issue, _ = admit_candidate(owner)
                if issue is not None and not _assessment_proposal(candidate):
                    if issue in (_HELP_CLAIM_MISSING, _HELP_CLAIM_MISMATCH,
                                 _TEMPORAL_CLAIM_MISSING, _TEMPORAL_CLAIM_MISMATCH):
                        rejections.add(issue)
                    continue
            owners.append(owner)
        return cls(origin, tuple(owners), search_rejections=tuple(sorted(rejections)))

    def _registrations(self):
        return (*self.owners, *(owner for group in self._equivalent_groups for owner in group[1:]),
                *(record.owner for record in self.diagnostic_registrations))

    def registered_owner(self, candidate):
        """Resolve retained evidence without granting selection authority."""
        return next((owner for owner in self._registrations()
                     if owner.origin is self.origin and owner.candidate is candidate), None)

    def graph_proofs(self, candidate):
        """Project equivalent readings' graph proofs while their owners remain registered."""
        if not candidate.graph_inferences:
            return ()
        owner = self.registered_owner(candidate)
        if not candidate_is_admitted(owner):
            return ()
        for group in self._equivalent_groups:
            if group[0] is owner:
                return tuple(dict.fromkeys(proof for peer in group
                                            if peer.origin is self.origin and candidate_is_admitted(peer)
                                            for proof in peer.candidate.graph_inferences))
        return candidate.graph_inferences

    def owner_of_projection(self, frames, *, inspect_assessment=False):
        """Look up an already registered owner of the exact projected records."""
        if type(frames) is not tuple or not frames:
            return None
        matches = [owner for owner in self.owners if owner.origin is self.origin
                   and type(owner.candidate.frames) is tuple
                   and all(any(frame is record for record in owner.candidate.frames) for frame in frames)]
        eligible = [owner for owner in matches if candidate_is_admitted(owner)]
        if not eligible and inspect_assessment:
            eligible = [owner for owner in matches if _assessment_proposal(owner.candidate)]
        if len(eligible) == 1:
            return eligible[0]
        return None

    def select(self, candidates, *, assessment_focus=None, projection_owner=None):
        if search_is_incomplete(self.origin):
            return SourceSelection(self.origin, ())
        by_record = {}
        for owner in self._registrations():
            if owner.origin is self.origin:
                key = id(owner.candidate)
                # A conflicting registration invalidates only its own record.
                by_record[key] = None if key in by_record else owner
        offered = {id(owner.candidate) for owner in self.owners if owner.origin is self.origin}
        inspected = (by_record[id(candidate)] for candidate in candidates if id(candidate) in offered)
        owners = tuple(owner for owner in inspected
                       if owner is not None
                       and (candidate_is_admitted(owner) or _assessment_proposal(owner.candidate)))
        if assessment_focus is not None and (
            type(assessment_focus) is not AssessedFrame or len(owners) != 1 or owners[0].candidate.unknown
            or assessment_focus.assessment is None
            or not any(frame is assessment_focus for frame in owners[0].candidate.frames)
        ):
            return SourceSelection(self.origin, ())
        return SourceSelection(self.origin, owners, assessment_focus, projection_owner)


def _assessment_proposal(candidate):
    # A failed assessment can still be inspected by B1. Only the admission
    # registry can make a proposal selectable or publishable.
    return (type(candidate) is Candidate and not candidate.graph_inferences
            and not (type(candidate.lexical_path) in (tuple, list) and any(
                type(edge) is Lexeme and (edge.inference is not None
                                          or getattr(edge.entry, "status", None) == "GRAPH_INFERRED")
                for edge in candidate.lexical_path
            ))
            and type(candidate.frames) is tuple
            and any(type(frame) is AssessedFrame and type(frame.assessment) is QualityAssessment
                    for frame in candidate.frames))


@dataclass(frozen=True, slots=True)
class SourceSelection:
    origin: AnalysisOrigin
    owners: tuple[CandidateOwner, ...]
    assessment_focus: Frame | None = None
    projection_owner: CandidateOwner | None = None
    phase: str = "SELECTED"

    def admitted_owners(self, view):
        """Resolve eligibility apart from the owner records retained for assessment inspection."""
        return tuple(owner for owner in self.owners if self.publication_issue(view, owner) is None)

    def owner_issue(self, view, owner):
        """Check authority separately from the ownership of individual proof records."""
        if owner is None:
            return "MISSING_OWNER"
        if type(owner) is not CandidateOwner or not _valid_origin(self.origin) or not _valid_origin(owner.origin):
            return "INVALID_ORIGIN"
        if self.origin is not owner.origin:
            current, offered = self.origin.turn, owner.origin.turn
            if current is None or offered is None:
                return "STALE_INVOCATION"
            if current.session_id != offered.session_id:
                return "FOREIGN_SESSION"
            return "STALE_TURN" if current != offered else "STALE_ANALYSIS"
        if not any(item is owner for item in self.owners):
            return "FOREIGN_OWNER"
        if view is not self.origin.view:
            return "FOREIGN_SOURCE_VIEW"
        if search_is_incomplete(self.origin):
            return "SEARCH_INCOMPLETE"
        return None

    def publication_issue(self, view, owner):
        issue = self.owner_issue(view, owner)
        if issue is not None:
            return issue
        if not candidate_is_admitted(owner):
            return "CANDIDATE_NOT_ADMITTED"
        return None

    def independent_assessment(self, owner):
        """Resolve the focus and its dependency from the chosen owner's records."""
        if any(item is owner for item in self.owners):
            return independent_reading(owner.candidate)
        return None


def _valid_origin(origin):
    return type(origin) is AnalysisOrigin and (origin.turn is None or type(origin.turn) is TurnKey)
