"""Non-Frozen replay of S1-A02 using the current invocation's issued evidence."""

from dataclasses import dataclass, field
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.assessment_binding import admit_assessment
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import edge_is_issued
from experiments.thai_pilot.planner import _plan_assessment
from experiments.thai_pilot.realization import assessment_clause
from experiments.thai_pilot.source_binding import owner_invocation

from ._normative_exact_wire_fixtures import assessment_proposal, selected_owner
from .test_thai_pilot_r36_s2_p0_nonfrozen_fixtures import REALIZER


@dataclass
class SearchTrace:
    source: object = None
    lexemes: tuple = ()
    submitted_paths: list = field(default_factory=list)
    registered: list = field(default_factory=list)
    readings: list = field(default_factory=list)
    denials: list = field(default_factory=list)
    pending_path: tuple | None = None
    pending_candidate: object = None
    at_cutoff: tuple[int, int, int] | None = None

    def counts(self):
        return len(self.lexemes), len(self.registered), len(self.readings)


class SearchBudgetEvidenceTests(TestCase):
    def setUp(self):
        self.snapshot = foundation_knowledge()

    def replay(self, text, *, cutoff=None, donor=None):
        """Observe the native stages and interrupt only the requested traversal."""
        trace = SearchTrace()
        build = pilot.build_lattice
        paths = pilot.paths
        parse = pilot.parse
        register = pilot._registered_reading
        remember = pilot._remember_reading

        def observe_lattice(source, max_edges, snapshot):
            self.assertIs(snapshot, self.snapshot)
            graph, trace.lexemes = build(source, max_edges, snapshot)
            trace.source = source
            return graph, trace.lexemes

        def exhaust_budget():
            for owner in trace.registered:
                self.assert_native_owner(trace, owner)
            trace.at_cutoff = trace.counts()
            raise pilot.CapacityLimit

        def traverse(graph, end, max_paths):
            for path in paths(graph, end, max_paths):
                if cutoff == "next lexical path" and trace.readings:
                    trace.pending_path = path
                    exhaust_budget()
                trace.submitted_paths.append(path)
                yield path

        def offered_readings(candidates):
            for candidate in candidates:
                if cutoff == "before registration" or trace.readings:
                    trace.pending_candidate = candidate
                    exhaust_budget()
                yield candidate

        def observe_parse(path, *args, **options):
            candidates = parse(path, *args, **options)
            if cutoff in ("before registration", "next grammar reading"):
                return offered_readings(candidates)
            return candidates

        def observe_registration(origin, candidate, path, rejections):
            if donor is not None and any(frame.assessment is not None for frame in candidate.frames):
                for foreign_path in (donor.candidate.lexical_path, path):
                    rejected = set()
                    offered = register(origin, donor.candidate, foreign_path, rejected)
                    trace.denials.append((offered, tuple(sorted(rejected))))
            owner = register(origin, candidate, path, rejections)
            if owner is not None:
                self.assertIs(owner.candidate.lexical_path, path)
                self.assert_native_owner(trace, owner)
                trace.registered.append(owner)
            return owner

        def observe_reading(groups, key, owner):
            accepted = remember(groups, key, owner)
            if accepted:
                trace.readings.append(owner)
            return accepted

        with (patch.object(pilot, "build_lattice", side_effect=observe_lattice),
              patch.object(pilot, "paths", side_effect=traverse),
              patch.object(pilot, "parse", side_effect=observe_parse),
              patch.object(pilot, "_registered_reading", side_effect=observe_registration),
              patch.object(pilot, "_remember_reading", side_effect=observe_reading),
              patch.object(pilot, "_result", wraps=pilot._result) as finish,
              patch.object(pilot, "plan", wraps=pilot.plan) as plan,
              patch(REALIZER, wraps=assessment_clause) as realize):
            result = pilot.analyze(text, knowledge=self.snapshot, graph_profile="A",
                                   conversation_foundation=True, compositional=True)
        self.assertIs(result.view, trace.source)
        return result, trace, finish, plan, realize

    def assert_native_owner(self, trace, owner):
        self.assertIs(owner.origin.view, trace.source)
        invocation = owner_invocation(owner)
        self.assertIsNotNone(invocation)
        self.assertIs(invocation.snapshot, self.snapshot)
        self.assertTrue(owner.candidate.lexical_path)
        discovered = {id(edge) for edge in trace.lexemes}
        for edge in owner.candidate.lexical_path:
            self.assertIn(id(edge), discovered)
            self.assertTrue(edge_is_issued(edge, trace.source, self.snapshot))
            self.assertEqual(edge.evidence, trace.source.span(edge.start, edge.end))
        self.assertTrue(all(any(piece is edge.evidence for edge in owner.candidate.lexical_path)
                            for frame in owner.candidate.frames for piece in frame.evidence))

    def assert_abstention(self, result, finish, plan, realize, *, attempts):
        finish.assert_called_once()
        self.assertEqual(finish.call_args.args[1], "ABSTAIN")
        plan.assert_called_once()
        self.assertEqual(plan.call_args.args[1], "ABSTAIN")
        self.assertEqual(plan.call_args.args[3], ())
        self.assertEqual(plan.call_args.kwargs["_selection"].owners, ())
        self.assertEqual((result.status, result.sufficiency.search, result.selected_indices, result.frames,
                          result.plan.strategy, result.plan.basis, result.truncated),
                         ("ABSTAIN", "INCOMPLETE", (), (), "ABSTAIN", (), True))
        self.assertIn("CAPACITY_LIMIT", result.issues)
        stage, = result.recovery
        self.assertEqual((stage.stage, stage.reason, stage.attempts, stage.limit),
                         ("EXACT", "LEXICAL_PATHS", attempts, True))
        decision = result.plan.publication_decision
        if decision is not None:
            self.assertNotEqual(decision.result.status, "ACCEPTED")
        realize.assert_not_called()

    def assert_discovered_lexemes(self, result, trace):
        self.assertEqual(len(result.lexemes), len(trace.lexemes))
        self.assertCountEqual(tuple(map(id, result.lexemes)), tuple(map(id, trace.lexemes)))

    def assert_diagnostic_owner(self, result, owner):
        self.assertIsNotNone(result._sources)
        self.assertIs(result._sources.origin, owner.origin)
        self.assertIs(result._sources.registered_owner(owner.candidate), owner)
        self.assertEqual(result._sources.select((owner.candidate,)).owners, ())
        self.assertIs(result.candidates[0].frames[0], owner.candidate.frames[0])

    def test_complete_search_preserves_role_and_independent_assessment(self):
        for text, verdict in (("ผมไม่เป็นครู", "SUPPORTED"), ("เขาไม่ดี. ผมอ่าน ปุ้มมา", "PARTIAL")):
            with self.subTest(verdict=verdict):
                result, trace, _, _, realize = self.replay(text)
                self.assertEqual((result.status, result.sufficiency.search, result.plan.strategy),
                                 (verdict, "COMPLETE", "ACKNOWLEDGE_SCOPED"))
                owner = selected_owner(result)
                self.assertTrue(any(owner is registered for registered in trace.registered))
                self.assertTrue(any(owner is reading for reading in trace.readings))
                frame, = result.frames
                self.assertIs(owner.candidate.frames[0], frame)
                self.assertFalse(any(stage.limit for stage in result.recovery))
                if verdict == "PARTIAL":
                    self.assertEqual(result.unknown, ((10, 23),))
                    self.assertIs(result.relations[0], owner.candidate.relations[0])
                    self.assertIs(result.plan.publication_decision.result.witness.owner, owner)
                    realize.assert_called_once_with(frame)
                else:
                    self.assertEqual((frame.concept, frame.object, frame.polarity), ("ROLE", "ครู", "NEGATIVE"))

    def test_lexical_cutoff_retains_issued_evidence_and_registered_owner(self):
        result, trace, finish, plan, realize = self.replay("ผมไม่เป็นครู", cutoff="next lexical path")
        self.assert_abstention(result, finish, plan, realize, attempts=1)
        self.assertEqual(trace.at_cutoff, (8, 1, 1))
        owner, = trace.registered
        self.assertIs(trace.readings[0], owner)
        frame, = owner.candidate.frames
        self.assertEqual((frame.concept, frame.object, frame.polarity), ("ROLE", "ครู", "NEGATIVE"))
        self.assertEqual(tuple(edge.entry.kind for edge in trace.pending_path),
                         ("PERSON", "NEG", "SKILL", "ROLE_NOUN"))
        self.assertFalse(any(path is trace.pending_path for path in trace.submitted_paths))

        with self.subTest(evidence="lattice Lexemes"):
            self.assert_discovered_lexemes(result, trace)
        with self.subTest(evidence="registered Candidate"):
            self.assertEqual(len(result.candidates), 1)
            self.assertIs(result.candidates[0], owner.candidate)
        with self.subTest(evidence="registry owner and exact Frame"):
            self.assert_diagnostic_owner(result, owner)
        with self.subTest(evidence="validated readings at cutoff"):
            self.assertEqual(result.recovery[-1].readings, len(trace.readings))

    def test_grammar_cutoff_keeps_unvalidated_alternative_out_of_the_plan(self):
        text = "อ่านข่าวได้ไหม"
        complete, full_trace, _, _, _ = self.replay(text)
        self.assertEqual((complete.status, complete.sufficiency.search, complete.plan.strategy),
                         ("AMBIGUOUS", "COMPLETE", "CLARIFY_PERMISSION"))
        self.assertEqual(full_trace.counts(), (8, 2, 2))
        self.assertEqual({c.frames[0].predicate for c in complete.candidates}, {"SKILL", "PERMISSION"})

        result, trace, finish, plan, realize = self.replay(text, cutoff="next grammar reading")
        self.assert_abstention(result, finish, plan, realize, attempts=1)
        self.assertEqual(trace.at_cutoff, (8, 1, 1))
        owner, = trace.registered
        self.assertEqual({owner.candidate.frames[0].predicate, trace.pending_candidate.frames[0].predicate},
                         {"SKILL", "PERMISSION"})
        self.assertFalse(any(candidate is trace.pending_candidate for candidate in result.candidates))
        with self.subTest(evidence="lattice Lexemes"):
            self.assert_discovered_lexemes(result, trace)
        with self.subTest(evidence="validated readings at cutoff"):
            self.assertEqual(result.recovery[-1].readings, 1)
        with self.subTest(evidence="first owner retained as diagnostic only"):
            self.assertEqual(len(result.candidates), 1)
            self.assertIs(result.candidates[0], owner.candidate)
        with self.subTest(evidence="registry owner and exact Frame"):
            self.assert_diagnostic_owner(result, owner)

    def test_cutoff_before_registration_retains_only_discovered_evidence(self):
        result, trace, finish, plan, realize = self.replay("ผมไม่เป็นครู", cutoff="before registration")
        self.assert_abstention(result, finish, plan, realize, attempts=1)
        self.assertEqual(trace.at_cutoff, (8, 0, 0))
        self.assertIsNotNone(trace.pending_candidate)
        self.assertEqual((result.candidates, result.recovery[-1].readings), ((), 0))
        with self.subTest(evidence="lattice Lexemes without a validated reading"):
            self.assert_discovered_lexemes(result, trace)

    def test_foreign_candidate_path_and_component_evidence_are_rejected(self):
        text = "เขาไม่ดี"
        prior, _, _, _, _ = self.replay(text)
        donor = selected_owner(prior)
        current, trace, _, _, realize = self.replay(text, donor=donor)
        owner = selected_owner(current)
        self.assertIsNot(owner.origin, donor.origin)
        self.assertIsNot(current.view, prior.view)
        self.assertEqual(current.view, prior.view)
        self.assertEqual(trace.denials, [(None, ("FOREIGN_LEXICAL_PATH",)), (None, ("FOREIGN_LEXICAL_EVIDENCE",))])
        self.assertEqual(tuple(map(id, trace.registered)), (id(owner),))
        realize.assert_called_once_with(owner.candidate.frames[0])
        self.assertIs(realize.call_args.args[0], owner.candidate.frames[0])
        selection = current._sources.select((owner.candidate,))
        proposed = assessment_proposal(donor)
        self.assertEqual(admit_assessment(current.view, selection, proposed).reason, "STALE_INVOCATION")
        with patch(REALIZER, wraps=assessment_clause) as deny_realize:
            plan = _plan_assessment(current.view, selection, proposed)
        self.assertEqual((plan.strategy, plan.basis), ("ABSTAIN", ()))
        deny_realize.assert_not_called()
