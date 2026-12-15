"""Test-first P0 oracles. See the supplement matrix for fixture provenance."""

from dataclasses import replace
from io import StringIO
from itertools import product
from unicodedata import normalize
from unittest import TestCase
from unittest.mock import patch

import experiments.thai_pilot as pilot
from experiments.thai_pilot.assessment_binding import AssessmentProposal, admit_assessment
from experiments.thai_pilot.knowledge import Form, Resource, Sense, Source, Word, _build_snapshot, read_resource
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.realization import assessment_clause
from experiments.thai_pilot.resources import Entry
from experiments.thai_pilot.source_binding import AnalysisOrigin, AnalysisSources

from . import test_thai_pilot_r36_s2_grammar_composition as grammar_matrix
from .test_thai_pilot_r36_s2_evidence_repair import project


FOCUS = "เขาไม่ดี"
FRAGMENTS = (
    ("ผมไปปุ้ม มา", "DESTINATION", "ไป", "MOVE", "DESTINATION"),
    ("ผมมาจากปุ้มแล้ว", "ORIGIN", "มา", "MOVE", "ORIGIN"),
    ("ผมอ่านปุ้มมา", "THEME", "อ่าน", "VERB", "READ"),
)
REALIZER = "experiments.thai_pilot.planner.assessment_clause"


class FixtureError(Exception):
    """The input preparation itself did not meet the frozen test preconditions."""


def analyze(text, **kwargs):
    return grammar_matrix.public(text, graph_profile="A", **kwargs)


def paired(fragment, *, fragment_first=False, spaced=False):
    left, right = (fragment, FOCUS) if fragment_first else (FOCUS, fragment)
    return f"  {left}  .   {right}  " if spaced else f"{left}. {right}"


def real_anchor(fragment=FRAGMENTS[0][0], *, fragment_first=False, spaced=False, knowledge=None):
    result = analyze(paired(fragment, fragment_first=fragment_first, spaced=spaced), knowledge=knowledge)
    if (result.status != "PARTIAL" or len(result.selected_indices) != 1
            or len(result.frames) != 1 or len(result.unknown) != 1 or len(result.relations) != 1):
        raise FixtureError(f"Real lexical anchor unavailable: {result.status}, {result.issues}")
    record = result.candidates[result.selected_indices[0]]
    if len(record.references) != 1 or len(record.acts) != 2:
        raise FixtureError("Real lexical anchor lacks its reference or endpoints")
    return result, record


def owned_edge(record, surface, kind):
    start, end = next(act.span for act in record.acts if act.function == "PARTIAL_ARGUMENT")
    edges = tuple(edge for edge in record.lexical_path
                  if edge.surface == surface and edge.entry.kind == kind and start <= edge.start < edge.end <= end)
    if len(edges) != 1:
        raise FixtureError(f"Expected one owned fragment edge for {surface!r}/{kind}, got {len(edges)}")
    return edges[0]


def with_edge(record, old, new=None):
    index = next(i for i, edge in enumerate(record.lexical_path) if edge is old)
    replacement = () if new is None else (new,)
    path = (*record.lexical_path[:index], *replacement, *record.lexical_path[index + 1:])
    return replace(record, lexical_path=path)


def unground(edge):
    return replace(edge, entry=Entry("", "UNKNOWN", ""))


def with_role(record, role):
    ref, = record.references
    return replace(record, references=(replace(ref, role=role),))


def without_fragment(record):
    state, = (act for act in record.acts if act.function == "STATE")
    return replace(record, acts=(state,), unknown=(), relations=())


def offer(source, records, *, knowledge=None):
    """Inject parser outputs at intake, retaining downstream validation and arbitration."""
    readings = {}
    for record in records:
        _, items = readings.setdefault(id(record.lexical_path), (record.lexical_path, []))
        items.append(record)
    paths = tuple(path for path, _ in readings.values())

    def grammar(path, *_args, **options):
        # Each record is already composed. Recovery must not re-offer the same fixture.
        if options.get("clausal") or options.get("reattach"):
            return ()
        return tuple(readings[id(path)][1])

    with (patch.object(pilot, "view", return_value=source),
          patch.object(pilot, "paths", return_value=paths),
          patch.object(pilot, "parse", side_effect=grammar)):
        return analyze(source.raw, knowledge=knowledge)


