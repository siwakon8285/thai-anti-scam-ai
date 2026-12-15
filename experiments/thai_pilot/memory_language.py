"""Bounded Thai memory constructions and the Pilot's evidence-bearing admission."""

from dataclasses import dataclass, field, replace
from hashlib import sha256
import re

from . import structured_memory as memory
from .lexicon import CapacityLimit, edge_is_issued
from .orthography import Evidence
from .phrases import cardinal, classifier_license
from .realization import time_label


_UNITS = {"เล่ม": "volume", "คัน": "vehicle", "ตัว": "item-animal", "ชิ้น": "piece",
          "ใบ": "flat-item", "ขวด": "bottle", "กล่อง": "box", "ลูก": "item-round"}
_UNIT_TEXT = {identifier: label for label, identifier in _UNITS.items()}
_COLORS = ("แดง", "เขียว", "น้ำเงิน", "เหลือง", "ขาว", "ดำ", "ม่วง", "ส้ม", "ฟ้า", "เทา", "ชมพู", "น้ำตาล")
_SELF = r"(?P<actor>ฉัน|ผม|ดิฉัน)"
_NOUN = r"(?P<noun>[^\s]+?)"
_UNIT = rf"(?P<unit>{'|'.join(_UNITS)})"
_AMOUNT = r"(?P<amount>[0-9๐-๙]{1,10})"
_COLOR = rf"(?P<color>{'|'.join(_COLORS)})"
_REMEMBER = re.compile(r"(?P<cue>จำไว้ว่า|(?:ฉัน|ผม|ดิฉัน)ฝากจำว่า)\s*(?P<body>.+)")
_PROJECT_SLOTS = {"เป้าหมาย": "GOAL", "ข้อสรุป": "DECISION", "คำถาม": "QUESTION",
                  "แผน": "PROJECT_PLAN", "เหตุการณ์": "PROJECT_EVENT", "ความเห็น": "OPINION",
                  "วิธีทำ": "METHOD"}
_PROJECT_MODALITY = {"QUESTION": "OPEN", "PROJECT_PLAN": "INTENDED", "INTENT": "DESIRED", "OPINION": "OPINED"}
_UNBOUND_PROJECT = frozenset(("นี้", "นั้น", "เดิม", "อื่น", "เดียวกัน", "ที่ว่า"))
_UNASSERTED_DETAIL = re.compile(r"^(?:ถ้า|อาจ|บางที|คงจะ|น่าจะ|ยังไม่แน่ใจ)|(?:ใช่ไหม|หรือเปล่า|หรือไม่)$")
_PROJECT_KIND = r"(?:โครงการ|โปรเจกต์|โปรเจ็กต์|โปรเจค)"
_PROJECT_NAME = r"(?P<project>[ก-๙a-zA-Z0-9 ]{1,40}?)"
_SLOT = rf"(?P<slot>{'|'.join(_PROJECT_SLOTS)})"
_PROJECT = rf"{_SLOT}\s*{_PROJECT_KIND}\s*{_PROJECT_NAME}"
_DETAIL = r"(?P<detail>[ก-๙a-zA-Z0-9 ]{1,80})"
_PROJECT_INTRO = re.compile(
    rf"{_SELF}\s*(?P<cue>กำลังทำ|ทำอยู่เรื่อง)\s*(?:{_PROJECT_KIND}\s*{_PROJECT_NAME}|\s+(?P<title>[A-Za-z][ก-๙a-zA-Z0-9 ]{{1,39}}))")
