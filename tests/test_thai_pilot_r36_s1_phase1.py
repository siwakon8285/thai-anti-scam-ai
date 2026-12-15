"""Grammar-only transfer tests outside the frozen R35 and S1 matrices."""

from dataclasses import asdict, replace
import unittest

from experiments.thai_pilot import Budget
from experiments.thai_pilot.grammar import parse
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import build_lattice, paths
from experiments.thai_pilot.model import Act
from experiments.thai_pilot.orthography import view
from tests.test_thai_pilot_r36_s1 import MARKER, S1Assertions, replay, significant
from tests.thai_pilot_r36_s1_oracle import quality, role


LIMITS = Budget()


def compose(path):
    return parse(path, None, LIMITS.max_composition_steps, foundation_knowledge(), acquisition_desire=True,
                 modal_scopes=True, theme_alternatives=True, compositional=True, pragmatic=True,
                 conversation_foundation=True)


def source_paths(text):
    source = view(text)
    graph, _ = build_lattice(source, LIMITS.max_edges, foundation_knowledge())
    return source, tuple(paths(graph, len(source.nfc), LIMITS.max_paths))


class Phase1CompositionTests(S1Assertions):
    def composed(self, case):
        source, path = self.licensed_path(case)
        candidates = tuple(item for item in compose(path) if not item.unknown and item.frames)
        self.assertEqual(len(candidates), 1, "licensed path must compose a complete statement")
        owner, = candidates
        frame, = owner.frames
        self.assertEqual(owner.acts, (Act("STATE", (0, len(source.nfc))),))
        self.assertEqual(owner.rules.count(MARKER), int(case.assessment is not None))
        self.assert_statement_frame(frame, case, path)
        return frame

    def test_quality_transfer_across_subjects_and_polarity(self):
        for case in (
            quality("exploratory", "ฉันไม่ดี", "ฉัน", "SPEAKER", negative=True),
            quality("exploratory", "คุณดีครับ", "คุณ", "ADDRESSEE", particle="ครับ"),
            quality("exploratory", "เขาไม่ดีนะ", "เขา", "THIRD_PARTY", negative=True, particle="นะ"),
            quality("exploratory", "ขนมไม่ดี", "ขนม", negative=True),
        ):
            with self.subTest(text=case.text):
                self.composed(case)

    def test_quality_attaches_inside_role_complement_across_role_nouns(self):
        for case in (
            role("exploratory", "ผม เป็นครูดี", "ครู", modifier="POSITIVE"),
            role("exploratory", "ผมเป็นนักเรียนไม่ดี", "นักเรียน", modifier="NEGATIVE"),
            role("exploratory", "ผมไม่เป็นนักเรียน", "นักเรียน", negative=True),
        ):
            with self.subTest(text=case.text):
                self.composed(case)

    def test_clausal_and_complement_negation_have_different_owners(self):
        qualified = role("exploratory", "ผมเป็นนักศึกษาไม่ดี", "นักศึกษา", modifier="NEGATIVE")
        negated = role("exploratory", "ผมไม่เป็นนักศึกษา", "นักศึกษา", negative=True)
        modifier_frame = self.composed(qualified)
        clause_frame = self.composed(negated)
        modifier = asdict(modifier_frame)["assessment"]
        self.assertEqual((modifier_frame.polarity, modifier_frame.negates), ("POSITIVE", None))
        self.assertEqual(modifier["modifier_polarity"], "NEGATIVE")
        self.assertEqual((clause_frame.polarity, clause_frame.negates), ("NEGATIVE", "PREDICATE"))
        self.assertIsNone(asdict(clause_frame).get("assessment"))

    def test_colloquial_particles_and_spacing_preserve_assessment(self):
        for compact, variant in (
            (quality("exploratory", "ผมดี", "ผม", "SPEAKER"),
             quality("exploratory", "ผมดีอะ", "ผม", "SPEAKER", particle="อะ")),
            (quality("exploratory", "หนังสือดี", "หนังสือ"),
             quality("exploratory", "หนังสือ ดี", "หนังสือ")),
            (role("exploratory", "ผมเป็นครูดี", "ครู", modifier="POSITIVE"),
             role("exploratory", "ผม เป็นครูดี", "ครู", modifier="POSITIVE")),
        ):
            with self.subTest(text=variant.text):
                left, right = self.composed(compact), self.composed(variant)
                self.assertEqual(replace(left, evidence=(), register="UNMARKED"),
                                 replace(right, evidence=(), register="UNMARKED"))
                self.assertNotEqual(left.evidence, right.evidence)

    def test_role_particle_variants_use_the_same_modifier_scope(self):
        for text, particle, polarity in (
            ("ผมเป็นครูดีครับ", "ครับ", "POSITIVE"),
            ("ผมเป็นครูไม่ดีจ้า", "จ้า", "NEGATIVE"),
        ):
            with self.subTest(text=text):
                case = role("exploratory", text, "ครู", modifier=polarity)
                self.composed(replace(case, slots=(*case.slots, (particle, "PARTICLE"))))

    def test_competitor_order_preserves_licensed_frame_and_its_path(self):
        for text in ("คุณดีครับ", "ผมเป็นนักเรียนไม่ดี"):
            with self.subTest(text=text):
                source, alternatives = source_paths(text)
                self.assertGreater(len(alternatives), 1)
                self.assertNotEqual(alternatives, tuple(reversed(alternatives)))
                orders = []
                for ordered in (alternatives, tuple(reversed(alternatives))):
                    orders.append([(path, item) for path in ordered for item in compose(path)
                                   if MARKER in item.rules])
                self.assertEqual(len(orders[0]), 1)
                self.assertCountEqual(*orders)
                path, candidate = orders[0][0]
                frame, = candidate.frames
                self.assertEqual(frame.evidence, tuple(edge.evidence for edge in significant(path)))
                self.assertTrue(all(edge.evidence == source.span(edge.start, edge.end) for edge in path))

    def test_assessment_requires_a_grounded_quality_on_this_path(self):
        case = quality("exploratory", "เขาดี", "เขา", "THIRD_PARTY")
        _, path = self.licensed_path(case)
        self.assertTrue(any(MARKER in item.rules for item in compose(path)))
        subject, quality_edge = path
        for alternative in (
            replace(quality_edge, entry=replace(quality_edge.entry, status="LEXICAL_ONLY")),
            replace(quality_edge, entry=replace(quality_edge.entry, status="ASSOCIATED_ONLY")),
            replace(quality_edge, transform="SPELLING_EDIT"),
        ):
            with self.subTest(status=alternative.entry.status, transform=alternative.transform):
                self.assertFalse(any(MARKER in item.rules for item in compose((subject, alternative))))

    def test_out_of_scope_readings_do_not_become_assessments(self):
        for text in ("ดี", "หนังสือคับ", "ผมสูง", "ผมเป็นคนดี", "ผมว่าเขาดี", "ผมเป็นซอกแซก",
                     "ไม่ดีเลย", "ผมเปนครู", "ผมดีปะ", "ผมไม่เป็นครูดี",
                     "เขาพูดว่า“ผมไม่ดี”", "ถ้าหนังสือไม่ดี ผมจะดีใจมาก", "ผมไปตลาด. เขาดี"):
            with self.subTest(text=text):
                result = replay(text)
                self.assertEqual((result.status, result.frames, result.selected_indices), ("UNSUPPORTED", (), ()))
                self.assertFalse(any(MARKER in owner.rules for owner in result.candidates))

    def test_legacy_skill_and_permission_keep_their_readings(self):
        for text, status, predicates in (
            ("คุณเขียนจดหมายเป็นไหม", "SUPPORTED", {"SKILL"}),
            ("อ่านข่าวได้ไหม", "AMBIGUOUS", {"SKILL", "PERMISSION"}),
        ):
            with self.subTest(text=text):
                result = replay(text)
                self.assertEqual(result.status, status)
                owners = tuple(result.candidates[i] for i in result.selected_indices)
                self.assertEqual({frame.predicate for item in owners for frame in item.frames}, predicates)
                self.assertTrue(all(MARKER not in item.rules for item in owners))
