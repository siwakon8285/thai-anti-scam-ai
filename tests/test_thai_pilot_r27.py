"""Frozen public oracles for semantic sufficiency."""

import unittest

from experiments.thai_pilot import Budget, analyze

from ._pilot_provenance_fixtures import owned_projection, plan_owned


class SufficiencyR27Tests(unittest.TestCase):
    def test_optional_unknown_does_not_block_independent_goal(self):
        for text, strategy, fragment in (
            ("ผมไปร้านกาแฟมา. วันนี้เหนื่อยมาก", "ACKNOWLEDGE_AFFECT", "เหนื่อย"),
            ("ผมไปร้านกาแฟมา. คุณทำอะไรได้", "CAPABILITY_LIMIT", "ภาษาไทย"),
            ("ผมไปร้านกาแฟมา. คุณครับ", "ACKNOWLEDGE_ATTENTION", "ช่วย"),
            ("คุณทำอะไรได้. ผมไปร้านกาแฟมา", "CAPABILITY_LIMIT", "ภาษาไทย"),
            ("ฉันมาจากร้านหนังสือแล้ว. ฉันมีสมุดใหม่ 2 เล่ม", "ACKNOWLEDGE_QUANTITY", "สมุดใหม่ 2 เล่ม"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual((result.status, result.plan.strategy), ("PARTIAL", strategy))
                self.assertIn(fragment, result.plan.text)
                self.assertNotIn("ที่ไหน", result.plan.text)
                self.assertEqual([relation.qualifier for relation in result.relations], ["INDEPENDENT"])
                self.assertEqual(result.sufficiency.unresolved, "OPTIONAL")
                self.assertEqual(result.sufficiency.intent_resolution, "RESOLVED")
                self.assertEqual(result.sufficiency.response, "SUFFICIENT")
                self.assertFalse(any(frame.predicate == "MOVE" for frame in result.frames))

    def test_required_topic_differs_from_unavailable_answer(self):
        for text in ("ช่วยแนะนำเครื่องกรองฝุ่นหน่อย", "ช่วยแนะนำคู่มือดาราศาสตร์หน่อย"):
            result = analyze(text)
            self.assertEqual((result.status, result.plan.strategy), ("PARTIAL", "ASK_ADVICE_TOPIC"))
            self.assertEqual(result.sufficiency.unresolved, "REQUIRED")
            self.assertEqual(result.sufficiency.intent_resolution, "RESOLVED")
            self.assertEqual(result.plan.answer_availability, "NEEDS_TOPIC")
        result = analyze("ช่วยแนะนำหนังสือหน่อย")
        self.assertEqual(result.status, "SUPPORTED")
        self.assertEqual(result.plan.answer_availability, "UNAVAILABLE")
        self.assertIn("หนังสือ", result.plan.text)

    def test_scope_cannot_be_guessed_from_surface_fragments(self):
        for text in ("ผมไม่ได้ไปร้านกาแฟมา. วันนี้เหนื่อยมาก",
                     "ถ้าผมไปร้านกาแฟมา. คุณทำอะไรได้",
                     "เขาพูดว่า“ผมไปร้านกาแฟมา. คุณทำอะไรได้”",
                     "ผมไปร้านกาแฟมาไหม. คุณทำอะไรได้",
                     "อย่าช่วยแนะนำเครื่องกรองฝุ่นหน่อย"):
            result = analyze(text)
            self.assertFalse(any(r.qualifier == "INDEPENDENT" for r in result.relations), text)
            self.assertNotIn(result.plan.strategy, ("CAPABILITY_LIMIT", "ASK_ADVICE_TOPIC"), text)

    def test_budget_preserves_abstention_and_records_cache(self):
        text = "ผมไปร้านกาแฟมา. คุณทำอะไรได้"
        result = analyze(text, budget=Budget(max_paths=2))
        self.assertEqual(result.status, "ABSTAIN")
        self.assertEqual(result.sufficiency.search, "INCOMPLETE")
        self.assertFalse(result.selected_indices)
        complete = analyze(text)
        self.assertGreater(complete.clause_cache_hits, 0)
        self.assertEqual(complete.sufficiency.search, "COMPLETE")

    def test_same_unresolved_place_with_different_intents(self):
        text = "ผมไปร้านกาแฟมา"
        standalone = analyze(text)
        self.assertEqual(standalone.plan.strategy, "CLARIFY_PHRASE_ROLE")
        named = analyze(text + ". คุณทำอะไรได้คับ")
        self.assertEqual((named.status, named.plan.strategy), ("PARTIAL", "CAPABILITY_LIMIT"))
        missing_actor = analyze(text + ". ทำอะไรได้")
        self.assertEqual((missing_actor.status, missing_actor.plan.strategy), ("PARTIAL", "CLARIFY_CAPABILITY"))
        self.assertNotIn("ที่ไหน", missing_actor.plan.text)
        self.assertEqual(named.sufficiency.answer, "AVAILABLE")
        negative = analyze(text + ". วันนี้ฉันไม่ได้อ่านหนังสือ")
        self.assertIn("วันนี้คุณไม่ได้อ่านหนังสือ", negative.plan.text)
        self.assertEqual(negative.frames[0].polarity, "NEGATIVE")
        ambiguous = analyze(text + ". แกเป็นใคร")
        self.assertEqual(ambiguous.status, "AMBIGUOUS")
        self.assertEqual(ambiguous.plan.strategy, "CLARIFY_REFERENT")
        self.assertEqual(analyze("สวสดี").plan.strategy, "GREET")

    def test_independent_projection_and_disagreement(self):
        from dataclasses import replace
        from experiments.thai_pilot.planner import plan

        analysis = analyze("ผมไปร้านกาแฟมา. คุณทำอะไรได้")
        (reading,), _ = owned_projection(analysis)
        focus, = (frame for frame in reading.frames if frame.predicate == "CAPABILITY")
        answer = plan_owned(analysis)
        self.assertEqual(answer.strategy, "CAPABILITY_LIMIT")
        self.assertNotIn("aaa", answer.text)
        competing = replace(reading, frames=tuple(
            replace(frame, actor="THIRD_PARTY") if frame is focus else frame for frame in reading.frames
        ))
        sources = analysis._sources
        self.assertIsNone(sources.registered_owner(competing))
        answer = plan(analysis.view, analysis.status, (reading, competing), (), analysis.acts,
                      analysis.unknown, analysis.relations, _selection=sources.select((competing,)))
        self.assertNotEqual(answer.strategy, "CAPABILITY_LIMIT")

    def test_resource_only_complete_partial_and_ambiguous(self):
        from io import StringIO

        from experiments.thai_pilot.knowledge import build_knowledge, read_resource
        from experiments.thai_pilot.knowledge_r17 import hierarchical_knowledge

        fixture = StringIO("""{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.r27"}
{"type":"source","id":"R27_FIXTURE","version":"1","license":"Project-authored","origin":"Local nominal topics and objects","review":"SYNTHETIC"}
{"type":"lexeme","id":"fixture.filter","canonical":"เครื่องกรองฝุ่น","kind":"NOUN","source":"R27_FIXTURE"}
{"type":"sense","id":"fixture.filter.sense","lexeme":"fixture.filter","status":"GROUNDED","concept":"เครื่องกรองฝุ่น"}
{"type":"form","surface":"เครื่องกรองฝุ่น","sense":"fixture.filter.sense","register":"UNMARKED"}
{"type":"lexeme","id":"fixture.case","canonical":"ตลับไม้","kind":"NOUN","source":"R27_FIXTURE"}
{"type":"sense","id":"fixture.case.sense","lexeme":"fixture.case","status":"GROUNDED","concept":"ตลับไม้"}
{"type":"form","surface":"ตลับไม้","sense":"fixture.case.sense","register":"UNMARKED"}
""")
        base = hierarchical_knowledge()
        extended = build_knowledge(read_resource(fixture), base=base)

        def run(text, snapshot):
            return analyze(text, knowledge=snapshot, conversation_foundation=True)

        for text, before, after, strategy, fragment in (
            ("ช่วยแนะนำเครื่องกรองฝุ่นหน่อย", "PARTIAL", "SUPPORTED", "ADVICE_TOPIC_LIMIT", "เครื่องกรองฝุ่น"),
            ("ฉันมาจากร้านหนังสือแล้ว. ผมมีตลับไม้ 2 ชิ้น", "UNSUPPORTED", "PARTIAL",
             "ACKNOWLEDGE_QUANTITY", "ตลับไม้ 2 ชิ้น"),
        ):
            with self.subTest(text=text):
                self.assertEqual(run(text, base).status, before)
                result = run(text, extended)
                self.assertEqual((result.status, result.plan.strategy), (after, strategy))
                self.assertIn(fragment, result.plan.text)
        unresolved = run("ฉันมาจากร้านหนังสือแล้ว. แกมีตลับไม้ 2 ชิ้นไหม", extended)
        self.assertEqual(unresolved.status, "AMBIGUOUS")
        self.assertEqual(unresolved.plan.strategy, "CLARIFY_REFERENT")
        self.assertEqual(run("ฉันมาจากร้านหนังสือแล้ว. ผมมีตลับไม้ 2 เล่ม", extended).status, "UNSUPPORTED")

    def test_actual_publication_does_not_write_or_infer_context(self):
        from io import StringIO
        from experiments.thai_pilot.experimental_context import new_session, step

        state = new_session("r27-sufficiency")
        sink = StringIO()
        for text in ("ผมไปร้านกาแฟมา. คุณทำอะไรได้", "ฉันมาจากร้านหนังสือแล้ว. ฉันมีสมุดใหม่ 2 เล่ม",
                     "ช่วยแนะนำเครื่องกรองฝุ่นหน่อย"):
            turn = step(state, text, write=sink.write, flush=sink.flush)
            self.assertEqual(turn.publication, "PUBLISHED")
            self.assertIs(turn.state.memory, state.memory)
            self.assertIsNone(turn.memory_proposal)
            self.assertIsNone(turn.context_origin)
            state = turn.state
        ask = step(state, "ทำอะไรได้", write=sink.write, flush=sink.flush)
        answer = step(ask.state, "ถามคุณ", write=sink.write, flush=sink.flush)
        self.assertEqual(answer.context_origin, ask.turn_id)
