"""Supplemental GCX oracles from the cache and public Grammar audit."""

from dataclasses import replace
from io import StringIO
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.assessment_binding import AssessmentProposal, admit_assessment
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.grammar import ClauseCache
from experiments.thai_pilot.knowledge import Form, Place, Resource, Sense, Source, Word, _build_snapshot, build_knowledge
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import build_lattice, paths
from experiments.thai_pilot.model import Budget
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.source_binding import AnalysisOrigin, AnalysisSources
from experiments.thai_pilot.vocabulary import bundled_vocabulary

from .test_thai_pilot_r36_s2_grammar_composition import (
    COORDINATION, INDEPENDENT, PARTIAL_PAIR, PARTIAL_REVERSE, TRANSFER_SENSE, lexical_paths,
    local_parse, meaning, public, quality, relation_shape, role, sequence_probe, transfer_resources,
)


LEGACY_PERIOD = "หนังสือดี. ผมเป็นครู"
LEGACY_LINK = "หนังสือดี และผมเป็นครู"
SPACED_CACHE_INPUT = "  หนังสือดี.  ผมเป็นครู  "
NEGATED_PERSON = quality("THIRD_PARTY", "NEGATIVE")
LEGACY_FRAMES = (
    ("ATTRIBUTE", "QUALITY", None, "หนังสือ", "DIRECT", "ASSERTED", "POSITIVE", None, None),
    role("SPEAKER", "ครู"),
)


def copy_path(path):
    """Same surface, Entry, and coordinates with distinct evidence objects."""
    return tuple(replace(edge, evidence=replace(edge.evidence)) for edge in path)


def coordination_path(source, knowledge, *, spaces=False):
    if spaces:
        graph, _ = build_lattice(source, Budget().max_edges, knowledge)
        candidates = paths(graph, len(source.nfc), Budget().max_paths)
    else:
        candidates = lexical_paths(source, knowledge)
    for path in candidates:
        if any(tuple(map(relation_shape, record.relations)) == (COORDINATION,)
               for record in local_parse(path, knowledge)):
            return path
    raise AssertionError("legacy coordination control did not yield a usable lexical path")


def destination_resource(status, *, place=False):
    source = Source("gcx.destination", "1", "test-fixture", "R36-S2 GCX-R01", "SYNTHETIC")
    word = Word("gcx.destination.word", "ร้านกาแฟ", "NOUN", source.id)
    sense = Sense("gcx.destination.sense", word.id, status,
                  word.canonical if status == "GROUNDED" else "", "ร้านที่ขายกาแฟ")
    return Resource("1", (source,), (word,), (sense,),
                    (Form(word.canonical, sense.id, "UNMARKED"),), (), (),
                    (Place(word.canonical),) if place else ())


