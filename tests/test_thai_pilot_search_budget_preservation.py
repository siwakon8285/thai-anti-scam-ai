"""Boundary controls supplementing the frozen TASK-022H-R1 replay."""

from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot import assessment_binding, noun_inference
from experiments.thai_pilot.knowledge import snapshot_authority
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import Lexeme, edge_is_issued
from experiments.thai_pilot.planner import _plan_assessment
from experiments.thai_pilot.realization import assessment_clause
from experiments.thai_pilot.source_binding import SourceSelection, owner_invocation
from thai_ai.conversation import TurnKey

from . import test_thai_pilot_search_budget_evidence as replay
from ._normative_exact_wire_fixtures import assessment_proposal, selected_owner
from .test_thai_pilot_r35 import B512, F9, F9_RESOURCE, with_resource
from .test_thai_pilot_r36_s2_p0_nonfrozen_fixtures import REALIZER


class SearchBudgetPreservationTests(TestCase):
    def setUp(self):
        self.snapshot = foundation_knowledge()

    def analyze(self, text, *, budget=pilot.Budget(), snapshot=None, graph_profile="A", turn=None):
        return pilot._analyze_request(text, budget=budget, turn=turn, knowledge=snapshot or self.snapshot,
                                      graph_profile=graph_profile, conversation_foundation=True,
                                      compositional=True)

    def assert_abstained(self, result, issue="CAPACITY_LIMIT"):
        self.assertEqual((result.status, result.sufficiency.search, result.plan.strategy, result.truncated),
                         ("ABSTAIN", "INCOMPLETE", "ABSTAIN", True))
        self.assertEqual((result.selected_indices, result.frames, result.relations, result.acts, result.plan.basis),
                         ((), (), (), (), ()))
        self.assertEqual(result.issues, (issue,))
        self.assertTrue(result.recovery[-1].limit)
        if (decision := result.plan.publication_decision) is not None:
            self.assertNotEqual(decision.result.status, "ACCEPTED")

    def test_input_cap_before_lattice_returns_empty_evidence(self):
        with patch.object(pilot, "build_lattice", wraps=pilot.build_lattice) as lattice:
            result = self.analyze("เขา ไม่ดี", budget=pilot.Budget(max_chars=1))
        lattice.assert_not_called()
        self.assert_abstained(result)
        self.assertEqual((result.lexemes, result.candidates, result.unknown), ((), (), ()))
        self.assertEqual(result.recovery, (pilot.SearchStage("EXACT", "INPUT_BUDGET", 0, 0, True),))

    def test_lattice_edge_cap_preserves_issued_prefix_within_budget(self):
        for maximum, kinds in ((1, ("PERSON",)), (4, ("PERSON", "SPACE", "NEG", "ADVICE"))):
            with self.subTest(max_edges=maximum):
                result = self.analyze("เขา ไม่ดี", budget=pilot.Budget(max_edges=maximum))
                self.assert_abstained(result)
                self.assertEqual(result.candidates, ())
                self.assertEqual(tuple(edge.entry.kind for edge in result.lexemes), kinds)
                self.assertTrue(all(edge_is_issued(edge, result.view, self.snapshot) for edge in result.lexemes))
                self.assertEqual(result.recovery, (pilot.SearchStage("EXACT", "LEXICAL_EDGES", 0, 0, True),))

    def test_native_grammar_spend_preserves_lexemes_and_prior_stage(self):
        build = pilot.build_lattice
        evidence = []

        def observe(*args):
            graph, lexemes = build(*args)
            evidence.extend(lexemes)
            return graph, lexemes

        with (patch.object(pilot, "build_lattice", side_effect=observe),
              patch(REALIZER, wraps=assessment_clause) as realize):
            result = self.analyze("เขาไม่ดี. ผมอ่าน ปุ้มมา", budget=pilot.Budget(max_composition_steps=1))
        self.assert_abstained(result)
        realize.assert_not_called()
        self.assertEqual(result.recovery, (
            pilot.SearchStage("EXACT", "LEXICAL_PATHS", 4, 0),
            pilot.SearchStage("COMPOSITION", "TYPED_CLAUSE_BOUNDARY", 2, 0, True),
        ))
        self.assertTrue(evidence)
        self.assertEqual(tuple(map(id, result.lexemes)), tuple(map(id, evidence)))
        self.assertEqual(result.candidates, ())

    def test_cutoff_after_registration_before_grouping_separates_the_two(self):
        register = pilot._registered_reading
        owners = []

        def observe(*args):
            registered = register(*args)
            if registered is not None:
                owners.append(registered)
            return registered

        with (patch.object(pilot, "_registered_reading", side_effect=observe),
              patch.object(pilot, "_semantic_key", side_effect=pilot.CapacityLimit),
              patch(REALIZER, wraps=assessment_clause) as realize):
            result = self.analyze("ผมไม่เป็นครู")
        self.assert_abstained(result)
        realize.assert_not_called()
        owner, = owners
        self.assertEqual(result.recovery[-1].readings, 0)
        self.assertEqual(len(result.candidates), 1)
        self.assertIs(result.candidates[0], owner.candidate)
        self.assertIs(result._sources.registered_owner(owner.candidate), owner)
        self.assertIs(result._sources.diagnostic_registrations[0].coverage.view, result.view)
        self.assertEqual(result._sources.validated_readings, ())
        self.assertEqual(result._sources.select((owner.candidate,)).owners, ())

    def test_alternative_traversal_both_orders_preserves_only_the_work_done(self):
        parse = pilot.parse
        runner = replay.SearchBudgetEvidenceTests()
        runner.setUp()
        expected = {"AB": ("SKILL", "PERMISSION"), "BA": ("PERMISSION", "SKILL")}
        for order, predicates in expected.items():
            def ordered(*args, **options):
                readings = parse(*args, **options)
                return readings if order == "AB" else tuple(reversed(readings))

            for cutoff, count in (("next grammar reading", 1), ("next lexical path", 2)):
                with self.subTest(order=order, cutoff=cutoff):
                    with patch.object(pilot, "parse", side_effect=ordered):
                        result, trace, finish, plan, realize = runner.replay("อ่านข่าวได้ไหม", cutoff=cutoff)
                    runner.assert_abstention(result, finish, plan, realize, attempts=1)
                    self.assertEqual(trace.at_cutoff, (8, count, count))
                    self.assertEqual(tuple(c.frames[0].predicate for c in result.candidates), predicates[:count])
                    self.assertEqual(tuple(map(id, result._sources.validated_readings)), tuple(map(id, trace.readings)))
                    self.assertEqual(result.recovery[-1].readings, count)
                    self.assertEqual(result._sources.select(result.candidates).owners, ())

    def test_partial_owner_and_proofs_survive_cold_and_warm_cutoff(self):
        text = "  เขาไม่ดี. ผมอ่าน ปุ้มมา  "
        parse = pilot.parse
        remember = pilot._remember_reading
        admit = assessment_binding.admit_assessment

        for warm in (False, True):
            with self.subTest(warm=warm):
                owners = []
                proofs = []
                extra_hits = []

                def parse_with_cache(path, *args, **options):
                    readings = parse(path, *args, **options)
                    if warm and options.get("clausal") and any(item.references for item in readings):
                        cache = options["clause_cache"]
                        earlier = cache.hits
                        parse(path, *args, **options)
                        extra_hits.append(cache.hits - earlier)
                    return readings

                def stop_after_reading(groups, key, owner):
                    added = remember(groups, key, owner)
                    if owner.candidate.references:
                        owners.append(owner)
                        raise pilot.CapacityLimit
                    return added

                def remember_proof(*args, **kwargs):
                    admission = admit(*args, **kwargs)
                    if admission.proof is not None:
                        proofs.append(admission)
                    return admission

                key = TurnKey("budget-a", 0, 1)
                with (patch.object(pilot, "parse", side_effect=parse_with_cache),
                      patch.object(pilot, "_remember_reading", side_effect=stop_after_reading),
                      patch.object(assessment_binding, "admit_assessment", side_effect=remember_proof),
                      patch(REALIZER, wraps=assessment_clause) as realize):
                    result = self.analyze(text, turn=key)
                self.assert_abstained(result)
                realize.assert_not_called()
                self.assertEqual(bool(extra_hits), warm)
                if warm:
                    self.assertGreater(extra_hits[0], 0)
                owner, = owners
                admission, = proofs
                self.assertEqual((result.recovery[-1].stage, result.recovery[-1].readings), ("COMPOSITION", 1))
                candidate, = result.candidates
                self.assertIs(candidate, owner.candidate)
                self.assertEqual(candidate.unknown, ((10, 23),))
                self.assertEqual(result.unknown, candidate.unknown)
                self.assertIs(owner.origin.view, result.view)
                self.assertIs(owner.origin.turn, key)
                retained, = result._sources.diagnostic_registrations
                self.assertIs(retained.owner, owner)
                self.assertIs(retained.assessments[0], admission)
                self.assertIs(admission.proof.frame, candidate.frames[0])
                self.assertIs(admission.proof.clause, candidate.acts[0])
                self.assertIs(admission.proof.relation_bindings[0].relation, candidate.relations[0])
                self.assertIs(admission.report.B.witness.cue.evidence, candidate.relations[0].evidence)
                self.assertIs(admission.report.provenance.witness.snapshot_identity, snapshot_authority(self.snapshot))
                self.assertIs(owner_invocation(owner).snapshot, self.snapshot)

                attempted = SourceSelection(owner.origin, (owner,))
                with patch(REALIZER, wraps=assessment_clause) as deny_realize:
                    self.assertEqual(admit(result.view, attempted, assessment_proposal(owner)).reason,
                                     "SEARCH_INCOMPLETE")
                    self.assertEqual(_plan_assessment(result.view, attempted, assessment_proposal(owner)).strategy,
                                     "ABSTAIN")
                deny_realize.assert_not_called()
                other = self.analyze(text, turn=TurnKey("budget-b", 0, 1))
                selected = selected_owner(other)
                selection = other._sources.select((selected.candidate,))
                self.assertEqual(admit(other.view, selection, assessment_proposal(owner)).reason, "FOREIGN_SESSION")
                self.assertEqual((other.status, other.sufficiency.search), ("PARTIAL", "COMPLETE"))

    def test_late_graph_cap_retains_candidates_from_composition(self):
        snapshot = with_resource(self.snapshot, F9_RESOURCE)
        result = self.analyze(F9, budget=replace(B512, max_graph_steps=1), snapshot=snapshot, graph_profile="E")
        self.assert_abstained(result, "GRAPH_CAPACITY_LIMIT")
        self.assertTrue(result.graph_limited)
        self.assertFalse(result.graph_inferences)
        self.assertTrue(any(stage.stage == "COMPOSITION" and stage.readings == 1 for stage in result.recovery))
        self.assertEqual(result.recovery[-1].stage, "GRAPH")
        self.assertTrue(result.lexemes)
        owner, = result._sources.validated_readings
        self.assertIs(result._sources.registered_owner(owner.candidate), owner)
        self.assertTrue(owner.candidate.unknown)
        self.assertEqual(result.unknown, owner.candidate.unknown)


