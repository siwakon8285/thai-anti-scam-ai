"""Independent R12 API, resource and semantic expectations."""

from concurrent.futures import ThreadPoolExecutor
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from experiments.thai_pilot import Budget, analyze


def fixture(*extra):
    return [
        {"type": "manifest", "schema": "thai-lexical-kb.1", "version": "fixture.1"},
        {"type": "source", "id": "fixture", "version": "1", "license": "Project-owned",
         "origin": "synthetic fixture authored in this repository", "review": "SYNTHETIC"},
        {"type": "lexeme", "id": "fruit", "canonical": "แตงโม", "kind": "NOUN", "source": "fixture"},
        {"type": "sense", "id": "fruit.food", "lexeme": "fruit", "status": "GROUNDED",
         "concept": "แตงโม", "definition": "ผลไม้ชนิดหนึ่ง", "arguments": []},
        {"type": "form", "surface": "แตงโม", "sense": "fruit.food", "register": "UNMARKED"},
        {"type": "form", "surface": "แตงโมจ้า", "sense": "fruit.food", "register": "CASUAL", "variant": "TEST_ALIAS"},
        {"type": "lexeme", "id": "info", "canonical": "ข่าวสาร", "kind": "NOUN", "source": "fixture"},
        {"type": "sense", "id": "info.unmapped", "lexeme": "info", "status": "LEXICAL_ONLY",
         "definition": "ข้อมูลที่สื่อออกไป"},
        {"type": "form", "surface": "ข่าวสาร", "sense": "info.unmapped", "register": "UNMARKED"},
        {"type": "relation", "concept": "แตงโม", "relation": "BROADER", "target": "ผลไม้"},
        {"type": "complement", "predicate": "EAT", "theme": "แตงโม", "result": "EAT"},
        *extra,
    ]


