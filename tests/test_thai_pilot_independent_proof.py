"""TASK-022 proposed behavior on the current public and controlled Pilot seams."""

from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.assessment_binding import admit_assessment
from experiments.thai_pilot.knowledge import _build_snapshot
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.realization import assessment_clause
from experiments.thai_pilot.source_binding import AnalysisSources

from .test_thai_pilot_r36_s2_p0_contract_repair import (
    compiled, replay_on_snapshot, source_with_unassigned_tail,
)
from .test_thai_pilot_r36_s2_p0_nonfrozen_fixtures import (
    ORIGIN, REALIZER, THEME, fixture, offer, paired, proposal, public,
)


class IndependentProofTests(TestCase):
    def setUp(self):
        self.snapshot = foundation_knowledge()

    def anchor(self, spec=THEME, *, first=False, snapshot=None):
        return fixture(public(paired(spec, first=first), snapshot or self.snapshot))

    def replay(self, anchor, *records):
        return offer(anchor.result.view, records, self.snapshot)[0]

    def intake_without_assertion(self, source, record, snapshot=None):
        with patch(REALIZER, wraps=assessment_clause) as realize:
            result, _ = offer(source, (record,), snapshot or self.snapshot)
        self.assertNotEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
        realize.assert_not_called()

    def test_ips_s01_assessment_survives_withdrawal_of_fragment_role(self):
        for spec in (THEME, ORIGIN):
            with self.subTest(role=spec.role):
                anchor = self.anchor(spec)
                original = anchor.result.plan._assessments[0].proof
                candidate = replace(anchor.record, references=())
                result = self.replay(anchor, candidate)
                self.assertEqual((result.status, result.plan.strategy), ("PARTIAL", "ACKNOWLEDGE_SCOPED"))
                proof = result.plan._assessments[0].proof
                self.assertIs(proof.frame, original.frame)
                self.assertIs(proof.clause, original.clause)
                self.assertEqual(proof.slots, original.slots)
                for (_, actual), (_, expected) in zip(proof.slots, original.slots, strict=True):
                    self.assertIs(actual, expected)
                self.assertIs(proof.owner, result._sources.registered_owner(result.candidates[0]))

    def test_ips_s02_fragment_predicate_cannot_replace_assessment_predicate(self):
        for spec in (THEME, ORIGIN):
            with self.subTest(role=spec.role):
                anchor = self.anchor(spec)
                original = anchor.result.plan._assessments[0].proof
                quality = original.resolve("assessment.evidence_refs.quality")
                path = tuple(edge for edge in anchor.record.lexical_path if edge is not quality)
                fragment_head = anchor.edge(spec.predicate, "VERB" if spec is THEME else "MOVE")
                self.assertTrue(any(edge is fragment_head for edge in path))
                self.intake_without_assertion(anchor.result.view, replace(anchor.record, lexical_path=path))

    def test_ips_b01_boundary_failure_retains_semantic_analysis(self):
        anchor = self.anchor()
        result = anchor.result
        selection = result._sources.select((anchor.record,), projection_owner=anchor.owner)
        failed = replace(proposal(anchor.owner), relations=())
        decision = admit_assessment(result.view, selection, failed)
        self.assertIsNone(decision.proof)
        with patch(REALIZER, wraps=assessment_clause) as realize:
            projected = pilot._result(
                result.view, "PARTIAL", candidates=(anchor.record,), frames=anchor.record.frames,
                acts=anchor.record.acts, relations=(), unknown=anchor.record.unknown,
                selected_indices=(0,), sources=result._sources, refined_plan=True, projection_owner=anchor.owner,
            )
        self.assertEqual((projected.status, projected.plan.strategy), ("PARTIAL", "ABSTAIN"))
        self.assertIs(projected.frames[0], anchor.record.frames[0])
        realize.assert_not_called()
        semantic = getattr(projected.plan._assessments[0], "semantic_proof", None)
        self.assertIsNotNone(semantic, "Boundary rejection must retain independently proven clause semantics")
        self.assertIs(semantic.owner, anchor.owner)
        self.assertIs(semantic.frame, anchor.record.frames[0])

    def test_ips_f01_native_role_free_paragraphs_are_independent(self):
        for text, opaque in (("เขาไม่ดี.\n\nซซซ", "ซซซ"), ("ฬฬฬ.\r\n\r\nฉันไม่ดี", "ฬฬฬ")):
            with self.subTest(text=text), patch(REALIZER, wraps=assessment_clause) as realize:
                result = public(text, self.snapshot)
                self.assertEqual((result.status, result.sufficiency.search, result.plan.strategy),
                                 ("PARTIAL", "COMPLETE", "ACKNOWLEDGE_SCOPED"))
                start = text.index(opaque)
                self.assertEqual(result.unknown, ((start, start + len(opaque)),))
                self.assertEqual(result.view.raw, text)
                self.assertEqual(result.view.nfc, text)
                selected, = result.selected_indices
                candidate = result.candidates[selected]
                self.assertEqual(candidate.references, ())
                proof = result.plan._assessments[0].proof
                self.assertIs(proof.owner, result._sources.registered_owner(candidate))
                self.assertIs(proof.owner.origin.view, result.view)
                self.assertIs(proof.resolve("owner.relations")[0], candidate.relations[0])
                opaque_source = proof.resolve("boundary.fragment.source")
                self.assertEqual(opaque_source, result.view.span(start, start + len(opaque)))
                realize.assert_called_once_with(candidate.frames[0])

    def test_ips_f02_weak_cues_do_not_license_an_opaque_endpoint(self):
        cases = ("เขาไม่ดี. ซซซ", "ซซซ. เขาไม่ดี", "เขาไม่ดี ซซซ", "เขาไม่ดี.\nซซซ", "เขาไม่ดีและซซซ")
        for text in cases:
            with self.subTest(text=text), patch(REALIZER, wraps=assessment_clause) as realize:
                result = public(text, self.snapshot)
                self.assertNotEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
                realize.assert_not_called()

    def test_ips_a01_unauthorized_role_does_not_compete_in_either_order(self):
        anchor = self.anchor()
        good = anchor.record
        ref, = good.references
        invalid = replace(good, references=(replace(ref, role="ORIGIN"),))
        for records in ((good, invalid), (invalid, good)):
            with self.subTest(good_first=records[0] is good):
                result = self.replay(anchor, *records)
                self.assertEqual((result.status, result.plan.strategy), ("PARTIAL", "ACKNOWLEDGE_SCOPED"))
                chosen, = result.selected_indices
                winner = result.candidates[chosen]
                proof = result.plan._assessments[0].proof
                self.assertIs(proof.owner, result._sources.registered_owner(winner))
                self.assertIs(winner.references[0], ref)

    def test_ips_a02_genuine_licensed_role_alternatives_are_ambiguous(self):
        snapshot = compiled(("ลูม", "MOVE", "ORIGIN", ("ACTOR", "THEME")),
                            ("ลูมจาก", "VERB", "IPS_READ", ("ACTOR", "THEME_REQUIRED")))
        with patch(REALIZER, wraps=assessment_clause) as realize:
            result = public("เขาไม่ดี.ผมลูมจากปุ้มมา", snapshot)
        self.assertEqual(result.status, "AMBIGUOUS")
        self.assertEqual({result.candidates[index].references[0].role for index in result.selected_indices},
                         {"THEME", "ORIGIN"})
        realize.assert_not_called()

    def test_ips_a03_shared_frame_does_not_identify_its_owner(self):
        anchor = self.anchor()
        a = anchor.record
        b = replace(a)
        registry = AnalysisSources.capture(anchor.owner.origin, (a, b))
        for ordered in ((a, b), (b, a)):
            for explicit in (False, True):
                with self.subTest(a_first=ordered[0] is a, explicit=explicit):
                    chosen = registry.registered_owner(a) if explicit else None
                    with patch(REALIZER, wraps=assessment_clause) as realize:
                        result = pilot._result(
                            anchor.result.view, "PARTIAL", candidates=ordered, frames=a.frames,
                            acts=a.acts, unknown=a.unknown, relations=a.relations, selected_indices=(0, 1),
                            sources=registry, projection_owner=chosen, refined_plan=True,
                        )
                    if explicit:
                        realize.assert_called_once_with(a.frames[0])
                        self.assertIs(result.plan._assessments[0].proof.owner, chosen)
                    else:
                        self.assertEqual(result.plan.strategy, "ABSTAIN")
                        realize.assert_not_called()

    def test_ips_k01_resource_only_complement_withdrawal(self):
        inactive = _build_snapshot(tuple(
            replace(resource, complements=tuple(row for row in resource.complements if row.predicate != "READ"))
            for resource in self.snapshot.resources
        ))
        self.assertEqual(self.snapshot.sense(THEME.sense)[0].entry, inactive.sense(THEME.sense)[0].entry)
        self.assertNotEqual(self.snapshot.digest, inactive.digest)
        self.assertIn("READ", self.snapshot.complements)
        self.assertNotIn("READ", inactive.complements)
        for first in (False, True):
            with self.subTest(first=first, stage="native"):
                anchor = self.anchor(first=first)
                self.assertEqual(anchor.result.plan.strategy, "ACKNOWLEDGE_SCOPED")
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = public(paired(THEME, first=first), inactive)
                self.assertEqual(result.status, "UNSUPPORTED")
                realize.assert_not_called()
            with self.subTest(first=first, stage="replay"):
                replay = replay_on_snapshot(anchor.result.view, anchor.record, inactive)
                self.intake_without_assertion(anchor.result.view, replay, inactive)

    def test_ips_k02_foreign_equal_snapshot_edge_has_no_authority(self):
        other = _build_snapshot(self.snapshot.resources)
        self.assertEqual(other.digest, self.snapshot.digest)
        self.assertIsNot(other, self.snapshot)
        anchor, foreign = self.anchor(), self.anchor(snapshot=other)
        head = anchor.edge(THEME.predicate, "VERB")
        donor = foreign.edge(THEME.predicate, "VERB")
        self.assertEqual(head, donor)
        self.assertIsNot(head, donor)
        original = anchor.record
        bad = replace(original, lexical_path=tuple(donor if edge is head else edge for edge in original.lexical_path))
        with self.subTest(stage="unopposed"):
            self.intake_without_assertion(anchor.result.view, bad)
        for records in ((original, bad), (bad, original)):
            with self.subTest(good_first=records[0] is original):
                result = self.replay(anchor, *records)
                selected, = result.selected_indices
                proof = result.plan._assessments[0].proof
                actual = next(edge for edge in result.candidates[selected].lexical_path if edge.start == head.start)
                self.assertIs(actual, head)
                self.assertIs(proof.owner, result._sources.registered_owner(result.candidates[selected]))

    def test_ips_k03_proof_resolves_its_bound_snapshot(self):
        anchor = self.anchor()
        proof = anchor.result.plan._assessments[0].proof
        self.assertIs(proof.owner, anchor.owner)
        for path, expected in (("knowledge.snapshot", self.snapshot), ("knowledge.snapshot_digest", self.snapshot.digest)):
            with self.subTest(path=path):
                self.assertIn(path, proof.paths, f"Missing original snapshot trace {path}")
                observed = proof.resolve(path)
                if path == "knowledge.snapshot":
                    self.assertIs(observed, expected)
                else:
                    self.assertEqual(observed, expected)

    def test_ips_k04_public_grammar_respects_predicate_license_withdrawal(self):
        active = compiled(("ลูม", "VERB", "IPS_READ", ("ACTOR", "THEME_REQUIRED")))
        inactive = compiled(("ลูม", "VERB", "IPS_READ", ("ACTOR",)))
        self.assertEqual(active.complements, inactive.complements)
        for first in (False, True):
            for snapshot, allowed in ((active, True), (inactive, False)):
                with self.subTest(first=first, allowed=allowed), patch(REALIZER, wraps=assessment_clause) as realize:
                    result = public(paired(replace(THEME, text="ผมลูมปุ้มมา"), first=first), snapshot)
                    if allowed:
                        self.assertEqual(result.status, "PARTIAL")
                        selected, = result.selected_indices
                        self.assertEqual(result.candidates[selected].references[0].role, "THEME")
                        realize.assert_called_once()
                    else:
                        self.assertEqual(result.status, "UNSUPPORTED")
                        realize.assert_not_called()

    def test_ips_u01_wrong_raw_location_cannot_authorize_realization(self):
        anchor = self.anchor()
        candidate = anchor.record
        relation, = candidate.relations
        cue = next(edge for edge in candidate.lexical_path if edge.evidence is relation.evidence)
        first_argument = candidate.references[0].evidence[0]
        cue_raw = relation.evidence.raw_span
        for raw in ((cue_raw[0] - 1, cue_raw[1] - 1), first_argument.raw_span):
            with self.subTest(raw=raw):
                self.assertGreaterEqual(raw[0], 0)
                self.assertLessEqual(raw[1], len(anchor.result.view.raw))
                evidence = replace(cue.evidence, raw_span=raw)
                forged_cue = replace(cue, evidence=evidence)
                bad = replace(candidate, relations=(replace(relation, evidence=evidence),),
                              lexical_path=tuple(forged_cue if edge is cue else edge
                                                 for edge in candidate.lexical_path))
                self.intake_without_assertion(anchor.result.view, bad)

    def test_ips_u02_canonical_reordering_and_shared_group(self):
        reordered = view("a\u0315\u0300")
        self.assertEqual(reordered.nfc, "\u00e0\u0315")
        self.assertEqual(reordered._sources, ((0, 2), (1,)))
        self.assertEqual((reordered.span(0, 1).raw_span, reordered.span(0, 1).mapping), ((0, 3), "COVERING"))
        shared = view("\u0344")
        self.assertEqual(shared.nfc, "\u0308\u0301")
        self.assertEqual(shared._sources, ((0,), (0,)))
        self.assertEqual((shared.span(0, 2).raw_span, shared.span(0, 2).mapping), ((0, 1), "COVERING"))
        for span in ((0, 1), (1, 2)):
            with self.subTest(span=span):
                component = shared.span(*span)
                self.assertEqual((component.raw_span, component.mapping), (None, "UNAVAILABLE"))

    def test_ips_u03_invalid_component_origins_fail_even_with_same_envelope(self):
        anchor = self.anchor()
        source = anchor.result.view
        argument = anchor.record.references[0].evidence[0]
        start, end = argument.nfc_span
        self.assertGreaterEqual(end - start, 2)
        for change in ("transposed", "omitted"):
            with self.subTest(change=change):
                groups = list(source._sources)
                if change == "transposed":
                    groups[start], groups[start + 1] = groups[start + 1], groups[start]
                else:
                    self.assertGreaterEqual(end - start, 3)
                    groups[start + 1] = ()
                forged_view = replace(source, _sources=tuple(groups))
                self.assertEqual(forged_view.span(start, end).raw_span, argument.raw_span)
                self.assertNotEqual(forged_view._sources[start:end], source._sources[start:end])
                self.intake_without_assertion(forged_view, anchor.record)

    def test_ips_c01_unknown_must_cover_content_without_consuming_cue(self):
        for first in (False, True):
            anchor = self.anchor(first=first)
            record = anchor.record
            (start, end), = record.unknown
            left, right = record.references[0].evidence[0].nfc_span
            cue_left, cue_right = record.relations[0].evidence.nfc_span
            combined = (min(start, cue_left), max(end, cue_right))
            cases = (("truncated", ((start, left),)), ("gap", ((start, left), (right, end))),
                     ("deleted", ()), ("covers cue", (combined,)),
                     ("cue overlap", (*record.unknown, (cue_left, cue_right))))
            for label, unknown in cases:
                with self.subTest(first=first, variant=label):
                    self.intake_without_assertion(anchor.result.view, replace(record, unknown=unknown))

    def test_ips_c02_full_textview_requires_tail_coverage_and_retains_layout(self):
        anchor = self.anchor(first=True)
        with self.subTest(stage="layout"):
            self.assertEqual(anchor.result.plan.strategy, "ACKNOWLEDGE_SCOPED")
            self.assertTrue(any(edge.entry.kind == "SPACE" for edge in anchor.record.lexical_path))
        with self.subTest(stage="question"), patch(REALIZER, wraps=assessment_clause) as realize:
            self.assertNotEqual(public(paired(THEME, first=True, punctuation="?"), self.snapshot).plan.strategy,
                                "ACKNOWLEDGE_SCOPED")
            realize.assert_not_called()
        with self.subTest(stage="tail"):
            trimmed = fixture(public(anchor.result.view.raw.rstrip(), self.snapshot))
            source, bad = source_with_unassigned_tail(trimmed.result.view, trimmed.record)
            self.intake_without_assertion(source, bad)
        with self.subTest(stage="omitted endpoint"):
            bad = replace(anchor.record, acts=(anchor.record.acts[1],), references=(), relations=())
            self.intake_without_assertion(anchor.result.view, bad)

    def test_ips_p01_publication_does_not_accept_copied_relation(self):
        anchor = self.anchor()
        result = anchor.result
        relation, = anchor.record.relations
        for copied in (False, True):
            with self.subTest(copied=copied), patch(REALIZER, wraps=assessment_clause) as realize:
                projected = pilot._result(
                    result.view, "PARTIAL", candidates=(anchor.record,), frames=anchor.record.frames,
                    acts=anchor.record.acts, relations=(replace(relation) if copied else relation,),
                    unknown=anchor.record.unknown, selected_indices=(0,), sources=result._sources,
                    refined_plan=True, projection_owner=anchor.owner,
                )
                self.assertEqual(projected.status, "PARTIAL")
                if copied:
                    self.assertEqual(projected.plan.strategy, "ABSTAIN")
                    realize.assert_not_called()
                else:
                    self.assertEqual(projected.plan.strategy, "ACKNOWLEDGE_SCOPED")
                    realize.assert_called_once_with(anchor.record.frames[0])

    def test_ips_n01_budget_and_multiframe_do_not_publish_single_assertion(self):
        with patch(REALIZER, wraps=assessment_clause) as realize:
            limited = pilot.analyze(paired(THEME), knowledge=self.snapshot, graph_profile="A",
                                    conversation_foundation=True, compositional=True,
                                    budget=pilot.Budget(max_edges=1))
            multi = public("เขาไม่ดี. ผมเป็นครู", self.snapshot)
        self.assertEqual((limited.status, limited.sufficiency.search, limited.plan.strategy),
                         ("ABSTAIN", "INCOMPLETE", "ABSTAIN"))
        self.assertEqual((multi.status, len(multi.frames), multi.plan.strategy), ("SUPPORTED", 2, "ABSTAIN"))
        realize.assert_not_called()
