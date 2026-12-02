"""Plan and realize a reply from structured analysis and caller-authorized content."""

from dataclasses import dataclass, field, replace

from ._linguistic_types import (
    ACT_GOALS, Affect, Analysis, Binding, Candidate, DialogueAct, Evidence,
    Frame, Interpretation, Issue, Origin, Segment, _Record,
)

__all__ = ("Answer", "ResponsePlan", "ResponseVariant", "plan_response")


@dataclass(frozen=True, slots=True)
class Answer(_Record):
    predicate: str
    target_id: str | None
    requested_role: str | None
    content: str = field(repr=False)
    evidence: Evidence | None = None


@dataclass(frozen=True, slots=True)
class ResponseVariant(_Record):
    id: str
    strategy: str
    required_content: tuple[str, ...]
    text: str | None = field(default=None, repr=False)


@dataclass(frozen=True, slots=True)
class ResponsePlan(_Record):
    strategy: str
    target: Binding | None = None
    allowed_content: tuple[str, ...] = field(default=(), repr=False)
    constraints: tuple[str, ...] = ()
    reason: str | None = None
    secondary_acts: tuple[DialogueAct, ...] = ()
    variant_id: str | None = None
    variant_reason: str | None = None
    eligible_variant_ids: tuple[str, ...] = ()
    text: str | None = field(default=None, repr=False)
    predicate: str | None = None
    primary_act: str | None = None


_SOCIAL = frozenset(("GREET", "THANK", "APOLOGIZE", "CLOSE", "ACKNOWLEDGE", "AFFIRM", "DENY", "ANSWER", "SHARE",
                     "STATE", "SWITCH_TOPIC", "CORRECT"))
_SECONDARY = frozenset(("GREET", "THANK", "APOLOGIZE"))
_QUESTIONS = frozenset(("REQUEST_INFO", "REQUEST_ACTION"))
_REFERENCE = frozenset(("COLOR", "STORE", "SUMMARIZE"))
_AFFECT_NEGATIVE = frozenset(("SADNESS", "DISAPPOINTMENT", "BOREDOM", "TIREDNESS", "CONFUSION", "FRUSTRATION"))
_ACKS = (
    ("GREET", ("สวัสดีครับ", "ยินดีที่ได้คุยกันครับ")),
    ("CLOSE", ("ลาก่อนครับ", "ไว้คุยกันใหม่ครับ")),
    ("THANK", ("ยินดีครับ", "ด้วยความยินดีครับ")),
    ("APOLOGIZE", ("ไม่เป็นไรครับ", "รับทราบครับ ไม่เป็นไรเลย")),
    ("DENY", ("เข้าใจแล้วครับ", "รับทราบครับ")),
    ("CORRECT", ("ขอบคุณที่แก้ให้ครับ", "ขอบคุณที่บอกให้ตรงครับ")),
    ("SWITCH_TOPIC", ("เปลี่ยนเรื่องได้ครับ", "ได้ครับ คุยเรื่องใหม่กัน")),
)

_GROUNDED_ACKS = {
    "CONTRASTING_EVENT_REPORT": ("เข้าใจครับ ส่วนนั้นยังไม่ได้ส่ง", "ครับ ส่วนนั้นยังส่งไม่เสร็จ"),
    "ANOTHER_BATCH_PENDING": ("เข้าใจครับ ส่วนอีกชุดยังไม่ได้ส่ง", "ครับ อีกชุดยังไม่ได้ส่ง"),
    "NAME_INTRODUCTION": ("ขอบคุณที่บอกชื่อครับ", "ขอบคุณที่แนะนำตัวครับ"),
    "THIRD_PARTY_NAME": ("ขอบคุณที่เล่าถึงอีกคนให้ฟังครับ", "เข้าใจครับ ชื่อนี้เป็นของอีกคน"),
    "REPORTED_SPEECH": ("ขอบคุณที่เล่าให้ฟังครับ", "เข้าใจครับ ขอบคุณที่เล่า"),
    "REPORTED_LOSS": ("เข้าใจครับ เรื่องของที่หายคงทำให้ยุ่งขึ้น", "รับทราบเรื่องของที่หายครับ"),
    "REPORTED_CONFLICT": ("ขอบคุณที่เล่าเรื่องที่เกิดขึ้นกับเพื่อนให้ฟังครับ", "เข้าใจครับ เรื่องกับเพื่อนบางทีก็คุยกันยาก"),
    "AFFECT_SUBSIDED": ("เข้าใจครับ ความรู้สึกนั้นคลายลงแล้ว", "ครับ ฟังดูเหมือนความรู้สึกนั้นคลายลงแล้ว"),
    "NAME_SCOPE_CONTRAST": ("เข้าใจครับ ผมแยกส่วนที่สมมติไว้กับส่วนที่บอกว่าไม่ใช่ชื่อนั้นแล้ว",
                            "ครับ มีทั้งชื่อที่สมมติขึ้นกับชื่อที่คุณบอกว่าไม่ใช่"),
}