_REFERENCE = rf"(?P<ref>{_PROJECT_KIND}แรก|{_PROJECT_KIND}ที่สอง|ตัวแรก|ตัวที่สอง|{_PROJECT_KIND}นั้น|เรื่องนั้น|อันนั้น|มัน)"
_PROJECT_SLOT_QUERY = re.compile(rf"{_REFERENCE}\s*มี\s*{_SLOT}\s*อะไร[?]?")
_PROJECT_SLOT_FOLLOWUP = re.compile(rf"แล้ว\s*{_SLOT}\s*ล่ะ[?]?")
_PROJECT_HISTORY = re.compile(rf"{_SLOT}\s*(?:ของเดิม\s*)?ก่อนแก้\s*(?:คือ)?อะไร[?]?")
_PROJECT_SUMMARY = re.compile(rf"สรุป\s*สิ่งที่บอกไป(?:\s*เกี่ยวกับ\s*{_PROJECT_KIND}\s*{_PROJECT_NAME})?[?]?")
_PROJECT_RETURN = re.compile(r"กลับมา\s*(?:เรื่องเดิม|เรื่องที่คุยกัน)[?]?")
_PROJECT_METHOD_QUERY = re.compile(rf"(?:{_REFERENCE}\s*|แล้ว\s*)?ใช้\s*อะไร[?]?")
_PROJECT_IMPLICIT_QUERY = re.compile(rf"{_SLOT}\s*(?:คือ)?อะไร[?]?")
_PROJECT_PLAN_QUERY = re.compile(r"แผนที่(?:เรา)?คุยกัน(?:คืออะไร|ล่ะ)[?]?")
_PROJECT_UNSPECIFIED = re.compile(r"แล้ว\s*(?:อันนี้|เรื่องนี้)\s*ล่ะ[?]?")
_PROJECT_DETAIL = tuple((op, predicate, re.compile(pattern)) for op, predicate, pattern in (
    ("SET", None, rf"(?:{_SELF}\s*)?{_SLOT}\s*คือ\s*{_DETAIL}"),
    ("CORRECT", None, rf"(?:{_SELF}\s*)?(?P<cue>เปลี่ยน|แก้)\s*{_SLOT}\s*เป็น\s*{_DETAIL}"),
    ("SET", "METHOD", rf"(?:{_SELF}\s*)?(?P<cue>ใช้)\s*(?P<detail>[a-zA-Z0-9ก-๙]+(?:\s+\d+)?)"),
    ("SET", "OPINION", rf"(?:{_SELF}\s*)?(?P<cue>คิดว่า)\s*{_DETAIL}"),
))
_PROJECT_DESIRE = re.compile(
    rf"(?:{_SELF}\s*)?(?P<cue>อยากให้)\s*(?:(?P<project_ref>มัน|{_PROJECT_KIND}\s*นี้)\s*)?"
    r"(?P<detail>[ก-๙a-zA-Z0-9 ]{1,80}?)(?:\s*ด้วย)?"
)
# Project sublanguage. Each construction licenses the role of the project
# from its operands. An arbitrary clause following the desire cue has no license.
_PROJECT_OPERATIONS = r"ติดตั้ง|เปิดใช้|ใช้งาน|เข้าถึง|ทดสอบ"
_PROJECT_CHANGE = r"พัฒนา|ปรับปรุง|แก้ไข|ทดสอบ|เผยแพร่"
_PROJECT_EASE = r"ง่าย|สะดวก"
_PROJECT_DESIRE_PAYLOADS = (
    ("PROJECT_OPERATION", "REFERENCE", (),
     re.compile(rf"(?P<operation>{_PROJECT_OPERATIONS})\s*(?P<quality>{_PROJECT_EASE})")),
    ("TEAM_HANDOFF", "IMPLICIT", (),
     re.compile(rf"(?P<team>ทีมงาน|ทีม|ผู้ดูแล)\s*(?P<transfer>เอา\s*ไป)\s*"
                rf"(?P<operation>{_PROJECT_CHANGE})\s*(?P<continuation>ต่อ)")),
    ("SITE_FEATURE", None, ("สวน", "สนาม", "อาคาร", "พื้นที่"),
     re.compile(r"(?P<existential>มี)\s*(?P<feature>ทางเดิน|ทางเข้า|ทางออก|ทางลาด|ที่นั่ง)")),
    ("VOLUME_LOOKUP", None, ("ห้องสมุด", "คลังหนังสือ", "ชั้นหนังสือ"),
     re.compile(rf"(?P<operation>หา|ค้น)\s*(?P<volume>เล่ม)\s*(?P<quality>{_PROJECT_EASE})")),
)
_DETAIL_QUESTION_OR_CHOICE = re.compile(r"หรือ|\sแต่\s|(?:ไหม|มั้ย|อะไร|ใคร|ที่ไหน|เมื่อไหร่)(?:นะ|ดี)?$")
_METHOD_WITHOUT_OBJECT = frozenset(("ได้", "ไม่ได้", "อยู่", "ได้แล้ว", "ไปแล้ว", "อันนั้น", "มัน", "ตัวเดิม"))
_FUTURE_EVENT = re.compile(r"^(?:จะ|กำลังจะ|ตั้งใจจะ|พรุ่งนี้|วันหน้า)")
_PATTERNS = tuple((op, predicate, re.compile(pattern)) for op, predicate, pattern in (
    ("SET", "QUANTITY", rf"(?P<cue>จำไว้ว่า)\s*{_SELF}มี\s*{_NOUN}\s*{_AMOUNT}\s*{_UNIT}"),
    ("SET", "ATTRIBUTE", rf"(?P<cue>จำไว้ว่า)\s*{_NOUN}\s*ของ{_SELF}\s*สี{_COLOR}"),
    ("CORRECT", "QUANTITY", rf"(?P<cue>แก้จำนวน)\s*{_NOUN}\s*ของ{_SELF}\s*เป็น\s*{_AMOUNT}\s*{_UNIT}"),
    ("CORRECT", "QUANTITY", rf"(?P<cue>เดิมมี)\s*(?P<prior>[0-9๐-๙]{{1,10}})\s*(?P<prior_unit>{'|'.join(_UNITS)})\s*แต่ตอนนี้เหลือ\s*{_AMOUNT}\s*{_UNIT}"),
    ("READ", "QUANTITY", rf"{_SELF}มี\s*{_NOUN}\s*กี่\s*{_UNIT}[?]?"),
    ("READ", "QUANTITY", rf"{_SELF}เหลือ\s*{_NOUN}\s*(?:เท่าไร|เท่าไหร่)[?]?"),
    ("SIMULATE", "QUANTITY", rf"ถ้าหัก\s*{_NOUN}\s*ของ{_SELF}\s*{_AMOUNT}\s*{_UNIT}\s*จะเหลือ(?:เท่าไร|เท่าไหร่)[?]?"),
    ("READ", "ATTRIBUTE", rf"{_NOUN}\s*ของ{_SELF}\s*สีอะไร[?]?"),
    ("READ", "QUANTITY", rf"(?:แล้ว\s*)?มี\s*กี่\s*{_UNIT}[?]?"),
    ("READ", "ATTRIBUTE", r"(?:(?P<pointer>อันนั้น|ชิ้นนั้น|อันนี้|ชิ้นนี้)\s*)?สีอะไร[?]?"),
))
_PROJECT_WRITE = re.compile(rf"(?P<cue>จำไว้ว่า)\s*{_PROJECT}\s*คือ\s*{_DETAIL}")
_PROJECT_HAVE_GOAL = re.compile(
    rf"(?P<cue>จำไว้ว่า)\s*{_PROJECT_KIND}\s*{_PROJECT_NAME}ของ{_SELF}\s*มี(?P<slot>เป้าหมาย)\s*{_DETAIL}")
