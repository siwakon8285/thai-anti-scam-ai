"""Planner tests use literal analysis fixtures, so no analyzer output is an oracle."""

from dataclasses import dataclass
import unittest
from unittest.mock import patch

from tests.linguistic_oracle import ANALYZER, PLANNER, require_module


@dataclass(frozen=True)
class PlanCase:
    id: str
    functions: tuple[str, ...]
    strategy: str | None
    predicate: str | None = None
    status: str = "COVERED"
    reason: str | None = None
    target_ids: tuple[str, ...] = ()
    target_kind: str = "PROPOSITION"
    theme: str | None = None
    owner: str | None = None
    polarity: str = "POSITIVE"
    mode: str = "ASSERTED"
    time: str | None = None
    aspect: str | None = None
    source: str = "DIRECT"
    affect: str | None = None
    basis: str = "EXPLICIT"
    available: tuple[tuple[str, str | None, str], ...] = ()
    content: str | None = None
    forbidden_content: tuple[str, ...] = ()
    secondary: tuple[str, ...] | None = None
    constraints: tuple[str, ...] = ()
    forbidden_strategy: str | None = None


CAPABILITY_ANSWER = (("CAPABILITY", None, "คุยภาษาไทย"),)
CARD_ANSWERS = (("COLOR", "card_forest", "เขียว"), ("COLOR", "card_sea", "ฟ้า"))


CORE_CASES = (
    PlanCase("M06", ("GREET",), "SOCIAL_ACK", constraints=("NO_FOLLOW_UP",)),
    PlanCase("M13", ("GREET", "THANK"), "SOCIAL_ACK", constraints=("NO_FOLLOW_UP",)),
    PlanCase("M14", ("GREET", "REQUEST_INFO"), "DIRECT_ANSWER", "CAPABILITY", mode="QUESTIONED",
             available=CAPABILITY_ANSWER, content="คุยภาษาไทย", secondary=("GREET",)),
    PlanCase("M29", ("AFFIRM",), "SOCIAL_ACK", target_ids=("p_name",), constraints=("NO_FOLLOW_UP",)),
    PlanCase("M30", ("AFFIRM",), "CONTEXT_CLARIFY", status="PARTIAL", reason="MISSING_TARGET"),
    PlanCase("M31", ("AFFIRM",), "CONTEXT_CLARIFY", status="PARTIAL", reason="INCOMPATIBLE_TARGET",
             forbidden_content=("obj1", "obj2")),
    PlanCase("M32", ("DENY",), "SOCIAL_ACK", target_ids=("p_name",), constraints=("NO_FOLLOW_UP",)),
    PlanCase("M33", ("REQUEST_INFO",), "CONTEXT_CLARIFY", "CONFIRM_PROPOSITION", status="PARTIAL",
             mode="QUESTIONED", reason="MISSING_TARGET"),
    PlanCase("M34", ("ANSWER",), "SOCIAL_ACK", "ACTIVITY_STATUS", target_ids=("attach_file",),
             target_kind="EVENT", aspect="NOT_YET", polarity="NEGATIVE", constraints=("NO_FOLLOW_UP",)),
    PlanCase("M35", ("ANSWER",), "CONTEXT_CLARIFY", "ACTIVITY_STATUS", status="PARTIAL",
             target_kind="EVENT", aspect="NOT_YET", reason="MISSING_TARGET"),
    PlanCase("M36", ("REQUEST_INFO",), "DIRECT_ANSWER", "COLOR", mode="QUESTIONED",
             target_ids=("card_forest",), target_kind="OBJECT", available=CARD_ANSWERS,
             content="เขียว", forbidden_content=("ฟ้า",)),
    PlanCase("M37", ("REQUEST_INFO",), "REFERENCE_CLARIFY", "COLOR", status="PARTIAL", mode="QUESTIONED",
             reason="MULTIPLE_TARGETS", target_ids=("card_forest", "card_sea"), target_kind="OBJECT",
             available=CARD_ANSWERS, forbidden_content=("เขียว", "ฟ้า")),
    PlanCase("M38", ("REQUEST_INFO",), "REFERENCE_CLARIFY", "COLOR", status="PARTIAL", mode="QUESTIONED",
             reason="TOPIC_CHANGED", target_kind="OBJECT", available=CARD_ANSWERS,
             forbidden_content=("card_forest", "card_sea", "เขียว", "ฟ้า")),
    PlanCase("M39", ("REQUEST_INFO",), "REFERENCE_CLARIFY", "COLOR", status="PARTIAL", mode="QUESTIONED",
             reason="CONTEXT_EXPIRED", target_kind="OBJECT", available=CARD_ANSWERS, forbidden_content=("เขียว", "ฟ้า")),
    PlanCase("M41", ("REQUEST_INFO",), "CAPABILITY_LIMIT", "CAPABILITY", mode="QUESTIONED", owner="ADDRESSEE"),
    PlanCase("M42", ("REQUEST_INFO",), "CONTEXT_CLARIFY", status="PARTIAL", reason="MISSING_TARGET"),
    PlanCase("M45", ("ACKNOWLEDGE",), "SOCIAL_ACK", target_ids=("apology4",), target_kind="ACT",
             constraints=("NO_FOLLOW_UP",)),
    PlanCase("M46", ("DENY",), "SOCIAL_ACK", target_ids=("offer4",), target_kind="ACT", constraints=("NO_FOLLOW_UP",)),
    PlanCase("M47", (), "CONTEXT_CLARIFY", status="NO_ANALYSIS", reason="AMBIGUOUS_PARSE"),
    PlanCase("M59", ("APOLOGIZE", "REQUEST_ACTION"), "REFERENCE_CLARIFY", "SUMMARIZE", status="PARTIAL",
             mode="REQUESTED", reason="MISSING_TARGET", target_kind="TOPIC", secondary=("APOLOGIZE",)),
)


