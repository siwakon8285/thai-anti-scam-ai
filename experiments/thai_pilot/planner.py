"""Read-only response planning from selected pilot semantics."""

from dataclasses import replace

from .admission import Check, PublicationDecision, PublicationGrant
from .assessment_binding import AssessmentAdmission, AssessmentProposal, admit_assessment, assessment_paths, assessment_shape
from .features import SituatedEvent
from .model import AssessedFrame, Frame, Plan
from .orthography import is_nonempty_span
from .sufficiency import independent_clause, independent_readings, partial_acquisition_focus
from .answer_knowledge import reviewed_examples
from .realization import (affect_clause, assessment_clause, assessment_preview, classification_clause,
                          composed_event_clause, degree_label, event_clause, event_message, everyday_response, help_event_clause,
                          help_participant, linked_clauses, nominal_clause, nominal_label, time_label)
from .source_binding import _assessment_proposal, owner_invocation, search_is_incomplete, view_has_analysis_binding


_AFFECT = {
    "TIREDNESS": "เหนื่อย", "DISCOURAGEMENT": "ท้อ", "LOW_MOTIVATION": "ขี้เกียจ",
    "LONELINESS": "เหงา", "JOY": "ดีใจ", "SADNESS": "เสียใจ", "BOREDOM": "เบื่อ",
    "CONFUSION": "สับสน", "FRUSTRATION": "หงุดหงิด",
    "ENJOYMENT": "สนุก", "WORRY": "กังวล", "RELIEF": "โล่งใจ",
}
_ACTIVITY = {
    "EXAM": "สอบ", "LEARN": "เรียน", "TRAVEL": "เดินทาง", "WORK": "ทำงาน", "OUTING": "เที่ยว",
    "EXERCISE": "ออกกำลังกาย", "WALK": "เดินเล่น", "REST": "พัก", "RUN": "วิ่ง",
    "COOK": "ทำอาหาร", "READ": "อ่าน", "EAT": "กิน", "DO": "ทำกิจกรรม",
    "WRITE": "เขียน", "DRINK": "ดื่ม", "DRAW": "วาด", "WASH": "ล้าง", "USE": "ใช้", "BOARD": "ขึ้น",
}
_APPETITE = {"HUNGER": "หิว", "THIRST": "หิวน้ำ"}


_THEME_ACTIVITIES = frozenset(("READ", "WRITE", "EAT", "DRINK", "DRAW", "WASH", "USE", "BOARD"))


def _activity_label(frame):
    activity = _ACTIVITY.get(frame.concept, "ทำกิจกรรม")
    if frame.object and frame.concept in _THEME_ACTIVITIES:
        return activity + nominal_label(frame)
    return activity


_ENTITY_ACKNOWLEDGMENTS = {
    ("ATTRIBUTE", "ROLE"): "บทบาทที่บอกคือ{label}",
    ("ATTRIBUTE", "QUALITY"): "คุณประเมิน{label}ในทางบวก",
    ("PREFER", None): "เรื่องที่ชอบคือ{label}",
    ("DESIRE", "WANT"): "สิ่งที่อยากได้คือ{label}",
    ("ACQUIRE", "RECEIVE"): "สิ่งที่ได้รับคือ{label}",
    ("MOVE", "DESTINATION"): "จุดหมายที่บอกคือ{label}",
    ("MOVE", "ORIGIN"): "จุดที่มาคือ{label}",
    ("POSSESS", "HAVE"): "สิ่งที่กล่าวถึงว่ามีคือ{label}",
}


def _entity_reply(frame, function, *, refined=False):
    topic = nominal_label(frame) if frame.object and frame.argument_phrase else frame.object
    predicate = frame.predicate
    if predicate == "POLAR_RESPONSE":
        response = "ปฏิเสธ" if frame.polarity == "NEGATIVE" else "รับ"
        return Plan("ACKNOWLEDGE_POLAR_RESPONSE", f"รับทราบครับ คุณตอบ{response}", ("polarity",))
    if predicate in ("CLASSIFY", "IDENTIFY"):
        if frame.modality == "QUESTIONED":
            return Plan("CLASSIFICATION_LIMIT", "ผมยังยืนยันเรื่องที่ถามจากข้อความนี้ไม่ได้ครับ",
                        ("predicate", "actor", "object", "modality"))
        return Plan("ACKNOWLEDGE_CLASSIFICATION", f"เข้าใจครับ ที่บอกคือ{classification_clause(frame)}",
                    ("predicate", "actor", "object", "polarity"))
    if predicate == "IDENTITY":
        if frame.actor == "ADDRESSEE":
            return Plan("ANSWER_IDENTITY", "ผมชื่อ thai-anti-scam-ai ครับ", ("actor", "predicate", "requested_role"))
        return Plan("IDENTITY_LIMIT", "ผมยังไม่มีข้อมูลชื่อของคนที่คุณถามถึงครับ",
                    ("actor", "predicate", "requested_role"))
    if (predicate == "ATTRIBUTE" and frame.concept == "ROLE" and frame.actor == "ADDRESSEE"
            and frame.modality == "QUESTIONED" and frame.polarity == "POSITIVE"):
        return Plan("ANSWER_ROLE", "ผมเป็นโปรแกรมสำหรับตอบข้อความภาษาไทยครับ",
                    ("predicate", "concept", "actor", "modality", "polarity"))
    if predicate == "POSSESS" and function in ("CONFIRM", "REQUEST_INFO"):
        label = topic or "สิ่งของที่ถามถึง"
        if frame.actor == "ADDRESSEE" and frame.polarity == "POSITIVE":
            return Plan("POSSESSION_LIMIT", f"ผมเป็นโปรแกรม จึงไม่มี{label}เป็นของใช้ส่วนตัวครับ",
                        ("predicate", "actor", "object", "polarity"))
        return Plan("POSSESSION_LIMIT", f"ผมยังไม่มีข้อมูลเรื่องการมี{label}ของผู้ที่พูดถึงครับ",
                    ("predicate", "object", "actor"))
    if predicate in ("ATTRIBUTE", "PREFER", "DESIRE", "ACQUIRE", "MOVE", "POSSESS"):
        label = topic or "เรื่องที่ถามถึง"
        if predicate == "PREFER" and frame.concept in _ACTIVITY:
            label = _activity_label(frame)
        if refined and predicate == "MOVE" and (frame.embedded_modality or frame.modality in _MODAL_PREFIX):
            verb = "ไป" if frame.concept == "DESTINATION" else "มาจาก"
            action = verb + label
            if frame.modality != "QUESTIONED":
                return _modal_activity(frame, action)
            if frame.actor == "ADDRESSEE" and frame.embedded_modality == "DESIRED" and verb == "ไป":
                return Plan("ENTITY_LIMIT", f"ผมเป็นโปรแกรม จึงไม่มีแผนเดินทางไป{label}ครับ",
                            ("predicate", "actor", "embedded_modality", "object"))
            intent = _modal_phrase(frame, action, frame.embedded_modality)
            return Plan("ENTITY_LIMIT", f"ผมยังยืนยันไม่ได้ว่า{intent}ตามที่ถามครับ",
                        ("predicate", "embedded_modality", "object", "modality"))
        if frame.modality == "QUESTIONED":
            if refined and predicate == "PREFER" and frame.actor == "THIRD_PARTY":
                return Plan("ENTITY_LIMIT", f"ผมยังไม่ทราบว่าคนที่พูดถึงชอบ{label}หรือเปล่าครับ",
                            ("predicate", "actor", "modality", "object"))
            return Plan("ENTITY_LIMIT", f"ผมยังยืนยันข้อมูลเกี่ยวกับ{label}จากข้อความนี้ไม่ได้ครับ",
                        ("predicate", "modality", "object"))
        if frame.polarity == "NEGATIVE":
            if refined and predicate == "DESIRE" and frame.aspect != "NOT_YET":
                return Plan("ACKNOWLEDGE_DESIRE", f"เข้าใจครับ เรื่องที่เล่าคือไม่อยากได้{label}",
                            ("predicate", "object", "polarity", "modality"))
            detail = f"ยังไม่ได้ยืนยันเรื่อง{label}" if frame.aspect == "NOT_YET" else f"ปฏิเสธเรื่อง{label}"
            return Plan("ACKNOWLEDGE_SCOPED", f"เข้าใจครับ ข้อความนี้{detail}",
                        ("predicate", "polarity", "object", "aspect"))
        concept = None if predicate == "PREFER" else frame.concept
        detail = _ENTITY_ACKNOWLEDGMENTS[predicate, concept].format(label=label)
        return Plan("ACKNOWLEDGE_ENTITY", f"เข้าใจครับ {detail}",
                    ("predicate", "concept", "object", "polarity", "modality"))
    if predicate == "PERMISSION":
        return Plan("PERMISSION_LIMIT", f"ผมยืนยันสิทธิ์หรืออนุญาตให้{_activity_label(frame)}แทนผู้ดูแลไม่ได้ครับ",
                    ("predicate", "concept", "object", "modality"))
    if predicate == "SKILL":
        if (refined and frame.scope == "DIRECT" and frame.actor == "ADDRESSEE"
                and frame.concept in ("BOARD", "EAT", "DRINK", "WASH")):
            return Plan("SKILL_LIMIT", f"ผมเป็นโปรแกรม จึง{_activity_label(frame)}จริงไม่ได้ครับ",
                        ("predicate", "concept", "actor", "object", "modality"))
        return Plan("SKILL_LIMIT", f"ผมยังยืนยันความสามารถในการ{_activity_label(frame)}ตามที่ถามจากข้อความนี้ไม่ได้ครับ",
                    ("predicate", "concept", "object", "modality"))
    if predicate == "REQUEST":
        return Plan("REQUEST_LIMIT", f"ผมช่วยตอบในแชตได้ แต่จัด{topic}ให้จริงไม่ได้ครับ",
                    ("predicate", "object"))
    return None


