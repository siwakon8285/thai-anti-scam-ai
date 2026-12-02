"""Compositional clause rules over NFC text. No rules consume conversation state."""

from dataclasses import dataclass, replace
import re
from unicodedata import category

from ._linguistic_context import ContextView, unresolved
from ._linguistic_types import (
    ACT_GOALS, Affect, Argument, Binding, Candidate, DialogueAct, Evidence, Frame,
    Interpretation, Issue, Segment, Span, Target, records,
)


# Match lexical forms only in the slots that license them. A variation changes the
# lexical label, never the source text or any user-provided payload.
_FIRST = ("ผม", "ฉัน", "ดิฉัน", "เรา")
_SECOND = ("คุณ", "เธอ")
_THIRD = ("เพื่อน", "เขา", "เพื่อนผม", "เพื่อนฉัน", "เพื่อนเรา")
_TIME = {"เมื่อวาน": "PAST", "เมื่อกี้": "PAST", "เมื่อครู่": "PAST", "เมื่อก่อน": "PAST",
         "ก่อนหน้านี้": "PAST", "ตอนนี้": "PRESENT", "วันนี้": "PRESENT",
         "พรุ่งนี้": "FUTURE", "คราวหน้า": "FUTURE"}
_MODAL = {"จะ": "INTENDED", "อยาก": "DESIRED", "คง": "POSSIBLE", "ต้อง": "INTENDED"}
_FEEL = {"ดีใจ": "JOY", "เศร้า": "SADNESS", "เสียใจ": "SADNESS", "ผิดหวัง": "DISAPPOINTMENT",
         "เบื่อ": "BOREDOM", "เหนื่อย": "TIREDNESS", "งง": "CONFUSION", "หงุดหงิด": "FRUSTRATION",
         "เซ็ง": "FRUSTRATION"}
_ELONGATED_AFFECT = {"เหนื่อย": "ย", "เบื่อ": "อ"}
_PARTICLES = ("ครับ", "ค่ะ", "คะ", "คับ", "จ้าา", "จ้า", "นะ", "ฮะ", "หน่อย", "จัง")
_WH = ("อะไร", "อารัย", "ไร")
_VARIANTS = {
    "อารัย": "wh.spelling", "ไร": "wh.short", "คับ": "particle.spelling",
    "จ้าา": "particle.elongated", "หวาดดี": "greet.spelling", "หวัดดี": "greet.short",
    "สวัส": "greet.short", "ค้าบ": "particle.spelling",
}
_NEG = ("ยังไม่ได้", "ยังไม่", "ไม่ได้", "ไม่")
_VERBS = {"กิน": "EAT", "ส่ง": "SEND", "แนบ": "ATTACH", "ลบ": "DELETE", "เก็บ": "STORE",
          "สอบผ่าน": "PASS_EXAM", "ชนะ": "WIN", "แพ้": "LOSE"}
_NUMBERS = {"หนึ่ง": 1, "สอง": 2, "สาม": 3, "สี่": 4, "ห้า": 5}
_QUOTES = {"“": "”", '"': '"'}


def _forms(words):
    return "(?:" + "|".join(re.escape(word) for word in sorted(words, key=lambda word: (-len(word), word))) + ")"


_PERSON_FORMS = (*_FIRST, *_SECOND, *_THIRD)
_PERSON = _forms(_PERSON_FORMS)
_PARTICLE = rf"(?:{_forms((*_PARTICLES, 'ค้าบ', 'อะ', 'ว่ะ'))}|ฮะ{{2,8}})"
_ASK = _forms(("ใช่ไหม", "ใช่มั้ย", "หรือเปล่า", "ไหม", "มั้ย", "ปะ"))
_LEAD = rf"(?:(?P<time>{_forms(_TIME)})\s*)?(?:(?P<subject>{_PERSON})\s*)?"
_PREFIX = _LEAD + rf"(?:(?P<negative>{_forms(_NEG)})\s*)?(?:(?P<modal>{_forms(_MODAL)})\s*)?"
_END = rf"(?P<particle>{_PARTICLE})?"
_REQUEST = re.compile(_PREFIX + r"ขอให้\s*")
_REPORT = re.compile(rf"(?:(?P<time>{_forms(_TIME)})\s*)?"
                     rf"(?P<subject>{_PERSON}|(?(time)[เแโใไ]?[ก-ฮ][ก-ฮะ-์]{{0,15}}|(?!.)))"
                     r"\s*(?P<report_verb>บอก|เล่า|ถาม|พูด)ว่า\s*")
_CONDITION = re.compile(r"(?:ถ้า|หาก|สมมติ)\s*")
_SHIFT = re.compile(r"(?:เปลี่ยนเรื่อง|ขอถามเรื่องใหม่)(?:นะ|ครับ|ค่ะ)?(?=\s|$)")
_ACTIVITY = re.compile(rf"(?P<subject>{_PERSON})?\s*(?:ทำ|ช่วย)\s*(?P<wh>{_forms(_WH)})"
                       rf"(?P<capability>ได้(?:บ้าง)?)?(?P<ongoing>อยู่)?{_END}")
_ACTIVITY_STATUS = re.compile(rf"(?P<subject>{_PERSON})?\s*กิน(?P<object>ข้าว)?(?P<status>หรือยัง|ยัง){_END}")
_NAME_HEAD = re.compile(_PREFIX + r"(?P<namecue>ชื่อ)\s*")
_NAME_END = rf"(?P<particle>{_forms(_PARTICLES)})?"
_NAME_QUESTION = re.compile(rf"(?P<wh>{_forms((*_WH, 'ใคร'))}){_NAME_END}")
_NAME_CONFIRM = re.compile(rf"(?P<question>{_ASK}){_NAME_END}$")
_NAME_PARTICLE = re.compile(rf"(?P<particle>{_forms(_PARTICLES)})$")
_CORRECTION = re.compile(rf"(?:{_forms(k for k, v in _TIME.items() if v == 'PAST')}\s*)?"
                         rf"(?:{_forms(_FIRST)}\s*)?(?:บอก|พูด)\s*(?P<error>ชื่อผิด){_END}"
                         r"(?:\s+|,\s*)(?P<repair>จริง\s*ๆ|ที่จริง|ขอแก้ว่า)\s*")
