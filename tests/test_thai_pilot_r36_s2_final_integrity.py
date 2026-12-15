"""Test-first controls from the independent verification of Phase 1."""

from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.assessment_binding import AssessmentProposal, admit_assessment
from experiments.thai_pilot.grammar import _assessment_reading, _sequence
from experiments.thai_pilot.knowledge import _build_snapshot
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import build_lattice
from experiments.thai_pilot.model import Relation
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.phrases import NominalPhrase, PhrasePart
from experiments.thai_pilot.source_binding import AnalysisOrigin, AnalysisSources, owner_invocation

from ._pilot_provenance_fixtures import (
    accepted_proof, analyze_equal_paths, assert_issued_path, offer_owned_readings, owned_projection,
)
from .test_thai_pilot_r36_s2_evidence_repair import project
from .test_thai_pilot_r36_s2_phase1 import (
    admitted_assessment_with_decoy, ambiguity_fixture, arbitrate, multiclause_fixture,
)


def analyze_readings(source, path, readings):
    with (patch.object(pilot, "view", return_value=source),
          patch.object(pilot, "paths", return_value=(path,)),
          patch.object(pilot, "parse", return_value=readings)):
        return pilot.analyze(source.raw, knowledge=foundation_knowledge(),
                             graph_profile="A", conversation_foundation=True,
                             external_vocabulary=False)


def registered(source, candidate):
    origin = AnalysisOrigin(source, None)
    return origin, AnalysisSources.capture(origin, (candidate,))


def relation_reading(cue_word, relation_kind, *, negative_left=False, cue_knowledge=None):
    knowledge = foundation_knowledge()
    cue_knowledge = knowledge if cue_knowledge is None else cue_knowledge
    source = view("เขา" + ("ไม่" if negative_left else "") + "ดี" + cue_word + "ผมดี")
    _, edges = build_lattice(source, pilot.Budget().max_edges, cue_knowledge)

    def edge(start, word, kind):
        match, = (item for item in edges if item.start == start and item.surface == word
                  and item.entry.kind == kind)
        return match

    left = [edge(0, "เขา", "PERSON")]
    if negative_left:
        left.append(edge(left[-1].end, "ไม่", "NEG"))
    left.append(edge(left[-1].end, "ดี", "QUALITY"))
    cue = edge(left[-1].end, cue_word, "LINK")
    right = (edge(cue.end, "ผม", "PERSON"), edge(cue.end + 2, "ดี", "QUALITY"))
    first, = _assessment_reading(tuple(left))
    second, = _assessment_reading(right)
    endpoints = (1, 0) if relation_kind == "CAUSE" else (0, 1)
    record = replace(first, frames=(*first.frames, *second.frames), acts=(*first.acts, *second.acts),
                     rules=(*first.rules, *second.rules), lexical_path=(*left, cue, *right),
                     relations=(Relation(relation_kind, *endpoints, cue.evidence),))
    return source, record