_PROJECT_CORRECT = re.compile(rf"(?P<cue>แก้)\s*{_PROJECT}\s*เป็น\s*{_DETAIL}")
_PROJECT_READ = re.compile(rf"{_PROJECT}\s*ที่(?:ฉัน)?ฝากจำไว้คืออะไร[?]?")
_PROJECT_OWNED_READ = re.compile(rf"{_PROJECT_NAME}\s*มี(?P<slot>เป้าหมาย)อะไรที่(?:ฉัน|ผม|ดิฉัน)บอกไว้[?]?")
_PROJECT_TOPIC = re.compile(
    rf"(?:แล้ว\s*{_PROJECT_KIND}|กลับมา\s*เรื่อง(?:\s*{_PROJECT_KIND})?)\s*{_PROJECT_NAME}(?:ล่ะ)?[?]?")
_PLAN_READ = re.compile(r"แผน(?P<verb>[^\s]+?)ที่(?:ฉัน)?ฝากจำไว้คืออะไร[?]?")
_EVENT_READ = re.compile(r"เรื่องที่ฝากจำไว้[ ,]*(?P<body>[^\s].*?)\??")
_SELF_READ = re.compile(rf"{_SELF}ฝากจำว่า(?:(?:ฉัน|ผม|ดิฉัน)เป็น(?P<role>อะไร)|(?P<negative>ไม่)?ชอบอะไร)(?:นะ)?[?]?")
_MAX_CLAIM_LENGTH = 160