def _activity_question(view, frame):
    if frame.ability and frame.recipient_label and frame.actor == "ADDRESSEE":
        recipient = {"SPEAKER": "คุณ", "ADDRESSEE": "ผม", "THIRD_PARTY": "คนที่พูดถึง"}.get(frame.recipient_label)
        follow_up = f"อยากให้ผมช่วย{recipient}เรื่องไหนครับ?" if recipient else "อยากให้ผมช่วยเรื่องไหนครับ?"
        return Plan("BENEFICIARY_CAPABILITY", "ผมช่วยอ่านและตอบข้อความได้ครับ " + follow_up,
                    ("actor", "recipient_label", "ability", "requested_role"), "REQUEST_INFO", "AVAILABLE")
    if frame.predicate == "CAPABILITY":
        return Plan("CAPABILITY_LIMIT", "ผมช่วยอ่านและตอบภาษาไทยบางรูปแบบได้ในแชตนี้ครับ",
                    ("predicate", "actor", "ability", "requested_role"))
    if frame.ability and frame.concept == "DO" and frame.actor is None and frame.scope == "DIRECT":
        return Plan("CLARIFY_CAPABILITY", "กำลังถามว่าผมทำอะไรได้ หรือถามถึงคนอื่นครับ?",
                    ("concept", "ability", "actor", "scope"))
    if "ACTOR" in frame.requested_roles:
        return Plan("ACTIVITY_LIMIT", "ผมยังไม่มีข้อมูลว่าใครทำกิจกรรมที่ถามถึงครับ",
                    ("requested_roles", "concept"))
    if frame.actor == "ADDRESSEE" and frame.concept in ("EAT", "DRINK"):
        return Plan("ANSWER", f"ผมเป็นโปรแกรม จึงไม่ได้{_activity_label(frame)}ครับ",
                    ("actor", "predicate", "concept", "object"))
    if frame.actor == "ADDRESSEE" and frame.concept == "DO" and frame.polarity == "POSITIVE" and (
            frame.time in (None, "PRESENT") and frame.aspect in (None, "ONGOING")):
        return Plan("ANSWER_ACTIVITY", "ตอนนี้ผมกำลังอ่านข้อความและตอบคุณอยู่ครับ",
                    ("actor", "concept", "time", "aspect", "polarity"))
    if frame.actor is not None:
        owner_text = {"ADDRESSEE": "กิจกรรมที่คุณถามถึง", "SPEAKER": "กิจกรรมของคุณ",
                      "THIRD_PARTY": "กิจกรรมของคนที่พูดถึง"}[frame.actor]
        interval = time_label(view, frame) if frame.time in ("PAST", "FUTURE") else ""
        return Plan("ACTIVITY_LIMIT", f"ผมยังไม่มีข้อมูลยืนยัน{owner_text}{interval}ครับ",
                    ("actor", "predicate", "time", "aspect"))
    if frame.predicate == "EAT":
        return Plan("CLARIFY", "มีข้อจำกัดเรื่องอาหารอะไรที่ต้องคำนึงถึงไหมครับ?" if frame.ability
                    else "หมายถึงถามว่าใครกินอะไร หรืออยากได้ไอเดียอาหารครับ?",
                    ("actor", "predicate", "ability"))
    return Plan("CLARIFY_ACTOR", "คำถามนี้หมายถึงกิจกรรมของใครครับ?", ("actor", "predicate"))


_MODAL_PREFIX = {"DESIRED": "อยาก", "OBLIGATED": "ต้อง", "INTENDED": "ตั้งใจจะ", "POSSIBLE": "อาจ"}


def _modal_phrase(frame, label, modality):
    prefix = _MODAL_PREFIX[modality]
    if frame.polarity == "NEGATIVE":
        if frame.negates == "MODAL":
            prefix = "ไม่" + prefix
        else:
            label = "ไม่" + label
    return prefix + label


def _modal_activity(frame, label):
    phrase = _modal_phrase(frame, label, frame.modality)
    strategy = "ACKNOWLEDGE_DESIRE" if frame.modality == "DESIRED" else "ACKNOWLEDGE_SCOPED"
    return Plan(strategy, f"เข้าใจครับ ที่เล่าคือ{phrase}",
                ("concept", "object", "modality", "polarity", "negates"))


def _sense_question(candidates):
    if len(candidates) < 2:
        return None
    rows = [{(edge.start, edge.end, edge.surface): edge.entry for edge in candidate.lexical_path
             if edge.entry.kind == "NOUN" and edge.entry.definition} for candidate in candidates]
    for key in rows[0]:
        if all(key in row for row in rows):
            entries = tuple(dict.fromkeys(row[key] for row in rows))
            if len({entry.concept for entry in entries}) > 1:
                readings = tuple(dict.fromkeys(entry.definition for entry in entries))
                if 2 <= len(readings) <= 3:
                    choices = " หรือ ".join(f"«{definition}»" for definition in readings)
                    return Plan("CLARIFY_SENSE", f"คำว่า «{key[2]}» หมายถึง {choices} ครับ?",
                                ("selected lexical paths", "sense definitions"))
                return Plan("CLARIFY_SENSE", f"คำว่า «{key[2]}» ใช้ในความหมายไหนครับ?",
                            ("selected lexical paths",))
    return None


def _advice_reply(frame):
    basis = ("acts", "concept", "requested_role", "scope")
    if frame.concept == "ADVISE":
        if frame.object is None:
            return Plan("ASK_ADVICE_TOPIC", "อยากให้ช่วยแนะนำเรื่องไหนครับ?", basis,
                        "REQUEST_ADVICE", "NEEDS_TOPIC")
        return Plan("ADVICE_TOPIC_LIMIT", f"ผมยังไม่มีคำแนะนำที่ตรงกับเรื่อง{nominal_label(frame)}ครับ",
                    (*basis, "object"), "REQUEST_ADVICE", "UNAVAILABLE")
    source, records = reviewed_examples()
    options = records.get(("REQUEST_ADVICE", frame.concept, frame.requested_role, frame.scope))
    if options and frame.polarity == "POSITIVE" and frame.modality == "QUESTIONED":
        choices = " หรือ".join(options)
        return Plan("SUGGEST", f"ลอง{choices}ก็ได้ครับ", basis, "REQUEST_ADVICE", "SUPPORTED_EXAMPLES", source)
    return Plan("ADVICE_LIMIT", f"ผมยังไม่มีคำแนะนำที่ตรงกับเรื่อง{_activity_label(frame)}ครับ",
                basis, "REQUEST_ADVICE", "UNAVAILABLE")


def _reported_clause(view, frame):
    if frame.event is not None:
        return composed_event_clause(view, frame)
    if frame.predicate in ("CLASSIFY", "IDENTIFY"):
        return classification_clause(frame)
    if frame.predicate == "CALENDAR" and frame.object:
        return ("ไม่ใช่" if frame.polarity == "NEGATIVE" else "เป็น") + frame.object
    activity = _APPETITE.get(frame.concept) or _AFFECT.get(frame.concept)
    if frame.predicate == "FEEL" and activity:
        return affect_clause(view, frame, activity)
    if frame.concept in _ACTIVITY:
        message = event_message(view, frame, _activity_label(frame))
        if frame.scope == "PURPOSE":
            # The connective expresses intention and the preceding clause names the actor.
            message = replace(message, actor="", modality="ASSERTED")
        elif frame.actor == "ADDRESSEE":
            message = replace(message, actor="ผม")
        return event_clause(message)
    if frame.object:
        stem = {"POSSESS": "มี", "ACQUIRE": "ได้รับ",
                "MOVE": "ไป" if frame.concept == "DESTINATION" else "มาจาก"}.get(frame.predicate)
        if stem:
            return nominal_clause(view, frame, stem)
    return None


def _conversation_reply(view, frames, acts, relations, *, repaired):
    for act in acts:
        if act.function == "REQUEST_ADVICE" and (asked := _frame_for(frames, act)):
            return _advice_reply(asked)
    if len(frames) == 2 and len(relations) == 1 and relations[0].kind == "CAUSE":
        relation = relations[0]
        if relation.source is not None:
            cause = _frame_for(frames, acts[relation.source])
            effect = _frame_for(frames, acts[relation.target])
            if cause and effect and cause is not effect:
                reason_text, effect_text = _reported_clause(view, cause), _reported_clause(view, effect)
                if reason_text and effect_text:
                    return Plan("ACKNOWLEDGE_CAUSE", f"เข้าใจครับ ที่เล่าคือ{effect_text} เพราะ{reason_text}",
                                ("relations", "scope", "actor", "time", "aspect", "polarity", "direction"),
                                "ACKNOWLEDGE_REPORTED_REASON")
    if len(frames) != 1 or len(acts) != 1:
        return None
    frame, = frames
    act, = acts
    concept = frame.concept
    if act.function == "ASK_TOPIC" and frame.object == "ADDRESSEE":
        return Plan("ASK_TOPIC", "ถามผมได้เลยครับ อยากถามเรื่องอะไรครับ?",
                    ("recipient", "requested_role"), "INVITE_QUESTION", "NEEDS_TOPIC")
    if frame.predicate == "ASK" and act.function == "SHARE":
        target = frame.recipient_label or {
            "ADDRESSEE": "ผม", "SPEAKER": "คุณ", "THIRD_PARTY": "คนที่พูดถึง"
        }.get(frame.object)
        if target:
            detail = ("ไม่ได้ถาม" if frame.polarity == "NEGATIVE" else "ถาม") + target
            return Plan("ACKNOWLEDGE_EVENT", f"เข้าใจครับ ที่เล่าคือ{detail}", ("object", "polarity"))
    if (not repaired and act.function == "REQUEST_INFO" and concept == "DO" and frame.ability
            and frame.actor is None and frame.scope == "DIRECT"):
        return Plan("CLARIFY_CAPABILITY",
                    "ถ้าถามถึงผม ลองพิมพ์ว่า «คุณทำอะไรได้» ครับ ถ้าหมายถึงคนอื่น ระบุคนนั้นในคำถามได้เลยครับ",
                    ("actor", "ability", "requested_roles"), "CLARIFY_REFERENT", "NEEDS_REFERENT")
    if act.function == "EXPLAIN_REASON":
        label = _reported_clause(view, frame)
        if label is None:
            return Plan("ACKNOWLEDGE_REASON", "เข้าใจครับ คุณกำลังบอกเหตุผลของเรื่องที่พูดถึง",
                        ("scope", "acts"))
        return Plan("ACKNOWLEDGE_REASON", f"เข้าใจครับ เหตุผลที่บอกคือ{label}", ("scope", "concept", "polarity"))
    if frame.predicate == "CALENDAR" and frame.object:
        if frame.modality == "QUESTIONED":
            return Plan("CALENDAR_LIMIT", f"ผมยังยืนยันไม่ได้ว่าเป็น{frame.object}ครับ",
                        ("object", "modality"), "CONFIRM_CALENDAR", "UNAVAILABLE")
        detail = ("ไม่ใช่" if frame.polarity == "NEGATIVE" else "เป็น") + frame.object
        return Plan("ACKNOWLEDGE_CALENDAR", f"เข้าใจครับ ที่บอกคือ{detail}", ("object", "polarity"))
    if act.function == "STATE" and frame.predicate == "FEEL" and concept in _APPETITE:
        intensity = {"HIGH": "มาก", "EXTREME": "มากทีเดียว", "LOW": "นิดหน่อย"}.get(frame.degree, "")
        activity = _APPETITE[concept] + (intensity if frame.polarity == "POSITIVE" else "")
        message = event_message(view, frame, activity)
        if frame.polarity == "NEGATIVE" and frame.modality == "ASSERTED":
            detail = message.time + message.actor + "ไม่" + activity
        else:
            detail = event_clause(message)
        return Plan("ACKNOWLEDGE_STATE", f"เข้าใจครับ ที่บอกคือ{detail}",
                    ("actor", "concept", "degree", "polarity", "time", "modality"))
    if (act.function == "SHARE" and frame.predicate in ("DO_ACTIVITY", "EAT")
            and frame.direction in ("AWAY", "TOWARD") and concept in _ACTIVITY):
        detail = event_clause(event_message(view, frame, _activity_label(frame)))
        return Plan("ACKNOWLEDGE_EVENT", f"เข้าใจครับ {detail}",
                    ("actor", "concept", "object", "time", "direction", "polarity", "modality", "aspect"),
                    "ACKNOWLEDGE_REPORTED_EVENT")
    if frame.scope == "DIRECT":
        scoped = frame.polarity == "NEGATIVE" or frame.modality != "ASSERTED" or frame.time == "FUTURE"
        affect_report = (act.function == "STATE" and frame.predicate == "FEEL" and concept in _AFFECT
                         and (scoped or frame.time == "PAST" or frame.actor in ("ADDRESSEE", "THIRD_PARTY")))
        timed_activity = (act.function == "SHARE" and frame.predicate in ("DO_ACTIVITY", "EAT")
                          and (frame.time is not None or frame.modality == "ASSERTED"
                               and any(cue.kind == "EVENT_ASPECT" and cue.value == "COMPLETED"
                                       for cue in frame.temporal)))
        if (affect_report or timed_activity) and (detail := _reported_clause(view, frame)):
            if scoped and (affect_report or frame.time == "FUTURE"):
                strategy = "ACKNOWLEDGE_SCOPED"
            elif affect_report and frame.actor in (None, "SPEAKER"):
                strategy = "ACKNOWLEDGE_AFFECT"
            else:
                strategy = "ACKNOWLEDGE_STATE" if affect_report else "ACKNOWLEDGE_EVENT"
            return Plan(strategy, f"เข้าใจครับ ที่เล่าคือ{detail}",
                        ("actor", "time", "concept", "object", "degree", "polarity", "modality", "aspect"))
    return None


