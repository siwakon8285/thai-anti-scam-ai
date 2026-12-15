"""Multi-topic acceptance and transfer cases through public Pilot Session."""

from dataclasses import asdict, replace
from io import StringIO
import json
import sys
import unittest

from experiments.thai_pilot import experimental_context as pilot


CONVERSATIONS = {
    "project-continuity": (
        ("ผมกำลังทำ AI ภาษาไทย", "WRITE", "AI ภาษาไทย"),
        ("ใช้ Python", "WRITE", "Python"),
        ("อยากให้ทีมเอาไปพัฒนาต่อ", "WRITE", "พัฒนาต่อ"),
        ("อยากให้มันติดตั้งง่ายด้วย", "WRITE", "ติดตั้งง่าย"),
        ("สรุปสิ่งที่บอกไปเกี่ยวกับโครงการ AI ภาษาไทย", "SUMMARY", "Python"),
        ("แผนที่คุยกันคืออะไร", "UNKNOWN", "แผน"),
    ),
    "multi-topic": (
        ("จำไว้ว่า เป้าหมายโครงการสวนดาดฟ้าคือปลูกผัก", "WRITE", "จำ"),
        ("จำไว้ว่า เป้าหมายโครงการทางเดินคือเพิ่มร่มเงา", "WRITE", "จำ"),
        ("กลับมาเรื่องโครงการสวนดาดฟ้า", "TOPIC", "สวนดาดฟ้า"),
        ("คิดว่าพื้นที่แคบ", "WRITE", "พื้นที่แคบ"),
        ("วันนี้ฉันเหนื่อยมาก", "NO_CHANGE", "เหนื่อย"),
        ("เรื่องนั้นมีเป้าหมายอะไร", "UNRESOLVED", "โครงการไหน"),
        ("กลับมาเรื่องเดิม", "AMBIGUOUS", "สวนดาดฟ้า"),
        ("ทางเดิน", "TOPIC", "ทางเดิน"),
        ("เรื่องนั้นมีเป้าหมายอะไร", "FOUND", "เพิ่มร่มเงา"),
    ),
    "cross-turn-reference": (
        ("จำไว้ว่า แผนโครงการห้องสมุดคือเปิดวันเสาร์", "WRITE", "จำ"),
        ("จำไว้ว่า แผนโครงการสนามเด็กเล่นคือทาสีรั้ว", "WRITE", "จำ"),
        ("ตัวแรกมีแผนอะไร", "FOUND", "เปิดวันเสาร์"),
        ("แผนที่คุยกันคืออะไร", "FOUND", "เปิดวันเสาร์"),
        ("กลับมาเรื่องโครงการสนามเด็กเล่น", "TOPIC", "สนามเด็กเล่น"),
        ("มันมีแผนอะไร", "FOUND", "ทาสีรั้ว"),
        ("แล้วอันนี้ล่ะ", "UNRESOLVED", "ส่วนไหน"),
    ),
    "topic-switch-and-return": (
        ("ฉันกำลังทำโครงการแผนที่ชุมชน", "WRITE", "แผนที่ชุมชน"),
        ("ใช้กระดาษ", "WRITE", "กระดาษ"),
        ("ผมชื่อเมฆครับ", "NO_CHANGE", "เมฆ"),
        ("ใช้ Rust", "UNRESOLVED", "โครงการไหน"),
        ("กลับมาเรื่องเดิม", "TOPIC", "แผนที่ชุมชน"),
        ("มันใช้อะไร", "FOUND", "กระดาษ"),
        ("จำไว้ว่า เหตุการณ์โครงการแผนที่ชุมชนคือส่งแบบร่างแล้ว", "WRITE", "จำ"),
        ("กลับมาเรื่องโครงการแผนที่ชุมชน", "TOPIC", "แผนที่ชุมชน"),
        ("เรื่องนั้นมีเหตุการณ์อะไร", "FOUND", "ส่งแบบร่างแล้ว"),
    ),
    "correction-and-context-update": (
        ("จำไว้ว่า เป้าหมายโครงการสวนริมคลองคือปลูกกล้วย", "WRITE", "จำ"),
        ("จำไว้ว่า เป้าหมายโครงการห้องเรียนคือเพิ่มที่นั่ง", "WRITE", "จำ"),
        ("กลับมาเรื่องโครงการสวนริมคลอง", "TOPIC", "สวนริมคลอง"),
        ("เป้าหมายคือปลูกมะม่วง", "CONFLICT", "เดิม"),
        ("เปลี่ยนเป้าหมายเป็นปลูกมะม่วง", "WRITE", "ปลูกมะม่วง"),
        ("มันมีเป้าหมายอะไร", "FOUND", "ปลูกมะม่วง"),
        ("เป้าหมายของเดิมก่อนแก้คืออะไร", "HISTORICAL", "ปลูกกล้วย"),
        ("กลับมาเรื่องโครงการห้องเรียน", "TOPIC", "ห้องเรียน"),
        ("มันมีเป้าหมายอะไร", "FOUND", "เพิ่มที่นั่ง"),
    ),
}