def _typed_tuple(value, cls):
    return type(value) is tuple and all(type(item) is cls for item in value)


def _invalid():
    raise ValueError("invalid_response_input")


def _ancestry_is_public(segment, segments):
    visited = set()
    public = True
    while segment is not None:
        if segment.id in visited:
            _invalid()
        visited.add(segment.id)
        if segment.kind in ("QUOTE", "EMBEDDED", "CONDITION"):
            public = False
        if segment.parent_id is None:
            return public
        segment = segments.get(segment.parent_id)
        if segment is None:
            _invalid()
    return public


def _reading(analysis, available_answers, recent_variants):
    if (type(analysis) is not Analysis or not _typed_tuple(analysis.candidates, Candidate)
            or not _typed_tuple(analysis.segments, Segment) or not _typed_tuple(analysis.selected, str)
            or not _typed_tuple(analysis.issues, Issue) or analysis.write_authorized is not False
            or analysis.status not in ("COVERED", "PARTIAL", "NO_ANALYSIS")
            or analysis.input_kind not in ("CONTENT", "EMPTY", "FORMAT_ONLY")
            or not _typed_tuple(available_answers, Answer) or not _typed_tuple(recent_variants, str)):
        _invalid()
    if any(type(item.predicate) is not str or type(item.content) is not str or not item.content.strip()
           or (item.target_id is not None and type(item.target_id) is not str)
           or (item.requested_role is not None and type(item.requested_role) is not str)
           or (item.evidence is not None and type(item.evidence) is not Evidence) for item in available_answers):
        _invalid()

    segments = {segment.id: segment for segment in analysis.segments}
    candidates = {candidate.id: candidate for candidate in analysis.candidates}
    selected = set(analysis.selected)
    if (len(segments) != len(analysis.segments) or len(candidates) != len(analysis.candidates)
            or len(selected) != len(analysis.selected)
            or selected != {item.id for item in candidates.values() if item.disposition == "SELECTED"}
            or bool(selected) != (analysis.status != "NO_ANALYSIS")):
        _invalid()
    public = {key for key, value in segments.items() if _ancestry_is_public(value, segments)}
    acts = []
    frames = {}
    affects = []
    for candidate_id in analysis.selected:
        reading = candidates[candidate_id].interpretation
        if (type(reading) is not Interpretation or not _typed_tuple(reading.acts, DialogueAct)
                or not _typed_tuple(reading.frames, Frame) or not _typed_tuple(reading.affects, Affect)):
            _invalid()
        if any(item.segment_id not in segments or item.function not in dict(ACT_GOALS) for item in reading.acts):
            _invalid()
        for frame in reading.frames:
            if frame.segment_id not in segments or (frame.id in frames and frames[frame.id] != frame):
                _invalid()
            frames[frame.id] = frame
        acts.extend(item for item in reading.acts if item.segment_id in public)
        affects.extend(reading.affects)
    if (any(item.frame_id is not None and item.frame_id not in frames for item in acts)
            or any(item.frame_id not in frames for item in affects)):
        _invalid()
    ordering = lambda act: (segments[act.segment_id].span.start, segments[act.segment_id].span.end, act.function)
    return tuple(sorted(set(acts), key=ordering)), frames, tuple(dict.fromkeys(affects)), public


