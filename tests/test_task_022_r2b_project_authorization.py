"""Public Track B authorization contrasts for a project-directed desire."""

from io import StringIO
import json
import sys
import unittest

from experiments.thai_pilot import experimental_context as pilot
from scripts.experiments.owner_human_evaluation_r2 import Evaluation

DESIRE = "ผมอยากให้หมูกินเยอะๆ"
OUTING = "วันนี้ผมอยากไปเที่ยวทะเลกับเพื่อน"
LIBRARY = "ฉันกำลังทำโครงการห้องสมุด"
PROJECT_INTENT = "อยากให้มันติดตั้งง่ายด้วย"
EXPLICIT = "จำไว้ว่า เป้าหมายโครงการห้องสมุดคือเปิดวันเสาร์"
REPLAY = (
    ("fresh", ((DESIRE, True),)),
    ("active", ((LIBRARY, True), (DESIRE, True))),
    ("outing", ((LIBRARY, True), (OUTING, True))),
    ("explicit", ((EXPLICIT, True), ("แก้เป้าหมายโครงการห้องสมุดเป็นเปิดวันอาทิตย์", True))),
    ("continuation", ((LIBRARY, True), (PROJECT_INTENT, True), ("อยากให้หาเล่มง่าย", True))),
    ("failed", ((LIBRARY, True), (PROJECT_INTENT, False))),
    ("ambiguous_topic", ((EXPLICIT, True), ("อยากให้มันกินข้าว", True))),
)


def submit(state, text, *, delivered=True, key=None):
    sink = StringIO()
    turn = pilot.step(state, text, write=sink.write if delivered else lambda _: 0, flush=sink.flush, key=key)
    return turn, sink.getvalue()


class ProjectAuthorizationTests(unittest.TestCase):
    def reject(self, state, text, *, key=None):
        turn, delivered = submit(state, text, key=key)
        self.assertIsNone(turn.memory_proposal)
        self.assertIsNone(turn.memory_plan)
        self.assertIsNone(turn.context_origin)
        self.assertEqual(turn.memory_status, "NO_CHANGE")
        self.assertIs(turn.state.memory, state.memory)
        self.assertEqual(turn.text, turn.analysis.plan.text)
        self.assertEqual(delivered, turn.text)
        return turn

    def test_unrelated_desire_in_fresh_session(self):
        state = pilot.new_session("stage1")
        self.reject(state, DESIRE)

    def test_active_project_does_not_authorize_an_independent_desire(self):
        opened, _ = submit(pilot.new_session("stage1"), LIBRARY)
        self.assertEqual(opened.memory_status, "WRITE")
        for text in (DESIRE, "ฉันอยากให้เด็กอ่านหนังสือ", "อยากให้มันกินข้าว", "ผมอยากให้มีเค้ก",
                     "อยากให้มันติดตั้งง่ายแต่หมูหิว", "อยากให้โครงการนี้ติดตั้งง่ายหรือพัฒนาต่อ"):
            with self.subTest(text=text):
                self.reject(opened.state, text)

    def test_public_outing_keeps_its_pilot_plan(self):
        opened, _ = submit(pilot.new_session("stage1"), LIBRARY)
        turn = self.reject(opened.state, OUTING)
        self.assertEqual(turn.strategy, "WELL_WISH")
        self.assertEqual(turn.analysis.frames[0].modality, "DESIRED")

    def test_explicit_write_and_correction_are_preserved(self):
        written, _ = submit(pilot.new_session("stage1"), EXPLICIT)
        corrected, output = submit(written.state, "แก้เป้าหมายโครงการห้องสมุดเป็นเปิดวันอาทิตย์")
        self.assertEqual((written.memory_status, corrected.memory_status), ("WRITE", "WRITE"))
        self.assertIn("เปิดวันอาทิตย์", output)
        self.assertEqual(corrected.state.memory.facts[0].prior_origin, written.state.memory.facts[0].origin)

    def test_licensed_continuations_keep_provenance(self):
        cases = (
            ("ฉันกำลังทำโครงการสวนชุมชน", "อยากให้มีทางเดิน", "อยากให้มีทางเข้า"),
            (LIBRARY, "อยากให้หาเล่มง่าย", "อยากให้ค้นเล่มสะดวก"),
            ("ผมกำลังทำ AI ภาษาไทย", "อยากให้ทีมเอาไปพัฒนาต่อ", "อยากให้ทีมงานเอาไปปรับปรุงต่อ"),
            (LIBRARY, PROJECT_INTENT, "อยากให้โครงการนี้ใช้งานง่าย"),
        )
        for intro, *inputs in cases:
            opened, _ = submit(pilot.new_session("stage1"), intro)
            for text in inputs:
                with self.subTest(text=text):
                    turn, delivered = submit(opened.state, text)
                    self.assertEqual(turn.memory_status, "WRITE")
                    self.assertEqual(turn.context_origin, "t1")
                    fact = next(fact for fact in turn.state.memory.facts if fact.key.predicate == "INTENT")
                    self.assertEqual(fact.key.entity, opened.state.focus.key.entity)
                    self.assertEqual(fact.value.modality, "DESIRED")
                    self.assertEqual(fact.evidence.antecedent, opened.state.focus.turn)
                    self.assertTrue(all(span.raw_span is not None for span in fact.evidence.spans))
                    self.assertEqual(delivered, turn.text)

    def test_ellipsis_needs_compatible_project_subject(self):
        opened, _ = submit(pilot.new_session("stage1"), "ผมกำลังทำ AI ภาษาไทย")
        for text in ("อยากให้มีทางเดิน", "อยากให้หาเล่มง่าย"):
            with self.subTest(text=text):
                self.reject(opened.state, text)

    def test_failed_delivery_does_not_commit(self):
        opened, _ = submit(pilot.new_session("stage1"), LIBRARY)
        turn, output = submit(opened.state, PROJECT_INTENT, delivered=False)
        self.assertEqual(turn.memory_validation, "WRITE")
        self.assertEqual(turn.memory_status, "PUBLICATION_UNCONFIRMED")
        self.assertIs(turn.state.memory, opened.state.memory)
        self.assertEqual(output, "")
        missed, _ = submit(pilot.new_session("other"), LIBRARY, delivered=False)
        self.reject(missed.state, PROJECT_INTENT)

    def test_focus_does_not_cross_session_reset_or_turn_gap(self):
        opened, _ = submit(pilot.new_session("stage1"), LIBRARY)
        for state in (pilot.new_session("stage1"), pilot.reset_session(opened.state)):
            self.reject(state, PROJECT_INTENT)
        key = pilot.conversation.TurnKey("stage1", opened.state.conversation.version.generation, 3)
        self.reject(opened.state, PROJECT_INTENT, key=key)
        changed, _ = submit(opened.state, OUTING)
        self.reject(changed.state, PROJECT_INTENT)

    def test_runner_exposes_reading_and_write_proposal_separately(self):
        runner = Evaluation("B")
        row = runner.submit(DESIRE)
        self.assertEqual(row["MEMORY"]["reading"], "EMPTY")
        self.assertEqual(row["MEMORY"]["write_proposal"], "EMPTY")
        runner.submit(LIBRARY)
        row = runner.submit(PROJECT_INTENT, fail_delivery=True)
        self.assertEqual(row["MEMORY"]["reading"]["predicate"], "INTENT")
        self.assertEqual(row["MEMORY"]["write_proposal"], "PREPARED")
        self.assertEqual(row["MEMORY"]["status"], "PUBLICATION_UNCONFIRMED")
        self.assertEqual(row["DELIVERED"], "EMPTY")


