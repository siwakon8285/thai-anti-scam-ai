"""Typed interpersonal evidence derived from licensed clause readings."""

from dataclasses import dataclass

from .orthography import Evidence


MARKED_REGISTERS = ("VULGAR", "FAMILIAR")


@dataclass(frozen=True, slots=True)
class PragmaticEvidence:
    function: str
    scope: str
    role: str | None
    register: str
    intensity: str | None
    evidence: tuple[Evidence, ...]
    sense_ids: tuple[str, ...]


def mark(tokens, function, scope, *, role=None, intensity=None):
    register = next((kind for kind in (*MARKED_REGISTERS, "CASUAL", "POLITE")
                     if any(token.entry.register == kind for token in tokens)), "UNMARKED")
    return PragmaticEvidence(function, scope, role, register, intensity, tuple(t.evidence for t in tokens),
                             tuple(t.entry.sense_id for t in tokens))


def is_epithet(tokens):
    return (len(tokens) == 2 and tokens[0].entry.kind == "ADDRESS_PREFIX"
            and tokens[1].entry.kind in ("EVALUATIVE", "TABOO_TERM"))


def clause_markers(tokens, scope):
    for token in tokens:
        entry = token.entry
        if entry.kind == "PERSON" and entry.register in MARKED_REGISTERS:
            role = None if scope == "QUOTED" and entry.concept in ("SPEAKER", "ADDRESSEE") else entry.concept
            yield mark((token,), "PERSON_MARKER", scope, role=role)
        elif entry.kind == "INTENSIFIER":
            yield mark((token,), "INTENSIFIER", scope, intensity=entry.concept)
