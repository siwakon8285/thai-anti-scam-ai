"""Regression controls for partial proof, candidate shape and frame projection."""

from dataclasses import fields, replace
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.assessment_binding import AssessmentProposal, admit_assessment
from experiments.thai_pilot.model import Frame, UnresolvedReference
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.planner import _plan_assessment
from experiments.thai_pilot.realization import assessment_clause
from experiments.thai_pilot.source_binding import AnalysisOrigin, AnalysisSources

from .test_thai_pilot_r36_s2_evidence_repair import partial_reading, project
from ._pilot_provenance_fixtures import offer_owned_readings, owned_projection, reissued_peer
from .test_thai_pilot_r36_s2_phase1 import multiclause_fixture, negative_third_party


def registry(source, records):
    return AnalysisSources.capture(AnalysisOrigin(source, None), records)


def legacy_frame(frame):
    return Frame(**{field.name: getattr(frame, field.name) for field in fields(Frame)})


class PartialAdmissionTests(TestCase):
    def test_registered_partial_boundary_is_required_even_for_a_direct_proposal(self):
        analysis = pilot.analyze("เขาไม่ดี. ผมอ่านปุ้มมา")
        (record,), selection = owned_projection(analysis)
        source = analysis.view
        owner, = selection.admitted_owners(source)
        peer = reissued_peer(owner)
        donor = peer.candidate
        sources = AnalysisSources.capture(owner.origin, (record, donor))
        selection = sources.select((record,))
        boundary, = record.relations
        proposal = AssessmentProposal(sources.owners[0], record.frames[0], record.acts, record.relations, boundary)
        for fault, offered, allowed in (
            ("intact", proposal, True),
            ("both acts but no relation", replace(proposal, relations=()), False),
            ("relation but no boundary", replace(proposal, independent_boundary=None), False),
            ("no relation and no boundary", replace(proposal, relations=(), independent_boundary=None), False),
            ("only closed act", replace(proposal, acts=record.acts[:1], relations=(),
                                        independent_boundary=None), False),
            ("foreign owner", replace(proposal, relations=donor.relations, independent_boundary=donor.relations[0]), False),
            ("same values", replace(proposal, relations=(replace(boundary),),
                                    independent_boundary=replace(boundary)), False),
        ):
            with self.subTest(fault=fault):
                admission = admit_assessment(source, selection, offered)
                with patch("experiments.thai_pilot.planner.assessment_clause", wraps=assessment_clause) as realize:
                    plan = _plan_assessment(source, selection, offered)
                self.assertEqual(admission.proof is not None, allowed, admission.reason)
                self.assertEqual(realize.call_count, int(allowed))
                if allowed:
                    proof = plan._assessments[0].proof
                    self.assertIs(proof.owner.candidate, record)
                    self.assertIs(proof.resolve("owner.relations")[0], boundary)
                    self.assertIs(realize.call_args.args[0], record.frames[0])
                else:
                    self.assertEqual((plan.strategy, plan.basis), ("ABSTAIN", ()))

    def test_partial_projection_requires_unknown_and_cannot_fall_through(self):
        analysis = pilot.analyze("เขาไม่ดี. ผมอ่านปุ้มมา")
        (record,), _ = owned_projection(analysis)
        source, sources = analysis.view, analysis._sources
        for fault, projection, allowed in (
            ("intact", record, True),
            ("unknown omitted", replace(record, unknown=()), False),
            ("unknown and relation omitted", replace(record, unknown=(), relations=()), False),
            ("unknown changed", replace(record, unknown=((8, 12),)), False),
        ):
            with self.subTest(fault=fault):
                with patch("experiments.thai_pilot.planner.assessment_clause", wraps=assessment_clause) as realize:
                    result = project(source, (record,), projection, sources=sources, status="PARTIAL")
                self.assertEqual(result.status, "PARTIAL")
                self.assertEqual(result.selected_indices, (0,))
                self.assertEqual(realize.call_count, int(allowed))
                if allowed:
                    self.assertEqual(result.unknown, record.unknown)
                    proof = result.plan._assessments[0].proof
                    self.assertIs(proof.clause, record.acts[0])
                    self.assertIn("owner.relations", result.plan.basis)
                    cue, = (edge for edge in record.lexical_path if edge.evidence is record.relations[0].evidence)
                    self.assertIs(proof.relation_bindings[0].cue, cue)
                else:
                    self.assertEqual((result.plan.strategy, result.plan.basis), ("ABSTAIN", ()))

    def test_shared_independent_focus_keeps_each_owner_and_unknown_fragment(self):
        source = view("เขาไม่ดี.ซซซ")
        records = (partial_reading(source), partial_reading(source))
        sources = registry(source, records)
        for ordered in (records, records[::-1]):
            with self.subTest(reversed=ordered is not records):
                with patch("experiments.thai_pilot.planner.assessment_clause", wraps=assessment_clause) as realize:
                    result = project(source, ordered, ordered[0], sources=sources, status="PARTIAL", indices=(0, 1))
                self.assertEqual((result.status, result.unknown, result.selected_indices),
                                 ("PARTIAL", ((9, 12),), (0, 1)))
                self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
                self.assertEqual(realize.call_count, 1)
                self.assertIn("owner.relations", result.plan.basis)
                for admission, record in zip(result.plan._assessments, ordered, strict=True):
                    proof = admission.proof
                    self.assertIs(proof.owner.candidate, record)
                    self.assertIs(proof.resolve("owner.relations")[0], record.relations[0])
                    self.assertIs(proof.relation_bindings[0].target, record.acts[1])


