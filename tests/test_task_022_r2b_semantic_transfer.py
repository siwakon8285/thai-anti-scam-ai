"""Stage 2 target oracles, separate from the observed Stage 1 baseline."""
from dataclasses import replace
from io import StringIO
from unittest import TestCase
from unittest.mock import patch

from experiments import thai_pilot as engine
from experiments.thai_pilot import experimental_context as pilot
from experiments.thai_pilot.lexicon import CapacityLimit
from experiments.thai_pilot.source_binding import CandidateOwner, admit_candidate
from tests.test_task_022_m3_everyday import EverydayConversationTests

MALL = "ผมจะไปเที่ยวห้าง"
RUN = "วิ่งมาเป็นฝูง"
NEGATIVE = "ผมไม่อยากไปเที่ยวทะเลกับเพื่อน"
REVISION = "2ec9c9f02a4f2471f4e5e607a3fc5f798f97b8db299342abaa6211d24425b234"


def submit(text, *, fail=False):
    sink = StringIO()
    turn = pilot.step(pilot.new_session("stage2"), text,
                      write=(lambda text: 0) if fail else sink.write, flush=sink.flush)
    return turn, sink.getvalue()


def selected(analysis):
    return analysis.candidates[analysis.selected_indices[0]]


class SemanticTransferTests(TestCase):
    def test_T01_safe_partial_outing(self):
        turn, delivered = submit(MALL)
        result = turn.analysis
        self.assertEqual(result.status, "PARTIAL")
        frame, = result.frames
        self.assertEqual((frame.concept, frame.actor, frame.polarity, frame.modality, frame.scope),
                         ("OUTING", "SPEAKER", "POSITIVE", "INTENDED", "DIRECT"))
        self.assertEqual(result.unknown, ((12, 16),))
        self.assertIsNone(frame.event)
        self.assertEqual(result.search_domain.snapshot_fingerprint, REVISION)
        self.assertEqual(result.search_domain.status, "COMPLETE_WITH_READING")
        self.assertEqual(result.plan.semantic_authorization.kind, "SAFE_PARTIAL_RESPONSE")
        self.assertIn("modality", result.plan.semantic_authorization.claims)
        self.assertTrue(any(edge.surface == "ห้าง" and edge.entry.status == "LEXICAL_ONLY"
                            for edge in selected(result).lexical_path))
        self.assertTrue(any(edge.surface == "ห้า" for edge in result.lexemes))
        self.assertEqual(turn.strategy, "ACKNOWLEDGE_EVENT")
        self.assertIn("จะ", delivered)
        self.assertIn("เที่ยว", delivered)
        self.assertNotIn("ห้าง", delivered)
        self.assertEqual((turn.publication, turn.memory_status), ("PUBLISHED", "NO_CHANGE"))

    def test_T01_fallback_uses_only_verified_question_span(self):
        with patch.object(engine, "safe_partial_claims", return_value=()):
            turn, message = submit(MALL)
        authorization = turn.analysis.plan.semantic_authorization
        self.assertEqual((turn.strategy, authorization.kind, authorization.question_span),
                         ("CLARIFY", "CLARIFY_ONLY", (12, 16)))
        self.assertIn("ห้าง", message)

    def test_T02_removed_unknown_is_source_gap(self):
        analysis = submit(MALL)[0].analysis
        original = selected(analysis)
        issue, checked = admit_candidate(CandidateOwner(analysis._sources.origin, replace(original, unknown=())))
        self.assertEqual((issue, checked), ("SOURCE_GAP", None))

    def test_T03_grounded_destination_is_complete(self):
        turn, _ = submit("ผมจะไปเที่ยวตลาด")
        frame, = turn.analysis.frames
        self.assertEqual((turn.analysis.status, turn.strategy), ("SUPPORTED", "WELL_WISH"))
        self.assertEqual([(a.role, a.label) for a in frame.event.attachments], [("DESTINATION", "ตลาด")])

    def test_T04_bare_boundary_has_no_authority(self):
        turn, _ = submit("ห้าง")
        self.assertEqual((turn.analysis.status, turn.analysis.frames), ("UNSUPPORTED", ()))
        self.assertEqual(turn.analysis.search_domain.status, "COMPLETE_WITHOUT_READING")

    def test_T05_graph_theme_is_preserved(self):
        turn, _ = submit("ผมชอบหมา")
        self.assertEqual((turn.analysis.status, turn.strategy), ("SUPPORTED", "ACKNOWLEDGE_ENTITY"))
        self.assertEqual({proof.anchor.role for proof in turn.analysis.graph_inferences}, {"THEME"})

    def test_T06_search_order_does_not_change_claims(self):
        original, message = submit(MALL)
        build = engine.incorporate_boundaries
        def reversed_overlay(graph, evidence):
            return {start: tuple(reversed(edges)) for start, edges in build(graph, evidence).items()}
        with patch.object(engine, "incorporate_boundaries", side_effect=reversed_overlay):
            reversed_turn, reversed_message = submit(MALL)
        self.assertEqual(reversed_message, message)
        self.assertEqual(reversed_turn.analysis.frames, original.analysis.frames)
        self.assertEqual(reversed_turn.analysis.plan.semantic_authorization.claims,
                         original.analysis.plan.semantic_authorization.claims)
        self.assertEqual(reversed_turn.analysis.search_domain.status, "COMPLETE_WITH_READING")

    def test_T07_foreign_boundary_edge_is_rejected(self):
        analysis = submit(MALL)[0].analysis
        other = submit(MALL)[0].analysis
        candidate = selected(analysis)
        foreign = selected(other).lexical_path[-1]
        changed = replace(candidate, lexical_path=(*candidate.lexical_path[:-1], foreign))
        issue, checked = admit_candidate(CandidateOwner(analysis._sources.origin, changed))
        self.assertEqual((issue, checked), ("FOREIGN_LEXICAL_PATH", None))

    def test_T08_cutoff_preserves_admission_without_grant(self):
        enumerate_paths = engine.paths
        for retain_reading in (False, True):
            def capped(graph, end, maximum):
                stream = enumerate_paths(graph, end, maximum)
                if any(edge.entry.source_review == "BOUNDARY_ONLY" for edges in graph.values() for edge in edges):
                    if retain_reading:
                        yield next(path for path in stream if path[-1].surface == "ห้าง"
                                   and path[2].entry.kind == "MOTION")
                    raise CapacityLimit
                yield from stream
            with self.subTest(retain_reading=retain_reading), patch.object(engine, "paths", side_effect=capped):
                analysis = submit(MALL)[0].analysis
                domain = analysis.search_domain
                self.assertEqual(domain.status, "INCOMPLETE_BUDGET_EXHAUSTED")
                self.assertEqual(domain.admitted_owners, int(retain_reading))
                self.assertEqual(analysis.selected_indices, ())
                self.assertEqual(analysis.plan.semantic_authorization.kind, "NO_SEMANTIC_GRANT")
                self.assertEqual(analysis.plan.strategy, "ABSTAIN")

    def test_T09_negation_scope_contrast(self):
        for text, target in ((NEGATIVE, "MODAL"), ("ผมอยากไม่ไปเที่ยวทะเลกับเพื่อน", "PREDICATE")):
            with self.subTest(target=target):
                turn, _ = submit(text)
                frame, = turn.analysis.frames
                self.assertEqual((frame.polarity, frame.negates, turn.strategy),
                                 ("NEGATIVE", target, "ACKNOWLEDGE_SCOPED"))

    def test_T10_run_partial_has_no_actor_or_attachment(self):
        turn, delivered = submit(RUN)
        analysis = turn.analysis
        record, = [item for item in analysis._sources.diagnostic_registrations
                   if item.owner.candidate.unknown == ((4, 13),)]
        frame, = record.owner.candidate.frames
        self.assertEqual((frame.concept, frame.actor, frame.requested_roles, frame.event),
                         ("RUN", None, (), None))
        self.assertEqual(analysis.search_domain.status, "COMPLETE_WITH_READING")
        self.assertEqual(analysis.plan.semantic_authorization.kind, "NO_SEMANTIC_GRANT")
        self.assertEqual(turn.strategy, "ABSTAIN")
        self.assertNotIn("ใคร", delivered)
        self.assertNotIn("ฝูง", delivered)

    def test_T11_failed_delivery_does_not_acquire_authority(self):
        turn, delivered = submit(MALL, fail=True)
        self.assertEqual(turn.analysis.plan.semantic_authorization.kind, "SAFE_PARTIAL_RESPONSE")
        self.assertEqual((turn.publication, turn.memory_status, delivered),
                         ("PUBLICATION_UNCONFIRMED", "NO_CHANGE", ""))

    def test_T12_missing_required_claim_cannot_authorize_reply(self):
        analysis = submit(MALL)[0].analysis
        candidate = selected(analysis)
        frame = replace(candidate.frames[0], actor=None)
        self.assertEqual(engine.safe_partial_claims(replace(candidate, frames=(frame,)), analysis.lexemes), ())

    def test_T13_N_forged_scope_is_rejected(self):
        analysis = submit(NEGATIVE)[0].analysis
        candidate = selected(analysis)
        forged = replace(candidate.frames[0], negates="PREDICATE")
        issue, checked = admit_candidate(CandidateOwner(analysis._sources.origin,
                                                        replace(candidate, frames=(forged,))))
        self.assertEqual((issue, checked), ("EVERYDAY_CLAIM_EVIDENCE_MISMATCH", None))

    def test_T13_A_genuine_competing_location_owners(self):
        EverydayConversationTests.test_competing_place_senses_keep_distinct_frames(self)
