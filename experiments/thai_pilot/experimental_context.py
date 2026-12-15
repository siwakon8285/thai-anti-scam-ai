"""Opt-in experimental Pilot adapter over the existing Conversation lifecycle."""

from dataclasses import dataclass, field, replace

from thai_ai import conversation
from thai_ai._linguistic_types import Analysis as ContextAnalysis
from thai_ai.session import SessionProcessingError

from . import _analyze_request, context_from_turn
from . import memory_language as language, structured_memory as memory
from . import continuity
from .knowledge_r17 import everyday_knowledge
from .model import Analysis, Frame, Plan, SearchStage
from .planner import _activity_question, plan_adjacent_description, plan_clarification_answer, plan_memory


_CAPABILITY_ACTOR = "r22-capability-actor"
_PRINCIPAL = "speaker"
_SUMMARY_LIMIT = 8


@dataclass(frozen=True, slots=True)
class Focus:
    key: memory.FactKey
    revision: int
    turn: conversation.TurnKey


@dataclass(frozen=True, slots=True)
class TopicMention:
    entity: str
    label: str = field(repr=False)
    source: memory.Source


@dataclass(frozen=True, slots=True)
class Session:
    conversation: conversation.ConversationState
    memory: memory.Store
    scope: object = field(repr=False, compare=False)
    bound_conversation: conversation.ConversationState = field(repr=False, compare=False)
    focus: Focus | None = field(default=None, repr=False)
    count_mentions: tuple[Focus, ...] = field(default=(), repr=False)
    topics: tuple[TopicMention, ...] = field(default=(), repr=False)
    prior: continuity.PriorTurn | None = field(default=None, repr=False)


@dataclass(frozen=True, slots=True)
class Turn:
    state: Session
    text: str = field(repr=False)
    turn_id: str
    strategy: str
    publication: str
    analysis: Analysis | None = field(default=None, repr=False)
    context_origin: str | None = None
    memory_status: str = "NO_CHANGE"
    memory_proposal: language.Reading | None = field(default=None, repr=False)
    resolved_frames: tuple[Frame, ...] = ()
    memory_validation: str = "NO_CHANGE"
    response_provenance: tuple[str, ...] = ()
    retrieved: tuple[memory.Fact, ...] = field(default=(), repr=False)
    memory_plan: "Plan | None" = field(default=None, repr=False)
    dialogue_link: continuity.Link | None = None


def _snapshot(live, store):
    return Session(live, store, store.scope, live)


def new_session(session_id, *, max_facts=128):
    store = memory.new_store(session_id, _PRINCIPAL, max_facts=max_facts)
    return _snapshot(conversation.new_conversation(session_id=session_id), store)


def reset_session(state):
    _check_session(state)
    return _snapshot(conversation.reset_conversation(state.conversation), memory.reset(state.memory))


def close_session(state):
    _check_session(state)
    store = replace(state.memory, facts=(), superseded=())
    return _snapshot(conversation.close_conversation(state.conversation), store)


def _check_session(state):
    version = state.conversation.version
    if (state.conversation is not state.bound_conversation or state.memory.scope is not state.scope
            or state.memory.principal != _PRINCIPAL
            or state.prior is not None and state.prior.published_state is not state.conversation
            or (state.memory.version.session_id, state.memory.version.generation) !=
            (version.session_id, version.generation)):
        raise ValueError("memory_session_mismatch")


def _checked_reply(proposal, text, strategy, pending):
    # Preserve validated Name transition, input kind and original context analysis.
    analysis = proposal.reply.analysis or ContextAnalysis("pilot-r22", "content", "NO_ANALYSIS", (), (), (), ())
    question = None
    if pending:
        turn_id = proposal.key.turn_id
        role, predicate = (("CAUSE", "EXPERIENCE_CAUSE") if pending == "r22-experience-cause"
                           else ("DETAIL", "CLARIFY_DETAIL"))
        question = conversation.QuestionDescriptor(
            f"{turn_id}-q1", "OPEN", role, predicate, f"{turn_id}-pilot", None, (), pending)
    reply = conversation.Reply("CONTEXTUAL", text, analysis=analysis, strategy=strategy,
                               variant_id=strategy, question=question)
    return replace(proposal, reply=reply, _reply_digest=conversation._digest(reply))


