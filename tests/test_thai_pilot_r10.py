"""Independent R10 oracle written before the boundary and CLI implementations."""

import json
import subprocess
import sys
import unittest

from experiments.thai_pilot import Budget, analyze


# Source, scope of candidate, edit, NFC edit span, independent semantic fields.
BOUNDARIES = (
    ("ทำไรอได้", "ไรได้", "DELETE", (4, 5), "DO_ACTIVITY", "DO", None, None, True),
    ("เขากินอะไรจได้", "อะไรได้", "DELETE", (10, 11), "EAT", "EAT", "THIRD_PARTY", None, True),
    ("ทำไรอดี", "ไรดี", "DELETE", (4, 5), "DO_ACTIVITY", "DO", None, None, False),
    ("ทขนม", "ทำขนม", "INSERT", (1, 1), "DO_ACTIVITY", "COOK", None, None, False),
    ("อ่าหนนังสือ", "อ่านหนังสือ", "TRANSPOSE", (3, 5), "DO_ACTIVITY", "READ", None, "หนังสือ", False),
    ("กินนข้าว", "กินข้าว", "DELETE", (3, 4), "EAT", "EAT", None, "ข้าว", False),
    ("เขาเหงามมาก", "เหงามาก", "DELETE", (7, 8), "FEEL", "LONELINESS", "THIRD_PARTY", None, False),
)


