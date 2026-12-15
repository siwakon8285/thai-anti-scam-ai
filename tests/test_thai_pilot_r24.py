"""Public R24 composition oracles fixed before changing runtime."""

import unittest

from experiments.thai_pilot import Budget, analyze

from tests._pilot_provenance_fixtures import plan_owned


class CompositionR24Tests(unittest.TestCase):
    def test_motion_destination_and_origin(self):
        for text, concept, obj, aspect in (
            ("ฉันไปตลาดมา", "DESTINATION", "ตลาด", "PRIOR"),
            ("เมื่อวานผมมาจากสถานีแล้ว", "ORIGIN", "สถานี", "COMPLETED"),
            ("เขาไปห้องสมุดมา", "DESTINATION", "ห้องสมุด", "PRIOR"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertEqual((frame.predicate, frame.concept, frame.object, frame.aspect),
                                 ("MOVE", concept, obj, aspect))
                self.assertIn(obj, result.plan.text)
                self.assertIn("มา" if aspect == "PRIOR" else "แล้ว", result.plan.text)

    def test_boundary_recomposition_across_families(self):
        for text, predicate, concept in (
            ("ฉันไปตลาดมาเหนื่อยมาก", "MOVE", "TIREDNESS"),
            ("เขาไปอ่านหนังสือมาสนุก", "DO_ACTIVITY", "ENJOYMENT"),
            ("วันนี้ผมไปทำงานมาเหนื่อยมาก", "DO_ACTIVITY", "TIREDNESS"),
            ("ผมได้ขนมมา5ชิ้นดีใจมาก", "ACQUIRE", "JOY"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                first, second = result.frames
                self.assertEqual((first.predicate, second.concept, second.actor), (predicate, concept, None))
                self.assertEqual([(r.kind, r.source, r.target) for r in result.relations], [("ELABORATION", 0, 1)])
                self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_ELABORATION")
                self.assertFalse(result.spelling)
        self.assertTrue(any(s.stage == "COMPOSITION" and s.readings for s in analyze("ฉันไปตลาดมาเหนื่อยมาก").recovery))

    def test_mixed_chain_and_question_strategy(self):
        result = analyze("ฉันไปตลาดมาเหนื่อยมาก แต่เขามีสมุด 2 เล่ม")
        self.assertEqual(result.status, "SUPPORTED")
        self.assertEqual([f.predicate for f in result.frames], ["MOVE", "FEEL", "POSSESS"])
        self.assertEqual([r.kind for r in result.relations], ["ELABORATION", "CONTRAST"])
        for evidence in ("ไปตลาดมา", "เหนื่อยมาก", "แต่", "สมุด 2 เล่ม"):
            self.assertIn(evidence, result.plan.text)
        question = analyze("ผมมีสมุด 2 เล่ม และคุณทำอะไรได้")
        self.assertEqual(question.plan.strategy, "ACKNOWLEDGE_AND_RESPOND")
        for evidence in ("สมุด 2 เล่ม", "ภาษาไทย"):
            self.assertIn(evidence, question.plan.text)

    def test_purpose_controls_actor_without_asserting_outcome(self):
        for text, parent, child in (
            ("ฉันไปห้องสมุดเพื่ออ่านหนังสือ", "MOVE", "READ"),
            ("เขามาจากบ้านเพื่อทำงาน", "MOVE", "WORK"),
        ):
            result = analyze(text)
            self.assertEqual(result.status, "SUPPORTED", text)
            motion, goal = result.frames
            relation, = result.relations
            self.assertEqual((motion.predicate, goal.concept, goal.actor), (parent, child, motion.actor))
            self.assertEqual((goal.scope, goal.modality, relation.kind, relation.qualifier),
                             ("PURPOSE", "INTENDED", "PURPOSE", "SHARED_ACTOR"))
            self.assertIn("เพื่อ", result.plan.text)
        for text in ("ฉันไม่ได้ไปตลาดเพื่ออ่านหนังสือ", "ฉันไปตลาดเพื่อเขาอ่านหนังสือ"):
            self.assertFalse(any(f.scope == "PURPOSE" for f in analyze(text).frames), text)

    def test_partial_role_and_scope(self):
        result = analyze("ผมไปห้างมาสนุกมาก")
        self.assertEqual(result.status, "PARTIAL")
        choice, = result.selected_indices
        ref, = result.candidates[choice].references
        self.assertEqual((ref.role, ref.status), ("DESTINATION", "UNRESOLVED"))
        self.assertEqual((ref.evidence[0].raw_span[0], ref.evidence[-1].raw_span[1]), (4, 8))
        self.assertIsNone(ref.lexical_class)
        self.assertFalse(any(edit.decision == "ACCEPTED" for edit in result.spelling))
        mixed = analyze("ผมไปห้างมาสนุกมาก แต่เขาเหนื่อยมาก")
        self.assertEqual(mixed.status, "PARTIAL")
        self.assertEqual([(f.concept, f.scope) for f in mixed.frames],
                         [("ENJOYMENT", "UNRESOLVED"), ("TIREDNESS", "DIRECT")])
        self.assertIn("เหนื่อยมาก", mixed.plan.text)
        for text in ("ถ้าผมไปห้างมาสนุกมาก", "เขาพูดว่า“ผมไปห้างมาสนุกมาก”",
                     "ผมไม่ได้ไปห้างมาสนุกมาก", "ผมไปห้างมาสนุกมากไหม"):
            self.assertFalse(any(f.scope == "UNRESOLVED" for f in analyze(text).frames), text)
        limit = analyze("ฉันไปตลาดมาเหนื่อยมาก", budget=Budget(max_composition_steps=1))
        self.assertEqual(limit.status, "ABSTAIN")
        self.assertFalse(limit.frames)

    def test_independent_planner_uses_frames_not_input_words(self):
        analysis = analyze("ฉันมีสมุด 3 เล่ม แต่เขาไม่เหนื่อยมาก")
        response = plan_owned(analysis)
        for fragment in ("คุณมีสมุด 3 เล่ม", "แต่", "คนที่พูดถึง", "ไม่เหนื่อยมาก"):
            self.assertIn(fragment, response.text)

    def test_resource_only_place_and_activity_transfer(self):
        from io import StringIO

        from experiments.thai_pilot.knowledge import build_knowledge, read_resource
        from experiments.thai_pilot.knowledge_r17 import response_knowledge

        data = StringIO("""{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.r24"}
{"type":"source","id":"R24_FIXTURE","version":"1","license":"Project-authored","origin":"Synthetic place and activity fixture","review":"SYNTHETIC"}
{"type":"lexeme","id":"fixture.pavilion","canonical":"ศาลาอ่านหนังสือ","kind":"NOUN","source":"R24_FIXTURE"}
{"type":"sense","id":"fixture.pavilion.sense","lexeme":"fixture.pavilion","status":"GROUNDED","concept":"ศาลาอ่านหนังสือ"}
{"type":"form","surface":"ศาลาอ่านหนังสือ","sense":"fixture.pavilion.sense","register":"UNMARKED"}
{"type":"relation","concept":"ศาลาอ่านหนังสือ","relation":"IS_A","target":"สถานที่"}
{"type":"lexeme","id":"fixture.study","canonical":"ร่ำเรียน","kind":"VERB","source":"R24_FIXTURE"}
{"type":"sense","id":"fixture.study.sense","lexeme":"fixture.study","status":"GROUNDED","concept":"LEARN"}
{"type":"form","surface":"ร่ำเรียน","sense":"fixture.study.sense","register":"UNMARKED"}
""")
        base = response_knowledge()
        extended = build_knowledge(read_resource(data), base=base)

        def run(text, knowledge):
            return analyze(text, knowledge=knowledge, conversation_foundation=True)

        for text, pred, relation, content in (
            ("ฉันไปศาลาอ่านหนังสือมา", "MOVE", None, "ศาลาอ่านหนังสือ"),
            ("ผมไปศาลาอ่านหนังสือมาสนุกมาก", "MOVE", "ELABORATION", "สนุกมาก"),
            ("เขาไปร่ำเรียนมาเหนื่อยมาก", "DO_ACTIVITY", "ELABORATION", "เรียน"),
            ("เขาไปศาลาอ่านหนังสือเพื่อร่ำเรียน", "MOVE", "PURPOSE", "เพื่อเรียน"),
        ):
            with self.subTest(text=text):
                old, new = (run(text, snapshot) for snapshot in (base, extended))
                self.assertNotEqual(old.status, "SUPPORTED")
                self.assertEqual(new.status, "SUPPORTED")
                self.assertEqual(new.frames[0].predicate, pred)
                self.assertEqual([edge.kind for edge in new.relations], [relation] if relation else [])
                self.assertIn(content, new.plan.text)
                self.assertFalse(new.spelling)
        ambiguous = run("แกไปศาลาอ่านหนังสือมา", extended)
        self.assertEqual(ambiguous.status, "AMBIGUOUS")
        self.assertEqual({ambiguous.candidates[i].frames[0].actor for i in ambiguous.selected_indices},
                         {"ADDRESSEE", "THIRD_PARTY"})
        self.assertEqual(run("ฉันมีศาลาอ่านหนังสือ 2 เล่ม", extended).status, "UNSUPPORTED")

    def test_typed_unresolved_role_has_no_write_authority(self):
        from io import StringIO

        from experiments.thai_pilot.experimental_context import new_session, step

        state = new_session("r24-no-write")
        sink = StringIO()
        for text in ("ฉันไปสมุดมาสนุกมาก", "ผมไปห้างมาสนุกมาก แต่เขามีสมุด 2 เล่ม",
                     "ฉันไปห้องสมุดเพื่ออ่านหนังสือ"):
            result = step(state, text, write=sink.write, flush=sink.flush)
            self.assertEqual(result.publication, "PUBLISHED")
            self.assertIs(result.state.memory, state.memory)
            self.assertIsNone(result.memory_proposal)
            self.assertIn(result.text, sink.getvalue())
            state = result.state
        analysis = analyze("ฉันไปสมุดมาสนุกมาก")
        self.assertEqual(analysis.status, "PARTIAL")
        ref, = analysis.candidates[analysis.selected_indices[0]].references
        self.assertEqual((ref.lexical_class, ref.role), ("NOUN", "DESTINATION"))
        self.assertFalse(any(frame.predicate == "MOVE" for frame in analysis.frames))
        goal_chain = analyze("ผมไปตลาดเพื่ออ่านหนังสือแล้วเหนื่อยมาก")
        self.assertFalse(any(rel.kind == "PURPOSE" for rel in goal_chain.relations))
