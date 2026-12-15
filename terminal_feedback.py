"""Collect and export selected terminal turns after explicit consent."""

from copy import deepcopy
from dataclasses import dataclass, field
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from unicodedata import normalize

from thai_ai import engine
from thai_ai._conversation_context import selected_readings
from thai_ai._linguistic_types import ACT_GOALS, Evidence, Origin, records
from thai_ai.result import Result
from thai_ai.session import Reason, SessionResult, Status


ENGINE_VERSION = "0.1"
LEGACY_SCHEMA_VERSION = 1
SESSION_SCHEMA_VERSION = 2
CONTEXTUAL_SCHEMA_VERSION = 3
MAX_TURNS = 10
MAX_INPUT_POINTS = 2048
MAX_RESPONSE_POINTS = 4096
MAX_NOTE_POINTS = 1000
CATEGORIES = {"1": "correct", "2": "incorrect"}


@dataclass(frozen=True, slots=True)
class FeedbackTurn:
    """A published reply and the version at which it was accepted."""

    raw_input: str = field(repr=False)
    result: SessionResult
    generation: int
    revision: int

    @property
    def legacy(self) -> Result | None:
        if self.result.status is Status.DELEGATED:
            return self.result.response
        return None

    @property
    def response(self) -> str:
        legacy = self.legacy
        return legacy.response if legacy is not None else self.result.response


@dataclass(frozen=True, slots=True)
class ContextualFeedbackTurn:
    raw_input: str = field(repr=False)
    response: str = field(repr=False)
    rule_id: str | None
    strategy: str
    summary: dict = field(repr=False)
    generation: int
    revision: int
    sequence: int


def contextual_summary(reply):
    readings = selected_readings(reply.analysis)
    dialogue_acts = tuple(dict.fromkeys(act.function for _, reading in readings for act in reading.acts))
    predicates = tuple(dict.fromkeys(frame.predicate for _, reading in readings for frame in reading.frames))
    evidence = tuple(item for _, reading in readings for item in records(reading) if type(item) is Evidence)
    spans = {}
    for item in evidence:
        span = item.raw_span or item.span
        if span is not None and item.origin == "CURRENT":
            space = "RAW" if span.space == "RAW" else "MATCHING"
            spans[space, span.start, span.end] = {"space": space, "start": span.start, "end": span.end}
    resolution = reply.resolution
    context_status = resolution.status if resolution else "NONE"
    context_reason = resolution.reason if resolution else None
    uses_prior = resolution is not None and (
        resolution.antecedent_turn_id is not None or any(type(item.origin) is Origin for item in evidence)
        or resolution.reason in ("CONTEXT_EXPIRED", "TOPIC_CHANGED", "CONTEXT_CAPACITY", "INCOMPATIBLE_TARGET")
    )
    return {
        "dialogue_acts": list(dialogue_acts[:16]), "frame_predicates": list(predicates[:16]),
        "strategy": reply.strategy, "context_status": context_status, "context_reason": context_reason,
        "uses_prior_context": uses_prior, "evidence_spans": list(spans.values())[:16],
        "name_outcome": reply.name_outcome, "publication_status": "PUBLISHED",
    }


class _Cancelled(Exception):
    pass


def _answer(prompt, question):
    text = prompt(question)
    if text.strip().lower() == "/cancel":
        raise _Cancelled
    return text


def _escape_nonprinting(text, *, allow_newlines=False):
    return "".join(
        char if char.isprintable() or (allow_newlines and char == "\n") else json.dumps(char)[1:-1]
        for char in text
    )


def _json(value, *, indent=None):
    text = json.dumps(value, ensure_ascii=False, indent=indent)
    # Preserve printable Thai and the JSON layout while escaping hidden characters.
    return _escape_nonprinting(text, allow_newlines=True)


