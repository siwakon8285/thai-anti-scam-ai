"""Additional Thai constructions and response policies for live discourse."""

from collections import Counter
from dataclasses import replace
import re

from ._conversation_context import QuestionDescriptor, Resolution, argument, context_id, selected_readings
from ._linguistic_context import anchored, unresolved
from ._linguistic_types import Affect, Argument, Binding, Target
from ._thai_grammar import (
    Grammar, Clause, _LEAD, _PREFIX, _END, _REFERENCE, _REASON, _TIME, _WH, _NUMBERS,
    _features, _forms, _person,
)
from .response_planner import Answer, ResponsePlan, ResponseVariant, _select_variant, plan_response


_ACTIVITY_FORMS = {
    "ทำงาน": "WORK", "เดินทาง": "TRAVEL", "อ่านหนังสือ": "STUDY", "พัก": "REST", "กินข้าว": "MEAL",
    "สอบ": "EXAM", "เรียน": "LEARN", "เที่ยว": "OUTING", "ข้างนอก": "OUTING",
    "ออกกำลังกาย": "EXERCISE", "เดินเล่น": "WALK",
}
_ACTIVITY_LABELS = {activity: verb for verb, activity in _ACTIVITY_FORMS.items() if verb != "ข้างนอก"}
_ACTIVITY = re.compile(_PREFIX + r"(?:(?P<ongoing>กำลัง)\s*)?(?:(?P<motion>ไป)\s*)?"
                       rf"(?P<activity>{_forms(_ACTIVITY_FORMS)})(?P<duration>มาทั้งวัน|ทั้งวัน|มานาน)?"
                       rf"(?P<aspect>เสร็จแล้ว|อยู่|แล้ว|มา)?(?:เลย)?{_END}")
_SCHEDULE = re.compile(_LEAD + rf"(?P<schedule>มี)(?P<activity>สอบ|เรียน){_END}")
_ACTIVITY_AFFECT = re.compile(r"(?P<event>.+?(?:มา|แล้ว))\s*(?P<affect>(?:(?:ก็)?(?:เหนื่อย|เหงา|เบื่อ)).*)")
_LONELINESS = re.compile(_PREFIX + rf"(?P<affect>เหงา)(?P<degree>มากก{{0,8}}|จัง)?{_END}")
_BOT_NAME = "ผมชื่อ thai-anti-scam-ai ครับ"
_BOT_NAME_QUESTION = re.compile(rf"(?:ชื่อ(?:ของ)?(?:บอต|บอท|คุณ)|(?:บอต|บอท)ชื่อ)\s*(?:{_forms(_WH)}){_END}")
_NAME_OWNER_ANSWER = re.compile(rf"ชื่อ(?:ของ)?(?P<subject>บอต|บอท|คุณ|ผม|ฉัน|ดิฉัน){_END}")
_RECOMMENDATION = re.compile(_LEAD + rf"(?P<verb>กิน|ทำ)\s*(?P<wh>{_forms(_WH)})\s*(?P<recommend>ดี){_END}")
_ASSISTANCE = re.compile(_LEAD + rf"(?P<need>(?:ต้องการ|อยาก)\s*ให้\s*ช่วย|มี\s*ปัญหา|ขอ\s*ความช่วยเหลือ){_END}")
_CHAT_REQUEST = re.compile(_LEAD + rf"(?P<need>ช่วย|ขอ)\s*(?P<verb>คุย)\s*(?:ด้วย|เป็นเพื่อน){_END}")
_CLASSIFIERS = {"ขนม": ("ชิ้น", "ถุง"), "หนังสือ": ("เล่ม",), "แก้ว": ("ใบ",), "ปากกา": ("ด้าม",)}
_POSSESSION = re.compile(_LEAD + rf"(?P<verb>มี)\s*(?P<object>{_forms(_CLASSIFIERS)})\s*"
                         rf"(?P<number>{_forms(_NUMBERS)}|[0-9๐-๙]{{1,15}})\s*"
                         rf"(?P<classifier>{_forms(unit for units in _CLASSIFIERS.values() for unit in units)}){_END}")
_INVITATION = re.compile(r"(?P<body>.+?)[ ,]*(?P<invite>อยากเล่าให้ฟัง|อยากคุยเรื่องนี้ต่อ)" + _END)
_MEAL_TIME = re.compile(_LEAD + rf"(?P<busy>ยุ่ง(?:มาก)?)(?:ช่วง|ตอน)(?P<meal>มื้อเที่ยง|มื้อเช้า|มื้อเย็น){_END}")
_COMMUTE = re.compile(_LEAD + rf"(?P<routine>ปกติ)(?:ผม|ฉัน|เรา)?นั่ง(?P<mode>รถไฟ|รถเมล์|รถสาธารณะ)"
                      rf"ไปทำงาน(?:[ ,]*(?P<invite>วันนี้อยากเล่าเรื่องเดินทาง))?{_END}")
_CARD_LABELS = ("โปสการ์ดรูปป่า", "โปสการ์ดรูปทะเล")
_ITEMS = ("กล่อง", "แก้ว", "ขวด", "หนังสือ", "กระเป๋า", "จาน", "ถ้วย", "ปากกา", "สมุด", *_CARD_LABELS)
_COUNTER = ("หนึ่ง", "สอง", "สาม", "สี่", "ห้า", "หก", "เจ็ด", "แปด", "เก้า", "แรก")
_COLOR = ("ฟ้า", "เขียว", "แดง", "ขาว", "ดำ", "น้ำเงิน", "เหลือง", "ม่วง", "ส้ม", "เทา")
_ITEM = re.compile(rf"(?P<label>{_forms(_ITEMS)}(?:{_forms(_COUNTER)})?)(?:สี(?P<color>{_forms(_COLOR)}))?")
_PLACEMENT = re.compile(_LEAD + rf"(?:วาง|มี|เห็น)(?P<items>.+?)(?:ไว้|ตรงนี้|(?:อยู่)?{_forms(_COUNTER)}ใบ)?{_END}")
_MENTION = re.compile(rf"(?P<label>{_forms(_ITEMS)}(?:{_forms(_COUNTER)})?)"
                      rf"(?:ยังอยู่ตรงนี้|อยู่ตรงนี้|อยู่ที่เดิม)?(?:และ)?(?:เป็นสี(?P<color>{_forms(_COLOR)}))?{_END}")