_EVENT = re.compile(
    _PREFIX + rf"(?P<still>ยัง)?(?P<verb>{_forms(_VERBS)})"
    r"(?P<object>อาหาร|ข้าว|รูป|ไฟล์|งาน|จดหมาย|เอกสาร|อีกชุด|ไว้)?"
    rf"(?:ให้(?P<recipient>{_PERSON}|ครู))?"
    rf"(?:(?P<number>{_forms(_NUMBERS)}|[0-9๐-๙]+)(?P<unit>รูป|ใบ|ชุด|ไฟล์|ฉบับ))?"
    rf"(?P<after_neg>ไม่ได้)?(?P<aspect>แล้ว|อยู่)?(?P<question>{_ASK})?"
    rf"(?P<tail>เลย)?{_END}"
)
_AFFECT_WORD = "|".join(f"{word}{char}{{1,8}}" for word, char in _ELONGATED_AFFECT.items())
_AFFECT = re.compile(_PREFIX + rf"(?P<connective>ก็)?(?P<affect>{_AFFECT_WORD}|{_forms(_FEEL)})"
                     rf"(?P<aspect>แล้ว)?(?P<degree>จัง|เลย|มากก{{0,8}})?{_END}\s*"
                     r"(?P<topic>(?P<cause>ที่(?:พลาด|เสีย)|เพราะ)[^\s“”\".!?]+"
                     r"|ที่[^\s“”\".!?]+|ตรง(?:ขั้นตอน)?(?P<task>(?:ส่ง|แนบ)(?:ไฟล์|รูป|งาน)))?"
                     r"(?:\s*(?P<emoji>[🎉😊🙂]))?")
_EXAM_FAILURE = re.compile(_LEAD + rf"(?P<verb>สอบ)(?P<negative>ไม่)ผ่าน{_END}")
_CONFLICT = re.compile(_PREFIX + rf"(?P<verb>ทะเลาะ)กับ(?P<partner>{_PERSON})(?P<aspect>มา|แล้ว)?{_END}")
_COMMUNICATION_ERROR = re.compile(_PREFIX + rf"(?P<verb>(?:พิมพ์|พูด)ผิด){_END}")
_WEATHER = re.compile(rf"(?P<weather>(?:พยากรณ์|ขอดู)อากาศ)(?P<time>{_forms(_TIME)})?"
                      rf"(?P<area>แถวบ้าน|ที่นี่)?(?:ให้)?{_END}")
_REASON = re.compile(rf"(?P<why>ทำไม|เพราะอะไร){_END}")
_REFERENCE = re.compile(rf"(?P<time>{_forms(_TIME)})?\s*"
                        rf"(?P<reference>อันนั้น|ชิ้นนั้น|ใบนั้น|อันนี้)(?P<ask>สี(?:{_forms(_WH)})|เก็บ(?:ไว้)?ได้{_ASK}){_END}")
_SUMMARY = re.compile(rf"(?:ช่วย)?สรุป(?P<reference>เรื่องแรก|เรื่องนั้น|อันนั้น)\s*(?:ได้{_ASK})?{_END}")
_FOLLOWUP = re.compile(rf"แล้ว\s*(?P<subject>{_forms(_SECOND)})\s*ล่ะ{_END}")
_GREETING = re.compile(rf"(?:(?:(?P<english>(?i:hello|hi))\s+)?(?P<greet>สวัสดี|หวัดดี|หวาดดี|สวัส){_END}"
                       rf"|(?P<english_only>(?i:hello|hi))|ดี(?P<shorttail>{_PARTICLE}))"
                       r"(?:\s*[😊🙂👋✨])?")
_FORM_ACTS = (
    (re.compile(rf"ขอบคุณ{_END}"), "THANK"),
    (re.compile(rf"ขอโทษ(?:ที|ด้วย)?{_END}"), "APOLOGIZE"),
    (re.compile(rf"(?:ลาก่อน|บ๊ายบาย|ไปก่อน){_END}"), "CLOSE"),
    (re.compile(rf"คุณ(?:คือใคร|เป็นใคร){_END}"), "REQUEST_INFO"),
)
_SHORT = re.compile(rf"(?P<form>ใช่ไหม|ใช่มั้ย|จริงดิ|จริงเหรอ|ไม่เป็นไร|ไม่ใช่|ใช่|ยัง|เข้าใจแล้ว|โอเค){_END}")
_REJECT_WORDING = re.compile(rf"(?P<form>ไม่ใช่(?:แบบนั้น|อย่างนั้น)){_END}")
_MIXED_TONE = re.compile(r"(?P<praise>เก่งมาก|ดีมากเลย)\s+"
                          r"(?P<event>ทำ(?P<object>ไฟล์|รูป|งาน)(?:ผม|ฉัน|เรา)?หาย(?:อีก)?แล้ว)"
                          r"\s+(?P<emoji>[🙃😅])")


@dataclass(frozen=True, slots=True)
class TextView:
    raw: str
    nfc: str
    raw_offset: int | None

    def evidence(self, start, end, kind="LEXEME", class_id=None):
        span = Span("NFC", start, end)
        raw_span = None
        if self.raw_offset is not None:
            left, right = start + self.raw_offset, end + self.raw_offset
            if self.raw[left:right] == self.nfc[start:end]:
                raw_span = Span("RAW", left, right)
        token = self.nfc[start:end]
        transform = _VARIANTS.get(token)
        if class_id == "PARTICLE" and token.startswith("ฮะะ"):
            transform = "particle.elongated"
        if class_id == "AFFECT" and token not in _FEEL:
            transform = "affect.elongated"
        return Evidence(kind, "CURRENT", span, raw_span, form_id=token if class_id else None,
                        transform_id=transform if class_id else None, class_id=class_id)