def _select_turns(prompt, recent):
    choices = {str(number): turn for number, turn in enumerate(reversed(recent), 1)}
    for number, turn in choices.items():
        raw = turn.raw_input
        if isinstance(turn, ContextualFeedbackTurn):
            label = turn.strategy
        else:
            legacy = turn.legacy
            label = legacy.intent if legacy is not None else turn.result.status
        snippet = _json(raw[:60]) + ("..." if len(raw) > 60 else "")
        print(f"  {number}. {snippet} [{label}]")

    while True:
        text = _answer(prompt, "เลือกข้อความ (Enter = ล่าสุด หรือพิมพ์ 1,3): ").strip()
        keys = [key.strip() for key in text.split(",")] if text else ["1"]
        if len(keys) == len(set(keys)) and all(key in choices for key in keys):
            return [choices[key] for key in keys]
        print("เลือกหมายเลขที่แสดงโดยไม่ซ้ำกัน หรือพิมพ์ /cancel")


def _note(prompt, question):
    while True:
        text = _answer(prompt, question)
        if len(text) <= MAX_NOTE_POINTS:
            return text if text.strip() else None
        print(f"กรอกได้สูงสุด {MAX_NOTE_POINTS} code points")


def _describe_turn(prompt, turn):
    print(f"\nข้อความ {_json(turn.raw_input)}")
    print(f"คำตอบ {_json(turn.response)}")
    while True:
        category = _answer(prompt, "ผลคำตอบ (1 = ตรงเจตนา, 2 = ไม่ตรงเจตนา): ").strip()
        if category in CATEGORIES:
            break
        print("เลือก 1 หรือ 2 หรือพิมพ์ /cancel")
    record = {"raw_input": turn.raw_input}
    if isinstance(turn, ContextualFeedbackTurn):
        record.update(kind="contextual", actual_response=turn.response, rule_id=turn.rule_id, **turn.summary)
    elif (legacy := turn.legacy) is not None:
        record.update(kind="legacy", actual_intent=legacy.intent, actual_response=legacy.response,
                      rule_id=legacy.rule_id)
    else:
        evidence = turn.result.evidence
        record.update(
            kind="session",
            actual_response=turn.response,
            rule_id=evidence.rule_id,
            session_status=turn.result.status,
            decision_reason=evidence.reason,
            state_outcome=evidence.outcome,
            generation=turn.generation,
            revision=turn.revision,
            name_span=evidence.name_span,
            cue_span=evidence.cue_span,
        )
    record.update(
        feedback_category=CATEGORIES[category],
        user_intended_meaning=_note(prompt, "เจตนาที่ต้องการสื่อ (Enter เพื่อข้าม): "),
        user_comment=_note(prompt, "ความคิดเห็น (Enter เพื่อข้าม): "),
    )
    return record


_COMMON_FIELDS = frozenset(("kind", "raw_input", "actual_response", "rule_id", "feedback_category",
                            "user_intended_meaning", "user_comment"))
_KIND_FIELDS = {
    "legacy": frozenset(("actual_intent",)),
    "session": frozenset(("session_status", "decision_reason", "state_outcome", "generation", "revision",
                           "name_span", "cue_span")),
    "contextual": frozenset(("dialogue_acts", "frame_predicates", "strategy", "context_status",
                              "context_reason", "uses_prior_context", "evidence_spans", "name_outcome",
                              "publication_status")),
}
_ACT_CODES = frozenset(code for code, _ in ACT_GOALS)
_FRAME_CODES = frozenset(("ACTIVITY_STATUS", "ATTACH", "CAPABILITY", "COLOR", "COMMUNICATION_ERROR",
                          "COMMUTE", "CONFIRM_PROPOSITION", "CONFLICT", "DELETE", "DO_ACTIVITY", "EAT",
                          "FEEL", "HUMOR_EVALUATION", "IDENTITY", "INVITE_DISCUSSION", "IS_REFERENT", "LOSE", "MEAL_TIME",
                          "MENTION_OBJECT", "NAME", "PASS_EXAM", "POSSESS", "QUESTION_ANSWER", "RECOMMEND", "REPAIR", "REPORT",
                          "REQUEST", "REST", "SEND", "STORE", "SUMMARIZE", "UNCERTAINTY", "WEATHER", "WHY", "WIN"))
_STRATEGIES = frozenset(("CAPABILITY_LIMIT", "CONGRATULATE", "CONTEXT_CLARIFY", "DIRECT_ANSWER",
                         "EMPATHETIC_ACK", "REFERENCE_CLARIFY", "RELEVANT_FOLLOW_UP", "SOCIAL_ACK",
                         "UNRESOLVED_FALLBACK"))
