"""Shared source validation for candidate registration and selected claims."""

from dataclasses import dataclass

from .grammar import fragment_slots
from .lexicon import Lexeme
from .model import UnresolvedReference
from .orthography import Evidence, TextView
from .phrases import counted_part


@dataclass(frozen=True, slots=True)
class SourceLeaf:
    kind: str
    evidence: Evidence
    raw_origins: tuple[tuple[int, ...], ...]
    edit: object | None = None


@dataclass(frozen=True, slots=True)
class SourceCoverageProof:
    view: TextView
    leaves: tuple[SourceLeaf, ...]
    raw_layout: tuple[tuple[int, int], ...]


def inline_layout(source, start, end):
    """Test a span between retained components for horizontal spacing."""
    if not 0 < start < end < len(source.nfc):
        return False
    text = source.nfc[start:end]
    return text.isspace() and text.splitlines() == [text]


def source_coverage(source, canonical_view, candidate, deletions=()):
    if source != canonical_view:
        return "INVALID_COMPONENT_ORIGIN", None
    path = candidate.lexical_path
    if not path or any(left.end > right.start for left, right in zip(path, path[1:])):
        return "SOURCE_GAP", None

    unknown = candidate.unknown
    if any(right > start for (_, right), (start, _) in zip(unknown, unknown[1:])):
        return "SOURCE_CLASSIFICATION_CONFLICT", None
    cues = {id(relation.evidence): relation for relation in candidate.relations}
    operands = {id(piece) for frame in candidate.frames for piece in frame.evidence}
    components = (
        *(piece for frame in candidate.frames for piece in frame.evidence),
        *(piece for reference in candidate.references for piece in reference.evidence),
        *(relation.evidence for relation in candidate.relations),
        *(item.evidence for frame in candidate.frames if frame.event is not None
          for item in (*frame.event.modifiers, *frame.event.operators) if item.evidence is not None),
        *(proof.evidence for proof in candidate.graph_inferences),
    )
    if any(piece != source.span(*piece.nfc_span) for piece in components):
        return "INVALID_COMPONENT_ORIGIN", None

    def touches_component(start, end):
        return any(left < end and start < right for left, right in (piece.nfc_span for piece in components))

    assessed = any(frame.assessment is not None for frame in candidate.frames)
    typed_fragments = tuple(act.span for act in candidate.acts if act.function == "PARTIAL_ARGUMENT") if assessed else ()
    quantities = _quantity_edges(candidate, path)
    leaves = []
    offset = 0
    repairs = {edit.evidence.nfc_span[0]: edit for edit in deletions}

    def cover_gap(end):
        nonlocal offset
        while offset < end:
            edit = repairs.get(offset)
            if edit is not None:
                start, stop = edit.evidence.nfc_span
                if not start < stop <= end or edit.before != source.nfc[start:stop]:
                    return "SOURCE_GAP"
                if edit.evidence != source.span(start, stop):
                    return "INVALID_COMPONENT_ORIGIN"
                leaves.append(SourceLeaf("GROUNDED_LEXICAL", edit.evidence, source._sources[start:stop], edit))
            else:
                stop = min((start for start in repairs if offset < start < end), default=end)
                if not inline_layout(source, offset, stop):
                    return "SOURCE_GAP"
                if touches_component(offset, stop):
                    return "SOURCE_CLASSIFICATION_CONFLICT"
                leaves.append(SourceLeaf("WHITESPACE", source.span(offset, stop), source._sources[offset:stop]))
            offset = stop
        return None

    for edge in path:
        start, end = edge.start, edge.end
        if issue := cover_gap(start):
            return issue, None
        offset = end
        covered = any(left <= start < end <= right for left, right in unknown)
        if (edge.evidence != source.span(start, end) or edge.surface != source.nfc[start:end]
                and edge.transform not in ("SPELLING_EDIT", "RESEGMENTED_EDIT")):
            return "INVALID_COMPONENT_ORIGIN", None
        lexical_kind = edge.entry.kind
        if (lexical_kind == "UNKNOWN" or lexical_kind == "OPAQUE" and id(edge) not in quantities) and not covered:
            return "SOURCE_GAP", None
        if (assessed and (lexical_kind not in ("SPACE", "PUNCTUATION", "QUOTE", "LINK") or edge.surface == "?")
                and not covered and id(edge.evidence) not in operands
                and not any(act.span[0] <= start < end <= act.span[1] for act in candidate.acts)):
            return "SOURCE_GAP", None
        cue = cues.get(id(edge.evidence))
        if lexical_kind == "SPACE":
            if touches_component(start, end):
                return "SOURCE_CLASSIFICATION_CONFLICT", None
            kind = "WHITESPACE" if inline_layout(source, start, end) else "STRUCTURAL_CUE"
        elif cue is not None and cue.qualifier == "INDEPENDENT":
            if typed_fragments and any(left < end and start < right for left, right in unknown):
                return "SOURCE_CLASSIFICATION_CONFLICT", None
            kind = "BOUNDARY"
        elif cue is not None or lexical_kind in ("LINK", "QUOTE") or edge.surface == "?":
            kind = "STRUCTURAL_CUE"
        elif lexical_kind == "PUNCTUATION":
            kind = "PUNCTUATION"
        elif any(left <= start < end <= right for left, right in typed_fragments) and not covered:
            return "SOURCE_GAP", None
        elif covered:
            kind = "UNKNOWN"
        else:
            kind = "GROUNDED_LEXICAL"
        leaves.append(SourceLeaf(kind, edge.evidence, source._sources[start:end]))
    if issue := cover_gap(len(source.nfc)):
        return issue, None

    for reference in candidate.references:
        if not all(any(left <= piece.nfc_span[0] < piece.nfc_span[1] <= right
                       for left, right in unknown) for piece in reference.evidence):
            return "SOURCE_GAP", None

    # Stripping whitespace before NFC is part of the TextView contract. Record
    # those RAW components separately from whitespace retained in the lattice.
    left = len(source.raw) - len(source.raw.lstrip())
    right = len(source.raw.rstrip())
    layout = tuple(span for span in ((0, left), (right, len(source.raw))) if span[0] < span[1])
    return None, SourceCoverageProof(source, tuple(leaves), layout)


