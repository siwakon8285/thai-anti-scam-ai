"""Test-first checks for the TASK-022-R2 public contract."""

from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
from importlib import import_module
from io import StringIO
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from thai_ai.session import SessionProcessingError

from tests.conversation_contract_oracle import (
    ASK_CAUSE, ASK_WORK, BLANK, DIALOGUES, GREETING, SET_NAME, WORK_REST, Step,
)
from tests.linguistic_oracle import context_fixture


ROOT = Path(__file__).resolve().parents[1]
CONVERSATION = "thai_ai.conversation"


def require_api(test):
    try:
        return import_module(CONVERSATION)
    except ModuleNotFoundError as error:
        if error.name != CONVERSATION:
            raise
        test.fail(f"MISSING_IMPLEMENTATION: {CONVERSATION}")


def feedback_example():
    source = (ROOT / "docs/v0.1-context-adapter-r2-contract.md").read_text(encoding="utf-8")
    return json.loads(re.search(r"```json\n(.*?)\n```", source, re.DOTALL)[1])


def assert_resolution(test, resolution, *, status=None, reason=None, value=None, parent=None):
    test.assertIsNotNone(resolution)
    if status is not None:
        test.assertEqual(resolution.status, status)
    if reason is not None:
        test.assertEqual(resolution.reason, reason)
    if value is not None:
        test.assertEqual(resolution.value, value)
    if parent is not None:
        turn_id, question = parent
        test.assertIsNotNone(question)
        test.assertEqual(resolution.status, "RESOLVED")
        test.assertEqual(resolution.antecedent_turn_id, turn_id)
        test.assertEqual(resolution.question_id, question.id)
        test.assertIn(question.target_id, resolution.target_ids)


def assert_question(test, actual, expected, *, turn_id):
    test.assertIsNotNone(actual)
    test.assertEqual((actual.shape, actual.role, actual.predicate), expected)
    test.assertEqual(actual.id, f"{turn_id}-q1")
    test.assertTrue(actual.target_id)
    test.assertTrue(actual.reason)
    if actual.shape == "CHOICE":
        test.assertGreaterEqual(len(set(actual.choice_ids)), 2)
    else:
        test.assertEqual(actual.choice_ids, ())


def assert_stale_receipt(test, result, state):
    test.assertEqual(result.status, "STALE_RECEIPT")
    test.assertEqual(result.state, state)


def assert_short_history(test, state, expected):
    test.assertIsInstance(state.dialogue.recent_variants, tuple)
    test.assertEqual(state.dialogue.recent_variants, expected[-3:])


def assert_report(test, actual, expected):
    test.assertEqual(actual, expected)
    for turn in actual["turns"]:
        if turn.get("kind") == "contextual":
            test.assertNotIn("actual_intent", turn)
            test.assertEqual(turn["publication_status"], "PUBLISHED")