_CONTEXT_REASONS = frozenset(("CONTEXT_CAPACITY", "CONTEXT_EXPIRED", "CONTEXT_MATCH", "EXPLICIT_TARGET",
                              "GRAMMATICAL_ROLE", "INCOMPATIBLE_TARGET", "MISSING_TARGET", "MULTIPLE_TARGETS",
                              "TOPIC_CHANGED"))
_RULE = re.compile(r"[a-z0-9][a-z0-9.-]*")
_CONTEXT_RULE = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")
_INTENTS = frozenset(("GREETING", "BOT_IDENTITY", "BOT_CAPABILITIES", "THANKS", "FAREWELL", "HELP", "UNKNOWN",
                      "EMPTY_INPUT"))


def _points(value, maximum, minimum=0):
    return type(value) is str and minimum <= len(value) <= maximum


def _count(value):
    return type(value) is int and value >= 0


def _span_points(start, end, size):
    return _count(start) and _count(end) and start < end <= size


def _codes(items, allowed):
    return (type(items) in (list, tuple) and len(items) <= 16
            and all(type(code) is str and code in allowed for code in items)
            and len(set(items)) == len(items))


def _validate_feedback_turn(turn):
    if type(turn) is not dict or type(turn.get("kind")) is not str or turn["kind"] not in _KIND_FIELDS:
        raise ValueError("invalid_feedback_turn")
    kind = turn["kind"]
    if set(turn) != _COMMON_FIELDS | _KIND_FIELDS[kind] or not (
        _points(turn["raw_input"], MAX_INPUT_POINTS) and _points(turn["actual_response"], MAX_RESPONSE_POINTS, 1)
        and turn["feedback_category"] in CATEGORIES.values()
        and all(turn[key] is None or _points(turn[key], MAX_NOTE_POINTS)
                for key in ("user_intended_meaning", "user_comment"))
    ):
        raise ValueError("invalid_feedback_turn")
    rule = turn["rule_id"]
    rule_pattern = _CONTEXT_RULE if kind == "contextual" else _RULE
    if rule is not None and (type(rule) is not str or rule_pattern.fullmatch(rule) is None):
        raise ValueError("invalid_feedback_rule")
    if kind == "legacy":
        if type(turn["actual_intent"]) is not str or turn["actual_intent"] not in _INTENTS:
            raise ValueError("invalid_feedback_intent")
        return
    raw = turn["raw_input"]
    matching_size = len(normalize("NFC", raw.strip()))
    if kind == "session":
        status = turn["session_status"]
        writes = status in (Status.SET, Status.CORRECTED)
        if (status == Status.DELEGATED or status not in tuple(Status) or turn["decision_reason"] not in tuple(Reason)
                or turn["state_outcome"] != ("WRITE" if writes else "KEEP")
                or not _count(turn["generation"]) or not _count(turn["revision"])
                or writes and turn["revision"] == 0):
            raise ValueError("invalid_feedback_session")
        for span in (turn["name_span"], turn["cue_span"]):
            if span is not None and (type(span) not in (tuple, list) or len(span) != 2
                                     or not _span_points(*span, matching_size)):
                raise ValueError("invalid_feedback_span")
        return
    status, reason = turn["context_status"], turn["context_reason"]
    if (turn["publication_status"] != "PUBLISHED" or turn["name_outcome"] != "KEEP"
            or not _codes(turn["dialogue_acts"], _ACT_CODES) or not _codes(turn["frame_predicates"], _FRAME_CODES)
            or type(turn["strategy"]) is not str or turn["strategy"] not in _STRATEGIES
            or type(turn["uses_prior_context"]) is not bool
            or status not in ("NONE", "RESOLVED", "AMBIGUOUS", "UNRESOLVED")
            or (reason is not None or turn["uses_prior_context"]) and status == "NONE"
            or status != "NONE" and (type(reason) is not str or reason not in _CONTEXT_REASONS)):
        raise ValueError("invalid_feedback_context")
    spans = turn["evidence_spans"]
    if type(spans) not in (tuple, list) or len(spans) > 16:
        raise ValueError("invalid_feedback_span")
    seen = set()
    for span in spans:
        if type(span) is not dict or set(span) != {"space", "start", "end"} or span["space"] not in ("RAW", "MATCHING"):
            raise ValueError("invalid_feedback_span")
        size = len(raw) if span["space"] == "RAW" else matching_size
        if not _span_points(span["start"], span["end"], min(size, MAX_INPUT_POINTS)):
            raise ValueError("invalid_feedback_span")
        identity = (span["space"], span["start"], span["end"])
        if identity in seen:
            raise ValueError("duplicate_feedback_span")
        seen.add(identity)