def _authorized_answers(analysis, frame, target, answers):
    if frame is None:
        return ()
    referent = None
    if target is not None and target.status == "RESOLVED":
        referent = next(iter(target.targets), None)
    # An inherited activity is narrower than a general capability question.
    if frame.predicate == "CAPABILITY" and any(item.role == "THEME" for item in frame.arguments):
        return ()
    target_id = referent.id if referent is not None and referent.kind in ("OBJECT", "TOPIC", "PERSON", "EVENT") else None
    values = []
    for answer in answers:
        if (answer.predicate != frame.predicate or answer.target_id != target_id
                or answer.requested_role != frame.requested_role):
            continue
        if answer.evidence is not None:
            origin = answer.evidence.origin
            stamp = analysis.context_stamp
            if type(origin) is Origin and (
                stamp is None or origin.session_id != stamp.session_id or origin.generation != stamp.generation
                or origin.index >= stamp.index or referent is None or not isinstance(referent.origin, Origin)
                or (origin.topic_id is not None and origin.topic_id != referent.origin.topic_id)
            ):
                continue
        values.append(answer.content)
    return tuple(sorted(set(values)))


def _clarify(target, predicate=None, *, reference=False, secondary=(), reason=None):
    reference = reference or predicate in _REFERENCE
    labels = ()
    if reference and target and target.status == "AMBIGUOUS":
        labels = tuple(item.label for item in target.targets[:2] if item.label)
    return ResponsePlan("REFERENCE_CLARIFY" if reference else "CONTEXT_CLARIFY", target, labels,
                        reason=reason or (target.reason if target is not None else "MISSING_TARGET"),
                        secondary_acts=secondary, predicate=predicate)


def _public_assertion(frame, public, *, polarity="POSITIVE"):
    return (frame.segment_id in public and frame.source == "DIRECT" and frame.mode == "ASSERTED"
            and frame.polarity == polarity)


def _speaker(binding):
    return (type(binding) is Binding and binding.status == "RESOLVED" and len(binding.targets) == 1
            and binding.targets[0].role == "SPEAKER")


def _affective_plan(frames, affects, public):
    for frame in frames.values():
        if (frame.predicate in ("PASS_EXAM", "WIN") and _public_assertion(frame, public)
                and frame.aspect == "COMPLETED" and frame.time != "FUTURE"
                and any(argument.role == "ACTOR" and _speaker(argument.value) for argument in frame.arguments)):
            return ResponsePlan("CONGRATULATE", reason="GROUNDED_ACHIEVEMENT", predicate=frame.predicate)
    for item in affects:
        frame = frames[item.frame_id]
        if (item.kind in _AFFECT_NEGATIVE and item.basis == "EXPLICIT" and _speaker(item.experiencer)
                and _public_assertion(frame, public) and frame.time not in ("PAST", "FUTURE")):
            task = next((arg.value for arg in frame.arguments if arg.role == "TASK"
                         and type(arg.value) is str and arg.value in
                         ("ส่งไฟล์", "ส่งรูป", "ส่งงาน", "แนบไฟล์", "แนบรูป", "แนบงาน")), None)
            if item.kind == "CONFUSION" and task:
                return ResponsePlan("RELEVANT_FOLLOW_UP", allowed_content=(task,),
                                    reason="GROUNDED_DIFFICULTY", predicate=frame.predicate)
            return ResponsePlan("EMPATHETIC_ACK", allowed_content=(item.kind,),
                                constraints=("NO_DIAGNOSIS", "NO_FOLLOW_UP"),
                                reason="GROUNDED_AFFECT", predicate=frame.predicate)
        if (item.kind in _AFFECT_NEGATIVE and item.basis == "EXPLICIT" and _speaker(item.experiencer)
                and _public_assertion(frame, public, polarity="NEGATIVE") and frame.aspect == "COMPLETED"
                and frame.time not in ("PAST", "FUTURE")):
            return ResponsePlan("SOCIAL_ACK", constraints=("NO_FOLLOW_UP",),
                                reason="AFFECT_SUBSIDED", predicate=frame.predicate)
    for item in affects:
        frame = frames[item.frame_id]
        if (item.basis == "EXPLICIT" and _public_assertion(frame, public) and item.experiencer.status == "UNRESOLVED"):
            return _clarify(item.experiencer, frame.predicate)
    return None


def _contrasting_send(frame, frames, public):
    return (frame.predicate == "SEND" and any(
        earlier.id != frame.id and earlier.predicate == frame.predicate and earlier.time == "PAST"
        and _public_assertion(earlier, public) for earlier in frames.values()
    ))