def direct_admission(source, record, *, registry=None):
    # A native control must reuse the analyzer's exact owner and origin.
    if registry is None:
        sources = AnalysisSources.capture(AnalysisOrigin(source, None), (record,))
    elif registry.registered_owner(record) is None:
        sources = AnalysisSources.capture(registry.origin, (record,))
    else:
        sources = registry
    owner = sources.registered_owner(record)
    boundary = next((rel for rel in record.relations if rel.qualifier == "INDEPENDENT"), None)
    proposal = AssessmentProposal(owner, record.frames[0], record.acts, record.relations, boundary)
    return admit_assessment(source, sources.select((record,)), proposal)


def valency_snapshots():
    source = Source("p0.test", "1", "test-fixture", "P0 valency control", "SYNTHETIC")
    word = Word("p0.lum", "ลูม", "VERB", source.id)
    sense = Sense("p0.lum.verb", word.id, "GROUNDED", "P0_TEST_VERB", arguments=("ACTOR",))
    off = Resource("1", (source,), (word,), (sense,), (Form("ลูม", sense.id, "UNMARKED"),), (), (), ())
    on = replace(off, senses=(replace(sense, arguments=("ACTOR", "THEME_REQUIRED")),))
    resources = tuple(read_resource(StringIO(resource.to_jsonl())) for resource in (off, on))
    base = foundation_knowledge()
    return tuple(_build_snapshot((*base.resources, resource)) for resource in resources)


