"""Frozen R14 development oracle and resource safety controls."""
from dataclasses import replace
from io import StringIO
import json
import unittest

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.knowledge import (
    ConceptLimit, ConceptRelation, build_knowledge, semantic_knowledge,
)
from experiments.thai_pilot.semantics import MAPPINGS, read_mappings
from experiments.thai_pilot.wordnet import (
    WordNetLimit, bundled_wordnet, read_wordnet, synset_id,
)

# Expected results come from the paired contract and published OMW rows.
POSITIVE = (
    ("พี่ดื่มชาเย็นแล้ว", "UNSUPPORTED", "DRINK", "ชาเย็น", "aspect", "COMPLETED"),
    ("แม่ไม่ดื่มน้ำผลไม้", "UNSUPPORTED", "DRINK", "น้ำผลไม้", "polarity", "NEGATIVE"),
    ("เขากินก๋วยเตี๋ยว", "PARTIAL", "EAT", "ก๋วยเตี๋ยว", "polarity", "POSITIVE"),
    ("คุณมีชาเย็นไหม", "UNSUPPORTED", "POSSESS", "ชาเย็น", "modality", "QUESTIONED"),
    ("ฉันอยากได้ชาเย็น", "UNSUPPORTED", "DESIRE", "ชาเย็น", "modality", "DESIRED"),
    ("ชาเย็นดีไหม", "UNSUPPORTED", "ATTRIBUTE", "ชาเย็น", "modality", "QUESTIONED"),
    ("พรุ่งนี้พ่อไปพิพิธภัณฑ์", "UNSUPPORTED", "MOVE", "พิพิธภัณฑ์", "time", "FUTURE"),
    ("พี่ดื่มน้้ำชาแล้ว", "UNSUPPORTED", "DRINK", "น้ำชา", "aspect", "COMPLETED"),
)