def replay():
    for group, inputs in REPLAY:
        state = pilot.new_session(group)
        for text, delivered in inputs:
            previous_store = state.memory
            turn, actual = submit(state, text, delivered=delivered)
            state = turn.state
            analysis = turn.analysis
            reading = turn.memory_proposal
            source = reading.source if reading else None
            yield {
                "group": group,
                "INPUT": text,
                "STATUS": analysis.status,
                "FRAMES": [{name: getattr(frame, name) for name in
                            ("predicate", "concept", "actor", "object", "time", "modality", "polarity")}
                           for frame in analysis.frames],
                "MEMORY_READING": ({"op": reading.op, "predicate": reading.predicate, "reference": reading.reference,
                                    "project": reading.label, "construction": source.construction if source else None,
                                    "spans_raw": [part.raw_span for part in source.spans] if source else [],
                                    "antecedent": source.antecedent.turn_id if source and source.antecedent else None}
                                   if reading else None),
                "MEMORY_WRITE_PROPOSAL": "PREPARED" if turn.memory_validation == "WRITE" else None,
                "MEMORY_STATUS": turn.memory_status,
                "MEMORY_REVISION": [previous_store.version.revision, state.memory.version.revision],
                "PLAN_TRACE": {"strategy": turn.strategy, "pilot_strategy": analysis.plan.strategy,
                               "memory_basis": turn.memory_plan.basis if turn.memory_plan else None,
                               "provenance": turn.response_provenance},
                "RESPONSE": turn.text,
                "DELIVERED": actual,
                "PUBLICATION": turn.publication,
            }


if __name__ == "__main__":
    if sys.argv[1:] == ["--replay"]:
        print(json.dumps(tuple(replay()), ensure_ascii=False, indent=2))
    else:
        unittest.main()
