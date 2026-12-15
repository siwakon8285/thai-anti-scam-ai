"""Typed Candidate Ownership cases from the R36-S2 Final Test Matrix."""

from dataclasses import dataclass, field, replace
from io import StringIO
import json
import unittest
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.assessment_binding import AssessmentProposal, admit_assessment
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.grammar import parse
from experiments.thai_pilot.interactive import _json
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import Lexeme, build_lattice, paths
from experiments.thai_pilot.model import (
    Act, AssessedFrame, AssessmentEvidenceRefs, Candidate, Frame, QualityAssessment, Relation, UnresolvedReference,
)
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.planner import _plan_assessment
from experiments.thai_pilot.resources import Entry
from experiments.thai_pilot.source_binding import AnalysisOrigin, AnalysisSources, CandidateOwner, begin_analysis
from thai_ai.conversation import TurnKey

from ._pilot_provenance_fixtures import accepted_proof, analyze_equal_paths, owned_projection, reissued_peer


TURN = TurnKey("s2-phase1", 0, 2)
QUALITY_SENSE = "s.127"
ASSESSMENT_RULE = "S1_QUALITY_ASSESSMENT"


@dataclass(frozen=True)
class FixtureOwner:
    # Test witness assigned before Arbitration. These tokens stay out of the Runtime API.
    turn: TurnKey
    analysis: object
    candidate: object = field(default_factory=object)


@dataclass(frozen=True)
class Reading:
    owner: FixtureOwner
    record: Candidate


def lexical_path(source, start, *slots):
    """Place grounded entries in a fixture TextView, including synthetic surface aliases."""
    knowledge = foundation_knowledge()
    path = []
    for kind, canonical, width in slots:
        entry, = (row.entry for row in knowledge.lexical_class(kind) if row.surface == canonical)
        end = start + width
        path.append(Lexeme(source.nfc[start:end], entry, source.span(start, end)))
        start = end
    return tuple(path)


def quality_frame(path, person, *, negative=False):
    return AssessedFrame(
        "ATTRIBUTE", "QUALITY", polarity="NEGATIVE" if negative else "POSITIVE",
        negates="PREDICATE" if negative else None, evidence=tuple(edge.evidence for edge in path),
        assessment=QualityAssessment(
            "CLAUSE_PREDICATE", person, QUALITY_SENSE, "ดี", None,
            AssessmentEvidenceRefs(0, 2, 1) if negative else AssessmentEvidenceRefs(0, 1),
        ),
    )


def reading(analysis, path, frame, *, turn=TURN):
    rules = (ASSESSMENT_RULE,) if frame.assessment else ()
    return Reading(FixtureOwner(turn, analysis), Candidate(
        (frame,), (Act("STATE", (path[0].start, path[-1].end)),), rules=rules, lexical_path=path,
    ))


def negative_third_party(source, analysis, *, turn=TURN):
    path = lexical_path(source, 0, ("PERSON", "เขา", 3), ("NEG", "ไม่", 3), ("QUALITY", "ดี", 2))
    return reading(analysis, path, quality_frame(path, "THIRD_PARTY", negative=True), turn=turn)


def decoy_fixture():
    source, analysis = view("เขาไม่ดี"), object()
    expected = negative_third_party(source, analysis)
    path = lexical_path(source, 0, ("PERSON", "คุณ", 3), ("QUALITY", "ดี", 5))
    return source, expected, reading(analysis, path, quality_frame(path, "ADDRESSEE"))


def admitted_assessment_with_decoy():
    source, expected, decoy = decoy_fixture()
    knowledge = foundation_knowledge()
    origin = begin_analysis(source, TURN, knowledge)
    budget = pilot.Budget()
    lattice, _ = build_lattice(source, budget.max_edges, knowledge)
    readings = (
        (candidate, path)
        for path in paths(lattice, len(source.nfc), budget.max_paths)
        for candidate in parse(path, None, budget.max_composition_steps, knowledge, compositional=True,
                               conversation_foundation=True, pragmatic=True, analysis_origin=origin)
        if candidate.frames == expected.record.frames and candidate.acts == expected.record.acts
    )
    (candidate, path), = readings
    rejections = set()
    owner = pilot._registered_reading(origin, candidate, path, rejections)
    if owner is None:
        raise ValueError(f"Could not register the assessment fixture: {sorted(rejections)}")
    sources = AnalysisSources.capture(origin, (owner.candidate, decoy.record))
    if sources.select((decoy.record,)).admitted_owners(source):
        raise ValueError("The diagnostic decoy must have no Admission")
    return source, Reading(expected.owner, owner.candidate), decoy, sources