def _participant_only_ambiguity(candidates):
    actors = set()
    claims = set()
    for candidate in candidates:
        options = candidate.frames
        acts = candidate.acts
        focus = independent_clause(candidate) if candidate.unknown else None
        if focus is not None:
            act, options = focus
            acts = (act,)
        elif candidate.unknown and (len(acts) != 1 or candidate.references or candidate.relations
                                    or any(start < acts[0].span[1] for start, _ in candidate.unknown)):
            return False
        if len(options) != 1 or len(acts) != 1:
            return False
        frame, = options
        marker = tuple(piece for mark in candidate.pragmatics if mark.function == "PERSON_MARKER"
                       and mark.scope == frame.scope and mark.role == frame.actor for piece in mark.evidence
                       if any(piece is operand for operand in frame.evidence))
        if not marker:
            return False
        actors.add(frame.actor)
        claims.add((replace(frame, actor=None, evidence=()), frame.evidence, marker, acts,
                    candidate.unknown, candidate.references, candidate.relations))
    return actors == {"ADDRESSEE", "THIRD_PARTY"} and len(claims) == 1


_ASSESSMENT_DEPENDENCIES = ("provenance", "S", "B", "C", "R.dependency")


def _assessment_abstention(admissions, verdict=None, *, reason="REQUIRED_CHECK_DENIED"):
    reports = tuple(item.report for item in admissions if item.report is not None)
    decision = PublicationDecision(verdict, None, _ASSESSMENT_DEPENDENCIES,
                                   reports, Check.rejected(reason, "PUBLICATION")) if verdict is not None else None
    return Plan("ABSTAIN", "ผมยังยืนยันความหมายส่วนที่กำลังประเมินไม่ได้ครับ", _assessments=admissions,
                _publication=decision)


def _assessment_strategy(frame):
    return "ACKNOWLEDGE_SCOPED" if frame.polarity == "NEGATIVE" else "ACKNOWLEDGE_ENTITY"


def _assessment_grant(view, selection, admission):
    proof, report = admission.proof, admission.report
    if proof is None or report is None:
        return None
    owner, frame = proof.owner, proof.frame
    invocation = owner_invocation(owner)
    envelope = report.provenance.witness
    boundary = report.subject.independent_boundary
    boundary_matches = (report.B.status == "NOT_APPLICABLE" if boundary is None
                        else report.B.status == "ACCEPTED" and report.B.witness.relation is boundary)
    if (selection.publication_issue(view, owner) or invocation is None or report.phase != "SELECTED"
            or report.provenance.status != "ACCEPTED" or envelope.owner is not owner
            or envelope.origin is not selection.origin or envelope.snapshot is not invocation.snapshot
            or envelope.snapshot_identity is not invocation.authority
            or report.S.status != "ACCEPTED" or report.S.witness.owner is not owner or report.S.witness.frame is not frame
            or report.subject.owner is not owner or report.subject.frame is not frame
            or report.C.status != "ACCEPTED" or report.C.witness.view is not view
            or not boundary_matches
            or report.R.dependency.status not in ("ACCEPTED", "NOT_APPLICABLE")):
        return None
    return PublicationGrant(owner, frame, selection.origin, proof.paths)


def _publish_assessment(view, selection, admission, verdict, admissions):
    if admission.proof is None or admission.report is None:
        return _assessment_abstention(admissions, verdict)
    if (grant := _assessment_grant(view, selection, admission)) is None:
        return _assessment_abstention(admissions, verdict, reason="SELECTION_CHANGED")
    frame = grant.frame
    reports = tuple(item.report for item in admissions if item.report is not None)
    decision = PublicationDecision(verdict, frame, _ASSESSMENT_DEPENDENCIES, reports, Check.accepted(grant))
    return Plan(_assessment_strategy(frame), "เข้าใจครับ " + assessment_clause(grant.frame), grant.basis,
                _assessments=admissions, _publication=decision)


def _plan_assessment(view, selection, proposal):
    admission = admit_assessment(view, selection, proposal)
    verdict = "PARTIAL" if proposal.independent_boundary is not None or any(
        owner.candidate.unknown for owner in selection.owners
    ) else "SUPPORTED"
    return _publish_assessment(view, selection, admission, verdict, (admission,))


def _plan_supported_assessments(view, selection, frames, acts, relations, *,
                                acknowledge_independent, compose_connectives):
    projected = tuple(frame for frame in frames if frame.assessment is not None)
    required = ((selection.assessment_focus,) if selection.assessment_focus is not None else tuple(
        frame for owner in selection.owners for frame in owner.candidate.frames if frame.assessment is not None
    ))
    if not projected and not required:
        return None
    owner = selection.owners[0] if len(selection.owners) == 1 else None
    distinct = {id(frame): frame for frame in projected}
    admissions = tuple(admit_assessment(view, selection, AssessmentProposal(owner, frame, acts, relations))
                       for frame in distinct.values())
    if any(admission.proof is None for admission in admissions):
        return _assessment_abstention(admissions, "SUPPORTED")
    if len(distinct) != len(projected):
        return _assessment_abstention((*admissions, AssessmentAdmission("DUPLICATE_ASSESSMENT")), "SUPPORTED")
    if any(not any(frame is offered for offered in projected) for frame in required):
        return _assessment_abstention((*admissions, AssessmentAdmission("MISSING_ASSESSMENT")), "SUPPORTED")
    if len(frames) != 1:
        if owner is not None:
            candidate = owner.candidate
            boundary = _statement_boundary(view, selection, owner, acknowledge_independent, compose_connectives)
            if (boundary is not None
                    and all(len(offered) == len(owned) and all(a is b for a, b in zip(offered, owned))
                            for offered, owned in ((frames, candidate.frames), (acts, candidate.acts),
                                                   (relations, candidate.relations)))):
                pairs = tuple((owner, frame) for frame in frames)
                link = boundary.entry.concept if boundary.entry.kind == "LINK" else None
                if reply := _acknowledge_independent(view, selection, pairs, admissions, "SUPPORTED", link=link):
                    return reply
        return _assessment_abstention(admissions, "SUPPORTED", reason="UNSAFE_FRAME_COMPOSITION")
    return _publish_assessment(view, selection, admissions[0], "SUPPORTED", admissions)


def _statement_boundary(view, selection, owner, acknowledge_independent, compose_connectives):
    candidate = owner.candidate
    if (selection.publication_issue(view, owner) or candidate.unknown or candidate.references
            or len(candidate.frames) != 2 or len(candidate.acts) != 2 or len(candidate.relations) != 1):
        return None
    relation, = candidate.relations
    if (relation.qualifier, relation.source, relation.target) != (None, 0, 1):
        return None
    cue = relation.evidence
    boundary = next((edge for edge in candidate.lexical_path if edge.evidence is cue
                     and edge.entry.status == "GROUNDED" and edge.transform is None), None)
    if boundary is None:
        return None
    start, end = cue.nfc_span
    left, right = candidate.acts
    period = (acknowledge_independent and relation.kind == "COORDINATION"
              and boundary.entry.kind == "PUNCTUATION" and boundary.surface == "."
              and left.span[0] < start <= left.span[1] <= end <= right.span[0])
    link = (compose_connectives and relation.kind in ("COORDINATION", "CONTRAST")
            and boundary.entry.kind == "LINK" and boundary.entry.concept == relation.kind
            and boundary.entry.sense_id and boundary.inference is None
            and left.span[1] <= start < end <= right.span[0]
            and view.nfc[start:end] == boundary.surface
            and not view.nfc[left.span[1]:start].strip() and not view.nfc[end:right.span[0]].strip())
    if not (period or link):
        return None
    for frame, act in zip(candidate.frames, candidate.acts, strict=True):
        pieces = tuple(piece for piece in frame.evidence if piece is not cue)
        if (act.function not in ("STATE", "SHARE") or act.antecedent_turn_id is not None
                or (frame.scope, frame.modality) != ("DIRECT", "ASSERTED") or not pieces
                or not all(act.span[0] <= a < b <= act.span[1] for a, b in (p.nfc_span for p in pieces))):
            return None
    return boundary