class FinalEvidenceIntegrityTests(TestCase):
    def assert_realizes_only_valid_proposal(self, source, candidate, relations, *, allowed):
        origin, registry = registered(source, candidate)
        owner, = registry.owners
        projected = replace(candidate, frames=candidate.frames[:1], relations=relations)
        proposal = AssessmentProposal(owner, projected.frames[0], projected.acts, relations)
        admission = admit_assessment(source, registry.select((candidate,)), proposal)
        with patch("experiments.thai_pilot.planner.assessment_clause",
                   wraps=pilot.plan.__globals__["assessment_clause"]) as realize:
            result = project(source, (candidate,), projected, origin=origin, sources=registry,
                             assessment_focus=projected.frames[0])
        self.assertEqual((result.status, result.sufficiency.search), ("SUPPORTED", "COMPLETE"))
        self.assertEqual(admission.proof is not None, allowed, admission.reason)
        self.assertEqual(realize.call_count, int(allowed))
        if allowed:
            proof = result.plan._assessments[0].proof
            self.assertIs(proof.owner, owner)
            self.assertIs(realize.call_args.args[0], proof.frame)
            self.assertIs(proof.resolve("owner.relations")[0], relations[0])
        else:
            self.assertEqual(result.plan.strategy, "ABSTAIN")
            self.assertFalse(result.plan.basis)
        return result

    def test_candidate_with_foreign_or_incomplete_boundary_cannot_hide_valid_reading(self):
        analysis = pilot.analyze("เขาไม่ดี. ผมอ่านปุ้มมา")
        (valid,), _ = owned_projection(analysis)
        relation, = valid.relations
        copied_cue = replace(valid, relations=(replace(relation, evidence=replace(relation.evidence)),))
        self.assertEqual(pilot._semantic_key(copied_cue), pilot._semantic_key(valid))
        incomplete = replace(valid, relations=())
        for name, invalid in (("foreign cue", copied_cue), ("missing boundary", incomplete)):
            for ordered in ((valid, invalid), (invalid, valid)):
                with self.subTest(fault=name, invalid_first=ordered[0] is invalid):
                    result = offer_owned_readings(analysis, *ordered)
                    self.assertEqual((result.status, result.plan.strategy), ("PARTIAL", "ACKNOWLEDGE_SCOPED"))
                    proof = result.plan._assessments[0].proof
                    self.assertIs(proof.resolve("owner.relations")[0], relation)
                    cue, = (edge for edge in valid.lexical_path if edge.evidence is relation.evidence)
                    self.assertIs(proof.relation_bindings[0].cue, cue)

    def test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous(self):
        raw = "เขาไม่ดี. ผมอ่านปุ้มมา"
        anchor = pilot.analyze(raw)
        (expected,), selection = owned_projection(anchor)
        anchor_owner, = selection.admitted_owners(anchor.view)
        snapshot = owner_invocation(anchor_owner).snapshot
        for reverse in (False, True):
            with self.subTest(reversed=reverse):
                generated = []
                original_register = pilot._registered_reading

                def observe(origin, reading, path, rejections):
                    owner = original_register(origin, reading, path, rejections)
                    if owner is not None:
                        generated.append((owner, reading, path))
                    return owner

                with patch.object(pilot, "_registered_reading", side_effect=observe):
                    result = analyze_equal_paths(raw, matches=lambda path: path == expected.lexical_path,
                                                 reverse=reverse, knowledge=snapshot,
                                                 conversation_foundation=True)
                self.assertEqual((result.status, result.plan.strategy), ("PARTIAL", "ACKNOWLEDGE_SCOPED"))
                (first_owner, _, first_path), (second_owner, _, second_path) = generated
                self.assertIsNot(first_owner.identity, second_owner.identity)
                self.assertEqual(first_path, second_path)
                self.assertTrue(all(a is not b for a, b in zip(first_path, second_path, strict=True)))
                for owner, original, path in generated:
                    self.assertIs(result._sources.registered_owner(owner.candidate), owner)
                    assert_issued_path(owner, origin=result._sources.origin, source=result.view)
                    self.assertIs(owner.candidate.lexical_path, path)
                    self.assertIs(owner.candidate.frames[0], original.frames[0])
                    self.assertIs(owner.candidate.relations[0], original.relations[0])
                    self.assertTrue(any(edge.evidence is original.relations[0].evidence for edge in path))
                _, selection = owned_projection(result)
                proof = accepted_proof(result.plan._assessments[0])
                self.assertIs(proof.owner, first_owner)
                self.assertEqual(result.plan.basis, proof.paths)
                self.assertFalse(result._sources.select((second_owner.candidate,)).owners)
                proposal = AssessmentProposal(second_owner, second_owner.candidate.frames[0],
                                              second_owner.candidate.acts, second_owner.candidate.relations)
                self.assertEqual(admit_assessment(result.view, selection, proposal).reason, "FOREIGN_OWNER")
        source, pair = ambiguity_fixture("clause-quality")
        for ordered in (pair, pair[::-1]):
            with self.subTest(reversed=ordered is not pair, distinct=True):
                result = arbitrate(source, ordered)
                self.assertEqual((result.status, result.plan.strategy), ("AMBIGUOUS", "CLARIFY_PHRASE"))
                self.assertEqual({item.proof.frame.polarity for item in result.plan._assessments},
                                 {"POSITIVE", "NEGATIVE"})

    def test_visible_endpoint_acts_do_not_replace_required_relation_proof(self):
        source, original = multiclause_fixture()
        candidate = original.record
        relation, other = candidate.relations
        foreign = replace(relation)
        for label, record, relations, allowed in (
            ("complete", candidate, (relation, other), True),
            ("missing", candidate, (other,), False),
            ("copy", candidate, (foreign, other), False),
            ("foreign owner", candidate, multiclause_fixture()[1].record.relations, False),
            ("wrong endpoint", candidate, (replace(relation, target=2), other), False),
            ("wrong cue", replace(candidate, relations=(replace(relation, evidence=candidate.frames[0].evidence[-1]),)),
             None, False),
            ("wrong cue omitted", replace(candidate, relations=(replace(relation, evidence=candidate.frames[0].evidence[-1]),)),
             (), False),
        ):
            with self.subTest(fault=label):
                self.assert_realizes_only_valid_proposal(source, record, record.relations if relations is None else relations,
                                                         allowed=allowed)

    def test_connected_clauses_without_registered_relation_do_not_compete(self):
        source, complete = relation_reading("แต่", "CONTRAST")
        missing = replace(complete, relations=())
        for ordered in ((complete, missing), (missing, complete)):
            with self.subTest(missing_first=ordered[0] is missing):
                result = analyze_readings(source, complete.lexical_path, ordered)
                self.assertEqual((result.status, result.plan.strategy), ("SUPPORTED", "ABSTAIN"))
                self.assertEqual(len(result.candidates), 1)
                self.assertIs(result.candidates[0].relations[0], complete.relations[0])
                self.assertTrue(all(item.proof is not None for item in result.plan._assessments))

    def test_cause_matches_grammar_clause_roles_and_uses_licensed_cue(self):
        for negative_left in (False, True):
            with self.subTest(negative_left=negative_left):
                source, record = relation_reading("เพราะ", "CAUSE", negative_left=negative_left)
                grammar = _sequence(record.lexical_path, lambda: None, lambda part, scope, context: _assessment_reading(part))
                self.assertEqual(bool(grammar), not negative_left)
                self.assert_realizes_only_valid_proposal(source, record, record.relations, allowed=not negative_left)
        source, record = relation_reading("แต่", "CONTRAST")
        self.assert_realizes_only_valid_proposal(source, record, record.relations, allowed=True)
        altered = replace(record, relations=(replace(record.relations[0], kind="COORDINATION"),))
        self.assert_realizes_only_valid_proposal(source, altered, altered.relations, allowed=False)

    def test_resource_only_link_and_quality_licensing(self):
        base = foundation_knowledge()
        def lexical_only(sense_id):
            self.assertEqual(sum(sense.id == sense_id for layer in base.resources for sense in layer.senses), 1)
            return _build_snapshot(tuple(
                replace(layer, senses=tuple(replace(sense, status="LEXICAL_ONLY") if sense.id == sense_id else sense
                                            for sense in layer.senses))
                for layer in base.resources
            ))
        for knowledge, allowed in ((base, True), (lexical_only("s.096"), False)):
            with self.subTest(kind="LINK", grounded=allowed):
                source, candidate = relation_reading("และ", "COORDINATION", cue_knowledge=knowledge)
                self.assert_realizes_only_valid_proposal(source, candidate, candidate.relations, allowed=allowed)
        for knowledge, allowed in ((base, True), (lexical_only("s.127"), False)):
            with self.subTest(kind="QUALITY", grounded=allowed):
                result = pilot.analyze("เขาไม่ดี", knowledge=knowledge, graph_profile="A", conversation_foundation=True)
                self.assertEqual(any(item.proof is not None for item in result.plan._assessments), allowed)

    def test_invalid_selected_indices_fail_closed_without_realization(self):
        source, item, decoy, registry = admitted_assessment_with_decoy()
        records = (item.record, decoy.record)
        origin = registry.origin
        for indices, candidates in (
            ((-1,), records), ((True,), records), ((False,), records), ((0,), ()), ((2,), records),
            ((0, 0), records), ((0.0,), records), (("0",), records), ([0], records), (None, records),
        ):
            with self.subTest(indices=indices, candidate_count=len(candidates)):
                with patch("experiments.thai_pilot.planner.assessment_clause") as realize:
                    result = project(source, candidates, item.record, origin=origin, sources=registry, indices=indices)
                self.assertEqual((result.status, result.plan.strategy, result.selected_indices),
                                 ("SUPPORTED", "ABSTAIN", ()))
                self.assertFalse(result.plan.basis)
                realize.assert_not_called()
        result = project(source, records, item.record, origin=origin, sources=registry, indices=(0,))
        self.assertIs(result.plan._assessments[0].proof.owner, registry.owners[0])

    def test_mutable_nested_evidence_is_rejected_on_first_and_repeated_admission(self):
        analysis = pilot.analyze("เขาไม่ดี. ผมอ่านปุ้มมา")
        (stable,), selection = owned_projection(analysis)
        source, origin = analysis.view, analysis._sources.origin
        ref, = stable.references
        fragment = next(edge for edge in stable.lexical_path if edge.evidence is ref.evidence[0])
        for location, operation in (
            ("references", "clear"), ("references", "replace"), ("references", "reorder"),
            ("ref.evidence", "clear"), ("ref.evidence", "replace"), ("phrase.part.lexemes", "clear"),
        ):
            with self.subTest(location=location, operation=operation):
                if location == "references":
                    alias = [ref, replace(ref, role="DETAIL")]
                    candidate = replace(stable, references=alias)
                    replacement = replace(ref)
                elif location == "ref.evidence":
                    alias = list(ref.evidence)
                    candidate = replace(stable, references=(replace(ref, evidence=alias),))
                    replacement = replace(ref.evidence[0])
                else:
                    alias = [fragment]
                    phrase = NominalPhrase(fragment, (PhrasePart("HEAD", alias),))
                    candidate = replace(stable, references=(replace(ref, phrase=phrase),))
                    replacement = replace(fragment)
                registry = AnalysisSources.capture(origin, (candidate,))
                selection = registry.select((candidate,))
                proposal = AssessmentProposal(registry.owners[0], candidate.frames[0], candidate.acts,
                                              candidate.relations, candidate.relations[0])
                before = admit_assessment(source, selection, proposal)
                if operation == "clear":
                    alias.clear()
                elif operation == "replace":
                    alias[0] = replacement
                else:
                    alias.reverse()
                after = admit_assessment(source, selection, proposal)
                self.assertEqual((before.reason, after.reason), ("INVALID_EVIDENCE_RECORD", "INVALID_EVIDENCE_RECORD"))
                self.assertIsNone(before.proof)
                self.assertIsNone(after.proof)
        registry = analysis._sources
        owner, = registry.owners
        selection = registry.select((stable,))
        proposal = AssessmentProposal(owner, stable.frames[0], stable.acts, stable.relations, stable.relations[0])
        for repeat in (False, True):
            with self.subTest(immutable=True, repeated=repeat):
                proof = admit_assessment(source, selection, proposal).proof
                self.assertIs(proof.owner.candidate, stable)
                self.assertIs(proof.resolve("owner.relations")[0], stable.relations[0])
                self.assertIs(proof.relation_bindings[0].cue.evidence, stable.relations[0].evidence)

    def test_multi_frame_regression_keeps_per_frame_proof_and_abstains(self):
        source, reading = multiclause_fixture()
        candidate = reading.record
        origin, registry = registered(source, candidate)
        with patch("experiments.thai_pilot.planner.assessment_clause") as realize:
            result = project(source, (candidate,), candidate, origin=origin, sources=registry)
        self.assertEqual((result.status, result.plan.strategy, result.plan.basis), ("SUPPORTED", "ABSTAIN", ()))
        self.assertEqual(len(result.plan._assessments), len(candidate.frames))
        for frame, admission in zip(candidate.frames, result.plan._assessments, strict=True):
            proof = accepted_proof(admission)
            self.assertIs(proof.frame, frame)
            self.assertTrue(all(proof.resolve(path) is not None for path in proof.paths))
        realize.assert_not_called()
