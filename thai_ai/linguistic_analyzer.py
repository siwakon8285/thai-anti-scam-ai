"""Standalone Thai clause analysis with immutable results and explicit provenance."""

from collections import defaultdict
from dataclasses import fields, is_dataclass, replace

from ._linguistic_context import ContextView, validate_context
from ._linguistic_types import (
    Analysis, AnalysisContext, AnalysisProcessingError, Affect, Argument, Binding,
    Candidate, ContextAct, ContextFact, ContextStamp, ContextTopic, DialogueAct,
    Evidence, Frame, Interpretation, InvalidAnalysisContextError, Issue, Origin,
    PendingQuestion, Segment, Span, Target, records,
)
from ._thai_grammar import Grammar, TextView
from .normalization import normalize_text

__all__ = (
    "analyze", "Analysis", "AnalysisContext", "AnalysisProcessingError", "InvalidAnalysisContextError",
    "Affect", "Argument", "Binding", "Candidate", "ContextAct", "ContextFact", "ContextStamp",
    "ContextTopic", "DialogueAct", "Evidence", "Frame", "Interpretation", "Issue", "Origin",
    "PendingQuestion", "Segment", "Span", "Target",
)

_RESOURCE = "thai.conversation.2"
_VARIANT_CLASSES = frozenset(("GREET", "PARTICLE", "WH_THING", "AFFECT"))


def _collect_candidates(view, context):
    reading = Grammar(view).collect(context)
    return reading.segments, reading.candidates


def _valid_span(span, space, size):
    return (type(span) is Span and span.space == space and type(span.start) is int and type(span.end) is int
            and 0 <= span.start < span.end <= size)


def _ancestors(segment, segments):
    visited = set()
    while segment is not None:
        if segment.id in visited:
            raise ValueError("cyclic_segment")
        visited.add(segment.id)
        yield segment
        segment = None if segment.parent_id is None else segments[segment.parent_id]


def _check_segments(sequence, view):
    segments = {segment.id: segment for segment in sequence}
    if len(segments) != len(sequence):
        raise ValueError("duplicate_segment")
    children = defaultdict(list)
    for segment in sequence:
        if not _valid_span(segment.span, "NFC", len(view.nfc)):
            raise ValueError("invalid_segment_span")
        for parent in _ancestors(segment, segments):
            if not parent.span.start <= segment.span.start < segment.span.end <= parent.span.end:
                raise ValueError("segment_outside_parent")
        children[segment.parent_id].append(segment.span)
    for siblings in children.values():
        ordered = sorted(siblings, key=lambda span: (span.start, span.end))
        if any(left.end > right.start for left, right in zip(ordered, ordered[1:])):
            raise ValueError("overlapping_sibling_segments")
    return segments


def _valid_evidence(item, view):
    if item.span is None:
        return item.raw_span is None
    span = item.span
    if span.space == "RAW":
        return _valid_span(span, "RAW", len(view.raw)) and item.raw_span is None
    if not _valid_span(span, "NFC", len(view.nfc)):
        return False
    expected = view.evidence(span.start, span.end).raw_span
    return expected == item.raw_span


