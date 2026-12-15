"""Opt-in semantic oracles for TASK-023C. Invoke explicitly with unittest."""

from dataclasses import replace
from datetime import date
from importlib import import_module
import unittest

from .task_023b_fixture import EXTRA, OPENING, original_cases, payment


TODAY = date(2026, 6, 15)
LANGUAGES = ("th", "en")
OPENINGS = {"th": OPENING, "en": "How much did I spend on meals today?"}

# Expected changes and invariants are independent of the implementation.
CONTRASTS = (
    ("T01", "ฉันเสียค่าเดินทาง ๑๒๐.๐๕ บาทเมื่อวาน", "I spent THB 120.05 on transport yesterday.",
     "RESOLVED", payment(amount="12005", category="TRANSPORT")),
    ("T02", "ฉันจ่ายค่าอาหารกลางวัน 120.50 บาทวันที่ 14 มิถุนายน 2026",
     "On June 14, 2026 I paid 120.50 baht for lunch.", "RESOLVED", payment()),
    ("T03", "เมื่อวานฉันจ่ายค่าอาหารกลางวัน ไม่ใช่ 120.50 บาท",
     "I paid for lunch yesterday, but not 120.50 baht.", "PARTIAL",
     payment(amount=None, currency=None, negation_scope="amount", excluded_amount="12050",
             excluded_currency="THB", unresolved="AMOUNT_DENIED")),
    ("T04", "B ได้รับเงินจาก A 50 บาทเป็นค่าอาหาร", "B received 50 baht from A for a meal.",
     "RESOLVED", dict(roles={"owner": None, "payer": "A", "payee": "B"}, amount="5000",
                      currency="THB", transaction_type=None, category="MEALS")),
    ("T05", "ฉันจ่ายค่าเดินทาง 50.", "I spent 50 on transport.", "PARTIAL",
     dict(amount=None, currency=None, number_cue="50", unresolved="MISSING_CURRENCY")),
    ("T06", "ฉันจ่ายค่าอาหาร 50.123 บาท", "I paid 50.123 baht for a meal.", "PARTIAL",
     dict(amount=None, currency=None, unresolved="INVALID_AMOUNT")),
    ("T07", "ฉันจ่ายค่าอาหารให้", "I paid for a meal to", "PARTIAL",
     dict(amount=None, roles={"owner": "SPEAKER", "payer": "SPEAKER"}, unresolved="MISSING_ROLE")),
)

STATUSES = {"P10": "PARTIAL", "P11": "AMBIGUOUS", "P12": "PARTIAL", "P15": "UNSUPPORTED"}
ABSTENTION = {"P03", "P10", "P11", "P12", "P13", "P14", "P15", "C02", "T03", "T05", "T06", "T07"}


def api():
    return import_module("experiments.task_023c.analyzer")


def no_op():
    pass


def bad_flush():
    raise OSError("controlled sink failure")


def text_for(case, lang):
    return case.thai if lang == "th" else case.english


def prepare_context(engine, case, lang, variant=None, seed=None):
    context = engine.Snapshot(lang, TODAY)
    if case.id == "P08":
        opening = engine.analyze(text_for(seed or original_cases()[0], lang), context)
        context = engine.seed_record(context, opening, "E1", 1)
    elif case.id in {"P09", "P10"}:
        opening = engine.analyze(OPENINGS[lang], context)
        context = engine.publish_question(context, opening, write=len,
                                          flush=bad_flush if variant == "failed_flush" else no_op)
        if case.id == "P10" and variant != "failed_flush":
            context = engine.reset(context)
    return context


def invoke(engine, case, lang, variant=None):
    return engine.analyze(text_for(case, lang), prepare_context(engine, case, lang, variant))


def observe(engine, result):
    fields = result.meaning.projection()
    fields["state_unchanged"] = result.write_authorized is False
    fields["evidence"] = engine.verify_evidence(result)
    return fields


