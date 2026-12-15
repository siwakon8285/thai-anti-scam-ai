"""Verify the compiler and handoff used by the unchanged Q2 oracle."""

from unittest import TestCase
from unittest.mock import patch

from experiments.thai_pilot import knowledge, lexicon, planner
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from tests import test_thai_pilot_r36_s2_phase1 as frozen


Q2_SENSE = "fixture.q2"
Q2_METHOD = "test_s2_t10_qualified_role_binds_a_different_licensed_sense"


class Q2ProvenanceTests(TestCase):
    def replay(self):
        compiled, lattices, handoffs = [], [], []
        compile_snapshot = knowledge._build_snapshot
        build_lattice = lexicon.build_lattice
        planner_input = frozen.planner_input

        def capture_snapshot(*args, **kwargs):
            snapshot = compile_snapshot(*args, **kwargs)
            if snapshot.sense(Q2_SENSE):
                compiled.append(snapshot)
            return snapshot

        def capture_lattice(source, max_edges, snapshot):
            graph, edges = build_lattice(source, max_edges, snapshot)
            lattices.append((source, snapshot, edges))
            return graph, edges

        def capture_handoff(source, readings, expected):
            result = planner_input(source, readings, expected)
            handoffs.append((source, expected.record, result))
            return result

        with (patch.object(knowledge, "_build_snapshot", side_effect=capture_snapshot),
              patch.object(lexicon, "build_lattice", side_effect=capture_lattice),
              patch.object(frozen, "planner_input", side_effect=capture_handoff),
              patch.object(planner, "assessment_clause", wraps=planner.assessment_clause) as realizer):
            frozen.CandidateOwnershipTests(Q2_METHOD).debug()
        return compiled, lattices, handoffs, realizer

    def test_q2_path_uses_exact_compiler_entries_from_one_snapshot(self):
        compiled, lattices, handoffs, _ = self.replay()
        self.assertEqual(len(compiled), 1, "Q2 did not obtain its Entry from a compiled snapshot")
        snapshot, = compiled
        self.assertEqual(len(lattices), 1)
        lattice_view, lattice_snapshot, lattice_edges = lattices[0]
        source, candidate, result = handoffs[0]
        self.assertIs(lattice_snapshot, snapshot)
        self.assertIs(lattice_view, source)
        self.assertFalse(foundation_knowledge().sense(Q2_SENSE))

        for edge in candidate.lexical_path:
            with self.subTest(sense=edge.entry.sense_id):
                binding, = snapshot.sense(edge.entry.sense_id)
                self.assertIs(edge.entry, binding.entry)
                self.assertTrue(any(edge is issued for issued in lattice_edges))
        quality, = snapshot.sense(Q2_SENSE)
        proof = result.plan._assessments[0].proof
        self.assertIs(proof.resolve("assessment.evidence_refs.quality").entry, quality.entry)

    def test_q2_keeps_candidate_frame_evidence_and_realizer_identity(self):
        _, _, handoffs, realizer = self.replay()
        source, candidate, result = handoffs[0]
        index, = result.selected_indices
        self.assertIs(result.candidates[index], candidate)
        proof = result.plan._assessments[0].proof
        self.assertIs(proof.owner, result._sources.registered_owner(candidate))
        self.assertIs(proof.owner.origin.view, source)
        frame, = candidate.frames
        self.assertIs(proof.frame, frame)
        for name, edge in proof.slots:
            with self.subTest(slot=name):
                offset = getattr(frame.assessment.evidence_refs, name)
                self.assertIs(proof.resolve(f"assessment.evidence_refs.{name}"), edge)
                self.assertIs(edge, candidate.lexical_path[offset])
                self.assertIs(edge.evidence, frame.evidence[offset])
        self.assertEqual(result.plan.basis, proof.paths)
        realizer.assert_called_once()
        self.assertIs(realizer.call_args.args[0], frame)

    def test_q2_fixture_rejects_equal_entries_from_a_different_snapshot(self):
        build_lattice = lexicon.build_lattice
        substituted = []

        def foreign_lattice(source, max_edges, snapshot):
            foreign = knowledge._build_snapshot(snapshot.resources)
            own, = snapshot.sense(Q2_SENSE)
            other, = foreign.sense(Q2_SENSE)
            self.assertIsNot(foreign, snapshot)
            self.assertEqual(foreign.digest, snapshot.digest)
            self.assertEqual(other.entry, own.entry)
            self.assertIsNot(other.entry, own.entry)
            substituted.append(foreign)
            return build_lattice(source, max_edges, foreign)

        with (patch.object(lexicon, "build_lattice", side_effect=foreign_lattice),
              patch.object(frozen, "planner_input", wraps=frozen.planner_input) as handoff):
            with self.assertRaises(ValueError):
                frozen.CandidateOwnershipTests(Q2_METHOD).debug()
        self.assertEqual(len(substituted), 1)
        handoff.assert_not_called()
