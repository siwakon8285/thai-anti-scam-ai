"""Test-first controls for graph issuance and detached publication eligibility."""

from dataclasses import dataclass, replace
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.knowledge import KnowledgeBase
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import edge_is_issued
from experiments.thai_pilot.noun_inference import GraphEdgeWitness
from experiments.thai_pilot.source_binding import (AnalysisSources, CandidateOwner, SourceSelection,
                                                   issue_candidate, issue_graph_edges, owner_invocation)

from .test_thai_pilot_graph_proof_ownership import AMBIGUOUS, DRINK_SENSES, analyze, watch_realizer
from .test_thai_pilot_r30_graph import supplement


UNIQUE = "เขาดื่มโกโก้"


class GraphAuthorityFixtureError(Exception):
    """A required native graph authority was unavailable to the contrast."""


@dataclass(frozen=True)
class IssuedReading:
    snapshot: KnowledgeBase
    result: pilot.Analysis
    owner: CandidateOwner
    witness: GraphEdgeWitness


def issued_reading(snapshot, *, text=UNIQUE, synset=None):
    result = analyze(snapshot, text)
    expected = "SUPPORTED" if synset is None else "AMBIGUOUS"
    if result.status != expected or result._sources is None:
        raise GraphAuthorityFixtureError(f"Expected a native {expected} graph analysis, got {result.status}")
    readings = tuple((candidate, proof) for index in result.selected_indices
                     for candidate in (result.candidates[index],) for proof in candidate.graph_inferences
                     if synset is None or proof.synset == synset)
    if len(readings) != 1:
        raise GraphAuthorityFixtureError("Expected one native reading for the requested graph proof")
    (candidate, proof), = readings
    owner = result._sources.registered_owner(candidate)
    invocation = owner_invocation(owner) if owner is not None else None
    if invocation is None or invocation.snapshot is not snapshot:
        raise GraphAuthorityFixtureError("The native candidate must have current Snapshot authority")
    witnesses = tuple(witness for witness in invocation.graph_edges.values() if witness.proof is proof)
    if len(witnesses) != 1:
        raise GraphAuthorityFixtureError("Expected the exact producer witness of the selected graph proof")
    return IssuedReading(snapshot, result, owner, witnesses[0])


