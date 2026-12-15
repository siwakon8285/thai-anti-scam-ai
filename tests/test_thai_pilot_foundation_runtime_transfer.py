"""Additional transfer and trusted-ingress contrasts for the repaired Pilot."""

from dataclasses import replace
from io import StringIO
from itertools import product
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.assessment_binding import admit_assessment
from experiments.thai_pilot.knowledge import Form, Resource, Sense, Source, Word, _build_snapshot, read_resource
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.realization import assessment_clause
from experiments.thai_pilot.source_binding import AnalysisOrigin, AnalysisSources
from thai_ai.conversation import TurnKey

from ._normative_exact_wire_fixtures import assessment_proposal, selected_owner
from .test_thai_pilot_r36_s2_p0_nonfrozen_fixtures import REALIZER, public


class FoundationRuntimeTransferTests(TestCase):
    def test_new_quality_and_link_transfer_through_existing_constructions(self):
        base = foundation_knowledge()
        source = Source("transfer.audit", "1", "test fixture", "Development transfer controls", "SYNTHETIC")
        quality = Word("transfer.q", "สุขุม", "QUALITY", source.id)
        link = Word("transfer.l", "ตลอดจน", "LINK", source.id)
        words = quality, link
        forms = (Form(quality.canonical, "transfer.eval", "UNMARKED"),
                 Form(link.canonical, "transfer.join", "UNMARKED"))

        def compile_variant(quality_license, link_license):
            senses = (Sense("transfer.eval", quality.id, "GROUNDED" if quality_license else "LEXICAL_ONLY",
                            "QUALITY" if quality_license else ""),
                      Sense("transfer.join", link.id, "GROUNDED" if link_license else "LEXICAL_ONLY",
                            "COORDINATION" if link_license else ""))
            resource = Resource("1", (source,), words, senses, forms, (), (), ())
            addition = read_resource(StringIO(resource.to_jsonl()))
            return _build_snapshot((*base.resources, addition))

        for quality_license, link_license in product((False, True), repeat=2):
            snapshot = compile_variant(quality_license, link_license)
            with self.subTest(quality=quality_license, link=link_license, route="direct"):
                with patch(REALIZER, wraps=assessment_clause) as render:
                    result = public("  คุณไม่สุขุม  ", snapshot)
                self.assertEqual(result.status, "SUPPORTED" if quality_license else "UNSUPPORTED")
                self.assertEqual(render.call_count, int(quality_license))
                if quality_license:
                    proof = result.plan._assessments[0].proof
                    self.assertIs(proof.resolve("assessment.evidence_refs.quality").entry,
                                  snapshot.sense("transfer.eval")[0].entry)
                    self.assertIs(render.call_args.args[0], result.frames[0])
                    self.assertEqual((proof.frame.polarity, proof.frame.negates), ("NEGATIVE", "PREDICATE"))
            for text in ("เขาไม่สุขุมตลอดจนผมดี", "ผมดี ตลอดจน เขาไม่สุขุม"):
                with self.subTest(quality=quality_license, link=link_license, text=text):
                    with patch(REALIZER, wraps=assessment_clause) as render:
                        result = public(text, snapshot)
                    self.assertEqual(result.status, "SUPPORTED" if quality_license and link_license else "UNSUPPORTED")
                    render.assert_not_called()
                    if quality_license and link_license:
                        self.assertEqual(result.plan.strategy, "ABSTAIN")
                        relation, = result.relations
                        self.assertEqual(relation.kind, "COORDINATION")
                        self.assertEqual({frame.assessment.quality_sense_id for frame in result.frames},
                                         {"transfer.eval", "s.127"})
                        self.assertEqual(len(result.plan._assessments), 2)
            for text in ("เขาไม่สุขุม. ผมอ่านปุ้มมา", "ผมอ่านปุ้มมา. เขาไม่สุขุม"):
                with self.subTest(quality=quality_license, link=link_license, text=text):
                    with patch(REALIZER, wraps=assessment_clause) as render:
                        result = public(text, snapshot)
                    self.assertEqual(result.status, "PARTIAL" if quality_license else "UNSUPPORTED")
                    self.assertEqual(render.call_count, int(quality_license))
                    if quality_license:
                        self.assertTrue(result.unknown)
                        self.assertIs(render.call_args.args[0], result.frames[0])

    def test_snapshot_replacement_cannot_inherit_issuer_or_publish(self):
        snapshot = foundation_knowledge()
        replacement = replace(snapshot)
        current = public("ฉันไม่ดี", snapshot)
        proof = current.plan._assessments[0].proof
        self.assertIs(proof.resolve("assessment.evidence_refs.quality").entry, snapshot.sense("s.127")[0].entry)
        self.assertIs(snapshot.entries, replacement.entries)
        self.assertEqual(snapshot.digest, replacement.digest)
        with patch(REALIZER, wraps=assessment_clause) as render:
            rejected = public(current.view.raw, replacement)
        self.assertEqual(rejected.status, "UNSUPPORTED")
        self.assertIn("SNAPSHOT_BINDING_MISSING", rejected.issues)
        render.assert_not_called()

    def test_detached_validation_cannot_rebind_native_lexemes_to_another_turn(self):
        snapshot = foundation_knowledge()
        key = TurnKey("source-lineage", 0, 1)
        result = pilot._analyze_request("ฉันไม่ดี", turn=key, knowledge=snapshot, graph_profile="A",
                                        conversation_foundation=True, compositional=True)
        original = selected_owner(result)
        origins = (original.origin, AnalysisOrigin(result.view, key),
                   AnalysisOrigin(result.view, replace(key, attempt=2)), AnalysisOrigin(result.view, None))
        for origin in origins:
            accepted = origin is original.origin
            with self.subTest(turn=origin.turn, registered=accepted):
                registry = AnalysisSources.capture(origin, (original.candidate,))
                owner, = registry.owners
                offered = assessment_proposal(owner)
                response = admit_assessment(result.view, registry.select((owner.candidate,)), offered)
                self.assertEqual(response.proof is not None, accepted)
                self.assertEqual(response.report.provenance.status, "ACCEPTED" if accepted else "MISSING")