@dataclass(frozen=True, slots=True)
class Reading:
    op: str
    predicate: str
    entity: str | None
    unit: str | None
    value: memory.Value | None = field(repr=False)
    evidence: Evidence
    source: memory.Source | None = field(default=None, repr=False)
    label: str | None = field(default=None, repr=False)
    selector: tuple[tuple[str, str], ...] = ()
    pointer: bool = False
    prior: memory.Quantity | None = None
    reason: str | None = None
    reference: str | None = None
    historical: bool = False
    member: str | None = None


def _identity(*parts):
    return sha256("\0".join(parts).encode()).hexdigest()


def _label(text):
    return " ".join(text.split())


def entity_id(noun, knowledge):
    rows = tuple(row for row in knowledge.exact(noun)
                 if row.entry.status == "GROUNDED" and row.entry.kind not in ("PARTICLE",))
    concepts = {row.entry.concept for row in rows if row.entry.kind == "NOUN"}
    if len(concepts) != 1 or any(row.entry.kind != "NOUN" for row in rows):
        return None
    return _identity(*concepts)


def _source(view, knowledge, key, construction, spans, ids=()):
    evidence = tuple(view.span(start, end) for start, end in dict.fromkeys(spans))
    if any(part.raw_span is None for part in evidence):
        return None
    return memory.Source(key, knowledge.digest, construction, evidence, tuple(dict.fromkeys(ids)))


def _edges(analysis, knowledge, span, kind):
    return tuple(edge for edge in analysis.lexemes if edge.evidence.nfc_span == span and edge.entry.kind == kind
                 and edge.entry.status == "GROUNDED" and edge.transform is None and edge.inference is None
                 and edge_is_issued(edge, analysis.view, knowledge))


def _quantity_ids(analysis, knowledge, match):
    heads = _edges(analysis, knowledge, match.span("noun"), "NOUN")
    units = _edges(analysis, knowledge, match.span("unit"), "CLASSIFIER")
    # A bare legacy sense must not bypass a declared restriction on that canonical classifier.
    units = tuple(unit for unit in units if unit.entry.concept) or units
    if not heads or not units:
        return None
    evidence = []
    try:
        for head in heads:
            for unit in units:
                path = classifier_license(head, unit, knowledge)
                if path is None:
                    return None
                evidence.extend((head.entry.lexeme_id, unit.entry.lexeme_id))
                evidence.extend(f"{edge.concept}:{edge.relation}:{edge.target}" for edge in path)
    except CapacityLimit:
        return None
    return evidence


