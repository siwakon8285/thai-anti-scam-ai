"""Bounded spelling hypotheses over the Pilot's exact lexical paths."""

from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass
from itertools import accumulate, pairwise
from threading import Lock
from types import MappingProxyType
from weakref import WeakKeyDictionary
from unicodedata import category

from .lexicon import CapacityLimit, Lexeme
from .orthography import Evidence, _LEADING, _class, _thai_base


@dataclass(frozen=True, slots=True)
class Edit:
    operation: str
    evidence: Evidence
    before: str
    after: str


@dataclass(frozen=True, slots=True)
class Spelling:
    surface: str
    canonical: str
    source: str
    kind: str
    concept: str
    evidence: Evidence
    edit: Edit
    decision: str = "REJECTED"
    reason: str = "NO_COMPLETE_GRAMMATICAL_READING"
    rules: tuple[str, ...] = ()
    sense_ids: tuple[str, ...] = ()


# Keep operators, referents, and productive closed-class cues out of fuzzy lookup.
_REPAIRABLE = frozenset(("AFFECT", "VERB", "NOUN", "GREET"))
_ANCHOR_KINDS = _REPAIRABLE | {"WH"}
# Some exact fragments share characters with longer words. Only these short
# fragments may be absorbed into a repair, and only beside an UNKNOWN edge.
_WINDOW_START = ("UNKNOWN", "ADVICE")
_WINDOW_KINDS = (*_WINDOW_START, "SPACE")
_THAI_LETTER_CLASSES = frozenset(("CONSONANT", "VOWEL", "TONE", "MARK"))


def _word_index(knowledge):
    exact = defaultdict(list)
    deletions = defaultdict(list)
    for binding in knowledge.entries:
        surface, entry, variant = binding.surface, binding.entry, binding.variant
        if entry.status != "GROUNDED" or variant is not None or entry.kind not in _ANCHOR_KINDS or len(surface) < 3:
            continue
        exact[surface].append(entry)
        for i in range(len(surface)):
            signature = surface[:i] + surface[i + 1:]
            deletions[signature].append((entry, i))
    return _freeze(exact), _freeze(deletions)


def _freeze(index):
    return MappingProxyType({key: tuple(items) for key, items in index.items()})


def _boundary_index(knowledge):
    """Index declared verb/theme pairs without a vocabulary-wide product."""
    index = defaultdict(list)
    nouns = defaultdict(list)
    for row in knowledge.lexical_class("NOUN"):
        if row.variant is None and row.entry.status == "GROUNDED":
            nouns[row.entry.concept].append(row)
    for row in knowledge.lexical_class("VERB"):
        left, verb = row.surface, row.entry
        if row.variant or verb.status != "GROUNDED":
            continue
        targets = knowledge.complements.get(verb.concept, ())
        for binding in (item for theme in targets for item in nouns[theme]):
            right, noun = binding.surface, binding.entry
            joined = left + right
            cut = len(left)
            if joined[cut - 1] != joined[cut]:
                surface = joined[:cut - 1] + joined[cut] + joined[cut - 1] + joined[cut + 1:]
                index[surface].append((verb, noun, cut, "TRANSPOSE", cut - 1,
                                       surface[cut - 1:cut + 1], joined[cut - 1:cut + 1]))
            for at, retained in ((cut - 1, len(left) - 1), (cut, len(right) - 1)):
                if not retained:
                    continue
                surface = joined[:at] + joined[at + 1:]
                split = cut - (at < cut)
                index[surface].append((verb, noun, split, "INSERT", at, "", joined[at]))
    return _freeze(index)


@dataclass(frozen=True, slots=True)
class SpellingIndex:
    exact: MappingProxyType
    deletions: MappingProxyType
    boundaries: MappingProxyType
    max_width: int
    max_boundary_width: int
    particle_prefixes: MappingProxyType