@dataclass(frozen=True, slots=True)
class Scope:
    kind: str = "ROOT"
    parent: str | None = None
    source: str = "DIRECT"
    mode: str | None = None
    attribution: Binding | None = None
    inherited_actor: Binding | None = None
    question_mark: int | None = None
    reaction: Evidence | None = None


@dataclass(frozen=True, slots=True)
class Reading:
    segments: tuple[Segment, ...] = ()
    candidates: tuple[Candidate, ...] = ()


class Clause:
    """A source region shared by lexical matching and frame construction."""

    __slots__ = ("view", "scope", "segment", "text", "offset")

    def __init__(self, view, start, end, scope):
        self.view = view
        self.scope = scope
        self.offset = start
        self.text = view.nfc[start:end]
        marked_end = end + (end == scope.question_mark)
        self.segment = Segment(f"s{start}_{marked_end}_{scope.kind.lower()}", Span("NFC", start, marked_end),
                               scope.kind, scope.parent, scope.attribution)

    def evidence(self, match, group, kind="LEXEME", class_id=None, *, shift=0):
        if group not in match.re.groupindex or match[group] is None:
            return ()
        start, end = match.span(group)
        return (self.view.evidence(self.offset + shift + start, self.offset + shift + end, kind, class_id),)

    def cue(self, kind="SCOPE"):
        return self.view.evidence(self.segment.span.start, self.segment.span.end, kind)

    def question_evidence(self):
        if self.scope.question_mark is None:
            return ()
        mark = self.scope.question_mark
        return (self.view.evidence(mark, mark + 1, "SCOPE", "QUESTION_MARK"),)

    def frame(self, predicate, arguments=(), *, mode="ASSERTED", polarity="POSITIVE", **fields):
        frame_id = f"{self.segment.id}.{predicate.lower()}"
        if not (self.scope.kind == "CONSEQUENT" and mode in ("QUESTIONED", "REQUESTED")):
            mode = self.scope.mode or mode
        return Frame(frame_id, self.segment.id, predicate, arguments, mode, self.scope.source,
                     polarity=polarity, negates=frame_id if polarity == "NEGATIVE" else None, **fields)

    def act(self, function, frame=None, target=None, evidence=()):
        return DialogueAct(function, self.segment.id, None if frame is None else frame.id, target,
                           dict(ACT_GOALS)[function], evidence or (self.cue(),))

    def read(self, rule, *, acts=(), frames=(), affects=(), evidence=(), issues=(), topic=None):
        meaning = Interpretation(acts, frames, affects, topic, issues)
        has_context = any(isinstance(item, Evidence) and item.origin != "CURRENT"
                          for item in records((meaning, evidence)))
        candidate = Candidate(
            f"{self.segment.id}.{rule}", rule, (self.segment.id,), meaning,
            tuple(dict.fromkeys(evidence or (self.cue(),))), ("CLAUSE_SCOPE",),
            ("SAME_SESSION_GENERATION", "ADJACENT_CONTEXT") if has_context else (),
            None, "READ_CONTEXT" if has_context else "NONE", None, None,
        )
        return Reading((self.segment,), (candidate,))


def _person(clause, match, group="subject", default=None, *, grounding=()):
    token = match.groupdict().get(group)
    if not token and default is None:
        return unresolved()
    source = clause.scope.source
    evidence = (clause.evidence(match, group, "EXPLICIT_ROLE", "PARTICIPANT")
                if token else (clause.cue("ELLIPSIS"), *grounding))
    if token in _FIRST or not token and default == "SPEAKER":
        if source == "QUOTED" and clause.scope.attribution is not None:
            return replace(clause.scope.attribution, evidence=evidence)
        if source == "REPORTED":
            return unresolved()
        return Binding("RESOLVED", (Target("speaker", "PERSON", "CURRENT", role="SPEAKER"),),
                       "EXPLICIT_TARGET" if token else "GRAMMATICAL_ROLE", evidence)
    if token in _SECOND or not token and default == "ADDRESSEE":
        return Binding("RESOLVED", (Target("addressee", "PERSON", "CURRENT", role="ADDRESSEE"),),
                       "EXPLICIT_TARGET" if token else "GRAMMATICAL_ROLE", evidence)
    relation = ("FRIEND_OF", "speaker") if token in ("เพื่อนผม", "เพื่อนฉัน", "เพื่อนเรา") else None
    target = Target("third_party", "PERSON", "CURRENT", role="THIRD_PARTY", label=token, relation=relation)
    return Binding("RESOLVED", (target,), "EXPLICIT_TARGET", evidence)


def _features(clause, match, *, mode="ASSERTED"):
    negative = match.groupdict().get("negative") or match.groupdict().get("after_neg")
    aspect = match.groupdict().get("aspect")
    if negative and (negative.startswith("ยัง") or match.groupdict().get("after_neg")):
        aspect = "NOT_YET"
    else:
        aspect = {"แล้ว": "COMPLETED", "มา": "COMPLETED", "อยู่": "ONGOING"}.get(aspect)
    modal = match.groupdict().get("modal")
    if mode == "ASSERTED" and modal:
        mode = _MODAL[modal]
    evidence = tuple(item for key, kind in (("negative", "SCOPE"), ("after_neg", "SCOPE"), ("still", "SCOPE"), ("modal", "SCOPE"),
                                            ("time", "LEXEME"), ("aspect", "SCOPE"), ("question", "SCOPE"))
                     for item in clause.evidence(match, key, kind))
    return dict(mode=mode, aspect=aspect, time=_TIME.get(match.groupdict().get("time")),
                polarity="NEGATIVE" if negative else "POSITIVE", evidence=evidence)


