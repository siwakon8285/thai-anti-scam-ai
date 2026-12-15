"""R15 frozen ablation and graph-safety expectations."""

import unittest

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.concept_graph import ConceptGraph, GraphEdge, GraphLimit
from experiments.thai_pilot.interactive import _debug


CASES = (
    ("ฉันมีจักรยาน", ("U", "POSSESS", "POSSESS", "POSSESS", "POSSESS"), "จักรยาน"),
    ("เขาดื่มน้ำขิง", ("U", "U", "DRINK", "U", "DRINK"), "น้ำขิง"),
    ("พี่กินโยเกิร์ต", ("P", "U", "EAT", "U", "EAT"), "โยเกิร์ต"),
    ("ฉันใช้โทรศัพท์", ("U", "U", "USE", "U", "USE"), "โทรศัพท์"),
    ("เขาล้างขัน", ("P", "U", "WASH", "U", "WASH"), "ขัน"),
    ("เขาขึ้นรถราง", ("U", "U", "BOARD", "U", "BOARD"), "รถราง"),
    ("คุณอยากไปสนามบินไหม", ("U", "U", "U", "MOVE", "MOVE"), "สนามบิน"),
    ("ฉันไม่อยากไปพิพิธภัณฑ์", ("U", "U", "U", "MOVE", "MOVE"), "พิพิธภัณฑ์"),
    ("พี่ดื่มชาเย็็นแล้ว", ("U", "U", "U", "DRINK", "DRINK"), "ชาเย็น"),
    ("คุณดื่มน้ำผลไม้ไหม", ("DRINK",) * 5, "น้ำผลไม้"),
    ("ฉันไม่อยากได้ก๋วยเตี๋ยว", ("DESIRE",) * 5, "ก๋วยเตี๋ยว"),
    ("เขามีตาไหม", ("U", "M", "M", "M", "M"), None),
    ("โทรศัพท์", ("U",) * 5, None),
    ("เขากินน้ำขิง", ("U",) * 5, None),
    ("พ่อดื่มน้้ำชาแล้ว", ("DRINK",) * 5, "น้ำชา"),
    ("หนูชื่อจักรยาน ๓", ("U",) * 5, None),
)