_INDEXES = WeakKeyDictionary()
_INDEX_LOCK = Lock()


def index_for(knowledge):
    with _INDEX_LOCK:
        if knowledge not in _INDEXES:
            exact, deletions = _word_index(knowledge)
            boundaries = _boundary_index(knowledge)
            particles = defaultdict(list)
            for binding in knowledge.lexical_class("PARTICLE"):
                entry = binding.entry
                if (binding.variant is None and entry.register == "POLITE"
                        and len(binding.surface) >= 3 and _thai_base(binding.surface[-1])):
                    particles[binding.surface[:-1]].append(entry)
            _INDEXES[knowledge] = SpellingIndex(
                exact, deletions, boundaries, max(map(len, exact), default=0) + 1,
                max(map(len, boundaries), default=0), _freeze(particles))
        return _INDEXES[knowledge]



_BOUNDARY_WINDOW = ("UNKNOWN", "VERB", "NOUN")


def _licenses_extra(left, middle, right, complements):
    if (middle.entry.kind != "UNKNOWN" or len(middle.surface) != 1
            or left.end != middle.start or middle.end != right.start):
        return False
    if left.entry.kind == "WH" and right.entry.kind in ("ABILITY", "ADVICE"):
        return _class(middle.surface) == "CONSONANT"
    if middle.surface not in (left.surface[-1], right.surface[0]):
        return False
    if _class(middle.surface) not in ("CONSONANT", "VOWEL"):
        return False
    return (left.entry.kind == "AFFECT" and right.entry.kind == "DEGREE"
            and middle.surface == right.surface[0] and middle.surface != left.surface[-1]
            or left.entry.kind == "VERB" and right.entry.kind == "NOUN"
            and right.entry.concept in complements.get(left.entry.concept, ()))



def _operations(surface, spend, spelling):
    """Look up one edit without enumerating an alphabet or using a frequency rank."""
    if " " in surface:
        if surface.count(" ") == 1 and not surface.startswith(" ") and not surface.endswith(" "):
            index = surface.index(" ")
            for entry in spelling.exact.get(surface[:index] + surface[index + 1:], ()):
                spend()
                yield entry, "DELETE_SPACE", index, " ", ""
        return

    for entry, index in spelling.deletions.get(surface, ()):
        spend()
        yield entry, "INSERT", index, "", entry.canonical[index]
    for index, char in enumerate(surface):
        spend()
        signature = surface[:index] + surface[index + 1:]
        for entry in spelling.exact.get(signature, ()):
            spend()
            yield entry, "DELETE", index, char, ""
        for entry, other_index in spelling.deletions.get(signature, ()):
            spend()
            replacement = entry.canonical[other_index]
            if index == other_index and char != replacement and _class(char) == _class(replacement):
                yield entry, "SUBSTITUTE", index, char, replacement
    for index, (first, second) in enumerate(pairwise(surface)):
        spend()
        if first == second:
            continue
        transposed = second + first
        for entry in spelling.exact.get(surface[:index] + transposed + surface[index + 2:], ()):
            spend()
            yield entry, "TRANSPOSE", index, first + second, transposed


def _compound_operations(surface, editable, spend, spelling):
    # Only duplicate marks inside the unresolved region can license a repair.
    if " " in surface:
        return
    start, end = editable
    for index, (left, right) in enumerate(pairwise(surface[start:end]), start):
        spend()
        if left == right and _class(left) in ("TONE", "MARK"):
            candidate = surface[:index] + surface[index + 1:]
            for entry in spelling.exact.get(candidate, ()):
                spend()
                if entry.kind == "NOUN":
                    yield entry, "DELETE", index, left, ""


