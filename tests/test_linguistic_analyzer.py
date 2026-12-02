"""Test-first analyzer checks. R2 expectations are independent of the analyzer."""

from contextlib import ExitStack
from dataclasses import fields, is_dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import traceback
import unittest
from unittest.mock import patch
from unicodedata import normalize

from thai_ai import engine, session

from tests.linguistic_oracle import (
    ANALYZER,
    ANALYZER_SPECIAL_CASES,
    CASES,
    AFFECT_CASES,
    COMPOSITION_CASES,
    CONTEXT_CASES,
    EVIDENCE_CASES,
    FORM_CASES,
    BindingExpected,
    CueExpected,
    context_fixture,
    require_module,
)


ROOT = Path(__file__).resolve().parents[1]


def record_tree(value):
    """Visit data in immutable records, without following application state."""
    yield value
    if is_dataclass(value):
        for member in fields(value):
            yield from record_tree(getattr(value, member.name))
    elif isinstance(value, tuple):
        for item in value:
            yield from record_tree(item)


class AnalyzerAssertions(unittest.TestCase):
    def assert_frozen(self, value):
        for item in record_tree(value):
            if is_dataclass(item):
                self.assertTrue(item.__dataclass_params__.frozen, type(item).__name__)
            else:
                self.assertIsInstance(item, (tuple, str, int, type(None)))

    def assert_binding(self, actual, expected):
        self.assertIsNotNone(actual)
        self.assertEqual(actual.status, expected.status)
        if expected.reason is not None:
            self.assertEqual(actual.reason, expected.reason)
        if expected.status == "UNRESOLVED":
            self.assertEqual(actual.targets, ())
        if expected.status == "RESOLVED":
            self.assertEqual(len(actual.targets), 1)
        if expected.status == "AMBIGUOUS":
            self.assertGreaterEqual(len(actual.targets), 2)
        if expected.target_ids:
            self.assertEqual(tuple(value.id for value in actual.targets), expected.target_ids)
        for target in actual.targets:
            if expected.role is not None:
                self.assertEqual(target.role, expected.role)
            if expected.turn_id is not None:
                self.assertEqual(target.origin.turn_id, expected.turn_id)
            if expected.relation is not None:
                self.assertEqual(target.relation, expected.relation)

    def selected_reading(self, actual):
        candidates = {candidate.id: candidate for candidate in actual.candidates}
        self.assertEqual(len(candidates), len(actual.candidates), "unique candidate IDs")
        self.assertIsInstance(actual.selected, tuple)
        self.assertEqual(len(set(actual.selected)), len(actual.selected))
        self.assertLessEqual(set(actual.selected), candidates.keys())
        self.assertEqual(
            set(actual.selected), {item.id for item in actual.candidates if item.disposition == "SELECTED"},
        )
        selected = tuple(candidates[item_id] for item_id in actual.selected)
        acts = {act for candidate in selected for act in candidate.interpretation.acts}
        frames = {value for candidate in selected for value in candidate.interpretation.frames}
        affects = {affect for candidate in selected for affect in candidate.interpretation.affects}

        segments = {segment.id: segment for segment in actual.segments}
        self.assertEqual(len(segments), len(actual.segments), "unique segment IDs")

        def key(item):
            segment = segments[item.segment_id]
            return segment.span.start, segment.span.end

        def is_turn_act(act):
            segment = segments[act.segment_id]
            visited = set()
            while segment is not None:
                self.assertNotIn(segment.id, visited, "segment ancestry must be acyclic")
                visited.add(segment.id)
                if segment.kind in ("QUOTE", "EMBEDDED", "CONDITION"):
                    return False
                segment = None if segment.parent_id is None else segments[segment.parent_id]
            return True

        turn_acts = sorted((act for act in acts if is_turn_act(act)), key=lambda act: (*key(act), act.function))
        return selected, turn_acts, sorted(frames, key=lambda value: (*key(value), value.predicate)), affects, segments

    def assert_spans(self, api, result, raw):
        cut = raw.strip()
        nfc = normalize("NFC", cut)
        left = len(raw) - len(raw.lstrip())
        for segment in result.segments:
            self.assertEqual(segment.span.space, "NFC")
            self.assertTrue(0 <= segment.span.start < segment.span.end <= len(nfc))
        for item in record_tree(result):
            if not isinstance(item, api.Evidence):
                continue
            span = item.span
            if item.origin != "CURRENT":
                self.assertIsNotNone(result.context_stamp)
                self.assertEqual(item.origin.session_id, result.context_stamp.session_id)
                self.assertEqual(item.origin.generation, result.context_stamp.generation)
                self.assertLess(item.origin.index, result.context_stamp.index)
                continue
            if span is None:
                self.assertIsNone(item.raw_span)
                continue
            self.assertIn(span.space, ("RAW", "NFC"))
            view = raw if span.space == "RAW" else nfc
            self.assertIs(type(span.start), int)
            self.assertIs(type(span.end), int)
            self.assertTrue(0 <= span.start < span.end <= len(view))
            if span.space != "NFC":
                continue
            if nfc != cut:
                self.assertIsNone(item.raw_span)
            else:
                projected = item.raw_span
                self.assertIsNotNone(projected)
                self.assertEqual((projected.space, projected.start, projected.end),
                                 ("RAW", span.start + left, span.end + left))
                self.assertEqual(raw[projected.start:projected.end], nfc[span.start:span.end])

    def assert_cue(self, api, chosen, text, expected):
        view = normalize("NFC", text.strip())
        evidence = []
        for item in record_tree(chosen):
            if not isinstance(item, api.Evidence) or item.origin != "CURRENT" or item.span is None:
                continue
            if item.span.space == "NFC" and view[item.span.start:item.span.end] == expected.text:
                evidence.append(item)
        self.assertTrue(evidence, f"No selected NFC evidence for {expected.text!r}")
        if expected.kind:
            evidence = [item for item in evidence if item.kind == expected.kind]
        if expected.class_id:
            evidence = [item for item in evidence if item.class_id == expected.class_id]
        if expected.transformed:
            evidence = [item for item in evidence if item.transform_id and item.form_id]
        self.assertTrue(evidence, f"No semantic evidence matching {expected!r}")
        for item in evidence:
            if expected.nfc:
                self.assertEqual((item.span.start, item.span.end), expected.nfc)
            if expected.raw:
                self.assertEqual((item.raw_span.space, item.raw_span.start, item.raw_span.end), ("RAW", *expected.raw))
            if expected.no_projection:
                self.assertIsNone(item.raw_span)

    def assert_frame(self, actual, expected, segments):
        for field, value in expected.attributes:
            self.assertEqual(getattr(actual, field), value, field)
        arguments = {argument.role: argument.value for argument in actual.arguments}
        for role, value in expected.arguments:
            self.assertIn(role, arguments)
            if isinstance(value, BindingExpected):
                self.assert_binding(arguments[role], value)
            else:
                self.assertEqual(arguments[role], value, role)
        for role in expected.missing_roles:
            self.assertNotIn(role, arguments)
        if expected.segment_kind:
            self.assertEqual(segments[actual.segment_id].kind, expected.segment_kind)
        if actual.polarity == "NEGATIVE":
            self.assertEqual(actual.negates, actual.id)

    def assert_case(self, api, case, actual, context):
        self.assertEqual(actual.input_kind, "CONTENT")
        self.assertEqual(actual.status, case.status)
        self.assertEqual(actual.context_stamp, None if context is None else context.stamp)
        self.assertIs(actual.write_authorized, False)
        self.assertFalse(hasattr(actual, "next_state"), "Analyzer must not return a state proposal")
        self.assert_spans(api, actual, case.text)
        selected, acts, frames, affects, segments = self.selected_reading(actual)
        if case.acts is not None:
            self.assertEqual(tuple(act.function for act in acts), case.acts)
        if case.issue:
            self.assertIn(case.issue, {issue.reason for issue in actual.issues})
        if case.rule:
            self.assertIn(case.rule, {candidate.rule_id for candidate in selected})
        if case.target:
            self.assert_binding(acts[-1].target, case.target)
        for expected in case.cues:
            self.assert_cue(api, selected, case.text, expected)

        positions = {}
        for expected in case.frames:
            matching = [value for value in frames if value.predicate == expected.predicate]
            current = positions.get(expected.predicate, 0)
            self.assertGreater(len(matching), current, expected.predicate)
            self.assert_frame(matching[current], expected, segments)
            positions[expected.predicate] = current + 1
        for predicate, count in positions.items():
            self.assertEqual(sum(value.predicate == predicate for value in frames), count, predicate)

        if case.affects:
            frame_by_id = {value.id: value for value in frames}
            self.assertEqual(len(affects), len(case.affects))
            affect_segments = []
            for expected in case.affects:
                match = [item for item in affects if (item.kind, item.basis) == (expected.kind, expected.basis)]
                self.assertEqual(len(match), 1, expected.kind)
                item = match[0]
                self.assert_binding(item.experiencer, expected.owner)
                source_frame = frame_by_id[item.frame_id]
                affect_segments.append(source_frame.segment_id)
                if case.id not in ("M57", "M58"):
                    self.assertEqual(source_frame.time, expected.time)
                if expected.polarity:
                    self.assertEqual(source_frame.polarity, expected.polarity)
                if expected.source:
                    self.assertEqual(source_frame.source, expected.source)
            if case.id in ("M56", "M75"):
                self.assertEqual(len(set(affect_segments)), 2)

        return selected, acts, frames, segments

    def check_group(self, group):
        for case in group:
            with self.subTest(case=case.id, text=case.text):
                self.check_case(case)

    def check_case(self, case):
        api = require_module(self, ANALYZER)
        context = context_fixture(api, case.context)
        actual = api.analyze(case.text, context=context)
        selected, acts, frames, segments = self.assert_case(api, case, actual, context)
        if case.id == "M03":
            self.assertNotIn("DO_ACTIVITY", {value.predicate for value in frames})
        if case.id in ("M05", "M07"):
            self.assertFalse(selected)
            all_cues = {item.class_id for item in record_tree(actual) if isinstance(item, api.Evidence)}
            self.assertNotIn("WH_THING" if case.id == "M05" else "PARTICLE", all_cues)
        if case.id == "M13":
            self.assertEqual(tuple((segments[act.segment_id].span.start, segments[act.segment_id].span.end)
                                   for act in acts), ((0, 6), (7, 17)))
        if case.id == "M15":
            quotes = [item for item in segments.values() if item.kind == "QUOTE"]
            self.assertEqual(len(quotes), 1)
            quote = quotes[0]
            self.assertEqual((quote.span.start, quote.span.end), (13, 34))
            self.assertIn(quote.parent_id, segments)
            for item in segments.values():
                if 13 < item.span.start < 34 and item.id != quote.id:
                    self.assertLessEqual(item.span.end, 34)
        if case.id == "M16":
            self.assertFalse(any(value.predicate == "NAME" and value.source == "DIRECT" for value in frames))
        if case.id == "M28":
            self.assertTrue(any(value.attribution is not None for value in segments.values()))
        if case.id in ("M29", "M32", "M34", "M36", "M41", "M45", "M46"):
            self.assertIn("READ_CONTEXT", {candidate.access for candidate in selected})
            self.assertTrue(any(item.origin != "CURRENT" and item.origin.turn_id == "t4"
                                for item in record_tree(selected) if isinstance(item, api.Evidence)))
        if case.id == "M41":
            self.assertTrue(any(item.kind == "ELLIPSIS" for item in record_tree(selected)
                                if isinstance(item, api.Evidence)))
        if case.id == "M42":
            self.assertFalse(frames)
        if case.id == "M43":
            self.assertFalse(any(item.origin != "CURRENT" for item in record_tree(actual)
                                 if isinstance(item, api.Evidence)))
        if case.id == "M47":
            self.assertEqual({act.function for item in actual.candidates if item.disposition == "COMPETING"
                              for act in item.interpretation.acts}, {"ACKNOWLEDGE", "DENY"})
        if case.id == "M57":
            self.assertIn("SHARE", {act.function for act in acts})
        if case.id == "M73":
            reference = api.analyze("คุณทำอารัย")
            _, _, frames_without_particle, _, same_segments = self.selected_reading(reference)
            self.assertEqual(len(frames_without_particle), 1)
            self.assert_frame(frames_without_particle[0], case.frames[0], same_segments)
        if case.id == "M77":
            self.assertEqual(actual, api.analyze(case.text, context=context_fixture(api, "TWO", reverse=True)))
        if case.id == "M78":
            self.assertFalse(any(item.id == "attach_file" for item in record_tree(selected)
                                 if isinstance(item, api.Target)))


