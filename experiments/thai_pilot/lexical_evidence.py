"""Orthographic and lexical evidence for Pilot inspection."""

from dataclasses import dataclass
from itertools import accumulate
from unicodedata import category

from .orthography import Evidence


@dataclass(frozen=True, slots=True)
class LexicalNote:
    kind: str
    evidence: Evidence
    detail: str = ""


def lexical_notes(result):
    view = result.view
    notes = []
    if result.unknown:
        known_ends = [0] * len(view.nfc)
        spans = (edge.evidence for edge in result.lexemes if edge.entry.status == "LEXICAL_ONLY")
        for evidence in (*spans, *(item.evidence for item in result.vocabulary)):
            start, end = evidence.nfc_span
            known_ends[start] = max(known_ends[start], end)
        covering_end = tuple(accumulate(known_ends, max))
        unresolved_scope = result.status == "PARTIAL" and any(frame.scope == "UNRESOLVED" for frame in result.frames)
        for start, end in result.unknown:
            kind = ("UNRESOLVED_SEMANTIC_SPAN" if unresolved_scope else
                    "RECOGNIZED_UNRESOLVED" if end <= covering_end[start] else "UNKNOWN_SURFACE")
            notes.append(LexicalNote(kind, view.span(start, end)))
    for cluster in view.clusters:
        if category(cluster.text[0]).startswith("M"):
            notes.append(LexicalNote("ORPHAN_COMBINING_MARK", view.span(*cluster.span)))
    for index in result.selected_indices:
        reading = result.candidates[index]
        for edge in reading.lexical_path:
            if edge.transform == "RESEGMENTED_EDIT":
                notes.append(LexicalNote("RESEGMENTED_EDIT", edge.evidence, edge.entry.sense_id))
            elif edge.transform and edge.transform != "SPELLING_EDIT":
                notes.append(LexicalNote("LEXICAL_VARIATION", edge.evidence, edge.transform))
        for act in reading.acts:
            if act.function == "SOCIAL_OPEN":
                notes.append(LexicalNote("UNRESOLVED_SOCIAL_OR_ASSESSMENT", view.span(*act.span)))
    if "UNSUPPORTED_CONSTRUCTION" in result.issues:
        notes.append(LexicalNote("CONSTRUCTION_UNRESOLVED", view.span(0, len(view.nfc))))
    if result.status == "AMBIGUOUS" or any(edit.decision == "COMPETING" for edit in result.spelling):
        notes.append(LexicalNote("COMPETING_READINGS", view.span(0, len(view.nfc))))
    return tuple(dict.fromkeys(notes))