class R10Tests(unittest.TestCase):
    def test_boundary_proposals_have_source_coordinates(self):
        for text, canonical, operation, span, *_ in BOUNDARIES:
            with self.subTest(text=text):
                view = analyze("  " + text + " ").view
                matching = [p for p in analyze(view.raw).spelling
                            if p.kind == "BOUNDARY" and p.canonical == canonical]
                self.assertTrue(matching)
                proposal = matching[0]
                self.assertEqual((proposal.edit.operation, proposal.edit.evidence.nfc_span),
                                 (operation, span))
                left, right = proposal.evidence.nfc_span
                self.assertEqual(proposal.surface, text[left:right])
                self.assertEqual(proposal.surface[:span[0] - left] + proposal.edit.after
                                 + proposal.surface[span[1] - left:], canonical)
                if left == right or span[0] == span[1]:
                    self.assertIsNone(proposal.edit.evidence.raw_span)
                else:
                    self.assertEqual(proposal.edit.evidence.raw_span, (span[0] + 2, span[1] + 2))
                    self.assertEqual(proposal.edit.evidence.mapping, "EXACT")

    def test_boundary_meaning(self):
        for text, canonical, _, _, predicate, concept, actor, obj, ability in BOUNDARIES:
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.status, "SUPPORTED")
                frame, = result.frames
                self.assertEqual((frame.predicate, frame.concept, frame.actor, frame.object, frame.ability),
                                 (predicate, concept, actor, obj, ability))
                self.assertEqual([p.canonical for p in result.spelling if p.decision == "ACCEPTED"], [canonical])
        self.assertEqual(analyze("ทำไรอดี").acts[0].function, "REQUEST_ADVICE")
        self.assertEqual(analyze("เขาเหงามมาก").frames[0].degree, "HIGH")

    def test_ability_and_owner_remain_separate(self):
        for text in ("ทำไรได้", "ทำไรอได้"):
            with self.subTest(text=text):
                result = analyze(text)
                frame, = result.frames
                self.assertEqual((frame.actor, frame.ability, frame.modality, result.acts[0].function),
                                 (None, True, "QUESTIONED", "REQUEST_INFO"))
                self.assertEqual(result.plan.strategy, "CLARIFY_CAPABILITY")
        for text, actor, predicate in (("คุณทำไรอได้", "ADDRESSEE", "CAPABILITY"),
                                       ("เขาทำไรอได้", "THIRD_PARTY", "DO_ACTIVITY")):
            with self.subTest(text=text):
                frame, = analyze(text).frames
                self.assertEqual((frame.actor, frame.predicate, frame.ability), (actor, predicate, True))

    def test_polar_and_statement_contrasts(self):
        for text, concept, actor, polarity in (
            ("เขาเหงาหรือป่าว", "LONELINESS", "THIRD_PARTY", "POSITIVE"),
            ("คุณไม่เหนื่อยรึเปล่าคะ", "TIREDNESS", "ADDRESSEE", "NEGATIVE"),
            ("พรุ่งนี้คุณอ่านข่าวรึป่าว", "READ", "ADDRESSEE", "POSITIVE"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                frame, = result.frames
                self.assertEqual((result.status, result.acts[0].function, frame.modality,
                                  frame.concept, frame.actor, frame.polarity),
                                 ("SUPPORTED", "CONFIRM", "QUESTIONED", concept, actor, polarity))
                self.assertFalse(result.spelling)
        self.assertEqual(analyze("เขาเหงา").acts[0].function, "STATE")
        self.assertFalse(analyze("เขาเหงาหรือบลาบลา").frames)

    def test_overcorrection_and_budget(self):
        unchanged = ("ทำไรได้", "อ่านข่าว", "กินข้าว", "เขาไม่ได้อ่านข่าว", "เหงาไหม",
                     "ผมชื่อทำไรอได้", "กินนข้าว ๑๒๓", "ทำไร อ ได้", "กินข้าวอู", "กินจข่าว",
                     "ทำไรไม่อได้", "ทำไรออได้", "กินจข้าว")
        for text in unchanged:
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual(result.view.raw, text)
                self.assertFalse(any(p.decision == "ACCEPTED" for p in result.spelling))
        limited = analyze("ทำไรอได้", budget=Budget(max_spelling_steps=1))
        self.assertEqual((limited.status, limited.issues, limited.frames, limited.spelling),
                         ("ABSTAIN", ("CAPACITY_LIMIT",), (), ()))

    def test_fused_degree_preserves_possible_expressive_lengthening(self):
        for term, concept in (("ท้ออ", "DISCOURAGEMENT"), ("เหงาา", "LONELINESS")):
            with self.subTest(term=term):
                result = analyze("เขา" + term + "มาก")
                frame, = result.frames
                self.assertEqual((result.status, frame.concept, frame.degree, frame.expressive),
                                 ("SUPPORTED", concept, "HIGH", True))
                self.assertFalse(result.spelling)

    def test_theme_initial_loss_and_competing_meanings(self):
        missing = analyze("กิน้าว")
        self.assertEqual((missing.status, missing.frames[0].object), ("SUPPORTED", "ข้าว"))
        boundary, = (p for p in missing.spelling if p.kind == "BOUNDARY" and p.decision == "ACCEPTED")
        self.assertEqual((boundary.canonical, boundary.edit.evidence.nfc_span, boundary.edit.after),
                         ("กินข้าว", (3, 3), "ข"))
        spaced = analyze("อ่านหนัง สือ")
        self.assertEqual((spaced.status, spaced.frames[0].object), ("SUPPORTED", "หนังสือ"))
        self.assertEqual([p.edit.operation for p in spaced.spelling if p.decision == "ACCEPTED"],
                         ["DELETE_SPACE"])
        tied = analyze("วันนี้เหงามมากและเจอกัน")
        self.assertEqual(tied.status, "AMBIGUOUS")
        self.assertEqual(tuple(f.concept for f in tied.frames), ("LONELINESS",))
        self.assertTrue(any(p.decision == "COMPETING" for p in tied.spelling))
        self.assertFalse(any(p.decision == "ACCEPTED" for p in tied.spelling))

    def test_cli_default_and_toggles(self):
        input_text = ("สวัสดี\n/help\n/debug\n/trace\n/json\nทำไรอได้\n"
                      "/debug\n/trace\n/json\nสวัสดี\n/exit\n")
        proc = subprocess.run([sys.executable, "-B", "-m", "experiments.thai_pilot"],
                              input=input_text, text=True, capture_output=True, check=True)
        self.assertEqual(proc.stderr, "")
        self.assertIn("EXPERIMENTAL", proc.stdout)
        self.assertIn("คุณ:", proc.stdout)
        self.assertEqual(proc.stdout.count("สวัสดีครับ"), 2)
        for cmd in ("/help", "/debug", "/trace", "/json", "/exit"):
            self.assertIn(cmd, proc.stdout)
        for option in ("DEBUG", "TRACE", "JSON"):
            self.assertIn(f"[{option}: ON]", proc.stdout)
            self.assertIn(f"[{option}: OFF]", proc.stdout)
        self.assertIn("U+0E2D", proc.stdout)
        self.assertIn(analyze("ทำไรอได้").plan.text, proc.stdout)
        start = proc.stdout.index('{\n  "view"')
        result, _ = json.JSONDecoder().raw_decode(proc.stdout[start:])
        self.assertEqual(result["view"]["raw"], "ทำไรอได้")
        self.assertEqual(proc.stdout.count('{\n  "view"'), 1)
