"""Non-Frozen semantic admission and publication-gate contrasts for TASK-022."""

from dataclasses import replace
from io import StringIO
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from experiments.thai_pilot import _result
from experiments.thai_pilot.assessment_binding import _assessment_clause, _clause_relations
from experiments.thai_pilot.knowledge import Complement, Form, Resource, Sense, Source, Word, _build_snapshot, read_resource
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.realization import assessment_clause
from experiments.thai_pilot.source_binding import AnalysisSources

from .test_thai_pilot_r36_s2_p0_contract_repair import replay_on_snapshot, source_with_unassigned_tail
from .test_thai_pilot_r36_s2_p0_nonfrozen_fixtures import REALIZER, THEME, fixture, offer, proposal, public


ASSESSMENT = "เขาไม่ดี"
NOVEL_PREDICATE = "ตึม"
NOVEL_CONCEPT = "SAP_ACTIVITY"


def paired(fragment, first):
    return ". ".join((fragment, ASSESSMENT) if first else (ASSESSMENT, fragment))


def role_snapshot(base, valency, complement):
    source = Source("sap.test", "1", "test-fixture", "Semantic admission control", "SYNTHETIC")
    word = Word("sap.verb", NOVEL_PREDICATE, "VERB", source.id)
    arguments = ("ACTOR", "THEME_REQUIRED") if valency else ("ACTOR",)
    sense = Sense("sap.verb.sense", word.id, "GROUNDED", NOVEL_CONCEPT, arguments=arguments)
    license_rows = (Complement(NOVEL_CONCEPT, "หนังสือ", NOVEL_CONCEPT),) if complement else ()
    resource = Resource("1", (source,), (word,), (sense,), (Form(word.canonical, sense.id, "UNMARKED"),),
                        relations=(), complements=license_rows, places=())
    validated = read_resource(StringIO(resource.to_jsonl()))
    return _build_snapshot((*base.resources, validated))


def check_clause(source, record):
    return _assessment_clause(source, record, record.lexical_path, record.frames[0], record.acts)


