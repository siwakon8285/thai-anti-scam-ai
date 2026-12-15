"""Owner-approved S1 oracles exercised through the R35 Pilot interfaces."""

from copy import deepcopy
from dataclasses import asdict, replace
from io import StringIO
import json
import unittest
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.grammar import parse
from experiments.thai_pilot.interactive import _json
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import build_lattice, edge_is_issued, paths
from experiments.thai_pilot.model import Act, Analysis, Frame
from experiments.thai_pilot.orthography import Evidence, view
from experiments.thai_pilot.planner import plan
from experiments.thai_pilot.sufficiency import independent_clause, partial_acquisition_focus
from tests.test_thai_pilot_r35 import A3, B512, F9, F9_RESOURCE, with_resource
from tests.thai_pilot_r36_s1_oracle import (
    EXPLORATORY_INPUTS, EXPLORATORY_SCOPE, STATEMENT_BY_TEXT, STATEMENT_SPACING_PAIRS, STATEMENTS, UNSUPPORTED,
)
from thai_ai import conversation


MARKER = "S1_QUALITY_ASSESSMENT"
BUDGET = Budget()
SERIALIZATION_TEXTS = (
    "หนังสือไม่ดี", "ผมไม่ดี", "ผมเป็นครูไม่ดี", "ผมไม่เป็นครู",
    "หนังสือ  ดี", "ผม ไม่ดี", "ผมเป็น ครูดี",
)
LEGACY_WIRE = (" หนังสือดี ", "ผมเป็นครู", "เขาพูดว่า“หนังสือดี”", "ถ้าหนังสือดี ผมจะดีใจมาก")
AMBIGUOUS_PLAN = (
    "CLARIFY_PHRASE",
    "ข้อความนี้อ่านได้หลายแบบครับ ช่วยขยายความส่วนที่กำลังประเมินได้ไหมครับ?",
)


def replay(text, **options):
    return analyze(text, graph_profile="E", conversation_foundation=True, **options)


def significant(path):
    return tuple(edge for edge in path if edge.entry.kind != "SPACE")


def selected(result):
    return tuple(result.candidates[index] for index in result.selected_indices)


def paired_statement(text):
    if text == "ผม ดี":
        return replace(STATEMENT_BY_TEXT["ผมดี"], text=text)
    return STATEMENT_BY_TEXT[text]


def ambiguity_lattice(source, role, *, late_fanout=False):
    """Give Grammar two synthetic paths with independent, fully covered spans."""
    graph, _ = build_lattice(source, BUDGET.max_edges, foundation_knowledge())
    kinds = ("PERSON", "NEG", "COPULA", "ROLE_NOUN", "NEG", "QUALITY") if role else ("PERSON", "NEG", "QUALITY")
    original, = (
        path for path in paths(graph, len(source.nfc), BUDGET.max_paths)
        if tuple(edge.entry.kind for edge in path) == kinds
    )

    def alias(edge, left, right):
        # Simulate two licensed forms at the typed lattice boundary. The
        # artificial bindings apply only to this fixture's TextView.
        return replace(edge, surface=source.nfc[left:right], evidence=source.span(left, right))

    if role:
        subject, outer_neg, copula, role_head, inner_neg, quality = original
        # Put the alternative copula/role boundary inside the original
        # role span so enumeration cannot cross from one fixture path to the other.
        split = next(cluster.span[1] for cluster in source.clusters
                     if role_head.start < cluster.span[1] < role_head.end)
        first = alias(copula, outer_neg.start, split)
        paths_by_start = {
            0: (subject,), subject.end: (first, outer_neg), outer_neg.end: (copula,),
            copula.end: (alias(role_head, role_head.start, quality.end),),
            split: (alias(role_head, split, role_head.end),), role_head.end: (inner_neg,), inner_neg.end: (quality,),
        }
        if late_fanout:
            advice, = (edge for edge in graph[quality.start]
                       if edge.entry.kind == "ADVICE" and edge.end == quality.end)
            paths_by_start[inner_neg.end] = (quality, advice)
    else:
        subject, negative, quality = original
        alternative = alias(quality, negative.start, quality.end)
        paths_by_start = {0: (subject,), subject.end: (alternative, negative), negative.end: (quality,)}
    return paths_by_start


def invalid_s1_records(result):
    """Mutate one independently validated relationship per diagnostic record."""
    original = json.loads(_json(result))
    index, = original["selected_indices"]
    for case in ("missing", "null", "missing marker", "duplicate projection", "negation scope", "quoted scope",
                 "wrong operand", "out-of-range ref", "bool ref", "wrong sense", "wrong label",
                 "wrong mapping", "wrong NFC span", "wrong RAW span", "cross-clause",
                 "cross-candidate", "public projection", "selected index"):
        wire = deepcopy(original)
        owner = wire["candidates"][index]
        pair = (owner["frames"][0], wire["frames"][0])
        if case == "selected index":
            wire["selected_indices"] = [len(wire["candidates"])]
        elif case == "missing marker":
            owner["rules"].remove(MARKER)
        elif case == "cross-clause":
            # Split the declared Act before the negative quality. The evidence
            # remains valid in the document and outside the Frame's clause.
            boundary = pair[0]["evidence"][pair[0]["assessment"]["evidence_refs"]["negation"]]["nfc_span"][0]
            for target in (owner, wire):
                target["acts"][0]["span"][1] = boundary
        elif case == "public projection":
            pair[1]["object"] = "นักเรียน"
        elif case == "cross-candidate":
            other = deepcopy(owner)
            wire["candidates"].append(other)
            offset = pair[0]["assessment"]["evidence_refs"]["quality"]
            proof = pair[0]["evidence"][offset]
            quality_index, = (i for i, edge in enumerate(owner["lexical_path"]) if edge["evidence"] == proof)
            advice, = (edge for edge in wire["lexemes"]
                       if edge["evidence"] == proof and edge["entry"]["kind"] == "ADVICE")
            owner["lexical_path"][quality_index] = deepcopy(advice)
        else:
            for frame in pair:
                assessment = frame["assessment"]
                if case == "missing":
                    del frame["assessment"]
                elif case == "null":
                    frame["assessment"] = None
                elif case == "duplicate projection":
                    assessment["assertion_source"] = "THIRD_PARTY"
                elif case == "negation scope":
                    frame.update(polarity="NEGATIVE", negates="PREDICATE")
                elif case == "quoted scope":
                    frame["scope"] = "QUOTED"
                elif case == "wrong operand":
                    assessment["evidence_refs"]["negation"] = assessment["evidence_refs"]["copula"]
                elif case == "out-of-range ref":
                    assessment["evidence_refs"]["quality"] = len(frame["evidence"])
                elif case == "bool ref":
                    assessment["evidence_refs"]["subject"] = False
                elif case == "wrong sense":
                    assessment["quality_sense_id"] = "invalid-sense"
                elif case == "wrong label":
                    assessment["quality_label"] = "สูง"
                elif case == "wrong mapping":
                    frame["evidence"][assessment["evidence_refs"]["quality"]]["mapping"] = "UNAVAILABLE"
                else:
                    field = "nfc_span" if case == "wrong NFC span" else "raw_span"
                    frame["evidence"][assessment["evidence_refs"]["quality"]][field][0] -= 1
        yield case, wire


