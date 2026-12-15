"""Conversational Session transitions and trusted caller publication receipts."""

from dataclasses import dataclass, field, replace
from hashlib import sha256
import json
import re

from . import session
from ._conversation_context import DialogueSnapshot, QuestionDescriptor, Resolution, project, publish, reduce_user
from ._linguistic_context import validate_context
from ._conversation_language import DOCUMENT_OBJECTS, DOCUMENT_QUESTIONS, ConversationGrammar, compose
from ._linguistic_types import Analysis, ContextStamp, Target
from .linguistic_analyzer import _analyze_normalized
from .matching import _DEFAULT_RULES
from .normalization import normalize_text
from .registry import RuleRegistry
from .resolver import ReasonCode, _decide_normalized
from .response import select_response
from .result import Result


@dataclass(frozen=True, slots=True)
class TurnKey:
    session_id: str
    generation: int
    attempt: int

    def __post_init__(self):
        session._require_id(self.session_id)
        if not session._nonnegative_int(self.generation) or type(self.attempt) is not int or not 0 < self.attempt < 10**63:
            raise ValueError("invalid_turn_key")

    @property
    def turn_id(self):
        return f"t{self.attempt}"


@dataclass(frozen=True, slots=True)
class ConversationVersion:
    session_id: str
    generation: int
    revision: int
    sequence: int


@dataclass(frozen=True, slots=True)
class Reply:
    route: str
    text: str = field(repr=False)
    rule_id: str | None = None
    legacy: Result | None = None
    name_status: session.Status | None = None
    name_outcome: session.Outcome = session.Outcome.KEEP
    analysis: Analysis | None = field(default=None, repr=False)
    strategy: str | None = None
    variant_id: str | None = None
    question: QuestionDescriptor | None = None
    resolution: Resolution | None = None
    question_choices: tuple[Target, ...] = ()
    session_result: session.SessionResult | None = None


@dataclass(frozen=True, slots=True)
class TicketId:
    session_id: str
    generation: int
    turn_id: str
    sequence: int
    reply_digest: str


@dataclass(frozen=True, slots=True)
class PublicationTicket:
    id: TicketId
    reply: Reply
    content: bool


@dataclass(frozen=True, slots=True)
class PublicationReceipt:
    ticket_id: TicketId
    outcome: str


@dataclass(frozen=True, slots=True)
class ConversationState:
    version: ConversationVersion
    name_state: session.SessionState
    dialogue: DialogueSnapshot = field(default_factory=DialogueSnapshot)
    content_index: int = 0
    last_accepted_attempt: int = 0
    pending_ticket: PublicationTicket | None = None
    closed: bool = False


@dataclass(frozen=True, slots=True)
class TurnProposal:
    base: ConversationVersion
    key: TurnKey
    reply: Reply
    _name_transition: session.TransitionResult = field(repr=False)
    _matching_text: str = field(repr=False)
    _kind: str
    _reply_digest: str = field(repr=False)


@dataclass(frozen=True, slots=True)
class Acceptance:
    status: str
    state: ConversationState
    ticket: PublicationTicket | None = None


@dataclass(frozen=True, slots=True)
class PublicationResult:
    status: str
    state: ConversationState


def new_conversation(*, session_id):
    name = session.new_session(session_id=session_id)
    return ConversationState(ConversationVersion(session_id, 0, 0, 0), name)


def _validate_state(state):
    if type(state) is not ConversationState or type(state.version) is not ConversationVersion:
        raise session.InvalidSessionStateError("invalid_session_state")
    stamp = state.version
    session._validate_state(state.name_state, stamp.session_id)
    name = state.name_state.version
    if (not all(session._nonnegative_int(n) for n in (stamp.generation, stamp.revision, stamp.sequence,
                                                      state.content_index, state.last_accepted_attempt))
            or (stamp.generation, stamp.revision) != (name.generation, name.revision)
            or type(state.dialogue) is not DialogueSnapshot or type(state.closed) is not bool
            or state.content_index > state.last_accepted_attempt
            or state.last_accepted_attempt >= 10**63
            or (state.dialogue.pending is None) != (state.dialogue.pending_origin is None)):
        raise session.InvalidSessionStateError("invalid_session_state")
    ticket = state.pending_ticket
    if ticket is not None and (
        type(ticket) is not PublicationTicket or type(ticket.id) is not TicketId or state.closed
        or not _valid_ticket_id(ticket.id) or type(ticket.content) is not bool
        or type(ticket.reply) is not Reply or ticket.id.reply_digest != _digest(ticket.reply)
        or (ticket.id.session_id, ticket.id.generation, ticket.id.sequence, ticket.id.turn_id)
        != (stamp.session_id, stamp.generation, stamp.sequence, f"t{state.last_accepted_attempt}")
    ):
        raise session.InvalidSessionStateError("invalid_session_state")
    _validate_context_state(state)