def produced_negative_assessment(turn=TURN):
    result = pilot._analyze_request("เขาไม่ดี", turn=turn)
    (record,), selection = owned_projection(result)
    owner, = selection.admitted_owners(result.view)
    return result, Reading(FixtureOwner(turn, owner.origin, owner.identity), record), owner


def assessment_peers():
    result, active, owner = produced_negative_assessment()
    peer = reissued_peer(owner)
    donor = Reading(FixtureOwner(owner.origin.turn, owner.origin, peer.identity), peer.candidate)
    sources = AnalysisSources.capture(owner.origin, (active.record, donor.record))
    return result.view, active, donor, sources


def ambiguity_fixture(kind):
    analysis = object()
    if kind == "clause-quality":
        source = view("ผมไม่ดี")
        first = lexical_path(source, 0, ("PERSON", "ผม", 2), ("QUALITY", "ดี", 5))
        second = lexical_path(source, 0, ("PERSON", "ผม", 2), ("NEG", "ไม่", 3), ("QUALITY", "ดี", 2))
        return source, (reading(analysis, first, quality_frame(first, "SPEAKER")),
                        reading(analysis, second, quality_frame(second, "SPEAKER", negative=True)))

    source = view("ผมไม่เป็นครูไม่ดี")
    first = lexical_path(source, 0, ("PERSON", "ผม", 2), ("COPULA", "เป็น", 7), ("ROLE_NOUN", "ครู", 3),
                         ("NEG", "ไม่", 3), ("QUALITY", "ดี", 2))
    second = lexical_path(source, 0, ("PERSON", "ผม", 2), ("NEG", "ไม่", 3), ("COPULA", "เป็น", 4),
                          ("ROLE_NOUN", "ครู", 8))
    qualified = AssessedFrame(
        "ATTRIBUTE", "ROLE", actor="SPEAKER", object="ครู", evidence=tuple(edge.evidence for edge in first),
        assessment=QualityAssessment("ROLE_COMPLEMENT", None, QUALITY_SENSE, "ดี", "NEGATIVE",
                                     AssessmentEvidenceRefs(0, 4, 3, 1, 2)),
    )
    negated = Frame("ATTRIBUTE", "ROLE", actor="SPEAKER", object="ครู", polarity="NEGATIVE", negates="PREDICATE",
                    evidence=tuple(edge.evidence for edge in second))
    return source, (reading(analysis, first, qualified), reading(analysis, second, negated))


def arbitrate(source, readings):
    # Inject only the two typed grammar readings. Runtime admits, arbitrates and plans them.
    paths = tuple(item.record.lexical_path for item in readings)
    lexemes = tuple(edge for path in paths for edge in path)
    graph = {}
    for edge in lexemes:
        graph.setdefault(edge.start, []).append(edge)

    def typed_grammar(path, *_args, **_kwargs):
        owner, = (item for item in readings if path is item.record.lexical_path)
        return (owner.record,)

    with (patch.object(pilot, "build_lattice", return_value=(graph, lexemes)),
          patch.object(pilot, "paths", return_value=paths),
          patch.object(pilot, "parse", side_effect=typed_grammar)):
        return pilot.analyze(source.raw, graph_profile="A", conversation_foundation=True,
                             external_vocabulary=False)


def planner_input(source, readings, expected, projection=None, *, sources=None, status="SUPPORTED", assessment_focus=None):
    """Enter at the actual post-Arbitration handoff with a fixture-selected owner."""
    candidates = tuple(item.record for item in readings)
    if sources is None:
        sources = AnalysisSources.capture(AnalysisOrigin(source, readings[0].owner.turn), candidates)
    visible = projection if projection is not None else expected.record
    selection = tuple(index for index, item in enumerate(readings) if item is expected)
    return pilot._result(
        source, status, candidates=candidates,
        frames=visible.frames, acts=visible.acts, relations=visible.relations, unknown=visible.unknown,
        selected_indices=selection, refined_plan=True, conversation_foundation=True, sources=sources,
        assessment_focus=assessment_focus,
    )


