"""Independent semantic and pragmatic oracle for the R11 Pilot."""

import unittest

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.interactive import _debug


# Input, predicate, concept, actor, object, act.
COMPOSITION = (
    ("คุณชื่ออะไร", "IDENTITY", "NAME", "ADDRESSEE", None, "REQUEST_INFO"),
    ("คุณชื่อไรครับ", "IDENTITY", "NAME", "ADDRESSEE", None, "REQUEST_INFO"),
    ("เขาชื่ออะไร", "IDENTITY", "NAME", "THIRD_PARTY", None, "REQUEST_INFO"),
    ("ฉันเป็นครู", "ATTRIBUTE", "ROLE", "SPEAKER", "ครู", "STATE"),
    ("หนังสือดี", "ATTRIBUTE", "QUALITY", None, "หนังสือ", "STATE"),
    ("คุณมีหนังสือไหม", "POSSESS", "HAVE", "ADDRESSEE", "หนังสือ", "CONFIRM"),
    ("เขาไม่มีน้ำ", "POSSESS", "HAVE", "THIRD_PARTY", "น้ำ", "STATE"),
    ("ฉันได้จดหมาย", "ACQUIRE", "RECEIVE", "SPEAKER", "จดหมาย", "SHARE"),
    ("ฉันชอบชา", "PREFER", "PREFERENCE", "SPEAKER", "ชา", "STATE"),
    ("เขาชอบอ่านข่าว", "PREFER", "READ", "THIRD_PARTY", "ข่าว", "STATE"),
    ("ฉันอยากกาแฟ", "DESIRE", "WANT", "SPEAKER", "กาแฟ", "STATE"),
    ("ฉันไปบ้าน", "MOVE", "DESTINATION", "SPEAKER", "บ้าน", "SHARE"),
    ("เขามาจากสถานี", "MOVE", "ORIGIN", "THIRD_PARTY", "สถานี", "SHARE"),
    ("ขอชาหน่อย", "REQUEST", "REQUEST_OBJECT", None, "ชา", "REQUEST_ACTION"),
    ("ขออ่านข่าวได้ไหม", "PERMISSION", "READ", None, "ข่าว", "REQUEST_PERMISSION"),
    ("คุณเขียนจดหมายเป็นไหม", "SKILL", "WRITE", "ADDRESSEE", "จดหมาย", "CONFIRM"),
    ("เขาดื่มน้ำแล้ว", "DO_ACTIVITY", "DRINK", "THIRD_PARTY", "น้ำ", "SHARE"),
)


