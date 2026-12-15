"""Public pre-implementation oracles for R28."""

import unittest
from dataclasses import replace
from io import StringIO

from experiments.thai_pilot import analyze
from experiments.thai_pilot.experimental_context import new_session, step


class FlexibilityR28Tests(unittest.TestCase):
    def turn(self, state, text):
        sink = StringIO()
        return step(state, text, write=sink.write, flush=sink.flush)

    def test_spacing_with_identical_initial_context(self):
        state = new_session("r28-spacing")
        frames = []
        for text in ("ผมมีขนม5ชิ้น", "ผมมีขนม 5ชิ้น", "ผมมีขนม5 ชิ้น", "ผมมีขนม 5 ชิ้น", "ผมมีขนม๕ชิ้น"):
            turn = self.turn(state, text)
            frame, = turn.analysis.frames
            self.assertEqual(turn.analysis.view.raw, text)
            self.assertEqual((frame.predicate, frame.quantity), ("POSSESS", (5, "ชิ้น")))
            self.assertIs(state.memory, turn.state.memory)
            part = frame.argument_phrase.parts[-1]
            numeral = part.lexemes[0]
            self.assertEqual(text[slice(*numeral.evidence.raw_span)], numeral.surface)
            frames.append(replace(frame, evidence=(), argument_phrase=None))
        self.assertTrue(all(frame == frames[0] for frame in frames))

    def test_post_theme_quantity_progress(self):
        for text, concept in (("ผมกินขนมไป 3ชิ้น", "EAT"), ("เขาอ่านหนังสือไป๓เล่ม", "READ")):
            result = analyze(text)
            self.assertEqual(result.status, "SUPPORTED")
            frame, = result.frames
            self.assertEqual((frame.concept, frame.aspect, frame.direction), (concept, "QUANTIFIED_PROGRESS", None))
            self.assertIn("ไป 3 ", result.plan.text)
        self.assertIsNone(analyze("ผมกินขนม 3ชิ้น").frames[0].aspect)
        self.assertNotEqual(analyze("ผมกินขนมไป 3/4 ชิ้น").status, "SUPPORTED")

    def test_classifier_graph_evidence_and_unknown_entity(self):
        for text, label in (("ผมมีหมู 5 ตัว", "ANIMAL"), ("เขามีแมว๒ตัว", "ANIMAL"),
                            ("ผมมีรถยนต์ 7 คัน", "VEHICLE")):
            result = analyze(text)
            self.assertEqual(result.status, "SUPPORTED", text)
            self.assertTrue(result.graph_inferences)
            self.assertEqual({proof.anchor.label for proof in result.graph_inferences}, {label})
            self.assertEqual(result.frames[0].predicate, "POSSESS")
        self.assertGreaterEqual(len(analyze("ผมมีหมู 5 ตัว").graph_inferences), 2)
        for text in ("ผมมีรถยน 7 คัน", "ผมมีหมู 5 คัน"):
            result = analyze(text)
            self.assertNotEqual(result.status, "SUPPORTED")
            self.assertFalse(result.frames)
        self.assertEqual(analyze("ผมมีรถยน 7 คัน").status, "PARTIAL")

    def test_particles_preserve_scope_and_intent(self):
        for text in ("ดีจ้า", "ดีนะ", "ดีจ้าไหม"):
            if text == "ดีจ้าไหม":  # Unlicensed order: the final particle cannot precede the question particle.
                self.assertNotEqual(analyze(text).plan.strategy, "GREET")
                continue
            self.assertEqual(analyze(text).plan.strategy, "CLARIFY_ASSESSMENT")
        self.assertEqual(analyze("สวัสดีจ้า").plan.strategy, "GREET")
        self.assertEqual(analyze("หนังสือดีจ้า").frames[0].predicate, "ATTRIBUTE")
        self.assertEqual(analyze("หนังสือดีไหมจ้า").frames[0].modality, "QUESTIONED")

    def test_beneficiary_and_ability_contrast(self):
        for text in ("คุณช่วยอะไรผมได้", "คุณช่วยผมอะไรได้", "คุณทำอะไรให้ผมได้"):
            result = analyze(text)
            self.assertEqual(result.status, "SUPPORTED", text)
            frame, = result.frames
            self.assertEqual((frame.actor, frame.recipient_label, frame.modality, frame.ability),
                             ("ADDRESSEE", "SPEAKER", "QUESTIONED", True))
        self.assertEqual(analyze("ทำอะไรให้ผมหน่อย").frames[0].modality, "REQUESTED")
        self.assertNotEqual(analyze("คุณอ่านผมอะไรได้").status, "SUPPORTED")

    def test_authorized_read_only_arithmetic(self):
        state = new_session("r28-quantity")
        for text in ("ผมมีขนม 5 ชิ้น", "ผมกินขนมไป 3ชิ้น"):
            turn = self.turn(state, text)
            self.assertIs(turn.state.memory, state.memory)
            state = turn.state
        unknown = self.turn(state, "ผมเหลือขนมเท่าไหร่")
        self.assertEqual(unknown.memory_status, "UNKNOWN")
        self.assertNotIn("2 ชิ้น", unknown.text)
        set_turn = self.turn(unknown.state, "จำไว้ว่า ผมมีขนม5ชิ้น")
        state = set_turn.state
        result = self.turn(state, "ถ้าหักขนมของผม 3ชิ้น จะเหลือเท่าไหร่")
        self.assertEqual(result.strategy, "MEMORY_SIMULATE")
        self.assertIn("2 ชิ้น", result.text)
        self.assertIs(result.state.memory, state.memory)
        stored = self.turn(result.state, "ผมเหลือขนมเท่าไหร่")
        self.assertIn("5 ชิ้น", stored.text)
        mismatch = self.turn(stored.state, "ถ้าหักขนมของผม 3เล่ม จะเหลือเท่าไหร่")
        self.assertEqual(mismatch.memory_status, "UNKNOWN")
        self.assertIs(mismatch.state.memory, state.memory)

    def test_resource_only_classifier_transfer(self):
        from experiments.thai_pilot.knowledge import build_knowledge, read_resource
        from experiments.thai_pilot.knowledge_r17 import flexible_knowledge

        fixture = StringIO("""{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.r28"}
{"type":"source","id":"R28_FIXTURE","version":"1","license":"Project-authored","origin":"Local subtype transfer","review":"SYNTHETIC"}
{"type":"lexeme","id":"fixture.fox","canonical":"จิ้งจอกหิมะ","kind":"NOUN","source":"R28_FIXTURE"}
{"type":"sense","id":"fixture.fox.sense","lexeme":"fixture.fox","status":"GROUNDED","concept":"จิ้งจอกหิมะ"}
{"type":"form","surface":"จิ้งจอกหิมะ","sense":"fixture.fox.sense","register":"UNMARKED"}
{"type":"relation","concept":"จิ้งจอกหิมะ","relation":"IS_A","target":"สัตว์"}
{"type":"lexeme","id":"fixture.bike","canonical":"จักรยานทดลอง","kind":"NOUN","source":"R28_FIXTURE"}
{"type":"sense","id":"fixture.bike.sense","lexeme":"fixture.bike","status":"GROUNDED","concept":"จักรยานทดลอง"}
{"type":"form","surface":"จักรยานทดลอง","sense":"fixture.bike.sense","register":"UNMARKED"}
{"type":"relation","concept":"จักรยานทดลอง","relation":"IS_A","target":"ยานพาหนะ"}
""")
        base = flexible_knowledge()
        extended = build_knowledge(read_resource(fixture), base=base)
        for text, entity, unit in (("ฉันมีจิ้งจอกหิมะ๒ตัว", "จิ้งจอกหิมะ", "ตัว"),
                                   ("ผมได้จักรยานทดลองมา ๒คัน", "จักรยานทดลอง", "คัน"),
                                   ("เขามีจักรยานทดลอง2 คัน", "จักรยานทดลอง", "คัน")):
            with self.subTest(text=text):
                self.assertNotEqual(analyze(text, knowledge=base, conversation_foundation=True).status, "SUPPORTED")
                result = analyze(text, knowledge=extended, conversation_foundation=True)
                self.assertEqual(result.status, "SUPPORTED")
                self.assertEqual((result.frames[0].object, result.frames[0].quantity), (entity, (2, unit)))
                self.assertIn(f"2 {unit}", result.plan.text)
        self.assertNotEqual(analyze("ฉันมีจิ้งจอกหิมะ 2 คัน", knowledge=extended,
                                    conversation_foundation=True).status, "SUPPORTED")

    def test_authorization_guards_including_reserved_name(self):
        state = new_session("r28-guard")
        name = "ผมชื่อบุคคลสมมตินะ"
        analysis = analyze(name)
        self.assertEqual([(edge.entry.kind, edge.surface) for edge in analysis.lexemes], [("OPAQUE", name)])
        named = self.turn(state, name)
        self.assertIsNone(named.analysis)
        self.assertEqual(named.state.conversation.name_state, state.conversation.name_state)
        state = self.turn(named.state, "จำไว้ว่า ฉันมีขนม 5 ชิ้น").state
        for text in ("เขาเหลือขนมเท่าไหร่", "ถ้าหักขนมของเขา 3 ชิ้น จะเหลือเท่าไหร่",
                     "ผมกินขนม 3 ชิ้น", "ถ้าหักขนมของผม 7 ชิ้น จะเหลือเท่าไหร่"):
            turn = self.turn(state, text)
            self.assertIs(turn.state.memory, state.memory)
            self.assertNotIn("ข้อมูลที่จำไว้คือ 5 ชิ้น", turn.text)
            self.assertNotIn("จะเหลือ -2", turn.text)
        reset = self.turn(new_session("r28-other"), "ผมเหลือขนมเท่าไหร่")
        self.assertEqual(reset.memory_status, "UNKNOWN")