def multiclause_fixture():
    source, analysis = view("เขาไม่ดีและผมไม่ดี.คุณดี"), object()
    main = negative_third_party(source, analysis)
    first, = main.record.frames
    cue, = lexical_path(source, 8, ("LINK", "และ", 3))
    second = lexical_path(source, cue.end, ("PERSON", "ผม", 2), ("NEG", "ไม่", 3), ("QUALITY", "ดี", 2))
    boundary = second[-1].end
    pause = Lexeme(".", Entry(".", "PUNCTUATION", "."), source.span(boundary, boundary + 1))
    third = lexical_path(source, pause.end, ("PERSON", "คุณ", 3), ("QUALITY", "ดี", 2))
    acts = (*main.record.acts, Act("STATE", (second[0].start, second[-1].end)),
            Act("STATE", (third[0].start, third[-1].end)))
    # The cue coordinates the first two clauses. The third is unrelated to this cue.
    relations = (Relation("COORDINATION", 0, 1, cue.evidence), Relation("DISCOURSE_BOUNDARY", 1, 2, pause.evidence))
    candidate = replace(main.record, frames=(first, quality_frame(second, "SPEAKER", negative=True),
                                             quality_frame(third, "ADDRESSEE")), acts=acts,
                        relations=relations, lexical_path=(*main.record.lexical_path, cue, *second, pause, *third),
                        rules=(ASSESSMENT_RULE,) * 3)
    return source, Reading(main.owner, candidate)