class R11Tests(unittest.TestCase):
    def test_lexical_polysemy_and_segmentation(self):
        examples = (
            ("ฉันได้จดหมาย", "ได้", "ACQUIRE", "ABILITY"),
            ("คุณทำอะไรได้", "ได้", "ABILITY", "ACQUIRE"),
            ("ฉันไปบ้าน", "ไป", "MOVE", "MOTION"),
            ("ฉันไปเรียนมา", "มา", "ASPECT", "MOVE"),
            ("หนังสือดี", "ดี", "QUALITY", "ADVICE"),
            ("ทำไรดี", "ไร", "WH", "NOUN"),
            ("ฉันอ่านข่าวแล้ว", "แล้ว", "ASPECT", "LINK"),
            ("ฉันเป็นครู", "เป็น", "COPULA", "SKILL"),
            ("ฉันอยากกาแฟ", "อยาก", "DESIRE", "MODAL"),
        )
        for text, surface, selected, alternative in examples:
            with self.subTest(text=text):
                result = analyze(text)
                self.assertIn(alternative, {e.entry.kind for e in result.lexemes if e.surface == surface})
                index, = result.selected_indices
                path = result.candidates[index].lexical_path
                self.assertEqual([e.entry.kind for e in path if e.surface == surface], [selected])
        path = analyze("คุณชื่อไร").candidates[0].lexical_path
        self.assertEqual([(e.surface, e.start, e.end) for e in path],
                         [("คุณ", 0, 3), ("ชื่อ", 3, 7), ("ไร", 7, 9)])
        self.assertTrue(next(e for e in path if e.surface == "ชื่อ").entry.arguments)

    def test_typed_semantic_composition(self):
        for text, predicate, concept, actor, obj, function in COMPOSITION:
            with self.subTest(text=text):
                a = analyze(text)
                self.assertEqual(a.status, "SUPPORTED")
                frame, = a.frames
                self.assertEqual((frame.predicate, frame.concept, frame.actor, frame.object),
                                 (predicate, concept, actor, obj))
                self.assertEqual([act.function for act in a.acts], [function])
                self.assertFalse(a.spelling)
        self.assertEqual(analyze("เขาไม่มีน้ำ").frames[0].negates, "PREDICATE")
        self.assertEqual(analyze("เขาชอบอ่านข่าว").frames[0].modality, "PREFERRED")
        choice = analyze("เอาชาหรือกาแฟ")
        self.assertEqual(([f.object for f in choice.frames], [f.scope for f in choice.frames],
                          choice.acts[0].function, choice.frames[0].requested_role, choice.relations[0].kind),
                         (["ชา", "กาแฟ"], ["ALTERNATIVE", "ALTERNATIVE"], "OFFER_CHOICE", "VALUE", "ALTERNATIVE"))
        self.assertEqual(analyze("ขออ่านข่าวได้ไหม").frames[0].modality, "QUESTIONED")

    def test_pragmatic_contrasts(self):
        cases = (
            ("คุณทำไร", "REQUEST_INFO", "ANSWER_ACTIVITY"),
            ("ทำไรอยู่", "REQUEST_INFO", "CLARIFY_ACTOR"),
            ("ทำไรได้", "REQUEST_INFO", "CLARIFY_CAPABILITY"),
            ("ทำไรดี", "REQUEST_ADVICE", "SUGGEST"),
            ("พรุ่งนี้ทำไร", "REQUEST_INFO", "CLARIFY_ACTOR"),
            ("ไปทำไรมา", "REQUEST_INFO", "CLARIFY_ACTOR"),
            ("กินไร", "REQUEST_INFO", "CLARIFY"),
            ("กินไรดี", "REQUEST_ADVICE", "SUGGEST"),
            ("โอเคปะ", "CONFIRM", "CLARIFY"),
        )
        for text, act, strategy in cases:
            with self.subTest(text=text):
                result = analyze(text)
                self.assertEqual((result.acts[0].function, result.plan.strategy), (act, strategy))
        for text in ("เจอกัน", "พอละ"):
            self.assertEqual(analyze(text).status, "AMBIGUOUS")

    def test_response_grounding(self):
        for text, strategy, word in (
            ("คุณทำไร", "ANSWER_ACTIVITY", "ตอบ"),
            ("คุณพรุ่งนี้ทำไร", "ACTIVITY_LIMIT", "พรุ่งนี้"),
            ("เขาอ่านอะไร", "ACTIVITY_LIMIT", "คนที่พูดถึง"),
            ("ฉันเขียนอะไร", "ACTIVITY_LIMIT", "ข้อมูล"),
            ("คุณชื่ออะไร", "ANSWER_IDENTITY", "thai-anti-scam-ai"),
            ("เขาชื่ออะไร", "IDENTITY_LIMIT", "ชื่อ"),
            ("ขออ่านข่าวได้ไหม", "PERMISSION_LIMIT", "อนุญาต"),
            ("คุณมีหนังสือไหม", "POSSESSION_LIMIT", "หนังสือ"),
            ("คุณเขียนจดหมายเป็นไหม", "SKILL_LIMIT", "จดหมาย"),
        ):
            with self.subTest(text=text):
                a = analyze(text)
                self.assertEqual(a.plan.strategy, strategy)
                self.assertIn(word, a.plan.text)
                self.assertNotIn("ของใคร", a.plan.text)
                self.assertTrue(a.plan.basis)

    def test_scope_continuative_and_ambiguity(self):
        self.assertEqual(analyze("วันนี้ยังเบื่อ").frames[0].aspect, "ONGOING")
        self.assertEqual(analyze("เขายังอ่านข่าว").frames[0].aspect, "ONGOING")
        neg = analyze("ฉันยังไม่ได้อ่าน").frames[0]
        self.assertEqual((neg.aspect, neg.polarity), ("NOT_YET", "NEGATIVE"))
        nominal = analyze("ฉันยังไม่มีน้ำ").frames[0]
        self.assertEqual((nominal.aspect, nominal.polarity, nominal.object), ("NOT_YET", "NEGATIVE", "น้ำ"))
        a = analyze("อ่านข่าวได้ไหม")
        self.assertEqual(a.status, "AMBIGUOUS")
        self.assertEqual({c.frames[0].predicate for c in a.candidates}, {"SKILL", "PERMISSION"})
        self.assertTrue(all(c.lexical_path for c in a.candidates))
        self.assertIn("อนุญาต", a.plan.text)

    def test_planner_preserves_desire_and_modal_scope(self):
        positive = analyze("ฉันอยากดื่มกาแฟ")
        self.assertEqual((positive.frames[0].modality, positive.plan.strategy),
                         ("DESIRED", "ACKNOWLEDGE_DESIRE"))
        self.assertIn("อยากดื่มกาแฟ", positive.plan.text)
        negative = analyze("ฉันไม่อยากดื่มชา")
        self.assertEqual((negative.frames[0].negates, negative.plan.strategy),
                         ("MODAL", "ACKNOWLEDGE_DESIRE"))
        self.assertIn("ไม่อยากดื่มชา", negative.plan.text)
        obligation = analyze("เขาต้องเขียนจดหมาย")
        self.assertIn("ต้องเขียนจดหมาย", obligation.plan.text)
        self.assertIn("modality", obligation.plan.basis)

    def test_grounded_activity_across_aspect_and_concept(self):
        for text, phrase, field in (
            ("เขาเขียนบทความอยู่", "กำลังเขียนบทความอยู่", "aspect"),
            ("คุณดื่มอะไรอยู่", "ไม่ได้ดื่ม", "concept"),
        ):
            with self.subTest(text=text):
                result = analyze(text)
                self.assertIn(phrase, result.plan.text)
                self.assertIn(field, result.plan.basis)

    def test_grounded_question_with_another_clause(self):
        reading = analyze("ฉันเหนื่อยและคุณมีหนังสือไหม")
        self.assertEqual(([act.function for act in reading.acts], reading.plan.strategy),
                         (["STATE", "CONFIRM"], "ACKNOWLEDGE_AND_RESPOND"))
        self.assertIn("หนังสือ", reading.plan.text)
        self.assertNotIn("เรื่องไหน", reading.plan.text)
        choice = analyze("ฉันเหนื่อยและเอาชาหรือกาแฟ")
        self.assertIn("ชากับกาแฟ", choice.plan.text)
        self.assertNotIn("None", choice.plan.text)
        self.assertEqual(analyze("คุณเป็นโปรแกรมไหม").plan.strategy, "ANSWER_ROLE")

    def test_spelling_controls_and_limits(self):
        for text in ("ผมชื่อมากกก ๑๒๓", "ฉันชื่อสวสดี", "คุณชื่อเมฆ", "คุณมีหนังสือ ๓ เล่ม",
                     "กินข่าว", "วันนี้เหงื่อ", "ทำไรไม่อได้", "ฉันเป็นหนังสือ", "ฉันชอบไม่"):
            with self.subTest(text=text):
                a = analyze(text)
                self.assertFalse(a.status == "SUPPORTED" or any(p.decision == "ACCEPTED" for p in a.spelling))
        typo = analyze("ทำไรอได้")
        self.assertEqual(typo.spelling[0].edit.evidence.raw_span, (4, 5))
        self.assertEqual(typo.spelling[0].kind, "BOUNDARY")
        self.assertEqual(analyze("สวสดี").acts[0].function, "GREET")
        a = analyze("ไรฝุ่น" * 10, budget=Budget(max_paths=4))
        self.assertEqual((a.status, a.frames), ("ABSTAIN", ()))

    def test_debug_surfaces_and_basis(self):
        output = _debug(analyze("คุณทำไร"))
        for feature in ("ไร", "NOUN/MITE", "WH/THEME", "ACTIVITY", "ANSWER_ACTIVITY", "actor"):
            self.assertIn(feature, output)
        self.assertIn("ซุ้บแซ่ก", _debug(analyze("วันนี้เหนื่อยซุ้บแซ่ก")))
