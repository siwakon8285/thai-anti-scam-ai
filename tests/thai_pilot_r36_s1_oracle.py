"""Frozen development oracles transcribed from the Owner-approved S1 contract."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Statement:
    case_id: str
    text: str
    slots: tuple
    actor: str | None
    object: str | None
    concept: str
    polarity: str
    assessment: dict | None
    strategy: str
    reply: str


def quality(case_id, text, subject, person=None, *, negative=False, particle=None):
    slots = [(subject, "PERSON" if person else "NOUN")]
    if negative:
        slots.append(("ไม่", "NEG"))
    slots.append(("ดี", "QUALITY"))
    if particle:
        slots.append((particle, "PARTICLE"))
    if person is None and not negative:
        assessment = None
        reply = f"เข้าใจครับ คุณประเมิน{subject}ในทางบวก"
    else:
        assessment = dict(
            attachment="CLAUSE_PREDICATE", person=person,
            quality_sense_id="s.127", quality_label="ดี", modifier_polarity=None,
            evidence_refs=dict(subject=0, quality=2 if negative else 1,
                               negation=1 if negative else None, copula=None, role_head=None),
        )
        target = {"SPEAKER": "ตัวเอง", "ADDRESSEE": "ผม", "THIRD_PARTY": "คนที่พูดถึง"}.get(person, subject)
        label = "ไม่ดี" if negative else "ดี"
        reply = f"เข้าใจครับ คุณกำลังประเมิน{target}ว่า«{label}»"
    return Statement(
        case_id, text, tuple(slots), None, None if person else subject,
        "QUALITY", "NEGATIVE" if negative else "POSITIVE", assessment,
        "ACKNOWLEDGE_SCOPED" if negative else "ACKNOWLEDGE_ENTITY", reply,
    )


def role(case_id, text, noun, *, modifier=None, negative=False):
    slots = [("ผม", "PERSON")]
    if negative:
        slots.append(("ไม่", "NEG"))
    slots.extend((("เป็น", "COPULA"), (noun, "ROLE_NOUN")))
    assessment = None
    if modifier:
        if modifier == "NEGATIVE":
            slots.append(("ไม่", "NEG"))
        slots.append(("ดี", "QUALITY"))
        assessment = dict(
            attachment="ROLE_COMPLEMENT", person=None, quality_sense_id="s.127",
            quality_label="ดี", modifier_polarity=modifier,
            evidence_refs=dict(subject=0, quality=4 if modifier == "NEGATIVE" else 3,
                               negation=3 if modifier == "NEGATIVE" else None, copula=1, role_head=2),
        )
        label = "ไม่ดี" if modifier == "NEGATIVE" else "ดี"
        reply = f"เข้าใจครับ คุณบอกว่าคุณเป็น{noun} และประเมินบทบาทนั้นว่า«{label}»"
    elif negative:
        reply = f"เข้าใจครับ ข้อความนี้ปฏิเสธเรื่อง{noun}"
    else:
        reply = f"เข้าใจครับ บทบาทที่บอกคือ{noun}"
    return Statement(
        case_id, text, tuple(slots), "SPEAKER", noun, "ROLE",
        "NEGATIVE" if negative else "POSITIVE", assessment,
        "ACKNOWLEDGE_SCOPED" if negative else "ACKNOWLEDGE_ENTITY", reply,
    )


STATEMENTS = (
    quality("G01", "หนังสือดี", "หนังสือ"),
    quality("G02", "หนังสือไม่ดี", "หนังสือ", negative=True),
    quality("G03", "ผมดี", "ผม", "SPEAKER"),
    quality("G03", "ผมไม่ดี", "ผม", "SPEAKER", negative=True),
    quality("G04", "คุณดี", "คุณ", "ADDRESSEE"),
    quality("G04", "คุณไม่ดี", "คุณ", "ADDRESSEE", negative=True),
    quality("G05", "เขาดี", "เขา", "THIRD_PARTY"),
    quality("G05", "เขาไม่ดี", "เขา", "THIRD_PARTY", negative=True),
    role("G06", "ผมเป็นครู", "ครู"),
    role("G06", "ผมเป็นนักเรียน", "นักเรียน"),
    role("G07", "ผมเป็นครูดี", "ครู", modifier="POSITIVE"),
    role("G08", "ผมเป็นครูไม่ดี", "ครู", modifier="NEGATIVE"),
    role("G08", "ผมไม่เป็นครู", "ครู", negative=True),
    quality("G09", "ฉันดี", "ฉัน", "SPEAKER"),
    role("G09", "ผมเป็นนักศึกษาดี", "นักศึกษา", modifier="POSITIVE"),
    quality("G09", "ขนมดี", "ขนม"),
    quality("T01", "หนังสือ  ดี", "หนังสือ"),
    quality("T01", "ผม ไม่ดี", "ผม", "SPEAKER", negative=True),
    role("T01", "ผมเป็น ครูดี", "ครู", modifier="POSITIVE"),
    quality("T02", "หนังสือดีจ้า", "หนังสือ", particle="จ้า"),
    quality("T02", "ผมดีครับ", "ผม", "SPEAKER", particle="ครับ"),
    quality("T02", "ผมดีคับ", "ผม", "SPEAKER", particle="คับ"),
    quality("T02", "คุณไม่ดีนะ", "คุณ", "ADDRESSEE", negative=True, particle="นะ"),
    quality("T02", "หนังสือไม่ดีจ้า", "หนังสือ", negative=True, particle="จ้า"),
)
STATEMENT_BY_TEXT = {case.text: case for case in STATEMENTS}

# These are contract safety controls, not proposed spelling or role admissions.
UNSUPPORTED = {
    "L02": (
        ("หนังสือคับ", ()), ("ผมสูง", ((2, 5),)), ("ผมเป็นคนดี", ((6, 8),)),
        ("ผมเป็นซอกแซก", ((6, 12),)),
    ),
    "L03": (("หนังสือดั", ((7, 9),)),),
    "T03": tuple((text, ()) for text in ("ดี", "ไม่ดี", "ไม่ดีครับ", "ผม", "ผมเป็น")),
    "B02": tuple((text, ()) for text in ("ผมดีไหม", "หนังสือไม่ดีไหม", "ผมเป็นครูดีไหม", "ผมดี?")),
    "B04": (("เขาพูดว่า“ผมไม่ดี”", ()), ("ถ้าหนังสือไม่ดี ผมจะดีใจมาก", ())),
    "B05": tuple((text, ()) for text in ("ผมว่าเขาดี", "ผมว่า", "เขาพูดว่า“ผมดี”", "ผมไปตลาด. เขาดี")),
}

STATEMENT_SPACING_PAIRS = (
    ("หนังสือดี", "หนังสือ  ดี"),
    ("ผมไม่ดี", "ผม ไม่ดี"),
    ("ผมเป็นครูดี", "ผมเป็น ครูดี"),
    ("ผมดี", "ผม ดี"),
)

EXPLORATORY_INPUTS = (
    "ผมดีอะ",
    "ผมดี",
    "ผม เป็นครูไม่ดี",
    "ผมเปนครูไม่ดี",
    "ไม่ดีเลย",
    "ผมดีจ้า",
    "เขาไม่ดี",
    "ผมว่าเขาไม่ดี",
    "ดีปะ",
    "ผมเป็นครูไม่",
    "ผมเปนครู",
    'เขาพูดว่า "ผมดี"',
)

# Exploratory scope follows the CR1 construction boundary. It does not add
# required replies for the informal variants.
EXPLORATORY_SCOPE = {
    "ผมดีอะ": ("S1_CONSTRUCTION", "GROUNDED_PARTICLE"),
    "ผมดี": ("S1_CONSTRUCTION", "PERSON_QUALITY"),
    "ผม เป็นครูไม่ดี": ("S1_CONSTRUCTION", "ROLE_MODIFIER_NEGATION"),
    "ผมเปนครูไม่ดี": ("OUTSIDE_S1", "UNLICENSED_SPELLING"),
    "ไม่ดีเลย": ("OUTSIDE_S1", "MISSING_SUBJECT"),
    "ผมดีจ้า": ("S1_CONSTRUCTION", "GROUNDED_PARTICLE"),
    "เขาไม่ดี": ("S1_CONSTRUCTION", "PERSON_QUALITY_NEGATION"),
    "ผมว่าเขาไม่ดี": ("OUTSIDE_S1", "ATTRIBUTED_CLAUSE"),
    "ดีปะ": ("OUTSIDE_S1", "LEGACY_FRAGMENT"),
    "ผมเป็นครูไม่": ("OUTSIDE_S1", "MISSING_OPERAND"),
    "ผมเปนครู": ("OUTSIDE_S1", "UNLICENSED_SPELLING"),
    'เขาพูดว่า "ผมดี"': ("OUTSIDE_S1", "QUOTATION"),
}