class LinguisticAnalyzerTests(AnalyzerAssertions):
    def test_forms_scopes_and_roles(self):
        self.check_group(FORM_CASES)

    def test_immutable_context_readings(self):
        self.check_group(CONTEXT_CASES)

    def test_social_and_affective_readings(self):
        self.check_group(AFFECT_CASES)

    def test_nfc_raw_projection_and_name_payload(self):
        self.check_group(EVIDENCE_CASES)

    def test_combinations_use_the_same_grammar(self):
        self.check_group(COMPOSITION_CASES)

    def test_invalid_context_rejects_session_and_generation_mismatch(self):
        for case, label, generation in (("M44", "FOREIGN", 0), ("R3-generation", "OLD_GENERATION", 1)):
            with self.subTest(case=case):
                api = require_module(self, ANALYZER)
                context = context_fixture(api, label, generation=generation)
                with self.assertRaisesRegex(api.InvalidAnalysisContextError, "^invalid_analysis_context$"):
                    api.analyze("อันนั้นสีอะไร", context=context)

    def test_input_routing_and_error_precedence(self):
        class StrSubclass(str):
            pass

        for raw, kind, reason in ((" \t", "EMPTY", "EMPTY_INPUT"), ("\u200b", "FORMAT_ONLY", "FORMAT_ONLY")):
            with self.subTest(case="M63", kind=kind):
                api = require_module(self, ANALYZER)
                result = api.analyze(raw)
                self.assertEqual((result.input_kind, result.status), (kind, "NO_ANALYSIS"))
                self.assertEqual((result.segments, result.candidates, result.selected), ((), (), ()))
                self.assertEqual(tuple(issue.reason for issue in result.issues), (reason,))
                self.assertIs(result.write_authorized, False)
        for raw, message in (("ก\u202e\x00", "bidi_control at code-point offset 1 (U+202E)"),
                             ("😀\ud800", "surrogate at code-point offset 1 (U+D800)")):
            with self.subTest(case="M64", raw=repr(raw)):
                api = require_module(self, ANALYZER)
                with self.assertRaisesRegex(ValueError, f"^{re.escape(message)}$"):
                    api.analyze(raw, context=context_fixture(api, "FOREIGN"))
        for raw in (b"hello", StrSubclass("hello")):
            with self.subTest(case="M65", input_type=type(raw).__name__):
                api = require_module(self, ANALYZER)
                with self.assertRaisesRegex(TypeError, "^invalid_type: expected built-in str$"):
                    api.analyze(raw, context=context_fixture(api, "FOREIGN"))

    def test_analyzer_coverage_is_independent_of_available_answers(self):
        with self.subTest(case="M70"):
            api = require_module(self, ANALYZER)
            before = api.analyze("คุณทำอะไรได้")
            self.assertEqual(before.status, "COVERED")
            _, acts, frames, _, _ = self.selected_reading(before)
            self.assertEqual(tuple(act.function for act in acts), ("REQUEST_INFO",))
            self.assertEqual(tuple(value.predicate for value in frames), ("CAPABILITY",))
            self.assertEqual(before, api.analyze("คุณทำอะไรได้"))

    def test_context_lifecycle_with_caller_owned_snapshots(self):
        api = require_module(self, ANALYZER)
        one = context_fixture(api, "ONE")
        first = api.analyze(CASES["M36"].text, context=one)
        self.assert_case(api, CASES["M36"], first, one)
        switch = api.analyze("เปลี่ยนเรื่องนะ ตอนนี้ผมจะส่งงาน")
        _, acts, frames, _, _ = self.selected_reading(switch)
        self.assertEqual(tuple(act.function for act in acts), ("SWITCH_TOPIC", "STATE"))
        self.assertIn("SEND", {value.predicate for value in frames})

        new_topic = context_fixture(api, "SWITCHED", index=7)
        after_switch = api.AnalysisContext(stamp=new_topic.stamp, topic=new_topic.topic,
                                           referents=one.referents, facts=one.facts)
        switched = api.analyze(CASES["M38"].text, context=after_switch)
        self.assert_case(api, CASES["M38"], switched, after_switch)
        fresh = context_fixture(api, "RESET")
        reset = api.analyze(CASES["M43"].text, context=fresh)
        self.assert_case(api, CASES["M43"], reset, fresh)

        with self.assertRaises(api.InvalidAnalysisContextError):
            api.analyze(CASES["M43"].text, context=context_fixture(api, "FOREIGN"))
        self.assertEqual(first, api.analyze(CASES["M36"].text, context=one))

    def test_replay_is_immutable_and_preserves_existing_name_memory(self):
        sid = "a"
        original = session.new_session(session_id=sid)
        committed = session.transition("ผมชื่อเมฆครับ", original, session_id=sid, turn_id="name").next_state
        legacy_before = engine.process_text("คุณคือใคร")
        api = require_module(self, ANALYZER)
        context = context_fixture(api, "EXPIRED")
        original_context = context_fixture(api, "EXPIRED")
        before_name = committed.name_fact
        with ExitStack() as guards:
            for target, attr in ((session, "transition"), (session, "_prepare_transition"),
                                 (session, "reset_session"), (engine, "process_text"),
                                 (engine, "_decide_with_registry")):
                guards.enter_context(patch.object(target, attr, side_effect=AssertionError("unexpected runtime delegation")))
            results = tuple(api.analyze(text, context=context) for text in (
                "อันนั้นสีอะไร", "ผมชื่อฟ้า", "เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อฟ้า", "ใช่", "โอเค",
            ))
            self.assertEqual(results[0], api.analyze("อันนั้นสีอะไร", context=context))
        self.assertEqual(context, original_context)
        self.assert_frozen(context)
        for result in results:
            self.assertIs(result.write_authorized, False)
            self.assertFalse(hasattr(result, "next_state"))
            self.assert_frozen(result)
        self.assertEqual(committed.name_fact, before_name)
        self.assertEqual(committed.version.revision, 1)
        self.assertIsNone(original.name_fact)
        recall = session.transition("ผมชื่ออะไรนะ", committed, session_id=sid, turn_id="recall")
        self.assertEqual(recall.result.response, "คุณบอกให้ผมเรียกคุณว่า เมฆ ครับ")
        self.assertEqual(engine.process_text("คุณคือใคร"), legacy_before)

    def test_supplementary_prefix_preserves_code_point_based_offsets(self):
        api = require_module(self, ANALYZER)
        raw = "  🙃! คุณทำไรได้\t"
        result = api.analyze(raw)
        chosen, _, frames, _, _ = self.selected_reading(result)
        self.assertTrue(any(value.predicate == "CAPABILITY" for value in frames))
        self.assert_cue(api, chosen, raw, CueExpected("ไร", (8, 10), (10, 12), class_id="WH_THING"))
        self.assert_spans(api, result, raw)

    def test_context_does_not_resolve_a_different_sessions_fact(self):
        api = require_module(self, ANALYZER)
        prior = context_fixture(api, "ONE", session_id="a")
        other = api.AnalysisContext(stamp=api.ContextStamp("b", 0, 5, "t5"))
        original = api.analyze("อันนั้นสีอะไร", context=prior)
        isolated = api.analyze("อันนั้นสีอะไร", context=other)
        _, _, frames, _, _ = self.selected_reading(isolated)
        theme, = (argument.value for value in frames for argument in value.arguments if argument.role == "THEME")
        self.assertEqual(theme.status, "UNRESOLVED")
        self.assertEqual(theme.targets, ())
        self.assertEqual(original, api.analyze("อันนั้นสีอะไร", context=prior))


