"""Frozen R2 inputs and independent projections for TASK-021-R3."""

from dataclasses import dataclass
from importlib import import_module


ANALYZER = "thai_ai.linguistic_analyzer"
PLANNER = "thai_ai.response_planner"


def require_module(test, name):
    try:
        return import_module(name)
    except ModuleNotFoundError as exc:
        if exc.name != name:
            raise
        raise test.failureException(f"MISSING_IMPLEMENTATION: {name}") from None


@dataclass(frozen=True)
class BindingExpected:
    status: str
    reason: str | None = None
    target_ids: tuple[str, ...] = ()
    role: str | None = None
    turn_id: str | None = None
    relation: tuple[str, str] | None = None


def resolved(*, target_id=None, role=None, turn_id=None, relation=None):
    return BindingExpected(
        "RESOLVED", target_ids=() if target_id is None else (target_id,),
        role=role, turn_id=turn_id, relation=relation,
    )


def missing(reason="MISSING_TARGET"):
    return BindingExpected("UNRESOLVED", reason)


CARDS = BindingExpected("AMBIGUOUS", "MULTIPLE_TARGETS", ("card_forest", "card_sea"), turn_id="t4")
SPEAKER = resolved(role="SPEAKER")
ADDRESSEE = resolved(role="ADDRESSEE")
OTHER = resolved(role="THIRD_PARTY")
FRIEND = resolved(role="THIRD_PARTY", relation=("FRIEND_OF", "speaker"))


@dataclass(frozen=True)
class FrameExpected:
    predicate: str
    attributes: tuple = ()
    arguments: tuple = ()
    missing_roles: tuple[str, ...] = ()
    segment_kind: str | None = None


def frame(predicate, *, roles=(), absent=(), segment=None, **attributes):
    return FrameExpected(predicate, tuple(attributes.items()), roles, absent, segment)


@dataclass(frozen=True)
class CueExpected:
    text: str
    nfc: tuple[int, int] | None = None
    raw: tuple[int, int] | None = None
    no_projection: bool = False
    kind: str | None = None
    class_id: str | None = None
    transformed: bool = False


@dataclass(frozen=True)
class AffectExpected:
    kind: str | None
    basis: str
    owner: BindingExpected
    time: str | None
    polarity: str | None = None
    source: str | None = None


@dataclass(frozen=True)
class Case:
    id: str
    text: str
    status: str
    acts: tuple[str, ...] | None = None
    frames: tuple[FrameExpected, ...] = ()
    context: str | None = None
    issue: str | None = None
    target: BindingExpected | None = None
    cues: tuple[CueExpected, ...] = ()
    affects: tuple[AffectExpected, ...] = ()
    rule: str | None = None


ACTIVITY = frame("DO_ACTIVITY", roles=(("ACTOR", ADDRESSEE),), mode="QUESTIONED", requested_role="THEME")
CAPABILITY = frame("CAPABILITY", roles=(("ACTOR", ADDRESSEE),), mode="QUESTIONED")
NAME_ME = frame("NAME", roles=(("OWNER", SPEAKER), ("VALUE", "เมฆ")))
COLOR_FOREST = frame("COLOR", roles=(("THEME", resolved(target_id="card_forest", turn_id="t4")),))
COLOR_TWO = frame("COLOR", roles=(("THEME", CARDS),))