class S1Assertions(unittest.TestCase):
    def licensed_path(self, case):
        source = view(case.text)
        graph, _ = build_lattice(source, BUDGET.max_edges, foundation_knowledge())
        matches = [
            path for path in paths(graph, len(source.nfc), BUDGET.max_paths)
            if tuple((edge.surface, edge.entry.kind) for edge in significant(path)) == case.slots
        ]
        self.assertEqual(len(matches), 1, f"licensed path missing or duplicated for {case.text!r}")
        path, = matches
        for edge in significant(path):
            self.assertEqual(edge.entry.status, "GROUNDED")
            self.assertEqual(edge.evidence, source.span(edge.start, edge.end))
            self.assertEqual(edge.evidence.mapping, "EXACT")
            left, right = edge.evidence.raw_span
            self.assertEqual(source.raw[left:right], edge.surface)
        if case.assessment is not None:
            quality = significant(path)[case.assessment["evidence_refs"]["quality"]]
            self.assertEqual(quality.entry.sense_id, case.assessment["quality_sense_id"])
        return source, path

    def assert_statement_frame(self, frame, case, path):
        self.assertEqual(
            (frame.predicate, frame.concept, frame.actor, frame.object, frame.polarity,
             frame.negates, frame.scope, frame.modality, frame.requested_role, frame.requested_roles),
            ("ATTRIBUTE", case.concept, case.actor, case.object, case.polarity,
             "PREDICATE" if case.polarity == "NEGATIVE" else None, "DIRECT", "ASSERTED", None, ()),
        )
        self.assertEqual(asdict(frame).get("assessment"), case.assessment)
        tokens = significant(path)
        self.assertEqual(frame.evidence, tuple(edge.evidence for edge in tokens))
        particle = next((edge for edge in tokens if edge.entry.kind == "PARTICLE"), None)
        self.assertEqual(frame.register, particle.entry.register if particle else "UNMARKED")

    def assert_selected_frame(self, result, case):
        self.assertEqual((result.status, result.sufficiency.search, result.unknown),
                         ("SUPPORTED", "COMPLETE", ()), "licensed input did not reach a confirmed Frame")
        self.assertEqual(len(result.frames), 1)
        self.assertEqual(len(selected(result)), 1)
        owner, = selected(result)
        frame, = result.frames
        self.assertEqual(owner.frames, result.frames)
        self.assertEqual(result.acts, (Act("STATE", (0, len(result.view.nfc))),))
        self.assertEqual(owner.acts, result.acts)
        self.assertEqual(tuple((edge.surface, edge.entry.kind) for edge in significant(owner.lexical_path)),
                         case.slots)
        self.assertEqual(owner.rules.count(MARKER), int(case.assessment is not None))
        self.assert_statement_frame(frame, case, owner.lexical_path)
        return frame

    def assert_plan(self, response, case, owner):
        self.assertEqual(response.strategy, case.strategy)
        frame, = owner.frames
        self.assert_statement_frame(frame, case, owner.lexical_path)
        if case.assessment is None:
            self.assertIn(case.object, response.text)
            if case.polarity == "NEGATIVE":
                self.assertIn("ปฏิเสธ", response.text)
            return
        self.assert_assessment_basis(response, owner)
        assessment = case.assessment
        polarity = assessment["modifier_polarity"] or frame.polarity
        label = assessment["quality_label"]
        self.assertIn(f"«{'ไม่' if polarity == 'NEGATIVE' else ''}{label}»", response.text)
        target = {"SPEAKER": "ตัวเอง", "ADDRESSEE": "ผม", "THIRD_PARTY": "คนที่พูดถึง"}
        if frame.concept == "ROLE":
            holder = {"SPEAKER": "คุณ", "ADDRESSEE": "ผม", "THIRD_PARTY": "คนที่พูดถึง"}
            self.assertIn(holder[frame.actor] + "เป็น" + frame.object, response.text)
        else:
            self.assertIn(target.get(assessment["person"], frame.object), response.text)

    def assert_assessment_basis(self, response, owner):
        """Resolve the proposed symbolic basis paths against the selected owner."""
        frame, = owner.frames
        scope, modality = frame.scope, frame.modality
        act, = owner.acts
        self.assertEqual((scope, modality, act.function), ("DIRECT", "ASSERTED", "STATE"))
        assessment = asdict(frame)["assessment"]
        refs = assessment["evidence_refs"]
        role = assessment["attachment"] == "ROLE_COMPLEMENT"
        self.assertEqual(assessment["attachment"], "ROLE_COMPLEMENT" if role else "CLAUSE_PREDICATE")
        self.assertEqual(frame.concept, "ROLE" if role else "QUALITY")
        polarity = assessment["modifier_polarity"] if role else frame.polarity
        self.assertIn(polarity, ("POSITIVE", "NEGATIVE"))
        self.assertEqual(assessment["modifier_polarity"], polarity if role else None)
        if role:
            self.assertEqual((frame.polarity, frame.negates), ("POSITIVE", None))
        required = {
            "assessment.evidence_refs.subject", "assessment.evidence_refs.quality", "assessment.attachment",
            "assessment.modifier_polarity" if role else "frame.polarity", "owner.acts",
        }
        kinds = {"subject": {"NOUN", "PERSON"}, "quality": {"QUALITY"}}
        if role:
            kinds.update(copula={"COPULA"}, role_head={"ROLE_NOUN"})
            required.update(("assessment.evidence_refs.copula", "assessment.evidence_refs.role_head"))
        if polarity == "NEGATIVE":
            kinds["negation"] = {"NEG"}
            required.add("assessment.evidence_refs.negation")
        self.assertLessEqual(required, set(response.basis), "Plan must identify sources in the selected owner")
        self.assertEqual({name for name, ref in refs.items() if ref is not None}, set(kinds))
        tokens = significant(owner.lexical_path)
        for name, allowed in kinds.items():
            ref = refs[name]
            self.assertIs(type(ref), int)
            self.assertTrue(0 <= ref < len(frame.evidence))
            edge = tokens[ref]
            self.assertEqual(frame.evidence[ref], edge.evidence)
            self.assertEqual(edge.entry.status, "GROUNDED")
            self.assertIn(edge.entry.kind, allowed)
            self.assertTrue(act.span[0] <= edge.start < edge.end <= act.span[1])
        subject, quality = tokens[refs["subject"]], tokens[refs["quality"]]
        if role:
            self.assertEqual((frame.actor, frame.object),
                             (subject.entry.concept, tokens[refs["role_head"]].entry.concept))
        elif subject.entry.kind == "PERSON":
            self.assertEqual((frame.actor, frame.object, assessment["person"]), (None, None, subject.entry.concept))
        else:
            self.assertEqual((frame.object, assessment["person"]), (subject.entry.concept, None))
        self.assertEqual((assessment["quality_sense_id"], assessment["quality_label"]),
                         (quality.entry.sense_id, quality.entry.canonical))
        if polarity == "NEGATIVE":
            negation = tokens[refs["negation"]]
            self.assertEqual((negation.entry.concept, refs["negation"] + 1), ("NEGATIVE", refs["quality"]))

    def publish(self, text, result, *, sink_mode="complete", knowledge=None, state=None):
        state = state if state is not None else new_session("s1-development")
        sink = StringIO()

        def write(message):
            return 0 if sink_mode == "short" else sink.write(message)

        def flush():
            if sink_mode == "flush_error":
                raise OSError("test sink flush failed")

        turn = step(state, text, write=write, flush=flush, knowledge=knowledge)
        self.assertEqual(turn.publication,
                         "PUBLISHED" if sink_mode == "complete" else "PUBLICATION_UNCONFIRMED")
        self.assertEqual((turn.text, turn.strategy), (result.plan.text, result.plan.strategy))
        self.assertEqual(sink.getvalue(), "" if sink_mode == "short" else turn.text)
        self.assertEqual(turn.analysis, result)
        self.assertEqual((turn.memory_status, turn.memory_validation), ("NO_CHANGE", "NO_CHANGE"))
        self.assertIsNone(turn.memory_proposal)
        self.assertIs(turn.state.memory, state.memory)
        if sink_mode != "complete":
            self.assertIsNone(turn.state.conversation.dialogue.pending)
        return turn

    def publish_with_receipt_and_context(self, text, result, sink_mode):
        state = new_session("s1-publication")
        with patch.object(conversation, "record_publication", wraps=conversation.record_publication) as receipts:
            turn = self.publish(text, result, sink_mode=sink_mode, state=state)
        live = turn.state.conversation
        key = conversation.TurnKey(live.version.session_id, live.version.generation, live.last_accepted_attempt + 1)
        projected = conversation.project_context(live, key=key)
        self.assertIsNone(live.pending_ticket)
        if sink_mode == "complete":
            self.assertEqual(receipts.call_count, 1)
            accepted, receipt = receipts.call_args.args
            self.assertEqual((receipt.outcome, receipt.ticket_id.turn_id), ("PUBLISHED", turn.turn_id))
            self.assertEqual(receipt.ticket_id, accepted.pending_ticket.id)
            self.assertIsNotNone(live.dialogue.assistant_act)
            self.assertEqual((live.dialogue.assistant_act.origin.source, live.dialogue.assistant_act.origin.turn_id),
                             ("PUBLISHED_ASSISTANT", turn.turn_id))
            if live.dialogue.previous_act is None:
                self.assertEqual(projected.previous_act, live.dialogue.assistant_act)
        else:
            receipts.assert_not_called()
            self.assertIsNone(live.dialogue.assistant_act)
            self.assertIsNone(live.dialogue.pending_origin)
            for anchor in (projected.previous_act, projected.pending_question):
                if anchor is not None:
                    self.assertNotEqual((anchor.origin.source, anchor.origin.turn_id),
                                        ("PUBLISHED_ASSISTANT", turn.turn_id))
        return turn