_REOPEN = re.compile(rf"(?:กลับมา|ขอคุยต่อ)เรื่อง(?P<topic>{_forms((*_ITEMS, 'เดิม'))}){_END}")
_POINTING = re.compile(rf"(?P<reference>อันนั้น|ชิ้นนั้น|ใบนั้น|อันนี้)(?:แหละ)?(?:ที่ผมหมายถึง|ที่ฉันหมายถึง|ใช่ไหม){_END}")
_PRIOR_TOPIC = re.compile(rf"เรื่อง(?:เมื่อกี้|เมื่อครู่|ก่อนหน้า){_END}")
_CAUSAL = re.compile(_PREFIX + rf"(?P<verb>ส่ง|แนบ)(?P<item>ไฟล์|งาน|เอกสาร)(?P<failed>ไม่ได้)?"
                     rf"เพราะ(?P<cause>ไฟล์ใหญ่|พื้นที่ไม่พอ){_END}")
_DOCUMENT_ACTIONS = {"แนบ": "ATTACH", "ส่ง": "SEND"}
DOCUMENT_OBJECTS = ("ไฟล์", "เอกสาร", "รูป", "งาน")
DOCUMENT_QUESTIONS = {"ATTACH_DOCUMENT": "แนบ", "SEND_DOCUMENT": "ส่ง"}
_REMAINING_STEP = re.compile(_LEAD + rf"(?P<remaining>เหลือ|ยัง\s*ต้อง)\s*"
                             rf"(?P<verb>{_forms(_DOCUMENT_ACTIONS)})\s*"
                             rf"(?P<object>{_forms(DOCUMENT_OBJECTS)}){_END}")
_HUMOR = re.compile(rf"(?P<subject>มุก|เรื่องตลก|คำแซว)(?:นี้|นั้น|เมื่อกี้|เมื่อครู่)?\s*"
                    rf"(?P<evaluation>ขำ|ฮา)(?:ดี|มาก|จริง(?:\s*ๆ)?)?{_END}(?:\s*ฮ่า(?:\s*ๆ)?)?")
_LOSS = re.compile(rf"(?:(?:ดีมากเลย|เยี่ยมเลย)\s*[😅🙃]?\s*)?"
                   rf"(?P<item>ไฟล์|งาน|รูป)หาย(?P<repeat>อีก)?แล้ว{_END}")
_TIMELY = re.compile(_LEAD + rf"ส่ง(?P<item>งาน|เอกสาร|ไฟล์)ทัน(?:แล้ว)?{_END}")
_ACK = re.compile(rf"(?P<ack>อ๋อ|ออ|อ้อ){_END}")
_GREET_VARIANT = re.compile(rf"สวัดดี{_END}(?:\s*[😊🙂👋✨])?")
_REPAIR = re.compile(rf"ไม่ใช่(?:แบบนั้น|อย่างนั้น){_END}")
_CHOICE_ALIASES = {"ใบรูปป่า": "โปสการ์ดรูปป่า", "ใบรูปทะเล": "โปสการ์ดรูปทะเล"}
_ANSWER = re.compile(rf"(?P<form>{_forms(('ใช่', 'ไม่ใช่', 'ยัง', 'ยังเลย', 'แล้ว', 'นิดหน่อย', 'มากเลย', 'ไม่รู้', 'เหมือนเดิม', 'อันแรก', *_ITEMS, *_CHOICE_ALIASES))}){_END}")
_ANSWER_FORMS = {
    "ใช่": ("YES_NO", "AFFIRM", "AFFIRMED"),
    "ไม่ใช่": ("YES_NO", "DENY", "DENIED"),
    "เหมือนเดิม": ("YES_NO", "ANSWER", "AFFIRMED"),
    "ยัง": ("ACTIVITY_STATUS", "ANSWER", "NOT_YET"),
    "ยังเลย": ("ACTIVITY_STATUS", "ANSWER", "NOT_YET"),
    "แล้ว": ("ACTIVITY_STATUS", "ANSWER", "COMPLETE"),
    "นิดหน่อย": ("OPEN", "ANSWER", "LOW"),
    "มากเลย": ("OPEN", "ANSWER", "HIGH"),
    "ไม่รู้": (None, "ANSWER", "UNKNOWN"),
}
_SHAPE_ROLES = {
    "YES_NO": "TRUTH", "ACTIVITY_STATUS": "COMPLETION", "CHOICE": "REFERENT",
}
_CATALOG = {
    "EAT_MEAL": ("ช่วงมื้อนั้นได้กินข้าวบ้างหรือยังครับ?", "ได้กินข้าวในมื้อนั้นหรือยังครับ?"),
    "FINISH_WORK": ("งานที่ทำอยู่เสร็จหรือยังครับ?", "ทำงานเสร็จหรือยังครับ?"),
    "EXPERIENCE_CAUSE": ("วันนี้เจออะไรมาเหรอครับ?", "อยากเล่าไหมครับว่าวันนี้เจออะไรบ้าง?"),
    "AFFECT_DEGREE": ("รู้สึกเบื่อมากแค่ไหนครับ?", "ตอนนี้รู้สึกเบื่อแค่ไหนครับ?"),
    "CLARIFY_DETAIL": ("อยากให้ช่วยดูส่วนไหนของเรื่องเมื่อกี้ครับ?", "อยากคุยต่อเรื่องส่วนไหนครับ?"),
}
_BOT_ANSWERS = {
    "CAPABILITY": ("VALUE", "ผมวิเคราะห์ข้อความสนทนาภาษาไทยตามกรอบที่รองรับและอธิบายผลได้ครับ"),
    "DO_ACTIVITY": ("THEME", "ผมกำลังประมวลผลข้อความที่คุณส่งมาครับ"),
    "EAT": ("VALUE", "ผมเป็นโปรแกรม จึงไม่ได้กินอาหารครับ"),
}


def _reading(clause, rule, predicate, arguments=(), *, function="STATE", target=None,
             evidence=(), **features):
    frame = clause.frame(predicate, arguments, evidence=evidence, **features)
    return clause.read(rule, acts=(clause.act(function, frame, target, evidence),), frames=(frame,),
                       evidence=evidence)


