"""Milestone 2 controlled conversations through the public Session."""

from dataclasses import asdict
from io import StringIO
import json
import sys
import unittest

from experiments.thai_pilot import experimental_context as pilot
from scripts.experiments.owner_human_evaluation_r2 import Evaluation, main


INPUT_PAIRS = (
    ("วันนี้ผมได้ลูกหมามา", "วันนี้ผมไมได้ลูกหมามา"),
    ("ผมได้ลูกหมามา 1ตัว", "ผมได้ลลูกหมามา 1ตัว"),
    ("พรุ่งนี้ผมจะไปเที่ยว", "พรุ่งนี้เผมจะไปเที่ยว"),
    ("บาย", "ฝบาย"),
)
CASES = {
    "sufficiency": ("ผมอยากพักผ่อน", "ฉันไม่อยากพักผ่อน", "คุณอยากพักผ่อนไหม",
                    "ผมอยากพักซซซ", "ซซซอยากพักผ่อน", "วันนี้ดึกแล้ว", "คืนนี้ดึกแล้ว"),
    "social": ("เจอกันครับ", "บอกลาครับ", "เจอกันครับ", "คุยเรื่องนัดพบครับ",
               "พอละ", "หยุดเรื่องนี้ครับ", "เจอกันครับ", "ใช่ครับ", "บอกลาครับ"),
    "identity": ("คุณคือใคร", "คุณเป็นใคร", "เขาคือใคร", "ผมชื่อผานะ",
                 "ผมชื่ออะไร", "ผมชื่อผา", "ผมชื่ออะไร"),
    "acquisition": ("น่ารักมาก", "วันนี้ผมได้ลูกหมามา", "น่ารักมาก",
                    "ผมได้ลูกหมามา 1ตัว", "น่ารักมาก", "ผมได้ลูกหมามา 1 เล่ม", "น่ารักมาก",
                    "วันนี้ผมได้ลูกแมวมา", "ขี้เล่นมาก"),
    "input": tuple(text for pair in INPUT_PAIRS for text in pair),
}


def run(state, raw, *, deliver=True):
    sink = StringIO()
    turn = pilot.step(state, raw, write=sink.write if deliver else lambda _: 0, flush=sink.flush)
    return turn, sink.getvalue()


def replay(group, texts):
    state = pilot.new_session("m2-" + group)
    for raw in texts:
        turn, sink = run(state, raw)
        state = turn.state
        yield raw, turn, sink


