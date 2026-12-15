"""Compose typed slots shared by activity statements, questions and affect."""

from dataclasses import dataclass, field, replace
from functools import partial

from .features import (EventAttachment, EventComposition, Operator, SituatedEvent, TemporalAttachment,
                       compatible_modifier, event_modifier)
from .knowledge import PLACE_CLASS
from .lexicon import CapacityLimit
from .resources import ENTITY_SLOTS, SKILLED_ACTIVITIES
from .model import (Act, AssessedFrame, AssessmentEvidenceRefs, Candidate, Frame, QualityAssessment,
                    Relation, UnresolvedReference)
from .pragmatics import MARKED_REGISTERS, clause_markers, is_epithet, mark
from .phrases import (NUMERAL_KINDS, NominalPhrase, classifier_classes, counted_part, nominal_modifiers, quantity_part,
                      unresolved_nominal)
from .source_binding import record_construction_readings
from .vocabulary import bundled_vocabulary


@dataclass(slots=True)
class ClauseCache:
    """Memoize evidence-bound clause readings within one analysis."""

    limit: int
    readings: dict = field(default_factory=dict)
    hits: int = 0


def _kind(token):
    return token.entry.kind if token is not None else None


class Cursor:
    __slots__ = ("tokens", "index")

    def __init__(self, tokens):
        self.tokens = tokens
        self.index = 0

    def take(self, *kinds):
        if self.index < len(self.tokens) and _kind(self.tokens[self.index]) in kinds:
            token = self.tokens[self.index]
            self.index += 1
            return token
        return None

    @property
    def rest(self):
        return self.tokens[self.index:]


def _value(token):
    return token.entry.concept if token is not None else None


def _span(tokens):
    return tokens[0].start, tokens[-1].end


def _tail(tokens):
    """Remove only licensed clause-final punctuation and particle edges."""
    end = len(tokens)
    questioned = False
    if end and _kind(tokens[end - 1]) == "PUNCTUATION":
        questioned = tokens[end - 1].surface == "?"
        end -= 1
    polar = False
    # One politeness/register particle may follow an interrogative particle.
    if end and _kind(tokens[end - 1]) == "PARTICLE":
        end -= 1
    if end and _kind(tokens[end - 1]) == "POLAR":
        end -= 1
        polar = True
    return tokens[:end], questioned or polar, polar


def _front(cursor):
    time = actor = unknown_actor = None
    for _ in range(2):
        if time is None and (marker := cursor.take("TIME")):
            time = _value(marker)
        elif actor is None and unknown_actor is None and (owner := cursor.take("PERSON", "RELATION", "WH_ACTOR")):
            if _kind(owner) == "WH_ACTOR":
                unknown_actor = owner
            else:
                actor = _value(owner)
            if _kind(owner) == "RELATION":
                cursor.take("PERSON")
        else:
            break
    return actor, time, unknown_actor


def _register(tokens):
    registers = {t.entry.register for t in tokens}
    return next((kind for kind in (*MARKED_REGISTERS, "CASUAL", "POLITE") if kind in registers), "UNMARKED")


def _merge_unknown(tokens):
    grouped = []
    for token in tokens:
        if grouped and grouped[-1][1] == token.start:
            grouped[-1] = grouped[-1][0], token.end
        else:
            grouped.append((token.start, token.end))
    return tuple(grouped)


def _modifiers(cursor):
    modifiers = ()
    while cursor.rest:
        token = cursor.rest[0]
        modifier = event_modifier(token.entry, token.evidence)
        if modifier is None:
            break
        if not compatible_modifier(modifiers, modifier):
            return None
        modifiers = (*modifiers, modifier)
        cursor.index += 1
    return modifiers


def _operators(*, question, negative, outer_negation, evidential, modal,
               ongoing, continuative, phase, end_phase, trailing, unable, ability):
    result = []
    if question:
        result.append(Operator("QUESTION", "QUESTIONED", question.evidence))
    if negative and outer_negation:
        result.append(Operator("NEGATION", "NEGATIVE", negative.evidence))
    if evidential:
        result.append(Operator("MODAL", _value(evidential), evidential.evidence))
    if modal:
        result.append(Operator("MODAL", _value(modal), modal.evidence))
    if unable:
        result.extend((Operator("NEGATION", "NEGATIVE", unable.evidence),
                       Operator("MODAL", "ABLE", unable.evidence)))
    elif ability:
        result.append(Operator("MODAL", "ABLE", ability.evidence))
    if negative and not outer_negation:
        result.append(Operator("NEGATION", _value(negative), negative.evidence))
    if marker := ongoing or continuative or trailing:
        aspect = "CONTINUING" if marker is continuative else _value(marker)
        result.append(Operator("ASPECT", aspect, marker.evidence))
    if marker := phase or end_phase:
        result.append(Operator("PHASE", _value(marker), marker.evidence))
    return tuple(result)


def _situated_roles(cursor, knowledge, *, destination):
    """Consume grounded event adjuncts, keeping role questions distinct from values."""
    values = []
    seen = set()
    query = None
    while cursor.rest:
        start = cursor.index
        cue = cursor.take("LOCATIVE", "COMPANION_MARKER", "WH_LOCATION")
        kind = _kind(cue)
        if kind == "COMPANION_MARKER":
            role = "COMPANION"
            head = cursor.take("RELATION", "WH_ACTOR")
        elif kind == "LOCATIVE":
            role = "LOCATION"
            head = cursor.take("NOUN")
        elif kind == "WH_LOCATION":
            role, head = "LOCATION", cue
        elif destination and not seen and (head := cursor.take("NOUN")):
            role = "DESTINATION"
        else:
            break
        if head is None and not seen and cursor.rest and all(_kind(token) == "UNKNOWN" for token in cursor.rest):
            cursor.index = start
            break
        if (head is None or head.entry.status != "GROUNDED" or role in seen
                or cue is not None and cue.entry.status != "GROUNDED"):
            return None
        seen.add(role)
        if _kind(head) in ("WH_LOCATION", "WH_ACTOR"):
            if query is not None:
                return None
            query = role, head
        elif role in ("LOCATION", "DESTINATION") and (head.inference or _value(head) not in knowledge.places):
            return None
        else:
            values.append(EventAttachment(role, _value(head), head.entry.canonical,
                                          head.evidence, cue.evidence if cue else None))
    return tuple(sorted(values, key=lambda item: item.role)), query