def _activity_reading(clause, match, target, invitation=False):
    activity = _ACTIVITY_FORMS[match["activity"]]
    groups = match.groupdict()
    predicate = {"REST": "REST", "MEAL": "EAT"}.get(activity, "DO_ACTIVITY")
    cues = clause.evidence(match, "activity")
    # Preserve the explicit sharing construction used in previous dialogue episodes.
    inferred = invitation or activity in ("WORK", "TRAVEL", "STUDY", "REST", "MEAL") and groups.get("duration")
    actor = _person(clause, match, default="SPEAKER" if inferred else None)
    if not match["subject"] and clause.scope.inherited_actor is not None:
        actor = clause.scope.inherited_actor
    args = (Argument("ACTOR", actor, actor.evidence), Argument("THEME", activity, cues))
    if groups.get("motion"):
        args += (Argument("DIRECTION", "AWAY", clause.evidence(match, "motion")),)
    if activity == "OUTING" and match["activity"] == "ข้างนอก":
        args += (Argument("PLACE", "OUTSIDE", cues),)
    if duration := groups.get("duration"):
        args += (Argument("DURATION", "LONG" if duration == "มานาน" else "ALL_DAY",
                          clause.evidence(match, "duration")),)
    if invitation:
        args += (Argument("INVITATION", "SHARE"),)
    features = _features(clause, match, mode="INTENDED" if groups.get("schedule") else "ASSERTED")
    if features["polarity"] == "POSITIVE":
        if groups.get("ongoing"):
            features["aspect"] = "ONGOING"
        elif groups.get("aspect") == "มา":
            features["aspect"] = "PRIOR"
        elif groups.get("aspect") == "เสร็จแล้ว":
            features["aspect"] = "COMPLETED"
    elif groups.get("aspect") in ("มา", "แล้ว", "เสร็จแล้ว"):
        features["aspect"] = "NOT_YET" if groups["negative"].startswith("ยัง") else None
    if groups.get("schedule"):
        cues += clause.evidence(match, "schedule", "SCOPE")
    evidence = cues + features.pop("evidence") + clause.evidence(match, "ongoing", "SCOPE")
    frame = clause.frame(predicate, args, evidence=evidence, **features)
    acts = () if clause.scope.mode or clause.scope.source != "DIRECT" else (
        clause.act("ANSWER" if target is not None else "SHARE", frame, target, evidence),)
    return clause.read("context.activity", acts=acts, frames=(frame,), evidence=evidence)


def _activity_match(text):
    match = _ACTIVITY.fullmatch(text)
    if match and (match["activity"] != "ข้างนอก" or match["motion"]):
        return match
    return _SCHEDULE.fullmatch(text)


