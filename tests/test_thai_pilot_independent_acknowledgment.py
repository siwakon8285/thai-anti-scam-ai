"""Independent acknowledgment over existing admitted clause readings."""

from dataclasses import replace
from unittest import TestCase

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.planner import plan


class IndependentAcknowledgmentTests(TestCase):
    def test_supported_pairs_publish_each_exact_frame_in_source_order(self):
        assessment = ("เขาไม่ดี", "«ไม่ดี»")
        for peer, phrase in (("ผมเป็นครู", "คุณเป็นครู"), ("เขาได้รถยนต์มาสองคัน", "ได้รับรถยนต์ 2 คัน")):
            for order in ((assessment, (peer, phrase)), ((peer, phrase), assessment)):
                with self.subTest(order=order):
                    result = analyze(". ".join(text for text, _ in order))
                    self.assertEqual(result.status, "SUPPORTED")
                    self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_INDEPENDENT")
                    first, second = result.plan.text.split(". ")
                    self.assertIn(order[0][1], first)
                    self.assertIn(order[1][1], second)
                    self.assertNotIn(" เพราะ", result.plan.text)
                    candidate = result.candidates[result.selected_indices[0]]
                    owner = result._sources.registered_owner(candidate)
                    grants = result.plan.publication_decision.result.witness
                    for grant, frame in zip(grants, result.frames, strict=True):
                        self.assertIs(grant.owner, owner)
                        self.assertIs(grant.frame, frame)
                    admission, = result.plan._assessments
                    assessed = next(grant.frame for grant in grants if grant.frame.assessment)
                    self.assertIs(admission.proof.frame, assessed)
                    self.assertIs(admission.proof.owner, owner)
                    if result.graph_inferences:
                        acquired = next(frame for frame in result.frames if frame.predicate == "ACQUIRE")
                        self.assertIs(result.graph_inferences[0], acquired.argument_phrase.head.inference)

    def test_ambiguous_peer_gets_no_grant_in_either_order(self):
        for stable, label in (("เขาไม่ดี", "«ไม่ดี»"), ("นี่ไม่ใช่สมุด", "ไม่ใช่สมุด")):
            peer = "เขาได้ลามาสองตัว"
            for order in ((stable, peer), (peer, stable)):
                with self.subTest(order=order):
                    result = analyze(". ".join(order))
                    self.assertEqual(result.status, "AMBIGUOUS")
                    self.assertEqual(result.plan.strategy, "CLARIFY_INDEPENDENT")
                    self.assertIn(label, result.plan.text)
                    self.assertNotIn("2 ตัว", result.plan.text)
                    grant = result.plan.publication_decision.result.witness
                    self.assertNotEqual(grant.frame.predicate, "ACQUIRE")
                    self.assertTrue(any(grant.frame is frame for frame in grant.owner.candidate.frames))
                    self.assertIn(grant.owner.candidate, tuple(result.candidates[i] for i in result.selected_indices))

    def test_partial_limit_and_unlicensed_connection_keep_existing_behavior(self):
        for text in ("เขาไม่ดี. ผมไปร้านกาแฟมา", "ผมไปร้านกาแฟมา. เขาไม่ดี"):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "PARTIAL")
                self.assertTrue(result.unknown)
                self.assertIsNotNone(result.plan.publication_decision.result.witness.frame.assessment)
        for result in (analyze("เขาไม่ดี และผมเป็นครู"), analyze("เขาไม่ดี เพราะผมเป็นครู"),
                       analyze("เขาไม่ดี. ซซซ"),
                       analyze("เขาไม่ดี. เขาได้รถยนต์มาสองคัน", budget=Budget(max_graph_steps=1))):
            with self.subTest(text=result.view.nfc):
                decision = result.plan.publication_decision
                self.assertFalse(decision and decision.result.witness)

    def test_foreign_frame_or_missing_boundary_cannot_be_published(self):
        result = analyze("เขาไม่ดี. ผมเป็นครู")
        candidate = result.candidates[result.selected_indices[0]]
        selection = result._sources.select((candidate,))
        for frames, relations in ((result.frames, ()),
                                  ((result.frames[0], replace(result.frames[1])), result.relations)):
            with self.subTest(relations=bool(relations)):
                reply = plan(result.view, result.status, (candidate,), frames, result.acts, (), relations,
                             acknowledge_independent=True, _selection=selection)
                self.assertEqual(reply.strategy, "ABSTAIN")
                self.assertIsNone(reply.publication_decision.result.witness)

    def test_current_session_does_not_carry_grants_or_claims_to_next_turn(self):
        first = step(new_session("independent-ack"), "ผมดี. เขาไม่เป็นครู", write=len, flush=lambda: None)
        second = step(first.state, "เขาได้รถยนต์มาสองคัน. เขาไม่ดี", write=len, flush=lambda: None)
        self.assertEqual((first.publication, second.publication), ("PUBLISHED", "PUBLISHED"))
        self.assertEqual((first.memory_status, second.memory_status), ("NO_CHANGE", "NO_CHANGE"))
        self.assertIn("ไม่ได้เป็นครู", first.text)
        self.assertNotIn("ครู", second.text)
        self.assertIn("2 คัน", second.text)
        self.assertIn("«ไม่ดี»", second.text)
        grants = tuple(turn.analysis.plan.publication_decision.result.witness for turn in (first, second))
        self.assertIsNot(grants[0][0].origin, grants[1][0].origin)

    def test_older_snapshot_keeps_policy_and_can_explicitly_opt_in(self):
        flags = dict(knowledge=foundation_knowledge(), graph_profile="E", conversation_foundation=True)
        text = "เขาไม่ดี. เขาได้รถยนต์มาสองคัน"
        legacy = analyze(text, **flags)
        current = analyze(text, acknowledge_independent=True, **flags)
        self.assertEqual(legacy.plan.strategy, "ABSTAIN")
        self.assertEqual(current.plan.strategy, "ACKNOWLEDGE_INDEPENDENT")
        self.assertEqual(tuple(frame.quantity for frame in current.frames), (None, (2, "คัน")))
