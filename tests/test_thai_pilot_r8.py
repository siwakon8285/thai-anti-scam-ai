"""Independent compositional and experimental-interface checks."""

from io import StringIO
import unittest

from experiments.thai_pilot import Budget, analyze
from tests.thai_pilot_r8_oracle import CASES


class R8Tests(unittest.TestCase):
    def test_development_oracle(self):
        for text, status, acts, frames, relations in CASES:
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, status)
                self.assertEqual(tuple(a.function for a in result.acts), acts)
                self.assertEqual(tuple((f.predicate, f.concept) for f in result.frames), frames)
                self.assertEqual(tuple(r.kind for r in result.relations), relations)

    def test_wh_and_negation_scopes(self):
        for text, slots in (("ใครกินอะไร", ("ACTOR", "THEME")), ("ใครวิ่ง", ("ACTOR",)),
                            ("คุณอ่านอะไร", ("THEME",))):
            with self.subTest(text=text):
                f, = analyze(text).frames
                self.assertEqual(f.requested_roles, slots)
        f, = analyze("พรุ่งนี้ไม่อยากไปเรียนเลย").frames
        self.assertEqual((f.modality, f.negates, f.direction), ("DESIRED", "MODAL", "AWAY"))
        self.assertEqual(analyze("จะไม่เรียน").frames[0].negates, "PREDICATE")
        a = analyze("ไม่เหงาเท่าเมื่อวาน")
        self.assertEqual(a.frames[0].negates, "COMPARISON")
        self.assertEqual(a.frames[1].scope, "COMPARISON_REFERENCE")
        self.assertEqual(a.relations[0].qualifier, "LESS_THAN")

    def test_relations_direction_and_evidence(self):
        a = analyze("  เหนื่อยเพราะวิ่งมา ")
        link, = a.relations
        self.assertEqual((link.source, link.target), (1, 0))
        start, end = link.evidence.raw_span
        self.assertEqual(a.view.raw[start:end], "เพราะ")
        self.assertEqual(link.evidence.mapping, "EXACT")
        self.assertEqual([f.scope for f in analyze("ถ้าสอบผ่านคงดีใจมาก").frames],
                         ["HYPOTHETICAL", "HYPOTHETICAL"])
        a = analyze("พรุ่งนี้ไม่อยากอ่านซุ้บแซ่ก")
        self.assertEqual([a.view.nfc[x:y] for x, y in a.unknown], ["ซุ้บแซ่ก"])
        self.assertIsNone(a.frames[0].object)
        self.assertIn("ซุ้บแซ่ก", a.plan.text)
        # Negation may target either the event or its reason.
        self.assertFalse(analyze("ฉันไม่ได้อ่านเพราะเหนื่อย").relations)

    def test_variation_and_combinations(self):
        for time, tense in (("เมื่อวาน", "PAST"), ("วันนี้", "PRESENT")):
            for verb, concept in (("อ่าน", "READ"), ("กิน", "EAT")):
                for who in ("ใคร", "คัย"):
                    with self.subTest(time=time, verb=verb, who=who):
                        a = analyze(time + who + verb + "อาราย")
                        f, = a.frames
                        self.assertEqual((f.time, f.concept, f.requested_roles), (tense, concept, ("ACTOR", "THEME")))
        self.assertEqual(analyze("เหนื่อยยย").frames[0].expressive, True)
        self.assertFalse(analyze("ชื่อเหนื่อยยย 123").frames)

    def test_scoped_and_multiple_act_planner(self):
        a = analyze("ฉันเหนื่อยและคุณกินอะไร")
        self.assertEqual(a.plan.strategy, "ACKNOWLEDGE_AND_RESPOND")
        self.assertIn("เหนื่อย", a.plan.text)
        self.assertIn("โปรแกรม", a.plan.text)
        a = analyze("ฉันเหนื่อยแต่สนุกดี")
        self.assertIn("เหนื่อย", a.plan.text)
        self.assertIn("สนุก", a.plan.text)
        self.assertNotIn("?", a.plan.text)
        a = analyze("แล้วค่อยเจอกันนะ")
        self.assertEqual(a.frames[0].time, "FUTURE")
        self.assertNotIn("นัดแล้ว", a.plan.text)
        a = analyze("วิ่งมาและไม่เหงาเท่าเมื่อวาน")
        self.assertIn("เหงา", a.plan.text)
        self.assertIn("วิ่ง", a.plan.text)
        self.assertNotIn("บอกลา หรือคุยเรื่องนัดพบ", analyze("โอเคพอละ").plan.text)

    def test_composition_budget_does_not_publish_partial_winner(self):
        a = analyze("เหนื่อยและสนุกและเหงาและเบื่อ", budget=Budget(max_composition_steps=2))
        self.assertEqual(a.status, "ABSTAIN")
        self.assertFalse(a.frames or a.relations)

    def test_interactive_no_cross_line_context(self):
        from experiments.thai_pilot.interactive import run
        result = StringIO()
        run(StringIO("ใครกินอะไร\nโอเค?\n/exit\n"), result)
        output = result.getvalue()
        self.assertIn("EXPERIMENTAL", output)
        self.assertIn('"requested_roles"', output)
        self.assertIn('"CONFIRM"', output)
        self.assertIn('"antecedent_turn_id": null', output)

    def test_aggregate_gold_with_critical_denominators(self):
        from experiments.thai_pilot.evaluate import evaluate
        report = evaluate([{"slice": "C", "turns": [{
            "text": "ใครกินอะไร", "status": "SUPPORTED",
            "frames": [{"requested_roles": ["ACTOR", "THEME"], "actor": None, "modality": "QUESTIONED"}],
        }, {
            "text": "เหนื่อยเพราะวิ่งมา", "relations": [{"kind": "CAUSE", "source": 1, "target": 0}],
        }]}])
        stats = report["slices"]["C"]
        self.assertEqual(stats["pilot"]["MATCH"], 2)
        self.assertEqual(stats["pilot_critical"]["actor"]["correct"], 1)
        self.assertEqual(stats["baseline_critical"]["actor"]["missing"], 1)
        self.assertNotIn("เหนื่อยเพราะวิ่งมา", str(report))