def _acknowledge_independent(view, selection, pairs, admissions, verdict, *, link=None):
    grants = []
    for owner, frame in pairs:
        if frame.assessment is not None:
            admission = next((item for item in admissions if item.proof is not None
                              and item.proof.owner is owner and item.proof.frame is frame), None)
            if admission is None or (grant := _assessment_grant(view, selection, admission)) is None:
                return None
        elif (frame.predicate in ("CLASSIFY", "IDENTIFY")
              or frame.predicate == "ATTRIBUTE" and frame.concept == "ROLE" and frame.object
              or frame.predicate == "ACQUIRE" and frame.object and frame.quantity is not None
              or link is not None and frame.predicate in ("ACQUIRE", "POSSESS", "DO_ACTIVITY", "EAT", "MOVE")):
            if selection.publication_issue(view, owner) or not any(frame is item for item in owner.candidate.frames):
                return None
            grant = PublicationGrant(owner, frame, selection.origin, ("candidate admission", "exact frame projection"))
        else:
            return None
        grants.append(grant)

    clauses = []
    for grant in grants:
        frame = grant.frame
        if frame.assessment is not None:
            clauses.append(assessment_clause(frame))
        else:
            clause = (nominal_clause(view, frame, "เป็น") if frame.concept == "ROLE"
                      else _reported_clause(view, frame))
            if not clause:
                return None
            clauses.append("ที่บอกคือ" + clause)
    strategy = "ACKNOWLEDGE_INDEPENDENT"
    if verdict == "AMBIGUOUS":
        strategy = "CLARIFY_INDEPENDENT"
        clauses.append("ส่วนที่ยังอ่านได้หลายแบบ ช่วยขยายความอีกนิดได้ไหมครับ?")
    projection = tuple(grant.frame for grant in grants)
    basis = tuple(dict.fromkeys(item for grant in grants for item in grant.basis))
    witness = grants[0] if len(grants) == 1 else tuple(grants)
    decision = PublicationDecision(verdict, projection[0] if len(projection) == 1 else projection, basis,
                                   tuple(item.report for item in admissions), Check.accepted(witness))
    text = (linked_clauses(clauses[0], ((link, clauses[1]),))
            if link is not None and verdict == "SUPPORTED" else ". ".join(clauses))
    return Plan(strategy, "เข้าใจครับ " + text, basis, _assessments=admissions, _publication=decision)


def _plan_ambiguous_independent(view, selection, admissions, acknowledge_independent, compose_connectives):
    first, *peers = selection.owners
    boundary = _statement_boundary(view, selection, first, acknowledge_independent, compose_connectives)
    if boundary is None or any(
            _statement_boundary(view, selection, owner, acknowledge_independent, compose_connectives) is not boundary
            for owner in peers):
        return None
    shared = []
    for index, frame in enumerate(first.candidate.frames):
        if all(frame == peer.candidate.frames[index]
               and all(a is b for a, b in zip(frame.evidence, peer.candidate.frames[index].evidence))
               for peer in peers):
            shared.append(frame)
    if len(shared) != 1:
        return None
    link = boundary.entry.concept if boundary.entry.kind == "LINK" else None
    return _acknowledge_independent(view, selection, ((first, shared[0]),), admissions, "AMBIGUOUS", link=link)


def _plan_independent_assessment(view, selection, readings, frames, acts, relations, unknown):
    if selection is None:
        return _assessment_abstention((AssessmentAdmission("MISSING_OWNER"),), "PARTIAL")
    owner = selection.projection_owner
    if issue := selection.owner_issue(view, owner):
        return _assessment_abstention((AssessmentAdmission(issue),), "PARTIAL")
    reading = next((item for item in readings if item.candidate is owner.candidate), None)
    if reading is None or not any(frame.assessment is not None for frame in reading.frames):
        return Plan("CLARIFY", "ช่วยอธิบายส่วนที่กำลังประเมินอีกนิดได้ไหมครับ?")
    if unknown != owner.candidate.unknown:
        return _assessment_abstention((AssessmentAdmission("INVALID_PARTIAL_PROJECTION"),), "PARTIAL")

    projected = tuple(frame for frame in frames if frame.assessment is not None)
    primary = tuple(
        admit_assessment(view, selection, AssessmentProposal(owner, frame, acts, relations, reading.boundary))
        for frame in projected
    )
    owners = {id(item.candidate): item for item in selection.owners}
    peers = tuple(
        admit_assessment(view, selection, AssessmentProposal(
            owners[id(item.candidate)], frame, item.candidate.acts, item.candidate.relations, item.boundary,
        ))
        for item in readings if item is not reading for frame in item.frames if frame.assessment is not None
    )
    admissions = (*primary, *peers)
    if any(admission.proof is None for admission in admissions):
        return _assessment_abstention(admissions, "PARTIAL")
    if any(frame.assessment is not None and not any(frame is offered for offered in projected)
           for frame in reading.frames):
        return _assessment_abstention((*admissions, AssessmentAdmission("MISSING_ASSESSMENT")), "PARTIAL")
    if len({id(frame) for frame in projected}) != len(projected):
        return _assessment_abstention((*admissions, AssessmentAdmission("DUPLICATE_ASSESSMENT")), "PARTIAL")
    if len(reading.frames) != 1:
        return _assessment_abstention(admissions, "PARTIAL", reason="UNSAFE_FRAME_COMPOSITION")
    admission, = primary
    return _publish_assessment(view, selection, admission, "PARTIAL", admissions)


def _owns_projection(candidate, frames, acts, relations, *, complete):
    projection = ((frames, candidate.frames), (acts, candidate.acts), (relations, candidate.relations))
    if complete:
        return all(len(offered) == len(owned) and all(a is b for a, b in zip(offered, owned))
                   for offered, owned in projection)
    return all(any(item is record for record in owned)
               for offered, owned in projection for item in offered)


def _plan_with_frame_grants(view, selection, status, frames, acts, relations, render):
    admitted = selection.admitted_owners(view) if selection is not None else ()
    complete = status == "SUPPORTED"
    if not frames and not (complete and any(owner.candidate.frames for owner in admitted)):
        return render(frames)
    if selection is None:
        return _assessment_abstention((AssessmentAdmission("MISSING_SOURCE_SELECTION"),), status)
    if complete and len(admitted) != 1:
        return _assessment_abstention((AssessmentAdmission("UNAUTHORIZED_FRAME_PROJECTION"),), status)
    owners = tuple(owner for owner in admitted
                   if _owns_projection(owner.candidate, frames, acts, relations, complete=complete))
    if selection.projection_owner in owners:
        owner = selection.projection_owner
    elif len(owners) == 1:
        owner = owners[0]
    else:
        return _assessment_abstention((AssessmentAdmission("UNAUTHORIZED_FRAME_PROJECTION"),), status)
    if any(frame.assessment is not None for frame in frames):
        return _assessment_abstention((AssessmentAdmission("ASSESSMENT_PROOF_REQUIRED"),), status)
    basis = ("candidate admission", "exact frame projection")
    grants = tuple(PublicationGrant(owner, frame, selection.origin, basis) for frame in frames)
    reply = render(tuple(grant.frame for grant in grants))
    temporal_paths = tuple(
        f"frames[{frame_index}].temporal[{cue_index}]"
        for frame_index, grant in enumerate(grants)
        for cue_index, cue in enumerate(grant.frame.temporal)
        if ("time" if cue.kind == "REFERENCE_TIME" else "aspect") in reply.basis
        or "event" in reply.basis or "argument_phrase" in reply.basis
    )
    witness = grants[0] if len(grants) == 1 else grants
    projection = grants[0].frame if len(grants) == 1 else frames
    decision = PublicationDecision(status, projection, basis, (), Check.accepted(witness))
    return replace(reply, basis=(*reply.basis, *temporal_paths), _publication=decision)


def plan_resource_partial(view, selection, frames, acts, unknown, claims):
    """Authorize only the checked projection or its verified question span."""
    from .model import SemanticAuthorization

    abstain = Plan("ABSTAIN", "ผมยังยืนยันทางอ่านของข้อความนี้ไม่ได้ครับ")
    if not (len(frames) == len(acts) == len(unknown) == 1 and selection.admitted_owners(view)):
        return abstain
    if claims:
        reply = _conversation_reply(view, frames, acts, (), repaired=False)
        if reply and reply.strategy == "ACKNOWLEDGE_EVENT" and reply.basis == claims:
            authorized = replace(reply, semantic_authorization=SemanticAuthorization("SAFE_PARTIAL_RESPONSE", claims))
            return _plan_with_frame_grants(view, selection, "PARTIAL", frames, acts, (), lambda _: authorized)
    span, = unknown
    reply = _plan_unresolved_fragment(view, (), frames, acts, unknown)
    if reply.strategy == "CLARIFY":
        return replace(reply, semantic_authorization=SemanticAuthorization("CLARIFY_ONLY", question_span=span))
    return abstain


def _plan_independent_event(view, frames, act, *, refined, graph_responses, conversation_foundation):
    if (act.function == "SHARE" and len(frames) == 1
            and frames[0].predicate in ("DO_ACTIVITY", "EAT", "MOVE")
            and frames[0].modality == "ASSERTED"
            and (detail := _reported_clause(view, frames[0]))):
        return Plan("ACKNOWLEDGE_EVENT", "เข้าใจครับ ที่เล่าคือ" + detail, ("actor", "time", "polarity", "event"))
    return _plan_frame_response(view, frames, (act,), (), refined=refined, graph_responses=graph_responses,
                                conversation_foundation=conversation_foundation, repaired=False)


def _plan_unresolved_fragment(view, candidates, frames, acts, unknown):
    if (tuple(act.function for act in acts) == ("REQUEST_ADVICE",) and len(frames) == 1
            and frames[0].scope == "DIRECT" and frames[0].modality == "REQUESTED"
            and frames[0].concept == "ADVISE" and frames[0].object is None
            and candidates and all("NOMINAL_ADVICE" in candidate.rules for candidate in candidates)):
        return _advice_reply(frames[0])
    roles = {ref.role for candidate in candidates for ref in candidate.references if ref.phrase
             and (len(candidate.unknown) <= 1
                  or candidate.unknown[0][0] <= ref.evidence[0].nfc_span[0]
                  and ref.evidence[-1].nfc_span[1] <= candidate.unknown[0][1])}
    question = {
        frozenset({"DESTINATION"}): "ช่วงแรกหมายถึงไปที่ไหนครับ?",
        frozenset({"ORIGIN"}): "ช่วงแรกหมายถึงมาจากที่ไหนครับ?",
        frozenset({"THEME"}): "ช่วงแรกหมายถึงสิ่งไหนครับ?",
    }.get(frozenset(roles))
    unresolved_affect = next((frame for frame in frames if frame.scope == "UNRESOLVED"
                              and frame.predicate == "FEEL"), None)
    if unresolved_affect:
        label = (_AFFECT | _APPETITE).get(unresolved_affect.concept)
        fragment = f"«{label}{degree_label(unresolved_affect.degree)}»" if label else "ความรู้สึก"
        settled = [_reported_clause(view, frame) for frame in frames
                   if frame.scope == "DIRECT" and frame.modality == "ASSERTED"]
        settled = " อีกส่วนที่เข้าใจคือ" + " และ".join(filter(None, settled)) if any(settled) else ""
        return Plan("CLARIFY_PARTIAL_ELABORATION",
                    f"จับได้ว่ามีช่วงที่พูดถึง{fragment}ครับ{settled} "+
                    (question or "ช่วยเล่าเหตุการณ์ช่วงแรกอีกนิดได้ไหมครับ?"),
                    ("scope", "concept", "degree", "unknown"))
    if candidates and all("COUNTED_ENTITY_UNRESOLVED" in candidate.rules for candidate in candidates):
        quantities = {part.quantity for candidate in candidates for ref in candidate.references
                      for part in ref.phrase.parts if part.quantity}
        if len(quantities) == 1:
            (amount, unit), = quantities
            return Plan("CLARIFY_PHRASE_ROLE", f"{amount} {unit} ที่บอก หมายถึงสิ่งไหนครับ?",
                        ("candidate role", "quantity", "unknown"))
    if question:
        return Plan("CLARIFY_PHRASE_ROLE", question, ("candidate role", "unknown"))
    a, b = unknown[0]
    term = view.nfc[a:b]
    if len(term) <= 24 and all("\u0e01" <= char <= "\u0e4f" for char in term):
        return Plan("CLARIFY", f"คำว่า «{term}» ตรงนี้หมายถึงอะไรครับ?")
    return Plan("CLARIFY", "ช่วยอธิบายส่วนที่ขยายความอีกนิดได้ไหมครับ?")


