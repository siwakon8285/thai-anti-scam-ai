"""Controlled conversations through the Pilot's public Session API."""

from dataclasses import asdict, is_dataclass
import io
import json
import unittest

from experiments.thai_pilot import experimental_context as pilot


CASES = {
    "counts": (
        "จำไว้ว่า ดิฉันมีสมุด 7 ตัว",
        "ดิฉันมีสมุดกี่ตัว?",
        "จำไว้ว่า ดิฉันมีสมุด 7 เล่ม",
        "ดิฉันมีสมุดกี่เล่ม?",
        "เดิมมี 7 เล่ม แต่ตอนนี้เหลือ 9 เล่ม",
        "ดิฉันมีสมุดกี่เล่ม?",
        "วันนี้ฉันเหนื่อยมาก",
        "ดิฉันมีสมุดกี่เล่ม?",
        "เดิมมี 7 เล่ม แต่ตอนนี้เหลือ 3 เล่ม",
        "ดิฉันมีสมุดกี่เล่ม?",
        None,
        "ดิฉันมีสมุดกี่เล่ม?",
    ),
    "references": (
        "จำไว้ว่า สมุดของฉันสีเขียว",
        "อันนั้นสีอะไร?",
        "สมุด",
        "อันนั้นสีอะไร?",
        "จำไว้ว่า หนังสือของฉันสีม่วง",
        "สีอะไร?",
        "หนังสือ",
        "วันนี้ฉันเหนื่อยมาก",
        "ชิ้นนั้นสีอะไร?",
        "สมุดของฉันสีอะไร?",
        "จักรยานของฉันสีอะไร?",
    ),
    "classifier_transfer": (
        "จำไว้ว่า ฉันมีจักรยาน 2 เล่ม",
        "จำไว้ว่า ฉันมีจักรยาน ๒ คัน",
        "ฉันมีจักรยานกี่คัน?",
        "แก้จำนวนจักรยานของฉันเป็น 6 ตัว",
        "ฉันมีจักรยานกี่คัน?",
        "จำไว้ว่า ฉันมีขนม 8 ชิ้น",
        ("แก้จำนวนขนมของฉันเป็น 6 ชิ้น", False),
        "ฉันมีขนมกี่ชิ้น?",
        "แก้จำนวนขนมของฉันเป็น 6 ชิ้น",
        "ถ้าหักขนมของฉัน 2 ชิ้นจะเหลือเท่าไร",
        "ฉันมีขนมกี่ชิ้น?",
    ),
    "semantic": (
        "ฉันชื่อมะลิ",
        "จำไว้ว่า ฉันเป็นครู",
        "จำไว้ว่า ฉันชอบน้ำชา",
        "จำไว้ว่า ฉันไม่ชอบข้าว",
        "จำไว้ว่า วันหน้าฉันจะเขียน",
        "จำไว้ว่า เมื่อเช้าฉันดื่มน้ำแล้ว",
        "จำไว้ว่า เป้าหมายโครงการสวนดาดฟ้าคือปลูกผัก",
        "จำไว้ว่า ข้อสรุปโครงการสวนดาดฟ้าคือเริ่มเดือนหน้า",
        "จำไว้ว่า คำถามโครงการสวนดาดฟ้าคือใครดูแล",
        "จำไว้ว่า ถ้าฉันจะเขียนพรุ่งนี้คงดี",
        "จำไว้ว่า เขาชอบกาแฟ",
        "จำไว้ว่า “ฉันชอบกาแฟ”",
        "ฉันชื่ออะไร",
        "ฉันฝากจำว่าฉันเป็นอะไร",
        "ฉันฝากจำว่าชอบอะไร",
        "ฉันฝากจำว่าไม่ชอบอะไร",
        "แผนเขียนที่ฉันฝากจำไว้คืออะไร",
        "เรื่องที่ฝากจำไว้ เมื่อเช้าฉันดื่มอะไร",
        "เป้าหมายโครงการสวนดาดฟ้าที่ฝากจำไว้คืออะไร",
        "ข้อสรุปโครงการสวนดาดฟ้าที่ฝากจำไว้คืออะไร",
        "คำถามโครงการสวนดาดฟ้าที่ฝากจำไว้คืออะไร",
    ),
}

