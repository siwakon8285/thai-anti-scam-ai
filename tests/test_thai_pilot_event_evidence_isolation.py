"""Non-frozen oracles for exact Event lineage and candidate-local rejection."""

from contextlib import contextmanager, ExitStack
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot import planner
from experiments.thai_pilot.admission import PublicationGrant
from experiments.thai_pilot.knowledge_r17 import flexible_knowledge, foundation_knowledge
from experiments.thai_pilot.model import candidate_structure_issue
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.source_binding import (
    AnalysisSources, begin_analysis, candidate_is_admitted, owner_invocation,
)


EVENT = "ผมกำลังเริ่มอ่านหนังสือ"
ASSESSMENT = "เขาไม่ดี"
GRAPH_EVENT = "เขาดื่มโกโก้"


@contextmanager
def observe_rendering():
    """Record grant creation and Planner-to-Realizer calls in chronological order."""
    trace = []

    def grant(*args, **kwargs):
        issued = PublicationGrant(*args, **kwargs)
        trace.append(("grant", issued))
        return issued

    def observe(name, render, frame_index):
        def wrapped(*args, **kwargs):
            trace.append((name, args[frame_index]))
            return render(*args, **kwargs)
        return wrapped

    with ExitStack() as patches:
        patches.enter_context(patch.object(planner, "PublicationGrant", grant))
        for name, index in (("composed_event_clause", 1), ("nominal_label", 0),
                            ("event_message", 1), ("event_clause", 0),
                            ("nominal_clause", 1), ("affect_clause", 1), ("linked_clauses", 1),
                            ("assessment_clause", 0), ("assessment_preview", 0)):
            patches.enter_context(patch.object(planner, name, observe(name, getattr(planner, name), index)))
        yield trace


def selected(result):
    index, = result.selected_indices
    candidate = result.candidates[index]
    return candidate, result._sources.registered_owner(candidate)


def swap_operator_evidence(candidate, donor):
    """Change one consumed component, retaining the receiver's issued lexical path."""
    frame, = candidate.frames
    original, *rest = frame.event.operators
    event = replace(frame.event, operators=(replace(original, evidence=donor), *rest))
    return replace(candidate, frames=(replace(frame, event=event),))


class EventEvidenceIsolationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = foundation_knowledge()

    def analyze(self, text, *, profile="A", snapshot=None):
        return pilot.analyze(text, knowledge=self.snapshot if snapshot is None else snapshot,
                             graph_profile=profile, external_vocabulary=False, conversation_foundation=True)

    def handoff(self, boundary, sources, offered, projection):
        origin = sources.origin
        if boundary == "planner":
            return planner.plan(origin.view, "SUPPORTED", offered, projection.frames, projection.acts,
                                projection.unknown, projection.relations, refined=True, graph_responses=True,
                                conversation_foundation=True, _selection=sources.select(offered))
        return pilot._result(origin.view, "SUPPORTED", candidates=offered, frames=projection.frames,
                             acts=projection.acts, unknown=projection.unknown, relations=projection.relations,
                             selected_indices=tuple(range(len(offered))), refined_plan=True,
                             graph_responses=True, conversation_foundation=True, sources=sources)

    def assert_publication(self, plan, trace, owner, render, strategy):
        frame, = owner.candidate.frames
        self.assertEqual(plan.strategy, strategy)
        self.assertIsNotNone(plan.publication_decision)
        self.assertEqual(plan.publication_decision.result.status, "ACCEPTED")
        grant = plan.publication_decision.result.witness
        self.assertIsInstance(grant, PublicationGrant)
        self.assertIs(grant.owner, owner)
        self.assertIs(grant.origin, owner.origin)
        self.assertIs(grant.frame, frame)
        self.assertTrue(candidate_is_admitted(owner))
        self.assertIs(owner_invocation(owner).snapshot, self.snapshot)
        self.assertEqual(trace[0][0], "grant")
        self.assertIs(trace[0][1], grant)
        renders = trace[1:]
        self.assertTrue(renders)
        if render != "nominal_label":
            self.assertEqual(len(renders), 1)
        for name, argument in renders:
            self.assertEqual(name, render)
            self.assertIs(argument, grant.frame)

    def assert_no_publication(self, plan, trace, *, projection=None):
        decision = plan.publication_decision
        accepted = decision is not None and decision.result.status == "ACCEPTED"
        self.assertEqual((accepted, [name for name, _ in trace], projection),
                         (False, [], ((), 0) if projection is not None else None))

    def assert_index(self, result, offered, index, valid):
        self.assertEqual(result.selected_indices, (index,))
        self.assertEqual(tuple(map(id, result.candidates)), tuple(map(id, offered)))
        self.assertIs(result.candidates[index], valid)
        self.assertIs(result.frames[0], valid.frames[0])

    def test_eel_01_exact_event_evidence_keeps_publication(self):
        with observe_rendering() as trace:
            result = self.analyze(EVENT)
        candidate, owner = selected(result)
        for operator in candidate.frames[0].event.operators:
            self.assertTrue(any(operator.evidence is edge.evidence for edge in candidate.lexical_path))
        with self.subTest(boundary="public"):
            self.assert_publication(result.plan, trace, owner, "composed_event_clause", "ACKNOWLEDGE_EVENT")
        sources = AnalysisSources.capture(owner.origin, (candidate,))
        with self.subTest(boundary="capture"):
            self.assertEqual(sources.select((candidate,)).admitted_owners(result.view), (owner,))
        for boundary in ("planner", "result"):
            with self.subTest(boundary=boundary), observe_rendering() as trace:
                observed = self.handoff(boundary, sources, (candidate,), candidate)
                if boundary == "result":
                    self.assert_index(observed, (candidate,), 0, candidate)
                    observed = observed.plan
                self.assert_publication(observed, trace, owner, "composed_event_clause", "ACKNOWLEDGE_EVENT")

    def test_eel_02_equal_foreign_event_evidence_cannot_publish(self):
        runs = tuple(selected(self.analyze(EVENT)) for _ in range(2))
        parse = pilot.parse
        for order, (local, owner), (donor, other) in (("A/B", *runs), ("B/A", *reversed(runs))):
            local_evidence = local.frames[0].event.operators[0].evidence
            foreign_evidence = donor.frames[0].event.operators[0].evidence
            self.assertIsNot(owner.origin, other.origin)
            self.assertEqual(owner.origin.view, other.origin.view)
            self.assertIs(owner_invocation(owner).snapshot, owner_invocation(other).snapshot)
            self.assertEqual(foreign_evidence, local_evidence)
            self.assertIsNot(foreign_evidence, local_evidence)
            foreign = swap_operator_evidence(local, foreign_evidence)
            self.assertIsNone(candidate_structure_issue(foreign, owner.origin.view))
            sources = AnalysisSources.capture(owner.origin, (foreign,))
            with self.subTest(order=order, boundary="capture"):
                self.assertEqual(len(sources.select((foreign,)).admitted_owners(owner.origin.view)), 0)
            for boundary in ("planner", "result"):
                with self.subTest(order=order, boundary=boundary), observe_rendering() as trace:
                    observed = self.handoff(boundary, sources, (foreign,), foreign)
                    if boundary == "result":
                        self.assert_no_publication(observed.plan, trace,
                                                   projection=(observed.selected_indices, len(observed.frames)))
                    else:
                        self.assert_no_publication(observed, trace)

            injected = []

            def offer(*args, **kwargs):
                readings = []
                for item in parse(*args, **kwargs):
                    if item.frames == local.frames:
                        injected.append(item)
                        item = swap_operator_evidence(item, foreign_evidence)
                    readings.append(item)
                return tuple(readings)

            with self.subTest(order=order, boundary="public"), observe_rendering() as trace:
                with patch.object(pilot, "parse", offer):
                    result = self.analyze(EVENT)
                self.assertTrue(injected)
                self.assert_no_publication(result.plan, trace, projection=(result.selected_indices, len(result.frames)))

    def test_evp_01_unbound_event_preview_does_not_call_realizer(self):
        candidate, owner = selected(self.analyze(EVENT))
        for label, offered in (("frame-only", ()), ("diagnostic-candidate", (candidate,))):
            with self.subTest(preview=label), observe_rendering() as trace:
                plan = planner.plan(view(owner.origin.view.raw), "SUPPORTED", offered, candidate.frames,
                                    candidate.acts, (), refined=True, conversation_foundation=True)
                self.assert_no_publication(plan, trace)

    def test_eel_03_component_lineage_and_exact_analysis(self):
        local, owner = selected(self.analyze("ผมอ่านหนังสือเร็วมาก"))
        donor, _ = selected(self.analyze("ผมอ่านหนังสือเร็วมาก"))
        frame, = local.frames
        other, = donor.frames
        primary, *rest = frame.evidence
        modifier, *modifiers = frame.event.modifiers
        self.assertEqual(primary, other.evidence[0])
        self.assertIsNot(primary, other.evidence[0])
        self.assertEqual(modifier.evidence, other.event.modifiers[0].evidence)
        self.assertIsNot(modifier.evidence, other.event.modifiers[0].evidence)

        for case, evidence, modifier_evidence in (
            ("foreign-frame", other.evidence[0], modifier.evidence),
            ("foreign-modifier", primary, other.event.modifiers[0].evidence),
            ("missing-modifier-evidence", primary, None),
        ):
            event = replace(frame.event, modifiers=(replace(modifier, evidence=modifier_evidence), *modifiers))
            changed = replace(local, frames=(replace(frame, evidence=(evidence, *rest), event=event),))
            with self.subTest(case=case), observe_rendering() as trace:
                sources = AnalysisSources.capture(owner.origin, (changed,))
                outcome = self.handoff("planner", sources, (changed,), changed)
                self.assert_no_publication(outcome, trace)
                self.assertEqual(sources.select((changed,)).admitted_owners(owner.origin.view), ())

        with self.subTest(case="same-view-snapshot-and-turn-but-new-analysis"), observe_rendering() as trace:
            new_origin = begin_analysis(owner.origin.view, owner.origin.turn, self.snapshot)
            self.assertIsNot(new_origin, owner.origin)
            sources = AnalysisSources.capture(new_origin, (local,))
            outcome = self.handoff("planner", sources, (local,), local)
            self.assert_no_publication(outcome, trace)
            self.assertEqual(sources.select((local,)).admitted_owners(new_origin.view), ())

    def test_evp_02_typed_assessment_preview_is_separate_from_publication(self):
        candidate, owner = selected(self.analyze(ASSESSMENT))
        neutral = view("x" * len(owner.origin.view.nfc))
        with observe_rendering() as trace:
            plan = planner.plan(neutral, "SUPPORTED", (), candidate.frames, candidate.acts, (),
                                conversation_foundation=True)
        self.assertEqual(plan.strategy, "ACKNOWLEDGE_SCOPED")
        self.assertEqual([call for call, _ in trace], ["assessment_preview"])
        self.assertIs(trace[0][1], candidate.frames[0])
        self.assertIsNone(plan.publication_decision)

    def test_cis_01_invalid_event_cannot_poison_valid_assessment(self):
        valid, owner = selected(self.analyze(ASSESSMENT))
        donor, _ = selected(self.analyze(EVENT))
        broken_act = replace(donor.acts[0], span=(0, 0))
        invalid = replace(donor, acts=(broken_act,))
        self.assertEqual(candidate_structure_issue(invalid, owner.origin.view), "INVALID_ACT_SPAN")
        for order, offered, valid_index in (("A/B", (valid, invalid), 0), ("B/A", (invalid, valid), 1),
                                            ("B-only", (invalid,), None)):
            sources = AnalysisSources.capture(owner.origin, offered)
            expected = (owner,) if valid_index is not None else ()
            with self.subTest(order=order, boundary="capture"):
                self.assertEqual(sources.select(offered).admitted_owners(owner.origin.view), expected)
                self.assertIsNone(sources.registered_owner(invalid))
            projection = valid if expected else invalid
            for boundary in ("planner", "result"):
                with self.subTest(order=order, boundary=boundary), observe_rendering() as trace:
                    outcome = self.handoff(boundary, sources, offered, projection)
                    if boundary == "result":
                        if expected:
                            decision = outcome.plan.publication_decision
                            self.assertEqual((outcome.selected_indices, decision.result.status if decision else None,
                                              [name for name, _ in trace]),
                                             ((valid_index,), "ACCEPTED", ["grant", "assessment_clause"]),
                                             outcome.issues)
                            self.assert_index(outcome, offered, valid_index, valid)
                        else:
                            self.assertEqual(outcome.selected_indices, ())
                            self.assertIn("INVALID_ACT_SPAN", outcome.issues)
                        outcome = outcome.plan
                    if expected:
                        self.assert_publication(outcome, trace, owner, "assessment_clause", "ACKNOWLEDGE_SCOPED")
                    else:
                        self.assert_no_publication(outcome, trace)

            parse = pilot.parse
            injected = []
            decisions = []
            register = pilot._registered_reading

            def offer(*args, **kwargs):
                readings = []
                for item in parse(*args, **kwargs):
                    if not any(frame.assessment is not None for frame in item.frames):
                        readings.append(item)
                        continue
                    broken = replace(invalid, lexical_path=args[0])
                    injected.append((item, broken))
                    if valid_index == 0:
                        readings.extend((item, broken))
                    elif valid_index == 1:
                        readings.extend((broken, item))
                    else:
                        readings.append(broken)
                return tuple(readings)

            def observe_registration(origin, candidate, path, reasons):
                admitted = register(origin, candidate, path, reasons)
                if any(candidate is broken for _, broken in injected):
                    decisions.append((admitted is None, "INVALID_ACT_SPAN" in reasons))
                return admitted

            with self.subTest(order=order, boundary="public"), observe_rendering() as trace:
                with (patch.object(pilot, "parse", offer),
                      patch.object(pilot, "_registered_reading", observe_registration)):
                    result = self.analyze(ASSESSMENT)
                self.assertTrue(injected)
                self.assertEqual(decisions, [(True, True)] * len(injected))
                if expected:
                    candidate, public_owner = selected(result)
                    self.assert_index(result, result.candidates, 0, candidate)
                    self.assertTrue(any(candidate.frames[0] is item.frames[0] for item, _ in injected))
                    self.assert_publication(result.plan, trace, public_owner, "assessment_clause", "ACKNOWLEDGE_SCOPED")
                else:
                    self.assertEqual((result.selected_indices, result.frames), ((), ()))
                    self.assert_no_publication(result.plan, trace)

    def test_gba_01_native_graph_proof_and_snapshot_control(self):
        with observe_rendering() as trace:
            result = self.analyze(GRAPH_EVENT, profile="E")
        candidate, owner = selected(result)
        self.assertTrue(candidate.graph_inferences)
        with self.subTest(case="same-owner-graph-event"):
            self.assert_publication(result.plan, trace, owner, "nominal_label", "ACKNOWLEDGE_EVENT")
        other_snapshot = flexible_knowledge()
        self.assertIsNot(other_snapshot, self.snapshot)
        other, other_owner = selected(self.analyze(GRAPH_EVENT, profile="E", snapshot=other_snapshot))
        self.assertTrue(other.graph_inferences)
        self.assertIs(owner_invocation(other_owner).snapshot, other_snapshot)
        for order, local, binding, wrong_snapshot in (("A/B", candidate, owner, other_snapshot),
                                                       ("B/A", other, other_owner, self.snapshot)):
            with self.subTest(case="snapshot-mismatch", order=order), observe_rendering() as trace:
                origin = begin_analysis(binding.origin.view, binding.origin.turn, wrong_snapshot)
                sources = AnalysisSources.capture(origin, (local,))
                self.assertEqual(sources.select((local,)).admitted_owners(origin.view), ())
                self.assert_no_publication(self.handoff("planner", sources, (local,), local), trace)

        mixed = replace(candidate, graph_inferences=(*candidate.graph_inferences, *other.graph_inferences))
        for order, offered, index in (("A/B", (candidate, mixed), 0), ("B/A", (mixed, candidate), 1)):
            with self.subTest(case="own-and-foreign-graph-event", order=order), observe_rendering() as trace:
                sources = AnalysisSources.capture(owner.origin, offered)
                self.assertEqual(sources.select(offered).admitted_owners(result.view), (owner,))
                response = self.handoff("result", sources, offered, candidate)
                self.assert_index(response, offered, index, candidate)
                self.assert_publication(response.plan, trace, owner, "nominal_label", "ACKNOWLEDGE_EVENT")

    def test_gba_02_assessment_rejects_foreign_and_mixed_graph_claims(self):
        valid, owner = selected(self.analyze("หนังสือไม่ดี"))
        first, _ = selected(self.analyze(GRAPH_EVENT, profile="E"))
        second, _ = selected(self.analyze(GRAPH_EVENT, profile="E"))
        proof_a, = first.graph_inferences
        proof_b, = second.graph_inferences
        self.assertEqual(proof_a, proof_b)
        self.assertIsNot(proof_a, proof_b)
        for case, claims in (("foreign", (proof_a,)), ("mixed", (proof_a, proof_b))):
            invalid = replace(valid, graph_inferences=claims)
            for order, offered, index in (("A/B", (valid, invalid), 0), ("B/A", (invalid, valid), 1)):
                with self.subTest(case=case, order=order), observe_rendering() as trace:
                    reasons = set()
                    self.assertIsNone(pilot._registered_reading(owner.origin, invalid, invalid.lexical_path, reasons))
                    self.assertEqual(reasons, {"FOREIGN_GRAPH_PROOF"})
                    sources = AnalysisSources.capture(owner.origin, offered)
                    self.assertEqual(sources.select(offered).admitted_owners(owner.origin.view), (owner,))
                    result = self.handoff("result", sources, offered, valid)
                    self.assert_index(result, offered, index, valid)
                    self.assert_publication(result.plan, trace, owner, "assessment_clause", "ACKNOWLEDGE_SCOPED")

    def test_gba_03_native_graph_backed_assessment_requires_native_fixture(self):
        graph_clause = "เขาได้รถยนต์มาสองคัน"
        for order, text in (("A/B", f"{ASSESSMENT}. {graph_clause}"), ("B/A", f"{graph_clause}. {ASSESSMENT}")):
            with self.subTest(order=order):
                result = self.analyze(text, profile="E")
                record = next((c for c in result.candidates if c.graph_inferences
                               and any(f.assessment is not None for f in c.frames)), None)
                if record is None:
                    self.skipTest("NOT_TESTED: public analysis produced no native graph-backed Assessment")
                owner = result._sources.registered_owner(record)
                self.assertTrue(candidate_is_admitted(owner))

