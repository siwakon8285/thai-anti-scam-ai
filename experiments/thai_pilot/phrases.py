"""Evidence-bearing nominal constituents shared by argument constructions."""

from dataclasses import dataclass, replace
from itertools import groupby
import re
from sys import get_int_max_str_digits

from .concept_graph import GraphEdge, GraphLimit
from .knowledge import ConceptLimit, ConceptRelation
from .lexicon import CapacityLimit, Lexeme


_CARDINAL = re.compile(r"(?:[0-9]{1,10}|[๐-๙]{1,10})")
_MIXED_CARDINAL = re.compile(r"[0-9๐-๙]{1,10}")
_CLASS_CONCEPT = {"ANIMAL": "สัตว์", "VEHICLE": "ยานพาหนะ", "DRINK": "เครื่องดื่ม"}
NUMERAL_KINDS = ("OPAQUE", "CARDINAL_WORD")
_MILLION = 10**6
_SCALES = {str(10**exponent): 10**exponent for exponent in range(1, 6)}
_COEFFICIENTS = {str(n): n for n in range(1, 10)}
_TENS_COEFFICIENTS = {"TENS_TWO": 2, **{str(n): n for n in range(3, 10)}}
_FINAL_UNITS = {"FINAL_ONE": 1, **{str(n): n for n in range(2, 10)}}
_THAI_FRAGMENT = re.compile(r"[ก-ฮะ-ฺเ-๎]+")


@dataclass(frozen=True, slots=True)
class PhrasePart:
    kind: str
    lexemes: tuple[Lexeme, ...]
    quantity: tuple[int, str] | None = None
    child: int | None = None
    class_evidence: tuple[ConceptRelation | GraphEdge, ...] = ()


@dataclass(frozen=True, slots=True)
class NominalPhrase:
    head: Lexeme | None
    parts: tuple[PhrasePart, ...]
    constituents: tuple[NominalPhrase, ...] = ()
    recognized_surface: bool = False

    def with_quantity(self, part):
        return replace(self, parts=(*self.parts, part))

    @property
    def depth(self):
        depths = []
        for node in (*self.constituents, self):
            depths.append(1 + max((depths[part.child] for part in node.parts if part.child is not None), default=0))
        return depths[-1]

    def semantic_key(self):
        def lexical_key(edge):
            entry = edge.entry
            return entry.kind, entry.concept, entry.canonical if entry.kind == "RELATION" else None

        return tuple((lexical_key(node.head) if node.head else None,
                      tuple((part.kind, tuple(map(lexical_key, part.lexemes)), part.quantity, part.child)
                            for part in node.parts))
                     for node in (*self.constituents, self))


def nominal_modifiers(cursor, head, scope):
    """Fold a right-branching chain whose intermediate heads are relational nouns."""
    parts = []
    if modifier := cursor.take("NOMINAL_PROPERTY"):
        parts.append(PhrasePart("PROPERTY", (modifier,)))
    links = []
    current = head
    while marker := cursor.take("NOMINAL_POSSESSOR"):
        if scope != "DIRECT" or current.entry.kind not in ("NOUN", "RELATION"):
            return None
        owner = cursor.take("PERSON", "RELATION")
        if not owner:
            return None
        links.append((marker, owner))
        current = owner

    constituents = []
    child = None
    # Each node points only to a previously constructed child. The separate
    # table keeps budget-sized trees safe to hash, inspect and serialize.
    for marker, owner in reversed(links):
        constituents.append(NominalPhrase(owner, (child,) if child else ()))
        child = PhrasePart("POSSESSOR", (marker,), child=len(constituents) - 1)
    if child:
        parts.append(child)
    return NominalPhrase(head, tuple(parts), tuple(constituents))


def cardinal(surface, *, allow_mixed=False):
    pattern = _MIXED_CARDINAL if allow_mixed else _CARDINAL
    return int(surface) if pattern.fullmatch(surface) else None


def classifier_classes(unit):
    return tuple(value.removeprefix("class.") for value in unit.entry.arguments if value.startswith("class."))


def _million_group(concepts, after_million):
    """Compose one group of descending decimal places below a million."""
    amount = 0
    previous_scale = _MILLION
    pending = None
    for concept in concepts:
        scale = _SCALES.get(concept)
        if scale is None:
            if pending is not None:
                return None
            pending = concept
            continue
        if scale >= previous_scale:
            return None
        coefficients = _TENS_COEFFICIENTS if scale == 10 else _COEFFICIENTS
        if pending is not None:
            coefficient = coefficients.get(pending)
        else:
            coefficient = 1 if scale == 10 or amount == 0 else None
        if coefficient is None:
            return None
        amount += coefficient * scale
        previous_scale = scale
        pending = None
    if pending is None:
        return amount
    units = _FINAL_UNITS if amount or after_million else _COEFFICIENTS
    digit = units.get(pending)
    return amount + digit if digit is not None else None


