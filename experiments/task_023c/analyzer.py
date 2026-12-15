"""Isolated Thai and English transaction constructions with a shared contract."""

from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from experiments.thai_pilot.orthography import view

from .contract import Evidence, Meaning, Snapshot, Source, issue, publish_question, reset, seed_record, verify_evidence
from .lexical import Token, tokenize


__all__ = ("Snapshot", "analyze", "plan", "publish_question", "reset", "seed_record", "verify_evidence")
_MAX_CHARS = 1024
_DATE_KINDS = ("DATE_CUE", "ISO_DATE", "SLASH_DATE")
_ZONE = ZoneInfo("Asia/Bangkok")


@dataclass(slots=True)
class Cursor:
    tokens: tuple[Token, ...]
    index: int = 0

    def kind(self, offset=0):
        index = self.index + offset
        return self.tokens[index].kind if index < len(self.tokens) else None

    def take(self, *kinds):
        if self.kind() in kinds:
            token = self.tokens[self.index]
            self.index += 1
            return token
        return None

    def require(self, *kinds):
        token = self.take(*kinds)
        if token is None:
            raise ConstructionError
        return token


class ConstructionError(Exception):
    pass


@dataclass(slots=True)
class Reading:
    source: Source
    context: Snapshot
    rule: str
    values: dict = field(default_factory=dict)
    evidence: list = field(default_factory=list)
    status: str = "RESOLVED"

    def mark(self, name, *tokens):
        for token in tokens:
            if token is not None and (span := self.source.view.span(*token.span)).raw_span is not None:
                self.evidence.append(Evidence(name, self.rule, self.source, span.nfc_span, span.raw_span))

    def put(self, name, value, *tokens):
        self.values[name] = value
        self.mark(name, *tokens)

    def problem(self, status, reason, *tokens):
        if "unresolved" not in self.values:
            self.status = status
            self.put("unresolved", reason, *tokens)

    def finish(self):
        return issue(Meaning(status=self.status, **self.values), self.source, self.context, tuple(self.evidence))


def _date_starts(cursor, offset=0):
    return (cursor.kind(offset) in (*_DATE_KINDS, "DATE_PREFIX", "MONTH") or
            cursor.kind(offset) == "NUMBER" and cursor.kind(offset + 1) == "MONTH")


def _date(cursor, context):
    prefix = cursor.take("DATE_PREFIX", "TOPIC_MARK")
    start = cursor.index
    first = cursor.require(*_DATE_KINDS, "NUMBER", "MONTH")
    cue, alternatives = None, ()
    day = None
    try:
        if first.kind == "DATE_CUE":
            cue = first.value
            day = context.today - timedelta(days=int(cue == "YESTERDAY"))
        elif first.kind == "ISO_DATE":
            day = date.fromisoformat(first.value)
        elif first.kind == "SLASH_DATE":
            a, b, year = map(int, first.value.split("/"))
            days = set()
            for month, number in ((a, b), (b, a)):
                try:
                    days.add(date(year, month, number))
                except ValueError:
                    continue
            if len(days) == 1:
                day = days.pop()
            else:
                alternatives = tuple(item.isoformat() for item in sorted(days))
        else:
            number, month = ((cursor.require("NUMBER"), first) if first.kind == "MONTH" else
                             (first, cursor.require("MONTH")))
            cursor.take("COMMA")
            year = cursor.require("NUMBER")
            day = date(int(year.value), int(month.value), int(number.value))
    except (ValueError, OverflowError):
        pass
    if cursor.take("CLOCK_PREFIX") or cursor.kind() == "CLOCK":
        clock = cursor.require("CLOCK")
        ampm = cursor.take("AMPM")
        cursor.take("CLOCK_SUFFIX")
        hour, minute = map(int, clock.value.split(":"))
        if ampm:
            hour = hour % 12 + (12 if ampm.value == "PM" else 0) if 1 <= hour <= 12 else 24
        if day is not None and 0 <= hour < 24 and 0 <= minute < 60:
            value = datetime.combine(day, time(hour, minute), _ZONE).isoformat()
        else:
            value = None
    else:
        value = day.isoformat() if day is not None else None
    return value, cue, alternatives, (prefix, *cursor.tokens[start:cursor.index])


def _apply_date(reading, temporal):
    if temporal is None:
        return
    value, cue, alternatives, anchors = temporal
    if value is not None:
        reading.put("date_time", value, *anchors)
    elif alternatives:
        reading.problem("AMBIGUOUS", alternatives, *anchors)
    else:
        reading.problem("PARTIAL", "INVALID_DATE", *anchors)
    if cue:
        reading.put("date_cue", cue, *anchors)