class CacheNestedGrammarTests(TestCase):
    def assert_verdict(self, result, status, search="COMPLETE"):
        self.assertEqual((result.status, result.sufficiency.search), (status, search),
                         (result.recovery, result.issues, result.unknown))

    def assert_owned_evidence(self, record, path, source):
        for frame in record.frames:
            for piece in frame.evidence:
                self.assertTrue(any(edge.evidence is piece for edge in path),
                                f"Frame uses evidence outside its lexical path at {piece.nfc_span}")
                self.assertEqual(source.span(*piece.nfc_span), piece)

    def assert_bound_relation(self, proof, candidate, expected_relation):
        self.assertIs(proof.owner.candidate, candidate)
        self.assertTrue(any(frame is proof.frame for frame in candidate.frames))
        relation, = candidate.relations
        self.assertEqual(relation_shape(relation), expected_relation)
        binding, = proof.relation_bindings
        self.assertIs(binding.relation, relation)
        self.assertIs(binding.source, candidate.acts[relation.source])
        self.assertIs(binding.target, candidate.acts[relation.target])
        self.assertIs(binding.cue.evidence, relation.evidence)
        self.assertTrue(any(edge is binding.cue for edge in candidate.lexical_path))
        return binding

    def assert_independent_content(self, record, fragment_span, source):
        reference, = record.references
        self.assertEqual((reference.role, reference.status, reference.phrase.head),
                         ("DESTINATION", "UNRESOLVED", None))
        self.assertEqual(record.unknown, (fragment_span,))
        edges = tuple(next((edge for edge in record.lexical_path if edge.evidence is piece), None)
                      for piece in reference.evidence)
        self.assertTrue(all(edge is not None for edge in edges))
        self.assertEqual(tuple((edge.surface, edge.entry.kind) for edge in edges),
                         (("ร้า", "UNKNOWN"), ("น", "UNKNOWN"), ("กาแฟ", "NOUN")))
        self.assertEqual(edges[-1].entry.sense_id, "s.140")
        start, end = fragment_span
        cue, = record.relations
        cue_start, cue_end = cue.evidence.nfc_span
        self.assertTrue(end <= cue_start or cue_end <= start)
        self.assertTrue(all(start <= edge.start < edge.end <= end for edge in edges))
        for edge in edges:
            self.assertEqual(edge.evidence, source.span(edge.start, edge.end))
            self.assertEqual(source.raw[slice(*edge.evidence.raw_span)], edge.surface)

    def test_gcx_k01_equal_value_paths_keep_their_own_evidence_when_warm(self):
        expected = LEGACY_FRAMES
        source, knowledge = view(SPACED_CACHE_INPUT), foundation_knowledge()
        path_a = coordination_path(source, knowledge)
        path_b = copy_path(path_a)
        self.assertEqual(path_a, path_b)
        self.assertTrue(all(a.evidence is not b.evidence for a, b in zip(path_a, path_b, strict=True)))
        for first, second, order in ((path_a, path_b, "A/B"), (path_b, path_a, "B/A")):
            with self.subTest(order=order, route="same path warm reuse"):
                cache = ClauseCache(100)
                cold, = local_parse(first, knowledge, clause_cache=cache)
                earlier = cache.hits
                warm, = local_parse(first, knowledge, clause_cache=cache)
                self.assertGreater(cache.hits, earlier)
                self.assertEqual(tuple(map(meaning, cold.frames)), expected)
                self.assertEqual(tuple(map(meaning, warm.frames)), expected)
                self.assert_owned_evidence(warm, first, source)
            with self.subTest(order=order, route="equal-value distinct path"):
                cache = ClauseCache(100)
                original, = local_parse(first, knowledge, clause_cache=cache)
                cold, = local_parse(second, knowledge, clause_cache=ClauseCache(100))
                warm, = local_parse(second, knowledge, clause_cache=cache)
                self.assertEqual(tuple(map(meaning, warm.frames)), expected)
                self.assertEqual(pilot._semantic_key(original), pilot._semantic_key(cold))
                self.assertEqual(pilot._semantic_key(cold), pilot._semantic_key(warm))
                self.assertEqual(cold.frames[0].evidence[0].nfc_span, (0, 7))
                self.assertEqual(cold.frames[0].evidence[0].raw_span, (2, 9))
                self.assert_owned_evidence(cold, second, source)
                self.assert_owned_evidence(warm, second, source)

    def test_gcx_k02_equivalent_candidate_intake_preserves_path_provenance(self):
        """Control only lexical traversal. Grammar, registration and Arbitration run as usual."""
        expected_meaning = LEGACY_FRAMES
        knowledge = foundation_knowledge()
        register = pilot._registered_reading
        for order in ("A/B", "B/A"):
            source = view(LEGACY_PERIOD)
            path_a = coordination_path(source, knowledge, spaces=True)
            path_b = coordination_path(source, knowledge, spaces=True)
            ordered = (path_a, path_b) if order == "A/B" else (path_b, path_a)
            seen = []

            def observe(origin, record, path, rejections):
                owner = register(origin, record, path, rejections)
                seen.append((path, owner))
                return owner

            with self.subTest(order=order):
                self.assertEqual(path_a, path_b)
                self.assertIsNot(path_a[0], path_b[0])
                with (patch.object(pilot, "view", return_value=source),
                      patch.object(pilot, "paths", return_value=ordered),
                      patch.object(pilot, "_registered_reading", side_effect=observe)):
                    result = public(LEGACY_PERIOD, knowledge=knowledge, graph_profile="A")
                self.assert_verdict(result, "SUPPORTED")
                self.assertEqual(tuple(map(meaning, result.frames)), expected_meaning)
                self.assertEqual(len(result.selected_indices), 1)
                self.assertEqual(len(seen), 2)
                (first_path, first_owner), (second_path, second_owner) = seen
                self.assertIs(first_path, ordered[0])
                self.assertIs(second_path, ordered[1])
                self.assertIsNotNone(first_owner)
                self.assertIsNotNone(second_owner)
                self.assertIs(first_owner.origin, second_owner.origin)
                self.assertIsNot(first_owner.identity, second_owner.identity)
                self.assertEqual(pilot._semantic_key(first_owner.candidate), pilot._semantic_key(second_owner.candidate))
                selected = result.candidates[result.selected_indices[0]]
                self.assertTrue(any(selected is item.candidate for item in (first_owner, second_owner)))
                self.assert_owned_evidence(first_owner.candidate, first_path, result.view)
                self.assert_owned_evidence(second_owner.candidate, second_path, result.view)

    def test_gcx_k03_analysis_and_invocation_order_do_not_reuse_authority(self):
        expected = LEGACY_FRAMES
        for first, second in ((LEGACY_PERIOD, LEGACY_LINK), (LEGACY_LINK, LEGACY_PERIOD)):
            with self.subTest(start=first):
                runs = tuple(public(text) for text in (first, second, first))
                self.assertEqual(len({result._sources.origin for result in runs}), 3)
                for result in runs:
                    self.assert_verdict(result, "SUPPORTED")
                    self.assertEqual(tuple(map(meaning, result.frames)), expected)
                    candidate = result.candidates[result.selected_indices[0]]
                    self.assert_owned_evidence(candidate, candidate.lexical_path, result.view)
                first_run, _, repeat = runs
                self.assertIsNot(first_run.frames[0].evidence[0], repeat.frames[0].evidence[0])
        with self.subTest(route="opt-in sessions with equal attempt numbers"):
            analyses = []
            for session_id in ("gcx-a", "gcx-b"):
                sink = StringIO()
                turn = step(new_session(session_id), LEGACY_PERIOD, write=sink.write, flush=lambda: None)
                self.assert_verdict(turn.analysis, "SUPPORTED")
                self.assertEqual(turn.analysis._sources.origin.turn.session_id, session_id)
                analyses.append(turn.analysis)
            left, right = analyses
            self.assertEqual(left._sources.origin.turn.attempt, right._sources.origin.turn.attempt)
            self.assertIsNot(left._sources.origin, right._sources.origin)
            self.assertIsNot(left.frames[0].evidence[0], right.frames[0].evidence[0])

    def test_gcx_g01_public_nested_assessment_keeps_scope_under_real_path_reordering(self):
        """A new role noun and spacing contrast, with no replacement Grammar output."""
        expected_frames = NEGATED_PERSON, role("SPEAKER", "นักเรียน")
        cases = (
            ("  เขาไม่ดี.  ผมเป็นนักเรียน  ", ".", "PUNCTUATION", (8, 9), (10, 11), (5, 8)),
            ("เขาไม่ดี และผมเป็นนักเรียน", "และ", "LINK", (9, 12), (9, 12), (3, 6)),
        )

        def reversed_paths(graph, end, limit):
            return reversed(tuple(paths(graph, end, limit)))

        for text, cue, cue_kind, cue_nfc, cue_raw, neg_raw in cases:
            for reverse in (False, True):
                route = "reversed lattice traversal" if reverse else "public"
                with self.subTest(cue=cue, route=route):
                    if reverse:
                        with patch.object(pilot, "paths", side_effect=reversed_paths):
                            result = public(text, graph_profile="A")
                    else:
                        result = public(text, graph_profile="A")
                    for word, kind, span, raw in (("ไม่", "NEG", (3, 6), neg_raw),
                                                   (cue, cue_kind, cue_nfc, cue_raw)):
                        self.assertTrue(any(
                            edge.surface == word and edge.entry.kind == kind
                            and edge.evidence.nfc_span == span and edge.evidence.raw_span == raw
                            for edge in result.lexemes
                        ), (word, kind, span, raw))
                    self.assertTrue(any(edge.surface == "ดี" and edge.entry.sense_id == "s.127"
                                        and edge.entry.status == "GROUNDED" for edge in result.lexemes))
                    self.assert_verdict(result, "SUPPORTED")
                    self.assertEqual(tuple(map(meaning, result.frames)), expected_frames)
                    self.assertEqual(tuple(act.function for act in result.acts), ("STATE", "STATE"))
                    self.assertEqual(result.plan.strategy, "ABSTAIN")
                    candidate = result.candidates[result.selected_indices[0]]
                    self.assert_owned_evidence(candidate, candidate.lexical_path, result.view)
                    admission, = result.plan._assessments
                    self.assertEqual(admission.reason, "ACCEPTED")
                    proof = admission.proof
                    self.assertIs(proof.owner.origin.view, result.view)
                    self.assertIs(proof.clause, candidate.acts[0])
                    self.assertIs(proof.frame, result.frames[0])
                    binding = self.assert_bound_relation(proof, candidate, COORDINATION)
                    self.assertEqual((binding.cue.surface, binding.cue.entry.kind), (cue, cue_kind))
                    if cue_kind == "LINK":
                        self.assertEqual(binding.cue.entry.sense_id, "s.096")
                    negation = proof.resolve("assessment.evidence_refs.negation")
                    self.assertEqual((negation.surface, negation.entry.concept), ("ไม่", "NEGATIVE"))
                    self.assertEqual(text[slice(*negation.evidence.raw_span)], "ไม่")

    def test_gcx_b01_partial_boundaries_keep_unknown_contents_in_both_directions(self):
        knowledge = foundation_knowledge()
        cases = (
            (PARTIAL_PAIR, (10, 24), (8, 9), ("STATE", "PARTIAL_ARGUMENT")),
            (PARTIAL_REVERSE, (0, 14), (14, 15), ("PARTIAL_ARGUMENT", "STATE")),
            ("  เขาไม่ดี.  ผมไปร้านกาแฟมา  ", (11, 25), (8, 9), ("STATE", "PARTIAL_ARGUMENT")),
            ("  ผมไปร้านกาแฟมา.  เขาไม่ดี  ", (0, 14), (14, 15), ("PARTIAL_ARGUMENT", "STATE")),
        )
        for text, fragment, separator, acts in cases:
            source = view(text)
            expected_raw = (text.index("."), text.index(".") + 1)
            with self.subTest(text=text, route="public"):
                result = public(text)
                self.assert_verdict(result, "PARTIAL")
                self.assertEqual(tuple(map(meaning, result.frames)), (NEGATED_PERSON,))
                self.assertEqual(tuple(act.function for act in result.acts), acts)
                self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
                candidate = result.candidates[result.selected_indices[0]]
                admission, = result.plan._assessments
                self.assertEqual(admission.reason, "ACCEPTED")
                self.assertIs(admission.proof.frame, result.frames[0])
                self.assertEqual(result.plan.basis, admission.proof.paths)
                binding = self.assert_bound_relation(admission.proof, candidate, INDEPENDENT)
                self.assertEqual((binding.cue.evidence.nfc_span, binding.cue.evidence.raw_span),
                                 (separator, expected_raw))
                self.assert_independent_content(candidate, fragment, result.view)
            with self.subTest(text=text, route="isolated parent sequence"):
                candidate, = (record for record in sequence_probe(source, knowledge, fragment=True)
                              if tuple(map(relation_shape, record.relations)) == (INDEPENDENT,)
                              and any(frame.assessment for frame in record.frames))
                registry = AnalysisSources.capture(AnalysisOrigin(source, None), (candidate,))
                boundary, = candidate.relations
                proposal = AssessmentProposal(registry.owners[0], candidate.frames[0], candidate.acts,
                                              candidate.relations, boundary)
                admission = admit_assessment(source, registry.select((candidate,)), proposal)
                self.assertEqual((admission.reason, candidate.unknown), ("ACCEPTED", (fragment,)))
                self.assertEqual(tuple(act.function for act in candidate.acts), acts)
                binding = self.assert_bound_relation(admission.proof, candidate, INDEPENDENT)
                self.assertEqual((binding.cue.evidence.nfc_span, binding.cue.evidence.raw_span),
                                 (separator, expected_raw))
                self.assert_independent_content(candidate, fragment, source)

    def test_gcx_b02_reverse_boundary_b1_rejects_overlap_and_equal_span_foreign_cue(self):
        """Hold source and interpretation constant while mutating one proof input."""
        source = view(PARTIAL_REVERSE)
        allowed_span, overlap_span = ((0, 14),), ((0, 15),)
        allowed, overlap, foreign = "ACCEPTED", "INVALID_INDEPENDENT_BOUNDARY", "FOREIGN_RELATION_EVIDENCE"
        candidate, = (record for record in sequence_probe(source, foundation_knowledge(), fragment=True)
                      if tuple(map(relation_shape, record.relations)) == (INDEPENDENT,)
                      and any(frame.assessment for frame in record.frames))
        boundary, = candidate.relations
        foreign_boundary = replace(boundary, evidence=replace(boundary.evidence))
        cases = (
            ("control", allowed_span, boundary, allowed),
            ("unknown includes period", overlap_span, boundary, overlap),
            ("cue evidence of equal value", allowed_span, foreign_boundary, foreign),
        )
        for label, unknown, relation, expected in cases:
            with self.subTest(fault=label):
                proposal_record = replace(candidate, unknown=unknown, relations=(relation,))
                registry = AnalysisSources.capture(AnalysisOrigin(source, None), (proposal_record,))
                proposal = AssessmentProposal(registry.owners[0], proposal_record.frames[0], proposal_record.acts,
                                              proposal_record.relations, relation)
                admission = admit_assessment(source, registry.select((proposal_record,)), proposal)
                self.assertEqual(admission.reason, expected)
                if expected == allowed:
                    self.assert_bound_relation(admission.proof, proposal_record, INDEPENDENT)
                else:
                    self.assertIsNone(admission.proof)

    def test_gcx_r01_grounded_noun_and_place_are_separate_destination_permissions(self):
        standalone = "ผมไปร้านกาแฟมา"
        legacy_composite = "หนังสือดี. ผมไปร้านกาแฟมา"
        expected = (
            ("LEXICAL_ONLY", False, "PARTIAL", ()),
            ("GROUNDED", False, "PARTIAL", ()),
            ("GROUNDED", True, "SUPPORTED", (("MOVE", "DESTINATION", "ร้านกาแฟ"),)),
        )
        base = foundation_knowledge()
        self.assertTrue(bundled_vocabulary().contains("ร้านกาแฟ"))
        self.assertFalse(base.exact("ร้านกาแฟ"))
        for status, place, verdict, frames in expected:
            with self.subTest(status=status, place=place):
                snapshot = build_knowledge(destination_resource(status, place=place), base=base)
                self.assertEqual("ร้านกาแฟ" in snapshot.places, place)
                direct = public(standalone, knowledge=snapshot, graph_profile="A")
                self.assert_verdict(direct, verdict)
                self.assertEqual(tuple((f.predicate, f.concept, f.object) for f in direct.frames), frames)
                graph, lexemes = build_lattice(direct.view, Budget().max_edges, snapshot)
                entry, = snapshot.exact("ร้านกาแฟ")
                observed, = (edge for edge in lexemes if edge.entry is entry.entry)
                self.assertEqual((observed.evidence.nfc_span, observed.evidence.raw_span), ((4, 12), (4, 12)))
                self.assertEqual(any(edge is observed for edge in graph[4]), status == "GROUNDED")
                record = direct.candidates[direct.selected_indices[0]]
                if place:
                    self.assertEqual(tuple(a.function for a in record.acts), ("SHARE",))
                    self.assertEqual(record.references, ())
                    destination, = (edge for edge in record.lexical_path if edge.entry is entry.entry)
                    self.assertTrue(any(piece is destination.evidence for piece in record.frames[0].evidence))
                    self.assert_owned_evidence(record, record.lexical_path, direct.view)
                else:
                    self.assertEqual(tuple(a.function for a in record.acts), ("PARTIAL_ARGUMENT",))
                    ref, = record.references
                    self.assertEqual((ref.role, ref.status), ("DESTINATION", "UNRESOLVED"))
                legacy = public(legacy_composite, knowledge=snapshot, graph_profile="A")
                self.assert_verdict(legacy, verdict)
                expected_relation = COORDINATION if place else INDEPENDENT
                self.assertEqual(tuple(map(relation_shape, legacy.relations)), (expected_relation,))
                if place:
                    protected = public(PARTIAL_PAIR, knowledge=snapshot, graph_profile="A")
                    self.assert_verdict(protected, "UNSUPPORTED")
                    self.assertFalse(protected.frames)

    def test_gcx_r02_quality_status_switch_and_mixed_snapshot_keep_licensing(self):
        text = "เขาเป็นนักเรียนไม่สุภาพ"
        expected = role("THIRD_PARTY", "นักเรียน", modifier="NEGATIVE", sense=TRANSFER_SENSE)
        observed_id = "gcx.suphap.observed"
        base = foundation_knowledge()
        lexical, grounded = transfer_resources()
        self.assertFalse(base.exact("สุภาพ"))
        self.assertEqual(lexical, replace(grounded, senses=lexical.senses))
        self.assertEqual(lexical.senses, (replace(grounded.senses[0], status="LEXICAL_ONLY", concept=""),))
        mixed = replace(grounded, senses=(*grounded.senses, replace(lexical.senses[0], id=observed_id)),
                        forms=(*grounded.forms, replace(grounded.forms[0], sense=observed_id)))
        snapshots = tuple(_build_snapshot((*base.resources, resource)) for resource in (lexical, grounded, mixed))
        cases = (
            ("lexical", 0, (("LEXICAL_ONLY", TRANSFER_SENSE),), "UNSUPPORTED"),
            ("grounded", 1, (("GROUNDED", TRANSFER_SENSE),), "SUPPORTED"),
            ("mixed", 2, (("GROUNDED", TRANSFER_SENSE), ("LEXICAL_ONLY", observed_id)), "SUPPORTED"),
        )
        for order in (cases, cases[::-1]):
            for label, index, rows, verdict in order:
                with self.subTest(order=order[0][0], snapshot=label):
                    snapshot = snapshots[index]
                    result = public(text, knowledge=snapshot, graph_profile="A")
                    self.assert_verdict(result, verdict)
                    actual = sorted((edge.entry.status, edge.entry.sense_id) for edge in result.lexemes
                                    if edge.surface == "สุภาพ" and edge.evidence.nfc_span == (18, 23))
                    self.assertEqual(actual, sorted(rows))
                    graph, _ = build_lattice(result.view, Budget().max_edges, snapshot)
                    grounded_ids = tuple(edge.entry.sense_id for edge in graph[18] if edge.surface == "สุภาพ")
                    self.assertEqual(grounded_ids, (TRANSFER_SENSE,) if verdict == "SUPPORTED" else ())
                    if verdict == "UNSUPPORTED":
                        self.assertFalse(result.frames)
                        self.assertFalse(result.selected_indices)
                        continue
                    frame, = result.frames
                    self.assertEqual(meaning(frame), expected)
                    self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_ENTITY")
                    admission, = result.plan._assessments
                    self.assertEqual(admission.reason, "ACCEPTED")
                    proof = admission.proof
                    quality_edge = proof.resolve("assessment.evidence_refs.quality")
                    self.assertIs(quality_edge.entry, snapshot.sense(TRANSFER_SENSE)[0].entry)
                    self.assertEqual(quality_edge.evidence.raw_span, (18, 23))
                    self.assertIs(proof.owner.origin, result._sources.origin)
                    candidate = result.candidates[result.selected_indices[0]]
                    self.assertIs(candidate, proof.owner.candidate)
                    self.assert_owned_evidence(candidate, candidate.lexical_path, result.view)