class GrammarMatrix(S1Assertions):
    def test_statement_checker_rejects_declarative_value_slot(self):
        case = STATEMENT_BY_TEXT["หนังสือดี"]
        owner, = selected(replay(case.text))
        frame, = owner.frames
        self.assert_statement_frame(frame, case, owner.lexical_path)
        wrong = replace(frame, requested_roles=("VALUE",))
        with self.assertRaises(AssertionError):
            self.assert_statement_frame(wrong, case, owner.lexical_path)

    def test_licensed_edges_and_raw_nfc_spans(self):
        for case in STATEMENTS:
            with self.subTest(id=case.case_id, text=case.text):
                self.licensed_path(case)

    def test_licensed_paths_compose_typed_frames(self):
        for case in STATEMENTS:
            with self.subTest(id=case.case_id, text=case.text):
                source, path = self.licensed_path(case)
                readings = parse(
                    path, None, BUDGET.max_composition_steps, foundation_knowledge(),
                    acquisition_desire=True, modal_scopes=True, theme_alternatives=True,
                    conversation_foundation=True, compositional=True, pragmatic=True,
                )
                complete = tuple(reading for reading in readings if not reading.unknown and reading.frames)
                self.assertEqual(len(complete), 1, "grounded path reached Grammar without a complete reading")
                reading, = complete
                self.assertEqual(reading.acts, (Act("STATE", (0, len(source.nfc))),))
                self.assertEqual(len(reading.frames), 1)
                self.assert_statement_frame(reading.frames[0], case, path)

    def test_selected_plan_and_safe_publication(self):
        for case in STATEMENTS:
            with self.subTest(id=case.case_id, text=case.text):
                result = replay(case.text)
                self.publish(case.text, result)
                self.assert_selected_frame(result, case)
                self.assert_plan(result.plan, case, selected(result)[0])
                self.assertEqual(result.plan.text, case.reply)

    def test_spacing_preserves_semantics_and_moves_evidence(self):
        for compact, spaced in STATEMENT_SPACING_PAIRS:
            with self.subTest(id="T01", compact=compact, spaced=spaced):
                compact_case, spaced_case = map(paired_statement, (compact, spaced))
                _, compact_path = self.licensed_path(compact_case)
                _, spaced_path = self.licensed_path(spaced_case)
                self.assertTrue(any(edge.entry.kind == "SPACE" for edge in spaced_path))
                self.assertEqual(
                    tuple(edge.entry.sense_id for edge in significant(compact_path)),
                    tuple(edge.entry.sense_id for edge in significant(spaced_path)),
                )
                self.assertNotEqual(significant(compact_path)[-1].evidence, significant(spaced_path)[-1].evidence)
                first, second = replay(compact), replay(spaced)
                self.assertEqual((first.status, second.status), ("SUPPORTED", "SUPPORTED"))
                first_frame = self.assert_selected_frame(first, compact_case)
                second_frame = self.assert_selected_frame(second, spaced_case)
                self.assertEqual(replace(first_frame, evidence=()), replace(second_frame, evidence=()))
                self.assertEqual((first.plan.strategy, first.plan.text), (second.plan.strategy, second.plan.text))

    def test_controlled_meaning_changes(self):
        pairs = (
            ("ผมดี", "หนังสือดี"),
            ("ผมไม่ดี", "ผมเป็นครูไม่ดี"),
            ("ผมเป็นครูไม่ดี", "ผมไม่เป็นครู"),
            ("ผมเป็นครูดี", "ผมเป็นครูไม่ดี"),
            ("ผมดี", "เขาดี"),
        )
        for first, second in pairs:
            with self.subTest(first=first, second=second):
                cases = STATEMENT_BY_TEXT[first], STATEMENT_BY_TEXT[second]
                observations = [replay(case.text) for case in cases]
                self.assertEqual(tuple(item.status for item in observations), ("SUPPORTED", "SUPPORTED"))
                frames = [self.assert_selected_frame(item, case) for item, case in zip(observations, cases)]
                self.assertNotEqual(replace(frames[0], evidence=()), replace(frames[1], evidence=()))


