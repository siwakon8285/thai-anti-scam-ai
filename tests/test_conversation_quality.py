"""Compositional R4 behavior expectations using published, real turns."""

from dataclasses import replace
from io import BytesIO, StringIO, TextIOWrapper
from json import dumps, loads
from pathlib import Path
import unittest

from terminal_feedback import build_feedback_report, contextual_summary
from thai_ai import conversation
from thai_ai.engine import process_text


def publish(state, message, index):
    key = conversation.TurnKey(state.version.session_id, state.version.generation, index)
    prepared = conversation.prepare_turn(message, state, key=key)
    accepted = conversation.accept_turn(state, prepared, key=key)
    sink = StringIO()
    result = conversation.deliver_reply(accepted.state, accepted.ticket, write=sink.write, flush=sink.flush)
    return accepted.ticket.reply, result, sink.getvalue()


class ConversationQualityTests(unittest.TestCase):
    def test_pending_document_step_depends_on_action_and_published_answer(self):
        for text, predicate, label in (
            ("พรุ่งนี้ต้องส่งเอกสารให้ครู ตอนนี้เหลือแนบไฟล์", "ATTACH_DOCUMENT", "แนบไฟล์"),
            ("ตอนนี้ฉันยังต้องส่งเอกสารค่ะ", "SEND_DOCUMENT", "ส่งเอกสาร"),
            ("เหลือแนบเอกสาร", "ATTACH_DOCUMENT", "แนบเอกสาร"),
        ):
            with self.subTest(text=text):
                start = conversation.new_conversation(session_id="document")
                reply, first, written = publish(start, text, 1)
                self.assertIsNotNone(reply.question)
                self.assertEqual((reply.question.shape, reply.question.role, reply.question.predicate),
                                 ("ACTIVITY_STATUS", "COMPLETION", predicate))
                self.assertIn(label, written)
                self.assertEqual(first.status, "PUBLISHED")
                self.assertEqual(first.state.dialogue.pending_origin.source, "PUBLISHED_ASSISTANT")
                answer, second, response = publish(first.state, "ยังเลย", 2)
                self.assertEqual(answer.resolution.value, "NOT_YET")
                self.assertEqual(answer.resolution.question_id, reply.question.id)
                self.assertEqual(answer.resolution.antecedent_turn_id, "t1")
                self.assertIn(label, response)
                self.assertIsNone(second.state.dialogue.pending)
                self.assertEqual(second.state.version.revision, 0)
                _, _, orphan = publish(start, "ยังเลย", 1)
                self.assertNotIn(label, orphan)

    def test_no_completion_question_for_wrong_scope_or_competing_steps(self):
        for text in (
            "พรุ่งนี้ฉันยังต้องแนบไฟล์",
            "เพื่อนยังต้องแนบไฟล์",
            "ฉันยังไม่ได้แนบไฟล์",
            "ฉันแนบไฟล์แล้ว",
            "ถ้าฉันยังต้องแนบไฟล์ จะทำยังไง",
            "เขาบอกว่า “ยังต้องแนบไฟล์”",
            "เหลือแนบไฟล์ แต่ยังต้องส่งเอกสาร",
            "เพื่อนส่งงานแล้ว เหลือแนบไฟล์",
        ):
            with self.subTest(text=text):
                reply, result, _ = publish(conversation.new_conversation(session_id="scope"), text, 1)
                self.assertIsNone(reply.question)
                self.assertIsNone(result.state.dialogue.pending)
                self.assertEqual(result.state.version.revision, 0)

    def test_elliptic_step_does_not_assume_owner_after_third_party(self):
        state = conversation.new_conversation(session_id="actor")
        _, first, _ = publish(state, "เพื่อนส่งงานแล้ว", 1)
        reply, result, _ = publish(first.state, "เหลือแนบไฟล์", 2)
        self.assertIsNone(reply.question)
        self.assertIsNone(result.state.dialogue.pending)

    def test_unconfirmed_document_question_cannot_bind(self):
        start = conversation.new_conversation(session_id="failed")
        key = conversation.TurnKey("failed", 0, 1)
        a = conversation.accept_turn(start, conversation.prepare_turn("เหลือส่งไฟล์", start, key=key), key=key)
        self.assertIsNotNone(a.ticket.reply.question)
        result = conversation.deliver_reply(a.state, a.ticket, write=lambda _: 0, flush=lambda: None)
        self.assertEqual(result.status, "PUBLICATION_UNCONFIRMED")
        self.assertEqual(result.state.dialogue.recent_variants, ())
        answer, _, _ = publish(result.state, "ยังเลย", 2)
        self.assertIsNone(answer.resolution.question_id)

    def test_question_theme_is_bound_to_accepted_ticket(self):
        start = conversation.new_conversation(session_id="theme")
        key = conversation.TurnKey("theme", 0, 1)
        proposal = conversation.prepare_turn("เหลือส่งไฟล์", start, key=key)
        accepted = conversation.accept_turn(start, proposal, key=key)
        question = replace(accepted.ticket.reply.question, theme="เอกสาร")
        forged = replace(accepted.ticket, reply=replace(accepted.ticket.reply, question=question))
        result = conversation.deliver_reply(accepted.state, forged, write=self.fail, flush=self.fail)
        self.assertEqual(result.status, "STALE_RECEIPT")
        self.assertIs(result.state, accepted.state)

    def test_stream_errors_finalize_without_losing_committed_name(self):
        start = conversation.new_conversation(session_id="stream")
        key = conversation.TurnKey("stream", 0, 1)
        proposal = conversation.prepare_turn("ฉันชื่อดาว", start, key=key)
        accepted = conversation.accept_turn(start, proposal, key=key)
        for failure in ("encoding", "closed"):
            with self.subTest(failure=failure), TextIOWrapper(BytesIO(), encoding="ascii") as stream:
                if failure == "closed":
                    stream.close()
                result = conversation.deliver_reply(accepted.state, accepted.ticket,
                                                    write=stream.write, flush=self.fail)
                self.assertEqual(result.status, "PUBLICATION_UNCONFIRMED")
                self.assertEqual(result.state.name_state, accepted.state.name_state)
                self.assertIsNone(result.state.pending_ticket)
                self.assertEqual(result.state.dialogue.recent_variants, ())
                late = conversation.PublicationReceipt(accepted.ticket.id, "PUBLISHED")
                self.assertEqual(conversation.record_publication(result.state, late).status, "STALE_RECEIPT")

    def test_humor_has_evaluation_evidence_and_no_inferred_owner(self):
        for text in ("มุกเมื่อกี้ขำดีนะ ฮ่า ๆ", "คำแซวนี้ฮามาก", "เรื่องตลกนั้นขำจริง ๆ"):
            with self.subTest(text=text):
                reply, result, output = publish(conversation.new_conversation(session_id="humor"), text, 1)
                self.assertEqual(reply.strategy, "SOCIAL_ACK")
                self.assertIn("ขำ", output)
                self.assertNotIn("ผมก็", output)
                self.assertIsNone(reply.question)
                self.assertEqual(result.state.dialogue.affects, ())
        for text in ("มุกนี้ไม่ขำ", "มุกนี้ขำไหม", "มุกนี้ขำดีนะ?", "เขาพูดว่า “มุกนี้ขำดีนะ”", "555"):
            with self.subTest(text=text):
                reply, _, _ = publish(conversation.new_conversation(session_id="humor"), text, 1)
                self.assertNotIn("context.humor", reply.variant_id or "")

    def test_loss_ack_uses_supplied_recurrence_and_preserves_uncertainty(self):
        for text, repeat in (("ไฟล์หายแล้ว", False), ("ไฟล์หายอีกแล้ว", True), ("รูปหายแล้ว", False)):
            with self.subTest(text=text):
                reply, result, output = publish(conversation.new_conversation(session_id="loss"), text, 1)
                self.assertEqual(reply.strategy, "SOCIAL_ACK")
                self.assertEqual("อีก" in output, repeat)
                self.assertNotIn("หงุดหงิด", output)
                self.assertEqual(result.state.dialogue.affects, ())

    def test_c08_retains_legacy_winner_and_does_not_write(self):
        for message in ("สวัสดีครับ คุณคือใคร", "สวัสดีครับ ทำอะไรได้บ้าง"):
            with self.subTest(message=message):
                legacy = process_text(message)
                reply, result, text = publish(conversation.new_conversation(session_id="legacy"), message, 1)
                self.assertEqual(reply.route, "LEGACY")
                self.assertIn(legacy.intent, ("BOT_IDENTITY", "BOT_CAPABILITIES"))
                self.assertEqual((reply.legacy, text), (legacy, legacy.response))
                self.assertEqual(result.state.version.revision, 0)

    def test_feedback_v3_exporter_structure_and_invalid_payloads(self):
        raw = "มุกนี้ขำดี"
        reply, result, text = publish(conversation.new_conversation(session_id="feedback"), raw, 1)
        self.assertEqual(result.status, "PUBLISHED")
        fields = contextual_summary(reply)
        record = dict(kind="contextual", raw_input=raw, actual_response=text,
                      rule_id=reply.rule_id, feedback_category="correct", user_intended_meaning=None,
                      user_comment=None, **fields)
        digest = "1" * 64
        saved = loads(dumps(build_feedback_report((record,), source_sha256=digest)))
        schema = loads((Path(__file__).resolve().parents[1] / "docs/feedback-schema-v3.json").read_text())
        self.assertEqual(saved["schema_version"], schema["properties"]["schema_version"]["const"])
        self.assertEqual(set(saved["turns"][0]), set(schema["$defs"]["contextual"]["required"]))
        self.assertEqual(saved["turns"][0]["frame_predicates"], ["HUMOR_EVALUATION"])
        for patch in (
            {"kind": "new"}, {"publication_status": "UNCONFIRMED"}, {"uses_prior_context": 0},
            {"dialogue_acts": ["SHARE", "SHARE"]}, {"sequence": 2}, {"context_reason": "MISSING_TARGET"},
            {"evidence_spans": [{"space": "RAW", "start": False, "end": 4}]},
        ):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                build_feedback_report((record | patch,), source_sha256=digest)
        missing = record.copy()
        del missing["frame_predicates"]
        with self.assertRaises(ValueError):
            build_feedback_report((missing,), source_sha256=digest)