def _choose_strategy(analysis, available_answers, acts, frames, affects, public):
    first_issue = next((item.reason for item in analysis.issues), None)
    questions = tuple(act for act in acts if act.function in _QUESTIONS)
    if questions:
        primary = questions[0]
        secondary = tuple(act for act in acts if act.function in _SECONDARY)
        if len(questions) > 1:
            last_change = max((index for index, act in enumerate(acts) if act.function == "SWITCH_TOPIC"), default=-1)
            active = tuple(act for act in acts[last_change + 1:] if act.function in _QUESTIONS)
            if len(active) != 1:
                return _clarify(None, secondary=secondary, reason="AMBIGUOUS_PARSE")
            primary = active[0]
        frame = frames.get(primary.frame_id)
        predicate = None if frame is None else frame.predicate
        target = primary.target
        if target is None and frame is not None:
            target = next((arg.value for arg in frame.arguments if arg.role in ("THEME", "OWNER")
                           and isinstance(arg.value, Binding)), None)
        if target is not None and target.status != "RESOLVED":
            return _clarify(target, predicate, secondary=secondary)
        if any(item.reason == "AMBIGUOUS_PARSE" and item.segment_id == primary.segment_id
               for item in analysis.issues):
            return _clarify(target, predicate, secondary=secondary, reason="AMBIGUOUS_PARSE")
        if frame is None:
            return _clarify(target, predicate, secondary=secondary)
        answers = _authorized_answers(analysis, frame, target, available_answers)
        if len(answers) == 1:
            return ResponsePlan("DIRECT_ANSWER", target, answers, ("NO_FOLLOW_UP",),
                                "SUPPORTED_ANSWER", secondary, predicate=predicate)
        if len(answers) > 1:
            return _clarify(target, predicate, secondary=secondary, reason="AMBIGUOUS_PARSE")
        return ResponsePlan("CAPABILITY_LIMIT", target, reason="MISSING_CAPABILITY", secondary_acts=secondary,
                            predicate=predicate)

    if analysis.status == "NO_ANALYSIS":
        if any(item.reason == "AMBIGUOUS_PARSE" for item in analysis.issues):
            return _clarify(None, reason="AMBIGUOUS_PARSE")
        return ResponsePlan("UNRESOLVED_FALLBACK", reason=first_issue or "UNSUPPORTED_FORM")
    pending = next((act for act in acts if act.function in ("AFFIRM", "DENY", "ANSWER", "CORRECT", "CLARIFY")), None)
    if pending is not None:
        if pending.target is not None and pending.target.status != "RESOLVED":
            frame = frames.get(pending.frame_id)
            return _clarify(pending.target, None if frame is None else frame.predicate)
        return ResponsePlan("SOCIAL_ACK", pending.target, constraints=("NO_FOLLOW_UP",),
                            reason="VALID_SOCIAL_ACT", primary_act=pending.function)
    if any(act.function == "CLOSE" for act in acts):
        return ResponsePlan("SOCIAL_ACK", constraints=("NO_FOLLOW_UP",), reason="VALID_SOCIAL_ACT", primary_act="CLOSE")
    mood = _affective_plan(frames, affects, public)
    if mood is not None:
        return mood
    for frame in frames.values():
        if (frame.segment_id in public and frame.source == "DIRECT" and frame.mode == "ASSERTED"
                and frame.predicate in ("ATTACH", "SEND") and frame.polarity == "NEGATIVE"
                and frame.aspect == "NOT_YET"
                and any((arg.role == "THEME" and isinstance(arg.value, str))
                        or (arg.role == "OBSTACLE" and arg.value == "ACTION_NOT_POSSIBLE_YET")
                        for arg in frame.arguments)):
            if _contrasting_send(frame, frames, public):
                another_batch = any(arg.role == "THEME" and arg.value == "อีกชุด" for arg in frame.arguments)
                return ResponsePlan("SOCIAL_ACK", constraints=("NO_FOLLOW_UP",),
                                    reason="ANOTHER_BATCH_PENDING" if another_batch else "CONTRASTING_EVENT_REPORT",
                                    predicate=frame.predicate)
            return ResponsePlan("RELEVANT_FOLLOW_UP", reason="RELEVANT_OPEN_SLOT", predicate=frame.predicate)
    primary = next((act for act in acts if act.function in _SOCIAL), None)
    if primary is not None:
        frame = frames.get(primary.frame_id)
        predicate = None if frame is None else frame.predicate
        reason = "VALID_SOCIAL_ACT"
        if frame is not None and _public_assertion(frame, public):
            if predicate == "NAME":
                owner = next((arg.value for arg in frame.arguments if arg.role == "OWNER"), None)
                if _speaker(owner):
                    reason = "NAME_INTRODUCTION"
                elif (type(owner) is Binding and owner.status == "RESOLVED" and owner.targets
                      and owner.targets[0].role == "THIRD_PARTY"):
                    reason = "THIRD_PARTY_NAME"
            elif predicate == "REPORT":
                reason = "REPORTED_SPEECH"
            elif predicate == "LOSE":
                reason = "REPORTED_LOSS"
            elif predicate == "CONFLICT" and frame.time != "FUTURE":
                partner = next((arg.value for arg in frame.arguments if arg.role == "PARTNER"
                                and type(arg.value) is Binding and arg.value.status == "RESOLVED"), None)
                if partner and any(target.label == "เพื่อน" or target.relation == ("FRIEND_OF", "speaker")
                                   for target in partner.targets):
                    reason = "REPORTED_CONFLICT"
        elif (predicate == "NAME" and _public_assertion(frame, public, polarity="NEGATIVE")
              and any(item.predicate == "NAME" and item.mode == "HYPOTHETICAL" and item.source == "DIRECT"
                      for item in frames.values())):
            reason = "NAME_SCOPE_CONTRAST"
        return ResponsePlan("SOCIAL_ACK", primary.target, constraints=("NO_FOLLOW_UP",), reason=reason,
                            primary_act=primary.function, predicate=predicate)
    return ResponsePlan("UNRESOLVED_FALLBACK", reason=first_issue or "UNSUPPORTED_FORM")