class ConversationGrammar(Grammar):
    __slots__ = ("dialogue",)

    def __init__(self, view, dialogue):
        super().__init__(view)
        self.dialogue = dialogue

    def unit(self, start, end, context, scope):
        if start >= end:
            return None
        clause = Clause(self.view, start, end, scope)
        root = scope.source == "DIRECT" and scope.mode is None and scope.question_mark is None
        if not root:
            base = super().unit(start, end, context, scope)
            if base is not None:
                return base
            if scope.question_mark is None and (activity := _activity_match(clause.text)):
                return _activity_reading(clause, activity, None)
            if scope.mode is None and scope.source == "DIRECT":
                return self.everyday_question(clause)
            return None
        reading = self.dialogue_reading(clause, context)
        if reading:
            return reading
        base = super().unit(start, end, context, scope)
        if base is None and clause.text.startswith("แต่"):
            return super().unit(start + 3, end, context, scope)
        return base

    def binding(self, context, kind):
        binding = context.referent(kind)
        if context.switched:
            return binding
        if kind in self.dialogue.overflow:
            return unresolved("CONTEXT_CAPACITY")
        if not binding.targets and kind in self.dialogue.expired:
            return unresolved("CONTEXT_EXPIRED")
        return binding

    def short_answer(self, clause, match, context):
        form = match["form"]
        pending = None if context.switched or context.snapshot is None else context.snapshot.pending_question
        question = self.dialogue.pending if pending else None
        if form not in _ANSWER_FORMS and (question is None or question.shape != "CHOICE"):
            return None
        shape, function, value = _ANSWER_FORMS.get(form, ("CHOICE", "ANSWER", None))
        if form == "ไม่รู้" and question is None:
            return _reading(clause, "context.unknown", "UNCERTAINTY", (Argument("VALUE", "UNKNOWN"),), function="ANSWER")
        if context.switched:
            target = unresolved("TOPIC_CHANGED")
        elif question is None:
            target = unresolved("CONTEXT_EXPIRED" if "PENDING" in self.dialogue.expired else "MISSING_TARGET")
        elif (shape not in (question.shape, None)
              or shape == "OPEN" and question.role != "DEGREE"
              or form == "เหมือนเดิม" and question.predicate != "SAME_TRAVEL_MODE"):
            target = unresolved("INCOMPATIBLE_TARGET")
        elif shape == "CHOICE":
            label = _CHOICE_ALIASES.get(form, form)
            options = pending.choices[:1] if form == "อันแรก" else tuple(x for x in pending.choices if x.label == label)
            target = anchored(options)
        elif pending.target is not None:
            target = anchored((pending.target,))
        else:
            target = anchored((Target(question.target_id, "PROPOSITION", pending.origin),))
        predicate = "ACTIVITY_STATUS" if shape == "ACTIVITY_STATUS" else "QUESTION_ANSWER"
        cues = clause.evidence(match, "form")
        args = (Argument("THEME", target),)
        if target.status == "RESOLVED" and value is not None:
            args += (Argument("VALUE", value, cues),)
        return _reading(clause, "act.short_answer", predicate, args, target=target, evidence=cues, function=function,
                        polarity="NEGATIVE" if value in ("DENIED", "NOT_YET") else "POSITIVE",
                        aspect=value if predicate == "ACTIVITY_STATUS" else None)

    def dialogue_reading(self, clause, context):
        text = clause.text
        if question := self.everyday_question(clause):
            return question
        pending = None if context.switched or context.snapshot is None else context.snapshot.pending_question
        question = self.dialogue.pending if pending else None
        if match := _NAME_OWNER_ANSWER.fullmatch(text):
            if question and question.predicate == "NAME_OWNER":
                target = anchored((pending.target,))
                value = "ADDRESSEE" if match["subject"] in ("บอต", "บอท", "คุณ") else "SPEAKER"
                cues = clause.evidence(match, "subject", "EXPLICIT_ROLE")
                return _reading(clause, "context.name_owner", "QUESTION_ANSWER",
                                (Argument("VALUE", value, cues),), function="ANSWER", target=target, evidence=cues)
            return _reading(clause, "context.name_owner", "NAME", function="CLARIFY", target=unresolved())
        if _GREET_VARIANT.fullmatch(text):
            return clause.read("greet.spelling", acts=(clause.act("GREET"),))
        if _REPAIR.fullmatch(text):
            return _reading(clause, "context.repair", "REPAIR", function="DENY", target=unresolved())
        if match := _ANSWER.fullmatch(text):
            result = self.short_answer(clause, match, context)
            if result:
                return result
        if match := _INVITATION.fullmatch(text):
            opening = match["body"].rstrip()
            if activity := _activity_match(opening):
                return _activity_reading(clause, activity, None, invitation=True)
            if meal := _MEAL_TIME.fullmatch(opening):
                return _reading(clause, "context.meal", "MEAL_TIME", (Argument("INVITATION", "SHARE"),),
                                evidence=clause.evidence(meal, "meal"))
            prefix = super().unit(clause.offset, clause.offset + len(opening), context, clause.scope)
            suffix = Clause(clause.view, clause.offset + match.start("invite"), clause.segment.span.end, clause.scope)
            if prefix and any(frame.predicate == "FEEL" for c in prefix.candidates for frame in c.interpretation.frames):
                invite = _reading(suffix, "context.share", "INVITE_DISCUSSION", function="REQUEST_ACTION")
                return type(prefix)((*prefix.segments, *invite.segments), (*prefix.candidates, *invite.candidates))
        if match := _activity_match(text):
            groups = match.groupdict()
            actor = _person(clause, match)
            speaker_or_omitted = not groups["subject"] or (
                actor.status == "RESOLVED" and actor.targets[0].role == "SPEAKER")
            compatible = (speaker_or_omitted and not groups.get("negative") and not groups.get("modal")
                          and not groups.get("ongoing")
                          and not groups.get("schedule") and _TIME.get(groups["time"]) != "FUTURE"
                          and (groups.get("aspect") in ("มา", "แล้ว", "เสร็จแล้ว")
                               or groups.get("duration") in ("มาทั้งวัน", "ทั้งวัน")))
            target = (anchored((pending.target,)) if question and question.role == "CAUSE" and compatible else None)
            return _activity_reading(clause, match, target)
        if match := _ACTIVITY_AFFECT.fullmatch(text):
            boundary = clause.offset + match.end("event")
            event = self.unit(clause.offset, boundary, context, clause.scope)
            if event and any(frame.predicate == "DO_ACTIVITY" and frame.mode == "ASSERTED"
                             and frame.polarity == "POSITIVE" and frame.aspect in ("PRIOR", "COMPLETED")
                             for candidate in event.candidates for frame in candidate.interpretation.frames):
                follow = replace(clause.scope, kind="COORDINATE")
                affect = self.unit(clause.offset + match.start("affect"), clause.offset + len(text), context, follow)
                if affect:
                    return type(event)((*event.segments, *affect.segments), (*event.candidates, *affect.candidates))
        if match := _LONELINESS.fullmatch(text):
            evidence = clause.evidence(match, "affect") + clause.evidence(match, "degree")
            owner = _person(clause, match)
            features = _features(clause, match)
            frame = clause.frame("FEEL", (Argument("EXPERIENCER", owner, owner.evidence),), **features)
            mood = Affect("LONELINESS", "EXPLICIT", frame.id, owner, evidence)
            return clause.read("affect.loneliness", frames=(frame,), affects=(mood,),
                               acts=(clause.act("SHARE", frame, evidence=evidence),), evidence=evidence)
        if (match := _POSSESSION.fullmatch(text)) and match["classifier"] in _CLASSIFIERS[match["object"]]:
            owner = _person(clause, match)
            number = str(_NUMBERS[match["number"]] if match["number"] in _NUMBERS else int(match["number"]))
            args = (Argument("OWNER", owner, owner.evidence),
                    Argument("THEME", match["object"], clause.evidence(match, "object")),
                    Argument("QUANTITY", number, clause.evidence(match, "number")),
                    Argument("CLASSIFIER", match["classifier"], clause.evidence(match, "classifier")))
            return _reading(clause, "event.possession", "POSSESS", args,
                            evidence=clause.evidence(match, "verb"))
        if match := _COMMUTE.fullmatch(text):
            args = (Argument("MODE", match["mode"]),)
            if match["invite"]:
                args += (Argument("INVITATION", "SHARE"),)
            return _reading(clause, "context.routine", "COMMUTE", args, evidence=clause.evidence(match, "mode"))
        if match := _REOPEN.fullmatch(text):
            topic = match["topic"]
            if topic == "เดิม":
                target = unresolved()
                return _reading(clause, "context.reopen", "SUMMARIZE", (Argument("THEME", target),),
                                function="REQUEST_INFO", mode="QUESTIONED", target=target)
            return self.object_reading(clause, ((topic, None),), switched=True)
        if match := _PLACEMENT.fullmatch(text):
            item_text = match["items"]
            if item_text.startswith(_CARD_LABELS):
                item_text = re.sub(r"(กับ|และ)รูป(ป่า|ทะเล)", r"\1โปสการ์ดรูป\2", item_text)
            items = tuple(_ITEM.finditer(item_text))
            remainder = _ITEM.sub("", item_text)
            if items and re.fullmatch(r"(?:\s|และ|กับ|,)*", remainder):
                return self.object_reading(clause, tuple((item["label"], item["color"]) for item in items))
        if (match := _MENTION.fullmatch(text)) and (match["color"] or match.end("label") < len(text)):
            return self.object_reading(clause, ((match["label"], match["color"]),))
        if match := _POINTING.fullmatch(text):
            target = self.binding(context, "OBJECT")
            return _reading(clause, "context.point", "IS_REFERENT", (Argument("THEME", target),),
                            function="REQUEST_INFO", mode="QUESTIONED", target=target)
        if match := _REFERENCE.fullmatch(text):
            target = self.binding(context, "OBJECT")
            predicate = "COLOR" if match["ask"].startswith("สี") else "STORE"
            return _reading(clause, "ref.followup", predicate, (Argument("THEME", target),),
                            function="REQUEST_INFO", mode="QUESTIONED", target=target, requested_role="VALUE")
        if _PRIOR_TOPIC.fullmatch(text):
            topic = None if context.switched or context.snapshot is None else context.snapshot.topic
            target = anchored((Target(topic.id, "TOPIC", topic.origin),)) if topic else unresolved()
            return _reading(clause, "ref.followup", "SUMMARIZE", (Argument("THEME", target),),
                            function="REQUEST_INFO", mode="QUESTIONED", target=target)
        if _REASON.fullmatch(text):
            previous, binding = context.previous()
            cause = argument(previous.frame, "CAUSE") if previous and previous.frame else None
            target = binding if cause else unresolved()
            args = (Argument("THEME", target),)
            if cause:
                args += (Argument("CAUSE", cause),)
            return _reading(clause, "ask.reason", "WHY", args, target=target,
                            function="REQUEST_INFO", mode="QUESTIONED", requested_role="CAUSE")
        if match := _CAUSAL.fullmatch(text):
            evidence = clause.evidence(match, "cause")
            return _reading(clause, "context.cause", "SEND" if match["verb"] == "ส่ง" else "ATTACH",
                            (Argument("THEME", match["item"]), Argument("CAUSE", match["cause"], evidence)),
                            polarity="NEGATIVE" if match["negative"] or match["failed"] else "POSITIVE",
                            mode="INTENDED" if match["modal"] else "ASSERTED", evidence=evidence)
        if match := _REMAINING_STEP.fullmatch(text):
            cues = clause.evidence(match, "remaining") + clause.evidence(match, "verb")
            actor = _person(clause, match)
            args = (Argument("ACTOR", actor, actor.evidence),
                    Argument("THEME", match["object"], clause.evidence(match, "object")),
                    Argument("STATUS", "REMAINING", clause.evidence(match, "remaining")))
            return _reading(clause, "event.remaining_step", _DOCUMENT_ACTIONS[match["verb"]], args,
                            evidence=cues, aspect="NOT_YET", time=_TIME.get(match["time"]))
        if match := _HUMOR.fullmatch(text):
            cues = clause.evidence(match, "subject") + clause.evidence(match, "evaluation")
            return _reading(clause, "social.humor", "HUMOR_EVALUATION", function="SHARE", evidence=cues)
        if match := _TIMELY.fullmatch(text):
            return _reading(clause, "context.timely", "SEND", (Argument("THEME", match["item"]),),
                            aspect="COMPLETED", time=_TIME.get(match["time"]))
        if match := _LOSS.fullmatch(text):
            arguments = (Argument("THEME", match["item"], clause.evidence(match, "item")),)
            if match["repeat"]:
                arguments += (Argument("RECURRENCE", "REPEATED", clause.evidence(match, "repeat")),)
            return _reading(clause, "context.loss", "LOSE", arguments, aspect="COMPLETED")
        if _ACK.fullmatch(text):
            return clause.read("social.ack", acts=(clause.act("ACKNOWLEDGE"),))
        return None

    @staticmethod
    def everyday_question(clause):
        if _BOT_NAME_QUESTION.fullmatch(clause.text):
            owner = Target("addressee", "PERSON", "CURRENT", role="ADDRESSEE")
            binding = Binding("RESOLVED", (owner,), "EXPLICIT_TARGET", (clause.cue(),))
            return _reading(clause, "ask.bot_name", "IDENTITY", (Argument("OWNER", binding),),
                            function="REQUEST_INFO", requested_role="VALUE", mode="QUESTIONED")
        if match := _RECOMMENDATION.fullmatch(clause.text):
            cue = clause.evidence(match, "recommend", "SCOPE")
            actor = _person(clause, match)
            args = (Argument("ACTOR", actor, actor.evidence),
                    Argument("THEME", "MEAL" if match["verb"] == "กิน" else "ACTIVITY",
                             clause.evidence(match, "verb")))
            return _reading(clause, "ask.recommend", "RECOMMEND", args, function="REQUEST_INFO",
                            requested_role="VALUE", mode="QUESTIONED", evidence=cue)
        chat = _CHAT_REQUEST.fullmatch(clause.text)
        match = chat or _ASSISTANCE.fullmatch(clause.text)
        if match:
            cue = clause.evidence(match, "need")
            return _reading(clause, "ask.assistance", "REQUEST", (Argument("THEME", "CHAT" if chat else "HELP"),),
                            function="REQUEST_ACTION", mode="REQUESTED", evidence=cue)
        return None

    @staticmethod
    def object_reading(clause, objects, switched=False):
        frames = []
        for index, (label, color) in enumerate(objects, 1):
            args = (Argument("OBJECT", label),)
            if color:
                args += (Argument("COLOR", color),)
            frame = clause.frame("MENTION_OBJECT", args, evidence=(clause.cue(),))
            frames.append(replace(frame, id=f"{frame.id}.{index}"))
        acts = tuple(clause.act("STATE", frame) for frame in frames)
        if switched:
            acts = (clause.act("SWITCH_TOPIC"), *acts)
        return clause.read("context.object", acts=acts, frames=tuple(frames))


