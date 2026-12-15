"""Typed transaction output and invocation-scoped evidence for TASK-023C."""

from dataclasses import dataclass, field, fields, replace
from datetime import date

from experiments.thai_pilot.orthography import TextView


@dataclass(frozen=True, slots=True)
class Meaning:
    status: str = "RESOLVED"
    intent: str | None = None
    operation: str | None = None
    transaction_type: str | None = None
    amount: str | None = None
    currency: str | None = None
    old_amount: str | None = None
    excluded_amount: str | None = None
    excluded_currency: str | None = None
    category: str | None = None
    date_time: str | None = None
    date_cue: str | None = None
    number_cue: str | None = None
    polarity: str | None = None
    negation_scope: str | None = None
    roles: tuple[tuple[str, str | None], ...] = ()
    modality: str | None = None
    requested_fields: tuple[str, ...] = ()
    record_ref: tuple[str, int] | None = None
    reference: str | None = None
    unresolved: str | tuple[str, ...] | None = None

    def projection(self):
        return {item.name: dict(self.roles) if item.name == "roles" else getattr(self, item.name)
                for item in fields(self)}


@dataclass(frozen=True, slots=True, eq=False)
class Snapshot:
    language: str
    today: date
    generation: int = 0
    sequence: int = 0
    lineage: object = field(default_factory=object, repr=False)
    records: tuple["Record", ...] = ()
    pending: "Result | None" = None

    def __post_init__(self):
        if self.language not in {"th", "en"} or type(self.today) is not date:
            raise ValueError("invalid experimental context")


@dataclass(frozen=True, slots=True, eq=False)
class Source:
    view: TextView
    lineage: object = field(repr=False)
    generation: int
    turn: int


@dataclass(frozen=True, slots=True, eq=False)
class Evidence:
    field: str
    rule: str
    source: Source = field(repr=False)
    nfc_span: tuple[int, int]
    raw_span: tuple[int, int]


@dataclass(frozen=True, slots=True)
class Result:
    meaning: Meaning
    source: Source
    context: Snapshot = field(repr=False)
    evidence: tuple[Evidence, ...] = field(repr=False)
    _issued: tuple = field(repr=False)

    @property
    def write_authorized(self):
        return False


@dataclass(frozen=True, slots=True)
class Record:
    id: str
    revision: int
    result: Result


def issue(meaning, source, context, evidence):
    result = Result(meaning, source, context, evidence, (meaning, source, context, evidence))
    if not verify_evidence(result):
        raise ValueError("invalid experimental evidence")
    return result


def verify_evidence(result):
    issued = (result.meaning, result.source, result.context, result.evidence)
    if len(result._issued) != len(issued) or any(a is not b for a, b in zip(result._issued, issued)):
        return False
    context = result.context
    if (result.source.lineage is not context.lineage or result.source.generation != context.generation
            or result.source.turn != context.sequence + 1):
        return False
    inherited = [item for record in context.records for item in record.result.evidence]
    if context.pending is not None:
        inherited.extend(context.pending.evidence)
    for item in result.evidence:
        if (item.source.lineage is not context.lineage or item.source.generation != context.generation
                or item.source is not result.source and not (
                    item.source.turn < result.source.turn and any(item is prior for prior in inherited))):
            return False
        a, b = item.nfc_span
        if not 0 <= a < b <= len(item.source.view.nfc) or item.source.view.span(a, b).raw_span != item.raw_span:
            return False
    required = {key for key, value in result.meaning.projection().items()
                if key != "status" and value is not None and value != () and value != {}}
    return required <= {item.field for item in result.evidence}


def _require_current(context, result):
    if result.context is not context or not verify_evidence(result):
        raise ValueError("stale or foreign experimental result")


def seed_record(context, result, record_id, revision):
    """Seed synthetic fixture data through a trusted caller, outside analysis."""
    _require_current(context, result)
    meaning = result.meaning
    existing = next((record for record in context.records if record.id == record_id), None)
    if (not record_id or type(revision) is not int or revision < 1 or existing and revision <= existing.revision
            or (meaning.status, meaning.intent, meaning.polarity, meaning.modality) != (
                "RESOLVED", "REPORT", "POSITIVE", "ASSERTED"
            ) or meaning.amount is None or dict(meaning.roles).get("owner") != "SPEAKER"):
        raise ValueError("invalid synthetic record")
    kept = tuple(record for record in context.records if record.id != record_id)
    return replace(context, records=(*kept, Record(record_id, revision, result)),
                   sequence=context.sequence + 1, pending=None)


def publish_question(context, result, *, write, flush):
    """Deliver a caller-supplied synthetic assistant question into this session."""
    _require_current(context, result)
    if (result.meaning.status, result.meaning.intent, result.meaning.modality) != (
            "RESOLVED", "ASK_VALUE", "QUESTIONED") or result.meaning.reference is not None:
        raise ValueError("unsupported synthetic question")
    text = result.source.view.raw
    try:
        count = write(text)
        if type(count) is not int or count != len(text):
            raise OSError("incomplete write")
        flush()
    except (OSError, ValueError):
        return replace(context, pending=None, sequence=context.sequence + 1)
    return replace(context, pending=result, sequence=context.sequence + 1)


def reset(context):
    return replace(context, generation=context.generation + 1, sequence=0, records=(), pending=None)
