"""Owner-facing conversational contrasts and evidence invariants."""

from dataclasses import replace
from io import StringIO
import subprocess
import sys
import unittest

from experiments.thai_pilot import experimental_context
from experiments.thai_pilot.knowledge_r17 import copula_knowledge


def submit(text, *, state=None, knowledge=None):
    state = experimental_context.new_session("m3") if state is None else state
    sink = StringIO()
    turn = experimental_context.step(state, text, write=sink.write, flush=sink.flush, knowledge=knowledge)
    return turn, sink.getvalue()


class EverydayConversationTests(unittest.TestCase):
    def check_event(self, text, concept, actor, time, modality, roles, strategy):
        turn, delivered = submit(text)
        self.assertEqual(turn.analysis.status, "SUPPORTED")
        frame, = turn.analysis.frames
        self.assertEqual((frame.concept, frame.actor, frame.time, frame.modality), (concept, actor, time, modality))
        self.assertEqual({item.role: item.label for item in frame.event.attachments}, roles)
        self.assertEqual(turn.strategy, strategy)
        self.assertEqual(turn.text, delivered)
        self.assertIs(turn.analysis.plan.publication_decision.selected_projection, frame)
        self.assertEqual(turn.memory_status, "NO_CHANGE")
        for item in frame.event.attachments:
            self.assertTrue(any(item.head is operand for operand in frame.evidence))
            if item.cue is not None:
                self.assertTrue(any(item.cue is operand for operand in frame.evidence))
        return turn

    def test_speaker_desire_composes_destination_and_companion(self):
        turn = self.check_event("วันนี้ผมอยากไปเที่ยวทะเลกับเพื่อน", "OUTING", "SPEAKER", "PRESENT", "DESIRED",
                                {"DESTINATION": "ทะเล", "COMPANION": "เพื่อน"}, "WELL_WISH")
        self.assertEqual(turn.text, "ขอให้สนุกกับการไปเที่ยวทะเลกับเพื่อนนะครับ")
        self.assertEqual(turn.analysis.acts[0].function, "SHARE")
        self.assertEqual(turn.analysis.plan.goal, "RESPOND_TO_SHARED_PLAN")

    def test_order_and_register_contrasts(self):
        for text in ("พรุ่งนี้ฉันจะไปเดินเล่นที่สวนกับแม่", "ฉันพรุ่งนี้จะไปเดินเล่นกับแม่ที่สวน"):
            with self.subTest(text=text):
                self.check_event(text, "WALK", "SPEAKER", "FUTURE", "INTENDED",
                                 {"LOCATION": "สวน", "COMPANION": "แม่"}, "WELL_WISH")
        self.check_event("พรุ่งนี้จะไปเที่ยวภูเขากับพี่คับ", "OUTING", None, "FUTURE", "INTENDED",
                         {"DESTINATION": "ภูเขา", "COMPANION": "พี่"}, "WELL_WISH")

    def test_activity_keeps_theme_and_location_separate(self):
        turn = self.check_event("ผมอ่านหนังสือที่บ้านกับเพื่อน", "READ", "SPEAKER", None, "ASSERTED",
                                {"LOCATION": "บ้าน", "COMPANION": "เพื่อน"}, "RESPOND_TO_SHARING")
        self.assertEqual(turn.analysis.frames[0].object, "หนังสือ")
        self.assertNotIn("อยาก", turn.text)

    def test_negation_order_and_uncertainty(self):
        for text, polarity, negates, mode in (
            ("ผมไม่อยากไปเที่ยวทะเลกับเพื่อน", "NEGATIVE", "MODAL", "DESIRED"),
            ("ผมอยากไม่ไปเที่ยวทะเลกับเพื่อน", "NEGATIVE", "PREDICATE", "DESIRED"),
            ("พรุ่งนี้ผมอาจไปเที่ยวตลาดกับเพื่อน", "POSITIVE", None, "POSSIBLE"),
        ):
            with self.subTest(text=text):
                turn, _ = submit(text)
                self.assertEqual(turn.analysis.status, "SUPPORTED")
                frame, = turn.analysis.frames
                self.assertEqual((frame.polarity, frame.negates, frame.modality), (polarity, negates, mode))
                self.assertEqual(turn.strategy, "ACKNOWLEDGE_SCOPED")

    def test_past_third_party_and_question_do_not_trigger_well_wish(self):
        self.check_event("เมื่อวานไปเที่ยวตลาดกับพี่", "OUTING", None, "PAST", "ASSERTED",
                         {"DESTINATION": "ตลาด", "COMPANION": "พี่"}, "RESPOND_TO_SHARING")
        self.check_event("เขาจะไปเที่ยวทะเลกับเพื่อน", "OUTING", "THIRD_PARTY", None, "INTENDED",
                         {"DESTINATION": "ทะเล", "COMPANION": "เพื่อน"}, "RESPOND_TO_SHARING")
        turn = self.check_event("คุณอยากไปเที่ยวทะเลกับเพื่อนไหม", "OUTING", "ADDRESSEE", None, "QUESTIONED",
                                {"DESTINATION": "ทะเล", "COMPANION": "เพื่อน"}, "CONFIRM_LIMIT")
        self.assertEqual(turn.analysis.frames[0].embedded_modality, "DESIRED")

    def test_unknown_place_and_role_question(self):
        for text in ("อยากไปเที่ยวกับซซซ", "พรุ่งนี้ผมจะไปเที่ยวแมวกับเพื่อน",
                     "อยากไปเที่ยวทะเลกับแม่กับเพื่อน"):
            with self.subTest(text=text):
                turn, _ = submit(text)
                self.assertIn(turn.analysis.status, ("PARTIAL", "UNSUPPORTED", "AMBIGUOUS", "ABSTAIN"))
                self.assertNotIn(turn.strategy, ("WELL_WISH", "RESPOND_TO_SHARING"))
        turn, _ = submit("วันนี้อยากไปเที่ยวที่ไหน")
        self.assertEqual(turn.strategy, "CLARIFY_EVENT_ROLE")
        self.assertEqual(turn.analysis.frames[0].requested_roles, ("LOCATION",))

    def test_preference_and_feelings_keep_distinct_goals(self):
        turn, _ = submit("ผมชอบกินกาแฟ")
        self.assertEqual(turn.strategy, "ACKNOWLEDGE_PREFERENCE")
        frame, = turn.analysis.frames
        self.assertEqual((frame.predicate, frame.object, frame.modality), ("PREFER", "กาแฟ", "PREFERRED"))
        for text in ("ฉันไม่ชอบดื่มกาแฟ", "คุณชอบดื่มกาแฟไหม"):
            self.assertNotEqual(submit(text)[0].strategy, "ACKNOWLEDGE_PREFERENCE")
        feeling, delivered = submit("วันนี้เหนื่อยมากเลย", state=turn.state)
        self.assertEqual(feeling.strategy, "ACKNOWLEDGE_AFFECT")
        self.assertIn("พัก", delivered)
        self.assertNotIn("กาแฟ", delivered)

    def test_preference_keeps_the_embedded_activity_roles(self):
        turn = self.check_event("ผมชอบอ่านหนังสือที่บ้านกับเพื่อน", "READ", "SPEAKER", None, "PREFERRED",
                                {"LOCATION": "บ้าน", "COMPANION": "เพื่อน"}, "ACKNOWLEDGE_PREFERENCE")
        self.assertEqual(turn.analysis.frames[0].object, "หนังสือ")
        questioned, _ = submit("คุณชอบอ่านหนังสือที่บ้านกับเพื่อนไหม")
        self.assertEqual(questioned.analysis.frames[0].predicate, "PREFER")
        self.assertEqual(questioned.strategy, "ENTITY_LIMIT")

    def test_published_clarification_does_not_supply_event_roles(self):
        asked, _ = submit("เจอกันครับ")
        self.assertEqual(asked.analysis.status, "AMBIGUOUS")
        shifted, _ = submit("พรุ่งนี้จะไปเที่ยวภูเขากับพี่คับ", state=asked.state)
        self.assertEqual(shifted.strategy, "WELL_WISH")
        self.assertIsNone(shifted.dialogue_link)
        self.assertNotIn("นัด", shifted.text)
        close, _ = submit("บอกลาครับ", state=shifted.state)
        self.assertEqual(close.strategy, "CLOSE")
        self.assertIsNone(close.dialogue_link)

    def test_decline_is_local_and_distinct_from_close(self):
        for text in ("ไม่เอาครับ", "ขอผ่านคับ"):
            with self.subTest(text=text):
                turn, response = submit(text)
                self.assertEqual(turn.strategy, "ACKNOWLEDGE_DECLINE")
                self.assertEqual(turn.analysis.acts[0].function, "DECLINE")
                self.assertNotIn("เจอกัน", response)
        self.assertNotEqual(submit("เขาไม่เอา")[0].strategy, "ACKNOWLEDGE_DECLINE")

    def test_resource_only_transfer(self):
        from experiments.thai_pilot.knowledge import read_resource
        from experiments.thai_pilot.knowledge_r17 import everyday_knowledge

        data = """{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.m3.place"}
{"type":"source","id":"M3_TEST","version":"1","license":"synthetic","origin":"test","review":"SYNTHETIC"}
{"type":"lexeme","id":"m3.test.place","canonical":"ลานชมดาว","kind":"NOUN","source":"M3_TEST"}
{"type":"sense","id":"m3.test.place.sense","lexeme":"m3.test.place","status":"GROUNDED","concept":"ลานชมดาว"}
{"type":"form","surface":"ลานชมดาว","sense":"m3.test.place.sense","register":"UNMARKED"}
{"type":"place","concept":"ลานชมดาว"}
"""
        text = "พรุ่งนี้ฉันจะไปเดินเล่นที่ลานชมดาวกับพ่อ"
        self.assertNotEqual(submit(text, knowledge=everyday_knowledge())[0].strategy, "WELL_WISH")
        addition = read_resource(StringIO(data))
        self.assertEqual(submit(text, knowledge=everyday_knowledge(addition))[0].strategy, "WELL_WISH")
        self.assertNotEqual(submit(text, knowledge=everyday_knowledge())[0].strategy, "WELL_WISH")
        self.assertNotEqual(submit("วันนี้ผมอยากไปเที่ยวทะเลกับเพื่อน", knowledge=copula_knowledge())[0].strategy,
                            "WELL_WISH")

    def test_attachment_cannot_be_relabelled_after_grammar(self):
        from experiments.thai_pilot.source_binding import CandidateOwner, admit_candidate

        turn, _ = submit("วันนี้ผมอยากไปเที่ยวทะเลกับเพื่อน")
        analysis = turn.analysis
        candidate = analysis.candidates[analysis.selected_indices[0]]
        frame, = candidate.frames
        head, *other = frame.event.attachments
        forged = replace(frame, event=replace(frame.event, attachments=(replace(head, label="สวน"), *other)))
        candidate = replace(candidate, frames=(forged,))
        owner = CandidateOwner(analysis._sources.origin, candidate)
        issue, validation = admit_candidate(owner)
        self.assertIsNotNone(issue)
        self.assertIsNone(validation)

    def test_competing_place_senses_keep_distinct_frames(self):
        from experiments.thai_pilot.knowledge import read_resource
        from experiments.thai_pilot.knowledge_r17 import everyday_knowledge

        data = """{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.m3.ambiguous"}
{"type":"source","id":"M3_HOMONYM","version":"1","license":"synthetic","origin":"test","review":"SYNTHETIC"}
{"type":"sense","id":"m3.test.garden.sense","lexeme":"everyday.park","status":"GROUNDED","concept":"สวนผลไม้"}
{"type":"form","surface":"สวน","sense":"m3.test.garden.sense","register":"UNMARKED","source":"M3_HOMONYM"}
{"type":"place","concept":"สวนผลไม้"}
"""
        knowledge = everyday_knowledge(read_resource(StringIO(data)))
        turn, _ = submit("ผมอยากไปเดินเล่นที่สวนกับแม่", knowledge=knowledge)
        analysis = turn.analysis
        self.assertEqual(analysis.status, "AMBIGUOUS")
        self.assertTrue(turn.strategy.startswith("CLARIFY"))
        self.assertEqual({part.concept for index in analysis.selected_indices
                          for frame in analysis.candidates[index].frames
                          for part in frame.event.attachments if part.role == "LOCATION"}, {"สวน", "สวนผลไม้"})

    def test_path_limit_cannot_authorize_well_wish(self):
        from experiments.thai_pilot import Budget, analyze
        from experiments.thai_pilot.knowledge_r17 import everyday_knowledge

        analysis = analyze("วันนี้ผมอยากไปเที่ยวทะเลกับเพื่อน", knowledge=everyday_knowledge(),
                           budget=Budget(max_paths=1), graph_profile="E")
        self.assertEqual((analysis.status, analysis.selected_indices, analysis.plan.strategy), ("ABSTAIN", (), "ABSTAIN"))

    def test_pilot_command_uses_default_multi_turn_profile(self):
        command = (sys.executable, "-B", "-m", "experiments.thai_pilot", "--multi-turn")
        process = subprocess.run(command, input="พรุ่งนี้ฉันจะไปเดินเล่นที่สวนกับแม่\n/exit\n", encoding="utf-8",
                                 capture_output=True, check=True, timeout=10)
        self.assertIn("ขอให้สนุกกับการไปเดินเล่นที่สวนกับแม่นะครับ", process.stdout)