def _resolve(readings, dialogue):
    frames = {frame.id: frame for _, reading in readings for frame in reading.frames}
    for _, reading in readings:
        for act in reading.acts:
            frame = frames.get(act.frame_id)
            target = act.target
            if target is None and frame and frame.mode == "QUESTIONED":
                target = argument(frame, "OWNER")
            if target is None:
                continue
            ownership = tuple(item.id for item in target.targets)
            origin = target.targets[0].origin if target.targets else None
            origin_id = getattr(origin, "turn_id", None)
            question = dialogue.pending
            answered = question and origin == dialogue.pending_origin and act.function in ("AFFIRM", "DENY", "ANSWER")
            if answered and question.shape == "CHOICE" and question.target_id not in ownership:
                ownership = (*ownership, question.target_id)
            return Resolution(target.status, target.reason, ownership, origin_id,
                              question.id if answered else None,
                              argument(frame, "VALUE") if answered and frame else None)
    return None


def _render(strategy, key, options, history):
    plan = ResponsePlan(strategy, reason=key.upper())
    variants = tuple(ResponseVariant(f"context.{key}.{i}", strategy, (), text)
                     for i, text in enumerate(options, 1))
    return _select_variant(plan, variants, recent_variants=history)


def _question(key, dialogue, predicate, shape, reason, options, *, role=None, targets=(), topic_id=None, theme=None):
    question_id = f"{key.turn_id}-q1"
    descriptor = QuestionDescriptor(
        question_id, shape, role or _SHAPE_ROLES[shape], predicate, context_id(key.turn_id, "qtarget"),
        topic_id, tuple(target.id for target in targets), reason, theme,
    )
    strategy = ("REFERENCE_CLARIFY" if shape == "CHOICE" else
                "CONTEXT_CLARIFY" if predicate == "NAME_OWNER" else "RELEVANT_FOLLOW_UP")
    plan = _render(strategy, predicate.lower(), options, dialogue.recent_variants)
    return plan, descriptor, targets