def _event(tokens, scope, context, knowledge, *, modal_scopes=False, compositional=False, reattach=False):
    core, questioned, polar = _tail(tokens)
    cursor = Cursor(core)
    actor, time, wh_actor = _front(cursor)
    time_cue = next((token for token in core[:cursor.index] if _kind(token) == "TIME"), None)
    trailing = None
    continuative = cursor.take("CONTINUATIVE")
    negative = cursor.take("NEG")
    if continuative and negative:
        return ()  # The compound negative has its own lexical scope.
    pre_modal_negation = negative is not None
    evidential = cursor.take("EVIDENTIAL")
    modal = cursor.take("MODAL")
    if evidential and modal and _value(modal) != "INTENDED":
        return ()
    if modal and not negative:
        negative = cursor.take("NEG")
    ongoing = cursor.take("PROGRESSIVE")
    phase = cursor.take("PHASE_PREFIX", "STOP") if compositional else None
    motion = cursor.take("MOTION")
    intensifier = cursor.take("INTENSIFIER")
    verb = cursor.take("AFFECT", "VERB")
    if not verb or intensifier and _kind(verb) != "AFFECT":
        return ()
    concept = _value(verb)
    polarity = "NEGATIVE" if negative else "POSITIVE"
    modality = "POSSIBLE" if evidential else _value(modal) or "ASSERTED"
    question = questioned or wh_actor is not None
    degree = requested_role = obj = None
    proof = None
    aspect = _value(continuative)
    ability = outcome = unable = question_range = None
    event = argument_phrase = quantity = progress = None
    count_evidence = ()
    attachments = ()
    situated = scope == "DIRECT" and bool(knowledge.lexical_class("COMPANION_MARKER"))
    competing_attachment = False
    roles = ["ACTOR"] if wh_actor else []
    function = "STATE"
    if _kind(verb) == "AFFECT":
        if motion or ongoing or phase:
            return ()
        predicate = "FEEL"
        strength = cursor.take("DEGREE")
        if intensifier:
            if strength:
                return ()
            degree = _value(intensifier)
        if strength:
            degree = _value(strength)
            if cursor.take("REPEAT") and degree == "HIGH":
                degree = "EXTREME"
            if degree == "EXTREME":
                # The degree construction permits a following ไปเลย as emphasis.
                intensifier = cursor.take("MOTION")
                if intensifier and not cursor.take("EMPHASIS"):
                    return ()
                if not intensifier:
                    cursor.take("EMPHASIS")
            else:
                cursor.take("EMPHASIS")
        if not strength and cursor.rest and cursor.rest[0].entry.kind == "ADVICE":
            if concept != "ENJOYMENT":
                return ()
            cursor.take("ADVICE")
        if question:
            function = "CONFIRM" if polar and not wh_actor else "REQUEST_INFO"
    else:
        if concept == "MEET":
            return ()  # Meeting requires the reciprocal construction below.
        predicate = "EAT" if concept == "EAT" else "DO_ACTIVITY"
        wh = cursor.take("WH")
        # In a bare negative clause, ไร can be an indefinite rather than a query.
        if (wh or wh_actor) and negative and not questioned:
            return ()
        destination = situated and _value(motion) == "AWAY" and concept in ("OUTING", "WALK")
        theme = None if wh or destination else cursor.take("NOUN")
        if not (theme or wh) and "THEME_REQUIRED" in verb.entry.arguments:
            return ()
        obj = _value(theme)
        if theme and knowledge.lexical_class("NOMINAL_PROPERTY"):
            argument_phrase = nominal_modifiers(cursor, theme, scope)
            if argument_phrase is None:
                return ()
            if (knowledge.lexical_class("REMAIN") and _value(verb) in ("EAT", "DRINK", "READ", "WRITE")
                    and len(cursor.rest) >= 3 and _kind(cursor.rest[0]) == "MOTION"
                    and _value(cursor.rest[0]) == "AWAY" and _kind(cursor.rest[1]) in NUMERAL_KINDS):
                progress = cursor.take("MOTION")
            if cursor.rest and _kind(cursor.rest[0]) in NUMERAL_KINDS:
                part = quantity_part(cursor, theme, knowledge)
                if part is None:
                    return ()
                argument_phrase = argument_phrase.with_quantity(part)
                quantity = part.quantity
                count_evidence = part.class_evidence
        if theme:
            proof = theme.inference
            if proof and not proof.licenses(verb, concept, "THEME", scope):
                return ()
            specialized = concept if proof else knowledge.complements.get(concept, {}).get(obj)
            if specialized is None:
                return ()
            if concept == "DO":
                concept, obj = specialized, None
        advice = cursor.take("ADVICE") if wh else None
        ability = cursor.take("ABILITY") if wh and not advice else None
        if wh and not advice:
            question_range = _value(cursor.take("QUESTION_RANGE"))
        if ability and concept not in ("DO", "EAT", "READ", "WRITE", "DRINK"):
            return ()
        outcome = _value(cursor.take("OUTCOME"))
        if outcome and concept != "EXAM":
            return ()
        end_phase = cursor.take("PHASE_SUFFIX") if compositional else None
        role_query = None
        if situated:
            attachment_reading = _situated_roles(cursor, knowledge, destination=destination)
            if attachment_reading is None:
                return ()
            attachments, role_query = attachment_reading
        modifiers = _modifiers(cursor) if compositional else ()
        if modifiers is None or phase and end_phase:
            return ()
        competing_attachment = bool((phase or end_phase) and modifiers)
        if competing_attachment and (not reattach or scope != "DIRECT" or len(modifiers) != 1
                                     or modifiers[0].kind not in ("MANNER", "DURATION")):
            return ()
        unable = cursor.take("ABILITY_NEG") if compositional else None
        if unable and (negative or modal or evidential or ability or phase or end_phase or continuative or ongoing):
            return ()
        trailing = cursor.take("ASPECT")
        trailing_aspect = _value(trailing)
        if (phase or end_phase or modifiers or unable) and (
                outcome or (ongoing or continuative) and trailing and trailing_aspect != "ONGOING"
                or end_phase and trailing and trailing_aspect != "COMPLETED"
                or unable and trailing):
            return ()
        if continuative and trailing_aspect not in (None, "ONGOING"):
            return ()
        if progress and (trailing or ongoing or continuative or phase or end_phase or unable
                         or negative or modal or evidential):
            return ()
        aspect = "QUANTIFIED_PROGRESS" if progress else trailing_aspect or aspect
        cursor.take("EMPHASIS")
        if unable:
            polarity, modality = "NEGATIVE", "ABLE"
        if negative and _value(negative) == "NOT_YET":
            aspect = "NOT_YET"
        elif negative:
            aspect = None
        elif ongoing:
            aspect = "ONGOING"
        question = question or bool(wh or role_query)
        if advice:
            function = "REQUEST_ADVICE"
        elif question:
            function = "CONFIRM" if polar and not (wh or wh_actor or role_query) else "REQUEST_INFO"
        else:
            function = "SHARE"
        if ability and concept == "DO" and actor == "ADDRESSEE" and scope == "DIRECT":
            predicate = "CAPABILITY"
        if wh:
            roles.append("VALUE" if predicate == "CAPABILITY" else "THEME")
        if role_query:
            roles.append(role_query[0])
        if attachments or role_query or phase or end_phase or modifiers or unable:
            question_cue = wh or wh_actor or (role_query[1] if role_query else None) or next(
                (token for token in tokens[len(core):] if _kind(token) == "POLAR" or token.surface == "?"), None)
            if unable:
                ability = unable
            event = EventComposition(
                verb.entry.canonical, modifiers,
                _operators(question=question_cue,
                           negative=negative, outer_negation=pre_modal_negation and bool(modal or evidential),
                           evidential=evidential, modal=modal, ongoing=ongoing, continuative=continuative,
                           phase=phase, end_phase=end_phase, trailing=trailing, unable=unable, ability=ability),
                theme=theme.entry.canonical if theme else None,
            )
            if attachments or role_query:
                event = SituatedEvent(event.verb, event.modifiers, event.operators, event.theme, attachments)

    rest = cursor.rest
    unknown_tail = (rest[1:] if situated and predicate != "FEEL" and rest
                    and _kind(rest[0]) in ("COMPANION_MARKER", "LOCATIVE") else rest)
    if rest and (not unknown_tail or not all(_kind(t) == "UNKNOWN" for t in unknown_tail)
                 or predicate != "FEEL" and (question or outcome or theme or scope != "DIRECT")):
        return ()
    if scope == "QUOTED" and actor in ("SPEAKER", "ADDRESSEE"):
        actor = None
    embedded = modality if modal_scopes and question and modality != "ASSERTED" else None
    if question:
        modality = "QUESTIONED"
        if not roles:
            roles.append("VALUE")
    requested_role = roles[0] if len(roles) == 1 else None
    antecedent = None
    if (context is not None and context.predicate == "EXPERIENCE_CAUSE" and context.role == "CAUSE"
            and predicate == "DO_ACTIVITY" and function == "SHARE" and scope == "DIRECT"
            and actor in (None, "SPEAKER") and time != "FUTURE" and modality == "ASSERTED"
            and polarity == "POSITIVE" and not rest and aspect in ("PRIOR", "COMPLETED")):
        function, antecedent = "ANSWER", context.turn_id
    recognized = core[:cursor.index]
    aspect_cue = (ongoing if aspect == "ONGOING" and ongoing else
                  continuative if aspect == _value(continuative) and continuative else
                  trailing if aspect == _value(trailing) else None)
    temporal = tuple(TemporalAttachment(kind, value, cue.entry.canonical, cue.evidence)
                     for kind, value, cue in (("REFERENCE_TIME", time, time_cue),
                                              ("EVENT_ASPECT", aspect, aspect_cue))
                     if cue is not None and cue.entry.status == "GROUNDED")
    frame = Frame(predicate, concept, actor=actor, object=obj, time=time, aspect=aspect,
                  polarity=polarity, modality=modality, degree=degree,
                  negates="MODAL" if unable else
                          ("MODAL" if modal and pre_modal_negation else
                           "DEGREE" if degree else "PREDICATE") if negative else None,
                  scope=scope, requested_role=requested_role,
                  evidence=tuple(t.evidence for t in (*recognized, *tokens[len(core):])),
                  direction=_value(motion), register=_register(tokens),
                  expressive=any((t.transform or "").startswith("ELONGATED_") for t in recognized),
                  ability=bool(ability), requested_roles=tuple(roles), outcome=outcome, embedded_modality=embedded,
                  event=event, question_range=question_range, quantity=quantity,
                  argument_phrase=argument_phrase if argument_phrase and argument_phrase.parts else None,
                  temporal=temporal)
    place_evidence = tuple(relation for attachment in attachments if attachment.role != "COMPANION"
                           for token in recognized if attachment.head is token.evidence
                           for relation in knowledge.class_paths.get((PLACE_CLASS, _value(token)), ()))
    reading = Candidate((frame,), (Act(function, _span(recognized), antecedent),),
                        _merge_unknown(rest), ("AFFECT" if predicate == "FEEL" else "ACTIVITY",),
                        concept_evidence=tuple(dict.fromkeys((*knowledge.class_paths.get((concept, obj), ()),
                                                             *count_evidence, *place_evidence))),
                        graph_inferences=(proof,) if proof else ())
    if not competing_attachment:
        return (reading,)
    event_only = replace(reading, rules=(*reading.rules, "PHASE_ATTACHMENT"))
    phase_bound = replace(event, modifiers=(replace(event.modifiers[0], attachment="PHASE"),))
    return event_only, replace(event_only, frames=(replace(frame, event=phase_bound),))


def _social(tokens, scope, context):
    if scope != "DIRECT":
        return ()
    core, questioned, _ = _tail(tokens)
    cursor = Cursor(core)
    if len(core) == 1 and not questioned and cursor.take("DECLINE"):
        return (Candidate((), (Act("DECLINE", _span(tokens)),), rules=("SOCIAL_DECLINE",)),)
    if cursor.take("THANK"):
        if cursor.rest or questioned:
            return ()
        return (Candidate((), (Act("THANK", _span(tokens)),), rules=("SOCIAL_THANKS",)),)
    if cursor.take("GREET"):
        if cursor.rest or questioned:
            return ()
        return (Candidate((), (Act("GREET", _span(tokens)),), rules=("SOCIAL_GREETING",)),)
    ack = cursor.take("ACK")
    prior = ()
    if ack:
        cursor.take("REPEAT")
        consumed = cursor.index
        if not cursor.rest:
            function = "CONFIRM" if questioned else "ACKNOWLEDGE"
            origin = (context.turn_id if questioned and context and context.role == "TRUTH" else None)
            return (Candidate((), (Act(function, _span(tokens), origin),), rules=("SOCIAL_ACK",)),)
        if questioned:
            return ()
        prior = (Act("ACKNOWLEDGE", _span(core[:consumed])),)
        core = cursor.rest
        cursor = Cursor(core)

    actor, time, wh_actor = _front(cursor)
    if wh_actor:
        return ()
    request = cursor.take("REQUEST")
    if not request and (outcome := cursor.take("OUTCOME")):
        aspect = cursor.take("ASPECT")
        if not cursor.rest and not questioned and _value(aspect) == "COMPLETED":
            frame = Frame("OUTCOME", _value(outcome), actor=actor, time=time, aspect=_value(aspect),
                          register=_register(tokens), evidence=tuple(t.evidence for t in tokens))
            return (Candidate((frame,), (Act("SHARE", _span(core)),), rules=("UNSPECIFIED_OUTCOME",)),)
        return ()
    if closing := cursor.take("CLOSE"):
        if request or cursor.rest or time or actor or questioned:
            return ()
        return (Candidate((), (*prior, Act("CLOSE", (closing.start, closing.end))), rules=("SOCIAL_CLOSE",)),)
    if cursor.take("STOP"):
        topic = cursor.take("TOPIC")
        if request and topic:
            cursor.take("PRIORITY")
        if cursor.rest or questioned or (time or actor or request) and not topic:
            return ()
        functions = ("STOP_TOPIC",) if topic else ("STOP_TOPIC", "CLOSE")
        return tuple(Candidate((), (*prior, Act(f, _span(core))), rules=("SOCIAL_STOP",)) for f in functions)
    if request:
        return ()
    then = cursor.take("LINK")
    deferred = cursor.take("DEFER")
    if then and (_value(then) != "TEMPORAL" or not deferred):
        return ()
    meeting = cursor.take("MEET")
    if meeting is None:
        verb = cursor.take("VERB")
        if _value(verb) == "MEET" and cursor.take("RECIPROCAL"):
            meeting = verb
    if not meeting:
        return ()
    locative = cursor.take("LOCATIVE")
    place = cursor.take("NOUN") if locative else None
    if cursor.rest or locative and not place:
        return ()
    frame = Frame("MEET", "MEET", actor=actor, object=_value(place), time=time or ("FUTURE" if deferred else None),
                  modality="QUESTIONED" if questioned else "INTENDED", scope=scope,
                  requested_role="VALUE" if questioned else None, evidence=tuple(t.evidence for t in core),
                  requested_roles=("VALUE",) if questioned else ())
    meet = Candidate((frame,), (*prior, Act("CONFIRM" if questioned else "STATE", _span(core))),
                     rules=("SOCIAL_MEETING",),
                     relations=(Relation("TEMPORAL", None, len(prior), deferred.evidence, "DEFERRED"),)
                     if deferred else ())
    if time or actor or place or questioned or deferred:
        return (meet,)
    close = Candidate((), (*prior, Act("CLOSE", _span(core))), rules=("SOCIAL_CLOSE",))
    return meet, close