FORM_CASES = (
    Case("M01", "ทำไร", "COVERED", ("REQUEST_INFO",), (ACTIVITY,), rule="ask.activity"),
    Case("M02", "ทำอารัย", "COVERED", ("REQUEST_INFO",), (ACTIVITY,),
         cues=(CueExpected("อารัย", (2, 7), (2, 7), class_id="WH_THING", transformed=True),)),
    Case("M03", "ทำไรได้", "COVERED", ("REQUEST_INFO",), (CAPABILITY,), rule="ask.capability"),
    Case("M04", "คุณทำอารัยได้บ้าง", "COVERED", ("REQUEST_INFO",), (CAPABILITY,),
         cues=(CueExpected("คุณ", kind="EXPLICIT_ROLE"), CueExpected("อารัย", class_id="WH_THING", transformed=True))),
    Case("M05", "มองเห็นไรฝุ่น", "NO_ANALYSIS", (), issue="UNSUPPORTED_FORM"),
    Case("M06", "ดีคับ", "COVERED", ("GREET",), cues=(CueExpected("คับ", (2, 5)),), rule="greet.form"),
    Case("M07", "เสื้อคับ", "NO_ANALYSIS", (), issue="UNSUPPORTED_FORM"),
    Case("M08", "หวัดดีจ้าา", "COVERED", ("GREET",), cues=(CueExpected("จ้าา", (6, 10), transformed=True),)),
    Case("M09", "กินยัง", "COVERED", ("REQUEST_INFO",),
         (frame("EAT", roles=(("ACTOR", ADDRESSEE),), mode="QUESTIONED"),)),
    Case("M10", "กินแล้ว", "PARTIAL", ("STATE",),
         (frame("EAT", roles=(("ACTOR", missing()),), mode="ASSERTED", aspect="COMPLETED", time=None),)),
    Case("M11", "ผมยังไม่ได้กิน", "COVERED", ("STATE",),
         (frame("EAT", roles=(("ACTOR", SPEAKER),), polarity="NEGATIVE", aspect="NOT_YET"),),
         cues=(CueExpected("ยังไม่ได้", (2, 11), kind="SCOPE"),)),
    Case("M12", "ผมกล่าวลาแล้ว! ขอบคุณครับ", "PARTIAL", ("THANK",), issue="UNCOVERED_SEGMENT"),
    Case("M13", "สวัสดี ขอบคุณครับ", "COVERED", ("GREET", "THANK")),
    Case("M14", "สวัสดี คุณทำอารัยได้บ้าง", "COVERED", ("GREET", "REQUEST_INFO"), (CAPABILITY,)),
    Case("M15", "เพื่อนบอกว่า “สวัสดี แต่ผมชื่อเมฆ”", "COVERED", ("STATE",),
         (frame("NAME", roles=(("OWNER", OTHER), ("VALUE", "เมฆ")), source="QUOTED"),)),
    Case("M16", "เพื่อนบอกว่า “ผมชื่อเมฆ", "PARTIAL", ("STATE",), issue="AMBIGUOUS_PARSE"),
    Case("M17", "ผมไม่ได้ขอให้ลบรูป", "COVERED", ("STATE",),
         (frame("REQUEST", polarity="NEGATIVE"), frame("DELETE", polarity="POSITIVE", mode="REQUESTED", segment="EMBEDDED"))),
    Case("M18", "ขอให้ไม่ลบรูป", "COVERED", ("REQUEST_ACTION",),
         (frame("REQUEST", roles=(("ACTOR", ADDRESSEE),), polarity="POSITIVE"),
          frame("DELETE", polarity="NEGATIVE", mode="REQUESTED", segment="EMBEDDED"))),
    Case("M19", "เมื่อวานผมส่งรูปให้เพื่อนสองรูป แต่วันนี้ผมยังไม่ได้ส่งอีกชุด", "COVERED", ("STATE", "STATE"),
         (frame("SEND", roles=(("ACTOR", SPEAKER), ("RECIPIENT", OTHER), ("QUANTITY", (2, "รูป"))), time="PAST"),
          frame("SEND", absent=("QUANTITY",), time="PRESENT", polarity="NEGATIVE", aspect="NOT_YET")),
         cues=(CueExpected("เมื่อวาน"), CueExpected("วันนี้"), CueExpected("ยังไม่ได้"))),
    Case("M20", "พรุ่งนี้ผมจะส่งรูป", "COVERED", ("STATE",),
         (frame("SEND", time="FUTURE", mode="INTENDED", aspect=None),), cues=(CueExpected("พรุ่งนี้"),)),
    Case("M21", "อยากส่งรูป", "PARTIAL", ("STATE",),
         (frame("SEND", roles=(("ACTOR", missing()),), mode="DESIRED", time=None),)),
    Case("M22", "ถ้าผมส่งรูปแล้ว คุณจะลบไหม", "COVERED", ("REQUEST_INFO",),
         (frame("SEND", roles=(("ACTOR", SPEAKER),), mode="HYPOTHETICAL", aspect="COMPLETED", segment="CONDITION"),
          frame("DELETE", roles=(("ACTOR", ADDRESSEE),), mode="QUESTIONED", segment="CONSEQUENT"))),
    Case("M23", "ผมชื่อเมฆ", "COVERED", ("STATE",), (NAME_ME,), cues=(CueExpected("เมฆ"),)),
    Case("M24", "เพื่อนผมชื่อเมฆ", "COVERED", ("STATE",),
         (frame("NAME", roles=(("OWNER", FRIEND), ("VALUE", "เมฆ"))),)),
    Case("M25", "ผมไม่ได้ชื่อเมฆ", "COVERED", ("STATE",),
         (frame("NAME", roles=(("OWNER", SPEAKER),), polarity="NEGATIVE"),)),
    Case("M26", "ผมชื่อเมฆใช่ไหม", "COVERED", ("REQUEST_INFO",),
         (frame("NAME", roles=(("OWNER", SPEAKER),), mode="QUESTIONED"),)),
    Case("M27", "ถ้าผมชื่อเมฆ", "PARTIAL", (),
         (frame("NAME", mode="HYPOTHETICAL", segment="CONDITION"),)),
    Case("M28", "เพื่อนบอกว่าผมชื่อเมฆ", "PARTIAL", ("STATE",),
         (frame("NAME", roles=(("OWNER", missing()),), source="REPORTED"),)),
)