# None marks a new session. An invalid correction retains the frozen NO_CHANGE status.
EXPECTED = {
    "counts": ("INVALID_CLAIM", "UNKNOWN", "WRITE", "FOUND", "WRITE", "FOUND", "NO_CHANGE",
               "FOUND", "NO_CHANGE", "FOUND", None, "UNKNOWN"),
    "references": ("WRITE", "UNRESOLVED", "FOUND", "FOUND", "WRITE", "AMBIGUOUS", "FOUND",
                   "NO_CHANGE", "UNRESOLVED", "FOUND", "UNKNOWN"),
    "classifier_transfer": ("INVALID_CLAIM", "WRITE", "FOUND", "NO_CHANGE", "FOUND", "WRITE",
                            "PUBLICATION_UNCONFIRMED", "FOUND", "WRITE", "SIMULATED", "FOUND"),
    "semantic": ("NO_CHANGE", *("WRITE",) * 8, *("NO_CHANGE",) * 4, *("FOUND",) * 7, "OPEN"),
}


PROJECT_CASES = (
    ("จำไว้ว่า โปรเจกต์สวนดาดฟ้าของฉันมีเป้าหมายปลูกผัก", "WRITE", "จำไว้"),
    ("จำไว้ว่า เป้าหมายโปรเจกต์ทางเดินสีเขียวคือเพิ่มร่มเงา", "WRITE", "จำไว้"),
    ("โครงการนั้นมีเป้าหมายอะไร", "UNRESOLVED", "โครงการไหน"),
    ("สวนดาดฟ้ามีเป้าหมายอะไรที่ฉันบอกไว้", "FOUND", "ปลูกผัก"),
    ("โครงการนั้นมีเป้าหมายอะไร", "FOUND", "ปลูกผัก"),
    ("วันนี้ฉันเหนื่อยมาก", "NO_CHANGE", "เหนื่อย"),
    ("โครงการนั้นมีเป้าหมายอะไร", "UNRESOLVED", "โครงการไหน"),
    ("แล้วโปรเจกต์ทางเดินสีเขียวล่ะ", "TOPIC", "ทางเดินสีเขียว"),
    ("แล้วเป้าหมายล่ะ", "FOUND", "เพิ่มร่มเงา"),
)


def replay(name, inputs=None):
    state = pilot.new_session("memory-" + name.replace("_", "-"))
    for row in CASES[name] if inputs is None else inputs:
        if row is None:
            state = pilot.new_session(state.conversation.version.session_id)
            yield None
            continue
        raw, deliver = row if isinstance(row, tuple) else (row, True)
        sink = io.StringIO()
        turn = pilot.step(state, raw, write=sink.write if deliver else lambda _: 1, flush=sink.flush)
        state = turn.state
        yield raw, sink.getvalue(), turn