def _question_plan(readings, dialogue, key):
    frames = tuple(frame for _, reading in readings for frame in reading.frames)
    acts = tuple(act for _, reading in readings for act in reading.acts)
    if any(act.function == "SWITCH_TOPIC" for act in acts):
        return None
    asked = tuple(frame for frame in frames if frame.mode == "QUESTIONED")
    if len(asked) == 1:
        frame, = asked
        target = argument(frame, "THEME")
        topic_id = dialogue.topic.id if dialogue.topic else None
        owner = argument(frame, "OWNER")
        if (frame.predicate == "NAME" and frame.polarity == "POSITIVE"
                and owner is not None and owner.status == "UNRESOLVED"
                and argument(frame, "VALUE") is None
                and sum(act.function in ("REQUEST_ACTION", "REQUEST_INFO") for act in acts) == 1):
            return _question(key, dialogue, "NAME_OWNER", "OPEN", "MISSING_OWNER",
                             ("หมายถึงชื่อของผมหรือชื่อของคุณครับ?", "ถามชื่อผมหรือถามชื่อของคุณเองครับ?"),
                             role="DETAIL")
        if frame.predicate in ("COLOR", "STORE", "IS_REFERENT") and target and target.status == "AMBIGUOUS":
            counts = Counter(item.label for item in target.targets)
            labels = " หรือ ".join(item.label if counts[item.label] == 1 else f"{item.label}ชิ้นที่ {i}"
                                  for i, item in enumerate(target.targets, 1))
            return _question(key, dialogue, "SELECT_REFERENT", "CHOICE", "AMBIGUOUS_TARGET",
                             (f"หมายถึง {labels} ครับ?",), targets=target.targets, topic_id=topic_id)
        if frame.predicate == "IS_REFERENT" and target and target.status == "RESOLVED":
            label = target.targets[0].label
            return _question(key, dialogue, "IS_REFERENT", "YES_NO", "CONFIRM_REFERENT",
                             (f"หมายถึง{label}ที่พูดถึงใช่ไหมครับ?", f"ขอเช็กนิดหนึ่งครับ หมายถึง{label}ใช่ไหม?"),
                             topic_id=topic_id)
        if frame.predicate == "SUMMARIZE" and target and target.status == "RESOLVED":
            return _question(key, dialogue, "CLARIFY_DETAIL", "OPEN", "MISSING_DETAIL",
                             _CATALOG["CLARIFY_DETAIL"], role="DETAIL")
        return None
    if asked:
        return None
    public = tuple(frame for frame in frames if frame.mode == "ASSERTED" and frame.source == "DIRECT")
    asserted = tuple(frame for frame in public if frame.polarity == "POSITIVE" and frame.time not in ("PAST", "FUTURE"))
    remaining = tuple(frame for frame in asserted if argument(frame, "STATUS") == "REMAINING")
    if len(remaining) == 1:
        frame, = remaining
        actor = argument(frame, "ACTOR")
        theme = argument(frame, "THEME")
        competing = any(other is not frame and other.predicate == frame.predicate for other in public)
        owners = {target.role for other in frames if other.predicate in ("ATTACH", "SEND")
                  and (binding := argument(other, "ACTOR")) is not None for target in binding.targets}
        owners.update(event.actor for event in dialogue.events if event.predicate in ("ATTACH", "SEND"))
        speaker = (any(target.role == "SPEAKER" for target in actor.targets) or
                   actor.status == "UNRESOLVED" and owners.isdisjoint(("THIRD_PARTY", "ADDRESSEE")))
        if speaker and not competing:
            predicate = f"{frame.predicate}_DOCUMENT"
            label = DOCUMENT_QUESTIONS[predicate] + theme
            return _question(key, dialogue, predicate, "ACTIVITY_STATUS", "REMAINING_STEP",
                             (f"ขั้นตอน{label}ตอนนี้เรียบร้อยหรือยังครับ?",
                              f"ขอเช็กขั้นตอนที่เหลือครับ ตอนนี้{label}หรือยังครับ?"), theme=theme)
    mood_by_frame = {mood.frame_id: mood for _, reading in readings for mood in reading.affects}
    for frame in asserted:
        invited = argument(frame, "INVITATION") == "SHARE"
        if frame.predicate == "MEAL_TIME" and invited and not any(f.predicate == "EAT" for f in public):
            return _question(key, dialogue, "EAT_MEAL", "ACTIVITY_STATUS", "MISSING_STATUS", _CATALOG["EAT_MEAL"])
        if frame.predicate == "COMMUTE" and invited:
            mode = argument(frame, "MODE")
            return _question(key, dialogue, "SAME_TRAVEL_MODE", "YES_NO", "COMPARE_ROUTINE",
                             (f"วันนี้ยังเดินทางด้วย{mode}เหมือนเดิมไหมครับ?",))
        if frame.predicate == "DO_ACTIVITY":
            actor = argument(frame, "ACTOR")
            if actor.status != "RESOLVED" or actor.targets[0].role != "SPEAKER":
                # An all-day activity can answer the prompt without filling an omitted actor.
                if not any(act.frame_id == frame.id and act.function == "ANSWER" for act in acts):
                    continue
            activity = argument(frame, "THEME")
            if (activity == "WORK" and invited and frame.aspect != "COMPLETED"
                    and not any(other.id != frame.id and argument(other, "THEME") == "WORK"
                                and other.aspect == "COMPLETED" for other in public)):
                return _question(key, dialogue, "FINISH_WORK", "ACTIVITY_STATUS", "MISSING_STATUS", _CATALOG["FINISH_WORK"])
            if (argument(frame, "DURATION") == "ALL_DAY" and activity in _ACTIVITY_LABELS
                    and activity not in ("REST", "MEAL") and not any(f.predicate == "REST" for f in public)
                    and any(act.frame_id == frame.id and act.function == "ANSWER" and act.target is not None
                            and act.target.status == "RESOLVED" for act in acts)):
                label = _ACTIVITY_LABELS[activity]
                return _question(key, dialogue, "REST", "ACTIVITY_STATUS", "MISSING_STATUS",
                                 (f"{label}มาทั้งวันเลยเหรอครับ ได้พักบ้างหรือยัง?",
                                  f"{label}มาตลอดวันเลยนะครับ แล้วได้พักบ้างหรือยังครับ?"))
        mood = mood_by_frame.get(frame.id)
        if (mood and mood.kind == "TIREDNESS" and not argument(frame, "THEME")
                and not any(f.predicate == "DO_ACTIVITY" and f.aspect in ("PRIOR", "COMPLETED")
                            and f.polarity == "POSITIVE" for f in public)):
            if mood.experiencer.status == "UNRESOLVED" or mood.experiencer.targets[0].role == "SPEAKER":
                return _question(key, dialogue, "EXPERIENCE_CAUSE", "OPEN", "MISSING_CAUSE",
                                 _CATALOG["EXPERIENCE_CAUSE"], role="CAUSE")
        if (mood and mood.kind == "BOREDOM" and mood.experiencer.status == "RESOLVED"
                and mood.experiencer.targets[0].role == "SPEAKER"
                and any(other.predicate == "INVITE_DISCUSSION" for other in public)):
            return _question(key, dialogue, "AFFECT_DEGREE", "OPEN", "INVITED_DETAIL",
                             _CATALOG["AFFECT_DEGREE"], role="DEGREE")
    return None