def _published_pending(state, projected):
    cue = projected.pending_question
    if cue is not None and cue.origin.source == "PUBLISHED_ASSISTANT":
        return state.dialogue.pending.reason, cue.origin.turn_id
    return None, None


def _capability_answer(initial):
    """An exact reply that names the addressee as the recipient of the pending ask."""
    if (initial.status != "SUPPORTED" or initial.spelling or len(initial.frames) != 1
            or tuple(act.function for act in initial.acts) != ("ASK_TOPIC",)):
        return None
    frame = initial.frames[0]
    if not (frame.predicate == "ASK" and frame.object == "ADDRESSEE" and frame.scope == "DIRECT"
            and frame.polarity == "POSITIVE" and frame.actor in (None, "SPEAKER")):
        return None
    # The question is licensed by the pending detector. Preserve current-turn
    # evidence on the answer fragment rather than inventing a source span.
    capability = replace(frame, predicate="CAPABILITY", concept="DO", actor="ADDRESSEE",
                         object=None, modality="QUESTIONED", requested_role="VALUE",
                         requested_roles=("VALUE",), ability=True)
    return _activity_question(initial.view, capability), (capability,)


def _plain_capability_question(initial):
    if initial.status != "SUPPORTED" or initial.spelling or len(initial.frames) != 1:
        return False
    frame = initial.frames[0]
    return (frame.concept == "DO" and frame.ability and frame.actor is None and frame.scope == "DIRECT"
            and frame.polarity == "POSITIVE" and frame.time is None and frame.aspect is None
            and frame.embedded_modality is None)


def _project_facts(store, entity=None):
    return tuple(fact for fact in store.facts if fact.key.predicate in memory.PROJECT_SLOTS
                 and (entity is None or fact.key.entity == entity) and language.owned_fact(store, fact))


def _active_project(state):
    focus = state.focus
    if focus is None or focus.key.predicate not in memory.PROJECT_SLOTS:
        return None
    return next((fact for fact in _project_facts(state.memory, focus.key.entity)
                 if fact.key == focus.key and fact.revision == focus.revision), None)


def _bind_project(state, reading):
    """Resolve only reference expressions licensed by the current construction."""
    if reading.reference is None or reading.entity is not None:
        return reading, None, None, ()
    active = _active_project(state)
    reference = reading.reference
    if reference == "UNSPECIFIED":
        return reading, None, "UNRESOLVED", ()
    if reference in ("ACTIVE", "RETURN") and active is not None:
        entity, label, turn = active.key.entity, active.subject, state.focus.turn
    elif reference == "ACTIVE":
        return reading, None, "UNRESOLVED", ()
    else:
        entities = {fact.key.entity for fact in _project_facts(state.memory)}
        version = state.memory.version
        eligible = tuple(topic for topic in state.topics if topic.entity in entities
                         and (topic.source.turn.session_id, topic.source.turn.generation) ==
                         (version.session_id, version.generation))
        if reference == "RETURN":
            if len(eligible) != 1:
                return (reading, None, "AMBIGUOUS" if eligible else "UNRESOLVED",
                        tuple(topic.label for topic in eligible[:4]))
            chosen, = eligible
        elif reference in ("FIRST", "SECOND"):
            if len(eligible) < 2:
                return reading, None, "UNRESOLVED", ()
            chosen = eligible[0 if reference == "FIRST" else 1]
        else:
            return reading, None, "UNRESOLVED", ()
        entity, label, turn = chosen.entity, chosen.label, chosen.source.turn
    value = replace(reading.value, object=label) if isinstance(reading.value, memory.SemanticValue) else reading.value
    source = replace(reading.source, antecedent=turn) if reading.source else None
    bound = replace(reading, entity=entity, label=label, value=value, source=source)
    return bound, turn, None, ()


