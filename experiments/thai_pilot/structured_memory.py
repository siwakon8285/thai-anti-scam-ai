"""Immutable RAM-only reducer for typed commands from a trusted caller."""

from dataclasses import dataclass, field, replace
import re
from unicodedata import category, normalize

from thai_ai.conversation import TurnKey
from thai_ai.session import SessionVersion

from .orthography import Evidence

PROJECT_SLOTS = frozenset(("PROJECT", "GOAL", "DECISION", "QUESTION", "METHOD", "INTENT",
                           "OPINION", "PROJECT_PLAN", "PROJECT_EVENT"))
_KEYS = PROJECT_SLOTS | {"QUANTITY", "POSSESSION", "ATTRIBUTE", "RELATION", "PREFERENCE", "EVENT", "PLAN", "ROLE"}
_MUTATIONS = frozenset(("INCREASE", "DECREASE", "CORRECT", "CONFIRM", "RETRACT"))
_COUNT_OPERATIONS = frozenset(("INCREASE", "DECREASE"))
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,63}")
_MAX_QUANTITY = 10**9


def _identifier(value):
    return type(value) is str and _ID.fullmatch(value) is not None


def _label(value):
    return (type(value) is str and 0 < len(value) <= 80 and value == value.strip()
            and value == normalize("NFC", value) and all(category(ch)[0] != "C" for ch in value))


@dataclass(frozen=True, slots=True)
class FactKey:
    owner: str
    entity: str
    predicate: str
    member: str | None = None

    def __post_init__(self):
        if (not _identifier(self.owner) or not _identifier(self.entity) or self.predicate not in _KEYS
                or self.member is not None and (self.predicate != "INTENT" or not _identifier(self.member))):
            raise ValueError("invalid_fact_key")


@dataclass(frozen=True, slots=True)
class Quantity:
    amount: int | None
    unit: str

    def __post_init__(self):
        if not _identifier(self.unit) or (self.amount is not None and
                (type(self.amount) is not int or not 0 <= self.amount <= _MAX_QUANTITY)):
            raise ValueError("invalid_quantity")


@dataclass(frozen=True, slots=True)
class SemanticValue:
    label: str = field(repr=False)
    actor: str
    concept: str
    object: str | None = field(default=None, repr=False)
    polarity: str = "POSITIVE"
    modality: str = "ASSERTED"
    time: str | None = None
    aspect: str | None = None
    temporal_label: str | None = None


@dataclass(frozen=True, slots=True)
class Source:
    turn: TurnKey
    snapshot: str
    construction: str
    spans: tuple[Evidence, ...]
    lexical_ids: tuple[str, ...] = ()
    antecedent: TurnKey | None = None


type Value = Quantity | SemanticValue | str


@dataclass(frozen=True, slots=True)
class Fact:
    key: FactKey
    value: Value = field(repr=False)
    origin: TurnKey
    revision: int
    temporal: str | None = None
    epistemic: str = "ASSERTED"
    prior_origin: TurnKey | None = None
    evidence: Source | None = field(default=None, repr=False)
    subject: str | None = field(default=None, repr=False)


@dataclass(frozen=True, slots=True)
class Store:
    version: SessionVersion
    principal: str
    max_facts: int
    facts: tuple[Fact, ...] = ()
    last_write: int = 0
    superseded: tuple[Fact, ...] = field(default=(), repr=False)
    scope: object = field(default_factory=object, repr=False, compare=False)


@dataclass(frozen=True, slots=True)
class Command:
    turn: TurnKey
    op: str
    key: FactKey
    value: Value | None = field(default=None, repr=False)
    mode: str = "ASSERTED"
    prior_revision: int | None = None
    simulated_op: str | None = None
    temporal: str | None = None
    evidence: Source | None = field(default=None, repr=False)
    subject: str | None = field(default=None, repr=False)


@dataclass(frozen=True, slots=True)
class Outcome:
    status: str
    state: Store
    value: Value | None = field(default=None, repr=False)


@dataclass(frozen=True, slots=True)
class Proposal:
    base: Store
    command: Command
    preview: Outcome


@dataclass(frozen=True, slots=True)
class Receipt:
    proposal: Proposal
    published: bool


def new_store(session_id, principal, *, max_facts=128):
    TurnKey(session_id, 0, 1)  # Reuse the application session ID contract.
    if not _identifier(principal) or type(max_facts) is not int or not 0 < max_facts <= 4096:
        raise ValueError("invalid_store_configuration")
    return Store(SessionVersion(session_id, 0, 0), principal, max_facts)


def reset(state):
    return replace(state, version=SessionVersion(state.version.session_id, state.version.generation + 1, 0),
                   facts=(), last_write=0, superseded=())


def resolve(state, *, owner, predicate, entity=None):
    """Return every matching key in stable order. The caller must disambiguate."""
    if owner != state.principal:
        return ()
    matches = (fact.key for fact in state.facts if fact.key.owner == owner
               and fact.key.predicate == predicate and (entity is None or fact.key.entity == entity))
    return tuple(sorted(matches, key=lambda key: key.entity))


def _fresh(state, turn):
    version = state.version
    return (turn.session_id == version.session_id and turn.generation == version.generation
            and turn.attempt > state.last_write)