def plan(view, status, candidates, frames, acts, unknown, relations=(), *, spelling=False, refined=False,
         graph_responses=False, conversation_foundation=False, repaired=False, acknowledge_independent=False,
         compose_connectives=False, _selection=None):
    if status == "ABSTAIN" or _selection is not None and search_is_incomplete(_selection.origin):
        return Plan("ABSTAIN", "ข้อความนี้มีทางอ่านมากเกินกว่าจะสรุปได้ ลองแบ่งเป็นช่วงสั้น ๆ ได้ไหมครับ?")
    if status == "UNSUPPORTED":
        return Plan("UNSUPPORTED", "ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?")
    if type(frames) is not tuple or any(type(frame) not in (Frame, AssessedFrame) for frame in frames):
        return _assessment_abstention((AssessmentAdmission("INVALID_FRAME_PROJECTION"),))
    if _selection is None and (frames or candidates) and view_has_analysis_binding(view):
        return _assessment_abstention((AssessmentAdmission("MISSING_SOURCE_SELECTION"),), status)
    admitted = ()
    if _selection is not None:
        if status == "SUPPORTED" and not _selection.owners and any(
                _assessment_proposal(candidate) for candidate in candidates):
            return _assessment_abstention((AssessmentAdmission("MISSING_OWNER"),))
        admitted = _selection.admitted_owners(view)
        if admitted and admitted != _selection.owners:
            _selection = replace(_selection, owners=admitted)
            candidates = tuple(owner.candidate for owner in admitted)
        if any(candidate.graph_inferences for candidate in candidates):
            if not admitted:
                return _assessment_abstention((AssessmentAdmission("CANDIDATE_NOT_ADMITTED"),))
            candidates = tuple(owner.candidate for owner in admitted)
    elif status == "SUPPORTED" and any(candidate.graph_inferences for candidate in candidates):
        return _assessment_abstention((AssessmentAdmission("CANDIDATE_NOT_ADMITTED"),))
    if status == "SUPPORTED":
        if _selection is not None:
            if response := _plan_supported_assessments(view, _selection, frames, acts, relations,
                                                       acknowledge_independent=acknowledge_independent,
                                                       compose_connectives=compose_connectives):
                return response
        elif len(frames) == 1 and (slots := assessment_shape(frames[0])):
            # Frozen S1 uses a neutral view for typed previews. No source authority is attached.
            frame = frames[0]
            return Plan(_assessment_strategy(frame), "เข้าใจครับ " + assessment_preview(frame),
                        assessment_paths(frame, slots))
        elif (len(frames) == 1 and (frame := frames[0]).predicate == "ATTRIBUTE" and frame.concept == "ROLE"
              and frame.scope == "DIRECT" and frame.modality == "ASSERTED" and frame.object
              and frame.event is None and frame.argument_phrase is None):
            # Bare role statements are part of the Frozen typed preview too.
            return _entity_reply(frame, "STATE", refined=refined)
    if status == "PARTIAL":
        if (type(unknown) is not tuple or not unknown
                or not all(is_nonempty_span(span) and span[1] <= len(view.nfc) for span in unknown)):
            return _assessment_abstention((AssessmentAdmission("INVALID_PARTIAL_PROJECTION"),))
        selected = tuple(owner.candidate for owner in _selection.owners) if _selection is not None else candidates
        has_assessments = (any(frame.assessment is not None for frame in frames)
                           or any(frame.assessment is not None
                                  for candidate in selected or candidates for frame in candidate.frames))
        if has_assessments:
            return _plan_independent_assessment(view, _selection, independent_readings(selected),
                                                frames, acts, relations, unknown)
        event_candidates = tuple(owner.candidate for owner in admitted) if _selection is not None else candidates
        readings = independent_readings(event_candidates)
        if readings:
            first = readings[0]
            if _selection is None and partial_acquisition_focus(first.candidate):
                # The detached R35 preview exposes typed quantity data without
                # asserting that the acquisition happened.
                frame, = first.frames
                amount, unit = frame.quantity
                return Plan("ACKNOWLEDGE_QUANTITY", f"ข้อมูลจากกรอบความหมาย «{frame.object} {amount} {unit}»",
                            ("object", "quantity", "independent clause"))
            focus = _selection
            if focus is not None:
                owner = next(owner for owner in admitted if owner.candidate is first.candidate)
                focus = replace(focus, projection_owner=owner)
            response = _plan_with_frame_grants(
                view, focus, status, first.frames, (first.act,), (first.boundary,),
                lambda owned: _plan_independent_event(view, owned, first.act, refined=refined,
                                                     graph_responses=graph_responses,
                                                     conversation_foundation=conversation_foundation),
            )
            return response if response._assessments else replace(response, basis=(*response.basis, "independent clause"))
        return _plan_with_frame_grants(
            view, _selection, status, frames, acts, relations,
            lambda owned: _plan_unresolved_fragment(view, event_candidates, owned, acts, unknown),
        )
    if status == "AMBIGUOUS":
        if spelling:
            return Plan("CLARIFY", "คำบางช่วงอ่านได้หลายแบบครับ ช่วยพิมพ์ช่วงนั้นอีกครั้งได้ไหมครับ?")
        if _selection is not None and len(_selection.owners) > 1 and not frames:
            admissions = tuple(admit_assessment(view, _selection, AssessmentProposal(
                owner, frame, owner.candidate.acts, owner.candidate.relations,
            )) for owner in _selection.owners for frame in owner.candidate.frames if frame.assessment is not None)
            if any(admission.proof is None for admission in admissions):
                return _assessment_abstention(admissions)
            if (acknowledge_independent or compose_connectives) and (reply := _plan_ambiguous_independent(
                    view, _selection, admissions, acknowledge_independent, compose_connectives)):
                return reply
            if admissions:
                return Plan("CLARIFY_PHRASE", "ข้อความนี้อ่านได้หลายแบบครับ ช่วยขยายความส่วนที่กำลังประเมินได้ไหมครับ?",
                            _assessments=admissions)
        viable = tuple(owner.candidate for owner in admitted) if _selection is not None else candidates
        meanings = {frame.predicate for candidate in candidates for frame in candidate.frames}
        if _participant_only_ambiguity(viable):
            return Plan("CLARIFY_REFERENT", "หมายถึงผมหรือคนอื่นที่คุณพูดถึงครับ?", ("competing actors",))
        if {"SKILL", "PERMISSION"} <= meanings:
            return Plan("CLARIFY_PERMISSION", "กำลังถามว่าทำได้หรือเปล่า หรือขออนุญาตทำครับ?",
                        ("candidate predicates",))
        if refined and (clarification := _sense_question(candidates)):
            return clarification
        if (any(ref.phrase for candidate in candidates for ref in candidate.references)
                or any(frame.argument_phrase and frame.argument_phrase.parts
                       for candidate in candidates for frame in candidate.frames)):
            return Plan("CLARIFY_PHRASE", "วลีนี้อ่านได้หลายแบบครับ ช่วยขยายความว่าสิ่งที่กล่าวถึงคืออะไร?",
                        ("competing argument phrases",))
        if any(candidate.graph_inferences for candidate in candidates):
            return Plan("CLARIFY_GRAPH_SENSE", "คำที่ใช้ตรงนี้มีได้หลายความหมายครับ ช่วยขยายความอีกนิดได้ไหมครับ?",
                        ("competing graph-backed senses",))
        if any(frame.event is not None for candidate in candidates for frame in candidate.frames):
            return Plan("CLARIFY_EVENT", "ข้อความนี้อ่านเป็นกิจกรรมได้หลายแบบครับ ช่วยขยายความอีกนิดได้ไหมครับ?",
                        ("competing event readings",))
        ack = "เข้าใจครับ " if any(act.function == "ACKNOWLEDGE" for act in acts) else ""
        if any(frame.predicate == "MEET" for candidate in candidates for frame in candidate.frames):
            return Plan("CLARIFY", ack + "หมายถึงบอกลา หรือคุยเรื่องนัดพบครับ?")
        intents = {tuple(act.function for act in candidate.acts if act.function != "ACKNOWLEDGE")
                   for candidate in viable}
        if intents == {("STOP_TOPIC",), ("CLOSE",)}:
            return Plan("CLARIFY", ack + "อยากหยุดเรื่องนี้ หรือจะจบบทสนทนาครับ?")
        return Plan("CLARIFY", ack + "ข้อความนี้อ่านได้หลายแบบครับ ช่วยขยายความอีกนิดได้ไหมครับ?")

    invocation = owner_invocation(admitted[0]) if len(admitted) == 1 else None
    everyday = invocation is not None and bool(invocation.snapshot.lexical_class("COMPANION_MARKER"))
    return _plan_with_frame_grants(
        view, _selection, status, frames, acts, relations,
        lambda owned: (_everyday_plan(view, owned, acts) if everyday else None)
        or _plan_frame_response(view, owned, acts, relations, refined=refined,
                                graph_responses=graph_responses,
                                conversation_foundation=conversation_foundation, repaired=repaired),
    )


def _everyday_plan(view, frames, acts):
    if len(frames) != 1 or len(acts) != 1:
        return None
    frame, = frames
    act, = acts
    if frame.scope != "DIRECT":
        return None
    basis = ("acts", "predicate", "actor", "time", "aspect", "polarity", "modality")
    availability = None
    situated = isinstance(frame.event, SituatedEvent)
    if frame.predicate == "PREFER":
        if not (act.function == "STATE" and frame.actor in (None, "SPEAKER")
                and frame.polarity == "POSITIVE" and frame.modality == "PREFERRED"
                and (situated or frame.concept in _THEME_ACTIVITIES)):
            return _entity_reply(frame, act.function, refined=True) if situated else None
        strategy, goal = "ACKNOWLEDGE_PREFERENCE", "RESPOND_TO_PREFERENCE"
        basis = (*basis, "concept", "object")
    elif situated:
        basis = (*basis, "concept", "event.attachments", "negates", "direction")
        if act.function == "CONFIRM":
            strategy, goal, availability = "CONFIRM_LIMIT", "CONFIRM_EVENT", "UNAVAILABLE"
        elif act.function == "REQUEST_INFO":
            strategy, goal, availability = "CLARIFY_EVENT_ROLE", "CLARIFY_EVENT_ROLE", "UNAVAILABLE"
            basis = (*basis, "requested_roles")
        elif act.function != "SHARE":
            return None
        elif (frame.actor in (None, "SPEAKER") and frame.concept in ("OUTING", "WALK")
              and frame.polarity == "POSITIVE" and frame.time != "PAST" and frame.aspect is None
              and (frame.modality in ("DESIRED", "INTENDED")
                   or frame.modality == "ASSERTED" and frame.time == "FUTURE")):
            strategy, goal = "WELL_WISH", "RESPOND_TO_SHARED_PLAN"
        elif frame.polarity == "NEGATIVE" or frame.modality in ("POSSIBLE", "OBLIGATED"):
            strategy, goal = "ACKNOWLEDGE_SCOPED", "ACKNOWLEDGE_SCOPED_EVENT"
        else:
            strategy, goal = "RESPOND_TO_SHARING", "RESPOND_TO_SHARED_EVENT"
    else:
        return None
    return Plan(strategy, everyday_response(view, frame, strategy), basis, goal, availability)


