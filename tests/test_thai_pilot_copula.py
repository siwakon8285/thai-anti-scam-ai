"""Public behavioral controls for Thai copula, identity and negation."""

from io import StringIO
from unittest import TestCase

from experiments.thai_pilot import analyze
from experiments.thai_pilot.knowledge import Form, Resource, Sense, Source, Word, build_knowledge, read_resource
from experiments.thai_pilot.knowledge_r17 import copula_knowledge
from experiments.thai_pilot.source_binding import candidate_is_admitted


class CopulaTests(TestCase):
    def assert_reading(self, result, expected):
        self.assertEqual(result.status, "SUPPORTED", result.issues)
        selected, = result.selected_indices
        candidate = result.candidates[selected]
        frame, = result.frames
        self.assertEqual((frame.predicate, frame.concept, frame.actor, frame.object,
                          frame.polarity, frame.modality), expected)
        self.assertEqual(frame.scope, "DIRECT")
        self.assertEqual(frame.negates, ("PROPOSITION" if frame.predicate == "POLAR_RESPONSE" else "PREDICATE")
                         if frame.polarity == "NEGATIVE" else None)
        self.assertIs(frame, candidate.frames[0])
        owner = result._sources.registered_owner(candidate)
        self.assertTrue(candidate_is_admitted(owner))
        self.assertIs(owner.origin.view, result.view)
        self.assertTrue(all(any(piece is edge.evidence for edge in candidate.lexical_path)
                            for piece in frame.evidence))
        grant = result.plan.publication_decision.result.witness
        self.assertIs(grant.owner, owner)
        self.assertIs(grant.frame, frame)
        return frame

    def test_classification_and_legacy_role_contrast(self):
        cases = (
            ("คุณไม่ใช่ครู", "CLASSIFY", "IDENTITY_CLASS", "ADDRESSEE", "ครู"),
            ("เขาไม่ใช่หมอ", "CLASSIFY", "IDENTITY_CLASS", "THIRD_PARTY", "หมอ"),
            ("เขาไม่ใช่ครู", "CLASSIFY", "IDENTITY_CLASS", "THIRD_PARTY", "ครู"),
            ("เขาไม่เป็นครู", "ATTRIBUTE", "ROLE", "THIRD_PARTY", "ครู"),
            ("เขาไม่ได้เป็นครู", "ATTRIBUTE", "ROLE", "THIRD_PARTY", "ครู"),
        )
        for text, *slots in cases:
            with self.subTest(text=text):
                self.assert_reading(analyze(text), (*slots, "NEGATIVE", "ASSERTED"))

    def test_polar_responses_do_not_supply_a_missing_proposition(self):
        for text, polarity in (("ใช่ครับ", "POSITIVE"), ("ไม่ใช่ครับ", "NEGATIVE"),
                               ("ใช่ค่ะ", "POSITIVE"), ("ไม่ใช่", "NEGATIVE")):
            with self.subTest(text=text):
                result = analyze(text)
                self.assert_reading(result, ("POLAR_RESPONSE", "AGREEMENT", None, None, polarity, "ASSERTED"))
                self.assertIsNone(result.acts[0].antecedent_turn_id)
                self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_POLAR_RESPONSE")

    def test_questions_identification_and_cross_nominal_transfer(self):
        cases = (
            ("คุณใช่ครูไหม", "CLASSIFY", "IDENTITY_CLASS", "ADDRESSEE", "ครู", "POSITIVE", "QUESTIONED"),
            ("นี่ไม่ใช่หนังสือ", "CLASSIFY", "IDENTITY_CLASS", "PROXIMAL", "หนังสือ", "NEGATIVE", "ASSERTED"),
            ("นั่นใช่สมุดไหม", "CLASSIFY", "IDENTITY_CLASS", "DISTAL", "สมุด", "POSITIVE", "QUESTIONED"),
            ("ฉันไม่ใช่นักเรียน", "CLASSIFY", "IDENTITY_CLASS", "SPEAKER", "นักเรียน", "NEGATIVE", "ASSERTED"),
            ("คุณไม่ใช่ผม", "IDENTIFY", "REFERENT", "ADDRESSEE", "SPEAKER", "NEGATIVE", "ASSERTED"),
        )
        for text, *slots in cases:
            with self.subTest(text=text):
                result = analyze(text)
                frame = self.assert_reading(result, tuple(slots))
                if frame.modality == "QUESTIONED":
                    self.assertEqual(result.plan.strategy, "CLASSIFICATION_LIMIT")

    def test_contrast_shares_only_an_omitted_actor(self):
        for explicit, actor, qualifier in (("", "THIRD_PARTY", "SHARED_ACTOR"), ("ผม", "SPEAKER", None)):
            with self.subTest(explicit=explicit):
                result = analyze(f"เขาไม่ใช่ครู แต่{explicit}เป็นหมอ")
                self.assertEqual(result.status, "SUPPORTED", result.issues)
                left, right = result.frames
                self.assertEqual((left.predicate, left.actor, left.object, left.polarity),
                                 ("CLASSIFY", "THIRD_PARTY", "ครู", "NEGATIVE"))
                self.assertEqual((right.predicate, right.actor, right.object, right.polarity),
                                 ("ATTRIBUTE", actor, "หมอ", "POSITIVE"))
                relation, = result.relations
                self.assertEqual((relation.kind, relation.source, relation.target, relation.qualifier),
                                 ("CONTRAST", 0, 1, qualifier))
        later = analyze("เขาไม่ใช่ครู. เป็นหมอ")
        self.assertTrue(all(frame.actor is None for frame in later.frames if frame.object == "หมอ"))

    def test_nested_or_unlicensed_readings_do_not_assert_a_class(self):
        for text in ("นี่ไม่ใช่รถยนต์", "เขาไม่ใช่แค่ครู", "ไม่ใช่ว่าเขาไม่เก่ง",
                     "ผมไม่ได้บอกว่าเขาไม่ใช่ครู", "เขาไม่ใช่", "ไม่ใช่ครู",
                     'ผมพูดว่า"เขาไม่ใช่ครู"'):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "UNSUPPORTED")
                self.assertEqual((result.frames, result.selected_indices), ((), ()))
                self.assertIsNone(result.plan.publication_decision)

    def test_independent_classification_preserves_unresolved_fragment_in_both_orders(self):
        parts = ("เขาไม่ใช่ครู", "ผมอ่านปุ้มมา")
        for order in (parts, parts[::-1]):
            with self.subTest(order=order):
                result = analyze(". ".join(order))
                self.assertEqual((result.status, result.plan.strategy), ("PARTIAL", "ACKNOWLEDGE_CLASSIFICATION"))
                candidate, = (result.candidates[index] for index in result.selected_indices)
                self.assertEqual(candidate.references[0].role, "THEME")
                self.assertEqual(tuple(result.view.nfc[left:right] for left, right in result.unknown), (parts[1],))
                boundary, = result.relations
                self.assertEqual(boundary.qualifier, "INDEPENDENT")
                grant = result.plan.publication_decision.result.witness
                self.assertIs(grant.frame, candidate.frames[0])
                self.assertIs(grant.owner, result._sources.registered_owner(candidate))

    def test_resource_only_transfer_after_grammar_is_fixed(self):
        base = copula_knowledge()
        source = Source("copula.transfer", "1", "test-fixture", "Synthetic local noun", "SYNTHETIC")
        resource = Resource("1", (source,), (Word("copula.transfer.word", "ลูกข่าง", "NOUN", source.id),),
                            (Sense("copula.transfer.sense", "copula.transfer.word", "GROUNDED", "ลูกข่าง"),),
                            (Form("ลูกข่าง", "copula.transfer.sense", "UNMARKED"),), (), (), ())
        overlay = build_knowledge(read_resource(StringIO(resource.to_jsonl())), base=base)
        for order in ((base, overlay), (overlay, base)):
            for snapshot in order:
                with self.subTest(overlay_first=order[0] is overlay, enabled=snapshot is overlay):
                    result = analyze("นี่ไม่ใช่ลูกข่าง", knowledge=snapshot)
                    if snapshot is base:
                        self.assertEqual(result.status, "UNSUPPORTED")
                    else:
                        self.assert_reading(result, ("CLASSIFY", "IDENTITY_CLASS", "PROXIMAL", "ลูกข่าง",
                                                     "NEGATIVE", "ASSERTED"))
                        edge, = (item for item in result.candidates[0].lexical_path
                                 if item.entry.sense_id == "copula.transfer.sense")
                        self.assertIs(edge.entry, overlay.sense(edge.entry.sense_id)[0].entry)
