"""Evidence-backed lexical completion and adjacent dialogue links for Track B."""

from dataclasses import dataclass, field, replace
from functools import lru_cache
from pathlib import Path

from thai_ai.conversation import ConversationState, TurnKey

from .knowledge import _build_snapshot, read_resource
from .knowledge_r15 import attach_project_graph
from .model import Analysis, SearchStage
from .sufficiency import preserves_partial_meaning


CHOICE_QUESTION = "pilot-interpretation-choice"
_SOURCE = "CONTINUITY_PROJECT_RESOURCE"


@lru_cache(maxsize=1)
def _resource():
    with Path(__file__).with_name("continuity.jsonl").open(encoding="utf-8") as stream:
        return read_resource(stream)


@lru_cache(maxsize=2)
def _overlay(knowledge):
    return attach_project_graph(_build_snapshot((*knowledge.resources, _resource())))


def _selected(analysis, key):
    if analysis is None or analysis._sources is None or analysis._sources.origin.turn is not key:
        return ()
    sources = analysis._sources
    candidates = tuple(analysis.candidates[index] for index in analysis.selected_indices)
    admitted = sources.select(candidates).admitted_owners(analysis.view)
    return tuple(owner.candidate for owner in admitted) if len(admitted) == len(candidates) else ()


def _exact(analysis, key):
    if (analysis is not None and analysis.status == "SUPPORTED" and not analysis.spelling
            and not analysis.unknown and not analysis.truncated and len(analysis.selected_indices) == 1):
        candidates = _selected(analysis, key)
        if candidates:
            return candidates[0]
    return None


def _granted(analysis, key):
    candidate = _exact(analysis, key)
    if candidate is None or len(candidate.frames) != 1:
        return None
    frame, = candidate.frames
    decision = analysis.plan.publication_decision
    if (decision is not None and decision.result.status == "ACCEPTED"
            and decision.selected_projection is frame and decision.result.witness.origin.turn is key):
        return frame
    return None


def complete_reading(previous, key, knowledge, analyze):
    if (previous.status not in ("PARTIAL", "UNSUPPORTED") or previous.truncated
            or any(item.decision != "REJECTED" for item in previous.spelling)
            or not any(form.surface in previous.view.nfc for form in _resource().forms)):
        return previous
    complete = analyze(previous.view.raw, turn=key, knowledge=_overlay(knowledge), graph_profile="E",
                       conversation_foundation=True, preserve_lexical_evidence=True)
    candidate = _exact(complete, key)
    if (candidate is None or (candidate.frames and _granted(complete, key) is None)
            or not any(edge.entry.source == _SOURCE for edge in candidate.lexical_path)
            or not preserves_partial_meaning(previous, candidate)):
        return previous
    return replace(complete, recovery=(*complete.recovery,
                   SearchStage("RESOURCE_COMPLETION", previous.status, 1, 1)))


@dataclass(frozen=True, slots=True)
class PriorTurn:
    key: TurnKey
    published_state: ConversationState = field(repr=False, compare=False)
    analysis: Analysis = field(repr=False)


@dataclass(frozen=True, slots=True)
class Link:
    kind: str
    source_turn: str
    interpretation: str
    source_spans: tuple[tuple[int, int], ...]
    answer_spans: tuple[tuple[int, int], ...]
    source_rules: tuple[str, ...]
    answer_rules: tuple[str, ...]
    question_id: str | None = None


def _option(candidate):
    if candidate.unknown:
        return None
    functions = tuple(act.function for act in candidate.acts if act.function != "ACKNOWLEDGE")
    if functions == ("STATE",) and len(candidate.frames) == 1 and candidate.frames[0].predicate == "MEET":
        return "MEET"
    if not candidate.frames and functions in (("CLOSE",), ("STOP_TOPIC",)):
        return functions[0]
    return None


def choice_question(analysis, key):
    if analysis.status != "AMBIGUOUS" or analysis.plan.strategy != "CLARIFY":
        return False
    options = tuple(_option(candidate) for candidate in _selected(analysis, key))
    return len(options) == 2 and frozenset(options) in (
        frozenset(("CLOSE", "MEET")), frozenset(("CLOSE", "STOP_TOPIC")))


def _adjacent(prior, current):
    key = prior.key
    return (key.session_id, key.generation, key.attempt + 1) == (current.session_id, current.generation, current.attempt)


def _raw_spans(analysis, candidate):
    return tuple(span for act in candidate.acts
                 if (span := analysis.view.span(*act.span).raw_span) is not None)


def resolve_choice(prior, question, analysis, key):
    if prior is None or question is None or not _adjacent(prior, key):
        return None
    answer = _exact(analysis, key)
    if answer is None:
        return None
    option = _option(answer)
    if (frame := _granted(analysis, key)) and frame.predicate == "DIALOGUE_CHOICE":
        option = frame.concept
    matches = tuple(candidate for candidate in _selected(prior.analysis, prior.key)
                    if option is not None and _option(candidate) == option)
    if len(matches) != 1:
        return None
    chosen, = matches
    return (chosen, Link("CLARIFICATION_ANSWER", prior.key.turn_id, option, _raw_spans(prior.analysis, chosen),
                         _raw_spans(analysis, answer), chosen.rules, answer.rules, question.id))


def acquisition(analysis, key):
    frame = _granted(analysis, key)
    if (frame and frame.predicate == "ACQUIRE" and frame.actor == "SPEAKER" and frame.object
            and (frame.scope, frame.polarity, frame.modality) == ("DIRECT", "POSITIVE", "ASSERTED")):
        return frame
    return None


def resolve_description(prior, analysis, key):
    if prior is None or not _adjacent(prior, key):
        return None
    description = _granted(analysis, key)
    referent = acquisition(prior.analysis, prior.key)
    if not referent or not description or description.predicate != "DESCRIPTION":
        return None
    prior_candidate = _exact(prior.analysis, prior.key)
    answer = _exact(analysis, key)
    proof = Link("ADJACENT_DESCRIPTION", prior.key.turn_id, referent.object,
                 _raw_spans(prior.analysis, prior_candidate), _raw_spans(analysis, answer),
                 prior_candidate.rules, answer.rules)
    return referent, description, proof
