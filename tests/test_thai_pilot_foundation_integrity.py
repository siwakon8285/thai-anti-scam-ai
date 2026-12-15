"""Test-first oracles for typed assessment evidence across Pilot handoffs."""

from dataclasses import replace
from itertools import product
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
import experiments.thai_pilot.planner as planner
from experiments.thai_pilot.grammar import _assessment_reading
from experiments.thai_pilot.knowledge import Sense, _build_snapshot
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import build_lattice, paths
from experiments.thai_pilot.model import Act, Budget, Candidate, Relation, UnresolvedReference
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.phrases import unresolved_nominal
from experiments.thai_pilot.source_binding import AnalysisOrigin, AnalysisSources

from ._pilot_provenance_fixtures import offer_owned_readings
from .test_thai_pilot_r36_s2_evidence_repair import project
from .test_thai_pilot_r36_s2_grammar_composition import (
    COORDINATION, INDEPENDENT, TRANSFER_SENSE, meaning, offer_readings, public, quality, relation_shape, role,
    transfer_resources,
)
from .test_thai_pilot_r36_s2_milestone2 import link_snapshot


FRAGMENT_FIRST = "ฉันอ่านปุ้มมา  .   คุณไม่ดีนะ"
REALIZER = planner.assessment_clause


def native_candidate(text):
    result = public(text, graph_profile="A")
    selected, = result.selected_indices
    return result, result.candidates[selected]


def forged_fragment_from_oov(text, *, fragment_first):
    """Assemble an unlicensed fragment around a real typed clause and real lexical path."""
    source = view(text)
    knowledge = foundation_knowledge()
    budget = Budget()
    lattice, _ = build_lattice(source, budget.max_edges, knowledge)
    for path in paths(lattice, len(source.nfc), budget.max_paths):
        point = next(index for index, edge in enumerate(path) if edge.surface == ".")
        cue = path[point]
        left = tuple(edge for edge in path[:point] if edge.entry.kind != "SPACE")
        right = tuple(edge for edge in path[point + 1:] if edge.entry.kind != "SPACE")
        fragment, focus = (left, right) if fragment_first else (right, (*left, cue))
        if not (reading := _assessment_reading(focus)):
            continue
        clause, = reading
        start, end = fragment[0].start, fragment[-1].end
        fragment_act = Act("PARTIAL_ARGUMENT", (start, cue.end if fragment_first else end))
        acts = (fragment_act, *clause.acts) if fragment_first else (*clause.acts, fragment_act)
        reference = UnresolvedReference("DESTINATION", tuple(edge.evidence for edge in fragment),
                                        phrase=unresolved_nominal(fragment, allow_toponym=True))
        return source, Candidate(clause.frames, acts, ((start, end),),
                                 (*clause.rules, "UNRESOLVED_NOMINAL_ARGUMENT"),
                                 (Relation("DISCOURSE_BOUNDARY", 0, 1, cue.evidence, "INDEPENDENT"),),
                                 lexical_path=path, references=(reference,))
    raise AssertionError("fixture has no licensed assessment path")


def change_raw_mapping(candidate, original):
    """Keep evidence identity consistent across the path and records while corrupting its RAW span."""
    old_edge, = (edge for edge in candidate.lexical_path if edge.evidence is original)
    altered = replace(original, raw_span=(0, 1))
    new_edge = replace(old_edge, evidence=altered)

    def evidence(pieces):
        return tuple(altered if piece is original else piece for piece in pieces)

    refs = []
    for ref in candidate.references:
        phrase = ref.phrase
        # These flat, headless fixtures hold the affected edge in a direct nominal part.
        if any(piece is original for piece in ref.evidence):
            phrase = replace(phrase, parts=tuple(replace(
                part, lexemes=tuple(new_edge if edge is old_edge else edge for edge in part.lexemes),
            ) for part in phrase.parts))
        refs.append(replace(ref, evidence=evidence(ref.evidence), phrase=phrase))
    return replace(
        candidate,
        lexical_path=tuple(new_edge if edge is old_edge else edge for edge in candidate.lexical_path),
        frames=tuple(replace(frame, evidence=evidence(frame.evidence)) for frame in candidate.frames),
        relations=tuple(replace(rel, evidence=altered) if rel.evidence is original else rel
                        for rel in candidate.relations),
        references=tuple(refs),
    )