class LicensingAndScopeControls(S1Assertions):
    def test_observed_homographs_retain_licensing(self):
        for text, expected in (
            ("ดี", {("ADVICE", "GROUNDED"), ("QUALITY", "GROUNDED")}),
            ("เป็น", {("COPULA", "GROUNDED"), ("SKILL", "GROUNDED")}),
            ("คับ", {("PARTICLE", "GROUNDED"), ("QUALITY", "LEXICAL_ONLY")}),
        ):
            with self.subTest(id="L01", text=text):
                lattice, observed = build_lattice(view(text), BUDGET.max_edges, foundation_knowledge())
                senses = {(edge.entry.kind, edge.entry.status) for edge in observed if edge.surface == text}
                self.assertEqual(senses, expected)
                self.assertNotIn("LEXICAL_ONLY", {edge.entry.status for edge in lattice[0]})

    def test_unlicensed_incomplete_and_scoped_inputs_do_not_become_assertions(self):
        for case_id, inputs in UNSUPPORTED.items():
            for text, unknown in inputs:
                with self.subTest(id=case_id, text=text):
                    result = replay(text)
                    self.assertEqual((result.status, result.sufficiency.search, result.unknown),
                                     ("UNSUPPORTED", "COMPLETE", unknown))
                    self.assertEqual((result.frames, result.selected_indices), ((), ()))
                    self.assertEqual(result.plan.strategy, "UNSUPPORTED")
                    self.assertFalse(any(option.decision == "ACCEPTED" for option in result.spelling))
                    kinds = {edge.entry.kind for edge in result.lexemes}
                    if case_id == "B02":
                        self.assertIn("POLAR" if text.endswith("ไหม") else "PUNCTUATION", kinds)
                    if case_id in ("B04", "B05"):
                        for marker, kind in (("“", "QUOTE"), (".", "PUNCTUATION"), ("ว่า", "CONTENT_LINK")):
                            if marker in text:
                                self.assertIn(kind, kinds)
                    if text == "หนังสือคับ":
                        self.assertTrue(any(edge.surface == "คับ" and edge.entry.kind == "QUALITY"
                                            and edge.entry.status == "LEXICAL_ONLY" for edge in result.lexemes))
                    required_observations = {
                        "ผมสูง": {"สูง"}, "ผมเป็นคนดี": {"คน", "คนดี"}, "ผมเป็นซอกแซก": {"ซอกแซก"},
                    }
                    if text in required_observations:
                        associations = {item.surface for item in result.semantic_associations
                                        if item.decision == "ASSOCIATED_ONLY"}
                        self.assertLessEqual(required_observations[text], associations)
                    self.publish(text, result)

    def test_outer_negation_with_modified_role_stays_out_of_scope(self):
        text = "ผมไม่เป็นครูดี"
        result = replay(text)
        self.assertEqual((result.status, result.sufficiency.search, result.frames, result.selected_indices),
                         ("UNSUPPORTED", "COMPLETE", (), ()))
        self.publish(text, result)

    def test_legacy_assessment_fragment(self):
        result = replay("ดีจ้า")
        self.assertEqual((result.status, result.sufficiency.search, result.frames), ("SUPPORTED", "COMPLETE", ()))
        self.assertEqual([act.function for act in result.acts], ["UNRESOLVED_ASSESSMENT"])
        self.assertEqual(result.plan.strategy, "CLARIFY_ASSESSMENT")
        self.publish("ดีจ้า", result)

    def test_legacy_questions_keep_questioned_frames(self):
        for text, predicate, concept, strategy, marker in (
            ("หนังสือดีไหม", "ATTRIBUTE", "QUALITY", "ENTITY_LIMIT", ("ไหม", "POLAR")),
            ("คุณเขียนจดหมายเป็นไหม", "SKILL", "WRITE", "SKILL_LIMIT", ("ไหม", "POLAR")),
            ("คุณเป็นใคร", "IDENTITY", "IDENTITY", "ANSWER_IDENTITY", ("ใคร", "WH_ACTOR")),
        ):
            with self.subTest(id="B01", text=text):
                result = replay(text)
                self.assertEqual((result.status, result.sufficiency.search), ("SUPPORTED", "COMPLETE"))
                self.assertEqual(len(result.frames), 1)
                frame, = result.frames
                self.assertEqual((frame.predicate, frame.concept, frame.modality),
                                 (predicate, concept, "QUESTIONED"))
                self.assertEqual((frame.requested_role, frame.requested_roles), ("VALUE", ("VALUE",)))
                owner, = selected(result)
                self.assertEqual(owner.frames, result.frames)
                edge, = (edge for edge in owner.lexical_path if (edge.surface, edge.entry.kind) == marker)
                self.assertEqual(edge.entry.status, "GROUNDED")
                self.assertEqual(edge.evidence, result.view.span(edge.start, edge.end))
                self.assertIn(edge.evidence, frame.evidence)
                self.assertIsNone(asdict(frame).get("assessment"))
                self.assertEqual(result.plan.strategy, strategy)
                self.publish(text, result)

    def test_legacy_scoped_positive_controls(self):
        for text, expected, relation, clause_spans, marker in (
            ("เขาพูดว่า“หนังสือดี”", (("REPORT", "SAY", "DIRECT"), ("ATTRIBUTE", "QUALITY", "QUOTED")),
             "ELABORATION", ((0, 9), (10, 19)), "REPORT"),
            ("ถ้าหนังสือดี ผมจะดีใจมาก", (("ATTRIBUTE", "QUALITY", "HYPOTHETICAL"),
                                         ("FEEL", "JOY", "HYPOTHETICAL")),
             "CONDITION", ((3, 12), (13, 24)), "CONDITION"),
        ):
            with self.subTest(id="B03", text=text):
                result = replay(text)
                self.assertEqual((result.status, result.sufficiency.search), ("SUPPORTED", "COMPLETE"))
                self.assertEqual(tuple((f.predicate, f.concept, f.scope) for f in result.frames), expected)
                owner, = selected(result)
                self.assertEqual((owner.frames, owner.acts, owner.relations),
                                 (result.frames, result.acts, result.relations))
                self.assertEqual(result.acts, tuple(Act("STATE", span) for span in clause_spans))
                record, = result.relations
                self.assertEqual((record.kind, record.source, record.target, record.qualifier), (relation, 0, 1, None))
                edge, = (item for item in owner.lexical_path if item.entry.kind == marker)
                self.assertEqual(record.evidence, edge.evidence)
                self.assertEqual(edge.evidence, result.view.span(edge.start, edge.end))
                for frame, act in zip(result.frames, result.acts, strict=True):
                    clause_edges = tuple(item for item in significant(owner.lexical_path)
                                         if act.span[0] <= item.start < item.end <= act.span[1])
                    self.assertEqual(frame.evidence, tuple(item.evidence for item in clause_edges))
                    self.assertTrue(all(item.evidence == result.view.span(item.start, item.end)
                                        for item in clause_edges))
                self.assertTrue(all(asdict(f).get("assessment") is None for f in result.frames))
                self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
                self.publish(text, result)