def _memory_decision(state, reading, key):
    store = state.memory
    op, predicate = reading.op, reading.predicate
    if reading.reason or (op != "READ" and reading.source is None):
        return ("UNKNOWN" if op == "SIMULATE" else "INVALID_CLAIM"), (), None, None
    if reading.pointer or reading.prior is not None:
        if state.focus is None or state.focus.key.predicate != predicate:
            return "UNRESOLVED", (), None, None
        reading = replace(reading, entity=state.focus.key.entity)
        context_turn = state.focus.turn
    else:
        context_turn = None
    if op in ("TOPIC", "SUMMARY"):
        matching = _project_facts(store, reading.entity)
        if not matching:
            return "UNKNOWN", (), None, context_turn
        if op == "SUMMARY":
            return "SUMMARY", matching[:_SUMMARY_LIMIT], None, context_turn
        anchor = next((fact for fact in matching if fact.key.predicate == "PROJECT"), matching[0])
        return "TOPIC", (anchor,), None, context_turn
    matching = language.matching_facts(store, reading)
    if op == "READ":
        if reading.entity is None and predicate == "ATTRIBUTE":
            return ("AMBIGUOUS" if len(matching) > 1 else "UNRESOLVED"), (), None, None
        if reading.entity is None and predicate == "QUANTITY":
            if not reading.unit:
                return "UNRESOLVED", (), None, None
            mentions = {(focus.key, focus.revision): focus.turn for focus in state.count_mentions}
            matching = tuple(fact for fact in matching if (fact.key, fact.revision) in mentions)
            if not matching:
                return "UNRESOLVED", (), None, None
            if len(matching) == 1:
                context_turn = mentions[matching[0].key, matching[0].revision]
        if len(matching) != 1:
            return ("AMBIGUOUS" if matching else "UNKNOWN"), (), None, context_turn
        fact, = matching
        if reading.historical:
            prior = next((item for item in store.superseded if item.origin == fact.prior_origin
                          and item.key == fact.key and language.owned_fact(store, item)), None)
            return ("HISTORICAL", (prior,), None, context_turn) if prior else ("UNKNOWN", (), None, context_turn)
        status = "OPEN" if fact.epistemic == "OPEN" else "FOUND"
        return status, matching, None, context_turn
    if op == "SIMULATE" and not matching:
        return "UNKNOWN", (), None, None
    if op == "CORRECT":
        if len(matching) != 1:
            return "NO_CHANGE", (), None, context_turn
        if reading.prior is not None and (matching[0].value != reading.prior or
                                          matching[0].revision != state.focus.revision):
            return "NO_CHANGE", (), None, context_turn
    fact = matching[0] if matching else None
    fact_key = fact.key if fact else memory.FactKey(store.principal, reading.entity, predicate, reading.member)
    command = memory.Command(key, op, fact_key, reading.value,
                             mode="HYPOTHETICAL" if op == "SIMULATE" else "ASSERTED",
                             prior_revision=fact.revision if fact and op in ("CORRECT", "SIMULATE") else None,
                             simulated_op="DECREASE" if op == "SIMULATE" else None,
                             evidence=reading.source, subject=reading.label)
    proposal = memory.prepare(store, command)
    used = matching if proposal.preview.status == "SIMULATED" else ()
    if (proposal.preview.status == "NO_CHANGE" and op == "SET" and fact is not None
            and reading.source.construction.startswith("DISCOURSE_") and fact.value == reading.value):
        if predicate == "PROJECT":
            return "TOPIC", (fact,), None, context_turn
        used = (fact,)
    return proposal.preview.status, used, proposal, context_turn


