"""R5 expected results recorded before analyzer and planner changes."""

import unittest

from thai_ai.linguistic_analyzer import analyze
from thai_ai.response_planner import plan_response


def selected(analysis):
    return tuple(item.interpretation for item in analysis.candidates if item.id in analysis.selected)


def frames(readings):
    return tuple(frame for reading in readings for frame in reading.frames)


def functions(readings):
    return {act.function for reading in readings for act in reading.acts}


def role(binding):
    return binding.targets[0].role if binding.status == "RESOLVED" else None


class LinguisticRefinementTests(unittest.TestCase):
    def test_name_correction_evidence_and_read_only(self):
        raw = "  เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อนัท  "
        analysis = analyze(raw)
        readings = selected(analysis)
        self.assertEqual(functions(readings), {"CORRECT"})
        name, = frames(readings)
        owner, value = name.arguments
        self.assertEqual((name.source, name.mode, name.polarity, role(owner.value), value.value),
                         ("DIRECT", "ASSERTED", "POSITIVE", "SPEAKER", "นัท"))
        self.assertFalse(analysis.write_authorized)
        candidate, = (item for item in analysis.candidates if item.id in analysis.selected)
        observed = {raw[item.raw_span.start:item.raw_span.end] for item in candidate.evidence if item.raw_span}
        self.assertTrue({"จริง ๆ", "ชื่อผิด", "นัท"} <= observed, observed)
        plan = plan_response(analysis)
        self.assertEqual((plan.strategy, plan.primary_act), ("SOCIAL_ACK", "CORRECT"))
        self.assertNotIn("นัท", plan.text)
        self.assertNotIn("จำ", plan.text)

    def test_correction_scope_contrasts(self):
        cases = (
            ("ผมชื่อฟ้า", "DIRECT", "ASSERTED", "POSITIVE", "SPEAKER"),
            ("เพื่อนผมชื่อฟ้า", "DIRECT", "ASSERTED", "POSITIVE", "THIRD_PARTY"),
            ("ผมไม่ได้ชื่อฟ้า", "DIRECT", "ASSERTED", "NEGATIVE", "SPEAKER"),
            ("ผมชื่อฟ้าไหม", "DIRECT", "QUESTIONED", "POSITIVE", "SPEAKER"),
            ('เขาบอกว่า "ผมชื่อฟ้า"', "QUOTED", "ASSERTED", "POSITIVE", "THIRD_PARTY"),
            ("ถ้าผมชื่อฟ้า", "DIRECT", "HYPOTHETICAL", "POSITIVE", "SPEAKER"),
        )
        for raw, source, mode, polarity, owner in cases:
            with self.subTest(raw=raw):
                analysis = analyze(raw)
                readings = selected(analysis)
                self.assertNotIn("CORRECT", functions(readings))
                name, = (item for item in frames(readings) if item.predicate == "NAME")
                self.assertEqual((name.source, name.mode, name.polarity, role(name.arguments[0].value)),
                                 (source, mode, polarity, owner))
                self.assertFalse(analysis.write_authorized)
        for raw in ("ผมไม่ได้บอกชื่อผิด จริง ๆ ผมชื่อฟ้า", "เพื่อนผมบอกชื่อผิด จริง ๆ เพื่อนผมชื่อฟ้า",
                    "บอกชื่อผิด จริง ๆ ผมชื่อฟ้าไหม", 'เขาบอกว่า "บอกชื่อผิด จริง ๆ ผมชื่อฟ้า"'):
            with self.subTest(raw=raw):
                analysis = analyze(raw)
                self.assertNotIn("CORRECT", functions(selected(analysis)))
                self.assertFalse(analysis.write_authorized)

    def test_slot_bound_greetings(self):
        for raw, cue in (("สวัส", "สวัส"), ("หวัดดีฮะะ", "ฮะะ"), ("หวาดดีค้าบ 😊", "ค้าบ"),
                         ("  hello สวัสดี!  ", "hello")):
            with self.subTest(raw=raw):
                analysis = analyze(raw)
                self.assertEqual(functions(selected(analysis)), {"GREET"})
                evidence = [item for candidate in analysis.candidates for item in candidate.evidence]
                self.assertTrue(any(item.form_id == cue and item.raw_span
                                    and raw[item.raw_span.start:item.raw_span.end] == cue for item in evidence))
        for raw in ("สวัสดีการ", "helloโลก"):
            with self.subTest(raw=raw):
                self.assertNotIn("GREET", functions(selected(analyze(raw))))

    def test_affect_and_achievement_are_grounded(self):
        cases = (
            ("ผมเศร้า", "SADNESS", "SPEAKER", "ASSERTED", "POSITIVE", None, "EMPATHETIC_ACK"),
            ("ผมไม่ได้เศร้า", "SADNESS", "SPEAKER", "ASSERTED", "NEGATIVE", None, "SOCIAL_ACK"),
            ("เพื่อนผมเศร้า", "SADNESS", "THIRD_PARTY", "ASSERTED", "POSITIVE", None, "SOCIAL_ACK"),
            ("เมื่อก่อนผมเศร้า", "SADNESS", "SPEAKER", "ASSERTED", "POSITIVE", "PAST", "SOCIAL_ACK"),
            ("ถ้าสอบไม่ผ่านคงเศร้า", "SADNESS", None, "HYPOTHETICAL", "POSITIVE", None, "SOCIAL_ACK"),
            ("เขาบอกว่าผมเศร้า", "SADNESS", None, "ASSERTED", "POSITIVE", None, "SOCIAL_ACK"),
            ("เสียใจจังที่พลาดรถเที่ยวสุดท้าย", "SADNESS", "SPEAKER", "ASSERTED", "POSITIVE", None,
             "EMPATHETIC_ACK"),
            ("วันนี้สอบผ่านแล้ว! ดีใจจัง 🎉", "JOY", "SPEAKER", "ASSERTED", "POSITIVE", None, "CONGRATULATE"),
            ("ผมเหนื่อยมากกก", "TIREDNESS", "SPEAKER", "ASSERTED", "POSITIVE", None, "EMPATHETIC_ACK"),
            ("เบื่อว่ะ", "BOREDOM", None, "ASSERTED", "POSITIVE", None, "CONTEXT_CLARIFY"),
        )
        for raw, kind, owner, mode, polarity, time, strategy in cases:
            with self.subTest(raw=raw):
                analysis = analyze(raw)
                readings = selected(analysis)
                moods = tuple(mood for reading in readings for mood in reading.affects)
                self.assertEqual(len(moods), 1)
                mood, = moods
                feel = next(item for item in frames(readings) if item.id == mood.frame_id)
                self.assertEqual((mood.kind, role(mood.experiencer), feel.mode, feel.polarity, feel.time),
                                 (kind, owner, mode, polarity, time))
                self.assertEqual(plan_response(analysis).strategy, strategy)

        for raw, expected_aspect in (("ผมชนะอยู่! ดีใจจัง", "ONGOING"),
                                     ("พรุ่งนี้ผมสอบผ่านแล้ว! ดีใจจัง", "COMPLETED"),
                                     ("ผมไม่ได้ชนะ! ดีใจจัง", None)):
            with self.subTest(raw=raw):
                analysis = analyze(raw)
                event = next(frame for frame in frames(selected(analysis))
                             if frame.predicate in ("PASS_EXAM", "WIN"))
                self.assertEqual(event.aspect, expected_aspect)
                self.assertNotEqual(plan_response(analysis).strategy, "CONGRATULATE")

    def test_planner_uses_meaning_and_a_three_response_window(self):
        cases = (
            ("ฉันไม่เสียใจแล้ว", "SOCIAL_ACK", "คลายลง"),
            ("สมมติผมชื่อภพ แต่เพื่อนผมไม่ได้ชื่อจันทร์", "SOCIAL_ACK", "สมมติ"),
            ("ชื่ออะไรนะ", "CONTEXT_CLARIFY", "ชื่อของใคร"),
            ("ผมชื่อปริม?", "CONTEXT_CLARIFY", "ยืนยันชื่อ"),
            ("ทำไม?", "CONTEXT_CLARIFY", "เหตุผล"),
            ("จริงดิ!", "CONTEXT_CLARIFY", "เรื่องไหน"),
            ("งงจัง ตรงขั้นตอนส่งไฟล์", "RELEVANT_FOLLOW_UP", "ส่งไฟล์"),
            ("เมื่อวานส่งรูปให้เพื่อนสองรูป แต่วันนี้ยังไม่ได้ส่งอีกชุด", "SOCIAL_ACK", "อีกชุด"),
            ("เมื่อวานแพรบอกว่าเสียใจ", "SOCIAL_ACK", "เล่า"),
            ("วันนี้ทะเลาะกับเพื่อนมา", "SOCIAL_ACK", "เพื่อน"),
        )
        for raw, strategy, wording in cases:
            with self.subTest(raw=raw):
                plan = plan_response(analyze(raw))
                self.assertEqual(plan.strategy, strategy)
                self.assertIn(wording, plan.text)
        greeting = analyze("หวัดดี")
        first = plan_response(greeting)
        second = plan_response(greeting, recent_variants=(first.variant_id,))
        self.assertNotEqual(first.text, second.text)
        self.assertEqual(second.strategy, first.strategy)
        window = (first.variant_id, "other", "other", "other")
        self.assertEqual(first, plan_response(greeting, recent_variants=window))
        reason = analyze("ทำไม?")
        only = plan_response(reason)
        self.assertEqual(only, plan_response(reason, recent_variants=(only.variant_id,) * 3))

    def test_fresh_compositions_separate_public_roles_and_scope(self):
        cases = (
            ("เมื่อครู่ฉันพูดชื่อผิด ที่จริงฉันชื่อพลอยค่ะ", "NAME", "CORRECT", "SOCIAL_ACK"),
            ("หวัดดีค้าบ 👋", None, "GREET", "SOCIAL_ACK"),
            ("เมื่อวานเพื่อนฉันบอกว่าเบื่อจัง", "REPORT", "STATE", "SOCIAL_ACK"),
            ("เมื่อก่อนฉันเซ็งมาก", "FEEL", "STATE", "SOCIAL_ACK"),
            ("เพื่อนฉันสอบผ่านแล้ว! ดีใจจัง 🎉", "PASS_EXAM", "STATE", "CONTEXT_CLARIFY"),
            ("ผมชนะแล้ว! ดีใจจัง", "WIN", "SHARE", "CONGRATULATE"),
            ("พรุ่งนี้ผมคงเหนื่อยมากกก", "FEEL", "STATE", "SOCIAL_ACK"),
            ("วันนี้ฉันทะเลาะกับเพื่อนมา", "CONFLICT", "STATE", "SOCIAL_ACK"),
            ("งงจังตรงขั้นตอนแนบรูป", "FEEL", "SHARE", "RELEVANT_FOLLOW_UP"),
        )
        for raw, predicate, act, strategy in cases:
            with self.subTest(raw=raw):
                analysis = analyze(raw)
                readings = selected(analysis)
                self.assertIn(act, functions(readings))
                if predicate:
                    self.assertIn(predicate, {item.predicate for item in frames(readings)})
                self.assertEqual(plan_response(analysis).strategy, strategy)
                self.assertEqual(analysis, analyze(raw))
                self.assertFalse(analysis.write_authorized)

    def test_task_difficulty_weather_and_topic_change(self):
        cases = (
            ("ยังส่งไม่ได้เลย", {"STATE"}, "SEND", "RELEVANT_FOLLOW_UP", "ส่ง"),
            ("พยากรณ์อากาศพรุ่งนี้แถวบ้านให้หน่อย", {"REQUEST_ACTION"}, "WEATHER",
             "CAPABILITY_LIMIT", "อากาศ"),
            ("ขอโทษที เมื่อกี้ฉันพิมพ์ผิด", {"APOLOGIZE", "STATE"}, "COMMUNICATION_ERROR",
             "SOCIAL_ACK", "ไม่เป็นไร"),
        )
        for raw, acts, predicate, strategy, includes in cases:
            with self.subTest(raw=raw):
                analysis = analyze(raw)
                readings = selected(analysis)
                self.assertEqual(functions(readings), acts)
                self.assertIn(predicate, {frame.predicate for frame in frames(readings)})
                plan = plan_response(analysis)
                self.assertEqual(plan.strategy, strategy)
                self.assertIn(includes, plan.text)
        raw = "ไม่ใช่แบบนั้น ขอถามเรื่องใหม่ คุณช่วยอะไรได้บ้าง"
        readings = selected(analyze(raw))
        self.assertEqual(functions(readings), {"DENY", "SWITCH_TOPIC", "REQUEST_INFO"})
        self.assertEqual({frame.predicate for frame in frames(readings)}, {"CAPABILITY"})

    def test_report_attribution_rejects_scope_words_as_names(self):
        for raw in ("เมื่อวานไม่ได้บอกว่าเศร้า", "เมื่อวานผมไม่ได้บอกว่าเศร้า",
                    "เมื่อวานเพื่อนอาจบอกว่าเศร้า", "เมื่อวานคนที่นี่บอกว่าเศร้า"):
            with self.subTest(raw=raw):
                readings = selected(analyze(raw))
                for frame in frames(readings):
                    self.assertFalse(frame.predicate == "REPORT" and frame.mode == "ASSERTED"
                                     and frame.polarity == "POSITIVE")
        for raw in ("เมื่อวานข่าวบอกว่าเศร้า", "เมื่อวานแพรบอกว่าเสียใจ"):
            with self.subTest(raw=raw):
                analysis = analyze(raw)
                report = next(frame for frame in frames(selected(analysis)) if frame.predicate == "REPORT")
                actor, = report.arguments
                self.assertEqual(actor.value.status, "UNRESOLVED")
                self.assertTrue(actor.evidence)
                self.assertEqual(plan_response(analysis).strategy, "SOCIAL_ACK")

    def test_unspaced_affect_contrast_keeps_original_evidence(self):
        raw = "ผมเหนื่อยยยแต่ก็เบื่อออ"
        analysis = analyze(raw)
        readings = selected(analysis)
        moods = tuple(mood for reading in readings for mood in reading.affects)
        self.assertEqual([mood.kind for mood in moods], ["TIREDNESS", "BOREDOM"])
        self.assertEqual([role(mood.experiencer) for mood in moods], ["SPEAKER", None])
        for mood, expected in zip(moods, ("เหนื่อยยย", "เบื่อออ")):
            evidence = next(item for item in mood.evidence if item.class_id == "AFFECT")
            self.assertIsNotNone(evidence.raw_span)
            span = evidence.raw_span
            self.assertEqual(raw[span.start:span.end], expected)
            self.assertEqual(evidence.transform_id, "affect.elongated")
        name, = frames(selected(analyze("ผมชื่อเบื่อออ")))
        self.assertEqual(name.arguments[1].value, "เบื่อออ")

    def test_explicit_factual_contrast_is_outside_supposition(self):
        cases = (
            ("สมมติผมชื่อภพ แต่เพื่อนผมไม่ได้ชื่อจันทร์", "ASSERTED"),
            ("สมมติผมชื่อภพ แต่ก็เศร้า", "HYPOTHETICAL"),
            ("ถ้าผมชื่อภพ แต่เพื่อนผมไม่ได้ชื่อจันทร์", "HYPOTHETICAL"),
        )
        for raw, second_mode in cases:
            with self.subTest(raw=raw):
                reading = selected(analyze(raw))
                first, second = frames(reading)
                self.assertEqual((first.mode, second.mode), ("HYPOTHETICAL", second_mode))
                self.assertEqual(first.source, "DIRECT")