def _name(clause, correction=None):
    head = _NAME_HEAD.match(clause.text, correction.end() if correction else 0)
    if head is None:
        return None
    rest = clause.text[head.end():]
    if not rest:
        return None
    query = _NAME_QUESTION.fullmatch(rest)
    ask = _NAME_CONFIRM.search(rest)
    particle = _NAME_PARTICLE.search(rest)
    owner = _person(clause, head)
    arguments = (Argument("OWNER", owner, owner.evidence),)
    cues = clause.evidence(head, "namecue", class_id="NAME") + owner.evidence
    mark = clause.question_evidence()
    mode = "QUESTIONED" if query or ask or mark else "ASSERTED"
    if query:
        cues += clause.evidence(query, "wh", class_id="WH_THING", shift=head.end())
    else:
        body = rest[:ask.start() if ask else particle.start() if particle and particle.start() > 0 else len(rest)]
        start = head.end()
        if body[:1] in _QUOTES:
            if len(body) < 3 or body[-1] != _QUOTES[body[0]] or body[-1] in body[1:-1]:
                return None
            start += 1
            body = body[1:-1]
        elif any(char.isspace() for char in body):
            return None
        if not _name_value(body):
            return None
        name_evidence = clause.view.evidence(clause.offset + start, clause.offset + start + len(body), class_id="NAME_VALUE")
        arguments += (Argument("VALUE", body, (name_evidence,)),)
        cues += (name_evidence,)
        if ask:
            cues += clause.evidence(ask, "question", "SCOPE", shift=head.end())
    features = _features(clause, head, mode=mode)
    frame = clause.frame("NAME", arguments, requested_role="VALUE" if mode == "QUESTIONED" else None, **features)
    function = "REQUEST_INFO" if mode == "QUESTIONED" else "STATE"
    if correction:
        if (frame.source != "DIRECT" or frame.mode != "ASSERTED" or frame.polarity != "POSITIVE"
                or not owner.targets or owner.targets[0].role != "SPEAKER"):
            return None
        function = "CORRECT"
        cues += clause.evidence(correction, "error", "SCOPE") + clause.evidence(correction, "repair", "SCOPE")
    acts = () if clause.scope.kind == "CONDITION" else (clause.act(function, frame, evidence=cues),)
    issues = (Issue("AMBIGUOUS_PARSE", clause.segment.id, mark),) if mark and not (query or ask) else ()
    return clause.read("name.statement", acts=acts, frames=(frame,), evidence=cues + features["evidence"] + mark,
                       issues=issues)


def _name_value(value):
    if not value or not any(char.isalpha() for char in value):
        return False
    return all(category(char)[0] in ("L", "M") or char in (" ", "-", "'", "’") for char in value)


def _activity(clause):
    match = _ACTIVITY.fullmatch(clause.text)
    if match:
        predicate = "CAPABILITY" if match["capability"] else "DO_ACTIVITY"
        if match["capability"] and match["ongoing"]:
            return None
        rule = "ask.capability" if match["capability"] else "ask.activity"
        actor = _person(clause, match, default="ADDRESSEE")
        evidence = (clause.evidence(match, "wh", class_id="WH_THING")
                    + clause.evidence(match, "capability", "SCOPE")
                    + clause.evidence(match, "particle", class_id="PARTICLE") + actor.evidence)
        frame = clause.frame(predicate, (Argument("ACTOR", actor, actor.evidence),), mode="QUESTIONED",
                             requested_role="VALUE" if predicate == "CAPABILITY" else "THEME",
                             aspect="ONGOING" if match["ongoing"] else None, evidence=evidence)
        return clause.read(rule, acts=(clause.act("REQUEST_INFO", frame),), frames=(frame,), evidence=evidence)

    match = _ACTIVITY_STATUS.fullmatch(clause.text)
    if match:
        actor = _person(clause, match, default="ADDRESSEE")
        args = (Argument("ACTOR", actor, actor.evidence),)
        if match["object"]:
            args += (Argument("THEME", match["object"], clause.evidence(match, "object")),)
        evidence = clause.evidence(match, "status", "SCOPE") + actor.evidence
        frame = clause.frame("EAT", args, mode="QUESTIONED", requested_role="VALUE", evidence=evidence)
        return clause.read("event.aspect", acts=(clause.act("REQUEST_INFO", frame),), frames=(frame,), evidence=evidence)
    return None