class SemanticSessionMemoryTests(unittest.TestCase):
    def test_conversation_matrix(self):
        for name, expected in EXPECTED.items():
            rows = list(replay(name))
            self.assertEqual(len(rows), len(expected))
            for row, status in zip(rows, expected, strict=True):
                if row is None:
                    self.assertIsNone(status)
                    continue
                raw, sink, turn = row
                with self.subTest(conversation=name, input=raw):
                    self.assertEqual(turn.memory_status, status)
                    if turn.publication == "PUBLISHED":
                        self.assertEqual(sink, turn.text)

    def test_correction_tracks_revisions_and_leaves_invalid_input_out(self):
        rows = list(replay("counts"))
        rejected, corrected, read = (rows[index][2] for index in (0, 4, 9))
        self.assertFalse(rejected.state.memory.facts)
        original, = corrected.state.memory.superseded
        active, = corrected.state.memory.facts
        self.assertEqual((original.origin.turn_id, original.value.amount), ("t3", 7))
        self.assertEqual((active.origin.turn_id, active.prior_origin, active.value.amount),
                         ("t5", original.origin, 9))
        self.assertEqual(read.retrieved, (active,))
        self.assertIn("9 เล่ม", read.text)
        rejected_correction = list(replay("classifier_transfer"))[3][2]
        self.assertEqual(rejected_correction.memory_validation, "INVALID_CLAIM")

    def test_reference_has_own_origin_and_never_crosses_topic(self):
        rows = list(replay("references"))
        clarified, bound, shifted = (rows[index][2] for index in (2, 3, 8))
        self.assertEqual(clarified.context_origin, "t2")
        self.assertEqual(bound.context_origin, "t3")
        self.assertEqual(bound.retrieved[0].origin.turn_id, "t1")
        self.assertEqual(shifted.retrieved, ())
        self.assertNotIn("เขียว", shifted.text)
        self.assertNotIn("ม่วง", shifted.text)

    def test_new_session_with_same_id_and_reset_cannot_import_fact(self):
        first = list(replay("counts"))[7][2].state
        independent = pilot.new_session(first.conversation.version.session_id)
        sink = io.StringIO()
        for state in (independent, pilot.reset_session(first)):
            answer = pilot.step(state, "ดิฉันมีสมุดกี่เล่ม?", write=sink.write, flush=sink.flush)
            self.assertEqual(answer.memory_status, "UNKNOWN")
            self.assertFalse(answer.state.memory.facts)
        from dataclasses import replace
        with self.assertRaises(ValueError):
            pilot.step(replace(independent, memory=first.memory), "ดิฉันมีสมุดกี่เล่ม?",
                       write=sink.write, flush=sink.flush)
        with self.assertRaises(ValueError):
            pilot.step(replace(first, conversation=independent.conversation), "ดิฉันมีสมุดกี่เล่ม?",
                       write=sink.write, flush=sink.flush)

    def test_closed_session_and_bounded_audit_history(self):
        state = pilot.new_session("bounded", max_facts=1)
        sink = io.StringIO()
        for raw, expected in (
            ("จำไว้ว่า ฉันมีสมุด 1 เล่ม", "WRITE"),
            ("จำไว้ว่า ฉันมีจักรยาน 1 คัน", "CAPACITY_LIMIT"),
            ("แก้จำนวนสมุดของฉันเป็น 2 เล่ม", "WRITE"),
            ("แก้จำนวนสมุดของฉันเป็น 3 เล่ม", "WRITE"),
            ("ฉันมีสมุดกี่เล่ม", "FOUND"),
        ):
            turn = pilot.step(state, raw, write=sink.write, flush=sink.flush)
            self.assertEqual(turn.memory_status, expected)
            state = turn.state
        self.assertEqual([fact.value.amount for fact in state.memory.superseded], [2])
        self.assertEqual(turn.retrieved[0].value.amount, 3)
        closed = pilot.close_session(state)
        self.assertFalse(closed.memory.facts or closed.memory.superseded)
        with self.assertRaises(ValueError):
            pilot.step(closed, "ฉันมีสมุดกี่เล่ม", write=sink.write, flush=sink.flush)

    def test_project_reentry_grounds_followup_across_distinct_projects(self):
        rows = replay("projects", [raw for raw, _, _ in PROJECT_CASES])
        for (raw, _, turn), (_, status, fragment) in zip(rows, PROJECT_CASES, strict=True):
            with self.subTest(input=raw):
                self.assertEqual(turn.memory_status, status)
                self.assertIn(fragment, turn.text)

    def test_pending_reference_requires_published_question(self):
        state = pilot.new_session("pending")
        sink = io.StringIO()
        first = pilot.step(state, "จำไว้ว่า สมุดของฉันสีเขียว", write=sink.write, flush=sink.flush)
        lost = pilot.step(first.state, "อันนั้นสีอะไร", write=lambda _: 0, flush=sink.flush)
        follow = pilot.step(lost.state, "สมุด", write=sink.write, flush=sink.flush)
        self.assertEqual(lost.publication, "PUBLICATION_UNCONFIRMED")
        self.assertEqual(follow.retrieved, ())
        self.assertIsNone(follow.context_origin)

    def test_complex_or_negative_event_cannot_be_recalled_as_simple_positive_detail(self):
        state = pilot.new_session("scope")
        sink = io.StringIO()
        for raw in ("จำไว้ว่า เมื่อเช้าฉันไม่ได้ดื่มน้ำแล้ว", "จำไว้ว่า วันหน้าฉันจะเริ่มเขียน"):
            turn = pilot.step(state, raw, write=sink.write, flush=sink.flush)
            self.assertFalse(turn.state.memory.facts)
            state = turn.state
        for raw in ("เรื่องที่ฝากจำไว้ เมื่อเช้าฉันดื่มอะไร", "แผนเขียนที่ฉันฝากจำไว้คืออะไร"):
            turn = pilot.step(state, raw, write=sink.write, flush=sink.flush)
            self.assertEqual(turn.memory_status, "UNKNOWN")
            self.assertEqual(turn.retrieved, ())
            state = turn.state

    def test_opaque_project_slots_require_named_and_asserted_operands(self):
        state = pilot.new_session("project-scope")
        sink = io.StringIO()
        for raw in ("จำไว้ว่า เป้าหมายโครงการนั้นคือปลูกผัก",
                    "จำไว้ว่า ข้อสรุปโครงการสวนดาดฟ้าคืออาจเลื่อนไปก่อน",
                    "จำไว้ว่า เป้าหมายโครงการสวนดาดฟ้าคือเริ่มเดือนหน้าใช่ไหม"):
            turn = pilot.step(state, raw, write=sink.write, flush=sink.flush)
            self.assertIs(turn.state.memory, state.memory)
            state = turn.state
        for raw, expected in (
            ("จำไว้ว่า เป้าหมายโครงการสวนดาดฟ้าคือปลูกผัก", "WRITE"),
            ("แก้เป้าหมายโครงการสวนดาดฟ้าเป็นปลูกต้นไม้", "WRITE"),
            ("เป้าหมายโครงการสวนดาดฟ้าที่ฝากจำไว้คืออะไร", "FOUND"),
        ):
            turn = pilot.step(state, raw, write=sink.write, flush=sink.flush)
            self.assertEqual(turn.memory_status, expected)
            state = turn.state
        self.assertEqual(turn.retrieved[0].value.label, "ปลูกต้นไม้")
        self.assertEqual(state.memory.superseded[0].value.label, "ปลูกผัก")

    def test_semantic_slots_preserve_source_scope(self):
        rows = list(replay("semantic"))
        positive, negative, planned, completed, opened = (rows[index][2] for index in (14, 15, 16, 17, 20))
        for turn, polarity, modality in ((positive, "POSITIVE", "PREFERRED"), (negative, "NEGATIVE", "PREFERRED"),
                                         (planned, "POSITIVE", "INTENDED"), (completed, "POSITIVE", "ASSERTED")):
            with self.subTest(input=turn.text):
                fact, = turn.retrieved
                self.assertEqual((fact.value.polarity, fact.value.modality), (polarity, modality))
                self.assertEqual(fact.key.owner, "speaker")
                self.assertTrue(fact.evidence.spans)
        self.assertEqual(opened.retrieved[0].value.modality, "OPEN")
        self.assertIn("ใครดูแล", opened.text)