class GraphIssuerAuthorityTests(TestCase):
    def setUp(self):
        self.snapshot = foundation_knowledge()

    def assert_origin_keeps_witness(self, reading):
        witness = reading.witness
        invocation = owner_invocation(reading.owner)
        self.assertIs(invocation.snapshot, reading.snapshot)
        self.assertIs(invocation.graph_edges[id(witness.edge)], witness)
        self.assertIs(witness.edge.inference, witness.proof)
        self.assertIs(witness.proof.evidence, witness.edge.evidence)
        self.assertTrue(edge_is_issued(witness.edge, reading.result.view, reading.snapshot))
        self.assertIsNone(issue_candidate(reading.owner))

    def test_same_owner_native_issuance(self):
        reading = issued_reading(self.snapshot)
        self.assert_origin_keeps_witness(reading)
        self.assertIs(reading.result.graph_inferences[0], reading.witness.proof)

    def test_repeated_same_owner_issuance_is_idempotent(self):
        reading = issued_reading(self.snapshot)
        for repeat in (1, 2):
            with self.subTest(repeat=repeat):
                edge, = issue_graph_edges(reading.owner.origin, self.snapshot, (reading.witness,))
                self.assertIs(edge, reading.witness.edge)
                self.assert_origin_keeps_witness(reading)

    def test_equal_witness_cannot_replace_original_same_owner_authority(self):
        reading = issued_reading(self.snapshot)
        alias = replace(reading.witness)
        self.assertEqual(alias, reading.witness)
        self.assertIsNot(alias, reading.witness)
        issue_graph_edges(reading.owner.origin, self.snapshot, (alias,))
        self.assertTrue(owner_invocation(reading.owner).graph_edges[id(alias.edge)] is reading.witness,
                        "An equal witness replaced the live issuer witness")
        self.assert_origin_keeps_witness(reading)

    def test_foreign_issued_proof_cannot_move_between_analyses(self):
        donor = issued_reading(self.snapshot)
        target = issued_reading(self.snapshot)
        self.assertEqual(donor.witness.proof, target.witness.proof)
        self.assertIsNot(donor.witness.proof, target.witness.proof)
        returned = issue_graph_edges(target.owner.origin, self.snapshot, (donor.witness,))
        self.assertEqual((len(returned), edge_is_issued(donor.witness.edge, donor.result.view, self.snapshot),
                          edge_is_issued(donor.witness.edge, target.result.view, self.snapshot)), (0, True, False))
        self.assert_origin_keeps_witness(donor)
        self.assert_origin_keeps_witness(target)

    def test_fresh_edge_cannot_adopt_foreign_proof_and_evidence(self):
        donor = issued_reading(self.snapshot)
        target = issued_reading(self.snapshot)
        foreign, local = donor.witness, target.witness
        edge = replace(local.edge, evidence=foreign.evidence, inference=foreign.proof)
        mixed = replace(local, edge=edge, evidence=foreign.evidence, proof=foreign.proof,
                        anchor=foreign.anchor, path=foreign.path)
        self.assertTrue(mixed.matches())
        self.assertIsNot(mixed.edge, foreign.edge)
        self.assertEqual(mixed.evidence, local.evidence)
        returned = issue_graph_edges(target.owner.origin, self.snapshot, (mixed,))
        self.assertEqual((len(returned), edge_is_issued(edge, target.result.view, self.snapshot)), (0, False))
        self.assert_origin_keeps_witness(donor)
        self.assert_origin_keeps_witness(target)

    def test_direct_issuer_checks_nested_operand_evidence(self):
        donor = issued_reading(self.snapshot)
        target = issued_reading(self.snapshot)
        local = target.witness
        proof = replace(local.proof, evidence=donor.witness.evidence)
        edge = replace(local.edge, inference=proof)
        malformed = replace(local, edge=edge, proof=proof)
        self.assertIs(edge.inference, malformed.proof)
        self.assertEqual(proof.evidence, edge.evidence)
        self.assertIsNot(proof.evidence, edge.evidence)
        returned = issue_graph_edges(target.owner.origin, self.snapshot, (malformed,))
        self.assertEqual((len(returned), edge_is_issued(edge, target.result.view, self.snapshot)), (0, False))
        self.assert_origin_keeps_witness(target)

    def test_foreign_predicate_cannot_rebind_a_current_proof(self):
        donor = issued_reading(self.snapshot)
        target = issued_reading(self.snapshot)
        forged = replace(target.witness, head=donor.witness.head, head_evidence=donor.witness.head_evidence)
        self.assertTrue(forged.matches())
        self.assertIsNot(forged.head, target.witness.head)
        returned = issue_graph_edges(target.owner.origin, self.snapshot, (forged,))
        original = owner_invocation(target.owner).graph_edges[id(target.witness.edge)]
        self.assertEqual((len(returned), original is target.witness), (0, True))
        self.assert_origin_keeps_witness(target)

    def test_mixed_owner_witness_preserves_both_snapshots_in_both_offer_orders(self):
        other = supplement(self.snapshot, "LEXICAL_ONLY", ("น้ำอัดลม",))
        infer = pilot.infer_edges
        for source, receiving in ((self.snapshot, other), (other, self.snapshot)):
            for foreign_first in (False, True):
                with self.subTest(source_is_foundation=source is self.snapshot, foreign_first=foreign_first):
                    donor = issued_reading(source, text=AMBIGUOUS, synset=DRINK_SENSES[0])
                    offered = []

                    def emit(*args, **kwargs):
                        for key, current in infer(*args, **kwargs):
                            if current.proof.synset != DRINK_SENSES[0]:
                                yield key, current
                                continue
                            mixed = replace(donor.witness, head=current.head, head_evidence=current.head_evidence)
                            if not mixed.matches():
                                raise GraphAuthorityFixtureError("The mixed witness must pass outer structure checks")
                            offered.append((current, mixed))
                            if foreign_first:
                                yield key, mixed
                            yield key, current
                            if not foreign_first:
                                yield key, mixed

                    with patch.object(pilot, "infer_edges", new=emit), watch_realizer() as calls:
                        result = analyze(receiving)
                    if len(offered) != 1:
                        raise GraphAuthorityFixtureError("Expected exactly one mixed witness in the producer contrast")
                    current, mixed = offered[0]
                    self.assertEqual((result.status, result.plan.strategy, len(result.selected_indices), calls),
                                     ("AMBIGUOUS", "CLARIFY_GRAPH_SENSE", 2, []))
                    self.assertEqual((any(edge is mixed.edge for edge in result.lexemes),
                                      any(edge is current.edge for edge in result.lexemes),
                                      edge_is_issued(mixed.edge, donor.result.view, source),
                                      edge_is_issued(mixed.edge, result.view, receiving)), (False, True, True, False))
                    self.assert_origin_keeps_witness(donor)


