"""Validation and bounded, read-only access to caller-supplied discourse."""

from dataclasses import dataclass
import re

from ._linguistic_types import (
    ACT_GOALS, AnalysisContext, Binding, ContextAct, ContextFact, ContextStamp,
    ContextTopic, Evidence, Frame, InvalidAnalysisContextError, Origin,
    PendingQuestion, Target, records,
)

_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
_TARGET_KINDS = ("PERSON", "OBJECT", "EVENT", "PROPOSITION", "TOPIC", "ACT")
_ROLES = (None, "SPEAKER", "ADDRESSEE", "THIRD_PARTY")
_SOURCES = ("USER", "PUBLISHED_ASSISTANT")
_SHAPES = ("YES_NO", "ACTIVITY_STATUS", "CHOICE", "OPEN")


def _identifier(value):
    return type(value) is str and _ID.fullmatch(value) is not None


def _count(value):
    return type(value) is int and value >= 0


def _require(condition):
    if not condition:
        raise InvalidAnalysisContextError("invalid_analysis_context")


def validate_context(context):
    if context is None:
        return
    _require(type(context) is AnalysisContext and type(context.stamp) is ContextStamp)
    stamp = context.stamp
    _require(_identifier(stamp.session_id) and _identifier(stamp.turn_id)
             and _count(stamp.generation) and _count(stamp.index))
    _require(context.topic is None or type(context.topic) is ContextTopic)
    _require(context.previous_act is None or type(context.previous_act) is ContextAct)
    _require(context.pending_question is None or type(context.pending_question) is PendingQuestion)
    _require(type(context.referents) is tuple and all(type(item) is Target for item in context.referents))
    _require(type(context.facts) is tuple and all(type(item) is ContextFact for item in context.facts))
    turns = {}
    indices = {}
    for member in records(context):
        if type(member) is Origin:
            _require(member.session_id == stamp.session_id and type(member.generation) is int
                     and member.generation == stamp.generation and _count(member.index) and member.index < stamp.index
                     and _identifier(member.turn_id) and member.turn_id != stamp.turn_id and member.source in _SOURCES
                     and (member.topic_id is None or _identifier(member.topic_id)))
            _require(turns.setdefault(member.index, member.turn_id) == member.turn_id
                     and indices.setdefault(member.turn_id, member.index) == member.index)
        elif type(member) is Target:
            _require(_identifier(member.id) and member.kind in _TARGET_KINDS and member.role in _ROLES
                     and type(member.origin) is Origin and (member.label is None or type(member.label) is str))
        elif type(member) is Evidence:
            # A snapshot carries provenance without retaining the source text.
            _require(type(member.origin) is Origin and member.span is None and member.raw_span is None)

    refs = {target.id: target for target in context.referents}
    _require(len(refs) == len(context.referents))
    keys = set()
    for fact in context.facts:
        _require(_identifier(fact.target_id) and _identifier(fact.predicate)
                 and type(fact.origin) is Origin and fact.target_id in refs)
        key = (fact.target_id, fact.predicate)
        _require(key not in keys)
        keys.add(key)
    if context.topic is not None:
        _require(_identifier(context.topic.id) and type(context.topic.origin) is Origin)
    if context.previous_act is not None:
        act = context.previous_act
        _require(act.function in dict(ACT_GOALS) and type(act.target) is Target and act.target.kind == "ACT"
                 and type(act.origin) is Origin and act.target.origin == act.origin
                 and (act.frame is None or type(act.frame) is Frame))
    if context.pending_question is not None:
        question = context.pending_question
        _require(type(question.origin) is Origin and question.origin.source == "PUBLISHED_ASSISTANT"
                 and question.answer_shape in _SHAPES and type(question.choices) is tuple
                 and all(type(choice) is Target for choice in question.choices))
        expected_kind = {"YES_NO": "PROPOSITION", "ACTIVITY_STATUS": "EVENT"}.get(question.answer_shape)
        if expected_kind is not None:
            _require(type(question.target) is Target and question.target.kind == expected_kind)
        if question.answer_shape == "CHOICE":
            _require(question.target is None and len({item.id for item in question.choices}) == len(question.choices)
                     and len(question.choices) >= 2)
        elif question.choices:
            _require(False)
        if question.target is not None:
            _require(type(question.target) is Target)


def unresolved(reason="MISSING_TARGET"):
    return Binding("UNRESOLVED", (), reason)


def anchored(targets):
    targets = tuple(sorted(targets, key=lambda item: item.id))
    if not targets:
        return unresolved()
    evidence = tuple(dict.fromkeys(Evidence("CONTEXT_ORIGIN", item.origin) for item in targets))
    if len(targets) == 1:
        return Binding("RESOLVED", targets, "CONTEXT_MATCH", evidence)
    return Binding("AMBIGUOUS", targets, "MULTIPLE_TARGETS", evidence)


@dataclass(frozen=True, slots=True)
class ContextView:
    snapshot: AnalysisContext | None
    switched: bool = False

    def active(self, origin):
        return self.snapshot.stamp.index - origin.index == 1

    def scope_error(self, origin):
        topic = self.snapshot.topic
        if self.switched or (topic is not None and origin.topic_id is not None and origin.topic_id != topic.id):
            return "TOPIC_CHANGED"
        if not self.active(origin) or (topic is not None and not self.active(topic.origin)):
            return "CONTEXT_EXPIRED"
        return None

    def pending(self, shape):
        question = None if self.snapshot is None else self.snapshot.pending_question
        if self.switched:
            return unresolved("TOPIC_CHANGED")
        if question is None:
            return unresolved()
        error = self.scope_error(question.origin)
        if error:
            return unresolved(error)
        if question.answer_shape != shape:
            return unresolved("INCOMPATIBLE_TARGET")
        error = self.scope_error(question.target.origin)
        return unresolved(error) if error else anchored((question.target,))

    def previous(self):
        act = None if self.snapshot is None else self.snapshot.previous_act
        if self.switched:
            return None, unresolved("TOPIC_CHANGED")
        if act is None:
            return None, unresolved()
        error = self.scope_error(act.origin)
        if error:
            return None, unresolved(error)
        return act, anchored((act.target,))

    def referent(self, kind):
        if self.switched:
            return unresolved("TOPIC_CHANGED")
        if self.snapshot is None or not self.snapshot.referents:
            return unresolved()
        matching = tuple(target for target in self.snapshot.referents if target.kind == kind)
        viable = tuple(target for target in matching if self.scope_error(target.origin) is None)
        if viable:
            return anchored(viable)
        errors = {self.scope_error(target.origin) for target in matching}
        for reason in ("TOPIC_CHANGED", "CONTEXT_EXPIRED"):
            if reason in errors:
                return unresolved(reason)
        return unresolved("INCOMPATIBLE_TARGET")