class Repairs:
    """Share window results and spend a single spelling budget over the turn."""

    def __init__(self, view, max_steps, max_proposals, knowledge, protected, *,
                 compound_repair=False, known_prefix=False, joint=False):
        self.view = view
        self.remaining = max_steps
        self.max_proposals = max_proposals
        self.proposals = []
        self._proposal_indices = {}
        self._windows = {}
        self._boundary_choices = {}
        self.index = index_for(knowledge)
        self.complements = knowledge.complements
        self.compound_repair = compound_repair
        self.known_prefix = known_prefix
        self.joint = joint
        self.knowledge = knowledge
        self.structural = joint and bool(knowledge.lexical_class("QUESTION_RANGE"))
        self.protection = ()
        if protected:
            delta = [0] * (len(view.nfc) + 1)
            for start, end in protected:
                delta[start] += 1
                delta[end] -= 1
            self.protection = tuple(accumulate((int(n > 0) for n in accumulate(delta)), initial=0))

    def _blocked(self, start, end):
        return bool(self.protection and self.protection[end] != self.protection[start])

    def _spend(self):
        self.remaining -= 1
        if self.remaining < 0:
            raise CapacityLimit

    def _window(self, start, end, *, editable=None, anchor=None):
        if self._blocked(start, end):
            return ()
        key = start, end, editable, anchor
        if key in self._windows:
            return self._windows[key]
        surface = self.view.nfc[start:end]
        options = []
        if all(char == " " or "\u0e00" <= char <= "\u0e7f" and _class(char) in _THAI_LETTER_CLASSES
               for char in surface):
            seen = set()
            operations = (_operations(surface, self._spend, self.index) if editable is None else
                          _compound_operations(surface, editable, self._spend, self.index))
            for entry, operation, offset, before, after in operations:
                if anchor is None:
                    if entry.kind not in _REPAIRABLE:
                        continue
                elif not _preserves_anchor(anchor, entry, start, start + offset, len(before)):
                    continue
                if entry in seen:
                    continue  # Repeated characters may yield equivalent edit positions.
                seen.add(entry)
                transform = "RESEGMENTED_EDIT" if anchor is not None else "SPELLING_EDIT"
                options.append(self._offer(start, end, entry, operation, start + offset, before, after, transform))
        self._windows[key] = tuple(options)
        return self._windows[key]

    def _offer(self, start, end, entry, operation, at, before, after, transform):
        surface = self.view.nfc[start:end]
        evidence = self.view.span(start, end)
        edit = Edit(operation, self.view.span(at, at + len(before)), before, after)
        proposal = Spelling(surface, entry.canonical, entry.source, entry.kind,
                            entry.concept, evidence, edit, sense_ids=(entry.sense_id,))
        index = self._proposal_indices.get(proposal)
        if index is None:
            if len(self.proposals) >= self.max_proposals:
                raise CapacityLimit
            index = len(self.proposals)
            self._proposal_indices[proposal] = index
            self.proposals.append(proposal)
        return Lexeme(surface, entry, evidence, transform), index

    def _structural_options(self, original, options):
        # One misplaced mark between a Thai leading vowel and its consonant,
        # or an incomplete polite suffix immediately before clause punctuation.
        last = len(original)
        if original[-1].entry.kind == "PUNCTUATION":
            last -= 1
        for left, first in enumerate(original[:last]):
            if first.entry.kind != "UNKNOWN":
                continue
            start = first.start
            for right in range(left, last):
                token = original[right]
                end = token.end
                if token.entry.kind != "UNKNOWN" or end - start > self.index.max_width:
                    break
                self._spend()
                if self._blocked(start, end):
                    break
                surface = self.view.nfc[start:end]
                if (len(surface) >= 3 and surface[0] in _LEADING
                        and category(surface[1]).startswith("M") and _thai_base(surface[2])):
                    for row in self.knowledge.exact(surface[0] + surface[2:]):
                        self._spend()
                        if (row.entry.status == "GROUNDED" and row.entry.kind in _ANCHOR_KINDS
                                and (not row.variant or row.entry.kind == "WH")):
                            edge, index = self._offer(start, end, row.entry, "DELETE", start + 1,
                                                      surface[1], "", "RESEGMENTED_EDIT")
                            options.setdefault(left, []).append((right + 1, (edge,), index))
                if right + 1 == last:
                    for entry in self.index.particle_prefixes.get(surface, ()):
                        edge, index = self._offer(start, end, entry, "INSERT", end, "",
                                                  entry.canonical[-1], "SPELLING_EDIT")
                        options.setdefault(left, []).append((last, (edge,), index))

    def _boundary(self, start, end, left, right, canonical, operation, at, before, after):
        key = (start, end, left, right, canonical, operation, at, before, after)
        if key not in self._boundary_choices:
            if len(self.proposals) >= self.max_proposals:
                raise CapacityLimit
            index = len(self.proposals)
            evidence = self.view.span(start, end)
            edit = Edit(operation, self.view.span(at, at + len(before)), before, after)
            self.proposals.append(Spelling(self.view.nfc[start:end], canonical,
                                           f"{left.entry.source}+{right.entry.source}", "BOUNDARY",
                                           f"{left.entry.kind}+{right.entry.kind}", evidence, edit,
                                           sense_ids=(left.entry.sense_id, right.entry.sense_id)))
            self._boundary_choices[key] = (left, right), index
        return self._boundary_choices[key]

    def _seams(self, original, options):
        """Propose local paired edges, leaving protected exact tokens in place."""
        unknown = [i for i, edge in enumerate(original) if edge.entry.kind == "UNKNOWN"]
        for i in unknown:
            if not 0 < i < len(original) - 1:
                continue
            left, middle, right = original[i - 1:i + 2]
            self._spend()
            if not self._blocked(left.start, right.end) and _licenses_extra(left, middle, right, self.complements):
                repaired, index = self._boundary(
                    left.start, right.end, left, right, left.surface + right.surface,
                    "DELETE", middle.start, middle.surface, "")
                options.setdefault(i - 1, []).append((i + 2, repaired, index))

        for left, first in enumerate(original):
            if first.entry.kind not in _BOUNDARY_WINDOW:
                continue
            next_unknown = bisect_left(unknown, left)
            if (next_unknown == len(unknown)
                    or original[unknown[next_unknown]].end - first.start > self.index.max_boundary_width):
                continue
            for right in range(left, len(original)):
                last = original[right]
                if last.entry.kind not in _BOUNDARY_WINDOW or last.end - first.start > self.index.max_boundary_width:
                    break
                self._spend()
                if right < unknown[next_unknown]:
                    continue
                surface = self.view.nfc[first.start:last.end]
                if self._blocked(first.start, last.end):
                    continue
                for verb, noun, offset, operation, at, before, after in self.index.boundaries.get(surface, ()):
                    self._spend()
                    cut = first.start + offset
                    if not self._preserves_known(original[left:right + 1], verb, noun, cut):
                        continue
                    new_left = Lexeme(surface[:offset], verb, self.view.span(first.start, cut), "SPELLING_EDIT")
                    new_right = Lexeme(surface[offset:], noun, self.view.span(cut, last.end), "SPELLING_EDIT")
                    repaired, index = self._boundary(
                        first.start, last.end, new_left, new_right, verb.canonical + noun.canonical,
                        operation, first.start + at, before, after)
                    options.setdefault(left, []).append((right + 1, repaired, index))

    @staticmethod
    def _preserves_known(original, verb, noun, cut):
        for edge in original:
            if edge.entry.kind == "UNKNOWN":
                continue
            if not (edge.entry == verb and edge.end <= cut or edge.entry == noun and edge.start >= cut):
                return False
        return True

    def paths(self, original):
        """Yield repaired paths that cover all UNKNOWN edges of the exact path."""
        if any(edge.entry.kind == "OPAQUE" for edge in original):
            return
        options = {}
        for left, first in enumerate(original):
            if self.known_prefix and first.entry.kind == "NOUN" and not first.transform:
                for right in range(left + 1, len(original)):
                    edge = original[right]
                    if edge.entry.kind != "UNKNOWN" or edge.end - first.start > self.index.max_width:
                        break
                    self._spend()
                    matches = self._window(first.start, edge.end,
                                           editable=(first.end - first.start, edge.end - first.start))
                    if matches:
                        options.setdefault(left, []).extend((right + 1, (match,), i) for match, i in matches)
            if first.entry.kind not in _WINDOW_START:
                continue
            unknown = False
            for right in range(left, len(original)):
                edge = original[right]
                length = edge.end - first.start
                kind = edge.entry.kind
                if length > self.index.max_width:
                    break
                if kind not in _WINDOW_KINDS:
                    if (self.compound_repair and unknown and first.entry.kind == "UNKNOWN"
                            and kind == "NOUN" and not edge.transform):
                        self._spend()
                        matches = self._window(first.start, edge.end, editable=(0, edge.start - first.start))
                        if matches:
                            options.setdefault(left, []).extend((right + 1, (match,), index)
                                                               for match, index in matches)
                    break
                self._spend()
                unknown |= kind == "UNKNOWN"
                if unknown and length >= 2 and kind != "SPACE":
                    matches = self._window(first.start, edge.end)
                    if matches:
                        options.setdefault(left, []).extend((right + 1, (match,), index)
                                                            for match, index in matches)
        if self.structural:
            self._structural_options(original, options)
        self._seams(original, options)
        if self.joint:
            self._anchored_windows(original, options)
        if not options:
            return

        # The exact phase already tested the original path. Repaired paths must
        # be complete, so leaving even one UNKNOWN edge cannot produce a winner.
        # Use linked paths, as in exact lattice traversal, to avoid copying prefixes.
        stack = [(0, None, ())]
        while stack:
            at, chain, edits = stack.pop()
            while at < len(original):
                for after, replacement, proposal in options.get(at, ()):
                    self._spend()
                    repaired = chain
                    for edge in replacement:
                        repaired = edge, repaired
                    stack.append((after, repaired, (*edits, proposal)))
                if original[at].entry.kind == "UNKNOWN":
                    break
                chain = original[at], chain
                at += 1
            else:
                tokens = []
                while chain is not None:
                    edge, chain = chain
                    tokens.append(edge)
                yield tuple(reversed(tokens)), edits

    def _anchored_windows(self, original, options):
        """Extend over an adjacent uncertain run while retaining one exact fragment."""
        for i, anchor in enumerate(original):
            if anchor.entry.kind not in _ANCHOR_KINDS or not anchor.entry.sense_id:
                continue
            for step in (-1, 1):
                unknown = False
                j = i + step
                while 0 <= j < len(original):
                    other = original[j]
                    kind = other.entry.kind
                    if kind not in ("UNKNOWN", "SPACE"):
                        break
                    left, right = sorted((i, j))
                    start, end = original[left].start, original[right].end
                    if end - start > self.index.max_width:
                        break
                    self._spend()
                    unknown |= kind == "UNKNOWN"
                    if unknown and kind == "UNKNOWN":
                        matches = self._window(start, end, anchor=anchor)
                        if matches:
                            options.setdefault(left, []).extend((right + 1, (edge,), proposal)
                                                               for edge, proposal in matches)
                    j += step


def _preserves_anchor(anchor, entry, start, edit_start, removed):
    if entry.kind != anchor.entry.kind:
        return False
    if entry.kind == "WH" and entry.sense_id != anchor.entry.sense_id:
        return False
    if len(entry.canonical) <= len(anchor.surface):
        return False
    if anchor.start == start:
        return edit_start >= anchor.end and entry.canonical.startswith(anchor.surface)
    return edit_start + removed <= anchor.start and entry.canonical.endswith(anchor.surface)