def _counted_reading(analysis, knowledge, key, op, predicate, match):
    view = analysis.view
    fields = match.groupdict()
    noun = fields.get("noun")
    entity = entity_id(noun, knowledge) if noun else None
    unit = _UNITS.get(fields.get("unit"))
    value = fields.get("color")
    prior = None
    reason = "UNRESOLVED_ENTITY" if noun and entity is None else None
    lexical_ids = ()
    try:
        if fields.get("amount") is not None:
            number = cardinal(fields["amount"], allow_mixed=op != "SIMULATE")
            value = memory.Quantity(number, unit) if number is not None else None
            if value is None:
                reason = "INVALID_QUANTITY"
        if fields.get("prior") is not None:
            prior = memory.Quantity(cardinal(fields["prior"], allow_mixed=True), _UNITS[fields["prior_unit"]])
    except ValueError:
        reason = "INVALID_QUANTITY"
    if noun and unit and op in ("SET", "CORRECT", "SIMULATE") and not reason:
        lexical_ids = _quantity_ids(analysis, knowledge, match)
        if lexical_ids is None:
            reason, lexical_ids = "CLASSIFIER_COMPATIBILITY", ()
    if fields.get("actor") and op in ("SET", "CORRECT", "SIMULATE"):
        actors = _edges(analysis, knowledge, match.span("actor"), "PERSON")
        if actors and {edge.entry.concept for edge in actors} != {"SPEAKER"}:
            reason = "UNRESOLVED_ACTOR"
        else:
            lexical_ids = (*lexical_ids, *(actor.entry.lexeme_id for actor in actors))
    source = _source(view, knowledge, key, f"{op}_{predicate}",
                     (match.span(name) for name, label in fields.items() if label), lexical_ids)
    return Reading(op, predicate, entity, unit, value, view.span(*match.span()), source, noun,
                   pointer=bool(fields.get("pointer")), prior=prior, reason=reason)


def _exact_frame(parent, knowledge, key, span, analyze):
    backing = parent.span(*span)
    if backing.raw_span is None:
        return None
    start, end = backing.raw_span
    scoped = analyze(parent.raw[start:end], turn=key, knowledge=knowledge,
                     graph_profile="E", conversation_foundation=True)
    if (scoped.status != "SUPPORTED" or scoped.spelling or len(scoped.frames) != 1
            or len(scoped.selected_indices) != 1 or scoped.view.nfc != parent.nfc[slice(*span)]):
        return None
    decision = scoped.plan.publication_decision
    if decision is None or decision.result.status != "ACCEPTED":
        return None
    witness = decision.result.witness
    frame, = scoped.frames
    if (decision.selected_projection is not frame or witness.origin.turn is not key
            or frame.scope != "DIRECT" or frame.actor != "SPEAKER"):
        return None
    return scoped, frame, witness.owner.candidate.lexical_path


def _frame_write(analysis, knowledge, key, match, analyze):
    view = analysis.view
    if not (resolved := _exact_frame(view, knowledge, key, match.span("body"), analyze)):
        return None
    scoped, frame, path = resolved
    if frame.predicate == "PREFER" and frame.modality == "PREFERRED" and frame.object:
        predicate, identity = "PREFERENCE", (frame.object,)
    elif (frame.predicate == "ATTRIBUTE" and frame.concept == "ROLE" and frame.modality == "ASSERTED"
          and frame.object):
        predicate, identity = "ROLE", ("speaker",)
    elif frame.predicate == "DO_ACTIVITY" and frame.modality == "INTENDED" and frame.time == "FUTURE":
        predicate, identity = "PLAN", (str(key.attempt),)
    elif (frame.predicate == "DO_ACTIVITY" and frame.modality == "ASSERTED" and frame.aspect == "COMPLETED"
          and frame.polarity == "POSITIVE"):
        predicate, identity = "EVENT", (str(key.attempt),)
    else:
        return None
    if frame.embedded_modality or frame.requested_roles or frame.ability or frame.expressive:
        return None
    if predicate in ("EVENT", "PLAN") and (frame.event or frame.direction or frame.argument_phrase
                                          or frame.polarity == "NEGATIVE" and frame.negates != "PREDICATE"):
        return None
    offset = match.start("body")
    source = _source(view, knowledge, key, "REMEMBER_" + predicate,
                     (match.span("cue"), *((offset + edge.start, offset + edge.end) for edge in path)),
                     (edge.entry.lexeme_id for edge in path if edge.entry.status == "GROUNDED"))
    # Preserve the exact activity lemma from the admitted path for later realization.
    label = frame.object or frame.concept
    if predicate in ("EVENT", "PLAN"):
        verb = next((edge.entry.canonical for edge in path
                     if edge.entry.kind == "VERB" and edge.entry.concept == frame.concept), None)
        if verb is None:
            return None
        label = verb + (frame.object or "")
    value = memory.SemanticValue(label, frame.actor, frame.concept, frame.object, frame.polarity,
                                 frame.modality, frame.time, frame.aspect, time_label(scoped.view, frame))
    return Reading("SET", predicate, _identity(*identity), None, value, view.span(*match.span()), source)