class FragmentContractAssertions:
    def assert_verdict(self, result, status):
        self.assertEqual((result.status, result.sufficiency.search), (status, "COMPLETE"))

    def assert_accepted(self, result, realize):
        self.assert_verdict(result, "PARTIAL")
        self.assertEqual(tuple(map(grammar_matrix.meaning, result.frames)),
                         (grammar_matrix.quality("THIRD_PARTY", "NEGATIVE"),))
        self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
        frame, = result.frames
        admission, *_ = result.plan._assessments
        self.assertEqual(admission.reason, "ACCEPTED")
        proof = admission.proof
        self.assertIs(proof.frame, frame)
        self.assertIs(proof.owner.origin.view, result.view)
        self.assertEqual(proof.clause.function, "STATE")
        self.assertEqual(proof.resolve("assessment.evidence_refs.subject").entry.concept, "THIRD_PARTY")
        self.assertEqual(proof.resolve("assessment.evidence_refs.negation").entry.concept, "NEGATIVE")
        self.assertEqual(proof.resolve("assessment.evidence_refs.quality").entry.sense_id, "s.127")
        realize.assert_called_once()
        self.assertIs(realize.call_args.args[0], frame)

    def assert_no_candidate(self, result, realize):
        self.assertEqual(
            (result.status, result.sufficiency.search, len(result.candidates), result.selected_indices,
             len(result.frames), result.plan.strategy, result.plan.basis, realize.call_count),
            ("UNSUPPORTED", "COMPLETE", 0, (), 0, "UNSUPPORTED", (), 0),
        )

    def assert_rejected(self, decision):
        self.assertTrue(decision.proof is None, f"B1 admitted invalid evidence: {decision.reason}")

    def check_mutation(self, anchor, good, bad, *, variant="default", knowledge=None):
        source, registry = anchor.view, anchor._sources
        with self.subTest(variant=variant, stage="B1"):
            positive = direct_admission(source, good, registry=registry)
            if positive.proof is None or positive.proof.owner.candidate is not good:
                raise FixtureError(f"Unmutated control could not enter B1: {positive.reason}")
            self.assertIs(positive.proof.owner, registry.registered_owner(good))
            self.assert_rejected(direct_admission(source, bad, registry=registry))
        for order, offered in (("AB", (good, bad)), ("BA", (bad, good))):
            with self.subTest(variant=variant, stage="intake", order=order):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = offer(source, offered, knowledge=knowledge)
                self.assertEqual((len(result.candidates), result.selected_indices, result.status),
                                 (1, (0,), "PARTIAL"), (result.status, result.issues))
                self.assertEqual(len(result._sources._registrations()), 1, "An invalid equivalent owner was retained")
                self.assert_accepted(result, realize)
                record, = result.candidates
                for retained, original in zip(record.lexical_path, good.lexical_path, strict=True):
                    self.assertIs(retained, original)
                self.assertEqual(record.references, good.references)
                for retained, original in zip(record.references[0].evidence, good.references[0].evidence, strict=True):
                    self.assertIs(retained, original)
                self.assertEqual((record.unknown, result.unknown), (good.unknown, good.unknown))
                proof = result.plan._assessments[0].proof
                self.assertIs(proof.owner, result._sources.registered_owner(record))
                self.assertIs(proof.resolve("owner.relations")[0], good.relations[0])
        with self.subTest(variant=variant, stage="intake", order="B"):
            with patch(REALIZER, wraps=assessment_clause) as realize:
                result = offer(source, (bad,), knowledge=knowledge)
            self.assert_no_candidate(result, realize)

    def check_handoff(self, source, records, projected, *, accepted=False, sources=None):
        if sources is None:
            sources = AnalysisSources.capture(AnalysisOrigin(source, None), records)
        with patch(REALIZER, wraps=assessment_clause) as realize:
            result = project(source, records, projected, sources=sources, status="PARTIAL",
                             indices=tuple(range(len(records))))
        self.assert_verdict(result, "PARTIAL")
        if accepted:
            self.assert_accepted(result, realize)
            self.assertEqual(result.unknown, projected.unknown)
            proofs = tuple(admission.proof for admission in result.plan._assessments)
            primary = sources.registered_owner(projected)
            self.assertIs(proofs[0].owner, primary)
            self.assertIs(proofs[0].frame, projected.frames[0])
            self.assertEqual(result.plan.basis, proofs[0].paths)
            self.assertEqual(len(proofs), len(records))
            for proof, owner in zip(proofs, (primary, *(owner for owner in sources.owners if owner is not primary)),
                                    strict=True):
                self.assertIs(proof.owner, owner)
                self.assertIs(proof.resolve("owner.relations")[0], owner.candidate.relations[0])
        else:
            self.assertEqual((result.plan.strategy, result.plan.basis, realize.call_count), ("ABSTAIN", (), 0))
            self.assertTrue(result.plan._assessments)
            self.assertTrue(any(item.proof is None for item in result.plan._assessments))

    def assert_partial_source(self, result, fragment, role, predicate, kind, concept):
        selected, = result.selected_indices
        record = result.candidates[selected]
        ref, = record.references
        unknown, = record.unknown
        self.assertEqual((ref.role, ref.status, ref.phrase.head), (role, "UNRESOLVED", None))
        self.assertEqual(result.unknown, (unknown,))
        evidence = result.view.span(*unknown)
        self.assertEqual(result.view.nfc[slice(*unknown)], normalize("NFC", fragment))
        self.assertEqual(result.view.raw[slice(*evidence.raw_span)], fragment)
        head = owned_edge(record, predicate, kind)
        self.assertEqual((head.entry.status, head.entry.concept), ("GROUNDED", concept))
        self.assertTrue(head.entry.sense_id)
        origin_cues = tuple(edge for edge in record.lexical_path
                            if edge.entry.kind == "ORIGIN" and unknown[0] <= edge.start < edge.end <= unknown[1])
        self.assertEqual(len(origin_cues), int(role == "ORIGIN"))
        self.assertTrue(any(edge.entry.kind == "ASPECT" and edge.entry.concept in ("PRIOR", "COMPLETED")
                            and ref.evidence[-1].nfc_span[1] <= edge.start < edge.end <= unknown[1]
                            for edge in record.lexical_path))
        for piece in ref.evidence:
            self.assertTrue(any(edge.evidence is piece for edge in record.lexical_path))
            self.assertLessEqual(head.end, piece.nfc_span[0])
        admission, = result.plan._assessments
        proof = admission.proof
        self.assertIs(proof.owner, result._sources.registered_owner(record))
        link, = proof.relation_bindings
        relation, = record.relations
        self.assertEqual(grammar_matrix.relation_shape(relation), grammar_matrix.INDEPENDENT)
        self.assertIs(link.relation, relation)
        self.assertIs(link.source, record.acts[0])
        self.assertIs(link.target, record.acts[1])
        self.assertIs(link.cue.evidence, relation.evidence)
        self.assertTrue(any(edge is link.cue for edge in record.lexical_path))
        self.assertTrue(unknown[1] <= link.cue.start or link.cue.end <= unknown[0])
        return head