class GraphSearchBudgetTests(TestCase):
    clauses = ("เขาดื่มโกโก้", "ผมกินแครอท")

    def analyze(self, text, budget=pilot.Budget()):
        return pilot.analyze(text, budget=budget, graph_profile="C", external_vocabulary=False)

    def limited(self, text, budget):
        inferred, owners = [], []
        register = pilot._registered_reading

        def observe_edge(*args, **kwargs):
            edge = Lexeme(*args, **kwargs)
            inferred.append(edge)
            return edge

        def observe_owner(*args):
            owner = register(*args)
            if owner is not None:
                owners.append(owner)
            return owner

        with (patch.object(noun_inference, "Lexeme", side_effect=observe_edge),
              patch.object(pilot, "_registered_reading", side_effect=observe_owner),
              patch(REALIZER, wraps=assessment_clause) as realize):
            result = self.analyze(text, budget)
        realize.assert_not_called()
        self.assertEqual((result.status, result.sufficiency.search, result.plan.strategy),
                         ("ABSTAIN", "INCOMPLETE", "ABSTAIN"))
        self.assertEqual(result.issues, ("GRAPH_CAPACITY_LIMIT",))
        self.assertEqual((result.selected_indices, result.frames, result.graph_inferences), ((), (), ()))
        self.assertTrue(result.graph_limited)
        self.assertTrue(result.recovery[-1].limit)
        self.assertEqual((result.recovery[-1].stage, result.recovery[-1].readings), ("GRAPH", 0))
        self.assertEqual(len(owners), 1)
        owner, = owners
        self.assertIs(result._sources.registered_owner(owner.candidate), owner)
        self.assertEqual(len(result._sources.validated_readings), 1)
        self.assertIs(result._sources.validated_readings[0], owner)
        self.assertIs(result.candidates[0], owner.candidate)
        self.assertEqual(result._sources.select(result.candidates).owners, ())
        current = owner_invocation(owner)
        self.assertTrue(all(edge_is_issued(edge, result.view, current.snapshot) for edge in result.lexemes))
        return result, inferred, current.snapshot

    def test_graph_step_limit_preserves_completed_edges_in_both_orders(self):
        for clauses, surfaces in ((self.clauses, ("โกโก้", "แครอท")),
                                  (self.clauses[::-1], ("แครอท", "โกโก้"))):
            with self.subTest(first=clauses[0]):
                text = ". ".join(clauses)
                complete = self.analyze(text)
                self.assertEqual((complete.status, complete.sufficiency.search), ("PARTIAL", "COMPLETE"))
                self.assertEqual(tuple(edge.surface for edge in complete.lexemes if edge.inference), surfaces)
                result, issued_before_cutoff, snapshot = self.limited(text, pilot.Budget(max_graph_steps=22))
                self.assertEqual([edge.surface for edge in issued_before_cutoff], [surfaces[0]])
                retained = tuple(edge for edge in result.lexemes if edge.inference)
                self.assertEqual(len(retained), 1)
                self.assertIs(retained[0], issued_before_cutoff[0])
                self.assertFalse(edge_is_issued(retained[0], complete.view, snapshot))

    def test_graph_edge_limit_preserves_only_what_fits(self):
        text = ". ".join(self.clauses)
        for limit, count in ((16, 0), (17, 1)):
            with self.subTest(max_edges=limit):
                result, built, snapshot = self.limited(text, pilot.Budget(max_edges=limit))
                retained = tuple(edge for edge in result.lexemes if edge.inference)
                self.assertEqual(len(result.lexemes), limit)
                self.assertEqual(len(retained), count)
                self.assertEqual(len(built), count + 1)
                for edge, original in zip(retained, built[:count], strict=True):
                    self.assertIs(edge, original)
                self.assertFalse(edge_is_issued(built[-1], result.view, snapshot))

    def test_no_graph_evidence_is_created_before_the_first_completed_hypothesis(self):
        text = ". ".join(self.clauses)
        result, built, _ = self.limited(text, pilot.Budget(max_graph_steps=1))
        self.assertEqual(built, [])
        self.assertFalse(any(edge.inference for edge in result.lexemes))