def _help_reply(frame, functions):
    if frame.predicate != "DO_ACTIVITY" or frame.concept != "HELP":
        return None
    recipient = help_participant(frame.recipient_label)
    if not (recipient and help_participant(frame.actor)):
        return None
    roles = ("acts", "actor", "recipient_label")
    if functions == {"REQUEST_ACTION"}:
        recipient = "" if frame.recipient_label == "SPEAKER" else recipient
        return Plan("CLARIFY_REQUEST_THEME", f"อยากให้ผมช่วย{recipient}เรื่องอะไรครับ?",
                    (*roles, "modality", "requested_role"), "REQUEST_ACTION", "NEEDS_TOPIC")
    if functions == {"OFFER_ACTION"}:
        return Plan("ACKNOWLEDGE_HELP_OFFER", "ขอบคุณที่เสนอจะช่วยผมครับ",
                    (*roles, "modality"), "ACKNOWLEDGE_OFFER", "NOT_REQUIRED")
    if functions == {"CONFIRM"} and frame.actor == "ADDRESSEE" and frame.ability and frame.polarity == "POSITIVE":
        return Plan("CLARIFY_HELP_CAPABILITY", f"ขอทราบเรื่องที่ถามก่อนครับ จะได้บอกว่าผมช่วย{recipient}ได้แค่ไหน",
                    (*roles, "ability", "modality"), "CONFIRM_CAPABILITY", "NEEDS_TOPIC")
    basis = (*roles, "polarity", "negates", "modality", "embedded_modality")
    if functions == {"CONFIRM"}:
        return Plan("HELP_CONFIRM_LIMIT", f"ผมยังยืนยันไม่ได้ครับว่า{help_event_clause(frame)}หรือไม่",
                    basis, "CONFIRM_CAPABILITY" if frame.ability else "CONFIRM_EVENT", "UNAVAILABLE")
    if functions == {"SHARE"}:
        return Plan("ACKNOWLEDGE_HELP_EVENT", f"เข้าใจครับ ที่คุณบอกคือ{help_event_clause(frame)}",
                    basis, "ACKNOWLEDGE_REPORTED_EVENT", "NOT_REQUIRED")
    return None


def plan_clarification_answer(interpretation):
    if interpretation == "MEET":
        return Plan("ACKNOWLEDGE_EVENT", "เข้าใจครับ กำลังคุยเรื่องการนัดพบ", ("published choice",))
    if interpretation == "STOP_TOPIC":
        return Plan("STOP_TOPIC", "ได้ครับ พักเรื่องนี้ไว้ก่อน", ("published choice",))
    return Plan("CLOSE", "แล้วเจอกันนะครับ", ("published choice",))


def plan_adjacent_description(referent, description):
    degree = {"HIGH": "มาก", "EXTREME": "มากทีเดียว", "LOW": "นิดหน่อย"}.get(description.degree, "")
    return Plan("ACKNOWLEDGE_DESCRIPTION", f"{referent.object}{description.concept}{degree}เลยสินะครับ",
                ("owned antecedent", "description", "degree"))