CONTEXT_CASES = (
    Case("M29", "ใช่", "COVERED", ("AFFIRM",), context="POLAR", target=resolved(target_id="p_name", turn_id="t4")),
    Case("M30", "ใช่", "PARTIAL", ("AFFIRM",), target=missing()),
    Case("M31", "ใช่", "PARTIAL", ("AFFIRM",), context="CHOICE", target=missing("INCOMPATIBLE_TARGET")),
    Case("M32", "ไม่ใช่", "COVERED", ("DENY",), context="POLAR", target=resolved(target_id="p_name", turn_id="t4")),
    Case("M33", "ใช่ไหม", "PARTIAL", ("REQUEST_INFO",),
         (frame("CONFIRM_PROPOSITION", mode="QUESTIONED"),), target=missing()),
    Case("M34", "ยัง", "COVERED", ("ANSWER",), (frame("ACTIVITY_STATUS", aspect="NOT_YET", polarity="NEGATIVE"),),
         context="STATUS", target=resolved(target_id="attach_file", turn_id="t4")),
    Case("M35", "ยัง", "PARTIAL", ("ANSWER",), (frame("ACTIVITY_STATUS", aspect="NOT_YET"),), target=missing()),
    Case("M36", "อันนั้นสีอะไร", "COVERED", ("REQUEST_INFO",), (COLOR_FOREST,), context="ONE"),
    Case("M37", "อันนั้นสีอะไร", "PARTIAL", ("REQUEST_INFO",), (COLOR_TWO,), context="TWO"),
    Case("M38", "อันนั้นสีอะไร", "PARTIAL", ("REQUEST_INFO",),
         (frame("COLOR", roles=(("THEME", missing("TOPIC_CHANGED")),)),), context="SWITCHED"),
    Case("M39", "อันนั้นสีอะไร", "PARTIAL", ("REQUEST_INFO",),
         (frame("COLOR", roles=(("THEME", missing("CONTEXT_EXPIRED")),)),), context="EXPIRED"),
    Case("M40", "เปลี่ยนเรื่องนะ อันนั้นสีอะไร", "PARTIAL", ("SWITCH_TOPIC", "REQUEST_INFO"),
         (frame("COLOR", roles=(("THEME", missing("TOPIC_CHANGED")),)),), context="ONE"),
    Case("M41", "แล้วคุณล่ะ", "COVERED", ("REQUEST_INFO",),
         (frame("CAPABILITY", roles=(("ACTOR", ADDRESSEE), ("THEME", "วาดรูป"))),), context="SWAP"),
    Case("M42", "แล้วคุณล่ะ", "PARTIAL", ("REQUEST_INFO",), target=missing()),
    Case("M43", "อันนั้นสีอะไร", "PARTIAL", ("REQUEST_INFO",),
         (frame("COLOR", roles=(("THEME", missing()),)),), context="RESET"),
    Case("M45", "ไม่เป็นไร", "COVERED", ("ACKNOWLEDGE",), context="APOLOGY",
         target=resolved(target_id="apology4", turn_id="t4")),
    Case("M46", "ไม่เป็นไร", "COVERED", ("DENY",), context="OFFER",
         target=resolved(target_id="offer4", turn_id="t4")),
    Case("M47", "ไม่เป็นไร", "NO_ANALYSIS", (), issue="AMBIGUOUS_PARSE"),
)