class P0FragmentContractTests(FragmentContractAssertions, TestCase):
    def test_p0_a01_public_role_authority(self):
        for spec, first in product(FRAGMENTS, (False, True)):
            with self.subTest(role=spec[1], fragment_first=first):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = analyze(paired(spec[0], fragment_first=first))
                self.assert_accepted(result, realize)
                self.assert_partial_source(result, *spec)

    def test_p0_a02_ungrounded_predicate(self):
        anchor, good = real_anchor()
        head = owned_edge(good, "ไป", "MOVE")
        self.check_mutation(anchor, good, with_edge(good, head, unground(head)))

    def test_p0_a03_missing_predicate_evidence(self):
        anchor, good = real_anchor()
        self.check_mutation(anchor, good, with_edge(good, owned_edge(good, "ไป", "MOVE")))

    def test_p0_a04_reference_without_fragment(self):
        anchor, good = real_anchor()
        self.check_mutation(anchor, good, without_fragment(good))

    def test_p0_a05_swap_all_roles(self):
        roles = tuple(spec[1] for spec in FRAGMENTS)
        for fragment, role, *_ in FRAGMENTS:
            anchor, good = real_anchor(fragment)
            for alternate in (value for value in roles if value != role):
                self.check_mutation(anchor, good, with_role(good, alternate), variant=f"{role}/{alternate}")

    def test_p0_a06_borrowed_predicate_and_relation(self):
        anchor, good = real_anchor()
        _, peer = real_anchor()
        head = owned_edge(good, "ไป", "MOVE")
        borrowed = owned_edge(peer, "ไป", "MOVE")
        ref, = good.references
        self.assertEqual(borrowed.evidence, head.evidence)
        self.assertIsNot(borrowed.evidence, head.evidence)
        self.assertEqual(peer.relations, good.relations)
        self.assertIsNot(peer.relations[0], good.relations[0])
        self.check_mutation(anchor, good, replace(good, references=(
            replace(ref, evidence=(borrowed.evidence, *ref.evidence)),)), variant="predicate")
        self.check_mutation(anchor, good, replace(good, relations=peer.relations), variant="relation")

    def test_p0_a07_construction_requires_its_cues(self):
        cases = ((FRAGMENTS[0][0], "มา", "ASPECT"), (FRAGMENTS[1][0], "จาก", "ORIGIN"))
        for fragment, surface, kind in cases:
            anchor, good = real_anchor(fragment)
            cue = owned_edge(good, surface, kind)
            self.check_mutation(anchor, good, with_edge(good, cue, unground(cue)), variant=kind)

    def test_p0_r01_resource_only_theme_valency(self):
        inactive, active = valency_snapshots()
        self.assertNotEqual(inactive.digest, active.digest)
        off, = inactive.sense("p0.lum.verb")
        on, = active.sense("p0.lum.verb")
        self.assertEqual(replace(on.entry, arguments=("ACTOR",)), off.entry)
        self.assertEqual(on.entry.arguments, ("ACTOR", "THEME_REQUIRED"))
        fragment = "ผมลูมปุ้มมา"
        for first, reverse in product((False, True), repeat=2):
            snapshots = ((True, active), (False, inactive)) if reverse else ((False, inactive), (True, active))
            for licensed, knowledge in snapshots:
                with self.subTest(fragment_first=first, snapshot_order="AB" if reverse else "BA", licensed=licensed):
                    with patch(REALIZER, wraps=assessment_clause) as realize:
                        result = analyze(paired(fragment, fragment_first=first), knowledge=knowledge)
                    self.assertTrue(any(edge.entry is (on.entry if licensed else off.entry) for edge in result.lexemes))
                    if licensed:
                        self.assert_accepted(result, realize)
                        head = self.assert_partial_source(result, fragment, "THEME", "ลูม", "VERB", "P0_TEST_VERB")
                        self.assertIs(head.entry, on.entry)
                    else:
                        self.assert_no_candidate(result, realize)

    def test_p0_c01_shortened_unknown(self):
        anchor, good = real_anchor()
        (start, _), = good.unknown
        head = owned_edge(good, "ไป", "MOVE")
        self.check_mutation(anchor, good, replace(good, unknown=((start, head.end),)))

    def test_p0_c02_internal_spacing(self):
        fragment, *spec = FRAGMENTS[0]
        text = paired(fragment, fragment_first=True, spaced=True)
        with self.subTest(stage="public"):
            with patch(REALIZER, wraps=assessment_clause) as realize:
                result = analyze(text)
            self.assert_accepted(result, realize)
            self.assert_partial_source(result, fragment, *spec)
            self.assertEqual(result.view.raw, text)
        anchor, good = real_anchor(fragment, fragment_first=True, spaced=True)
        (start, end), = good.unknown
        inner_space = anchor.view.nfc.index(" ", start, end)
        self.check_mutation(anchor, good, replace(good, unknown=((start, inner_space),)), variant="after internal space")

    def test_p0_c03_removed_unknown_record_and_interior(self):
        anchor, good = real_anchor()
        (start, end), = good.unknown
        ref, = good.references
        left, right = ref.evidence[0].nfc_span
        for label, unknown in (("empty", ()), ("interior", ((start, left), (right, end)))):
            self.check_mutation(anchor, good, replace(good, unknown=unknown), variant=label)

    def test_p0_c04_unknown_overlaps_boundary(self):
        anchor, good = real_anchor()
        _, end = good.unknown[0]
        start, _ = good.relations[0].evidence.nfc_span
        self.check_mutation(anchor, good, replace(good, unknown=((start, end),)))

    def test_p0_c05_orphan_role_without_act_or_reference(self):
        anchor, good = real_anchor()
        frame, = good.frames
        altered = replace(frame, requested_role=good.references[0].role)
        self.check_mutation(anchor, good, replace(without_fragment(good), frames=(altered,), references=()))

    def test_p0_c06_incomplete_raw_lexical_mapping(self):
        anchor, good = real_anchor()
        actor = owned_edge(good, "ผม", "PERSON")
        start, end = actor.evidence.raw_span
        short = replace(actor.evidence, raw_span=(start + 1, end))
        self.check_mutation(anchor, good, with_edge(good, actor, replace(actor, evidence=short)))

    def test_p0_c07_raw_positions_missing_inside_unchanged_bounds(self):
        fragment, *spec = FRAGMENTS[0]
        fragment = fragment.replace("ปุ้ม", "ปุ้ม")
        with self.subTest(stage="public"):
            with patch(REALIZER, wraps=assessment_clause) as realize:
                result = analyze(paired(fragment, spaced=True))
            self.assert_accepted(result, realize)
            self.assert_partial_source(result, fragment, *spec)
            self.assertEqual(result.view.span(*result.unknown[0]).mapping, "COVERING")
        anchor, record = real_anchor(fragment, spaced=True)
        source = anchor.view
        ref = record.references[0]
        covering = tuple(piece for piece in ref.evidence if piece.mapping == "COVERING")
        if len(covering) != 1 or covering[0].raw_span[1] - covering[0].raw_span[0] < 3:
            raise FixtureError("Expected a covering lexical span with an interior RAW position")
        piece, = covering
        omitted = piece.raw_span[0] + 1
        broken = replace(source, _sources=tuple(tuple(pos for pos in group if pos != omitted)
                                                for group in source._sources))
        if broken.span(*piece.nfc_span) != piece or broken.span(*record.unknown[0]) != source.span(*record.unknown[0]):
            raise FixtureError("The mutation must preserve bounding Evidence")
        with self.subTest(stage="B1"):
            self.assert_rejected(direct_admission(broken, record))
        _, peer = real_anchor(fragment, spaced=True)
        orders = (("B", (record,)), ("AB", (record, peer)), ("BA", (peer, record)))
        for order, offered in orders:
            with self.subTest(stage="intake", order=order):
                with patch(REALIZER, wraps=assessment_clause) as realize:
                    result = offer(broken, offered)
                self.assert_no_candidate(result, realize)
        with self.subTest(stage="handoff"):
            self.check_handoff(broken, (record,), record)

    def test_p0_c08_synthetic_unicode_known_answers(self):
        source = view(" e\u0301 \u0344 ")
        self.assertEqual((source.raw, source.nfc), (" e\u0301 \u0344 ", "é \u0308\u0301"))
        for span, raw, mapping in (((0, 1), (1, 3), "COVERING"), ((2, 4), (4, 5), "COVERING"),
                                   ((2, 3), None, "UNAVAILABLE"), ((3, 4), None, "UNAVAILABLE")):
            with self.subTest(nfc=span):
                evidence = source.span(*span)
                self.assertEqual((evidence.raw_span, evidence.mapping), (raw, mapping))

    def test_p0_h01_required_handoff_records(self):
        anchor, record = real_anchor()
        source = anchor.view
        with self.subTest(stage="real_injected_positive"):
            with patch(REALIZER, wraps=assessment_clause) as realize:
                result = offer(source, (record,))
            self.assert_accepted(result, realize)
            self.assert_partial_source(result, *FRAGMENTS[0])
            self.check_handoff(source, (record,), record, accepted=True, sources=anchor._sources)
        state, = (act for act in record.acts if act.function == "STATE")
        for change in ({"relations": ()}, {"acts": (state,)}, {"unknown": ()}):
            with self.subTest(missing=next(iter(change))):
                self.check_handoff(source, (record,), replace(record, **change), sources=anchor._sources)

    def test_p0_h02_handoff_cannot_restore_rejected_authority_or_coverage(self):
        anchor, good = real_anchor()
        source = anchor.view
        _, peer = real_anchor()
        for baseline, scope in ((good, "sole_owner"), (peer, "selected_peer")):
            head = owned_edge(baseline, "ไป", "MOVE")
            start, _ = baseline.unknown[0]
            mutations = (("role", with_role(baseline, "ORIGIN")),
                         ("unknown", replace(baseline, unknown=((start, head.end),))),
                         ("predicate", with_edge(baseline, head)))
            for defect, bad in mutations:
                orders = (("B", (bad,)),) if scope == "sole_owner" else (("AB", (good, bad)), ("BA", (bad, good)))
                for order, records in orders:
                    with self.subTest(defect=defect, order=order):
                        self.check_handoff(source, records, bad if scope == "sole_owner" else good)

    def test_p0_h03_shared_partial_keeps_fixed_owner(self):
        parse = pilot.parse

        def equivalent_readings(path, *args, **options):
            records = parse(path, *args, **options)
            if any(record.references and any(frame.assessment for frame in record.frames) for record in records):
                records = (*records, *parse(path, *args, **{**options, "clause_cache": None}))
            return records

        with patch.object(pilot, "parse", side_effect=equivalent_readings):
            anchor, good = real_anchor()
        source = anchor.view
        peer, = (owner.candidate for owner in anchor._sources._registrations()
                 if owner.candidate == good and owner.candidate.frames[0] is not good.frames[0])
        self.assertIsNot(good.frames[0], peer.frames[0])
        self.assertEqual(good.frames, peer.frames)
        for order, records in (("AB", (good, peer)), ("BA", (peer, good))):
            with self.subTest(order=order):
                sources = AnalysisSources.capture(anchor._sources.origin, records)
                self.check_handoff(source, records, good, accepted=True, sources=sources)
