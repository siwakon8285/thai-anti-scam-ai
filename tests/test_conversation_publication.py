"""Additional integration checks for finalization and opted-in Feedback v3."""

from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import run_chat
from terminal_feedback import build_feedback_report
from thai_ai import conversation, session


ROOT = Path(__file__).resolve().parents[1]
WORK = "ผมทำงานอยู่ อยากเล่าให้ฟัง"


class PublicationRecoveryTests(unittest.TestCase):
    def test_failed_finalization_after_write_preserves_commit_without_publication(self):
        state = conversation.new_conversation(session_id="sample")
        key = conversation.TurnKey("sample", 0, 1)
        proposal = conversation.prepare_turn("ผมชื่อเมฆครับ", state, key=key)
        accepted = conversation.accept_turn(state, proposal, key=key)
        sink = StringIO()

        with patch.object(conversation, "publish", side_effect=ValueError("synthetic finalization fault")) as publish:
            result = conversation.deliver_reply(accepted.state, accepted.ticket, write=sink.write, flush=sink.flush)
        publish.assert_called_once()
        self.assertEqual(sink.getvalue(), accepted.ticket.reply.text)
        self.assertEqual(result.status, "PUBLICATION_UNCONFIRMED")
        self.assertEqual(result.state.name_state, accepted.state.name_state)
        self.assertEqual(result.state.version.revision, 1)
        self.assertIsNone(result.state.pending_ticket)
        self.assertIsNone(result.state.dialogue.pending)
        self.assertEqual(result.state.dialogue.recent_variants, ())
        receipt = conversation.PublicationReceipt(accepted.ticket.id, "PUBLISHED")
        self.assertEqual(conversation.record_publication(result.state, receipt).status, "STALE_RECEIPT")

    def test_changed_question_cannot_pass_acceptance(self):
        state = conversation.new_conversation(session_id="sample")
        key = conversation.TurnKey("sample", 0, 1)
        candidate = conversation.prepare_turn(WORK, state, key=key)
        question = replace(candidate.reply.question, predicate="REST")
        altered = replace(candidate, reply=replace(candidate.reply, question=question))
        with self.assertRaisesRegex(session.SessionProcessingError, "^session_processing_failed$"):
            conversation.accept_turn(state, altered, key=key)
        self.assertIsNone(state.pending_ticket)
        self.assertIsNone(state.dialogue.pending)

    def test_same_label_mentions_remain_ambiguous(self):
        state = conversation.new_conversation(session_id="sample")
        key = conversation.TurnKey("sample", 0, 1)
        candidate = conversation.prepare_turn("ผมวางแก้วสีฟ้ากับแก้วสีเขียวไว้", state, key=key)
        accepted = conversation.accept_turn(state, candidate, key=key)
        receipt = conversation.PublicationReceipt(accepted.ticket.id, "PUBLISHED")
        state = conversation.record_publication(accepted.state, receipt).state
        key = conversation.TurnKey("sample", 0, 2)
        reply = conversation.prepare_turn("อันนั้นสีอะไร", state, key=key).reply
        self.assertEqual(reply.resolution.status, "AMBIGUOUS")
        self.assertEqual(reply.question.shape, "CHOICE")
        self.assertIn("ชิ้นที่ 1", reply.text)
        self.assertIn("ชิ้นที่ 2", reply.text)

    def test_answer_target_uses_accepted_origin_even_at_large_attempt(self):
        state = conversation.new_conversation(session_id="sample")
        key = conversation.TurnKey("sample", 0, 10**62)
        candidate = conversation.prepare_turn(WORK, state, key=key)
        accepted = conversation.accept_turn(state, candidate, key=key)
        receipt = conversation.PublicationReceipt(accepted.ticket.id, "PUBLISHED")
        state = conversation.record_publication(accepted.state, receipt).state
        answer = conversation.TurnKey("sample", 0, key.attempt + 1)
        result = conversation.prepare_turn("ยังเลย", state, key=answer).reply
        self.assertEqual(result.resolution.antecedent_turn_id, key.turn_id)
        self.assertEqual(result.resolution.value, "NOT_YET")


class TerminalFeedbackV3Tests(unittest.TestCase):
    def test_preview_matches_written_v3_for_contextual_and_mixed_selections(self):
        for selection, kinds in (("1", ["contextual"]), ("1,3,4", ["contextual", "session", "legacy"])):
            with self.subTest(selection=selection), TemporaryDirectory(dir=ROOT) as temporary:
                directory = Path(temporary)
                console = Mock()
                console.output.get_size.return_value.columns = 80
                notes = ("1", "", "") * len(kinds)
                console.prompt.side_effect = [
                    "สวัสดีครับ", "ผมชื่อเมฆครับ", WORK, "ยังเลย",
                    "/report", selection, *notes, "Y", "/reset", "/report", "/exit",
                ]
                output = StringIO()
                with redirect_stdout(output):
                    status = run_chat.chat(console, lambda text, style="", end="\n": print(text, end=end),
                                           feedback_directory=directory)
                self.assertEqual(status, 0)
                file, = directory.glob("report-*.json")
                contents = file.read_text(encoding="utf-8")
                preview = output.getvalue().split("ก่อนยืนยัน\n", 1)[1].split("\nยินยอม", 1)[0]
                self.assertEqual(contents, preview)
                report = json.loads(contents)
                self.assertEqual(report["schema_version"], 3)
                self.assertEqual([turn["kind"] for turn in report["turns"]], kinds)
                record = report["turns"][0]
                self.assertNotIn("actual_intent", record)
                self.assertTrue(record["uses_prior_context"])
                self.assertEqual(record["publication_status"], "PUBLISHED")
                self.assertNotIn("sequence", record)
                self.assertNotIn("turn_id", record)
                self.assertNotIn("session_id", record)
                for span in record["evidence_spans"]:
                    self.assertLess(span["start"], span["end"])
                    self.assertLessEqual(span["end"], len(record["raw_input"]))
                self.assertIn("ยังไม่มีข้อความสำหรับรายงาน", output.getvalue())

    def test_feedback_rejects_untrusted_coordinates(self):
        record = {
            "kind": "contextual", "raw_input": "ยัง", "actual_response": "เข้าใจครับ", "rule_id": "act.short_answer",
            "feedback_category": "correct", "user_intended_meaning": None, "user_comment": None,
            "dialogue_acts": ["ANSWER"], "frame_predicates": ["ACTIVITY_STATUS"], "strategy": "SOCIAL_ACK",
            "context_status": "RESOLVED", "context_reason": "CONTEXT_MATCH", "uses_prior_context": True,
            "evidence_spans": [{"space": "RAW", "start": 0, "end": 4}],
            "name_outcome": "KEEP", "publication_status": "PUBLISHED",
        }
        with self.assertRaisesRegex(ValueError, "^invalid_feedback_span$"):
            build_feedback_report((record,), source_sha256="a" * 64)
