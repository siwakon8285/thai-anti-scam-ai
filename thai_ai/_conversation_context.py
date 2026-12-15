"""Bounded discourse reduction and projection for the conversational Session."""

from collections import Counter
from dataclasses import dataclass, field, replace
from hashlib import sha256

from ._linguistic_types import (
    AnalysisContext, Argument, ContextAct, ContextFact, ContextStamp, ContextTopic,
    Origin, PendingQuestion, Target,
)
from .response_planner import _ancestry_is_public


@dataclass(frozen=True, slots=True)
class QuestionDescriptor:
    id: str
    shape: str
    role: str
    predicate: str
    target_id: str
    topic_id: str | None
    choice_ids: tuple[str, ...]
    reason: str
    theme: str | None = None


@dataclass(frozen=True, slots=True)
class Resolution:
    status: str
    reason: str
    target_ids: tuple[str, ...] = ()
    antecedent_turn_id: str | None = None
    question_id: str | None = None
    value: str | None = None


@dataclass(frozen=True, slots=True)
class Mention:
    target: Target
    first_origin: Origin
    rule_id: str


@dataclass(frozen=True, slots=True)
class Event:
    predicate: str
    actor: str | None
    value: str | None = field(repr=False)
    polarity: str | None
    mode: str
    aspect: str | None
    time: str | None
    origin: Origin
    rule_id: str


@dataclass(frozen=True, slots=True)
class DialogueSnapshot:
    topic: ContextTopic | None = None
    referents: tuple[Mention, ...] = ()
    events: tuple[Event, ...] = ()
    affects: tuple[Event, ...] = ()
    facts: tuple[ContextFact, ...] = ()
    previous_act: ContextAct | None = None
    assistant_act: ContextAct | None = None
    pending: QuestionDescriptor | None = None
    pending_origin: Origin | None = None
    choices: tuple[Target, ...] = ()
    expired: tuple[str, ...] = ()
    overflow: tuple[str, ...] = ()
    recent_variants: tuple[str, ...] = ()


def selected_readings(analysis):
    if analysis is None:
        return ()
    segments = {segment.id: segment for segment in analysis.segments}
    return tuple(
        (candidate.rule_id, candidate.interpretation)
        for candidate in analysis.candidates
        if candidate.id in analysis.selected
        and all(_ancestry_is_public(segments[segment], segments) for segment in candidate.scope)
    )


def argument(frame, role):
    return next((item.value for item in frame.arguments if item.role == role), None)


def context_id(turn_id, suffix):
    value = f"{turn_id}-{suffix}"
    return value if len(value) <= 64 else f"{sha256(turn_id.encode()).hexdigest()[:32]}-{suffix}"


def project(dialogue, key, index):
    question = dialogue.pending
    origin = dialogue.pending_origin
    pending = None
    if question is not None and origin.index == index - 1:
        kind = {"YES_NO": "PROPOSITION", "ACTIVITY_STATUS": "EVENT", "OPEN": "EVENT"}.get(question.shape)
        target = Target(question.target_id, kind, origin) if kind else None
        pending = PendingQuestion(question.shape, origin, target, dialogue.choices)
    return AnalysisContext(
        ContextStamp(key.session_id, key.generation, index, key.turn_id),
        dialogue.previous_act or dialogue.assistant_act, dialogue.topic, pending,
        tuple(mention.target for mention in dialogue.referents), dialogue.facts,
    )


def _object_context(objects, previous, origin):
    old_counts = Counter(item.target.label for item in previous.referents)
    new_counts = Counter(label for label, _, _ in objects)
    prior = {item.target.label: item for item in previous.referents
             if old_counts[item.target.label] == new_counts[item.target.label] == 1}
    mentions = []
    facts = []
    for position, (label, color, rule_id) in enumerate(objects, 1):
        old = prior.get(label)
        target = (replace(old.target, origin=origin) if old else
                  Target(context_id(origin.turn_id, f"obj{position}"), "OBJECT", origin, label=label))
        mentions.append(Mention(target, old.first_origin if old else origin, rule_id))
        if color:
            facts.append(ContextFact(target.id, "COLOR", color, origin))
    return tuple(mentions), tuple(facts)