def _plan_frame_response(view, frames, acts, relations, *, refined, graph_responses, conversation_foundation, repaired):
    functions = {act.function for act in acts}
    if len(frames) == 1 and frames[0].predicate == "TIME_STATE":
        frame, = frames
        label = frame.object + ("แล้ว" if frame.aspect == "COMPLETED" else "")
        return Plan("ACKNOWLEDGE_TIME_STATE", f"{label}นะครับ คุยต่อทีหลังก็ได้ครับ",
                    ("object", "time", "aspect"))
    if len(frames) == 1 and frames[0].predicate == "DESCRIPTION":
        return Plan("CLARIFY_DESCRIPTION", f"หมายถึงอะไรที่{frames[0].concept}ครับ?", ("concept", "referent"))
    if len(frames) == 1 and frames[0].predicate == "DIALOGUE_CHOICE":
        return Plan("CLARIFY_CHOICE_CONTEXT", "หมายถึงเรื่องที่กำลังคุยกันอยู่เรื่องไหนครับ?", ("choice",))
    if functions in ({"GREET"}, {"SOCIAL_OPEN"}):
        return Plan("GREET", "สวัสดีครับ")
    if functions == {"UNRESOLVED_ASSESSMENT"}:
        return Plan("CLARIFY_ASSESSMENT", "กำลังพูดถึงเรื่องไหนครับ?", ("acts",))
    if len(frames) == 1 and frames[0].predicate == "REMAIN":
        return Plan("QUANTITY_STATUS_LIMIT", f"ผมยังไม่มีข้อมูลว่าเหลือ{frames[0].object}เท่าไหร่ครับ",
                    ("actor", "object", "requested_role"), "REQUEST_INFO", "UNAVAILABLE")
    if functions == {"GET_ATTENTION"}:
        return Plan("ACKNOWLEDGE_ATTENTION", "ครับ มีอะไรให้ช่วยไหมครับ?", ("acts",))
    if functions == {"THANK"}:
        return Plan("THANK_ACK", "ยินดีครับ", ("acts",))
    if functions == {"DECLINE"}:
        return Plan("ACKNOWLEDGE_DECLINE", "ได้ครับ ไว้ค่อยว่ากันครับ", ("acts",), "RESPECT_DECLINE")
    if "CLOSE" in functions:
        text = "เข้าใจครับ แล้วเจอกันนะครับ" if "ACKNOWLEDGE" in functions else "แล้วเจอกันนะครับ"
        return Plan("CLOSE", text)
    if "STOP_TOPIC" in functions:
        return Plan("STOP_TOPIC", "ได้ครับ พักเรื่องนี้ไว้ก่อน")
    if frames and (frames[0].predicate == "REPORT"
                   or any(frame.scope in ("QUOTED", "HYPOTHETICAL") for frame in frames)):
        return Plan("ACKNOWLEDGE_SCOPED", "เข้าใจครับ ข้อความนี้เล่าหรือยกสถานการณ์มาให้คุยกัน")
    if functions == {"EXPRESS_UNRESOLVED"}:
        return Plan("CLARIFY_EXPRESSION", "อยากให้ช่วยเรื่องอะไรครับ?", ("unresolved expression",))
    if len(frames) == 1:
        frame, = frames
        if reply := _help_reply(frame, functions):
            return reply
        if (functions == {"REQUEST_ACTION"} and frame.predicate == "DO_ACTIVITY"
                and frame.modality == "REQUESTED" and frame.requested_roles == ("THEME",)):
            recipient = {"SPEAKER": "ให้คุณ", "ADDRESSEE": "", "THIRD_PARTY": "ให้คนที่พูดถึง"}.get(
                frame.recipient_label, "")
            action = _ACTIVITY.get(frame.concept, "ทำ")
            return Plan("CLARIFY_REQUEST_THEME", f"อยากให้ผม{action}อะไร{recipient}ครับ?",
                        ("modality", "requested_roles", "recipient_label"))
        if (frame.predicate in ("POSSESS", "ACQUIRE") and frame.quantity
                and frame.polarity == "POSITIVE" and frame.modality == "ASSERTED"
                and (detail := _reported_clause(view, frame))):
            return Plan("ACKNOWLEDGE_QUANTITY", f"เข้าใจครับ ที่เล่าคือ{detail}",
                        ("actor", "time", "predicate", "object", "quantity"))
    if (len(frames) == 1 and frames[0].predicate == "MOVE" and frames[0].aspect in ("PRIOR", "COMPLETED")
            and functions == {"SHARE"} and (detail := _reported_clause(view, frames[0]))):
        return Plan("ACKNOWLEDGE_EVENT", "เข้าใจครับ ที่เล่าคือ" + detail,
                    ("actor", "time", "aspect", "object"))
    if (len(frames) == 1 and frames[0].predicate in ("DO_ACTIVITY", "EAT") and frames[0].argument_phrase
            and frames[0].argument_phrase.parts and functions == {"SHARE"}
            and (detail := _reported_clause(view, frames[0]))):
        return Plan("ACKNOWLEDGE_EVENT", "เข้าใจครับ ที่เล่าคือ" + detail,
                    ("actor", "event", "argument_phrase"))
    if len(frames) == 1 and frames[0].predicate == "EVALUATION":
        if functions == {"CONFIRM"}:
            return Plan("CONFIRM_LIMIT", "ผมยังยืนยันเรื่องนั้นจากข้อความนี้ไม่ได้ครับ", ("predicate", "modality"),
                        "CONFIRM_EVALUATION", "UNAVAILABLE")
        return Plan("ACKNOWLEDGE_EVALUATION", "เข้าใจครับว่าคุณกำลังบอกมุมมองของคุณ",
                    ("predicate", "actor", "polarity"), "ACKNOWLEDGE_REPORTED_EVALUATION")
    if len(frames) == 1 and frames[0].event is not None:
        frame, = frames
        if functions == {"SHARE"}:
            return Plan("ACKNOWLEDGE_EVENT", "เข้าใจครับ ที่เล่าคือ" + composed_event_clause(view, frame),
                        ("actor", "time", "object", "direction", "event"), "ACKNOWLEDGE_REPORTED_EVENT")
        if functions == {"CONFIRM"}:
            return Plan("CONFIRM_LIMIT", "ผมยังยืนยันไม่ได้ครับว่า" + composed_event_clause(view, frame) + "หรือไม่",
                        ("actor", "time", "object", "direction", "event"), "CONFIRM_EVENT", "UNAVAILABLE")
        if functions == {"REQUEST_INFO"} and frame.requested_roles == ("ACTOR",):
            return Plan("REPORT_LIMIT", "ผมยังระบุไม่ได้ว่าใคร" + composed_event_clause(view, frame) + "ครับ",
                        ("requested_roles", "event"), "IDENTIFY_ACTOR", "UNAVAILABLE")
    if conversation_foundation and (reply := _conversation_reply(view, frames, acts, relations, repaired=repaired)):
        return reply
    if "OFFER_CHOICE" in functions:
        choices = [frame.object for frame in frames if frame.predicate == "CHOICE"]
        return Plan("CLARIFY_CHOICE", f"มีตัวเลือก{'กับ'.join(choices)}ครับ ให้ช่วยเปรียบเทียบด้านไหน?",
                    ("acts", "object", "relations"))
    if "REQUEST_ALTERNATIVE" in functions:
        if graph_responses:
            first, second = frames
            choices = f"{first.object}หรือ{second.object}"
            if first.actor == "ADDRESSEE" and first.concept in ("EAT", "DRINK"):
                verb = _ACTIVITY[first.concept]
                return Plan("ALTERNATIVE_CAPABILITY_LIMIT",
                            f"ผมเป็นโปรแกรม จึงไม่ได้{verb}ทั้ง{first.object}และ{second.object}ครับ",
                            ("actor", "concept", "object", "relations"))
            return Plan("ALTERNATIVE_LIMIT", f"ผมยังยืนยันไม่ได้ว่าเป็น{choices}ครับ",
                        ("object", "relations", "modality"))
        return Plan("CLARIFY_CHOICE", "ต้องการให้ช่วยพิจารณาตัวเลือกด้านไหนครับ?", ("acts", "relations"))
    if len(frames) == 1:
        function = acts[0].function if len(acts) == 1 else next(
            (act.function for act in acts if act.function != "ACKNOWLEDGE"), "STATE")
        if reply := _entity_reply(frames[0], function, refined=refined):
            return reply
    if len(frames) > 1:
        return _compose(view, frames, acts, relations)
    if "CONFIRM" in functions:
        if len(frames) == 1:
            frame = frames[0]
            if (refined and frame.scope == "DIRECT" and frame.actor == "ADDRESSEE"
                    and frame.concept in ("EAT", "DRINK") and frame.embedded_modality is None):
                return _activity_question(view, frame)
            if (conversation_foundation and frame.scope == "DIRECT" and frame.modality == "QUESTIONED"
                    and frame.predicate in ("DO_ACTIVITY", "EAT") and frame.argument_phrase
                    and frame.argument_phrase.parts):
                message = event_message(view, frame, _activity_label(frame))
                message = replace(message, modality=frame.embedded_modality or "ASSERTED")
                if frame.actor == "ADDRESSEE":
                    message = replace(message, actor="ผม")
                detail = event_clause(message)
                return Plan("CONFIRM_LIMIT", f"ผมยังยืนยันไม่ได้ว่า{detail}หรือไม่ครับ",
                            ("acts", "scope", "actor", "time", "aspect", "direction", "polarity", "negates",
                             "embedded_modality", "argument_phrase"), "CONFIRM_EVENT", "UNAVAILABLE")
            label = _AFFECT.get(frame.concept, _activity_label(frame))
            return Plan("CONFIRM_LIMIT", f"ผมยังยืนยันเรื่อง{label}จากข้อความนี้ไม่ได้ครับ",
                        ("acts", "concept", "object"))
        return Plan("CLARIFY", "อยากให้ยืนยันเรื่องไหนครับ?", ("acts",))
    if "ACKNOWLEDGE" in functions and not frames:
        return Plan("ACKNOWLEDGE", "เข้าใจแล้วครับ")
    if not frames:
        return Plan("ACKNOWLEDGE", "เข้าใจครับ")
    frame = frames[0]
    if "REQUEST_ADVICE" in functions:
        if frame.predicate == "EAT":
            return Plan("SUGGEST", "ถ้าอยากได้เมนูง่าย ๆ ลองข้าวต้ม หรือข้าวไข่เจียวก็ได้ครับ")
        if frame.concept == "DO":
            return Plan("SUGGEST", "ถ้าอยากพักสักครู่ ลองเดินเล่นหรือฟังเพลงที่ชอบได้ครับ")
        return Plan("CLARIFY", "อยากได้คำแนะนำตรงไหนของกิจกรรมนี้ครับ?")
    if "REQUEST_INFO" in functions:
        return _activity_question(view, frame)

    if frame.predicate == "FEEL":
        if frame.polarity == "NEGATIVE" or frame.modality != "ASSERTED" or frame.time == "FUTURE":
            return Plan("ACKNOWLEDGE_SCOPED", "เข้าใจครับ ขอบคุณที่เล่าให้ฟัง")
        affect = _AFFECT.get(frame.concept)
        if affect is None:
            return Plan("ACKNOWLEDGE", "เข้าใจครับ ขอบคุณที่เล่าเรื่องนี้ให้ฟัง", ("predicate", "concept"))
        strength = {"EXTREME": "มากทีเดียว", "HIGH": "มาก", "LOW": "นิดหน่อย"}.get(frame.degree, "")
        if frame.actor in ("ADDRESSEE", "THIRD_PARTY"):
            return Plan("ACKNOWLEDGE", "เข้าใจครับ ขอบคุณที่เล่าเรื่องนี้ให้ฟัง")
        basis = ("actor", "concept", "degree", "polarity", "modality", "time")
        if frame.concept == "TIREDNESS":
            return Plan("ACKNOWLEDGE_AFFECT", f"ฟังดูเหนื่อย{strength}นะครับ พักสักหน่อยก็ได้นะ", basis)
        return Plan("ACKNOWLEDGE_AFFECT", f"ได้ยินว่ารู้สึก{affect}{strength}นะครับ ถ้าอยากเล่าต่อ ผมพร้อมฟัง", basis)
    if frame.predicate == "MEET":
        if any(rel.qualifier == "DEFERRED" for rel in relations):
            return Plan("ACKNOWLEDGE_EVENT", "เข้าใจครับ ไว้ค่อยคุยเรื่องเจอกันอีกที")
        return Plan("ACKNOWLEDGE_EVENT", "เข้าใจครับ กำลังคุยเรื่องการนัดพบ")
    if frame.predicate == "OUTCOME":
        return Plan("CLARIFY_OUTCOME", "หมายถึงเรื่องไหนที่ผ่านแล้วครับ?")
    label = _activity_label(frame)
    if frame.modality in _MODAL_PREFIX:
        return _modal_activity(frame, label)
    if frame.time == "FUTURE":
        detail = f"ยังไม่ได้{label}" if frame.polarity == "NEGATIVE" else label
        return Plan("ACKNOWLEDGE_SCOPED", f"เข้าใจครับ เรื่อง{detail}ที่พูดถึงเป็นเรื่องในอนาคต",
                    ("concept", "object", "time", "polarity"))
    if frame.polarity == "NEGATIVE":
        return Plan("ACKNOWLEDGE_EVENT", f"เข้าใจครับ เรื่องที่ยังไม่ได้{label}" if frame.aspect == "NOT_YET"
                    else f"เข้าใจครับ เรื่องที่ไม่ได้{label}")
    if frame.aspect == "PRIOR":
        return Plan("ACKNOWLEDGE_EVENT", f"อ๋อ {label}มานี่เองครับ", ("concept", "object", "aspect"))
    if frame.aspect == "ONGOING":
        return Plan("ACKNOWLEDGE_EVENT", f"เข้าใจครับ ที่เล่าคือกำลัง{label}อยู่",
                    ("concept", "object", "aspect", "modality", "polarity"))
    return Plan("ACKNOWLEDGE_EVENT", f"เข้าใจครับ เรื่อง{label}ที่เล่า")


def _frame_for(frames, act):
    start, end = act.span
    return next((frame for frame in frames if frame.evidence and start <= frame.evidence[0].nfc_span[0] < end), None)


def _compose(view, frames, acts, relations):
    for question in acts:
        if question.function not in ("REQUEST_INFO", "REQUEST_ADVICE", "REQUEST_PERMISSION", "CONFIRM"):
            continue
        asked = _frame_for(frames, question)
        if not asked:
            continue
        reply = _plan_frame_response(view, (asked,), (question,), (), refined=False, graph_responses=False,
                                     conversation_foundation=False, repaired=False)
        previous = next((frame for frame in frames if frame is not asked and frame.predicate == "FEEL" and frame.concept in _AFFECT
                         and frame.polarity == "POSITIVE" and frame.modality == "ASSERTED"
                         and frame.actor in (None, "SPEAKER") and frame.time != "FUTURE"), None)
        context = tuple(_reported_clause(view, frame) for frame in frames if frame is not asked
                        and frame.scope == "DIRECT" and frame.modality == "ASSERTED")
        if previous:
            ack = f"ฟังดูเหมือนรู้สึก{_AFFECT[previous.concept]}นะครับ"
        elif any(context):
            ack = "รับทราบเรื่องที่เล่าครับ ที่บอกคือ" + " และ".join(filter(None, context))
        else:
            ack = "ขอบคุณที่เล่าให้ฟังครับ"
        return replace(reply, strategy="ACKNOWLEDGE_AND_RESPOND", text=f"{ack} {reply.text}",
                       basis=(*reply.basis, "relations"))
    comparisons = [rel for rel in relations if rel.kind == "COMPARISON"]
    if comparisons:
        words = {"LESS_THAN": "น้อยกว่าช่วงที่อ้างถึง", "EQUAL": "พอ ๆ กับช่วงที่อ้างถึง",
                 "GREATER_THAN": "มากกว่าช่วงที่อ้างถึง"}
        by_source = {rel.source: rel.qualifier for rel in comparisons}
        fragments = []
        for i, act in enumerate(acts):
            frame = _frame_for(frames, act)
            if i in by_source and frame and frame.concept in _AFFECT:
                fragments.append(_AFFECT[frame.concept] + words[by_source[i]])
            elif frame and frame.concept in _ACTIVITY:
                fragments.append("เรื่อง" + _ACTIVITY[frame.concept])
        return Plan("ACKNOWLEDGE_COMPARISON", "เข้าใจครับ ที่เล่าคือ" + " และ".join(fragments))
    positive_affects = [f for f in frames if f.predicate == "FEEL" and f.concept in _AFFECT and f.polarity == "POSITIVE"
                        and f.modality == "ASSERTED" and f.actor in (None, "SPEAKER") and f.time != "FUTURE"]
    kinds = {rel.kind for rel in relations}
    if "CONTRAST" in kinds and len(positive_affects) == 2:
        first, second = (_AFFECT[f.concept] for f in positive_affects)
        return Plan("ACKNOWLEDGE_CONTRAST", f"ฟังดูทั้ง{first}และ{second}เลยนะครับ")
    if "CORRECTION" in kinds and positive_affects:
        return Plan("ACKNOWLEDGE_CORRECTION", f"เข้าใจแล้วครับ ประเด็นคือรู้สึก{_AFFECT[positive_affects[-1].concept]}")
    if response := _report_chain(view, frames, acts, relations):
        return response
    return Plan("ACKNOWLEDGE_COMPOSITE", "เข้าใจครับ ขอบคุณที่เล่าทั้งสองส่วนให้ฟัง")


