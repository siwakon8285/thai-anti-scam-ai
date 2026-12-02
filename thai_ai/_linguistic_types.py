"""Immutable value records for the standalone linguistic APIs."""

from dataclasses import dataclass, field, fields


def _immutable(value):
    return (value is None or type(value) in (str, int, bool)
            or isinstance(value, _Record)
            or type(value) is tuple and all(_immutable(member) for member in value))


class _Record:
    __slots__ = ()

    def __post_init__(self):
        if not all(_immutable(getattr(self, member.name)) for member in fields(self)):
            raise TypeError("linguistic_records_require_immutable_values")


class InvalidAnalysisContextError(ValueError):
    """The supplied snapshot violates the context contract."""


class AnalysisProcessingError(RuntimeError):
    """The analyzer could not produce a complete, validated result."""


@dataclass(frozen=True, slots=True)
class Span(_Record):
    space: str
    start: int
    end: int


@dataclass(frozen=True, slots=True)
class ContextStamp(_Record):
    session_id: str
    generation: int
    index: int
    turn_id: str


@dataclass(frozen=True, slots=True)
class Origin(_Record):
    session_id: str
    generation: int
    index: int
    turn_id: str
    source: str
    topic_id: str | None = None


@dataclass(frozen=True, slots=True)
class Evidence(_Record):
    kind: str
    origin: Origin | str
    span: Span | None = None
    raw_span: Span | None = None
    rule_id: str | None = None
    form_id: str | None = None
    transform_id: str | None = None
    class_id: str | None = None


@dataclass(frozen=True, slots=True)
class Target(_Record):
    id: str
    kind: str
    origin: Origin | str
    role: str | None = None
    label: str | None = field(default=None, repr=False)
    relation: tuple[str, str] | None = None


@dataclass(frozen=True, slots=True)
class Binding(_Record):
    status: str
    targets: tuple[Target, ...]
    reason: str
    evidence: tuple[Evidence, ...] = ()


@dataclass(frozen=True, slots=True)
class Argument(_Record):
    role: str
    value: Binding | str | int | tuple[int, str] = field(repr=False)
    evidence: tuple[Evidence, ...] = ()


@dataclass(frozen=True, slots=True)
class Segment(_Record):
    id: str
    span: Span
    kind: str
    parent_id: str | None = None
    attribution: Binding | None = None


@dataclass(frozen=True, slots=True)
class Frame(_Record):
    id: str
    segment_id: str
    predicate: str
    arguments: tuple[Argument, ...]
    mode: str
    source: str
    polarity: str | None = None
    aspect: str | None = None
    time: str | None = None
    negates: str | None = None
    requested_role: str | None = None
    evidence: tuple[Evidence, ...] = ()


@dataclass(frozen=True, slots=True)
class DialogueAct(_Record):
    function: str
    segment_id: str
    frame_id: str | None = None
    target: Binding | None = None
    goal: str | None = None
    evidence: tuple[Evidence, ...] = ()


@dataclass(frozen=True, slots=True)
class Affect(_Record):
    kind: str | None
    basis: str
    frame_id: str
    experiencer: Binding
    evidence: tuple[Evidence, ...]


@dataclass(frozen=True, slots=True)
class Issue(_Record):
    reason: str
    segment_id: str | None = None
    evidence: tuple[Evidence, ...] = ()


@dataclass(frozen=True, slots=True)
class Interpretation(_Record):
    acts: tuple[DialogueAct, ...] = ()
    frames: tuple[Frame, ...] = ()
    affects: tuple[Affect, ...] = ()
    topic: Binding | None = None
    issues: tuple[Issue, ...] = ()


@dataclass(frozen=True, slots=True)
class Candidate(_Record):
    id: str
    rule_id: str
    scope: tuple[str, ...]
    interpretation: Interpretation
    evidence: tuple[Evidence, ...]
    preconditions: tuple[str, ...]
    context_requirements: tuple[str, ...]
    ambiguity: str | None
    access: str
    disposition: str | None
    reason: str | None
    winner_id: str | None = None


@dataclass(frozen=True, slots=True)
class Analysis(_Record):
    resource_id: str
    input_kind: str
    status: str
    segments: tuple[Segment, ...]
    candidates: tuple[Candidate, ...]
    selected: tuple[str, ...]
    issues: tuple[Issue, ...]
    context_stamp: ContextStamp | None = None
    write_authorized: bool = False


@dataclass(frozen=True, slots=True)
class ContextTopic(_Record):
    id: str
    origin: Origin


@dataclass(frozen=True, slots=True)
class ContextAct(_Record):
    function: str
    target: Target
    origin: Origin
    frame: Frame | None = None


@dataclass(frozen=True, slots=True)
class PendingQuestion(_Record):
    answer_shape: str
    origin: Origin
    target: Target | None = None
    choices: tuple[Target, ...] = ()


@dataclass(frozen=True, slots=True)
class ContextFact(_Record):
    target_id: str
    predicate: str
    value: str | int | tuple[int, str] = field(repr=False)
    origin: Origin


@dataclass(frozen=True, slots=True)
class AnalysisContext(_Record):
    stamp: ContextStamp
    previous_act: ContextAct | None = None
    topic: ContextTopic | None = None
    pending_question: PendingQuestion | None = None
    referents: tuple[Target, ...] = ()
    facts: tuple[ContextFact, ...] = ()


ACT_GOALS = (
    ("GREET", "CONTACT"), ("CLOSE", "CONTACT"), ("REQUEST_INFO", "GET_INFO"),
    ("REQUEST_ACTION", "GET_ACTION"), ("STATE", "INFORM"), ("ANSWER", "INFORM"),
    ("AFFIRM", "INFORM"), ("DENY", "INFORM"), ("ACKNOWLEDGE", "SOCIAL"),
    ("APOLOGIZE", "SOCIAL"), ("THANK", "SOCIAL"), ("SHARE", "SOCIAL"),
    ("CLARIFY", "REPAIR"), ("CORRECT", "REPAIR"), ("SWITCH_TOPIC", "MANAGE_TOPIC"),
)


def records(value):
    """Traverse a record tree. References between records are IDs, not graph pointers."""
    yield value
    if isinstance(value, _Record):
        for member in fields(value):
            yield from records(getattr(value, member.name))
    elif type(value) is tuple:
        for member in value:
            yield from records(member)