def _event(clause, match):
    if match["still"] and (not match["after_neg"] or match["negative"]):
        return None
    predicate = _VERBS[match["verb"]]
    mark = clause.question_evidence()
    default = "ADDRESSEE" if match["question"] or mark or clause.scope.mode == "REQUESTED" else None
    features = _features(clause, match, mode="QUESTIONED" if match["question"] or mark else "ASSERTED")
    achievement = (predicate in ("PASS_EXAM", "WIN") and features["mode"] == "ASSERTED"
                   and features["polarity"] == "POSITIVE" and features["time"] != "FUTURE")
    grounding = ()
    if achievement and features["aspect"] is None:
        features["aspect"] = "COMPLETED"
    if (achievement and features["aspect"] == "COMPLETED" and clause.scope.reaction is not None
            and clause.scope.source == "DIRECT" and clause.scope.mode is None):
        default, grounding = "SPEAKER", (clause.scope.reaction,)
    actor = _person(clause, match, default=default, grounding=grounding)
    args = [Argument("ACTOR", actor, actor.evidence)]
    if match["still"] and match["after_neg"]:
        args.append(Argument("OBSTACLE", "ACTION_NOT_POSSIBLE_YET",
                             clause.evidence(match, "still", "SCOPE") + clause.evidence(match, "after_neg", "SCOPE")))
    if match["object"]:
        args.append(Argument("THEME", match["object"], clause.evidence(match, "object")))
    if match["recipient"]:
        recipient = _person(clause, match, "recipient")
        args.append(Argument("RECIPIENT", recipient, recipient.evidence))
    if match["number"]:
        number = _NUMBERS.get(match["number"])
        if number is None:
            # Leave very long digit sequences as unsupported rather than relying
            # on the interpreter's configurable integer-string conversion limit.
            digits = match["number"]
            if len(digits) > 12:
                return None
            number = int(digits)
        args.append(Argument("QUANTITY", (number, match["unit"]), clause.evidence(match, "number")
                             + clause.evidence(match, "unit")))
    question = bool(match["question"] or mark)
    frame = clause.frame(predicate, tuple(args), requested_role="VALUE" if question else None, **features)
    function = "REQUEST_INFO" if question else "STATE"
    if (achievement and frame.mode == "ASSERTED"
            and actor.status == "RESOLVED" and actor.targets[0].role == "SPEAKER"):
        function = "SHARE"
    acts = () if clause.scope.kind in ("CONDITION", "EMBEDDED") and clause.scope.mode else (clause.act(function, frame),)
    return clause.read("event.aspect", acts=acts, frames=(frame,),
                       evidence=clause.evidence(match, "verb", class_id="PREDICATE")
                       + features["evidence"] + actor.evidence + mark)


def _affect(clause, match):
    reaction = (match["degree"] and (match["cause"] or match["task"]) and clause.scope.source == "DIRECT"
                and clause.scope.mode is None and not match["negative"] and not match["modal"]
                and not clause.scope.question_mark)
    grounding = clause.evidence(match, "topic", "BINDING") if reaction else ()
    owner = _person(clause, match, default="SPEAKER" if reaction else None, grounding=grounding)
    if not match["subject"] and clause.scope.inherited_actor is not None:
        owner = replace(clause.scope.inherited_actor,
                        evidence=clause.scope.inherited_actor.evidence + (clause.cue("ELLIPSIS"),))
    evidence = (clause.evidence(match, "affect", class_id="AFFECT")
                + clause.evidence(match, "degree", class_id="DEGREE")
                + clause.evidence(match, "particle", class_id="PARTICLE")
                + clause.evidence(match, "connective", class_id="CONNECTIVE"))
    args = (Argument("EXPERIENCER", owner, owner.evidence),)
    if match["topic"]:
        args += (Argument("THEME", match["topic"], clause.evidence(match, "topic")),)
    if match["task"]:
        args += (Argument("TASK", match["task"], clause.evidence(match, "task")),)
    mark = clause.question_evidence()
    features = _features(clause, match, mode="QUESTIONED" if mark else "ASSERTED")
    frame = clause.frame("FEEL", args, **features)
    token = match["affect"]
    lexical = token if token in _FEEL else next(word for word in _ELONGATED_AFFECT if token.startswith(word))
    mood = Affect(_FEEL[lexical], "EXPLICIT", frame.id, owner, evidence)
    function = "REQUEST_INFO" if mark else "SHARE" if reaction and not match["subject"] else "STATE"
    return clause.read("affect.state", acts=(clause.act(function, frame),),
                       frames=(frame,), affects=(mood,), evidence=evidence + owner.evidence + features["evidence"] + mark)


def _scoped_event(clause):
    match = _EXAM_FAILURE.fullmatch(clause.text)
    partner = ()
    if match:
        predicate = "PASS_EXAM"
    elif match := _COMMUNICATION_ERROR.fullmatch(clause.text):
        predicate = "COMMUNICATION_ERROR"
    else:
        match = _CONFLICT.fullmatch(clause.text)
        if not match:
            return None
        predicate = "CONFLICT"
        participant = _person(clause, match, "partner")
        partner = (Argument("PARTNER", participant, participant.evidence),)
    actor = _person(clause, match)
    mark = clause.question_evidence()
    features = _features(clause, match, mode="QUESTIONED" if mark else "ASSERTED")
    frame = clause.frame(predicate, (Argument("ACTOR", actor, actor.evidence), *partner), **features)
    acts = () if clause.scope.kind == "CONDITION" else (clause.act("REQUEST_INFO" if mark else "STATE", frame),)
    return clause.read("event.aspect", acts=acts, frames=(frame,),
                       evidence=clause.evidence(match, "verb") + features["evidence"] + mark)


def _weather(clause):
    match = _WEATHER.fullmatch(clause.text)
    if not match:
        return None
    evidence = clause.evidence(match, "weather") + clause.evidence(match, "time") + clause.evidence(match, "area")
    frame = clause.frame("WEATHER", mode="REQUESTED", time=_TIME.get(match["time"]), requested_role="VALUE",
                         evidence=evidence)
    return clause.read("ask.weather", acts=(clause.act("REQUEST_ACTION", frame),), frames=(frame,), evidence=evidence)


