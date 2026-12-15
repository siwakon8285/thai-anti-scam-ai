"""Test-first deltas for the audited P0 authority and provenance gaps."""

from dataclasses import replace
from io import StringIO
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from experiments.thai_pilot import Budget
from experiments.thai_pilot.knowledge import Complement, Form, Resource, Sense, Source, Word, _build_snapshot, read_resource
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import build_lattice
from experiments.thai_pilot.orthography import view

from . import test_thai_pilot_r36_s2_p0_fragment_contract as p0


def compiled(*rows):
    source = Source("p0.repair.test", "1", "test-fixture", "P0 contract repair control", "SYNTHETIC")
    words = tuple(Word(f"p0.repair.w{index}", surface, kind, source.id)
                  for index, (surface, kind, _, _) in enumerate(rows))
    senses = tuple(Sense(f"p0.repair.s{index}", word.id, "GROUNDED", concept, arguments=arguments)
                   for index, (word, (_, _, concept, arguments)) in enumerate(zip(words, rows, strict=True)))
    forms = tuple(Form(word.canonical, sense.id, "UNMARKED") for word, sense in zip(words, senses, strict=True))
    resource = Resource("1", (source,), words, senses, forms, (), (), ())
    return compile_resource(resource)


def compile_resource(resource):
    checked = read_resource(StringIO(resource.to_jsonl()))
    return _build_snapshot((*foundation_knowledge().resources, checked))


def complement_snapshots():
    inactive, _ = p0.valency_snapshots()
    resource = replace(inactive.resources[-1], complements=(Complement("P0_TEST_VERB", "หนังสือ", "P0_TEST_VERB"),))
    return inactive, compile_resource(resource)


def replay_on_snapshot(source, record, knowledge):
    """Place the same structural claim on a complete lexical path from the target snapshot."""
    graph, _ = build_lattice(source, Budget().max_edges, knowledge)
    replacements = {}
    for edge in record.lexical_path:
        matches = tuple(actual for actual in graph[edge.start]
                        if (actual.evidence, actual.surface, actual.entry, actual.transform)
                        == (edge.evidence, edge.surface, edge.entry, edge.transform))
        if len(matches) != 1:
            raise p0.FixtureError("Expected one matching lattice edge in the target snapshot")
        replacements[edge.evidence.nfc_span], = matches

    def evidence(piece):
        return replacements[piece.nfc_span].evidence

    ref, = record.references
    if ref.phrase.head is not None or ref.phrase.constituents:
        raise p0.FixtureError("The replay fixture needs one flat unresolved nominal phrase")
    parts = tuple(replace(part, lexemes=tuple(replacements[edge.evidence.nfc_span] for edge in part.lexemes))
                  for part in ref.phrase.parts)
    ref = replace(ref, evidence=tuple(map(evidence, ref.evidence)), phrase=replace(ref.phrase, parts=parts))
    return replace(record, lexical_path=tuple(replacements.values()), references=(ref,),
                   frames=tuple(replace(frame, evidence=tuple(map(evidence, frame.evidence))) for frame in record.frames),
                   relations=tuple(replace(rel, evidence=evidence(rel.evidence)) for rel in record.relations))


def source_with_unassigned_tail(source, reading):
    extended = view(f"{source.raw} ซซซ")
    graph, _ = build_lattice(extended, Budget().max_edges, foundation_knowledge())
    offset = len(source.nfc)
    tail = []
    while offset < len(extended.nfc):
        edge, = graph[offset]
        tail.append(edge)
        offset = edge.end
    if tuple(edge.entry.kind for edge in tail) != ("SPACE", "UNKNOWN", "UNKNOWN", "UNKNOWN"):
        raise p0.FixtureError("The audited unassigned suffix must contain whitespace followed by OOV content")
    return extended, replace(reading, lexical_path=(*reading.lexical_path, *tail))


