"""Spelling evidence, semantic controls and resource guards."""

from io import StringIO
import unittest

from experiments.thai_pilot import Budget, ContextCue, analyze
from experiments.thai_pilot.interactive import run
from tests.thai_pilot_r9_oracle import INFORMAL, PRESERVE, RECOVERY


class R9Tests(unittest.TestCase):
    def test_candidate_generation(self):
        for text, canonical, operation, _, _ in RECOVERY:
            with self.subTest(text=text):
                proposals = analyze(text).spelling
                if canonical is None:
                    self.assertFalse(proposals)
                else:
                    self.assertIn((canonical, operation),
                                  {(p.canonical, p.edit.operation) for p in proposals})

    def test_committed_semantics(self):
        for text, canonical, _, concept, function in RECOVERY:
            if canonical is None:
                continue
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                self.assertEqual(tuple(a.function for a in result.acts), (function,))
                self.assertEqual(tuple(f.concept for f in result.frames), (concept,) if concept else ())
                self.assertEqual([p.canonical for p in result.spelling if p.decision == "ACCEPTED"], [canonical])

    def test_informal_variation_and_discourse(self):
        for text, status, acts in INFORMAL:
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, status)
                self.assertEqual(tuple(a.function for a in result.acts), acts)
                self.assertFalse(result.spelling)
        affect, = analyze("วันนี๊เหนื่อยมากกก").frames
        self.assertEqual((affect.time, affect.degree, affect.expressive), ("PRESENT", "HIGH", True))
        event, = analyze("ผ่านแร้ว").frames
        self.assertEqual((event.predicate, event.concept, event.aspect, event.object),
                         ("OUTCOME", "PASS", "COMPLETED", None))
        self.assertEqual(analyze("ขี้เกียจว่ะ").frames[0].register, "CASUAL")

    def test_productive_repetition_and_competing_paths(self):
        for form, concept in (("ท้อออ", "DISCOURAGEMENT"), ("ดีใจจจ", "JOY")):
            for actor, role in (("เขา", "THIRD_PARTY"), ("ฉัน", "SPEAKER")):
                with self.subTest(form=form, actor=actor):
                    result = analyze(actor + "ไม่" + form)
                    frame, = result.frames
                    self.assertEqual((frame.concept, frame.actor, frame.polarity, frame.expressive),
                                     (concept, role, "NEGATIVE", True))
                    self.assertFalse(result.spelling)
        result = analyze("วันนี้เหนื่ยและเจอกัน")
        self.assertEqual(result.status, "AMBIGUOUS")
        self.assertEqual(tuple(frame.concept for frame in result.frames), ("TIREDNESS",))
        self.assertEqual({p.decision for p in result.spelling}, {"COMPETING"})
        self.assertTrue(all(candidate.spelling_variants for candidate in result.candidates))

    def test_negative_controls(self):
        for text, status, obj in PRESERVE:
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, status)
                self.assertFalse(any(p.decision == "ACCEPTED" for p in result.spelling))
                if obj is not None:
                    self.assertEqual(result.frames[0].object, obj)
        self.assertEqual(analyze("ไม่เหงา").frames[0].polarity, "NEGATIVE")
        self.assertEqual(analyze("เหงาไหม").frames[0].modality, "QUESTIONED")

    def test_composition_with_edits(self):
        for prefix, actor, time in (("เมื่อวานเขา", "THIRD_PARTY", "PAST"),
                                    ("วันนี้ฉัน", "SPEAKER", "PRESENT")):
            with self.subTest(prefix=prefix):
                result = analyze(prefix + "ไม่อยากไปสอปและเหนื่ยมาก")
                exam, feel = result.frames
                self.assertEqual((exam.actor, exam.time, exam.polarity, exam.modality, exam.negates,
                                  exam.direction),
                                 (actor, time, "NEGATIVE", "DESIRED", "MODAL", "AWAY"))
                self.assertEqual((feel.actor, feel.concept, feel.degree), (None, "TIREDNESS", "HIGH"))
                self.assertEqual(len([p for p in result.spelling if p.decision == "ACCEPTED"]), 2)
        r = analyze("สอปมา", context=ContextCue("EXPERIENCE_CAUSE", "CAUSE", "t1"))
        self.assertEqual((r.acts[0].function, r.acts[0].antecedent_turn_id), ("SHARE", None))

    def test_ambiguity_and_grammar_rejection(self):
        for text, concept in (("อ่นข้าว", "EAT"), ("อ่นหนังสือ", "READ")):
            # One repair is plausible only where the argument licenses it.
            with self.subTest(text=text):
                result = analyze(text)
                if concept == "READ":
                    self.assertEqual(result.frames[0].concept, concept)
                else:
                    self.assertFalse(result.frames)
                    self.assertIn("REJECTED", {p.decision for p in result.spelling})
        result = analyze("กาน")
        self.assertIn(result.status, ("UNSUPPORTED", "AMBIGUOUS"))
        self.assertFalse(result.frames)

    def test_evidence_and_interactive(self):
        text = "  ไปสอปมา "
        result = analyze(text)
        accepted, = (p for p in result.spelling if p.decision == "ACCEPTED")
        self.assertEqual(result.view.raw, text)
        self.assertEqual(result.view.nfc, "ไปสอปมา")
        self.assertEqual(accepted.surface, "สอป")
        self.assertEqual((accepted.evidence.nfc_span, accepted.evidence.raw_span, accepted.evidence.mapping),
                         ((2, 5), (4, 7), "EXACT"))
        self.assertEqual((accepted.edit.evidence.nfc_span, accepted.edit.before, accepted.edit.after),
                         ((4, 5), "ป", "บ"))
        self.assertIn("ACTIVITY", accepted.rules)
        inserted, = (p for p in analyze("สวสดี").spelling if p.decision == "ACCEPTED")
        self.assertEqual((inserted.edit.evidence.raw_span, inserted.edit.evidence.mapping),
                         (None, "UNAVAILABLE"))
        output = StringIO()
        run(StringIO("ไปสอปมา\n/exit\n"), output)
        self.assertIn('"canonical": "สอบ"', output.getvalue())
        self.assertIn('"decision": "ACCEPTED"', output.getvalue())

    def test_budget_and_long_input(self):
        long = "ฉันอ่านหนังสือและ" * 18 + "วันนี้เหนื่ย"
        result = analyze(long)
        self.assertEqual((result.status, len(result.frames)), ("SUPPORTED", 19))
        self.assertEqual(result.frames[-1].concept, "TIREDNESS")
        self.assertEqual(result, analyze(long))
        limited = analyze(long, budget=Budget(max_spelling_steps=1))
        self.assertEqual((limited.status, limited.issues), ("ABSTAIN", ("CAPACITY_LIMIT",)))
        self.assertFalse(limited.frames or limited.spelling)

    def test_many_recoverable_clauses(self):
        text = "เหนื่ยและ" * 12 + "เหนื่ย"
        result = analyze(text)
        self.assertEqual((result.status, len(result.frames)), ("SUPPORTED", 13))
        self.assertEqual({frame.concept for frame in result.frames}, {"TIREDNESS"})
        self.assertEqual(sum(p.decision == "ACCEPTED" for p in result.spelling), 13)

    def test_versioned_evaluation(self):
        from experiments.thai_pilot.evaluate import evaluate
        records = [{"slice": "A", "turns": [
            {"text": "สอปมา", "status": "SUPPORTED", "frames": [{"concept": "EXAM"}],
             "spelling": [{"start": 0, "end": 3, "canonical": "สอบ"}]},
            {"text": "ไม่เหงา", "status": "SUPPORTED", "frames": [{"polarity": "NEGATIVE"}], "spelling": []},
        ]}]
        report = evaluate(records, protocol=3)
        self.assertEqual(report["protocol"], "thai-pilot-evaluation.3")
        stats = report["slices"]["A"]
        self.assertEqual(stats["pilot_spelling"]["exact_turns"], 2)
        self.assertEqual(stats["pilot_spelling"]["negative_control_turns"], 1)
        self.assertEqual(stats["pilot_semantic"]["correct_fields"], 2)
        self.assertNotIn("สอปมา", str(report))
        with self.assertRaises(ValueError):
            evaluate(records)