def _valid_value(key, value):
    if key.predicate == "QUANTITY":
        return type(value) is Quantity
    if type(value) is SemanticValue:
        return (_label(value.label) and value.actor == "SPEAKER" and _label(value.concept)
                and (value.object is None or _label(value.object))
                and value.polarity in ("POSITIVE", "NEGATIVE")
                and value.modality in ("ASSERTED", "PREFERRED", "INTENDED", "OPEN", "DESIRED", "OPINED"))
    return _label(value)


def _replace_fact(state, command, previous, value, *, epistemic="ASSERTED"):
    revision = state.version.revision + 1
    facts = tuple(f for f in state.facts if f.key != command.key)
    if value is not None:
        if type(value) is SemanticValue and value.modality == "OPEN":
            epistemic = "OPEN"
        elif command.evidence is not None and command.evidence.construction.startswith("DISCOURSE_"):
            epistemic = "DISCOURSE"
        temporal = command.temporal if command.temporal is not None else previous.temporal if previous else None
        subject = command.subject or (previous.subject if previous else None)
        facts = (*facts, Fact(command.key, value, command.turn, revision, temporal, epistemic,
                             previous.origin if previous else None, command.evidence, subject))
    history = (*state.superseded, previous)[-state.max_facts:] if previous else state.superseded
    updated = replace(state, facts=facts, version=replace(state.version, revision=revision),
                      last_write=command.turn.attempt, superseded=history)
    return Outcome("WRITE", updated, value)


def _arithmetic(previous, delta, operation):
    if (type(previous) is not Quantity or type(delta) is not Quantity or previous.unit != delta.unit
            or previous.amount is None or delta.amount is None or delta.amount == 0):
        return None
    amount = previous.amount + (delta.amount if operation == "INCREASE" else -delta.amount)
    return Quantity(amount, previous.unit) if 0 <= amount <= _MAX_QUANTITY else None


def _transition(state, command):
    if type(command) is not Command or type(command.turn) is not TurnKey or type(command.key) is not FactKey:
        raise TypeError("invalid_memory_command")
    if not _fresh(state, command.turn):
        return Outcome("STALE", state)
    if (command.key.owner != state.principal or command.subject is not None and not _label(command.subject)
            or command.evidence is not None and command.evidence.turn != command.turn):
        return Outcome("NO_CHANGE", state)
    if command.evidence is not None and (antecedent := command.evidence.antecedent) is not None:
        if ((antecedent.session_id, antecedent.generation) != (command.turn.session_id, command.turn.generation)
                or antecedent.attempt >= command.turn.attempt):
            return Outcome("NO_CHANGE", state)
    previous = next((fact for fact in state.facts if fact.key == command.key), None)
    if command.op == "READ":
        return Outcome("FOUND", state, previous.value) if previous else Outcome("UNKNOWN", state)
    if command.op == "SIMULATE":
        if (command.mode != "HYPOTHETICAL" or command.simulated_op not in _COUNT_OPERATIONS or not previous
                or type(command.prior_revision) is not int or command.prior_revision != previous.revision):
            return Outcome("NO_CHANGE", state)
        value = _arithmetic(previous.value, command.value, command.simulated_op)
        return Outcome("SIMULATED", state, value) if value is not None else Outcome("NO_CHANGE", state)
    needed_scope = "CONFIRMED_REFERENCE" if command.op == "CONFIRM" else "ASSERTED"
    if command.mode != needed_scope or command.temporal is not None and not _label(command.temporal):
        return Outcome("NO_CHANGE", state)
    if command.op == "SET":
        if not _valid_value(command.key, command.value):
            return Outcome("NO_CHANGE", state)
        if previous:
            return Outcome("NO_CHANGE" if previous.value == command.value else "CONFLICT", state)
        if len(state.facts) >= state.max_facts:
            return Outcome("CAPACITY_LIMIT", state)
        return _replace_fact(state, command, None, command.value)
    if (command.op not in _MUTATIONS or not previous or type(command.prior_revision) is not int
            or command.prior_revision != previous.revision):
        return Outcome("NO_CHANGE", state)
    if command.op == "RETRACT":
        return _replace_fact(state, command, previous, None) if command.value is None else Outcome("NO_CHANGE", state)
    if command.op == "CONFIRM":
        if (command.value != previous.value or previous.epistemic == "CONFIRMED"
                or command.temporal is not None):
            return Outcome("NO_CHANGE", state)
        return _replace_fact(state, command, previous, previous.value, epistemic="CONFIRMED")
    if command.op in _COUNT_OPERATIONS:
        value = _arithmetic(previous.value, command.value, command.op)
        return _replace_fact(state, command, previous, value) if value is not None else Outcome("NO_CHANGE", state)
    value = command.value
    if (not _valid_value(command.key, value) or type(value) is Quantity and value.unit != previous.value.unit
            or value == previous.value and command.temporal in (None, previous.temporal)):
        return Outcome("NO_CHANGE", state)
    return _replace_fact(state, command, previous, value)


def prepare(state, command):
    return Proposal(state, command, _transition(state, command))


def commit(state, proposal, receipt):
    """Replay only on the exact base snapshot with the matching receipt."""
    if type(proposal) is not Proposal or type(receipt) is not Receipt:
        raise TypeError("invalid_memory_receipt")
    if proposal.base is not state or receipt.proposal is not proposal:
        return Outcome("STALE", state)
    if receipt.published is not True:
        return Outcome("PUBLICATION_UNCONFIRMED", state)
    return _transition(state, proposal.command)
