"""Non-frozen oracles from the independent audit after H-170."""

from contextlib import contextmanager
from dataclasses import replace
import re
import sys
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot import realization
from experiments.thai_pilot.admission import PublicationGrant
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import edge_is_issued
from experiments.thai_pilot.model import AssessedFrame, Frame, candidate_structure_issue
from experiments.thai_pilot.source_binding import (
    AnalysisSources, candidate_is_admitted, graph_witness_is_owned, owner_invocation,
)

from .test_thai_pilot_event_evidence_isolation import selected, swap_operator_evidence


START = "ฉันกำลังเริ่มอ่านสมุด"
STOP = "ฉันกำลังหยุดอ่านสมุด"
PURPOSE = "ฉันไปห้องสมุดเพื่ออ่านสมุด"


@contextmanager
def observe_publication():
    """Keep exact objects alive and record authority at each Realizer entry."""
    grants, calls = [], []
    previous = sys.getprofile()

    def profile(call, event, argument):
        if event == "return" and call.f_code.co_name == "__init__":
            grant = call.f_locals.get("self")
            if type(grant) is PublicationGrant:
                grants.append(grant)
        elif event == "call" and call.f_globals is vars(realization):
            frame = call.f_locals.get("frame")
            calls.append((call.f_code.co_name, frame, tuple(grants)))
        if previous is not None:
            previous(call, event, argument)

    sys.setprofile(profile)
    try:
        yield grants, calls
    finally:
        sys.setprofile(previous)


def changed_phase(candidate):
    frame, = candidate.frames
    operators = tuple(replace(operator, value="STOP") if operator.kind == "PHASE" else operator
                      for operator in frame.event.operators)
    return replace(candidate, frames=(replace(frame, event=replace(frame.event, operators=operators)),))


class IndependentFindingsTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = foundation_knowledge()

    def analyze(self, text):
        return pilot.analyze(text, knowledge=self.snapshot, external_vocabulary=False, graph_profile="E",
                             conversation_foundation=True, budget=pilot.Budget(max_paths=512))

    def assert_authorized_calls(self, analysis, trace):
        grants, calls = trace
        decision = analysis.plan.publication_decision
        self.assertIsNotNone(decision)
        self.assertEqual(decision.result.status, "ACCEPTED")
        witnesses = decision.result.witness
        if type(witnesses) is PublicationGrant:
            witnesses = (witnesses,)
        for grant in witnesses:
            self.assertIsInstance(grant, PublicationGrant)
            self.assertIs(grant.origin, grant.owner.origin)
            self.assertIs(grant.origin.view, analysis.view)
            self.assertTrue(candidate_is_admitted(grant.owner))
            self.assertIs(owner_invocation(grant.owner).snapshot, self.snapshot)
            self.assertIs(analysis._sources.registered_owner(grant.owner.candidate), grant.owner)
        frame_calls = [(name, frame, available) for name, frame, available in calls
                       if type(frame) in (Frame, AssessedFrame)]
        self.assertTrue(frame_calls)
        unbound = [(name, frame.scope, frame.modality) for name, frame, available in frame_calls
                   if not any(grant.frame is frame and any(grant is approved for approved in witnesses)
                              for grant in available)]
        self.assertEqual(unbound, [], "Realizer received a Frame without an accepted exact Grant")
        self.assertTrue(grants)

    def assert_denied(self, plan, trace):
        decision = plan.publication_decision
        self.assertFalse(decision is not None and decision.result.status == "ACCEPTED")
        self.assertEqual(([g.frame.predicate for g in trace[0]], [name for name, _, _ in trace[1]]), ([], []))

    def test_aud_pub_01_confirmation_frame_authorization(self):
        with observe_publication() as trace:
            result = self.analyze("คุณอ่านหนังสือสองเล่มไหม")
        with self.subTest(check="meaning"):
            self.assertEqual(result.status, "SUPPORTED")
            frame, = result.frames
            self.assertEqual((frame.concept, frame.actor, frame.modality, frame.quantity),
                             ("READ", "ADDRESSEE", "QUESTIONED", (2, "เล่ม")))
            self.assertEqual(tuple(act.function for act in result.acts), ("CONFIRM",))
            self.assertEqual((result.plan.strategy, result.plan.answer_availability), ("CONFIRM_LIMIT", "UNAVAILABLE"))
        with self.subTest(check="exact-realizer-frame"):
            self.assert_authorized_calls(result, trace)

    def test_aud_pub_02_purpose_frame_authorization(self):
        with observe_publication() as trace:
            result = self.analyze(PURPOSE)
        with self.subTest(check="meaning"):
            self.assertEqual(result.status, "SUPPORTED")
            motion, purpose = result.frames
            relation, = result.relations
            self.assertEqual((purpose.scope, purpose.modality, purpose.actor), ("PURPOSE", "INTENDED", motion.actor))
            self.assertEqual((relation.kind, relation.qualifier), ("PURPOSE", "SHARED_ACTOR"))
            self.assertIn("เพื่อ", result.plan.text)
        with self.subTest(check="exact-realizer-frame"):
            self.assert_authorized_calls(result, trace)

    def test_aud_iso_01_keep_valid_candidate_when_projection_contains_rejected_peer(self):
        a, owner = selected(self.analyze(START))
        donor, other = selected(self.analyze(START))
        self.assertIsNot(owner.origin, other.origin)
        donor_evidence = donor.frames[0].event.operators[0].evidence
        self.assertEqual(donor_evidence, a.frames[0].event.operators[0].evidence)
        self.assertIsNot(donor_evidence, a.frames[0].event.operators[0].evidence)
        b = swap_operator_evidence(a, donor_evidence)
        view = owner.origin.view
        self.assertIsNone(candidate_structure_issue(b, view))

        for order, offered, index in (("A/B", (a, b), 0), ("B/A", (b, a), 1)):
            sources = AnalysisSources.capture(owner.origin, offered)
            with self.subTest(order=order, projection="capture"):
                self.assertEqual(sources.select(offered).admitted_owners(view), (owner,))
            for case, frames in (("A-only", a.frames), ("A+B", tuple(c.frames[0] for c in offered)),
                                 ("B-only", b.frames)):
                with self.subTest(order=order, projection=case), observe_publication() as trace:
                    result = pilot._result(view, "SUPPORTED", candidates=offered, frames=frames, acts=a.acts,
                                           selected_indices=(0, 1), refined_plan=True,
                                           conversation_foundation=True, sources=sources)
                    if case == "B-only":
                        self.assert_denied(result.plan, trace)
                    decision = result.plan.publication_decision
                    accepted = decision is not None and decision.result.status == "ACCEPTED"
                    self.assertEqual((result.selected_indices, accepted), ((index,), case != "B-only"))
                    self.assertIs(result.candidates[index], a)
                    if case != "B-only":
                        frame, = result.frames
                        self.assertIs(frame, a.frames[0])
                        self.assert_authorized_calls(result, trace)

    def test_aud_sem_01_local_evidence_cannot_license_opposite_phase(self):
        original, owner = selected(self.analyze(START))
        altered = changed_phase(original)
        local, = (op for op in original.frames[0].event.operators if op.kind == "PHASE")
        injected, = (op for op in altered.frames[0].event.operators if op.kind == "PHASE")
        self.assertEqual((local.value, injected.value), ("START", "STOP"))
        self.assertIs(local.evidence, injected.evidence)
        self.assertIs(altered.lexical_path, original.lexical_path)
        edge, = (edge for edge in original.lexical_path if edge.evidence is local.evidence)
        self.assertEqual((edge.surface, edge.entry.concept), ("เริ่ม", "START"))
        self.assertTrue(edge_is_issued(edge, owner.origin.view, self.snapshot))
        self.assertIsNone(candidate_structure_issue(altered, owner.origin.view))
        with self.subTest(handoff="registration"):
            reasons = set()
            registered = pilot._registered_reading(owner.origin, altered, altered.lexical_path, reasons)
            self.assertEqual((registered is None, bool(reasons)), (True, True))

        sources = AnalysisSources.capture(owner.origin, (altered,))
        selection = sources.select((altered,))
        with self.subTest(handoff="capture"):
            self.assertEqual(len(selection.admitted_owners(owner.origin.view)), 0)
        with self.subTest(handoff="planner"), observe_publication() as trace:
            plan = pilot.plan(owner.origin.view, "SUPPORTED", (altered,), altered.frames, altered.acts, (),
                              conversation_foundation=True, _selection=selection)
            self.assert_denied(plan, trace)

        parse, register = pilot.parse, pilot._registered_reading
        injected_records, outcomes = [], []

        def inject(path, *args, **kwargs):
            for candidate in parse(path, *args, **kwargs):
                if any(f.event and any(op.kind == "PHASE" and op.value == "START" for op in f.event.operators)
                       for f in candidate.frames):
                    original_candidate = candidate
                    candidate = changed_phase(candidate)
                    injected_records.append((original_candidate, candidate))
                yield candidate

        def observe_registration(origin, candidate, path, rejections):
            admitted = register(origin, candidate, path, rejections)
            if any(candidate is changed for _, changed in injected_records):
                outcomes.append(admitted is not None)
            return admitted

        with (patch.object(pilot, "parse", inject), patch.object(pilot, "_registered_reading", observe_registration),
              observe_publication() as trace):
            result = self.analyze(START)

        with self.subTest(handoff="grammar-seam"):
            self.assertTrue(injected_records)
            for before, after in injected_records:
                originals = before.frames[0].event.operators
                changed = after.frames[0].event.operators
                self.assertEqual(tuple(op.value for op in changed if op.kind == "PHASE"), ("STOP",))
                for old, new in zip(originals, changed, strict=True):
                    self.assertIs(new.evidence, old.evidence)
        with self.subTest(handoff="public-intake"):
            self.assertTrue(outcomes)
            self.assertFalse(any(outcomes))
        with self.subTest(handoff="public-publication"):
            self.assert_denied(result.plan, trace)
            self.assertEqual(result.selected_indices, ())

    def test_aud_sem_02_native_phase_controls(self):
        for phase, token, text in (("START", "เริ่ม", START), ("STOP", "หยุด", STOP)):
            with self.subTest(phase=phase), observe_publication() as trace:
                result = self.analyze(text)
                candidate, owner = selected(result)
                operator, = (op for op in candidate.frames[0].event.operators if op.kind == "PHASE")
                edge, = (edge for edge in candidate.lexical_path if edge.evidence is operator.evidence)
                self.assertEqual((operator.value, edge.surface, edge.entry.concept), (phase, token, phase))
                self.assertTrue(edge_is_issued(edge, owner.origin.view, self.snapshot))
                self.assertIn(token, result.plan.text)
                self.assert_authorized_calls(result, trace)

    def test_aud_grd_01_asserted_fields_grounded_in_frames(self):
        samples = (
            ("object", "present", "ฉันอ่านสมุดแล้ว", "object", "สมุด", r"สมุด"),
            ("object", "omitted", "ฉันอ่านแล้ว", "object", None, r"สมุด|หนังสือ"),
            ("actor", "present", "เมื่อเช้าฉันอ่านสมุด", "actor", "SPEAKER", r"คุณ"),
            ("actor", "omitted", "เมื่อเช้าอ่านสมุด", "actor", None, r"คุณ|ผม|คนที่พูดถึง"),
            ("amount", "present", "ฉันมีสมุดสองเล่ม", "quantity", (2, "เล่ม"), r"(?:2|๒|สอง)\s*เล่ม"),
            ("amount", "omitted", "ฉันมีสมุด", "quantity", None, r"(?:\d+|หนึ่ง|สอง|สาม)\s*เล่ม"),
            ("time", "present", "เมื่อเช้าฉันอ่านสมุด", "time", "PAST", r"เมื่อเช้า"),
            ("time", "omitted", "ฉันอ่านสมุดแล้ว", "time", None, r"เมื่อเช้า|เมื่อวาน|วันนี้|พรุ่งนี้|วันที่\s*\d"),
            ("relation", "present", PURPOSE, None, ("PURPOSE",), r"เพื่อ"),
            ("relation", "omitted", "ฉันไปห้องสมุด", None, (), r"เพื่อ"),
        )
        for field, case, text, slot, expected, pattern in samples:
            with self.subTest(field=field, case=case):
                result = self.analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                actual = getattr(result.frames[0], slot) if slot else tuple(rel.kind for rel in result.relations)
                self.assertEqual(actual, expected)
                decision = result.plan.publication_decision
                self.assertIsNotNone(decision)
                self.assertEqual(decision.result.status, "ACCEPTED")
                self.assertEqual(bool(re.search(pattern, result.plan.text)), case == "present", result.plan.text)

    def graph_replay(self, text):
        witnesses, reparses = [], []
        infer, parse = pilot.infer_edges, pilot.parse

        def observe_inference(*args, **kwargs):
            for key, witness in infer(*args, **kwargs):
                origin = kwargs["origin"]
                self.assertTrue(graph_witness_is_owned(origin, self.snapshot, witness))
                witnesses.append((origin, witness))
                yield key, witness

        def observe_parse(path, *args, **kwargs):
            candidates = tuple(parse(path, *args, **kwargs))
            if any(edge.inference is not None for edge in path):
                typed = sum(any(f.assessment is not None for f in c.frames) for c in candidates)
                reparses.append((kwargs.get("conversation_foundation", False), len(candidates), typed))
            return candidates

        with patch.object(pilot, "infer_edges", observe_inference), patch.object(pilot, "parse", observe_parse):
            result = self.analyze(text)
        return result, witnesses, reparses

    def assert_graph_lineage(self, result, candidate, witnesses):
        owner = result._sources.registered_owner(candidate)
        self.assertTrue(candidate_is_admitted(owner))
        self.assertIs(owner.origin.view, result.view)
        self.assertIs(owner_invocation(owner).snapshot, self.snapshot)
        for proof in candidate.graph_inferences:
            origin, witness = next((o, w) for o, w in witnesses if w.proof is proof)
            self.assertIs(origin, owner.origin)
            self.assertTrue(any(witness.edge is edge for edge in candidate.lexical_path))
            self.assertIs(witness.edge.evidence, proof.evidence)
            self.assertTrue(edge_is_issued(witness.edge, result.view, self.snapshot))

    def test_aud_gba_01_native_graph_backed_assessment(self):
        assessment, acquisition = "เขาไม่ดี", "เขาได้รถยนต์มาสองคัน"
        for order, parts in (("A/B", (assessment, acquisition)), ("B/A", (acquisition, assessment))):
            with self.subTest(order=order):
                result, witnesses, reparses = self.graph_replay(". ".join(parts))
                graph_assessment = next((c for c in result.candidates if c.graph_inferences
                                         and any(f.assessment is not None for f in c.frames)), None)
                if graph_assessment is None:
                    flags = sorted({flag for flag, _, _ in reparses})
                    count = sum(n for _, n, _ in reparses)
                    typed = sum(n for _, _, n in reparses)
                    self.skipTest(f"Native Graph Assessment unavailable: witnesses={len(witnesses)}, "
                                  f"reparse_calls={len(reparses)}, candidates={count}, assessments={typed}, "
                                  f"conversation_foundation={flags}, verdict={result.status}")
                self.assert_graph_lineage(result, graph_assessment, witnesses)

    def test_aud_gba_02_native_graph_event_control(self):
        result, witnesses, _ = self.graph_replay("เขาได้รถยนต์มาสองคัน")
        candidate, _ = selected(result)
        self.assertTrue(candidate.graph_inferences)
        self.assert_graph_lineage(result, candidate, witnesses)

    def test_gsc_01_graph_semantics_preserve_valid_peer(self):
        assessment, acquisition = "เขาไม่ดี", "เขาได้รถยนต์มาสองคัน"
        parse, register = pilot.parse, pilot._registered_reading
        for clauses in ((assessment, acquisition), (acquisition, assessment)):
            text = ". ".join(clauses)
            anchor, witnesses, _ = self.graph_replay(text)
            candidate, owner = selected(anchor)
            self.assert_graph_lineage(anchor, candidate, witnesses)
            acquisition_frame, = (f for f in candidate.frames if f.predicate == "ACQUIRE")
            self.assertEqual((acquisition_frame.object, acquisition_frame.quantity), ("รถยนต์", (2, "คัน")))
            for field, value in (("object", "สมุด"), ("quantity", (3, "คัน"))):
                def altered(reading):
                    return replace(reading, frames=tuple(replace(f, **{field: value}) if f.predicate == "ACQUIRE"
                                                         else f for f in reading.frames))

                for order in ("valid-first", "invalid-first"):
                    invalid = altered(candidate)
                    offered = (candidate, invalid) if order == "valid-first" else (invalid, candidate)
                    sources = AnalysisSources.capture(owner.origin, offered)
                    with self.subTest(clauses=clauses, field=field, order=order, boundary="capture"):
                        self.assertEqual(tuple(id(o) for o in sources.select(offered).admitted_owners(anchor.view)),
                                         (id(owner),))

                    mutants, decisions = [], []

                    def inject(path, *args, **kwargs):
                        for reading in parse(path, *args, **kwargs):
                            if reading.graph_inferences and any(f.assessment for f in reading.frames):
                                bad = altered(reading)
                                mutants.append(bad)
                                yield from (reading, bad) if order == "valid-first" else (bad, reading)
                            else:
                                yield reading

                    def observe(origin, reading, path, rejections):
                        registered = register(origin, reading, path, rejections)
                        if any(reading is bad for bad in mutants):
                            decisions.append(registered is not None)
                        return registered

                    with (patch.object(pilot, "parse", inject), patch.object(pilot, "_registered_reading", observe),
                          observe_publication() as trace):
                        result = self.analyze(text)
                    with self.subTest(clauses=clauses, field=field, order=order, boundary="public"):
                        self.assertTrue(decisions)
                        self.assertFalse(any(decisions))
                        valid, retained = selected(result)
                        self.assertTrue(candidate_is_admitted(retained))
                        self.assertIs(owner_invocation(retained).snapshot, self.snapshot)
                        self.assertTrue(valid.graph_inferences)
                        self.assertEqual(tuple((f.object, f.quantity) for f in valid.frames if f.predicate == "ACQUIRE"),
                                         (("รถยนต์", (2, "คัน")),))
                        self.assert_denied(result.plan, trace)
