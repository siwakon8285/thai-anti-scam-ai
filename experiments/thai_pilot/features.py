"""Typed event features shared by the grammar and response realization."""

from dataclasses import dataclass, field
from typing import Literal

from .orthography import Evidence
from .resources import Entry


ModifierKind = Literal["MANNER", "DEGREE", "FREQUENCY", "DURATION"]
OperatorKind = Literal["QUESTION", "NEGATION", "MODAL", "ASPECT", "PHASE"]


@dataclass(frozen=True, slots=True)
class TemporalAttachment:
    """A cue attached to one Frame as its reference time or event aspect."""

    kind: Literal["REFERENCE_TIME", "EVENT_ASPECT"]
    value: str
    label: str = field(compare=False)
    evidence: Evidence = field(compare=False)


@dataclass(frozen=True, slots=True)
class Modifier:
    kind: ModifierKind
    value: str
    surface: str = field(compare=False)
    evidence: Evidence | None = field(default=None, compare=False)
    attachment: Literal["EVENT", "PHASE"] = "EVENT"


@dataclass(frozen=True, slots=True)
class Operator:
    kind: OperatorKind
    value: str
    evidence: Evidence | None = field(default=None, compare=False)


@dataclass(frozen=True, slots=True)
class EventComposition:
    """Operators wrap the event from outermost to innermost.

    DEGREE attaches to the immediately preceding MANNER. Other modifiers
    attach to the event inside the operators.
    """

    verb: str = field(compare=False)
    modifiers: tuple[Modifier, ...] = ()
    operators: tuple[Operator, ...] = ()
    theme: str | None = field(default=None, compare=False)


@dataclass(frozen=True, slots=True)
class EventAttachment:
    """One event role and the lexical evidence licensing its value."""

    role: Literal["DESTINATION", "LOCATION", "COMPANION"]
    concept: str
    label: str
    head: Evidence = field(compare=False)
    cue: Evidence | None = field(default=None, compare=False)


@dataclass(frozen=True, slots=True)
class SituatedEvent(EventComposition):
    attachments: tuple[EventAttachment, ...] = ()


_MODIFIER_VALUES = {
    "MANNER": frozenset(("SLOW", "FAST")),
    "DEGREE": frozenset(("HIGH", "LOW", "EXTREME")),
    "FREQUENCY": frozenset(("DAILY", "OFTEN")),
    "DURATION": frozenset(("TWO_HOURS", "HALF_HOUR")),
}


def event_modifier(entry: Entry, evidence: Evidence) -> Modifier | None:
    if entry.status != "GROUNDED" or entry.concept not in _MODIFIER_VALUES.get(entry.kind, ()):
        return None
    return Modifier(entry.kind, entry.concept, entry.canonical, evidence)


def compatible_modifier(existing: tuple[Modifier, ...], new: Modifier) -> bool:
    if any(item.kind == new.kind for item in existing):
        return False
    return new.kind != "DEGREE" or bool(existing and existing[-1].kind == "MANNER")


def licenses_operator(entry: Entry, operator: Operator, *, outer_negation: bool) -> bool:
    """Check the lexical class and value consumed by an Event operator."""
    kind, value = operator.kind, operator.value
    token = entry.kind
    if kind == "QUESTION":
        return value == "QUESTIONED" and (token in ("WH", "WH_ACTOR", "WH_LOCATION", "POLAR")
                                           or token == "PUNCTUATION" and entry.canonical == "?")
    if entry.status != "GROUNDED":
        return False
    if kind == "PHASE":
        return token in ("PHASE_PREFIX", "PHASE_SUFFIX", "STOP") and value == entry.concept
    if kind == "ASPECT":
        return (token in ("ASPECT", "PROGRESSIVE") and value == entry.concept
                or token == "CONTINUATIVE" and value == "CONTINUING")
    if kind == "MODAL":
        return (token in ("MODAL", "EVIDENTIAL") and value == entry.concept
                or token in ("ABILITY", "ABILITY_NEG") and value == "ABLE")
    if kind == "NEGATION":
        if token == "NEG":
            return value == ("NEGATIVE" if outer_negation else entry.concept)
        return token == "ABILITY_NEG" and value == "NEGATIVE"
    return False