def _variants_for(plan):
    strategy = plan.strategy
    if strategy == "DIRECT_ANSWER":
        answer, = plan.allowed_content
        options = (answer, f"ข้อมูลที่มีคือ {answer}")
    elif strategy == "SOCIAL_ACK":
        options = dict(_ACKS).get(plan.primary_act, ("เข้าใจแล้วครับ", "รับทราบครับ"))
        options = _GROUNDED_ACKS.get(plan.reason, options)
    elif strategy == "CONGRATULATE":
        options = ("ยินดีด้วยครับ!", "ขอแสดงความยินดีด้วยครับ")
    elif strategy == "EMPATHETIC_ACK":
        options = {
            "SADNESS": ("เสียใจด้วยนะครับ ขอบคุณที่เล่าให้ฟัง", "ฟังดูเป็นเรื่องที่ทำใจยากนะครับ"),
            "TIREDNESS": ("ฟังดูเหนื่อยมากเลยนะครับ", "ขอบคุณที่เล่าให้ฟังนะครับ ฟังดูเหนื่อยทีเดียว"),
        }.get(plan.allowed_content[0], ("ขอบคุณที่เล่าให้ฟังนะครับ ผมพร้อมรับฟังครับ",
                                        "ฟังดูเป็นเรื่องที่หนักใจนะครับ"))
    elif strategy == "RELEVANT_FOLLOW_UP":
        task = plan.allowed_content[0] if plan.reason == "GROUNDED_DIFFICULTY" else (
            "แนบไฟล์" if plan.predicate == "ATTACH" else "ส่ง")
        options = (f"ติดตรงขั้นตอนไหนของการ{task}ครับ?",)
    elif strategy == "REFERENCE_CLARIFY":
        if len(plan.allowed_content) == 2:
            first, second = plan.allowed_content
            options = (f"หมายถึง {first} หรือ {second} ครับ?",)
        else:
            options = ("หมายถึงเรื่องไหนครับ?" if plan.predicate == "SUMMARIZE" else "หมายถึงชิ้นไหนครับ?",)
    elif strategy == "CONTEXT_CLARIFY":
        options = ({
            "ACTIVITY_STATUS": "หมายถึงกิจกรรมไหนที่ยังไม่เสร็จครับ?",
            "FEEL": "เล่าเพิ่มได้ไหมครับว่าหมายถึงใครหรือเรื่องอะไร?",
            "NAME": ("กำลังถามเพื่อยืนยันชื่อหรือบอกชื่อครับ?" if plan.reason == "AMBIGUOUS_PARSE"
                     else "ถามถึงชื่อของใครครับ?"),
            "WHY": "อยากทราบเหตุผลของเรื่องไหนครับ?",
            "CONFIRM_PROPOSITION": "หมายถึงให้ยืนยันเรื่องไหนครับ?",
        }.get(plan.predicate, "ช่วยระบุเรื่องที่หมายถึงอีกนิดได้ไหมครับ?"),)
    elif strategy == "CAPABILITY_LIMIT":
        options = ({
            "CAPABILITY": "ผมยังไม่มีข้อมูลพอที่จะบอกว่าทำเรื่องที่ถามได้ไหมครับ",
            "COLOR": "ผมยังไม่มีข้อมูลสีของสิ่งที่ถามครับ",
            "STORE": "ผมยังไม่มีข้อมูลพอตอบว่าเก็บสิ่งนี้ได้ไหมครับ",
            "NAME": "ผมยังไม่มีข้อมูลชื่อที่จะตอบคำถามนี้ครับ",
            "WEATHER": "ตอนนี้ผมไม่มีข้อมูลพยากรณ์อากาศสำหรับพื้นที่ที่ถามครับ",
        }.get(plan.predicate, "ผมยังตอบคำถามนี้จากข้อมูลที่มีไม่ได้ครับ"),)
    else:
        options = (("พิมพ์ข้อความที่อยากคุยได้เลยครับ" if plan.reason in ("EMPTY_INPUT", "FORMAT_ONLY")
                    else "ผมยังตีความข้อความนี้ไม่ชัดครับ ลองบอกประเด็นที่จะคุยได้ไหมครับ?"),)
    prefix = ()
    if plan.strategy in ("DIRECT_ANSWER", "REFERENCE_CLARIFY", "CONTEXT_CLARIFY", "CAPABILITY_LIMIT"):
        prefix = tuple(dict.fromkeys({"GREET": "สวัสดีครับ", "THANK": "ยินดีครับ", "APOLOGIZE": "ไม่เป็นไรครับ"}[act.function]
                                     for act in plan.secondary_acts))
    key = plan.primary_act or plan.predicate or "general"
    if strategy == "SOCIAL_ACK" and plan.reason in _GROUNDED_ACKS:
        key = plan.reason
    if strategy == "EMPATHETIC_ACK" or plan.reason == "GROUNDED_DIFFICULTY":
        key = f"{key}.{plan.allowed_content[0]}"
    return tuple(ResponseVariant(f"{strategy.lower()}.{key}.{index}",
                                 strategy, plan.allowed_content, " ".join((*prefix, text)))
                 for index, text in enumerate(options, 1))