class ConversationTests(unittest.TestCase):
    def start(self, api, session_id="demo"):
        current = api.new_conversation(session_id=session_id)
        self.assertEqual((current.version.sequence, current.content_index), (0, 0))
        self.assertIsNone(current.name_state.name_fact)
        self.assertIsNone(current.dialogue.pending)
        self.assertIsNone(current.pending_ticket)
        assert_short_history(self, current, ())
        return current

    def prepare(self, api, state, text, attempt):
        key = api.TurnKey(state.version.session_id, state.version.generation, attempt)
        proposal = api.prepare_turn(text, state, key=key)
        self.assertEqual(proposal.base, state.version)
        self.assertEqual(proposal.key, key)
        return key, proposal

    def accept(self, api, state, key, proposal):
        accepted = api.accept_turn(state, proposal, key=key)
        self.assertEqual(accepted.status, "ACCEPTED")
        self.assertEqual(accepted.ticket, accepted.state.pending_ticket)
        self.assertEqual(accepted.ticket.reply, proposal.reply)
        self.assertEqual(accepted.state.version.sequence, state.version.sequence + 1)
        self.assertEqual(accepted.state.last_accepted_attempt, key.attempt)
        self.assertEqual(accepted.ticket.id.turn_id, f"t{key.attempt}")
        return accepted

    def publish(self, api, accepted):
        events = []

        def write(text):
            events.append(("write", text))
            return len(text)

        def flush():
            events.append(("flush",))

        published = api.deliver_reply(accepted.state, accepted.ticket, write=write, flush=flush)
        self.assertEqual(events, [("write", accepted.ticket.reply.text), ("flush",)])
        self.assertEqual(published.status, "PUBLISHED")
        self.assertIsNone(published.state.pending_ticket)
        self.assertEqual(published.state.version.sequence, accepted.state.version.sequence + 1)
        self.assertEqual(published.state.name_state, accepted.state.name_state)
        return published.state

    def turn(self, api, state, text, attempt):
        key, proposal = self.prepare(api, state, text, attempt)
        accepted = self.accept(api, state, key, proposal)
        return self.publish(api, accepted), accepted.ticket.reply

    def check_reply(self, reply, expected, *, turn_id, prior_questions):
        for field, value in (("route", expected.route), ("text", expected.exact),
                             ("rule_id", expected.rule), ("name_status", expected.name_status),
                             ("strategy", expected.strategy)):
            if value is not None:
                self.assertEqual(getattr(reply, field), value)
        if expected.intent is not None:
            self.assertEqual(reply.legacy.intent, expected.intent)
            self.assertEqual(reply.legacy.response, expected.exact)
            self.assertEqual(reply.legacy.rule_id, expected.rule)
        if expected.no_question:
            self.assertIsNone(reply.question)
        if expected.question is not None:
            assert_question(self, reply.question, expected.question, turn_id=turn_id)
        if expected.resolution or expected.reason or expected.answers:
            parent = None if expected.answers is None else prior_questions[expected.answers - 1]
            assert_resolution(self, reply.resolution, status=expected.resolution,
                              reason=expected.reason, value=expected.value, parent=parent)
        if expected.acts or expected.predicate or expected.frame_scope:
            analysis = reply.analysis
            self.assertIsNotNone(analysis)
            selected = {item.id: item.interpretation for item in analysis.candidates if item.id in analysis.selected}
            self.assertEqual(set(selected), set(analysis.selected))
            acts = {act.function for reading in selected.values() for act in reading.acts}
            frames = tuple(frame for reading in selected.values() for frame in reading.frames)
            self.assertLessEqual(set(expected.acts), acts)
            if expected.predicate:
                self.assertIn(expected.predicate, {frame.predicate for frame in frames})
            if expected.frame_scope:
                scope = {(frame.predicate, frame.mode, frame.polarity, frame.source) for frame in frames}
                self.assertIn(expected.frame_scope, scope)
        for phrase in expected.includes:
            self.assertIn(phrase, reply.text)
        for phrase in expected.excludes:
            self.assertNotIn(phrase, reply.text)

    def test_end_to_end_conversations_from_empty_state(self):
        for case, steps in DIALOGUES:
            with self.subTest(case=case):
                api = require_api(self)
                state = self.start(api)
                history = ()
                published_questions = []
                for attempt, expected in enumerate(steps, 1):
                    before = state
                    state, reply = self.turn(api, state, expected.text, attempt)
                    turn_id = f"t{attempt}"
                    self.check_reply(reply, expected, turn_id=turn_id, prior_questions=published_questions)
                    if reply.question is not None:
                        self.assertEqual(state.dialogue.pending, reply.question)
                    published_questions.append((turn_id, reply.question))
                    if expected.name_status in ("SET", "CORRECTED"):
                        self.assertEqual(reply.name_outcome, "WRITE")
                        self.assertEqual(state.version.revision, before.version.revision + 1)
                        fact = state.name_state.name_fact
                        self.assertEqual(fact.value, "เมฆ" if expected.name_status == "SET" else "ฟ้า")
                        self.assertEqual(fact.provenance.turn_id, turn_id)
                        self.assertEqual(expected.text[slice(*fact.provenance.span)], fact.value)
                    else:
                        self.assertEqual(reply.name_outcome, "KEEP")
                        self.assertEqual(before.name_state, state.name_state)
                    variant = reply.variant_id if reply.route == "CONTEXTUAL" else "__non_planner__"
                    self.assertIsInstance(variant, str)
                    history = (*history[-2:], variant)
                    assert_short_history(self, state, history)
                    if expected.answers and expected.no_question:
                        self.assertIsNone(state.dialogue.pending)

    def test_read_only_turn_order_and_replay(self):
        for case in ("different key", "before finalize", "after finalize", "reused attempt"):
            with self.subTest(case=case):
                api = require_api(self)
                initial = self.start(api)
                key, first = self.prepare(api, initial, GREETING.text, 1)
                second_key, second = self.prepare(api, initial, GREETING.text, 2)
                accepted = self.accept(api, initial, key, first)
                self.assertEqual(accepted.state.name_state, initial.name_state)
                final = self.publish(api, accepted)
                self.assertEqual(final.name_state, initial.name_state)
                if case == "reused attempt":
                    with self.assertRaisesRegex(ValueError, "^stale_turn$"):
                        api.prepare_turn(GREETING.text, final, key=key)
                    continue
                attempts = {
                    "different key": (initial, first, second_key),
                    "before finalize": (accepted.state, second, second_key),
                    "after finalize": (final, second, second_key),
                }
                current, proposal, active_key = attempts[case]
                stale = api.accept_turn(current, proposal, key=active_key)
                self.assertEqual((stale.status, stale.state, stale.ticket), ("STALE_TURN", current, None))

    def test_receipt_identity_and_lifecycle(self):
        wrong_fields = {
            "session_id": "other", "generation": 1, "turn_id": "t99", "sequence": 99, "reply_digest": "0" * 64,
        }
        for case in (*wrong_fields, "duplicate", "late", "reset", "closed"):
            with self.subTest(case=case):
                api = require_api(self)
                initial = self.start(api)
                key, proposal = self.prepare(api, initial, ASK_WORK.text, 1)
                accepted = self.accept(api, initial, key, proposal)
                ticket_id = accepted.ticket.id
                state = accepted.state
                if case in wrong_fields:
                    ticket_id = replace(ticket_id, **{case: wrong_fields[case]})
                elif case == "reset":
                    state = api.reset_conversation(state)
                elif case == "closed":
                    state = api.close_conversation(state)
                else:
                    state = self.publish(api, accepted)
                    if case == "late":
                        next_key, next_proposal = self.prepare(api, state, GREETING.text, 2)
                        state = self.accept(api, state, next_key, next_proposal).state
                receipt = api.PublicationReceipt(ticket_id, "PUBLISHED")
                assert_stale_receipt(self, api.record_publication(state, receipt), state)

    def test_pending_requires_publication_and_binds_reply(self):
        for scenario in ("publish", "changed text", "changed question"):
            with self.subTest(scenario=scenario):
                api = require_api(self)
                initial = self.start(api)
                key, proposal = self.prepare(api, initial, ASK_WORK.text, 1)
                assert_question(self, proposal.reply.question, ASK_WORK.question, turn_id="t1")
                accepted = self.accept(api, initial, key, proposal)
                self.assertIsNone(accepted.state.dialogue.pending)
                with self.assertRaisesRegex(ValueError, "^publication_pending$"):
                    api.prepare_turn("ยังเลย", accepted.state, key=api.TurnKey("demo", 0, 2))
                question = proposal.reply.question
                if scenario == "publish":
                    wire = [question.id, question.shape, question.role, question.predicate,
                            question.target_id, question.topic_id, list(question.choice_ids), question.reason]
                    payload = [proposal.reply.route, proposal.reply.text, proposal.reply.rule_id,
                               proposal.reply.variant_id, wire]
                    digest = sha256(json.dumps(payload, ensure_ascii=False, separators=(",", ":"),
                                               allow_nan=False).encode()).hexdigest()
                    self.assertEqual(accepted.ticket.id.reply_digest, digest)
                    published = self.publish(api, accepted)
                    self.assertEqual(published.dialogue.pending, question)
                    continue
                changes = {"text": "ได้กินข้าวหรือยังครับ"} if scenario == "changed text" else {
                    "question": replace(question, predicate="EAT_MEAL"),
                }
                wrong_ticket = replace(accepted.ticket, reply=replace(accepted.ticket.reply, **changes))
                result = api.deliver_reply(accepted.state, wrong_ticket,
                                           write=self.unexpected_output, flush=self.unexpected_output)
                assert_stale_receipt(self, result, accepted.state)

    def unexpected_output(self, *_):
        self.fail("a stale ticket attempted sink I/O")

    def test_sink_failure_after_commit_retains_name_without_retry(self):
        for stage in ("write", "short", "flush"):
            with self.subTest(stage=stage):
                api = require_api(self)
                initial = self.start(api)
                key, proposal = self.prepare(api, initial, SET_NAME.text, 1)
                accepted = self.accept(api, initial, key, proposal)
                calls = []

                def write(text):
                    calls.append("write")
                    if stage == "write":
                        raise OSError("synthetic write failure")
                    return len(text) - (stage == "short")

                def flush():
                    calls.append("flush")
                    raise OSError("synthetic flush failure")

                result = api.deliver_reply(accepted.state, accepted.ticket, write=write, flush=flush)
                self.assertEqual(calls, ["write", "flush"] if stage == "flush" else ["write"])
                self.assertEqual(result.status, "PUBLICATION_UNCONFIRMED")
                self.assertEqual(result.state.name_state, accepted.state.name_state)
                self.assertEqual(result.state.name_state.name_fact.value, "เมฆ")
                self.assertEqual((result.state.version.revision, result.state.version.sequence), (1, 2))
                self.assertIsNone(result.state.pending_ticket)
                self.assertIsNone(result.state.dialogue.pending)
                assert_short_history(self, result.state, ())
                late = api.PublicationReceipt(accepted.ticket.id, "PUBLISHED")
                assert_stale_receipt(self, api.record_publication(result.state, late), result.state)

    def test_failed_publication_invalidates_old_context(self):
        for kind in ("content", "non-content"):
            with self.subTest(kind=kind):
                api = require_api(self)
                state, _ = self.turn(api, self.start(api), ASK_CAUSE.text, 1)
                self.assertIsNotNone(state.dialogue.pending)
                key, proposal = self.prepare(api, state, WORK_REST.text if kind == "content" else BLANK.text, 2)
                accepted = self.accept(api, state, key, proposal)
                receipt = api.PublicationReceipt(accepted.ticket.id, "PUBLICATION_UNCONFIRMED")
                failed = api.record_publication(accepted.state, receipt)
                self.assertEqual(failed.status, "PUBLICATION_UNCONFIRMED")
                self.assertEqual(failed.state.content_index, 2 if kind == "content" else 1)
                self.assertIsNone(failed.state.dialogue.pending)
                assert_short_history(self, failed.state, state.dialogue.recent_variants)
                next_key = api.TurnKey("demo", 0, 3)
                projected = api.project_context(failed.state, key=next_key)
                self.assertIsNone(projected.pending_question)
                if kind == "non-content":
                    self.assertIsNone(projected.topic)
                    self.assertEqual(projected.referents, ())
                retry = api.prepare_turn("ยังเลย", failed.state, key=next_key)
                assert_resolution(self, retry.reply.resolution, status="UNRESOLVED")

    def test_reset_close_and_session_isolation(self):
        for boundary in ("reset", "close", "another session"):
            with self.subTest(boundary=boundary):
                api = require_api(self)
                current, _ = self.turn(api, self.start(api), SET_NAME.text, 1)
                key, proposal = self.prepare(api, current, ASK_WORK.text, 2)
                accepted = self.accept(api, current, key, proposal)
                if boundary == "reset":
                    current = api.reset_conversation(accepted.state)
                    self.assertEqual((current.version.generation, current.version.revision,
                                      current.version.sequence, current.content_index), (1, 0, 0, 0))
                    self.assertEqual(current.last_accepted_attempt, 2)
                    self.assertIsNone(current.name_state.name_fact)
                    self.assertIsNone(current.dialogue.pending)
                    assert_short_history(self, current, ())
                elif boundary == "close":
                    current = api.close_conversation(accepted.state)
                    self.assertEqual(api.close_conversation(current), current)
                    with self.assertRaisesRegex(ValueError, "^conversation_closed$"):
                        api.prepare_turn("ใช่", current, key=api.TurnKey("demo", 0, 3))
                    with self.assertRaisesRegex(ValueError, "^conversation_closed$"):
                        api.reset_conversation(current)
                else:
                    current = self.start(api, session_id="other")
                stale = api.accept_turn(current, proposal, key=key)
                self.assertEqual((stale.status, stale.state, stale.ticket), ("STALE_TURN", current, None))
                receipt = api.PublicationReceipt(accepted.ticket.id, "PUBLISHED")
                assert_stale_receipt(self, api.record_publication(current, receipt), current)

    def test_content_indices_and_reference_renewal(self):
        for reaffirm in (False, True):
            with self.subTest(reaffirm=reaffirm):
                api = require_api(self)
                first, _ = self.turn(api, self.start(api), "ผมวางกล่องสีฟ้าไว้", 1)
                original = api.project_context(first, key=api.TurnKey("demo", 0, 2))
                self.assertEqual(len(original.referents), 1)
                second, _ = self.turn(api, first, "กล่องยังอยู่ตรงนี้และเป็นสีฟ้า" if reaffirm else "กล่องยังอยู่ตรงนี้", 2)
                renewed = api.project_context(second, key=api.TurnKey("demo", 0, 3))
                self.assertEqual(renewed.referents[0].id, original.referents[0].id)
                self.assertEqual((original.referents[0].origin.turn_id, renewed.referents[0].origin.turn_id), ("t1", "t2"))
                color_facts = [fact for fact in renewed.facts if fact.predicate == "COLOR"]
                self.assertEqual(bool(color_facts), reaffirm)
                self.assertTrue(all(fact.origin.turn_id == "t2" for fact in color_facts))

    def test_name_guards_preserve_fact_and_provenance(self):
        blocked = (
            ("ผมชื่อฟ้าค้าบ", "CLARIFY"), ("สมมติว่าผมชื่อฟ้า", None), ("ผมไม่ได้ชื่อฟ้า", None),
            ('"ผมชื่อฟ้า"', None), ('ผมชื่อ"ฟ้า', "CLARIFY"),
        )
        for text, name_status in blocked:
            with self.subTest(text=text):
                api = require_api(self)
                state, _ = self.turn(api, self.start(api), SET_NAME.text, 1)
                final, reply = self.turn(api, state, text, 2)
                self.assertEqual(final.name_state, state.name_state)
                self.assertEqual(reply.name_outcome, "KEEP")
                self.assertIsNone(final.dialogue.pending)
                if name_status:
                    self.assertEqual((reply.route, reply.name_status), ("NAME", name_status))

    def test_determinism_immutability_and_response_window(self):
        for mode in ("determinism", "window"):
            with self.subTest(mode=mode):
                api = require_api(self)
                initial = self.start(api)

                def replay():
                    state = initial
                    replies = []
                    for attempt, text in enumerate(("โอเค", "โอเค", GREETING.text, "โอเค", "โอเค"), 1):
                        state, reply = self.turn(api, state, text, attempt)
                        replies.append(reply)
                    return state, replies

                state, replies = replay()
                if mode == "determinism":
                    self.assertEqual(replay(), (state, replies))
                    with self.assertRaises((FrozenInstanceError, AttributeError)):
                        state.version.sequence = 0
                    with self.assertRaises((FrozenInstanceError, AttributeError)):
                        state.dialogue.recent_variants = ()
                else:
                    for reply in (replies[0], replies[1], replies[3], replies[4]):
                        self.assertEqual((reply.route, reply.strategy), ("CONTEXTUAL", "SOCIAL_ACK"))
                    self.assertNotEqual(replies[0].variant_id, replies[1].variant_id)
                    assert_short_history(self, state, ("__non_planner__", replies[3].variant_id, replies[4].variant_id))
                    assert_short_history(self, api.reset_conversation(state), ())

    def test_invalid_input_does_not_consume_a_question(self):
        for raw in ("ก\x1b", None):
            with self.subTest(raw=raw):
                api = require_api(self)
                original, asked = self.turn(api, self.start(api), ASK_WORK.text, 1)
                invalid_key = api.TurnKey("demo", 0, 2)
                with self.assertRaises(TypeError if raw is None else ValueError):
                    api.prepare_turn(raw, original, key=invalid_key)
                self.assertEqual(original.last_accepted_attempt, 1)
                self.assertEqual(original.dialogue.pending, asked.question)
                final, answer = self.turn(api, original, "ยังเลย", 3)
                assert_resolution(self, answer.resolution, value="NOT_YET", parent=("t1", asked.question))
                self.assertIsNone(final.dialogue.pending)
                self.assertEqual(final.content_index, 2)

    def test_processing_faults_preserve_unconsumed_context(self):
        for seam in ("_analyze_turn", "_plan_turn", "_validate_proposal"):
            with self.subTest(seam=seam):
                api = require_api(self)
                original, asked = self.turn(api, self.start(api), ASK_WORK.text, 1)
                key = api.TurnKey("demo", 0, 2)
                fault = RuntimeError("synthetic internal detail")
                if seam == "_validate_proposal":
                    proposal = api.prepare_turn("ยังเลย", original, key=key)
                with patch.object(api, seam, side_effect=fault) as injected:
                    with self.assertRaisesRegex(SessionProcessingError, "^session_processing_failed$") as error:
                        if seam == "_validate_proposal":
                            api.accept_turn(original, proposal, key=key)
                        else:
                            api.prepare_turn("ยังเลย", original, key=key)
                    injected.assert_called_once()
                self.assertIsNone(error.exception.__cause__)
                self.assertEqual(original.dialogue.pending, asked.question)
                self.assertEqual(original.last_accepted_attempt, 1)
                self.assertIsNone(original.pending_ticket)
                final, reply = self.turn(api, original, "ยังเลย", 3)
                assert_resolution(self, reply.resolution, value="NOT_YET", parent=("t1", asked.question))
                self.assertIsNone(final.dialogue.pending)

    def test_analysis_and_planning_run_once_only_on_eligible_route(self):
        cases = ((ASK_WORK.text, "CONTEXTUAL", 1), (GREETING.text, "LEGACY", 0),
                 ("ผมชื่อฟ้าค้าบ", "NAME", 0))
        for text, route, calls in cases:
            with self.subTest(route=route):
                api = require_api(self)
                initial, _ = self.turn(api, self.start(api), SET_NAME.text, 1)
                with (
                    patch.object(api, "_analyze_turn", wraps=api._analyze_turn) as analyze,
                    patch.object(api, "_plan_turn", wraps=api._plan_turn) as plan,
                ):
                    final, reply = self.turn(api, initial, text, 2)
                self.assertEqual(reply.route, route)
                self.assertEqual((analyze.call_count, plan.call_count), (calls, calls))
                self.assertEqual(final.name_state, initial.name_state)

    def test_feedback_wire_builder(self):
        example = feedback_example()
        cases = ("legacy", "mixed v2", "session", "mixed v3", "unconfirmed", "private field")
        for case in cases:
            with self.subTest(case=case):
                module = import_module("terminal_feedback")
                if not hasattr(module, "build_feedback_report"):
                    self.fail("MISSING_IMPLEMENTATION: terminal_feedback.build_feedback_report")
                history = example["turns"]
                report_hash = example["engine"]["source_sha256"]
                if case in ("unconfirmed", "private field"):
                    change = {"publication_status": "PUBLICATION_UNCONFIRMED"} if case == "unconfirmed" else {
                        "turn_id": "t2",
                    }
                    with self.assertRaises(ValueError):
                        module.build_feedback_report(({**history[2], **change},), source_sha256=report_hash)
                    continue
                if case == "legacy":
                    expected_turns = [{k: v for k, v in history[0].items() if k != "kind"}]
                    turns, version = history[:1], 1
                elif case == "session":
                    turns = expected_turns = history[1:2]
                    version = 2
                elif case == "mixed v2":
                    turns = expected_turns = history[:2]
                    version = 2
                else:
                    turns = expected_turns = history
                    version = 3
                expected = deepcopy({**example, "schema_version": version, "turns": expected_turns})
                submitted = deepcopy(turns)
                actual = module.build_feedback_report(tuple(turns), source_sha256=report_hash)
                self.assertEqual(turns, submitted)
                assert_report(self, actual, expected)