def _frame_reading(tokens, function, rule, *, concept_evidence=(), graph_inferences=(), **fields):
    frame = Frame(evidence=tuple(t.evidence for t in tokens), register=_register(tokens), **fields)
    return (Candidate((frame,), (Act(function, _span(tokens)),), rules=(rule,),
                      concept_evidence=concept_evidence, graph_inferences=graph_inferences),)


def _choice(core, scope):
    if (scope != "DIRECT" or tuple(map(_kind, core)) != ("CHOICE", "NOUN", "POLAR_OPEN", "NOUN")
            or core[1].entry.concept == core[3].entry.concept):
        return ()
    first, second = core[1], core[3]
    frames = tuple(Frame("CHOICE", "OFFER_CHOICE", object=_value(option),
                         modality="QUESTIONED", scope="ALTERNATIVE", requested_role="VALUE",
                         requested_roles=("VALUE",), evidence=(option.evidence,)) for option in (first, second))
    return (Candidate(frames, (Act("OFFER_CHOICE", _span(core)), Act("OPTION", _span((second,)))),
                      rules=("ENTITY_CHOICE",), relations=(Relation("ALTERNATIVE", 0, 1, core[2].evidence),)),)


def _assessment_reading(tokens):
    """Bind a direct quality predicate or the quality of a role complement."""
    core, questioned, _ = _tail(tokens)
    if questioned or not 2 <= len(core) <= 5:
        return ()
    if any(edge.inference is not None or edge.transform in ("SPELLING_EDIT", "RESEGMENTED_EDIT")
           for edge in tokens):
        return ()
    if any(edge.entry.status != "GROUNDED"
           or (_kind(edge) != "PUNCTUATION" and not edge.entry.sense_id) for edge in tokens):
        return ()

    cursor = Cursor(core)
    subject = cursor.take("PERSON", "NOUN")
    if subject is None:
        return ()
    person = _value(subject) if _kind(subject) == "PERSON" else None
    if _kind(subject) == "PERSON" and person not in ("SPEAKER", "ADDRESSEE", "THIRD_PARTY"):
        return ()

    clause_negation = cursor.take("NEG")
    copula = cursor.take("COPULA")
    role_head = modifier_negation = None
    if copula is not None:
        # Bare role polarity is handled by the existing nominal construction.
        # A qualified complement has its own NEG operand and a positive clause.
        if person is None or clause_negation is not None:
            return ()
        role_head = cursor.take("ROLE_NOUN")
        if role_head is None:
            return ()
        modifier_negation = cursor.take("NEG")
    elif person is None and clause_negation is None:
        return ()  # Preserve the legacy positive noun quality reading.

    quality = cursor.take("QUALITY")
    negation = modifier_negation if role_head is not None else clause_negation
    if quality is None or cursor.rest or (negation is not None and _value(negation) != "NEGATIVE"):
        return ()

    def ref(edge):
        # Each edge comes from this cursor and refers to the evidence below.
        return tokens.index(edge) if edge is not None else None

    if role_head is not None:
        concept, actor, target = "ROLE", person, _value(role_head)
        attachment = "ROLE_COMPLEMENT"
        assessed_person = None
        modifier_polarity = "NEGATIVE" if modifier_negation is not None else "POSITIVE"
    else:
        concept, actor, target = "QUALITY", None, _value(subject) if person is None else None
        attachment = "CLAUSE_PREDICATE"
        assessed_person = person
        modifier_polarity = None
    assessment = QualityAssessment(
        attachment, assessed_person, quality.entry.sense_id, quality.entry.canonical, modifier_polarity,
        AssessmentEvidenceRefs(ref(subject), ref(quality), ref(negation), ref(copula), ref(role_head)),
    )
    frame = AssessedFrame(
        "ATTRIBUTE", concept, actor=actor, object=target, assessment=assessment,
        polarity="NEGATIVE" if clause_negation is not None else "POSITIVE",
        negates="PREDICATE" if clause_negation is not None else None,
        evidence=tuple(edge.evidence for edge in tokens), register=_register(tokens),
    )
    return (Candidate((frame,), (Act("STATE", _span(tokens)),), rules=("S1_QUALITY_ASSESSMENT",)),)


def _classification(tokens, scope):
    """Read a nominal classification, referent identification or bare polarity response."""
    if scope != "DIRECT":
        return ()
    core, questioned, _ = _tail(tokens)
    cursor = Cursor(core)
    subject = cursor.take("PERSON", "DEMONSTRATIVE")
    negative = cursor.take("NEG")
    head = cursor.take("CLASSIFICATION_COPULA")
    # This construction takes the simple sentential negator, without aspect.
    if head is None or (negative and negative.entry.canonical != "ไม่"):
        return ()
    polarity = "NEGATIVE" if negative else "POSITIVE"
    if subject is None and not questioned and not cursor.rest:
        return _frame_reading(tokens, "RESPOND_POLAR", "COPULAR_RESPONSE",
                              predicate="POLAR_RESPONSE", concept="AGREEMENT", polarity=polarity,
                              negates="PROPOSITION" if negative else None)
    complement = cursor.take("ROLE_NOUN", "NOUN", "PERSON")
    if subject is None or complement is None or cursor.rest or complement.inference is not None:
        return ()
    identifying = _kind(complement) == "PERSON"
    return _frame_reading(tokens, "CONFIRM" if questioned else "STATE", "COPULAR_CLASSIFICATION",
                          predicate="IDENTIFY" if identifying else "CLASSIFY",
                          concept="REFERENT" if identifying else _value(head),
                          actor=_value(subject), object=_value(complement), polarity=polarity,
                          negates="PREDICATE" if negative else None,
                          modality="QUESTIONED" if questioned else "ASSERTED",
                          requested_role="VALUE" if questioned else None,
                          requested_roles=("VALUE",) if questioned else ())


