"""Admission and publication controls for counted frames."""

from dataclasses import replace
from unittest import TestCase

from experiments.thai_pilot import analyze
from experiments.thai_pilot.knowledge_r17 import copula_knowledge
from experiments.thai_pilot.planner import plan
from experiments.thai_pilot.source_binding import (
    CandidateOwner, SourceSelection, admit_candidate, candidate_is_admitted,
)
from tests.test_thai_pilot_concept_classifier import with_relations


def selected(text):
    result = analyze(text)
    index, = result.selected_indices
    return result, result._sources.registered_owner(result.candidates[index])


def publish(source, owner, frames):
    candidate = owner.candidate
    selection = SourceSelection(owner.origin, (owner,), projection_owner=owner)
    return plan(source, "SUPPORTED", (candidate,), frames, candidate.acts, candidate.unknown,
                candidate.relations, refined=True, conversation_foundation=True, _selection=selection)


class QuantityIntegrityTests(TestCase):
    def assert_no_grant(self, response):
        decision = response.publication_decision
        self.assertFalse(decision is not None and decision.result.witness is not None)

    def assert_rejected(self, result, owner, frame):
        candidate = replace(owner.candidate, frames=(frame,))
        altered = CandidateOwner(owner.origin, candidate)
        issue, _ = admit_candidate(altered)
        self.assertIsNotNone(issue)
        self.assertFalse(candidate_is_admitted(altered))
        self.assert_no_grant(publish(result.view, altered, candidate.frames))
        self.assertTrue(candidate_is_admitted(owner))

    def test_q1_missing_nominal_structure_has_no_quantity_grant(self):
        result, owner = selected("เขาได้น้ำขิงมาสองขวด")
        frame, = result.frames
        for quantity in (frame.quantity, (9, "ขวด")):
            for phrase in (None, replace(frame.argument_phrase, parts=())):
                with self.subTest(quantity=quantity, phrase_kept=phrase is not None):
                    self.assert_rejected(result, owner, replace(frame, argument_phrase=phrase, quantity=quantity))

    def test_q2_amount_classifier_and_cardinal_must_match_issued_operands(self):
        for text in ("เขาได้น้ำขิงมาสองขวด", "เขามีสมุดสองเล่ม", "เขาได้ช้างมาสองตัว"):
            result, owner = selected(text)
            frame, = result.frames
            phrase = frame.argument_phrase
            part, = phrase.parts
            for quantity in ((9, frame.quantity[1]), (2, "คัน")):
                with self.subTest(text=text, quantity=quantity):
                    changed = replace(phrase, parts=(replace(part, quantity=quantity),))
                    self.assert_rejected(result, owner, replace(frame, quantity=quantity, argument_phrase=changed))
            with self.subTest(text=text, operand="cardinal"):
                number, classifier = part.lexemes
                changed = replace(phrase, parts=(replace(part, lexemes=(replace(number), classifier)),))
                self.assert_rejected(result, owner, replace(frame, argument_phrase=changed))

    def test_q3_quantity_uses_complete_owned_cardinal(self):
        result, owner = selected("เขาได้น้ำขิงมายี่สิบสองขวด")
        frame, = result.frames
        self.assertEqual(frame.quantity, (22, "ขวด"))
        phrase = frame.argument_phrase
        part, = phrase.parts
        clipped = replace(part, quantity=(2, "ขวด"), lexemes=part.lexemes[-2:])
        changed = replace(frame, quantity=clipped.quantity, argument_phrase=replace(phrase, parts=(clipped,)))
        self.assert_rejected(result, owner, changed)

    def test_q4_foreign_frame_and_snapshot_path_are_rejected(self):
        result, owner = selected("เขาได้น้ำขิงมาสองขวด")
        foreign_result, _ = selected("เขาได้น้ำขิงมาสองขวด")
        self.assert_rejected(result, owner, foreign_result.frames[0])
        self.assert_no_grant(publish(result.view, owner, foreign_result.frames))

        frame, = result.frames
        phrase = frame.argument_phrase
        part, = phrase.parts
        snapshot = with_relations(copula_knowledge())
        other_path = dict(snapshot.concept_graph.ancestors("น้ำขิง"))["เครื่องดื่ม"]
        self.assertEqual(other_path, part.class_evidence)
        self.assertIsNot(other_path[0], part.class_evidence[0])
        changed = replace(phrase, parts=(replace(part, class_evidence=other_path),))
        self.assert_rejected(result, owner, replace(frame, argument_phrase=changed))

    def test_d1_diagnostic_projection_neither_grants_nor_removes_authority(self):
        result, owner = selected("เขาได้น้ำขิงมาสองขวด")
        path = owner.candidate.concept_evidence
        for projection in ((), (*path, replace(path[-1]))):
            with self.subTest(records=len(projection)):
                candidate = replace(owner.candidate, concept_evidence=projection)
                projected = CandidateOwner(owner.origin, candidate)
                self.assertIsNone(admit_candidate(projected)[0])
                response = publish(result.view, projected, result.frames)
                grant = response.publication_decision.result.witness
                self.assertIs(grant.owner, projected)
                self.assertIs(grant.frame, result.frames[0])
                self.assertEqual(response.text, result.plan.text)

    def test_p0_existing_counted_constructions_keep_their_grants(self):
        for text, quantity in (
            ("เขาได้น้ำขิงมาสองขวด", (2, "ขวด")),
            ("เขามีสมุดของเขา ๒ เล่ม", (2, "เล่ม")),
            ("เขาทำขนมสองชิ้น", (2, "ชิ้น")),
            ("เขาได้ช้างมาสองตัว", (2, "ตัว")),
        ):
            with self.subTest(text=text):
                result, owner = selected(text)
                frame, = result.frames
                self.assertEqual(frame.quantity, quantity)
                grant = result.plan.publication_decision.result.witness
                self.assertTrue(candidate_is_admitted(owner))
                self.assertIs(grant.owner, owner)
                self.assertIs(grant.frame, frame)