class TerminalDefaultTests(unittest.TestCase):
    def test_context_preview_cancel_reset_and_reply_flush_failure(self):
        import run_chat

        class FailingFlush(StringIO):
            def flush(self):
                if "thai-anti-scam-ai: " in self.getvalue():
                    raise OSError("synthetic terminal flush failure")
                return super().flush()

        for case in ("preview and reset", "flush failure"):
            with self.subTest(case=case), TemporaryDirectory(dir=ROOT) as directory:
                require_api(self)
                reports = Path(directory) / "reports"
                console = Mock()
                console.output.get_size.return_value.columns = 100
                if case == "preview and reset":
                    console.prompt.side_effect = [
                        ASK_WORK.text, "ยังเลย", "/report", "", "1", "", "", "n", "/reset", "/report", "/exit",
                    ]
                    output = StringIO()
                else:
                    console.prompt.side_effect = [ASK_WORK.text, "ยังเลย", "/exit"]
                    output = FailingFlush()

                def display(text, _style="", *, end="\n"):
                    print(text, end=end)

                with redirect_stdout(output), redirect_stderr(output):
                    status = run_chat.chat(console, display, feedback_directory=reports)
                self.assertFalse(reports.exists())
                if case == "preview and reset":
                    self.assertEqual(status, 0)
                    text = output.getvalue()
                    self.assertRegex(text, r'"schema_version":\s*3')
                    self.assertRegex(text, r'"kind":\s*"contextual"')
                    self.assertIn("ยกเลิกการส่งออก", text)
                    self.assertIn("ยังไม่มีข้อความสำหรับรายงาน", text)
                else:
                    self.assertEqual(status, 1)
                    self.assertEqual(console.prompt.call_count, 1)