def _next_session(state, published, store, reading, status, key, facts):
    next_state = replace(_snapshot(published.state, store), topics=state.topics)
    if reading is None or published.status != "PUBLISHED":
        return next_state
    if status in ("FOUND", "OPEN", "TOPIC"):
        fact, = facts
        next_state = replace(next_state, focus=Focus(fact.key, fact.revision, key))
    if status in ("SUMMARY", "HISTORICAL"):
        # A historical answer cannot turn a superseded fact into the active focus.
        selected = facts[0]
        active = next(fact for fact in store.facts if fact.key == selected.key)
        next_state = replace(next_state, focus=Focus(active.key, active.revision, key))
    if status == "NO_CHANGE" and facts and reading.predicate in memory.PROJECT_SLOTS:
        fact, = facts
        next_state = replace(next_state, focus=Focus(fact.key, fact.revision, key))
    if status == "UNKNOWN" and reading.entity and reading.predicate in memory.PROJECT_SLOTS:
        if anchors := _project_facts(store, reading.entity):
            anchor = anchors[0]
            next_state = replace(next_state, focus=Focus(anchor.key, anchor.revision, key))
    if status == "WRITE" and reading.predicate in memory.PROJECT_SLOTS:
        fact = next(fact for fact in store.facts if fact.origin is key)
        if all(topic.entity != fact.key.entity for topic in state.topics):
            mention = TopicMention(fact.key.entity, fact.subject, fact.evidence)
            next_state = replace(next_state, topics=(*state.topics, mention)[-store.max_facts:])
        if fact.epistemic == "DISCOURSE" or reading.op == "CORRECT":
            next_state = replace(next_state, focus=Focus(fact.key, fact.revision, key))
    if status == "CONFLICT" and (active := _active_project(state)) and active.key.entity == reading.entity:
        next_state = replace(next_state, focus=state.focus)
    if reading.predicate == "QUANTITY" and status in ("WRITE", "FOUND", "SIMULATED"):
        fact = facts[0] if facts else next(item for item in store.facts if item.origin is key)
        focus = Focus(fact.key, fact.revision, key)
        earlier = tuple(mention for mention in state.count_mentions if mention.key != fact.key)
        mentions = (*earlier, focus) if status == "WRITE" else (focus,)
        next_state = replace(next_state, count_mentions=mentions)
        if reading.op == "CORRECT":
            next_state = replace(next_state, focus=focus)
    return next_state


@dataclass(frozen=True, slots=True, repr=False)
class _Preparation:
    proposal: conversation.TurnProposal
    strategy: str
    analysis: Analysis | None
    origin: str | None
    validation: str
    reading: language.Reading | None
    frames: tuple[Frame, ...]
    provenance: tuple[str, ...]
    retrieved: tuple[memory.Fact, ...]
    memory_plan: Plan | None
    link: continuity.Link | None
    write: memory.Proposal | None
    publish_prior: bool
    intent_reading: language.Reading | None

    def intent_status(self):
        """Classify the original operation separately from its selected outcome."""
        plan, reading = self.memory_plan, self.reading
        if self.intent_reading is not None and self.intent_reading.reason == "INCOMPLETE_PROJECT_DETAIL":
            return "INSUFFICIENT_EVIDENCE"
        if (self.write is not None or self.validation == "WRITE"
                or any(r.op == "SET" or r.op in memory._MUTATIONS
                       for r in (self.intent_reading, reading) if r is not None)):
            return "WRITE_PRESENT"
        if self.intent_reading is not None and self.intent_reading.reason:
            return "INSUFFICIENT_EVIDENCE"
        if reading is None:
            if plan is not None or self.intent_reading is not None:
                return "INSUFFICIENT_EVIDENCE"
            if self.proposal.reply.route == "NAME" or self.proposal._kind in ("empty", "format_only"):
                return "PROVEN_NON_WRITE"
            analysis = self.analysis
            if (analysis is not None and not analysis.truncated
                    and len(analysis.view.nfc) <= language._MAX_CLAIM_LENGTH
                    and analysis.plan.strategy == self.strategy
                    and (analysis.status == "SUPPORTED" or
                         analysis.plan.semantic_authorization.kind == "SAFE_PARTIAL_RESPONSE")):
                return "PROVEN_NON_WRITE"
            return "INSUFFICIENT_EVIDENCE"
        if (plan is None or plan.strategy != self.strategy
                or plan.basis[:2] != (self.validation, f"{reading.op}:{reading.predicate}")):
            return "INSUFFICIENT_EVIDENCE"
        if reading.op == "SIMULATE":
            if (self.validation == "SIMULATED" and plan.strategy == "MEMORY_SIMULATE"
                    and reading.source is not None and len(self.retrieved) == 1):
                return "PROVEN_NON_WRITE"
        elif (reading.op in ("READ", "TOPIC", "SUMMARY")
              and plan.strategy in ("MEMORY_READ", "MEMORY_TOPIC", "MEMORY_SUMMARY",
                                    "MEMORY_HISTORY", "CLARIFY_MEMORY_REFERENT")):
            return "PROVEN_NON_WRITE"
        return "INSUFFICIENT_EVIDENCE"

    def no_write(self):
        return self.intent_status() == "PROVEN_NON_WRITE"


