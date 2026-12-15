"""Test-first controls for semantic claims on issued HELP paths."""

from dataclasses import replace
import unittest
from unittest.mock import patch

from experiments.thai_pilot import analyze, planner
from experiments.thai_pilot.lexicon import build_lattice, paths
from experiments.thai_pilot.source_binding import AnalysisSources, CandidateOwner, admit_candidate, owner_invocation


class HelpClaimAdmissionTests(unittest.TestCase):
    def selected_reading(self, text, **options):
        result = analyze(text, **options)
        self.assertEqual(result.status, "SUPPORTED", result.issues)
        index, = result.selected_indices
        return result, result.candidates[index]

    def assert_rejected(self, result, candidate, reason="HELP_CLAIM_EVIDENCE_MISMATCH"):
        origin = result._sources.origin
        issue, validation = admit_candidate(CandidateOwner(origin, candidate))
        sources = AnalysisSources.capture(origin, (candidate,))
        selection = sources.select((candidate,))
        with patch.object(planner, "_help_reply", wraps=planner._help_reply) as realizer:
            reply = planner.plan(result.view, result.status, (candidate,), candidate.frames, candidate.acts,
                                 candidate.unknown, candidate.relations, _selection=selection)
        grant_status = reply.publication_decision.result.status if reply.publication_decision else None
        self.assertEqual((issue, validation is None, selection.owners, reply.strategy, grant_status, realizer.call_count),
                         (reason, True, (), "ABSTAIN", "REJECTED", 0))
        self.assertEqual(sources.search_rejections, (reason,))

    def test_changed_frame_claims_on_issued_paths(self):
        for case, text, changes in (
            ("recipient", "คุณช่วยเขาหน่อยได้ไหม", {"recipient_label": "SPEAKER"}),
            ("actor", "เขาช่วยฉันได้ไหม", {"actor": "ADDRESSEE"}),
            ("negation_target", "คุณช่วยผมไม่ได้", {"negates": "PREDICATE"}),
            ("requested_role", "คุณช่วยเขาได้ไหม", {"requested_role": "THEME", "requested_roles": ("THEME",)}),
            ("requested_roles_only", "คุณช่วยเขาได้ไหม", {"requested_roles": ("THEME",)}),
            ("modality", "เขาช่วยฉัน", {"modality": "QUESTIONED"}),
            ("embedded_modality", "ผมช่วยคุณได้ไหม", {"embedded_modality": "INTENDED"}),
            ("ability", "คุณช่วยฉันหน่อย", {"ability": True}),
            ("polarity", "ฉันจะไม่ช่วยคุณ", {"polarity": "POSITIVE", "negates": None}),
            ("scope", "คุณไม่ช่วยผม", {"scope": "QUOTED"}),
        ):
            with self.subTest(case=case):
                result, original = self.selected_reading(text)
                frame, = original.frames
                candidate = replace(original, frames=(replace(frame, **changes),))
                self.assertIs(candidate.lexical_path, original.lexical_path)
                self.assertIs(candidate.frames[0].evidence, frame.evidence)
                self.assert_rejected(result, candidate)

    def test_changed_act_and_removed_rule_on_issued_path(self):
        result, original = self.selected_reading("ผมช่วยคุณได้ไหม")
        act, = original.acts
        for case, candidate in (
            ("changed_act", replace(original, acts=(replace(act, function="REQUEST_ACTION"),))),
            ("removed_rule", replace(original, rules=("ACTIVITY",))),
            ("changed_act_and_rule", replace(original, acts=(replace(act, function="CONFIRM"),), rules=("ACTIVITY",))),
        ):
            with self.subTest(case=case):
                self.assertIs(candidate.lexical_path, original.lexical_path)
                self.assert_rejected(result, candidate)

    def test_rule_claim_on_issued_wh_path_without_construction(self):
        result, original = self.selected_reading("คุณช่วยผมอะไรได้")
        self.assert_rejected(result, replace(original, rules=("HELP_BENEFACTIVE",)),
                             "HELP_CLAIM_EVIDENCE_MISSING")

    def test_equivalent_reissued_edges_do_not_replace_grammar_authority(self):
        result, original = self.selected_reading("คุณช่วยผมไม่ได้")
        owner = result._sources.registered_owner(original)
        graph, _ = build_lattice(result.view, 8192, owner_invocation(owner).snapshot)
        fresh_path = next(path for path in paths(graph, len(result.view.nfc), 128) if path == original.lexical_path)
        self.assertTrue(all(fresh is not prior for fresh, prior in zip(fresh_path, original.lexical_path, strict=True)))
        frame, = original.frames
        candidate = replace(original, lexical_path=fresh_path, rules=("ACTIVITY",),
                            frames=(replace(frame, negates="PREDICATE",
                                            evidence=tuple(edge.evidence for edge in fresh_path)),))
        self.assert_rejected(result, candidate)

    def test_changed_claim_in_composed_candidate(self):
        result, original = self.selected_reading("ดีใจเพราะคุณช่วยผม")
        affect, helping = original.frames
        self.assertEqual(helping.recipient_label, "SPEAKER")
        self.assert_rejected(result, replace(original, frames=(affect, replace(helping, recipient_label="THIRD_PARTY"))))

    def test_public_positive_cases_keep_claims_and_reply(self):
        for text, actor, recipient, function, role, modality, embedded, ability, polarity, negates, reply in (
            ("คุณช่วยเขาหน่อยได้ไหม", "ADDRESSEE", "THIRD_PARTY", "REQUEST_ACTION", "THEME",
             "REQUESTED", "ABLE", True, "POSITIVE", None, "อยากให้ผมช่วยคนที่พูดถึงเรื่องอะไรครับ?"),
            ("ผมช่วยคุณได้ไหม", "SPEAKER", "ADDRESSEE", "OFFER_ACTION", None,
             "QUESTIONED", "ABLE", True, "POSITIVE", None, "ขอบคุณที่เสนอจะช่วยผมครับ"),
            ("เขาช่วยผมได้ไหม", "THIRD_PARTY", "SPEAKER", "CONFIRM", "VALUE",
             "QUESTIONED", "ABLE", True, "POSITIVE", None, "ผมยังยืนยันไม่ได้ครับว่าคนที่พูดถึงช่วยคุณได้หรือไม่"),
            ("คุณไม่ช่วยผม", "ADDRESSEE", "SPEAKER", "SHARE", None,
             "ASSERTED", None, False, "NEGATIVE", "PREDICATE", "เข้าใจครับ ที่คุณบอกคือผมไม่ช่วยคุณ"),
            ("คุณช่วยผมไม่ได้", "ADDRESSEE", "SPEAKER", "SHARE", None,
             "ABLE", None, True, "NEGATIVE", "MODAL", "เข้าใจครับ ที่คุณบอกคือผมช่วยคุณไม่ได้"),
        ):
            with self.subTest(text=text):
                result, candidate = self.selected_reading(text)
                frame, = result.frames
                act, = result.acts
                self.assertEqual((frame.actor, frame.recipient_label, frame.object, act.function,
                                  frame.requested_role, frame.requested_roles, frame.modality, frame.embedded_modality,
                                  frame.ability, frame.polarity, frame.negates, frame.scope),
                                 (actor, recipient, None, function, role, (role,) if role else (), modality, embedded,
                                  ability, polarity, negates, "DIRECT"))
                self.assertEqual(result.plan.text, reply)
                self.assertIs(result.plan.publication_decision.result.witness.frame, frame)
                duplicate = replace(candidate)
                issue, validation = admit_candidate(CandidateOwner(result._sources.origin, duplicate))
                self.assertIsNone(issue)
                self.assertIs(validation.owner.candidate, duplicate)