def _nominal(tokens, scope, knowledge, acquisition_desire, modal_scopes):
    core, questioned, polar = _tail(tokens)
    if core and _kind(core[0]) == "CHOICE":
        return _choice(core, scope)
    if len(core) == 2 and _kind(core[0]) == "NOUN" and _kind(core[1]) == "QUALITY":
        return _frame_reading(tokens, "CONFIRM" if questioned else "STATE", "ENTITY_QUALITY",
                              predicate="ATTRIBUTE", concept="QUALITY", object=_value(core[0]),
                              modality="QUESTIONED" if questioned else "ASSERTED", scope=scope,
                              requested_role="VALUE" if questioned else None,
                              requested_roles=("VALUE",) if questioned else ())

    cursor = Cursor(core)
    actor, time, wh_actor = _front(cursor)
    if wh_actor:
        return ()
    negative = cursor.take("NEG")
    negate_modal = negative is not None
    modal = cursor.take("MODAL") if modal_scopes else None
    if modal and not negative:
        negative = cursor.take("NEG")
    head = cursor.take(*ENTITY_SLOTS)
    if not head:
        return ()
    kind = _kind(head)
    if modal and kind != "MOVE":
        return ()
    predicate, classes = ENTITY_SLOTS[kind]
    if kind == "NAME_QUERY" and (actor is None or scope != "DIRECT" or negative or time):
        return ()
    if kind == "MOVE" and (bool(cursor.take("ORIGIN")) != (_value(head) == "ORIGIN")):
        return ()
    if kind == "PREFER" and cursor.rest and _kind(cursor.rest[0]) in ("VERB", "MOTION"):
        return _preferred_activity(tokens, cursor.rest, scope, actor, time, negative, questioned, knowledge)

    acquisition = cursor.take("ACQUIRE") if acquisition_desire and kind == "DESIRE" else None
    entity = cursor.take(*classes)
    argument_phrase = None
    if _kind(entity) == "NOUN" and knowledge.lexical_class("NOMINAL_PROPERTY"):
        argument_phrase = nominal_modifiers(cursor, entity, scope)
        if argument_phrase is None:
            return ()
    if kind == "REQUEST":
        cursor.take("REQUEST_SOFTENER")
    quantity = trailing_aspect = None
    count_evidence = ()
    if kind == "MOVE" and entity and _kind(entity) == "NOUN" and knowledge.semantic_concept("PURPOSE"):
        trailing_aspect = _value(cursor.take("ASPECT"))
        if (trailing_aspect not in (None, "PRIOR", "COMPLETED")
                or trailing_aspect == "PRIOR" and _value(head) == "ORIGIN"):
            return ()
    if cursor.rest and entity and kind in ("POSSESS", "ACQUIRE") and knowledge.lexical_class("CLASSIFIER"):
        trailing = cursor.take("ASPECT") if kind == "ACQUIRE" else None
        if trailing and _value(trailing) != "PRIOR":
            return ()
        if trailing and not cursor.rest and "ACQUISITION_THEME" in entity.entry.arguments:
            trailing_aspect = _value(trailing)
        else:
            part = quantity_part(cursor, entity, knowledge)
            if part is None or actor == "ADDRESSEE" and not questioned:
                return ()
            if kind == "ACQUIRE" and not trailing:
                trailing = cursor.take("ASPECT")
                if trailing and _value(trailing) != "PRIOR":
                    return ()
            trailing_aspect = _value(trailing)
            quantity = part.quantity
            count_evidence = part.class_evidence
            argument_phrase = (argument_phrase or NominalPhrase(entity, ())).with_quantity(part)
    if not entity or cursor.rest:
        if (kind == "POSSESS" and not entity and scope == "DIRECT" and actor and not (negative or questioned)):
            remaining = cursor.rest
            if len(remaining) > 2 and _kind(remaining[-1]) == "CLASSIFIER" and classifier_classes(remaining[-1]):
                start = len(remaining) - 1
                while start and _kind(remaining[start - 1]) in NUMERAL_KINDS:
                    start -= 1
                argument = remaining[:start]
                phrase = unresolved_nominal(argument)
                part = counted_part(remaining[start:-1], remaining[-1])
                if phrase and part:
                    bounds = _span(argument)
                    ref = UnresolvedReference("THEME", tuple(edge.evidence for edge in argument),
                                              phrase=phrase.with_quantity(part))
                    return (Candidate((), (Act("PARTIAL_ARGUMENT", _span(tokens)),), (bounds,),
                                      ("COUNTED_ENTITY_UNRESOLVED",), references=(ref,)),)
        return ()
    wh = _kind(entity) == "WH"
    proof = entity.inference
    if proof and not (kind == "MOVE" and proof.licenses(head, "MOVE", "DESTINATION", scope)
                      or kind == "PREFER" and proof.licenses(head, "PREFER", "THEME", scope)
                      or kind in ("POSSESS", "ACQUIRE") and quantity and not (negative or questioned)
                      and proof.licenses(head, kind, "THEME", scope)):
        return ()
    if (kind == "MOVE" and not proof and _value(entity) not in knowledge.places
            or kind == "REQUEST" and (negative or questioned or scope != "DIRECT")
            or negative and wh and not questioned):
        return ()
    actor = None if scope == "QUOTED" and actor in ("SPEAKER", "ADDRESSEE") else actor
    question = questioned or wh
    if wh:
        function, role = "REQUEST_INFO", "VALUE" if kind == "NAME_QUERY" else "THEME"
    elif question:
        function, role = ("CONFIRM" if polar else "REQUEST_INFO"), "VALUE"
    else:
        function = {"REQUEST": "REQUEST_ACTION", "MOVE": "SHARE", "ACQUIRE": "SHARE"}.get(kind, "STATE")
        role = None
    aspect = "NOT_YET" if _value(negative) == "NOT_YET" else trailing_aspect
    content_modality = _value(modal) or {"PREFER": "PREFERRED", "DESIRE": "DESIRED",
                                         "REQUEST": "REQUESTED"}.get(kind, "ASSERTED")
    modality = "QUESTIONED" if question else content_modality
    rule = ("ENTITY_MODAL_MOVE" if modal else
            "ENTITY_DESIRED_ACQUISITION" if acquisition else "ENTITY_" + kind)
    classification = knowledge.class_paths.get((PLACE_CLASS, _value(entity)), ()) if kind == "MOVE" else ()
    return _frame_reading(tokens, function, rule,
                          concept_evidence=(*classification, *count_evidence),
                          graph_inferences=(proof,) if proof else (),
                          predicate=predicate, concept="REQUEST_OBJECT" if kind == "REQUEST" else _value(head),
                          actor=actor, object=None if wh else _value(entity), time=time, aspect=aspect, scope=scope,
                          polarity="NEGATIVE" if negative else "POSITIVE",
                          negates=("MODAL" if modal and negate_modal else "PREDICATE") if negative else None,
                          modality=modality, embedded_modality=content_modality if modal and question else None,
                          requested_role=role, requested_roles=(role,) if role else (), quantity=quantity,
                          argument_phrase=argument_phrase if argument_phrase and argument_phrase.parts else None)


def _preferred_activity(tokens, activity, scope, actor, time, negative, questioned, knowledge):
    parsed = _event(activity, scope, None, knowledge)
    if not parsed or parsed[0].unknown:
        return ()
    event, = parsed[0].frames
    if (event.modality != "ASSERTED" or event.actor is not None or event.time is not None
            or event.polarity != "POSITIVE" or event.aspect is not None):
        return ()
    actor = None if scope == "QUOTED" and actor in ("SPEAKER", "ADDRESSEE") else actor
    embedded_event = event.event if isinstance(event.event, SituatedEvent) else None
    return _frame_reading(tokens, "CONFIRM" if questioned else "STATE", "PREFERENCE_ACTIVITY",
                          concept_evidence=parsed[0].concept_evidence,
                          predicate="PREFER", concept=event.concept, object=event.object, actor=actor, time=time,
                          event=embedded_event, direction=event.direction if embedded_event else None,
                          argument_phrase=event.argument_phrase, quantity=event.quantity,
                          scope=scope, modality="QUESTIONED" if questioned else "PREFERRED",
                          aspect="NOT_YET" if _value(negative) == "NOT_YET" else None,
                          polarity="NEGATIVE" if negative else "POSITIVE", negates="PREDICATE" if negative else None,
                          requested_role="VALUE" if questioned else None,
                          requested_roles=("VALUE",) if questioned else ())


def _ability_or_permission(tokens, scope, knowledge):
    core, questioned, _ = _tail(tokens)
    if scope != "DIRECT" or not questioned or len(core) < 2 or _kind(core[-1]) not in ("ABILITY", "SKILL"):
        return ()
    request = _kind(core[0]) == "REQUEST"
    procedural = _kind(core[-1]) == "SKILL"
    parsed = _event(core[int(request):-1], scope, None, knowledge)
    if not parsed or parsed[0].unknown:
        return ()
    frame, = parsed[0].frames
    if (frame.predicate not in ("DO_ACTIVITY", "EAT") or frame.modality != "ASSERTED"
            or frame.polarity != "POSITIVE" or frame.aspect is not None
            or procedural and (request or frame.concept not in SKILLED_ACTIVITIES)
            or request and frame.actor not in (None, "SPEAKER")):
        return ()
    kinds = ("PERMISSION",) if request else ("SKILL",)
    if not (request or procedural) and frame.actor in (None, "SPEAKER"):
        kinds = ("SKILL", "PERMISSION")
    readings = []
    for kind in kinds:
        selected = replace(frame, predicate=kind, modality="QUESTIONED", ability=kind == "SKILL",
                           requested_role="VALUE", requested_roles=("VALUE",),
                           evidence=tuple(t.evidence for t in tokens), register=_register(tokens))
        function = "REQUEST_PERMISSION" if kind == "PERMISSION" else "CONFIRM"
        readings.append(Candidate((selected,), (Act(function, _span(tokens)),), rules=(kind + "_QUESTION",),
                                  concept_evidence=parsed[0].concept_evidence))
    return tuple(readings)


def _quantity_question(tokens, scope):
    core, _, _ = _tail(tokens)
    cursor = Cursor(core)
    actor, time, wh_actor = _front(cursor)
    if scope != "DIRECT" or wh_actor or not cursor.take("REMAIN"):
        return ()
    theme = cursor.take("NOUN")
    if not theme or not cursor.take("WH_QUANTITY") or cursor.rest:
        return ()
    return _frame_reading(tokens, "REQUEST_INFO", "REMAINING_QUANTITY",
                          predicate="REMAIN", concept="REMAIN", actor=actor, object=_value(theme), time=time,
                          modality="QUESTIONED", requested_role="QUANTITY", requested_roles=("QUANTITY",))


def _clause(tokens, scope, context, knowledge, acquisition_desire, modal_scopes, compositional, reattach):
    return (*_event(tokens, scope, context, knowledge, modal_scopes=modal_scopes, compositional=compositional,
                    reattach=reattach),
            *_social(tokens, scope, context),
            *_classification(tokens, scope),
            *_nominal(tokens, scope, knowledge, acquisition_desire, modal_scopes),
            *_ability_or_permission(tokens, scope, knowledge),
            *_quantity_question(tokens, scope))


def _theme_alternative(tokens, scope, knowledge, modal_scopes):
    """Two complete readings of one direct event, with a shared predicate."""
    core, _, _ = _tail(tokens)
    if (scope != "DIRECT" or len(core) < 4 or _kind(core[-2]) != "POLAR_OPEN"
            or _kind(core[-3]) != "NOUN" or _kind(core[-1]) != "NOUN"
            or _value(core[-3]) == _value(core[-1]) or any(token.inference for token in core)):
        return ()
    events = (_event(core[:-2], scope, None, knowledge, modal_scopes=modal_scopes),
              _event((*core[:-3], core[-1]), scope, None, knowledge, modal_scopes=modal_scopes))
    if any(len(items) != 1 or items[0].unknown for items in events):
        return ()
    first, second = (items[0] for items in events)
    frames = first.frames + second.frames
    if any(frame.modality != "ASSERTED" or frame.polarity != "POSITIVE" or not frame.object
           or frame.requested_roles for frame in frames):
        return ()
    choices = tuple(replace(frame, modality="QUESTIONED", requested_role="THEME",
                            requested_roles=("THEME",)) for frame in frames)
    return (Candidate(choices, (Act("REQUEST_ALTERNATIVE", _span(core[:-2])),
                                Act("OPTION", _span(core[-1:]))), rules=("THEME_ALTERNATIVE",),
                      relations=(Relation("ALTERNATIVE", 0, 1, core[-2].evidence),),
                      concept_evidence=tuple(dict.fromkeys(first.concept_evidence + second.concept_evidence))),)