def _prepare_turn(state, text, *, key, knowledge=None):
    """Compute the selected candidate once. No acceptance or output capability."""
    live = state.conversation
    version = live.version
    _check_session(state)
    if key is None:
        key = conversation.TurnKey(version.session_id, version.generation, live.last_accepted_attempt + 1)
    projected = conversation.project_context(live, key=key)
    proposal = conversation.prepare_turn(text, live, key=key)
    initial = None
    memory_proposal = None
    memory_plan = None
    retrieved = ()
    reading = None
    intent_reading = None
    used_origin = None
    resolved_frames = ()
    memory_status = "NO_CHANGE"
    strategy = proposal.reply.strategy or proposal.reply.route
    provenance = ("SESSION_ROUTE",)
    dialogue_link = None
    publish_prior = False
    if proposal.reply.route != "NAME" and proposal._kind == "content":
        use_continuity = knowledge is None
        knowledge = everyday_knowledge() if knowledge is None else knowledge
        initial = _analyze_request(text, turn=key, knowledge=knowledge, graph_profile="E", conversation_foundation=True,
                                   preserve_lexical_evidence=True,
                                   acknowledge_independent=True if use_continuity else None)
        if use_continuity:
            initial = continuity.complete_reading(initial, key, knowledge, _analyze_request)
        response = initial.plan
        provenance = ("PILOT_PLAN",)
        pending = None
        topic_binding = None
        marker, origin = _published_pending(live, projected)
        if initial.status != "ABSTAIN":
            active = _active_project(state)
            subject = None
            if active is not None:
                focus_turn = state.focus.turn
                if (focus_turn.session_id, focus_turn.generation, focus_turn.attempt + 1) == (
                        key.session_id, key.generation, key.attempt):
                    subject = active.subject
            intent_reading = language._read_evidence(initial, knowledge, key, _analyze_request,
                                                     project_subject=subject)
            reading = language._legacy_reading(intent_reading)
            if reading is None:
                reading = language.from_pending(marker, initial.view, knowledge, key)
                if intent_reading is None:
                    intent_reading = reading
                if (reading is not None and reading.predicate in memory.PROJECT_SLOTS
                        and not _project_facts(state.memory, reading.entity)):
                    reading = None
                if reading is not None:
                    used_origin = origin
        if reading is not None:
            provenance = ("MEMORY_VALIDATION", "MEMORY_DIALOGUE_PLAN")
            reading, topic_binding, unresolved, choices = _bind_project(state, reading)
            if unresolved:
                memory_status, decision, binding = unresolved, None, None
            else:
                memory_status, retrieved, decision, binding = _memory_decision(state, reading, key)
            binding = topic_binding or binding
            if binding is not None:
                used_origin = binding.turn_id
            memory_plan, pending = plan_memory(reading, memory_status, retrieved,
                                               decision.preview.value if decision else None, used_origin,
                                               choices=choices)
            reply, strategy = memory_plan.text, memory_plan.strategy
            if memory_status == "WRITE":
                memory_proposal = decision
        else:
            if (marker == continuity.CHOICE_QUESTION and state.prior is not None
                    and origin == state.prior.key.turn_id
                    and (choice := continuity.resolve_choice(state.prior, live.dialogue.pending, initial, key))):
                chosen, dialogue_link = choice
                response = plan_clarification_answer(dialogue_link.interpretation)
                resolved_frames = chosen.frames
            elif description := continuity.resolve_description(state.prior, initial, key):
                referent, described, dialogue_link = description
                response = plan_adjacent_description(referent, described)
            elif marker == _CAPABILITY_ACTOR and (answered := _capability_answer(initial)):
                response, resolved_frames = answered
                used_origin = origin
            elif response.strategy == "CLARIFY_CAPABILITY" and _plain_capability_question(initial):
                provenance += ("PENDING_QUESTION",)
                pending = _CAPABILITY_ACTOR
                response = replace(response, text="ถามถึงผมหรือคนอื่นครับ? ถ้าถึงผม ตอบว่า «ถามคุณ» ได้ครับ")
            elif marker == "r22-experience-cause" and initial.status == "SUPPORTED":
                cue = context_from_turn(live, key=key)
                if cue and (cue.predicate, cue.role) == ("EXPERIENCE_CAUSE", "CAUSE"):
                    bound = _analyze_request(text, turn=key, context=cue, knowledge=knowledge, graph_profile="E",
                                             conversation_foundation=True)
                    if any(act.antecedent_turn_id == origin for act in bound.acts):
                        response, used_origin = bound.plan, origin
                        resolved_frames = bound.frames
            if dialogue_link is not None:
                used_origin = dialogue_link.source_turn
                provenance += (dialogue_link.kind,)
            elif use_continuity and continuity.choice_question(initial, key):
                pending = continuity.CHOICE_QUESTION
                publish_prior = True
                provenance += ("PENDING_QUESTION",)
            elif use_continuity and continuity.acquisition(initial, key):
                publish_prior = True
            reply, strategy = response.text, response.strategy
            if strategy == "ACKNOWLEDGE_AFFECT" and initial.status == "SUPPORTED":
                provenance += ("PUBLISHED_FOLLOW_UP",)
                pending = "r22-experience-cause"
                reply += " อยากเล่าว่าเกิดอะไรขึ้นไหมครับ?"
        if used_origin:
            provenance += ("CONTEXT_RESOLUTION",)
            reason = (dialogue_link.kind if dialogue_link else
                      "TOPIC_" + reading.reference if topic_binding else "PUBLISHED_PENDING")
            initial = replace(initial, recovery=(*initial.recovery, SearchStage("CONTEXT", reason, 1, 1)))
        proposal = _checked_reply(proposal, reply, strategy, pending)
    return _Preparation(proposal, strategy, initial, used_origin, memory_status, reading,
                        resolved_frames, provenance, retrieved, memory_plan, dialogue_link,
                        memory_proposal, publish_prior, intent_reading)


