"""Test-first contract for public assessment composition and its typed handoffs."""

from dataclasses import replace
from io import StringIO
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.assessment_binding import AssessmentProposal, admit_assessment
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.grammar import ClauseCache, _argument_fragment, _sequence, clause_link_allowed, parse
from experiments.thai_pilot.knowledge import Form, Resource, Sense, Source, Word, _build_snapshot, read_resource
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import Lexeme, build_lattice, edge_is_issued, paths
from experiments.thai_pilot.model import Act, Budget, Relation, UnresolvedReference
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.phrases import NominalPhrase, PhrasePart
from experiments.thai_pilot.realization import assessment_clause
from experiments.thai_pilot.resources import Entry
from experiments.thai_pilot.source_binding import AnalysisOrigin, AnalysisSources, owner_invocation
from experiments.thai_pilot.vocabulary import bundled_vocabulary
from thai_ai import conversation

from ._pilot_provenance_fixtures import (
    analyze_equal_paths, assert_issued_path, offer_owned_readings, owned_projection, reissued_peer,
)
from .test_thai_pilot_r36_s2_evidence_repair import project
from .test_thai_pilot_r36_s2_final_integrity import relation_reading
from .test_thai_pilot_r36_s2_phase1 import ambiguity_fixture, arbitrate, lexical_path, negative_third_party


REALIZER = "experiments.thai_pilot.planner.assessment_clause"
DIRECT = ("DIRECT", "ASSERTED")
COORDINATION = ("COORDINATION", None, 0, 1)
INDEPENDENT = ("DISCOURSE_BOUNDARY", "INDEPENDENT", 0, 1)
CAUSE = ("CAUSE", None, 1, 0)
PERIOD_PAIR = "เขาไม่ดี. ผมเป็นครู"
LINK_PAIR = "เขาไม่ดี และผมเป็นครู"
TWO_ASSESSMENTS = "เขาไม่ดีและผมดี"
PARTIAL_PAIR = "เขาไม่ดี. ผมไปร้านกาแฟมา"
PARTIAL_REVERSE = "ผมไปร้านกาแฟมา. เขาไม่ดี"
TRANSFER_SENSE = "gc.suphap"


def quality(target, polarity="POSITIVE", *, sense="s.127", noun=False):
    return (
        "ATTRIBUTE", "QUALITY", None, target if noun else None, *DIRECT, polarity,
        "PREDICATE" if polarity == "NEGATIVE" else None,
        ("CLAUSE_PREDICATE", None if noun else target, sense, None),
    )


def role(holder, title, polarity="POSITIVE", *, modifier=None, sense="s.127"):
    return (
        "ATTRIBUTE", "ROLE", holder, title, *DIRECT, polarity,
        "PREDICATE" if polarity == "NEGATIVE" else None,
        ("ROLE_COMPLEMENT", None, sense, modifier) if modifier is not None else None,
    )


def meaning(frame):
    slots = frame.assessment
    return (
        frame.predicate, frame.concept, frame.actor, frame.object, frame.scope, frame.modality,
        frame.polarity, frame.negates,
        (slots.attachment, slots.person, slots.quality_sense_id, slots.modifier_polarity) if slots else None,
    )


def relation_shape(relation):
    return relation.kind, relation.qualifier, relation.source, relation.target


def public(text, **options):
    return pilot.analyze(text, conversation_foundation=True, compositional=True, **options)


def local_parse(path, knowledge, **options):
    return parse(path, None, 200, knowledge, conversation_foundation=True, compositional=True, **options)


def lexical_paths(source, knowledge):
    graph, _ = build_lattice(source, Budget().max_edges, knowledge)
    return tuple(
        tuple(edge for edge in path if edge.entry.kind != "SPACE")
        for path in paths(graph, len(source.nfc), Budget().max_paths)
    )


def sequence_probe(source, knowledge, *, fragment=False):
    """Supply direct clause readings to the real sequence builder in isolation."""
    def recognize(start, end):
        return bundled_vocabulary().contains(source.nfc[start:end])

    def clause_readings(part, _scope, _cue):
        return local_parse(part, knowledge) or (
            _argument_fragment(part, knowledge, True, recognize) if fragment else ()
        )

    for path in lexical_paths(source, knowledge):
        for record in _sequence(path, lambda: None, clause_readings, clausal=fragment):
            yield replace(record, lexical_path=path)


def offer_readings(source, *records):
    """Inject typed Grammar output while keeping the real lattice for fallback diagnostics."""
    by_path = {id(record.lexical_path): record for record in records}
    if len(by_path) != len(records):
        raise ValueError("Each fixture reading needs its own path")

    def grammar(path, *_args, **_kwargs):
        record = by_path.get(id(path))
        return (record,) if record is not None else ()

    with (patch.object(pilot, "paths", return_value=tuple(record.lexical_path for record in records)),
          patch.object(pilot, "parse", side_effect=grammar)):
        return public(source.raw, graph_profile="A")


def typed_partial():
    """Independent oracle for the clause whose argument has no licensed nominal head."""
    source = view(PARTIAL_PAIR)
    original = negative_third_party(source, object()).record
    marks = (
        Lexeme(".", Entry(".", "PUNCTUATION", "."), source.span(8, 9)),
        Lexeme("ร้า", Entry("", "UNKNOWN", ""), source.span(14, 17)),
        Lexeme("น", Entry("", "UNKNOWN", ""), source.span(17, 18)),
        Lexeme("กาแฟ", foundation_knowledge().sense("s.140")[0].entry, source.span(18, 22)),
    )
    cue, first, second, known = marks
    phrase = NominalPhrase(None, (PhrasePart("UNRESOLVED", (first, second)), PhrasePart("LEXICAL", (known,))))
    fragment = UnresolvedReference("DESTINATION", tuple(edge.evidence for edge in marks[1:]), phrase=phrase)
    space = Lexeme(" ", Entry("", "SPACE", ""), source.span(9, 10))
    motion = lexical_path(source, 10, ("PERSON", "ผม", 2), ("MOVE", "ไป", 2))
    aspect, = lexical_path(source, 22, ("ASPECT", "มา", 2))
    frame = replace(original.frames[0], evidence=(*original.frames[0].evidence, cue.evidence))
    return source, replace(
        original, frames=(frame,), acts=(Act("STATE", (0, 9)), Act("PARTIAL_ARGUMENT", (10, 24))),
        unknown=((10, 24),), lexical_path=(*original.lexical_path, cue, space, *motion, first, second, known, aspect),
        relations=(Relation("DISCOURSE_BOUNDARY", 0, 1, cue.evidence, "INDEPENDENT"),),
        references=(fragment,),
    )


def admitted_partial_fixture():
    result = public(PARTIAL_PAIR, knowledge=foundation_knowledge())
    index, = result.selected_indices
    sources = result._sources
    owner, = sources.select((result.candidates[index],)).admitted_owners(result.view)
    return owner, sources