def _select_variant(plan, variants, *, recent_variants=(), repeat_requested_id=None):
    eligible = {item.id: item for item in variants
                if item.strategy == plan.strategy and frozenset(item.required_content) == frozenset(plan.allowed_content)}
    ids = tuple(sorted(eligible))
    if not ids:
        return plan
    if repeat_requested_id in eligible:
        chosen, reason = repeat_requested_id, "EXACT_REPEAT_REQUEST"
    else:
        history = recent_variants[-3:]
        if not any(item in eligible for item in history) or len(ids) == 1:
            chosen, reason = ids[0], "FIRST_ELIGIBLE"
        else:
            choices = tuple(item for item in ids if item != history[-1])
            unseen = tuple(item for item in choices if item not in history)
            if unseen:
                chosen, reason = unseen[0], "AVOID_RECENT"
            else:
                last = {item: index for index, item in enumerate(history)}
                chosen = min(choices, key=lambda item: (last[item], item))
                reason = "LEAST_RECENT"
    return replace(plan, variant_id=chosen, variant_reason=reason, eligible_variant_ids=ids, text=eligible[chosen].text)


def plan_response(analysis: Analysis, *, available_answers: tuple[Answer, ...] = (),
                  recent_variants: tuple[str, ...] = ()) -> ResponsePlan:
    """Select a strategy and surface variant using only caller-provided history."""
    acts, frames, affects, public = _reading(analysis, available_answers, recent_variants)
    plan = _choose_strategy(analysis, available_answers, acts, frames, affects, public)
    return _select_variant(plan, _variants_for(plan), recent_variants=recent_variants)