class P0ContractRepairTests(p0.FragmentContractAssertions, TestCase):
    def test_p0_a08_borrowed_predicate_on_its_authority_path(self):
        base = foundation_knowledge()
        donor_snapshot = _build_snapshot(base.resources)
        self.assertEqual(base.digest, donor_snapshot.digest)
        self.assertIsNot(base, donor_snapshot)
        for fragment, role, predicate, kind, _ in p0.FRAGMENTS:
            anchor, good = p0.real_anchor(fragment, knowledge=base)
            _, donor = p0.real_anchor(fragment, knowledge=donor_snapshot)
            head = p0.owned_edge(good, predicate, kind)
            foreign = p0.owned_edge(donor, predicate, kind)
            self.assertEqual(foreign, head)
            self.assertIsNot(foreign.evidence, head.evidence)
            self.assertIsNot(foreign.entry, head.entry)
            self.check_mutation(anchor, good, p0.with_edge(good, head, foreign), variant=role, knowledge=base)

    def test_p0_a09_owned_predicate_is_not_argument_evidence(self):
        for fragment, role, predicate, kind, _ in p0.FRAGMENTS:
            anchor, good = p0.real_anchor(fragment)
            head = p0.owned_edge(good, predicate, kind)
            ref, = good.references
            bad = replace(good, references=(replace(ref, evidence=(head.evidence,)),))
            self.check_mutation(anchor, good, bad, variant=role)

    def test_p0_a10_predicate_change_cannot_retain_the_previous_role(self):
        knowledge = compiled(("ลูม", "MOVE", "DESTINATION", ("ACTOR", "THEME")),
                             ("ลูม", "VERB", "P0_REPAIR_VERB", ("ACTOR", "THEME_REQUIRED")))
        with self.subTest(stage="public"):
            with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                result = p0.analyze(p0.paired("ผมลูมปุ้มมา"), knowledge=knowledge)
            self.assert_verdict(result, "AMBIGUOUS")
            realize.assert_not_called()
            for role, kind in (("DESTINATION", "MOVE"), ("THEME", "VERB")):
                candidate, = (record for record in result.candidates if record.references[0].role == role)
                head = p0.owned_edge(candidate, "ลูม", kind)
                self.assertEqual(head.entry.status, "GROUNDED")
                self.assertIs(p0.direct_admission(result.view, candidate, registry=result._sources).proof.owner.candidate, candidate)
        candidates = {record.references[0].role: record for record in result.candidates}
        if set(candidates) != {"DESTINATION", "THEME"}:
            raise p0.FixtureError("Both licensed contrast readings are required")
        good, other = candidates["DESTINATION"], candidates["THEME"]
        self.check_mutation(result, good, p0.with_role(other, "DESTINATION"), knowledge=knowledge)

    def test_p0_c09_unassigned_tail_outside_every_act(self):
        anchor, good = p0.real_anchor()
        _, peer = p0.real_anchor()
        source = anchor.view
        extended, bad = source_with_unassigned_tail(source, good)
        _, bad_peer = source_with_unassigned_tail(source, peer)
        self.assertLess(max(act.span[1] for act in bad.acts), len(extended.nfc))
        with self.subTest(stage="public control"):
            with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                result = p0.analyze(f"{source.raw}  ")
            self.assert_accepted(result, realize)
            self.assertEqual(result.unknown, good.unknown)
        with self.subTest(stage="B1"):
            self.assert_rejected(p0.direct_admission(extended, bad))
        for order, records in (("AB", (bad, bad_peer)), ("BA", (bad_peer, bad))):
            with self.subTest(stage="intake", order=order):
                with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                    result = p0.offer(extended, records)
                self.assert_no_candidate(result, realize)

    def test_p0_c10_second_fragment_coverage_cannot_be_dropped(self):
        def assert_complete_partial(result, realize):
            self.assert_verdict(result, "PARTIAL")
            self.assertEqual((result.unknown, result.frames), (((0, 11), (12, 27)), ()))
            self.assertEqual(result.selected_indices, (0,))
            candidate, = result.candidates
            self.assertEqual(candidate.unknown, result.unknown)
            self.assertEqual(tuple(ref.role for ref in candidate.references), ("DESTINATION", "ORIGIN"))
            relation, = candidate.relations
            self.assertEqual((relation.qualifier, relation.source, relation.target), ("UNRESOLVED_DEPENDENCY", 0, 1))
            self.assertTrue(result.plan.strategy.startswith("CLARIFY"))
            realize.assert_not_called()
        with self.subTest(stage="public"):
            with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                baseline = p0.analyze("ผมไปปุ้มมา. ผมมาจากปุ้มแล้ว")
            assert_complete_partial(baseline, realize)
        if len(baseline.candidates) != 1 or len(baseline.candidates[0].unknown) != 2:
            raise p0.FixtureError("Two unresolved fragments in a single reading are required")
        good, = baseline.candidates
        first, second = good.unknown
        bad = replace(good, unknown=(first, (second[0], second[0] + 1)))
        for order, records in (("AB", (good, bad)), ("BA", (bad, good))):
            with self.subTest(stage="intake", order=order):
                with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                    result = p0.offer(baseline.view, records)
                assert_complete_partial(result, realize)

    def test_p0_c11_punctuation_is_not_uniformly_ignorable(self):
        fragment = "ผมไปปุ้ม มา"
        for tail, asserted in (("!", True), ("?", False)):
            text = f"  {fragment}  .   {p0.FOCUS}{tail}  "
            with self.subTest(tail=tail):
                with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                    result = p0.analyze(text)
                if asserted:
                    self.assert_accepted(result, realize)
                    self.assert_partial_source(result, *p0.FRAGMENTS[0])
                    candidate = result.candidates[result.selected_indices[0]]
                    self.assertEqual(candidate.lexical_path[-1].surface, "!")
                    self.assertEqual(candidate.lexical_path[-1].entry.kind, "PUNCTUATION")
                    relation, = candidate.relations
                    self.assertIsNot(candidate.lexical_path[-1].evidence, relation.evidence)
                else:
                    realize.assert_not_called()
                    self.assertFalse(any(frame.assessment is not None and frame.modality == "ASSERTED"
                                         for frame in result.frames))

    def test_p0_c12_raw_origin_transposition_preserves_bounds_and_union(self):
        fragment = p0.FRAGMENTS[0][0].replace("ปุ้ม", "ปุ้ม")
        anchor, record = p0.real_anchor(fragment, spaced=True)
        source = anchor.view
        _, peer = p0.real_anchor(fragment, spaced=True)
        component, = (piece for piece in record.references[0].evidence if piece.mapping == "COVERING")
        start, end = component.nfc_span
        read = list(source._sources)
        i, j = start + 1, start + 2
        if j >= end or read[i] == read[j] or source.nfc[i] == source.nfc[j]:
            raise p0.FixtureError("Distinct canonical components inside one covering span are required")
        read[i], read[j] = read[j], read[i]
        broken = replace(source, _sources=tuple(read))
        self.assertEqual(broken.span(start, end), component)
        self.assertEqual(broken.span(*record.unknown[0]), source.span(*record.unknown[0]))
        self.assertEqual(sorted(pos for group in broken._sources for pos in group),
                         sorted(pos for group in source._sources for pos in group))
        self.assertEqual(broken._shared_sources, source._shared_sources)
        with self.subTest(stage="valid handoff"):
            self.check_handoff(source, (record,), record, accepted=True, sources=anchor._sources)
        with self.subTest(stage="B1"):
            self.assert_rejected(p0.direct_admission(broken, record))
        for order, records in (("AB", (record, peer)), ("BA", (peer, record))):
            with self.subTest(stage="intake", order=order):
                with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                    result = p0.offer(broken, records)
                self.assert_no_candidate(result, realize)
        with self.subTest(stage="handoff"):
            self.check_handoff(broken, (record,), record)

    def test_p0_c13_natural_unicode_uncertainty_and_independent_focus(self):
        with self.subTest(provenance="SYNTHETIC_TYPED_FIXTURE"):
            source = view(f"{p0.FOCUS}. \u0344")
            nfc_start, raw_start = len(source.nfc) - 2, len(source.raw) - 1
            whole = source.span(nfc_start, nfc_start + 2)
            self.assertEqual((whole.raw_span, whole.mapping), ((raw_start, raw_start + 1), "COVERING"))
            for pos in (nfc_start, nfc_start + 1):
                part = source.span(pos, pos + 1)
                self.assertEqual((part.raw_span, part.mapping), (None, "UNAVAILABLE"))
            self.assertEqual(source.span(0, len(p0.FOCUS)).mapping, "EXACT")
        original, *authority = p0.FRAGMENTS[0]
        for text, mapping in ((original, "EXACT"), (original.replace("ปุ้ม", "ปุ้ม"), "COVERING")):
            with self.subTest(provenance="PUBLIC_PIPELINE", mapping=mapping):
                with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                    result = p0.analyze(p0.paired(text, spaced=True))
                self.assert_accepted(result, realize)
                self.assert_partial_source(result, text, *authority)
                self.assertEqual(result.view.span(*result.unknown[0]).mapping, mapping)

    def test_p0_r02_equal_entry_complement_license_is_snapshot_bound(self):
        inactive, active = complement_snapshots()
        self.assertNotEqual(inactive.digest, active.digest)
        inactive_binding, = inactive.sense("p0.lum.verb")
        active_binding, = active.sense("p0.lum.verb")
        self.assertEqual(inactive_binding.entry, active_binding.entry)
        self.assertIsNot(inactive_binding.entry, active_binding.entry)
        self.assertNotIn("THEME_REQUIRED", active_binding.entry.arguments)
        fragment = "ผมลูมปุ้มมา"
        for first, reverse in product((False, True), repeat=2):
            order = (active, inactive) if reverse else (inactive, active)
            for knowledge in order:
                with self.subTest(stage="public", first=first, order="AB" if reverse else "BA",
                                  has_complement=knowledge is active):
                    with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                        result = p0.analyze(p0.paired(fragment, fragment_first=first), knowledge=knowledge)
                    if knowledge is active:
                        self.assert_accepted(result, realize)
                        head = self.assert_partial_source(result, fragment, "THEME", "ลูม", "VERB", "P0_TEST_VERB")
                        self.assertIs(head.entry, active_binding.entry)
                    else:
                        self.assert_no_candidate(result, realize)
            anchor, licensed = p0.real_anchor(fragment, fragment_first=first, knowledge=active)
            source = anchor.view
            for knowledge in order:
                with self.subTest(stage="replay", first=first, order="AB" if reverse else "BA",
                                  has_complement=knowledge is active):
                    offered = replay_on_snapshot(source, licensed, knowledge)
                    with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                        replay = p0.offer(source, (offered,), knowledge=knowledge)
                    if knowledge is active:
                        self.assert_accepted(replay, realize)
                        head = self.assert_partial_source(replay, fragment, "THEME", "ลูม", "VERB", "P0_TEST_VERB")
                        self.assertIs(head.entry, active_binding.entry)
                    else:
                        self.assert_no_candidate(replay, realize)

    def test_p0_r03_prior_proof_resolves_its_own_snapshot(self):
        inactive, active = complement_snapshots()
        text = p0.paired("ผมลูมปุ้มมา")
        original = p0.analyze(text, knowledge=active)
        if original.status != "PARTIAL" or len(original.plan._assessments) != 1:
            raise p0.FixtureError("Licensed snapshot must supply a single independent assessment proof")
        proof = original.plan._assessments[0].proof
        p0.analyze(text, knowledge=inactive)
        try:
            digest = proof.resolve("fragment.authority.snapshot")
        except KeyError:
            self.fail("Expected RED: B1 proof cannot resolve the owning Knowledge Snapshot digest")
        self.assertEqual(digest, active.digest)
        self.assertIs(proof.owner, original._sources.registered_owner(original.candidates[0]))

    def test_p0_r04_new_motion_form_transfers_across_roles(self):
        snapshots = tuple(compiled(("ลูง", "MOVE", role, ("ACTOR", "THEME")))
                          for role in ("DESTINATION", "ORIGIN"))
        cases = (("ผมลูงปุ้มมา", "DESTINATION"), ("ผมลูงจากปุ้มมา", "ORIGIN"))
        for (fragment, role), first, reverse in product(cases, (False, True), (False, True)):
            order = snapshots[::-1] if reverse else snapshots
            for knowledge in order:
                licensed_role = knowledge.sense("p0.repair.s0")[0].entry.concept
                with self.subTest(role=role, first=first, reverse=reverse, licensed_role=licensed_role):
                    with patch(p0.REALIZER, wraps=p0.assessment_clause) as realize:
                        result = p0.analyze(p0.paired(fragment, fragment_first=first), knowledge=knowledge)
                    if licensed_role == role:
                        self.assert_accepted(result, realize)
                        head = self.assert_partial_source(result, fragment, role, "ลูง", "MOVE", role)
                        self.assertIs(head.entry, knowledge.sense("p0.repair.s0")[0].entry)
                    else:
                        self.assert_no_candidate(result, realize)