def admitted_partial_peers():
    first_owner, _ = admitted_partial_fixture()
    origin = first_owner.origin
    knowledge = owner_invocation(first_owner).snapshot
    first = first_owner.candidate
    path = first.lexical_path
    # A fresh parse keeps the same issued path and produces distinct Frame and Relation records.
    peer, = parse(path, None, Budget().max_composition_steps, knowledge, clausal=True,
                  conversation_foundation=True, compositional=True, pragmatic=True, analysis_origin=origin)
    rejections = set()
    second_owner = pilot._registered_reading(origin, peer, path, rejections)
    if second_owner is None:
        raise ValueError(f"Could not register the partial fixture peer: {sorted(rejections)}")
    second = second_owner.candidate
    sources = AnalysisSources.capture(origin, (first, second))
    return origin.view, first, second, sources


def transfer_resources():
    lexeme_id = "gc.word.suphap"
    origin = Source("gc.test", "1", "test-fixture", "R36-S2 GC-I03", "SYNTHETIC")
    lexical = Sense(TRANSFER_SENSE, lexeme_id, "LEXICAL_ONLY", definition="สุภาพ")
    resource = Resource(
        "1", (origin,), (Word(lexeme_id, "สุภาพ", "QUALITY", origin.id),), (lexical,),
        (Form("สุภาพ", TRANSFER_SENSE, "UNMARKED"),), (), (), (),
    )
    pair = resource, replace(resource, senses=(replace(lexical, status="GROUNDED", concept="QUALITY"),))
    # Round-trip through the resource schema. The actual knowledge compiler is used for both arms.
    return tuple(read_resource(StringIO(item.to_jsonl())) for item in pair)


