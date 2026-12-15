"""Public expectations fixed before editing R26 runtime."""

import unittest

from experiments.thai_pilot import Budget, analyze

from tests._pilot_provenance_fixtures import plan_owned


class RecursiveR26Tests(unittest.TestCase):
    def test_relational_label_survives_surface_realization(self):
        result = analyze("ฉันมีแก้วเก่าของพี่ 2 ใบ")
        self.assertEqual(result.status, "SUPPORTED")
        self.assertIn("แก้วเก่าของพี่ 2 ใบ", result.plan.text)
        frame, = result.frames
        self.assertEqual((frame.object, frame.actor, frame.quantity), ("แก้ว", "SPEAKER", (2, "ใบ")))

    def test_nested_possessor_in_three_constructions(self):
        for text, predicate, head in (
            ("ผมอ่านหนังสือของพี่ของเขา", "DO_ACTIVITY", "หนังสือ"),
            ("ฉันไปบ้านเก่าของแม่ของผมมา", "MOVE", "บ้าน"),
            ("ฉันมีสมุดใหม่ของพี่ของเพื่อนของเขา 2 เล่ม", "POSSESS", "สมุด"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertEqual((frame.predicate, frame.object, frame.actor), (predicate, head, "SPEAKER"))
                phrase = frame.argument_phrase
                self.assertEqual(phrase.depth, 4 if predicate == "POSSESS" else 3)
                owner = next(part for part in phrase.parts if part.kind == "POSSESSOR")
                child = phrase.constituents[owner.child]
                self.assertIn(child.head.entry.canonical, ("พี่", "แม่"))
                self.assertIsNotNone(child.parts[0].child)
                self.assertIn("ของ" + child.head.entry.canonical + "ของ", result.plan.text)
                if predicate == "POSSESS":
                    self.assertEqual(frame.quantity, (2, "เล่ม"))
                    self.assertIn("2 เล่ม", result.plan.text)

    def test_headless_modifier_preserves_role_without_place_class(self):
        for text in ("ผมไปโรงเรียนอนุบาลใหม่มาเหนื่อยมาก", "เขาไปร้านน้ำชาเก่ามาสนุกมาก"):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "PARTIAL")
                self.assertEqual([frame.scope for frame in result.frames], ["UNRESOLVED"])
                self.assertIsNone(result.frames[0].actor)
                for index in result.selected_indices:
                    reference, = result.candidates[index].references
                    self.assertEqual((reference.role, reference.lexical_class), ("DESTINATION", None))
                    phrase = reference.phrase
                    self.assertIsNone(phrase.head)
                    self.assertEqual([part.kind for part in phrase.parts], ["BASE", "PROPERTY"])
                    self.assertIsNone(phrase.constituents[phrase.parts[0].child].head)
                    self.assertTrue(all(edge.evidence.raw_span for part in phrase.parts for edge in part.lexemes))
                self.assertIn("ที่ไหน", result.plan.text)
                self.assertFalse(any(edit.decision == "ACCEPTED" for edit in result.spelling))

    def test_common_partial_keeps_competing_constituents(self):
        result = analyze("วันนี้ผมไปร้านน้ำชามาเหนื่อยมาก")
        self.assertEqual(result.status, "PARTIAL")
        self.assertIn("COMPETING_CONSTITUENTS", result.issues)
        self.assertEqual(len(result.selected_indices), 2)
        shapes = {tuple(part.lexemes[0].surface for part in result.candidates[i].references[0].phrase.parts
                        if part.kind == "LEXICAL") for i in result.selected_indices}
        self.assertEqual(shapes, {("น้ำ", "ชา"), ("น้ำชา",)})
        self.assertIn("เหนื่อยมาก", result.plan.text)
        self.assertIn("ที่ไหน", result.plan.text)

    def test_scope_negative_and_depth_budget(self):
        for text in ("ผมไม่ได้ไปโรงเรียนอนุบาลใหม่มาเหนื่อยมาก",
                     "ถ้าผมไปโรงเรียนอนุบาลใหม่มาเหนื่อยมาก",
                     "เขาพูดว่า“ผมไปโรงเรียนอนุบาลใหม่มาเหนื่อยมาก”",
                     "ผมไปโรงเรียนอนุบาลใหม่มาเหนื่อยมากไหม"):
            self.assertFalse(any(c.references for c in analyze(text).candidates), text)
        self.assertNotEqual(analyze("ผมมีสมุดของเขาของผม 2 เล่ม").status, "SUPPORTED")
        text = "ผมอ่านหนังสือ" + "ของพี่" * 10 + "ของเขา"
        result = analyze(text, budget=Budget(max_composition_steps=5))
        self.assertEqual(result.status, "ABSTAIN")
        self.assertFalse(result.selected_indices)
        self.assertTrue(result.recovery[-1].limit)

    def test_resource_only_recursive_transfer(self):
        from io import StringIO

        from experiments.thai_pilot.knowledge import build_knowledge, read_resource
        from experiments.thai_pilot.knowledge_r17 import hierarchical_knowledge

        fixture = StringIO("""{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.r26"}
{"type":"source","id":"R26_FIXTURE","version":"1","license":"Project-authored","origin":"Synthetic nominal roots","review":"SYNTHETIC"}
{"type":"lexeme","id":"fixture.community-hall","canonical":"ศาลาชุมชน","kind":"NOUN","source":"R26_FIXTURE"}
{"type":"sense","id":"fixture.community-hall.sense","lexeme":"fixture.community-hall","status":"GROUNDED","concept":"ศาลาชุมชน"}
{"type":"form","surface":"ศาลาชุมชน","sense":"fixture.community-hall.sense","register":"UNMARKED"}
{"type":"relation","concept":"ศาลาชุมชน","relation":"IS_A","target":"สถานที่"}
{"type":"lexeme","id":"fixture.cloth-doll","canonical":"ตุ๊กตาผ้า","kind":"NOUN","source":"R26_FIXTURE"}
{"type":"sense","id":"fixture.cloth-doll.sense","lexeme":"fixture.cloth-doll","status":"GROUNDED","concept":"ตุ๊กตาผ้า"}
{"type":"form","surface":"ตุ๊กตาผ้า","sense":"fixture.cloth-doll.sense","register":"UNMARKED"}
""")
        base = hierarchical_knowledge()
        extended = build_knowledge(read_resource(fixture), base=base)

        def run(text, snapshot):
            return analyze(text, knowledge=snapshot, conversation_foundation=True)

        for text, relation, root, reply in (
            ("ฉันไปศาลาชุมชนเก่าของพี่ของเขามาเหนื่อยมาก", "ELABORATION", "ศาลาชุมชน",
             "ศาลาชุมชนเก่าของพี่ของคนที่พูดถึง"),
            ("ผมมีตุ๊กตาผ้าใหม่ของเพื่อนของแม่ของผม 2 ชิ้น", None, "ตุ๊กตาผ้า",
             "ตุ๊กตาผ้าใหม่ของเพื่อนของแม่ของคุณ 2 ชิ้น"),
            ("ผมไปศาลาชุมชนของพี่ของเขาเพื่ออ่านหนังสือ", "PURPOSE", "ศาลาชุมชน",
             "ศาลาชุมชนของพี่ของคนที่พูดถึง"),
        ):
            with self.subTest(text=text):
                self.assertNotEqual(run(text, base).status, "SUPPORTED")
                result = run(text, extended)
                self.assertEqual(result.status, "SUPPORTED")
                self.assertEqual(result.frames[0].object, root)
                self.assertGreaterEqual(result.frames[0].argument_phrase.depth, 3)
                self.assertEqual(tuple(rel.kind for rel in result.relations), (relation,) if relation else ())
                self.assertIn(reply, result.plan.text)
        self.assertEqual(run("ฉันมีตุ๊กตาผ้าของแม่ของเขา 2 เล่ม", extended).status, "UNSUPPORTED")

    def test_atomic_publication_and_no_owner_inference(self):
        from io import StringIO

        from experiments.thai_pilot.experimental_context import new_session, step

        state = new_session("r26-no-write")
        sink = StringIO()
        for text in ("ผมไปโรงเรียนอนุบาลใหม่มาเหนื่อยมาก", "ฉันมีสมุดใหม่ของพี่ของเพื่อนของเขา 2 เล่ม",
                     "จำไว้ว่า ฉันมีสมุดของพี่ของเขา 2 เล่ม"):
            result = step(state, text, write=sink.write, flush=sink.flush)
            self.assertEqual(result.publication, "PUBLISHED")
            self.assertIsNone(result.memory_proposal)
            self.assertIs(state.memory, result.state.memory)
            state = result.state

    def test_independent_phrase_tree_realization(self):
        analysis = analyze("เขามีสมุดของแม่ของผม")
        response = plan_owned(analysis)
        self.assertIn("สมุดของแม่ของคุณ", response.text)
        self.assertNotIn("a b c d e", response.text)

    def test_nested_argument_survives_event_to_preference_projection(self):
        result = analyze("เขาชอบอ่านหนังสือเก่าของพี่ของผม")
        self.assertEqual(result.status, "SUPPORTED")
        frame, = result.frames
        self.assertEqual((frame.predicate, frame.concept), ("PREFER", "READ"))
        self.assertEqual(frame.argument_phrase.depth, 3)
        self.assertIn("หนังสือเก่าของพี่ของคุณ", result.plan.text)