class R14Tests(unittest.TestCase):
    def test_parser_domain_unicode_version_and_duplicates(self):
        source = ("# Thai Wordnet\ttha\thttp://example.org/\twordnet\n"
                  "00000001-n\tlemma\tกุ้ง\n00000001-n\tlemma\tกุ้ง\n"
                  "00000002-n\tlemma\tกุ้ง\n00000002-n\tlemma\tท\uf70e\n")
        dataset = read_wordnet(StringIO(source))
        self.assertEqual((dataset.records, dataset.rejected, dataset.duplicates), (4, 1, 1))
        self.assertEqual(dataset.snapshot.exact("กุ้ง"), ("00000001-n", "00000002-n"))
        with self.assertRaises(ValueError):
            read_wordnet(StringIO(source), wordnet_version="3.1")
        with self.assertRaises(ValueError):
            read_wordnet(StringIO(source + "00000002-n\thypernym\t00000001-n\n"))

    def test_official_polysemy_and_bounded_synset_members(self):
        index = bundled_wordnet()
        self.assertIs(index, bundled_wordnet())
        self.assertEqual(index.exact("โทรศัพท์"), ("00789448-v", "04401088-n"))
        self.assertEqual(len(index.exact("ตา")), 3)
        self.assertIn("โทรศัพท์", index.members(synset_id("04401088-n")))
        self.assertEqual(index.members(synset_id("00000000-n")), ())
        with self.assertRaises(WordNetLimit):
            index.members(synset_id("07575510-n"), max_steps=1)

    def test_paired_grounded_composition(self):
        for text, baseline, concept, obj, field, value in POSITIVE:
            with self.subTest(text=text):
                self.assertEqual(analyze(text, external_semantics=False).status, baseline)
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertIn(concept, (frame.predicate, frame.concept))
                self.assertEqual((frame.object, getattr(frame, field)), (obj, value))

    def test_mapping_relations_and_sense_arbitration(self):
        result = analyze("พี่ดื่มชาเย็นแล้ว")
        association, = (row for row in result.semantic_associations if row.surface == "ชาเย็น")
        self.assertEqual((association.synset_id, association.mapping, association.decision),
                         (synset_id("07934282-n"), "EXACT", "SELECTED_PROJECT_SENSE"))
        self.assertEqual([(e.concept, e.target) for e in result.concept_evidence],
                         [("ชาเย็น", "เครื่องดื่มเย็น"), ("เครื่องดื่มเย็น", "เครื่องดื่ม")])
        beer = analyze("เขาดื่มเบียร์")
        self.assertEqual(beer.status, "PARTIAL")
        self.assertIsNone(beer.frames[0].object)
        self.assertIn("BROADER", {row.mapping for row in beer.semantic_associations if row.surface == "เบียร์"})
        self.assertFalse(any(row.decision == "SELECTED_PROJECT_SENSE" for row in beer.semantic_associations))
        phone = analyze("โทรศัพท์")
        self.assertEqual({row.pos for row in phone.semantic_associations if row.surface == "โทรศัพท์"}, {"n", "v"})
        self.assertFalse(phone.frames)

    def test_no_unauthorized_inheritance_and_budget(self):
        knowledge = semantic_knowledge()
        self.assertIn("เครื่องดื่ม", knowledge.ancestors("ชาเย็น", max_steps=2))
        self.assertEqual(knowledge.ancestors("ห้องสมุด"), ())
        with self.assertRaises(ConceptLimit):
            knowledge.ancestors("ชาเย็น", max_steps=1)
        self.assertFalse(analyze("เขากินชาเย็น").frames)
        self.assertFalse(analyze("เขาทำก๋วยเตี๋ยว").frames)
        self.assertFalse(analyze("หนูชื่อชาเย็น ๒").semantic_associations)
        result = analyze("โทรศัพท์", budget=Budget(max_semantic_steps=1))
        self.assertTrue(result.semantic_limited)
        self.assertFalse(result.semantic_associations or result.frames)

    def test_reject_cyclic_or_dangling_class_edges(self):
        knowledge = semantic_knowledge()
        part = knowledge.resources[-1]
        baseline = analyze("ทำไรอได้", external_semantics=False)
        from experiments.thai_pilot.knowledge import pilot_knowledge
        for target, expected in (("ชาเย็น", "cyclic_concept_class"),
                                 ("UNKNOWN_TARGET", "invalid_concept_relation")):
            relation = ConceptRelation("เครื่องดื่ม", "IS_A", target)
            with self.assertRaisesRegex(ValueError, expected):
                build_knowledge(replace(part, relations=(*part.relations, relation)), base=pilot_knowledge())
        self.assertEqual(baseline, analyze("ทำไรอได้", external_semantics=False))

    def test_reject_dangling_or_conflicting_mapping(self):
        with MAPPINGS.open(encoding="utf-8") as stream:
            manifest = json.load(stream)
        first, *remaining = manifest["mappings"]
        for changed, expected in (({**first, "offset": "00000000-n"}, "unknown_association"),
                                  ({**first, "sense": "r14.missing"}, "invalid_grounded"),
                                  (first, "conflicting_concept_mapping")):
            rows = [first, *remaining, changed]
            data = StringIO(json.dumps({**manifest, "mappings": rows}))
            with self.assertRaisesRegex(ValueError, expected):
                read_mappings(data, bundled_wordnet(), semantic_knowledge())

    def test_competing_external_compound_keeps_known_lexical_parts(self):
        text = "เขาดื่มน้ำส้ม"
        result = analyze(text)
        self.assertEqual(result.status, "UNSUPPORTED")
        self.assertTrue({"น้ำ", "ส้ม"} <= {edge.surface for edge in result.lexemes if edge.entry.sense_id})
        ids = [row.synset_id for row in result.semantic_associations if row.surface == "น้ำส้ม"]
        self.assertEqual(ids, [synset_id("07828987-n"), synset_id("07924834-n")])
        self.assertFalse(result.frames)

    def test_spelling_provenance_and_frozen_controls(self):
        text = "พี่ดื่มน้้ำชาแล้ว"
        result = analyze(text)
        edit, = (row.edit for row in result.spelling if row.decision == "ACCEPTED")
        self.assertEqual((result.view.raw, edit.operation, edit.evidence.raw_span, edit.before),
                         (text, "DELETE", (8, 9), "้"))
        self.assertEqual(analyze("พี่ดื่มช้าเย็นแล้ว").frames, ())
        for text in ("เขาอ่านข่าว", "เขาเหงาหรือป่าว", "ทำไรอได้", "สวสดี"):
            with self.subTest(text=text):
                a = analyze(text, external_semantics=False)
                b = analyze(text)
                self.assertEqual(a, replace(b, semantic_associations=(), concept_evidence=(), semantic_limited=False))
