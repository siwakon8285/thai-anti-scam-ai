"""Independent composition expectations for R25."""

import unittest

from experiments.thai_pilot import Budget, analyze

from tests._pilot_provenance_fixtures import plan_owned


class PhraseR25Tests(unittest.TestCase):
    def test_mixed_motion_preserves_components_and_scope(self):
        for text, role in (("ผมไปร้านกาแฟมาเหนื่อยมาก", "DESTINATION"),
                           ("ฉันมาจากร้านหนังสือแล้วดีใจมาก", "ORIGIN")):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "PARTIAL")
                choice, = result.selected_indices
                reference, = result.candidates[choice].references
                self.assertEqual(reference.role, role)
                self.assertIsNone(reference.lexical_class)
                self.assertIsNone(reference.phrase.head)
                self.assertEqual([part.kind for part in reference.phrase.parts], ["UNRESOLVED", "LEXICAL"])
                frame, = result.frames
                self.assertEqual((frame.predicate, frame.scope, frame.actor), ("FEEL", "UNRESOLVED", None))
                self.assertFalse(any(edit.decision == "ACCEPTED" for edit in result.spelling))
                self.assertIn("ที่ไหน", result.plan.text)

    def test_place_and_activity_reuse_one_headed_phrase(self):
        for text, predicate, head in (("ฉันไปบ้านเก่ามาเหนื่อยมาก", "MOVE", "บ้าน"),
                                      ("ผมอ่านหนังสือเก่าของเขา", "DO_ACTIVITY", "หนังสือ")):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                frame = result.frames[0]
                self.assertEqual((frame.predicate, frame.object), (predicate, head))
                self.assertEqual(frame.argument_phrase.head.entry.canonical, head)
                self.assertEqual(frame.argument_phrase.parts[0].kind, "PROPERTY")
                self.assertIn(head + "เก่า", result.plan.text)
        owner = analyze("ผมอ่านหนังสือเก่าของเขา")
        self.assertEqual(owner.frames[0].actor, "SPEAKER")
        self.assertEqual(owner.frames[0].argument_phrase.parts[1].kind, "POSSESSOR")
        self.assertIn("ของคนที่พูดถึง", owner.plan.text)

    def test_quantified_phrase_can_have_a_modifier_and_owner(self):
        for text, predicate, qty in (
            ("ฉันมีสมุดใหม่ 2 เล่ม", "POSSESS", (2, "เล่ม")),
            ("ผมได้แก้วเก่ามา๓ใบ", "ACQUIRE", (3, "ใบ")),
            ("เขาอ่านหนังสือใหม่ของผม 2 เล่ม", "DO_ACTIVITY", (2, "เล่ม")),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertEqual((frame.predicate, frame.quantity), (predicate, qty))
                self.assertEqual(frame.argument_phrase.parts[-1].kind, "QUANTITY")
                self.assertIn(str(qty[0]) + " " + qty[1], result.plan.text)
        self.assertNotEqual(analyze("ฉันมีสมุดใหม่ 2 ใบ").status, "SUPPORTED")

    def test_compound_and_negative_scope(self):
        result = analyze("ผมกินขนมปัง")
        self.assertEqual((result.status, result.frames[0].object), ("SUPPORTED", "ขนมปัง"))
        for text in ("ผมไม่ได้ไปร้านกาแฟมาเหนื่อยมาก", "ผมไปร้านกาแฟมาเหนื่อยมากไหม",
                     "ถ้าผมไปร้านกาแฟมาเหนื่อยมาก", "เขาพูดว่า“ผมไปร้านกาแฟมาเหนื่อยมาก”"):
            result = analyze(text)
            self.assertFalse(result.frames, text)
            self.assertFalse(any(c.references for c in result.candidates), text)
        self.assertEqual(analyze("ผมไปร้านกาแฟมาเหนื่อยมาก", budget=Budget(max_composition_steps=1)).status,
                         "ABSTAIN")

    def test_standalone_partial_has_no_grounded_place(self):
        result = analyze("ผมไปร้านกาแฟมา")
        self.assertEqual((result.status, result.frames, result.plan.strategy),
                         ("PARTIAL", (), "CLARIFY_PHRASE_ROLE"))
        self.assertIn("ที่ไหน", result.plan.text)

    def test_mixed_verbal_theme_does_not_assert_an_object(self):
        for text in ("ผมอ่านคู่มือกาแฟมาเหนื่อยมาก", "เขากินข้าวหน้าปลาแล้วสนุกมาก"):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "PARTIAL")
                ref, = result.candidates[result.selected_indices[0]].references
                self.assertEqual(ref.role, "THEME")
                self.assertIsNone(ref.phrase.head)
                self.assertTrue(any(part.kind == "LEXICAL" for part in ref.phrase.parts))
                self.assertEqual([f.predicate for f in result.frames], ["FEEL"])
                self.assertIn("สิ่งไหน", result.plan.text)

    def test_resource_only_full_and_component_transfer(self):
        from io import StringIO

        from experiments.thai_pilot.knowledge import build_knowledge, read_resource
        from experiments.thai_pilot.knowledge_r17 import hierarchical_knowledge

        fixture = StringIO("""{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.r25"}
{"type":"source","id":"R25_FIXTURE","version":"1","license":"Project-authored","origin":"Synthetic compound and typed nominal fixture","review":"SYNTHETIC"}
{"type":"lexeme","id":"fixture.shelter","canonical":"ศาลาพัก","kind":"NOUN","source":"R25_FIXTURE"}
{"type":"sense","id":"fixture.shelter.sense","lexeme":"fixture.shelter","status":"GROUNDED","concept":"ศาลาพัก"}
{"type":"form","surface":"ศาลาพัก","sense":"fixture.shelter.sense","register":"UNMARKED"}
{"type":"relation","concept":"ศาลาพัก","relation":"IS_A","target":"สถานที่"}
{"type":"lexeme","id":"fixture.old-shelter","canonical":"ศาลาพักเก่า","kind":"NOUN","source":"R25_FIXTURE"}
{"type":"sense","id":"fixture.old-shelter.sense","lexeme":"fixture.old-shelter","status":"GROUNDED","concept":"ศาลาพักเก่า","definition":"ชื่อของจุดพักสมมติ"}
{"type":"form","surface":"ศาลาพักเก่า","sense":"fixture.old-shelter.sense","register":"UNMARKED"}
{"type":"relation","concept":"ศาลาพักเก่า","relation":"IS_A","target":"สถานที่"}
{"type":"lexeme","id":"fixture.bowl","canonical":"ชามไม้","kind":"NOUN","source":"R25_FIXTURE"}
{"type":"sense","id":"fixture.bowl.sense","lexeme":"fixture.bowl","status":"GROUNDED","concept":"ชามไม้"}
{"type":"form","surface":"ชามไม้","sense":"fixture.bowl.sense","register":"UNMARKED"}
""")
        base = hierarchical_knowledge()
        extended = build_knowledge(read_resource(fixture), base=base)

        def run(text, snapshot):
            return analyze(text, knowledge=snapshot, conversation_foundation=True)

        for text, obj, parts, relation, reply in (
            ("ฉันไปศาลาพักมา", "ศาลาพัก", (), (), "ไปศาลาพักมา"),
            ("เขาไปศาลาพักใหม่มาสนุกมาก", "ศาลาพัก", ("PROPERTY",), ("ELABORATION",), "ศาลาพักใหม่"),
            ("ผมมีชามไม้ใหม่ 2 ชิ้น", "ชามไม้", ("PROPERTY", "QUANTITY"), (), "ชามไม้ใหม่ 2 ชิ้น"),
            ("เขาไปศาลาพักใหม่เพื่ออ่านหนังสือ", "ศาลาพัก", ("PROPERTY",), ("PURPOSE",), "เพื่ออ่านหนังสือ"),
        ):
            with self.subTest(text=text):
                self.assertNotEqual(run(text, base).status, "SUPPORTED")
                result = run(text, extended)
                self.assertEqual(result.status, "SUPPORTED")
                frame = result.frames[0]
                self.assertEqual(frame.object, obj)
                if parts:
                    self.assertEqual(tuple(part.kind for part in frame.argument_phrase.parts), parts)
                else:
                    selected = result.candidates[result.selected_indices[0]].lexical_path
                    self.assertTrue(any(edge.entry.kind == "NOUN" and edge.entry.concept == obj
                                        for edge in selected))
                self.assertEqual(tuple(rel.kind for rel in result.relations), relation)
                self.assertIn(reply, result.plan.text)
        ambiguous = run("ฉันไปศาลาพักเก่ามา", extended)
        self.assertEqual(ambiguous.status, "AMBIGUOUS")
        self.assertEqual({ambiguous.candidates[i].frames[0].object for i in ambiguous.selected_indices},
                         {"ศาลาพักเก่า", "ศาลาพัก"})
        self.assertEqual(ambiguous.plan.strategy, "CLARIFY_PHRASE")
        self.assertEqual(run("ผมมีชามไม้ใหม่ 2 เล่ม", extended).status, "UNSUPPORTED")

    def test_independent_planner_and_published_memory_authority(self):
        from io import StringIO

        from experiments.thai_pilot.experimental_context import new_session, step

        analysis = analyze("ผมมีสมุดใหม่ 2 เล่ม")
        response = plan_owned(analysis)
        self.assertEqual(response.text.count("สมุดใหม่ 2 เล่ม"), 1)
        self.assertNotIn("a b c d", response.text)

        state = new_session("r25-no-write")
        sink = StringIO()
        for text in ("ผมไปร้านกาแฟมาเหนื่อยมาก", "ฉันมีสมุดใหม่ 2 เล่ม", "ฉันมีสมุดของเขา ๒ เล่ม",
                     "จำไว้ว่า ฉันมีสมุดใหม่ 2 เล่ม"):
            turn = step(state, text, write=sink.write, flush=sink.flush)
            self.assertIs(turn.state.memory, state.memory)
            self.assertIsNone(turn.memory_proposal)
            self.assertEqual(turn.publication, "PUBLISHED")
            state = turn.state
