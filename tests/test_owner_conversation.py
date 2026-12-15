"""Owner-derived and compositional checks for the real conversational Runtime."""

from io import StringIO
import unittest

from tests.owner_conversation_oracle import OWNER_CASES
from thai_ai import conversation
from thai_ai._conversation_context import argument, selected_readings
from thai_ai.engine import process_text


def turn(state, message):
    attempt = state.last_accepted_attempt + 1
    key = conversation.TurnKey(state.version.session_id, state.version.generation, attempt)
    proposal = conversation.prepare_turn(message, state, key=key)
    accepted = conversation.accept_turn(state, proposal, key=key)
    sink = StringIO()
    result = conversation.deliver_reply(accepted.state, accepted.ticket, write=sink.write, flush=sink.flush)
    if result.status != "PUBLISHED" or sink.getvalue() != proposal.reply.text:
        raise AssertionError("expected a real publication")
    return result.state, proposal.reply


def start():
    return conversation.new_conversation(session_id="owner-check")


def frames(reply):
    return tuple(frame for _, reading in selected_readings(reply.analysis) for frame in reading.frames)


class OwnerConversationTests(unittest.TestCase):
    def test_owner_derived_cases(self):
        for message, category in OWNER_CASES:
            with self.subTest(message=message):
                state = start()
                if category == "owner_answer":
                    state, _ = turn(state, "ชื่อไรครับ")
                if category in ("preferred_deferred", "correction_deferred"):
                    state, _ = turn(state, "ผมชื่อฟ้า")
                before = state.name_state
                state, reply = turn(state, message)
                found = frames(reply)
                if category == "authorized_name":
                    self.assertEqual(state.name_state.name_fact.value, "ฟ้า")
                    self.assertEqual(state.version.revision, 1)
                else:
                    self.assertEqual(state.name_state, before)
                if category == "name_question":
                    self.assertEqual((reply.question.shape, reply.question.predicate), ("OPEN", "NAME_OWNER"))
                elif category == "owner_answer":
                    self.assertEqual(reply.resolution.antecedent_turn_id, "t1")
                    self.assertEqual(reply.resolution.value, "ADDRESSEE")
                    self.assertIn("thai-anti-scam-ai", reply.text)
                elif category == "bot_name":
                    self.assertIn("thai-anti-scam-ai", reply.text)
                elif category == "guarded_name":
                    self.assertEqual(reply.name_status, "CLARIFY")
                elif category in ("outing", "exam", "study", "scheduled_exam", "exam_and_tired"):
                    activity = next((f for f in found if f.predicate == "DO_ACTIVITY"), None)
                    self.assertIsNotNone(activity)
                    expected = {"outing": ("OUTING", "เที่ยว", "ข้างนอก"), "study": ("LEARN", "เรียน")}.get(
                        category, ("EXAM", "สอบ"))
                    self.assertEqual(argument(activity, "THEME"), expected[0])
                    self.assertTrue(any(label in reply.text for label in expected[1:]))
                    self.assertNotIn("สอบผ่าน", reply.text)
                    if category == "scheduled_exam":
                        self.assertEqual((activity.mode, activity.time), ("INTENDED", "FUTURE"))
                    if category == "exam_and_tired":
                        self.assertIn("FEEL", [f.predicate for f in found])
                        self.assertIn("เหนื่อย", reply.text)
                elif category.endswith("_advice"):
                    self.assertEqual((found[0].predicate, reply.strategy), ("RECOMMEND", "DIRECT_ANSWER"))
                    self.assertIn("ข้าว" if category == "meal_advice" else "ลอง", reply.text)
                elif category in ("assistance", "chat_request"):
                    self.assertEqual(found[0].predicate, "REQUEST")
                    self.assertEqual(reply.strategy, "CONTEXT_CLARIFY" if category == "assistance" else "SOCIAL_ACK")
                elif category == "loneliness":
                    self.assertEqual(found[0].predicate, "FEEL")
                    self.assertEqual(reply.strategy, "EMPATHETIC_ACK")
                    self.assertNotIn("ผมก็", reply.text)
                elif category == "tiredness":
                    self.assertEqual(reply.question.predicate, "EXPERIENCE_CAUSE")
                elif category == "possession":
                    frame, = found
                    self.assertEqual(frame.predicate, "POSSESS")
                    self.assertEqual([argument(frame, role) for role in ("THEME", "QUANTITY", "CLASSIFIER")],
                                     ["ขนม", "4", "ชิ้น"])
                    self.assertEqual(argument(frame, "OWNER").targets[0].role, "SPEAKER")
                    self.assertFalse(state.dialogue.facts)

    def test_temporality_and_actor_contrasts(self):
        for message, mode, time, aspect, polarity, actor, activity in (
            ("วันนี้ไปสอบมา", "ASSERTED", "PRESENT", "PRIOR", "POSITIVE", None, "EXAM"),
            ("พรุ่งนี้จะไปสอบ", "INTENDED", "FUTURE", None, "POSITIVE", None, "EXAM"),
            ("เมื่อวานไม่ได้ไปสอบ", "ASSERTED", "PAST", None, "NEGATIVE", None, "EXAM"),
            ("เพื่อนผมไปสอบมา", "ASSERTED", None, "PRIOR", "POSITIVE", "THIRD_PARTY", "EXAM"),
            ("ฉันกำลังเรียนอยู่", "ASSERTED", None, "ONGOING", "POSITIVE", "SPEAKER", "LEARN"),
            ("ฉันกำลังเดินทางมา", "ASSERTED", None, "ONGOING", "POSITIVE", "SPEAKER", "TRAVEL"),
            ("เมื่อวานผมเดินทางมา", "ASSERTED", "PAST", "PRIOR", "POSITIVE", "SPEAKER", "TRAVEL"),
            ("ฉันออกกำลังกายแล้ว", "ASSERTED", None, "COMPLETED", "POSITIVE", "SPEAKER", "EXERCISE"),
            ("วันนี้ฉันไปทำงานมา", "ASSERTED", "PRESENT", "PRIOR", "POSITIVE", "SPEAKER", "WORK"),
        ):
            with self.subTest(message=message):
                _, reply = turn(start(), message)
                frame, = frames(reply)
                bound = argument(frame, "ACTOR").targets
                self.assertEqual((frame.mode, frame.time, frame.aspect, frame.polarity,
                                  bound[0].role if bound else None, argument(frame, "THEME")),
                                 (mode, time, aspect, polarity, actor, activity))
                self.assertNotIn("สอบผ่าน", reply.text)

    def test_contextual_event_answer_requires_actual_question_and_compatible_scope(self):
        asked, question = turn(start(), "วันนี้เหนื่อย")
        self.assertEqual(question.question.predicate, "EXPERIENCE_CAUSE")
        _, answer = turn(asked, "สอบมาครับ")
        self.assertEqual((answer.resolution.status, answer.resolution.antecedent_turn_id), ("RESOLVED", "t1"))
        self.assertIn("สอบ", answer.text)
        self.assertIsNone(answer.question)
        for state, message in ((start(), "สอบมาครับ"), (asked, "พรุ่งนี้จะสอบ"), (asked, "ไม่ได้สอบมา"),
                               (asked, "เมื่อวานมีสอบ"),
                               (asked, "เปลี่ยนเรื่องนะ สอบมาครับ"), (asked, "เพื่อนผมสอบมา"),
                               (asked, "ถ้าพรุ่งนี้ต้องสอบคงเหนื่อยมาก")):
            with self.subTest(message=message):
                _, reply = turn(state, message)
                self.assertTrue(reply.resolution is None or reply.resolution.question_id is None)
                if message == "เมื่อวานมีสอบ":
                    self.assertNotIn("ขอให้", reply.text)

    def test_hypothetical_and_possession_do_not_become_facts(self):
        state, reply = turn(start(), "ถ้าพรุ่งนี้ต้องสอบคงเหนื่อยมาก")
        self.assertEqual({issue.reason for issue in reply.analysis.issues}, {"MISSING_TARGET"})
        scoped = tuple(f for c in reply.analysis.candidates if c.id in reply.analysis.selected for f in c.interpretation.frames)
        self.assertEqual([(f.predicate, f.mode) for f in scoped], [("DO_ACTIVITY", "HYPOTHETICAL"), ("FEEL", "HYPOTHETICAL")])
        self.assertEqual((state.dialogue.events, state.dialogue.affects), ((), ()))
        for message in ("ผมมีขนม 4 เล่ม", "เขาบอกว่า “ผมมีขนม 4 ชิ้น”"):
            with self.subTest(message=message):
                state, reply = turn(start(), message)
                self.assertFalse(any(f.predicate == "POSSESS" for f in frames(reply)))
                self.assertEqual(state.dialogue.facts, ())

    def test_name_owner_reads_existing_name_only_with_published_question(self):
        named, _ = turn(start(), "ผมชื่อฟ้า")
        asked, question = turn(named, "ชื่อไรครับ")
        self.assertIsNotNone(question.question)
        resolved, reply = turn(asked, "ชื่อผม")
        self.assertEqual(reply.resolution.value, "SPEAKER")
        self.assertIn("ฟ้า", reply.text)
        self.assertEqual(resolved.name_state, named.name_state)
        for state in (named, conversation.reset_conversation(asked)):
            _, orphan = turn(state, "ชื่อคุณ")
            self.assertNotIn("thai-anti-scam-ai", orphan.text)
        key = conversation.TurnKey("owner-check", 0, 2)
        proposal = conversation.prepare_turn("ชื่อไรครับ", named, key=key)
        accepted = conversation.accept_turn(named, proposal, key=key)
        failed = conversation.deliver_reply(accepted.state, accepted.ticket, write=lambda _: 0, flush=self.fail)
        _, orphan = turn(failed.state, "ชื่อคุณ")
        self.assertNotIn("thai-anti-scam-ai", orphan.text)

    def test_legacy_capability_and_existing_name_authorization(self):
        for message in ("คุณชื่ออะไร", "สวัสดีครับ ทำอะไรได้บ้าง"):
            with self.subTest(message=message):
                _, reply = turn(start(), message)
                self.assertEqual(reply.legacy, process_text(message))
                self.assertEqual(reply.text, reply.legacy.response)
