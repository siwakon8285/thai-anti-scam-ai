"""Boundary and fragment evidence through public composition and B1."""

from dataclasses import replace
from itertools import product
from unicodedata import normalize
from unittest import TestCase

from experiments.thai_pilot.assessment_binding import AssessmentProposal, admit_assessment
from experiments.thai_pilot.knowledge import _build_snapshot
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.source_binding import AnalysisSources

from . import test_thai_pilot_r36_s2_grammar_composition as matrix


class Milestone3Tests(TestCase):
    def assert_independent(self, result, fragment, role, assessment, *, fragment_first, covering=False):
        self.assertEqual((result.status, result.sufficiency.search), ("PARTIAL", "COMPLETE"))
        self.assertEqual(tuple(map(matrix.meaning, result.frames)), (assessment,))
        selected, = result.selected_indices
        record = result.candidates[selected]
        unknown, = result.unknown
        self.assertEqual(result.unknown, record.unknown)
        source = result.view
        evidence = source.span(*unknown)
        self.assertEqual((evidence.mapping, source.nfc[slice(*unknown)]),
                         ("COVERING" if covering else "EXACT", normalize("NFC", fragment)))
        self.assertEqual(source.raw[slice(*evidence.raw_span)], fragment)
        ref, = record.references
        self.assertEqual((ref.role, ref.status, ref.phrase.head), (role, "UNRESOLVED", None))
        for piece in ref.evidence:
            start, end = piece.nfc_span
            self.assertTrue(unknown[0] <= start < end <= unknown[1])
            self.assertEqual(piece, source.span(start, end))
            self.assertTrue(any(edge.evidence is piece for edge in record.lexical_path))

        self.assertIn(result.plan.strategy, ("ACKNOWLEDGE_SCOPED", "ACKNOWLEDGE_ENTITY"))
        admission, = result.plan._assessments
        self.assertEqual(admission.reason, "ACCEPTED")
        proof = admission.proof
        self.assertIs(proof.owner, result._sources.registered_owner(record))
        self.assertEqual(result.plan.basis, proof.paths)
        link, = proof.relation_bindings
        self.assertIs(link.relation, record.relations[0])
        self.assertEqual(matrix.relation_shape(link.relation), matrix.INDEPENDENT)
        self.assertIs(link.source, record.acts[0])
        self.assertIs(link.target, record.acts[1])
        self.assertIs(proof.clause, link.target if fragment_first else link.source)
        fragment_act = link.source if fragment_first else link.target
        self.assertEqual(fragment_act.function, "PARTIAL_ARGUMENT")
        self.assertIs(proof.frame, result.frames[0])
        self.assertTrue(any(edge is link.cue for edge in record.lexical_path))
        cue_start, cue_end = link.cue.evidence.nfc_span
        self.assertEqual(link.cue.evidence, source.span(cue_start, cue_end))
        self.assertEqual(source.raw[slice(*link.cue.evidence.raw_span)], ".")
        if fragment_first:
            self.assertLessEqual(unknown[1], cue_start)
        else:
            self.assertLessEqual(cue_end, unknown[0])

    def test_m3_g01_public_order_spacing_and_canonical_equivalence(self):
        fragments = (("ผมไปปุ้มมา", "DESTINATION"), ("ผมมาจากปุ้มแล้ว", "ORIGIN"), ("ผมอ่านปุ้มมา", "THEME"))
        assessments = (("อาหารไม่ดี", matrix.quality("อาหาร", "NEGATIVE", noun=True)),
                       ("คุณเป็นนักศึกษาไม่ดี", matrix.role("ADDRESSEE", "นักศึกษา", modifier="NEGATIVE")))
        for (fragment, role), (focus, assessment), first, spaced, reordered in product(
                fragments, assessments, (False, True), (False, True), (False, True)):
            raw_fragment = fragment.replace("ปุ้ม", "ปุ้ม") if reordered else fragment
            left, right = (raw_fragment, focus) if first else (focus, raw_fragment)
            text = f"  {left}  .   {right}  " if spaced else f"{left}. {right}"
            with self.subTest(role=role, focus=focus, first=first, spaced=spaced, reordered=reordered):
                self.assert_independent(matrix.public(text), raw_fragment, role, assessment,
                                        fragment_first=first, covering=reordered)

    def test_m3_r01_grounded_quality_transfers_to_both_sides(self):
        base = foundation_knowledge()
        snapshots = tuple(_build_snapshot((*base.resources, resource)) for resource in matrix.transfer_resources())
        fragment = "ผมมาจากปุ้มแล้ว"
        assessment = matrix.quality("SPEAKER", sense=matrix.TRANSFER_SENSE)
        for reverse, first in product((False, True), repeat=2):
            text = f"{fragment}. ฉันสุภาพ" if first else f"ฉันสุภาพ. {fragment}"
            for knowledge in (snapshots[::-1] if reverse else snapshots):
                sense, = knowledge.sense(matrix.TRANSFER_SENSE)
                grounded = sense.entry.status == "GROUNDED"
                with self.subTest(reverse=reverse, first=first, grounded=grounded):
                    result = matrix.public(text, knowledge=knowledge, graph_profile="A")
                    self.assertTrue(any(edge.entry is sense.entry for edge in result.lexemes))
                    if grounded:
                        self.assert_independent(result, fragment, "ORIGIN", assessment,
                                                fragment_first=first, covering=True)
                        admission, = result.plan._assessments
                        self.assertIs(admission.proof.resolve("assessment.evidence_refs.quality").entry, sense.entry)
                    else:
                        self.assertEqual((result.status, result.sufficiency.search), ("UNSUPPORTED", "COMPLETE"))
                        self.assertEqual((result.frames, result.selected_indices, result.plan.basis), ((), (), ()))

    def test_m3_b01_b1_rejects_cue_used_as_unresolved_reference_evidence(self):
        source = matrix.view(matrix.PARTIAL_REVERSE)
        record, = (item for item in matrix.sequence_probe(source, foundation_knowledge(), fragment=True)
                   if tuple(map(matrix.relation_shape, item.relations)) == (matrix.INDEPENDENT,))
        cue = record.relations[0].evidence
        reference, = record.references
        canonical = replace(record, unknown=((record.acts[0].span[0], cue.nfc_span[0]),))
        collision = replace(canonical, references=(replace(reference, evidence=(*reference.evidence, cue)),))
        for candidate, expected in ((canonical, "ACCEPTED"), (collision, "INVALID_INDEPENDENT_BOUNDARY")):
            with self.subTest(admission=expected):
                sources = AnalysisSources.capture(matrix.AnalysisOrigin(source, None), (candidate,))
                owner, = sources.owners
                proposal = AssessmentProposal(owner, candidate.frames[0], candidate.acts,
                                              candidate.relations, candidate.relations[0])
                admission = admit_assessment(source, sources.select((candidate,)), proposal)
                self.assertEqual(admission.reason, expected)
                if candidate is collision:
                    self.assertIsNone(admission.proof)
