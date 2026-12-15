"""Content selection and Thai realization of scoped event acknowledgments."""

from dataclasses import dataclass, replace


_TIMES = {
    "PRESENT": (("วันนี้", "ตอนนี้"), "ในช่วงที่พูดถึง"),
    "PAST": (("เมื่อวาน", "เมื่อกี้", "เมื่อเช้า"), "ก่อนหน้านี้"),
    "FUTURE": (("พรุ่งนี้", "วันหน้า", "สัปดาห์หน้า"), "ในอนาคต"),
}
_ACTORS = {"SPEAKER": "คุณ", "THIRD_PARTY": "คนที่พูดถึง", "ADDRESSEE": "ที่พูดถึงผมคือ"}
_DIRECTIONS = {"AWAY": "ไป", "TOWARD": "มา"}
_MODALITIES = {"DESIRED": "อยาก", "POSSIBLE": "อาจ", "OBLIGATED": "ต้อง", "INTENDED": "จะ"}
_ASSESSMENT_TARGETS = {"SPEAKER": "ตัวเอง", "ADDRESSEE": "ผม", "THIRD_PARTY": "คนที่พูดถึง"}
_ROLE_HOLDERS = {"SPEAKER": "คุณ", "ADDRESSEE": "ผม", "THIRD_PARTY": "คนที่พูดถึง"}
_COPULAR_SUBJECTS = {**_ROLE_HOLDERS, "PROXIMAL": "สิ่งนี้", "DISTAL": "สิ่งนั้น"}


def help_participant(role):
    return _ROLE_HOLDERS.get(role)


def help_event_clause(frame):
    """Express the scoped help proposition from the addressee's perspective."""
    modality = frame.embedded_modality or frame.modality
    prefix = "จะ" if modality == "INTENDED" else ""
    if frame.negates == "PREDICATE":
        prefix += "ไม่"
    suffix = ""
    if modality == "ABLE":
        suffix = "ไม่ได้" if frame.negates == "MODAL" else "ได้"
    return f"{help_participant(frame.actor)}{prefix}ช่วย{help_participant(frame.recipient_label)}{suffix}"


def classification_clause(frame):
    subject = _COPULAR_SUBJECTS[frame.actor]
    label = _ROLE_HOLDERS[frame.object] if frame.predicate == "IDENTIFY" else frame.object
    copula = "ไม่ใช่" if frame.polarity == "NEGATIVE" else ("คือ" if frame.predicate == "IDENTIFY" else "เป็น")
    return subject + copula + label


def assessment_clause(frame):
    """Realize a direct quality attribution from a validated assessment Frame."""
    return assessment_preview(frame)


def assessment_preview(frame):
    """Format an assessment without giving the preview publication authority."""
    assessment = frame.assessment
    if assessment.attachment == "ROLE_COMPLEMENT":
        holder = _ROLE_HOLDERS[frame.actor]
        negative = assessment.modifier_polarity == "NEGATIVE"
        report = f"คุณบอกว่า{holder}เป็น{frame.object} และประเมินบทบาทนั้นว่า"
    else:
        target = _ASSESSMENT_TARGETS[assessment.person] if assessment.person else frame.object
        negative = frame.polarity == "NEGATIVE"
        report = f"คุณกำลังประเมิน{target}ว่า"
    quality = ("ไม่" if negative else "") + assessment.quality_label
    return f"{report}«{quality}»"


@dataclass(frozen=True, slots=True)
class EventMessage:
    activity: str
    time: str
    temporal_scope: str | None
    actor: str
    direction: str
    aspect: str | None
    modality: str
    polarity: str
    negates: str | None


def time_label(view, frame):
    if cue := next((cue for cue in frame.temporal if cue.kind == "REFERENCE_TIME"), None):
        return cue.label
    if frame.time not in _TIMES:
        return ""
    cues, fallback = _TIMES[frame.time]
    return next((cue for a, b in (evidence.nfc_span for evidence in frame.evidence)
                 if (cue := view.nfc[a:b]) in cues), fallback)