class LinguisticArbitrationTests(AnalyzerAssertions):
    def candidate(self, api, candidate_id, segment, *, owner="SPEAKER", cue=(0, 2),
                  name_span=(6, 9), implicit=False, extra=()):
        span = api.Span("NFC", *cue)
        kind = "ELLIPSIS" if implicit else "EXPLICIT_ROLE"
        evidence = api.Evidence(kind, "CURRENT", span, api.Span("RAW", *cue))
        name_evidence = api.Evidence("LEXEME", "CURRENT", api.Span("NFC", *name_span), api.Span("RAW", *name_span))
        target = api.Target(owner.lower(), "PERSON", "CURRENT", role=owner)
        binding = api.Binding("RESOLVED", (target,), "GRAMMATICAL_ROLE" if implicit else "EXPLICIT_TARGET", (evidence,))
        frame = api.Frame(
            id="name-frame", segment_id=segment.id, predicate="NAME",
            arguments=(api.Argument("OWNER", binding, (evidence,)), api.Argument("VALUE", "เมฆ", (name_evidence,))),
            polarity="POSITIVE",
            mode="ASSERTED", source="DIRECT",
        )
        act = api.DialogueAct("STATE", segment.id, frame_id=frame.id, goal="INFORM", evidence=(evidence,))
        return api.Candidate(
            id=candidate_id, rule_id="name.statement", scope=(segment.id,),
            interpretation=api.Interpretation(acts=(act,), frames=(frame,)),
            evidence=(evidence, name_evidence, *extra), preconditions=(), context_requirements=(),
            ambiguity=None, access="NONE", disposition=None, reason=None,
        )

    def test_single_candidate_from_quote_is_guarded(self):
        with self.subTest(case="M66"):
            api = require_module(self, ANALYZER)
            text = "ผมเล่าว่า “ผมชื่อเมฆ”"
            root = api.Segment("outer", api.Span("NFC", 0, len(text)), "ROOT")
            quote = api.Segment("quote", api.Span("NFC", 10, len(text)), "QUOTE", parent_id="outer")
            candidate = self.candidate(api, "forged-name", quote, cue=(11, 13), name_span=(17, 20))
            with patch.object(api, "_collect_candidates", return_value=((root, quote), (candidate,))) as collect:
                result = api.analyze(text)
            self.assertEqual(collect.call_count, 1)
            self.assertEqual(result.selected, ())
            loser, = result.candidates
            self.assertEqual((loser.id, loser.disposition, loser.reason), ("forged-name", "REJECTED", "SCOPE_BLOCKED"))
            self.assertIs(result.write_authorized, False)

    def test_semantically_equal_candidates_merge_evidence_in_stable_order(self):
        with self.subTest(case="M67"):
            api = require_module(self, ANALYZER)
            text = "ผมชื่อเมฆ"
            root = api.Segment("turn", api.Span("NFC", 0, len(text)), "ROOT")
            span = api.Span("NFC", 2, 6)
            additional = api.Evidence("LEXEME", "CURRENT", span, api.Span("RAW", 2, 6))
            first = self.candidate(api, "a", root)
            second = self.candidate(api, "b", root, extra=(additional,))
            with patch.object(api, "_collect_candidates", side_effect=(((root,), (second, first)),
                                                                       ((root,), (first, second)))):
                result = api.analyze(text)
                self.assertEqual(result, api.analyze(text))
            self.assertEqual(result.selected, ("a",))
            picked, alternate = result.candidates
            self.assertEqual((picked.id, picked.disposition, picked.reason), ("a", "SELECTED", "MATCHED"))
            self.assertEqual((alternate.id, alternate.disposition, alternate.reason, alternate.winner_id),
                             ("b", "EQUIVALENT", "SAME_READING", "a"))
            self.assertEqual(set(picked.evidence), set(first.evidence) | {additional})
            self.assert_spans(api, result, text)

    def test_equal_rank_conflicting_owner_readings_remain_ambiguous(self):
        with self.subTest(case="M68"):
            api = require_module(self, ANALYZER)
            text = "ชื่อเมฆ"
            root = api.Segment("turn", api.Span("NFC", 0, len(text)), "ROOT")
            first = self.candidate(api, "a", root, cue=(0, 4), name_span=(4, 7), implicit=True)
            second = self.candidate(api, "b", root, owner="THIRD_PARTY", cue=(0, 4), name_span=(4, 7), implicit=True)
            with patch.object(api, "_collect_candidates", side_effect=(((root,), (first, second)),
                                                                       ((root,), (second, first)))):
                result = api.analyze(text)
                self.assertEqual(result, api.analyze(text))
            self.assertEqual(result.selected, ())
            self.assertEqual({(item.id, item.disposition, item.reason) for item in result.candidates},
                             {("a", "COMPETING", "AMBIGUOUS_PARSE"), ("b", "COMPETING", "AMBIGUOUS_PARSE")})
            self.assertIn("AMBIGUOUS_PARSE", {issue.reason for issue in result.issues})
            self.assertIs(result.write_authorized, False)

    def test_rule_failure_exposes_only_contract_error(self):
        with self.subTest(case="M69"):
            api = require_module(self, ANALYZER)
            context = context_fixture(api, "ONE")
            with patch.object(api, "_collect_candidates", side_effect=RuntimeError("synthetic-private-payload")):
                with self.assertRaisesRegex(api.AnalysisProcessingError, "^linguistic_analysis_failed$") as raised:
                    api.analyze("อันนั้นสีอะไร", context=context)
            self.assertIsNone(raised.exception.__cause__)
            self.assertTrue(raised.exception.__suppress_context__)
            self.assertNotIn("synthetic-private-payload", "".join(traceback.format_exception(raised.exception)))
            self.assertEqual(context, context_fixture(api, "ONE"))