def _project_command(view, knowledge, key, match, op, predicate, *, contextual=False, reference=None,
                     historical=False, preserve_rejection=False):
    fields = match.groupdict()
    project = _label(fields.get("project") or fields.get("title") or "")
    reason = None
    detail = project if predicate == "PROJECT" and op == "SET" else _label(fields.get("detail") or "")
    if project in _UNBOUND_PROJECT:
        reason = "UNRESOLVED_PROJECT"
    elif op in ("SET", "CORRECT"):
        if (predicate == "METHOD" and detail in _METHOD_WITHOUT_OBJECT
                or predicate == "PROJECT_EVENT" and _FUTURE_EVENT.match(detail)
                or not detail or predicate != "QUESTION" and
                (_UNASSERTED_DETAIL.search(detail) or _DETAIL_QUESTION_OR_CHOICE.search(detail))):
            reason = "INCOMPLETE_PROJECT_DETAIL"
    if reason and not preserve_rejection:
        return None
    construction = f"{op}_{predicate}"
    if contextual:
        construction = "DISCOURSE_" + construction
    source = _source(view, knowledge, key, construction,
                     (match.span(), *(match.span(name) for name, label in fields.items() if label)))
    if reason:
        # Retain the matched operation and spans, never a usable entity or payload.
        return Reading(op, predicate, None, None, None, view.span(*match.span()), source,
                       project or None, reference=reference, historical=historical, reason=reason)
    value = None
    if detail:
        value = memory.SemanticValue(detail, "SPEAKER", predicate, project or None,
                                     modality=_PROJECT_MODALITY.get(predicate, "ASSERTED"))
    member = _identity(detail) if predicate == "INTENT" and detail else None
    return Reading(op, predicate, _identity(project) if project else None, None, value, view.span(*match.span()),
                   source, project or None, reference=reference, historical=historical, member=member)


def _reference(match):
    mention = match.groupdict().get("ref") or ""
    if mention.endswith("แรก"):
        return "FIRST"
    if mention.endswith("ที่สอง"):
        return "SECOND"
    return "ACTIVE"


def _project_desire(view, knowledge, key, project_subject):
    if project_subject is None or not (match := _PROJECT_DESIRE.fullmatch(view.nfc)):
        return None
    start = match.start("detail")
    explicit = match["project_ref"] is not None
    for construction, reference, subjects, pattern in _PROJECT_DESIRE_PAYLOADS:
        if (reference == "REFERENCE" and not explicit or reference == "IMPLICIT" and explicit
                or subjects and not project_subject.startswith(subjects)):
            continue
        payload = pattern.fullmatch(match["detail"].rstrip())
        if payload is None:
            continue
        reading = _project_command(view, knowledge, key, match, "SET", "INTENT",
                                   contextual=True, reference="ACTIVE")
        if reading is None or reading.source is None:
            return None
        operands = tuple(view.span(start + a, start + b) for a, b in
                         (payload.span(role) for role in payload.groupdict()))
        if any(part.raw_span is None for part in operands):
            return None
        source = replace(reading.source, construction=f"{reading.source.construction}_{construction}",
                         spans=tuple(dict.fromkeys((*reading.source.spans, *operands))))
        return replace(reading, source=source)
    return None