def _short(clause, match, context):
    form = match["form"]
    base = clause.evidence(match, "form", class_id="SHORT_ACT")
    if form == "ไม่เป็นไร":
        previous, target = context.previous()
        topic = None if context.snapshot is None else context.snapshot.topic
        offer = previous is not None and previous.function == "REQUEST_INFO" and (
            (previous.frame is not None and previous.frame.predicate == "OFFER_HELP")
            or (topic is not None and topic.id == "help_offer")
        )
        if previous is not None and (previous.function == "APOLOGIZE" or offer):
            function = "ACKNOWLEDGE" if previous.function == "APOLOGIZE" else "DENY"
            return clause.read("social.ack", acts=(clause.act(function, target=target, evidence=base),), evidence=base)
        candidates = tuple(clause.read(f"social.{function.lower()}",
                                       acts=(clause.act(function, target=target, evidence=base),),
                                       evidence=base).candidates[0] for function in ("ACKNOWLEDGE", "DENY"))
        return Reading((clause.segment,), candidates)

    if form in ("โอเค", "เข้าใจแล้ว"):
        return clause.read("social.ack", acts=(clause.act("ACKNOWLEDGE", evidence=base),), evidence=base)
    if form == "ยัง":
        target = context.pending("ACTIVITY_STATUS")
        frame = clause.frame("ACTIVITY_STATUS", (Argument("THEME", target),), aspect="NOT_YET",
                             polarity="NEGATIVE", evidence=base)
        return clause.read("act.short_answer", acts=(clause.act("ANSWER", frame, target, evidence=base),),
                           frames=(frame,), evidence=base)
    target = context.pending("YES_NO")
    if form in ("ใช่ไหม", "ใช่มั้ย", "จริงดิ", "จริงเหรอ"):
        frame = clause.frame("CONFIRM_PROPOSITION", (Argument("CONTENT", target),), mode="QUESTIONED", evidence=base)
        return clause.read("ask.confirm", acts=(clause.act("REQUEST_INFO", frame, target, evidence=base),),
                           frames=(frame,), evidence=base)
    function = "AFFIRM" if form == "ใช่" else "DENY"
    return clause.read("act.short_answer", acts=(clause.act(function, target=target, evidence=base),), evidence=base)


def _reference(clause, context):
    match = _REFERENCE.fullmatch(clause.text) or _SUMMARY.fullmatch(clause.text)
    if match is None:
        return None
    request = "ask" not in match.groupdict()
    kind = "TOPIC" if request else "OBJECT"
    predicate = "SUMMARIZE" if request else "COLOR" if match["ask"].startswith("สี") else "STORE"
    target = context.referent(kind)
    evidence = clause.evidence(match, "reference", "BINDING", "REFERENCE") + clause.evidence(match, "time")
    frame = clause.frame(predicate, (Argument("THEME", target, evidence),), requested_role=None if request else "VALUE",
                         mode="REQUESTED" if request else "QUESTIONED", time=_TIME.get(match.groupdict().get("time")),
                         evidence=evidence)
    return clause.read("ref.followup", acts=(clause.act("REQUEST_ACTION" if request else "REQUEST_INFO", frame, target),),
                       frames=(frame,), evidence=evidence)


def _followup(clause, match, context):
    previous, target = context.previous()
    frames = ()
    cue = clause.cue("ELLIPSIS")
    frame = None
    if previous is not None and previous.frame is not None and previous.frame.predicate in ("CAPABILITY", "DO_ACTIVITY"):
        actor = _person(clause, match)
        arguments = (Argument("ACTOR", actor, actor.evidence),) + tuple(
            arg for arg in previous.frame.arguments if arg.role == "THEME" and type(arg.value) is str
        )
        frame = clause.frame(previous.frame.predicate, arguments, mode="QUESTIONED",
                             requested_role=previous.frame.requested_role or "VALUE", evidence=(cue,))
        frames = (frame,)
    elif previous is not None:
        target = unresolved("INCOMPATIBLE_TARGET")
    return clause.read("ref.followup", acts=(clause.act("REQUEST_INFO", frame, target, (cue,)),), frames=frames,
                       evidence=(cue,))


def _simple(clause, context):
    match = _GREETING.fullmatch(clause.text)
    if match:
        cues = (clause.evidence(match, "greet", class_id="GREET") + clause.evidence(match, "particle", class_id="PARTICLE")
                + clause.evidence(match, "shorttail", class_id="PARTICLE")
                + clause.evidence(match, "english", class_id="GREET") + clause.evidence(match, "english_only", class_id="GREET"))
        return clause.read("greet.form", acts=(clause.act("GREET", evidence=cues),), evidence=cues)
    for pattern, action in _FORM_ACTS:
        if pattern.fullmatch(clause.text):
            if action == "REQUEST_INFO":
                frame = clause.frame("IDENTITY", mode="QUESTIONED", requested_role="VALUE")
                return clause.read("ask.identity", acts=(clause.act(action, frame),), frames=(frame,))
            return clause.read("social.ack", acts=(clause.act(action),))
    if _SHIFT.fullmatch(clause.text):
        return clause.read("topic.switch", acts=(clause.act("SWITCH_TOPIC"),))
    match = _SHORT.fullmatch(clause.text)
    if match:
        return _short(clause, match, context)
    match = _REJECT_WORDING.fullmatch(clause.text)
    if match:
        evidence = clause.evidence(match, "form", class_id="SHORT_ACT")
        return clause.read("social.deny", acts=(clause.act("DENY", evidence=evidence),), evidence=evidence)
    match = _FOLLOWUP.fullmatch(clause.text)
    if match:
        return _followup(clause, match, context)
    match = _REASON.fullmatch(clause.text)
    if match:
        cues = clause.evidence(match, "why", class_id="WH_REASON")
        target = unresolved()
        frame = clause.frame("WHY", (Argument("THEME", target),), mode="QUESTIONED", requested_role="CAUSE",
                             evidence=cues)
        return clause.read("ask.reason", acts=(clause.act("REQUEST_INFO", frame, target, cues),), frames=(frame,),
                           evidence=cues)
    match = _MIXED_TONE.fullmatch(clause.text)
    if match:
        cues = tuple(item for group in ("praise", "event", "emoji") for item in clause.evidence(match, group))
        frame = clause.frame("LOSE", (Argument("THEME", match["object"]),), aspect="COMPLETED", evidence=cues[1:2])
        ambiguous = Affect(None, "INFERRED", frame.id, unresolved(), cues)
        return clause.read("affect.state", acts=(clause.act("STATE", frame),), frames=(frame,), affects=(ambiguous,),
                           evidence=cues, issues=(Issue("AMBIGUOUS_PARSE", clause.segment.id, cues),))
    correction = _CORRECTION.match(clause.text)
    if correction:
        return _name(clause, correction)
    matched = _activity(clause) or _name(clause) or _reference(clause, context) or _weather(clause) or _scoped_event(clause)
    if matched:
        return matched
    match = _AFFECT.fullmatch(clause.text)
    if match:
        return _affect(clause, match)
    match = _EVENT.fullmatch(clause.text)
    if match:
        return _event(clause, match)
    return None


