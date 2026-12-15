"""Coordinate, ownership, snapshot, and semantic contracts for P0 Closure."""

from dataclasses import replace
from itertools import product
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.orthography import view

from . import test_thai_pilot_r36_s2_p0_fragment_contract as p0
from .test_thai_pilot_r36_s2_evidence_repair import partial_reading
from .test_thai_pilot_r36_s2_p0_contract_repair import compiled, complement_snapshots


FROZEN_TEXT = "เขาไม่ดี.ซซซ"
LICENSED_TEXT = "เขาไม่ดี.ผมลูมจากปุ้มมา"


class P0ContractClosureTests(p0.FragmentContractAssertions, TestCase):
    def test_p0_f01_frozen_coordinate_oracle_without_role_authority(self):
        source = view(FROZEN_TEXT)
        self.assertEqual((source.raw, source.nfc), (FROZEN_TEXT, FROZEN_TEXT))
        for span, text in (((0, 3), "เขา"), ((3, 6), "ไม่"), ((6, 8), "ดี"),
                           ((8, 9), "."), ((9, 12), "ซซซ")):
            with self.subTest(span=span):
                evidence = source.span(*span)
                self.assertEqual((evidence.nfc_span, evidence.raw_span, evidence.mapping), (span, span, "EXACT"))
                self.assertEqual(source.raw[slice(*span)], text)

    def test_p0_f02_frozen_oov_coordinates_do_not_license_a_role(self):
        source = view(FROZEN_TEXT)
        theme = partial_reading(source)
        origin = p0.with_role(partial_reading(source), "ORIGIN")
        for candidate in (theme, origin):
            role = candidate.references[0].role
            self.assertEqual(candidate.unknown, ((9, 12),))
            self.assertEqual(candidate.references[0].evidence[0].nfc_span, (9, 12))
            with self.subTest(stage="B1", role=role):
                self.assert_rejected(p0.direct_admission(source, candidate))
            with self.subTest(stage="handoff", role=role):
                self.check_handoff(source, (candidate,), candidate)
        for order, records in (("AB", (theme, origin)), ("BA", (origin, theme))):
            with self.subTest(stage="intake", order=order):
                with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                    result = p0.offer(source, records)
                self.assert_no_candidate(result, realize)

    def test_p0_f03_licensed_roles_preserve_the_fixed_projection_in_both_orders(self):
        knowledge = compiled(("ลูม", "MOVE", "ORIGIN", ("ACTOR", "THEME")),
                             ("ลูมจาก", "VERB", "P0_REPAIR_VERB", ("ACTOR", "THEME_REQUIRED")))
        parse = pilot.parse

        def uncached(path, *args, **options):
            return parse(path, *args, **{**options, "clause_cache": None})

        # The oracle needs two distinct Frame objects under one origin.
        with (patch.object(pilot, "parse", side_effect=uncached),
              patch(p0.REALIZER, wraps=p0.assessment_clause) as realize):
            result = p0.analyze(LICENSED_TEXT, knowledge=knowledge)
        readings = {}
        for role, predicate, kind, sense in (("THEME", "ลูมจาก", "VERB", "p0.repair.s1"),
                                             ("ORIGIN", "ลูม", "MOVE", "p0.repair.s0")):
            with self.subTest(stage="public", role=role):
                self.assert_verdict(result, "AMBIGUOUS")
                realize.assert_not_called()
                candidate, = (record for record in result.candidates if record.references[0].role == role)
                readings[role] = candidate
                head = p0.owned_edge(candidate, predicate, kind)
                self.assertIs(head.entry, knowledge.sense(sense)[0].entry)
                self.assertEqual((candidate.unknown, candidate.references[0].status), (((9, 23),), "UNRESOLVED"))
                self.assertIsNone(candidate.references[0].phrase.head)
                pieces = candidate.references[0].evidence
                self.assertEqual((pieces[0].nfc_span[0], pieces[-1].nfc_span[1]), (17, 21))
                self.assertEqual(tuple((act.function, act.span) for act in candidate.acts),
                                 (("STATE", (0, 9)), ("PARTIAL_ARGUMENT", (9, 23))))
                admission = p0.direct_admission(result.view, candidate, registry=result._sources)
                self.assertEqual(admission.reason, "ACCEPTED")
                self.assertIs(admission.proof.owner.candidate, candidate)
                self.assertIs(admission.proof.relation_bindings[0].relation, candidate.relations[0])
        if set(readings) != {"THEME", "ORIGIN"}:
            raise p0.FixtureError("Both genuine licensed readings are required for the ownership contrast")
        theme, origin = readings["THEME"], readings["ORIGIN"]
        self.assertEqual(theme.frames, origin.frames)
        self.assertIsNot(theme.frames[0], origin.frames[0])
        for (order, records), projected in product((("AB", (theme, origin)), ("BA", (origin, theme))),
                                                   (theme, origin)):
            with self.subTest(stage="handoff", order=order, projected_role=projected.references[0].role):
                self.check_handoff(result.view, records, projected, accepted=True, sources=result._sources)

    def test_p0_c14_oov_on_either_side_of_independent_focus_must_be_preserved(self):
        fragment, *role = p0.FRAGMENTS[0]
        for first in (False, True):
            with self.subTest(stage="public", fragment_first=first):
                text = p0.paired(fragment, fragment_first=first, spaced=True)
                with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                    result = p0.analyze(text)
                self.assert_accepted(result, realize)
                self.assert_partial_source(result, fragment, *role)
                self.assertEqual(result.view.raw, text)
            anchor, good = p0.real_anchor(fragment, fragment_first=first, spaced=True)
            ref, = good.references
            edge = next((item for item in good.lexical_path if item.entry.kind == "UNKNOWN"
                         and any(item.evidence is piece for piece in ref.evidence)), None)
            if edge is None:
                raise p0.FixtureError("Expected an owned OOV edge inside the unresolved argument")
            start, end = good.unknown[0]
            self.assertLess(start, edge.start)
            self.assertLess(edge.end, end)
            gap = ((start, edge.start), (edge.end, end))
            self.check_mutation(anchor, good, replace(good, unknown=gap),
                                variant="before focus" if first else "after focus")

    def test_p0_r05_licensed_proofs_retain_resource_specific_evidence(self):
        inactive, sense = p0.valency_snapshots()
        _, complement = complement_snapshots()
        self.assertEqual(inactive.resources[-1].senses, complement.resources[-1].senses)
        self.assertEqual(inactive.resources[-1].forms, sense.resources[-1].forms)
        fragment = "ผมลูมปุ้มมา"
        cases = ((sense, "THEME_REQUIRED", ()),
                 (complement, "COMPLEMENT", complement.resources[-1].complements))
        for order, snapshots in (("AB", cases), ("BA", cases[::-1])):
            retained = []
            for knowledge, license_kind, rows in snapshots:
                with self.subTest(stage="public", order=order, license=license_kind):
                    with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                        result = p0.analyze(p0.paired(fragment), knowledge=knowledge)
                    self.assert_accepted(result, realize)
                    head = self.assert_partial_source(result, fragment, "THEME", "ลูม", "VERB", "P0_TEST_VERB")
                    self.assertIs(head.entry, knowledge.sense("p0.lum.verb")[0].entry)
                    retained.append((knowledge, license_kind, rows, result, head))
            # Read each original proof only after the other snapshot was evaluated.
            for knowledge, license_kind, rows, result, head in retained:
                with self.subTest(stage="trace", order=order, license=license_kind):
                    proof = result.plan._assessments[0].proof
                    owner = result._sources.registered_owner(result.candidates[result.selected_indices[0]])
                    self.assertIs(proof.owner, owner)
                    reference, = owner.candidate.references
                    expected = {
                        "fragment.authority.snapshot": knowledge.digest,
                        "fragment.authority.predicate": head,
                        "fragment.authority.license": license_kind,
                        "fragment.authority.valency": head.entry.arguments,
                        "fragment.authority.complements": rows,
                        "fragment.argument.reference": reference,
                    }
                    observed, missing = {}, []
                    for path in expected:
                        try:
                            observed[path] = proof.resolve(path)
                        except KeyError:
                            missing.append(path)
                    self.assertFalse(missing, f"Expected RED: missing B1 diagnostic trace {missing}")
                    self.assertEqual(observed, expected)
                    self.assertIs(observed["fragment.authority.predicate"], head)
                    self.assertIs(observed["fragment.argument.reference"], reference)
                    for actual, owned in zip(observed["fragment.authority.complements"], rows, strict=True):
                        self.assertIs(actual, owned)

    def test_p0_s01_typed_negation_preserves_target_and_input_attribution(self):
        fragment = p0.FRAGMENTS[0][0]
        for subject, person in (("ผม", "SPEAKER"), ("คุณ", "ADDRESSEE"), ("เขา", "THIRD_PARTY")):
            with self.subTest(target=person):
                with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                    result = p0.analyze(f"{subject}ไม่ดี. {fragment}")
                self.assert_verdict(result, "PARTIAL")
                frame, = result.frames
                self.assertEqual(p0.grammar_matrix.meaning(frame), p0.grammar_matrix.quality(person, "NEGATIVE"))
                self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
                admission, = result.plan._assessments
                self.assertEqual(admission.reason, "ACCEPTED")
                proof = admission.proof
                self.assertIs(proof.owner.origin.view, result.view)
                self.assertIs(proof.frame, frame)
                self.assertEqual(proof.clause.function, "STATE")
                target = proof.resolve("assessment.evidence_refs.subject")
                self.assertEqual((target.surface, target.entry.concept), (subject, person))
                self.assertIs(target.evidence, frame.evidence[frame.assessment.evidence_refs.subject])
                ref, = proof.owner.candidate.references
                self.assertEqual((ref.role, ref.status, ref.phrase.head), ("DESTINATION", "UNRESOLVED", None))
                realize.assert_called_once()
                self.assertIs(realize.call_args.args[0], frame)