class CandidateStructureTests(TestCase):
    def test_bad_candidate_shape_is_discarded_before_focus_in_both_orders(self):
        analysis = pilot.analyze("เขาไม่ดี. ผมอ่านปุ้มมา")
        (good,), _ = owned_projection(analysis)
        source = analysis.view
        assessment, = good.frames
        evidence = assessment.evidence[0]
        foreign_raw = replace(evidence, raw_span=(0, len(source.raw) + 1))
        cases = (
            ("Act span absent", replace(good, acts=(replace(good.acts[0], span=None), good.acts[1]))),
            ("Act span wrong type", replace(good, acts=(replace(good.acts[0], span="08"), good.acts[1]))),
            ("Act span out of bounds", replace(good, acts=(replace(good.acts[0], span=(0, 99)), good.acts[1]))),
            ("Relation endpoint wrong type", replace(good, relations=(replace(good.relations[0], target="1"),))),
            ("Relation endpoint out of bounds", replace(good, relations=(replace(good.relations[0], target=3),))),
            ("unknown span wrong shape", replace(good, unknown=(None,))),
            ("nested evidence wrong type", replace(good, references=(replace(good.references[0], evidence=(None,)),))),
            ("RAW span out of bounds", replace(good, frames=(replace(assessment,
                evidence=(foreign_raw, *assessment.evidence[1:])),))),
        )
        for fault, malformed in cases:
            for ordered in ((malformed, good), (good, malformed)):
                with self.subTest(fault=fault, invalid_first=ordered[0] is malformed):
                    result = offer_owned_readings(analysis, *ordered)
                    self.assertEqual((result.status, result.plan.strategy, result.selected_indices),
                                     ("PARTIAL", "ACKNOWLEDGE_SCOPED", (0,)))
                    selected, = result.candidates
                    self.assertIs(selected.frames[0], assessment)
                    self.assertIs(result.plan._assessments[0].proof.owner.candidate, selected)

    def test_all_malformed_readings_produce_safe_diagnostic(self):
        source = view("เขาไม่ดี.ซซซ")
        good = partial_reading(source)
        malformed = replace(good, acts=(replace(good.acts[0], span=None), good.acts[1]))
        with patch.object(pilot, "parse", return_value=(malformed,)):
            result = pilot.analyze(source.raw, graph_profile="A", conversation_foundation=True,
                                   external_vocabulary=False)
        self.assertEqual((result.status, result.plan.strategy, result.selected_indices),
                         ("UNSUPPORTED", "UNSUPPORTED", ()))
        self.assertIn("INVALID_ACT_SPAN", result.issues)
        self.assertFalse(result.plan._assessments)

    def test_malformed_legacy_reference_cannot_break_candidate_grouping(self):
        text = "ผมเป็นครู"
        baseline = pilot.analyze(text)
        expected, = (baseline.candidates[index] for index in baseline.selected_indices)
        self.assertIsNone(expected.frames[0].assessment)
        parse = pilot.parse
        for invalid_first in (False, True):
            with self.subTest(invalid_first=invalid_first):
                issued = []

                def inject(path, *args, **options):
                    offered = []
                    for record in parse(path, *args, **options):
                        if record.frames == expected.frames and record.acts == expected.acts:
                            issued.append(record)
                            ref = UnresolvedReference([], record.frames[0].evidence)
                            bad = replace(record, references=(ref,))
                            offered.extend((bad, record) if invalid_first else (record, bad))
                        else:
                            offered.append(record)
                    return tuple(offered)

                with patch.object(pilot, "parse", side_effect=inject):
                    result = pilot.analyze(text)
                good, = issued
                self.assertEqual((result.status, result.plan.strategy), (baseline.status, baseline.plan.strategy))
                self.assertEqual(len(result.candidates), 1)
                self.assertIs(result.candidates[0].frames[0], good.frames[0])


