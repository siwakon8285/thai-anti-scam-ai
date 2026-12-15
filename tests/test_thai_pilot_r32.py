"""Independent R32 oracle for scoped and reply-relevant partial evidence."""

from io import StringIO
import unittest

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.knowledge import build_knowledge, read_resource
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.planner import plan

from tests._pilot_provenance_fixtures import plan_owned


class EvidenceR32Tests(unittest.TestCase):
    def test_closed_focus_and_scoped_affect_both_survive(self):
        for gap, focus, predicate, expected in (
            ("ผมไปร้านกาแฟมาเหนื่อยมาก", "คุณทำอะไรได้", "CAPABILITY", "ผมช่วยอ่านและตอบภาษาไทย"),
            ("ฉันไปห้างมาสนุกมาก", "เมื่อเช้าเขาไม่กังวลมาก", "FEEL", "เมื่อเช้าคนที่พูดถึงไม่กังวลมาก"),
            ("ผมไปร้อยเอ็ดมาสนุกมาก", "ฉันมีสมุดใหม่ของพี่สองเล่ม", "POSSESS", "คุณมีสมุดใหม่ของพี่ 2 เล่ม"),
        ):
            for text in (gap + ". " + focus, focus + ". " + gap):
                with self.subTest(text=text):
                    result = analyze(text)
                    self.assertEqual(result.status, "PARTIAL")
                    self.assertEqual(result.sufficiency.unresolved, "OPTIONAL")
                    closed, = (f for f in result.frames if f.scope == "DIRECT")
                    fragment, = (f for f in result.frames if f.scope == "UNRESOLVED")
                    self.assertEqual((fragment.predicate, fragment.actor, fragment.time, fragment.degree),
                                     ("FEEL", None, None, "HIGH"))
                    self.assertEqual(closed.predicate, predicate)
                    self.assertIn(expected, result.plan.text)
                    self.assertIn("independent clause", result.plan.basis)
                    chosen = tuple(result.candidates[i] for i in result.selected_indices)
                    self.assertTrue(all(c.references[0].role == "DESTINATION" for c in chosen))
                    self.assertEqual(tuple((r.kind, r.qualifier) for r in result.relations),
                                     (("DISCOURSE_BOUNDARY", "INDEPENDENT"),))
                    for evidence in closed.evidence:
                        self.assertEqual(text[slice(*evidence.raw_span)], result.view.nfc[slice(*evidence.nfc_span)])

    def test_two_fragments_remain_distinct(self):
        for text, roles in (("ผมไปร้อยเอ็ดมา. ฉันไปห้างมา", ("DESTINATION", "DESTINATION")),
                            ("ผมไปร้านกาแฟมา. เขาอ่านคู่มือกาแฟมา", ("DESTINATION", "THEME"))):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "PARTIAL")
                self.assertFalse(result.frames)
                self.assertEqual(tuple(a.function for a in result.acts), ("PARTIAL_ARGUMENT", "PARTIAL_ARGUMENT"))
                for index in result.selected_indices:
                    self.assertEqual(tuple(r.role for r in result.candidates[index].references), roles)
                self.assertEqual(result.relations[0].kind, "DISCOURSE_BOUNDARY")
                self.assertEqual(result.sufficiency.response, "CLARIFY")

    def test_spacing_spelling_and_boundary_contrasts(self):
        for text in ("เมื่อวานเขาคงเหนื่อยมาก.ผมไปห้างมาสนุกมาก",
                     "เมื่อวานเขาคงเหนื่อยมากกก. ผมไปห้างมาสนุกมาก"):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "PARTIAL")
                frame, = (f for f in result.frames if f.scope == "DIRECT")
                self.assertEqual((frame.actor, frame.time, frame.modality, frame.degree),
                                 ("THIRD_PARTY", "PAST", "POSSIBLE", "HIGH"))
                self.assertIn("เมื่อวานคนที่พูดถึงอาจเหนื่อยมาก", result.plan.text)
        for text in (
            "ผมไปร้านกาแฟมาเหนื่อยมาก คุณทำอะไรได้",
            "ผมไปร้านกาแฟมาเหนื่อยมาก แต่คุณทำอะไรได้",
            "ถ้าผมไปร้านกาแฟมาเหนื่อยมาก. คุณทำอะไรได้",
            "เขาพูดว่า“ผมไปร้านกาแฟมาเหนื่อยมาก. คุณทำอะไรได้”",
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertNotIn("independent clause", result.plan.basis)
                self.assertNotEqual(result.plan.strategy, "CAPABILITY_LIMIT")
        limited = analyze("ผมไปห้างมาสนุกมาก. คุณทำอะไรได้", budget=Budget(max_edges=1))
        self.assertEqual(limited.status, "ABSTAIN")
        self.assertFalse(limited.frames)

    def test_ambiguous_actor_blocks_direct_projection(self):
        result = analyze("ผมไปห้างมาสนุกมาก. แกเป็นใคร")
        self.assertEqual(result.status, "AMBIGUOUS")
        self.assertNotIn("independent clause", result.plan.basis)
        self.assertNotEqual(result.plan.strategy, "ANSWER_IDENTITY")
        self.assertEqual(result.plan.strategy, "CLARIFY_REFERENT")
        self.assertIn("หมายถึงผมหรือคนอื่น", result.plan.text)
        actors = {f.actor for i in result.selected_indices for f in result.candidates[i].frames
                  if f.predicate == "IDENTITY"}
        self.assertEqual(actors, {"ADDRESSEE", "THIRD_PARTY"})

    def test_planner_does_not_recover_frame_from_surface(self):
        analysis = analyze("ผมไปห้างมาสนุกมาก. คุณทำอะไรได้")
        self.assertEqual(analysis.status, "PARTIAL")
        self.assertEqual(plan_owned(analysis, conversation_foundation=True).strategy, "CAPABILITY_LIMIT")
        denied = plan(analysis.view, analysis.status, (), analysis.frames, analysis.acts, analysis.unknown,
                      analysis.relations, conversation_foundation=True,
                      _selection=analysis._sources.select(()))
        self.assertNotEqual(denied.strategy, "CAPABILITY_LIMIT")

    def test_resource_only_crosses_composition_boundary(self):
        base = foundation_knowledge()
        resource = read_resource(StringIO("""{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.r32"}
{"type":"source","id":"R32_TEST","version":"1","license":"Project-authored","origin":"Synthetic beverage subtype","review":"SYNTHETIC"}
{"type":"lexeme","id":"r32.drink","canonical":"น้ำกระเจี๊ยบทดลอง","kind":"NOUN","source":"R32_TEST"}
{"type":"sense","id":"r32.drink.sense","lexeme":"r32.drink","status":"GROUNDED","concept":"น้ำกระเจี๊ยบทดลอง"}
{"type":"form","surface":"น้ำกระเจี๊ยบทดลอง","sense":"r32.drink.sense","register":"UNMARKED"}
{"type":"relation","concept":"น้ำกระเจี๊ยบทดลอง","relation":"IS_A","target":"เครื่องดื่ม"}
"""))
        extended = build_knowledge(resource, base=base)
        budget = Budget(max_paths=1024, max_spelling_steps=65536)
        for report in ("เขามีน้ำกระเจี๊ยบทดลองสองขวด", "เมื่อวานเขาดื่มน้ำกระเจี๊ยบทดลองสองขวด"):
            with self.subTest(report=report):
                text = report + ". ผมไปร้อยเอ็ดมาสนุกมาก"
                before = analyze(text, knowledge=base, budget=budget, conversation_foundation=True)
                after = analyze(text, knowledge=extended, budget=budget, conversation_foundation=True)
                self.assertEqual(analyze(text, knowledge=extended, conversation_foundation=True).status, "ABSTAIN")
                self.assertFalse(any(f.quantity for f in before.frames))
                self.assertEqual(after.status, "PARTIAL")
                self.assertIn("น้ำกระเจี๊ยบทดลอง 2 ขวด", after.plan.text)
                self.assertTrue(any(edge.target == "เครื่องดื่ม" for edge in after.concept_evidence))
                self.assertEqual(before, analyze(text, knowledge=base, budget=budget, conversation_foundation=True))
                for control in (text.replace("ขวด", "คัน"), f"เขาพูดว่า“{text}”"):
                    result = analyze(control, knowledge=extended, budget=budget, conversation_foundation=True)
                    self.assertNotIn("independent clause", result.plan.basis)

    def test_publication_and_memory_are_independent(self):
        start = new_session("r32-audit")
        sink = StringIO()
        message = "ผมไปห้างมาสนุกมาก. คุณทำอะไรได้"
        turn = step(start, message, write=sink.write, flush=sink.flush)
        self.assertEqual(turn.publication, "PUBLISHED")
        self.assertEqual(turn.text, sink.getvalue())
        self.assertEqual(turn.text, turn.analysis.plan.text)
        self.assertEqual(turn.strategy, "CAPABILITY_LIMIT")
        self.assertIsNone(turn.memory_proposal)
        self.assertIs(turn.state.memory, start.memory)
        failed = step(turn.state, "จำไว้ว่า ผมมีขนม 5 ชิ้น", write=lambda _: 0, flush=sink.flush)
        self.assertEqual(failed.publication, "PUBLICATION_UNCONFIRMED")
        self.assertIs(failed.state.memory, start.memory)
