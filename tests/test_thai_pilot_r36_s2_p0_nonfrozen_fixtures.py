"""P0 authority oracles grounded in bundled resources, separate from Frozen S2."""

from dataclasses import dataclass, replace
from itertools import product
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.assessment_binding import AssessmentProposal, admit_assessment
from experiments.thai_pilot.knowledge import _build_snapshot
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import build_lattice
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.planner import _plan_assessment
from experiments.thai_pilot.realization import assessment_clause
from experiments.thai_pilot.resources import Entry
from experiments.thai_pilot.source_binding import AnalysisOrigin, AnalysisSources, CandidateOwner


REALIZER = "experiments.thai_pilot.planner.assessment_clause"
FOCUS = "เขาไม่ดี"


@dataclass(frozen=True)
class FragmentSpec:
    role: str
    text: str
    actor: str
    predicate: str
    sense: str
    aspect: str


DESTINATION = FragmentSpec("DESTINATION", "ผมไปปุ้ม มา", "ผม", "ไป", "s.129", "มา")
ORIGIN = FragmentSpec("ORIGIN", "ฉันมาจากปุ้มแล้ว", "ฉัน", "มา", "s.130", "แล้ว")
THEME = FragmentSpec("THEME", "ผมอ่านปุ้มมา", "ผม", "อ่าน", "s.025", "มา")
FRAGMENTS = (DESTINATION, ORIGIN, THEME)


class FixtureError(Exception):
    """A public anchor is unavailable for the controlled contrast."""


def public(text, snapshot):
    return pilot.analyze(text, knowledge=snapshot, graph_profile="A",
                         conversation_foundation=True, compositional=True)


def paired(spec, *, first=False, punctuation=""):
    left, right = (spec.text, FOCUS + punctuation) if first else (FOCUS + punctuation, spec.text)
    return f"  {left}  .   {right}  "


@dataclass(frozen=True)
class Fixture:
    result: pilot.Analysis
    owner: CandidateOwner

    @property
    def record(self):
        return self.owner.candidate

    def edge(self, surface, kind):
        start, end = next(act.span for act in self.record.acts if act.function == "PARTIAL_ARGUMENT")
        edges = tuple(edge for edge in self.record.lexical_path
                      if edge.surface == surface and edge.entry.kind == kind
                      and start <= edge.start < edge.end <= end)
        if len(edges) != 1:
            raise FixtureError(f"Expected one owned fragment edge for {surface!r}/{kind}")
        return edges[0]


def fixture(result):
    if (result.status != "PARTIAL" or len(result.selected_indices) != 1
            or len(result.frames) != 1 or result._sources is None):
        raise FixtureError(f"Missing public typed partial anchor: {result.status}, {result.issues}")
    holder = result.candidates[result.selected_indices[0]]
    owner = result._sources.registered_owner(holder)
    if owner is None or len(holder.references) != 1 or len(holder.relations) != 1:
        raise FixtureError("The public anchor must have an owner, a Reference and a Relation")
    return Fixture(result, owner)


def proposal(owner):
    record = owner.candidate
    return AssessmentProposal(owner, record.frames[0], record.acts, record.relations, record.relations[0])


def admit(source, sources, record):
    owner = sources.registered_owner(record)
    return admit_assessment(source, sources.select((record,)), proposal(owner))


def offer(source, records, snapshot):
    """Inject already composed readings and retain real registration, B1, and Arbitration."""
    ordered_paths = {}
    decisions = []
    register = pilot._registered_reading
    for record in records:
        _, readings = ordered_paths.setdefault(id(record.lexical_path), (record.lexical_path, []))
        readings.append(record)

    def parse(path, *_args, **options):
        if options.get("clausal") or options.get("reattach"):
            return ()
        return tuple(ordered_paths[id(path)][1])

    def record_intake(origin, candidate, path, rejections):
        owner = register(origin, candidate, path, rejections)
        decisions.append((candidate, owner))
        return owner

    with (patch.object(pilot, "view", return_value=source),
          patch.object(pilot, "paths", return_value=tuple(path for path, _ in ordered_paths.values())),
          patch.object(pilot, "parse", side_effect=parse),
          patch.object(pilot, "_registered_reading", side_effect=record_intake)):
        result = public(source.raw, snapshot)
    return result, tuple(decisions)