class MultiFrameIntegrityTests(TestCase):
    def test_missing_registry_and_untyped_projection_still_require_assessment(self):
        source = view("เขาไม่ดี")
        candidate = negative_third_party(source, object()).record
        projection = replace(candidate, frames=(legacy_frame(candidate.frames[0]),))
        with patch("experiments.thai_pilot.planner.assessment_clause", wraps=assessment_clause) as realize:
            result = project(source, (candidate,), projection)
        self.assertEqual((result.status, result.plan.strategy, result.plan.basis), ("SUPPORTED", "ABSTAIN", ()))
        self.assertEqual(result.plan._assessments[0].reason, "MISSING_OWNER")
        self.assertIsNone(result._sources)
        realize.assert_not_called()

    def test_single_frame_requires_original_typed_assessment_and_realizes_only_that_frame(self):
        analysis = pilot.analyze("เขาไม่ดี")
        (candidate,), _ = owned_projection(analysis)
        source, sources = analysis.view, analysis._sources
        frame, = candidate.frames
        for projection, expected in ((candidate, "ACKNOWLEDGE_SCOPED"),
                                     (replace(candidate, frames=(legacy_frame(frame),)), "ABSTAIN"),
                                     (replace(candidate, frames=(None,)), "ABSTAIN"),
                                     (replace(candidate, frames=()), "ABSTAIN")):
            with self.subTest(expected=expected, projected=len(projection.frames)):
                with patch("experiments.thai_pilot.planner.assessment_clause", wraps=assessment_clause) as realize:
                    result = project(source, (candidate,), projection, sources=sources)
                self.assertEqual((result.status, result.plan.strategy), ("SUPPORTED", expected))
                if expected == "ABSTAIN":
                    realize.assert_not_called()
                    self.assertEqual(result.plan.basis, ())
                else:
                    self.assertIs(realize.call_args.args[0], frame)
                    self.assertIs(result.plan._assessments[0].proof.frame, frame)
                    self.assertTrue(result.plan.basis)

    def test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened(self):
        for size in (2, 3):
            if size == 2:
                analysis = pilot.analyze("เขาไม่ดีและผมดี", conversation_foundation=True)
                (candidate,), selection = owned_projection(analysis)
                source = analysis.view
                owner, = selection.admitted_owners(source)
                peer = reissued_peer(owner)
                donor = peer.candidate
                sources = AnalysisSources.capture(owner.origin, (candidate, donor))
            else:
                # This frozen three-frame fixture has no producer-backed equivalent yet.
                source, fixture = multiclause_fixture()
                candidate = fixture.record
                donor = replace(candidate, frames=tuple(replace(frame) for frame in candidate.frames))
                sources = registry(source, (candidate, donor))
            frames = candidate.frames
            self.assertEqual(len(frames), size)
            self.assertEqual(candidate.frames, donor.frames)
            projections = (
                ("all", frames, size),
                ("reordered", frames[::-1], size),
                ("one untyped", (legacy_frame(frames[0]), *frames[1:]), size - 1),
                ("all untyped", tuple(legacy_frame(frame) for frame in frames), 0),
                ("foreign equal-value frame", (donor.frames[0], *frames[1:]), size - 1),
                ("one removed", frames[1:], size - 1),
            )
            for fault, projection, expected_proofs in projections:
                with self.subTest(size=size, fault=fault):
                    offered = replace(candidate, frames=projection)
                    with patch("experiments.thai_pilot.planner.assessment_clause", wraps=assessment_clause) as realize:
                        result = project(source, (candidate, donor), offered, sources=sources)
                    self.assertEqual((result.status, result.plan.strategy, result.plan.basis), ("SUPPORTED", "ABSTAIN", ()))
                    proofs = tuple(a.proof for a in result.plan._assessments if a.proof is not None)
                    self.assertEqual(len(proofs), expected_proofs)
                    self.assertEqual(len({id(proof.frame) for proof in proofs}), expected_proofs)
                    for proof in proofs:
                        self.assertIs(proof.owner.candidate, candidate)
                        self.assertTrue(any(proof.frame is frame for frame in projection))
                        self.assertTrue(all(proof.resolve(path) is not None for path in proof.paths))
                    realize.assert_not_called()