def _count_value(numbers):
    if len(numbers) == 1 and numbers[0].entry.kind == "OPAQUE":
        return cardinal(numbers[0].surface)
    if not numbers or any(edge.entry.kind != "CARDINAL_WORD" for edge in numbers):
        return None
    if len(numbers) == 1 and numbers[0].entry.concept == "0":
        return 0

    total = 0
    group = []
    for edge in numbers:
        if edge.entry.concept != "1000000":
            group.append(edge.entry.concept)
            continue
        value = _million_group(group, after_million=bool(total))
        if value is None:
            return None
        total = (total + value or 1) * _MILLION
        group.clear()
    value = _million_group(group, after_million=bool(total))
    if value is None:
        return None
    total += value

    # A cardinal must remain representable in a response and the evidence wire.
    # Values shorter than this bit bound cannot exceed Python's decimal limit.
    limit = get_int_max_str_digits()
    if limit and total.bit_length() >= 3 * limit and total >= 10**limit:
        raise CapacityLimit
    return total


def counted_part(numbers, unit):
    if not unit or unit.entry.kind != "CLASSIFIER" or (amount := _count_value(numbers)) is None:
        return None
    return PhrasePart("QUANTITY", (*numbers, unit), (amount, unit.entry.canonical))


def quantity_part(cursor, head, knowledge):
    numbers = []
    while number := cursor.take(*NUMERAL_KINDS):
        numbers.append(number)
    part = counted_part(tuple(numbers), cursor.take("CLASSIFIER"))
    if not (head and head.entry.kind == "NOUN" and part):
        return None
    license_path = classifier_license(head, part.lexemes[-1], knowledge)
    if license_path is None:
        return None
    return replace(part, class_evidence=license_path) if license_path else part


def classifier_license(head, unit, knowledge):
    """Return a compatible classifier's class path, or None if unlicensed."""
    if not unit.entry.arguments or head.entry.lexeme_id in unit.entry.arguments:
        return ()
    classes = classifier_classes(unit)
    if head.inference:
        return () if head.inference.anchor.label in classes else None
    licensed = {_CLASS_CONCEPT[label] for label in classes if label in _CLASS_CONCEPT}
    if not licensed:
        return None
    concept = head.entry.concept
    if concept in licensed:
        return ()
    try:
        for ancestor, path in knowledge.ancestor_paths(concept):
            if ancestor in licensed:
                return path
        # A declared classifier class can use the snapshot's reviewed
        # IS_A graph once explicit resource compatibility has been checked.
        if knowledge.concept_graph is not None:
            for ancestor, path in knowledge.concept_graph.ancestors(concept):
                if ancestor in licensed:
                    return path
    except (ConceptLimit, GraphLimit) as error:
        raise CapacityLimit from error
    return None


def unresolved_nominal(tokens, recognize=None, *, allow_toponym=False):
    """Export constituents of a slot without inferring headedness or a semantic class."""
    modifier = tokens[-1] if tokens and tokens[-1].entry.kind == "NOMINAL_PROPERTY" else None
    base = tokens[:-1] if modifier else tokens
    allowed = {"NOUN", "UNKNOWN", "VERB", "CARDINAL_WORD"}
    if allow_toponym:
        allowed.add("TOPONYM")
    if not base or any(edge.entry.kind not in allowed
                       or not _THAI_FRAGMENT.fullmatch(edge.surface) for edge in base):
        return None
    kinds = {edge.entry.kind for edge in base}
    contextual_tokens = kinds & {"VERB", "CARDINAL_WORD"}
    recognized = bool(contextual_tokens and recognize and recognize(base[0].start, base[-1].end))
    if "VERB" in kinds and not recognized:
        return None
    if "CARDINAL_WORD" in kinds and ("UNKNOWN" not in kinds or any(
            left.end != right.start for left, right in zip(base, base[1:]))):
        return None

    def component_kind(edge):
        return "UNKNOWN" if edge.entry.kind == "CARDINAL_WORD" else edge.entry.kind

    parts = []
    for kind, run in groupby(base, key=component_kind):
        if kind == "UNKNOWN":
            parts.append(PhrasePart("UNRESOLVED", tuple(run)))
        else:
            parts.extend(PhrasePart("LEXICAL", (edge,)) for edge in run)
    headless = NominalPhrase(None, tuple(parts), recognized_surface=recognized)
    if modifier:
        return NominalPhrase(None, (PhrasePart("BASE", (), child=0), PhrasePart("PROPERTY", (modifier,))),
                             (headless,))
    return headless