def stream(rows):
    return StringIO("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))


class R12Tests(unittest.TestCase):
    def test_lookup_and_polysemy(self):
        from experiments.thai_pilot.knowledge import default_knowledge
        kb = default_knowledge()
        self.assertIs(kb, default_knowledge())
        for word, kinds in (("ไร", {"NOUN", "WH"}), ("ได้", {"ABILITY", "ACQUIRE"}),
                            ("เป็น", {"COPULA", "SKILL"})):
            with self.subTest(word=word):
                entries = kb.exact(word)
                self.assertEqual({item.entry.kind for item in entries}, kinds)
                self.assertEqual(len({item.entry.sense_id for item in entries}), len(kinds))
                self.assertEqual(kb.sense(entries[0].entry.sense_id)[0], entries[0])
        self.assertEqual({r.entry.status for r in kb.exact("กิน")}, {"GROUNDED", "LEXICAL_ONLY"})
        self.assertIn("อารัย", {item.surface for item in kb.canonical("อะไร")})
        self.assertIn("อารัย", {item.surface for item in kb.orthographic_alternatives("อะไร")})
        self.assertEqual(kb.prefix("อะ", limit=1)[0].surface, "อะ")
        self.assertTrue(kb.lexical_class("AFFECT"))
        self.assertTrue(kb.semantic_concept("TIREDNESS"))
        self.assertEqual(kb.exact("ซ้บบรึ๊บ"), ())

    def test_normalized_resource_validation_and_index_reproducibility(self):
        from experiments.thai_pilot.knowledge import build_knowledge, default_knowledge, read_resource
        first = read_resource(stream(fixture()))
        second = read_resource(StringIO(first.to_jsonl()))
        self.assertEqual(first, second)
        base = default_knowledge()
        a, b = (build_knowledge(resource, base=base) for resource in (first, second))
        self.assertEqual(a.digest, b.digest)
        self.assertEqual(a.exact("แตงโม"), b.exact("แตงโม"))
        self.assertEqual(a.related_concepts("แตงโม")[0].target, "ผลไม้")
        e, = a.exact("ข่าวสาร")
        self.assertEqual((e.entry.status, e.entry.concept, e.entry.source), ("LEXICAL_ONLY", "", "fixture"))
        self.assertEqual(a.complements["EAT"]["แตงโม"], "EAT")
        with self.assertRaises(TypeError):
            a.complements["EAT"]["แตงโม"] = "DO"

    def test_nfc_provenance_and_alias_collisions(self):
        from experiments.thai_pilot.knowledge import build_knowledge, default_knowledge, read_resource
        extra = (
            {"type": "lexeme", "id": "shellfish", "canonical": "กุ้ง", "kind": "NOUN", "source": "fixture"},
            {"type": "sense", "id": "shellfish.base", "lexeme": "shellfish", "status": "LEXICAL_ONLY"},
            {"type": "form", "surface": "กุ้ง", "sense": "shellfish.base", "register": "UNMARKED"},
        )
        base = default_knowledge()
        kb = build_knowledge(read_resource(stream(fixture(*extra))), base=base)
        word, = kb.exact("กุ้ง")
        self.assertEqual((word.surface, word.entry.canonical), ("กุ้ง", "กุ้ง"))
        read = analyze("กุ้ง", knowledge=kb)
        evidence, = (edge.evidence for edge in read.lexemes if edge.entry.sense_id == "shellfish.base")
        self.assertEqual((read.view.raw, read.view.nfc, evidence.mapping),
                         ("กุ้ง", "กุ้ง", "COVERING"))
        duplicate = {**extra[-1], "surface": "กุ้ง"}
        with self.assertRaisesRegex(ValueError, "duplicate_normalized_form"):
            build_knowledge(read_resource(stream(fixture(*extra, duplicate))), base=base)

    def test_invalid_resources_are_rejected(self):
        from experiments.thai_pilot.knowledge import build_knowledge, default_knowledge, read_resource
        base = default_knowledge()
        invalid = (
            fixture(fixture()[4]),
            fixture({**fixture()[3], "id": "another"}),
            fixture({**fixture()[4], "surface": " แตงโม "}),
            fixture({**fixture()[10], "result": "UNREVIEWED"}),
            fixture({"type": "form", "surface": "ลม", "sense": "missing", "register": "UNMARKED"}),
            [*fixture()[:1], {**fixture()[1], "review": "PENDING"}, *fixture()[2:]],
            [*fixture()[:3], {**fixture()[3], "status": "LEXICAL_ONLY"}, *fixture()[4:]],
            [*fixture()[:2], {**fixture()[2], "canonical": "ไม่", "kind": "NEG"}, *fixture()[3:]],
        )
        for i, rows in enumerate(invalid):
            with self.subTest(case=i), self.assertRaises(ValueError):
                build_knowledge(read_resource(stream(rows)), base=base)
        with self.assertRaises(ValueError):
            read_resource(StringIO('{"type":"manifest","type":"source"}\n'))

    def test_grammar_and_spelling_use_same_snapshot(self):
        from experiments.thai_pilot.knowledge import build_knowledge, default_knowledge, read_resource
        resource = build_knowledge(read_resource(stream(fixture())), base=default_knowledge())
        for text, predicate in (("เขากินแตงโม", "EAT"), ("ฉันชอบแตงโม", "PREFER"), ("คุณมีแตงโมไหม", "POSSESS")):
            with self.subTest(text=text):
                result = analyze(text, knowledge=resource)
                self.assertEqual((result.status, result.frames[0].predicate, result.frames[0].object),
                                 ("SUPPORTED", predicate, "แตงโม"))
                self.assertFalse(result.spelling)
        self.assertNotEqual(analyze("ฉันชอบแตงโม").status, "SUPPORTED")
        repaired = analyze("เขากินแตงม", knowledge=resource)
        self.assertEqual(repaired.frames[0].object, "แตงโม")
        self.assertTrue(any(p.decision == "ACCEPTED" and p.edit.evidence.nfc_span == (9, 9)
                            for p in repaired.spelling))
        literal = analyze("ฉันชอบข่าวสาร", knowledge=resource)
        self.assertFalse(literal.frames)
        self.assertTrue(any(e.entry.status == "LEXICAL_ONLY" for e in literal.lexemes))
        self.assertFalse(any(p.decision == "ACCEPTED" for p in literal.spelling))

    def test_project_expansion_and_control_cases(self):
        cases = (
            ("ฉันกินกล้วย", "EAT", "กล้วย"),
            ("เขากินซุป", "EAT", "ซุป"),
            ("คุณดื่มนมไหม", "DRINK", "นม"),
            ("พี่วาดรูปแล้ว", "DRAW", "รูป"),
            ("พ่อไปห้องสมุด", "DESTINATION", "ห้องสมุด"),
            ("เมื่อกี้เขากังวล", "WORRY", None),
        )
        for text, concept, obj in cases:
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual((result.status, result.frames[0].concept, result.frames[0].object),
                                 ("SUPPORTED", concept, obj))
                self.assertFalse(result.spelling)
        for text in ("ผมชื่อกล้วย ๑๒๓", "กินเล่ม", "กินปากกา", "ฉันชื่อสวสดี", "กินข่าว", "เขากินเวลา"):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertFalse(any(p.decision == "ACCEPTED" for p in result.spelling))
                self.assertNotEqual(result.status, "SUPPORTED")
        idiom = analyze("เขากินเวลา")
        self.assertFalse(idiom.frames)
        self.assertTrue(any(edge.surface == "กินเวลา" and edge.entry.status == "LEXICAL_ONLY"
                            for edge in idiom.lexemes))
        x = analyze("ทำไรอได้")
        self.assertEqual(x.spelling[0].edit.evidence.raw_span, (4, 5))
        limited = analyze("ไรฝุ่น" * 8, budget=Budget(max_paths=2))
        self.assertEqual((limited.status, limited.frames, limited.spelling), ("ABSTAIN", (), ()))

    def test_cli_import_and_local_supplement(self):
        with TemporaryDirectory(dir=".") as directory:
            file = Path(directory) / "supplement.jsonl"
            source = stream(fixture()).getvalue()
            file.write_text(source, encoding="utf-8")
            base = [sys.executable, "-B", "-m", "experiments.thai_pilot"]
            imported = subprocess.run([base[0], "-B", "-m", "experiments.thai_pilot.knowledge_import",
                                       str(file)], check=True, capture_output=True, text=True)
            counted = json.loads(imported.stdout)
            self.assertEqual(counted["version"], "fixture.1")
            self.assertEqual(counted["supplement_forms"], 3)
            normalized = subprocess.run([base[0], "-B", "-m", "experiments.thai_pilot.knowledge_import",
                                         str(file), "--emit"], check=True, capture_output=True, text=True)
            extra = json.loads(normalized.stdout.splitlines()[0])
            self.assertEqual(extra["schema"], "thai-lexical-kb.1")
            pilot = subprocess.run([*base, "--lexicon", str(file)],
                                   input="/debug\n/json\nเขากินแตงโม\n/exit\n",
                                   check=True, capture_output=True, text=True)
            self.assertIn("fruit.food", pilot.stdout)
            self.assertIn("fixture", pilot.stdout)
            self.assertIn('"object": "แตงโม"', pilot.stdout)
            self.assertEqual(file.read_text(encoding="utf-8"), source)
            file.write_text('{"type":"manifest"}', encoding="utf-8")
            rejected = subprocess.run([*base, "--lexicon", str(file)], input="สวัสดี\n",
                                      capture_output=True, text=True)
            self.assertEqual(rejected.returncode, 2)
            self.assertNotIn("คุณ:", rejected.stdout)

    def test_read_only_lookup_reuse_across_threads(self):
        from experiments.thai_pilot.knowledge import default_knowledge
        kb = default_knowledge()
        samples = ("คุณชื่อไร", "เขากินกล้วย", "ทำไรอได้", "ไม่เหงาไหม", "ฉันชื่อเมฆ")
        expected = [analyze(text, knowledge=kb) for text in samples]
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(lambda text: analyze(text, knowledge=kb), samples * 5))
        self.assertEqual(results, expected * 5)
