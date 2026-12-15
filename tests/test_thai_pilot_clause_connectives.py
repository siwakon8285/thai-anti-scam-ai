"""Development controls for explicit clause connectives."""

from dataclasses import replace
from unittest import TestCase

from experiments.thai_pilot import analyze
from experiments.thai_pilot.planner import plan


def compose(text):
    return analyze(text, compose_connectives=True)


class ClauseConnectivesTests(TestCase):
    def assert_pair(self, left, cue, right, kind, statements):
        result = compose(f"{left} {cue}{right}")
        self.assertEqual(result.status, "SUPPORTED")
        self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_INDEPENDENT")
        relation, = result.relations
        self.assertEqual((relation.kind, relation.qualifier, relation.source, relation.target), (kind, None, 0, 1))
        self.assertEqual(result.view.nfc[slice(*relation.evidence.nfc_span)], cue)
        candidate = result.candidates[result.selected_indices[0]]
        owner = result._sources.registered_owner(candidate)
        self.assertTrue(any(e.evidence is relation.evidence and e.entry.concept == kind for e in candidate.lexical_path))
        reply = result.plan.text
        self.assertLess(reply.index(statements[0]), reply.index(statements[1]))
        self.assertIn(f" {cue}", reply)
        self.assertNotIn(" เพราะ", reply)
        grants = result.plan.publication_decision.result.witness
        for frame, grant in zip(result.frames, grants, strict=True):
            self.assertIs(grant.owner, owner)
            self.assertIs(grant.frame, frame)
        assessment, = result.plan._assessments
        self.assertIs(assessment.proof.owner, owner)
        self.assertTrue(any(assessment.proof.frame is grant.frame for grant in grants))
        return result

    def test_coordination_and_contrast_preserve_clause_order_and_polarity(self):
        for left, cue, right, kind, texts in (
            ("เขาไม่ดี", "และ", "ผมเป็นครู", "COORDINATION", ("«ไม่ดี»", "คุณเป็นครู")),
            ("เขาไม่ดี", "แต่", "ผมกินข้าว", "CONTRAST", ("«ไม่ดี»", "คุณกินข้าว")),
        ):
            for order, statements in (((left, right), texts), ((right, left), texts[::-1])):
                with self.subTest(kind=kind, order=order):
                    result = self.assert_pair(order[0], cue, order[1], kind, statements)
                    frame = next(f for f in result.frames if f.assessment)
                    self.assertEqual((frame.assessment.person, frame.polarity), ("THIRD_PARTY", "NEGATIVE"))

    def test_graph_acquisition_and_lexical_possession_keep_exact_quantities(self):
        for event, count, phrase, predicate in (
            ("เขาได้รถยนต์มาสองคัน", (2, "คัน"), "รถยนต์ 2 คัน", "ACQUIRE"),
            ("ผมมีสมุดสองเล่ม", (2, "เล่ม"), "สมุด 2 เล่ม", "POSSESS"),
        ):
            assessment = "ผมไม่ดี"
            for clauses, labels in (((event, assessment), (phrase, "«ไม่ดี»")),
                                    ((assessment, event), ("«ไม่ดี»", phrase))):
                with self.subTest(clauses=clauses):
                    result = self.assert_pair(*((clauses[0], "แต่", clauses[1])), "CONTRAST", labels)
                    frame = next(frame for frame in result.frames if frame.predicate == predicate)
                    self.assertEqual(frame.quantity, count)
                    if predicate == "ACQUIRE":
                        self.assertIs(result.graph_inferences[0], frame.argument_phrase.head.inference)
                    else:
                        self.assertFalse(result.graph_inferences)

    def test_ambiguous_peer_does_not_publish_the_competing_relation(self):
        for cue in ("และ", "แต่"):
            for clauses in (("เขาไม่ดี", "เขาได้ลามาสองตัว"), ("เขาได้ลามาสองตัว", "เขาไม่ดี")):
                with self.subTest(cue=cue, clauses=clauses):
                    result = compose(f"{clauses[0]} {cue}{clauses[1]}")
                    self.assertEqual((result.status, result.plan.strategy), ("AMBIGUOUS", "CLARIFY_INDEPENDENT"))
                    grant = result.plan.publication_decision.result.witness
                    self.assertIsNotNone(grant.frame.assessment)
                    self.assertIn("«ไม่ดี»", result.plan.text)
                    self.assertNotIn(f" {cue}", result.plan.text)
                    self.assertNotIn("2 ตัว", result.plan.text)

    def test_nonboundaries_unknowns_and_unsupported_connectives_stay_bounded(self):
        for text in ("เขาไม่ดี หรือผมเป็นครู", "เขาไม่ดี แต่ซซซ", "เขาอ่านหนังสือและสมุด",
                     "เขาไม่ดี แล้วผมกินข้าว"):
            with self.subTest(text=text):
                result = compose(text)
                self.assertEqual(result.status, "UNSUPPORTED")
                self.assertFalse(result.relations)
                self.assertIsNone(result.plan.publication_decision)
        self.assertTrue(compose("เขาไม่ดี แต่ซซซ").unknown)
        self.assertFalse(compose("ผมกินข้าวแล้ว").relations)
        temporal = compose("ผมกินข้าวแล้วผมอ่านหนังสือ")
        self.assertEqual((temporal.status, temporal.relations[0].kind), ("SUPPORTED", "TEMPORAL"))
        self.assertIn(" แล้ว", temporal.plan.text)

    def test_foreign_relation_cannot_authorize_composite_reply(self):
        result = compose("เขาไม่ดี แต่ผมเป็นครู")
        candidate = result.candidates[result.selected_indices[0]]
        selection = result._sources.select((candidate,))
        for relation in (replace(result.relations[0]), replace(result.relations[0], kind="TEMPORAL")):
            with self.subTest(kind=relation.kind):
                reply = plan(result.view, result.status, (candidate,), result.frames, result.acts, (), (relation,),
                             acknowledge_independent=True, compose_connectives=True, _selection=selection)
                self.assertEqual(reply.strategy, "ABSTAIN")
                self.assertIsNone(reply.publication_decision.result.witness)