def reduce_user(dialogue, analysis, key, index):
    readings = selected_readings(analysis)
    frames = tuple((rule, frame) for rule, reading in readings for frame in reading.frames)
    switched = any(act.function == "SWITCH_TOPIC" for _, reading in readings for act in reading.acts)
    baseline = DialogueSnapshot(recent_variants=dialogue.recent_variants) if switched else dialogue
    public = tuple((rule, frame) for rule, frame in frames if frame.source == "DIRECT" and frame.mode == "ASSERTED")
    objects = tuple((argument(frame, "OBJECT"), argument(frame, "COLOR"), rule)
                    for rule, frame in public if frame.predicate == "MENTION_OBJECT" and frame.polarity == "POSITIVE")
    # Multiple mentions of the same unnamed type can be distinct objects. Refuse
    # to guess which one is meant, rather than renewing one by label alone.
    overflow = []
    if len(objects) > 8:
        overflow.append("OBJECT")
        objects = ()
    old_labels = {item.target.label for item in baseline.referents}
    continued = bool(objects and baseline.topic and any(label in old_labels for label, _, _ in objects))
    topic_id = baseline.topic.id if continued else context_id(key.turn_id, "topic")
    origin = Origin(key.session_id, key.generation, index, key.turn_id, "USER", topic_id)
    mentions, facts = _object_context(objects, baseline, origin)
    if len(facts) > 4:
        overflow.append("COLOR")
        facts = ()
    events = []
    affects = []
    act = None
    explicit_affects = {affect.frame_id: affect.kind for _, reading in readings for affect in reading.affects
                        if affect.basis == "EXPLICIT" and affect.kind is not None}
    for rule, frame in public:
        if frame.predicate not in ("DO_ACTIVITY", "SEND", "ATTACH", "EAT", "REST", "LOSE", "PASS_EXAM", "FEEL"):
            continue
        binding = argument(frame, "ACTOR") or argument(frame, "EXPERIENCER")
        owner = (binding.targets[0].role if getattr(binding, "status", None) == "RESOLVED" else None)
        theme = argument(frame, "THEME")
        cause = argument(frame, "CAUSE")
        # Store only controlled values. The original analyzer frame remains
        # available in the reply evidence until the caller discards it.
        controlled = explicit_affects.get(frame.id)
        if controlled is None:
            controlled = cause if cause in ("ไฟล์ใหญ่", "พื้นที่ไม่พอ") else (
                theme if theme in ("WORK", "TRAVEL", "STUDY", "ไฟล์", "งาน", "ข้าว") else None)
        entry = Event(frame.predicate, owner, controlled, frame.polarity, frame.mode, frame.aspect,
                      frame.time, origin, rule)
        if frame.predicate == "FEEL":
            if owner is not None:
                affects.append(entry)
            continue
        events.append(entry)
        if frame.predicate in ("DO_ACTIVITY", "SEND", "ATTACH", "EAT", "REST", "LOSE", "PASS_EXAM"):
            arguments = tuple(Argument(role, value) for role, value in (("THEME", controlled), ("CAUSE", cause))
                              if type(value) is str and value in ("WORK", "TRAVEL", "STUDY", "ไฟล์", "งาน", "ข้าว",
                                                                "ไฟล์ใหญ่", "พื้นที่ไม่พอ"))
            compact = replace(frame, arguments=arguments, evidence=())
            candidate = ContextAct("STATE", Target(context_id(key.turn_id, "act"), "ACT", origin), origin, compact)
            act = candidate if len(events) == 1 else None
    if len(events) > 4:
        overflow.append("EVENT")
        events = []
    if len(affects) > 2:
        overflow.append("AFFECT")
        affects = []
    topic = ContextTopic(topic_id, origin) if mentions or events or affects else None
    expired = tuple(kind for kind, applicable in (
        ("OBJECT", bool(baseline.referents) and not objects),
        ("PENDING", baseline.pending is not None),
        ("TOPIC", baseline.topic is not None and topic is None),
    ) if applicable)
    return DialogueSnapshot(topic, tuple(mentions), tuple(events), tuple(affects), facts, act,
                            expired=expired, overflow=tuple(overflow), recent_variants=dialogue.recent_variants)


def publish(dialogue, ticket, index):
    question = ticket.reply.question
    history = (*dialogue.recent_variants[-2:], ticket.reply.variant_id or "__non_planner__")
    if not ticket.content:
        return replace(dialogue, recent_variants=history)
    origin = Origin(ticket.id.session_id, ticket.id.generation, index, ticket.id.turn_id,
                    "PUBLISHED_ASSISTANT", question.topic_id if question else None)
    intent = ticket.reply.legacy.intent if ticket.reply.legacy is not None else None
    act = "REQUEST_INFO" if question else {"GREETING": "GREET", "FAREWELL": "CLOSE"}.get(intent, "ACKNOWLEDGE")
    antecedent = ContextAct(act, Target(context_id(ticket.id.turn_id, "assistant"), "ACT", origin), origin)
    if question is None:
        return replace(dialogue, assistant_act=antecedent, recent_variants=history)
    choices = tuple(replace(item, origin=origin) for item in ticket.reply.question_choices)
    return replace(dialogue, pending=question, pending_origin=origin, choices=choices,
                   assistant_act=antecedent, recent_variants=history)
