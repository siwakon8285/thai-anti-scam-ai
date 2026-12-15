"""TASK-022G non-Frozen Coverage and publication controls."""

from dataclasses import replace
import unittest
from unittest.mock import patch

from experiments.thai_pilot.assessment_binding import admit_assessment
from experiments.thai_pilot.evidence_validation import source_coverage
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import build_lattice, paths
from experiments.thai_pilot.model import Candidate
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.planner import _plan_assessment
from experiments.thai_pilot.realization import assessment_clause
from experiments.thai_pilot.source_binding import AnalysisSources, begin_analysis

from ._normative_exact_wire_fixtures import assessment_proposal, reissue_path, selected_owner
from .test_thai_pilot_r36_s2_p0_nonfrozen_fixtures import REALIZER, offer, projection, public


def without_spaces(record):
    return replace(record, lexical_path=tuple(edge for edge in record.lexical_path if edge.entry.kind != "SPACE"))


class NeutralSourceCoverageTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = foundation_knowledge()

    def native_record(self, text):
        result = public(text, self.snapshot)
        owner = selected_owner(result)
        return result.view, owner, owner.candidate

    def capture(self, origin, record):
        sources = AnalysisSources.capture(origin, (record,))
        owner, = sources.owners
        return sources, sources.select((record,)), assessment_proposal(owner)

    def ledger(self, source, proof):
        self.assertIs(proof.view, source)
        offset = 0
        positions = []
        raw_indices = {index for start, end in proof.raw_layout for index in range(start, end)}
        for leaf in proof.leaves:
            start, end = leaf.evidence.nfc_span
            self.assertEqual(start, offset)
            self.assertEqual(leaf.evidence, source.span(start, end))
            self.assertEqual(leaf.raw_origins, source._sources[start:end])
            for origins in leaf.raw_origins:
                raw_indices.update(origins)
                positions.append((leaf.kind, origins))
            offset = end
        self.assertEqual(offset, len(source.nfc))
        self.assertEqual(raw_indices, set(range(len(source.raw))))
        return tuple(positions)

    def test_layout_between_lexical_spans(self):
        cases = (
            ("single between operands", "เขา ไม่ดี"),
            ("multiple between operands", "เขา  ไม่ ดี"),
            ("leading RAW layout", "  เขา ไม่ดี"),
            ("trailing RAW layout", "เขา ไม่ดี  "),
            ("internal fragment and right of cue", "เขาไม่ดี. ผมอ่าน ปุ้มมา"),
            ("both sides of cue and reverse order", "ผมมาจาก ปุ้มแล้ว  .  เขาไม่ดี"),
            ("neutral trailing punctuation", "เขาไม่ดี. ผมอ่านปุ้ม มา."),
        )
        for label, text in cases:
            with self.subTest(case=label):
                source, owner, full = self.native_record(text)
                _, selection, proposal = self.capture(owner.origin, full)
                intact = admit_assessment(source, selection, proposal)
                self.assertEqual(intact.reason, "ACCEPTED")
                stripped = without_spaces(full)
                _, selection, proposal = self.capture(owner.origin, stripped)
                assessment = admit_assessment(source, selection, proposal)
                self.assertEqual((assessment.report.S.status, assessment.report.C.status, assessment.reason),
                                 ("ACCEPTED", "ACCEPTED", "ACCEPTED"))
                expected = self.ledger(source, intact.report.C.witness)
                self.assertEqual(self.ledger(source, assessment.report.C.witness), expected)
                self.assertEqual(stripped.unknown, full.unknown)
                self.assertTrue(any(kind == "WHITESPACE" for kind, _ in expected))
                self.assertEqual("PUNCTUATION" in {kind for kind, _ in expected},
                                 label == "neutral trailing punctuation")
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    plan = _plan_assessment(source, selection, proposal)
                self.assertEqual(plan.strategy, "ACKNOWLEDGE_SCOPED")
                realize.assert_called_once_with(proposal.frame)
                self.assertIs(realize.call_args.args[0], full.frames[0])
                self.assertEqual(plan._assessments[0].report.C.witness, assessment.report.C.witness)

    def test_component_origins_with_layout_and_reordering(self):
        source, owner, full = self.native_record("  คุณ  ไม่ ดี  .   ผมอ่าน ปุ้มมา.  ")
        record = without_spaces(full)
        _, selection, proposal = self.capture(owner.origin, record)
        report = admit_assessment(source, selection, proposal).report
        self.assertEqual(report.C.status, "ACCEPTED")
        proof = report.C.witness
        self.ledger(source, proof)
        self.assertEqual(proof.raw_layout, ((0, 2), (33, 35)))
        origins = dict(enumerate(self.ledger(source, proof)))
        self.assertEqual(tuple(origins[i] for i in (3, 4, 23, 24, 25, 26)),
                         (("WHITESPACE", (5,)), ("WHITESPACE", (6,)), ("WHITESPACE", (25,)),
                          ("UNKNOWN", (26,)), ("UNKNOWN", (28,)), ("UNKNOWN", (27,))))
        self.assertEqual(source.span(24, 27).mapping, "COVERING")
        self.assertEqual(source.span(3, 5).mapping, "EXACT")

        wrong = list(source._sources)
        wrong[3], wrong[4] = wrong[4], wrong[3]
        forged = replace(source, _sources=tuple(wrong))
        self.assertEqual(forged.span(3, 5), source.span(3, 5))
        forged_record = reissue_path(forged, record, self.snapshot)
        origin = begin_analysis(forged, None, self.snapshot)
        _, selection, proposal = self.capture(origin, forged_record)
        admission = admit_assessment(forged, selection, proposal)
        self.assertEqual((admission.report.C.status, admission.report.C.reason),
                         ("REJECTED", "INVALID_COMPONENT_ORIGIN"))
        self.assertIsNone(admission.proof)

    def test_shared_raw_group_can_be_closed_by_unresolved_leaves(self):
        source = view("  \u0344  ดี  ")
        graph, _ = build_lattice(source, 200, self.snapshot)
        path = next(paths(graph, len(source.nfc), 8))
        record = without_spaces(Candidate((), (), unknown=((0, 2),), lexical_path=path))
        reason, proof = source_coverage(source, view(source.raw), record)
        self.assertIsNone(reason)
        self.assertEqual(self.ledger(source, proof)[:2], (("UNKNOWN", (2,)), ("UNKNOWN", (2,))))
        self.assertEqual(tuple(leaf.evidence.mapping for leaf in proof.leaves[:2]),
                         ("UNAVAILABLE", "UNAVAILABLE"))
        self.assertEqual(source.span(0, 2).mapping, "COVERING")
        removed = replace(record, lexical_path=record.lexical_path[1:])
        self.assertEqual(source_coverage(source, view(source.raw), removed), ("SOURCE_GAP", None))

    def test_content_and_boundary_cannot_disappear(self):
        source, owner, full = self.native_record("ผมอ่าน ซ ซ มา  .  เขาไม่ดี")
        record = without_spaces(full)
        first_unknown = next(edge for edge in record.lexical_path if edge.entry.kind == "UNKNOWN")
        internal = next(edge for edge in record.lexical_path if edge.entry.kind == "VERB")
        clause_tail = next(edge for edge in record.lexical_path if edge.entry.kind == "ASPECT")
        cue = next(edge for edge in record.lexical_path if edge.evidence is record.relations[0].evidence)
        for label, edge in (("OOV hidden among spaces", first_unknown), ("internal region", internal),
                            ("fragment lexical tail", clause_tail), ("owned cue", cue)):
            with self.subTest(case=label):
                changed = replace(record, lexical_path=tuple(item for item in record.lexical_path if item is not edge))
                self.assert_denied_coverage(source, owner, changed, "SOURCE_GAP")
        (start, end), = record.unknown
        for label, unknown, reason in (
            ("truncated unknown", ((start, first_unknown.start),), "SOURCE_GAP"),
            ("internal unknown gap", ((start, first_unknown.start), (first_unknown.end, end)), "SOURCE_GAP"),
            ("boundary overlap", ((start, cue.end),), "SOURCE_CLASSIFICATION_CONFLICT"),
        ):
            with self.subTest(case=label):
                self.assert_denied_coverage(source, owner, replace(record, unknown=unknown), reason)

    def test_end_of_source_and_structural_layout_cannot_disappear(self):
        for label, text, remove in (
            ("lexical tail", "เขาไม่ดี. ผมอ่าน ปุ้มมา", lambda edge: edge.entry.kind == "ASPECT"),
            ("licensed punctuation tail", "เขาไม่ดี. ผมอ่าน ปุ้มมา.", lambda edge: edge.surface == "."),
            ("line separator", "เขาไม่ดี.\r\nผมอ่าน ปุ้มมา", lambda edge: edge.surface.splitlines() == [""]),
        ):
            with self.subTest(case=label):
                source, owner, full = self.native_record(text)
                tail = next(edge for edge in reversed(full.lexical_path) if remove(edge))
                record = replace(full, lexical_path=tuple(edge for edge in full.lexical_path if edge is not tail))
                self.assert_denied_coverage(source, owner, record, "SOURCE_GAP")

    def assert_denied_coverage(self, source, owner, record, reason):
        sources, selection, proposal = self.capture(owner.origin, record)
        admission = admit_assessment(source, selection, proposal)
        self.assertEqual((admission.report.S.status, admission.report.C.status, admission.report.C.reason),
                         ("ACCEPTED", "REJECTED", reason))
        with patch(REALIZER, wraps=assessment_clause) as realize:
            result = projection(source, (record,), record, sources)
        self.assertEqual((result.status, result.unknown, result.plan.strategy, result.plan.basis),
                         ("PARTIAL", record.unknown, "ABSTAIN", ()))
        realize.assert_not_called()
        self.assertIs(admission.report.S.witness.frame, record.frames[0])

    def test_space_owned_as_operand_is_not_neutral(self):
        source, owner, full = self.native_record("เขาไม่ดี. ผมอ่าน ซ ซ มา")
        reference, = full.references
        first, second = reference.evidence
        between = next(edge for edge in full.lexical_path if edge.start == first.nfc_span[1]
                       and edge.end == second.nfc_span[0])
        self.assertEqual(between.entry.kind, "SPACE")
        changed = replace(full, references=(replace(reference, evidence=(first, between.evidence, second)),))
        for label, record in (("retained", changed), ("omitted", without_spaces(changed))):
            with self.subTest(path=label):
                self.assert_denied_coverage(source, owner, record, "SOURCE_CLASSIFICATION_CONFLICT")

    def test_foreign_source_with_equal_text_cannot_supply_evidence(self):
        text = "เขาไม่ดี. ผมอ่าน ปุ้มมา"
        source, owner, record = self.native_record(text)
        donor, _, foreign = self.native_record(text)
        changed = replace(record, lexical_path=without_spaces(foreign).lexical_path)
        sources, selection, proposal = self.capture(owner.origin, changed)
        self.assertIsNot(donor, source)
        self.assertEqual(donor, source)
        denied = admit_assessment(source, selection, proposal)
        self.assertEqual((denied.report.provenance.status, denied.report.C.status), ("MISSING", "NOT_EVALUATED"))
        with patch(REALIZER, wraps=assessment_clause) as realize:
            result = projection(source, (changed,), changed, sources)
        self.assertEqual((result.status, result.plan.strategy), ("PARTIAL", "ABSTAIN"))
        realize.assert_not_called()

    def test_arbitration_keeps_covered_owner_in_both_orders(self):
        source, _, full = self.native_record("  ผมมาจาก ปุ้มแล้ว .  เขาไม่ดี  ")
        good = without_spaces(full)
        bad = replace(good, lexical_path=tuple(edge for edge in good.lexical_path if edge.entry.kind != "ASPECT"))
        for label, order in (("AB", (good, bad)), ("BA", (bad, good))):
            with self.subTest(order=label):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result, decisions = offer(source, order, self.snapshot)
                self.assertEqual(tuple(id(record) for record, _ in decisions), tuple(map(id, order)))
                accepted = {id(record): owner for record, owner in decisions}
                self.assertIsNone(accepted[id(bad)])
                self.assertEqual((result.status, result.unknown, result.plan.strategy),
                                 ("PARTIAL", good.unknown, "ACKNOWLEDGE_SCOPED"))
                chosen = selected_owner(result)
                self.assertIs(chosen, accepted[id(good)])
                self.assertIs(result.plan._assessments[0].proof.owner, chosen)
                realize.assert_called_once_with(good.frames[0])
                self.ledger(source, result.plan._assessments[0].report.C.witness)