AFFECT_CASES = (
    Case("M48", "เศร้า", "PARTIAL", frames=(frame("FEEL"),),
         affects=(AffectExpected("SADNESS", "EXPLICIT", missing(), None),)),
    Case("M49", "ไม่เศร้า", "PARTIAL", frames=(frame("FEEL", polarity="NEGATIVE"),),
         affects=(AffectExpected("SADNESS", "EXPLICIT", missing(), None, "NEGATIVE"),)),
    Case("M50", "เพื่อนเศร้า", "COVERED", ("STATE",),
         affects=(AffectExpected("SADNESS", "EXPLICIT", OTHER, None),)),
    Case("M51", "ถ้าแพ้คงเศร้า", "PARTIAL", frames=(frame("LOSE", segment="CONDITION", mode="HYPOTHETICAL"),
         frame("FEEL", segment="CONSEQUENT", mode="HYPOTHETICAL")), cues=(CueExpected("คง"),),
         affects=(AffectExpected("SADNESS", "EXPLICIT", missing(), None),)),
    Case("M52", "เมื่อวานผมเศร้า", "COVERED",
         affects=(AffectExpected("SADNESS", "EXPLICIT", SPEAKER, "PAST"),)),
    Case("M53", "ตอนนี้ผมเศร้า", "COVERED",
         affects=(AffectExpected("SADNESS", "EXPLICIT", SPEAKER, "PRESENT"),)),
    Case("M54", "พรุ่งนี้ผมคงเศร้า", "COVERED", frames=(frame("FEEL", mode="POSSIBLE"),),
         affects=(AffectExpected("SADNESS", "EXPLICIT", SPEAKER, "FUTURE"),)),
    Case("M55", "เพื่อนบอกว่า “ผมเศร้า”", "COVERED", ("STATE",),
         affects=(AffectExpected("SADNESS", "EXPLICIT", OTHER, None, source="QUOTED"),)),
    Case("M56", "ผมดีใจ แต่ผมก็เหนื่อย", "COVERED",
         affects=(AffectExpected("JOY", "EXPLICIT", SPEAKER, None), AffectExpected("TIREDNESS", "EXPLICIT", SPEAKER, None))),
    Case("M57", "วันนี้ผมสอบผ่านแล้ว ดีใจจัง", "COVERED",
         frames=(frame("PASS_EXAM", roles=(("ACTOR", SPEAKER),), aspect="COMPLETED", mode="ASSERTED"),),
         affects=(AffectExpected("JOY", "EXPLICIT", SPEAKER, "PRESENT"),)),
    Case("M58", "เก่งมาก ทำไฟล์ผมหายอีกแล้ว 🙃", "PARTIAL", ("STATE",), issue="AMBIGUOUS_PARSE",
         affects=(AffectExpected(None, "INFERRED", missing(), None),)),
    Case("M59", "ขอโทษครับ ช่วยสรุปเรื่องแรกได้ไหม", "PARTIAL", ("APOLOGIZE", "REQUEST_ACTION"), target=missing()),
)


EVIDENCE_CASES = (
    Case("M60", "  ทำไรได้\t", "COVERED", ("REQUEST_INFO",), (CAPABILITY,),
         cues=(CueExpected("ไร", (2, 4), (4, 6), class_id="WH_THING"),)),
    Case("M61", "\u00a0ผมชื่อก\u0e49\u0e38งครับ\t", "COVERED", ("STATE",),
         (frame("NAME", roles=(("OWNER", SPEAKER), ("VALUE", "กุ้ง"))),),
         cues=(CueExpected("กุ้ง", (6, 10), no_projection=True),)),
    Case("M62", 'ผมชื่อ"Cafe\u0301"', "COVERED", ("STATE",),
         (frame("NAME", roles=(("OWNER", SPEAKER), ("VALUE", "Café"))),),
         cues=(CueExpected("Café", (7, 11), no_projection=True),)),
)


COMPOSITION_CASES = (
    Case("M73", "คุณทำอารัยครับ", "COVERED", ("REQUEST_INFO",), (ACTIVITY,),
         cues=(CueExpected("คุณ", kind="EXPLICIT_ROLE"), CueExpected("อารัย", class_id="WH_THING", transformed=True))),
    Case("M74", "ผมยังไม่ได้ส่งรูป ขอบคุณครับ", "COVERED", ("STATE", "THANK"),
         (frame("SEND", roles=(("ACTOR", SPEAKER),), polarity="NEGATIVE", aspect="NOT_YET"),),
         cues=(CueExpected("ยังไม่ได้", kind="SCOPE"),)),
    Case("M75", "เมื่อวานเพื่อนผมเหนื่อย แต่ตอนนี้ผมดีใจ", "COVERED",
         affects=(AffectExpected("TIREDNESS", "EXPLICIT", OTHER, "PAST"),
                  AffectExpected("JOY", "EXPLICIT", SPEAKER, "PRESENT"))),
    Case("M76", "เพื่อนบอกว่า “ผมชื่อกุ้ง” แต่ผมชื่อเมฆ", "COVERED",
         frames=(frame("NAME", roles=(("OWNER", OTHER), ("VALUE", "กุ้ง")), source="QUOTED"),
                 frame("NAME", roles=(("OWNER", SPEAKER), ("VALUE", "เมฆ")), source="DIRECT"))),
    Case("M77", "ตอนนี้อันนั้นสีอะไร", "PARTIAL", ("REQUEST_INFO",),
         (frame("COLOR", roles=(("THEME", CARDS),), time="PRESENT"),), context="TWO"),
    Case("M78", "เปลี่ยนเรื่องนะ ผมยังไม่ได้ส่งรูป", "COVERED", ("SWITCH_TOPIC", "STATE"),
         (frame("SEND", roles=(("ACTOR", SPEAKER),), aspect="NOT_YET"),), context="STATUS"),
)


