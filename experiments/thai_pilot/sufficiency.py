"""Reply-relevant projections over accepted, evidence-bearing readings."""

from dataclasses import dataclass, replace

from .model import Act, Candidate, Frame, Relation, SemanticSufficiency, candidate_structure_issue
from .orthography import Evidence, is_nonempty_span

_INDEPENDENT_ACTS = frozenset(("STATE", "SHARE", "REQUEST_INFO", "CONFIRM", "REQUEST_ADVICE",
                               "REQUEST_ACTION", "REQUEST_PERMISSION", "GET_ATTENTION", "GREET", "ASK_TOPIC"))
_SOCIAL_ACTS = frozenset(("GREET", "GET_ATTENTION"))

# The existing motion acknowledgement renders precisely these Frame fields.
PARTIAL_MOTION_CLAIMS = ("actor", "concept", "object", "time", "direction", "polarity", "modality", "aspect")
_SCOPE_CUES = frozenset(("NEG", "ABILITY_NEG", "MODAL", "EVIDENTIAL", "POLAR", "WH", "WH_ACTOR",
                         "WH_LOCATION", "QUOTE", "LINK", "TIME", "ASPECT", "PROGRESSIVE",
                         "CONTINUATIVE", "PHASE_PREFIX", "PHASE_SUFFIX", "STOP"))


def partial_motion_focus(candidate):
    """Identify the evidence-bearing shape supported by the existing reply."""
    if (candidate.rules != ("ACTIVITY",) or len(candidate.frames) != 1 or len(candidate.acts) != 1
            or len(candidate.unknown) != 1 or candidate.references or candidate.relations):
        return ()
    frame, = candidate.frames
    act, = candidate.acts
    start, end = candidate.unknown[0]
    if (act.function != "SHARE" or act.span != (0, start) or act.antecedent_turn_id is not None
            or frame.predicate != "DO_ACTIVITY" or frame.actor != "SPEAKER"
            or (frame.scope, frame.polarity, frame.modality) != ("DIRECT", "POSITIVE", "INTENDED")
            or frame.direction not in ("AWAY", "TOWARD")
            or any(value is not None for value in (frame.event, frame.object, frame.time, frame.aspect,
                                                   frame.negates, frame.argument_phrase))):
        return ()
    anchors = {(edge.entry.kind, edge.entry.concept) for edge in candidate.lexical_path
               if edge.entry.status == "GROUNDED"
               and any(edge.evidence is piece for piece in frame.evidence)
               and 0 <= edge.start < edge.end <= start}
    required = {("PERSON", frame.actor), ("VERB", frame.concept),
                ("MOTION", frame.direction), ("MODAL", frame.modality)}
    return required <= anchors


def safe_partial_claims(candidate, competing_edges):
    """Check dependency closure for an existing motion acknowledgement."""
    if not partial_motion_focus(candidate):
        return ()
    (start, end), = candidate.unknown
    if any(
            edge.start < end and start < edge.end and edge.entry.kind in _SCOPE_CUES
            for edge in competing_edges):
        return ()
    return PARTIAL_MOTION_CLAIMS


@dataclass(frozen=True, slots=True)
class IndependentReading:
    candidate: Candidate
    act: Act
    frames: tuple[Frame, ...]
    boundary: Relation


