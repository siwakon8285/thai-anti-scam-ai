"""Publication oracles for diagnostic owners at Pilot handoff boundaries."""

from dataclasses import fields, replace
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import edge_is_issued
from experiments.thai_pilot.model import AssessedFrame, Frame
from experiments.thai_pilot.source_binding import (
    AnalysisSources, CandidateOwner, SourceSelection, _assessment_proposal, issue_candidate, owner_invocation,
)

from .test_thai_pilot_graph_authority_detached_selection import UNIQUE, issued_reading
from .test_thai_pilot_graph_proof_ownership import AMBIGUOUS, analyze, watch_realizer
from .test_thai_pilot_r36_s2_p0_nonfrozen_fixtures import THEME, fixture, paired, public


class DiagnosticPublicationFixtureError(Exception):
    """The public pipeline did not provide the required input contrast."""


def without_graph_claim(candidate, *, wrapped=True):
    if len(candidate.frames) != 1:
        raise DiagnosticPublicationFixtureError("Expected a single event Frame backed by the native Graph path")
    frame, = candidate.frames
    if wrapped:
        frame = AssessedFrame(**{field.name: getattr(frame, field.name) for field in fields(Frame)}, assessment=None)
    return replace(candidate, frames=(frame,), graph_inferences=())


class DiagnosticAdmissionPublicationTests(TestCase):
    def setUp(self):
        self.snapshot = foundation_knowledge()
        self.native = issued_reading(self.snapshot)
        self.origin = self.native.owner.origin
        self.valid = self.native.owner.candidate

    def assert_registration_rejects(self, origin, candidate, reason):
        reasons = set()
        owner = pilot._registered_reading(origin, candidate, candidate.lexical_path, reasons)
        self.assertTrue(owner is None, "Normal Candidate Registration must reject the control")
        self.assertEqual(reasons, {reason})

    def assert_no_receipt(self, selection, owner):
        self.assertEqual(selection.admitted_owners(owner.origin.view), ())
        self.assertEqual(selection.publication_issue(owner.origin.view, owner), "CANDIDATE_NOT_ADMITTED")

    def assert_no_realization(self, plan, calls):
        self.assertEqual((plan.strategy in {"ABSTAIN", "UNSUPPORTED"}, len(calls)), (True, 0), plan.strategy)

    def call_planner(self, selection, candidates, projected, *, status="SUPPORTED"):
        with watch_realizer() as calls:
            plan = pilot.plan(
                selection.origin.view, status, candidates, projected.frames, projected.acts, projected.unknown,
                projected.relations, refined=True, graph_responses=True, conversation_foundation=True,
                _selection=selection,
            )
        return plan, calls

    def call_result(self, sources, candidates, projected, *, status="SUPPORTED"):
        with watch_realizer() as calls:
            result = pilot._result(
                sources.origin.view, status, candidates=candidates, frames=projected.frames, acts=projected.acts,
                unknown=projected.unknown, relations=projected.relations, selected_indices=tuple(range(len(candidates))),
                refined_plan=True, graph_responses=True, conversation_foundation=True, sources=sources,
                projection_owner=sources.owner_of_projection(projected.frames),
            )
        return result, calls

    def assert_no_selected_frames(self, result, calls):
        self.assertEqual((result.selected_indices, len(result.frames), len(calls)), ((), 0, 0), result.plan.strategy)
        self.assert_no_realization(result.plan, calls)

    def test_dap_01_frame_wrapper_does_not_create_assessment_proposal(self):
        invalid = without_graph_claim(self.valid)
        self.assertIsNone(invalid.frames[0].assessment)
        self.assertIs(invalid.lexical_path, self.valid.lexical_path)
        self.assertTrue(any(edge is self.native.witness.edge for edge in invalid.lexical_path))
        self.assertTrue(edge_is_issued(self.native.witness.edge, self.origin.view, self.snapshot))
        self.assertIs(owner_invocation(self.native.owner).snapshot, self.snapshot)
        self.assert_registration_rejects(self.origin, invalid, "FOREIGN_GRAPH_PROOF")
        with self.subTest(frame="event"):
            self.assertFalse(_assessment_proposal(without_graph_claim(self.valid, wrapped=False)))
        with self.subTest(frame="empty assessment wrapper"):
            self.assertFalse(_assessment_proposal(invalid))

    def test_dap_02_diagnostic_owner_has_no_receipt(self):
        invalid = without_graph_claim(self.valid)
        self.assert_registration_rejects(self.origin, invalid, "FOREIGN_GRAPH_PROOF")
        diagnostic = CandidateOwner(self.origin, invalid)
        # The diagnostic envelope is injected without minting any ownership.
        selection = SourceSelection(self.origin, (diagnostic,))
        self.assert_no_receipt(selection, diagnostic)
        captured = AnalysisSources.capture(self.origin, (invalid,)).select((invalid,))
        self.assertEqual(captured.admitted_owners(self.origin.view), ())

    def test_dap_03_planner_authority_is_invariant_under_wrapper_and_diagnostic_owner(self):
        for wrapped in (False, True):
            invalid = without_graph_claim(self.valid, wrapped=wrapped)
            self.assert_registration_rejects(self.origin, invalid, "FOREIGN_GRAPH_PROOF")
            diagnostic = CandidateOwner(self.origin, invalid)
            for inspect in (False, True):
                with self.subTest(wrapped=wrapped, diagnostic_owner=inspect):
                    selection = SourceSelection(self.origin, (diagnostic,) if inspect else ())
                    self.assertEqual(selection.admitted_owners(self.origin.view), ())
                    if inspect:
                        self.assert_no_receipt(selection, diagnostic)
                    plan, calls = self.call_planner(selection, (invalid,), invalid)
                    self.assert_no_realization(plan, calls)

    def test_dap_04_result_authority_is_invariant_under_wrapper_and_diagnostic_capture(self):
        for wrapped in (False, True):
            invalid = without_graph_claim(self.valid, wrapped=wrapped)
            self.assert_registration_rejects(self.origin, invalid, "FOREIGN_GRAPH_PROOF")
            for capture in (False, True):
                with self.subTest(wrapped=wrapped, detached_capture=capture):
                    sources = AnalysisSources.capture(self.origin, (invalid,)) if capture else AnalysisSources(
                        self.origin, (),
                    )
                    self.assertEqual(sources.select((invalid,)).admitted_owners(self.origin.view), ())
                    result, calls = self.call_result(sources, (invalid,), invalid)
                    self.assert_no_selected_frames(result, calls)

    def test_dap_05_foreign_and_path_only_events_cannot_realize(self):
        donor = issued_reading(self.snapshot)
        foreign = replace(self.valid, graph_inferences=(donor.witness.proof,))
        if self.valid.lexical_path[0].end > self.native.witness.head.start:
            raise DiagnosticPublicationFixtureError("Expected a separate leading subject in the native path")
        gap = replace(self.valid, lexical_path=self.valid.lexical_path[1:])
        self.assertIsNot(donor.witness.proof, self.native.witness.proof)
        for case, invalid, reason in (("foreign", foreign, "FOREIGN_GRAPH_PROOF"), ("coverage", gap, "SOURCE_GAP")):
            self.assert_registration_rejects(self.origin, invalid, reason)
            sources = AnalysisSources.capture(self.origin, (invalid,))
            with self.subTest(case=case, handoff="planner"):
                owner = CandidateOwner(self.origin, invalid)
                self.assertEqual(issue_candidate(owner), reason if case == "foreign" else None)
                selection = SourceSelection(self.origin, (owner,))
                self.assert_no_receipt(selection, owner)
                self.assert_no_realization(*self.call_planner(selection, (invalid,), invalid))
            with self.subTest(case=case, handoff="result"):
                self.assert_no_selected_frames(*self.call_result(sources, (invalid,), invalid))

    def test_dap_06_mixed_detached_event_preserves_only_authorized_candidate(self):
        donor = issued_reading(self.snapshot)
        self.assertIsNot(donor.result.view, self.origin.view)
        cases = (
            ("missing graph claim", without_graph_claim(self.valid), "FOREIGN_GRAPH_PROOF"),
            ("foreign lexical path", without_graph_claim(donor.owner.candidate), "FOREIGN_LEXICAL_PATH"),
        )
        trusted_sources = AnalysisSources.capture(self.origin, (self.valid,))
        trusted, _ = self.call_result(trusted_sources, (self.valid,), self.valid)
        self.assertEqual(trusted.plan.strategy, "ACKNOWLEDGE_EVENT")
        for case, invalid, reason in cases:
            self.assert_registration_rejects(self.origin, invalid, reason)
            for ordered in ((self.valid, invalid), (invalid, self.valid)):
                invalid_first = ordered[0] is invalid
                sources = AnalysisSources.capture(self.origin, ordered)
                selection = sources.select(ordered)
                with self.subTest(case=case, invalid_first=invalid_first, handoff="planner"):
                    self.assertEqual(selection.admitted_owners(self.origin.view), (self.native.owner,))
                    plan, calls = self.call_planner(selection, ordered, self.valid)
                    self.assertEqual(plan, trusted.plan)
                    self.assertTrue(calls)
                with self.subTest(case=case, invalid_first=invalid_first, handoff="result"):
                    result, calls = self.call_result(sources, ordered, self.valid)
                    self.assertEqual((result.selected_indices, result.plan), ((int(invalid_first),), trusted.plan))
                    self.assertIs(result.frames[0], self.valid.frames[0])
                    self.assertTrue(calls)

    def test_dap_07_rejected_typed_assessment_retains_diagnostic_without_publication(self):
        anchor = fixture(public(paired(THEME), self.snapshot))
        origin = anchor.owner.origin
        reference, = anchor.record.references
        invalid = replace(anchor.record, references=(replace(reference, role="ORIGIN"),))
        self.assert_registration_rejects(origin, invalid, "ROLE_NOT_LICENSED")
        sources = AnalysisSources.capture(origin, (invalid,))
        diagnostic = CandidateOwner(origin, invalid)
        with self.subTest(handoff="planner"):
            selection = SourceSelection(origin, (diagnostic,), projection_owner=diagnostic)
            self.assert_no_receipt(selection, diagnostic)
            self.assert_no_realization(*self.call_planner(selection, (invalid,), invalid, status="PARTIAL"))
        with self.subTest(handoff="result"):
            result, calls = self.call_result(sources, (invalid,), invalid, status="PARTIAL")
            self.assertEqual(result.status, "PARTIAL")
            self.assert_no_selected_frames(result, calls)

    def test_dap_08_mixed_typed_assessment_preserves_authorized_partial_projection(self):
        anchor = fixture(public(paired(THEME), self.snapshot))
        origin, valid = anchor.owner.origin, anchor.record
        reference, = valid.references
        invalid = replace(valid, references=(replace(reference, role="ORIGIN"),))
        self.assert_registration_rejects(origin, invalid, "ROLE_NOT_LICENSED")
        self.assertEqual(anchor.result.plan.strategy, "ACKNOWLEDGE_SCOPED")
        for ordered in ((valid, invalid), (invalid, valid)):
            invalid_first = ordered[0] is invalid
            sources = AnalysisSources.capture(origin, ordered)
            with self.subTest(invalid_first=invalid_first):
                result, calls = self.call_result(sources, ordered, valid, status="PARTIAL")
                self.assertEqual((result.status, result.plan, result.selected_indices, calls.count("assessment_clause")),
                                 ("PARTIAL", anchor.result.plan, (int(invalid_first),), 1))
                self.assertIs(result.frames[0], valid.frames[0])

    def test_dap_12_event_publication_grant_owns_the_realized_frame(self):
        sources = AnalysisSources.capture(self.origin, (self.valid,))
        selection = sources.select((self.valid,))
        plan, calls = self.call_planner(selection, (self.valid,), self.valid)
        self.assertEqual(plan.strategy, "ACKNOWLEDGE_EVENT")
        self.assertTrue(calls)
        decision = plan.publication_decision
        self.assertIsNotNone(decision)
        self.assertEqual(decision.result.status, "ACCEPTED")
        grant = decision.result.witness
        self.assertIs(grant.owner, self.native.owner)
        self.assertIs(grant.origin, self.origin)
        self.assertIs(grant.frame, self.valid.frames[0])

    def test_dap_13_owned_event_frame_cannot_publish_with_an_unowned_act(self):
        sources = AnalysisSources.capture(self.origin, (self.valid,))
        selection = sources.select((self.valid,))
        act, = self.valid.acts
        copied_act = replace(act)
        self.assertEqual(copied_act, act)
        self.assertIsNot(copied_act, act)
        projection = replace(self.valid, acts=(copied_act,))
        plan, calls = self.call_planner(selection, (self.valid,), projection)
        self.assert_no_realization(plan, calls)
        self.assertTrue(plan.publication_decision is None or plan.publication_decision.result.status != "ACCEPTED")

    def test_dap_14_bound_source_cannot_use_unbound_event_preview(self):
        invalid = without_graph_claim(self.valid)
        for offered in ((), (invalid,)):
            with self.subTest(candidate_offered=bool(offered)), watch_realizer() as calls:
                plan = pilot.plan(self.origin.view, "SUPPORTED", offered, invalid.frames, invalid.acts, (),
                                  refined=True, graph_responses=True, conversation_foundation=True)
                self.assert_no_realization(plan, calls)
                self.assertTrue(plan.publication_decision is None or plan.publication_decision.result.status != "ACCEPTED")