def _validate_context_state(state):
    dialogue = state.dialogue
    limits = ((dialogue.referents, 8), (dialogue.events, 4), (dialogue.affects, 2), (dialogue.facts, 4),
              (dialogue.choices, 8), (dialogue.recent_variants, 3), (dialogue.expired, 3), (dialogue.overflow, 4))
    if (any(type(items) is not tuple or len(items) > limit for items, limit in limits)
            or any(type(value) is not str for value in
                   (*dialogue.recent_variants, *dialogue.expired, *dialogue.overflow))
            or dialogue.pending is not None and (type(dialogue.pending) is not QuestionDescriptor
                                                 or not _valid_question_theme(dialogue.pending))):
        raise session.InvalidSessionStateError("invalid_session_state")
    version = state.version
    try:
        index = state.content_index + 1
        stamp = ContextStamp(version.session_id, version.generation, index, "validation")
        validate_context(project(dialogue, stamp, index))
        if dialogue.pending_origin and dialogue.pending_origin.index != state.content_index:
            raise ValueError("invalid_pending_origin")
    except (TypeError, ValueError, AttributeError):
        raise session.InvalidSessionStateError("invalid_session_state") from None


def _fresh(state, key):
    return ((key.session_id, key.generation) == (state.version.session_id, state.version.generation)
            and key.attempt > state.last_accepted_attempt)


def _check_key(state, key):
    if type(key) is not TurnKey:
        raise TypeError("invalid_turn_key")
    _validate_state(state)
    if state.closed:
        raise ValueError("conversation_closed")
    if state.pending_ticket is not None:
        raise ValueError("publication_pending")
    if not _fresh(state, key):
        raise ValueError("stale_turn")


def project_context(state, *, key):
    _check_key(state, key)
    return project(state.dialogue, key, state.content_index + 1)


def _analyze_turn(normalized, dialogue, context):
    def collect(view, snapshot):
        reading = ConversationGrammar(view, dialogue).collect(snapshot)
        return reading.segments, reading.candidates

    return _analyze_normalized(normalized, context, collect, resource_id="thai.contextual.1")


def _plan_turn(analysis, dialogue, key, name_state):
    def recall_name():
        has_name = name_state.name_fact is not None
        status = session.Status.RECALLED if has_name else session.Status.UNKNOWN_NAME
        reason = session.Reason.FOUND if has_name else session.Reason.NO_PRIOR_NAME
        return session._reply(status, reason, "", name_state, None)

    return compose(analysis, dialogue, key, recall_name)


def _name_reply(path):
    return Reply("NAME", path.response, path.evidence.rule_id, name_status=path.status,
                 name_outcome=path.evidence.outcome, session_result=path)


def _legacy_reply(path, analysis=None):
    legacy = path.response
    return Reply("LEGACY", legacy.response, legacy.rule_id, legacy=legacy, analysis=analysis, session_result=path)


def prepare_turn(text, state, *, key):
    _check_key(state, key)
    normalized = normalize_text(text)
    try:
        decision = None

        def delegate():
            nonlocal decision
            registry = RuleRegistry(_DEFAULT_RULES)
            decision = _decide_normalized(normalized, registry)
            return select_response(decision, registry=registry)

        transition = session._prepare_transition(text, normalized.matching_text, state.name_state,
                                                 key.turn_id, delegate=delegate)
        path = transition.result
        affirmation = (path.status is session.Status.AFFIRMATION_CLARIFICATION and state.dialogue.pending is not None
                       and state.dialogue.pending.shape == "YES_NO")
        if path.status is not session.Status.DELEGATED and not affirmation:
            reply = _name_reply(path)
        elif decision is not None and decision.reason_code != ReasonCode.NO_MATCH:
            reply = _legacy_reply(path)
        else:
            context = project(state.dialogue, key, state.content_index + 1)
            analysis = _analyze_turn(normalized, state.dialogue, context)
            plan, resolution, question, choices = _plan_turn(analysis, state.dialogue, key, state.name_state)
            if affirmation and (resolution is None or resolution.question_id != state.dialogue.pending.id
                                or resolution.value != "AFFIRMED"):
                reply = _name_reply(path)
            elif plan.strategy == "UNRESOLVED_FALLBACK" and analysis.status == "NO_ANALYSIS":
                reply = _legacy_reply(path, analysis)
            else:
                rule = next((item.rule_id for item in analysis.candidates if item.id in analysis.selected), None)
                reply = Reply("CONTEXTUAL", plan.text, rule, analysis=analysis, strategy=plan.strategy,
                              variant_id=plan.variant_id, question=question, resolution=resolution,
                              question_choices=choices)
        digest = _digest(reply)
    except Exception:
        raise session.SessionProcessingError("session_processing_failed") from None
    return TurnProposal(state.version, key, reply, transition, normalized.matching_text, normalized.kind, digest)