def event_message(view, frame, activity):
    return EventMessage(activity, time_label(view, frame), frame.time, _ACTORS.get(frame.actor, ""),
                        _DIRECTIONS.get(frame.direction, ""), frame.aspect, frame.modality,
                        frame.polarity, frame.negates)


def event_clause(message):
    activity = message.direction + message.activity
    modal = _MODALITIES.get(message.modality, "")
    if message.polarity == "NEGATIVE":
        if message.negates == "MODAL" and modal:
            detail = "ไม่" + modal + activity
        elif modal:
            detail = modal + "ไม่" + activity
        elif message.temporal_scope == "FUTURE" and message.aspect is None:
            detail = "จะไม่" + activity
        else:
            detail = ("ยังไม่ได้" if message.aspect == "NOT_YET" else "ไม่ได้") + activity
    elif message.aspect == "ONGOING":
        detail = modal + "กำลัง" + activity + "อยู่"
    elif message.aspect == "COMPLETED":
        detail = modal + activity + "แล้ว"
    elif message.aspect == "PRIOR":
        detail = modal + activity + ("" if message.direction == "มา" else "มา")
    elif message.temporal_scope == "FUTURE" and not modal:
        detail = "จะ" + activity
    else:
        detail = modal + activity
    return message.time + message.actor + detail


_PHASE_PREFIXES = {"START": "เริ่ม", "STOP": "หยุด"}


def composed_event_clause(view, frame):
    """Realize an accepted event without classifying its original text."""
    event = frame.event
    argument = nominal_label(frame) if frame.argument_phrase else event.theme or frame.object or ""
    detail = _DIRECTIONS.get(frame.direction, "") + event.verb + argument + _event_attachments(event)
    detail += "".join(modifier.surface for modifier in event.modifiers)
    operators = event.operators
    for index in reversed(range(len(operators))):
        kind, value = operators[index].kind, operators[index].value
        if kind == "PHASE":
            detail = detail + "เสร็จ" if value == "FINISH" else _PHASE_PREFIXES[value] + detail
        elif kind == "ASPECT":
            if value == "ONGOING":
                detail = "กำลัง" + detail
            elif value == "CONTINUING":
                detail = "ยัง" + detail + "อยู่"
            elif value in ("COMPLETED", "PRIOR"):
                detail += "แล้ว" if value == "COMPLETED" else "มา"
        elif kind == "MODAL":
            if value == "ABLE":
                detail += "ได้"
            else:
                detail = _MODALITIES[value] + detail
        elif kind == "NEGATION":
            inner = operators[index + 1:index + 2]
            if inner and (inner[0].kind, inner[0].value) == ("MODAL", "ABLE"):
                detail = detail.removesuffix("ได้") + "ไม่ไหว"
            else:
                detail = ("ยังไม่ได้" if value == "NOT_YET" else "ไม่") + detail
    if frame.time == "FUTURE" and not any(op.kind == "MODAL" for op in operators):
        detail = "จะ" + detail
    actor = ("" if frame.scope == "PURPOSE" else
             "ผม" if frame.actor == "ADDRESSEE" else _ACTORS.get(frame.actor, ""))
    return time_label(view, frame) + actor + detail


def _event_attachments(event):
    roles = {item.role: item.label for item in getattr(event, "attachments", ())}
    return (roles.get("DESTINATION", "") + ("ที่" + roles["LOCATION"] if "LOCATION" in roles else "")
            + ("กับ" + roles["COMPANION"] if "COMPANION" in roles else ""))