class R15Tests(unittest.TestCase):
    def test_profiles_against_frozen_oracle(self):
        states = {"U": "UNSUPPORTED", "P": "PARTIAL", "M": "AMBIGUOUS"}
        for text, expected, obj in CASES:
            for profile, classification in zip("ABCDE", expected, strict=True):
                with self.subTest(text=text, profile=profile):
                    result = analyze(text, profile=profile)
                    if classification in states:
                        self.assertEqual(result.status, states[classification])
                    else:
                        self.assertEqual(result.status, "SUPPORTED")
                        frame, = result.frames
                        self.assertIn(classification, (frame.concept, frame.predicate))
                        self.assertEqual(frame.object, obj)

    def test_relation_directions_and_budget(self):
        def e(left, kind, right):
            return GraphEdge(left, kind, right, "fixture")
        edges = (e("vehicle", "IS_A", "object"), e("vehicle", "ANTONYM", "animal"),
                 e("object", "MERONYM", "component"), e("tram", "INSTANCE_OF", "vehicle"),
                 e("animate", "ENTAILS", "animal"), e("animal", "RELATED", "component"))
        graph = ConceptGraph.build({"vehicle", "object", "animal", "component", "tram", "animate"}, edges)
        self.assertEqual(graph.ancestors("tram"), ())
        self.assertEqual([x for x, _ in graph.ancestors("tram", allow_instance=True)], ["vehicle", "object"])
        self.assertEqual([x for x, _ in graph.ancestors("vehicle")], ["object"])
        self.assertEqual(graph.direct("vehicle", incoming=True), (edges[3],))
        with self.assertRaises(GraphLimit):
            graph.ancestors("tram", allow_instance=True, max_steps=1)
        with self.assertRaises(GraphLimit):
            graph.ancestors("tram", allow_instance=True, max_depth=1)
        for relation in (e("object", "IS_A", "tram"), e("tram", "IS_A", "missing"), edges[0]):
            with self.assertRaises(ValueError):
                ConceptGraph.build(graph.nodes, (*edges, relation))

    def test_selected_grounding_and_external_alternatives(self):
        result = analyze("ฉันใช้โทรศัพท์")
        self.assertTrue(result.concept_evidence)
        self.assertTrue(all(edge.provenance == "R15_PROJECT_GRAPH" for edge in result.concept_evidence))
        choices = [row for row in result.semantic_associations if row.surface == "โทรศัพท์"]
        self.assertEqual({row.pos for row in choices}, {"n", "v"})
        self.assertEqual([row.pos for row in choices if row.decision == "SELECTED_PROJECT_SENSE"], ["n"])
        self.assertIn("00789448-v", _debug(result))
        ambiguous = analyze("เขามีตาไหม")
        self.assertEqual(len(ambiguous.selected_indices), 2)
        self.assertIn("อวัยวะ", ambiguous.plan.text)
        self.assertIn("ญาติ", ambiguous.plan.text)
        for utterance in ("ตา", "ขา", "ขัน", "โทรศัพท์"):
            self.assertFalse(analyze(utterance).frames)
        self.assertEqual(analyze("คุณทำอะไรได้").frames[0].predicate, "CAPABILITY")
        self.assertEqual(analyze("เขาเป็นครู").frames[0].predicate, "ATTRIBUTE")
        ride = analyze("เขาขึ้นจักรยาน")
        self.assertFalse(ride.frames)

    def test_modality_and_planner_on_same_frame(self):
        question = analyze("คุณอยากไปสนามบินไหม")
        frame, = question.frames
        self.assertEqual((frame.modality, frame.embedded_modality), ("QUESTIONED", "DESIRED"))
        self.assertIn("ไม่มีแผนเดินทางไปสนามบิน", question.plan.text)
        denied = analyze("ฉันไม่อยากไปพิพิธภัณฑ์")
        self.assertEqual(denied.frames[0].negates, "MODAL")
        self.assertEqual(analyze("ฉันอยากไม่ไปพิพิธภัณฑ์").frames[0].negates, "PREDICATE")
        for text, fragment in (("คุณดื่มน้ำผลไม้ไหม", "โปรแกรม"), ("ฉันไม่อยากได้ก๋วยเตี๋ยว", "ไม่อยากได้")):
            a = analyze(text, profile="A")
            e = analyze(text)
            self.assertEqual(a.frames, e.frames)
            self.assertNotEqual(a.plan, e.plan)
            self.assertIn(fragment, e.plan.text)
            held_parse = analyze(text, response_refinements=False)
            self.assertEqual((e.frames, e.acts, e.candidates), (held_parse.frames, held_parse.acts, held_parse.candidates))
            self.assertEqual(a.plan, held_parse.plan)
        physical = analyze("คุณขึ้นรถรางได้ไหม")
        self.assertIn("ผมเป็นโปรแกรม", physical.plan.text)
        self.assertIn("ขึ้นรถรางจริงไม่ได้", physical.plan.text)
        self.assertIn("ชอบกินโยเกิร์ตหรือเปล่า", analyze("เขาชอบกินโยเกิร์ตไหม").plan.text)

    def test_spelling_boundary_raw_and_no_overcorrection(self):
        text = "พี่ดื่มชาเย็็นแล้ว"
        result = analyze(text)
        self.assertEqual(result.view.raw, text)
        accepted, = (row for row in result.spelling if row.decision == "ACCEPTED")
        self.assertEqual((accepted.canonical, accepted.edit.operation, accepted.edit.before),
                         ("ชาเย็น", "DELETE", "็"))
        start, end = accepted.edit.evidence.raw_span
        self.assertEqual(text[start:end], "็")
        for control in ("เขากินน้ำขิง", "หนูชื่อจักรยาน ๓", "เขาอ่านข่าว", "พี่ดื่มช้าเย็นแล้ว"):
            a = analyze(control)
            self.assertFalse(any(row.decision == "ACCEPTED" for row in a.spelling))
        self.assertEqual(analyze("หนูชื่อจักรยาน ๓").semantic_associations, ())
        self.assertEqual(analyze(text, budget=Budget(max_spelling_steps=1)).status, "ABSTAIN")
