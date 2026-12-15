"""TASK-022 controls for lattice coverage and exact selection ownership."""

from dataclasses import replace
from itertools import product
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.assessment_binding import admit_assessment
from experiments.thai_pilot.knowledge import _build_snapshot, snapshot_authority
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import build_lattice
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.source_binding import AnalysisSources, owner_invocation

from . import test_thai_pilot_r36_s2_p0_fragment_contract as p0
from .test_thai_pilot_r36_s2_p0_nonfrozen_fixtures import fixture, offer, proposal


class LatticeCoverageTests(TestCase):
    def test_graph_valid_sparse_lattice_keeps_unknown_runs_and_boundaries(self):
        source = view("  XYZซซ ผมไม่ดี. ABC  ")
        graph, _ = build_lattice(source, 200, foundation_knowledge())
        self.assertEqual(tuple(graph[0][0].evidence.raw_span), (2, 5))
        self.assertNotIn(1, graph)  # Interior of the protected ASCII token.
        self.assertEqual(graph[7][0].entry.kind, "UNKNOWN")  # Inside a longer known word.
        spans = ((0, 5), (15, 18))
        self.assertEqual(pilot._uncovered(source, graph), spans)
        self.assertEqual(pilot._uncovered(source, {start: list(edges) for start, edges in graph.items()}), spans)
        result = p0.analyze(source.raw)
        self.assertEqual((result.status, result.unknown), ("UNSUPPORTED", spans))
        self.assertEqual(pilot._uncovered(view(""), {}), ())

    def test_graph_invalid_adjacency_is_rejected(self):
        source = view("XYZซซ")
        graph, _ = build_lattice(source, 200, foundation_knowledge())
        edge, = graph[0]
        wrong_boundary = replace(edge, evidence=source.span(0, 2))
        cases = (
            ("missing start", {}),
            ("missing successor", {key: value for key, value in graph.items() if key != 3}),
            ("empty bucket", {**graph, 0: ()}),
            ("wrong bucket type", {**graph, 0: {"edge": edge}}),
            ("wrong edge start", {**graph, 3: (replace(edge, evidence=source.span(1, 4)),)}),
            ("edge ends inside protected token", {**graph, 0: (wrong_boundary,)}),
            ("invalid alternate edge", {**graph, 0: (edge, wrong_boundary)}),
            ("edge beyond final offset", {**graph, 0: (replace(
                edge, evidence=replace(edge.evidence, nfc_span=(0, len(source.nfc) + 1))),)}),
        )
        for name, adjacency in cases:
            with self.subTest(fault=name):
                with self.assertRaisesRegex(ValueError, "invalid_lexical_lattice"):
                    pilot._uncovered(source, adjacency)


class SnapshotSelectionTests(TestCase):
    def test_p0_c14_and_a08_use_the_issued_owner_and_reject_mutations(self):
        snapshot = foundation_knowledge()
        recompiled = _build_snapshot(snapshot.resources)
        self.assertEqual(snapshot.digest, recompiled.digest)
        self.assertIsNot(snapshot_authority(snapshot), snapshot_authority(recompiled))
        for (fragment, role, predicate, kind, _), first in product(p0.FRAGMENTS, (False, True)):
            with self.subTest(role=role, fragment_first=first):
                raw = p0.paired(fragment, fragment_first=first, spaced=True)
                anchor = fixture(p0.analyze(raw, knowledge=snapshot))
                donor = fixture(p0.analyze(raw, knowledge=recompiled))
                source, good, owner = anchor.result.view, anchor.record, anchor.owner
                sources = anchor.result._sources
                selection = sources.select((good,))
                admission = admit_assessment(source, selection, proposal(owner))
                self.assertEqual(admission.reason, "ACCEPTED")
                self.assertIs(admission.proof.owner, owner)
                self.assertIs(admission.report.provenance.witness.snapshot, snapshot)
                self.assertIs(owner.origin.view, source)
                self.assertIs(owner_invocation(owner).snapshot, snapshot)
                self.assertIs(admission.proof.relation_bindings[0].relation, good.relations[0])
                self.assertEqual(anchor.result.unknown, good.unknown)
                head = p0.owned_edge(good, predicate, kind)
                borrowed = p0.owned_edge(donor.record, predicate, kind)
                self.assertEqual(head, borrowed)
                self.assertIsNot(head, borrowed)
                start, end = good.unknown[0]
                gap = next(edge for edge in good.lexical_path
                           if edge.entry.kind == "UNKNOWN" and start < edge.start < edge.end < end)
                for bad in (p0.with_edge(good, head, borrowed),
                            replace(good, unknown=((start, gap.start), (gap.end, end)))):
                    for records in ((good, bad), (bad, good)):
                        result, decisions = offer(source, records, snapshot)
                        self.assertEqual(tuple(record is good for record, _ in decisions),
                                         tuple(record is good for record in records))
                        self.assertEqual(tuple(owner is not None for _, owner in decisions),
                                         tuple(record is good for record in records))
                        self.assertEqual((result.selected_indices, result.unknown), ((0,), good.unknown))
                        grant = result.plan.publication_decision.result.witness
                        self.assertIs(grant.owner, result._sources.registered_owner(result.candidates[0]))
                        self.assertIs(grant.frame, good.frames[0])

    def test_fgi_p01_foreign_registration_cannot_veto_valid_projection(self):
        raw = p0.paired(p0.FRAGMENTS[0][0], fragment_first=True)
        anchor = fixture(p0.analyze(raw))
        foreign = fixture(p0.analyze(raw))
        self.assertEqual(anchor.record, foreign.record)
        for owners, indices in (((anchor.owner, foreign.owner), (0,)),
                                ((foreign.owner, anchor.owner), (1,))):
            with self.subTest(valid_index=indices[0]):
                sources = AnalysisSources(anchor.owner.origin, owners)
                records = tuple(owner.candidate for owner in owners)
                selection = sources.select(records)
                self.assertEqual(selection.owners, (anchor.owner,))
                stale = admit_assessment(anchor.result.view, selection, proposal(foreign.owner))
                self.assertEqual(stale.reason, "STALE_INVOCATION")
                self.assertIsNone(stale.proof)
                with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                    result = p0.project(anchor.result.view, records, anchor.record,
                                        sources=sources, status="PARTIAL", indices=(0, 1))
                self.assertEqual(result.selected_indices, indices)
                self.assertIs(result.plan._assessments[0].proof.owner, anchor.owner)
                realize.assert_called_once_with(anchor.record.frames[0])

    def test_duplicate_registration_for_the_same_record_remains_ineligible(self):
        anchor = fixture(p0.analyze(p0.paired(p0.FRAGMENTS[0][0])))
        sources = AnalysisSources(anchor.owner.origin, (anchor.owner, anchor.owner))
        self.assertEqual(sources.select((anchor.record,)).owners, ())