_QUESTION_ROLES = {
    "YES_NO": ("TRUTH",), "ACTIVITY_STATUS": ("COMPLETION",), "OPEN": ("CAUSE", "DETAIL", "DEGREE"),
    "CHOICE": ("REFERENT",),
}
_QUESTION_PREDICATES = {
    "TRUTH": ("IS_REFERENT", "SAME_TRAVEL_MODE"),
    "COMPLETION": ("EAT_MEAL", "FINISH_WORK", "REST", *DOCUMENT_QUESTIONS),
    "CAUSE": ("EXPERIENCE_CAUSE",), "DETAIL": ("CLARIFY_DETAIL", "NAME_OWNER"), "DEGREE": ("AFFECT_DEGREE",),
    "REFERENT": ("SELECT_REFERENT",),
}


def _valid_question_theme(question):
    if question.predicate in DOCUMENT_QUESTIONS:
        return type(question.theme) is str and question.theme in DOCUMENT_OBJECTS
    return question.theme is None


def _validate_proposal(current, proposal):
    transition = proposal._name_transition
    path = transition.result
    reply = proposal.reply
    text = proposal._matching_text
    session._validate_transition(transition, current.name_state, text, proposal.key.turn_id)
    if (type(reply) is not Reply or type(reply.text) is not str or not reply.text.strip()
            or proposal._reply_digest != _digest(reply)
            or proposal._kind not in ("content", "empty", "format_only")
            or (proposal._kind == "empty") != (not text)):
        raise ValueError("invalid_conversation_proposal")
    if reply.route == "NAME":
        if reply != _name_reply(path) or path.status is session.Status.DELEGATED:
            raise ValueError("invalid_name_reply")
    elif reply.route == "LEGACY":
        if path.status is not session.Status.DELEGATED or reply != _legacy_reply(path, reply.analysis):
            raise ValueError("invalid_legacy_reply")
    elif (reply.route != "CONTEXTUAL" or transition.next_state != current.name_state
          or reply.name_outcome is not session.Outcome.KEEP or reply.legacy is not None
          or path.status not in (session.Status.DELEGATED, session.Status.AFFIRMATION_CLARIFICATION)
          or proposal._kind != "content" or type(reply.analysis) is not Analysis or reply.analysis.write_authorized):
        raise ValueError("invalid_contextual_reply")
    question = reply.question
    if question is not None and (
        type(question) is not QuestionDescriptor or reply.route != "CONTEXTUAL" or not reply.variant_id
        or question.id != f"{proposal.key.turn_id}-q1"
        or question.role not in _QUESTION_ROLES.get(question.shape, ())
        or question.predicate not in _QUESTION_PREDICATES.get(question.role, ())
        or not _valid_question_theme(question)
        or not session._valid_id(question.target_id)
        or question.topic_id is not None and not session._valid_id(question.topic_id)
        or type(question.reason) is not str or not question.reason
        or type(reply.question_choices) is not tuple
        or tuple(item.id for item in reply.question_choices) != question.choice_ids
        or any(item not in (mention.target for mention in current.dialogue.referents)
               for item in reply.question_choices)
        or (question.shape == "CHOICE") != (len(set(question.choice_ids)) >= 2)
    ):
        raise ValueError("invalid_question_descriptor")