def independent_reading(candidate):
    """Keep the records that authorize this closed clause with its projection."""
    if (candidate_structure_issue(candidate) or len(candidate.acts) != 2 or len(candidate.relations) != 1
            or not (candidate.references or any(frame.assessment is not None for frame in candidate.frames))):
        return None
    relation, = candidate.relations
    if (type(relation) is not Relation or relation.qualifier != "INDEPENDENT"
            or type(relation.source) is not int or type(relation.target) is not int
            or (relation.source, relation.target) != (0, 1) or type(relation.evidence) is not Evidence
            or not is_nonempty_span(relation.evidence.nfc_span)):
        return None
    focus = [act for act in candidate.acts if act.function in _INDEPENDENT_ACTS]
    fragments = [act for act in candidate.acts if act.function in ("PARTIAL_ARGUMENT", "PARTIAL_AFFECT")]
    if len(focus) != 1 or len(fragments) != 1:
        return None
    act, = focus
    a, b = act.span
    if any(start < b and a < end for start, end in candidate.unknown):
        return None
    frames = []
    fragment, = fragments
    boundary = relation.evidence

    def belongs_to(frame, owner):
        start, end = owner.span
        boundary_start, boundary_end = boundary.nfc_span
        # Grammar may carry its licensed tail in the Frame after the Act.
        tails = {edge.evidence for edge in candidate.lexical_path
                 if edge.start >= end and (start >= boundary_end or edge.end <= boundary_start)
                 and edge.entry.kind in ("PARTICLE", "POLAR", "PUNCTUATION")}
        spans = tuple(edge.nfc_span for edge in frame.evidence if edge != boundary and edge not in tails)
        return bool(spans) and all(start <= x < y <= end for x, y in spans)

    for frame in candidate.frames:
        if (frame.scope == "DIRECT" and belongs_to(frame, act)
                and not any(x < edge.nfc_span[1] and edge.nfc_span[0] < y
                            for edge in frame.evidence for x, y in candidate.unknown if edge != boundary)):
            frames.append(frame)
        elif not (fragment.function == "PARTIAL_AFFECT" and frame.scope == "UNRESOLVED"
                  and frame.predicate == "FEEL"
                  and belongs_to(frame, fragment)):
            return None
    if not (frames or act.function in _SOCIAL_ACTS):
        return None
    return IndependentReading(candidate, act, tuple(frames), relation)


def independent_clause(candidate):
    reading = independent_reading(candidate)
    return (reading.act, reading.frames) if reading else None


def partial_acquisition_focus(candidate):
    if (not (focus := independent_clause(candidate)) or not candidate.unknown
            or candidate.relations[0].kind != "DISCOURSE_BOUNDARY"):
        return None
    act, frames = focus
    if (len(frames) != 1 or frames[0].predicate != "ACQUIRE"
            or frames[0].quantity is None or frames[0].object is None):
        return None
    boundary = candidate.relations[0].evidence
    left, right = boundary.nfc_span
    if not any(edge.evidence == boundary and edge.entry.kind == "PUNCTUATION" and edge.surface == "."
               for edge in candidate.lexical_path):
        return None
    if act is candidate.acts[0]:
        separate = act.span[1] <= right and candidate.acts[1].span[0] >= right
        unknown_separate = all(start >= right for start, _ in candidate.unknown)
    else:
        separate = act.span[0] >= right and candidate.acts[0].span[1] <= right
        unknown_separate = all(end <= left for _, end in candidate.unknown)
    return focus if separate and unknown_separate else None


def _acquisition_proposition(candidate, frame):
    phrase = frame.argument_phrase
    time_cues = tuple((edge.entry.concept, edge.entry.canonical) for edge in candidate.lexical_path
                      if edge.entry.kind == "TIME" and edge.evidence in frame.evidence)
    return (replace(frame, evidence=(), argument_phrase=None),
            phrase.semantic_key() if phrase else None, time_cues)


def independent_readings(candidates):
    """Return one evidence-bearing projection per reading of the shared clause."""
    if not candidates:
        return ()
    first, *others = candidates
    if len(candidates) > 1 and any(candidate.graph_inferences for candidate in candidates):
        focused = tuple(partial_acquisition_focus(candidate) for candidate in candidates)
        if all(focused):
            act, (frame,) = focused[0]
            key = _acquisition_proposition(first, frame)
            boundary = first.relations[0]
            if all(other_act == act and candidate.relations[0] == boundary
                   and _acquisition_proposition(candidate, other_frame) == key
                   for candidate, (other_act, (other_frame,)) in zip(others, focused[1:], strict=True)):
                return tuple(independent_reading(candidate) for candidate in candidates)
            return ()
    focus = independent_reading(first)
    if focus is not None:
        alternatives = tuple(independent_reading(candidate) for candidate in others)
        if all(item is not None and (item.act, item.frames) == (focus.act, focus.frames) for item in alternatives):
            return (focus, *alternatives)
    return ()