class ArbitrationAndPublication(S1Assertions):
    def ambiguity_input(self, text, *, role=False, reverse=False, late_fanout=False):
        source = view(text)
        graph = ambiguity_lattice(source, role, late_fanout=late_fanout)
        if reverse:
            graph = {start: tuple(reversed(edges)) for start, edges in graph.items()}
        possible = tuple(paths(graph, len(source.nfc), BUDGET.max_paths))
        self.assertEqual(len(possible), 3 if late_fanout else 2)
        for path in possible:
            self.assertEqual("".join(edge.surface for edge in path), text)
            self.assertTrue(all(edge.entry.status == "GROUNDED" for edge in path))
        lexemes = tuple(dict.fromkeys(edge for path in possible for edge in path))
        return patch.object(pilot, "build_lattice", return_value=(graph, lexemes))

    def assert_s1_ambiguity(self, result, *, role):
        self.assertEqual((result.status, result.sufficiency.search, result.frames),
                         ("AMBIGUOUS", "COMPLETE", ()), "owned S1 alternatives must reach Arbitration")
        owners = selected(result)
        self.assertEqual(len(owners), 2)
        meanings = set()
        for owner in owners:
            frame, = owner.frames
            self.assertTrue(pilot._valid_candidate(owner, len(result.view.nfc)))
            self.assertEqual(owner.acts, (Act("STATE", (0, len(result.view.nfc))),))
            self.assertEqual((frame.predicate, frame.scope, frame.modality, frame.requested_roles),
                             ("ATTRIBUTE", "DIRECT", "ASSERTED", ()))
            for edge in owner.lexical_path:
                self.assertEqual(edge.evidence, result.view.span(edge.start, edge.end))
            assessment = asdict(frame).get("assessment") or {}
            meanings.add((frame.concept, frame.actor, frame.object, frame.polarity,
                          assessment.get("person"), assessment.get("modifier_polarity")))
            self.assertEqual(frame.evidence, tuple(edge.evidence for edge in owner.lexical_path))
            self.assertEqual(owner.rules.count(MARKER), int(bool(assessment)))
            if assessment:
                proof = owner.lexical_path[assessment["evidence_refs"]["quality"]]
                self.assertEqual((proof.entry.kind, proof.entry.sense_id, proof.entry.canonical),
                                 ("QUALITY", "s.127", "ดี"))
                self.assertEqual(assessment["attachment"], "ROLE_COMPLEMENT" if role else "CLAUSE_PREDICATE")
                if (neg := assessment["evidence_refs"]["negation"]) is not None:
                    self.assertEqual(owner.lexical_path[neg].entry.kind, "NEG")
                    self.assertEqual(neg + 1, assessment["evidence_refs"]["quality"])
        self.assertNotEqual(owners[0].lexical_path, owners[1].lexical_path)
        expected = ({("ROLE", "SPEAKER", "ครู", "POSITIVE", None, "NEGATIVE"),
                     ("ROLE", "SPEAKER", "ครู", "NEGATIVE", None, None)} if role else
                    {("QUALITY", None, None, "POSITIVE", "SPEAKER", None),
                     ("QUALITY", None, None, "NEGATIVE", "SPEAKER", None)})
        self.assertEqual(meanings, expected)
        self.assertEqual((result.plan.strategy, result.plan.text), AMBIGUOUS_PLAN)

    def test_a01_s1_conflicts_survive_both_candidate_orders(self):
        for text, role in (("ผมไม่ดี", False), ("ผมไม่เป็นครูไม่ดี", True)):
            both = []
            for reverse in (False, True):
                with (self.ambiguity_input(text, role=role, reverse=reverse),
                      patch.object(pilot, "_semantic_key", wraps=pilot._semantic_key) as admission):
                    both.append(replay(text))
                with self.subTest(id="A01", role=role, reverse=reverse):
                    admitted = [call.args[0] for call in admission.call_args_list if call.args[0].frames]
                    self.assertEqual(len(admitted), 2, "two Frame-bearing readings must pass Runtime admission")
                    self.assert_s1_ambiguity(both[-1], role=role)
                    self.assertCountEqual([replace(c, lexical_path=()) for c in selected(both[-1])],
                                          [replace(c, lexical_path=()) for c in admitted])
            with self.subTest(id="A01", role=role, comparison="owner set"):
                self.assertCountEqual(selected(both[0]), selected(both[1]))
                self.assertEqual(both[0].plan, both[1].plan)

    def test_a01_real_f9_candidates_reach_existing_proof_arbitration_in_both_orders(self):
        knowledge = with_resource(foundation_knowledge(), F9_RESOURCE)
        arbitrate = pilot._arbitrate_partial_acquisition
        validate_graph = pilot._valid_graph_acquisition
        baseline = replay(F9, knowledge=knowledge, budget=B512)
        for reversed_order in (False, True):
            with self.subTest(id="A01", control="R35 F9", reversed=reversed_order):
                received = []

                def inspect(candidates, owners, stages):
                    order = tuple(range(len(candidates)))
                    if reversed_order:
                        order = tuple(reversed(order))
                    forwarded = tuple(candidates[i] for i in order)
                    verdict, indices = arbitrate(forwarded, owners, stages)
                    received.append((forwarded, owners, stages, verdict, indices))
                    return verdict, tuple(order[i] for i in indices)

                with (patch.object(pilot, "_valid_graph_acquisition", wraps=validate_graph) as validation,
                      patch.object(pilot, "_arbitrate_partial_acquisition", side_effect=inspect)):
                    result = replay(F9, knowledge=knowledge, budget=B512)
                (forwarded, graph_owners, stages, verdict, indices), = received
                self.assertEqual((verdict, indices, result.status, result.sufficiency.search, result.frames),
                                 ("AMBIGUOUS", (0, 1), "AMBIGUOUS", "COMPLETE", ()))
                self.assertEqual(len(graph_owners), 1)
                graph, = graph_owners
                owner, source, inferred_ids = validation.call_args.args
                self.assertIs(graph, owner)
                self.assertTrue(validate_graph(graph, source, inferred_ids))
                self.assertEqual(tuple(bool(c.graph_inferences) for c in forwarded),
                                 (True, False) if reversed_order else (False, True))
                self.assertFalse(any(stage.limit for stage in stages))
                self.assertEqual((result.plan, result.sufficiency), (baseline.plan, baseline.sufficiency))
                self.assertCountEqual(selected(result), selected(baseline))
                for candidate in forwarded:
                    self.assertTrue(pilot._valid_candidate(candidate, len(source.nfc)))
                    self.assertTrue(independent_clause(candidate))
                    act, (frame,) = partial_acquisition_focus(candidate)
                    head = frame.argument_phrase.head
                    self.assertEqual((frame.predicate, frame.scope, frame.quantity), ("ACQUIRE", "DIRECT", (2, "ตัว")))
                    self.assertTrue(any(edge is head for edge in candidate.lexical_path))
                    self.assertTrue(act.span[0] <= head.start < head.end <= act.span[1])
                    self.assertEqual(head.evidence, source.span(head.start, head.end))
                proof, = graph.graph_inferences
                graph_frame, = partial_acquisition_focus(graph)[1]
                trigger, = (edge for edge in graph.lexical_path if edge.evidence.nfc_span == proof.head_span)
                self.assertEqual((proof.anchor.predicate, proof.anchor.role), ("ACQUIRE", "THEME"))
                self.assertTrue(proof.licenses(trigger, graph_frame.predicate, "THEME", graph_frame.scope))
                self.assertIs(graph_frame.argument_phrase.head.inference, proof)

    def test_a01_same_span_graph_proof_cannot_move_between_real_owners(self):
        with patch.object(pilot, "_valid_graph_acquisition", wraps=pilot._valid_graph_acquisition) as validation:
            result = replay(A3, budget=B512)
        left, right = selected(result)
        first, = left.graph_inferences
        other, = right.graph_inferences
        self.assertEqual(first.evidence, other.evidence)
        self.assertIsNot(first, other)
        self.assertNotEqual(left.lexical_path, right.lexical_path)
        admitted = {id(call.args[0]): call.args[1:] for call in validation.call_args_list}
        for owner, proof in ((left, other), (right, first)):
            with self.subTest(id="A01", borrowed=proof.synset):
                source, inferred_ids = admitted[id(owner)]
                self.assertTrue(pilot._valid_graph_acquisition(owner, source, inferred_ids))
                borrowed = replace(owner, graph_inferences=(proof,))
                self.assertFalse(pilot._valid_graph_acquisition(borrowed, source, inferred_ids))
                for candidates, selected_ids in (
                    ((borrowed, left, right), (1, 2)), ((right, left, borrowed), (0, 1)),
                ):
                    self.assertEqual(pilot._arbitrate_partial_acquisition(candidates, (left, right), result.recovery),
                                     ("PARTIAL", selected_ids))

    def test_a01_s1_admission_rejects_quality_borrowed_at_the_same_span(self):
        case = STATEMENT_BY_TEXT["ผมดี"]
        original = replay(case.text)
        self.assert_selected_frame(original, case)
        owner, = selected(original)
        quality, = (edge for edge in owner.lexical_path if edge.entry.kind == "QUALITY")
        attempts = []

        def replace_advice_reading(tokens, *args, **kwargs):
            parsed = parse(tokens, *args, **kwargs)
            if any(edge.entry.kind == "ADVICE" and edge.evidence == quality.evidence for edge in tokens):
                # Inject the corrupt reading before validation. The real path
                # owns ADVICE, while the Frame still points to the QUALITY sense.
                bad = replace(owner, lexical_path=tokens)
                attempts.append(bad)
                return (*parsed, bad)
            return parsed

        with (patch.object(pilot, "parse", side_effect=replace_advice_reading),
              patch.object(pilot, "_semantic_key", wraps=pilot._semantic_key) as admission):
            result = replay(case.text)
        self.assertTrue(attempts, "control did not submit a same-span reading to Runtime")
        self.assertFalse(any(call.args[0] is bad for call in admission.call_args_list for bad in attempts),
                         "a borrowed QUALITY proof passed admission")
        self.assert_selected_frame(result, case)
        self.assertEqual(selected(result), (owner,))

    def test_a03_legacy_ambiguity_is_invariant_to_reading_order(self):
        text = "อ่านข่าวได้ไหม"
        baseline = replay(text)
        with patch.object(pilot, "parse", side_effect=lambda *args, **kwargs: tuple(reversed(parse(*args, **kwargs)))):
            reversed_order = replay(text)
        for result in (baseline, reversed_order):
            self.assertEqual((result.status, result.sufficiency.search, result.frames),
                             ("AMBIGUOUS", "COMPLETE", ()))
            owners = selected(result)
            self.assertEqual({(f.predicate, f.concept) for c in owners for f in c.frames},
                             {("SKILL", "READ"), ("PERMISSION", "READ")})
            self.assertTrue(all(any(edge.entry.kind == "ABILITY" for edge in c.lexical_path) for c in owners))
        self.assertEqual(selected(reversed_order), tuple(reversed(selected(baseline))))
        self.assertEqual(reversed_order.plan, baseline.plan)
        self.assertEqual(reversed_order.sufficiency, baseline.sufficiency)
        self.assertEqual(baseline.plan.strategy, "CLARIFY_PERMISSION")
        self.publish(text, baseline)

    def test_a03_f9_preserves_owned_lexical_and_graph_alternatives(self):
        knowledge = with_resource(foundation_knowledge(), F9_RESOURCE)
        result = replay(F9, knowledge=knowledge, budget=B512)
        self.assertEqual((result.status, result.sufficiency.search, result.frames), ("AMBIGUOUS", "COMPLETE", ()))
        owners = selected(result)
        self.assertEqual(len(owners), 2)
        self.assertEqual(sorted(len(item.graph_inferences) for item in owners), [0, 1])
        self.assertNotEqual(owners[0].lexical_path, owners[1].lexical_path)
        self.assertEqual({frame.object for item in owners for frame in item.frames if frame.predicate == "ACQUIRE"},
                         {"ลา", "ลามา"})
        default_budget = replay(F9, knowledge=knowledge)
        self.assertEqual((default_budget.status, default_budget.frames, default_budget.plan),
                         ("AMBIGUOUS", (), result.plan))
        self.publish(F9, default_budget, knowledge=knowledge)

    def test_a02_required_path_limit_does_not_publish_a_supported_frame(self):
        for text, role in (("ผมไม่ดี", False), ("ผมไม่เป็นครูไม่ดี", True)):
            with self.subTest(id="A02", role=role):
                with self.ambiguity_input(text, role=role):
                    result = replay(text, budget=Budget(max_paths=1))
                self.assertEqual((result.status, result.sufficiency.search, result.selected_indices, result.frames),
                                 ("ABSTAIN", "INCOMPLETE", (), ()))
                self.assertEqual(result.plan.strategy, "ABSTAIN")
                self.assertTrue(any(stage.limit for stage in result.recovery))

    def test_a02_real_late_graph_limit_after_lexical_admission(self):
        knowledge = with_resource(foundation_knowledge(), F9_RESOURCE)
        complete = replay(F9, knowledge=knowledge, budget=B512)
        lexical, = (candidate for candidate in selected(complete) if not candidate.graph_inferences)
        with patch.object(pilot, "_semantic_key", wraps=pilot._semantic_key) as admission:
            result = replay(F9, knowledge=knowledge, budget=replace(B512, max_graph_steps=1))
        candidate, = [call.args[0] for call in admission.call_args_list]
        self.assertTrue(pilot._valid_candidate(candidate, len(result.view.nfc)))
        self.assertEqual(candidate, replace(lexical, lexical_path=()))
        self.assertTrue(any(stage.stage == "COMPOSITION" and stage.readings == 1 for stage in result.recovery))
        self.assertEqual((result.recovery[-1].stage, result.recovery[-1].limit), ("GRAPH", True))
        self.assertEqual((result.status, result.sufficiency.search, result.selected_indices, result.frames,
                          result.plan.strategy), ("ABSTAIN", "INCOMPLETE", (), (), "ABSTAIN"))

    def test_a02_retains_unconfirmed_local_evidence_after_required_path_limit(self):
        text = "ผมไม่ได้เป็นครู"
        issued = []

        def ordered_lattice(source, max_edges, snapshot):
            graph, lexemes = build_lattice(source, max_edges, snapshot)
            subject, = graph[0]
            short, long = graph[subject.end]
            self.assertEqual((short.surface, long.surface), ("ไม่", "ไม่ได้"))
            self.assertEqual(tuple(edge.entry.kind for edge in graph[short.end]), ("ABILITY", "ACQUIRE"))
            copula, = (edge for edge in graph[long.end] if edge.entry.kind == "COPULA")
            # Keep the real complete NEG route first. The shorter NEG retains
            # its two real alternatives and exhausts the budget after that reading.
            graph = {**graph, subject.end: (long, short), long.end: (copula,)}
            path = next(paths(graph, len(source.nfc), BUDGET.max_paths))
            self.assertTrue(all(edge_is_issued(edge, source, snapshot) for edge in path))
            issued.append((source, snapshot, path))
            return graph, lexemes

        with (patch.object(pilot, "build_lattice", side_effect=ordered_lattice),
              patch.object(pilot, "_semantic_key", wraps=pilot._semantic_key) as admission):
            result = replay(text, budget=Budget(max_paths=2))
        local, = [call.args[0] for call in admission.call_args_list]
        self.assertTrue(pilot._valid_candidate(local, len(result.view.nfc)))
        frame, = local.frames
        self.assertEqual((frame.concept, frame.object, frame.polarity), ("ROLE", "ครู", "NEGATIVE"))
        self.assertTrue(frame.evidence)
        self.assertTrue(all(result.view.span(*item.nfc_span) == item for item in frame.evidence))
        stage = result.recovery[-1]
        self.assertEqual((stage.stage, stage.limit, stage.attempts), ("EXACT", True, 1))
        self.assertEqual((result.status, result.sufficiency.search, result.selected_indices, result.frames,
                          result.plan.strategy), ("ABSTAIN", "INCOMPLETE", (), (), "ABSTAIN"))
        (source, snapshot, owned_path), = issued
        self.assertIs(source, result.view)
        self.assertEqual(tuple(edge.evidence for edge in owned_path), frame.evidence)
        registered, = (entry for entry in result._sources.diagnostic_registrations
                       if entry.owner.candidate.frames[0] is frame)
        from experiments.thai_pilot.source_binding import owner_invocation

        self.assertIs(registered.owner.origin, result._sources.origin)
        self.assertIs(owner_invocation(registered.owner).snapshot, snapshot)
        self.assertIsNone(result.plan.publication_decision)
        self.assertTrue(all(a is b for a, b in zip(registered.owner.candidate.lexical_path, owned_path, strict=True)))
        diagnostic = set(result.lexemes)
        diagnostic.update(edge for c in result.candidates for edge in c.lexical_path)
        self.assertLessEqual(set(owned_path), diagnostic, "search limit discarded already admitted local evidence")

    def test_p01_existing_planner_on_a_typed_negative_quality_frame(self):
        case = STATEMENT_BY_TEXT["หนังสือไม่ดี"]
        source, path = self.licensed_path(case)
        result = replay(case.text)
        if result.frames:
            frame = self.assert_selected_frame(result, case)
        else:
            legacy, = replay("หนังสือดี").frames
            frame = replace(legacy, polarity="NEGATIVE", negates="PREDICATE",
                            evidence=tuple(edge.evidence for edge in significant(path)))
        response = plan(view("x" * len(source.nfc)), "SUPPORTED", (), (frame,),
                        (Act("STATE", (0, len(source.nfc))),), (), conversation_foundation=True)
        self.assertEqual(response.strategy, case.strategy)
        self.assertIn(case.object, response.text)
        self.assertIn("«ไม่ดี»", response.text, "negative realization must retain the quality as its operand")

    def test_p01_realization_uses_frames_instead_of_surface_text(self):
        for case in STATEMENTS:
            if case.case_id not in {"G02", "G03", "G04", "G05", "G07", "G08"}:
                continue
            with self.subTest(id="P01", text=case.text):
                result = replay(case.text)
                frame = self.assert_selected_frame(result, case)
                response = plan(view("x" * len(result.view.nfc)), "SUPPORTED", selected(result),
                                (frame,), result.acts, (), conversation_foundation=True)
                self.assert_plan(response, case, selected(result)[0])

    def test_p02_publication_outcomes_and_memory_permission(self):
        for text in ("ผมไม่ดี", "ผมเป็นครูไม่ดี"):
            case = STATEMENT_BY_TEXT[text]
            result = replay(text)
            for sink_mode in ("complete", "short", "flush_error"):
                with self.subTest(id="P02", text=text, sink=sink_mode):
                    turn = self.publish_with_receipt_and_context(text, result, sink_mode)
                    self.assert_selected_frame(turn.analysis, case)
                    self.assert_plan(turn.analysis.plan, case, selected(turn.analysis)[0])

    def test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries(self):
        text = "ผมไม่ดี"
        with self.ambiguity_input(text):
            result = replay(text)
            for sink_mode in ("complete", "short", "flush_error"):
                with self.subTest(id="P02", case="A01", sink=sink_mode):
                    turn = self.publish_with_receipt_and_context(text, result, sink_mode)
                    self.assert_s1_ambiguity(turn.analysis, role=False)


