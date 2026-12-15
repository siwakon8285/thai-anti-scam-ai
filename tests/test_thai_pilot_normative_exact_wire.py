"""TASK-022C normative oracles. Historical Frozen modules are run separately."""

from dataclasses import replace
from importlib import import_module, util
from importlib.machinery import PathFinder
from itertools import product
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot import assessment_binding
from experiments.thai_pilot.assessment_binding import admit_assessment
from experiments.thai_pilot.grammar import ClauseCache
from experiments.thai_pilot.interactive import _json
from experiments.thai_pilot.knowledge import _build_snapshot
from experiments.thai_pilot.knowledge_r15 import grounded_knowledge
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.planner import _plan_assessment
from experiments.thai_pilot.realization import assessment_clause
from experiments.thai_pilot.source_binding import AnalysisOrigin, AnalysisSources
from thai_ai.conversation import TurnKey

from . import test_thai_pilot_r36_s2_p0_nonfrozen_fixtures as anchors
from ._normative_exact_wire_fixtures import (
    BARE, NOVEL_FRAGMENT, ambiguous_snapshot, assessment_proposal, bare_record, parse_clause, quoted_path,
    reissue_path, role_snapshot, selected_owner,
)


PUBLIC = "PUBLIC_PIPELINE"
INJECTED = "REAL_LEXICAL_INJECTED"
MUTATED = "MUTATED_EVIDENCE"
SYNTHETIC = "SYNTHETIC_TYPED_FIXTURE"
FOCUS = anchors.FOCUS


class NormativeExactWireTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = foundation_knowledge()

    def native(self, text, snapshot=None):
        with patch(anchors.REALIZER, wraps=assessment_clause) as realizer:
            result = anchors.public(text, snapshot if snapshot is not None else self.snapshot)
        return result, realizer

    def partial(self, spec=anchors.THEME, *, first=False):
        result, realizer = self.native(anchors.paired(spec, first=first))
        return anchors.fixture(result), realizer

    def assert_scoped(self, result, realizer):
        self.assertEqual((result.status, result.sufficiency.search, result.plan.strategy),
                         ("PARTIAL", "COMPLETE", "ACKNOWLEDGE_SCOPED"))
        frame, = result.frames
        self.assertEqual((frame.predicate, frame.polarity, frame.negates, frame.scope, frame.modality),
                         ("ATTRIBUTE", "NEGATIVE", "PREDICATE", "DIRECT", "ASSERTED"))
        self.assertEqual(frame.assessment.person, "THIRD_PARTY")
        realizer.assert_called_once_with(frame)
        self.assertIs(realizer.call_args.args[0], frame)

    def assert_denied_plan(self, plan, realizer):
        self.assertEqual((plan.strategy, plan.basis, realizer.call_count), ("ABSTAIN", (), 0))

    def assert_unsupported(self, result, realizer):
        self.assertEqual((result.status, result.sufficiency.search, result.selected_indices,
                          result.candidates, result.plan.strategy, realizer.call_count),
                         ("UNSUPPORTED", "COMPLETE", (), (), "UNSUPPORTED", 0))

    def intake(self, source, records, snapshot=None):
        with patch(anchors.REALIZER, wraps=assessment_clause) as realizer:
            result, decisions = anchors.offer(source, records, snapshot if snapshot is not None else self.snapshot)
        if tuple(id(candidate) for candidate, _ in decisions) != tuple(map(id, records)):
            raise anchors.FixtureError("Real intake did not see the requested records in order")
        return result, decisions, realizer

    def direct(self, result, owner, proposal=None):
        offered = proposal if proposal is not None else assessment_proposal(owner)
        return admit_assessment(result.view, result._sources.select((owner.candidate,)), offered)

    def preflight(self, source, record):
        evaluations = []
        admit = assessment_binding.admit_assessment

        def observe(view, selection, proposal):
            admission = admit(view, selection, proposal)
            evaluations.append((admission, proposal.owner))
            return admission

        with patch.object(assessment_binding, "admit_assessment", side_effect=observe):
            self.intake(source, (record,))
        self.assertTrue(evaluations, "Registration must expose per-check results before arbitration")
        return evaluations[0]

    def plan_direct(self, result, owner, offered):
        selection = result._sources.select((owner.candidate,))
        with patch(anchors.REALIZER, wraps=assessment_clause) as realizer:
            plan = _plan_assessment(result.view, selection, offered)
        return plan, realizer

    def typed_report(self, admission):
        report = getattr(admission, "report", admission)
        fields = ("provenance", "S", "R", "B", "C")
        missing = tuple(name for name in fields if not hasattr(report, name))
        self.assertEqual(missing, (), "B1 must return independent Exact Wire checks")
        self.assertTrue(hasattr(report.R, "checks") and hasattr(report.R, "dependency"),
                        "R must separate role records from publication dependency")
        return report

    def assert_state(self, result, status):
        self.assertEqual(getattr(result, "status", None), status)
        field = {"ACCEPTED": "witness", "REJECTED": "reason", "MISSING": "required",
                 "NOT_APPLICABLE": "route_reason"}.get(status)
        if field is not None:
            self.assertTrue(getattr(result, field, None), f"{status} must expose {field}")
        if status in ("REJECTED", "MISSING"):
            self.assertTrue(getattr(result, "at", None), f"{status} must identify the failed check stage")
        if status == "NOT_EVALUATED":
            self.assertTrue(getattr(result, "blocked_by", None) or getattr(result, "not_requested", None))

    def snapshot_witness(self, result, snapshot):
        owner = selected_owner(result)
        report = self.typed_report(self.direct(result, owner))
        self.assert_state(report.provenance, "ACCEPTED")
        witness = report.provenance.witness
        self.assertIs(getattr(witness, "snapshot", None), snapshot)
        self.assertIs(getattr(witness, "owner", None), owner)
        self.assertIs(getattr(witness, "origin", None), owner.origin)
        self.assertEqual(getattr(witness, "resource_digest", None), snapshot.digest)
        fingerprint = getattr(witness, "graph_fingerprint", None)
        self.assertIsInstance(fingerprint, str)
        self.assertRegex(fingerprint, r"\A[0-9a-f]{64}\Z")
        self.assertIsNotNone(getattr(witness, "snapshot_identity", None))
        return witness

    def require_codec(self):
        name = "experiments.thai_pilot.wire"
        if util.find_spec(name) is None:
            self.skipTest("BLOCKED_DEPENDENCY: normative diagnostic v1 codec is not available")
        module = import_module(name)
        if not all(callable(getattr(module, name, None)) for name in ("encode_diagnostic", "decode_diagnostic")):
            self.skipTest("BLOCKED_DEPENDENCY: normative diagnostic codec entry points are incomplete")
        return module

    def test_b01_historical_reference_isolation(self):
        root = Path(pilot.__file__).resolve().parents[2]
        with self.subTest(provenance=SYNTHETIC, arm="current source and normative suite"):
            spec = PathFinder.find_spec("thai_ai", [str(root)])
            self.assertEqual(Path(spec.origin).resolve(), root / "thai_ai" / "__init__.py")
            suite = unittest.defaultTestLoader.loadTestsFromTestCase(type(self))
            ids = tuple(case.id() for case in suite)
            self.assertEqual(len(ids), 18)
            self.assertTrue(all(case_id.startswith(type(self).__module__ + ".") for case_id in ids))
        with self.subTest(provenance=SYNTHETIC, arm="unmounted root"):
            unrelated = root / "tests" / "__owner_reference_not_mounted__"
            self.assertIsNone(PathFinder.find_spec("thai_ai", [str(unrelated)]))
        with self.subTest(arm="authenticated historical execution"):
            self.skipTest("BLOCKED_DEPENDENCY: no Owner-designated isolated Historical Reference Runtime")

    def test_b02_diagnostic_round_trip_does_not_rehydrate_authority(self):
        anchor, realizer = self.partial()
        result = anchor.result
        with self.subTest(provenance=PUBLIC, arm="legacy diagnostic"):
            self.assert_scoped(result, realizer)
            payload = json.loads(_json(result))
            self.assertEqual(json.loads(json.dumps(payload, ensure_ascii=False)), payload)
            self.assertNotIn("_sources", payload)
            self.assertNotIn("_assessments", payload["plan"])
        with self.subTest(provenance=MUTATED, arm="diagnostic without live registry"):
            diagnostics = json.loads(_json(result))
            with patch(anchors.REALIZER, wraps=assessment_clause) as realize:
                replay = pilot._result(result.view, diagnostics["status"], candidates=(anchor.record,),
                                       frames=result.frames, acts=result.acts, relations=result.relations,
                                       unknown=result.unknown, selected_indices=(0,), refined_plan=True)
            self.assertEqual(replay.status, result.status)
            self.assert_denied_plan(replay.plan, realize)

        diagnostic = {
            "schema": "thai-pilot/exact-wire-diagnostic/v1",
            "phase": "PREFLIGHT", "subject": {"scope": "assessment"},
            "checks": {
                "provenance": {"status": "MISSING", "required": "SNAPSHOT_BINDING", "at": "intake"},
                "S": {"status": "NOT_EVALUATED", "blocked_by": "provenance"},
                "R": {"checks": [], "dependency": {"status": "NOT_APPLICABLE", "route_reason": "direct"}},
                "B": {"status": "NOT_APPLICABLE", "route_reason": "direct"},
                "C": {"status": "NOT_EVALUATED", "blocked_by": "provenance"},
            },
            "analysis_verdict": None, "publication": None,
        }
        with self.subTest(provenance=SYNTHETIC, arm="proposed codec round trip"):
            codec = self.require_codec()
            self.assertEqual(codec.decode_diagnostic(codec.encode_diagnostic(diagnostic)), diagnostic)
        for arm, mutation in (
            ("invalid UTF-8", b'\xff'),
            ("unknown schema", json.dumps({**diagnostic, "schema": "thai-pilot/exact-wire-diagnostic/v2"}).encode()),
            ("duplicate key", b'{"schema":"thai-pilot/exact-wire-diagnostic/v1","schema":"duplicate"}'),
            ("unknown state", json.dumps({**diagnostic, "checks": {**diagnostic["checks"],
                "S": {"status": "MAYBE"}}}).encode()),
            ("accepted without witness", json.dumps({**diagnostic, "checks": {**diagnostic["checks"],
                "S": {"status": "ACCEPTED"}}}).encode()),
            ("exported authority", json.dumps({**diagnostic, "owner_token": "forged"}).encode()),
        ):
            with self.subTest(provenance=SYNTHETIC, arm=arm):
                codec = self.require_codec()
                with self.assertRaises(ValueError):
                    codec.decode_diagnostic(mutation)

    def test_b03_independent_s_r_b_c_validation(self):
        anchor, realizer = self.partial()
        result, owner = anchor.result, anchor.owner
        offered = assessment_proposal(owner)
        reference, = anchor.record.references
        with self.subTest(provenance=PUBLIC, arm="licensed independent focus"):
            self.assert_scoped(result, realizer)
        with self.subTest(provenance=PUBLIC, arm="per-check report"):
            wire = self.typed_report(self.direct(result, owner))
            for key in ("provenance", "S", "B", "C"):
                self.assert_state(getattr(wire, key), "ACCEPTED")
            self.assertIs(wire.S.witness.frame, offered.frame)
            self.assertIs(wire.S.witness.owner, owner)
            self.assertIs(wire.B.witness.relation, offered.independent_boundary)
            self.assert_state(wire.R.dependency, "NOT_APPLICABLE")
            self.assertEqual(len(wire.R.checks), 1)
            role = wire.R.checks[0].result
            self.assert_state(role, "ACCEPTED")
            self.assertIs(role.witness.reference, reference)
            self.assertIs(role.witness.owner, owner)
            self.assertIs(role.witness.predicate, anchor.edge(anchors.THEME.predicate, "VERB"))
            self.assertEqual(tuple(map(id, role.witness.argument_evidence)), tuple(map(id, reference.evidence)))
        with self.subTest(provenance=MUTATED, arm="missing issued owner and blocked checks"):
            wire = self.typed_report(self.direct(result, owner, replace(offered, owner=None)))
            self.assert_state(wire.provenance, "MISSING")
            self.assert_state(wire.S, "NOT_EVALUATED")
        frame = replace(offered.frame, assessment=replace(offered.frame.assessment, quality_sense_id="wire.invalid"))
        bad_sense = replace(offered, frame=frame)
        with self.subTest(provenance=MUTATED, arm="wrong assessment sense"):
            plan, realize = self.plan_direct(result, owner, bad_sense)
            self.assert_denied_plan(plan, realize)
        with self.subTest(provenance=MUTATED, arm="wrong assessment sense exposes S rejection"):
            wire = self.typed_report(self.direct(result, owner, bad_sense))
            self.assert_state(wire.S, "REJECTED")
        missing_boundary = replace(offered, relations=(), independent_boundary=None)
        with self.subTest(provenance=MUTATED, arm="missing boundary blocks publication"):
            plan, realize = self.plan_direct(result, owner, missing_boundary)
            self.assert_denied_plan(plan, realize)
        with self.subTest(provenance=MUTATED, arm="B failure retains local S and C"):
            wire = self.typed_report(self.direct(result, owner, missing_boundary))
            self.assert_state(wire.S, "ACCEPTED")
            self.assert_state(wire.B, "MISSING")
            self.assert_state(wire.C, "ACCEPTED")

        mutant = replace(anchor.record, references=(replace(reference, role="ORIGIN"),))
        with self.subTest(provenance=MUTATED, arm="denied role leaves independently grounded S"):
            admission, evaluated_owner = self.preflight(result.view, mutant)
            wire = self.typed_report(admission)
            self.assert_state(wire.S, "ACCEPTED")
            self.assertIs(wire.S.witness.frame, offered.frame)
            self.assertIs(wire.S.witness.owner, evaluated_owner)
            self.assert_state(wire.B, "ACCEPTED")
            self.assert_state(wire.C, "ACCEPTED")
            self.assert_state(wire.R.checks[0].result, "REJECTED")
            self.assert_state(wire.R.dependency, "NOT_APPLICABLE")
        with self.subTest(provenance=MUTATED, arm="rejected label cannot suppress the independent peer"):
            selected, decisions, realize = self.intake(result.view, (mutant, anchor.record))
            self.assertIsNone(decisions[0][1])
            self.assert_scoped(selected, realize)
            self.assertIs(selected.frames[0], offered.frame)
        with self.subTest(provenance=MUTATED, arm="predicate cannot fill its own argument"):
            head = anchor.edge(anchors.THEME.predicate, "VERB")
            mutant = replace(anchor.record, references=(replace(reference, evidence=(head.evidence,)),))
            denied, decisions, realize = self.intake(result.view, (mutant,))
            self.assertIsNone(decisions[0][1], "Predicate authority cannot license its own edge as argument evidence")
            self.assert_unsupported(denied, realize)

    def test_b04_snapshot_identity_is_distinct_from_effective_fingerprint(self):
        bare, overlay = (grounded_knowledge(graph=flag) for flag in (False, True))
        text = 'เขาพูดว่า "ผมล้างขัน"'
        with self.subTest(provenance=PUBLIC, arm="same resource bundle, different effective permission"):
            self.assertEqual(bare.digest, overlay.digest)
            self.assertIs(bare.entries, overlay.entries)
            denied, no_realizer = self.native(text, bare)
            allowed, _ = self.native(text, overlay)
            self.assert_unsupported(denied, no_realizer)
            self.assertEqual(allowed.status, "SUPPORTED")
        with self.subTest(provenance=PUBLIC, arm="fingerprint captures overlay"):
            base_wire = self.snapshot_witness(self.native(FOCUS, bare)[0], bare)
            overlay_wire = self.snapshot_witness(self.native(FOCUS, overlay)[0], overlay)
            self.assertNotEqual(base_wire.graph_fingerprint, overlay_wire.graph_fingerprint)
            self.assertIsNot(base_wire.snapshot_identity, overlay_wire.snapshot_identity)
        with self.subTest(provenance=PUBLIC, arm="recompiled graph keeps fingerprint, not identity"):
            compiled = _build_snapshot(bare.resources)
            before = self.snapshot_witness(self.native(FOCUS, bare)[0], bare)
            after = self.snapshot_witness(self.native(FOCUS, compiled)[0], compiled)
            self.assertEqual(before.graph_fingerprint, after.graph_fingerprint)
            self.assertIsNot(before.snapshot_identity, after.snapshot_identity)
        with self.subTest(provenance=MUTATED, arm="untrusted snapshot replay"):
            old_result, _ = self.native(FOCUS, overlay)
            current, _ = self.native(FOCUS, bare)
            plan, realizer = self.plan_direct(current, selected_owner(current),
                                              assessment_proposal(selected_owner(old_result)))
            self.assert_denied_plan(plan, realizer)

    def test_b05_compiler_issued_entries_and_exact_role_complement_frame(self):
        result, realizer = self.native("คุณเป็นนักเรียนไม่ดี")
        owner = selected_owner(result)
        candidate = owner.candidate
        with self.subTest(provenance=PUBLIC, arm="five exact compiler Entries"):
            self.assertEqual((result.status, result.plan.strategy), ("SUPPORTED", "ACKNOWLEDGE_ENTITY"))
            proof = result.plan._assessments[0].proof
            self.assertIs(proof.owner, owner)
            self.assertEqual(tuple(name for name, _ in proof.slots),
                             ("subject", "copula", "role_head", "negation", "quality"))
            for slot, lexeme in proof.slots:
                self.assertTrue(any(binding.entry is lexeme.entry
                                    for binding in self.snapshot.sense(lexeme.entry.sense_id)))
                self.assertTrue(any(edge is lexeme for edge in candidate.lexical_path))
            realizer.assert_called_once_with(proof.frame)
            self.assertIs(realizer.call_args.args[0], candidate.frames[0])
        quality = next(edge for edge in candidate.lexical_path if edge.entry.kind == "QUALITY")
        for label, substituted in (("equal-valued Entry", replace(quality, entry=replace(quality.entry))),
                                   ("cloned Lexeme", replace(quality))):
            with self.subTest(provenance=MUTATED, arm=label):
                bad = replace(candidate, lexical_path=tuple(substituted if edge is quality else edge
                                                           for edge in candidate.lexical_path))
                denied, decisions, realize = self.intake(result.view, (bad,))
                self.assertIsNone(decisions[0][1], "Entry equality or exact Evidence does not issue a Lexeme")
                self.assert_unsupported(denied, realize)

    def test_b06_foreign_owner_and_evidence_cannot_win(self):
        anchor, _ = self.partial()
        result, owner = anchor.result, anchor.owner
        candidate = anchor.record
        donor = anchors.fixture(self.native(result.view.raw)[0])
        with self.subTest(provenance=INJECTED, arm="valid record"):
            accepted, decisions, realizer = self.intake(result.view, (candidate,))
            self.assert_scoped(accepted, realizer)
            self.assertIs(accepted.frames[0], candidate.frames[0])
            self.assertIsNotNone(decisions[0][1])
        with self.subTest(provenance=MUTATED, arm="equal-semantic foreign owner"):
            plan, realizer = self.plan_direct(result, owner, assessment_proposal(donor.owner))
            self.assert_denied_plan(plan, realizer)
        with self.subTest(provenance=MUTATED, arm="foreign Relation record"):
            proposal = replace(assessment_proposal(owner), relations=donor.record.relations)
            plan, realizer = self.plan_direct(result, owner, proposal)
            self.assert_denied_plan(plan, realizer)
        wrong = replace(candidate, frames=donor.record.frames, lexical_path=donor.record.lexical_path,
                        relations=donor.record.relations, references=donor.record.references)
        for order, records in (("AB", (candidate, wrong)), ("BA", (wrong, candidate))):
            with self.subTest(provenance=MUTATED, arm="foreign evidence at intake", order=order):
                selected, decisions, realizer = self.intake(result.view, records)
                self.assertIsNone(next(holder for offered, holder in decisions if offered is wrong))
                self.assert_scoped(selected, realizer)
                self.assertIs(selected.frames[0], candidate.frames[0])

    def project_changed_record(self, anchor, source, record):
        origin = replace(anchor.owner.origin, view=source)
        sources = AnalysisSources.capture(origin, (record,))
        with patch(anchors.REALIZER, wraps=assessment_clause) as realizer:
            result = anchors.projection(source, (record,), record, sources)
        return result, realizer

    def test_b07_whole_textview_source_coverage(self):
        spec = replace(anchors.THEME, text="ผมอ่าน ปุ้มมา")
        anchor, realizer = self.partial(spec)
        source, candidate = anchor.result.view, anchor.record
        (start, end), = candidate.unknown
        argument = candidate.references[0].evidence[0].nfc_span
        if not start < argument[0] < argument[1] < end:
            raise anchors.FixtureError("Expected licensed scaffolding and OOV content in one fragment")
        with self.subTest(provenance=PUBLIC, arm="licensed OOV and leading layout"):
            self.assert_scoped(anchor.result, realizer)
            self.assertTrue(source.raw.startswith("  "))
            self.assertIn("ปุ้ม", source.nfc[start:end])
        with self.subTest(provenance=PUBLIC, arm="coverage proof belongs to whole view"):
            report = self.typed_report(self.direct(anchor.result, anchor.owner))
            self.assert_state(report.C, "ACCEPTED")
            self.assertIs(report.C.witness.view, source)
        with self.subTest(provenance=PUBLIC, arm="neutral punctuation alongside Unknown and whitespace"):
            punctuated, realize = self.native(anchors.paired(spec).rstrip() + ".  ")
            self.assert_scoped(punctuated, realize)
            self.assertTrue(punctuated.view.raw.endswith(".  "))
            self.assertEqual(len(punctuated.relations), 1)

        extended = view(source.raw + " ซซซ")
        shortened = replace(candidate, unknown=((start, argument[0]),))
        gap = replace(candidate, unknown=((start, argument[0]), (argument[1], end)))
        for label, supplied, record in (("shortened", source, shortened), ("gap", source, gap),
                                         ("deleted", source, replace(candidate, unknown=())),
                                         ("outside-Act tail", extended, candidate)):
            with self.subTest(provenance=MUTATED, arm=label, stage="forced publication"):
                projected, realize = self.project_changed_record(anchor, supplied, record)
                self.assertEqual(projected.status, "PARTIAL")
                self.assert_denied_plan(projected.plan, realize)
        with self.subTest(provenance=MUTATED, arm="missing coverage retains local S"):
            admission, evaluated_owner = self.preflight(source, shortened)
            report = self.typed_report(admission)
            self.assert_state(report.S, "ACCEPTED")
            self.assertIs(report.S.witness.owner, evaluated_owner)
            self.assertIs(report.S.witness.frame, candidate.frames[0])
            self.assert_state(report.C, "REJECTED")
        for order, records in (("AB", (candidate, shortened)), ("BA", (shortened, candidate))):
            with self.subTest(provenance=MUTATED, arm="invalid coverage cannot win", order=order):
                selected, decisions, realize = self.intake(source, records)
                self.assertIsNone(next(holder for offered, holder in decisions if offered is shortened))
                self.assertEqual(selected.unknown, candidate.unknown)
                self.assert_scoped(selected, realize)

    def test_b08_component_transposition_preserves_aggregate_not_authority(self):
        anchor, realizer = self.partial()
        source = anchor.result.view
        with self.subTest(provenance=PUBLIC, arm="owned coordinates"):
            self.assert_scoped(anchor.result, realizer)
            self.assertEqual(source.span(0, 3).mapping, "EXACT")
        with self.subTest(provenance=SYNTHETIC, arm="repeated occurrences"):
            repeated = view("  ซซซ")
            self.assertEqual(repeated._sources, ((2,), (3,), (4,)))
            self.assertEqual(repeated.span(0, 3).raw_span, (2, 5))
        component = next(edge.evidence for edge in anchor.record.lexical_path if edge.surface == "เขา")
        start, end = component.nfc_span
        origins = list(source._sources)
        origins[start], origins[start + 1] = origins[start + 1], origins[start]
        wrong = replace(source, _sources=tuple(origins))
        if wrong.span(start, end) != component or wrong._sources == source._sources:
            raise anchors.FixtureError("Expected equal aggregate bounds and different component origins")
        with self.subTest(provenance=MUTATED, arm="equal-span forged origins"):
            projected, realize = self.project_changed_record(anchor, wrong, anchor.record)
            self.assertEqual(projected.status, "PARTIAL")
            self.assert_denied_plan(projected.plan, realize)

    def test_b09_canonical_reordering_and_shared_raw_groups(self):
        spec = replace(anchors.DESTINATION, text=anchors.DESTINATION.text.replace("ปุ้ม", "ปุ้ม"))
        anchor, realize = self.partial(spec)
        source, record = anchor.result.view, anchor.record
        with self.subTest(provenance=PUBLIC, arm="canonical Thai reorder"):
            self.assert_scoped(anchor.result, realize)
            self.assertIn("ปุ้ม", source.nfc)
            self.assertEqual(source.span(*record.unknown[0]).mapping, "COVERING")
        with self.subTest(provenance=SYNTHETIC, arm="closed group and naturally unavailable split"):
            shared = view("  \u0344")
            self.assertEqual(shared._sources, ((2,), (2,)))
            self.assertEqual(shared.span(0, 2).mapping, "COVERING")
            for index in (0, 1):
                self.assertEqual((shared.span(index, index + 1).mapping, shared.span(index, index + 1).raw_span),
                                 ("UNAVAILABLE", None))
        component = next((piece for piece in record.references[0].evidence if piece.mapping == "COVERING"), None)
        if component is None:
            raise anchors.FixtureError("Expected a canonically reordered fragment witness")
        start, end = component.nfc_span
        origins = list(source._sources)
        origins[start + 1], origins[start + 2] = origins[start + 2], origins[start + 1]
        wrong = replace(source, _sources=tuple(origins))
        if wrong.span(start, end) != component or wrong._sources == source._sources:
            raise anchors.FixtureError("Expected reordered, equal-aggregate fragment evidence")
        with self.subTest(provenance=MUTATED, arm="forged canonical component order"):
            projected, realize = self.project_changed_record(anchor, wrong, record)
            self.assert_denied_plan(projected.plan, realize)

    def test_b10_partial_understanding_retains_licensed_independent_focus(self):
        for first in (False, True):
            with self.subTest(provenance=PUBLIC, arm="licensed independent focus", fragment_first=first):
                anchor, realize = self.partial(first=first)
                self.assert_scoped(anchor.result, realize)
                self.assertTrue(anchor.result.unknown)
                self.assertEqual(anchor.record.references[0].role, anchors.THEME.role)
                self.assertIs(anchor.result.plan._assessments[0].proof.owner, anchor.owner)
        with self.subTest(provenance=PUBLIC, arm="bare OOV does not create authority"):
            bare, realizer = self.native(BARE)
            self.assert_unsupported(bare, realizer)
            self.assertEqual(bare.unknown, ((9, 12),))

        result, _ = self.native(anchors.paired(anchors.THEME).rstrip() + ".")
        anchor = anchors.fixture(result)
        boundary, = anchor.record.relations
        periods = tuple(edge for edge in anchor.record.lexical_path if edge.surface == ".")
        if len(periods) != 2:
            raise anchors.FixtureError("Expected an issued boundary cue and a separate trailing period")
        changed = replace(anchor.record, relations=(replace(boundary, evidence=periods[-1].evidence),))
        with self.subTest(provenance=MUTATED, arm="move cue to another issued period"):
            projected, realize = self.project_changed_record(anchor, result.view, changed)
            self.assert_denied_plan(projected.plan, realize)

    def test_b11_shared_partial_keeps_exact_owner_in_both_orders(self):
        parse = pilot.parse

        def duplicate(path, *args, **options):
            records = parse(path, *args, **options)
            if any(record.references and any(frame.assessment is not None for frame in record.frames)
                   for record in records):
                return (*records, *parse(path, *args, **{**options, "clause_cache": None}))
            return records

        with patch.object(pilot, "parse", side_effect=duplicate):
            anchor, _ = self.partial()
        registry = anchor.result._sources
        peers = tuple(owner for owner in registry._registrations()
                      if owner is not anchor.owner and owner.candidate == anchor.record)
        if not peers or peers[0].origin is not anchor.owner.origin:
            raise anchors.FixtureError("Expected distinct genuine owners from one Grammar invocation")
        first, second = anchor.owner, peers[0]
        for order, owners in (("AB", (first, second)), ("BA", (second, first))):
            with self.subTest(provenance=INJECTED, arm="fixed shared projection", order=order):
                sources = AnalysisSources(registry.origin, owners)
                records = tuple(owner.candidate for owner in owners)
                with patch(anchors.REALIZER, wraps=assessment_clause) as realize:
                    result = anchors.projection(anchor.result.view, records, first.candidate, sources)
                self.assert_scoped(result, realize)
                self.assertEqual(result.unknown, first.candidate.unknown)
                proofs = tuple(admission.proof for admission in result.plan._assessments)
                self.assertEqual(len(proofs), 2)
                self.assertIs(proofs[0].owner, first)
                self.assertIs(proofs[1].owner, second)
                self.assertIs(realize.call_args.args[0], first.candidate.frames[0])
        with self.subTest(provenance=MUTATED, arm="copied projection owner"):
            offered = replace(assessment_proposal(first), owner=replace(first))
            plan, realize = self.plan_direct(anchor.result, first, offered)
            self.assert_denied_plan(plan, realize)
        reference, = first.candidate.references
        rogue = replace(first.candidate, references=(replace(reference, role="DESTINATION"),))
        for order, records in (("AB", (first.candidate, rogue)), ("BA", (rogue, first.candidate))):
            with self.subTest(provenance=MUTATED, arm="unauthorized role does not create ambiguity", order=order):
                result, decisions, realize = self.intake(anchor.result.view, records)
                self.assertIsNone(next(owner for record, owner in decisions if record is rogue))
                self.assert_scoped(result, realize)
        with self.subTest(provenance=PUBLIC, arm="two genuinely licensed competing roles"):
            result, realize = self.native("เขาไม่ดี.ผมลูมจากปุ้มมา", ambiguous_snapshot(self.snapshot))
            self.assertEqual(result.status, "AMBIGUOUS")
            self.assertEqual({reference.role for record in result.candidates for reference in record.references},
                             {"ORIGIN", "THEME"})
            realize.assert_not_called()

    def test_b12_multiframe_abstention_keeps_valid_per_frame_proofs(self):
        with self.subTest(provenance=PUBLIC, arm="single selected focus still answers"):
            _, realize = self.partial()
            realize.assert_called_once()
        result, realizer = self.native("เขาไม่ดีและผมดี")
        owner = selected_owner(result)
        with self.subTest(provenance=PUBLIC, arm="two proofs without safe composition"):
            self.assertEqual(result.status, "SUPPORTED")
            self.assert_denied_plan(result.plan, realizer)
            self.assertEqual(len(result.frames), 2)
            for frame, admission in zip(result.frames, result.plan._assessments, strict=True):
                self.assertIs(admission.proof.frame, frame)
                self.assertIs(admission.proof.owner, owner)
        with self.subTest(provenance=PUBLIC, arm="typed per-Frame S retained even without a grant"):
            reports = tuple(self.typed_report(admission) for admission in result.plan._assessments)
            self.assertEqual(len(reports), 2)
            for frame, report in zip(result.frames, reports, strict=True):
                self.assert_state(report.S, "ACCEPTED")
                self.assertIs(report.S.witness.frame, frame)
        with self.subTest(provenance=MUTATED, arm="do not lose independently valid peer"):
            equal_foreign = replace(result.frames[0])
            with patch(anchors.REALIZER, wraps=assessment_clause) as realize:
                replay = pilot._result(result.view, result.status, candidates=(owner.candidate,),
                                       frames=(equal_foreign, result.frames[1]), acts=result.acts,
                                       relations=result.relations, selected_indices=(0,), sources=result._sources,
                                       refined_plan=True)
            self.assertEqual(replay.status, "SUPPORTED")
            self.assert_denied_plan(replay.plan, realize)
            denied, sound = replay.plan._assessments
            self.assertIsNone(denied.proof)
            self.assertIs(sound.proof.frame, result.frames[1])

    def test_b13_resource_only_licensing_and_reissued_denied_path(self):
        spec = replace(anchors.THEME, text=NOVEL_FRAGMENT)
        variants = {pair: role_snapshot(self.snapshot, valency=pair[0], complement=pair[1])
                    for pair in product((False, True), repeat=2)}
        for (valency, complement), snapshot in variants.items():
            for first in (False, True):
                with self.subTest(provenance=PUBLIC, arm="resource-only control", valency=valency,
                                  complement=complement, fragment_first=first):
                    result, realize = self.native(anchors.paired(spec, first=first), snapshot)
                    if valency or complement:
                        self.assert_scoped(result, realize)
                        anchor = anchors.fixture(result)
                        self.assertEqual(anchor.record.references[0].role, "THEME")
                        binding, = snapshot.sense("wire.verb.sense")
                        self.assertIs(anchor.edge("ตึม", "VERB").entry, binding.entry)
                    else:
                        self.assert_unsupported(result, realize)

        allowed, denied = variants[(False, True)], variants[(False, False)]
        for first in (False, True):
            anchor = anchors.fixture(self.native(anchors.paired(spec, first=first), allowed)[0])
            original = anchor.result.plan._assessments[0].proof
            record = reissue_path(anchor.result.view, anchor.record, denied)
            with self.subTest(provenance=MUTATED, arm="denied graph reissued path", fragment_first=first):
                result, decisions, realize = self.intake(anchor.result.view, (record,), denied)
                self.assertIsNone(decisions[0][1], "Newly issued lexical edges cannot retain a revoked Role license")
                self.assert_unsupported(result, realize)
            with self.subTest(provenance=PUBLIC, arm="prior proof remains bound", fragment_first=first):
                self.native(anchor.result.view.raw, denied)
                self.assertIs(original.owner, anchor.owner)
                self.assertIs(original.frame, anchor.record.frames[0])

    def test_b14_cache_cold_warm_keeps_only_exact_owned_paths(self):
        snapshot = grounded_knowledge(graph=True)
        text = 'เขาพูดว่า "ผมล้างขัน"'
        path = quoted_path(text, snapshot)
        with self.subTest(provenance=INJECTED, arm="same path and policy hit"):
            cache = ClauseCache(128)
            cold = parse_clause(path, snapshot, clause_cache=cache)
            before = cache.hits
            warm = parse_clause(path, snapshot, clause_cache=cache)
            self.assertEqual(cache.hits - before, 1)
            self.assertEqual(cold, warm)
            self.assertIs(cold[0].frames[-1], warm[0].frames[-1])
        for label, offered, options in (("copied path", tuple(replace(edge) for edge in path), {}),
                                         ("changed parent policy", path, {"reattach": True})):
            with self.subTest(provenance=MUTATED, arm=label):
                cache = ClauseCache(128)
                parse_clause(path, snapshot, clause_cache=cache)
                before = cache.hits
                parse_clause(offered, snapshot, clause_cache=cache, **options)
                self.assertEqual(cache.hits, before)
        with self.subTest(provenance=PUBLIC, arm="native independent assessment"):
            anchor, realize = self.partial()
            self.assert_scoped(anchor.result, realize)

    def test_b15_cross_snapshot_cache_rejects_stale_positive_and_empty(self):
        different = (role_snapshot(self.snapshot, valency=False, complement=True),
                     role_snapshot(self.snapshot, valency=False, complement=False))
        same = (grounded_knowledge(graph=True), grounded_knowledge(graph=False))
        cases = (("different digest", 'เขาพูดว่า "ผมตึมหนังสือมา"', *different),
                 ("same digest", 'เขาพูดว่า "ผมล้างขัน"', *same))
        for label, text, allowed, denied in cases:
            path = quoted_path(text, allowed, denied)
            with self.subTest(provenance=INJECTED, arm="fresh then warm in same snapshot", bundle=label):
                self.assertEqual(allowed.digest == denied.digest, label == "same digest")
                self.assertTrue(parse_clause(path, allowed))
                self.assertEqual(parse_clause(path, denied), ())
                cache = ClauseCache(128)
                cold = parse_clause(path, allowed, clause_cache=cache)
                before = cache.hits
                warm = parse_clause(path, allowed, clause_cache=cache)
                self.assertEqual(cache.hits - before, 1)
                self.assertIs(warm[0].frames[-1], cold[0].frames[-1])
            for old, new, legacy, expected in ((allowed, denied, "positive", ()), (denied, allowed, "empty", None)):
                with self.subTest(provenance=MUTATED, arm=f"stale {legacy}", bundle=label):
                    cache = ClauseCache(128)
                    parse_clause(path, old, clause_cache=cache)
                    before = cache.hits
                    result = parse_clause(path, new, clause_cache=cache)
                    if expected is None:
                        self.assertEqual(result, parse_clause(path, new), "Old empty cache suppresses licensed reading")
                    else:
                        self.assertEqual(result, expected, "Old cached reading uses revoked permission")
                    self.assertEqual(cache.hits, before, "Snapshot change cannot hit another scope")

    def test_b16_session_and_turn_provenance_is_not_transferable(self):
        text = anchors.paired(anchors.THEME)

        def analyze_turn(key):
            return pilot._analyze_request(text, turn=key, knowledge=self.snapshot, graph_profile="A",
                                          conversation_foundation=True, compositional=True)

        key = TurnKey("wire-a", 0, 1)
        with patch(anchors.REALIZER, wraps=assessment_clause) as realizer:
            first = analyze_turn(key)
        anchor = anchors.fixture(first)
        offered = assessment_proposal(anchor.owner)
        with self.subTest(provenance=PUBLIC, arm="current owner and session"):
            self.assert_scoped(first, realizer)
            self.assertIs(anchor.owner.origin.turn, key)
            plan, realize = self.plan_direct(first, anchor.owner, offered)
            self.assertEqual(plan.strategy, "ACKNOWLEDGE_SCOPED")
            realize.assert_called_once_with(offered.frame)
        for label, target_key in (
            ("foreign session", TurnKey("wire-b", 0, 1)),
            ("reset generation", replace(key, generation=1)),
            ("later attempt", replace(key, attempt=2)),
            ("equal turn, separate invocation", replace(key)),
        ):
            with self.subTest(provenance=MUTATED, arm=label):
                current = anchors.fixture(analyze_turn(target_key))
                self.assertIsNot(current.owner.origin, anchor.owner.origin)
                plan, realize = self.plan_direct(current.result, current.owner, offered)
                self.assertEqual(current.result.status, "PARTIAL")
                self.assert_denied_plan(plan, realize)

    def test_b17_publication_grant_and_realizer_use_same_exact_frame(self):
        anchor, realize = self.partial()
        result, owner = anchor.result, anchor.owner
        proposal = assessment_proposal(owner)
        with self.subTest(provenance=PUBLIC, arm="one exact selected Frame"):
            self.assert_scoped(result, realize)
            self.assertIs(realize.call_args.args[0], proposal.frame)
        with self.subTest(provenance=PUBLIC, arm="typed publication grant"):
            decision = getattr(result.plan, "publication_decision", None)
            self.assertIsNotNone(decision, "A successful render must carry an explicit PublicationDecision")
            self.assertEqual(decision.analysis_verdict, result.status)
            self.assert_state(decision.result, "ACCEPTED")
            self.assertIs(decision.result.witness.frame, realize.call_args.args[0])
            self.assertIs(decision.result.witness.owner, owner)

        boundaryless = replace(proposal, relations=(), independent_boundary=None)
        for label, changed in (("foreign equivalent Frame", replace(proposal, frame=replace(proposal.frame))),
                               ("missing owner", replace(proposal, owner=None)),
                               ("missing boundary", boundaryless)):
            with self.subTest(provenance=MUTATED, arm=label):
                denied, realizer = self.plan_direct(result, owner, changed)
                self.assert_denied_plan(denied, realizer)
        with self.subTest(provenance=MUTATED, arm="typed rejected publication has no grant"):
            denied, realizer = self.plan_direct(result, owner, boundaryless)
            self.assert_denied_plan(denied, realizer)
            decision = getattr(denied, "publication_decision", None)
            self.assertIsNotNone(decision, "A denied assertion must expose its separate PublicationDecision")
            self.assert_state(decision.result, "REJECTED")
            self.assertIsNone(getattr(decision.result, "witness", None))

    def test_b18_frozen_coordinate_witness_and_normative_f02_denial(self):
        source, theme = bare_record(self.snapshot)
        origin = replace(theme, references=(replace(theme.references[0], role="ORIGIN"),))
        with self.subTest(provenance=SYNTHETIC, arm="coordinate only"):
            self.assertEqual(source.raw, source.nfc)
            self.assertEqual(source.raw[9:12], "ซซซ")
            span = source.span(9, 12)
            self.assertEqual((span.nfc_span, span.raw_span, span.mapping), ((9, 12), (9, 12), "EXACT"))
        with self.subTest(provenance=PUBLIC, arm="genuine licensed control"):
            valid, realize = self.partial()
            self.assert_scoped(valid.result, realize)
        for record in (theme, origin):
            role = record.references[0].role
            sources = AnalysisSources.capture(AnalysisOrigin(source, None), (record,))
            owner, = sources.owners
            with self.subTest(provenance=SYNTHETIC, role=role, stage="B1"):
                admission = admit_assessment(source, sources.select((record,)), assessment_proposal(owner))
                self.assertIsNone(admission.proof, "P0-F02 requires no combined proof on a bare fragment")
            with self.subTest(provenance=SYNTHETIC, role=role, stage="handoff"):
                with patch(anchors.REALIZER, wraps=assessment_clause) as realizer:
                    result = anchors.projection(source, (record,), record, sources)
                self.assertEqual(result.status, "PARTIAL")
                self.assert_denied_plan(result.plan, realizer)
        for order, records in (("AB", (theme, origin)), ("BA", (origin, theme))):
            with self.subTest(provenance=SYNTHETIC, stage="intake", order=order):
                result, _, realizer = self.intake(source, records)
                self.assert_unsupported(result, realizer)
        with self.subTest(arm="historical reference lane"):
            self.skipTest("BLOCKED_DEPENDENCY: historical Frozen replay requires an Owner-designated reference")