class ComparativeTests(unittest.TestCase):
    def assert_oracle(self, engine, result, gold, status):
        actual = observe(engine, result)
        self.assertEqual(result.meaning.status, status)
        self.assertEqual({field: actual[field] for field in gold}, gold)
        self.assertTrue(actual["evidence"])
        self.assertFalse(result.write_authorized)

    def test_thai_original_contract(self):
        engine = api()
        for case in original_cases():
            with self.subTest(case=case.id):
                self.assert_oracle(engine, invoke(engine, case, "th"), case.checks,
                                   STATUSES.get(case.id, "RESOLVED"))

    def test_english_original_contract(self):
        engine = api()
        for case in original_cases():
            with self.subTest(case=case.id):
                self.assert_oracle(engine, invoke(engine, case, "en"), case.checks,
                                   STATUSES.get(case.id, "RESOLVED"))

    def test_language_equivalence(self):
        engine = api()
        for case in original_cases():
            with self.subTest(case=case.id):
                th, en = (invoke(engine, case, lang).meaning.projection() for lang in LANGUAGES)
                self.assertEqual(th, en)

    def test_existing_and_new_contrasts(self):
        engine = api()
        for lang in LANGUAGES:
            for case in EXTRA:
                with self.subTest(lang=lang, case=case.id):
                    self.assert_oracle(engine, invoke(engine, case, lang), case.checks,
                                       "RESOLVED" if case.id == "C01" else "AMBIGUOUS")
            for case_id, th, en, status, gold in CONTRASTS:
                with self.subTest(lang=lang, case=case_id):
                    self.assert_oracle(engine, engine.analyze(th if lang == "th" else en,
                                                             engine.Snapshot(lang, TODAY)), gold, status)

    def test_context_receipts_and_session_isolation(self):
        engine = api()
        case = original_cases()[9]
        for lang in LANGUAGES:
            with self.subTest(lang=lang):
                self.assert_oracle(engine, invoke(engine, case, lang, "failed_flush"), case.checks, "PARTIAL")
                home, foreign = (engine.Snapshot(lang, TODAY) for _ in range(2))
                opening = engine.analyze(OPENINGS[lang], home)
                with self.assertRaises(ValueError):
                    engine.publish_question(foreign, opening, write=len, flush=no_op)
                with self.assertRaises(ValueError):
                    engine.publish_question(engine.reset(home), opening, write=len, flush=no_op)
                self.assertIsNone(engine.analyze(text_for(case, lang), foreign).meaning.reference)

    def test_correction_uses_unique_matching_evidence_and_never_commits(self):
        engine = api()
        original, correction = (original_cases()[index] for index in (0, 7))
        for lang in LANGUAGES:
            with self.subTest(lang=lang):
                home, foreign = (engine.Snapshot(lang, TODAY) for _ in range(2))
                opening = engine.analyze(text_for(original, lang), home)
                with self.assertRaises(ValueError):
                    engine.seed_record(foreign, opening, "E1", 1)
                one = engine.seed_record(home, opening, "E1", 1)
                update = engine.analyze(text_for(correction, lang), one)
                self.assertEqual(update.meaning.record_ref, ("E1", 1))
                self.assertFalse(update.write_authorized)
                self.assertEqual(one.records[0].result.meaning.amount, "12050")
                newer = engine.seed_record(one, engine.analyze(text_for(original, lang), one), "E1", 2)
                self.assertEqual(engine.analyze(text_for(correction, lang), newer).meaning.record_ref, ("E1", 2))
                with self.assertRaises(ValueError):
                    engine.seed_record(newer, opening, "E1", 1)
                two = engine.seed_record(one, engine.analyze(text_for(original, lang), one), "E2", 1)
                ambiguous = engine.analyze(text_for(correction, lang), two)
                self.assertEqual(ambiguous.meaning.unresolved, "AMBIGUOUS_RECORD")
                self.assertIsNone(ambiguous.meaning.operation)
        english = engine.Snapshot("en", TODAY)
        income = engine.analyze("I received 120.50 baht for lunch yesterday.", english)
        english = engine.seed_record(english, income, "I1", 1)
        mismatched = engine.analyze(correction.english, english)
        self.assertIsNone(mismatched.meaning.operation)
        self.assertEqual(mismatched.meaning.unresolved, "UNKNOWN_RECORD")

    def test_provenance_and_incomplete_search(self):
        engine = api()
        case = original_cases()[0]
        for lang in LANGUAGES:
            with self.subTest(lang=lang):
                context = engine.Snapshot(lang, TODAY)
                first = engine.analyze("  " + text_for(case, lang) + "  ", context)
                second = engine.analyze(text_for(case, lang), context)
                self.assertTrue(engine.verify_evidence(first))
                amount = next(item for item in first.evidence if item.field == "amount")
                self.assertEqual(first.source.view.raw[slice(*amount.raw_span)], "120.50")
                self.assertFalse(engine.verify_evidence(replace(first, evidence=second.evidence)))
                self.assertFalse(engine.verify_evidence(replace(first, evidence=())))
                self.assertFalse(engine.verify_evidence(replace(first, meaning=replace(first.meaning, amount="999"))))
                cutoff = engine.analyze(text_for(case, lang), context, token_limit=2)
                self.assertEqual(cutoff.meaning.status, "INCOMPLETE")
                self.assertIsNone(cutoff.meaning.amount)
                self.assertTrue(cutoff.evidence)
                self.assertEqual(engine.plan(cutoff), "ABSTAIN")

    def test_planner_abstains_or_clarifies_when_required(self):
        engine = api()
        for lang in LANGUAGES:
            for case in (*original_cases(), *EXTRA):
                if case.id in ABSTENTION:
                    with self.subTest(lang=lang, case=case.id):
                        result = invoke(engine, case, lang)
                        self.assertIn(engine.plan(result), {"CLARIFY", "ABSTAIN", "NON_ASSERTION"})
            for case_id, th, en, _, _ in CONTRASTS:
                if case_id in ABSTENTION:
                    with self.subTest(lang=lang, case=case_id):
                        result = engine.analyze(th if lang == "th" else en, engine.Snapshot(lang, TODAY))
                        self.assertEqual(engine.plan(result), "CLARIFY")

    def test_unlicensed_role_and_conflicting_question_abstain(self):
        engine = api()
        for lang, text in (("en", "A paid 50 baht for a meal B."),
                           ("th", "เท่าไรฉันจ่ายค่าอาหารใช่ไหม")):
            with self.subTest(lang=lang):
                result = engine.analyze(text, engine.Snapshot(lang, TODAY))
                self.assertEqual(engine.plan(result), "ABSTAIN")
                self.assertFalse(result.meaning.roles)

    def test_source_coordinates_keep_unknown_non_bmp_and_partial_write_isolation(self):
        engine = api()
        for lang in LANGUAGES:
            with self.subTest(lang=lang):
                context = engine.Snapshot(lang, TODAY)
                unknown = engine.analyze("  🧭 cafe\u0301  ", context)
                self.assertEqual(engine.plan(unknown), "ABSTAIN")
                self.assertTrue(engine.verify_evidence(unknown))
                self.assertTrue(any(unknown.source.view.raw[slice(*item.raw_span)] == "🧭"
                                    for item in unknown.evidence))
                self.assertTrue(any(unknown.source.view.raw[slice(*item.raw_span)] == "e\u0301"
                                    for item in unknown.evidence))
                opening = engine.analyze(OPENINGS[lang], context)
                after = engine.publish_question(context, opening, write=lambda text: len(text) - 1, flush=no_op)
                self.assertIsNone(after.pending)