class SerializationMatrix(S1Assertions):
    # A test-side binding point for an approved decoder. CR1 specifies the
    # diagnostic contract and intentionally supplies no Runtime import symbol.
    diagnostic_decoder = None

    def decoder(self):
        if self.diagnostic_decoder is None:
            self.skipTest("S1 typed diagnostic reader and binding are absent on verified R35")
        return self.diagnostic_decoder

    def assert_typed_round_trip(self, decode, text):
        original = replay(text)
        encoded = _json(original)
        rebuilt = decode(encoded)
        self.assertIsInstance(rebuilt, Analysis)
        self.assertEqual(rebuilt, original)
        self.assertEqual(json.loads(_json(rebuilt)), json.loads(encoded))
        self.assertEqual(selected(rebuilt), selected(original))
        for owner in selected(rebuilt):
            for frame in owner.frames:
                self.assertIsInstance(frame, Frame)
                self.assertIsInstance(frame.evidence, tuple)
                for item in frame.evidence:
                    self.assertIsInstance(item, Evidence)
                    self.assertIsInstance(item.nfc_span, tuple)
                    if item.raw_span is not None:
                        self.assertIsInstance(item.raw_span, tuple)
        replayed = plan(rebuilt.view, rebuilt.status, selected(rebuilt), rebuilt.frames,
                        rebuilt.acts, rebuilt.unknown, rebuilt.relations, refined=True,
                        graph_responses=True, conversation_foundation=True)
        self.assertEqual(replayed, original.plan)
        return rebuilt

    def test_s01_legacy_json_projection(self):
        for text in LEGACY_WIRE:
            with self.subTest(id="S01", text=text):
                result = replay(text)
                wire = json.loads(_json(result))
                self.assertEqual(wire["view"]["raw"], text)
                self.assertEqual(wire["view"]["nfc"], result.view.nfc)
                self.assertEqual(wire["selected_indices"], list(result.selected_indices))
                self.assertNotIn(MARKER, wire["candidates"][wire["selected_indices"][0]]["rules"])
                self.assertEqual(wire["frames"], wire["candidates"][wire["selected_indices"][0]]["frames"])
                self.assertTrue(all("assessment" not in f for f in wire["frames"]))
                for raw, frame in zip(wire["frames"], result.frames, strict=True):
                    self.assertEqual(raw["evidence"], json.loads(json.dumps([asdict(e) for e in frame.evidence])))
                if text == " หนังสือดี ":
                    self.assertEqual(wire["frames"][0]["evidence"][0],
                                     {"nfc_span": [0, 7], "raw_span": [1, 8], "mapping": "EXACT"})

    def test_s02_wire_preserves_assessment_and_its_selected_owner(self):
        for text in SERIALIZATION_TEXTS:
            with self.subTest(id="S02", text=text):
                case = STATEMENT_BY_TEXT[text]
                result = replay(text)
                wire = json.loads(_json(result))
                self.assertEqual(len(wire["frames"]), 1, "diagnostic writer has no S1 composed Frame to encode")
                owner_index, = wire["selected_indices"]
                owner = wire["candidates"][owner_index]
                self.assertEqual(owner["rules"].count(MARKER), int(case.assessment is not None))
                self.assertEqual(owner["frames"], wire["frames"])
                public, = wire["frames"]
                if case.assessment is None:
                    self.assertNotIn("assessment", public)
                else:
                    self.assertEqual(public["assessment"], case.assessment)
                    self.assert_selected_frame(result, case)

    def test_s01_legacy_json_to_typed_frame(self):
        decode = self.decoder()
        for text in LEGACY_WIRE:
            with self.subTest(id="S01", text=text):
                result = self.assert_typed_round_trip(decode, text)
                self.assertTrue(all(asdict(frame).get("assessment") is None for frame in result.frames))

    def test_s02_typed_assessment_preserves_scope_and_optional_nulls(self):
        decode = self.decoder()
        for text in SERIALIZATION_TEXTS:
            with self.subTest(id="S02", text=text):
                result = self.assert_typed_round_trip(decode, text)
                self.assert_selected_frame(result, STATEMENT_BY_TEXT[text])

    def test_s03_invalid_schema_scope_and_evidence_ownership_are_rejected(self):
        decode = self.decoder()
        encoded_legacy = _json(replay("ผมเป็นครู"))
        self.assertIsInstance(decode(encoded_legacy), Analysis)
        legacy = json.loads(encoded_legacy)
        public, = legacy["frames"]
        legacy["candidates"][legacy["selected_indices"][0]]["frames"][0]["assessment"] = None
        public["assessment"] = None
        with self.subTest(id="S03", case="unmarked null"):
            with self.assertRaises(ValueError):
                decode(json.dumps(legacy, ensure_ascii=False))
        result = replay("ผมเป็นครูไม่ดี")
        self.assert_selected_frame(result, STATEMENT_BY_TEXT["ผมเป็นครูไม่ดี"])
        self.assertIsInstance(decode(_json(result)), Analysis)
        for case, wire in invalid_s1_records(result):
            with self.subTest(id="S03", case=case):
                with self.assertRaises(ValueError):
                    decode(json.dumps(wire, ensure_ascii=False))


