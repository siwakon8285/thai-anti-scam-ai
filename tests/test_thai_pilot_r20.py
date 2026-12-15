"""Public test-first oracle for bounded lexical recovery."""

import unittest

from experiments.thai_pilot import Budget, analyze


class JointLexicalRecoveryTests(unittest.TestCase):
    def test_particle_variation_across_constructions(self):
        for ending in ("คับ", "ค้าบ", "คร้าบ"):
            for clause, act in (("สวัสดี", "GREET"), ("โอเค", "ACKNOWLEDGE"),
                                ("ช่วยแนะนำหน่อย", "REQUEST_ADVICE"),
                                ("เหนื่อยมาก", "STATE"), ("คุณทำอะไรได้", "REQUEST_INFO")):
                with self.subTest(ending=ending, clause=clause):
                    result = analyze(clause + ending)
                    self.assertEqual(result.status, "SUPPORTED")
                    self.assertEqual(result.acts[-1].function, act)
                    self.assertEqual(result.spelling, ())
                    final = result.candidates[result.selected_indices[0]].lexical_path[-1]
                    self.assertEqual((final.surface, final.entry.canonical, final.entry.register),
                                     (ending, "ครับ", "CASUAL"))
                    self.assertIsNotNone(final.transform)

    def test_variation_is_not_a_context_decision(self):
        for ending in ("ครับ", "ค้าบ", "คร้าบ"):
            result = analyze("ดี" + ending)
            self.assertEqual(result.acts[0].function, "SOCIAL_OPEN")
            self.assertIn("UNRESOLVED_SOCIAL_OR_ASSESSMENT", {n.kind for n in result.lexical_notes})
        result = analyze("รองเท้าคับ")
        self.assertEqual(result.status, "UNSUPPORTED")
        self.assertTrue(any(e.surface == "คับ" and e.entry.kind == "QUALITY"
                            and e.entry.status == "LEXICAL_ONLY" for e in result.lexemes))
        self.assertEqual(result.spelling, ())

    def test_resplit_preserves_recognized_fragments(self):
        for surface, canonical, operation, concept in (
            ("คุณทำอไร", "อะไร", "INSERT", "DO"),
            ("ฉันดื่มน้ำช", "น้ำชา", "INSERT", "DRINK"),
            ("ฉันดื่มน้ ำชา", "น้ำชา", "DELETE_SPACE", "DRINK"),
        ):
            with self.subTest(surface=surface):
                result = analyze(surface)
                self.assertEqual(result.status, "SUPPORTED")
                self.assertEqual(result.view.raw, surface)
                self.assertEqual(result.frames[0].concept, concept)
                edit, = (item for item in result.spelling if item.decision == "ACCEPTED")
                self.assertEqual((edit.canonical, edit.edit.operation), (canonical, operation))
                self.assertIn("RESEGMENTED_EDIT", {n.kind for n in result.lexical_notes})

    def test_mixed_edits_and_scoped_composition(self):
        for surface, act in (("วัสดีค้าบ", "GREET"), ("สวสัดีคร้าบ", "GREET"),
                             ("ฉันจะไม่เริ่มอานคร้าบ", "SHARE"),
                             ("เมื่อวานฉันดื่มน้ ำชาช้าค้าบ", "SHARE")):
            with self.subTest(surface=surface):
                result = analyze(surface)
                self.assertEqual(result.status, "SUPPORTED")
                self.assertEqual(result.acts[0].function, act)
                self.assertEqual(len([x for x in result.spelling if x.decision == "ACCEPTED"]), 1)
                if surface.startswith("ฉัน"):
                    frame = result.frames[0]
                    self.assertEqual((frame.actor, frame.concept, frame.polarity), ("SPEAKER", "READ", "NEGATIVE"))
                    self.assertEqual([op.value for op in frame.event.operators], ["INTENDED", "NEGATIVE", "START"])
                if surface.startswith("เมื่อวาน"):
                    frame = result.frames[0]
                    self.assertEqual((frame.time, frame.object, frame.event.modifiers[0].value),
                                     ("PAST", "น้ำชา", "SLOW"))

    def test_controls_and_budget(self):
        for text in ("ฉันดื่มชา", "ฉันดื่มชาน้ำ", "ผมชื่อสวสดี", "คุณทำ 123 อไร", "รองเท้าคับ"):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertFalse(any(edit.decision == "ACCEPTED" for edit in result.spelling))
        anomaly = analyze("ัวสดี")
        self.assertIn("ORPHAN_COMBINING_MARK", {item.kind for item in anomaly.lexical_notes})
        exhausted = analyze("คุณทำอไร", budget=Budget(max_spelling_steps=1))
        self.assertEqual((exhausted.status, exhausted.frames), ("ABSTAIN", ()))
