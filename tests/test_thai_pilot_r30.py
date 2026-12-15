"""R30 public cardinal composition acceptance and cross-capability oracles."""

from io import StringIO
import unittest

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.knowledge import _build_snapshot, read_resource
from experiments.thai_pilot.knowledge_r15 import attach_project_graph
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge


class CardinalCompositionR30Tests(unittest.TestCase):
    def test_scale_composition_keeps_quantity_evidence_and_response(self):
        for utterance, predicate, amount, unit, numeral in (
            ("มีสมุดใหม่หนึ่งร้อยเอ็ดเล่ม", "POSSESS", 101, "เล่ม", "หนึ่งร้อยเอ็ด"),
            ("ผมอ่านหนังสือไปพันสองร้อยสิบเอ็ดเล่ม", "DO_ACTIVITY", 1211, "เล่ม", "พันสองร้อยสิบเอ็ด"),
            ("ฉันมีหนังสือห้าร้อยเอ็ดล้านเจ็ดแสนสี่หมื่นหนึ่งพันสองร้อยยี่สิบสองเล่ม",
             "POSSESS", 501741222, "เล่ม", "ห้าร้อยเอ็ดล้านเจ็ดแสนสี่หมื่นหนึ่งพันสองร้อยยี่สิบสอง"),
            ("ผมมีแก้วห้าสิบหกล้านล้านเอ็ดใบ", "POSSESS", 56000000000001, "ใบ", "ห้าสิบหกล้านล้านเอ็ด"),
            ("เขามีน้ำชาสามหมื่นห้าพันขวด", "POSSESS", 35000, "ขวด", "สามหมื่นห้าพัน"),
        ):
            with self.subTest(utterance=utterance):
                result = analyze(utterance)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertEqual((frame.predicate, frame.quantity), (predicate, (amount, unit)))
                part = frame.argument_phrase.parts[-1]
                self.assertEqual(part.kind, "QUANTITY")
                self.assertEqual("".join(edge.surface for edge in part.lexemes[:-1]), numeral)
                for edge in part.lexemes:
                    self.assertEqual(utterance[slice(*edge.evidence.raw_span)], edge.surface)
                self.assertIn(f"{amount} {unit}", result.plan.text)
                if frame.actor is None:
                    self.assertIn("สมุดใหม่", result.plan.text)

    def test_compatible_graph_noun_and_acquisition_aspect(self):
        for utterance in ("เขาได้รถยนต์สองพันเอ็ดคันมา", "เขาได้รถยนต์มาสองพันเอ็ดคัน"):
            with self.subTest(utterance=utterance):
                result = analyze(utterance)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertEqual((frame.predicate, frame.object, frame.quantity, frame.aspect),
                                 ("ACQUIRE", "รถยนต์", (2001, "คัน"), "PRIOR"))
                self.assertEqual({(p.anchor.predicate, p.anchor.label) for p in result.graph_inferences},
                                 {("ACQUIRE", "VEHICLE")})
        self.assertFalse(analyze("เขาได้รถยนต์มาสองพันเอ็ดขวด").graph_inferences)
        self.assertFalse(analyze("เขาพูดว่า“เขาได้รถยนต์มาสองพันเอ็ดคัน”").graph_inferences)

    def test_metamorphic_cardinal_notations(self):
        for count in ("สองร้อยเอ็ด", "สอง ร้อย เอ็ด", "201", "๒๐๑"):
            with self.subTest(count=count):
                result = analyze(f"ฉันมีขนม {count} ชิ้น")
                self.assertEqual(len(result.frames), 1)
                frame, = result.frames
                self.assertEqual((frame.actor, frame.object, frame.quantity, frame.scope),
                                 ("SPEAKER", "ขนม", (201, "ชิ้น"), "DIRECT"))

    def test_unsupported_count_and_scope_controls(self):
        for count in ("หนึ่งร้อยหนึ่ง", "ห้าร้อยพัน", "สามร้อยสี่ร้อย", "ศูนย์ร้อย", "ยี่ร้อย", "หนึ่งร้อย2",
                      "๒ร้อย", "เอ็ด", "สองร้อยจุดห้า", "3/4"):
            with self.subTest(count=count):
                self.assertFalse(any(f.quantity for f in analyze(f"ฉันมีสมุด{count}เล่ม").frames))
        for unit in ("ขวด", "กิโลกรัม", ""):
            self.assertFalse(any(f.quantity for f in analyze(f"ฉันมีสมุดสองร้อย{unit}").frames), unit)
        negated = analyze("ผมไม่มีสมุดสองร้อยเล่ม")
        self.assertEqual(len(negated.frames), 1)
        scoped, = negated.frames
        self.assertEqual((scoped.quantity, scoped.polarity), ((200, "เล่ม"), "NEGATIVE"))
        reported = analyze("เขาพูดว่า“ฉันมีสมุดสองร้อยเล่ม”")
        self.assertEqual([(f.scope, f.quantity) for f in reported.frames],
                         [("DIRECT", None), ("QUOTED", (200, "เล่ม"))])
        self.assertFalse(any(f.quantity for f in analyze("ถ้าฉันมีสมุดสองร้อยเล่ม").frames))

    def test_lexical_competition_preserves_old_readings(self):
        for place in ("ห้าง", "พันทิป", "แสนสุข"):
            with self.subTest(place=place):
                result = analyze(f"ผมไป{place}มาสนุกมาก")
                self.assertEqual(result.status, "PARTIAL")
                frame, = result.frames
                self.assertEqual((frame.predicate, frame.scope, frame.quantity), ("FEEL", "UNRESOLVED", None))
                self.assertEqual(result.plan.strategy, "CLARIFY_PARTIAL_ELABORATION")
        self.assertFalse(analyze("ผมไปพันมาสนุกมาก").frames)
        self.assertEqual(analyze("ดีนะ").plan.strategy, "CLARIFY_ASSESSMENT")
        self.assertEqual(analyze("คุณทำอะไรได้").plan.strategy, "CAPABILITY_LIMIT")
        bottle, = analyze("ผมมีขวด").frames
        self.assertEqual((bottle.object, bottle.quantity), ("ขวด", None))
        classification = analyze("ผมมีขวดหนึ่งร้อยขวด")
        self.assertEqual(len(classification.frames), 1)
        counted, = classification.frames
        self.assertEqual((counted.object, counted.quantity), ("ขวด", (100, "ขวด")))

    def test_resource_only_transfer_for_scale_and_counted_class(self):
        fixture = StringIO('''{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.r30"}
{"type":"source","id":"R30_FIXTURE","version":"1","license":"Project-authored","origin":"Synthetic transfer controls","review":"SYNTHETIC"}
{"type":"lexeme","id":"fixture.scale","canonical":"หลักทดลอง","kind":"CARDINAL_WORD","source":"R30_FIXTURE"}
{"type":"sense","id":"fixture.scale.sense","lexeme":"fixture.scale","status":"GROUNDED","concept":"100"}
{"type":"form","surface":"หลักทดลอง","sense":"fixture.scale.sense","register":"UNMARKED"}
{"type":"lexeme","id":"fixture.tea","canonical":"น้ำพฤกษาทดลอง","kind":"NOUN","source":"R30_FIXTURE"}
{"type":"sense","id":"fixture.tea.sense","lexeme":"fixture.tea","status":"GROUNDED","concept":"น้ำพฤกษาทดลอง"}
{"type":"form","surface":"น้ำพฤกษาทดลอง","sense":"fixture.tea.sense","register":"UNMARKED"}
{"type":"relation","concept":"น้ำพฤกษาทดลอง","relation":"IS_A","target":"เครื่องดื่ม"}
''')
        base = foundation_knowledge()
        # A synthetic project resource exercises the compiler's project path.
        # The supplement path intentionally rejects new closed-class senses.
        extended = attach_project_graph(_build_snapshot((*base.resources, read_resource(fixture))))
        for utterance, predicate, entity, amount, unit in (
            ("ฉันมีสมุดสามหลักทดลองเอ็ดเล่ม", "POSSESS", "สมุด", 301, "เล่ม"),
            ("ฉันมีน้ำพฤกษาทดลองสองร้อยขวด", "POSSESS", "น้ำพฤกษาทดลอง", 200, "ขวด"),
            ("ผมดื่มน้ำพฤกษาทดลองไปสี่ร้อยเอ็ดขวด", "DO_ACTIVITY", "น้ำพฤกษาทดลอง", 401, "ขวด"),
        ):
            with self.subTest(utterance=utterance):
                before = analyze(utterance, knowledge=base, conversation_foundation=True)
                after = analyze(utterance, knowledge=extended, conversation_foundation=True)
                self.assertNotEqual(before.status, "SUPPORTED")
                self.assertEqual(after.status, "SUPPORTED")
                frame, = after.frames
                self.assertEqual((frame.predicate, frame.object, frame.quantity), (predicate, entity, (amount, unit)))
                self.assertIn(entity, after.plan.text)
                self.assertIn(f"{amount} {unit}", after.plan.text)
                if unit == "ขวด":
                    self.assertIn((entity, "เครื่องดื่ม"),
                                  {(relation.concept, relation.target) for relation in after.concept_evidence})
        wrong = analyze("ผมมีน้ำพฤกษาทดลองสองร้อยคัน", knowledge=extended, conversation_foundation=True)
        self.assertFalse(any(frame.quantity for frame in wrong.frames))

    def test_memory_authority_and_quantity_survive_publication(self):
        sink = StringIO()

        def publish(state, utterance):
            result = step(state, utterance, write=sink.write, flush=sink.flush)
            self.assertEqual(result.publication, "PUBLISHED")
            return result

        state = new_session("r30-counts")
        for utterance in ("ฉันมีขนมสองร้อยเอ็ดชิ้น", "จำไว้ว่า ฉันมีขนมสองร้อยเอ็ดชิ้น",
                          "เขาพูดว่า“ฉันมีขนมสองร้อยเอ็ดชิ้น”"):
            accepted = publish(state, utterance)
            self.assertIs(accepted.state.memory, state.memory)
            self.assertIsNone(accepted.memory_proposal)
            state = accepted.state
        stored = publish(state, "จำไว้ว่า ฉันมีขนม 201 ชิ้น")
        simulated = publish(stored.state, "ถ้าหักขนมของฉัน 3 ชิ้น จะเหลือเท่าไร")
        self.assertEqual(simulated.strategy, "MEMORY_SIMULATE")
        self.assertIn("198 ชิ้น", simulated.text)
        self.assertIs(simulated.state.memory, stored.state.memory)
        read = publish(simulated.state, "มีกี่ชิ้น")
        self.assertIn("201 ชิ้น", read.text)

    def test_determinism_and_budget_abstention(self):
        long_count = "ผมมีสมุดหนึ่ง" + "ล้าน" * 12 + "เอ็ดเล่ม"
        result = analyze(long_count)
        self.assertEqual(result.status, "SUPPORTED")
        self.assertEqual(result.frames[0].quantity, (10**72 + 1, "เล่ม"))
        self.assertEqual(analyze(long_count), result)
        for utterance, budget in ((long_count, Budget(max_chars=16)),
                                  ("เขาได้รถยนต์มาสองพันเอ็ดคัน", Budget(max_graph_steps=1))):
            restricted = analyze(utterance, budget=budget)
            self.assertEqual(restricted.status, "ABSTAIN")
            self.assertFalse(restricted.frames)