class FoundationIntegrityTests(TestCase):
    def assert_rejected_at_intake(self, source, candidate):
        with patch.object(planner, "assessment_clause", wraps=REALIZER) as realize:
            result = offer_readings(source, candidate)
        self.assertEqual(
            (result.status, result.sufficiency.search, result.plan.strategy, realize.call_count),
            ("UNSUPPORTED", "COMPLETE", "UNSUPPORTED", 0),
            (result.issues, tuple(admission.reason for admission in result.plan._assessments)),
        )
        self.assertEqual((result.selected_indices, result.frames, result.plan.basis), ((), (), ()))

    def assert_owned_focus(self, result, expected):
        self.assertEqual((result.status, result.sufficiency.search), ("PARTIAL", "COMPLETE"))
        self.assertEqual(result.unknown, expected.unknown)
        self.assertEqual(tuple(map(meaning, result.frames)), tuple(map(meaning, expected.frames)))
        selected, = result.selected_indices
        owner = result._sources.registered_owner(result.candidates[selected])
        admission, = result.plan._assessments
        self.assertEqual(admission.reason, "ACCEPTED")
        proof = admission.proof
        self.assertIs(proof.owner, owner)
        self.assertIs(proof.frame, expected.frames[0])
        self.assertIn("owner.relations", result.plan.basis)
        self.assertEqual(result.plan.basis, proof.paths)
        bound, = proof.relation_bindings
        self.assertEqual(relation_shape(bound.relation), INDEPENDENT)
        self.assertIs(bound.relation, expected.relations[0])
        self.assertIs(bound.source, expected.acts[0])
        self.assertIs(bound.target, expected.acts[1])
        self.assertTrue(any(edge is bound.cue for edge in owner.candidate.lexical_path))

    def test_fgi_l01_oov_cannot_supply_a_fragment_role(self):
        for fragment_first, text in ((True, "ซซซ. คุณไม่ดีนะ"), (False, "คุณไม่ดีนะ. ซซซ")):
            with self.subTest(first=fragment_first, route="native"):
                result = public(text, graph_profile="A")
                self.assertEqual((result.status, result.plan.strategy), ("UNSUPPORTED", "UNSUPPORTED"))
                self.assertFalse(result.plan.basis)
            with self.subTest(first=fragment_first, route="injected"):
                source, candidate = forged_fragment_from_oov(text, fragment_first=fragment_first)
                ref, = candidate.references
                self.assertIsNotNone(ref.phrase)
                self.assertTrue(all(edge.entry.kind == "UNKNOWN" for edge in candidate.lexical_path
                                    if any(edge.evidence is piece for piece in ref.evidence)))
                self.assert_rejected_at_intake(source, candidate)

    def test_fgi_l02_licensed_role_survives_order_and_rejects_relabeling(self):
        cases = (
            ("ผมไปปุ้มมา", "DESTINATION", "ORIGIN", "คุณไม่ดีนะ", quality("ADDRESSEE", "NEGATIVE")),
            ("ผมมาจากปุ้มแล้ว", "ORIGIN", "THEME", "คุณเป็นนักศึกษาไม่ดี",
             role("ADDRESSEE", "นักศึกษา", modifier="NEGATIVE")),
            ("ฉันอ่านปุ้มมา", "THEME", "DESTINATION", "คุณไม่ดีนะ", quality("ADDRESSEE", "NEGATIVE")),
        )
        for (fragment, licensed, wrong, focus, expected), fragment_first in product(cases, (False, True)):
            left, right = (fragment, focus) if fragment_first else (focus, fragment)
            text = f"{left}.  {right}"
            result, record = native_candidate(text)
            ref, = record.references
            with self.subTest(role=licensed, first=fragment_first, fault="none"):
                self.assert_owned_focus(result, record)
                self.assertEqual((ref.role, ref.status, ref.phrase.head), (licensed, "UNRESOLVED", None))
                self.assertEqual(tuple(map(meaning, result.frames)), (expected,))
                self.assertIn("«ไม่ดี»", result.plan.text)
                self.assertIn("ผมเป็นนักศึกษา" if expected[1] == "ROLE" else "ประเมินผม", result.plan.text)
            with self.subTest(role=licensed, first=fragment_first, fault=wrong):
                self.assert_rejected_at_intake(result.view, replace(record, references=(replace(ref, role=wrong),)))

    def test_fgi_c01_lost_unknown_content_cannot_win_arbitration(self):
        inspected, valid = native_candidate(FRAGMENT_FIRST)
        self.assertEqual(valid.unknown, ((0, 13),))
        for unknown, invalid_first in product((((0, 1),), ((0, 6), (10, 13))), (True, False)):
            invalid = replace(valid, unknown=unknown, lexical_path=tuple(edge for edge in valid.lexical_path))
            order = (invalid, valid) if invalid_first else (valid, invalid)
            with self.subTest(unknown=unknown, invalid_first=invalid_first):
                with patch.object(planner, "assessment_clause", wraps=REALIZER) as realize:
                    result = offer_owned_readings(inspected, *order)
                self.assert_owned_focus(result, valid)
                self.assertEqual(len(result.candidates), 1)
                realize.assert_called_once_with(valid.frames[0])

    def test_fgi_m01_fragment_cue_and_frame_share_text_view_mapping(self):
        for fragment, mapping in (("ฉันอ่านปุ้มมา", "EXACT"), ("ฉันอ่านปุ้มมา", "COVERING")):
            result, valid = native_candidate(f"  {fragment}  .   คุณไม่ดีนะ  ")
            ref, = valid.references
            piece = ref.evidence[0]
            with self.subTest(mapping=mapping, fault="none"):
                self.assert_owned_focus(result, valid)
                self.assertEqual((piece.nfc_span, piece.raw_span, piece.mapping), ((7, 10), (9, 12), mapping))
                self.assertEqual(piece, result.view.span(*piece.nfc_span))
            for field, original in (("reference", piece), ("cue", valid.relations[0].evidence),
                                    ("focus", valid.frames[0].evidence[0])):
                with self.subTest(mapping=mapping, fault=field):
                    self.assert_rejected_at_intake(result.view, change_raw_mapping(valid, original))

    def test_fgi_o01_foreign_nested_nominal_evidence_cannot_coalesce(self):
        inspected, valid = native_candidate(FRAGMENT_FIRST)
        ref, = valid.references
        first, *parts = ref.phrase.parts
        edge, *rest = first.lexemes
        self.assertTrue(any(owned is edge for owned in valid.lexical_path))
        copied = replace(edge, evidence=replace(edge.evidence))
        foreign = replace(ref, phrase=replace(
            ref.phrase, parts=(replace(first, lexemes=(copied, *rest)), *parts),
        ))
        direct = replace(ref, evidence=(replace(ref.evidence[0]), *ref.evidence[1:]))
        with self.subTest(fault="direct reference"):
            self.assert_rejected_at_intake(inspected.view, replace(valid, references=(direct,)))
        for reverse in (False, True):
            with self.subTest(fault="nominal constituent", invalid_first=reverse):
                wrong = replace(valid, references=(foreign,), lexical_path=tuple(e for e in valid.lexical_path))
                self.assertEqual(wrong, valid)
                self.assertIsNot(copied, edge)
                order = (wrong, valid) if reverse else (valid, wrong)
                with patch.object(planner, "assessment_clause", wraps=REALIZER) as realize:
                    result = offer_owned_readings(inspected, *order)
                self.assert_owned_focus(result, valid)
                self.assertTrue(all(owner.candidate.references[0] is ref
                                    for owner in result._sources._registrations()))
                realize.assert_called_once_with(valid.frames[0])

    def test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination(self):
        texts = ("คุณไม่ดีนะ. ฉันเป็นนักศึกษา", "ฉันเป็นนักศึกษา และ คุณไม่ดีนะ")
        faults = (("scope", "QUOTED"), ("modality", "QUESTIONED"))
        for text, (field, value), invalid_first in product(texts, faults, (False, True)):
            controls = []

            def with_ineligible_endpoint(path, *args, **kwargs):
                readings = pilot_parse(path, *args, **kwargs)
                offered = []
                for reading in readings:
                    if len(reading.frames) == 2 and any(frame.assessment for frame in reading.frames):
                        controls.append(reading)
                        wrong = replace(reading, frames=tuple(
                            replace(frame, **{field: value}) if frame.assessment is None else frame
                            for frame in reading.frames
                        ))
                        offered.extend((wrong, reading) if invalid_first else (reading, wrong))
                    else:
                        offered.append(reading)
                return tuple(offered)

            pilot_parse = pilot.parse
            with self.subTest(text=text, field=field, invalid_first=invalid_first):
                with (patch.object(planner, "assessment_clause", wraps=REALIZER) as realize,
                      patch.object(pilot, "parse", side_effect=with_ineligible_endpoint)):
                    result = public(text, graph_profile="A")
                valid, = controls
                self.assertEqual((result.status, result.sufficiency.search, result.plan.strategy),
                                 ("SUPPORTED", "COMPLETE", "ABSTAIN"), result.issues)
                self.assertEqual(result.selected_indices, (0,))
                selected, = result.candidates
                self.assertIs(selected.frames, valid.frames)
                admission, = result.plan._assessments
                self.assertIs(admission.proof.owner.candidate, selected)
                self.assertIs(admission.proof.relation_bindings[0].relation, valid.relations[0])
                realize.assert_not_called()

    def test_fgi_p01_invalid_registered_fragment_cannot_reach_realizer(self):
        inspected, valid = native_candidate(FRAGMENT_FIRST)
        ref, = valid.references
        cases = (
            ("none", valid, valid),
            ("role", replace(valid, references=(replace(ref, role="DESTINATION"),)), None),
            ("coverage", replace(valid, unknown=((0, 1),)), None),
            ("foreign relation", valid, replace(valid, relations=(replace(valid.relations[0]),))),
        )
        for fault, record, projected in cases:
            with self.subTest(fault=fault):
                registry = AnalysisSources.capture(inspected._sources.origin, (record,))
                with patch.object(planner, "assessment_clause", wraps=REALIZER) as realize:
                    result = project(inspected.view, (record,), projected or record, sources=registry, status="PARTIAL")
                self.assertEqual((result.status, result.sufficiency.search), ("PARTIAL", "COMPLETE"))
                if fault == "none":
                    self.assert_owned_focus(result, valid)
                    realize.assert_called_once_with(valid.frames[0])
                else:
                    self.assertEqual((result.plan.strategy, realize.call_count), ("ABSTAIN", 0))
                    self.assertFalse(result.plan.basis)
                    self.assertTrue(result.plan._assessments)
                    self.assertTrue(all(a.proof is None for a in result.plan._assessments))

    def test_fgi_x01_quality_and_link_permissions_compose_from_resources_only(self):
        base = foundation_knowledge()
        quality_resources = transfer_resources()
        lexical = Sense("m2.link.sense", "m2.link.word", "LEXICAL_ONLY", definition="เพิ่มอีกหนึ่งข้อความ")
        link_senses = lexical, replace(lexical, status="GROUNDED", concept="COORDINATION")
        snapshots = tuple(
            link_snapshot(_build_snapshot((*base.resources, resource)), sense)
            for resource, sense in product(quality_resources, link_senses)
        )
        text = "ฉันไม่สุภาพค่ะ รวมทั้ง คุณเป็นนักศึกษา"
        for reverse in (False, True):
            for knowledge in (snapshots[::-1] if reverse else snapshots):
                q, = knowledge.sense(TRANSFER_SENSE)
                link, = knowledge.sense(lexical.id)
                grounded = (q.entry.status, link.entry.status)
                with self.subTest(reverse=reverse, licensing=grounded):
                    result = public(text, knowledge=knowledge, graph_profile="A")
                    self.assertTrue(all(any(edge.entry is record.entry for edge in result.lexemes)
                                        for record in (q, link)))
                    if grounded != ("GROUNDED", "GROUNDED"):
                        self.assertEqual((result.status, result.sufficiency.search), ("UNSUPPORTED", "COMPLETE"))
                        self.assertEqual((result.selected_indices, result.plan.basis, result.plan._assessments),
                                         ((), (), ()))
                        continue
                    self.assertEqual((result.status, result.sufficiency.search, result.plan.strategy),
                                     ("SUPPORTED", "COMPLETE", "ABSTAIN"))
                    self.assertEqual(tuple(map(meaning, result.frames)), (
                        quality("SPEAKER", "NEGATIVE", sense=TRANSFER_SENSE), role("ADDRESSEE", "นักศึกษา"),
                    ))
                    self.assertEqual(tuple(act.function for act in result.acts), ("STATE", "STATE"))
                    self.assertEqual(tuple(map(relation_shape, result.relations)), (COORDINATION,))
                    admission, = result.plan._assessments
                    self.assertEqual(admission.reason, "ACCEPTED")
                    selected, = result.selected_indices
                    self.assertIs(admission.proof.owner.candidate, result.candidates[selected])
                    self.assertIs(admission.proof.resolve("assessment.evidence_refs.quality").entry, q.entry)
                    self.assertIs(admission.proof.relation_bindings[0].cue.entry, link.entry)