class SemanticAdmissionAudit(TestCase):
    def setUp(self):
        self.snapshot = foundation_knowledge()

    def live(self, first=False, fragment=THEME.text, suffix=""):
        return fixture(public(paired(fragment, first) + suffix, self.snapshot))

    def project(self, source, record, origin, *, relations=None):
        registry = AnalysisSources.capture(replace(origin, view=source), (record,))
        owner, = registry.owners
        with patch(REALIZER, wraps=assessment_clause) as realize:
            result = _result(
                source, "PARTIAL", candidates=(record,), frames=record.frames, acts=record.acts,
                unknown=record.unknown, relations=record.relations if relations is None else relations,
                selected_indices=(0,), sources=registry, projection_owner=owner, refined_plan=True,
            )
        return result.plan, realize, owner

    def test_sap_s01_valid_role_and_boundary_do_not_authorize_wrong_assessment_sense(self):
        anchor = self.live()
        record = anchor.record
        frame, = record.frames
        assessment = replace(frame.assessment, quality_sense_id="sap.wrong-quality-sense")
        changed_frame = replace(frame, assessment=assessment)
        changed = replace(record, frames=(changed_frame,))
        self.assertIs(changed.references, record.references)
        self.assertIs(changed.relations, record.relations)
        self.assertIs(changed.lexical_path, record.lexical_path)
        source = anchor.result.view
        plan, realize, owner = self.project(source, changed, anchor.owner.origin)
        clause = next(act for act in changed.acts if act.function == "STATE")
        reason, bindings = _clause_relations(source, changed, proposal(owner), clause)
        self.assertIsNone(reason)
        self.assertIs(bindings[0].relation, record.relations[0])
        self.assertEqual(plan.strategy, "ABSTAIN")
        self.assertEqual(plan._assessments[0].reason, "INCONSISTENT_ASSESSMENT")
        realize.assert_not_called()

    def test_sap_s02_denied_role_and_failed_boundary_leave_semantic_proof(self):
        anchor = self.live()
        record = anchor.record
        ref, = record.references
        changed = replace(record, references=(replace(ref, role="ORIGIN"),))
        source = anchor.result.view
        self.assertIs(changed.frames[0], record.frames[0])
        self.assertIs(changed.lexical_path, record.lexical_path)
        good_issue, good_clause, good_slots = check_clause(source, record)
        issue, clause, slots = check_clause(source, changed)
        self.assertIsNone(good_issue)
        self.assertIsNone(issue)
        self.assertIs(clause, good_clause)
        for (_, actual), (_, expected) in zip(slots, good_slots, strict=True):
            self.assertIs(actual, expected)
        plan, realize, owner = self.project(source, changed, anchor.owner.origin, relations=())
        self.assertEqual(plan.strategy, "ABSTAIN")
        realize.assert_not_called()
        receipt, = plan._assessments
        self.assertEqual(receipt.reason, "MISSING_RELATION")
        semantic = getattr(receipt, "semantic_proof", None)
        self.assertIsNotNone(semantic, "Boundary rejection lost the independently valid semantic proof")
        self.assertIs(semantic.owner, owner)
        self.assertIs(semantic.frame, record.frames[0])
        self.assertIs(semantic.clause, clause)

    def test_sap_b01_owned_period_in_wrong_place_is_not_an_independent_boundary(self):
        for first in (False, True):
            with self.subTest(fragment_first=first):
                anchor = self.live(first=first, suffix=".")
                record, source = anchor.record, anchor.result.view
                good, = record.relations
                boundary, trailing = (edge for edge in record.lexical_path if edge.surface == ".")
                self.assertIs(good.evidence, boundary.evidence)
                self.assertIsNot(boundary.evidence, trailing.evidence)
                self.assertEqual(trailing.evidence, source.span(trailing.start, trailing.end))
                self.assertEqual(anchor.result.plan.strategy, "ACKNOWLEDGE_SCOPED")
                changed = replace(record, relations=(replace(good, evidence=trailing.evidence),))
                plan, realize, owner = self.project(source, changed, anchor.owner.origin)
                self.assertEqual(plan.strategy, "ABSTAIN")
                self.assertEqual(plan._assessments[0].reason, "INVALID_RELATION_EVIDENCE")
                self.assertIs(owner.candidate.frames[0], record.frames[0])
                realize.assert_not_called()

    def test_sap_c01_forced_projection_validates_coverage_and_preserves_layout(self):
        for first in (False, True):
            anchor = self.live(first=first, fragment="ผมอ่าน ปุ้มมา")
            record, source = anchor.record, anchor.result.view
            (start, end), = record.unknown
            layout, = (edge for edge in record.lexical_path
                       if edge.entry.kind == "SPACE" and start < edge.start < edge.end < end)
            argument = record.references[0].evidence[0]
            left, right = argument.nfc_span
            self.assertLessEqual(layout.end, left)
            self.assertLess(right, end)
            self.assertTrue(any(edge.evidence is argument and edge.entry.kind == "UNKNOWN"
                                for edge in record.lexical_path))
            split = ((start, layout.start), (layout.end, end))
            with self.subTest(fragment_first=first, fault="valid layout split"):
                plan, realize, _ = self.project(source, replace(record, unknown=split), anchor.owner.origin)
                self.assertEqual(plan.strategy, "ACKNOWLEDGE_SCOPED")
                realize.assert_called_once_with(record.frames[0])
            extended, tail = source_with_unassigned_tail(source, record)
            faults = (
                ("shortened", source, replace(record, unknown=((start, left),))),
                ("gap over OOV", source, replace(record, unknown=((start, left), (right, end)))),
                ("deleted partition", source, replace(record, unknown=split[:1])),
                ("unassigned lexical tail", extended, tail),
            )
            for name, text, changed in faults:
                with self.subTest(fragment_first=first, fault=name):
                    self.assertIs(changed.frames[0], record.frames[0])
                    plan, realize, _ = self.project(text, changed, anchor.owner.origin)
                    self.assertEqual(plan.strategy, "ABSTAIN")
                    realize.assert_not_called()

    def test_sap_u01_equal_aggregate_span_does_not_validate_subject_origins(self):
        for first in (False, True):
            with self.subTest(fragment_first=first):
                anchor = self.live(first=first)
                source, record = anchor.result.view, anchor.record
                proof = anchor.result.plan._assessments[0].proof
                witness = proof.resolve("assessment.evidence_refs.subject").evidence
                start, end = witness.nfc_span
                origins = list(source._sources)
                self.assertNotEqual(origins[start], origins[start + 1])
                origins[start], origins[start + 1] = origins[start + 1], origins[start]
                invalid = replace(source, _sources=tuple(origins))
                self.assertEqual(invalid.span(start, end), witness)
                self.assertNotEqual(invalid._sources[start:end], source._sources[start:end])
                plan, realize, _ = self.project(invalid, record, anchor.owner.origin)
                self.assertEqual(plan.strategy, "ABSTAIN")
                realize.assert_not_called()

    def test_sap_k01_native_snapshot_authorizes_valency_or_complement(self):
        self.assertFalse(self.snapshot.exact(NOVEL_PREDICATE))
        fragment = f"ผม{NOVEL_PREDICATE}ปุ้มมา"
        for valency, complement in product((False, True), repeat=2):
            snapshot = role_snapshot(self.snapshot, valency, complement)
            binding, = snapshot.exact(NOVEL_PREDICATE)
            self.assertEqual("THEME_REQUIRED" in binding.entry.arguments, valency)
            self.assertEqual(bool(snapshot.complements.get(NOVEL_CONCEPT)), complement)
            self.assertEqual(bool(snapshot.resources[-1].complements), complement)
            for first in (False, True):
                with self.subTest(valency=valency, complement=complement, fragment_first=first):
                    with patch(REALIZER, wraps=assessment_clause) as realize:
                        result = public(paired(fragment, first), snapshot)
                    if valency or complement:
                        anchor = fixture(result)
                        self.assertIs(anchor.edge(NOVEL_PREDICATE, "VERB").entry, binding.entry)
                        self.assertEqual(anchor.record.references[0].role, "THEME")
                        self.assertIs(result.plan._assessments[0].proof.owner, anchor.owner)
                        realize.assert_called_once_with(anchor.record.frames[0])
                    else:
                        self.assertEqual(result.status, "UNSUPPORTED")
                        realize.assert_not_called()

    def test_sap_k02_complement_permission_does_not_cross_snapshot_at_intake(self):
        allowed = role_snapshot(self.snapshot, False, True)
        denied = role_snapshot(self.snapshot, False, False)
        self.assertNotEqual(allowed.digest, denied.digest)
        head_a, = allowed.exact(NOVEL_PREDICATE)
        head_b, = denied.exact(NOVEL_PREDICATE)
        self.assertEqual(head_a.entry, head_b.entry)
        self.assertIsNot(head_a.entry, head_b.entry)
        self.assertNotIn(NOVEL_CONCEPT, denied.complements)
        for first in (False, True):
            raw = paired(f"ผม{NOVEL_PREDICATE}ปุ้มมา", first)
            anchor = fixture(public(raw, allowed))
            source = anchor.result.view
            rebuilt = replay_on_snapshot(source, anchor.record, denied)
            altered = next(edge for edge in rebuilt.lexical_path if edge.entry is head_b.entry)
            old_head = anchor.edge(NOVEL_PREDICATE, "VERB")
            mixed = replace(anchor.record, lexical_path=tuple(
                altered if edge is old_head else edge for edge in anchor.record.lexical_path
            ))
            for label, record, snapshot in (("foreign head", mixed, allowed), ("denied replay", rebuilt, denied)):
                with self.subTest(fragment_first=first, arm=label):
                    self.assertEqual(replace(record.frames[0], evidence=()),
                                     replace(anchor.record.frames[0], evidence=()))
                    with patch(REALIZER, wraps=assessment_clause) as realize:
                        result, _ = offer(source, (record,), snapshot)
                    self.assertNotEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
                    realize.assert_not_called()