def _report_chain(view, frames, acts, relations):
    if (len(frames) != len(acts) or len(relations) != len(acts) - 1
            or any(act.function not in ("STATE", "SHARE") for act in acts)):
        return None
    ordered = tuple(_frame_for(frames, act) for act in acts)
    if not all(ordered) or len(set(ordered)) != len(ordered):
        return None
    if ordered[0].scope != "DIRECT" or not (first := _reported_clause(view, ordered[0])):
        return None
    following = []
    for index, relation in enumerate(relations):
        frame = ordered[index + 1]
        kind = relation.kind
        endpoints = (index + 1, index) if kind == "CAUSE" else (index, index + 1)
        if (relation.source, relation.target) != endpoints:
            return None
        if kind == "PURPOSE":
            if (frame.scope, frame.modality, relation.qualifier) != ("PURPOSE", "INTENDED", "SHARED_ACTOR"):
                return None
        elif frame.scope != "DIRECT" or kind not in ("COORDINATION", "CONTRAST", "TEMPORAL", "CAUSE", "ELABORATION"):
            return None
        if kind == "ELABORATION" and (frame.predicate != "FEEL" or frame.actor):
            kind = "COORDINATION"
        if kind == "CONTRAST" and relation.qualifier == "SHARED_ACTOR" and frame.concept == "ROLE":
            fragment = "เป็น" + frame.object
        else:
            fragment = _reported_clause(view, frame)
        if not fragment:
            return None
        following.append((kind, fragment))
    label = "ACKNOWLEDGE_ELABORATION" if len(relations) == 1 and relations[0].kind == "ELABORATION" else "ACKNOWLEDGE_COMPOSITE"
    temporal_paths = tuple(f"relations[{index}].evidence" for index, relation in enumerate(relations)
                           if relation.kind == "TEMPORAL")
    return Plan(label, "เข้าใจครับ ที่เล่าคือ" + linked_clauses(first, following),
                ("actor", "time", "aspect", "polarity", "modality", "degree", "quantity", "relations", *temporal_paths))


_PROJECT_LABELS = {"PROJECT_PLAN": "แผน", "PROJECT_EVENT": "เหตุการณ์", "METHOD": "วิธีทำ",
                   "GOAL": "เป้าหมาย", "OPINION": "ความเห็น", "DECISION": "ข้อสรุป", "QUESTION": "คำถาม"}


def _project_summary(reading, facts):
    prefixes = {"GOAL": "เป้าหมายคือ", "DECISION": "ข้อสรุปคือ", "QUESTION": "คำถามที่ยังเปิดคือ",
                "METHOD": "ใช้ ", "INTENT": "อยากให้", "OPINION": "มองว่า",
                "PROJECT_PLAN": "วางแผนไว้ว่า", "PROJECT_EVENT": "เล่าว่า"}
    grouped = {}
    for fact in facts:
        if fact.key.predicate in prefixes:
            grouped.setdefault(fact.key.predicate, []).append(fact.value.label)
    clauses = [prefixes[predicate] + " และ".join(labels) for predicate, labels in grouped.items()]
    if not clauses:
        return f"คุณบอกว่ากำลังทำโครงการ{reading.label}ครับ ยังไม่ได้เล่ารายละเอียดเพิ่ม"
    return f"โครงการ {reading.label} คุณบอกว่า" + " และ".join(clauses) + "ครับ"


def plan_memory(reading, status, facts, computed_value, antecedent, *, choices=()):
    """Plan from a checked binding or admission outcome, without access to the Store."""
    from .memory_language import pending_tag, value_text
    from .structured_memory import PROJECT_SLOTS

    op, predicate = reading.op, reading.predicate
    basis = (status, f"{op}:{predicate}",
             *(f"{fact.origin.turn_id}:r{fact.revision}:{fact.key.entity}" for fact in facts))
    if reading.reason:
        basis += (reading.reason,)
    if antecedent:
        basis += ("antecedent:" + antecedent,)
        if reading.reference:
            basis += ("reference:" + reading.reference,)
    source = facts[0].origin.turn_id if len(facts) == 1 else None

    if status == "TOPIC":
        text = f"กลับมาเรื่อง{reading.label}แล้ว อยากคุยส่วนไหนต่อครับ?"
        return Plan("MEMORY_TOPIC", text, basis, answer_source=source), None
    if status == "SUMMARY":
        return Plan("MEMORY_SUMMARY", _project_summary(reading, facts), basis), None
    if status == "HISTORICAL":
        slot = _PROJECT_LABELS[predicate]
        text = f"{slot}ก่อนแก้คือ{value_text(facts[0].value)}ครับ"
        return Plan("MEMORY_HISTORY", text, basis, answer_source=source), None
    if predicate in PROJECT_SLOTS and status in ("UNRESOLVED", "AMBIGUOUS"):
        tag = None
        if reading.reference == "UNSPECIFIED":
            text = "อยากถามต่อเรื่องไหนหรือส่วนไหนครับ?"
        elif choices:
            text = "หมายถึงโครงการ" + " หรือ ".join(choices) + "ครับ?"
        else:
            text = "หมายถึงโครงการไหนครับ?"
        if op in ("READ", "TOPIC", "SUMMARY") and reading.reference != "UNSPECIFIED":
            tag = f"pilot-topic-{op}-{predicate}-{'PAST' if reading.historical else 'ACTIVE'}"
        return Plan("CLARIFY_MEMORY_REFERENT", text, basis), tag
    if predicate in PROJECT_SLOTS and status == "UNKNOWN":
        if reading.historical:
            text = "ยังไม่มีรายละเอียดก่อนแก้ที่เรียกดูได้ครับ"
        elif op in ("TOPIC", "SUMMARY"):
            text = f"ในแชตนี้ยังไม่มีข้อมูลโครงการ{reading.label}ครับ"
        else:
            slot = _PROJECT_LABELS.get(predicate, "เรื่องนี้")
            text = f"คุณยังไม่ได้บอก{slot}ของโครงการนี้ครับ"
        return Plan("MEMORY_READ", text, basis), None
    if op in ("READ", "TOPIC"):
        if status in ("UNRESOLVED", "AMBIGUOUS"):
            if predicate in ("QUANTITY", "ATTRIBUTE"):
                return Plan("CLARIFY_MEMORY_REFERENT", "หมายถึงชิ้นไหนครับ?", basis), pending_tag(reading)
            if predicate == "GOAL":
                return Plan("CLARIFY_MEMORY_REFERENT", "หมายถึงโครงการไหนครับ?", basis), None
            return Plan("CLARIFY_MEMORY_REFERENT", "หมายถึงเรื่องไหนที่ฝากจำไว้ครับ?", basis), None
        if status == "UNKNOWN":
            return Plan("MEMORY_READ", "ในแชตนี้ยังไม่มีข้อมูลที่คุณฝากให้จำครับ", basis), None
        value = facts[0].value
        text = value_text(value)
        if predicate == "PREFERENCE":
            text = ("ไม่ชอบ" if value.polarity == "NEGATIVE" else "ชอบ") + value.object
        elif predicate == "ROLE":
            text = "เป็น" + value.object
        elif predicate == "EVENT" and value.object:
            text = value.object
        if status == "OPEN":
            text = f"คำถามที่ฝากไว้คือ «{text}» ครับ"
        elif predicate == "ATTRIBUTE":
            text = f"{facts[0].subject or 'ชิ้นนั้น'}{text}ครับ"
        elif predicate == "QUANTITY":
            text = f"{facts[0].subject or 'ที่ฝากให้จำ'}มี {text}ครับ"
        elif predicate == "PLAN":
            modal = "ตั้งใจจะ" if value.polarity == "POSITIVE" else "ตั้งใจว่าจะไม่"
            text = f"คุณบอกไว้ว่า{modal}{text}{value.temporal_label or ''}ครับ"
        elif predicate in ("PREFERENCE", "ROLE"):
            text = "คุณบอกไว้ว่า" + text + "ครับ"
        elif predicate == "PROJECT_EVENT":
            text = "คุณเล่าไว้ว่า" + text + "ครับ"
        elif predicate in _PROJECT_LABELS:
            text = f"{_PROJECT_LABELS[predicate]}ที่บอกไว้คือ{text}ครับ"
        else:
            text = f"ที่ฝากให้จำไว้คือ {text}ครับ"
        return Plan("MEMORY_READ", text, basis, answer_availability=status, answer_source=source), None
    if op == "SIMULATE":
        text = ("ถ้าหักจากจำนวนที่จำไว้ จะเหลือ " + value_text(computed_value)
                if status == "SIMULATED" else "ไม่มีจำนวนที่ใช้คำนวณให้ได้ครับ")
        return Plan("MEMORY_SIMULATE", text, basis, answer_source=source), None
    if status == "WRITE":
        if op == "CORRECT" and predicate in _PROJECT_LABELS:
            text = f"แก้{_PROJECT_LABELS[predicate]}เป็น{value_text(reading.value)}แล้วครับ"
        elif op == "CORRECT":
            text = "แก้เป็น " + value_text(reading.value) + "แล้วครับ"
        elif reading.source and reading.source.construction.startswith("DISCOURSE_"):
            if predicate == "PROJECT":
                text = f"คุยเรื่อง {reading.label} ต่อได้เลยครับ"
            else:
                lead = {"METHOD": "ใช้ ", "INTENT": "อยากให้", "OPINION": "คุณมองว่า"}.get(predicate, "")
                text = f"เข้าใจครับ {lead}{value_text(reading.value)}"
        else:
            text = "จำไว้ให้แล้วครับ"
    elif status == "INVALID_CLAIM":
        text = ("ลักษณนามนี้ใช้กับสิ่งที่ระบุไม่ได้ครับ ใช้ลักษณนามอะไรดีครับ?"
                if reading.reason == "CLASSIFIER_COMPATIBILITY" else "ขอข้อมูลที่จะให้จำอีกครั้งได้ไหมครับ?")
    elif status == "UNRESOLVED":
        text = "จะแก้จำนวนของอะไรครับ?"
    elif status == "CONFLICT":
        if predicate == "QUANTITY":
            text = f"มีจำนวนเดิมอยู่แล้วครับ ถ้าจะเปลี่ยน พิมพ์ «แก้จำนวน{reading.label}ของฉันเป็น…» ได้ครับ"
        else:
            text = "มีข้อมูลเรื่องนี้อยู่แล้วครับ ค่าที่จำไว้ยังเหมือนเดิม"
    elif status == "CAPACITY_LIMIT":
        text = "ความจำในแชตนี้เต็มแล้วครับ"
    elif op == "CORRECT":
        text = "หาเรื่องเดิมที่ตรงกับข้อมูลนี้ไม่เจอครับ ยังไม่ได้แก้ให้"
    else:
        text = "ข้อมูลที่จำไว้ยังเหมือนเดิมครับ"
    return Plan("MEMORY_UPDATE", text, basis), None