class ExploratoryThaiInputs(S1Assertions):
    def test_exploration_keeps_evidence_and_memory_safety(self):
        for text in EXPLORATORY_INPUTS:
            with self.subTest(text=text):
                result = replay(text)
                self.publish(text, result)
                if result.status in {"UNSUPPORTED", "ABSTAIN"}:
                    self.assertEqual((result.frames, result.selected_indices), ((), ()))
                for frame in result.frames:
                    owners = [item for item in selected(result) if frame in item.frames]
                    self.assertTrue(owners)
                    evidence = set(frame.evidence)
                    self.assertTrue(any(evidence <= {edge.evidence for edge in item.lexical_path}
                                        for item in owners))
                    for left, right in result.unknown:
                        self.assertFalse(any(left < end and start < right
                                             for start, end in (e.nfc_span for e in evidence)))

    def test_spelling_and_reporter_contrasts_do_not_add_unsupported_claims(self):
        correct, misspelled = replay("ผมเป็นครู"), replay("ผมเปนครู")
        self.assert_selected_frame(correct, STATEMENT_BY_TEXT["ผมเป็นครู"])
        if misspelled.unknown:
            self.assertEqual(misspelled.frames, ())
        for text in ("ผมว่าเขาดี", 'เขาพูดว่า "ผมดี"'):
            with self.subTest(text=text):
                self.assertFalse(any(asdict(frame).get("assessment") is not None for frame in replay(text).frames))

    def test_exploratory_layers_and_scope_boundary(self):
        self.assertEqual(set(EXPLORATORY_INPUTS), set(EXPLORATORY_SCOPE))
        knowledge = foundation_knowledge()
        for text in EXPLORATORY_INPUTS:
            category, gap = EXPLORATORY_SCOPE[text]
            with self.subTest(text=text, scope=category):
                result = replay(text)
                source = result.view
                self.assertEqual(source.raw, text)
                graph, _ = build_lattice(source, BUDGET.max_edges, knowledge)
                covered = tuple(path for path in paths(graph, len(source.nfc), BUDGET.max_paths)
                                if all(edge.entry.kind != "UNKNOWN" and edge.entry.status == "GROUNDED"
                                       for edge in path))
                if gap == "UNLICENSED_SPELLING":
                    self.assertEqual(result.unknown, ((2, 5),))
                    self.assertFalse(covered)
                    self.assertFalse(any(item.decision == "ACCEPTED" for item in result.spelling))
                else:
                    self.assertEqual(result.unknown, ())
                    self.assertTrue(covered)
                self.assertEqual(result.sufficiency.search, "COMPLETE")
                exact = next(stage for stage in result.recovery if stage.stage == "EXACT")
                if gap == "LEGACY_FRAGMENT":
                    self.assertGreater(exact.readings, 0)
                    self.assertEqual((result.status, result.frames), ("SUPPORTED", ()))
                    self.assertEqual(tuple(act.function for act in result.acts), ("UNRESOLVED_ASSESSMENT",))
                    self.assertEqual(result.plan.strategy, "CLARIFY_ASSESSMENT")
                elif category == "OUTSIDE_S1":
                    self.assertEqual((exact.readings, result.status, result.frames, result.selected_indices,
                                      result.plan.strategy), (0, "UNSUPPORTED", (), (), "UNSUPPORTED"))
                elif result.status == "SUPPORTED":
                    owner, = selected(result)
                    self.assertGreater(exact.readings, 0)
                    self.assertEqual(owner.frames, result.frames)
                    self.assert_assessment_basis(result.plan, owner)
                else:
                    self.assertEqual((result.status, result.frames, result.selected_indices, result.plan.strategy),
                                     ("UNSUPPORTED", (), (), "UNSUPPORTED"))
                self.publish(text, result)