SOCIAL_CASES = (
    PlanCase("M48", ("STATE",), "CONTEXT_CLARIFY", "FEEL", status="PARTIAL",
             reason="MISSING_TARGET", affect="SADNESS"),
    PlanCase("M49", ("STATE",), None, "FEEL", status="PARTIAL", reason="MISSING_TARGET", affect="SADNESS",
             polarity="NEGATIVE", forbidden_strategy="EMPATHETIC_ACK"),
    PlanCase("M50", ("STATE",), "SOCIAL_ACK", "FEEL", owner="THIRD_PARTY", affect="SADNESS", constraints=("NO_FOLLOW_UP",)),
    PlanCase("M52", ("STATE",), "SOCIAL_ACK", "FEEL", owner="SPEAKER", affect="SADNESS",
             time="PAST", constraints=("NO_FOLLOW_UP",)),
    PlanCase("M53", ("STATE",), "EMPATHETIC_ACK", "FEEL", owner="SPEAKER", affect="SADNESS",
             time="PRESENT", constraints=("NO_DIAGNOSIS",)),
    PlanCase("M54", ("STATE",), None, "FEEL", owner="SPEAKER", affect="SADNESS",
             time="FUTURE", mode="POSSIBLE", forbidden_strategy="EMPATHETIC_ACK"),
    PlanCase("M55", ("STATE",), None, "FEEL", owner="THIRD_PARTY", affect="SADNESS",
             source="QUOTED", forbidden_strategy="EMPATHETIC_ACK"),
    PlanCase("M57", ("SHARE",), "CONGRATULATE", "PASS_EXAM", owner="SPEAKER", aspect="COMPLETED"),
    PlanCase("M58", ("STATE",), None, "LOSE", status="PARTIAL", reason="AMBIGUOUS_PARSE",
             basis="INFERRED", forbidden_strategy="CONGRATULATE"),
    PlanCase("M75", ("STATE", "STATE"), None, "FEEL", owner="SPEAKER", affect="JOY",
             time="PRESENT", forbidden_strategy="CONGRATULATE"),
    PlanCase("R3-hypothetical-achievement", ("SHARE",), None, "PASS_EXAM", owner="SPEAKER",
             aspect="COMPLETED", mode="HYPOTHETICAL", forbidden_strategy="CONGRATULATE"),
    PlanCase("R3-relevant-follow-up", ("SHARE",), "RELEVANT_FOLLOW_UP", "ATTACH",
             theme="ไฟล์งาน", owner="SPEAKER", polarity="NEGATIVE", aspect="NOT_YET"),
    PlanCase("R3-unsupported", (), "UNRESOLVED_FALLBACK", status="NO_ANALYSIS", reason="UNSUPPORTED_FORM"),
)


