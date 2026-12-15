"""Frozen public and publication oracles for help speech acts."""

from dataclasses import replace
import unittest

from experiments.thai_pilot import analyze
from experiments.thai_pilot.model import Budget, ContextCue
from experiments.thai_pilot.planner import plan
from experiments.thai_pilot.source_binding import CandidateOwner, admit_candidate, candidate_is_admitted


class HelpCompositionTests(unittest.TestCase):
    def assert_help(self, text, act, actor, recipient, modality, strategy, *,
                    ability=False, negates=None, softener=False, register="UNMARKED", answer=None):
        analysis = analyze(text)
        self.assertEqual(analysis.status, "SUPPORTED", analysis.issues)
        frame, = analysis.frames
        selected_act, = analysis.acts
        self.assertEqual((frame.predicate, frame.concept, frame.scope), ("DO_ACTIVITY", "HELP", "DIRECT"))
        self.assertEqual((frame.actor, frame.recipient_label, frame.object), (actor, recipient, None))
        self.assertEqual((frame.modality, frame.ability, frame.negates, frame.register),
                         (modality, ability, negates, register))
        self.assertEqual(frame.embedded_modality, "ABLE" if ability and modality in ("QUESTIONED", "REQUESTED") else None)
        self.assertEqual(frame.polarity, "NEGATIVE" if negates else "POSITIVE")
        self.assertEqual(selected_act.function, act)
        self.assertEqual(analysis.plan.strategy, strategy)
        if answer is not None:
            self.assertIn(answer, analysis.plan.text)
        if act in ("REQUEST_ACTION", "CONFIRM"):
            role = "THEME" if act == "REQUEST_ACTION" else "VALUE"
            self.assertEqual((frame.requested_role, frame.requested_roles), (role, (role,)))
        index, = analysis.selected_indices
        candidate = analysis.candidates[index]
        path = tuple(edge for edge in candidate.lexical_path if edge.entry.kind != "SPACE")
        self.assertEqual(frame.evidence, tuple(edge.evidence for edge in path))
        self.assertTrue(all(item is edge.evidence for item, edge in zip(frame.evidence, path)))
        self.assertEqual(selected_act.span, (path[0].start, path[-1].end))
        head, = (edge for edge in path if edge.entry.concept == "HELP")
        self.assertEqual((head.entry.kind, head.entry.sense_id, head.entry.source),
                         ("VERB", "r28.help.sense", "R28_PROJECT_RESOURCE"))
        for edge in path:
            self.assertEqual(text[slice(*edge.evidence.raw_span)], edge.surface)
        marks = tuple(mark for mark in candidate.pragmatics if mark.function == "REQUEST_SOFTENER")
        self.assertEqual(len(marks), int(softener))
        if softener:
            marker, = (edge for edge in path if edge.entry.kind == "REQUEST_SOFTENER")
            self.assertIs(marks[0].evidence[0], marker.evidence)
            self.assertEqual(marks[0].sense_ids, (marker.entry.sense_id,))
        if register == "POLITE":
            self.assertEqual(path[-1].entry.kind, "PARTICLE")
        decision = analysis.plan.publication_decision
        self.assertEqual(decision.result.status, "ACCEPTED")
        grant = decision.result.witness
        self.assertTrue(candidate_is_admitted(grant.owner))
        self.assertIs(grant.owner.candidate, candidate)
        self.assertIs(grant.frame, frame)
        self.assertIs(decision.selected_projection, frame)
        return analysis

    def test_positive_family(self):
        for case, text, ability, softener, register in (
            ("P1", "คุณช่วยผมได้ไหม", True, False, "UNMARKED"),
            ("P2", "คุณช่วยผมหน่อย", False, True, "UNMARKED"),
            ("P3", "คุณช่วยผมหน่อยได้ไหม", True, True, "UNMARKED"),
            ("P4", "คุณช่วยผมหน่อยได้ไหมครับ", True, True, "POLITE"),
        ):
            with self.subTest(case=case):
                result = self.assert_help(text, "REQUEST_ACTION", "ADDRESSEE", "SPEAKER", "REQUESTED",
                                          "CLARIFY_REQUEST_THEME", ability=ability, softener=softener, register=register,
                                          answer="ให้ผมช่วยเรื่องอะไร")
                self.assertEqual(result.sufficiency.answer, "NEEDS_TOPIC")
        with self.subTest(case="P5"):
            self.assert_help("คุณช่วยเขาได้ไหม", "CONFIRM", "ADDRESSEE", "THIRD_PARTY", "QUESTIONED",
                             "CLARIFY_HELP_CAPABILITY", ability=True, answer="ช่วยคนที่พูดถึง")
        with self.subTest(case="P6"):
            self.assert_help("ผมช่วยคุณได้ไหม", "OFFER_ACTION", "SPEAKER", "ADDRESSEE", "QUESTIONED",
                             "ACKNOWLEDGE_HELP_OFFER", ability=True, answer="เสนอจะช่วยผม")

    def test_negative_controls(self):
        with self.subTest(case="N1"):
            self.assert_help("คุณไม่ช่วยผม", "SHARE", "ADDRESSEE", "SPEAKER", "ASSERTED",
                             "ACKNOWLEDGE_HELP_EVENT", negates="PREDICATE", answer="ผมไม่ช่วยคุณ")
        with self.subTest(case="N2"):
            self.assert_help("คุณช่วยผมไม่ได้", "SHARE", "ADDRESSEE", "SPEAKER", "ABLE",
                             "ACKNOWLEDGE_HELP_EVENT", ability=True, negates="MODAL", answer="ผมช่วยคุณไม่ได้")
        with self.subTest(case="N3"):
            result = analyze("คุณช่วยได้ไหม")
            frame, = result.frames
            self.assertEqual((result.status, result.acts[0].function, result.plan.strategy),
                             ("SUPPORTED", "CONFIRM", "SKILL_LIMIT"))
            self.assertEqual((frame.predicate, frame.concept, frame.actor, frame.recipient_label, frame.ability),
                             ("SKILL", "HELP", "ADDRESSEE", None, True))
        with self.subTest(case="N4"):
            result = analyze("ช่วยผมหน่อย", context=ContextCue("EXPERIENCE_CAUSE", "CAUSE", "previous"))
            self.assertEqual((result.status, result.frames, result.acts, result.candidates),
                             ("UNSUPPORTED", (), (), ()))
            self.assertTrue(any(edge.entry.concept == "SPEAKER" for edge in result.lexemes))
            self.assertIsNone(result.plan.publication_decision)
        with self.subTest(case="N5"):
            self.assert_help("คุณช่วยเขาหน่อยได้ไหม", "REQUEST_ACTION", "ADDRESSEE", "THIRD_PARTY", "REQUESTED",
                             "CLARIFY_REQUEST_THEME", ability=True, softener=True, answer="ช่วยคนที่พูดถึง")

    def test_transfer_across_pronouns_and_constructions(self):
        for case, text, act, actor, recipient, modal, strategy, options in (
            ("T1", "คุณ ช่วย ฉัน หน่อย ได้ หรือเปล่า คะ", "REQUEST_ACTION", "ADDRESSEE", "SPEAKER", "REQUESTED",
             "CLARIFY_REQUEST_THEME", dict(ability=True, softener=True, register="POLITE")),
            ("T2", "ฉันช่วยคุณได้?", "OFFER_ACTION", "SPEAKER", "ADDRESSEE", "QUESTIONED",
             "ACKNOWLEDGE_HELP_OFFER", dict(ability=True)),
            ("T3", "เขาช่วยฉันได้ไหม", "CONFIRM", "THIRD_PARTY", "SPEAKER", "QUESTIONED",
             "HELP_CONFIRM_LIMIT", dict(ability=True, answer="คนที่พูดถึงช่วยคุณได้")),
            ("T4", "เขาช่วยฉันไม่ไหว", "SHARE", "THIRD_PARTY", "SPEAKER", "ABLE",
             "ACKNOWLEDGE_HELP_EVENT", dict(ability=True, negates="MODAL", answer="คนที่พูดถึงช่วยคุณไม่ได้")),
            ("T5", "ฉันจะไม่ช่วยคุณ", "SHARE", "SPEAKER", "ADDRESSEE", "INTENDED",
             "ACKNOWLEDGE_HELP_EVENT", dict(negates="PREDICATE", answer="คุณจะไม่ช่วยผม")),
            ("T6", "เขาช่วยฉัน", "SHARE", "THIRD_PARTY", "SPEAKER", "ASSERTED",
             "ACKNOWLEDGE_HELP_EVENT", dict(answer="คนที่พูดถึงช่วยคุณ")),
            ("T7", "เขาไม่ช่วยฉันหรือเปล่า", "CONFIRM", "THIRD_PARTY", "SPEAKER", "QUESTIONED",
             "HELP_CONFIRM_LIMIT", dict(negates="PREDICATE", answer="คนที่พูดถึงไม่ช่วยคุณ")),
        ):
            with self.subTest(case=case):
                self.assert_help(text, act, actor, recipient, modal, strategy, **options)

    def test_legacy_senses_and_unlicensed_combinations(self):
        for case, text, act, sense in (
            ("L1", "คุณช่วยผมอะไรได้", "REQUEST_INFO", "r28.help.sense"),
            ("L2", "คุณช่วยอะไรผมได้", "REQUEST_INFO", "r28.help.sense"),
            ("L3", "ช่วยแนะนำหนังสือหน่อย", "REQUEST_ADVICE", "r17.help.sense"),
        ):
            with self.subTest(case=case):
                result = analyze(text)
                self.assertEqual((result.status, result.acts[0].function), ("SUPPORTED", act))
                candidate = result.candidates[result.selected_indices[0]]
                self.assertEqual([edge.entry.sense_id for edge in candidate.lexical_path
                                  if edge.entry.concept == "HELP"], [sense])
        for case, text in (
            ("L4", "คุณอ่านผมหน่อยได้ไหม"),
            ("L5", "คุณช่วยผมได้หน่อยไหม"),
            ("L6", "คุณช่วยผมหน่อย ซซซ"),
            ("L7", 'เขาบอกว่า"คุณช่วยผมหน่อย"'),
        ):
            with self.subTest(case=case):
                result = analyze(text)
                self.assertNotIn("REQUEST_ACTION", [act.function for item in result.candidates for act in item.acts])
                self.assertNotEqual(result.plan.strategy, "CLARIFY_REQUEST_THEME")

    def test_publication_rejects_foreign_path_and_detached_projection(self):
        first = analyze("คุณช่วยผมหน่อย")
        second = analyze("คุณช่วยผมหน่อย")
        self.assertEqual((first.status, second.status), ("SUPPORTED", "SUPPORTED"))
        candidate = first.candidates[first.selected_indices[0]]
        foreign = second.candidates[second.selected_indices[0]]
        origin = first.plan.publication_decision.result.witness.origin
        issue, _ = admit_candidate(CandidateOwner(origin, replace(candidate, lexical_path=foreign.lexical_path)))
        self.assertEqual(issue, "FOREIGN_LEXICAL_PATH")
        selection = first._sources.select((candidate,))
        for case, frames, acts in (
            ("O1", (replace(first.frames[0]),), first.acts),
            ("O2", first.frames, (replace(first.acts[0]),)),
            ("O3", second.frames, second.acts),
        ):
            with self.subTest(case=case):
                result = plan(first.view, first.status, (candidate,), frames, acts, (), _selection=selection)
                self.assertEqual(result.strategy, "ABSTAIN")
                self.assertNotIn("เรื่องอะไร", result.text)

    def test_search_limit_cannot_publish_help(self):
        result = analyze("คุณช่วยผมหน่อยได้ไหม", budget=Budget(max_edges=1))
        self.assertEqual((result.status, result.plan.strategy, result.frames), ("ABSTAIN", "ABSTAIN", ()))
        self.assertIsNone(result.plan.publication_decision)