if __name__ == "__main__":
    import sys
    if sys.argv[1:] != ["--replay"]:
        unittest.main()
    else:
        def record(value):
            return asdict(value) if is_dataclass(value) else value

        conversations = {}
        scenarios = {**CASES, "projects": tuple(raw for raw, _, _ in PROJECT_CASES)}
        for name, inputs in scenarios.items():
            rows = []
            for row in replay(name, inputs):
                if row is None:
                    rows.append({"session": "new, same public ID"})
                    continue
                raw, sink, turn = row
                rows.append(dict(input=raw, delivered=sink, reply=turn.text, turn=turn.turn_id,
                                 analysis=turn.analysis.status if turn.analysis else None, strategy=turn.strategy,
                                 publication=turn.publication, admission=turn.memory_validation,
                                 memory=turn.memory_status, context_origin=turn.context_origin,
                                 response_provenance=turn.response_provenance,
                                 candidate=record(turn.memory_proposal),
                                 plan_basis=turn.memory_plan.basis if turn.memory_plan else (),
                                 active=list(map(record, turn.state.memory.facts)),
                                 superseded=list(map(record, getattr(turn.state.memory, "superseded", ()))),
                                 retrieved=list(map(record, getattr(turn, "retrieved", ())))))
            conversations[name] = rows
        print(json.dumps(conversations, ensure_ascii=False, indent=2))
