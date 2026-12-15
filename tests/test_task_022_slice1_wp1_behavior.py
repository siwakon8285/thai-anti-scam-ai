"""WP1-A. Admission probes measure gaps at submit, not an activated live mode."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
from io import StringIO
import unittest
from unittest.mock import patch

from experiments.thai_pilot import context_from_turn
from experiments.thai_pilot import experimental_context as pilot
from experiments.thai_pilot import structured_memory as memory
from scripts.experiments import owner_human_evaluation_r2 as runner
from thai_ai import conversation as cv


DOG = "วันนี้ผมได้ลูกหมามา"
DESCRIPTION = "น่ารักมาก"
SHIFT = "วันนี้ฉันเหนื่อยมาก"
SET = "จำไว้ว่า ดิฉันมีสมุด 7 เล่ม"
READ = "ดิฉันมีสมุดกี่เล่ม?"
P = "PUBLISHED"
U = "PUBLICATION_UNCONFIRMED"


@contextmanager
def observe():
    """Count actual calls. Preserve arguments, callback results and exceptions."""
    with ExitStack() as stack:
        def spy(module, name):
            return stack.enter_context(patch.object(module, name, wraps=getattr(module, name)))

        accept = spy(cv, "accept_turn")
        close = spy(cv, "_finalize")
        commit = spy(memory, "commit")
        deliver = cv.deliver_reply
        io = []

        def send(state, ticket, *, write, flush):
            def put(text):
                io.append("write")
                return write(text)

            def finish():
                io.append("flush")
                return flush()

            return deliver(state, ticket, write=put, flush=finish)

        delivery = stack.enter_context(patch.object(cv, "deliver_reply", wraps=send))

        def counts():
            return (accept.call_count, delivery.call_count, io.count("write"),
                    io.count("flush"), close.call_count, commit.call_count)

        yield counts


class InvocationTests(unittest.TestCase):
    def test_sequential(self):
        app = runner.Evaluation("B")
        with observe() as counts:
            rows = [app.submit(text) for text in (DOG, DESCRIPTION)]
            self.assertEqual(counts(), (2, 2, 2, 2, 2, 0))
        self.assertEqual([(r["CASE"], r["TURN"], r["PUBLICATION"]) for r in rows],
                         [(1, 1, P), (2, 2, P)])
        self.assertEqual((rows[1]["CONTEXT"], rows[1]["PLAN"]), ("t1", "ACKNOWLEDGE_DESCRIPTION"))

    def check_overlap(self, pool=None):
        app = runner.Evaluation("B")
        diagnostic = runner._pilot_result
        samples = []

        def project(row, analysis):
            if row["TURN"] == 1:
                base = app._state
                before = (app._turn, len(app.rows), *counts())
                if pool is None:
                    app.submit(DESCRIPTION)
                else:
                    pool.submit(app.submit, DESCRIPTION).result(timeout=5)
                after = (app._turn, len(app.rows), *counts())
                samples.append((before, after, app._state is base))
            return diagnostic(row, analysis)

        with observe() as counts, patch.object(runner, "_pilot_result", project):
            first = app.submit(DOG)
        self.assertNotEqual(first["STATUS"], "EXCEPTION", first["ERROR"])
        self.assertEqual(first["PUBLICATION"], P)
        self.assertEqual(len(samples), 1)
        before, after, unchanged = samples[0]
        self.assertEqual(before, (1, 0, 1, 1, 1, 1, 1, 0))
        cases = [r["CASE"] for r in app.rows]
        self.assertEqual((after, unchanged, cases), (before, True, [1]),
                         "attempt rows accept deliver write flush finalize commit / same state / cases")

    def test_reentrant_diagnostic(self):
        self.check_overlap()

    def test_concurrent_diagnostic(self):
        with ThreadPoolExecutor(max_workers=1) as pool:
            self.check_overlap(pool)

    def test_fault_after_assignment(self):
        for short in (False, True):
            with self.subTest(short=short):
                app = runner.Evaluation("B")
                with observe() as counts, patch.object(runner, "_pilot_result",
                                                       side_effect=RuntimeError("diagnostic")):
                    row = app.submit("ผมชื่อเมฆ", fail_delivery=short)
                    self.assertEqual(counts(), (1, 1, 1, int(not short), 1, 0))
                self.assertEqual((row["STATUS"], row["PUBLICATION"]), ("EXCEPTION", U if short else P))
                self.assertIn("diagnostic", row["ERROR"])
                fact = app._state.conversation.name_state.name_fact
                self.assertEqual((fact.value, fact.provenance.turn_id), ("เมฆ", "t1"))
                self.assertIn("เมฆ", app.submit("ผมชื่ออะไร")["RESPONSE"])

    def test_proven_pre_accept_fault_legacy_gap(self):
        app = runner.Evaluation("B")
        self.assertEqual(app.submit(DOG)["PUBLICATION"], P)
        base = app._state
        with observe() as counts, patch.object(pilot, "_analyze_request", side_effect=RuntimeError("prep")):
            row = app.submit(SHIFT)
            self.assertEqual(counts(), (0,) * 6)
        self.assertEqual((row["TURN"], row["STATUS"]), (2, "EXCEPTION"))
        self.assertIn("prep", row["ERROR"])
        self.assertIs(app._state, base)
        self.assertEqual(base.prior.key.turn_id, "t1")
        next_row = app.submit(DESCRIPTION)
        self.assertEqual((next_row["TURN"], next_row["PLAN"], next_row["CONTEXT"]),
                         (3, "CLARIFY_DESCRIPTION", runner.EMPTY))
        self.assertEqual(app._state.conversation.content_index, 2)


class SnapshotTests(unittest.TestCase):
    def test_fresh_key_stale_base(self):
        state = cv.new_conversation(session_id="wp1")
        one, two = (cv.TurnKey("wp1", 0, n) for n in (1, 2))
        old = cv.prepare_turn(DOG, state, key=two)
        accepted = cv.accept_turn(state, cv.prepare_turn(SHIFT, state, key=one), key=one)
        sink = StringIO()
        current = cv.deliver_reply(accepted.state, accepted.ticket, write=sink.write, flush=sink.flush).state
        self.assertEqual(current.last_accepted_attempt, 1)
        with observe() as counts:
            stale = cv.accept_turn(current, old, key=two)
            self.assertEqual(stale.status, "STALE_TURN")
            self.assertIs(stale.state, current)
            self.assertIsNone(stale.ticket)
            self.assertEqual(counts(), (1, 0, 0, 0, 0, 0))
            for key in (one, cv.TurnKey("other", 0, 2), cv.TurnKey("wp1", 1, 2)):
                with self.subTest(key=key), self.assertRaisesRegex(ValueError, "^stale_turn$"):
                    cv.prepare_turn(DOG, current, key=key)
            fresh = cv.accept_turn(current, cv.prepare_turn(DOG, current, key=two), key=two)
            self.assertEqual(fresh.status, "ACCEPTED")
            self.assertIsNotNone(fresh.ticket)
            self.assertEqual(counts(), (2, 0, 0, 0, 0, 0))

    def test_single_pending_and_historical_branches(self):
        base = cv.new_conversation(session_id="wp1")
        one, two = (cv.TurnKey("wp1", 0, n) for n in (1, 2))
        a = cv.accept_turn(base, cv.prepare_turn("วันนี้เหนื่อย", base, key=one), key=one)
        with self.assertRaisesRegex(ValueError, "^publication_pending$"):
            cv.prepare_turn(DOG, a.state, key=two)
        sink = StringIO()
        failed = cv.deliver_reply(a.state, a.ticket, write=lambda _: 0, flush=self.fail)
        good = cv.deliver_reply(a.state, a.ticket, write=sink.write, flush=sink.flush)
        self.assertEqual((failed.status, good.status), (U, P))
        self.assertIsNone(context_from_turn(failed.state, key=two))
        self.assertIsNotNone(context_from_turn(good.state, key=two))
        self.assertIs(a.state.pending_ticket, a.ticket)


class PilotTests(unittest.TestCase):
    def step(self, base, text, *, short=False, attempt=None):
        sink = StringIO()
        key = None if attempt is None else cv.TurnKey("wp1", 0, attempt)
        with observe() as counts:
            turn = pilot.step(base, text, key=key, write=(lambda _: 0) if short else sink.write,
                              flush=sink.flush)
            self.assertEqual(counts(), (1, 1, 1, int(not short), 1, int(turn.memory_validation == "WRITE")))
        self.assertEqual(turn.publication, U if short else P)
        self.assertEqual(sink.getvalue(), "" if short else turn.text)
        self.assertIs(turn.state.scope, base.scope)
        n = attempt or base.conversation.last_accepted_attempt + 1
        self.assertEqual((turn.turn_id, turn.state.conversation.last_accepted_attempt), (f"t{n}", n))
        return turn

    def test_operation_before_status_alias(self):
        state = pilot.new_session("wp1")
        for text, op, validation, status in (
            (READ, "READ", "UNKNOWN", "UNKNOWN"),
            (SET, "SET", "WRITE", "WRITE"),
            (SET, "SET", "NO_CHANGE", "NO_CHANGE"),
            ("แก้จำนวนสมุดของฉันเป็น 9 เล่ม", "CORRECT", "WRITE", "WRITE"),
            ("แก้จำนวนสมุดของฉันเป็น 6 ตัว", "CORRECT", "INVALID_CLAIM", "NO_CHANGE"),
        ):
            with self.subTest(op=op, validation=validation):
                turn = self.step(state, text)
                self.assertEqual((turn.memory_proposal.op, turn.memory_validation, turn.memory_status),
                                 (op, validation, status))
                self.assertEqual(turn.memory_plan.basis[:2], (validation, op + ":QUANTITY"))
                self.assertEqual(turn.strategy, "MEMORY_READ" if op == "READ" else "MEMORY_UPDATE")
                if status != "WRITE":
                    self.assertIs(turn.state.memory, state.memory)
                state = turn.state
        old, = state.memory.superseded
        fact, = state.memory.facts
        self.assertEqual((old.value.amount, fact.value.amount, fact.prior_origin), (7, 9, old.origin))

    def test_confirm_preview_only(self):
        store = self.step(pilot.new_session("wp1"), SET).state.memory
        fact, = store.facts
        for mode, expected in (("ASSERTED", "NO_CHANGE"), ("CONFIRMED_REFERENCE", "WRITE")):
            with self.subTest(mode=mode), observe() as counts:
                command = memory.Command(cv.TurnKey("wp1", 0, 2), "CONFIRM", fact.key, fact.value,
                                         mode=mode, prior_revision=fact.revision)
                preview = memory.prepare(store, command).preview
                self.assertEqual(preview.status, expected)
                if expected == "WRITE":
                    self.assertEqual(preview.state.facts[0].epistemic, "CONFIRMED")
                self.assertIs(store.facts[0], fact)
                self.assertEqual(counts(), (0,) * 6)

    def test_ambiguous_read_and_independent_scope(self):
        first, second = pilot.new_session("wp1"), pilot.new_session("wp1")
        self.assertIsNot(first.scope, second.scope)
        one = self.step(first, "จำไว้ว่า สมุดของฉันสีเขียว")
        two = self.step(one.state, "จำไว้ว่า หนังสือของฉันสีม่วง")
        answer = self.step(two.state, "สีอะไร?")
        self.assertEqual((answer.memory_proposal.op, answer.memory_validation, answer.strategy),
                         ("READ", "AMBIGUOUS", "CLARIFY_MEMORY_REFERENT"))
        self.assertIs(answer.state.memory, two.state.memory)
        self.assertFalse(self.step(second, READ).state.memory.facts)

    def test_adjacent_description_variants(self):
        for raw, description, noun in ((DOG, DESCRIPTION, "ลูกหมา"),
                                       ("ผมได้ลูกหมามา 1ตัว", DESCRIPTION, "ลูกหมา"),
                                       ("วันนี้ผมได้ลูกแมวมา", "ขี้เล่นมาก", "ลูกแมว")):
            with self.subTest(raw=raw):
                event = self.step(pilot.new_session("wp1"), raw)
                prior = event.state.prior
                self.assertIs(prior.published_state, event.state.conversation)
                self.assertEqual((prior.key.turn_id, event.analysis.frames[0].object), ("t1", noun))
                reply = self.step(event.state, description)
                self.assertEqual((reply.strategy, reply.context_origin), ("ACKNOWLEDGE_DESCRIPTION", "t1"))
                self.assertEqual(reply.dialogue_link.interpretation, noun)
                self.assertIn(noun, reply.text)
                self.assertEqual(reply.state.conversation.content_index, 2)
                self.assertIs(reply.state.memory, event.state.memory)

    def test_description_barriers(self):
        for barrier in ("gap", "topic", "blank", "negative", "short"):
            with self.subTest(barrier=barrier):
                raw = "วันนี้ผมไม่ได้ลูกหมามา" if barrier == "negative" else DOG
                base = self.step(pilot.new_session("wp1"), raw, short=barrier == "short").state
                if barrier == "short":
                    self.assertIsNone(base.prior)
                if barrier in ("topic", "blank"):
                    base = self.step(base, SHIFT if barrier == "topic" else "   ").state
                reply = self.step(base, DESCRIPTION, attempt=3 if barrier == "gap" else None)
                self.assertIsNone(reply.context_origin)
                self.assertIsNone(reply.dialogue_link)
                self.assertEqual(reply.strategy, "CLARIFY_DESCRIPTION")
                self.assertEqual(reply.state.conversation.content_index, 3 if barrier == "topic" else 2)

    def test_choice_needs_question_and_adjacency(self):
        base = pilot.new_session("wp1")
        question = self.step(base, "เจอกันครับ").state
        answer = self.step(question, "บอกลาครับ")
        self.assertEqual((answer.context_origin, answer.strategy), ("t1", "CLOSE"))
        link = answer.dialogue_link
        self.assertEqual(link.question_id, question.conversation.dialogue.pending.id)
        self.assertTrue(link.source_spans and link.answer_spans)
        for state, attempt in ((question, 3), (self.step(question, SHIFT).state, 3),
                               (self.step(base, "เจอกันครับ", short=True).state, 2)):
            with self.subTest(attempt=attempt, index=state.conversation.content_index):
                other = self.step(state, "บอกลาครับ", attempt=attempt)
                self.assertIsNone(other.context_origin)
                self.assertIsNone(other.dialogue_link)

    def test_focus_licenses_intent_only_with_compatible_subject(self):
        base = pilot.new_session("wp1")
        library = self.step(base, "ฉันกำลังทำโครงการห้องสมุด").state
        ai = self.step(base, "ผมกำลังทำ AI ภาษาไทย").state
        focus = library.focus
        self.assertTrue(any((f.key, f.revision) == (focus.key, focus.revision) for f in library.memory.facts))
        for text in ("อยากให้หาเล่มง่าย", "อยากให้มันติดตั้งง่ายด้วย"):
            with self.subTest(text=text):
                turn = self.step(library, text)
                self.assertEqual((turn.memory_proposal.op, turn.memory_validation, turn.context_origin),
                                 ("SET", "WRITE", "t1"))
                fact, = (f for f in turn.state.memory.facts if f.key.predicate == "INTENT")
                self.assertEqual((fact.key.entity, fact.evidence.antecedent, fact.value.modality),
                                 (focus.key.entity, focus.turn, "DESIRED"))
        for state, text, attempt in ((ai, "อยากให้หาเล่มง่าย", 2), (library, "อยากให้มันติดตั้งง่ายด้วย", 3)):
            with self.subTest(attempt=attempt):
                other = self.step(state, text, attempt=attempt)
                self.assertIsNone(other.memory_proposal)
                self.assertIsNone(other.context_origin)
                self.assertIs(other.state.memory, state.memory)

    def test_word_order_and_omitted_actor(self):
        for raw, concept, actor, roles in (
            ("พรุ่งนี้ฉันจะไปเดินเล่นที่สวนกับแม่", "WALK", "SPEAKER", {"LOCATION": "สวน", "COMPANION": "แม่"}),
            ("ฉันพรุ่งนี้จะไปเดินเล่นกับแม่ที่สวน", "WALK", "SPEAKER", {"LOCATION": "สวน", "COMPANION": "แม่"}),
            ("พรุ่งนี้จะไปเที่ยวภูเขากับพี่คับ", "OUTING", None, {"DESTINATION": "ภูเขา", "COMPANION": "พี่"}),
        ):
            with self.subTest(raw=raw):
                turn = self.step(pilot.new_session("wp1"), raw)
                frame, = turn.analysis.frames
                self.assertEqual((frame.concept, frame.actor, frame.time, frame.modality),
                                 (concept, actor, "FUTURE", "INTENDED"))
                self.assertEqual({a.role: a.label for a in frame.event.attachments}, roles)
                self.assertEqual(turn.strategy, "WELL_WISH")

    def test_scope_changes_are_not_paraphrases(self):
        for raw, scope in (("ผมไม่อยากไปเที่ยวทะเลกับเพื่อน", "MODAL"),
                           ("ผมอยากไม่ไปเที่ยวทะเลกับเพื่อน", "PREDICATE")):
            with self.subTest(scope=scope):
                turn = self.step(pilot.new_session("wp1"), raw)
                frame, = turn.analysis.frames
                self.assertEqual((frame.polarity, frame.negates, frame.modality), ("NEGATIVE", scope, "DESIRED"))
                self.assertEqual(turn.strategy, "ACKNOWLEDGE_SCOPED")
        question = self.step(pilot.new_session("wp1"), "คุณอยากพักผ่อนไหม")
        self.assertEqual(question.analysis.frames[0].modality, "QUESTIONED")
