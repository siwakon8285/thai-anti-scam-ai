"""Public controls for natural variation around clause connectives."""

from unittest import TestCase

from experiments.thai_pilot import analyze


class NaturalThaiR1Tests(TestCase):
    def analyze_linked(self, text):
        return analyze(text, compose_connectives=True)

    def assert_pair(self, text, kind, event):
        result = self.analyze_linked(text)
        self.assertEqual((result.status, result.plan.strategy), ("SUPPORTED", "ACKNOWLEDGE_INDEPENDENT"))
        relation, = result.relations
        self.assertEqual((relation.kind, relation.qualifier, relation.source, relation.target), (kind, None, 0, 1))
        source, target = result.acts
        self.assertLessEqual(source.span[1], relation.evidence.nfc_span[0])
        self.assertLessEqual(relation.evidence.nfc_span[1], target.span[0])
        candidate = result.candidates[result.selected_indices[0]]
        owner = result._sources.registered_owner(candidate)
        grants = result.plan.publication_decision.result.witness
        for act, frame, grant in zip(result.acts, result.frames, grants, strict=True):
            self.assertIs(grant.owner, owner)
            self.assertIs(grant.frame, frame)
            for evidence in frame.evidence:
                self.assertTrue(act.span[0] <= evidence.nfc_span[0] < evidence.nfc_span[1] <= act.span[1])
                self.assertIsNotNone(evidence.raw_span)
                self.assertEqual(text[slice(*evidence.raw_span)], result.view.nfc[slice(*evidence.nfc_span)])
                self.assertTrue(any(edge.evidence is evidence for edge in candidate.lexical_path))
        assessment, = result.plan._assessments
        self.assertIs(assessment.proof.owner, owner)
        self.assertIs(assessment.proof.frame, next(frame for frame in result.frames if frame.assessment))
        frame, = (frame for frame in result.frames if not frame.assessment)
        self.assertEqual((frame.predicate, frame.actor, frame.object, frame.polarity), event)
        cue = "แต่" if kind == "CONTRAST" else "และ"
        self.assertEqual(text[slice(*relation.evidence.raw_span)], cue)
        self.assertIn(f" {cue}", result.plan.text)
        return result

    def test_layout_and_nonquestion_punctuation_keep_explicit_relation(self):
        for cue, kind in (("และ", "COORDINATION"), ("แต่", "CONTRAST")):
            for layout in ("", "  ", "\n", ", ", ". ", "! "):
                text = f"  ผมไม่ได้กินข้าว{layout}{cue}เขาดี  "
                with self.subTest(cue=cue, layout=layout):
                    result = self.assert_pair(text, kind, ("EAT", "SPEAKER", "ข้าว", "NEGATIVE"))
                    self.assertTrue(result.plan.text.index("คุณไม่ได้กินข้าว") < result.plan.text.index("«ดี»"))

    def test_final_markers_and_reviewed_variant_transfer_in_both_orders(self):
        for tail in ("ครับ", "ค่ะ", "นะ", "คับ"):
            clauses = ("เขาไม่ดีครับ", "ผมอ่านหนังสือ" + tail)
            for ordered in (clauses, clauses[::-1]):
                with self.subTest(tail=tail, order=ordered):
                    result = self.assert_pair("แต่".join(ordered), "CONTRAST",
                                              ("DO_ACTIVITY", "SPEAKER", "หนังสือ", "POSITIVE"))
                    self.assertIn("คุณอ่านหนังสือ", result.plan.text)
                    frame, = (frame for frame in result.frames if not frame.assessment)
                    candidate = result.candidates[result.selected_indices[0]]
                    marker, = (edge for edge in candidate.lexical_path if edge.evidence is frame.evidence[-1])
                    self.assertEqual(marker.surface, tail)
                    if tail == "คับ":
                        self.assertEqual((marker.entry.canonical, marker.transform), ("ครับ", "PARTICLE_SPELLING"))

    def test_elliptical_event_does_not_borrow_roles(self):
        result = self.assert_pair("เขาดีแต่ไม่ได้กินครับ", "CONTRAST", ("EAT", None, None, "NEGATIVE"))
        self.assertIn("ที่บอกคือไม่ได้กิน", result.plan.text)
        self.assertNotIn("คนที่พูดถึงไม่ได้กิน", result.plan.text)

    def test_question_unsupported_alias_and_nonboundary_do_not_assert(self):
        for text in ("ผมกินข้าว? แต่เขาดี", "ผมกินข้าวไหมครับแต่เขาดี", "เขาดีคะแต่ผมกินข้าว",
                     "เขาดีแต่ผมกินข้าวคะ", "ผมอ่านแต่หนังสือ", "เขาดีเเต่ผมกินข้าว",
                     "เขาดีนะครับแต่ผมกินข้าว"):
            with self.subTest(text=text):
                result = self.analyze_linked(text)
                self.assertEqual(result.status, "UNSUPPORTED")
                self.assertFalse(result.relations)
                self.assertIsNone(result.plan.publication_decision)

    def test_unknown_ambiguous_and_independent_clause(self):
        unknown = self.analyze_linked("เขาดีครับแต่ซซซ")
        self.assertEqual(unknown.status, "UNSUPPORTED")
        self.assertEqual(tuple(unknown.view.nfc[slice(*span)] for span in unknown.unknown), ("ซซซ",))
        self.assertIsNone(unknown.plan.publication_decision)
        ambiguous = self.analyze_linked("เขาดีครับแต่เขาได้ลามาสองตัว")
        self.assertEqual((ambiguous.status, ambiguous.plan.strategy), ("AMBIGUOUS", "CLARIFY_INDEPENDENT"))
        self.assertNotIn(" แต่", ambiguous.plan.text)
        self.assertIsNotNone(ambiguous.plan.publication_decision.result.witness.frame.assessment)
        independent = self.analyze_linked("เขาดีครับ. ผมเป็นครู")
        self.assertEqual(independent.plan.strategy, "ACKNOWLEDGE_INDEPENDENT")
        self.assertIn(". ", independent.plan.text)
        self.assertNotIn(" และ", independent.plan.text)
