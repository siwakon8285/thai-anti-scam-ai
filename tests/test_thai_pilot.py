"""Test-first R7 behavior via the isolated public interfaces."""

from dataclasses import FrozenInstanceError
from io import StringIO
from itertools import product
import unittest

from tests.thai_pilot_oracle import GROUPS
from thai_ai import conversation


class PilotTests(unittest.TestCase):
    def test_oracle_groups(self):
        from experiments.thai_pilot import analyze
        for group, cases in GROUPS.items():
            for text, status, frame, acts in cases:
                with self.subTest(group=group, text=text):
                    result = analyze(text)
                    self.assertEqual(result.status, status)
                    self.assertEqual(tuple(act.function for act in result.acts), acts)
                    if frame:
                        self.assertTrue(result.frames)
                        self.assertEqual({k: getattr(result.frames[0], k) for k in frame}, frame)
                    else:
                        self.assertFalse(result.frames)

    def test_local_unicode_mapping(self):
        from experiments.thai_pilot.orthography import view
        for raw, nfc, span, expected, mapping in (
            ("  🐱 กุ้ง ", "🐱 กุ้ง", (0, 1), (2, 3), "EXACT"),
            ("  🐱 กุ้ง ", "🐱 กุ้ง", (2, 5), (4, 7), "COVERING"),
            ("  🐱 กุ้ง ", "🐱 กุ้ง", (2, 4), (4, 7), "COVERING"),
            ("รอ e\u0301", "รอ é", (3, 4), (3, 5), "COVERING"),
            ("รอ \u0344", "รอ \u0308\u0301", (3, 4), None, "UNAVAILABLE"),
            ("각", "각", (0, 1), (0, 3), "COVERING"),
            (" กุ้ง ", "กุ้ง", (0, 0), None, "UNAVAILABLE"),
        ):
            with self.subTest(raw=raw, span=span):
                text = view(raw)
                evidence = text.span(*span)
                self.assertEqual((text.raw, text.nfc), (raw, nfc))
                self.assertEqual((evidence.raw_span, evidence.mapping), (expected, mapping))
        with self.assertRaises(ValueError):
            view("ดี").span(0, 4)

    def test_clusters_and_alternative_lexemes(self):
        from experiments.thai_pilot import analyze
        from experiments.thai_pilot.orthography import view
        self.assertEqual(view("เก่ง 🐱").clusters[0].text, "เก่")
        self.assertIn("TONE", view("เก่ง").clusters[0].classes)
        result = analyze("ไรฝุ่น")
        options = {(x.surface, x.entry.kind) for x in result.lexemes}
        self.assertLessEqual({("ไร", "WH"), ("ไร", "NOUN"), ("ไรฝุ่น", "NOUN")}, options)
        self.assertEqual(result.status, "UNSUPPORTED")

    def test_lexical_boundary_and_raw_evidence_oracle(self):
        from experiments.thai_pilot import analyze
        result = analyze("  เพื่อนคุณกินอะไร ")
        expected = {("เพื่อน", (0, 6), (2, 8)), ("คุณ", (6, 9), (8, 11)),
                    ("กิน", (9, 12), (11, 14)), ("อะไร", (12, 16), (14, 18))}
        seen = {(item.surface, item.evidence.nfc_span, item.evidence.raw_span)
                for item in result.lexemes if item.evidence.mapping == "EXACT"}
        self.assertLessEqual(expected, seen)

    def test_systematic_activity_products_preserve_role_time_and_polarity(self):
        from experiments.thai_pilot import analyze
        # Both orders are grammatical Thai readings, with actor-first carrying
        # a more topical register. The semantic oracle does not require that
        # two different orders have identical discourse emphasis.
        for (subject, actor), (when, time), (verb, activity), actor_first, negative in product(
            (("ฉัน", "SPEAKER"), ("เพื่อนผม", "THIRD_PARTY")),
            (("เมื่อวาน", "PAST"), ("วันนี้", "PRESENT")),
            (("เรียน", "LEARN"), ("สอบ", "EXAM")),
            (False, True), (False, True),
        ):
            prefix = subject + when if actor_first else when + subject
            text = prefix + ("ไม่ได้ไป" + verb if negative else "ไป" + verb + "มา")
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertEqual((frame.concept, frame.actor, frame.time), (activity, actor, time))
                self.assertEqual((frame.polarity, frame.aspect),
                                 ("NEGATIVE", None) if negative else ("POSITIVE", "PRIOR"))

    def test_variants_preserve_surface_and_opaque_values(self):
        from experiments.thai_pilot import analyze
        result = analyze("ฉันเหนื่อยมากกกกคับ")
        variant = next(x for x in result.lexemes if x.surface == "มากกกก")
        self.assertEqual((variant.entry.canonical, variant.transform), ("มาก", "ELONGATED_DEGREE"))
        self.assertTrue(any(x.surface == "คับ" and x.entry.register == "CASUAL" for x in result.lexemes))
        for text in ("ผมชื่อมากกก", "ชื่อกุ้ง", "ID123", "๑๒๓", "รุ่นกกก256",
                     "เขาบอกว่า “ผมชื่อมากกก”"):
            with self.subTest(text=text):
                analysis = analyze(text)
                self.assertFalse(analysis.frames)
                self.assertFalse(any(x.transform for x in analysis.lexemes))
                self.assertEqual(analysis.view.raw, text)

    def test_unknown_and_ambiguity(self):
        from experiments.thai_pilot import analyze
        result = analyze("วันนี้เหนื่อยซุ้บแซ่ก")
        self.assertEqual(tuple(result.view.nfc[a:b] for a,b in result.unknown), ("ซุ้บแซ่ก",))
        self.assertEqual(result.plan.strategy, "CLARIFY")
        self.assertIn("ซุ้บแซ่ก", result.plan.text)
        self.assertEqual({c.acts[-1].function for c in analyze("เออ ๆ เจอกัน").candidates},
                         {"CLOSE", "STATE"})
        result = analyze("กินน้ำ")
        self.assertTrue(result.frames)
        self.assertFalse(analyze("กินน้ำใจ").frames)

    def test_lexical_scope_and_semantic_guards(self):
        from experiments.thai_pilot import analyze
        for text in ("พรุ่งนี้ไม่กินไร", "ฉันเหนื่อย123", "ไม่เจอกัน", "ทำไรมาอยู่"):
            with self.subTest(text=text):
                self.assertEqual(analyze(text).status, "UNSUPPORTED")
        for text, concept in (("ทำงาน", "WORK"), ("ทำ งาน", "WORK"), ("ทำอาหาร", "COOK")):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                self.assertEqual(result.frames[0].concept, concept)
        self.assertEqual(analyze("พรุ่งนี้จะไม่สอบ").plan.strategy, "ACKNOWLEDGE_SCOPED")
        for text, predicate in (("คุณทำอะไรได้", "CAPABILITY"), ("พรุ่งนี้กินอะไรได้", "EAT"),
                                ("เพื่อนผมทำอะไรได้", "DO_ACTIVITY")):
            with self.subTest(text=text):
                self.assertEqual(analyze(text).frames[0].predicate, predicate)

    def test_scope_and_no_fabricated_actor(self):
        from experiments.thai_pilot import analyze
        result = analyze("เขาพูดว่า “ฉันเหนื่อย”")
        self.assertEqual([(x.predicate, x.scope) for x in result.frames],
                         [("REPORT", "DIRECT"), ("FEEL", "QUOTED")])
        self.assertIsNone(result.frames[1].actor)
        self.assertNotEqual(result.plan.strategy, "ACKNOWLEDGE_AFFECT")
        result = analyze("ถ้าพรุ่งนี้ต้องสอบคงเหนื่อยมาก")
        self.assertEqual([x.scope for x in result.frames], ["HYPOTHETICAL", "HYPOTHETICAL"])
        self.assertEqual([x.concept for x in result.frames], ["EXAM", "TIREDNESS"])

    def test_determinism_and_budgets(self):
        from experiments.thai_pilot import Budget, analyze
        result = analyze("วันนี้ฉันไปเรียนมา")
        self.assertEqual(result, analyze("วันนี้ฉันไปเรียนมา"))
        with self.assertRaises(FrozenInstanceError):
            result.status = "SUPPORTED"
        for budget in (Budget(max_chars=2), Budget(max_edges=1), Budget(max_paths=1)):
            with self.subTest(budget=budget):
                result = analyze("ไรฝุ่น", budget=budget)
                self.assertTrue(result.truncated)
                self.assertEqual(result.status, "ABSTAIN")
                self.assertIn("CAPACITY_LIMIT", result.issues)
                self.assertFalse(result.frames)

    def test_published_context_only(self):
        from experiments.thai_pilot import analyze, context_from_turn
        c = conversation
        state = c.new_conversation(session_id="pilot")
        first = c.TurnKey("pilot", 0, 1)
        proposal = c.prepare_turn("วันนี้เหนื่อย", state, key=first)
        accepted = c.accept_turn(state, proposal, key=first)
        key = c.TurnKey("pilot", 0, 2)
        failed = c.deliver_reply(accepted.state, accepted.ticket, write=lambda _: 0, flush=self.fail)
        self.assertIsNone(context_from_turn(failed.state, key=key))
        sink = StringIO()
        pub = c.deliver_reply(accepted.state, accepted.ticket, write=sink.write, flush=sink.flush)
        self.assertEqual(pub.status, "PUBLISHED")
        context = context_from_turn(pub.state, key=key)
        for text, expected in (("สอบมาครับ", "t1"), ("พรุ่งนี้จะสอบ", None), ("เพื่อนผมสอบมา", None),
                               ("ไม่ได้สอบมา", None), ("โอเค", None)):
            with self.subTest(text=text):
                result = analyze(text, context=context)
                self.assertEqual(result.acts[0].antecedent_turn_id, expected)
        self.assertEqual(analyze("สอบมาครับ").acts[0].function, "SHARE")
        reset = c.reset_conversation(pub.state)
        self.assertIsNone(context_from_turn(reset, key=c.TurnKey("pilot", 1, 2)))

    def test_shadow_scores_same_input_without_exporting_text(self):
        from experiments.thai_pilot.evaluate import evaluate, shadow
        turns = tuple(shadow(("วันนี้เหนื่อย", "สอบมาครับ")))
        self.assertEqual(turns[1].pilot.acts[0].antecedent_turn_id, "t1")
        self.assertEqual(turns[1].baseline.resolution.antecedent_turn_id, "t1")
        report = evaluate([{"slice": "B", "turns": [{
            "text": "พรุ่งนี้ทำไร", "status": "SUPPORTED", "acts": ["REQUEST_INFO"],
            "frames": [{"predicate": "DO_ACTIVITY", "time": "FUTURE"}],
        }]}])
        self.assertEqual(report["slices"]["B"]["pilot"]["MATCH"], 1)
        self.assertEqual(report["slices"]["B"]["baseline"]["UNSUPPORTED"], 1)
        self.assertNotIn("พรุ่งนี้ทำไร", str(report))