def _minor_units(number):
    whole, _, fraction = number.partition(".")
    if len(whole) > 16 or len(fraction) > 2:
        return None
    return str(int(whole) * 100 + int(fraction.ljust(2, "0")))


def _amount(cursor):
    prefix = cursor.take("CURRENCY")
    number = cursor.require("NUMBER")
    currency = prefix or cursor.take("CURRENCY")
    return number, currency


def _apply_amount(reading, amount, *, denied=False):
    number, currency = amount
    minor = _minor_units(number.value)
    if minor is None:
        reading.problem("PARTIAL", "INVALID_AMOUNT", number)
    elif currency is None:
        reading.put("number_cue", number.value, number)
        reading.problem("PARTIAL", "MISSING_CURRENCY", number)
    elif denied:
        reading.put("excluded_amount", minor, number)
        reading.put("excluded_currency", currency.value, currency)
        reading.problem("PARTIAL", "AMOUNT_DENIED", number)
    else:
        reading.put("amount", minor, number)
        reading.put("currency", currency.value, currency)


def _follow_up(cursor, reading, marker):
    temporal = _date(cursor, reading.context)
    cursor.take("TAIL")
    if cursor.kind() is not None:
        raise ConstructionError
    _, cue, _, anchors = temporal
    prior = reading.context.pending
    if prior is None:
        if cue:
            reading.put("date_cue", cue, *anchors)
        reading.problem("PARTIAL", "ANTECEDENT_OR_INTENT", marker)
        return
    _apply_date(reading, temporal)
    reading.put("reference", "PUBLISHED_ASSISTANT", marker)
    for key in ("intent", "operation", "requested_fields", "category", "modality"):
        reading.values[key] = getattr(prior.meaning, key)
    owner = dict(prior.meaning.roles).get("owner")
    if owner:
        reading.values["roles"] = (("owner", owner),)
    inherited_fields = {"intent", "operation", "requested_fields", "category", "modality", "roles"}
    reading.evidence.extend(item for item in prior.evidence if item.field in inherited_fields)


def _correction(cursor, reading, command):
    temporal = _date(cursor, reading.context) if _date_starts(cursor) else None
    category = cursor.require("CATEGORY")
    expense = cursor.take("EXPENSE_WORD")
    if temporal is None:
        temporal = _date(cursor, reading.context)
    cursor.require("FROM")
    old, old_currency = _amount(cursor)
    cursor.require("REPLACE_WITH", "TO")
    new, new_currency = _amount(cursor)
    if cursor.kind() is not None:
        raise ConstructionError
    day, _, _, anchors = temporal
    currency = new_currency or old_currency
    old_minor, new_minor = _minor_units(old.value), _minor_units(new.value)
    reading.put("intent", "CORRECT", command)
    reading.put("category", category.value, category)
    if (day is None or currency is None or old_minor is None or new_minor is None
            or old_currency and new_currency and old_currency.value != new_currency.value):
        reading.problem("PARTIAL", "INCOMPLETE_CORRECTION", command, *anchors, old, new)
        return
    _apply_date(reading, temporal)
    matching = [record for record in reading.context.records if (
        record.result.meaning.amount, record.result.meaning.currency, record.result.meaning.category,
        record.result.meaning.date_time
    ) == (old_minor, currency.value, category.value, day)
        and (not expense or record.result.meaning.transaction_type == "EXPENSE")]
    if len(matching) != 1:
        reading.problem("AMBIGUOUS" if matching else "PARTIAL",
                        "AMBIGUOUS_RECORD" if matching else "UNKNOWN_RECORD", command, category, old, *anchors)
        return
    record, = matching
    reading.put("operation", "UPDATE", command)
    reading.put("record_ref", (record.id, record.revision), command, old, *anchors)
    reading.put("old_amount", old_minor, old)
    reading.put("amount", new_minor, new)
    reading.put("currency", currency.value, currency)
    reading.values["transaction_type"] = record.result.meaning.transaction_type
    reading.evidence.extend(item for item in record.result.evidence
                            if item.field in {"amount", "date_time", "roles", "transaction_type"})


@dataclass(slots=True)
class Slots:
    category: Token | None = None
    counterparty: Token | None = None
    role_marker: Token | None = None
    amount: tuple | None = None
    temporal: tuple | None = None
    question: Token | None = None
    amount_negation: Token | None = None