def _quantity_edges(candidate, path):
    significant = tuple(edge for edge in path if edge.entry.kind != "SPACE")
    measured = tuple((frame.quantity, {id(piece) for piece in frame.evidence})
                     for frame in candidate.frames if frame.quantity is not None)
    used = set()
    for number, unit in zip(significant, significant[1:]):
        if number.entry.kind == "OPAQUE" and (part := counted_part((number,), unit)) is not None:
            if any(part.quantity == qty and {id(number.evidence), id(unit.evidence)} <= pieces
                   for qty, pieces in measured):
                used.add(id(number))
    for reference in candidate.references:
        if reference.phrase is not None:
            for part in reference.phrase.parts:
                if part.kind == "QUANTITY" and len(part.lexemes) > 1 and counted_part(
                        part.lexemes[:-1], part.lexemes[-1]) is not None:
                    used.update(map(id, part.lexemes))
    return used


@dataclass(frozen=True, slots=True)
class RoleAuthorityProof:
    owner: object
    reference: UnresolvedReference
    predicate: Lexeme
    argument_evidence: tuple[Evidence, ...]
    construction_span: tuple[int, int]
    license_kind: str
    complements: tuple


def phrase_is_owned(phrase, owned):
    pending = [phrase] if phrase is not None else []
    while pending:
        current = pending.pop()
        if current.head is not None and id(current.head) not in owned:
            return False
        if any(id(edge) not in owned for part in current.parts for edge in part.lexemes):
            return False
        pending.extend(current.constituents)
    return True


def role_authorities(owner, snapshot, *, slots=None):
    candidate = owner.candidate
    if not candidate.references:
        return ()
    if slots is None:
        slots = tuple(fragment_slots(candidate, snapshot, owner.origin.view))
    proofs = []
    for reference in candidate.references:
        proof = None
        for (start, end), head, role, operand, license_kind in slots:
            if (role != reference.role or tuple(map(id, operand)) != tuple(map(id, reference.evidence))
                    or head.entry.status != "GROUNDED" or not head.entry.sense_id):
                continue
            argument_ids = {id(piece) for piece in operand}
            owned = {id(edge) for edge in candidate.lexical_path if id(edge.evidence) in argument_ids
                     or license_kind == "CONSTRUCTION" and start <= edge.start < edge.end <= end}
            if phrase_is_owned(reference.phrase, owned):
                complements = ()
                if license_kind == "COMPLEMENT":
                    effective = snapshot.complements[head.entry.concept]
                    complements = tuple(row for resource in snapshot.resources for row in resource.complements
                                        if row.predicate == head.entry.concept and effective.get(row.theme) == row.result)
                proof = RoleAuthorityProof(owner, reference, head, operand, (start, end), license_kind, complements)
                break
        proofs.append(proof)
    return tuple(proofs)