class GraphDetachedSelectionTests(TestCase):
    def setUp(self):
        self.snapshot = foundation_knowledge()
        self.current = issued_reading(self.snapshot)
        self.donor = issued_reading(self.snapshot)

    def rejected_foreign(self):
        good = self.current.owner.candidate
        foreign = self.donor.witness.proof
        self.assertEqual(good.graph_inferences, (foreign,))
        self.assertIsNot(good.graph_inferences[0], foreign)
        bad = replace(good, graph_inferences=(foreign,))
        self.assert_registration_denies(bad)
        return bad

    def coverage_gap(self):
        good = self.current.owner.candidate
        head = self.current.witness.head
        if not good.lexical_path[0].end <= head.start:
            raise GraphAuthorityFixtureError("A graph candidate with a separate leading subject is required")
        gap = replace(good, lexical_path=good.lexical_path[1:])
        self.assert_registration_denies(gap)
        return gap

    def assert_registration_denies(self, candidate):
        reasons = set()
        owner = pilot._registered_reading(self.current.owner.origin, candidate, candidate.lexical_path, reasons)
        self.assertTrue(owner is None, "The contrast must fail normal Candidate Registration")
        self.assertTrue(reasons)

    def capture(self, *candidates):
        return AnalysisSources.capture(self.current.owner.origin, candidates)

    def test_detached_capture_keeps_valid_exact_candidate(self):
        good = self.current.owner.candidate
        captured = self.capture(good)
        owner, = captured.select((good,)).owners
        self.assertIs(owner.candidate, good)
        self.assertIs(owner.origin, self.current.owner.origin)
        self.assertIs(owner_invocation(owner), owner_invocation(self.current.owner))
        self.assertIs(captured.graph_proofs(good)[0], self.current.witness.proof)

    def test_rejected_foreign_candidate_cannot_be_captured_as_selectable(self):
        bad = self.rejected_foreign()
        captured = self.capture(bad)
        self.assertEqual((len(captured.owners), len(captured.select((bad,)).owners)), (0, 0))

    def test_path_issuance_cannot_replace_complete_admission(self):
        gap = self.coverage_gap()
        captured = self.capture(gap)
        self.assertEqual((len(captured.owners), len(captured.select((gap,)).owners)), (0, 0))

    def test_mixed_capture_keeps_valid_projection_in_both_candidate_orders(self):
        bad = self.rejected_foreign()
        good = self.current.owner.candidate
        for candidates in ((good, bad), (bad, good)):
            with self.subTest(foreign_first=candidates[0] is bad):
                captured = self.capture(*candidates)
                owner, = captured.select((good,)).owners
                projected = captured.owner_of_projection(good.frames)
                self.assertIs(owner.candidate, good)
                self.assertIs(captured.graph_proofs(good)[0], self.current.witness.proof)
                self.assertEqual((len(captured.owners), projected is owner, len(captured.select((bad,)).owners)),
                                 (1, True, 0))

    def test_foreign_only_detached_result_has_no_selected_frame_or_realization(self):
        bad = self.rejected_foreign()
        source = self.current.result
        with watch_realizer() as calls:
            result = pilot._result(source.view, source.status, lexemes=source.lexemes, candidates=(bad,),
                                   frames=bad.frames, acts=bad.acts, unknown=bad.unknown, relations=bad.relations,
                                   selected_indices=(0,), refined_plan=True, graph_responses=True,
                                   conversation_foundation=True, sources=self.capture(bad))
        self.assertEqual((result.selected_indices, len(result.frames), len(calls)), ((), 0, 0))
        self.assertIn(result.plan.strategy, {"ABSTAIN", "UNSUPPORTED"})

    def test_planner_rejects_owner_with_path_issuance_but_no_admission(self):
        gap = self.coverage_gap()
        origin = self.current.owner.origin
        path_owner = CandidateOwner(origin, gap)
        issue_candidate(path_owner)
        selection = SourceSelection(origin, (path_owner,))
        with watch_realizer() as calls:
            plan = pilot.plan(origin.view, self.current.result.status, (gap,), gap.frames, gap.acts,
                              gap.unknown, gap.relations, refined=True, graph_responses=True,
                              conversation_foundation=True, _selection=selection)
        self.assertEqual(len(calls), 0)
        self.assertIn(plan.strategy, {"ABSTAIN", "UNSUPPORTED"})