def _guard(candidate, segments, view, context, allowed_origins):
    """Validate every candidate, including the only reading of a segment."""
    scope = frozenset(candidate.scope)
    if not scope or not scope <= segments.keys():
        raise ValueError("invalid_candidate_scope")
    interpretation = candidate.interpretation
    frames = {frame.id: frame for frame in interpretation.frames}
    if len(frames) != len(interpretation.frames):
        raise ValueError("duplicate_frame")
    for act in interpretation.acts:
        if act.segment_id not in scope or (act.frame_id is not None and act.frame_id not in frames):
            return "OUT_OF_SCOPE"
    for frame in frames.values():
        if frame.segment_id not in scope:
            return "OUT_OF_SCOPE"
        ancestry = tuple(_ancestors(segments[frame.segment_id], segments))
        quoted = any(item.kind == "QUOTE" for item in ancestry)
        reported = any(item.kind == "EMBEDDED" and item.attribution is not None for item in ancestry)
        if (frame.source == "DIRECT" and (quoted or reported)
                or frame.source == "QUOTED" and not quoted
                or frame.source == "REPORTED" and not reported):
            return "SCOPE_BLOCKED"
        if frame.polarity == "NEGATIVE" and frame.negates != frame.id:
            return "SCOPE_BLOCKED"
        for argument in frame.arguments:
            if argument.role == "OWNER" and isinstance(argument.value, Binding):
                if any(target.kind != "PERSON" for target in argument.value.targets):
                    return "INVALID_OWNER"
    if any(affect.frame_id not in frames for affect in interpretation.affects):
        return "OUT_OF_SCOPE"

    uses_context = False
    for item in records(candidate):
        if isinstance(item, Binding):
            size = len(item.targets)
            if ((item.status == "RESOLVED" and size != 1) or (item.status == "UNRESOLVED" and size)
                    or (item.status == "AMBIGUOUS" and size < 2)
                    or item.status not in ("RESOLVED", "UNRESOLVED", "AMBIGUOUS")):
                return "INVALID_OWNER"
        if not isinstance(item, (Evidence, Target)):
            continue
        if item.origin != "CURRENT":
            uses_context = True
            if item.origin not in allowed_origins or ContextView(context).scope_error(item.origin):
                return "OUT_OF_SCOPE"
            if isinstance(item, Evidence) and (item.span is not None or item.raw_span is not None):
                return "OUT_OF_SCOPE"
        elif isinstance(item, Evidence) and not _valid_evidence(item, view):
            raise ValueError("invalid_candidate_evidence")
        if isinstance(item, Evidence) and item.transform_id and item.class_id not in _VARIANT_CLASSES:
            return "UNLICENSED_VARIANT"
    if candidate.access != ("READ_CONTEXT" if uses_context else "NONE"):
        return "OUT_OF_SCOPE"
    return None


def _semantic_key(value):
    if is_dataclass(value):
        return (type(value).__name__, tuple(_semantic_key(getattr(value, item.name)) for item in fields(value)
                                           if item.name != "evidence"))
    if type(value) is tuple:
        return tuple(_semantic_key(item) for item in value)
    return value


def _rank(candidate):
    all_records = tuple(records(candidate.interpretation))
    explicit = any(isinstance(item, Binding) and item.reason == "EXPLICIT_TARGET" for item in all_records)
    connected = any(isinstance(item, Binding) and item.reason == "CONTEXT_MATCH" for item in all_records)
    # Only the capability grammar specializes the general activity frame here.
    specialized = candidate.rule_id == "ask.capability"
    return explicit, connected, specialized


def _directives(candidate):
    """Compatible social acts can survive a task-oriented reading of the same region."""
    meaning = candidate.interpretation
    if meaning.acts and not meaning.frames and all(act.function in ("GREET", "THANK", "APOLOGIZE")
                                                   for act in meaning.acts):
        return tuple(act.function for act in meaning.acts)
    return ()


def _partition(candidates):
    # Grammar regions form a validated tree. Exact segment membership, rather
    # than string overlap, distinguishes a quoted child from its reporting act.
    groups = defaultdict(list)
    for candidate in candidates:
        groups[tuple(sorted(candidate.scope)), _directives(candidate)].append(candidate)
    return groups.values()


