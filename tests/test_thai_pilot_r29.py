"""Public, pre-implementation foundation oracles."""

import unittest
from io import StringIO

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.experimental_context import new_session, step

from tests._pilot_provenance_fixtures import plan_owned


class FoundationR29Tests(unittest.TestCase):
    def test_quantity_word_transfer_and_evidence(self):
        for text, amount, unit in (
            ("ผมมีขนมสองชิ้น", 2, "ชิ้น"),
            ("ฉันมีสมุดยี่สิบเอ็ดเล่ม", 21, "เล่ม"),
            ("เขาอ่านหนังสือไปสิบสองเล่ม", 12, "เล่ม"),
            ("ผมมีแก้วเก้าสิบเก้าใบ", 99, "ใบ"),
            ("ผมมีสมุดศูนย์เล่ม", 0, "เล่ม"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertEqual(frame.quantity, (amount, unit))
                part = frame.argument_phrase.parts[-1]
                for token in part.lexemes:
                    self.assertEqual(text[slice(*token.evidence.raw_span)], token.surface)
                self.assertIn(f"{amount} {unit}", result.plan.text)

    def test_number_controls_and_spacing(self):
        for text in ("ผมมีสมุดเอ็ดเล่ม", "ผมมีสมุดยี่เล่ม", "ผมมีสมุดสองสิบเล่ม",
                     "ผมมีสมุดยี่สิบ2เล่ม", "ผมมีขนม 3/4 ชิ้น"):
            self.assertNotEqual(analyze(text).status, "SUPPORTED", text)
        for text in ("ผมมีขนม5ชิ้น", "ผมมีขนม 5ชิ้น", "ผมมีขนม5 ชิ้น", "ผมมีขนม 5 ชิ้น"):
            self.assertEqual(analyze(text).frames[0].quantity, (5, "ชิ้น"))

    def test_bottle_classifier_uses_existing_slots(self):
        for text, predicate in (("ผมดื่มน้ำไป 2 ขวด", "DO_ACTIVITY"),
                                ("ฉันมีน้ำชาสองขวด", "POSSESS"),
                                ("ผมได้ขวดมา ๒ ขวด", "ACQUIRE")):
            result = analyze(text)
            self.assertEqual(result.status, "SUPPORTED", text)
            frame, = result.frames
            self.assertEqual((frame.predicate, frame.quantity), (predicate, (2, "ขวด")))
        self.assertNotEqual(analyze("เขามีหนังสือสองขวด").status, "SUPPORTED")

    def test_acquisition_uses_counted_graph_role_and_aspect_attachment(self):
        from experiments.thai_pilot.knowledge_r17 import flexible_knowledge

        for text, entity, unit, label in (
            ("เขาได้แมว 2 ตัวมา", "แมว", "ตัว", "ANIMAL"),
            ("ผมได้แมวมาสองตัว", "แมว", "ตัว", "ANIMAL"),
            ("เขาได้รถยนต์มา 2 คัน", "รถยนต์", "คัน", "VEHICLE"),
            ("ผมได้รถยนต์สองคันมา", "รถยนต์", "คัน", "VEHICLE"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertEqual((frame.predicate, frame.object, frame.quantity, frame.aspect),
                                 ("ACQUIRE", entity, (2, unit), "PRIOR"))
                self.assertTrue(result.graph_inferences)
                self.assertEqual({(p.anchor.predicate, p.anchor.label) for p in result.graph_inferences},
                                 {("ACQUIRE", label)})
        self.assertNotEqual(analyze("เขาได้แมวมาสองคัน").status, "SUPPORTED")
        self.assertFalse(analyze("เขาพูดว่า“เขาได้แมวมาสองตัว”").graph_inferences)
        self.assertEqual(analyze("เขาได้แมวมาสองตัว", budget=Budget(max_graph_steps=1)).status, "ABSTAIN")
        digit_only = analyze("เขาได้แมว 2 ตัวมา", knowledge=flexible_knowledge(),
                             graph_profile="E", conversation_foundation=True)
        self.assertEqual(digit_only.status, "SUPPORTED")
        self.assertEqual(digit_only.frames[0].quantity, (2, "ตัว"))

    def test_response_preserves_modifiers_when_actor_is_omitted(self):
        result = analyze("มีสมุดใหม่ 2 เล่ม")
        response = plan_owned(result, conversation_foundation=True)
        self.assertIn("สมุดใหม่ 2 เล่ม", response.text)
        self.assertNotIn("คุณมี", response.text)

        self.assertEqual(result.status, "SUPPORTED")
        self.assertIsNone(result.frames[0].actor)
        self.assertIn("สมุดใหม่ 2 เล่ม", result.plan.text)
        self.assertNotIn("คุณมี", result.plan.text)

    def test_publication_preserves_existing_authority(self):
        state = new_session("r29-foundation")
        sink = StringIO()
        for text in ("ฉันมีขนมสองชิ้น", "จำไว้ว่า ฉันมีขนมสองชิ้น", "เขาได้แมวมาสองตัว",
                     "ผมดื่มน้ำไปสองขวด"):
            result = step(state, text, write=sink.write, flush=sink.flush)
            self.assertEqual(result.publication, "PUBLISHED")
            self.assertIs(result.state.memory, state.memory)
            self.assertIsNone(result.memory_proposal)
            state = result.state
        stored = step(state, "จำไว้ว่า ฉันมีขนม5ชิ้น", write=sink.write, flush=sink.flush)
        simulated = step(stored.state, "ถ้าหักขนมของฉัน 3 ชิ้น จะเหลือเท่าไร", write=sink.write, flush=sink.flush)
        self.assertEqual(simulated.strategy, "MEMORY_SIMULATE")
        self.assertIn("2 ชิ้น", simulated.text)
        self.assertIs(simulated.state.memory, stored.state.memory)

    def test_resource_only_transfer_through_quantity_and_realization(self):
        from experiments.thai_pilot.knowledge import build_knowledge, read_resource
        from experiments.thai_pilot.knowledge_r17 import foundation_knowledge

        fixture = StringIO("""{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.r29"}
{"type":"source","id":"R29_FIXTURE","version":"1","license":"Project-authored","origin":"Local beverage and vehicle subtype roots","review":"SYNTHETIC"}
{"type":"lexeme","id":"fixture.berry","canonical":"น้ำเบอร์รีทดลอง","kind":"NOUN","source":"R29_FIXTURE"}
{"type":"sense","id":"fixture.berry.sense","lexeme":"fixture.berry","status":"GROUNDED","concept":"น้ำเบอร์รีทดลอง"}
{"type":"form","surface":"น้ำเบอร์รีทดลอง","sense":"fixture.berry.sense","register":"UNMARKED"}
{"type":"relation","concept":"น้ำเบอร์รีทดลอง","relation":"IS_A","target":"เครื่องดื่ม"}
{"type":"lexeme","id":"fixture.wagon","canonical":"รถลากทดลอง","kind":"NOUN","source":"R29_FIXTURE"}
{"type":"sense","id":"fixture.wagon.sense","lexeme":"fixture.wagon","status":"GROUNDED","concept":"รถลากทดลอง"}
{"type":"form","surface":"รถลากทดลอง","sense":"fixture.wagon.sense","register":"UNMARKED"}
{"type":"relation","concept":"รถลากทดลอง","relation":"IS_A","target":"ยานพาหนะ"}
""")
        base = foundation_knowledge()
        extended = build_knowledge(read_resource(fixture), base=base)

        def run(text, snapshot):
            return analyze(text, knowledge=snapshot, conversation_foundation=True)

        for text, entity, predicate, quantity in (
            ("ฉันมีน้ำเบอร์รีทดลองสองขวด", "น้ำเบอร์รีทดลอง", "POSSESS", (2, "ขวด")),
            ("ผมดื่มน้ำเบอร์รีทดลองไปสิบสองขวด", "น้ำเบอร์รีทดลอง", "DO_ACTIVITY", (12, "ขวด")),
            ("เขาได้รถลากทดลองสองคันมา", "รถลากทดลอง", "ACQUIRE", (2, "คัน")),
        ):
            with self.subTest(text=text):
                self.assertNotEqual(run(text, base).status, "SUPPORTED")
                result = run(text, extended)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertEqual((frame.object, frame.predicate, frame.quantity), (entity, predicate, quantity))
                self.assertTrue(any(edge.concept == entity for edge in result.concept_evidence))
                self.assertIn(entity, result.plan.text)
                self.assertIn(f"{quantity[0]} {quantity[1]}", result.plan.text)
        self.assertNotEqual(run("ผมมีน้ำเบอร์รีทดลองสองคัน", extended).status, "SUPPORTED")

    def test_number_prefix_does_not_remove_unresolved_nominal(self):
        for surface in ("ห้าง", "สองแคว", "สามพราน"):
            with self.subTest(surface=surface):
                result = analyze(f"ผมไป{surface}มาสนุกมาก")
                self.assertEqual(result.status, "PARTIAL")
                selected, = result.selected_indices
                ref, = result.candidates[selected].references
                self.assertEqual((ref.role, ref.status, ref.lexical_class),
                                 ("DESTINATION", "UNRESOLVED", None))
                self.assertTrue(all(part.kind == "UNRESOLVED" for part in ref.phrase.parts))
                self.assertEqual("".join(edge.surface for part in ref.phrase.parts for edge in part.lexemes), surface)
        for text in ("ผมไปสองมาสนุกมาก", "ถ้าผมไปสองแควมาสนุกมาก"):
            self.assertFalse(any(frame.scope == "UNRESOLVED" for frame in analyze(text).frames), text)
