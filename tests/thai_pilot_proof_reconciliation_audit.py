"""Stable native contracts for the TASK-022 reconciliation, run by explicit module."""

from itertools import product
from unicodedata import normalize
from unittest import TestCase
from unittest.mock import patch

from experiments.thai_pilot import analyze
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.realization import assessment_clause

from .test_thai_pilot_r36_s2_p0_contract_repair import compiled
from .test_thai_pilot_r36_s2_p0_nonfrozen_fixtures import REALIZER, public


FOCUS = "เขาไม่ดี"


def pair(fragment, first, separator):
    return separator.join((fragment, FOCUS) if first else (FOCUS, fragment))


class NativeProofControls(TestCase):
    def check_no_independent_assessment(self, text):
        with patch(REALIZER, wraps=assessment_clause) as realize:
            result = analyze(text)
        realize.assert_not_called()
        self.assertFalse(any(relation.qualifier == "INDEPENDENT" for relation in result.relations))
        return result

    def check_licensed_assessment(self, result, realize, fragment, first, role):
        self.assertEqual((result.status, result.sufficiency.search, result.plan.strategy),
                         ("PARTIAL", "COMPLETE", "ACKNOWLEDGE_SCOPED"))
        selected, = result.selected_indices
        owner = result._sources.registered_owner(result.candidates[selected])
        record = owner.candidate
        frame, = result.frames
        self.assertEqual((frame.assessment.person, frame.polarity, frame.negates, frame.scope, frame.modality),
                         ("THIRD_PARTY", "NEGATIVE", "PREDICATE", "DIRECT", "ASSERTED"))
        self.assertEqual(record.references[0].role, role)
        admission, = result.plan._assessments
        proof = admission.proof
        self.assertIs(proof.owner, owner)
        self.assertIs(proof.owner.origin.view, result.view)
        self.assertIs(proof.frame, frame)
        realize.assert_called_once_with(frame)
        link, = proof.relation_bindings
        self.assertEqual(link.relation.qualifier, "INDEPENDENT")
        self.assertIs(proof.clause, link.target if first else link.source)
        self.assertEqual(result.view.raw[slice(*link.cue.evidence.raw_span)], ".")
        unknown, = record.unknown
        self.assertEqual(unknown, result.unknown[0])
        mapped = result.view.span(*unknown)
        self.assertEqual(result.view.raw[slice(*mapped.raw_span)], fragment)
        self.assertEqual(result.view.nfc[slice(*unknown)], normalize("NFC", fragment))
        self.assertEqual(mapped.mapping, "EXACT" if fragment == normalize("NFC", fragment) else "COVERING")
        if first:
            self.assertLessEqual(unknown[1], link.cue.start)
        else:
            self.assertGreaterEqual(unknown[0], link.cue.end)
        return owner

    def test_psr_n01_layout_alone_cannot_publish_independently(self):
        for first, gap in product((False, True), (" ", "\t", "\u00a0", "\n", "\r\n")):
            with self.subTest(first=first, gap=gap):
                text = pair("ซซซ", first, gap)
                result = self.check_no_independent_assessment(text)
                self.assertEqual(result.view.raw, text)
                self.assertTrue(any(edge.surface == gap[0] and edge.entry.kind == "SPACE"
                                    for edge in result.lexemes))

    def test_psr_n02_fragment_punctuation_and_decimal_are_not_boundary_authority(self):
        fragments = (("ซซซ, ฬฬฬ", None), ("ซซซ…ฬฬฬ", None), ("abc. 12.5", "12.5"), ("ม.ค. ๑๒.๕", "๑๒.๕"))
        for first, (fragment, decimal) in product((False, True), fragments):
            with self.subTest(first=first, fragment=fragment):
                result = self.check_no_independent_assessment(pair(fragment, first, " "))
                if decimal is not None:
                    place = result.view.nfc.index(decimal)
                    whole, = (edge for edge in result.lexemes if edge.start == place)
                    self.assertEqual((whole.surface, whole.entry.kind), (decimal, "OPAQUE"))
                    self.assertFalse(any(edge.entry.kind == "PUNCTUATION"
                                         and whole.start < edge.start < whole.end for edge in result.lexemes))

    def test_psr_n03_licensed_partial_retains_proof_under_layout_and_normalization(self):
        for (fragment, role), first, reorder in product(
            (("ผมไปปุ้มมา", "DESTINATION"), ("ผมอ่านปุ้มมา", "THEME")), (False, True), (False, True)
        ):
            with self.subTest(role=role, first=first, reorder=reorder):
                source = fragment.replace("ปุ้ม", "ปุ้ม") if reorder else fragment
                text = "  " + pair(source, first, "  .   ") + "  " if reorder else pair(source, first, ". ")
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = analyze(text)
                self.check_licensed_assessment(result, realize, source, first, role)

    def test_psr_n04_bare_dot_preserves_current_frozen_public_oracle(self):
        for first in (False, True):
            with self.subTest(first=first):
                text = pair("ซซซ", first, ". ")
                result = self.check_no_independent_assessment(text)
                self.assertEqual(result.status, "UNSUPPORTED")
                self.assertEqual(result.selected_indices, ())
                self.assertEqual(result.unknown, ((0, 3),) if first else ((10, 13),))
                dot, = (edge for edge in result.lexemes if edge.surface == ".")
                self.assertEqual(dot.evidence, result.view.span(text.index("."), text.index(".") + 1))

    def test_psr_n05_genuine_competition_survives_resource_order(self):
        rows = (("ลูม", "MOVE", "ORIGIN", ("ACTOR", "THEME")),
                ("ลูมจาก", "VERB", "PSR_TRANSITIVE", ("ACTOR", "THEME_REQUIRED")))
        for index, ordered in enumerate((rows, rows[::-1])):
            with self.subTest(order=index), patch(REALIZER, wraps=assessment_clause) as realize:
                snapshot = compiled(*ordered)
                result = public(pair("ผมลูมจากปุ้มมา", False, ". "), snapshot)
                self.assertEqual((result.status, result.sufficiency.search), ("AMBIGUOUS", "COMPLETE"))
                selected = tuple(result.candidates[i] for i in result.selected_indices)
                self.assertEqual({candidate.references[0].role for candidate in selected}, {"THEME", "ORIGIN"})
                for candidate in selected:
                    owner = result._sources.registered_owner(candidate)
                    self.assertIs(owner.candidate, candidate)
                    ref, = candidate.references
                    surface = "ลูม" if ref.role == "ORIGIN" else "ลูมจาก"
                    head, = (edge for edge in candidate.lexical_path if edge.surface == surface)
                    binding, = snapshot.exact(surface)
                    self.assertIs(head.entry, binding.entry)
                realize.assert_not_called()

    def test_psr_k01_new_surfaces_transfer_via_resource_only(self):
        baseline = foundation_knowledge()
        active = compiled(("ขึม", "MOVE", "DESTINATION", ("ACTOR", "THEME")),
                          ("ฉูง", "MOVE", "ORIGIN", ("ACTOR", "THEME")))
        for (surface, fragment, role), first in product(
            (("ขึม", "ผมขึมปุ้มมา", "DESTINATION"), ("ฉูง", "ผมฉูงจากปุ้มแล้ว", "ORIGIN")), (False, True)
        ):
            with self.subTest(surface=surface, first=first, active=False):
                self.assertFalse(baseline.exact(surface))
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = public(pair(fragment, first, ". "), baseline)
                self.assertNotEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
                realize.assert_not_called()
            with self.subTest(surface=surface, first=first, active=True):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = public(pair(fragment, first, ". "), active)
                owner = self.check_licensed_assessment(result, realize, fragment, first, role)
                entry, = active.exact(surface)
                head, = (edge for edge in owner.candidate.lexical_path if edge.surface == surface)
                self.assertIs(head.entry, entry.entry)