def build_feedback_report(turns, *, source_sha256):
    """Build the preview wire object from selected, rated publication records."""
    if (type(turns) is not tuple or not 1 <= len(turns) <= MAX_TURNS
            or type(source_sha256) is not str or re.fullmatch(r"[a-f0-9]{64}", source_sha256) is None):
        raise ValueError("invalid_feedback_report")
    for turn in turns:
        _validate_feedback_turn(turn)
    kinds = {turn["kind"] for turn in turns}
    version = (CONTEXTUAL_SCHEMA_VERSION if "contextual" in kinds else
               SESSION_SCHEMA_VERSION if "session" in kinds else LEGACY_SCHEMA_VERSION)
    clean_turns = deepcopy(list(turns))
    if version == LEGACY_SCHEMA_VERSION:
        for turn in clean_turns:
            del turn["kind"]
    return {
        "schema_version": version,
        "engine": {"version": ENGINE_VERSION, "source_sha256": source_sha256, "commit": None},
        "turns": clean_turns, "consent": True,
    }


def _source_fingerprint():
    source = Path(engine.__file__).resolve().parent
    digest = sha256()
    for path in sorted(source.rglob("*.py"), key=lambda path: path.relative_to(source).as_posix()):
        digest.update(path.relative_to(source).as_posix().encode("utf-8") + b"\0")
        digest.update(sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def _write_report(directory, payload):
    if directory.is_symlink():
        raise OSError("feedback/ must be a local directory, not a symbolic link")
    directory.mkdir(mode=0o700, exist_ok=True)
    file = NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="\n", dir=directory,
        prefix="report-", suffix=".json", delete=False,
    )
    path = Path(file.name)
    try:
        with file:
            file.write(payload)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return path


def collect_feedback(prompt, recent, directory):
    if not recent:
        print("\nยังไม่มีข้อความสำหรับรายงาน\n")
        return

    print(f"\nเลือกจากคู่ข้อความและคำตอบล่าสุดที่เก็บได้ สูงสุด {MAX_TURNS} คู่")
    print("ข้ามข้อความที่มีชื่อ เบอร์โทร IP พาธ หรือข้อมูลระบุตัวตน ยกเลิกด้วย /cancel, Ctrl+C หรือ Ctrl+D")

    try:
        chosen = _select_turns(prompt, recent)
        turns = tuple(_describe_turn(prompt, turn) for turn in chosen)
        report = build_feedback_report(turns, source_sha256=_source_fingerprint())
        payload = _json(report, indent=2) + "\n"
        print("\nตัวอย่าง JSON ที่จะบันทึกหากยืนยัน ตรวจข้อมูลส่วนตัวในทุกช่องก่อนยืนยัน")
        print(payload, end="")
        print("\nยินยอมบันทึกไฟล์ Feedback ลงในเครื่องหรือไม่?\n"
              "พิมพ์ y เพื่อยืนยัน\n"
              "พิมพ์ n เพื่อยกเลิก")
        while True:
            consent = _answer(prompt, "ยืนยัน (y/n): ").strip().lower()
            if consent == "y":
                break
            if consent == "n":
                raise _Cancelled
            print("กรุณาเลือก y/n")
        path = _write_report(directory, payload)
    except (_Cancelled, EOFError, KeyboardInterrupt):
        print("\nยกเลิกการส่งออก\n")
    except ValueError:
        print("\nข้อมูล Feedback ไม่ผ่านการตรวจ จึงยกเลิกการส่งออก\n")
    except OSError as error:
        print(f"\nบันทึกรายงานไม่สำเร็จ ({ascii(str(error))})\n")
    else:
        print(f"\nบันทึกรายงานที่ {_escape_nonprinting(str(path))}\n")