PLANNER_CASE_IDS = frozenset(case.id for case in CORE_CASES + SOCIAL_CASES if case.id.startswith("M")) | {
    "M70", "M71", "M72",
}


GOALS = {
    "GREET": "CONTACT", "THANK": "SOCIAL", "REQUEST_INFO": "GET_INFO", "REQUEST_ACTION": "GET_ACTION",
    "AFFIRM": "INFORM", "DENY": "INFORM", "ANSWER": "INFORM", "ACKNOWLEDGE": "SOCIAL", "STATE": "INFORM",
    "APOLOGIZE": "SOCIAL", "SHARE": "SOCIAL",
}


def make_analysis(api, case):
    """Create an independent projection of a known discourse reading."""
    issues = () if case.reason is None else (api.Issue(case.reason),)
    if not case.functions and case.reason != "AMBIGUOUS_PARSE":
        return api.Analysis("synthetic.1", "CONTENT", case.status, (), (), (), issues)

    functions = case.functions or ("ACKNOWLEDGE", "DENY")
    candidates = []
    segments = []
    stamp = None
    binding = None
    if case.target_ids:
        stamp = api.ContextStamp("a", 0, 5, "t5")
        origin = api.Origin("a", 0, 4, "t4", "USER" if case.target_kind == "OBJECT" else "PUBLISHED_ASSISTANT")
        labels = {"card_forest": "ไพ่รูปป่า", "card_sea": "ไพ่รูปทะเล"}
        targets = tuple(api.Target(item, case.target_kind, origin, label=labels.get(item)) for item in case.target_ids)
        status = "RESOLVED" if len(case.target_ids) == 1 else "AMBIGUOUS"
        binding = api.Binding(status, targets, case.reason or "CONTEXT_MATCH",
                              (api.Evidence("CONTEXT_ORIGIN", origin),))
    elif case.reason in ("MISSING_TARGET", "INCOMPATIBLE_TARGET", "TOPIC_CHANGED", "CONTEXT_EXPIRED"):
        binding = api.Binding("UNRESOLVED", (), case.reason, ())

    for index, function in enumerate(functions):
        start = index * 10 if case.functions else 0
        span = api.Span("NFC", start, start + 5)
        segment = api.Segment(f"s{start}", span, "ROOT")
        if segment not in segments:
            segments.append(segment)
        evidence = api.Evidence("LEXEME", "CURRENT", span, api.Span("RAW", start, start + 5))
        frames = ()
        affects = ()
        frame_id = None
        target = None
        if index == len(functions) - 1:
            target = binding
            if case.predicate:
                arguments = ()
                if binding is not None:
                    arguments += (api.Argument("THEME", binding),)
                if case.theme is not None:
                    arguments += (api.Argument("THEME", case.theme),)
                owner = api.Binding("UNRESOLVED", (), "MISSING_TARGET", ())
                if case.owner is not None:
                    owner = api.Binding("RESOLVED", (api.Target(case.owner.lower(), "PERSON", "CURRENT", role=case.owner),),
                                        "EXPLICIT_TARGET", (evidence,))
                    role = "EXPERIENCER" if case.predicate == "FEEL" else "ACTOR"
                    arguments += (api.Argument(role, owner),)
                requested_role = "VALUE" if case.predicate in ("COLOR", "CAPABILITY") else None
                frame_id = "main-frame"
                frame_segment = segment
                act_frame_id = frame_id
                if case.source == "QUOTED":
                    frame_segment = api.Segment("quoted", api.Span("NFC", start + 1, start + 5), "QUOTE",
                                                parent_id=segment.id, attribution=owner)
                    segments.append(frame_segment)
                    act_frame_id = "reporting"
                    frames = (api.Frame(id=act_frame_id, segment_id=segment.id, predicate="REPORT", arguments=(),
                                        mode="ASSERTED", source="DIRECT"),)
                frames += (api.Frame(id=frame_id, segment_id=frame_segment.id, predicate=case.predicate,
                                     arguments=arguments, polarity=case.polarity, mode=case.mode, aspect=case.aspect,
                                     time=case.time, source=case.source, requested_role=requested_role,
                                     negates=frame_id if case.polarity == "NEGATIVE" else None),)
                if case.affect is not None or case.basis == "INFERRED":
                    affects = (api.Affect(kind=case.affect, basis=case.basis, frame_id=frame_id,
                                          experiencer=owner, evidence=(evidence,)),)
                frame_id = act_frame_id
        act = api.DialogueAct(function, segment.id, frame_id=frame_id, target=target, goal=GOALS[function],
                              evidence=(evidence,))
        candidates.append(api.Candidate(
            id=f"c{index}", rule_id="fixture.reading",
            scope=tuple(dict.fromkeys((segment.id, *(value.segment_id for value in frames)))),
            interpretation=api.Interpretation(acts=(act,), frames=frames, affects=affects),
            evidence=(evidence,), preconditions=(), context_requirements=(),
            ambiguity=None if case.functions else "either", access="READ_CONTEXT" if case.target_ids else "NONE",
            disposition="SELECTED" if case.functions else "COMPETING",
            reason="MATCHED" if case.functions else "AMBIGUOUS_PARSE",
        ))
    selected = tuple(item.id for item in candidates) if case.functions else ()
    return api.Analysis("synthetic.1", "CONTENT", case.status, tuple(segments), tuple(candidates), selected, issues,
                        context_stamp=stamp)


