"""Frozen noun taxonomy, ablation and scope checks."""

import unittest

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.noun_graph import NounLimit, bundled_noun_graph, parse_noun_data


FRAMES = (
    ("เขาดื่มโกโก้", "PARTIAL", "DRINK", "โกโก้"),
    ("แม่ไม่ดื่มกาแฟเย็น", "UNSUPPORTED", "DRINK", "กาแฟเย็น"),
    ("พี่กินแครอท", "PARTIAL", "EAT", "แครอท"),
    ("เขากินทุเรียน", "UNSUPPORTED", "EAT", "ทุเรียน"),
    ("ฉันใช้คอมพิวเตอร์", "UNSUPPORTED", "USE", "คอมพิวเตอร์"),
    ("พรุ่งนี้เขาไปสถานีตำรวจ", "UNSUPPORTED", "MOVE", "สถานีตำรวจ"),
)
BARE = {"เสือ": {"ANIMAL", "PERSON"}, "กล้วยไม้": {"PLANT"},
        "นักบิน": {"PERSON"}, "แท็กซี่": {"VEHICLE"}}


class R16Tests(unittest.TestCase):
    def test_synthetic_typed_relations_and_cycle(self):
        def data(cyclic):
            rows = (
                ("whole", (("%p", 2, "0000"), ("@", 1, "0000")) if cyclic else (("%p", 2, "0000"),)),
                ("kind", (("@", 0, "0000"), ("!", 2, "0101"))),
                ("part", (("#p", 0, "0000"),)),
            )

            def encode(i, offsets):
                name, links = rows[i]
                fields = "".join(f" {symbol} {offsets[target]:08d} n {scope}" for symbol, target, scope in links)
                return f"{offsets[i]:08d} 00 n 01 {name} 0 {len(links):03d}{fields} | fixture\n".encode()

            offsets = [0, 0, 0]
            for i in range(1, len(offsets)):
                offsets[i] = offsets[i - 1] + len(encode(i - 1, offsets))
            return b"".join(encode(i, offsets) for i in range(len(offsets)))

        valid = parse_noun_data(data(False))
        self.assertEqual(valid.skipped_lexical, 1)
        self.assertEqual([r.symbol for r in valid.direct("pwn:3.0:00000000-n")], ["%p"])
        self.assertEqual(valid.paths("pwn:3.0:00000000-n"), ())
        with self.assertRaisesRegex(ValueError, "cyclic"):
            parse_noun_data(data(True))

    def test_resource_edges_scope_and_budget(self):
        graph = bundled_noun_graph()
        self.assertIs(graph, bundled_noun_graph())
        self.assertEqual(len(graph.offsets), 82115)
        self.assertFalse(graph.direct("pwn:3.0:00789448-v"))
        with self.assertRaises(ValueError):
            graph.direct("pwn:3.1:07922764-n")
        paths = dict(graph.paths("pwn:3.0:07922764-n"))
        self.assertIn("pwn:3.0:07881800-n", paths)
        self.assertTrue(all(edge.symbol == "@" for edge in paths["pwn:3.0:07881800-n"]))
        with self.assertRaises(NounLimit):
            graph.paths("pwn:3.0:07922764-n", max_steps=1)
        with self.assertRaises(ValueError):
            parse_noun_data(b"00000000 00 n 01 word 0 001 @ 00000040 n 0000 | example\n")

    def test_graph_ablation_and_evidence(self):
        for text, old, concept, obj in FRAMES:
            with self.subTest(text=text):
                a, b, c = (analyze(text, graph_profile=mode) for mode in "ABC")
                self.assertEqual((a.status, b.status, c.status), (old, old, "SUPPORTED"))
                self.assertEqual(a.frames, b.frames)
                self.assertTrue(b.graph_observations or old == "UNSUPPORTED")
                self.assertFalse(b.graph_inferences)
                frame, = c.frames
                self.assertIn(concept, (frame.concept, frame.predicate))
                self.assertEqual(frame.object, obj)
                proof, = c.graph_inferences
                self.assertEqual(proof.surface, obj)
                self.assertEqual(c.view.raw[slice(*proof.evidence.raw_span)], obj)
                self.assertTrue(proof.path)
        result = analyze(FRAMES[1][0], graph_profile="E")
        self.assertEqual(result.frames[0].polarity, "NEGATIVE")

    def test_competition_and_compatibility_controls(self):
        a = analyze("เขาดื่มน้ำอัดลม", graph_profile="C")
        self.assertEqual((a.status, a.frames), ("AMBIGUOUS", ()))
        self.assertEqual(len(a.selected_indices), 2)
        self.assertEqual(analyze("เขาดื่มเบียร์").status, "PARTIAL")
        self.assertEqual(analyze("เขากินกำไร").status, "UNSUPPORTED")
        for text, classes in BARE.items():
            with self.subTest(text=text):
                result = analyze(text, graph_profile="C")
                self.assertFalse(result.frames or result.graph_inferences)
                self.assertEqual({label for row in result.graph_observations if row.surface == text
                                  for label in row.classes}, classes)
        name = analyze("หนูชื่อแครอท ๓")
        self.assertFalse(name.graph_observations or name.graph_inferences or name.frames)

    def test_alternative_slots_and_planner(self):
        text = "คุณดื่มชาเย็นหรือน้ำชา"
        self.assertEqual(analyze(text, graph_profile="C").status, "UNSUPPORTED")
        a, b = (analyze(text, graph_profile=mode) for mode in "DE")
        self.assertEqual(a.frames, b.frames)
        self.assertEqual([frame.object for frame in b.frames], ["ชาเย็น", "น้ำชา"])
        self.assertTrue(all(frame.modality == "QUESTIONED" for frame in b.frames))
        self.assertIn("ผมเป็นโปรแกรม", b.plan.text)
        self.assertIn("ชาเย็น", b.plan.text)
        self.assertIn("น้ำชา", b.plan.text)
        self.assertNotEqual(a.plan, b.plan)

    def test_exhaustion_and_legacy_spellings(self):
        result = analyze("เขาดื่มโกโก้", graph_profile="C", budget=Budget(max_graph_steps=1))
        self.assertEqual((result.status, result.graph_limited, result.frames), ("ABSTAIN", True, ()))
        resolved = analyze("เขาดื่มน้ำชาแล้ว", graph_profile="E", budget=Budget(max_graph_steps=1))
        self.assertEqual((resolved.status, resolved.graph_limited), ("SUPPORTED", True))
        for text, canonical in (("พี่ดื่มชาเย็็นแล้ว", "ชาเย็น"), ("ทำไรอได้", "ไรได้")):
            a = analyze(text)
            self.assertEqual(a.view.raw, text)
            self.assertIn(canonical, {s.canonical for s in a.spelling if s.decision == "ACCEPTED"})
            self.assertFalse(a.graph_inferences)