def _resolve_group(group):
    rank = {candidate.id: _rank(candidate) for candidate in group}
    top = max(rank.values())
    leaders = [item for item in group if rank[item.id] == top]
    semantics = {_semantic_key((item.interpretation, item.access)) for item in leaders}
    if len(semantics) > 1:
        return tuple(replace(item, disposition="COMPETING" if item in leaders else "SUPERSEDED",
                             reason="AMBIGUOUS_PARSE" if item in leaders else "EVIDENCE_PRECEDENCE",
                             ambiguity=leaders[0].id if item in leaders else None) for item in group)
    winner = min(leaders, key=lambda item: item.id)
    combined = tuple(dict.fromkeys(piece for item in sorted(leaders, key=lambda item: item.id)
                                   for piece in item.evidence))
    outcomes = []
    for item in group:
        if item.id == winner.id:
            outcomes.append(replace(item, disposition="SELECTED", reason="MATCHED", evidence=combined))
        elif item in leaders:
            outcomes.append(replace(item, disposition="EQUIVALENT", reason="SAME_READING", winner_id=winner.id))
        else:
            reason = "MORE_SPECIFIC" if rank[item.id][:2] == top[:2] else "EVIDENCE_PRECEDENCE"
            outcomes.append(replace(item, disposition="SUPERSEDED", reason=reason, winner_id=winner.id))
    return tuple(outcomes)


def _arbitrate(candidates, segments, view, context):
    allowed_origins = {member for member in records(context) if type(member) is Origin}
    ordered = sorted(candidates, key=lambda item: (
        min((segments[key].span.start for key in item.scope), default=-1),
        max((segments[key].span.end for key in item.scope), default=-1),
        item.rule_id, repr(_semantic_key(item.interpretation)), item.id,
    ))
    disposition = {}
    eligible = []
    for candidate in ordered:
        reason = _guard(candidate, segments, view, context, allowed_origins)
        if reason:
            disposition[candidate.id] = replace(candidate, disposition="REJECTED", reason=reason)
        else:
            eligible.append(candidate)
    for group in _partition(eligible):
        disposition.update((item.id, item) for item in _resolve_group(group))
    return tuple(disposition[item.id] for item in ordered)


def _summarize(segments, candidates):
    selected = tuple(item.id for item in candidates if item.disposition == "SELECTED")
    issues = []
    represented = {key for item in candidates for key in item.scope}
    parents = {segment.parent_id for segment in segments}
    for item in candidates:
        if item.disposition == "COMPETING":
            issues.append(Issue("AMBIGUOUS_PARSE", item.scope[0]))
        if item.disposition != "SELECTED":
            continue
        issues.extend(item.interpretation.issues)
        issues.extend(Issue(binding.reason, item.scope[0], binding.evidence)
                      for binding in records(item.interpretation)
                      if isinstance(binding, Binding) and binding.status != "RESOLVED")
    if selected:
        issues.extend(Issue("UNCOVERED_SEGMENT", segment.id) for segment in segments
                      if segment.id not in represented and segment.id not in parents)
    if not selected and not issues:
        issues.append(Issue("UNSUPPORTED_FORM"))
    unique = tuple(dict.fromkeys(issues))
    status = "NO_ANALYSIS" if not selected else "PARTIAL" if unique else "COVERED"
    return status, selected, unique


def analyze(text: str, *, context: AnalysisContext | None = None) -> Analysis:
    """Analyze one turn using an optional immutable discourse snapshot."""
    return _analyze_normalized(normalize_text(text), context, _collect_candidates)


def _analyze_normalized(normalized, context, collect, *, resource_id=_RESOURCE):
    text = normalized.raw_text
    validate_context(context)
    stamp = None if context is None else context.stamp
    kind = normalized.kind.upper()
    if kind != "CONTENT":
        issue = Issue("EMPTY_INPUT" if kind == "EMPTY" else "FORMAT_ONLY")
        return Analysis(resource_id, kind, "NO_ANALYSIS", (), (), (), (issue,), stamp)
    try:
        stripped = text.strip()
        offset = len(text) - len(text.lstrip()) if normalized.matching_text == stripped else None
        view = TextView(text, normalized.matching_text, offset)
        segments, proposed = collect(view, context)
        by_id = _check_segments(segments, view)
        if len({item.id for item in proposed}) != len(proposed):
            raise ValueError("duplicate_candidate")
        candidates = _arbitrate(proposed, by_id, view, context)
        status, selected, issues = _summarize(segments, candidates)
        return Analysis(resource_id, kind, status, segments, candidates, selected, issues, stamp)
    except Exception:
        raise AnalysisProcessingError("linguistic_analysis_failed") from None