def _digest(reply):
    q = reply.question
    descriptor = None if q is None else [q.id, q.shape, q.role, q.predicate, q.target_id,
                                         q.topic_id, list(q.choice_ids), q.reason]
    if q is not None and q.theme is not None:
        descriptor.append(q.theme)
    wire = [reply.route, reply.text, reply.rule_id, reply.variant_id, descriptor]
    data = json.dumps(wire, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return sha256(data.encode()).hexdigest()


def _valid_ticket_id(ticket_id):
    return (session._valid_id(ticket_id.session_id) and session._nonnegative_int(ticket_id.generation)
            and type(ticket_id.sequence) is int and ticket_id.sequence > 0
            and type(ticket_id.turn_id) is str and re.fullmatch(r"t[1-9][0-9]{0,62}", ticket_id.turn_id) is not None
            and type(ticket_id.reply_digest) is str and re.fullmatch(r"[a-f0-9]{64}", ticket_id.reply_digest) is not None)


def accept_turn(current, proposal, *, key):
    if type(key) is not TurnKey or type(proposal) is not TurnProposal:
        raise TypeError("invalid_turn_proposal")
    _validate_state(current)
    if (current.closed or current.pending_ticket is not None or not _fresh(current, key)
            or proposal.key != key or proposal.base != current.version):
        return Acceptance("STALE_TURN", current)
    try:
        _validate_proposal(current, proposal)
        name = proposal._name_transition.next_state
        version = replace(current.version, sequence=current.version.sequence + 1, revision=name.version.revision)
        content = proposal._kind == "content"
        index = current.content_index + content
        dialogue = (reduce_user(current.dialogue, proposal.reply.analysis, key, index)
                    if content else current.dialogue)
        ticket_id = TicketId(key.session_id, key.generation, key.turn_id, version.sequence, _digest(proposal.reply))
        ticket = PublicationTicket(ticket_id, proposal.reply, content)
        accepted = ConversationState(version, name, dialogue, index, key.attempt, ticket)
    except Exception:
        raise session.SessionProcessingError("session_processing_failed") from None
    return Acceptance("ACCEPTED", accepted, ticket)


def _finalize(current, ticket, outcome):
    if outcome == "PUBLISHED":
        dialogue = publish(current.dialogue, ticket, current.content_index)
    elif ticket.content:
        dialogue = replace(current.dialogue, pending=None, pending_origin=None, choices=())
    else:
        dialogue = DialogueSnapshot(recent_variants=current.dialogue.recent_variants)
    state = replace(current, version=replace(current.version, sequence=current.version.sequence + 1),
                    dialogue=dialogue, pending_ticket=None)
    _validate_state(state)
    return PublicationResult(outcome, state)


def record_publication(current, receipt):
    _validate_state(current)
    if type(receipt) is not PublicationReceipt or type(receipt.ticket_id) is not TicketId:
        raise TypeError("invalid_publication_receipt")
    if not _valid_ticket_id(receipt.ticket_id):
        raise ValueError("invalid_publication_receipt")
    if receipt.outcome not in ("PUBLISHED", "PUBLICATION_UNCONFIRMED"):
        raise ValueError("invalid_publication_outcome")
    ticket = current.pending_ticket
    if current.closed or ticket is None or ticket.id != receipt.ticket_id:
        return PublicationResult("STALE_RECEIPT", current)
    try:
        return _finalize(current, ticket, receipt.outcome)
    except Exception:
        return _finalize(current, ticket, "PUBLICATION_UNCONFIRMED")


def deliver_reply(state, ticket, *, write, flush):
    """Finalize one ticket after a complete sink write and successful flush."""
    _validate_state(state)
    if type(ticket) is not PublicationTicket:
        raise TypeError("invalid_publication_ticket")
    if state.closed or state.pending_ticket != ticket:
        return PublicationResult("STALE_RECEIPT", state)
    text = ticket.reply.text
    try:
        count = write(text)
        if type(count) is not int or count != len(text):
            raise OSError("incomplete_reply")
        flush()
    except (OSError, ValueError):
        # Text streams use ValueError for closed streams and encoding failures.
        return _finalize(state, ticket, "PUBLICATION_UNCONFIRMED")
    return record_publication(state, PublicationReceipt(ticket.id, "PUBLISHED"))


def reset_conversation(current):
    _validate_state(current)
    if current.closed:
        raise ValueError("conversation_closed")
    old = current.version
    name = session.reset_session(current.name_state, session_id=old.session_id)
    version = ConversationVersion(old.session_id, name.version.generation, 0, 0)
    return ConversationState(version, name, last_accepted_attempt=current.last_accepted_attempt)


def close_conversation(current):
    _validate_state(current)
    if current.closed:
        return current
    return replace(current, version=replace(current.version, sequence=current.version.sequence + 1),
                    closed=True, dialogue=DialogueSnapshot(), pending_ticket=None)
