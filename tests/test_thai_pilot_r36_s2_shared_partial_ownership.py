"""Independent controls for a fixed projection crossing the PARTIAL planner handoff."""

from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot import grammar
from experiments.thai_pilot.assessment_binding import AssessmentProposal, admit_assessment
from experiments.thai_pilot.lexicon import build_lattice, paths
from experiments.thai_pilot.planner import _plan_assessment
from experiments.thai_pilot.realization import assessment_clause
from experiments.thai_pilot.source_binding import (
    AnalysisOrigin, AnalysisSources, CandidateOwner, admit_candidate, owner_invocation,
)
from thai_ai.conversation import TurnKey

from .test_thai_pilot_r36_s2_evidence_repair import project


REALIZER = "experiments.thai_pilot.planner.assessment_clause"
PARTIAL_TEXT = "เขาไม่ดี. ผมอ่านปุ้มมา"
RECOGNITION_TEXT = "เขาไม่ดี. ผมอ่านสามล้อมา"


class SharedPartialProjectionTests(TestCase):
    def setUp(self):
        self.turn = TurnKey("shared-partial", 0, 2)
        native = pilot._analyze_request(PARTIAL_TEXT, turn=self.turn)
        self.assertEqual((native.status, native.plan.strategy, native.unknown),
                         ("PARTIAL", "ACKNOWLEDGE_SCOPED", ((10, 22),)))
        self.source = native.view
        self.origin = native._sources.origin
        self.a, = native.candidates
        first = native._sources.registered_owner(self.a)
        second = self.register_peer(first)
        self.b = second.candidate
        self.sources = AnalysisSources(self.origin, (first, second))
        self.assertEqual(self.sources.select((self.a, self.b)).admitted_owners(self.source), (first, second))

    def register_peer(self, first):
        source = first.origin.view
        snapshot = owner_invocation(first).snapshot
        budget = pilot.Budget()
        # Reissue an equivalent path on the same TextView and Snapshot.
        # Parse it independently so the peer has its own Frame and Evidence.
        lattice, _ = build_lattice(source, budget.max_edges, snapshot)
        path, = (path for path in paths(lattice, len(source.nfc), budget.max_paths)
                 if path == first.candidate.lexical_path)
        reading, = grammar.parse(path, None, budget.max_composition_steps, snapshot,
                                  conversation_foundation=True, compositional=True, clausal=True,
                                  analysis_origin=first.origin)
        rejections = set()
        second = pilot._registered_reading(first.origin, reading, path, rejections)
        self.assertIsNotNone(second, rejections)
        self.assertIs(first.origin, second.origin)
        self.assertIs(owner_invocation(second).snapshot, snapshot)
        return second

    def recognition_alternatives(self):
        """Offer the Grammar's recognized and unrecognized fragment readings together."""
        parse_fragment = grammar._argument_fragment

        def alternatives(tokens, knowledge, hierarchical, recognize, *, theme=False):
            readings = parse_fragment(tokens, knowledge, hierarchical, recognize, theme=theme)
            if not any(reference.phrase and reference.phrase.recognized_surface
                       for reading in readings for reference in reading.references):
                return readings
            second = parse_fragment(tokens, knowledge, hierarchical, None, theme=theme)
            return (*readings, *second)

        with patch.object(grammar, "_argument_fragment", side_effect=alternatives):
            return pilot._analyze_request(RECOGNITION_TEXT, turn=self.turn)

    def assert_projected_owner(self, result, sources, records):
        self.assertEqual((result.status, result.sufficiency.search), ("PARTIAL", "COMPLETE"))
        self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
        primary, _ = records
        self.assertIs(result.frames, primary.frames)
        self.assertIs(result.acts, primary.acts)
        self.assertIs(result.relations, primary.relations)
        self.assertIs(result.unknown, primary.unknown)
        admissions = result.plan._assessments
        self.assertEqual(tuple(item.reason for item in admissions), ("ACCEPTED",) * len(records))
        self.assertEqual({item.proof.owner for item in admissions}, set(sources.owners))
        expected_owner = sources.registered_owner(primary)
        self.assertIs(admissions[0].proof.owner, expected_owner)
        grant = result.plan.publication_decision.result
        self.assertEqual(grant.status, "ACCEPTED")
        self.assertIs(grant.witness.owner, expected_owner)
        self.assertIs(grant.witness.frame, primary.frames[0])
        self.assertEqual(result.plan.basis, admissions[0].proof.paths)
        for item in admissions:
            self.assertEqual((item.report.S.status, item.report.B.status, item.report.C.status),
                             ("ACCEPTED", "ACCEPTED", "ACCEPTED"))
            proof = item.proof
            candidate = proof.owner.candidate
            self.assertIs(proof.frame, candidate.frames[0])
            self.assertIs(proof.clause, candidate.acts[0])
            self.assertIs(proof.resolve("owner.relations")[0], candidate.relations[0])
            self.assertIs(proof.relation_bindings[0].target, candidate.acts[1])
            cue, = (edge for edge in candidate.lexical_path if edge.evidence is candidate.relations[0].evidence)
            self.assertIs(proof.relation_bindings[0].cue, cue)
            self.assertIs(proof.resolve("assessment.evidence_refs.quality"), candidate.lexical_path[2])

    def assert_rejected(self, result, realize, reason):
        self.assertEqual((result.status, result.sufficiency.search, result.sufficiency.response),
                         ("PARTIAL", "COMPLETE", "ABSTAIN"))
        self.assertEqual((result.plan.strategy, result.plan.basis), ("ABSTAIN", ()))
        self.assertEqual(result.plan._assessments[0].reason, reason)
        self.assertIsNone(result.plan._assessments[0].proof)
        self.assertEqual(result.plan.publication_decision.result.status, "REJECTED")
        realize.assert_not_called()

    def project_bound(self, sources, owner, projection):
        return pilot._result(self.source, "PARTIAL", candidates=(self.a, self.b), frames=projection.frames,
                             acts=projection.acts, relations=projection.relations, unknown=projection.unknown,
                             selected_indices=(1, 0), sources=sources, projection_owner=owner)

    def assert_invariant(self, records, sources):
        primary, _ = records
        baseline = None
        for indices in ((0, 1), (1, 0)):
            with self.subTest(indices=indices):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = project(sources.origin.view, records, primary, sources=sources,
                                     status="PARTIAL", indices=indices)
                self.assertEqual(result.selected_indices, indices)
                self.assert_projected_owner(result, sources, records)
                self.assertEqual(realize.call_count, 1)
                self.assertIs(realize.call_args.args[0], primary.frames[0])
                output = result.plan.strategy, result.plan.text, result.plan.basis
                if baseline is None:
                    baseline = output
                self.assertEqual(output, baseline)

    def test_a_fixed_projection_survives_selected_order_change(self):
        native = pilot._analyze_request(RECOGNITION_TEXT, turn=self.turn)
        first, = native._sources.owners
        second = self.register_peer(first)
        sources = AnalysisSources(first.origin, (first, second))
        records = (first.candidate, second.candidate)
        self.assertNotEqual(pilot._semantic_key(records[0]), pilot._semantic_key(records[1]))
        self.assert_invariant(records, sources)

    def test_b_projection_owner_is_registered_but_not_selected(self):
        records = (self.a, self.b)
        sources = self.sources
        with patch(REALIZER, wraps=assessment_clause) as realize:
            result = project(self.source, records, self.a, sources=sources, status="PARTIAL", indices=(1,))
        self.assertEqual(result.selected_indices, (1,))
        self.assert_rejected(result, realize, "FOREIGN_OWNER")

    def test_c_missing_source_binding_abstains(self):
        with patch(REALIZER, wraps=assessment_clause) as realize:
            result = project(self.source, (self.a,), self.a, status="PARTIAL", origin=self.origin)
        self.assert_rejected(result, realize, "MISSING_OWNER")

    def test_c_stale_or_foreign_binding_at_admission(self):
        sources = self.sources
        valid = AssessmentProposal(sources.owners[0], self.a.frames[0], self.a.acts,
                                   self.a.relations, self.a.relations[0])
        selection = sources.select((self.a, self.b))
        self.assertEqual(admit_assessment(self.source, selection, valid).reason, "ACCEPTED")
        for turn, reason in (
            (self.turn, "STALE_ANALYSIS"),
            (replace(self.turn, attempt=1), "STALE_TURN"),
            (replace(self.turn, session_id="other-partial"), "FOREIGN_SESSION"),
        ):
            with self.subTest(reason=reason):
                old = pilot._analyze_request(PARTIAL_TEXT, turn=turn)
                foreign, = old._sources.owners
                self.assertIsNot(foreign.origin, self.origin)
                self.assertIsNot(foreign.candidate.frames[0], self.a.frames[0])
                self.assertIsNot(foreign.candidate.frames[0].evidence[2], self.a.frames[0].evidence[2])
                offered = replace(valid, owner=foreign)
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    response = _plan_assessment(self.source, selection, offered)
                self.assertEqual((response.strategy, response.basis), ("ABSTAIN", ()))
                self.assertEqual(response._assessments[0].reason, reason)
                realize.assert_not_called()
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = self.project_bound(sources, foreign, self.a)
                self.assert_rejected(result, realize, reason)
        with patch(REALIZER, wraps=assessment_clause) as realize:
            response = _plan_assessment(self.source, selection, replace(valid, owner=sources.owners[1]))
        self.assertEqual((response.strategy, response.basis), ("ABSTAIN", ()))
        self.assertEqual(response._assessments[0].reason, "FOREIGN_ACT")
        realize.assert_not_called()
        for label, forged, reason in (
            ("different registered owner", sources.owners[1], "FOREIGN_ACT"),
            ("copy of the authorized identity", replace(sources.owners[0]), "FOREIGN_OWNER"),
        ):
            with self.subTest(binding=label):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = self.project_bound(sources, forged, self.a)
                self.assert_rejected(result, realize, reason)

    def test_d_equal_keys_and_values_cannot_redirect_the_proof(self):
        self.assertEqual(pilot._semantic_key(self.a), pilot._semantic_key(self.b))
        self.assertEqual(self.a, self.b)
        self.assertIsNot(self.a.frames[0], self.b.frames[0])
        self.assertIsNot(self.a.frames[0].evidence[2], self.b.frames[0].evidence[2])
        self.assert_invariant((self.a, self.b), self.sources)

    def test_d_arbitration_binds_the_projection_when_records_share_a_frame(self):
        with patch(REALIZER, wraps=assessment_clause) as realize:
            result = self.recognition_alternatives()
        self.assertEqual((result.status, result.plan.strategy, result.selected_indices),
                         ("PARTIAL", "ACKNOWLEDGE_SCOPED", (0, 1)))
        realize.assert_called_once()
        sources = result._sources
        owner, other = sources.owners
        self.assertIs(owner.candidate, result.candidates[0])
        self.assertIs(other.candidate, result.candidates[1])
        self.assertNotEqual(pilot._semantic_key(owner.candidate), pilot._semantic_key(other.candidate))
        self.assertEqual(tuple(item.candidate.references[0].phrase.recognized_surface for item in (owner, other)),
                         (True, False))
        self.assertIs(owner.candidate.frames[0], other.candidate.frames[0])
        self.assertIsNone(sources.owner_of_projection(result.frames))
        self.assertIs(result.plan._assessments[0].proof.owner, owner)
        self.assertIs(result.plan.publication_decision.result.witness.owner, owner)
        with patch(REALIZER, wraps=assessment_clause) as realize:
            moved = pilot._result(result.view, result.status, candidates=result.candidates,
                                  frames=result.frames, acts=result.acts, relations=result.relations,
                                  unknown=result.unknown, selected_indices=(1, 0), sources=sources,
                                  projection_owner=owner)
        realize.assert_called_once()
        self.assertIs(moved.plan._assessments[0].proof.owner, owner)
        self.assertIs(moved.plan.publication_decision.result.witness.owner, owner)
        self.assertEqual(moved.plan, result.plan)
        with patch(REALIZER, wraps=assessment_clause) as realize:
            unbound = project(result.view, result.candidates, owner.candidate, sources=sources, status="PARTIAL",
                              indices=(1, 0))
        self.assert_rejected(unbound, realize, "MISSING_OWNER")

    def test_e_rejects_projection_evidence_with_the_actual_b1_reason(self):
        for projection, reason in (
            (replace(self.a, relations=self.b.relations), "FOREIGN_RELATION"),
            (replace(self.a, relations=()), "MISSING_RELATION"),
            (replace(self.a, acts=(self.a.acts[0], self.b.acts[1])), "FOREIGN_ACT"),
            (replace(self.a, acts=(self.a.acts[1],)), "CROSS_CLAUSE_EVIDENCE"),
        ):
            with self.subTest(reason=reason), patch(REALIZER, wraps=assessment_clause) as realize:
                result = project(self.source, (self.a, self.b), projection, sources=self.sources,
                                 status="PARTIAL", indices=(1, 0))
                self.assert_rejected(result, realize, reason)

        with self.subTest(reason="INVALID_RELATION_EVIDENCE"), patch(REALIZER, wraps=assessment_clause) as realize:
            cue, = (edge for edge in self.a.lexical_path if edge.evidence is self.a.relations[0].evidence)
            unlicensed = replace(cue, entry=replace(cue.entry, status="LEXICAL_ONLY"))
            record = replace(self.a, lexical_path=tuple(unlicensed if edge is cue else edge
                                                       for edge in self.a.lexical_path))
            records = (record, self.b)
            sources = AnalysisSources.capture(self.origin, records)
            owner = sources.registered_owner(record)
            self.assertEqual(admit_candidate(owner)[0], "FOREIGN_LEXICAL_PATH")
            selection = sources.select(records)
            self.assertEqual(selection.admitted_owners(self.source), (self.sources.owners[1],))
            result = project(self.source, records, record, sources=sources, status="PARTIAL", indices=(1, 0))
            self.assertEqual((result.status, result.sufficiency.search, result.plan.strategy),
                             ("PARTIAL", "COMPLETE", "ABSTAIN"))
            self.assertIsNone(result.plan.publication_decision)
            # Check the original B1 diagnosis on the rejected record.
            proposal = AssessmentProposal(owner, record.frames[0], record.acts, record.relations,
                                          record.relations[0])
            response = _plan_assessment(self.source, selection, proposal)
            self.assertEqual((response.strategy, response.basis), ("ABSTAIN", ()))
            self.assertEqual(response._assessments[0].reason, "INVALID_RELATION_EVIDENCE")
            self.assertIsNone(response._assessments[0].proof)
            self.assertEqual(response.publication_decision.result.status, "REJECTED")
            realize.assert_not_called()

        frame = self.a.frames[0]
        borrowed = replace(frame, evidence=(*frame.evidence[:-1], self.a.lexical_path[-1].evidence))
        with patch(REALIZER, wraps=assessment_clause) as realize:
            result = self.project_bound(self.sources, self.sources.owners[0], replace(self.a, frames=(borrowed,)))
        self.assert_rejected(result, realize, "CROSS_CLAUSE_EVIDENCE")

    def test_cross_analysis_records_and_detached_snapshot_cannot_publish(self):
        old = pilot._analyze_request(PARTIAL_TEXT, turn=self.turn)
        other, = old.candidates
        self.assertEqual(pilot._semantic_key(self.a), pilot._semantic_key(other))
        self.assertEqual(self.a, other)
        owner = self.sources.registered_owner(self.a)
        for projection, reason in (
            (replace(self.a, acts=other.acts), "FOREIGN_ACT"),
            (replace(self.a, frames=other.frames), "FOREIGN_LEXICAL_EVIDENCE"),
        ):
            with self.subTest(reason=reason), patch(REALIZER, wraps=assessment_clause) as realize:
                result = self.project_bound(self.sources, owner, projection)
                self.assert_rejected(result, realize, reason)
        self.assertEqual(admit_candidate(CandidateOwner(self.origin, other))[0], "FOREIGN_LEXICAL_PATH")

        detached = AnalysisOrigin(self.source, self.turn)
        sources = AnalysisSources.capture(detached, (self.a,))
        self.assertEqual(admit_candidate(CandidateOwner(detached, self.a))[0], "SNAPSHOT_BINDING_MISSING")
        with patch(REALIZER, wraps=assessment_clause) as realize:
            result = project(self.source, (self.a,), self.a, status="PARTIAL", sources=sources)
        self.assert_rejected(result, realize, "SNAPSHOT_BINDING_MISSING")

    def test_bare_oov_has_no_candidate_proof_or_grant(self):
        with patch(REALIZER, wraps=assessment_clause) as realize:
            result = pilot.analyze("เขาไม่ดี.ซซซ")
        self.assertEqual((result.status, result.plan.strategy), ("UNSUPPORTED", "UNSUPPORTED"))
        self.assertEqual(result.unknown, ((9, 12),))
        self.assertEqual((result.candidates, result.selected_indices, result.plan._assessments), ((), (), ()))
        self.assertIsNone(result.plan.publication_decision)
        realize.assert_not_called()