def _trim(text, start, end):
    while start < end and text[start].isspace():
        start += 1
    while end > start and text[end - 1].isspace():
        end -= 1
    return start, end


def _outside_quotes(text, start, end):
    close = None
    for index in range(start, end):
        char = text[index]
        if close is not None:
            if char == close:
                close = None
        elif char in _QUOTES:
            close = _QUOTES[char]
        else:
            yield index


def _sentences(text, start, end):
    for index in _outside_quotes(text, start, end):
        if text[index] in "!?.\n":
            yield start, index
            start = index + 1
    yield start, end


def _seams(text, start, end):
    """Return whitespace and explicit coordination boundaries outside quotes."""
    for index in _outside_quotes(text, start, end):
        if index > start and not text[index - 1].isspace() and text.startswith("แต่", index, end):
            right = index + len("แต่")
            if right < end:
                yield index, right
        if text[index].isspace() and (index == start or not text[index - 1].isspace()):
            left, right = index, index + 1
            while right < end and text[right].isspace():
                right += 1
            if text.startswith("แต่", right, end):
                right += len("แต่")
            if right < end:
                yield left, right


def _combine(*readings):
    return Reading(tuple(segment for reading in readings for segment in reading.segments),
                   tuple(candidate for reading in readings for candidate in reading.candidates))


def _with_issue(reading, issue):
    candidate, *rest = reading.candidates
    amended = replace(candidate, interpretation=replace(candidate.interpretation,
                      issues=(*candidate.interpretation.issues, issue)))
    return Reading(reading.segments, (amended, *rest))


def _add_cue(reading, cue):
    return Reading(reading.segments, tuple(replace(candidate, evidence=(*candidate.evidence, cue))
                                          for candidate in reading.candidates))


def _implied_actor(reading):
    # Only a speaker explicitly established by an adjacent asserted achievement
    # is carried into a source-less emotional reaction in the same turn.
    for candidate in reversed(reading.candidates):
        for frame in candidate.interpretation.frames:
            if (frame.source == "DIRECT" and frame.mode == "ASSERTED" and frame.predicate in ("PASS_EXAM", "WIN")
                    and frame.polarity == "POSITIVE" and frame.aspect == "COMPLETED" and frame.time != "FUTURE"):
                return next((arg.value for arg in frame.arguments if arg.role == "ACTOR"
                             and arg.value.status == "RESOLVED" and arg.value.targets[0].role == "SPEAKER"), None)
    return None