def _dialogue_statement(tokens, scope, knowledge):
    if scope != "DIRECT":
        return ()
    core, questioned, _ = _tail(tokens)
    if (not questioned and tuple(map(_kind, core)) == ("QUALITY",)
            and any(_kind(t) == "PARTICLE" and any(
                row.variant is None and row.entry.register == "POLITE"
                for row in knowledge.sense(t.entry.sense_id)) for t in tokens[1:])):
        return (Candidate((), (Act("SOCIAL_OPEN", _span(tokens)),), rules=("POLITE_OPENING",)),)
    if (knowledge.lexical_class("REMAIN") and tuple(map(_kind, core)) == ("QUALITY",)
            and any(_kind(t) in ("PARTICLE", "POLAR") for t in tokens[1:])):
        return (Candidate((), (Act("UNRESOLVED_ASSESSMENT", _span(tokens)),),
                          rules=("ELLIPTICAL_ASSESSMENT",)),)

    cursor = Cursor(core)
    actor, time, asked_actor = _front(cursor)
    negative = cursor.take("NEG")
    head = cursor.take("ASK_VERB", "COPULA")
    if head is None or asked_actor:
        return ()
    if _kind(head) == "ASK_VERB":
        recipient = cursor.take("PERSON", "RELATION")
        if not recipient or cursor.rest or questioned:
            return ()
        recipient_role = _value(recipient)
        opening = recipient_role == "ADDRESSEE" and actor in (None, "SPEAKER") and not negative and not time
        return _frame_reading(tokens, "ASK_TOPIC" if opening else "SHARE", "ADDRESSED_QUESTION",
                              predicate="ASK", concept=_value(head), actor=actor, object=recipient_role,
                              time=time, polarity="NEGATIVE" if negative else "POSITIVE",
                              negates="PREDICATE" if negative else None,
                              recipient_label=recipient.entry.canonical if _kind(recipient) == "RELATION" else None,
                              requested_role="THEME" if opening else None,
                              requested_roles=("THEME",) if opening else ())
    calendar = cursor.take("CALENDAR")
    if actor or not calendar or cursor.rest:
        return ()
    return _frame_reading(tokens, "CONFIRM" if questioned else "STATE", "CALENDAR_STATE",
                          predicate="CALENDAR", concept=_value(calendar), object=calendar.entry.canonical,
                          time=time, modality="QUESTIONED" if questioned else "ASSERTED",
                          polarity="NEGATIVE" if negative else "POSITIVE",
                          negates="PREDICATE" if negative else None)


def _nominal_advice(tokens, scope):
    core, questioned, _ = _tail(tokens)
    if scope != "DIRECT" or questioned or len(core) < 4 or _kind(core[-1]) != "REQUEST_SOFTENER":
        return ()
    if tuple(map(_kind, core[:2])) != ("REQUEST_HELPER", "ADVICE_REQUEST"):
        return ()
    topic = core[2:-1]
    cursor = Cursor(topic)
    head = cursor.take("NOUN")
    phrase = nominal_modifiers(cursor, head, scope) if head else None
    complete = phrase is not None and not cursor.rest
    unresolved = unresolved_nominal(topic) if not complete else None
    if not complete and not (unresolved and any(part.kind == "UNRESOLVED" for part in unresolved.parts)):
        return ()
    reading, = _frame_reading(tokens, "REQUEST_ADVICE", "NOMINAL_ADVICE",
                              predicate="REQUEST", concept="ADVISE", modality="REQUESTED",
                              object=_value(head) if complete else None, requested_role="THEME",
                              requested_roles=("THEME",),
                              argument_phrase=phrase if complete and phrase.parts else None)
    if complete:
        return (reading,)
    reference = UnresolvedReference("THEME", tuple(edge.evidence for edge in topic), phrase=unresolved)
    return (replace(reading, unknown=(_span(topic),), references=(reference,)),)


def _guidance(tokens, scope, knowledge, modal_scopes):
    if scope != "DIRECT":
        return ()
    if advice := _nominal_advice(tokens, scope):
        return advice
    core, _, _ = _tail(tokens)
    end = len(core)
    if end and _kind(core[end - 1]) == "REQUEST_SOFTENER":
        end -= 1
    explicit = end > 0 and _kind(core[end - 1]) == "ADVICE_REQUEST"
    content_end = end - explicit
    if explicit and content_end and _kind(core[content_end - 1]) == "REQUEST_HELPER":
        content_end -= 1
    if explicit and not content_end:
        return _frame_reading(tokens, "REQUEST_ADVICE", "ADVICE_TOPIC_MISSING",
                              predicate="REQUEST", concept="ADVISE", modality="REQUESTED",
                              requested_role="THEME", requested_roles=("THEME",))

    cursor = Cursor(core[:content_end])
    actor, time, wh_actor = _front(cursor)
    negative = cursor.take("NEG")
    knowledge_head = cursor.take("EPISTEMIC")
    epistemic = bool(negative and knowledge_head and not wh_actor and (explicit or actor in (None, "SPEAKER")))
    if not explicit and not epistemic:
        return ()
    if epistemic:
        cue = cursor.take("CONTENT_LINK") or knowledge_head
        event = cursor.rest
    else:
        event = core[:content_end]
    readings = _event(event, scope, None, knowledge, modal_scopes=modal_scopes)
    if len(readings) != 1 or readings[0].unknown or readings[0].graph_inferences:
        return ()
    reading, = readings
    frame, = reading.frames
    if (frame.requested_role != "THEME" or frame.polarity != "POSITIVE" or frame.ability
            or not (explicit or reading.acts[0].function == "REQUEST_ADVICE")):
        return ()
    if epistemic and frame.actor is None and actor:
        frame = replace(frame, actor=actor)
    request = Act("REQUEST_ADVICE", (event[0].start, tokens[-1].end))
    if not epistemic:
        return (replace(reading, frames=(frame,), acts=(request,), rules=("EXPLICIT_ADVICE",)),)
    prefix = core[:cursor.index]
    state = Frame("EPISTEMIC", _value(knowledge_head), actor=actor, time=time, polarity="NEGATIVE",
                  negates="PREDICATE", evidence=tuple(t.evidence for t in prefix))
    return (Candidate((state, frame), (Act("EXPRESS_UNCERTAINTY", _span(prefix)), request),
                      rules=("UNCERTAINTY_AND_ADVICE",),
                      relations=(Relation("TOPIC", 0, 1, cue.evidence),)),)


def _reason_fragment(tokens, simple):
    if len(tokens) < 2 or _kind(tokens[0]) != "LINK" or _value(tokens[0]) != "CAUSE":
        return ()
    results = []
    for reading in simple(tokens[1:], "DIRECT", None):
        if len(reading.frames) == 1 and not reading.unknown:
            frame, = reading.frames
            if frame.modality == "QUESTIONED" or reading.graph_inferences:
                continue
            framed = replace(frame, scope="REASON_FRAGMENT", evidence=(tokens[0].evidence, *frame.evidence))
            results.append(replace(reading, frames=(framed,), acts=(Act("EXPLAIN_REASON", _span(tokens)),),
                                   rules=(*reading.rules, "STANDALONE_REASON")))
    return tuple(results)


def _comparison(tokens, scope, knowledge):
    core, questioned, _ = _tail(tokens)
    if questioned or len(core) < 3:
        return ()
    cue, reference = core[-2:]
    if _kind(cue) != "COMPARATOR" or _kind(reference) != "TIME":
        return ()
    reading = _event(core[:-2], scope, None, knowledge)
    if not reading or reading[0].unknown:
        return ()
    item, = reading
    frame, = item.frames
    if frame.predicate != "FEEL" or frame.modality != "ASSERTED":
        return ()
    qualifier = _value(cue)
    if frame.polarity == "NEGATIVE":
        if qualifier != "EQUAL":
            return ()
        qualifier = "LESS_THAN"
        frame = replace(frame, negates="COMPARISON")
    basis = Frame("REFERENCE", "TIME", time=_value(reference), scope="COMPARISON_REFERENCE",
                  evidence=(reference.evidence,))
    return (replace(item, frames=(frame, basis), acts=(*item.acts, Act("REFERENCE", _span((reference,)))),
                    relations=(Relation("COMPARISON", 0, 1, cue.evidence, qualifier),)),)


def _combine(left, right, kind, cue, *, qualifier=None):
    shift = len(left.acts)
    other = tuple(replace(rel, target=rel.target + shift,
                          source=rel.source + shift if rel.source is not None else None)
                  for rel in right.relations)
    source, target = (shift, shift - 1) if kind == "CAUSE" else (shift - 1, shift)
    return Candidate(left.frames + right.frames, left.acts + right.acts,
                     left.unknown + right.unknown, left.rules + right.rules,
                     (*left.relations, Relation(kind, source, target, cue.evidence, qualifier), *other),
                     concept_evidence=tuple(dict.fromkeys((*left.concept_evidence, *right.concept_evidence))),
                     graph_inferences=left.graph_inferences + right.graph_inferences,
                     pragmatics=left.pragmatics + right.pragmatics, references=left.references + right.references)


def _pragmatic_clause(tokens, scope):
    core, questioned, _ = _tail(tokens)
    if is_epithet(core) or len(core) == 1 and _kind(core[0]) in ("TABOO_TERM", "EVALUATIVE"):
        note = mark(core, "UNRESOLVED_EXPRESSION", scope,
                    intensity="HIGH" if _kind(core[-1]) == "TABOO_TERM" else "MARKED")
        return (Candidate((), (Act("EXPRESS_UNRESOLVED", _span(tokens)),),
                          rules=("UNRESOLVED_EXPRESSION",), pragmatics=(note,)),)
    cursor = Cursor(core)
    actor, time, wh_actor = _front(cursor)
    if actor is None or wh_actor is not None:
        return ()
    negative = cursor.take("NEG")
    if evaluation := cursor.take("EVALUATIVE"):
        if cursor.rest:
            return ()
        scoped_actor = None if scope == "QUOTED" and actor in ("ADDRESSEE", "SPEAKER") else actor
        reading, = _frame_reading(tokens, "CONFIRM" if questioned else "STATE", "EXPLICIT_EVALUATION",
                                  predicate="EVALUATION", concept=_value(evaluation), actor=scoped_actor, time=time,
                                  polarity="NEGATIVE" if negative else "POSITIVE",
                                  negates="PREDICATE" if negative else None, scope=scope,
                                  modality="QUESTIONED" if questioned else "ASSERTED",
                                  requested_role="VALUE" if questioned else None,
                                  requested_roles=("VALUE",) if questioned else ())
        note = mark((evaluation,), "EVALUATIVE_PREDICATE", scope, role=scoped_actor, intensity="MARKED")
        return (replace(reading, pragmatics=(note,)),)
    if (scope == "DIRECT" and not negative and not time and cursor.take("COPULA", "IDENTITY_COPULA")
            and cursor.take("WH_ACTOR") and not cursor.rest):
        return _frame_reading(tokens, "REQUEST_INFO", "COPULAR_IDENTITY",
                              predicate="IDENTITY", concept="IDENTITY", actor=actor, modality="QUESTIONED",
                              requested_role="VALUE", requested_roles=("VALUE",))
    return ()