class GrammarCompositionTests(TestCase):
    def assert_verdict(self, result, expected, search="COMPLETE"):
        self.assertEqual((result.status, result.sufficiency.search), (expected, search),
                         {"stages": result.recovery, "issues": result.issues, "unknown": result.unknown,
                          "confirmed_frames": tuple(meaning(f) for f in result.frames), "plan": result.plan.strategy})

    def assert_unsupported(self, result):
        self.assert_verdict(result, "UNSUPPORTED")
        self.assertEqual((result.frames, result.relations, result.selected_indices, result.plan.basis), ((),) * 4)
        self.assertEqual(result.plan.strategy, "UNSUPPORTED")

    def assert_edge(self, result, span, surface, kind, *, sense=None, raw=None, status="GROUNDED"):
        raw = span if raw is None else raw
        matches = [edge for edge in result.lexemes if edge.evidence.nfc_span == span
                   and edge.surface == surface and edge.entry.kind == kind and edge.entry.status == status
                   and (sense is None or edge.entry.sense_id == sense)]
        self.assertTrue(matches, (surface, kind, span, sense, status))
        for edge in matches:
            self.assertEqual(edge.evidence.raw_span, raw)
            self.assertEqual(edge.evidence, result.view.span(*span))
        return matches

    def assert_owned_relation(self, result, record, relation, owner, proof=None):
        self.assertIs(owner.origin.view, result.view)
        self.assertIs(owner.candidate, record)
        self.assertTrue(any(item is relation for item in record.relations))
        cue, = (item for item in record.lexical_path if item.evidence is relation.evidence)
        self.assertEqual(cue.evidence, result.view.span(*cue.evidence.nfc_span))
        if proof is not None:
            link, = proof.relation_bindings
            self.assertIs(link.relation, relation)
            self.assertIs(link.cue, cue)
            self.assertIs(link.source, record.acts[relation.source])
            self.assertIs(link.target, record.acts[relation.target])
            self.assertIs(proof.owner, owner)
            self.assertTrue(any(item is proof.frame for item in record.frames))
        return cue

    def assert_assessment_plan(self, result, strategy, expected_count):
        self.assertEqual(result.plan.strategy, strategy)
        self.assertEqual(len(result.plan._assessments), expected_count)
        owners = tuple(result._sources.registered_owner(result.candidates[i]) for i in result.selected_indices)
        proofs = []
        for admission in result.plan._assessments:
            self.assertEqual(admission.reason, "ACCEPTED")
            proof = admission.proof
            record = proof.owner.candidate
            self.assertTrue(any(owner is proof.owner for owner in owners))
            for slot, kind in (("subject", None), ("quality", "QUALITY"), ("negation", "NEG"),
                               ("copula", "COPULA"), ("role_head", "ROLE_NOUN")):
                ref = getattr(proof.frame.assessment.evidence_refs, slot)
                if ref is not None:
                    edge = proof.resolve("assessment.evidence_refs." + slot)
                    self.assertIs(edge.evidence, proof.frame.evidence[ref])
                    self.assertTrue(any(item is edge for item in record.lexical_path))
                    if kind is not None:
                        self.assertEqual(edge.entry.kind, kind)
            if record.relations:
                self.assert_owned_relation(result, record, record.relations[0], proof.owner, proof)
            proofs.append(proof)
        if strategy in ("ACKNOWLEDGE_SCOPED", "ACKNOWLEDGE_ENTITY"):
            self.assertEqual(result.plan.basis, proofs[0].paths)
        return proofs

    def assert_composite(self, result, expected_frames, *, relation=COORDINATION, proof_count=1):
        self.assert_verdict(result, "SUPPORTED")
        self.assertEqual(tuple(map(meaning, result.frames)), expected_frames)
        self.assertEqual(tuple(act.function for act in result.acts), ("STATE", "STATE"))
        self.assertEqual(tuple(map(relation_shape, result.relations)), (relation,))
        self.assertEqual(len(result.selected_indices), 1)
        self.assert_assessment_plan(result, "ABSTAIN", proof_count)

    def assert_partial(self, result, *, reverse=False):
        fragment, cue = ((0, 14), (14, 15)) if reverse else ((10, 24), (8, 9))
        self.assert_verdict(result, "PARTIAL")
        self.assertEqual(tuple(map(meaning, result.frames)), (quality("THIRD_PARTY", "NEGATIVE"),))
        expected_acts = ("PARTIAL_ARGUMENT", "STATE") if reverse else ("STATE", "PARTIAL_ARGUMENT")
        self.assertEqual(tuple(act.function for act in result.acts), expected_acts)
        self.assertEqual(result.unknown, (fragment,))
        self.assertEqual(tuple(map(relation_shape, result.relations)), (INDEPENDENT,))
        proof, = self.assert_assessment_plan(result, "ACKNOWLEDGE_SCOPED", 1)
        self.assertEqual(proof.clause.function, "STATE")
        self.assertEqual(proof.relation_bindings[0].cue.evidence.nfc_span, cue)
        ref, = proof.owner.candidate.references
        self.assertEqual((ref.role, ref.status, ref.lexical_class, ref.phrase.head),
                         ("DESTINATION", "UNRESOLVED", None, None))
        self.assertTrue(all(any(edge.evidence is piece for edge in proof.owner.candidate.lexical_path)
                            for piece in ref.evidence))

    def test_gc_a01_standalone_typed_assessments(self):
        cases = (
            ("เขาไม่ดี", quality("THIRD_PARTY", "NEGATIVE"), (6, 8), (3, 6), "ACKNOWLEDGE_SCOPED"),
            ("ผมดี", quality("SPEAKER"), (2, 4), None, "ACKNOWLEDGE_ENTITY"),
            ("หนังสือไม่ดี", quality("หนังสือ", "NEGATIVE", noun=True), (10, 12), (7, 10), "ACKNOWLEDGE_SCOPED"),
            ("เขาเป็นครูไม่ดี", role("THIRD_PARTY", "ครู", modifier="NEGATIVE"),
             (13, 15), (10, 13), "ACKNOWLEDGE_ENTITY"),
        )
        for text, expected, quality_span, neg_span, strategy in cases:
            with self.subTest(text=text):
                result = public(text)
                self.assert_edge(result, quality_span, "ดี", "QUALITY", sense="s.127")
                if neg_span:
                    self.assert_edge(result, neg_span, "ไม่", "NEG")
                self.assert_verdict(result, "SUPPORTED")
                self.assertEqual(tuple(map(meaning, result.frames)), (expected,))
                self.assertEqual(tuple(act.function for act in result.acts), ("STATE",))
                self.assertFalse(result.relations)
                self.assert_assessment_plan(result, strategy, 1)

    def test_gc_a02_legacy_noun_and_bare_role(self):
        cases = (
            ("หนังสือดี", ("ATTRIBUTE", "QUALITY", None, "หนังสือ", *DIRECT, "POSITIVE", None, None)),
            ("ผมไม่เป็นครู", role("SPEAKER", "ครู", "NEGATIVE")),
        )
        for text, expected in cases:
            with self.subTest(text=text):
                result = public(text)
                self.assert_verdict(result, "SUPPORTED")
                self.assertEqual(tuple(map(meaning, result.frames)), (expected,))
                self.assertFalse(result.relations)
                self.assertFalse(result.plan._assessments)
                if expected[6] == "NEGATIVE":
                    self.assert_edge(result, (2, 5), "ไม่", "NEG")
                    self.assert_edge(result, (5, 9), "เป็น", "COPULA")

    def test_gc_b01_boundary_and_grounded_link(self):
        cases = (
            (PERIOD_PAIR, (8, 9), ".", "PUNCTUATION", None, ((0, 9), (10, 19)), "หนังสือดี. ผมเป็นครู"),
            (LINK_PAIR, (9, 12), "และ", "LINK", "s.096", ((0, 8), (12, 21)), "หนังสือดี และผมเป็นครู"),
        )
        expected = quality("THIRD_PARTY", "NEGATIVE"), role("SPEAKER", "ครู")
        knowledge = foundation_knowledge()
        for text, span, word, kind, sense, acts, legacy in cases:
            with self.subTest(route="public", text=text):
                result = public(text)
                self.assert_edge(result, span, word, kind, sense=sense)
                self.assert_composite(result, expected)
                self.assertEqual(tuple(act.span for act in result.acts), acts)
            with self.subTest(route="legacy public control", text=legacy):
                result = public(legacy)
                self.assert_verdict(result, "SUPPORTED")
                self.assertEqual(tuple(act.function for act in result.acts), ("STATE", "STATE"))
                self.assertEqual(tuple(map(relation_shape, result.relations)), (COORDINATION,))
                self.assertTrue(all(frame.assessment is None for frame in result.frames))
                self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_COMPOSITE")
            with self.subTest(route="sequence probe and permutation", text=text):
                original_parse = pilot.parse
                register = pilot._registered_reading
                for invalid_first in (False, True):
                    observed = []
                    denied = []

                    def register_control(origin, candidate, path, rejections):
                        owner = register(origin, candidate, path, rejections)
                        if owner is None:
                            denied.append(tuple(sorted(rejections)))
                        return owner

                    def offer(path, *args, **options):
                        readings = original_parse(path, *args, **options)
                        if not any(tuple(map(relation_shape, item.relations)) == (COORDINATION,)
                                   for item in readings):
                            return readings
                        record, = readings
                        origin = options["analysis_origin"]
                        self.assertTrue(all(edge_is_issued(edge, origin.view, options["knowledge"]) for edge in path))
                        relation, = record.relations
                        donor = replace(record, relations=(replace(relation, evidence=replace(relation.evidence)),))
                        observed.append((record, donor, path, origin))
                        return (donor, record) if invalid_first else (record, donor)

                    with (patch.object(pilot, "parse", side_effect=offer),
                          patch.object(pilot, "_registered_reading", side_effect=register_control)):
                        selected = public(text, knowledge=knowledge, graph_profile="A")
                    (record, donor, path, origin), = observed
                    self.assertEqual(tuple(map(meaning, record.frames)), expected)
                    self.assertEqual(tuple(act.span for act in record.acts), acts)
                    relation, = record.relations
                    cue, = (edge for edge in path if edge.evidence is relation.evidence)
                    self.assertEqual((cue.surface, cue.entry.kind, cue.evidence.nfc_span, cue.evidence.raw_span),
                                     (word, kind, span, span))
                    self.assertEqual(relation_shape(relation), COORDINATION)
                    self.assert_composite(selected, expected)
                    proof, = self.assert_assessment_plan(selected, "ABSTAIN", 1)
                    owner = proof.owner
                    assert_issued_path(owner, origin=origin, source=selected.view)
                    self.assertIs(owner.candidate.lexical_path, path)
                    self.assertIs(proof.relation_bindings[0].relation, relation)
                    self.assertEqual(denied, [("FOREIGN_RELATION_EVIDENCE",)])
                    ordered = (donor, owner.candidate) if invalid_first else (owner.candidate, donor)
                    fixed_result = project(selected.view, ordered, owner.candidate, sources=selected._sources,
                                           indices=(1,) if invalid_first else (0,))
                    fixed, = self.assert_assessment_plan(fixed_result, "ABSTAIN", 1)
                    self.assertIs(fixed.owner, owner)
                    self.assertIs(fixed.relation_bindings[0].relation, relation)
        with self.subTest(route="punctuation without clause readings"):
            self.assertEqual(tuple(sequence_probe(view("เขาไม่ดี. ซซซ"), knowledge)), ())

    def test_gc_b02_two_assessments_keep_separate_neg_operands(self):
        expected = quality("THIRD_PARTY", "NEGATIVE"), quality("SPEAKER")
        result = public(TWO_ASSESSMENTS)
        self.assert_edge(result, (8, 11), "และ", "LINK", sense="s.096")
        self.assert_edge(result, (13, 15), "ดี", "QUALITY", sense="s.127")
        self.assert_composite(result, expected, proof_count=2)

    def test_gc_b03_share_is_not_a_partial_argument(self):
        with self.subTest(route="standalone"):
            result = public("ผมไปตลาด")
            self.assert_verdict(result, "SUPPORTED")
            self.assertEqual(tuple((f.predicate, f.concept, f.object) for f in result.frames),
                             (("MOVE", "DESTINATION", "ตลาด"),))
            self.assertEqual(tuple((act.function, act.span) for act in result.acts), (("SHARE", (0, 8)),))
        with self.subTest(route="composite"):
            result = public("ผมไปตลาด. เขาดี")
            self.assert_edge(result, (8, 9), ".", "PUNCTUATION")
            self.assert_unsupported(result)

    def test_gc_c01_public_and_isolated_argument_composition(self):
        knowledge = foundation_knowledge()
        with self.subTest(route="standalone fragment control"):
            result = public("ผมไปร้านกาแฟมา")
            self.assert_verdict(result, "PARTIAL")
            candidate = result.candidates[result.selected_indices[0]]
            self.assertEqual(tuple(act.function for act in candidate.acts), ("PARTIAL_ARGUMENT",))
            self.assertEqual((candidate.frames, candidate.relations), ((), ()))
            ref, = candidate.references
            self.assertEqual((ref.role, ref.status, ref.phrase.head), ("DESTINATION", "UNRESOLVED", None))
            self.assertEqual(result.plan.strategy, "CLARIFY_PHRASE_ROLE")
        for text, reverse in ((PARTIAL_PAIR, False), (PARTIAL_REVERSE, True)):
            start = 4 if reverse else 14
            with self.subTest(route="public", reverse=reverse):
                result = public(text)
                self.assertTrue(any(match.evidence.nfc_span == (start, start + 8)
                                    for match in result.vocabulary))
                self.assertFalse(knowledge.exact("ร้านกาแฟ"))
                self.assertFalse(knowledge.exact("ร้าน"))
                self.assert_edge(result, (start + 4, start + 8), "กาแฟ", "NOUN", sense="s.140")
                self.assert_partial(result, reverse=reverse)
            with self.subTest(route="sequence probe before B1", reverse=reverse):
                source = view(text)
                record, = (item for item in sequence_probe(source, knowledge, fragment=True)
                           if item.relations and relation_shape(item.relations[0]) == INDEPENDENT)
                self.assertEqual(tuple(map(meaning, record.frames)), (quality("THIRD_PARTY", "NEGATIVE"),))
                self.assertEqual(tuple(act.function for act in record.acts),
                                 ("PARTIAL_ARGUMENT", "STATE") if reverse else ("STATE", "PARTIAL_ARGUMENT"))
                ref, = record.references
                self.assertEqual((ref.role, ref.status, ref.lexical_class, ref.phrase.head),
                                 ("DESTINATION", "UNRESOLVED", None, None))
                offsets = ((start, start + 3), (start + 3, start + 4), (start + 4, start + 8))
                self.assertEqual(tuple(piece.nfc_span for piece in ref.evidence), offsets)
                self.assertEqual(tuple(piece.raw_span for piece in ref.evidence), offsets)
                edges = [next(edge for edge in record.lexical_path if edge.evidence is piece)
                         for piece in ref.evidence]
                self.assertEqual(tuple((edge.surface, edge.entry.kind, edge.entry.sense_id) for edge in edges),
                                 (("ร้า", "UNKNOWN", ""), ("น", "UNKNOWN", ""), ("กาแฟ", "NOUN", "s.140")))
                sources = AnalysisSources.capture(AnalysisOrigin(source, None), (record,))
                owner, = sources.owners
                relation, = record.relations
                admission = admit_assessment(source, sources.select((record,)), AssessmentProposal(
                    owner, record.frames[0], record.acts, record.relations, relation,
                ))
                self.assertEqual((admission.reason, record.unknown),
                                 ("ACCEPTED", ((0, 14),) if reverse else ((10, 24),)))
                cue = self.assert_owned_relation(sources.origin, record, relation, owner, admission.proof)
                self.assertEqual(cue.evidence.nfc_span, (14, 15) if reverse else (8, 9))

    def test_gc_c02_independent_relation_requires_owned_boundary(self):
        analysis = public(PARTIAL_PAIR, knowledge=foundation_knowledge())
        (valid,), selection = owned_projection(analysis)
        source = analysis.view
        owner, = selection.admitted_owners(source)
        peer = reissued_peer(owner)
        relation, = valid.relations
        cue, = (edge for edge in valid.lexical_path if edge.evidence is relation.evidence)
        bad_cue = replace(cue, entry=replace(cue.entry, status="LEXICAL_ONLY"))
        mutations = (
            ("missing", replace(valid, relations=())),
            ("unlicensed", replace(valid, lexical_path=tuple(
                bad_cue if edge is cue else edge for edge in valid.lexical_path))),
            ("invalid endpoint", replace(valid, relations=(replace(relation, target=2),))),
            ("overlap", replace(valid, acts=(valid.acts[0], replace(valid.acts[1], span=(8, 24))),
                                unknown=((8, 24),))),
        )
        with self.subTest(fault="none"):
            self.assert_partial(offer_owned_readings(analysis, valid))
        for fault, candidate in mutations:
            with self.subTest(fault=fault):
                self.assert_unsupported(offer_owned_readings(analysis, candidate, path=candidate.lexical_path))
        with self.subTest(fault="same-span foreign endpoint"):
            sources = AnalysisSources.capture(owner.origin, (valid, peer.candidate))
            proposal = AssessmentProposal(owner, valid.frames[0], (valid.acts[0], peer.candidate.acts[1]),
                                          valid.relations, relation)
            self.assertEqual(admit_assessment(source, sources.select((valid,)), proposal).reason, "FOREIGN_ACT")

    def test_gc_c03_cause_and_reason_frozen_controls(self):
        cases = (
            ("เหนื่อยเพราะวิ่งมา", (("FEEL", "TIREDNESS"), ("DO_ACTIVITY", "RUN")), ("STATE", "SHARE"), (CAUSE,),
             "ACKNOWLEDGE_CAUSE", (7, 12)),
            ("วันนี้ไปกินข้าวเพราะเป็นวันหยุด", (("EAT", "EAT"), ("CALENDAR", "HOLIDAY")), ("SHARE", "STATE"), (CAUSE,),
             "ACKNOWLEDGE_CAUSE", (15, 20)),
            ("เพราะเหนื่อย", (("FEEL", "TIREDNESS"),), ("EXPLAIN_REASON",), (), "ACKNOWLEDGE_REASON", (0, 5)),
            ("เขาดีเพราะผมไม่ดี", (), (), (), "UNSUPPORTED", (5, 10)),
            ("เขาไม่ดีเพราะผมดี", (), (), (), "UNSUPPORTED", (8, 13)),
            ("เพราะเขาไม่ดี", (), (), (), "UNSUPPORTED", (0, 5)),
        )
        for text, frames, acts, relations, strategy, span in cases:
            with self.subTest(route="public", text=text):
                result = public(text)
                self.assert_edge(result, span, "เพราะ", "LINK", sense="s.097")
                if strategy == "UNSUPPORTED":
                    self.assert_unsupported(result)
                else:
                    self.assert_verdict(result, "SUPPORTED")
                self.assertEqual(tuple((frame.predicate, frame.concept) for frame in result.frames), frames)
                self.assertEqual(tuple(act.function for act in result.acts), acts)
                self.assertEqual(tuple(map(relation_shape, result.relations)), relations)
                self.assertEqual(result.plan.strategy, strategy)
                if strategy == "ACKNOWLEDGE_REASON":
                    frame, = result.frames
                    self.assertEqual((frame.concept, frame.scope, frame.modality),
                                     ("TIREDNESS", "REASON_FRAGMENT", "ASSERTED"))
                elif relations:
                    record = result.candidates[result.selected_indices[0]]
                    self.assert_owned_relation(result, record, result.relations[0],
                                               result._sources.registered_owner(record))
        knowledge = foundation_knowledge()

        def causal_sequence(path, _context, **options):
            origin = options["analysis_origin"]
            self.assertTrue(all(edge_is_issued(edge, origin.view, options["knowledge"]) for edge in path))
            tokens = tuple(edge for edge in path if edge.entry.kind != "SPACE")
            return _sequence(tokens, lambda: None,
                             lambda part, _scope, _cue: local_parse(part, options["knowledge"]))

        for text, allowed in (("เขาดีเพราะผมไม่ดี", True), ("เขาไม่ดีเพราะผมดี", False)):
            with self.subTest(route="sequence probe", text=text):
                # Exercise the isolated sequence contract with clauses read by Grammar
                # on the invocation's own path, then use real Registration and B1.
                with patch.object(pilot, "parse", side_effect=causal_sequence):
                    result = public(text, knowledge=knowledge, graph_profile="A")
                self.assertEqual(bool(result.candidates), allowed)
                if allowed:
                    (candidate,), _ = owned_projection(result)
                    self.assertEqual(tuple(map(relation_shape, candidate.relations)), (CAUSE,))
                    self.assertEqual(tuple(f.polarity for f in candidate.frames), ("POSITIVE", "NEGATIVE"))
                    self.assert_assessment_plan(result, "ABSTAIN", 2)
                    causal_result = result
        source = causal_result.view
        (candidate,), selection = owned_projection(causal_result)
        owner, = selection.admitted_owners(source)
        left, right = candidate.frames
        for endpoint in (0, 1):
            for field, value in (("modality", "QUESTIONED"), ("scope", "HYPOTHETICAL")):
                with self.subTest(route="guard", endpoint=endpoint, value=value):
                    frames = tuple(replace(f, **{field: value}) if i == endpoint else f
                                   for i, f in enumerate((left, right)))
                    self.assertTrue(clause_link_allowed("CAUSE", left, right))
                    self.assertFalse(clause_link_allowed("CAUSE", *frames))
        with self.subTest(route="B1 endpoint reversal"):
            relation, = candidate.relations
            reversed_relation = replace(relation, source=0, target=1)
            for link, allowed in ((relation, True), (reversed_relation, False)):
                record = replace(candidate, relations=(link,))
                sources = AnalysisSources.capture(owner.origin, (record,))
                offered, = sources.owners
                admission = admit_assessment(source, sources.select((record,)), AssessmentProposal(
                    offered, record.frames[0], record.acts, record.relations,
                ))
                self.assertEqual(bool(admission.proof), allowed, admission.reason)
                self.assertEqual(admission.reason, "ACCEPTED" if allowed else "INVALID_RELATION_ENDPOINT")

    def test_gc_d01_nested_modifier_and_bare_role_negation(self):
        cases = (
            ("เขาเป็นครูไม่ดีและผมเป็นนักเรียน", role("THIRD_PARTY", "ครู", modifier="NEGATIVE"),
             (10, 13), (15, 18), True),
            ("เขาไม่เป็นครูและผมเป็นนักเรียน", role("THIRD_PARTY", "ครู", "NEGATIVE"),
             (3, 6), (13, 16), False),
        )
        for text, left, neg, link, typed in cases:
            with self.subTest(typed=typed):
                expected = left, role("SPEAKER", "นักเรียน")
                result = public(text)
                self.assert_edge(result, neg, "ไม่", "NEG")
                self.assert_edge(result, link, "และ", "LINK", sense="s.096")
                if typed:
                    self.assert_edge(result, (13, 15), "ดี", "QUALITY", sense="s.127")
                    self.assert_composite(result, expected)
                else:
                    self.assert_verdict(result, "SUPPORTED")
                    self.assertEqual(tuple(map(meaning, result.frames)), expected)
                    self.assertEqual(tuple(map(relation_shape, result.relations)), (COORDINATION,))
                    self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_COMPOSITE")

    def test_gc_d02_outer_negation_does_not_attach_to_quality(self):
        result = public("เขาไม่เป็นครูดี")
        self.assert_edge(result, (3, 6), "ไม่", "NEG")
        self.assert_edge(result, (13, 15), "ดี", "QUALITY", sense="s.127")
        self.assert_unsupported(result)

    def test_gc_e01_reported_assessment_stays_unsupported(self):
        for text, cue, span in (("ผมว่าเขาดี", "ว่า", (2, 5)), ("เขาพูดว่าเขาไม่ดี", "พูดว่า", (3, 9))):
            with self.subTest(text=text):
                result = public(text)
                self.assertTrue(any(edge.surface == cue and edge.evidence.nfc_span == span
                                    and edge.evidence.raw_span == span for edge in result.lexemes))
                self.assert_unsupported(result)

    def test_gc_e02_quotation_does_not_turn_into_assertion(self):
        cases = (('เขาพูดว่า "หนังสือดี"', True), ('เขาพูดว่า "ผมดี"', False),
                 ('เขาพูดว่า "เขาไม่ดี"', False))
        for text, legacy in cases:
            with self.subTest(text=text):
                result = public(text)
                self.assert_edge(result, (10, 11), '"', "QUOTE")
                if not legacy:
                    self.assert_unsupported(result)
                    continue
                self.assert_verdict(result, "SUPPORTED")
                report, inner = result.frames
                self.assertEqual((report.predicate, report.concept, report.actor), ("REPORT", "SAY", "THIRD_PARTY"))
                self.assertEqual((inner.predicate, inner.concept, inner.object, inner.scope, inner.assessment),
                                 ("ATTRIBUTE", "QUALITY", "หนังสือ", "QUOTED", None))
                self.assertEqual(tuple(link.kind for link in result.relations), ("ELABORATION",))
                self.assertFalse(result.plan._assessments)

    def test_gc_f01_hypothetical_keeps_own_scope_and_modality(self):
        cases = (("ถ้าหนังสือดี ผมจะดีใจมาก", True), ("ถ้าเขาไม่ดี ผมจะดีใจมาก", False), ("ถ้าเขาไม่ดี...", False))
        for text, legacy in cases:
            with self.subTest(text=text):
                result = public(text)
                self.assert_edge(result, (0, 3), "ถ้า", "CONDITION")
                if not legacy:
                    self.assert_unsupported(result)
                    continue
                self.assert_verdict(result, "SUPPORTED")
                first, second = result.frames
                self.assertEqual((first.concept, first.scope, first.modality, first.assessment),
                                 ("QUALITY", "HYPOTHETICAL", "ASSERTED", None))
                self.assertEqual((second.predicate, second.concept, second.scope, second.modality),
                                 ("FEEL", "JOY", "HYPOTHETICAL", "INTENDED"))
                self.assertEqual(tuple(link.kind for link in result.relations), ("CONDITION",))
                self.assertFalse(result.plan._assessments)

    def test_gc_f02_question_markers_do_not_license_assessment(self):
        cases = (("หนังสือดีไหม", (9, 12), "ไหม", "POLAR", True),
                 ("เขาไม่ดีไหม", (8, 11), "ไหม", "POLAR", False),
                 ("ผมดี?", (4, 5), "?", "PUNCTUATION", False))
        for text, span, marker, kind, legacy in cases:
            with self.subTest(text=text):
                result = public(text)
                self.assert_edge(result, span, marker, kind)
                if not legacy:
                    self.assert_unsupported(result)
                    continue
                self.assert_verdict(result, "SUPPORTED")
                frame, = result.frames
                self.assertEqual((frame.predicate, frame.concept, frame.modality, frame.assessment),
                                 ("ATTRIBUTE", "QUALITY", "QUESTIONED", None))
                self.assertEqual(result.plan.strategy, "ENTITY_LIMIT")
                self.assertFalse(result.relations)

    def test_gc_g01_oov_and_whitespace_do_not_license_a_boundary(self):
        cases = (("เขาไม่ดี. ซซซ", ((10, 13),)), ("ซซซ. เขาไม่ดี", ((0, 3),)),
                 ("เขาไม่ดี และมีอีกเรื่องที่ยังไม่รู้จัก", ((14, 23), (35, 38))), ("เขาไม่ดี ผมดี", ()))
        for text, unknown in cases:
            with self.subTest(text=text):
                result = public(text)
                self.assert_unsupported(result)
                self.assertEqual(result.unknown, unknown)
                if "." in text:
                    start = text.index(".")
                    self.assert_edge(result, (start, start + 1), ".", "PUNCTUATION")

    def test_gc_g02_unknown_cannot_overlap_assertions_or_be_dependency(self):
        analysis = public(PARTIAL_PAIR, knowledge=foundation_knowledge())
        (original,), _ = owned_projection(analysis)
        self.assert_partial(offer_owned_readings(analysis, original))
        for slot, start in (("subject", 0), ("NEG", 3), ("quality", 6)):
            with self.subTest(overlap=slot):
                record = replace(original, unknown=((start, 24),))
                self.assert_unsupported(offer_owned_readings(analysis, record))
        for kind, word, sense in (("COORDINATION", "และ", "s.096"), ("CONTRAST", "แต่", "s.095")):
            with self.subTest(dependency=kind):
                dependency_source, candidate = self.dependent_fragment(kind, word, sense)
                self.assert_unsupported(offer_readings(dependency_source, candidate))

    def dependent_fragment(self, kind, word, sense):
        source = view("เขาไม่ดี" + word + "ซซซ")
        original = negative_third_party(source, object()).record
        end = 8 + len(word)
        entry, = (row.entry for row in foundation_knowledge().exact(word) if row.entry.concept == kind)
        self.assertEqual(entry.sense_id, sense)
        cue = Lexeme(word, entry, source.span(8, end))
        fragment = Lexeme("ซซซ", Entry("", "UNKNOWN", ""), source.span(end, end + 3))
        return source, replace(original, unknown=((end, end + 3),),
                               acts=(*original.acts, Act("PARTIAL_ARGUMENT", (end, end + 3))),
                               lexical_path=(*original.lexical_path, cue, fragment),
                               references=(UnresolvedReference("DESTINATION", (fragment.evidence,)),),
                               relations=(Relation(kind, 0, 1, cue.evidence, "UNRESOLVED_DEPENDENCY"),))

    def test_gc_g03_exploratory_informal_inputs_keep_licensing(self):
        cases = (("ผมดีอะ", "อะ", (4, 6), True), ("ผมดีอ่ะ", "อ่ะ", (4, 7), False),
                 ("ไม่ดี", "ไม่", (0, 3), False), ("เขาดีๆ", "ๆ", (5, 6), False),
                 ("เขาเป็นครูดีมั้ง", "มั้ง", (12, 16), False), ("ผมเปนคนดี", "เปน", (2, 5), False))
        for text, form, span, supported in cases:
            with self.subTest(text=text):
                result = public(text)
                self.assertEqual(result.view.raw[slice(*span)], form)
                if supported:
                    self.assert_verdict(result, "SUPPORTED")
                    self.assertEqual(tuple(map(meaning, result.frames)), (quality("SPEAKER"),))
                    proof, = self.assert_assessment_plan(result, "ACKNOWLEDGE_ENTITY", 1)
                    self.assertTrue(any(edge.surface == form and edge.evidence.nfc_span == span
                                        for edge in proof.owner.candidate.lexical_path))
                    self.assertFalse(result.relations)
                else:
                    self.assert_unsupported(result)
                    self.assertFalse(any(item.decision == "ACCEPTED" for item in result.spelling))
                    if form in ("อ่ะ", "มั้ง"):
                        self.assertFalse(any(edge.surface == form and edge.entry.status == "GROUNDED"
                                             and edge.entry.kind != "UNKNOWN" for edge in result.lexemes))
                    if form == "ๆ":
                        self.assert_edge(result, span, form, "REPEAT")

    def test_gc_g04_spacing_moves_offsets_without_moving_semantics(self):
        prior = None
        cases = (("เขาไม่ดีครับ", (6, 8), (6, 8), (3, 6), (3, 6), (8, 12), (8, 12)),
                 ("  เขา  ไม่ดี ครับ  ", (8, 10), (10, 12), (5, 8), (7, 10), (11, 15), (13, 17)))
        for text, quality_nfc, quality_raw, neg_nfc, neg_raw, tail_nfc, tail_raw in cases:
            with self.subTest(text=text):
                result = public(text)
                self.assert_verdict(result, "SUPPORTED")
                self.assertEqual(tuple(map(meaning, result.frames)), (quality("THIRD_PARTY", "NEGATIVE"),))
                self.assertFalse(result.relations)
                self.assert_edge(result, quality_nfc, "ดี", "QUALITY", sense="s.127", raw=quality_raw)
                self.assert_edge(result, neg_nfc, "ไม่", "NEG", raw=neg_raw)
                proof, = self.assert_assessment_plan(result, "ACKNOWLEDGE_SCOPED", 1)
                tail, = (edge for edge in proof.owner.candidate.lexical_path if edge.surface == "ครับ")
                self.assertEqual((tail.evidence.nfc_span, tail.evidence.raw_span), (tail_nfc, tail_raw))
                self.assertIsNot(proof.owner, prior)
                prior = proof.owner

    def test_gc_h01_fixed_partial_projection_owner_survives_permutation(self):
        source, first, second, sources = admitted_partial_peers()
        owner, peer = sources.owners
        self.assertIsNot(owner.identity, peer.identity)
        for indices, calls in (((0, 1), 1), ((1, 0), 1), ((1,), 0)):
            with self.subTest(indices=indices):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = project(source, (first, second), first, status="PARTIAL",
                                     sources=sources, indices=indices)
                self.assert_verdict(result, "PARTIAL")
                self.assertEqual(result.selected_indices, indices)
                self.assertEqual(realize.call_count, calls)
                if calls:
                    self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
                    primary, other = (item.proof for item in result.plan._assessments)
                    self.assertIs(primary.owner, owner)
                    self.assertIs(other.owner, peer)
                    self.assertIs(realize.call_args.args[0], first.frames[0])
                    self.assertIs(primary.resolve("owner.relations")[0], first.relations[0])
                    self.assertIs(other.resolve("owner.relations")[0], second.relations[0])
                    self.assertEqual(result.plan.basis, primary.paths)
                else:
                    self.assertEqual(result.plan.strategy, "ABSTAIN")
                    self.assertEqual(result.plan._assessments[0].reason, "FOREIGN_OWNER")

    def test_gc_h02_equal_meanings_and_distinct_polarities(self):
        with self.subTest(readings="equivalent"):
            for reverse in (False, True):
                result = analyze_equal_paths(
                    "เขาไม่ดี", matches=lambda path: path[-1].entry.sense_id == "s.127",
                    reverse=reverse, conversation_foundation=True,
                )
                self.assert_verdict(result, "SUPPORTED")
                group, = result._sources._equivalent_groups
                order = tuple(owner.candidate for owner in group)
                first, second = order
                self.assertEqual(first, second)
                self.assertIsNot(first.frames[0].evidence[0], second.frames[0].evidence[0])
                proof, = self.assert_assessment_plan(result, "ACKNOWLEDGE_SCOPED", 1)
                self.assertIs(proof.frame, order[0].frames[0])
                self.assertEqual(len(result.selected_indices), 1)
                self.assertEqual(len(group), 2)
                self.assertIsNot(group[0].identity, group[1].identity)
                self.assertIs(group[1].candidate.frames[0], order[1].frames[0])
        source, fixtures = ambiguity_fixture("clause-quality")
        for order in (fixtures, fixtures[::-1]):
            with self.subTest(readings="opposite", first=order[0].record.frames[0].polarity):
                result = arbitrate(source, order)
                self.assert_verdict(result, "AMBIGUOUS")
                self.assertEqual(result.frames, ())
                self.assertEqual(result.plan.strategy, "CLARIFY_PHRASE")
                self.assertFalse(result.plan.basis)
                actual = tuple(result.candidates[i] for i in result.selected_indices)
                self.assertEqual({item.frames[0].polarity for item in actual}, {"POSITIVE", "NEGATIVE"})
                for candidate, fixture in zip(actual, order, strict=True):
                    self.assertIs(candidate.frames[0], fixture.record.frames[0])

    def test_gc_h03_stale_foreign_or_missing_owner_cannot_realize(self):
        turn = conversation.TurnKey("gc-current", 0, 2)
        analysis = pilot._analyze_request(PARTIAL_PAIR, turn=turn, conversation_foundation=True,
                                          compositional=True, knowledge=foundation_knowledge())
        (record,), selection = owned_projection(analysis)
        source, origin = analysis.view, analysis._sources.origin
        owner, = selection.admitted_owners(source)
        donor = reissued_peer(owner)
        peer = donor.candidate
        sources = AnalysisSources.capture(origin, (record, peer))
        faults = (
            (turn, "STALE_ANALYSIS"),
            (replace(turn, attempt=1), "STALE_TURN"),
            (replace(turn, session_id="gc-other"), "FOREIGN_SESSION"),
        )
        candidates = []
        for stale_turn, reason in faults:
            stale = pilot._analyze_request(PARTIAL_PAIR, turn=stale_turn, conversation_foundation=True,
                                            compositional=True, knowledge=foundation_knowledge())
            _, stale_selection = owned_projection(stale)
            stale_owner, = stale_selection.admitted_owners(stale.view)
            candidates.append((stale_owner, reason))
        candidates.extend(((donor, "FOREIGN_ACT"), (None, "MISSING_OWNER"), (owner, "ACCEPTED")))
        for binding, reason in candidates:
            with self.subTest(reason=reason):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    if binding is None:
                        result = project(source, (record, peer), record, status="PARTIAL", origin=origin)
                    else:
                        result = pilot._result(source, "PARTIAL", candidates=(record, peer), frames=record.frames,
                                               acts=record.acts, relations=record.relations, unknown=record.unknown,
                                               selected_indices=(0, 1), sources=sources, projection_owner=binding)
                self.assert_verdict(result, "PARTIAL")
                self.assertEqual(result.plan._assessments[0].reason, reason)
                self.assertEqual(realize.call_count, int(reason == "ACCEPTED"))
                if reason != "ACCEPTED":
                    self.assertEqual((result.plan.strategy, result.plan.basis), ("ABSTAIN", ()))

    def test_gc_i01_cache_respects_scope_parent_and_owned_edges(self):
        knowledge = foundation_knowledge()
        cases = (
            ("เขาไม่ดี", ("ATTRIBUTE",), (DIRECT,), 1),
            (PERIOD_PAIR, ("ATTRIBUTE", "ATTRIBUTE"), (DIRECT, DIRECT), 1),
            ('เขาพูดว่า "หนังสือดี"', ("REPORT", "ATTRIBUTE"), (DIRECT, ("QUOTED", "ASSERTED")), 0),
            ("ถ้าหนังสือดี ผมจะดีใจมาก", ("ATTRIBUTE", "FEEL"),
             (("HYPOTHETICAL", "ASSERTED"), ("HYPOTHETICAL", "INTENDED")), 0),
            ('เขาพูดว่า "เขาไม่ดี"', (), (), 0),
            ("ถ้าเขาไม่ดี ผมจะดีใจมาก", (), (), 0),
            ("เพราะเขาไม่ดี", (), (), 0),
        )
        for reverse in (False, True):
            cache = ClauseCache(1000)
            for text, predicates, scopes, typed_count in (cases[::-1] if reverse else cases):
                with self.subTest(text=text, reverse=reverse):
                    source = view(text)
                    all_paths = lexical_paths(source, knowledge)
                    cold = tuple(item for path in all_paths for item in local_parse(path, knowledge))
                    first = tuple(item for path in all_paths
                                  for item in local_parse(path, knowledge, clause_cache=cache))
                    warm = tuple(item for path in all_paths
                                 for item in local_parse(path, knowledge, clause_cache=cache))
                    self.assertEqual(cold, first)
                    self.assertEqual(first, warm)
                    signatures = {(tuple(f.predicate for f in item.frames),
                                   tuple((f.scope, f.modality) for f in item.frames),
                                   sum(f.assessment is not None for f in item.frames)) for item in warm}
                    self.assertEqual(signatures, {(predicates, scopes, typed_count)} if predicates else set())
        with self.subTest(fault="equal-value edges belonging to a different path"):
            cache = ClauseCache(1000)
            source = view("หนังสือดี. ผมเป็นครู")
            original = next(path for path in lexical_paths(source, knowledge) if local_parse(path, knowledge))
            donor = tuple(replace(edge, evidence=replace(edge.evidence)) for edge in original)
            self.assertEqual(original, donor)
            self.assertIsNot(original[0].evidence, donor[0].evidence)
            first, = local_parse(original, knowledge, clause_cache=cache)
            before = cache.hits
            self.assertEqual(local_parse(original, knowledge, clause_cache=cache), (first,))
            self.assertGreater(cache.hits, before)
            second, = local_parse(donor, knowledge, clause_cache=cache)
            for frame in second.frames:
                self.assertTrue(all(any(edge.evidence is piece for edge in donor) for piece in frame.evidence),
                                "warm cache returned Frame evidence from the other lexical path")

    def test_gc_i02_search_budget_and_path_permutation(self):
        source, (positive, negative) = ambiguity_fixture("clause-quality")
        head, positive_edge = positive.record.lexical_path
        _, neg, quality_edge = negative.record.lexical_path
        for branches in ((positive_edge, neg), (neg, positive_edge)):
            graph = {0: (head,), head.end: branches, neg.end: (quality_edge,)}
            found = (head, *branches, quality_edge)
            for max_paths, verdict, completion, strategy in (
                (1, "ABSTAIN", "INCOMPLETE", "ABSTAIN"), (2, "AMBIGUOUS", "COMPLETE", "CLARIFY_PHRASE"),
            ):
                with self.subTest(first=branches[0].entry.kind, max_paths=max_paths):
                    with patch.object(pilot, "build_lattice", return_value=(graph, found)):
                        result = public(source.raw, budget=Budget(max_paths=max_paths), graph_profile="A")
                    self.assert_verdict(result, verdict, completion)
                    self.assertFalse(result.frames)
                    self.assertFalse(result.plan.basis)
                    self.assertEqual(result.plan.strategy, strategy)
                    if max_paths == 1:
                        self.assertFalse(result.selected_indices)
                        self.assertTrue(any(stage.stage == "EXACT" and stage.limit for stage in result.recovery))
                    else:
                        self.assertEqual(len(result.selected_indices), 2)
                        proofs = self.assert_assessment_plan(result, strategy, 2)
                        self.assertEqual({proof.frame.polarity for proof in proofs}, {"POSITIVE", "NEGATIVE"})
                        self.assertEqual(len({proof.owner.identity for proof in proofs}), 2)

    def test_gc_i03_resource_only_licensing_and_transfer(self):
        base = foundation_knowledge()
        self.assertTrue(bundled_vocabulary().contains("สุภาพ"))
        self.assertFalse(base.exact("สุภาพ"))
        lexical, grounded = transfer_resources()
        change = replace(grounded.senses[0], status="LEXICAL_ONLY", concept="")
        self.assertEqual(lexical, replace(grounded, senses=(change,)))
        # Compile project-owned snapshots as the bundled foundation does. The
        # untrusted supplement API has a separate, unchanged grounding policy.
        snapshots = tuple(_build_snapshot((*base.resources, resource)) for resource in (lexical, grounded))
        self.assertNotEqual(snapshots[0].digest, snapshots[1].digest)
        cases = (("ฉันสุภาพ", (3, 8), "single"), ("เขาเป็นนักเรียนไม่สุภาพและผมดี", (18, 23), "nested"),
                 ("ฉันสุภาพไหม", (3, 8), "question"))
        for order in ((0, 1), (1, 0)):
            for arm in order:
                status = "GROUNDED" if arm else "LEXICAL_ONLY"
                for text, span, route in cases:
                    expected = (
                        role("THIRD_PARTY", "นักเรียน", modifier="NEGATIVE", sense=TRANSFER_SENSE), quality("SPEAKER"),
                    ) if route == "nested" else (quality("SPEAKER", sense=TRANSFER_SENSE),)
                    with self.subTest(order=order, status=status, route=route):
                        result = public(text, knowledge=snapshots[arm], graph_profile="A")
                        self.assert_edge(result, span, "สุภาพ", "QUALITY", sense=TRANSFER_SENSE, status=status)
                        graph, _ = build_lattice(result.view, Budget().max_edges, snapshots[arm])
                        licensed = [edge for edge in graph[span[0]] if edge.entry.sense_id == TRANSFER_SENSE]
                        self.assertEqual(bool(licensed), bool(arm))
                        if route == "question":
                            self.assert_edge(result, (8, 11), "ไหม", "POLAR", sense="s.088")
                        if not arm or route == "question":
                            self.assert_unsupported(result)
                        elif route == "nested":
                            self.assert_edge(result, (15, 18), "ไม่", "NEG")
                            self.assert_composite(result, expected, proof_count=2)
                        else:
                            self.assert_verdict(result, "SUPPORTED")
                            self.assertEqual(tuple(map(meaning, result.frames)), expected)
                            proof, = self.assert_assessment_plan(result, "ACKNOWLEDGE_ENTITY", 1)
                            self.assertIs(proof.resolve("assessment.evidence_refs.quality").entry,
                                          snapshots[arm].sense(TRANSFER_SENSE)[0].entry)

    def require_public_composition(self, result, required):
        if (result.status == "UNSUPPORTED" and not result.frames and not result.selected_indices
                and result.sufficiency.search == "COMPLETE"):
            self.skipTest(f"BLOCKED_DEPENDENCY: {required} Public Grammar has no selected assessment")

    def test_gc_j01_planner_uses_public_composed_proof(self):
        for text, prerequisite in ((PARTIAL_PAIR, "GC-C01"), (TWO_ASSESSMENTS, "GC-B02")):
            with self.subTest(prerequisite=prerequisite):
                result = public(text)
                self.require_public_composition(result, prerequisite)
                if prerequisite == "GC-C01":
                    self.assert_partial(result)
                else:
                    expected = quality("THIRD_PARTY", "NEGATIVE"), quality("SPEAKER")
                    self.assert_composite(result, expected, proof_count=2)

    def test_gc_j02_wrong_partial_projection_cannot_reach_realization(self):
        owner, owner_sources = admitted_partial_fixture()
        source, record = owner.origin.view, owner.candidate
        relation, = record.relations
        wrong_cue = replace(relation, evidence=record.frames[0].evidence[0])
        cases = ((record.relations, "ACCEPTED"), ((), "MISSING_RELATION"),
                 ((wrong_cue,), "FOREIGN_RELATION"))
        for relations, reason in cases:
            with self.subTest(reason=reason):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = project(source, (record,), replace(record, relations=relations),
                                     sources=owner_sources, status="PARTIAL")
                self.assert_verdict(result, "PARTIAL")
                self.assertEqual(result.selected_indices, (0,))
                self.assertIs(result.frames[0], record.frames[0])
                if reason == "ACCEPTED":
                    realize.assert_called_once()
                    self.assert_partial(result)
                else:
                    realize.assert_not_called()
                    self.assertEqual((result.plan.strategy, result.plan.basis), ("ABSTAIN", ()))
                    self.assertEqual(result.plan._assessments[0].reason, reason)

    def test_gc_j03_public_partial_publication_and_memory(self):
        for mode, outcome in (("full", "PUBLISHED"), ("short", "PUBLICATION_UNCONFIRMED"),
                              ("flush", "PUBLICATION_UNCONFIRMED")):
            with self.subTest(sink=mode):
                state = new_session("gc-" + mode)
                key = conversation.TurnKey("gc-" + mode, 0, 1)
                sink = StringIO()

                def write(message):
                    return sink.write(message[:1] if mode == "short" else message)

                def flush():
                    if mode == "flush":
                        raise OSError("fixture flush failed")

                with patch.object(conversation, "record_publication", wraps=conversation.record_publication) as receipts:
                    turn = step(state, PARTIAL_PAIR, key=key, write=write, flush=flush)
                self.assertEqual(turn.publication, outcome)
                self.assertIs(turn.state.memory, state.memory)
                self.assertIsNone(turn.memory_proposal)
                self.assertIsNone(turn.state.conversation.pending_ticket)
                if mode == "full":
                    receipts.assert_called_once()
                    accepted, receipt = receipts.call_args.args
                    self.assertEqual(receipt.ticket_id, accepted.pending_ticket.id)
                    self.assertEqual(receipt.ticket_id.turn_id, key.turn_id)
                else:
                    receipts.assert_not_called()
                    self.assertIsNone(turn.state.conversation.dialogue.assistant_act)
                self.require_public_composition(turn.analysis, "GC-C01")
                self.assert_partial(turn.analysis)
                self.assertEqual(turn.strategy, turn.analysis.plan.strategy)
                self.assertEqual(sink.getvalue(), turn.analysis.plan.text[:1] if mode == "short" else turn.analysis.plan.text)
                proof = turn.analysis.plan._assessments[0].proof
                self.assertEqual(proof.owner.origin.turn, key)