CASE_GROUPS = (FORM_CASES, CONTEXT_CASES, AFFECT_CASES, EVIDENCE_CASES, COMPOSITION_CASES)
CASES = {case.id: case for group in CASE_GROUPS for case in group}
ANALYZER_SPECIAL_CASES = frozenset(("M44", "M63", "M64", "M65", "M66", "M67", "M68", "M69", "M70"))


def context_fixture(api, label, *, index=5, session_id="a", generation=0, reverse=False):
    """Build validated-shape fixtures from literal scenario facts."""
    if label is None:
        return None
    if label == "RESET":
        return api.AnalysisContext(stamp=api.ContextStamp(session_id, generation + 1, 0, "r0"))
    if label == "EXPIRED":
        index += 1
    stamp = api.ContextStamp(session_id, generation, index, f"t{index}")
    prior_index = index - (2 if label == "EXPIRED" else 1)
    prior_id = f"t{prior_index}"
    assistant = api.Origin(session_id, generation, prior_index, prior_id, "PUBLISHED_ASSISTANT")
    if label in ("POLAR", "CHOICE", "STATUS"):
        kind, target_id, target_kind = {
            "POLAR": ("YES_NO", "p_name", "PROPOSITION"),
            "CHOICE": ("CHOICE", None, None),
            "STATUS": ("ACTIVITY_STATUS", "attach_file", "EVENT"),
        }[label]
        target = None if target_id is None else api.Target(target_id, target_kind, assistant)
        choices = tuple(api.Target(f"obj{i}", "OBJECT", assistant) for i in (1, 2)) if label == "CHOICE" else ()
        return api.AnalysisContext(stamp=stamp, pending_question=api.PendingQuestion(kind, assistant, target, choices))
    if label in ("APOLOGY", "OFFER"):
        function, target_id, topic_id = {
            "APOLOGY": ("APOLOGIZE", "apology4", "apology"),
            "OFFER": ("REQUEST_INFO", "offer4", "help_offer"),
        }[label]
        return api.AnalysisContext(stamp=stamp, topic=api.ContextTopic(topic_id, assistant),
                                   previous_act=api.ContextAct(function, api.Target(target_id, "ACT", assistant), assistant))
    if label == "SWAP":
        user = api.Origin(session_id, generation, prior_index, prior_id, "USER", "capabilities")
        person = api.Target("speaker", "PERSON", user, role="SPEAKER")
        actor = api.Binding("RESOLVED", (person,), "CONTEXT_MATCH", (api.Evidence("CONTEXT_ORIGIN", user),))
        speech = api.Frame(id="draw", segment_id="previous", predicate="CAPABILITY", mode="ASSERTED", source="DIRECT",
                           arguments=(api.Argument("ACTOR", actor), api.Argument("THEME", "วาดรูป")))
        return api.AnalysisContext(stamp=stamp, topic=api.ContextTopic("capabilities", user),
                                   previous_act=api.ContextAct("STATE", api.Target("user4", "ACT", user), user, frame=speech))
    if label not in ("ONE", "TWO", "SWITCHED", "EXPIRED", "FOREIGN", "OLD_GENERATION"):
        raise ValueError(f"Unknown fixture: {label}")
    scope = "homework" if label == "SWITCHED" else "cards"
    topic_origin = api.Origin(session_id, generation, prior_index, prior_id, "USER", scope)
    card_origin = api.Origin(
        "b" if label == "FOREIGN" else session_id,
        generation - 1 if label == "OLD_GENERATION" else generation,
        prior_index, prior_id, "USER", "cards",
    )
    items = (("card_forest", "ไพ่รูปป่า", "เขียว"),)
    if label == "TWO":
        items += (("card_sea", "ไพ่รูปทะเล", "ฟ้า"),)
    if reverse:
        items = items[::-1]
    return api.AnalysisContext(
        stamp=stamp,
        topic=api.ContextTopic(scope, topic_origin),
        referents=tuple(api.Target(item_id, "OBJECT", card_origin, label=name) for item_id, name, _ in items),
        facts=tuple(api.ContextFact(item_id, "COLOR", color, card_origin) for item_id, _, color in items),
    )
