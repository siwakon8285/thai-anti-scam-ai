"""Supplementary Phase 1 evidence integrity tests at the Pilot handoffs."""

from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from experiments.thai_pilot import _analyze_request, _result, analyze, planner
from experiments.thai_pilot.assessment_binding import AssessmentProposal, admit_assessment
from experiments.thai_pilot.lexicon import Lexeme
from experiments.thai_pilot.model import Act, Relation, UnresolvedReference
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.resources import Entry
from experiments.thai_pilot.source_binding import AnalysisOrigin, AnalysisSources
from thai_ai.conversation import TurnKey

from ._pilot_provenance_fixtures import accepted_proof, owned_projection, reissued_peer
from .test_thai_pilot_r36_s2_phase1 import (
    multiclause_fixture, negative_third_party,
)


def partial_reading(source):
    closed = negative_third_party(source, object()).record
    end = closed.acts[0].span[1]
    cue = Lexeme(".", Entry(".", "PUNCTUATION", "."), source.span(end, end + 1))
    fragment = Lexeme(source.nfc[end + 1:], Entry("", "UNKNOWN", ""),
                      source.span(end + 1, len(source.nfc)))
    return replace(
        closed, acts=(*closed.acts, Act("PARTIAL_ARGUMENT", fragment.evidence.nfc_span)),
        unknown=(fragment.evidence.nfc_span,), lexical_path=(*closed.lexical_path, cue, fragment),
        relations=(Relation("DISCOURSE_BOUNDARY", 0, 1, cue.evidence, "INDEPENDENT"),),
        references=(UnresolvedReference("THEME", (fragment.evidence,)),),
    )


def project(source, candidates, projected, *, sources=None, origin=None, status="SUPPORTED", indices=(0,),
            assessment_focus=None):
    return _result(
        source, status, candidates=candidates, frames=projected.frames, acts=projected.acts,
        relations=projected.relations, unknown=projected.unknown, selected_indices=indices,
        sources=sources, origin=origin, refined_plan=True, assessment_focus=assessment_focus,
    )


def admit(source, record, frame=None, *, acts=None, relations=None):
    sources = AnalysisSources.capture(AnalysisOrigin(source, None), (record,))
    owner, = sources.owners
    proposal = AssessmentProposal(
        owner, record.frames[0] if frame is None else frame,
        record.acts if acts is None else acts, record.relations if relations is None else relations,
    )
    return admit_assessment(source, sources.select((record,)), proposal)