def _help_event(tokens, core, questioned, scope):
    cursor = Cursor(core)
    actor = _value(cursor.take("PERSON"))
    intent = cursor.take("MODAL")
    negative = cursor.take("NEG")
    verb = cursor.take("VERB")
    if (actor is None or not verb or _value(verb) != "HELP" or verb.entry.status != "GROUNDED"
            or "BARE_BENEFICIARY" not in verb.entry.arguments
            or intent and _value(intent) != "INTENDED"
            or negative and _value(negative) != "NEGATIVE"):
        return ()
    recipient = _value(cursor.take("PERSON"))
    if recipient is None:
        return ()
    softener = cursor.take("REQUEST_SOFTENER")
    ability = cursor.take("ABILITY")
    unable = cursor.take("ABILITY_NEG", "NEG")
    # The existing compound NEG sense has ability scope only in this suffix slot.
    if (cursor.rest or unable and _kind(unable) == "NEG" and unable.entry.canonical != "ไม่ได้"
            or (ability or unable) and (negative or intent)
            or ability and unable or softener and (negative or unable or intent)):
        return ()

    embedded = "ABLE" if ability or unable else _value(intent)
    function, modality, role = "SHARE", embedded or "ASSERTED", None
    if actor == "ADDRESSEE" and (softener or questioned and ability and recipient == "SPEAKER"):
        function, modality, role = "REQUEST_ACTION", "REQUESTED", "THEME"
    elif actor == "SPEAKER" and recipient == "ADDRESSEE" and questioned and ability:
        function, modality = "OFFER_ACTION", "QUESTIONED"
    elif softener:
        return ()
    elif questioned:
        function, modality, role = "CONFIRM", "QUESTIONED", "VALUE"

    reading, = _frame_reading(
        tokens, function, "HELP_BENEFACTIVE", predicate="DO_ACTIVITY", concept=_value(verb), scope=scope,
        actor=actor, recipient_label=recipient, modality=modality,
        polarity="NEGATIVE" if negative or unable else "POSITIVE",
        negates="MODAL" if unable else "PREDICATE" if negative else None,
        ability=bool(ability or unable), embedded_modality=embedded if modality in ("REQUESTED", "QUESTIONED") else None,
        requested_role=role, requested_roles=(role,) if role else (),
    )
    if softener:
        reading = replace(reading, pragmatics=(mark((softener,), "REQUEST_SOFTENER", scope),))
    return (reading,)


def _interaction(tokens, scope, knowledge):
    if scope != "DIRECT":
        return ()
    core, questioned, _ = _tail(tokens)
    if not core:
        return ()
    if (not questioned and len(core) == 1 and _kind(core[0]) == "PERSON" and _value(core[0]) == "ADDRESSEE"
            and all(row.entry.concept == "ADDRESSEE" for row in knowledge.exact(core[0].surface)
                    if row.entry.status == "GROUNDED")):
        return (Candidate((), (Act("GET_ATTENTION", _span(core)),), rules=("ADDRESSEE_CALL",),
                          pragmatics=(mark(core, "ATTENTION", scope, role="ADDRESSEE"),)),)
    if help_reading := _help_event(tokens, core, questioned, scope):
        return help_reading
    cursor = Cursor(core)
    actor, time, wh_actor = _front(cursor)
    verb = cursor.take("VERB")
    if (actor not in (None, "ADDRESSEE") or time or wh_actor or not verb):
        return ()
    bare = "BARE_BENEFICIARY" in verb.entry.arguments
    explicit = False
    if cursor.take("WH"):
        explicit = bool(cursor.take("BENEFACTIVE"))
        recipient = cursor.take("PERSON", "RELATION") if explicit or bare else None
    elif bare:
        recipient = cursor.take("PERSON", "RELATION")
        if not cursor.take("WH"):
            return ()
    else:
        return ()
    if not recipient:
        return ()
    ability = cursor.take("ABILITY") if knowledge.lexical_class("REMAIN") else None
    if not ability and not (not questioned and explicit and cursor.take("REQUEST_SOFTENER")):
        return ()
    if cursor.rest:
        return ()
    return _frame_reading(tokens, "REQUEST_INFO" if ability else "REQUEST_ACTION",
                          "BENEFACTIVE_ABILITY" if ability else "BENEFACTIVE_OPEN_REQUEST",
                          predicate="DO_ACTIVITY", concept=_value(verb), actor=actor,
                          recipient_label=_value(recipient), modality="QUESTIONED" if ability else "REQUESTED",
                          ability=bool(ability), requested_role="THEME", requested_roles=("THEME",))


def _affect_elaboration(tokens, spend, simple):
    """Preserve an affect expression after a prior event without assigning its experiencer."""
    if any(token.transform in ("SPELLING_EDIT", "RESEGMENTED_EDIT") for token in tokens):
        return
    for boundary, head in enumerate(tokens[:-1]):
        if _kind(head) != "ASPECT" or _value(head) not in ("PRIOR", "COMPLETED"):
            continue
        spend()
        left, right = tokens[:boundary + 1], tokens[boundary + 1:]
        if _kind(right[0]) != "AFFECT" or not any(_kind(token) == "DEGREE" for token in right):
            continue
        following = simple(right, "DIRECT", None)
        for affect in following:
            spend()
            if (affect.unknown or len(affect.frames) != 1 or affect.frames[0].predicate != "FEEL"
                    or affect.frames[0].modality != "ASSERTED"):
                continue
            for event in simple(left, "DIRECT", None):
                spend()
                if (not event.unknown and len(event.frames) == 1 and event.frames[0].predicate == "DO_ACTIVITY"
                        and event.frames[0].polarity == "POSITIVE" and event.frames[0].modality == "ASSERTED"):
                    yield _combine(event, affect, "ELABORATION", head)
            # Only preserve a visibly bounded suffix if the intervening motion
            # argument could not be grounded. Scope of that suffix stays open.
            cursor = Cursor(left)
            actor, _, wh_actor = _front(cursor)
            if wh_actor or not actor or not cursor.take("MOTION", "MOVE"):
                continue
            unresolved = cursor.rest[:-1]
            if not unresolved or not all(_kind(token) == "UNKNOWN" for token in unresolved):
                continue
            frame = replace(affect.frames[0], scope="UNRESOLVED", modality="UNRESOLVED")
            yield replace(affect, frames=(frame,), acts=(replace(affect.acts[0], function="PARTIAL_AFFECT"),),
                          unknown=(_span(left),), rules=(*affect.rules, "UNRESOLVED_ELABORATION"))


def _retrospective_slot(left, knowledge, *, allow_verb):
    """Resolve the licensed slot independently of any proposed Reference label."""
    core, questioned, _ = _tail(left)
    if questioned:
        return None
    cursor = Cursor(core)
    actor, time, wh_actor = _front(cursor)
    head = cursor.take("MOVE", "VERB") if allow_verb else cursor.take("MOVE")
    if not actor or wh_actor or not head or time == "FUTURE":
        return None
    if _kind(head) == "VERB":
        if "THEME_REQUIRED" in head.entry.arguments:
            license_kind = "THEME_REQUIRED"
        elif knowledge.complements.get(_value(head)):
            license_kind = "COMPLEMENT"
        else:
            return None
        role = "THEME"
    else:
        role = _value(head)
        license_kind = "MOTION_CONSTRUCTION"
        if bool(cursor.take("ORIGIN")) != (role == "ORIGIN"):
            return None
    if not cursor.rest or _kind(cursor.rest[-1]) != "ASPECT" or _value(cursor.rest[-1]) not in ("PRIOR", "COMPLETED"):
        return None
    argument = cursor.rest[:-1]
    if not argument:
        return None
    return head, role, argument, license_kind


def _unresolved_argument(left, knowledge, hierarchical, *, theme=False, recognize=None):
    """Identify a licensed slot next to an explicit retrospective boundary."""
    slot = _retrospective_slot(left, knowledge, allow_verb=theme and hierarchical)
    if slot is None:
        return None
    head, role, argument, _ = slot
    lexical_class = "NOUN" if len(argument) == 1 and _kind(argument[0]) == "NOUN" else None
    phrase = unresolved_nominal(argument, recognize, allow_toponym=_kind(head) == "MOVE") if hierarchical else None
    if not phrase and not (lexical_class or not hierarchical and all(_kind(edge) == "UNKNOWN" for edge in argument)):
        return None
    return UnresolvedReference(role, tuple(edge.evidence for edge in argument), lexical_class, phrase=phrase)


def fragment_slots(candidate, knowledge, source):
    """Resolve allowed role/operand pairs on the supplied owner's lexical path."""
    path = tuple(edge for edge in candidate.lexical_path if _kind(edge) != "SPACE")
    spans = [act.span for act in candidate.acts if act.function in ("PARTIAL_ARGUMENT", "REQUEST_ADVICE")]
    if any(act.function == "PARTIAL_AFFECT" for act in candidate.acts):
        spans.extend(candidate.unknown)
    for start, end in dict.fromkeys(spans):
        tokens = tuple(edge for edge in path if start <= edge.start < edge.end <= end)
        if not tokens:
            continue
        hierarchical = bool(knowledge.lexical_class("NOMINAL_PROPERTY"))
        slot = _retrospective_slot(tokens, knowledge, allow_verb=hierarchical)
        if slot is not None:
            head, role, argument, license_kind = slot
            def recognize(left, right):
                return bundled_vocabulary().contains(source.nfc[left:right])

            reference = _unresolved_argument(tokens, knowledge, hierarchical, theme=True, recognize=recognize)
            if reference is not None:
                yield (start, end), head, role, reference.evidence, license_kind
                continue
        for reading in (*_nominal(tokens, "DIRECT", knowledge, False, False), *_nominal_advice(tokens, "DIRECT")):
            if not reading.references:
                continue
            head = next((edge for edge in tokens if _kind(edge) in ("POSSESS", "ADVICE_REQUEST")), None)
            if head is not None:
                for reference in reading.references:
                    yield (start, end), head, reference.role, reference.evidence, "CONSTRUCTION"