def _project_continuation(view, knowledge, key, project_subject):
    text = view.nfc
    if match := _PROJECT_INTRO.fullmatch(text):
        return _project_command(view, knowledge, key, match, "SET", "PROJECT", contextual=True,
                                preserve_rejection=True)
    if match := _PROJECT_SUMMARY.fullmatch(text):
        return _project_command(view, knowledge, key, match, "SUMMARY", "PROJECT", reference="ACTIVE")
    if match := _PROJECT_UNSPECIFIED.fullmatch(text):
        return _project_command(view, knowledge, key, match, "READ", "PROJECT", reference="UNSPECIFIED")
    for pattern, default in ((_PROJECT_SLOT_QUERY, None), (_PROJECT_SLOT_FOLLOWUP, None),
                             (_PROJECT_IMPLICIT_QUERY, None), (_PROJECT_HISTORY, None),
                             (_PROJECT_METHOD_QUERY, "METHOD"), (_PROJECT_PLAN_QUERY, "PROJECT_PLAN")):
        if match := pattern.fullmatch(text):
            predicate = default or _PROJECT_SLOTS[match["slot"]]
            return _project_command(view, knowledge, key, match, "READ", predicate, reference=_reference(match),
                                    historical=pattern is _PROJECT_HISTORY)
    for op, default, pattern in _PROJECT_DETAIL:
        if match := pattern.fullmatch(text):
            predicate = default or _PROJECT_SLOTS[match["slot"]]
            return _project_command(view, knowledge, key, match, op, predicate, contextual=True,
                                    reference="ACTIVE", preserve_rejection=True)
    return _project_desire(view, knowledge, key, project_subject)


def _semantic_reading(analysis, knowledge, key, analyze, project_subject):
    view = analysis.view
    raw = view.nfc
    if match := _PROJECT_RETURN.fullmatch(raw):
        return _project_command(view, knowledge, key, match, "TOPIC", "PROJECT", reference="RETURN")
    for op, pattern in (("SET", _PROJECT_WRITE), ("SET", _PROJECT_HAVE_GOAL), ("CORRECT", _PROJECT_CORRECT),
                        ("READ", _PROJECT_READ), ("READ", _PROJECT_OWNED_READ), ("TOPIC", _PROJECT_TOPIC)):
        if match := pattern.fullmatch(raw):
            predicate = "PROJECT" if op == "TOPIC" else _PROJECT_SLOTS[match.groupdict().get("slot", "เป้าหมาย")]
            return _project_command(view, knowledge, key, match, op, predicate, preserve_rejection=True)
    if match := _SELF_READ.fullmatch(raw):
        predicate = "ROLE" if match["role"] else "PREFERENCE"
        selector = () if match["role"] else (("polarity", "NEGATIVE" if match["negative"] else "POSITIVE"),)
        return Reading("READ", predicate, _identity("speaker") if match["role"] else None, None, None,
                       view.span(*match.span()), selector=selector)
    if match := _PLAN_READ.fullmatch(raw):
        verbs = {row.entry.concept for row in knowledge.exact(match["verb"])
                 if row.entry.kind == "VERB" and row.entry.status == "GROUNDED"}
        if len(verbs) == 1:
            return Reading("READ", "PLAN", None, None, None, view.span(*match.span()),
                           selector=(("concept", next(iter(verbs))),))
    if match := _EVENT_READ.fullmatch(raw):
        if resolved := _exact_frame(view, knowledge, key, match.span("body"), analyze):
            scoped, frame, _ = resolved
            if frame.predicate == "DO_ACTIVITY" and frame.modality == "QUESTIONED" and frame.requested_role == "THEME":
                anchor = time_label(scoped.view, frame)
                if anchor:
                    return Reading("READ", "EVENT", None, None, None, view.span(*match.span()),
                                   selector=(("concept", frame.concept), ("temporal_label", anchor)))
    if match := _REMEMBER.fullmatch(raw):
        return _frame_write(analysis, knowledge, key, match, analyze)
    return _project_continuation(view, knowledge, key, project_subject)