class Grammar:
    """Segment clauses first, then analyze each in its own attribution and scope."""

    __slots__ = ("view",)

    def __init__(self, view):
        self.view = view

    def collect(self, context):
        return self.chain(0, len(self.view.nfc), ContextView(context))

    def unknown(self, start, end, scope):
        return Reading((Clause(self.view, start, end, scope).segment,))

    def chain(self, start, end, context, scope=Scope()):
        text = self.view.nfc
        readings = []
        limit = end
        parts = tuple(_sentences(text, start, limit))
        previous = None
        for index, (start, end) in enumerate(parts):
            mark = end if end < limit and text[end] == "?" else None
            reaction = None
            if scope.source == "DIRECT" and index + 1 < len(parts) and text[end:end + 1] == "!":
                adjacent_start, adjacent_end = _trim(text, *parts[index + 1])
                affect = _AFFECT.fullmatch(text[adjacent_start:adjacent_end])
                if (affect and affect["affect"] == "ดีใจ" and affect["degree"]
                        and not any(affect[key] for key in ("subject", "negative", "modal", "time", "topic"))
                        and text[adjacent_end:adjacent_end + 1] != "?"):
                    reaction = self.view.evidence(adjacent_start, adjacent_end, "ELLIPSIS")
            current_start, current_end = _trim(text, start, end)
            affect = _AFFECT.fullmatch(text[current_start:current_end])
            actor = (_implied_actor(previous) if previous and text[start - 1:start] == "!" and affect
                     and affect["affect"] == "ดีใจ" and not affect["negative"] and mark is None else None)
            part, context = self.compose(start, end, context, replace(scope, question_mark=mark, reaction=reaction,
                                                                     inherited_actor=actor or scope.inherited_actor))
            readings.append(part)
            previous = part
        return _combine(*readings)

    def compose(self, start, end, context, scope):
        text = self.view.nfc
        readings = []
        while start < end:
            start, end = _trim(text, start, end)
            if start == end:
                break
            shift = _SHIFT.match(text, start, end)
            if shift:
                readings.append(self.unit(start, shift.end(), context, scope))
                context = replace(context, switched=True)
                start = shift.end()
                continue
            if conditional := self.condition(start, end, context, scope):
                readings.append(conditional)
                break
            whole = self.unit(start, end, context, scope)
            if whole:
                readings.append(whole)
                break

            # Where whitespace can be either intra-clause or a boundary, accept a
            # split only when each side begins with a licensed construction.
            for left, right in _seams(text, start, end):
                first = self.unit(start, left, context, replace(scope, question_mark=None))
                if first is None:
                    continue
                next_scope = replace(scope, kind="COORDINATE", inherited_actor=_implied_actor(first))
                right, _ = _trim(text, right, end)
                if not self.starts_clause(right, end, context, next_scope):
                    continue
                readings.append(first)
                start, scope = right, next_scope
                break
            else:
                readings.append(self.unknown(start, end, scope))
                break
        return _combine(*readings), context

    def starts_clause(self, start, end, context, scope):
        text = self.view.nfc
        if self.unit(start, end, context, scope) is not None or _SHIFT.match(text, start, end):
            return True
        return any(self.unit(start, left, context, scope) is not None for left, _ in _seams(text, start, end))

    def unit(self, start, end, context, scope):
        if start >= end:
            return None
        clause = Clause(self.view, start, end, scope)
        report = _REPORT.match(clause.text)
        if report and scope.source == "DIRECT":
            return self.report(clause, report, context)
        request = _REQUEST.match(clause.text)
        if request and scope.mode != "REQUESTED":
            return self.request(clause, request, context)
        return _simple(clause, context)

    def report(self, clause, match, context):
        subject = match["subject"]
        if subject in _PERSON_FORMS:
            speaker = _person(clause, match)
        else:
            if (any(marker in subject for marker in (*_NEG, *_MODAL, "อาจ", "น่าจะ", "กำลัง", "คนที่"))
                    or subject.startswith(_PERSON_FORMS)):
                return None
            # The reporting construction licenses a source mention; its shape
            # alone cannot distinguish a person's name from a news source.
            evidence = clause.evidence(match, "subject", class_id="REPORTER_FORM")
            speaker = replace(unresolved(), evidence=evidence)
        features = _features(clause, match)
        frame = clause.frame("REPORT", (Argument("ACTOR", speaker, speaker.evidence),), **features)
        utterance = clause.read("event.scoped", acts=(clause.act("STATE", frame),), frames=(frame,),
                                evidence=speaker.evidence + features["evidence"] + clause.evidence(match, "report_verb"))
        child_start = clause.offset + match.end()
        child_end = clause.offset + len(clause.text)
        payload = clause.view.nfc[child_start:child_end]
        if not payload:
            return _with_issue(utterance, Issue("UNCOVERED_SEGMENT", clause.segment.id))
        quote = _QUOTES.get(payload[0])
        if quote:
            close = payload.find(quote, 1)
            if 0 <= close < len(payload) - 1:
                return None
            if close < 0:
                return _with_issue(utterance, Issue("AMBIGUOUS_PARSE", clause.segment.id, (clause.cue(),)))
            quote_scope = Scope("QUOTE", clause.segment.id, "QUOTED", attribution=speaker)
            quoted = Clause(self.view, child_start, child_end, quote_scope).segment
            inner = self.chain(child_start + 1, child_end - 1, ContextView(None),
                               replace(quote_scope, kind="COORDINATE", parent=quoted.id))
            if not inner.segments:
                utterance = _with_issue(utterance, Issue("UNCOVERED_SEGMENT", quoted.id))
            return _combine(utterance, Reading((quoted,)), inner)
        child = self.chain(child_start, child_end, ContextView(None),
                           Scope("EMBEDDED", clause.segment.id, "REPORTED", attribution=speaker))
        return _combine(utterance, child)

    def request(self, clause, match, context):
        actor = _person(clause, match, default="ADDRESSEE")
        features = _features(clause, match)
        frame = clause.frame("REQUEST", (Argument("ACTOR", actor, actor.evidence),), **features)
        function = "STATE" if frame.polarity == "NEGATIVE" else "REQUEST_ACTION"
        parent = clause.read("event.scoped", acts=(clause.act(function, frame),), frames=(frame,),
                             evidence=actor.evidence + features["evidence"])
        start = clause.offset + match.end()
        end = clause.offset + len(clause.text)
        if start == end:
            return _with_issue(parent, Issue("UNCOVERED_SEGMENT", clause.segment.id))
        child = self.unit(start, end, context, Scope("EMBEDDED", clause.segment.id, clause.scope.source, "REQUESTED",
                                                     clause.scope.attribution))
        return _combine(parent, child or self.unknown(start, end, Scope("EMBEDDED", clause.segment.id)))

    def condition(self, start, end, context, scope):
        text = self.view.nfc
        marker = _CONDITION.match(text, start, end)
        if marker is None:
            return None
        # A conditional antecedent does not import authority to write or assert facts.
        antecedent = replace(scope, kind="CONDITION", mode="HYPOTHETICAL", question_mark=None)
        cue = self.view.evidence(start, marker.end(), "SCOPE")
        splits = tuple(_seams(text, marker.end(), end))
        if not splits:
            splits = tuple((index, index) for index in _outside_quotes(text, marker.end(), end)
                           if text.startswith(("คง", "จะ"), index, end))
        for left, right in splits:
            condition = self.unit(marker.end(), left, context, antecedent)
            if condition is None:
                continue
            right, _ = _trim(text, right, end)
            if (marker[0].strip() == "สมมติ" and text[left:right].strip() == "แต่"
                    and scope.source == "DIRECT" and scope.mode is None
                    and any(frame.predicate == "NAME" for candidate in condition.candidates
                            for frame in candidate.interpretation.frames)):
                head = _NAME_HEAD.match(text, right, end)
                if head and head["subject"] and head["negative"] and not head["modal"]:
                    contrast = _name(Clause(self.view, right, end, replace(scope, kind="COORDINATE")))
                    if contrast and contrast.candidates[0].interpretation.frames[0].mode == "ASSERTED":
                        return _combine(_add_cue(condition, cue), contrast)
            consequent = self.unit(right, end, context, replace(scope, kind="CONSEQUENT", mode="HYPOTHETICAL"))
            if consequent:
                return _combine(_add_cue(condition, cue), consequent)
        standalone = self.unit(marker.end(), end, context, antecedent)
        if standalone:
            return _with_issue(_add_cue(standalone, cue),
                               Issue("UNCOVERED_SEGMENT", standalone.segments[0].id, (cue,)))
        return None