def _implicit_elaboration(tokens, spend, simple, knowledge, hierarchical, recognize):
    """Recompose independently parsed clauses near an aspect-licensed boundary."""
    if any(token.transform in ("SPELLING_EDIT", "RESEGMENTED_EDIT") for token in tokens):
        return
    for boundary, cue in enumerate(tokens[1:], 1):
        if _kind(cue) != "AFFECT":
            continue
        spend()
        before, after = tokens[:boundary], tokens[boundary:]
        for affect in simple(after, "DIRECT", None):
            spend()
            if (affect.unknown or len(affect.frames) != 1 or affect.frames[0].predicate != "FEEL"
                    or affect.frames[0].modality != "ASSERTED"):
                continue
            earlier = simple(before, "DIRECT", None)
            for event in earlier:
                spend()
                if event.unknown or len(event.frames) != 1:
                    continue
                frame, = event.frames
                if (frame.predicate in ("MOVE", "DO_ACTIVITY", "EAT", "ACQUIRE")
                        and frame.polarity == "POSITIVE" and frame.modality == "ASSERTED"
                        and frame.time != "FUTURE" and frame.aspect in ("PRIOR", "COMPLETED")):
                    yield _combine(event, affect, "ELABORATION", before[-1])
            if (not earlier and (reference := _unresolved_argument(
                    before, knowledge, hierarchical, theme=True, recognize=recognize))):
                frame = replace(affect.frames[0], scope="UNRESOLVED", modality="UNRESOLVED")
                yield replace(affect, frames=(frame,),
                              acts=(replace(affect.acts[0], function="PARTIAL_AFFECT"),),
                              unknown=(_span(before),), references=(reference,),
                              rules=(*affect.rules, "UNRESOLVED_ELABORATION"))


def _purpose(left, right, cue):
    if left.unknown or right.unknown or len(left.frames) != 1 or len(right.frames) != 1:
        return None
    motion, = left.frames
    goal, = right.frames
    if (motion.predicate != "MOVE" or motion.modality not in ("ASSERTED", "INTENDED")
            or motion.polarity != "POSITIVE" or not motion.actor or goal.actor is not None
            or goal.predicate not in ("DO_ACTIVITY", "EAT") or goal.polarity != "POSITIVE"
            or goal.modality != "ASSERTED" or goal.time or goal.aspect):
        return None
    dependent = replace(goal, actor=motion.actor, scope="PURPOSE", modality="INTENDED")
    return _combine(left, replace(right, frames=(dependent,)), "PURPOSE", cue, qualifier="SHARED_ACTOR")


def _argument_fragment(tokens, knowledge, hierarchical, recognize, *, theme=False):
    if reference := _unresolved_argument(tokens, knowledge, hierarchical, theme=theme, recognize=recognize):
        span = _span(tokens)
        return (Candidate((), (Act("PARTIAL_ARGUMENT", span),), (span,),
                          ("UNRESOLVED_NOMINAL_ARGUMENT",), references=(reference,)),)
    return ()


def clause_link_allowed(kind, left, right):
    """Check the two textual clauses licensed by a semantic link."""
    if kind == "CAUSE":
        # The left clause asserts the effect. The right clause explains it and
        # may itself be negative. Endpoints point from cause to effect.
        return (left is not None and right is not None
                and left.scope == right.scope == "DIRECT"
                and left.modality == right.modality == "ASSERTED"
                and left.polarity == "POSITIVE")
    if kind == "CORRECTION":
        return (left is not None and right is not None
                and left.scope == right.scope == "DIRECT"
                and left.polarity == "NEGATIVE" and right.polarity == "POSITIVE")
    return True


def _direct_statement(candidate, *, allow_event=False):
    if candidate.unknown or candidate.references or len(candidate.frames) != 1 or len(candidate.acts) != 1:
        return False
    frame, = candidate.frames
    act, = candidate.acts
    return (frame.scope == "DIRECT" and frame.modality == "ASSERTED"
            and (act.function == "STATE"
                 or (act.function == "SHARE"
                     and (allow_event and frame.predicate in ("ACQUIRE", "DO_ACTIVITY", "EAT", "MOVE")
                          or frame.predicate == "ACQUIRE" and frame.quantity is not None
                          and bool(candidate.graph_inferences)))))


def _linked_statement(candidate, tokens):
    """Include evidence-bearing final markers in the asserted endpoint's span."""
    if not _direct_statement(candidate, allow_event=True):
        return None
    core, questioned, _ = _tail(tokens)
    tail = tokens[len(core):]
    if questioned or any(_kind(edge) == "PARTICLE" and edge.entry.canonical == "คะ" for edge in tail):
        return None
    act, = candidate.acts
    span = _span(tokens)
    if act.span == span:
        return candidate
    frame, = candidate.frames
    if not tail or not core or act.span != _span(core):
        return None
    if any(
        edge.entry.status != "GROUNDED" or edge.inference is not None
        or edge.transform in ("SPELLING_EDIT", "RESEGMENTED_EDIT")
        or not any(piece is edge.evidence for piece in frame.evidence)
        or not (_kind(edge) == "PARTICLE" and edge.entry.concept == "FINAL" and edge.entry.sense_id
                or _kind(edge) == "PUNCTUATION" and edge.surface in (",", ".", "!"))
        for edge in tail
    ):
        return None
    return replace(candidate, acts=(replace(act, span=span),))


def _licensed_argument_fragment(candidate):
    return (candidate.unknown and candidate.references and not candidate.frames
            and tuple(act.function for act in candidate.acts) == ("PARTIAL_ARGUMENT",))


def _compose_independent_boundary(left, right, cue, left_part):
    """Bind the typed fragment's unknown to content edges, independently of its Act."""
    if (_licensed_argument_fragment(left)
            and any(frame.assessment is not None or frame.predicate in ("CLASSIFY", "IDENTIFY")
                    for frame in right.frames)
            and _kind(cue) == "PUNCTUATION" and len(left_part) > 1 and left_part[-1] is cue
            and left.unknown == (left.acts[0].span,) == (_span(left_part),)):
        # The Act retains the licensed tail. Only the content slice contributes unknown.
        left = replace(left, unknown=(_span(left_part[:-1]),))
    return _combine(left, right, "DISCOURSE_BOUNDARY", cue, qualifier="INDEPENDENT")


def _classification_contrast(left, right, cue):
    if not (_direct_statement(left) and _direct_statement(right)):
        return None
    first, = left.frames
    second, = right.frames
    if (first.predicate != "CLASSIFY" or first.polarity != "NEGATIVE"
            or first.actor not in ("SPEAKER", "ADDRESSEE", "THIRD_PARTY")
            or (second.predicate, second.concept, second.actor, second.polarity)
            != ("ATTRIBUTE", "ROLE", None, "POSITIVE") or second.time is not None):
        return None
    # The relation identifies the source of the right clause's omitted actor.
    return _combine(left, replace(right, frames=(replace(second, actor=first.actor),)),
                    "CONTRAST", cue, qualifier="SHARED_ACTOR")


def _sequence(tokens, spend, simple, *, clausal=False, assessment=False, compose_connectives=False,
              inspect_clauses=None):
    """Compose explicit links between licensed clauses, without guessing implicit ones."""
    parts, links = [], []
    start = 0
    for i, token in enumerate(tokens):
        if _kind(token) == "LINK" and i and i + 1 < len(tokens):
            parts.append(tokens[start:i])
            links.append((_value(token), token))
            start = i + 1
        elif (_kind(token) == "PUNCTUATION" and token.surface in ("?", "!", ".", ",")
              and i + 1 < len(tokens) and _kind(tokens[i + 1]) not in ("LINK", "PUNCTUATION")):
            parts.append(tokens[start:i + 1])
            links.append(("COORDINATION", token))
            start = i + 1
    if not links:
        return ()
    parts.append(tokens[start:])

    # Both endpoints must still prove their own direct statements.
    kind, cue = links[0]
    period = _kind(cue) == "PUNCTUATION" and cue.surface == "."
    if inspect_clauses is not None:
        if (len(links) == 1 and period and len(parts[0]) > 1
                and sum(_kind(token) == "PUNCTUATION" for token in tokens) == 1
                and any(_kind(token) == "UNKNOWN" for token in tokens)):
            for part in parts:
                content = part[:-1] if part[-1] is cue else part
                spend()
                for reading in simple(part, "DIRECT", None, assessment=assessment):
                    if reading.frames:
                        inspect_clauses(_span(content), cue, reading)
        return ()
    explicit_pair = (compose_connectives and _kind(cue) == "LINK" and cue.transform is None
                     and kind in ("COORDINATION", "CONTRAST"))
    assess_pair = (assessment and len(links) == 1 and (kind == "COORDINATION" or explicit_pair)
                   and cue.entry.status == "GROUNDED"
                   and (period or _kind(cue) == "LINK" and bool(cue.entry.sense_id))
                   and cue.inference is None and cue.transform not in ("SPELLING_EDIT", "RESEGMENTED_EDIT"))
    read = partial(simple, assessment=True) if assess_pair else simple
    readings = read(parts[0], "DIRECT", None)
    for (kind, cue), part in zip(links, parts[1:], strict=True):
        if not readings:
            return ()
        spend()
        following = read(part, "DIRECT", None)
        combined = []
        for left in readings:
            for right in following:
                spend()
                if assess_pair and any(frame.assessment is not None for frame in (*left.frames, *right.frames)):
                    if explicit_pair:
                        first = _linked_statement(left, parts[0])
                        second = _linked_statement(right, part)
                        if first is not None and second is not None:
                            combined.append(_combine(first, second, kind, cue))
                    elif _direct_statement(left) and _direct_statement(right):
                        combined.append(_combine(left, right, kind, cue))
                    elif clausal and period:
                        fragment, statement = (left, right) if left.unknown else (right, left)
                        if _licensed_argument_fragment(fragment) and _direct_statement(statement):
                            combined.append(_compose_independent_boundary(left, right, cue, parts[0]))
                    continue
                if kind == "PURPOSE":
                    if clausal and len(links) == 1 and (purpose := _purpose(left, right, cue)):
                        combined.append(purpose)
                    continue
                if clausal and (left.references or right.references):
                    if len(links) == 1 and cue.surface == ".":
                        if bool(left.unknown) != bool(right.unknown):
                            fragment, grounded = (left, right) if left.unknown else (right, left)
                            if (fragment.references and len(fragment.acts) == 1
                                    and fragment.acts[0].function in ("PARTIAL_ARGUMENT", "PARTIAL_AFFECT")
                                    and len(grounded.acts) == 1 and not grounded.references
                                    and all(frame.scope == "DIRECT" for frame in grounded.frames)):
                                combined.append(_compose_independent_boundary(left, right, cue, parts[0]))
                                continue
                        elif all(item.unknown and item.references and not item.frames
                                 and tuple(act.function for act in item.acts) == ("PARTIAL_ARGUMENT",)
                                 for item in (left, right)):
                            combined.append(_combine(left, right, "DISCOURSE_BOUNDARY", cue,
                                                     qualifier="UNRESOLVED_DEPENDENCY"))
                            continue
                    if (kind in ("CONTRAST", "COORDINATION") and len(links) == 1
                            and not (left.unknown and right.unknown)
                            and all(f.modality in ("ASSERTED", "UNRESOLVED") for f in (*left.frames, *right.frames))):
                        combined.append(_combine(left, right, kind, cue, qualifier="UNRESOLVED_DEPENDENCY"))
                    continue
                left_frame = left.frames[-1] if left.frames else None
                right_frame = right.frames[0] if right.frames else None
                if not clause_link_allowed(kind, left_frame, right_frame):
                    continue
                if (len(links) == 1 and kind == "CONTRAST" and cue.entry.status == "GROUNDED"
                        and (contrast := _classification_contrast(left, right, cue))):
                    combined.append(contrast)
                    continue
                combined.append(_combine(left, right, kind, cue))
        readings = tuple(combined)
    return readings