class ContinuityTests(unittest.TestCase):
    def test_complete_resource_span_preserves_critical_meaning(self):
        rows = list(replay("sufficiency", CASES["sufficiency"]))
        positive, negative, question, unknown_tail, unknown_actor, late, tonight = (x[1] for x in rows)
        for turn in (positive, negative, question):
            self.assertEqual(turn.analysis.status, "SUPPORTED")
            self.assertEqual(turn.analysis.frames[0].concept, "REST")
            self.assertNotIn("ผ่อน»", turn.text)
        self.assertEqual(positive.analysis.frames[0].modality, "DESIRED")
        self.assertEqual(positive.strategy, "ACKNOWLEDGE_DESIRE")
        self.assertEqual(negative.analysis.frames[0].polarity, "NEGATIVE")
        self.assertEqual(question.analysis.frames[0].modality, "QUESTIONED")
        self.assertIn(unknown_tail.analysis.status, ("PARTIAL", "UNSUPPORTED"))
        self.assertNotEqual(unknown_tail.strategy, "ACKNOWLEDGE_DESIRE")
        self.assertFalse(unknown_actor.analysis.frames)
        for turn in (late, tonight):
            self.assertEqual(turn.strategy, "ACKNOWLEDGE_TIME_STATE")
            self.assertTrue(turn.analysis.frames[0].evidence)

    def test_three_answers_select_existing_choices(self):
        rows = list(replay("social", CASES["social"]))
        for index, strategy in ((1, "CLOSE"), (3, "ACKNOWLEDGE_EVENT"), (5, "STOP_TOPIC")):
            opening, answer = rows[index-1][1], rows[index][1]
            self.assertEqual(opening.analysis.status, "AMBIGUOUS")
            self.assertEqual(answer.context_origin, opening.turn_id)
            self.assertEqual(answer.strategy, strategy)
            self.assertIn("CLARIFICATION_ANSWER", answer.response_provenance)
            self.assertEqual(answer.dialogue_link.question_id, opening.state.conversation.dialogue.pending.id)
            self.assertTrue(answer.dialogue_link.source_spans)
            self.assertTrue(answer.dialogue_link.answer_spans)
        self.assertIsNone(rows[7][1].context_origin)
        self.assertIsNone(rows[8][1].context_origin)

    def test_failed_clarification_and_topic_shift_cannot_resolve(self):
        state = pilot.new_session("m2-delivery")
        opening, _ = run(state, "เจอกันครับ", deliver=False)
        answers = [run(opening.state, "บอกลาครับ")[0]]
        good, _ = run(state, "เจอกันครับ")
        shifted, _ = run(good.state, "วันนี้ฉันเหนื่อย")
        answers.extend((run(shifted.state, "บอกลาครับ")[0],
                        run(pilot.reset_session(good.state), "บอกลาครับ")[0],
                        run(good.state, "บอกลาหรือนัดพบ")[0]))
        self.assertTrue(all(turn.context_origin is None for turn in answers))

    def test_identity_and_safe_name_recall(self):
        rows = list(replay("identity", CASES["identity"]))
        self.assertEqual([x[1].strategy for x in rows[:3]],
                         ["ANSWER_IDENTITY", "ANSWER_IDENTITY", "IDENTITY_LIMIT"])
        self.assertIsNone(rows[4][1].state.conversation.name_state.name_fact)
        self.assertIn("ผา", rows[6][2])
        fact = rows[6][1].state.conversation.name_state.name_fact
        self.assertEqual((fact.value, fact.provenance.turn_id), ("ผา", rows[5][1].turn_id))

    def test_acquisition_and_adjacent_description_share_owned_referent(self):
        rows = list(replay("acquisition", CASES["acquisition"]))
        self.assertIsNone(rows[0][1].context_origin)
        for index, word, quantity in ((1, "ลูกหมา", None), (3, "ลูกหมา", (1, "ตัว")), (7, "ลูกแมว", None)):
            acquisition, reply = rows[index][1], rows[index+1][1]
            frame, = acquisition.analysis.frames
            self.assertEqual((frame.predicate, frame.actor, frame.object, frame.quantity),
                             ("ACQUIRE", "SPEAKER", word, quantity))
            self.assertEqual((reply.strategy, reply.context_origin), ("ACKNOWLEDGE_DESCRIPTION", acquisition.turn_id))
            self.assertIn(word, reply.text)
            self.assertEqual(reply.dialogue_link.interpretation, word)
            self.assertFalse(reply.state.memory.facts)
        self.assertIsNone(rows[6][1].context_origin)

    def test_negative_acquisition_and_failed_sink_cannot_be_antecedents(self):
        state = pilot.new_session("m2-pet-negative")
        for raw, deliver in (("วันนี้ผมไม่ได้ลูกหมามา", True), ("ผมได้ลูกหมามา 1ตัว", False)):
            event, _ = run(state, raw, deliver=deliver)
            description, _ = run(event.state, "น่ารักมาก")
            self.assertIsNone(description.context_origin)

    def test_runner_separates_exact_codepoints(self):
        raw = "  วันนี้ผมไมได้ลูกหมามา  "
        row = Evaluation("B").submit(raw)
        self.assertEqual(row["INPUT"], repr(raw))
        self.assertEqual(row["INPUT_TRACE"]["raw"], raw)
        self.assertEqual(row["INPUT_TRACE"]["runtime_input"], raw)
        self.assertEqual(row["INPUT_TRACE"]["normalized"], raw.strip())
        self.assertEqual(row["INPUT_TRACE"]["pilot_raw"], raw)
        sink = StringIO()
        self.assertEqual(main(["B"], input_stream=StringIO("ฝบาย\n:quit\n"), output=sink), 0)
        self.assertIn('"runtime_input": "ฝบาย"', sink.getvalue())


def evidence():
    def turn_record(raw, turn, sink):
        result = turn.analysis
        name = turn.state.conversation.name_state.name_fact
        return {"input":raw, "turn":turn.turn_id, "reply":turn.text, "delivered":sink, "strategy":turn.strategy,
                "origin":turn.context_origin, "publication":turn.publication, "provenance":turn.response_provenance,
                "dialogue_link":asdict(turn.dialogue_link) if turn.dialogue_link else None,
                "pending":asdict(turn.state.conversation.dialogue.pending) if turn.state.conversation.dialogue.pending else None,
                "name":asdict(name) if name else None, "store_revision":turn.state.memory.version.revision,
                "resolved_frames":list(map(asdict, turn.resolved_frames)),
                "analysis":None if result is None else {
                    "nfc":result.view.nfc, "status":result.status, "unknown":result.unknown,
                    "frames":list(map(asdict, result.frames)),
                    "lexemes":[asdict(edge) for edge in result.lexemes if edge.entry.kind not in ("SPACE", "UNKNOWN")],
                    "boundaries":list(map(asdict,result.resource_boundaries)),
                    "issues":result.issues, "stage":list(map(asdict,result.recovery)), "basis":result.plan.basis,
                    "sufficiency":asdict(result.sufficiency) if result.sufficiency else None,
                    "grant":result.plan.publication_decision.result.status if result.plan.publication_decision else None,
                    "selected":[dict(rules=result.candidates[index].rules,
                                     path=list(map(asdict,result.candidates[index].lexical_path)))
                                for index in result.selected_indices],
                    "options":[dict(rules=c.rules,acts=list(map(asdict,c.acts))) for c in result.candidates]}}
    return {group:[turn_record(*row) for row in replay(group,texts)] for group,texts in CASES.items()}


if __name__ == "__main__":
    if sys.argv[1:] == ["--replay"]:
        print(json.dumps(evidence(),ensure_ascii=False,indent=2))
    else:
        unittest.main()