def _read_evidence(analysis, knowledge, key, analyze, *, project_subject=None):
    """Keep the original operation even when its entity cannot be bound."""
    if analysis.status == "ABSTAIN" or len(analysis.view.nfc) > _MAX_CLAIM_LENGTH:
        return None
    for op, predicate, pattern in _PATTERNS:
        if match := pattern.fullmatch(analysis.view.nfc):
            return _counted_reading(analysis, knowledge, key, op, predicate, match)
    subject = project_subject if analysis.status in ("SUPPORTED", "UNSUPPORTED") else None
    return _semantic_reading(analysis, knowledge, key, analyze, subject)


def _legacy_reading(reading):
    if reading is not None and reading.reason in (
            "UNRESOLVED_ENTITY", "UNRESOLVED_PROJECT", "INCOMPLETE_PROJECT_DETAIL"):
        return None
    return reading


def read(analysis, knowledge, key, analyze, *, project_subject=None):
    return _legacy_reading(_read_evidence(analysis, knowledge, key, analyze, project_subject=project_subject))


def pending_tag(reading):
    return "r22-memory-" + (reading.unit if reading.predicate == "QUANTITY" else "attribute")


def from_pending(tag, view, knowledge, key):
    if tag and tag.startswith("pilot-topic-"):
        _, _, op, predicate, selection = tag.split("-", 4)
        project = _label(view.nfc)
        if (op in ("TOPIC", "READ", "SUMMARY") and predicate in memory.PROJECT_SLOTS
                and project not in _UNBOUND_PROJECT and re.fullmatch(r"[ก-๙a-zA-Z0-9 ]{1,40}", project)):
            source = _source(view, knowledge, key, "PENDING_PROJECT", ((0, len(view.nfc)),))
            return Reading(op, predicate, _identity(project), None, None, view.span(0, len(view.nfc)),
                           source, project, historical=selection == "PAST")
    prefix = "r22-memory-"
    if not tag or not tag.startswith(prefix):
        return None
    kind = tag.removeprefix(prefix)
    if kind != "attribute" and kind not in _UNIT_TEXT:
        return None
    noun = view.nfc
    if len(noun) > _MAX_CLAIM_LENGTH or not (entity := entity_id(noun, knowledge)):
        return None
    return Reading("READ", "ATTRIBUTE" if kind == "attribute" else "QUANTITY", entity,
                   None if kind == "attribute" else kind, None, view.span(0, len(noun)), label=noun)


def matching_facts(store, reading):
    keys = set(memory.resolve(store, owner=store.principal, predicate=reading.predicate, entity=reading.entity))
    return tuple(fact for fact in store.facts if fact.key in keys and owned_fact(store, fact)
                 and (reading.member is None or fact.key.member == reading.member)
                 and (reading.unit is None or type(fact.value) is memory.Quantity and fact.value.unit == reading.unit)
                 and all(getattr(fact.value, role, None) == value for role, value in reading.selector))


def owned_fact(store, fact):
    return (fact.key.owner == store.principal and fact.evidence is not None and fact.evidence.turn == fact.origin
            and (fact.origin.session_id, fact.origin.generation) == (store.version.session_id, store.version.generation))


def value_text(value):
    if type(value) is memory.Quantity:
        return "ยังไม่ทราบจำนวนครับ" if value.amount is None else f"{value.amount} {_UNIT_TEXT[value.unit]}"
    if type(value) is memory.SemanticValue:
        return value.label
    return f"สี{value}"