def everyday_response(view, frame, strategy):
    """Realize response content from the selected strategy and Frame."""
    if strategy == "WELL_WISH":
        activity = _DIRECTIONS.get(frame.direction, "") + frame.event.verb + nominal_label(frame)
        return f"ขอให้สนุกกับการ{activity}{_event_attachments(frame.event)}นะครับ"
    if strategy == "ACKNOWLEDGE_PREFERENCE":
        return "มีแบบที่ชอบเป็นพิเศษไหมครับ?" if frame.object else "ชอบทำช่วงไหนเป็นพิเศษไหมครับ?"
    if strategy == "CLARIFY_EVENT_ROLE":
        if frame.actor in (None, "SPEAKER") and frame.requested_roles == ("LOCATION",):
            return "มีที่ไหนในใจแล้วไหมครับ?"
        return "ผมยังไม่มีข้อมูลพอจะตอบเรื่องที่ถามครับ"
    if strategy == "CONFIRM_LIMIT":
        return "ผมยังยืนยันเรื่องที่ถามจากข้อความนี้ไม่ได้ครับ"
    if strategy == "ACKNOWLEDGE_SCOPED":
        return f"เข้าใจครับ ที่เล่าคือ{composed_event_clause(view, frame)}"
    if frame.aspect in ("PRIOR", "COMPLETED") or frame.time == "PAST":
        return "เป็นยังไงบ้างครับ?"
    return "ขอบคุณที่เล่าให้ฟังครับ"


_DEGREES = {"HIGH": "มาก", "EXTREME": "มากทีเดียว", "LOW": "นิดหน่อย"}
_CONNECTIVES = {"CONTRAST": " แต่", "TEMPORAL": " แล้ว", "COORDINATION": " และ",
                "ELABORATION": " และอีกช่วงพูดถึงความรู้สึก", "CAUSE": " เพราะ", "PURPOSE": " เพื่อ"}


def degree_label(value):
    return _DEGREES.get(value, "")


def affect_clause(view, frame, label):
    activity = label + degree_label(frame.degree)
    message = event_message(view, frame, activity)
    if frame.actor == "ADDRESSEE":
        message = replace(message, actor="ผม")
    if frame.polarity == "NEGATIVE" and frame.modality == "ASSERTED" and frame.aspect != "NOT_YET":
        return message.time + message.actor + "ไม่" + activity
    return event_clause(message)


def nominal_label(frame):
    phrase = frame.argument_phrase
    if not phrase or not phrase.head:
        return frame.object or ""
    pieces = []
    pending = [phrase]
    while pending:
        node = pending.pop()
        if isinstance(node, str):
            pieces.append(node)
            continue
        entry = node.head.entry
        person = {"SPEAKER": "คุณ", "ADDRESSEE": "ผม", "THIRD_PARTY": "คนที่พูดถึง"}
        pieces.append(person.get(entry.concept, entry.canonical) if entry.kind == "PERSON" else entry.canonical)
        following = []
        for part in node.parts:
            if part.kind == "POSSESSOR":
                following.extend(("ของ", phrase.constituents[part.child]))
            elif part.kind == "PROPERTY":
                following.append(part.lexemes[0].entry.canonical)
            elif part.kind == "QUANTITY":
                amount, classifier = part.quantity
                progress = "ไป" if frame.aspect == "QUANTIFIED_PROGRESS" and node is phrase else ""
                following.append(f"{progress} {amount} {classifier}")
        pending.extend(reversed(following))
    return "".join(pieces)


def nominal_clause(view, frame, stem):
    detail = stem + nominal_label(frame)
    if frame.quantity is not None and not frame.argument_phrase:
        amount, classifier = frame.quantity
        detail += f" {amount} {classifier}"
    message = event_message(view, frame, detail)
    if frame.actor == "ADDRESSEE":
        message = replace(message, actor="ผม")
    if frame.predicate == "ACQUIRE" and frame.aspect == "PRIOR":
        message = replace(message, aspect=None)
    return event_clause(message)


def linked_clauses(first, following):
    """Realize a sequence whose connective and content were chosen by the planner."""
    return first + "".join(_CONNECTIVES[kind] + clause for kind, clause in following)