def turn(state, raw, *, delivered=True):
    sink = StringIO()
    result = pilot.step(state, raw, write=sink.write if delivered else lambda _: 0, flush=sink.flush)
    return result, sink.getvalue()


def replay(name, inputs):
    state = pilot.new_session(name)
    for raw in inputs:
        result, sink = turn(state, raw)
        state = result.state
        yield raw, result, sink


class MultiTopicTests(unittest.TestCase):
    def test_public_conversations(self):
        for name, expected in CONVERSATIONS.items():
            for row, (_, status, fragment) in zip(replay(name, (e[0] for e in expected)), expected, strict=True):
                raw, result, sink = row
                with self.subTest(group=name, raw=raw):
                    self.assertEqual(result.memory_status, status)
                    self.assertIn(fragment, result.text)
                    self.assertEqual(sink, result.text)

    def test_composition_uses_distinct_sources_without_upgrading_intentions(self):
        rows = list(replay("composition", (r[0] for r in CONVERSATIONS["project-continuity"])))
        final = rows[4][1]
        self.assertEqual({fact.origin.turn_id for fact in final.retrieved}, {"t1", "t2", "t3", "t4"})
        self.assertEqual(len({fact.key.entity for fact in final.retrieved}), 1)
        intents = [fact for fact in final.retrieved if fact.key.predicate == "INTENT"]
        self.assertEqual([fact.value.modality for fact in intents], ["DESIRED", "DESIRED"])
        self.assertTrue(all(fact.evidence.turn == fact.origin for fact in final.retrieved))
        self.assertEqual([r[1].context_origin for r in rows[1:4]], ["t1", "t2", "t3"])

    def test_metamorphic_word_order_register_and_actor(self):
        def run(intro, statements):
            raws = (intro, *statements, "สรุปสิ่งที่บอกไปเกี่ยวกับโครงการสวนชุมชน")
            answer = list(replay("variants", raws))[-1][1]
            self.assertEqual(answer.memory_status, "SUMMARY")
            return {(fact.key.predicate, fact.value.label, fact.value.modality) for fact in answer.retrieved}

        first = run("ฉันกำลังทำโครงการสวนชุมชน", ("ใช้กระดาษ", "อยากให้มีทางเดิน", "คิดว่าพื้นที่กว้าง"))
        second = run("ดิฉัน กำลังทำ โปรเจค สวนชุมชน",
                     ("คิดว่า พื้นที่กว้าง", "อยากให้มันมีทางเดินด้วย", "ผมใช้ กระดาษ"))
        self.assertEqual(first, second)
        for raw in ("เขากำลังทำโครงการสวนชุมชน", "ผมกำลังทำโครงกานสวนชุมชน"):
            rows = list(replay("variants-negative", (raw, "ใช้กระดาษ", "มันใช้อะไร")))
            self.assertFalse(rows[-1][1].state.memory.facts)
            self.assertFalse(rows[-1][1].retrieved)
        first, second = (r[0] for r in CONVERSATIONS["cross-turn-reference"][:2])
        for order, expected in (((first, second), ("ห้องสมุด", "สนามเด็กเล่น")),
                                ((second, first), ("สนามเด็กเล่น", "ห้องสมุด"))):
            rows = list(replay("ordered-variants", (*order, "ตัวแรกมีแผนอะไร", "ตัวที่สองมีแผนอะไร")))
            self.assertEqual(tuple(row[1].retrieved[0].subject for row in rows[-2:]), expected)

    def test_order_correction_and_historical_eviction(self):
        state = pilot.new_session("short-history", max_facts=2)
        for raw in ("จำไว้ว่า เป้าหมายโครงการหนึ่งคือตั้งต้น",
                    "จำไว้ว่า เป้าหมายโครงการสองคือเปิดตัว",
                    "กลับมาเรื่องโครงการหนึ่ง", "เปลี่ยนเป้าหมายเป็นทดลอง",
                    "เปลี่ยนเป้าหมายเป็นทดสอบ", "เปลี่ยนเป้าหมายเป็นเผยแพร่"):
            result, _ = turn(state, raw)
            state = result.state
        self.assertEqual(len(state.memory.facts), 2)
        self.assertEqual(len(state.memory.superseded), 2)
        first, _ = turn(state, "ตัวแรกมีเป้าหมายอะไร")
        self.assertEqual(first.memory_status, "FOUND")
        self.assertEqual(first.retrieved[0].subject, "หนึ่ง")
        previous, _ = turn(first.state, "เป้าหมายของเดิมก่อนแก้คืออะไร")
        self.assertEqual(previous.memory_status, "HISTORICAL")
        self.assertEqual(previous.retrieved[0].value.label, "ทดสอบ")
        overflow, _ = turn(previous.state, "ฉันกำลังทำโครงการสาม")
        self.assertEqual(overflow.memory_status, "CAPACITY_LIMIT")
        self.assertIs(overflow.state.memory, previous.state.memory)

    def test_failed_publication_pending_and_session_boundaries(self):
        base = pilot.new_session("same")
        missed, _ = turn(base, "ฉันกำลังทำโครงการห้องสมุด", delivered=False)
        rejected, _ = turn(missed.state, "ใช้กระดาษ")
        self.assertFalse(rejected.state.memory.facts)
        opened, _ = turn(base, "ฉันกำลังทำโครงการห้องสมุด")
        for state in (pilot.new_session("same"), pilot.reset_session(opened.state)):
            response, _ = turn(state, "กลับมาเรื่องเดิม")
            self.assertEqual(response.memory_status, "UNRESOLVED")
            self.assertEqual(response.retrieved, ())
        with self.assertRaises(ValueError):
            turn(replace(pilot.new_session("same"), memory=opened.state.memory), "มันใช้อะไร")

        rows = list(replay("clarification", (r[0] for r in CONVERSATIONS["multi-topic"][:2])))
        shifted, _ = turn(rows[-1][1].state, "วันนี้ฉันเหนื่อยมาก")
        missed, _ = turn(shifted.state, "กลับมาเรื่องเดิม", delivered=False)
        followup, _ = turn(missed.state, "ทางเดิน")
        self.assertEqual(followup.retrieved, ())
        self.assertIsNone(followup.context_origin)

    def test_uncertain_or_foreign_payload_does_not_write(self):
        opened, _ = turn(pilot.new_session("modal"), "ฉันกำลังทำโครงการห้องสมุด")
        for raw in ("เขาใช้ Rust", "ใช้ Rust ใช่ไหม", "ใช้ Rust หรือ Python",
                    "ใช้ RustหรือPython", "ใช้ได้", "ใช้อะไร", "เป้าหมายคืออะไร",
                    "จำไว้ว่า แผนโครงการห้องสมุดคืออะไร",
                    "ถ้าใช้ Rust น่าจะดี", "ใช้ Python แต่เขียนไม่เป็น"):
            with self.subTest(raw=raw):
                result, _ = turn(opened.state, raw)
                self.assertIs(result.state.memory, opened.state.memory)

    def test_ordinary_topic_shift_does_not_consume_project_name_clarification(self):
        rows = list(replay("redirect", (r[0] for r in CONVERSATIONS["multi-topic"][:2])))
        asked, _ = turn(rows[-1][1].state, "กลับมาเรื่องเดิม")
        self.assertEqual(asked.memory_status, "AMBIGUOUS")
        shifted, _ = turn(asked.state, "วันนี้ฉันเหนื่อยมาก")
        self.assertEqual(shifted.strategy, "ACKNOWLEDGE_AFFECT")
        self.assertEqual(shifted.retrieved, ())
        self.assertIsNone(shifted.context_origin)

    def test_bound_unknown_read_and_repeat_preserve_project_focus(self):
        rows = list(replay("known-without-slot", (
            "ผมกำลังทำโครงการคลังหนังสือ", "มันมีแผนอะไร", "ใช้กระดาษ", "ใช้กระดาษ", "อยากให้หาเล่มง่าย",
            "วันนี้ฉันเหนื่อยมาก", "กลับมาเรื่องคลังหนังสือ", "มันใช้อะไร",
        )))
        self.assertEqual([r[1].memory_status for r in rows],
                         ["WRITE", "UNKNOWN", "WRITE", "NO_CHANGE", "WRITE", "NO_CHANGE", "TOPIC", "FOUND"])
        self.assertEqual(rows[-1][1].retrieved[0].origin.turn_id, "t3")

    def test_evicted_predecessor_and_future_report_do_not_create_facts(self):
        state = pilot.new_session("limited", max_facts=2)
        for raw in ("จำไว้ว่า เป้าหมายโครงการหนึ่งคือปลูกกล้วย", "จำไว้ว่า เป้าหมายโครงการสองคือปลูกมะม่วง",
                    "แก้เป้าหมายโครงการหนึ่งเป็นปลูกเตย", "แก้เป้าหมายโครงการสองเป็นปลูกสะเดา",
                    "แก้เป้าหมายโครงการสองเป็นปลูกขนุน", "กลับมาเรื่องโครงการหนึ่ง"):
            result, _ = turn(state, raw)
            state = result.state
        historical, _ = turn(state, "เป้าหมายของเดิมก่อนแก้คืออะไร")
        self.assertEqual(historical.memory_status, "UNKNOWN")
        self.assertEqual(historical.retrieved, ())
        for raw in ("จำไว้ว่า เหตุการณ์โครงการหนึ่งคือจะส่งแบบร่าง", "ใช้ Rust หรือ Python"):
            result, _ = turn(historical.state, raw)
            self.assertEqual(result.memory_status, "NO_CHANGE")
            self.assertIs(result.state.memory, state.memory)


def transcript():
    results = {}
    for name, steps in CONVERSATIONS.items():
        rows = []
        for raw, result, sink in replay(name, (r[0] for r in steps)):
            rows.append({"input": raw, "reply": result.text, "delivered": sink, "turn": result.turn_id,
                         "publication": result.publication, "analysis": result.analysis.status if result.analysis else None,
                         "strategy": result.strategy, "memory": result.memory_status,
                         "validation": result.memory_validation, "antecedent": result.context_origin,
                         "basis": result.memory_plan.basis if result.memory_plan else (),
                         "retrieved": [asdict(fact) for fact in result.retrieved],
                         "active": [asdict(fact) for fact in result.state.memory.facts],
                         "superseded": [asdict(fact) for fact in result.state.memory.superseded]})
        results[name] = rows
    return results


if __name__ == "__main__":
    if sys.argv[1:] == ["--replay"]:
        print(json.dumps(transcript(), ensure_ascii=False, indent=2))
    else:
        unittest.main()