def _continuity_statement(tokens, scope):
    if scope != "DIRECT":
        return ()
    core, questioned, _ = _tail(tokens)
    if questioned:
        return ()
    cursor = Cursor(core)
    prefix = cursor.take("CHOICE_PREFIX")
    choice = cursor.take("CHOICE_LABEL")
    if choice and not cursor.rest:
        return _frame_reading(tokens, "CHOOSE_INTERPRETATION", "DIALOGUE_CHOICE",
                              predicate="DIALOGUE_CHOICE", concept=_value(choice), scope=scope)
    if prefix or choice:
        return ()
    if label := cursor.take("DESCRIPTION"):
        degree = cursor.take("DEGREE")
        if not cursor.rest:
            return _frame_reading(tokens, "DESCRIBE", "OPEN_DESCRIPTION",
                                  predicate="DESCRIPTION", concept=_value(label), degree=_value(degree), scope=scope)
        return ()
    time = cursor.take("TIME")
    if time and (label := cursor.take("TIME_STATE")):
        aspect = cursor.take("ASPECT")
        if not cursor.rest and _value(aspect) in (None, "COMPLETED"):
            return _frame_reading(tokens, "STATE", "TIME_STATE", predicate="TIME_STATE",
                                  concept=_value(label), object=label.entry.canonical, time=_value(time),
                                  aspect=_value(aspect), scope=scope)
    return ()


def parse(tokens, context, max_steps, knowledge, *, acquisition_desire=False, modal_scopes=False,
          theme_alternatives=False, conversation_foundation=False, compositional=False, pragmatic=False,
          reattach=False, clausal=False, recognize=None, clause_cache=None, analysis_origin=None,
          compose_connectives=False, inspect_clauses=None):
    """Compose bounded, evidence-linked clauses over one lexical path."""
    tokens = tuple(token for token in tokens if _kind(token) != "SPACE")
    if not tokens:
        return ()

    def finish(readings):
        if analysis_origin is not None:
            record_construction_readings(analysis_origin, knowledge, tokens, readings)
        return readings

    def spend():
        nonlocal max_steps
        max_steps -= 1
        if max_steps < 0:
            raise CapacityLimit

    for token in tokens:
        if _kind(token) in ("NOMINAL_POSSESSOR", "NOMINAL_PROPERTY"):
            spend()

    robust = compositional and bool(knowledge.lexical_class("QUESTION_RANGE"))
    cache_scope = (knowledge, analysis_origin, context, acquisition_desire, modal_scopes, theme_alternatives,
                   conversation_foundation, compositional, pragmatic, reattach, clausal, recognize)

    def core_readings(part, scope, cue):
        return (_continuity_statement(part, scope)
                or (_interaction(part, scope, knowledge) if robust else ())
                or (_pragmatic_clause(part, scope) if pragmatic else ())
                or (_dialogue_statement(part, scope, knowledge) or _guidance(part, scope, knowledge, modal_scopes)
                 if conversation_foundation else ())
                or _comparison(part, scope, knowledge)
                or _clause(part, scope, cue, knowledge, acquisition_desire, modal_scopes, compositional, reattach)
                or (_theme_alternative(part, scope, knowledge, modal_scopes) if theme_alternatives else ()))

    def evaluate_clause(part, scope, cue, *, assessment=False):
        if pragmatic and len(part) > 3 and is_epithet(part[:2]) and part[2].surface == ",":
            addressed = mark(part[:2], "VOCATIVE", scope, role="ADDRESSEE" if scope == "DIRECT" else None,
                             intensity="HIGH" if _kind(part[1]) == "TABOO_TERM" else "MARKED")
            tail = part[3:]
            return tuple(replace(item, pragmatics=(addressed, *item.pragmatics, *clause_markers(tail, scope)))
                         for item in core_readings(tail, scope, cue) if not item.unknown)
        readings = core_readings(part, scope, cue)
        if assessment and scope == "DIRECT":
            readings = (*readings, *_assessment_reading(part))
        if not pragmatic or not readings:
            return readings
        marks = tuple(clause_markers(part, scope))
        return tuple(replace(item, pragmatics=(*item.pragmatics, *marks)) for item in readings) if marks else readings

    def simple(part, scope, cue, *, assessment=False):
        if clause_cache is None or len(part) == len(tokens):
            return evaluate_clause(part, scope, cue, assessment=assessment)
        key = cache_scope, tuple(map(id, part)), scope, cue, assessment
        cached = clause_cache.readings.get(key)
        if cached is not None:
            clause_cache.hits += 1
            _, readings = cached
            return readings
        readings = evaluate_clause(part, scope, cue, assessment=assessment)
        if len(clause_cache.readings) < clause_cache.limit:
            # Keep the lexical edges alive for the lifetime of their identity key.
            clause_cache.readings[key] = part, readings
        return readings

    assessment = conversation_foundation and compositional
    if inspect_clauses is not None:
        # Scoped and protected input cannot provide this top-level boundary.
        if not any(_kind(token) in ("CONDITION", "QUOTE", "OPAQUE") for token in tokens):
            _sequence(tokens, spend, simple, assessment=assessment, inspect_clauses=inspect_clauses)
        return ()

    if _kind(tokens[0]) == "CONDITION":
        results = []
        for i, token in enumerate(tokens[2:], 2):
            spend()
            if _kind(token) not in ("MODAL", "PERSON", "CONSEQUENT"):
                continue
            start = i + (_kind(token) == "CONSEQUENT")
            for left in simple(tokens[1:i], "HYPOTHETICAL", None):
                for right in simple(tokens[start:], "HYPOTHETICAL", None):
                    spend()
                    results.append(_combine(left, right, "CONDITION", tokens[0]))
        return finish(tuple(results))
    if any(_kind(t) == "QUOTE" for t in tokens):
        if (len(tokens) >= 5 and _kind(tokens[0]) in ("PERSON", "RELATION") and _kind(tokens[1]) == "REPORT"
                and tokens[2].surface in ('"', "“")
                and tokens[-1].surface == {'"': '"', "“": "”"}[tokens[2].surface]):
            parent = Frame("REPORT", "SAY", actor=_value(tokens[0]),
                           evidence=(tokens[0].evidence, tokens[1].evidence))
            opening = Candidate((parent,), (Act("STATE", _span(tokens[:2])),), rules=("REPORT",))
            return finish(tuple(_combine(opening, inner, "ELABORATION", tokens[1])
                                for inner in simple(tokens[3:-1], "QUOTED", None)))
        return ()
    if clausal:
        hierarchical = bool(knowledge.lexical_class("NOMINAL_PROPERTY"))

        has_period = any(_kind(token) == "PUNCTUATION" and token.surface == "." for token in tokens[:-1])

        def local(part, scope, cue, *, assessment=False):
            return (simple(part, scope, cue, assessment=assessment)
                    or tuple(_implicit_elaboration(part, spend, simple, knowledge, hierarchical, recognize))
                    or (_argument_fragment(part, knowledge, hierarchical, recognize, theme=True)
                        if has_period and hierarchical else ()))

        explicit = _sequence(tokens, spend, local, clausal=True, assessment=assessment,
                             compose_connectives=compose_connectives)
        if explicit or any(_kind(t) == "LINK" and _value(t) != "TEMPORAL" for t in tokens):
            return finish(explicit)
        implicit = tuple(_implicit_elaboration(tokens, spend, simple, knowledge, hierarchical, recognize))
        if implicit or not hierarchical:
            return finish(implicit)
        spend()
        return finish(_argument_fragment(tokens, knowledge, hierarchical, recognize))

    return finish(evaluate_clause(tokens, "DIRECT", context, assessment=assessment)
                  or (_reason_fragment(tokens, simple) if conversation_foundation else ())
                  or _sequence(tokens, spend, simple, assessment=assessment, compose_connectives=compose_connectives)
                  or (tuple(_affect_elaboration(tokens, spend, simple))
                      if robust and not knowledge.semantic_concept("PURPOSE") else ()))