class LinguisticOracleIntegrityTests(unittest.TestCase):
    def test_r2_case_inventory_and_r1_expected_block_are_frozen(self):
        from tests.test_linguistic_response_planner import PLANNER_CASE_IDS

        spec = (ROOT / "docs/thai-linguistic-analysis-test-spec.md").read_bytes()
        self.assertEqual(sha256(spec).hexdigest(), "35e07fe8022f84b568bc695d3d6b65f226a09d9a2656b64930e78270d1f6c70e")
        ids = re.findall(rb"^\| (M\d\d) \|", spec, re.MULTILINE)
        self.assertEqual(ids, [f"M{i:02}".encode() for i in range(1, 79)])
        self.assertEqual(set(CASES) | ANALYZER_SPECIAL_CASES | PLANNER_CASE_IDS, {item.decode() for item in ids})
        self.assertEqual(len(CASES), sum(map(len, (FORM_CASES, CONTEXT_CASES, AFFECT_CASES, EVIDENCE_CASES, COMPOSITION_CASES))))
        rows = dict(re.findall(r"^\| (M\d\d) \| ([^|]+) \|", spec.decode(), re.MULTILINE))
        for case in CASES.values():
            literal = rows[case.id]
            if literal.startswith("«"):
                self.assertEqual(case.text, literal.split("»", 1)[0][1:])
            elif literal.startswith('`"'):
                self.assertEqual(case.text, json.loads(literal.strip("`")))
        baseline = (ROOT / "reports/thai-conversation-exploratory-r1.md").read_bytes()
        expected = baseline.split(b"<!-- expectation-lock-start -->\n")[1].split(b"<!-- expectation-lock-end -->")[0]
        self.assertEqual(sha256(expected).hexdigest(), "3d0ee31e1fd5dba0ba17a742b9b93af8dffc9d928a418aecbd77c35e7f7da62e")
