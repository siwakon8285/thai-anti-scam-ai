"""Frozen tests for the R13 vocabulary and evidence boundary."""
from dataclasses import replace
import unittest

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.knowledge import default_knowledge
from experiments.thai_pilot.vocabulary import (
    WORD_LIST, bundled_vocabulary, index_sha256, parse_word_list, validate_word_list,
)


CASES = (
    ("จักรยาน", "UNSUPPORTED"), ("เขามีโทรศัพท์", "UNSUPPORTED"),
    ("นาฬิกา", "UNSUPPORTED"), ("จักรยานต์", "UNSUPPORTED"),
    ("เขาล้างจาน", "SUPPORTED"), ("สวสดี", "SUPPORTED"),
    ("ทำไรอได้", "SUPPORTED"), ("ไปสอปมา", "SUPPORTED"),
    ("วันนี้กังวลซั่บบรึ๊บ", "PARTIAL"), ("อ่านข่าวได้ไหม", "AMBIGUOUS"),
    ("ผมชื่อจักรยาน ๑๒๓", "UNSUPPORTED"), ("พรุ่งนี้เขากินข้าว", "SUPPORTED"),
)


class R13Tests(unittest.TestCase):
    def test_import_counts_and_nfc(self):
        raw = "กุ้ง\nกุ้ง\n\nไทย1\n  ข้าว  \nข้าว\nก\x00า\n".encode()
        source = parse_word_list(raw)
        self.assertEqual(source.words, ("กุ้ง", "ข้าว"))
        self.assertEqual((source.records, source.empty, source.rejected, source.duplicates), (7, 1, 2, 2))
        with self.assertRaises(UnicodeError):
            parse_word_list(b"\xff")
        self.assertIs(bundled_vocabulary(), bundled_vocabulary())

    def test_paired_semantic_projection(self):
        kb = default_knowledge()
        for word, expected in CASES:
            with self.subTest(word=word):
                a = analyze(word, knowledge=kb, external_vocabulary=False)
                b = analyze(word, knowledge=kb)
                self.assertEqual(a.status, expected)
                self.assertEqual(a, replace(b, vocabulary=(), vocabulary_hints=(), vocabulary_limited=False))

    def test_manifest_digest_prefix_and_invalid_input(self):
        raw = WORD_LIST.read_bytes()
        resource = validate_word_list(raw)
        self.assertEqual((resource.records, len(resource.words)), (62109, 60965))
        self.assertEqual(index_sha256(resource.words),
                         "a4a4aebfdd07eac35988d7c9d479e0970c0f98eb1c244168707b12dec9ec87a3")
        with self.assertRaisesRegex(ValueError, "source_mismatch"):
            validate_word_list(raw + b"\n")
        index = bundled_vocabulary()
        self.assertIn("จักรยาน", index.prefix("จักรยาน"))
        self.assertTrue(all(word.startswith("จักรยาน") for word in index.prefix("จักรยาน")))
        self.assertEqual(index.prefix("จักรยาน", limit=0), ())

    def test_recognition_and_hint_are_not_senses(self):
        a = analyze("จักรยาน")
        self.assertIn(("จักรยาน", (0, 7), "L1"), [(row.surface, row.evidence.nfc_span, row.level) for row in a.vocabulary])
        self.assertFalse(a.frames or a.vocabulary_hints)
        self.assertTrue(all(row.decision == "REJECTED" for row in a.spelling))
        b = analyze("จักรยานต์")
        hint, = (row for row in b.vocabulary_hints if row.surface == "จักรยาน")
        self.assertEqual((hint.operation, hint.before, hint.after), ("DELETE_CLUSTER", "ต์", ""))
        self.assertEqual((hint.evidence.nfc_span, hint.evidence.raw_span, hint.evidence.mapping),
                         ((7, 9), (7, 9), "EXACT"))
        self.assertFalse(b.frames)
        self.assertTrue(all(row.decision == "REJECTED" for row in b.spelling))
        self.assertTrue(any(row.surface == "โทรศัพท์" for row in analyze("เขามีโทรศัพท์").vocabulary))
        self.assertIn(("นาฬิกา", (0, 6)),
                      {(row.surface, row.evidence.nfc_span) for row in analyze("นาฬิกา").vocabulary})
        wash = analyze("เขาล้างจาน")
        self.assertIn("ล้างจาน", {row.surface for row in wash.vocabulary})
        selected, = wash.selected_indices
        self.assertEqual(tuple(edge.surface for edge in wash.candidates[selected].lexical_path),
                         ("เขา", "ล้าง", "จาน"))
        self.assertFalse(analyze("ผมชื่อจักรยาน ๑๒๓").vocabulary)

    def test_budget_and_new_grounded_nouns(self):
        a = analyze("จักรยาน", budget=Budget(max_vocabulary_steps=1))
        self.assertTrue(a.vocabulary_limited)
        self.assertEqual((a.status, a.vocabulary, a.vocabulary_hints), ("UNSUPPORTED", (), ()))
        self.assertEqual(analyze("ไรฝุ่น" * 10, budget=Budget(max_paths=2)).status, "ABSTAIN")
        for text, concept, obj in (("เขากินขนมปัง", "EAT", "ขนมปัง"),
                                   ("พี่ดื่มน้ำชา", "DRINK", "น้ำชา"),
                                   ("พ่อไปสวนสาธารณะ", "DESTINATION", "สวนสาธารณะ")):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual((result.status, result.frames[0].concept, result.frames[0].object),
                                 ("SUPPORTED", concept, obj))
                self.assertFalse(any(row.surface == obj for row in result.vocabulary))

    def test_name_payload_excluded_from_external_diagnostics(self):
        for text in ("หนูชื่อมะม่วง ๒", " กระผม ชื่อจักรยาน", "ข้าพเจ้าชื่อโทรศัพท์"):
            with self.subTest(text=text):
                a = analyze(text, external_vocabulary=False)
                b = analyze(text)
                self.assertEqual(a, b)
                self.assertFalse(b.vocabulary or b.vocabulary_hints)