def step(state, text, *, write, flush, key=None, knowledge=None):
    """Publish one exact reply and return the next immutable experimental snapshot."""
    prepared = _prepare_turn(state, text, key=key, knowledge=knowledge)
    proposal = prepared.proposal
    key = proposal.key
    reading, memory_proposal = prepared.reading, prepared.write
    accepted = conversation.accept_turn(state.conversation, proposal, key=key)
    if accepted.ticket is None:
        raise SessionProcessingError("experimental_turn_not_accepted")
    published = conversation.deliver_reply(accepted.state, accepted.ticket, write=write, flush=flush)
    store = state.memory
    memory_status = prepared.validation
    if memory_status == "INVALID_CLAIM" and reading.op == "CORRECT":
        memory_status = "NO_CHANGE"
    if memory_proposal is not None:
        # The synthetic prototype input is derived only from this exact ticket's
        # real sink outcome. Preview/validation alone cannot commit.
        outcome = memory.commit(store, memory_proposal,
                                memory.Receipt(memory_proposal, published.status == "PUBLISHED"))
        store, memory_status = outcome.state, outcome.status
    next_state = _next_session(state, published, store, reading, memory_status, key, prepared.retrieved)
    if prepared.publish_prior and published.status == "PUBLISHED":
        next_state = replace(next_state, prior=continuity.PriorTurn(key, published.state, prepared.analysis))
    return Turn(next_state, proposal.reply.text, key.turn_id, prepared.strategy, published.status,
                prepared.analysis, prepared.origin, memory_status, reading, prepared.frames,
                prepared.validation, prepared.provenance, prepared.retrieved, prepared.memory_plan, prepared.link)