def _read_slots(cursor, context, verb, temporal):
    slots = Slots(temporal=temporal)
    argument_start = cursor.index
    while cursor.kind() is not None:
        if cursor.kind() == "COMMA" and cursor.kind(1) == "BUT":
            cursor.take("COMMA")
        if slots.temporal is None and (_date_starts(cursor) or
                                       cursor.kind() == "TOPIC_MARK" and _date_starts(cursor, 1)):
            slots.temporal = _date(cursor, context)
        elif slots.category is None and cursor.kind() in {"CATEGORY", "TOPIC_MARK", "REPLACE_WITH"}:
            cursor.take("TOPIC_MARK", "REPLACE_WITH")
            cursor.take("ARTICLE")
            slots.category = cursor.require("CATEGORY")
        elif slots.amount is None and cursor.kind() in {"NUMBER", "CURRENCY", "BUT", "NEG_AMOUNT"}:
            conjunction = cursor.take("BUT")
            slots.amount_negation = cursor.require("NEG", "NEG_AMOUNT") if conjunction else cursor.take("NEG_AMOUNT")
            slots.amount = _amount(cursor)
        elif slots.counterparty is None and slots.role_marker is None and (
                cursor.kind() in {"TO", "FROM"} or
                context.language == "en" and verb.kind == "PAY" and cursor.index == argument_start
                and cursor.kind() == "PERSON"):
            slots.role_marker = cursor.take("TO", "FROM")
            if slots.role_marker and slots.role_marker.kind != ("TO" if verb.kind == "PAY" else "FROM"):
                raise ConstructionError
            slots.counterparty = cursor.take("PERSON")
            if slots.counterparty is None and cursor.kind() is not None:
                raise ConstructionError
        elif slots.question is None and (question := cursor.take("ASK_VALUE", "CONFIRM")):
            slots.question = question
        elif cursor.take("TAIL") and cursor.kind() is None:
            break
        else:
            raise ConstructionError
    return slots


def _roles(reading, actor, other, verb, quote_actor, hypothetical):
    primary, secondary = ("payer", "payee") if verb.kind == "PAY" else ("payee", "payer")
    actual = quote_actor.value if quote_actor and actor.value == "SPEAKER" else actor.value
    roles = {primary: actual}
    if other:
        roles[secondary] = other.value
    if not (quote_actor or hypothetical):
        roles["owner"] = "SPEAKER" if actual == "SPEAKER" else None
    reading.put("roles", tuple(sorted(roles.items())), actor, other, verb, quote_actor)
    if roles.get("owner") == "SPEAKER":
        reading.put("transaction_type", "EXPENSE" if verb.kind == "PAY" else "INCOME", verb, actor)


def _event(cursor, reading, terminal_question, *, quote_actor=None, hypothetical=None):
    temporal = _date(cursor, reading.context) if _date_starts(cursor) or (
        cursor.kind() == "TOPIC_MARK" and _date_starts(cursor, 1)) else None
    q_prefix = cursor.take("ASK_VALUE")
    auxiliary = cursor.take("AUX")
    actor = cursor.require("PERSON")
    cursor.take("AUX")
    negative = cursor.take("NEG")
    verb = cursor.require("PAY", "RECEIVE")
    cursor.take("MONEY_WORD")
    slots = _read_slots(cursor, reading.context, verb, temporal)
    question = q_prefix or slots.question or auxiliary or terminal_question
    if q_prefix and slots.question and q_prefix.kind != slots.question.kind:
        raise ConstructionError
    if (quote_actor or hypothetical) and (negative or slots.amount_negation or q_prefix or slots.question or auxiliary):
        raise ConstructionError
    if slots.amount_negation and negative:
        raise ConstructionError
    if quote_actor or hypothetical:
        marker, mode = (quote_actor, "QUOTED") if quote_actor else (hypothetical, "HYPOTHETICAL")
        reading.put("modality", mode, marker)
        reading.put("operation", "NONE", marker)
    elif question:
        ask_value = question.kind == "ASK_VALUE"
        reading.put("intent", "ASK_VALUE" if ask_value else "ASK_CONFIRM", question)
        reading.put("modality", "QUESTIONED", question)
        reading.put("operation", "READ", question)
        if ask_value:
            reading.put("requested_fields", ("amount",), question)
            if slots.amount:
                raise ConstructionError
    else:
        reading.put("intent", "REPORT", verb)
        reading.put("modality", "ASSERTED", actor, verb)
        reading.put("operation", "NONE", verb)
    reading.put("polarity", "NEGATIVE" if negative else "POSITIVE", negative or verb)
    if negative or slots.amount_negation:
        reading.put("negation_scope", "transaction" if negative else "amount", negative or slots.amount_negation)
    _roles(reading, actor, slots.counterparty, verb, quote_actor, hypothetical)
    _apply_date(reading, slots.temporal)
    if slots.category:
        reading.put("category", slots.category.value, slots.category)
    if slots.role_marker and slots.counterparty is None:
        reading.problem("PARTIAL", "MISSING_ROLE", slots.role_marker)
    if slots.amount:
        _apply_amount(reading, slots.amount, denied=slots.amount_negation is not None)
    elif reading.values.get("requested_fields") != ("amount",):
        reading.problem("PARTIAL", "MISSING_AMOUNT", verb)


