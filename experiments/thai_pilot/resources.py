"""Pilot lexical bindings and the grammar's supported slot classes."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Entry:
    canonical: str
    kind: str
    concept: str
    register: str = "UNMARKED"
    source: str = "R7_PROJECT_RESOURCE"
    arguments: tuple[str, ...] = ()
    lexeme_id: str = ""
    sense_id: str = ""
    status: str = "GROUNDED"
    definition: str = ""
    source_version: str = ""
    source_license: str = ""
    source_origin: str = ""
    source_review: str = ""
    source_review_ref: str = ""
    source_sha256: str = ""


ENTITY_SLOTS = {
    "NAME_QUERY": ("IDENTITY", ("WH",)),
    "COPULA": ("ATTRIBUTE", ("ROLE_NOUN",)),
    "POSSESS": ("POSSESS", ("NOUN", "WH")),
    "ACQUIRE": ("ACQUIRE", ("NOUN", "WH")),
    "PREFER": ("PREFER", ("NOUN", "WH")),
    "DESIRE": ("DESIRE", ("NOUN", "WH")),
    "REQUEST": ("REQUEST", ("NOUN",)),
    "MOVE": ("MOVE", ("NOUN",)),
}
SKILLED_ACTIVITIES = frozenset(("READ", "WRITE", "COOK", "RUN", "EXERCISE"))
