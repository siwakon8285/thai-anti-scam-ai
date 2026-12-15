"""Test-first public controls for clause diagnostics and clarification."""

from io import StringIO
import unittest
from unittest.mock import patch

from experiments import thai_pilot as pilot
from experiments.thai_pilot import Budget, analyze, grammar, planner
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.lexicon import edge_is_issued, lattice_snapshot


class PartialDiagnosticsTests(unittest.TestCase):
    def test_complete_clause_survives_bare_oov_in_either_order(self):
        original = grammar._assessment_reading
        for text, span, unknown in (
            ("เขาไม่ดี. ฬฬฬ", (0, 8), (10, 13)),
            ("ฬฬฬ. เขาไม่ดี", (5, 13), (0, 3)),
            ("ผมเป็นครูไม่ดี.ซซซ", (0, 14), (15, 18)),
        ):
            with (self.subTest(text=text),
                patch.object(grammar, "_assessment_reading", wraps=grammar._assessment_reading) as produce,
                patch.object(planner, "assessment_clause", wraps=planner.assessment_clause) as render,
                patch.object(pilot, "plan", wraps=planner.plan) as plan_call,
            ):
                issued = []

                def observe(tokens):
                    readings = original(tokens)
                    issued.extend(readings)
                    return readings

                produce.side_effect = observe
                result = analyze(text)
                self.assertEqual((result.status, result.unknown), ("UNSUPPORTED", (unknown,)))
                self.assertEqual((result.frames, result.candidates, result.selected_indices, result.relations),
                                 ((), (), (), ()))
                self.assertIsNone(result.plan.publication_decision)
                self.assertFalse(result.plan.basis)
                render.assert_not_called()
                self.assertTrue(hasattr(result, "clause_diagnostics"), "missing producer-backed clause diagnostics")
                diagnostic, = result.clause_diagnostics
                self.assertEqual(diagnostic.span.nfc_span, span)
                self.assertEqual(diagnostic.span.raw_span, span)
                self.assertFalse(diagnostic.unknown)
                self.assertEqual(diagnostic.frames[0].object, "ครู" if "ครู" in text else None)
                self.assertIsNotNone(diagnostic.frames[0].assessment)
                self.assertTrue(any(diagnostic.frames is reading.frames and diagnostic.acts is reading.acts
                                    for reading in issued))
                selection = plan_call.call_args.kwargs["_selection"]
                self.assertIs(selection.origin, result._sources.origin)
                self.assertIs(selection.origin.view, result.view)
                self.assertFalse(selection.owners)
                snapshot = lattice_snapshot(result.view)
                self.assertTrue(all(edge_is_issued(edge, result.view, snapshot) for edge in diagnostic.lexical_path))
                self.assertTrue(any(edge is diagnostic.boundary for edge in diagnostic.lexical_path))
                self.assertEqual(diagnostic.boundary.surface, ".")

    def test_unresolved_endpoint_and_assessment_retain_separate_meanings(self):
        for known, fragment in (("เขาไม่ดี", "เขาอ่านฬฬฬ"), ("ผมเป็นครูไม่ดี", "เขาเขียนซซซ")):
            for text in (f"{known}. {fragment}", f"{fragment}.{known}"):
                with (self.subTest(text=text),
                    patch.object(planner, "_reported_clause", wraps=planner._reported_clause) as report,
                    patch.object(planner, "assessment_clause", wraps=planner.assessment_clause) as assessment,
                ):
                    result = analyze(text)
                    self.assertEqual((result.status, result.plan.strategy), ("UNSUPPORTED", "UNSUPPORTED"))
                    self.assertIsNone(result.plan.publication_decision)
                    report.assert_not_called()
                    assessment.assert_not_called()
                    self.assertTrue(hasattr(result, "clause_diagnostics"), "missing producer-backed clause diagnostics")
                    self.assertEqual({f.predicate for d in result.clause_diagnostics for f in d.frames},
                                     {"ATTRIBUTE", "DO_ACTIVITY"})
                    activity, = (d for d in result.clause_diagnostics if d.frames[0].predicate == "DO_ACTIVITY")
                    self.assertIsNone(activity.frames[0].object)
                    self.assertEqual(tuple(piece.nfc_span for piece in activity.unknown), result.unknown)

    def test_licensed_fragment_retains_assessment_proof_in_either_order(self):
        for text in ("เขาไม่ดี. ฉันอ่านฬฬฬแล้ว", "ฉันอ่านฬฬฬแล้ว. เขาไม่ดี",
                     "ฉันมาจากฬฬฬแล้ว. ผมเป็นครูไม่ดี", "ผมเป็นครูไม่ดี. ฉันมาจากฬฬฬแล้ว"):
            with self.subTest(text=text):
                result = analyze(text)
                receipt, = result.plan._assessments
                grant = result.plan.publication_decision.result.witness
                self.assertEqual(result.status, "PARTIAL")
                self.assertIs(grant.owner, receipt.proof.owner)
                self.assertIs(grant.frame, result.frames[0])
                self.assertIn("owner.relations", result.plan.basis)
                self.assertFalse(getattr(result, "clause_diagnostics", ()))

    def test_diagnostic_boundary_requires_a_supported_shape(self):
        for text in ("เขาไม่ฬฬฬดี", "เขาไม่ดี, ฬฬฬ", "เขาไม่ดี... ฬฬฬ",
                     "เขาไม่ดี.ฬฬฬ.เขาอ่าน", "เขาพูดว่า“เขาไม่ดี. ฬฬฬ”", ". อ่านฬฬฬ",
                     "เขาไม่ดี. 3.14", "เขาไม่ดี. https://example.invalid/a.b"):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertFalse(getattr(result, "clause_diagnostics", ()))
                self.assertIsNone(result.plan.publication_decision)
        limited = analyze("เขาไม่ดี. ฬฬฬ", budget=Budget(max_edges=1))
        self.assertEqual(limited.status, "ABSTAIN")
        self.assertFalse(getattr(limited, "clause_diagnostics", ()))

    def test_same_clause_competing_actors_ask_about_referent(self):
        for text in ("แกเหนื่อยมากฬฬฬ", "แกอ่านฬฬฬ", "แกไม่อ่านซซซ"):
            with (self.subTest(text=text),
                patch.object(pilot, "plan", wraps=planner.plan) as choose,
                patch.object(planner, "_reported_clause", wraps=planner._reported_clause) as render,
            ):
                result = analyze(text)
                selection = choose.call_args.kwargs["_selection"]
                owners = selection.admitted_owners(result.view)
                self.assertEqual(len(owners), 2)
                self.assertEqual({o.candidate.frames[0].actor for o in owners}, {"ADDRESSEE", "THIRD_PARTY"})
                self.assertTrue(all(o.candidate.unknown == result.unknown for o in owners))
                self.assertEqual((result.status, result.plan.strategy), ("AMBIGUOUS", "CLARIFY_REFERENT"))
                self.assertIn("หมายถึงผมหรือคนอื่น", result.plan.text)
                self.assertIsNone(result.plan.publication_decision)
                render.assert_not_called()

    def test_path_order_does_not_change_clarification_or_diagnostic_claims(self):
        original = pilot.paths

        def reverse_paths(*args, **kwargs):
            return iter(reversed(tuple(original(*args, **kwargs))))

        for text in ("เขาไม่ดี.ฬฬฬ", "ฬฬฬ.เขาไม่ดี", "แกเหนื่อยมากฬฬฬ", "แกอ่านฬฬฬ"):
            with self.subTest(text=text):
                forward = analyze(text)
                with patch.object(pilot, "paths", side_effect=reverse_paths):
                    reverse = analyze(text)
                self.assertEqual((forward.status, forward.plan.strategy, forward.plan.text, forward.unknown),
                                 (reverse.status, reverse.plan.strategy, reverse.plan.text, reverse.unknown))
                if text.startswith("แก"):
                    self.assertEqual(forward.plan.strategy, "CLARIFY_REFERENT")
                    self.assertEqual({f.actor for c in reverse.candidates for f in c.frames},
                                     {"ADDRESSEE", "THIRD_PARTY"})
                else:
                    self.assertTrue(hasattr(forward, "clause_diagnostics"))
                    self.assertTrue(forward.clause_diagnostics)
                    self.assertEqual(set(forward.clause_diagnostics), set(reverse.clause_diagnostics))

    def test_stop_close_and_scoped_unknown_controls(self):
        for text, status, strategy in (
            ("หยุด", "AMBIGUOUS", "CLARIFY"),
            ("หยุดเรื่องนี้", "SUPPORTED", "STOP_TOPIC"),
            ("ลาก่อน", "SUPPORTED", "CLOSE"),
            ("จบแค่นี้ก่อน", "UNSUPPORTED", "UNSUPPORTED"),
            ("แกไม่ชอบฬฬฬ", "UNSUPPORTED", "UNSUPPORTED"),
            ("เขาบอกว่าแกเหนื่อยมากฬฬฬ", "UNSUPPORTED", "UNSUPPORTED"),
            ("ฉันเริ่มอ่านช้า", "AMBIGUOUS", "CLARIFY_EVENT"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual((result.status, result.plan.strategy), (status, strategy))
                self.assertEqual("จบบทสนทนา" in result.plan.text, text == "หยุด")

    def test_diagnostics_and_clarification_remain_local_to_session(self):
        first = new_session("partial-a")
        second = new_session("partial-b")
        for session, text, strategy in (
            (first, "  เขาไม่ดี.ฬฬฬ  ", "UNSUPPORTED"),
            (second, "แกอ่านฬฬฬ", "CLARIFY_REFERENT"),
        ):
            with self.subTest(text=text):
                sink = StringIO()
                result = step(session, text, write=sink.write, flush=sink.flush)
                self.assertEqual(result.publication, "PUBLISHED")
                self.assertIs(result.state.memory, session.memory)
                self.assertEqual((result.strategy, sink.getvalue()), (strategy, result.analysis.plan.text))
                self.assertIsNone(result.analysis.plan.publication_decision)
                if session is first:
                    self.assertTrue(hasattr(result.analysis, "clause_diagnostics"))
                    diagnostic, = result.analysis.clause_diagnostics
                    self.assertEqual((diagnostic.span.nfc_span, diagnostic.span.raw_span), ((0, 8), (2, 10)))
