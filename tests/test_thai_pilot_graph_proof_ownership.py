"""Test-first oracles for graph proofs emitted by the native Pilot pipeline."""

from contextlib import contextmanager
from dataclasses import replace
from io import StringIO
import sys
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot import noun_inference, realization
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.knowledge import snapshot_authority
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import CapacityLimit, edge_is_issued
from experiments.thai_pilot.noun_graph import NounSearch
from experiments.thai_pilot.source_binding import SearchEvidence, owner_invocation

from .test_thai_pilot_r30_graph import supplement


AMBIGUOUS = "เขาดื่มน้ำอัดลม"
COUNTED = "เขาได้แมวมาสองตัว"
DRINK_SENSES = ("pwn:3.0:07927512-n", "pwn:3.0:07936548-n")


class GraphFixtureError(Exception):
    """The public source for a controlled ownership contrast is unavailable."""


def analyze(snapshot, text=AMBIGUOUS, *, profile="C"):
    return pilot.analyze(text, knowledge=snapshot, graph_profile=profile, external_vocabulary=False,
                         conversation_foundation=profile == "E")


def donor_proofs(result):
    proofs = {proof.synset: proof for candidate in result.candidates for proof in candidate.graph_inferences}
    if result.status != "AMBIGUOUS" or set(proofs) != set(DRINK_SENSES):
        raise GraphFixtureError("Both native graph readings are required before introducing a foreign proof")
    return proofs


@contextmanager
def watch_intake(offer=None):
    """Observe native registration, optionally adding a controlled Grammar proposal."""
    parse, register = pilot.parse, pilot._registered_reading
    decisions = []

    def parse_proposals(*args, **kwargs):
        return tuple(item for proposal in parse(*args, **kwargs) for item in offer(proposal))

    def registered(origin, candidate, path, rejections):
        owner = register(origin, candidate, path, rejections)
        if candidate.graph_inferences:
            decisions.append((candidate, path, owner))
        return owner

    with (patch.object(pilot, "parse", new=parse if offer is None else parse_proposals),
          patch.object(pilot, "_registered_reading", new=registered)):
        yield decisions


@contextmanager
def watch_realizer():
    """Count calls through Planner's realization imports without replacing their results."""
    calls = []
    previous = sys.getprofile()

    def profile(frame, event, argument):
        if event == "call" and frame.f_globals is vars(realization):
            calls.append(frame.f_code.co_name)
        if previous is not None:
            previous(frame, event, argument)

    sys.setprofile(profile)
    try:
        yield calls
    finally:
        sys.setprofile(previous)


def foreign_only(donor):
    def offer(candidate):
        return (replace(candidate, graph_inferences=(donor,)) if candidate.graph_inferences else candidate,)
    return offer