class IndependentContractChecks(unittest.TestCase):
    def test_oracle_documents_all_r1_dialogue_groups(self):
        self.assertEqual({case.split()[0] for case, _ in DIALOGUES if case.startswith("D")},
                         {f"D{index:02}" for index in range(1, 20)})
        self.assertEqual(len({case for case, _ in DIALOGUES}), len(DIALOGUES))
        for case, steps in DIALOGUES:
            with self.subTest(case=case):
                for index, step in enumerate(steps):
                    self.assertIsInstance(step, Step)
                    self.assertFalse(step.question and step.no_question)
                    if step.answers:
                        self.assertLessEqual(step.answers, index)
                        self.assertIsNotNone(steps[step.answers - 1].question)

    def test_synthetic_context_uses_existing_standalone_boundary(self):
        # Existing standalone API intentionally accepts typed fixtures. This is not an E2E publication test.
        analyzer = import_module("thai_ai.linguistic_analyzer")
        cases = (("ONE", "RESOLVED", "CONTEXT_MATCH"),
                 ("TWO", "AMBIGUOUS", "MULTIPLE_TARGETS"),
                 ("EXPIRED", "UNRESOLVED", "CONTEXT_EXPIRED"),
                 ("SWITCHED", "UNRESOLVED", "TOPIC_CHANGED"))
        for fixture, status, reason in cases:
            with self.subTest(fixture=fixture):
                result = analyzer.analyze("อันนั้นสีอะไร", context=context_fixture(analyzer, fixture))
                reading = next(c.interpretation for c in result.candidates if c.id in result.selected)
                frame = next(frame for frame in reading.frames if frame.predicate == "COLOR")
                binding = next(arg.value for arg in frame.arguments if arg.role == "THEME")
                assert_resolution(self, binding, status=status, reason=reason)
        for fixture in ("FOREIGN", "OLD_GENERATION"):
            with self.subTest(fixture=fixture):
                with self.assertRaises(analyzer.InvalidAnalysisContextError):
                    analyzer.analyze("อันนั้นสีอะไร", context=context_fixture(analyzer, fixture))

    def test_negative_controls_use_the_behavior_assertions(self):
        question = SimpleNamespace(id="t1-q1", shape="ACTIVITY_STATUS", role="COMPLETION", predicate="REST",
                                   target_id="rest1", reason="MISSING_STATUS", choice_ids=())
        answer = SimpleNamespace(status="RESOLVED", reason="CONTEXT_MATCH", value="NOT_YET",
                                 antecedent_turn_id="t1", question_id="t1-q1", target_ids=("rest1",))
        expected_question = ("ACTIVITY_STATUS", "COMPLETION", "REST")
        assert_question(self, question, expected_question, turn_id="t1")
        assert_resolution(self, answer, value="NOT_YET", parent=("t1", question))
        report = feedback_example()
        assert_report(self, report, feedback_example())
        wrong_report = {**report, "turns": [*report["turns"][:2], {**report["turns"][2], "actual_intent": "UNKNOWN"}]}
        bad_answer = {**vars(answer), "antecedent_turn_id": "t9"}
        controls = (
            ("wrong predicate", lambda: assert_question(
                self, SimpleNamespace(**{**vars(question), "predicate": "EAT_MEAL"}), expected_question, turn_id="t1")),
            ("wrong antecedent", lambda: assert_resolution(
                self, SimpleNamespace(**bad_answer), value="NOT_YET", parent=("t1", question))),
            ("wrong target", lambda: assert_resolution(
                self, SimpleNamespace(**{**vars(answer), "target_ids": ("work1",)}), parent=("t1", question))),
            ("stale mutation", lambda: assert_stale_receipt(
                self, SimpleNamespace(status="STALE_RECEIPT", state=("mutated",)), ())),
            ("fake intent", lambda: assert_report(self, wrong_report, report)),
            ("publication history", lambda: assert_short_history(
                self, SimpleNamespace(dialogue=SimpleNamespace(recent_variants=("unpublished",))), ())),
        )
        for label, check in controls:
            with self.subTest(control=label):
                with self.assertRaises(AssertionError):
                    check()