def _answer_options(resolution, question):
    if question is None or resolution is None or resolution.question_id != question.id:
        return ()
    if resolution.value == "UNKNOWN":
        return ("ไม่เป็นไรครับ ถ้ายังไม่ทราบก็ผ่านเรื่องนี้ก่อนได้", "เข้าใจครับ ไว้มีข้อมูลค่อยกลับมาคุยกันได้")
    if question.predicate in DOCUMENT_QUESTIONS:
        label = DOCUMENT_QUESTIONS[question.predicate] + question.theme
        if resolution.value == "NOT_YET":
            return (f"เข้าใจครับ ตอนนี้ยังไม่ได้{label}", f"รับทราบครับ ขั้นตอน{label}ยังค้างอยู่")
        if resolution.value == "COMPLETE":
            return (f"เข้าใจครับ คุณ{label}แล้ว", f"รับทราบครับ ขั้นตอน{label}เรียบร้อยแล้ว")
    if resolution.value == "NOT_YET":
        label = {"REST": "พัก", "EAT_MEAL": "กินข้าว", "FINISH_WORK": "ทำงานเสร็จ"}[question.predicate]
        return (f"เข้าใจแล้วครับ คุณยังไม่ได้{label}" if label != "ทำงานเสร็จ" else "เข้าใจแล้วครับ งานยังไม่เสร็จ",
                f"รับทราบครับ เรื่อง{label}ยังค้างอยู่")
    if resolution.value == "COMPLETE":
        label = {"REST": "ได้พัก", "EAT_MEAL": "กินข้าว", "FINISH_WORK": "ทำงานเสร็จ"}[question.predicate]
        return (f"เข้าใจแล้วครับ คุณ{label}แล้ว",)
    return {
        "AFFIRMED": ("เข้าใจตรงกันแล้วครับ", "ขอบคุณที่ยืนยันครับ"),
        "DENIED": ("รับทราบครับ เรื่องที่ผมถามยังไม่ตรงกับที่คุณหมายถึง",),
        "LOW": ("เข้าใจครับ คุณบอกว่ารู้สึกเบื่อนิดหน่อย",),
        "HIGH": ("ฟังดูเบื่อมากเลยนะครับ ขอบคุณที่เล่าให้ฟัง",),
    }.get(resolution.value, ())


def _everyday_response(readings):
    frames = tuple(frame for _, reading in readings for frame in reading.frames)
    if len(frames) == 1:
        frame, = frames
        theme = argument(frame, "THEME")
        if frame.source != "DIRECT":
            return None
        if frame.predicate == "IDENTITY" and any(rule == "ask.bot_name" for rule, _ in readings):
            return "DIRECT_ANSWER", "bot_name", (_BOT_NAME,)
        if frame.predicate == "RECOMMEND" and frame.mode == "QUESTIONED":
            options = (("ถ้าอยากกินอะไรง่าย ๆ ลองข้าวไข่เจียวหรือข้าวต้มไหมครับ?",
                        "ลองเลือกอะไรอุ่น ๆ อย่างข้าวต้ม หรือจะเป็นข้าวผัดก็ได้ครับ") if theme == "MEAL" else
                       ("ถ้าอยากพัก ลองเดินเล่นสักหน่อยหรือฟังเพลงก็ได้ครับ",
                        "ลองเริ่มจากอะไรเบา ๆ เช่น อ่านหนังสือสักหน้า หรือเปิดเพลงที่ชอบครับ"))
            return "DIRECT_ANSWER", f"recommend.{theme.lower()}", options
        if frame.predicate == "REQUEST" and frame.mode == "REQUESTED":
            if theme == "CHAT":
                return "SOCIAL_ACK", "request.chat", ("คุยกันได้ครับ จะเล่าเรื่องที่นึกถึงอยู่ก็ได้",
                                                      "ได้ครับ ผมพร้อมรับฟัง")
            if theme == "HELP":
                return "CONTEXT_CLARIFY", "request.help", ("ติดตรงไหนอยู่ครับ ลองเล่าให้ผมฟังได้",
                                                          "อยากให้ช่วยเรื่องอะไรครับ?")
        if frame.predicate == "POSSESS" and frame.mode == "ASSERTED":
            number = argument(frame, "QUANTITY")
            unit = argument(frame, "CLASSIFIER")
            return "SOCIAL_ACK", "possession", (f"เข้าใจครับ มี{theme} {number} {unit}",)
        if frame.predicate == "FEEL" and frame.mode == "ASSERTED" and frame.polarity == "POSITIVE":
            mood = next((mood for _, reading in readings for mood in reading.affects), None)
            if mood and mood.kind == "LONELINESS" and (
                not mood.experiencer.targets or mood.experiencer.targets[0].role == "SPEAKER"
            ):
                return "EMPATHETIC_ACK", "loneliness", ("ถ้าอยากคุยสักพัก ผมพร้อมรับฟังครับ",
                                                        "ความเหงารับมือยากได้ครับ คุยกันตรงนี้ได้")
    activities = tuple(f for f in frames if f.predicate == "DO_ACTIVITY" and f.source == "DIRECT")
    if len(activities) != 1 or any(f.predicate not in ("DO_ACTIVITY", "FEEL") for f in frames):
        return None
    event, = activities
    if event.mode not in ("ASSERTED", "INTENDED", "DESIRED") or event.segment_id not in (
        act.segment_id for _, reading in readings for act in reading.acts
    ):
        return None
    activity = argument(event, "THEME")
    label = "ไปข้างนอก" if argument(event, "PLACE") == "OUTSIDE" else _ACTIVITY_LABELS[activity]
    if event.mode != "ASSERTED" or event.time == "FUTURE":
        if event.polarity == "NEGATIVE":
            return None
        if event.time == "PAST":
            return "SOCIAL_ACK", f"activity.{activity.lower()}.schedule", (f"รับทราบเรื่อง{label}ที่เล่าครับ",)
        return "SOCIAL_ACK", f"activity.{activity.lower()}.planned", (f"ขอให้การ{label}ราบรื่นนะครับ",)
    if event.polarity == "NEGATIVE":
        marker = "ยังไม่ได้" if event.aspect == "NOT_YET" else "ไม่ได้"
        return "SOCIAL_ACK", f"activity.{activity.lower()}.negative", (f"รับทราบครับว่า{marker}{label}",)
    tired = any(mood.kind == "TIREDNESS" for _, reading in readings for mood in reading.affects)
    if tired and event.aspect in ("PRIOR", "COMPLETED"):
        return "EMPATHETIC_ACK", f"activity.{activity.lower()}.tired", (
            f"เล่าทั้งเรื่อง{label}กับเรื่องเหนื่อยมา ขอบคุณที่เล่าให้ฟังนะครับ",)
    if event.aspect in ("PRIOR", "COMPLETED"):
        if argument(event, "DIRECTION") == "AWAY" and label != "ไปข้างนอก":
            label = f"ไป{label}"
        suffix = "มานี่เองครับ" if event.aspect == "PRIOR" else "เรียบร้อยแล้วนี่เองครับ"
        return "SOCIAL_ACK", f"activity.{activity.lower()}.reported", (f"อ๋อ {label}{suffix}",
                                                                      f"ขอบคุณที่เล่าเรื่อง{label}ให้ฟังครับ")
    return "SOCIAL_ACK", f"activity.{activity.lower()}.plain", (f"อ๋อ เรื่อง{label}นี่เองครับ",
                                                                f"รับทราบเรื่อง{label}ครับ")


