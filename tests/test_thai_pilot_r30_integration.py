"""Public R30 composition, response and published-context controls."""

import unittest
from io import StringIO

from experiments.thai_pilot import analyze
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.knowledge import _build_snapshot, build_knowledge, read_resource
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge

from tests._pilot_provenance_fixtures import plan_owned


class FoundationIntegrationR30Tests(unittest.TestCase):
    def test_confirm_composes_scope_and_nominal_argument(self):
        for prompt, concept, negates, expected in (
            ("เมื่อวานเขาไม่ได้อ่านหนังสือเก่าของพี่สองเล่มไหม", "READ", "PREDICATE",
             "เมื่อวานคนที่พูดถึงไม่ได้อ่านหนังสือเก่าของพี่ 2 เล่ม"),
            ("ฉันยังไม่ได้กินขนมสองชิ้นไหม", "EAT", "PREDICATE", "คุณยังไม่ได้กินขนม 2 ชิ้น"),
            ("เขาไม่อยากดื่มน้ำชาสามขวดไหม", "DRINK", "MODAL", "คนที่พูดถึงไม่อยากดื่มน้ำชา 3 ขวด"),
            ("เขาอยากไม่ดื่มน้ำชาสามขวดไหม", "DRINK", "PREDICATE", "คนที่พูดถึงอยากไม่ดื่มน้ำชา 3 ขวด"),
            ("เมื่อวานเขาอ่านหนังสือไปสามเล่มไหม", "READ", None,
             "เมื่อวานคนที่พูดถึงอ่านหนังสือไป 3 เล่ม"),
            ("อ่านหนังสือสองเล่มไหม", "READ", None, "อ่านหนังสือ 2 เล่ม"),
        ):
            with self.subTest(prompt=prompt):
                result = analyze(prompt)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertEqual((frame.concept, frame.negates, frame.modality), (concept, negates, "QUESTIONED"))
                self.assertEqual(tuple(act.function for act in result.acts), ("CONFIRM",))
                self.assertEqual(result.plan.strategy, "CONFIRM_LIMIT")
                self.assertIn("ยังยืนยันไม่ได้ว่า" + expected + "หรือไม่", result.plan.text)

    def test_planner_consumes_frame_instead_of_reclassifying_surface(self):
        analysis = analyze("คุณไม่อยากอ่านหนังสือ 2 เล่มไหม")
        response = plan_owned(analysis, conversation_foundation=True)
        self.assertEqual(response.strategy, "CONFIRM_LIMIT")
        self.assertIn("ยังยืนยันไม่ได้ว่าผมไม่อยากอ่านหนังสือ 2 เล่มหรือไม่", response.text)

    def test_grounded_theme_retains_modifiers_and_linguistic_roles(self):
        result = analyze("คุณอ่านสมุดเก่าของพี่ของฉันไหม")
        self.assertEqual(result.status, "SUPPORTED")
        frame, = result.frames
        self.assertEqual((frame.concept, frame.object, frame.actor, frame.modality),
                         ("READ", "สมุด", "ADDRESSEE", "QUESTIONED"))
        self.assertEqual(frame.argument_phrase.depth, 3)
        self.assertIn("อ่านสมุดเก่าของพี่ของคุณ", result.plan.text)
        for text in ("คุณอ่านแก้วเก่าของพี่ของฉันไหม", "คุณเขียนสมุดเก่าของพี่ของฉันไหม"):
            self.assertFalse(analyze(text).frames, text)

    def test_read_complement_resource_only_transfer(self):
        source = StringIO("""{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.r30.read"}
{"type":"source","id":"R30_READ_FIXTURE","version":"1","license":"Project-authored","origin":"Synthetic notebook subtype","review":"SYNTHETIC"}
{"type":"lexeme","id":"test.read.notebook","canonical":"สมุดสีรุ้งทดลอง","kind":"NOUN","source":"R30_READ_FIXTURE"}
{"type":"sense","id":"test.read.notebook.sense","lexeme":"test.read.notebook","status":"GROUNDED","concept":"สมุดสีรุ้งทดลอง"}
{"type":"form","surface":"สมุดสีรุ้งทดลอง","sense":"test.read.notebook.sense","register":"UNMARKED"}
{"type":"relation","concept":"สมุดสีรุ้งทดลอง","relation":"IS_A","target":"สมุด"}
""")
        base = foundation_knowledge()
        adapted = build_knowledge(read_resource(source), base=base)
        text = "คุณอ่านสมุดสีรุ้งทดลองของพี่ไหม"
        self.assertNotEqual(analyze(text, knowledge=base, conversation_foundation=True).status, "SUPPORTED")
        result = analyze(text, knowledge=adapted, conversation_foundation=True)
        self.assertEqual(result.status, "SUPPORTED")
        self.assertEqual(result.frames[0].object, "สมุดสีรุ้งทดลอง")
        self.assertIn("สมุดสีรุ้งทดลองของพี่", result.plan.text)
        self.assertTrue(any(edge.target == "สมุด" for edge in result.concept_evidence))
        other = analyze("คุณเขียนสมุดสีรุ้งทดลองไหม", knowledge=adapted, conversation_foundation=True)
        self.assertFalse(other.frames)

    def test_competing_readings_and_scope_controls(self):
        for text, strategy in (
            ("ผมไปห้างมาสนุกมาก", "CLARIFY_PARTIAL_ELABORATION"),
            ("ผมไปร้านกาแฟมา. คุณทำอะไรได้", "CAPABILITY_LIMIT"),
            ("ดีนะ", "CLARIFY_ASSESSMENT"),
            ("หนังสือดีจ้า", "ACKNOWLEDGE_ENTITY"),
            ("สวสดีค้าบ", "GREET"),
            ("รองเท้าคับ", "UNSUPPORTED"),
            ("แกเป็นใคร", "CLARIFY_REFERENT"),
            ("คุณดื่มน้ำสองขวดไหม", "ANSWER"),
            ("เขาพูดว่า“เขาอยากอ่านหนังสือสองเล่มไหม”", "ACKNOWLEDGE_SCOPED"),
        ):
            with self.subTest(text=text):
                self.assertEqual(analyze(text).plan.strategy, strategy)
        quantity = analyze("ผมดื่มน้ำไปสองขวด")
        self.assertEqual(quantity.frames[0].quantity, (2, "ขวด"))
        self.assertEqual(quantity.frames[0].aspect, "QUANTIFIED_PROGRESS")
        bottle = analyze("ผมล้างขวด")
        self.assertTrue(any(edge.surface == "ขวด" and edge.entry.kind == "NOUN" for edge in bottle.lexemes))
        self.assertFalse(any(frame.quantity for frame in bottle.frames))
        ambiguous = analyze("แกเป็นใคร")
        self.assertEqual({candidate.frames[0].actor for candidate in ambiguous.candidates
                          if candidate.frames}, {"ADDRESSEE", "THIRD_PARTY"})

    def test_toponym_keeps_partial_when_scale_words_cover_entire_span(self):
        for term in ("ร้อยเอ็ด", "บ้านร้อยเอ็ด"):
            with self.subTest(term=term):
                self.assert_scoped_place(analyze(f"ผมไป{term}มาสนุกมาก"), term)
        self.assertEqual(analyze("ผมมีสมุดร้อยเอ็ดเล่ม").frames[0].quantity, (101, "เล่ม"))
        for text in ("ผมไปร้อยมาสนุกมาก", "ผมไปสองพันมาสนุกมาก", "ถ้าผมไปร้อยเอ็ดมาสนุกมาก"):
            self.assertFalse(analyze(text).frames, text)

    def test_toponym_resource_only_transfer(self):
        fixture = StringIO("""{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.r30.place"}
{"type":"source","id":"R30_PLACE_FIXTURE","version":"1","license":"Project-authored","origin":"Synthetic name for a fictional place","review":"SYNTHETIC"}
{"type":"lexeme","id":"test.place.two-thousand","canonical":"สองพัน","kind":"TOPONYM","source":"R30_PLACE_FIXTURE"}
{"type":"sense","id":"test.place.two-thousand.sense","lexeme":"test.place.two-thousand","status":"GROUNDED","concept":"สถานที่สมมติสองพัน"}
{"type":"form","surface":"สองพัน","sense":"test.place.two-thousand.sense","register":"UNMARKED"}
""")
        base = foundation_knowledge()
        extended = _build_snapshot((*base.resources, read_resource(fixture)))
        text = "ผมไปสองพันมาสนุกมาก"
        self.assertEqual(analyze(text, knowledge=base, conversation_foundation=True).status, "UNSUPPORTED")
        self.assert_scoped_place(analyze(text, knowledge=extended, conversation_foundation=True), "สองพัน")
        count = analyze("ผมมีสมุดสองพันเล่ม", knowledge=extended, conversation_foundation=True)
        self.assertEqual(count.frames[0].quantity, (2_000, "เล่ม"))

    def assert_scoped_place(self, reading, term):
        self.assertEqual((reading.status, reading.plan.strategy), ("PARTIAL", "CLARIFY_PARTIAL_ELABORATION"))
        frame, = reading.frames
        self.assertEqual((frame.predicate, frame.scope, frame.actor, frame.quantity), ("FEEL", "UNRESOLVED", None, None))
        chosen, = reading.selected_indices
        ref, = reading.candidates[chosen].references
        self.assertEqual((ref.role, ref.lexical_class), ("DESTINATION", None))
        self.assertEqual("".join(edge.surface for part in ref.phrase.parts for edge in part.lexemes), term)
        kinds = {edge.entry.kind for edge in reading.lexemes}
        self.assertTrue({"TOPONYM", "CARDINAL_WORD"} <= kinds)

    def test_published_context_and_quantity_authority(self):
        state = new_session("r30-integration")
        sink = StringIO()

        def send(text):
            nonlocal state
            turn = step(state, text, write=sink.write, flush=sink.flush)
            self.assertEqual(turn.publication, "PUBLISHED")
            state = turn.state
            return turn

        self.assertEqual(send("ผมเหลือขนมเท่าไหร่").memory_status, "UNKNOWN")
        self.assertEqual(send("ทำอะไรได้").strategy, "CLARIFY_CAPABILITY")
        self.assertIsNotNone(send("ถามคุณครับ").context_origin)
        self.assertEqual(send("จำไว้ว่า ผมมีขนม0ชิ้น").memory_status, "WRITE")
        self.assertIn("0 ชิ้น", send("ผมเหลือขนมเท่าไหร่").text)
        self.assertEqual(send("แก้จำนวนขนมของผมเป็น5ชิ้น").memory_status, "WRITE")
        stored = state.memory
        for text in ("ผมกินขนมไปสามชิ้น", "เขามีขนมห้าชิ้น", "จำไว้ว่า ผมมีขนมห้าชิ้น",
                     "จำไว้ว่า เขามีขนม5ชิ้น", "จำไว้ว่า ผมมีร้อยเอ็ด5ชิ้น", "ผมชื่อเมฆครับ"):
            turn = send(text)
            self.assertIs(turn.state.memory, stored)
            self.assertIsNone(turn.memory_proposal)
        incompatible = send("แก้จำนวนขนมของผมเป็น2เล่ม")
        self.assertEqual(incompatible.memory_proposal.op, "CORRECT")
        self.assertEqual(incompatible.memory_status, "NO_CHANGE")
        self.assertIs(state.memory, stored)
        self.assertIn("เมฆ", send("ผมชื่ออะไรนะ").text)
        self.assertEqual(send("ถ้าหักขนมของผม 3 เล่ม จะเหลือเท่าไหร่").memory_status, "UNKNOWN")
        self.assertEqual(send("ถ้าหักสมุดของผม 3 เล่ม จะเหลือเท่าไหร่").memory_status, "UNKNOWN")
        trial = send("ถ้าหักขนมของผม 3 ชิ้น จะเหลือเท่าไหร่")
        self.assertEqual(trial.memory_status, "SIMULATED")
        self.assertIn("2 ชิ้น", trial.text)
        self.assertIs(state.memory, stored)
        self.assertIn("5 ชิ้น", send("ผมเหลือขนมเท่าไหร่").text)