class DiagnosticPublicationPublicPipelineTests(TestCase):
    def setUp(self):
        self.snapshot = foundation_knowledge()

    def test_dap_09_native_event_and_independent_assessment_publish(self):
        for case, run, status, strategy in (
            ("event", lambda: analyze(self.snapshot, UNIQUE, profile="E"), "SUPPORTED", "ACKNOWLEDGE_EVENT"),
            ("assessment", lambda: public(paired(THEME), self.snapshot), "PARTIAL", "ACKNOWLEDGE_SCOPED"),
        ):
            with self.subTest(case=case), watch_realizer() as calls:
                result = run()
                self.assertEqual((result.status, result.plan.strategy, len(result.frames)), (status, strategy, 1))
                candidate, = (result.candidates[i] for i in result.selected_indices)
                owner = result._sources.registered_owner(candidate)
                selection = result._sources.select((candidate,))
                self.assertEqual(selection.admitted_owners(result.view), (owner,))
                self.assertIs(result.frames[0], candidate.frames[0])
                self.assertTrue(calls)
                if case == "assessment":
                    self.assertTrue(_assessment_proposal(candidate))
                    self.assertEqual(calls.count("assessment_clause"), 1)
                    self.assertTrue(result.unknown)
                    self.assertEqual(result.plan.publication_decision.result.status, "ACCEPTED")

    def test_dap_10_native_graph_ambiguity_retains_both_admitted_alternatives(self):
        with watch_realizer() as calls:
            result = analyze(self.snapshot, AMBIGUOUS, profile="E")
        self.assertEqual((result.status, result.plan.strategy, result.frames, calls),
                         ("AMBIGUOUS", "CLARIFY_GRAPH_SENSE", (), []))
        candidates = tuple(result.candidates[i] for i in result.selected_indices)
        self.assertEqual(len(candidates), 2)
        self.assertEqual(len({proof.synset for record in candidates for proof in record.graph_inferences}), 2)
        admitted = result._sources.select(candidates).admitted_owners(result.view)
        self.assertEqual(len(admitted), 2)
        self.assertTrue(all(owner.candidate is candidate for owner, candidate in zip(admitted, candidates, strict=True)))

    def test_dap_11_public_intake_rejects_wrapped_graph_fault_and_preserves_valid_competitor(self):
        parse, register = pilot.parse, pilot._registered_reading
        # Compare against the same public invocation with no Graph hypothesis.
        # Its independent lexical PARTIAL remains eligible.
        with patch.object(pilot, "infer_edges", new=lambda *args, **kwargs: iter(())), watch_realizer() as calls:
            lexical = analyze(self.snapshot, UNIQUE, profile="E")
        self.assertEqual((lexical.status, lexical.plan.strategy, calls), ("PARTIAL", "CLARIFY", []))
        for offer in ("invalid only", "valid first", "invalid first"):
            injected, decisions = {}, []

            def read(*args, **kwargs):
                offered = []
                for record in parse(*args, **kwargs):
                    if not record.graph_inferences:
                        offered.append(record)
                        continue
                    invalid = without_graph_claim(record)
                    injected[id(invalid)] = invalid
                    orders = {"invalid only": (invalid,), "valid first": (record, invalid),
                              "invalid first": (invalid, record)}
                    offered.extend(orders[offer])
                return tuple(offered)

            def observe(origin, candidate, path, rejections):
                if injected.get(id(candidate)) is not candidate:
                    return register(origin, candidate, path, rejections)
                local_rejections = set()
                owner = register(origin, candidate, path, local_rejections)
                rejections.update(local_rejections)
                decisions.append((owner, local_rejections, any(edge.inference is not None for edge in path)))
                return owner

            with self.subTest(offer=offer), patch.object(pilot, "parse", new=read), patch.object(
                    pilot, "_registered_reading", new=observe), watch_realizer() as calls:
                result = analyze(self.snapshot, UNIQUE, profile="E")
                if not decisions:
                    raise DiagnosticPublicationFixtureError("No wrapped Graph candidate reached native Registration")
                self.assertTrue(all(owner is None and reasons == {"FOREIGN_GRAPH_PROOF"} and exact_path
                                    for owner, reasons, exact_path in decisions))
                if offer == "invalid only":
                    self.assertEqual((result.status, result.plan, result.unknown, result.frames, calls),
                                     (lexical.status, lexical.plan, lexical.unknown, lexical.frames, []))
                    candidate, = (result.candidates[i] for i in result.selected_indices)
                    owner = result._sources.registered_owner(candidate)
                    self.assertEqual(result._sources.select((candidate,)).admitted_owners(result.view), (owner,))
                    self.assertFalse(any(edge.inference is not None for edge in candidate.lexical_path))
                    self.assertIs(result.frames[0], candidate.frames[0])
                else:
                    self.assertEqual((result.status, result.plan.strategy), ("SUPPORTED", "ACKNOWLEDGE_EVENT"))
                    candidate, = (result.candidates[i] for i in result.selected_indices)
                    owner = result._sources.registered_owner(candidate)
                    self.assertEqual(result._sources.select((candidate,)).admitted_owners(result.view), (owner,))
                    self.assertTrue(candidate.graph_inferences and calls)
                    self.assertIs(result.frames[0], candidate.frames[0])