def _split_terminal(tokens):
    if tokens and tokens[-1].kind in {"QUESTION", "STOP"}:
        return tokens[:-1], tokens[-1] if tokens[-1].kind == "QUESTION" else None
    return tokens, None


def _topic_fragment(tokens, reading):
    cursor = Cursor(tokens)
    temporal = _date(cursor, reading.context) if _date_starts(cursor) else None
    category = cursor.take("CATEGORY")
    if category is None:
        return False
    cursor.take("EXPENSE_WORD")
    if temporal is None and _date_starts(cursor):
        temporal = _date(cursor, reading.context)
    if cursor.kind() is not None:
        return False
    reading.rule = "unresolved_topic"
    reading.put("category", category.value, category)
    _apply_date(reading, temporal)
    reading.problem("AMBIGUOUS", "AMBIGUOUS_INTENT", category)
    return True


def _compose(tokens, reading):
    tokens, question = _split_terminal(tokens)
    cursor = Cursor(tokens)
    if cursor.kind() == "PERSON" and cursor.kind(1) == "SAY":
        actor = cursor.require("PERSON")
        reported = cursor.require("SAY")
        cursor.take("COMMA")
        opener = cursor.require("OPEN_QUOTE", "QUOTE")
        expected = "CLOSE_QUOTE" if opener.kind == "OPEN_QUOTE" else "QUOTE"
        if cursor.kind() is None or tokens[-1].kind != expected:
            raise ConstructionError
        inner, inner_question = _split_terminal(tokens[cursor.index:-1])
        if question or inner_question:
            raise ConstructionError
        reading.rule = "reported_clause"
        _event(Cursor(inner), reading, None, quote_actor=actor)
        reading.mark("modality", reported, opener, tokens[-1])
        return
    if clause := cursor.take("IF"):
        reading.rule = "conditional_clause"
        _event(cursor, reading, None, hypothetical=clause)
        return
    cursor.take("FOLLOW_PREFIX")
    if marker := cursor.take("FOLLOW"):
        reading.rule = "published_question_reference"
        _follow_up(cursor, reading, marker)
        return
    cursor.index = 0
    cursor.take("REQUEST")
    if marker := cursor.take("CORRECT"):
        reading.rule = "correction_request"
        _correction(cursor, reading, marker)
        return
    cursor.index = 0
    if not question and _topic_fragment(tokens, reading):
        return
    _event(cursor, reading, question)


def analyze(text, context, *, token_limit=128):
    if type(token_limit) is not int or token_limit < 1:
        raise ValueError("invalid token limit")
    source = Source(view(text, max_chars=_MAX_CHARS), context.lineage, context.generation, context.sequence + 1)
    if len(source.view.raw) > _MAX_CHARS or len(source.view.nfc) > _MAX_CHARS:
        return issue(Meaning(status="INCOMPLETE"), source, context, ())
    tokens, incomplete = tokenize(source.view.nfc, context.language, token_limit)
    reading = Reading(source, context, "transaction_clause")
    if incomplete:
        reading.problem("INCOMPLETE", "BUDGET", *tokens)
        return reading.finish()
    if not tokens:
        return issue(Meaning(status="UNSUPPORTED"), source, context, ())
    try:
        _compose(tokens, reading)
    except ConstructionError:
        reading = Reading(source, context, "unresolved_clause")
        unknown = tuple(token for token in tokens if token.kind == "UNKNOWN")
        has_predicate = any(token.kind in {"PAY", "RECEIVE"} for token in tokens)
        reason = "OOV_PREDICATE" if unknown and not has_predicate else "UNSUPPORTED_CONSTRUCTION"
        reading.problem("UNSUPPORTED", reason, *(unknown or tokens))
        reading.mark("diagnostic", *(token for token in tokens if token.kind in {
            "DATE_CUE", "CATEGORY", "CURRENCY", "NUMBER", "PERSON"
        }))
    return reading.finish()


def plan(result):
    if not verify_evidence(result) or result.meaning.status in {"UNSUPPORTED", "INCOMPLETE"}:
        return "ABSTAIN"
    meaning = result.meaning
    if meaning.status in {"PARTIAL", "AMBIGUOUS"}:
        return "CLARIFY"
    if meaning.polarity == "NEGATIVE" or meaning.modality in {"QUOTED", "HYPOTHETICAL"}:
        return "NON_ASSERTION"
    if meaning.operation == "UPDATE":
        return "PREVIEW_UPDATE"
    if meaning.operation == "READ":
        return "READ_REQUEST"
    return "REPORT"
