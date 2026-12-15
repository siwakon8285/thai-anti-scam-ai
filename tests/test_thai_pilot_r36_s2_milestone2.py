"""Resource-only and same-slice policy contrasts for public nested composition."""

from dataclasses import replace
from io import StringIO
from unittest import TestCase

from experiments.thai_pilot.grammar import ClauseCache
from experiments.thai_pilot.knowledge import Form, Resource, Sense, Source, Word, _build_snapshot, read_resource
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.orthography import view

from . import test_thai_pilot_r36_s2_grammar_composition as matrix


def link_snapshot(base, sense):
    origin = Source("m2.link", "1", "test-fixture", "Milestone 2 LINK", "SYNTHETIC")
    word = Word(sense.lexeme, "รวมทั้ง", "LINK", origin.id)
    resource = Resource("1", (origin,), (word,), (sense,), (Form(word.canonical, sense.id, "UNMARKED"),),
                        (), (), ())
    return _build_snapshot((*base.resources, read_resource(StringIO(resource.to_jsonl()))))


class Milestone2Tests(TestCase):
    def test_m2_r01_resource_only_coordination_link(self):
        base = foundation_knowledge()
        self.assertFalse(base.exact("รวมทั้ง"))
        lexical = Sense("m2.link.sense", "m2.link.word", "LEXICAL_ONLY", definition="เพิ่มอีกหนึ่งข้อความ")
        cause = replace(lexical, status="GROUNDED", concept="CAUSE")
        coordination = replace(lexical, status="GROUNDED", concept="COORDINATION")
        cases = tuple((sense, link_snapshot(base, sense)) for sense in (lexical, cause, coordination))
        text = "คุณไม่ดีรวมทั้งฉันดี"
        expected = matrix.quality("ADDRESSEE", "NEGATIVE"), matrix.quality("SPEAKER")
        for reverse in (False, True):
            for sense, knowledge in (cases[::-1] if reverse else cases):
                with self.subTest(reverse=reverse, status=sense.status, concept=sense.concept):
                    result = matrix.public(text, knowledge=knowledge, graph_profile="A")
                    entry, = knowledge.sense(sense.id)
                    cue, = (edge for edge in result.lexemes if edge.entry is entry.entry)
                    self.assertEqual((cue.surface, cue.evidence.nfc_span, cue.evidence.raw_span),
                                     ("รวมทั้ง", (8, 15), (8, 15)))
                    if sense is not coordination:
                        self.assertEqual((result.status, result.sufficiency.search), ("UNSUPPORTED", "COMPLETE"))
                        self.assertEqual((result.frames, result.relations, result.selected_indices), ((), (), ()))
                        continue
                    self.assertEqual((result.status, result.sufficiency.search), ("SUPPORTED", "COMPLETE"))
                    self.assertEqual(tuple(map(matrix.meaning, result.frames)), expected)
                    self.assertEqual(tuple(act.function for act in result.acts), ("STATE", "STATE"))
                    self.assertEqual(tuple(map(matrix.relation_shape, result.relations)), (matrix.COORDINATION,))
                    self.assertEqual((result.plan.strategy, len(result.plan._assessments)), ("ABSTAIN", 2))
                    selected, = result.selected_indices
                    for admission in result.plan._assessments:
                        self.assertEqual(admission.reason, "ACCEPTED")
                        self.assertIs(admission.proof.owner.candidate, result.candidates[selected])
                        binding, = admission.proof.relation_bindings
                        self.assertIs(binding.cue.entry, entry.entry)
                        self.assertIs(binding.relation.evidence, binding.cue.evidence)

    def test_m2_k01_shared_slice_isolated_across_parent_policies(self):
        knowledge = foundation_knowledge()

        def direct_pair(text, kind):
            return next(path for path in matrix.lexical_paths(view(text), knowledge)
                        if tuple(edge.entry.kind for edge in path) == ("PERSON", "NEG", "QUALITY",
                                                                       "LINK", "PERSON", "QUALITY")
                        and path[3].entry.concept == kind)

        allowed = direct_pair("เขาไม่ดีและผมดี", "COORDINATION")
        cause = (*allowed[:3], *direct_pair("เขาไม่ดีเพราะผมดี", "CAUSE")[3:])
        expected = matrix.quality("THIRD_PARTY", "NEGATIVE"), matrix.quality("SPEAKER")

        for ordered in ((allowed, cause), (cause, allowed)):
            cache = ClauseCache(32)
            for path in (*ordered, *ordered):
                with self.subTest(first=ordered[0][3].entry.concept, current=path[3].entry.concept):
                    result = matrix.local_parse(path, knowledge, clause_cache=cache)
                    if path is cause:
                        self.assertEqual(result, ())
                        continue
                    self.assertEqual(len(result), 1)
                    candidate, = result
                    self.assertEqual(tuple(map(matrix.meaning, candidate.frames)), expected)
                    self.assertIs(candidate.frames[0].evidence[0], allowed[0].evidence)
            self.assertGreaterEqual(cache.hits, 3)