class EvidenceRepairTests(TestCase):
    def assert_no_assertion(self, result, status):
        self.assertEqual((result.status, result.sufficiency.search), (status, "COMPLETE"))
        self.assertIn(result.plan.strategy, {"ABSTAIN", "CLARIFY", "CLARIFY_PHRASE"})
        self.assertFalse(result.plan.basis)

    def assert_partial_proof(self, result, records, sources):
        self.assertEqual((result.status, result.sufficiency.search), ("PARTIAL", "COMPLETE"))
        self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
        self.assertIn("owner.relations", result.plan.basis)
        admissions = result.plan._assessments
        self.assertEqual(len(admissions), len(records))
        for admission, record in zip(admissions, records, strict=True):
            self.assertEqual(admission.reason, "ACCEPTED")
            proof = admission.proof
            relation, = record.relations
            owner, = sources.select((record,)).owners
            self.assertIs(proof.owner, owner)
            self.assertIs(proof.clause, record.acts[0])
            self.assertIs(proof.resolve("owner.relations")[0], relation)
            binding, = proof.relation_bindings
            self.assertIs(binding.relation, relation)
            self.assertIs(binding.source, record.acts[0])
            self.assertIs(binding.target, record.acts[1])
            cue, = (edge for edge in record.lexical_path if edge.evidence is relation.evidence)
            self.assertIs(binding.cue, cue)
            self.assertIs(binding.cue.evidence, relation.evidence)
            self.assertEqual(proof.resolve("assessment.evidence_refs.quality").entry.sense_id, "s.127")
            self.assertEqual(proof.frame.negates, "PREDICATE")

    def test_independent_boundary_is_retained_with_the_owning_clause(self):
        analysis = analyze("เขาไม่ดี. ผมอ่านปุ้มมา")
        (record,), _ = owned_projection(analysis)
        self.assertTrue(analysis.unknown)
        sources = analysis._sources
        result = project(analysis.view, (record,), record, status="PARTIAL", sources=sources)
        self.assert_partial_proof(result, (record,), sources)

    def test_shared_partial_retains_each_proof_after_permutation(self):
        analysis = analyze("เขาไม่ดี. ผมอ่านปุ้มมา")
        (record,), selection = owned_projection(analysis)
        first, = selection.admitted_owners(analysis.view)
        second = reissued_peer(first)
        records = (record, second.candidate)
        self.assertEqual(records[0], records[1])
        self.assertIsNot(records[0].relations[0], records[1].relations[0])
        source = analysis.view
        sources = AnalysisSources(first.origin, (first, second))
        for ordered in (records, records[::-1]):
            with self.subTest(reverse=ordered[0] is records[1]):
                result = project(source, ordered, ordered[0], status="PARTIAL", indices=(0, 1), sources=sources)
                self.assert_partial_proof(result, ordered, sources)

    def test_partial_does_not_use_a_relation_missing_or_borrowed_at_the_handoff(self):
        source = view("เขาไม่ดี.ซซซ")
        record, donor = (partial_reading(source) for _ in range(2))
        relation, = record.relations
        sources = AnalysisSources.capture(AnalysisOrigin(source, None), (record, donor))
        faults = {
            "omitted": (), "other owner": donor.relations, "copy": (replace(relation),),
            "reversed endpoints": (replace(relation, source=1, target=0),),
        }
        for name, projection in faults.items():
            with self.subTest(fault=name):
                result = project(source, (record, donor), replace(record, relations=projection),
                                 status="PARTIAL", sources=sources)
                self.assert_no_assertion(result, "PARTIAL")

    def test_partial_checks_relation_in_each_registered_candidate(self):
        source = view("เขาไม่ดี.ซซซ")
        record = partial_reading(source)
        relation, = record.relations
        bad_records = {
            "missing": replace(record, relations=()),
            "borrowed cue by value": replace(record, relations=(replace(relation, evidence=replace(relation.evidence)),)),
            "boolean target": replace(record, relations=(replace(relation, target=True),)),
            "target is focus itself": replace(record, relations=(replace(relation, target=0),)),
            "QUALITY as cue": replace(record, relations=(replace(relation, evidence=record.frames[0].evidence[-1]),)),
            "target fragment as cue": replace(record, relations=(
                replace(relation, evidence=record.lexical_path[-1].evidence),)),
            "relation with LINK semantics marked independent": replace(record, relations=(
                replace(relation, kind="COORDINATION"),)),
        }
        for name, forged in bad_records.items():
            with self.subTest(fault=name):
                sources = AnalysisSources.capture(AnalysisOrigin(source, None), (forged,))
                self.assert_no_assertion(project(source, (forged,), forged, status="PARTIAL", sources=sources), "PARTIAL")
        # Equal by value to the valid boundary, but only one reading owns its cue.
        for records in ((record, bad_records["borrowed cue by value"]),
                        (bad_records["borrowed cue by value"], record)):
            with self.subTest(borrowed_first=records[0] is not record):
                sources = AnalysisSources.capture(AnalysisOrigin(source, None), records)
                self.assert_no_assertion(project(source, records, records[0], status="PARTIAL",
                                                 sources=sources, indices=(0, 1)), "PARTIAL")

    def test_direct_relation_checks_cue_role_position_and_endpoints(self):
        coordinated = analyze("เขาไม่ดีและผมไม่ดี")
        independent = analyze("เขาไม่ดี. ผมอ่านปุ้มมา")

        def proposal_from(analysis):
            (candidate,), selection = owned_projection(analysis)
            owner, = selection.admitted_owners(analysis.view)
            relation, = candidate.relations
            boundary = relation if analysis.status == "PARTIAL" else None
            return AssessmentProposal(owner, candidate.frames[0], candidate.acts, candidate.relations, boundary), selection

        coordination, coordinated_selection = proposal_from(coordinated)
        boundary, independent_selection = proposal_from(independent)
        for analysis, proposal, selection in ((coordinated, coordination, coordinated_selection),
                                               (independent, boundary, independent_selection)):
            relation, = proposal.relations
            with self.subTest(valid=relation.kind):
                proof = accepted_proof(admit_assessment(analysis.view, selection, proposal))
                self.assertIs(proof.owner, proposal.owner)
                self.assertTrue(any(item is relation for item in proof.resolve("owner.relations")))

        link, = coordination.relations
        dot, = boundary.relations
        faults = {
            "quality entry": (coordinated, coordination, replace(link, evidence=coordination.frame.evidence[-1]),
                              "INVALID_RELATION_EVIDENCE"),
            "period with wrong direction": (independent, boundary, replace(dot, source=1, target=0),
                                            "INVALID_RELATION_ENDPOINT"),
            "marker from target": (coordinated, coordination,
                                   replace(link, evidence=coordination.owner.candidate.frames[1].evidence[0]),
                                   "INVALID_RELATION_EVIDENCE"),
            "one endpoint for coordination": (coordinated, coordination, replace(link, source=None),
                                              "INVALID_RELATION_ENDPOINT"),
            "invented relation": (coordinated, coordination,
                                  replace(link, kind="INVENTED", evidence=coordination.frame.evidence[0]),
                                  "INVALID_RELATION_EVIDENCE"),
            "wrong LINK concept": (coordinated, coordination, replace(link, kind="CONTRAST"),
                                   "INVALID_RELATION_EVIDENCE"),
        }
        for name, (analysis, proposal, relation, reason) in faults.items():
            with self.subTest(fault=name):
                source = analysis.view
                record = replace(proposal.owner.candidate, relations=(relation,))
                sources = AnalysisSources.capture(proposal.owner.origin, (record,))
                diagnostic, = sources.owners
                selection = sources.select((record,))
                self.assertFalse(selection.admitted_owners(source))
                forged = replace(proposal, owner=diagnostic, relations=record.relations,
                                 independent_boundary=relation if proposal.independent_boundary else None)
                admission = admit_assessment(source, selection, forged)
                self.assertEqual(admission.reason, reason)
                self.assertIsNone(admission.proof)
                with patch.object(planner, "assessment_clause", wraps=planner.assessment_clause) as realize:
                    plan = planner._plan_assessment(source, selection, forged)
                self.assertEqual(plan.publication_decision.result.status, "REJECTED")
                realize.assert_not_called()

        # These two frozen controls require two boundaries on one three-clause record.
        source, reading = multiclause_fixture()
        record = reading.record
        link, dot = record.relations
        for name, relation in (
            ("cue designates other clause", replace(link, evidence=dot.evidence)),
            ("skipped intervening clause", replace(link, target=2)),
        ):
            with self.subTest(fault=name):
                forged = replace(record, relations=(relation,))
                self.assertIsNone(admit(source, forged).proof)

    def test_relation_must_have_grounded_unambiguous_cue(self):
        source, reading = multiclause_fixture()
        record = reading.record
        link, _ = record.relations
        cue = next(edge for edge in record.lexical_path if edge.evidence is link.evidence)
        weak = replace(cue, entry=replace(cue.entry, status="LEXICAL_ONLY"))
        no_sense = replace(cue, entry=replace(cue.entry, sense_id=""))
        edited = replace(cue, transform="SPELLING_EDIT")
        for replacement in (weak, no_sense, edited):
            with self.subTest(entry=replacement.entry.status, sense=replacement.entry.sense_id,
                              transform=replacement.transform):
                path = tuple(replacement if edge is cue else edge for edge in record.lexical_path)
                self.assertIsNone(admit(source, replace(record, lexical_path=path)).proof)

    def test_unknown_evidence_cannot_include_the_boundary_that_authorizes_focus(self):
        source = view("เขาไม่ดี.ซซซ")
        record = partial_reading(source)
        invalid = replace(record, unknown=(record.relations[0].evidence.nfc_span, *record.unknown))
        sources = AnalysisSources.capture(AnalysisOrigin(source, None), (invalid,))
        result = project(source, (invalid,), invalid, status="PARTIAL", sources=sources)
        self.assert_no_assertion(result, "PARTIAL")

    def test_malformed_relation_evidence_is_rejected_without_raising(self):
        source, reading = multiclause_fixture()
        record = reading.record
        relation, _ = record.relations
        malformed = (
            replace(relation, evidence=replace(relation.evidence, nfc_span=None)),
            replace(relation, target=[]),
        )
        for relation in malformed:
            with self.subTest(relation=relation):
                self.assertIsNone(admit(source, replace(record, relations=(relation,))).proof)
        source = view("เขาไม่ดี.ซซซ")
        record = partial_reading(source)
        relation, = record.relations
        invalid = replace(record, relations=(replace(relation, evidence=replace(relation.evidence, nfc_span=None)),))
        sources = AnalysisSources.capture(AnalysisOrigin(source, None), (invalid,))
        with self.subTest(route="PARTIAL"):
            self.assert_no_assertion(project(source, (invalid,), invalid, status="PARTIAL", sources=sources), "PARTIAL")

    def test_missing_or_stale_registration_cannot_rebind_old_candidate(self):
        analysis = _analyze_request("เขาไม่ดี", turn=TurnKey("audit-old", 1, 2))
        source, sources = analysis.view, analysis._sources
        old = sources.origin
        record, = (analysis.candidates[index] for index in analysis.selected_indices)
        control = project(source, (record,), record, sources=sources, origin=old)
        self.assertIs(control.plan._assessments[0].proof.owner, sources.owners[0])
        for origin in (AnalysisOrigin(source, old.turn), AnalysisOrigin(source, replace(old.turn, generation=2)),
                       AnalysisOrigin(source, replace(old.turn, session_id="audit-new"))):
            for registration in (None, sources):
                with self.subTest(turn=origin.turn, supplied=registration is not None):
                    result = project(source, (record,), record, origin=origin, sources=registration)
                    self.assert_no_assertion(result, "SUPPORTED")
        equal_but_unregistered = replace(record)
        result = project(source, (equal_but_unregistered,), equal_but_unregistered, sources=sources, origin=old)
        self.assert_no_assertion(result, "SUPPORTED")

    def test_mutation_of_input_path_cannot_invalidate_an_accepted_proof(self):
        source = view("เขาไม่ดี")
        original = negative_third_party(source, object()).record
        for action in ("remove", "replace", "reorder"):
            with self.subTest(action=action):
                path = list(original.lexical_path)
                record = replace(original, lexical_path=path)
                accepted = admit(source, record)
                if action == "remove":
                    path.pop()
                elif action == "replace":
                    path[-1] = replace(path[-1])
                else:
                    path.reverse()
                if accepted.proof is not None:
                    proof = accepted.proof
                    self.assertEqual(proof.owner.candidate.lexical_path, original.lexical_path)
                    self.assertIs(proof.resolve("assessment.evidence_refs.quality"),
                                  proof.owner.candidate.lexical_path[2])

    def test_mutable_frame_evidence_is_rejected_before_proof_creation(self):
        source = view("เขาไม่ดี")
        original = negative_third_party(source, object()).record
        evidence = list(original.frames[0].evidence)
        frame = replace(original.frames[0], evidence=evidence)
        record = replace(original, frames=(frame,))
        before = admit(source, record)
        evidence.reverse()
        self.assertIsNone(before.proof)

    def test_multi_frame_abstention_keeps_admissions_and_analysis_verdict(self):
        source, reading = multiclause_fixture()
        record = reading.record
        sources = AnalysisSources.capture(AnalysisOrigin(source, None), (record,))
        result = project(source, (record,), record, sources=sources)
        self.assert_no_assertion(result, "SUPPORTED")
        self.assertEqual(len(result.plan._assessments), 3)
        for admission, frame in zip(result.plan._assessments, record.frames, strict=True):
            self.assertEqual(admission.reason, "ACCEPTED")
            self.assertIs(admission.proof.owner, sources.owners[0])
            self.assertIs(admission.proof.frame, frame)

    def test_exploratory_thai_forms_keep_meaning_and_source(self):
        cases = (
            ("ผมดีอะ", "SPEAKER", None, "CLAUSE_PREDICATE", "POSITIVE", None),
            (" ฉัน ดี อะ ", "SPEAKER", None, "CLAUSE_PREDICATE", "POSITIVE", None),
            ("เขาไม่ดี", "THIRD_PARTY", None, "CLAUSE_PREDICATE", "NEGATIVE", None),
            ("คุณเป็นนักเรียนไม่ดี", None, "ADDRESSEE", "ROLE_COMPLEMENT", "POSITIVE", "NEGATIVE"),
        )
        for text, person, actor, attachment, polarity, modifier in cases:
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                admission, = result.plan._assessments
                proof = admission.proof
                frame = proof.frame
                self.assertIs(proof.owner.candidate, result.candidates[result.selected_indices[0]])
                self.assertEqual((frame.assessment.person, frame.actor, frame.assessment.attachment,
                                  frame.polarity, frame.assessment.modifier_polarity),
                                 (person, actor, attachment, polarity, modifier))
                edge = proof.resolve("assessment.evidence_refs.quality")
                self.assertIs(edge.evidence, frame.evidence[frame.assessment.evidence_refs.quality])
                self.assertEqual((edge.entry.sense_id, edge.evidence), ("s.127", result.view.span(edge.start, edge.end)))
        for text in ("ดีอะ", "เขาไม่ดีปะ"):
            with self.subTest(text=text):
                self.assertFalse(analyze(text).plan._assessments)
