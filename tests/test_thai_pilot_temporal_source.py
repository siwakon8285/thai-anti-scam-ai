"""Producer-backed contracts for Thai Pilot temporal transfer."""

from dataclasses import replace
from io import StringIO
import unittest
from unittest.mock import patch

from experiments import thai_pilot
from experiments.thai_pilot import Budget, analyze, planner
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.knowledge import _build_snapshot, read_resource
from experiments.thai_pilot.knowledge_r15 import attach_project_graph
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.source_binding import AnalysisSources, CandidateOwner, admit_candidate


class TemporalSourceTests(unittest.TestCase):
    def selected(self, result):
        selected = tuple(result.candidates[index] for index in result.selected_indices)
        selection = result._sources.select(selected)
        owner, = selection.admitted_owners(result.view)
        self.assertIs(owner.candidate, selected[0])
        self.assertIs(owner.origin.view, result.view)
        decision = result.plan.publication_decision
        self.assertEqual(decision.result.status, "ACCEPTED")
        witness = decision.result.witness
        grants = witness if isinstance(witness, tuple) else (witness,)
        for grant, frame in zip(grants, result.frames, strict=True):
            self.assertIs(grant.frame, frame)
            self.assertIs(grant.owner, owner)
            self.assertIs(grant.origin, selection.origin)
        return owner, selection

    def attachment(self, result, owner, frame_index, slot, kind, value, lexical_kind, surface):
        frame = result.frames[frame_index]
        self.assertTrue(hasattr(frame, "temporal"), "typed temporal attachment is missing")
        piece = frame.temporal[slot]
        self.assertEqual((piece.kind, piece.value, piece.label), (kind, value, surface))
        edge, = (edge for edge in owner.candidate.lexical_path if edge.evidence is piece.evidence)
        self.assertEqual((edge.entry.kind, edge.surface), (lexical_kind, surface))
        self.assertTrue(any(piece.evidence is evidence for evidence in frame.evidence))
        self.assertIn(f"frames[{frame_index}].temporal[{slot}]", result.plan.basis)

    def test_reference_time_across_activities_affect_and_subject_order(self):
        for text, cue, value, detail in (
            ("เมื่อวานฉันไปวิ่งช้า", "เมื่อวาน", "PAST", "เมื่อวานคุณไปวิ่งช้า"),
            ("เขาเมื่อเช้าอ่านหนังสือ", "เมื่อเช้า", "PAST", "เมื่อเช้าคนที่พูดถึงอ่านหนังสือ"),
            ("เมื่อวานเขาเหนื่อยมาก", "เมื่อวาน", "PAST", "เมื่อวานคนที่พูดถึงเหนื่อยมาก"),
            ("พรุ่งนี้ฉันเริ่มเขียน", "พรุ่งนี้", "FUTURE", "พรุ่งนี้คุณจะเริ่มเขียน"),
            ("สัปดาห์หน้าเขาจะไม่เหนื่อย", "สัปดาห์หน้า", "FUTURE", "สัปดาห์หน้าคนที่พูดถึงจะไม่เหนื่อย"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                owner, _ = self.selected(result)
                self.assertIn(detail, result.plan.text)
                self.attachment(result, owner, 0, 0, "REFERENCE_TIME", value, "TIME", cue)
                self.assertIsNone(result.frames[0].aspect)

    def test_completion_transfers_across_verb_families_without_inventing_time_or_theme(self):
        for text, detail in (
            ("ฉันอ่านหนังสือแล้ว", "คุณอ่านหนังสือแล้ว"),
            ("เขาดื่มน้ำแล้ว", "คนที่พูดถึงดื่มน้ำแล้ว"),
            ("ฉันเขียนแล้ว", "คุณเขียนแล้ว"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                owner, _ = self.selected(result)
                frame, = result.frames
                self.assertEqual((frame.time, frame.aspect), (None, "COMPLETED"))
                self.assertEqual(result.plan.text, "เข้าใจครับ ที่เล่าคือ" + detail)
                self.attachment(result, owner, 0, 0, "EVENT_ASPECT", "COMPLETED", "ASPECT", "แล้ว")
                self.assertFalse(result.relations)

        result = analyze("เมื่อวานเขาอ่านหนังสือแล้ว")
        owner, _ = self.selected(result)
        self.assertIn("เมื่อวานคนที่พูดถึงอ่านหนังสือแล้ว", result.plan.text)
        self.attachment(result, owner, 0, 0, "REFERENCE_TIME", "PAST", "TIME", "เมื่อวาน")
        self.attachment(result, owner, 0, 1, "EVENT_ASPECT", "COMPLETED", "ASPECT", "แล้ว")

    def test_links_manner_duration_and_phase_are_distinct(self):
        result = analyze("เมื่อวานเขาเริ่มเขียนแล้วพรุ่งนี้ฉันหยุดอ่าน")
        owner, _ = self.selected(result)
        self.assertIn("เมื่อวานคนที่พูดถึงเริ่มเขียน แล้วพรุ่งนี้คุณจะหยุดอ่าน", result.plan.text)
        relation, = result.relations
        self.assertEqual((relation.kind, relation.source, relation.target), ("TEMPORAL", 0, 1))
        self.assertIs(relation, owner.candidate.relations[0])
        self.assertTrue(any(edge.entry.kind == "LINK" and edge.evidence is relation.evidence
                            for edge in owner.candidate.lexical_path))
        copied_relation = replace(relation, evidence=replace(relation.evidence))
        forged = replace(owner.candidate, relations=(copied_relation,))
        reason, validation = admit_candidate(CandidateOwner(owner.origin, forged))
        self.assertEqual(reason, "TEMPORAL_CLAIM_EVIDENCE_MISMATCH")
        self.assertIsNone(validation)
        self.assertIn("relations[0].evidence", result.plan.basis)
        for index, operator in enumerate(("START", "STOP")):
            frame = result.frames[index]
            phase, = frame.event.operators
            self.assertEqual((phase.kind, phase.value), ("PHASE", operator))
            self.assertIsNone(frame.aspect)
        result = analyze("ฉันทำงานช้าสองชั่วโมง")
        owner, _ = self.selected(result)
        frame, = result.frames
        self.assertFalse(frame.temporal)
        self.assertEqual([(m.kind, m.attachment) for m in frame.event.modifiers],
                         [("MANNER", "EVENT"), ("DURATION", "EVENT")])
        self.assertTrue(all(any(edge.evidence is m.evidence for edge in owner.candidate.lexical_path)
                            for m in frame.event.modifiers))
        self.assertIn("คุณทำงานช้าสองชั่วโมง", result.plan.text)

    def test_detached_planner_is_guarded_and_real_analysis_can_replay(self):
        for text in ("เมื่อวานฉันไปวิ่งช้า", "เมื่อวานเขาเหนื่อยมาก"):
            with self.subTest(text=text):
                result = analyze(text)
                owner, selection = self.selected(result)
                candidate = owner.candidate
                with patch.object(planner, "_plan_frame_response", wraps=planner._plan_frame_response) as render:
                    for frames, source, reason in (
                        (result.frames, None, "MISSING_SOURCE_SELECTION"),
                        ((replace(result.frames[0]),), selection, "UNAUTHORIZED_FRAME_PROJECTION"),
                    ):
                        denied = planner.plan(result.view, result.status, (candidate,), frames, result.acts, (),
                                              conversation_foundation=True, _selection=source)
                        self.assertEqual((denied.strategy, denied.publication_decision.result.reason),
                                         ("ABSTAIN", "REQUIRED_CHECK_DENIED"))
                        self.assertEqual(denied._assessments[0].reason, reason)
                    render.assert_not_called()
                reply = planner.plan(result.view, result.status, (candidate,), result.frames, result.acts, (),
                                     conversation_foundation=True, _selection=selection)
                self.assertEqual((reply.strategy, reply.text, reply.basis),
                                 (result.plan.strategy, result.plan.text, result.plan.basis))

    def test_temporal_claim_mismatch_cannot_obtain_candidate_admission(self):
        result = analyze("เมื่อวานเขาอ่านหนังสือแล้ว")
        owner, _ = self.selected(result)
        frame, = result.frames
        self.assertTrue(hasattr(frame, "temporal"), "typed temporal attachment is missing")
        time, aspect = frame.temporal
        for fault, changed in (
            ("projection", replace(frame, time="FUTURE")),
            ("copied cue", replace(frame, temporal=(replace(time, evidence=replace(time.evidence)), aspect))),
            ("cross-role cue", replace(frame, temporal=(replace(time, evidence=aspect.evidence), aspect))),
            ("stripped", replace(frame, time=None, aspect=None, temporal=())),
        ):
            with self.subTest(fault=fault):
                candidate = replace(owner.candidate, frames=(changed,))
                reason, validation = admit_candidate(CandidateOwner(owner.origin, candidate))
                self.assertEqual(reason, "TEMPORAL_CLAIM_EVIDENCE_MISMATCH")
                self.assertIsNone(validation)
                captured = AnalysisSources.capture(owner.origin, (candidate,))
                self.assertEqual(captured.search_rejections, (reason,))
                self.assertFalse(captured.select((candidate,)).admitted_owners(result.view))

    def test_unmarked_activity_cannot_be_recaptured_with_time_or_aspect(self):
        result = analyze("เขาอ่านหนังสือ")
        owner, _ = self.selected(result)
        frame, = result.frames
        for changes in ({"time": "FUTURE"}, {"aspect": "COMPLETED"}, {"aspect": "ONGOING"},
                        {"aspect": "CONTINUING"}, {"aspect": "PRIOR"}, {"aspect": "NOT_YET"}):
            with self.subTest(changes=changes):
                candidate = replace(owner.candidate, frames=(replace(frame, **changes),))
                reason, validation = admit_candidate(CandidateOwner(owner.origin, candidate))
                self.assertEqual(reason, "TEMPORAL_CLAIM_EVIDENCE_MISSING")
                self.assertIsNone(validation)

    def test_temporal_sequence_requires_the_complete_projection_in_owner_order(self):
        result = analyze("เมื่อวานเขาเริ่มเขียนแล้วพรุ่งนี้ฉันหยุดอ่าน")
        owner, selection = self.selected(result)
        with patch.object(planner, "_plan_frame_response", wraps=planner._plan_frame_response) as render:
            for fault, frames, acts, relations in (
                ("swapped acts", result.frames, result.acts[::-1], result.relations),
                ("swapped frames", result.frames[::-1], result.acts, result.relations),
                ("one endpoint", result.frames[1:], result.acts[1:], ()),
                ("missing frames", (), result.acts, result.relations),
            ):
                with self.subTest(fault=fault):
                    reply = planner.plan(result.view, result.status, (owner.candidate,),
                                         frames, acts, (), relations, _selection=selection)
                    self.assertEqual(reply.strategy, "ABSTAIN")
                    self.assertEqual(reply._assessments[0].reason, "UNAUTHORIZED_FRAME_PROJECTION")
                    self.assertEqual(reply.publication_decision.result.status, "REJECTED")
            render.assert_not_called()

    def test_competing_temporal_readings_cannot_be_published_as_supported(self):
        with patch.object(thai_pilot, "plan", wraps=planner.plan) as plan_call:
            result = analyze("เมื่อวานฉันเริ่มอ่านช้า")
        self.assertEqual((result.status, result.plan.strategy), ("AMBIGUOUS", "CLARIFY_EVENT"))
        selection = plan_call.call_args.kwargs["_selection"]
        owners = selection.admitted_owners(result.view)
        self.assertEqual(len(owners), 2)
        for owner in owners:
            candidate = owner.candidate
            with self.subTest(attachment=candidate.frames[0].event.modifiers[0].attachment):
                reply = planner.plan(result.view, "SUPPORTED", result.candidates, candidate.frames,
                                     candidate.acts, (), candidate.relations, _selection=selection)
                self.assertEqual(reply.strategy, "ABSTAIN")
                self.assertEqual(reply.publication_decision.result.status, "REJECTED")

    def test_causal_report_cites_the_completed_effect_as_well_as_its_reference_time(self):
        result = analyze("เมื่อวานเขาอ่านหนังสือแล้วเพราะเขาเหนื่อย")
        owner, _ = self.selected(result)
        self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_CAUSE")
        self.assertIn("เมื่อวานคนที่พูดถึงอ่านหนังสือแล้ว", result.plan.text)
        self.attachment(result, owner, 0, 0, "REFERENCE_TIME", "PAST", "TIME", "เมื่อวาน")
        self.attachment(result, owner, 0, 1, "EVENT_ASPECT", "COMPLETED", "ASPECT", "แล้ว")

    def test_ambiguity_and_missing_evidence_controls(self):
        for text in ("เมื่อวานฉันเริ่มอ่านช้า", "ฉันหยุดวิ่งสองชั่วโมง"):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual((result.status, result.plan.strategy), ("AMBIGUOUS", "CLARIFY_EVENT"))
                self.assertFalse(result.frames)
                self.assertIsNone(result.plan.publication_decision)
                leaders = tuple(result.candidates[index] for index in result.selected_indices)
                source = result._sources.select(leaders)
                self.assertEqual(len(source.admitted_owners(result.view)), 2)
                self.assertEqual({item.frames[0].event.modifiers[0].attachment for item in leaders},
                                 {"EVENT", "PHASE"})
        quoted = analyze("เขาพูดว่า“เมื่อวานเขาเหนื่อยมาก”")
        self.assertEqual(quoted.frames[1].scope, "QUOTED")
        self.assertNotIn("คนที่พูดถึงเหนื่อยมาก", quoted.plan.text)
        exhausted = analyze("เมื่อวานเขาอ่านหนังสือ", budget=Budget(max_edges=1))
        self.assertEqual((exhausted.status, exhausted.frames), ("ABSTAIN", ()))

    def test_existing_mixed_report_keeps_assessment_proof_and_temporal_frame(self):
        text = "เขาดีแต่เมื่อวานฉันอ่านหนังสือแล้ว"
        with (patch.object(thai_pilot, "plan", wraps=planner.plan) as plan_call,
              patch.object(planner, "_assessment_grant", wraps=planner._assessment_grant) as grant_call,
              patch.object(planner, "_reported_clause", wraps=planner._reported_clause) as render_call):
            result = analyze(text, compose_connectives=True)
        selection = plan_call.call_args.kwargs["_selection"]
        owner, = selection.admitted_owners(result.view)
        assessment, event = owner.candidate.frames
        admission, = result.plan._assessments
        self.assertIs(grant_call.call_args.args[2], admission)
        self.assertIs(admission.proof.owner, owner)
        self.assertIs(admission.proof.frame, assessment)
        self.assertIs(render_call.call_args.args[1], event)
        self.assertIs(result.plan.publication_decision.result.witness[1].frame, event)
        self.assertEqual([(cue.kind, cue.value) for cue in event.temporal],
                         [("REFERENCE_TIME", "PAST"), ("EVENT_ASPECT", "COMPLETED")])
        self.assertIn("assessment.evidence_refs.quality", result.plan.basis)
        self.assertIn("เมื่อวานคุณอ่านหนังสือแล้ว", result.plan.text)

    def test_public_conversation_publishes_completed_report_without_memory_write(self):
        session = new_session("phase2-temporal")
        sink = StringIO()
        turn = step(session, "เขาดื่มน้ำแล้ว", write=sink.write, flush=sink.flush)
        self.assertEqual((turn.publication, sink.getvalue(), turn.text),
                         ("PUBLISHED", "เข้าใจครับ ที่เล่าคือคนที่พูดถึงดื่มน้ำแล้ว",
                          "เข้าใจครับ ที่เล่าคือคนที่พูดถึงดื่มน้ำแล้ว"))
        self.assertIsNone(turn.memory_proposal)
        self.assertIs(turn.state.memory, session.memory)

    def test_time_realizer_admits_resource_only_cue_without_a_text_allowlist(self):
        resource = read_resource(StringIO("""{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.temporal"}
{"type":"source","id":"TEMPORAL_TEST","version":"1","license":"Project-authored","origin":"Synthetic test time cue","review":"SYNTHETIC"}
{"type":"lexeme","id":"temporal.past","canonical":"วันก่อนโน้น","kind":"TIME","source":"TEMPORAL_TEST"}
{"type":"sense","id":"temporal.past.sense","lexeme":"temporal.past","status":"GROUNDED","concept":"PAST"}
{"type":"form","surface":"วันก่อนโน้น","sense":"temporal.past.sense","register":"UNMARKED"}
"""))
        base = foundation_knowledge()
        extended = attach_project_graph(_build_snapshot((*base.resources, resource), None))
        text = "วันก่อนโน้นเขาอ่านหนังสือ"
        before = analyze(text, knowledge=base, conversation_foundation=True)
        self.assertNotEqual(before.status, "SUPPORTED")
        after = analyze(text, knowledge=extended, conversation_foundation=True)
        owner, _ = self.selected(after)
        self.assertIn("วันก่อนโน้นคนที่พูดถึงอ่านหนังสือ", after.plan.text)
        self.attachment(after, owner, 0, 0, "REFERENCE_TIME", "PAST", "TIME", "วันก่อนโน้น")
        self.assertEqual(before, analyze(text, knowledge=base, conversation_foundation=True))