def projection(source, records, projected, sources):
    return pilot._result(source, "PARTIAL", candidates=records, frames=projected.frames,
                         acts=projected.acts, relations=projected.relations, unknown=projected.unknown,
                         selected_indices=tuple(range(len(records))), sources=sources, refined_plan=True,
                         projection_owner=sources.registered_owner(projected))


class NonFrozenAuthorityFixtureTests(TestCase):
    def setUp(self):
        self.snapshot = foundation_knowledge()

    def anchor(self, spec, *, first=False, snapshot=None):
        return fixture(public(paired(spec, first=first), snapshot or self.snapshot))

    def assert_partial(self, result, realizer):
        self.assertEqual((result.status, result.sufficiency.search, result.plan.strategy),
                         ("PARTIAL", "COMPLETE", "ACKNOWLEDGE_SCOPED"))
        frame, = result.frames
        slots = frame.assessment
        self.assertEqual((frame.predicate, frame.concept, frame.polarity, frame.negates, frame.scope, frame.modality),
                         ("ATTRIBUTE", "QUALITY", "NEGATIVE", "PREDICATE", "DIRECT", "ASSERTED"))
        self.assertEqual((slots.person, slots.quality_sense_id, slots.attachment),
                         ("THIRD_PARTY", "s.127", "CLAUSE_PREDICATE"))
        realizer.assert_called_once()
        self.assertIs(realizer.call_args.args[0], frame)

    def assert_no_candidate(self, result, realizer):
        self.assertEqual((result.status, result.sufficiency.search, result.selected_indices,
                          result.candidates, result.frames, result.plan.strategy, result.plan.basis, realizer.call_count),
                         ("UNSUPPORTED", "COMPLETE", (), (), (), "UNSUPPORTED", (), 0))

    def assert_intake(self, decisions, offered, *, allowed=None):
        if len(decisions) != len(offered) or any(actual is not expected
                for (actual, _), expected in zip(decisions, offered)):
            raise FixtureError("Each offered reading must reach the real intake once in the requested order")
        for candidate, owner in decisions:
            self.assertEqual(owner is not None, candidate is allowed,
                             "Intake must reject the invalid reading before arbitration")

    def assert_fixture_authority(self, anchor, spec, snapshot):
        source, record = anchor.result.view, anchor.record
        ref, = record.references
        relation, = record.relations
        self.assertEqual((ref.role, ref.status, ref.phrase.head), (spec.role, "UNRESOLVED", None))
        self.assertEqual((relation.kind, relation.qualifier, relation.source, relation.target),
                         ("DISCOURSE_BOUNDARY", "INDEPENDENT", 0, 1))
        actor = anchor.edge(spec.actor, "PERSON")
        head = anchor.edge(spec.predicate, "VERB" if spec.role == "THEME" else "MOVE")
        aspect = anchor.edge(spec.aspect, "ASPECT")
        self.assertEqual(actor.entry.concept, "SPEAKER")
        self.assertIs(head.entry, snapshot.sense(spec.sense)[0].entry)
        self.assertEqual(head.entry.status, "GROUNDED")
        after = head.end
        if spec.role == "ORIGIN":
            cue = anchor.edge("จาก", "ORIGIN")
            self.assertEqual(cue.start, head.end)
            self.assertIs(cue.entry, snapshot.sense("s.131")[0].entry)
            after = cue.end
        if spec.role == "THEME":
            self.assertIn("หนังสือ", snapshot.complements[head.entry.concept])
            self.assertNotIn("THEME_REQUIRED", head.entry.arguments)
        else:
            self.assertEqual(head.entry.concept, spec.role)
        self.assertLessEqual(actor.end, head.start)
        self.assertLessEqual(after, ref.evidence[0].nfc_span[0])
        self.assertLessEqual(ref.evidence[-1].nfc_span[1], aspect.start)
        self.assertIn(aspect.entry.concept, ("PRIOR", "COMPLETED"))
        for evidence in ref.evidence:
            self.assertEqual(source.span(*evidence.nfc_span), evidence)
            self.assertTrue(any(edge.evidence is evidence for edge in record.lexical_path))
        for part in ref.phrase.parts:
            for edge in part.lexemes:
                self.assertTrue(any(owned is edge for owned in record.lexical_path))
        proof = anchor.result.plan._assessments[0].proof
        self.assertIs(proof.owner, anchor.owner)
        self.assertIs(proof.owner.origin.view, source)
        binding, = proof.relation_bindings
        self.assertIs(binding.relation, relation)
        self.assertIs(binding.source, record.acts[0])
        self.assertIs(binding.target, record.acts[1])
        self.assertIs(binding.cue.evidence, relation.evidence)
        return head, ref, proof

    def check_rejected_competitor(self, anchor, bad, *, variant):
        source, good = anchor.result.view, anchor.record
        with self.subTest(variant=variant, stage="B1"):
            sources = AnalysisSources.capture(anchor.owner.origin, (bad,))
            decision = admit(source, sources, bad)
            self.assertTrue(decision.proof is None, decision.reason)
        for order, records in (("AB", (good, bad)), ("BA", (bad, good))):
            with self.subTest(variant=variant, stage="intake", order=order):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result, decisions = offer(source, records, self.snapshot)
                self.assert_intake(decisions, records, allowed=good)
                self.assertEqual((len(result.candidates), result.selected_indices, result.unknown),
                                 (1, (0,), good.unknown))
                self.assertEqual(len(result._sources._registrations()), 1)
                self.assert_partial(result, realize)
                winner, = result.candidates
                self.assertIs(winner.frames[0], good.frames[0])
                for retained, original in zip(winner.lexical_path, good.lexical_path, strict=True):
                    self.assertIs(retained, original)
                ref, = winner.references
                for retained, original in zip(ref.evidence, good.references[0].evidence, strict=True):
                    self.assertIs(retained, original)
                proof = result.plan._assessments[0].proof
                self.assertIs(proof.owner, result._sources.registered_owner(winner))
                self.assertIs(proof.resolve("owner.relations")[0], good.relations[0])
        with self.subTest(variant=variant, stage="unopposed"):
            with patch(REALIZER, wraps=assessment_clause) as realize:
                result, decisions = offer(source, (bad,), self.snapshot)
            self.assert_intake(decisions, (bad,))
            self.assert_no_candidate(result, realize)

    def test_nf_f01_coordinate_only_without_frozen_ownership_helpers(self):
        text = "เขาไม่ดี.ซซซ"
        source = view(text)
        self.assertEqual((source.raw, source.nfc), (text, text))
        for span, literal in (((8, 9), "."), ((9, 12), "ซซซ")):
            with self.subTest(span=span):
                evidence = source.span(*span)
                self.assertEqual((evidence.raw_span, evidence.nfc_span, evidence.mapping), (span, span, "EXACT"))
                self.assertEqual(source.raw[slice(*span)], literal)

    def test_nf_a01_public_roles_use_bundled_lexical_authority(self):
        for spec, first in product(FRAGMENTS, (False, True)):
            with self.subTest(role=spec.role, first=first):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    control = self.anchor(spec, first=first)
                self.assert_partial(control.result, realize)
                self.assert_fixture_authority(control, spec, self.snapshot)

    def test_nf_a02_relabelled_roles_fail_before_arbitration(self):
        for spec, alternate in zip(FRAGMENTS, (ORIGIN, THEME, DESTINATION), strict=True):
            anchor = self.anchor(spec)
            ref, = anchor.record.references
            bad = replace(anchor.record, references=(replace(ref, role=alternate.role),))
            self.check_rejected_competitor(anchor, bad, variant=f"{spec.role}/{alternate.role}")

    def test_nf_a03_missing_or_borrowed_predicate(self):
        for spec in FRAGMENTS:
            anchor, donor = self.anchor(spec), self.anchor(spec)
            kind = "VERB" if spec.role == "THEME" else "MOVE"
            head, foreign = anchor.edge(spec.predicate, kind), donor.edge(spec.predicate, kind)
            self.assertEqual(head, foreign)
            self.assertIs(head.entry, foreign.entry)
            self.assertIsNot(head.evidence, foreign.evidence)
            for label, replacement in (("missing", replace(head, entry=Entry("", "UNKNOWN", ""))),
                                       ("foreign instance", foreign)):
                bad = replace(anchor.record, lexical_path=tuple(replacement if edge is head else edge
                                                              for edge in anchor.record.lexical_path))
                self.check_rejected_competitor(anchor, bad, variant=f"{spec.role}/{label}")

    def test_nf_a04_direct_and_nested_argument_evidence_must_be_owned_and_complete(self):
        for spec in FRAGMENTS:
            anchor, donor = self.anchor(spec), self.anchor(spec)
            ref, = anchor.record.references
            foreign, = donor.record.references
            self.assertEqual(ref, foreign)
            self.assertGreater(len(ref.evidence), 1)
            self.assertIsNot(ref.evidence[0], foreign.evidence[0])
            self.assertIsNot(ref.phrase.parts[0].lexemes[0], foreign.phrase.parts[0].lexemes[0])
            edits = (("foreign spans", replace(ref, evidence=foreign.evidence)),
                     ("foreign constituent", replace(ref, phrase=foreign.phrase)),
                     ("missing argument", replace(ref, evidence=())),
                     ("incomplete argument", replace(ref, evidence=ref.evidence[:1])))
            for label, altered in edits:
                self.check_rejected_competitor(anchor, replace(anchor.record, references=(altered,)),
                                               variant=f"{spec.role}/{label}")

    def test_nf_a05_foreign_candidate_frame_act_and_relation(self):
        anchor, donor = self.anchor(THEME), self.anchor(THEME)
        source = anchor.result.view
        sources = anchor.result._sources
        selection = sources.select((anchor.record,))
        valid = proposal(anchor.owner)
        with self.subTest(stage="B1", variant="public owner"):
            self.assertIs(admit_assessment(source, selection, valid).proof.owner, anchor.owner)
        cases = (("frame", replace(valid, frame=donor.record.frames[0])),
                 ("endpoint", replace(valid, acts=(anchor.record.acts[0], donor.record.acts[1]))),
                 ("relation", replace(valid, relations=donor.record.relations)))
        for name, changed in cases:
            with self.subTest(stage="handoff", variant=name):
                self.assertIsNone(admit_assessment(source, selection, changed).proof)
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = _plan_assessment(source, selection, changed)
                self.assertEqual((result.strategy, result.basis, realize.call_count), ("ABSTAIN", (), 0))
        bad = replace(anchor.record, relations=donor.record.relations)
        self.check_rejected_competitor(anchor, bad, variant="foreign relation")

    def test_nf_a06_snapshotless_origin_cannot_register_or_realize(self):
        for spec in FRAGMENTS:
            anchor = self.anchor(spec)
            source, record = anchor.result.view, anchor.record
            origin = AnalysisOrigin(source, anchor.owner.origin.turn)
            sources = AnalysisSources.capture(origin, (record,))
            with self.subTest(role=spec.role, stage="public owner"):
                good = admit(source, anchor.result._sources, record)
                self.assertIs(good.proof.owner, anchor.owner)
            with self.subTest(role=spec.role, stage="intake"):
                owner = pilot._registered_reading(origin, record, record.lexical_path, set())
                self.assertTrue(owner is None, "An origin without snapshot binding cannot authorize intake")
            with self.subTest(role=spec.role, stage="B1"):
                deny = admit(source, sources, record)
                self.assertTrue(deny.proof is None, deny.reason)
            with self.subTest(role=spec.role, stage="handoff"):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = projection(source, (record,), record, sources)
                self.assertEqual((result.status, result.sufficiency.search, result.plan.strategy, realize.call_count),
                                 ("PARTIAL", "COMPLETE", "ABSTAIN", 0))

    def test_nf_h01_shared_partial_keeps_registered_owners_in_both_orders(self):
        parse = pilot.parse

        def duplicate(path, *args, **options):
            reading = parse(path, *args, **options)
            if any(record.references and any(frame.assessment is not None for frame in record.frames)
                   for record in reading):
                return (*reading, *parse(path, *args, **{**options, "clause_cache": None}))
            return reading

        with self.subTest(stage="actual grammar and registration"):
            with (patch.object(pilot, "parse", side_effect=duplicate),
                  patch(REALIZER, wraps=assessment_clause) as realize):
                anchor = self.anchor(THEME)
            self.assert_partial(anchor.result, realize)
            self.assert_fixture_authority(anchor, THEME, self.snapshot)
        registry = anchor.result._sources
        equivalents = tuple(owner for owner in registry._registrations()
                            if owner is not anchor.owner and owner.candidate == anchor.record
                            and owner.candidate.frames[0] is not anchor.record.frames[0])
        if not equivalents:
            raise FixtureError("A second equivalent owner must be registered from the genuine lattice in this Analysis")
        first, second = anchor.owner, equivalents[0]
        source = anchor.result.view
        self.assertIs(first.origin, second.origin)
        self.assertIsNot(first.identity, second.identity)
        for (label, owners), primary in product((("AB", (first, second)), ("BA", (second, first))), (first, second)):
            with self.subTest(stage="shared projection", order=label, primary_is_a=primary is first):
                records = tuple(owner.candidate for owner in owners)
                sources = AnalysisSources(registry.origin, owners)
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = projection(source, records, primary.candidate, sources)
                self.assert_partial(result, realize)
                self.assertEqual(result.unknown, primary.candidate.unknown)
                main, other = (admission.proof for admission in result.plan._assessments)
                self.assertIs(main.owner, primary)
                self.assertIs(other.owner, next(owner for owner in owners if owner is not primary))
                self.assertEqual(result.plan.basis, main.paths)
                for proof in (main, other):
                    self.assertIs(proof.frame, proof.owner.candidate.frames[0])
                    self.assertIs(proof.resolve("owner.relations")[0], proof.owner.candidate.relations[0])

    def test_nf_r06_equal_read_entry_with_and_without_bundled_complements(self):
        rows = tuple(row for resource in self.snapshot.resources for row in resource.complements
                     if row.predicate == "READ")
        resources = tuple(replace(resource, complements=tuple(row for row in resource.complements
                                                               if row.predicate != "READ"))
                          for resource in self.snapshot.resources)
        inactive = _build_snapshot(resources)
        self.assertTrue(rows)
        self.assertNotIn("READ", inactive.complements)
        self.assertNotEqual(self.snapshot.digest, inactive.digest)
        licensed, unlicensed = (knowledge.sense(THEME.sense)[0].entry for knowledge in (self.snapshot, inactive))
        self.assertEqual(licensed, unlicensed)
        self.assertIsNot(licensed, unlicensed)
        for first, reverse in product((False, True), repeat=2):
            order = (inactive, self.snapshot) if reverse else (self.snapshot, inactive)
            label = "BA" if reverse else "AB"
            trace = None
            for knowledge in order:
                with self.subTest(stage="public", first=first, order=label, active=knowledge is self.snapshot):
                    with patch(REALIZER, wraps=assessment_clause) as realize:
                        result = public(paired(THEME, first=first), knowledge)
                    if knowledge is inactive:
                        self.assertTrue(any(edge.entry is unlicensed for edge in result.lexemes))
                        self.assert_no_candidate(result, realize)
                    else:
                        self.assert_partial(result, realize)
                        authorized = fixture(result)
                        trace = self.assert_fixture_authority(authorized, THEME, self.snapshot)
            with self.subTest(stage="B1 trace", first=first, order=label):
                if trace is None:
                    raise FixtureError("The active snapshot must supply a genuine public proof for replay")
                head, ref, proof = trace
                public(paired(THEME, first=first), inactive)
                self.assertIs(proof.owner, authorized.owner)
                expected = {
                    "fragment.authority.snapshot": self.snapshot.digest,
                    "fragment.authority.predicate": head,
                    "fragment.authority.license": "COMPLEMENT",
                    "fragment.authority.valency": licensed.arguments,
                    "fragment.argument.reference": ref,
                }
                paths = (*expected, "fragment.authority.complements")
                actual, missing = {}, []
                for path in paths:
                    try:
                        actual[path] = proof.resolve(path)
                    except KeyError:
                        missing.append(path)
                self.assertFalse(missing, f"Expected RED: B1 cannot resolve owning READ authority: {missing}")
                for path, value in expected.items():
                    self.assertEqual(actual[path], value)
                self.assertIs(actual["fragment.authority.predicate"], head)
                self.assertIs(actual["fragment.argument.reference"], ref)
                used = actual["fragment.authority.complements"]
                self.assertTrue(used)
                self.assertTrue(all(any(row is owned for owned in rows) for row in used))

    def test_nf_c15_partial_focus_preserves_source_on_either_side(self):
        for first in (False, True):
            with self.subTest(stage="public", first=first):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    anchor = self.anchor(THEME, first=first)
                self.assert_partial(anchor.result, realize)
                self.assert_fixture_authority(anchor, THEME, self.snapshot)
                source, record = anchor.result.view, anchor.record
                self.assertEqual(source.raw, paired(THEME, first=first))
                self.assertEqual(source.nfc, source.raw.strip())
                self.assertEqual(tuple(pos for edge in record.lexical_path for pos in range(edge.start, edge.end)),
                                 tuple(range(len(source.nfc))))
                self.assertTrue(any(edge.entry.kind == "SPACE" for edge in record.lexical_path))
                self.assertEqual(source.nfc[slice(*record.relations[0].evidence.nfc_span)], ".")
            (start, end), = anchor.record.unknown
            piece = anchor.record.references[0].evidence[0]
            self.assertTrue(any(edge.entry.kind == "UNKNOWN" and edge.evidence is piece
                                for edge in anchor.record.lexical_path))
            left, right = piece.nfc_span
            self.assertTrue(start < left < right < end)
            cases = (("gap", ((start, left), (right, end))), ("truncated", ((start, left),)), ("deleted", ()))
            for label, unknown in cases:
                self.check_rejected_competitor(anchor, replace(anchor.record, unknown=unknown),
                                               variant=f"{'before' if first else 'after'}/{label}")

    def test_nf_c16_punctuation_controls_and_unassigned_tail(self):
        for suffix in ("!", "?"):
            with self.subTest(stage="public", punctuation=suffix):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = public(paired(THEME, first=True, punctuation=suffix), self.snapshot)
                if suffix == "!":
                    self.assert_partial(result, realize)
                    anchor = fixture(result)
                    self.assertEqual(anchor.record.lexical_path[-1].entry.kind, "PUNCTUATION")
                    self.assertIsNot(anchor.record.lexical_path[-1].evidence, anchor.record.relations[0].evidence)
                else:
                    realize.assert_not_called()
                    self.assertFalse(any(frame.assessment is not None and frame.modality == "ASSERTED"
                                         for frame in result.frames))
        first, second = self.anchor(THEME), self.anchor(THEME)
        source = view(first.result.view.raw.rstrip() + " ซซซ")
        graph, _ = build_lattice(source, pilot.Budget().max_edges, self.snapshot)
        offset = len(first.result.view.nfc)
        tail = []
        while offset < len(source.nfc):
            edge, = graph[offset]
            tail.append(edge)
            offset = edge.end
        self.assertEqual(tuple(edge.entry.kind for edge in tail), ("SPACE", "UNKNOWN", "UNKNOWN", "UNKNOWN"))
        self.assertLessEqual(max(act.span[1] for act in first.record.acts), tail[0].start)
        a, b = (replace(item.record, lexical_path=(*item.record.lexical_path, *tail)) for item in (first, second))
        for order, records in (("AB", (a, b)), ("BA", (b, a))):
            with self.subTest(stage="intake", order=order):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result, decisions = offer(source, records, self.snapshot)
                self.assert_intake(decisions, records)
                self.assert_no_candidate(result, realize)