class CandidateOwnershipTests(unittest.TestCase):
    def assert_selected(self, result, ordered, expected_owners):
        self.assertEqual(len(result.candidates), len(ordered))
        self.assertEqual(len(result.selected_indices), len(expected_owners))
        resolved = set()
        for index in result.selected_indices:
            self.assertIn(index, range(len(ordered)))
            actual = result.candidates[index]
            # _analyze copies Candidate when it adds lexical_path. Match the fixture's original proof.
            matches = [item for item in ordered if actual.frames and actual.frames[0] is item.record.frames[0]]
            self.assertEqual(len(matches), 1, "selected Frame has no unique fixture origin")
            match, = matches
            self.assertIs(match, ordered[index], "selected index no longer points to the expected owner")
            for field_name in ("frames", "acts", "relations", "lexical_path"):
                projected, owned = getattr(actual, field_name), getattr(match.record, field_name)
                self.assertEqual(len(projected), len(owned))
                for actual_item, expected_item in zip(projected, owned):
                    self.assertIs(actual_item, expected_item, f"foreign proof in selected {field_name}")
            resolved.add(match.owner)
        self.assertEqual(resolved, set(expected_owners))

    def assert_support(self, result):
        self.assertEqual((result.status, result.sufficiency.search), ("SUPPORTED", "COMPLETE"))

    def assert_pq_sources(self, result, owner):
        frame, = result.frames
        self.assertIs(frame, owner.record.frames[0])
        self.assertIs(result.acts, owner.record.acts)
        self.assertIs(result.relations, owner.record.relations)
        self.assertEqual((frame.assessment.person, frame.assessment.quality_sense_id, frame.predicate,
                          frame.polarity, frame.negates, frame.scope, frame.modality),
                         ("THIRD_PARTY", QUALITY_SENSE, "ATTRIBUTE", "NEGATIVE", "PREDICATE", "DIRECT", "ASSERTED"))
        self.assertEqual((frame.assessment.attachment, frame.assessment.modifier_polarity),
                         ("CLAUSE_PREDICATE", None))
        refs = frame.assessment.evidence_refs
        self.assertEqual((refs.subject, refs.negation, refs.quality, refs.copula, refs.role_head), (0, 1, 2, None, None))
        for ref, kind in ((refs.subject, "PERSON"), (refs.quality, "QUALITY"), (refs.negation, "NEG")):
            edge = owner.record.lexical_path[ref]
            self.assertIs(frame.evidence[ref], edge.evidence)
            self.assertEqual(edge.entry.kind, kind)
            self.assertEqual(edge.evidence, result.view.span(edge.start, edge.end))

    def assert_frozen_basis(self, response):
        required = {"owner.acts", "assessment.attachment", "frame.polarity", "assessment.evidence_refs.subject",
                    "assessment.evidence_refs.quality", "assessment.evidence_refs.negation"}
        self.assertIsInstance(response.basis, tuple)
        self.assertLessEqual(required, set(response.basis), f"actual Plan.basis: {response.basis!r}")

    def assert_pq(self, response):
        self.assertEqual(response.strategy, "ACKNOWLEDGE_SCOPED")
        # These are necessary surface checks. The structural and source assertions use the typed fixture.
        self.assertIn("คนที่พูดถึง", response.text)
        self.assertIn("ไม่ดี", response.text)

    def assert_alternative_proof(self, item, meaning, slots, source):
        frame, = item.frames
        assessment = frame.assessment
        person = assessment.person if assessment and assessment.person else frame.actor
        modifier = assessment.modifier_polarity if assessment else None
        self.assertEqual((person, frame.object, frame.polarity, modifier, frame.negates), meaning)
        self.assertEqual((frame.predicate, frame.scope, frame.modality), ("ATTRIBUTE", "DIRECT", "ASSERTED"))
        self.assertEqual(assessment is not None, slots is not None)
        if assessment:
            refs = assessment.evidence_refs
            self.assertEqual((assessment.quality_sense_id, assessment.attachment),
                             (QUALITY_SENSE, "ROLE_COMPLEMENT" if frame.object else "CLAUSE_PREDICATE"))
            self.assertEqual((refs.subject, refs.quality, refs.negation, refs.copula, refs.role_head), slots)
            for ref, kind in zip(slots, ("PERSON", "QUALITY", "NEG", "COPULA", "ROLE_NOUN")):
                if ref is not None:
                    self.assertEqual(item.lexical_path[ref].entry.kind, kind)
            self.assertEqual(item.lexical_path[refs.quality].entry.sense_id, QUALITY_SENSE)
        else:
            self.assertEqual(tuple(edge.entry.kind for edge in item.lexical_path),
                             ("PERSON", "NEG", "COPULA", "ROLE_NOUN"))
        self.assertEqual(len(frame.evidence), len(item.lexical_path))
        for evidence, edge in zip(frame.evidence, item.lexical_path):
            self.assertIs(evidence, edge.evidence)
            self.assertEqual(evidence, source.span(edge.start, edge.end))

    def assert_abstains(self, result, reason):
        self.assert_support(result)
        self.assertEqual(result.plan.strategy, "ABSTAIN", f"unsafe Plan: {result.plan!r}")
        self.assertEqual(result.sufficiency.response, "ABSTAIN")
        admission, = result.plan._assessments
        self.assertEqual(admission.reason, reason)
        self.assertIsNone(admission.proof)

    def assert_bound_to(self, result, candidate):
        admission, = result.plan._assessments
        self.assertEqual(admission.reason, "ACCEPTED")
        proof = admission.proof
        self.assertIs(proof.owner.candidate, candidate)
        self.assertIs(proof.owner.origin, result._sources.origin)
        self.assertIs(proof.frame, result.frames[0])
        self.assertEqual(proof.resolve("owner.acts"), (proof.clause,))
        self.assertTrue(any(proof.clause is act for act in candidate.acts))
        self.assertEqual(proof.resolve("assessment.attachment"), proof.frame.assessment.attachment)
        self.assertEqual(proof.resolve("frame.polarity"), proof.frame.polarity)
        for name, edge in proof.slots:
            resolved = proof.resolve(f"assessment.evidence_refs.{name}")
            ref = getattr(proof.frame.assessment.evidence_refs, name)
            self.assertIs(resolved, edge)
            self.assertIs(resolved.evidence, proof.frame.evidence[ref])
            self.assertTrue(any(resolved is owned for owned in candidate.lexical_path))
        for path in result.plan.basis:
            self.assertIsNotNone(proof.resolve(path))
        return proof

    def test_s2_t10_decoy_is_not_offered_as_owner(self):
        source, owner, decoy = decoy_fixture()
        self.assertNotEqual(owner.owner.candidate, decoy.owner.candidate)
        ordered = (decoy, owner)
        with patch.object(pilot, "plan", wraps=pilot.plan) as planner:
            result = planner_input(source, ordered, owner)
        self.assert_support(result)
        self.assertEqual(result.selected_indices, (1,))
        self.assert_selected(result, ordered, (owner.owner,))
        offered, = planner.call_args.args[2]
        self.assertIs(offered, owner.record)
        self.assert_pq_sources(result, owner)

    def test_s2_t10_preserves_owned_pq_and_frozen_basis(self):
        from experiments.thai_pilot import planner

        source, owner, peer, sources = assessment_peers()
        with (patch.object(planner, "_assessment_grant", wraps=planner._assessment_grant) as grant,
              patch.object(planner, "assessment_clause", wraps=planner.assessment_clause) as realize):
            result = planner_input(source, (peer, owner), owner, sources=sources)
        with self.subTest(check="PQ"):
            self.assert_pq(result.plan)
        with self.subTest(check="frozen symbolic paths"):
            self.assert_frozen_basis(result.plan)
            proof = self.assert_bound_to(result, owner.record)
            grant.assert_called_once()
            _, selection, final_admission = grant.call_args.args
            self.assertIs(accepted_proof(final_admission), proof)
            self.assertEqual(selection.admitted_owners(source), (proof.owner,))
            self.assertIs(result.plan.publication_decision.result.witness.owner, proof.owner)
            self.assertEqual(result.plan.basis, proof.paths)
            realize.assert_called_once_with(proof.frame)

    def test_s2_t10_qualified_role_binds_a_different_licensed_sense(self):
        source = view("คุณเป็นนักเรียนไม่สุภาพ")

        # All five slots use the same compiled snapshot and lattice.
        path = _qualified_role_fixture_path(source)
        entry = path[-1].entry

        frame = AssessedFrame(
            "ATTRIBUTE", "ROLE", actor="ADDRESSEE", object="นักเรียน", evidence=tuple(edge.evidence for edge in path),
            assessment=QualityAssessment("ROLE_COMPLEMENT", None, "fixture.q2", "สุภาพ", "NEGATIVE",
                                         AssessmentEvidenceRefs(0, 4, 3, 1, 2)),
        )
        owner = reading(object(), path, frame)
        result = planner_input(source, (owner,), owner)
        proof = self.assert_bound_to(result, owner.record)
        self.assertEqual(proof.resolve("frame.polarity"), "POSITIVE")
        self.assertEqual(proof.resolve("assessment.modifier_polarity"), "NEGATIVE")
        self.assertIs(proof.resolve("assessment.evidence_refs.quality").entry, entry)
        self.assertIs(proof.resolve("assessment.evidence_refs.copula"), path[1])
        self.assertIs(proof.resolve("assessment.evidence_refs.role_head"), path[2])
        self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_ENTITY")
        self.assertRegex(result.plan.text, "คุณบอกว่าผมเป็นนักเรียน.*บทบาท.*«ไม่สุภาพ»")
        self.assertNotIn("ไม่เป็น", result.plan.text)

    def test_s2_t10_opt_in_plan_uses_actual_turn_and_retains_diagnostic_wire(self):
        sink = StringIO()
        key = TurnKey(TURN.session_id, TURN.generation, 1)
        turn = step(new_session(key.session_id), "เขาไม่ดี", key=key, write=sink.write, flush=sink.flush)
        result = turn.analysis
        self.assert_support(result)
        selected = result.candidates[result.selected_indices[0]]
        proof = self.assert_bound_to(result, selected)
        self.assertEqual(proof.owner.origin.turn, key)
        self.assertEqual(sink.getvalue(), result.plan.text)
        diagnostic = json.loads(_json(result, turn))
        self.assertNotIn("_sources", diagnostic)
        self.assertEqual(set(diagnostic["plan"]), {
            "strategy", "text", "basis", "goal", "answer_availability", "answer_source",
        })
        self.assertEqual(diagnostic["plan"]["basis"], list(result.plan.basis))

    def test_s2_m06_reorder_keeps_selection_source_and_plan(self):
        source, owner, decoy, sources = admitted_assessment_with_decoy()
        origin = sources.origin
        runtime_owner, runtime_decoy = sources.owners
        self.assertIsNot(runtime_owner, runtime_decoy)
        for index, ordered in enumerate(((owner, decoy), (decoy, owner))):
            result = planner_input(source, ordered, owner, sources=sources)
            with self.subTest(owner_index=index, check="selection and projection"):
                self.assert_support(result)
                self.assertEqual(result.selected_indices, (index,))
                self.assert_selected(result, ordered, (owner.owner,))
                selected = result._sources.select(tuple(result.candidates[i] for i in result.selected_indices))
                self.assertIs(selected.origin, origin)
                self.assertIs(selected.owners[0], runtime_owner)
                self.assert_pq_sources(result, owner)
            with self.subTest(owner_index=index, check="PQ"):
                self.assert_pq(result.plan)
            with self.subTest(owner_index=index, check="frozen symbolic paths"):
                self.assert_frozen_basis(result.plan)
                self.assertIs(self.assert_bound_to(result, owner.record).owner, runtime_owner)

    def test_s2_m07_keeps_two_owned_readings_and_clarifies(self):
        for construction, meanings, slots in (
            ("clause-quality", (("SPEAKER", None, "POSITIVE", None, None),
                                ("SPEAKER", None, "NEGATIVE", None, "PREDICATE")),
             ((0, 1, None, None, None), (0, 2, 1, None, None))),
            ("role-quality vs role-predicate", (("SPEAKER", "ครู", "POSITIVE", "NEGATIVE", None),
                                               ("SPEAKER", "ครู", "NEGATIVE", None, "PREDICATE")),
             ((0, 4, 3, 1, 2), None)),
        ):
            source, pair = ambiguity_fixture(construction)
            first, second = (item.owner for item in pair)
            self.assertEqual(first.turn, second.turn)
            self.assertIs(first.analysis, second.analysis)
            self.assertIsNot(first.candidate, second.candidate)
            for item in pair:
                self.assertEqual("".join(edge.surface for edge in item.record.lexical_path), source.nfc)
            expected = {item.owner: (meaning, refs) for item, meaning, refs in zip(pair, meanings, slots)}
            for ordered in (pair, pair[::-1]):
                result = arbitrate(source, ordered)
                with self.subTest(construction=construction, reverse=ordered is not pair, check="alternatives"):
                    self.assertEqual((result.status, result.sufficiency.search, result.frames),
                                     ("AMBIGUOUS", "COMPLETE", ()))
                    self.assert_selected(result, ordered, (first, second))
                    for index in result.selected_indices:
                        meaning, refs = expected[ordered[index].owner]
                        self.assert_alternative_proof(result.candidates[index], meaning, refs, source)
                with self.subTest(construction=construction, reverse=ordered is not pair, check="PA"):
                    self.assertEqual(result.plan.strategy, "CLARIFY_PHRASE", result.plan.text)
                    self.assertNotRegex(result.plan.text, "หยุดเรื่อง|จบบทสนทนา")
                    selected = tuple(result.candidates[i] for i in result.selected_indices)
                    sources = result._sources
                    owners = sources.select(selected).owners
                    self.assertEqual(len({owner.identity for owner in owners}), 2)
                    expected_assessments = {owner for owner in owners if owner.candidate.frames[0].assessment}
                    self.assertEqual({item.proof.owner for item in result.plan._assessments}, expected_assessments)
                    # Replay the already arbitrated owner set in the same Analysis with new indices.
                    shifted = pilot._result(result.view, result.status, candidates=selected[::-1], acts=result.acts,
                                            selected_indices=(1, 0), sources=sources)
                    shifted_owners = tuple(shifted.candidates[index] for index in shifted.selected_indices)
                    self.assertEqual(sources.select(shifted_owners).owners, owners)
                    self.assertEqual(shifted.plan.strategy, "CLARIFY_PHRASE")

    def test_s2_n05_accepts_matching_owner_control(self):
        source, owner, donor, sources = assessment_peers()
        result = planner_input(source, (owner, donor), owner, sources=sources)
        active, decoy = result._sources.owners
        self.assertIsNot(active, decoy)
        self.assertIsNot(active.identity, decoy.identity)
        self.assertIs(active.origin, decoy.origin)
        self.assertEqual(active.candidate, decoy.candidate)
        self.assert_support(result)
        self.assert_selected(result, (owner, donor), (owner.owner,))
        self.assert_pq_sources(result, owner)
        self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
        valid = AssessmentProposal(active, owner.record.frames[0], owner.record.acts, ())
        selection = result._sources.select((owner.record,))
        self.assertEqual(admit_assessment(source, selection, valid).reason, "ACCEPTED")
        rejected = _plan_assessment(source, selection, replace(valid, owner=decoy))
        self.assertEqual(rejected.strategy, "ABSTAIN")
        self.assertEqual(rejected._assessments[0].reason, "FOREIGN_OWNER")

    def test_s2_n05_equal_candidates_are_bound_before_semantic_coalescing(self):
        registered = {}
        bind_reading, semantic_key = CandidateOwner.from_reading, pilot._semantic_key

        def bind(origin, candidate, path):
            owner = bind_reading(origin, candidate, path)
            registered[id(candidate)] = owner
            return owner

        def compare(candidate):
            self.assertIn(id(candidate), registered)
            return semantic_key(candidate)

        with (patch.object(CandidateOwner, "from_reading", side_effect=bind),
              patch.object(pilot, "_semantic_key", side_effect=compare)):
            result = analyze_equal_paths(
                "เขาไม่ดี", matches=lambda path: path[-1].entry.sense_id == QUALITY_SENSE,
                conversation_foundation=True,
            )
        (first, second), = result._sources._equivalent_groups
        self.assertEqual(tuple(registered.values()), (first, second))
        self.assertIsNot(first.identity, second.identity)
        self.assertIs(first.origin, second.origin)
        self.assertEqual(semantic_key(first.candidate), semantic_key(second.candidate))
        self.assert_support(result)
        selected, = (result.candidates[index] for index in result.selected_indices)
        self.assertIn(self.assert_bound_to(result, selected).owner, (first, second))

    def test_s2_n05_rejects_equal_cross_owner_evidence_and_missing_owner(self):
        source, owner, donor, sources = assessment_peers()
        self.assertIsNot(owner.owner.candidate, donor.owner.candidate)
        self.assertEqual(pilot._semantic_key(owner.record), pilot._semantic_key(donor.record))
        frame, = owner.record.frames
        other, = donor.record.frames
        evidence = list(frame.evidence)
        for index in (frame.assessment.evidence_refs.quality, frame.assessment.evidence_refs.negation):
            self.assertEqual(evidence[index], other.evidence[index])
            self.assertIsNot(evidence[index], other.evidence[index])
            evidence[index] = other.evidence[index]
        forged = replace(frame, evidence=tuple(evidence))
        self.assertEqual(forged, frame)
        with self.subTest(fault="equal cross-owner QUALITY and NEG"):
            self.assert_abstains(planner_input(source, (owner, donor), owner,
                                               replace(owner.record, frames=(forged,)), sources=sources), "FOREIGN_LEXICAL_EVIDENCE")
        with self.subTest(fault="missing selected owner"):
            self.assert_abstains(planner_input(source, (owner,), None, owner.record, sources=sources), "MISSING_OWNER")
        with self.subTest(fault="missing typed assessment projection"):
            stripped = Frame("ATTRIBUTE", "QUALITY", polarity="NEGATIVE", negates="PREDICATE", evidence=frame.evidence)
            self.assert_abstains(planner_input(source, (owner,), owner,
                                               replace(owner.record, frames=(stripped,)), sources=sources), "MISSING_ASSESSMENT")

    def test_s2_n05_rejects_stale_owner(self):
        analysis, current, current_owner = produced_negative_assessment()
        source, active = analysis.view, analysis._sources
        selection = active.select((current.record,))
        valid = AssessmentProposal(current_owner, current.record.frames[0], current.record.acts, ())
        self.assertEqual(admit_assessment(source, selection, valid).reason, "ACCEPTED")
        other_session = TurnKey("s2-other-session", TURN.generation, TURN.attempt)
        self.assertEqual(other_session.turn_id, TURN.turn_id)
        for stale_case, stale_turn, reason in (
            ("prior Analysis", TURN, "STALE_ANALYSIS"),
            ("prior Turn", replace(TURN, attempt=1), "STALE_TURN"),
            ("other Session with the same turn_id", other_session, "FOREIGN_SESSION"),
        ):
            other, stale, stale_owner = produced_negative_assessment(stale_turn)
            self.assertEqual(stale.record, current.record)
            old = other._sources
            proposal = AssessmentProposal(stale_owner, stale.record.frames[0], stale.record.acts, ())
            with self.subTest(source=stale_case):
                self.assertEqual(admit_assessment(other.view, old.select((stale.record,)), proposal).reason, "ACCEPTED")
                response = _plan_assessment(source, selection, proposal)
                self.assertEqual(response.strategy, "ABSTAIN")
                self.assertFalse(response.basis)
                rejection, = response._assessments
                self.assertEqual(rejection.reason, reason)
                self.assertIsNone(rejection.proof)

    def test_s2_n06_accepts_same_clause_control(self):
        source, owner = multiclause_fixture()
        focus = replace(owner.record, frames=owner.record.frames[:1])
        result = planner_input(source, (owner,), owner, focus, assessment_focus=owner.record.frames[0])
        self.assert_support(result)
        self.assertTrue(pilot._valid_candidate(owner.record, len(source.nfc)))
        self.assertEqual("".join(edge.surface for edge in owner.record.lexical_path), source.nfc)
        self.assert_selected(result, (owner,), (owner.owner,))
        self.assert_pq_sources(result, owner)
        self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
        proof = self.assert_bound_to(result, owner.record)
        self.assertEqual(len(owner.record.relations), 2)
        self.assertEqual(len(proof.relations), 1)
        self.assertIs(proof.relations[0], owner.record.relations[0])
        self.assertIs(proof.resolve("owner.relations")[0], owner.record.relations[0])

    def test_s2_n06_rejects_cross_clause_sources(self):
        analysis = pilot.analyze("เขาไม่ดีและผมไม่ดี")
        (candidate,), selection = owned_projection(analysis)
        source, sources = analysis.view, analysis._sources
        registered, = selection.admitted_owners(source)
        owner = Reading(FixtureOwner(TURN, registered.origin, registered.identity), candidate)
        frame, other = candidate.frames
        focus = replace(candidate, frames=(frame,))
        for slot in ("quality", "negation"):
            ref = getattr(frame.assessment.evidence_refs, slot)
            borrowed = other.evidence[ref]
            self.assertLessEqual(focus.acts[0].span[1], borrowed.nfc_span[0])
            self.assertTrue(any(edge.evidence is borrowed for edge in owner.record.lexical_path))
            evidence = (*frame.evidence[:ref], borrowed, *frame.evidence[ref + 1:])
            with self.subTest(fault=f"cross-clause {slot}"):
                forged = replace(focus, frames=(replace(frame, evidence=evidence),))
                self.assert_abstains(planner_input(source, (owner,), owner, forged, assessment_focus=frame, sources=sources),
                                     "CROSS_CLAUSE_EVIDENCE")
        with self.subTest(fault="Act from another clause"):
            valid = replace(focus, acts=focus.acts[:1], relations=())
            result = planner_input(source, (owner,), owner, valid, assessment_focus=frame, sources=sources)
            self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
            self.assertIs(accepted_proof(result.plan._assessments[0]).owner, registered)
            forged = replace(valid, acts=(focus.acts[1],))
            self.assert_abstains(planner_input(source, (owner,), owner, forged, assessment_focus=frame, sources=sources),
                                 "CROSS_CLAUSE_EVIDENCE")

        # The frozen nonadjacent endpoint controls require three typed clauses.
        source, owner = multiclause_fixture()
        frame = owner.record.frames[0]
        focus = replace(owner.record, frames=(frame,))
        with self.subTest(fault="Relation endpoint in unrelated clause"):
            relation = focus.relations[0]
            forged = replace(focus, relations=(replace(relation, target=2),))
            self.assertTrue(pilot._valid_candidate(forged, len(source.nfc)))
            self.assert_abstains(planner_input(source, (owner,), owner, forged, assessment_focus=frame),
                                 "FOREIGN_RELATION")
        with self.subTest(fault="owned Relation skips the intervening clause"):
            relation = replace(owner.record.relations[0], target=2)
            bad = replace(owner, record=replace(owner.record, relations=(relation,)))
            forged = replace(bad.record, frames=(frame,))
            self.assert_abstains(planner_input(source, (bad,), bad, forged, assessment_focus=frame),
                                 "INVALID_RELATION_ENDPOINT")

    def test_s2_n06_partial_evidence_stays_inside_its_clause(self):
        source, analysis = view("เขาไม่ดี.ซซซ"), object()
        main = negative_third_party(source, analysis)
        pause = Lexeme(".", Entry(".", "PUNCTUATION", "."), source.span(8, 9))
        unknown = Lexeme("ซซซ", Entry("", "UNKNOWN", ""), source.span(9, 12))
        record = replace(main.record, acts=(*main.record.acts, Act("PARTIAL_ARGUMENT", (9, 12))),
                         unknown=((9, 12),), lexical_path=(*main.record.lexical_path, pause, unknown),
                         relations=(Relation("DISCOURSE_BOUNDARY", 0, 1, pause.evidence, "INDEPENDENT"),),
                         references=(UnresolvedReference("THEME", (unknown.evidence,)),))
        with self.subTest(unknown_scope="independent fragment"):
            owner = replace(main, record=record)
            result = planner_input(source, (owner,), owner, status="PARTIAL")
            self.assertEqual((result.status, result.unknown), ("PARTIAL", ((9, 12),)))
            self.assert_pq(result.plan)
            self.assert_bound_to(result, record)
        with self.subTest(unknown_scope="overlaps assessment"):
            owner = replace(main, record=replace(record, unknown=((6, 12),)))
            result = planner_input(source, (owner,), owner, status="PARTIAL")
            self.assertEqual((result.status, result.unknown), ("PARTIAL", ((6, 12),)))
            self.assertTrue(result.plan.strategy.startswith("CLARIFY"))
            self.assertFalse(result.plan._assessments)