def compose(analysis, dialogue, key, recall_name):
    """Select a semantic response before selecting a compatible surface variant."""
    readings = selected_readings(analysis)
    resolution = _resolve(readings, dialogue)
    uncertain_scope = any(issue.reason in ("UNCOVERED_SEGMENT", "AMBIGUOUS_PARSE") for issue in analysis.issues)
    if not uncertain_scope and (question_plan := _question_plan(readings, dialogue, key)):
        plan, descriptor, choices = question_plan
        return plan, resolution, descriptor, choices
    if not uncertain_scope and resolution and dialogue.pending and resolution.question_id == dialogue.pending.id:
        if dialogue.pending.predicate == "NAME_OWNER" and resolution.value in ("ADDRESSEE", "SPEAKER"):
            answer = _BOT_NAME if resolution.value == "ADDRESSEE" else recall_name()
            return _render("DIRECT_ANSWER", "name_owner", (answer,), dialogue.recent_variants), resolution, None, ()
    options = _answer_options(resolution, dialogue.pending)
    if options:
        answer_key = f"{dialogue.pending.predicate.lower()}.{resolution.value.lower()}"
        return _render("SOCIAL_ACK", answer_key, options, dialogue.recent_variants), resolution, None, ()
    if resolution and dialogue.pending and resolution.question_id == dialogue.pending.id and dialogue.pending.shape == "CHOICE":
        selected = next((item.label for item in dialogue.choices if item.id in resolution.target_ids), None)
        if selected:
            return _render("SOCIAL_ACK", "selected_referent", (f"เข้าใจแล้วครับ หมายถึง{selected}",),
                           dialogue.recent_variants), resolution, None, ()
    if not uncertain_scope and (everyday := _everyday_response(readings)):
        strategy, variant, options = everyday
        return _render(strategy, variant, options, dialogue.recent_variants), resolution, None, ()
    answers = []
    for _, reading in readings:
        for frame in reading.frames:
            target = argument(frame, "THEME")
            actor = argument(frame, "ACTOR")
            if (frame.predicate in _BOT_ANSWERS and frame.mode == "QUESTIONED" and frame.source == "DIRECT"
                    and getattr(actor, "status", None) == "RESOLVED" and actor.targets[0].role == "ADDRESSEE"
                    and (frame.predicate == "EAT" or target is None)):
                role, text = _BOT_ANSWERS[frame.predicate]
                answers.append(Answer(frame.predicate, None, role, text))
            if frame.predicate == "COLOR" and frame.mode == "QUESTIONED" and getattr(target, "status", None) == "RESOLVED":
                for fact in dialogue.facts:
                    if fact.target_id == target.targets[0].id and fact.predicate == "COLOR":
                        answers.append(Answer("COLOR", fact.target_id, "VALUE", f"ตามที่คุณบอก เป็นสี{fact.value}ครับ"))
            if frame.predicate == "STORE" and frame.mode == "QUESTIONED" and getattr(target, "status", None) == "RESOLVED":
                item, = target.targets
                if item.label in _CARD_LABELS:
                    answers.append(Answer("STORE", item.id, "VALUE", f"ถ้าหมายถึง{item.label} เก็บในซองได้ครับ"))
            if frame.predicate == "WHY" and argument(frame, "CAUSE"):
                answers.append(Answer("WHY", None, "CAUSE", f"ตามที่คุณเล่า เพราะ{argument(frame, 'CAUSE')}ครับ"))
            if frame.predicate == "REPAIR" and not any(
                act.function in ("REQUEST_INFO", "REQUEST_ACTION") for _, reading in readings for act in reading.acts
            ):
                options = ("ส่วนไหนที่ยังไม่ตรงครับ บอกผมได้ว่าควรแก้ตรงไหน",
                           "ช่วยชี้ส่วนที่ผมเข้าใจคลาดเคลื่อนให้หน่อยได้ไหมครับ?")
                return _render("CONTEXT_CLARIFY", "repair", options, dialogue.recent_variants), resolution, None, ()
            if frame.predicate == "LOSE" and frame.source == "DIRECT" and frame.mode == "ASSERTED":
                item = argument(frame, "THEME")
                if item in ("ไฟล์", "งาน", "รูป") and frame.polarity == "POSITIVE":
                    event = f"{item}หาย" + ("อีกแล้ว" if argument(frame, "RECURRENCE") else "แล้ว")
                    options = (f"เข้าใจครับว่า{event}", f"รับทราบเรื่องที่{event}ครับ")
                    return _render("SOCIAL_ACK", f"loss.{item}", options, dialogue.recent_variants), resolution, None, ()
            if frame.predicate == "HUMOR_EVALUATION" and not uncertain_scope and len(readings) == 1:
                options = ("ฟังดูขำดีนะครับ", "ฟังดูเป็นมุกขำ ๆ นะครับ")
                return _render("SOCIAL_ACK", "humor", options, dialogue.recent_variants), resolution, None, ()
    plan = plan_response(analysis, available_answers=tuple(answers), recent_variants=dialogue.recent_variants)
    return plan, resolution, None, ()