class LinguisticResponsePlannerTests(unittest.TestCase):
    def check_case(self, case):
        planner = require_module(self, PLANNER)
        api = require_module(self, ANALYZER)
        analysis = make_analysis(api, case)
        answers = tuple(planner.Answer(predicate, target, "VALUE", content)
                        for predicate, target, content in case.available)
        with patch.object(api, "analyze", side_effect=AssertionError("planner must not call analyzer")) as analyze:
            result = planner.plan_response(analysis, available_answers=answers)
            analyze.assert_not_called()
        if case.strategy:
            self.assertEqual(result.strategy, case.strategy)
        if case.forbidden_strategy:
            self.assertNotEqual(result.strategy, case.forbidden_strategy)
        if case.content:
            self.assertIn(case.content, result.allowed_content)
        self.assertTrue(set(case.forbidden_content).isdisjoint(result.allowed_content))
        if case.constraints:
            self.assertLessEqual(set(case.constraints), set(result.constraints))
        if case.secondary is not None:
            self.assertEqual(tuple(act.function for act in result.secondary_acts), case.secondary)
        if case.strategy == "REFERENCE_CLARIFY" and case.target_ids:
            self.assertEqual(tuple(item.id for item in result.target.targets), case.target_ids)
        if case.reason is not None and result.strategy in ("CONTEXT_CLARIFY", "REFERENCE_CLARIFY", "UNRESOLVED_FALLBACK"):
            self.assertEqual(result.reason, case.reason)

    def test_response_strategies_for_independently_constructed_acts(self):
        for case in CORE_CASES:
            with self.subTest(case=case.id):
                self.check_case(case)

    def test_social_strategy_follows_scope_and_ownership(self):
        for case in SOCIAL_CASES:
            with self.subTest(case=case.id):
                self.check_case(case)

    def test_answer_availability_has_no_effect_on_analysis(self):
        for answers, strategy in (((), "CAPABILITY_LIMIT"),
                                  (CAPABILITY_ANSWER, "DIRECT_ANSWER")):
            with self.subTest(case="M70", strategy=strategy):
                self.check_case(PlanCase(
                    "M70", ("REQUEST_INFO",), strategy, "CAPABILITY", mode="QUESTIONED", available=answers,
                    content="คุยภาษาไทย" if answers else None,
                ))

    def variant_inputs(self, planner, api):
        analysis = make_analysis(api, PlanCase("M71", ("REQUEST_INFO",), "DIRECT_ANSWER",
                                              predicate="CAPABILITY", mode="QUESTIONED"))
        answers = (planner.Answer("CAPABILITY", None, "VALUE", "คุยภาษาไทย"),)
        variants = tuple(planner.ResponseVariant(key, "DIRECT_ANSWER", ("คุยภาษาไทย",)) for key in ("a", "b", "c"))
        invalid = planner.ResponseVariant("d", "DIRECT_ANSWER", ("ตรวจไฟล์ส่วนตัว",))
        return analysis, answers, (*variants, invalid)

    def test_variants_are_deterministic_after_semantic_filter(self):
        for recent, expected, reason in (
            ((), "a", "FIRST_ELIGIBLE"),
            (("a",), "b", "AVOID_RECENT"),
            (("b", "a", "c"), "b", "LEAST_RECENT"),
            (("b", "x", "a", "c"), "b", "AVOID_RECENT"),
        ):
            with self.subTest(case="M71", recent=recent):
                planner = require_module(self, PLANNER)
                api = require_module(self, ANALYZER)
                analysis, answers, variants = self.variant_inputs(planner, api)
                with patch.object(planner, "_variants_for", side_effect=(variants, variants[::-1], variants)):
                    results = tuple(planner.plan_response(analysis, available_answers=answers, recent_variants=recent)
                                    for _ in range(3))
                first = results[0]
                self.assertEqual(results, (first, first, first))
                self.assertEqual(first.strategy, "DIRECT_ANSWER")
                self.assertIn("คุยภาษาไทย", first.allowed_content)
                self.assertNotIn("ตรวจไฟล์ส่วนตัว", first.allowed_content)
                self.assertEqual((first.variant_id, first.variant_reason), (expected, reason))
                self.assertEqual(first.eligible_variant_ids, ("a", "b", "c"))

    def test_semantically_required_repeat_is_allowed(self):
        for explicit in (False, True):
            with self.subTest(case="M72", explicit=explicit):
                planner = require_module(self, PLANNER)
                api = require_module(self, ANALYZER)
                analysis, answers, variants = self.variant_inputs(planner, api)
                if explicit:
                    with patch.object(planner, "_variants_for", return_value=()):
                        base = planner.plan_response(analysis, available_answers=answers)
                    self.assertIsNone(base.variant_id)
                    result = planner._select_variant(base, variants, recent_variants=("a",), repeat_requested_id="a")
                    self.assertEqual(result.variant_reason, "EXACT_REPEAT_REQUEST")
                else:
                    with patch.object(planner, "_variants_for", return_value=(variants[0], variants[-1])):
                        result = planner.plan_response(analysis, available_answers=answers, recent_variants=("a",))
                    self.assertEqual(result.eligible_variant_ids, ("a",))
                self.assertEqual((result.strategy, result.variant_id), ("DIRECT_ANSWER", "a"))

    def test_invalid_analysis_is_reported_before_planning(self):
        planner = require_module(self, PLANNER)
        with self.assertRaisesRegex(ValueError, "^invalid_response_input$"):
            planner.plan_response(object())