def _qualified_role_fixture_path(source):
    from experiments.thai_pilot import knowledge, lexicon

    fixture_source = knowledge.Source("fixture.q2.source", "1", "test-fixture", "Q2 quality sense", "SYNTHETIC")
    word = knowledge.Word("fixture.q2.word", "สุภาพ", "QUALITY", fixture_source.id)
    sense = knowledge.Sense("fixture.q2", word.id, "GROUNDED", "QUALITY")
    resource = knowledge.Resource(
        "1", (fixture_source,), (word,), (sense,), (knowledge.Form(word.canonical, sense.id, "UNMARKED"),),
        relations=(), complements=(), places=(),
    )
    validated = knowledge.read_resource(StringIO(resource.to_jsonl()))
    snapshot = knowledge._build_snapshot((*foundation_knowledge().resources, validated))
    quality, = snapshot.sense(sense.id)
    budget = pilot.Budget()
    graph, _ = lexicon.build_lattice(source, budget.max_edges, snapshot)
    slot_kinds = ("PERSON", "COPULA", "ROLE_NOUN", "NEG", "QUALITY")
    path, = (edges for edges in lexicon.paths(graph, len(source.nfc), budget.max_paths)
             if tuple(edge.entry.kind for edge in edges) == slot_kinds and edges[-1].entry is quality.entry)
    return path