class GraphProofOwnershipTests(TestCase):
    def setUp(self):
        self.snapshot = foundation_knowledge()

    def assert_owned_ambiguity(self, result, snapshot):
        self.assertEqual((result.status, result.sufficiency.search, result.plan.strategy),
                         ("AMBIGUOUS", "COMPLETE", "CLARIFY_GRAPH_SENSE"))
        self.assertEqual(result.frames, ())
        self.assertEqual(len(result.selected_indices), 2)
        synsets = set()
        for index in result.selected_indices:
            candidate = result.candidates[index]
            owner = result._sources.registered_owner(candidate)
            self.assertIs(owner.candidate, candidate)
            self.assertIs(owner.origin.view, result.view)
            self.assertIs(owner_invocation(owner).snapshot, snapshot)
            proof, = candidate.graph_inferences
            edge, = (edge for edge in candidate.lexical_path if edge.inference is proof)
            self.assertIs(proof.evidence, edge.evidence)
            self.assertTrue(edge_is_issued(edge, result.view, snapshot))
            synsets.add(proof.synset)
        self.assertEqual(synsets, set(DRINK_SENSES))

    def assert_rejected_extra_offer(self, snapshot, donor, target, *, foreign_first):
        offered = []

        def offer(candidate):
            if not any(proof.synset == target for proof in candidate.graph_inferences):
                return (candidate,)
            bad = replace(candidate, graph_inferences=(donor,))
            offered.append(bad)
            return (bad, candidate) if foreign_first else (candidate, bad)

        with watch_intake(offer) as attempts, watch_realizer() as calls:
            result = analyze(snapshot)
        if len(offered) != 1:
            raise GraphFixtureError("The current Grammar must offer one proposal for the target graph path")
        bad = offered[0]
        trial = next(((path, owner) for candidate, path, owner in attempts if candidate is bad), None)
        if trial is not None:
            path, owner = trial
            edge, = (edge for edge in path if edge.inference is not None)
            self.assertIsNot(edge.inference, donor)
            self.assertIsNot(edge.evidence, donor.evidence)
            self.assertEqual(edge.evidence, donor.evidence)
            if target == donor.synset:
                self.assertEqual(edge.inference, donor)
            self.assertTrue(owner is None, "Foreign graph proof was admitted on a current lexical path")
        self.assert_owned_ambiguity(result, snapshot)
        self.assertEqual(calls, [])

    def test_public_owned_proofs_preserve_both_graph_alternatives(self):
        with watch_realizer() as calls:
            result = analyze(self.snapshot)
        self.assert_owned_ambiguity(result, self.snapshot)
        self.assertEqual(calls, [])

    def test_counted_merge_preserves_real_proofs_from_original_readings(self):
        with watch_intake() as attempts:
            result = analyze(self.snapshot, COUNTED, profile="E")
        self.assertEqual((result.status, result.plan.strategy), ("SUPPORTED", "ACKNOWLEDGE_QUANTITY"))
        self.assertGreaterEqual(len(result.graph_inferences), 2)
        for proof in result.graph_inferences:
            self.assertTrue(any(owner is not None and
                                any(edge.inference is proof and edge.evidence is proof.evidence for edge in path)
                                and owner.origin.view is result.view
                                for _, path, owner in attempts))

    def test_same_value_foreign_analysis_proof_is_rejected_in_both_offer_orders(self):
        donor = donor_proofs(analyze(self.snapshot))[DRINK_SENSES[0]]
        for first in (False, True):
            with self.subTest(foreign_first=first):
                self.assert_rejected_extra_offer(self.snapshot, donor, donor.synset, foreign_first=first)

    def test_foreign_synset_cannot_change_a_complete_ambiguity_or_publish_alone(self):
        donor = donor_proofs(analyze(self.snapshot))[DRINK_SENSES[0]]
        with self.subTest(valid_alternatives_present=True):
            self.assert_rejected_extra_offer(self.snapshot, donor, DRINK_SENSES[1], foreign_first=True)
        with self.subTest(valid_alternatives_present=False):
            with watch_intake(foreign_only(donor)) as attempts, watch_realizer() as calls:
                result = analyze(self.snapshot)
            admitted = sum(owner is not None for _, _, owner in attempts)
            self.assertEqual((admitted, result.selected_indices, len(result.frames), len(calls)), (0, (), 0, 0))
            self.assertIn(result.plan.strategy, {"ABSTAIN", "UNSUPPORTED"})

    def test_exact_outer_graph_proof_cannot_launder_foreign_nested_evidence(self):
        donor = donor_proofs(analyze(self.snapshot))[DRINK_SENSES[0]]
        lexeme = noun_inference.Lexeme
        built = []

        def graph_edge(surface, entry, evidence, *, inference):
            if inference.synset == donor.synset:
                outer = replace(inference, evidence=donor.evidence)
                edge = lexeme(surface, entry, evidence, inference=outer)
                built.append(edge)
                return edge
            return lexeme(surface, entry, evidence, inference=inference)

        with patch.object(noun_inference, "Lexeme", new=graph_edge), watch_intake() as attempts:
            result = analyze(self.snapshot)
        if len(built) != 1:
            raise GraphFixtureError("The nested-evidence contrast needs one targeted graph edge")
        edge, = built
        self.assertIs(edge.inference.evidence, donor.evidence)
        self.assertIsNot(edge.inference.evidence, edge.evidence)
        self.assertEqual(edge.inference.evidence, edge.evidence)
        self.assertFalse(any(owner is not None and any(proof is edge.inference for proof in proposal.graph_inferences)
                             for proposal, _, owner in attempts), "An exact outer alias carried foreign Evidence")
        self.assertTrue(any(proof.synset == DRINK_SENSES[1] and any(e.inference is proof for e in candidate.lexical_path)
                            for candidate in result.candidates for proof in candidate.graph_inferences))

    def test_different_snapshot_proof_is_rejected_in_a_b_and_b_a(self):
        other = supplement(self.snapshot, "LEXICAL_ONLY", ("น้ำอัดลม",))
        self.assertIsNot(snapshot_authority(other), snapshot_authority(self.snapshot))
        for source, receiving in ((self.snapshot, other), (other, self.snapshot)):
            with self.subTest(source_is_foundation=source is self.snapshot):
                donor = donor_proofs(analyze(source))[DRINK_SENSES[0]]
                self.assert_rejected_extra_offer(receiving, donor, donor.synset, foreign_first=True)

    def test_graph_cache_keeps_issuer_identity_cold_and_warm_across_snapshots(self):
        other = supplement(self.snapshot, "LEXICAL_ONLY", ("น้ำอัดลม",))
        search_paths = NounSearch.paths
        caches = {}

        def warm(search, synset, **options):
            value = search_paths(search, synset, **options)
            limit = search.remaining
            again = search_paths(search, synset, **options)
            self.assertIs(value, again)
            self.assertEqual(search.remaining, limit)
            caches[id(search)] = search
            return value

        previous = []
        with patch.object(NounSearch, "paths", new=warm):
            for snapshot in (self.snapshot, other, other, self.snapshot):
                result = analyze(snapshot)
                self.assert_owned_ambiguity(result, snapshot)
                edges = tuple(edge for edge in result.lexemes if edge.inference is not None)
                for source, prior_snapshot in previous:
                    self.assertFalse(any(edge_is_issued(edge, source, prior_snapshot) for edge in edges))
                previous.append((result.view, snapshot))
        self.assertEqual(len(caches), 4)

    def test_session_cannot_publish_with_a_proof_from_another_session(self):
        donor_session, destination = new_session("graph-proof-a"), new_session("graph-proof-b")
        first_sink, sink = StringIO(), StringIO()
        first = step(donor_session, AMBIGUOUS, write=first_sink.write, flush=first_sink.flush,
                     knowledge=self.snapshot)
        donor = donor_proofs(first.analysis)[DRINK_SENSES[0]]
        self.assertEqual(first.analysis._sources.origin.turn.session_id, "graph-proof-a")
        with watch_intake(foreign_only(donor)) as attempts, watch_realizer() as calls:
            current = step(destination, AMBIGUOUS, write=sink.write, flush=sink.flush, knowledge=self.snapshot)
        admitted = sum(owner is not None for _, _, owner in attempts)
        self.assertEqual((admitted, current.analysis.selected_indices, len(current.resolved_frames), len(calls)),
                         (0, (), 0, 0))
        self.assertIn(current.strategy, {"ABSTAIN", "UNSUPPORTED"})
        self.assertEqual((current.publication, sink.getvalue()), ("PUBLISHED", current.text))
        self.assertIs(current.state.memory, destination.memory)

    def test_graph_cutoff_retains_exact_valid_reading_without_foreign_proof(self):
        donor = donor_proofs(analyze(self.snapshot))[DRINK_SENSES[0]]
        record = SearchEvidence.record_reading
        valid = []

        def offer(candidate):
            if any(proof.synset == donor.synset for proof in candidate.graph_inferences):
                return replace(candidate, graph_inferences=(donor,)), candidate
            return (candidate,)

        def cutoff(progress, owner, *, new):
            record(progress, owner, new=new)
            if any(proof.synset == donor.synset and proof is not donor for proof in owner.candidate.graph_inferences):
                valid.append(owner)
                raise CapacityLimit

        with (watch_intake(offer), patch.object(SearchEvidence, "record_reading", new=cutoff),
              watch_realizer() as calls):
            result = analyze(self.snapshot)
        if len(valid) != 1:
            raise GraphFixtureError("The cutoff must follow the current owner's validated reading")
        self.assertEqual((result.status, result.sufficiency.search, result.plan.strategy),
                         ("ABSTAIN", "INCOMPLETE", "ABSTAIN"))
        self.assertEqual((result.selected_indices, result.frames, calls), ((), (), []))
        self.assertIs(result._sources.registered_owner(valid[0].candidate), valid[0])
        self.assertTrue(all(any(edge is issued for issued in result.lexemes) for edge in valid[0].candidate.lexical_path))
        self.assertEqual(len(result._sources.validated_readings), 1)
        self.assertIs(result._sources.validated_readings[0], valid[0])
        self.assertFalse(any(proof is donor for candidate in result.candidates for proof in candidate.graph_inferences))