def independent_focus(candidates):
    """Return the legacy focus projection for sufficiency and graph arbitration."""
    if readings := independent_readings(candidates):
        return readings[0].act, readings[0].frames
    return None


def preserves_partial_meaning(previous, complete):
    """Require the complete reading to retain every established core interpretation."""
    if previous.status != "PARTIAL":
        return True
    fields = ("predicate", "concept", "actor", "object", "quantity", "polarity", "negates",
              "modality", "embedded_modality", "scope", "time", "aspect", "degree",
              "ability", "requested_roles")

    def semantics(item):
        frames = tuple(tuple(getattr(frame, name) for name in fields) for frame in item.frames)
        acts = tuple(act.function for act in item.acts
                     if act.function not in ("PARTIAL_ARGUMENT", "PARTIAL_AFFECT"))
        return frames, acts

    established = tuple(previous.candidates[i] for i in previous.selected_indices)
    return bool(established) and all(item.frames and semantics(item) == semantics(complete)
                                     for item in established)


def assess(status, candidates, response):
    """Describe the proven coverage without treating an available reply as a fact."""
    if status == "ABSTAIN":
        return SemanticSufficiency("INCOMPLETE", "UNASSESSED", "UNASSESSED", "UNASSESSED",
                                   "UNRESOLVED", (), "SEARCH_INCOMPLETE", "UNASSESSED", "ABSTAIN")
    if not candidates:
        return SemanticSufficiency("COMPLETE", "UNASSESSED", "UNRESOLVED", status,
                                   "UNRESOLVED", (), "UNRESOLVED", "UNASSESSED",
                                   "ABSTAIN" if response.strategy == "ABSTAIN" else "UNAVAILABLE")

    lexical = ("UNRESOLVED" if any(edge.entry.kind == "UNKNOWN" for item in candidates for edge in item.lexical_path)
               else "COVERED")
    focus = independent_focus(candidates) if status == "PARTIAL" else None
    unresolved = None
    if focus:
        acts = (focus[0].function,)
        unresolved = "OPTIONAL"
    else:
        readings = {tuple(act.function for act in item.acts if act.function not in ("PARTIAL_ARGUMENT", "PARTIAL_AFFECT"))
                    for item in candidates}
        acts = next(iter(readings)) if len(readings) == 1 else ()
        if status == "PARTIAL":
            unresolved = ("REQUIRED" if response.answer_availability == "NEEDS_TOPIC"
                          else "SCOPE_UNRESOLVED" if any(frame.scope == "UNRESOLVED" for item in candidates for frame in item.frames)
                          else "REFERENT_UNRESOLVED")
        elif status == "AMBIGUOUS":
            unresolved = ("REFERENT_UNRESOLVED" if response.strategy == "CLARIFY_REFERENT"
                          else "COMPETING_READINGS")
    intent = ("RESOLVED" if acts else "COMPETING" if status == "AMBIGUOUS" else "UNRESOLVED")
    answer = response.answer_availability
    if answer is None:
        if response.strategy == "CAPABILITY_LIMIT" or response.strategy.startswith("ANSWER"):
            answer = "AVAILABLE"
        elif response.strategy.endswith("_LIMIT"):
            answer = "UNAVAILABLE"
        elif any(act in ("REQUEST_INFO", "REQUEST_ADVICE", "REQUEST_ACTION", "CONFIRM", "REQUEST_PERMISSION")
                 for act in acts) or not acts:
            answer = "UNASSESSED"
        else:
            answer = "NOT_REQUIRED"
    outcome = ("ABSTAIN" if response.strategy == "ABSTAIN"
               else "CLARIFY" if response.strategy.startswith(("ASK_", "CLARIFY"))
               else "LIMIT" if answer == "UNAVAILABLE"
               else "SUFFICIENT")
    grammar = "PARTIAL" if status == "PARTIAL" else "COMPETING" if status == "AMBIGUOUS" else "COMPLETE"
    return SemanticSufficiency("COMPLETE", lexical, grammar, status, intent, acts, unresolved, answer, outcome)
