"""R35 contract oracles for independent counted ACQUIRE and proof ownership."""

from dataclasses import replace
from io import StringIO
import unittest

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.grammar import parse
from experiments.thai_pilot.knowledge import build_knowledge, read_resource
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import build_lattice, paths
from experiments.thai_pilot.model import SearchStage
from experiments.thai_pilot.orthography import view
from experiments.thai_pilot.planner import plan
from experiments.thai_pilot.sufficiency import independent_focus
from tests.test_thai_pilot_r30_graph import supplement


A1 = "เขาได้รถยนต์มาสองคัน"
FRAGMENT = "ฉันไปห้างมาสนุกมาก"
A2 = FRAGMENT + ". " + A1
A3 = "ผมไปร้านกาแฟมาเหนื่อยมาก. เมื่อวานเขาได้แมวมาสองพันตัว"
F9 = FRAGMENT + ". เขาได้ลามาสองตัว"
B512 = Budget(max_paths=512)

F9_RESOURCE = """{"type":"manifest","schema":"thai-lexical-kb.1","version":"r35.conflict.probe.1"}
{"type":"source","id":"R35_CONFLICT_PROBE","version":"1","license":"Project-authored","origin":"In-memory conflict probe","review":"SYNTHETIC"}
{"type":"lexeme","id":"r35.conflict.donkey","canonical":"ลา","kind":"NOUN","source":"R35_CONFLICT_PROBE"}
{"type":"sense","id":"r35.conflict.donkey.sense","lexeme":"r35.conflict.donkey","status":"GROUNDED","concept":"ลา"}
{"type":"form","surface":"ลา","sense":"r35.conflict.donkey.sense","register":"UNMARKED"}
{"type":"relation","concept":"ลา","relation":"IS_A","target":"สัตว์"}
"""
F7_RESOURCE = """{"type":"manifest","schema":"thai-lexical-kb.1","version":"test.r32"}
{"type":"source","id":"R32_TEST","version":"1","license":"Project-authored","origin":"Synthetic beverage subtype","review":"SYNTHETIC"}
{"type":"lexeme","id":"r32.drink","canonical":"น้ำกระเจี๊ยบทดลอง","kind":"NOUN","source":"R32_TEST"}
{"type":"sense","id":"r32.drink.sense","lexeme":"r32.drink","status":"GROUNDED","concept":"น้ำกระเจี๊ยบทดลอง"}
{"type":"form","surface":"น้ำกระเจี๊ยบทดลอง","sense":"r32.drink.sense","register":"UNMARKED"}
{"type":"relation","concept":"น้ำกระเจี๊ยบทดลอง","relation":"IS_A","target":"เครื่องดื่ม"}
"""


def with_resource(base, resource):
    return build_knowledge(read_resource(StringIO(resource)), base=base)


def focus_frame(candidate):
    frame, = (frame for frame in candidate.frames if frame.scope == "DIRECT")
    return frame


def choose(result):
    return tuple(result.candidates[i] for i in result.selected_indices)


def replace_focus(candidate, frame):
    focus = focus_frame(candidate)
    return replace(candidate, frames=tuple(frame if option is focus else option for option in candidate.frames))


def grammar_candidates(text, snapshot):
    # Reconstruct the typed inputs from the actual lattice and inference
    # edges. This is a unit fixture, never the F9 end-to-end entry point.
    observed = analyze(text, knowledge=snapshot, graph_profile="E",
                       conversation_foundation=True, budget=B512)
    lattice, _ = build_lattice(observed.view, B512.max_edges, snapshot)
    inferred = tuple(edge for edge in observed.lexemes if edge.inference is not None)
    for edge in inferred:
        lattice[edge.start] = (*lattice[edge.start], edge)
    readings = []
    for path in paths(lattice, len(observed.view.nfc), B512.max_paths):
        if sum(edge.inference is not None for edge in path) != 1:
            continue
        for reading in parse(path, None, B512.max_composition_steps, snapshot, acquisition_desire=True,
                             modal_scopes=True, compositional=True, pragmatic=True, clausal=True):
            if reading.graph_inferences and reading.unknown:
                readings.append(replace(reading, lexical_path=path))
    return observed.view, inferred, tuple(readings)


class R35ProofArbitrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = foundation_knowledge()
        cls.snapshot = with_resource(cls.base, F9_RESOURCE)

    def test_f3a_shared_proposition_is_available_to_typed_planner(self):
        source, _, readings = grammar_candidates(A3, self.base)
        self.assertEqual(len(readings), 2)
        self.assertNotEqual(readings[0].graph_inferences, readings[1].graph_inferences)
        (act, frames) = independent_focus(readings) or (None, ())
        self.assertEqual(tuple(frame.quantity for frame in frames), ((2000, "ตัว"),))
        other = view("ก" * len(source.nfc))
        response = plan(other, "PARTIAL", readings, frames, (act,), readings[0].unknown)
        self.assertEqual(response.strategy, "ACKNOWLEDGE_QUANTITY")
        self.assertIn("แมว 2000 ตัว", response.text)

    def test_f3b_typed_conflict_and_f3e_incomplete_search(self):
        from experiments.thai_pilot import _arbitrate_partial_acquisition
        _, (edge,), (graph,) = grammar_candidates(F9, self.snapshot)
        frame = focus_frame(graph)
        noun = replace(edge, inference=None, entry=replace(edge.entry, status="GROUNDED",
                                                           source="TYPED_CONTROL", sense_id="typed.llama"))
        lexical_path = tuple(noun if item is edge else item for item in graph.lexical_path)
        lexical_frame = replace(frame, argument_phrase=replace(frame.argument_phrase, head=noun))
        lexical = replace(replace_focus(graph, lexical_frame), lexical_path=lexical_path, graph_inferences=())
        complete = (SearchStage("GRAPH", "ROLE_INFERENCE", 1, 1),)
        self.assertEqual(_arbitrate_partial_acquisition((lexical, graph), (graph,), complete),
                         ("PARTIAL", (0, 1)))
        for updates in (
            {"actor": "SPEAKER"}, {"time": "PAST"}, {"polarity": "NEGATIVE", "negates": "PREDICATE"},
            {"modality": "POSSIBLE"}, {"quantity": (3, "ตัว")}, {"aspect": "PRIOR"},
        ):
            lexical_frame = replace(focus_frame(lexical), **updates)
            alternative = replace(replace_focus(lexical, lexical_frame), unknown=((7, 11),))
            for options in ((graph, alternative), (alternative, graph)):
                with self.subTest(updates=updates, graph_first=options[0] is graph):
                    status, selected = _arbitrate_partial_acquisition(options, (graph,), complete)
                    self.assertEqual((status, selected), ("AMBIGUOUS", (0, 1)))
                    response = plan(view("ก" * len(F9)), status, options, (), (), alternative.unknown)
                    self.assertTrue(response.strategy.startswith("CLARIFY"))
                    self.assertNotIn("ได้รับ", response.text)
        incomplete = (replace(complete[0], limit=True),)
        self.assertEqual(_arbitrate_partial_acquisition((lexical, graph), (graph,), incomplete), ("ABSTAIN", ()))

    def test_f3c_and_f3d_proof_ownership_and_validity(self):
        from experiments.thai_pilot import _arbitrate_partial_acquisition, _valid_graph_acquisition
        source, (edge,), (graph,) = grammar_candidates(A2, self.base)
        proof, = graph.graph_inferences
        frame = focus_frame(graph)

        def valid(candidate):
            return _valid_graph_acquisition(candidate, source, {id(edge)})

        self.assertTrue(valid(graph))
        complete = (SearchStage("GRAPH", "ROLE_INFERENCE", 1, 1),)
        changed_owner = replace(graph, unknown=((8, 11),))
        self.assertEqual(_arbitrate_partial_acquisition((changed_owner, graph), (graph,), complete),
                         ("PARTIAL", (1,)))
        other_sense = replace(edge, entry=replace(edge.entry, sense_id="unrelated"))
        alternate_path = tuple(other_sense if item is edge else item for item in graph.lexical_path)
        for name, bad in (
            ("candidate path", replace(graph, lexical_path=alternate_path)),
            ("clause", replace(graph, acts=tuple(replace(act, span=(0, 18)) if act.function == "SHARE" else act
                                                 for act in graph.acts))),
            ("predicate", replace_focus(graph, replace(frame, predicate="POSSESS"))),
            ("role", replace(graph, graph_inferences=(replace(proof, anchor=replace(proof.anchor, role="DESTINATION")),))),
            ("head", replace(graph, graph_inferences=(replace(proof, head_span=(20, 23)),))),
            ("quoted", replace_focus(graph, replace(frame, scope="QUOTED"))),
            ("hypothetical", replace_focus(graph, replace(frame, scope="HYPOTHETICAL"))),
            ("source", replace(graph, lexical_path=tuple(replace(edge, entry=replace(edge.entry, source="OTHER"))
                                                          if item is edge else item for item in graph.lexical_path))),
            ("taxonomy", replace(graph, graph_inferences=(replace(proof, path=proof.path[:-1]),))),
            ("dependency", replace(graph, relations=(replace(graph.relations[0],
                                                              qualifier="UNRESOLVED_DEPENDENCY"),))),
            ("unknown head", replace(graph, unknown=(proof.head_span,))),
        ):
            with self.subTest(name=name):
                self.assertFalse(valid(bad))

    def test_f10_no_proof_borrowing_in_same_clause(self):
        from experiments.thai_pilot import _arbitrate_partial_acquisition, _valid_graph_acquisition
        source, edges, (graph,) = grammar_candidates(F9, self.snapshot)
        observed = analyze(F9, knowledge=self.snapshot, graph_profile="E",
                           conversation_foundation=True, budget=B512)
        lexical, = (c for c in observed.candidates if not c.graph_inferences)
        borrowed = replace(lexical, graph_inferences=graph.graph_inferences)
        self.assertFalse(_valid_graph_acquisition(borrowed, source, {id(edge) for edge in edges}))
        complete = (SearchStage("GRAPH", "ROLE_INFERENCE", 1, 1),)
        self.assertEqual(_arbitrate_partial_acquisition((borrowed, lexical, graph), (graph,), complete),
                         ("AMBIGUOUS", (1, 2)))


class R35PilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = foundation_knowledge()
        cls.snapshot = with_resource(cls.base, F9_RESOURCE)

    def run_pilot(self, text, *, knowledge=None, budget=Budget()):
        return analyze(text, knowledge=knowledge or self.base, graph_profile="E",
                       conversation_foundation=True, budget=budget)

    def assert_state(self, result, status, search="COMPLETE"):
        self.assertEqual((result.status, result.sufficiency.search), (status, search))

    def test_f9_public_api_keeps_the_two_meanings_and_proof(self):
        self.assertEqual(self.snapshot.digest, "f67a19c3c5f5abf8b17be13522a02cbc47d2c7aa5b9412673970aed3c54b0452")
        result = self.run_pilot(F9, knowledge=self.snapshot, budget=B512)
        self.assert_state(result, "AMBIGUOUS")
        self.assertFalse(result.frames or result.graph_inferences)
        self.assertTrue(result.plan.strategy.startswith("CLARIFY"))
        self.assertNotIn("ได้รับ", result.plan.text)
        self.assertNotIn("สองตัว", result.plan.text)
        self.assertNotIn("2 ตัว", result.plan.text)
        self.assertFalse(any(stage.limit for stage in result.recovery))
        graph_stage, = (stage for stage in result.recovery if stage.stage == "GRAPH")
        self.assertGreaterEqual(graph_stage.readings, 1)
        readings = {focus_frame(c).object: c for c in choose(result)}
        self.assertEqual(set(readings), {"ลา", "ลามา"})
        lexical, graph = readings["ลา"], readings["ลามา"]
        for candidate in (lexical, graph):
            frame = focus_frame(candidate)
            self.assertEqual((frame.predicate, frame.scope, frame.actor, frame.quantity),
                             ("ACQUIRE", "DIRECT", "THIRD_PARTY", (2, "ตัว")))
            self.assertEqual(candidate.unknown, ((0, 11),))
            self.assertEqual(tuple(act.span for act in candidate.acts), ((11, 18), (20, 36)))
            self.assertEqual("".join(edge.surface for edge in candidate.lexical_path), F9)
            for edge in candidate.lexical_path:
                self.assertEqual(result.view.nfc[slice(*edge.evidence.nfc_span)], edge.surface)
                self.assertEqual(result.view.raw[slice(*edge.evidence.raw_span)], edge.surface)
        noun = focus_frame(lexical).argument_phrase.head
        self.assertEqual((noun.evidence.nfc_span, noun.entry.sense_id, focus_frame(lexical).aspect),
                         ((26, 28), "r35.conflict.donkey.sense", "PRIOR"))
        self.assertTrue(any(e.surface == "มา" and e.start == 28 and e.entry.concept == "PRIOR"
                            for e in lexical.lexical_path))
        self.assertFalse(lexical.graph_inferences)
        proof, = graph.graph_inferences
        edge, = (e for e in graph.lexical_path if e.inference)
        self.assertIs(edge.inference, proof)
        self.assertIs(focus_frame(graph).argument_phrase.head, edge)
        self.assertEqual((proof.evidence.raw_span, proof.evidence.nfc_span, proof.head_span),
                         ((26, 30), (26, 30), (23, 26)))
        self.assertEqual((proof.synset, proof.anchor.synset, proof.anchor.predicate, proof.anchor.role),
                         ("pwn:3.0:02437616-n", "pwn:3.0:00015388-n", "ACQUIRE", "THEME"))
        self.assertEqual(proof.path[-1].target, proof.anchor.synset)
        self.assertIsNone(focus_frame(graph).aspect)
        single = self.run_pilot("เขาได้ลามาสองตัว", knowledge=self.snapshot, budget=B512)
        self.assert_state(single, "SUPPORTED")
        self.assertFalse(any(stage.stage == "GRAPH" for stage in single.recovery))

    def test_f10_scope_predicate_clause_classifier_and_budget(self):
        for text, scope in (
            ("เขาพูดว่า“เขาได้ลามาสองตัว”", "QUOTED"),
            ("ถ้าเขาได้ลามาสองตัว เขาจะดีใจมาก", "HYPOTHETICAL"),
        ):
            with self.subTest(scope=scope):
                result = self.run_pilot(text, knowledge=self.snapshot, budget=B512)
                self.assertEqual([f.scope for f in result.frames if f.predicate == "ACQUIRE"], [scope])
                self.assertFalse(result.graph_inferences or any(edge.inference for edge in result.lexemes))
                self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_SCOPED")
        for text in (F9.replace("ได้", "มี"), "เขาได้ลามา. ผมมีแมวสองตัว"):
            with self.subTest(text=text):
                result = self.run_pilot(text, knowledge=self.snapshot, budget=B512)
                self.assert_state(result, "UNSUPPORTED")
                proofs = [edge.inference for edge in result.lexemes if edge.inference]
                self.assertEqual({p.anchor.predicate for p in proofs}, {"POSSESS"})
                self.assertFalse(result.frames or result.graph_inferences)
        wrong = self.run_pilot(F9.replace("สองตัว", "สองคัน"), knowledge=self.snapshot, budget=B512)
        self.assert_state(wrong, "UNSUPPORTED")
        self.assertFalse(wrong.frames or any(edge.inference for edge in wrong.lexemes))
        low = self.run_pilot(F9, knowledge=self.snapshot, budget=replace(B512, max_graph_steps=1))
        self.assert_state(low, "ABSTAIN", "INCOMPLETE")
        self.assertFalse(low.selected_indices or low.frames or low.graph_inferences)
        self.assertIn("GRAPH_CAPACITY_LIMIT", low.issues)

    def test_f1_f4_f6_and_f10_independent_and_dependent_unknowns(self):
        self.assert_state(self.run_pilot(A1), "SUPPORTED")
        for text in (A2, A2.replace("สอง", "2"), A2.replace(". ", "."), A1 + ". " + FRAGMENT):
            with self.subTest(text=text):
                result = self.run_pilot(text)
                self.assert_state(result, "PARTIAL")
                self.assertEqual(tuple(r.qualifier for r in result.relations), ("INDEPENDENT",))
                frame = focus_frame(result)
                self.assertEqual((frame.object, frame.quantity, frame.aspect, frame.time, frame.actor),
                                 ("รถยนต์", (2, "คัน"), "PRIOR", None, "THIRD_PARTY"))
                self.assertEqual([(f.actor, f.time) for f in result.frames if f.predicate == "FEEL"], [(None, None)])
                self.assertEqual(len(result.graph_inferences), 1)
                self.assertTrue(result.unknown)
                self.assertIn("รถยนต์ 2 คัน", result.plan.text)
        for text in ("เขาได้รถยนต์ซอกแซกมาสองคัน", "เขาได้รถยนต์มาซอกแซกสองคัน",
                     A2.replace(". ", "แต่"), A2.replace(".", ","), A2.replace(A1, "เขาดื่มน้ำอัดลม")):
            with self.subTest(text=text):
                result = self.run_pilot(text)
                self.assert_state(result, "UNSUPPORTED")
                self.assertFalse(result.frames or result.graph_inferences)
        result = self.run_pilot(A2.replace(". ", "แล้ว"), budget=replace(B512, max_spelling_steps=65536))
        self.assert_state(result, "UNSUPPORTED")
        self.assertFalse(result.frames or result.graph_inferences)
        for text, budget in ((A3, Budget()), (A2, Budget(max_graph_steps=1))):
            result = self.run_pilot(text, budget=budget)
            self.assert_state(result, "ABSTAIN", "INCOMPLETE")
            self.assertFalse(result.selected_indices or result.frames or result.graph_inferences)

    def test_f2_f5_two_proofs_and_event_time_survive(self):
        for text, time in (
            (A3, "PAST"),
            ("เมื่อวานเขาได้แมวมาสองพันตัว. ผมไปร้านกาแฟมาเหนื่อยมาก", "PAST"),
            ("เขาได้แมวมาสองพันตัว. ผมไปร้านกาแฟมาเหนื่อยมาก", None),
        ):
            with self.subTest(text=text):
                result = self.run_pilot(text, budget=B512)
                self.assert_state(result, "PARTIAL")
                self.assertFalse(result.graph_inferences)
                candidates = choose(result)
                self.assertEqual(len(candidates), 2)
                proofs = []
                for candidate in candidates:
                    proof, = candidate.graph_inferences
                    proofs.append(proof.synset)
                    frame = focus_frame(candidate)
                    self.assertEqual((frame.object, frame.quantity, frame.time, frame.aspect),
                                     ("แมว", (2000, "ตัว"), time, "PRIOR"))
                    self.assertEqual([text[slice(*e.raw_span)] for e in frame.evidence if
                                      result.view.nfc[slice(*e.nfc_span)] == "เมื่อวาน"],
                                     ["เมื่อวาน"] if time else [])
                    self.assertEqual([f.time for f in candidate.frames if f.predicate == "FEEL"], [None])
                self.assertEqual(set(proofs), {"pwn:3.0:02121620-n", "pwn:3.0:02121808-n"})
                self.assertEqual(result.plan.strategy, "ACKNOWLEDGE_QUANTITY")
                self.assertEqual("เมื่อวาน" in result.plan.text, bool(time))
                self.assertIn("แมว 2000 ตัว", result.plan.text)

    def test_f7_and_f8_resource_only_transfer(self):
        extended = with_resource(self.base, F7_RESOURCE)
        self.assertEqual(extended.digest, "9f91a96d23e993ec5ee29302f71016d1933f351ada1ae6345e00328305170896")
        report, gap = "เขาได้น้ำกระเจี๊ยบทดลองมาสองขวด", "ผมไปร้อยเอ็ดมาสนุกมาก"
        budget = Budget(max_paths=1024, max_spelling_steps=65536)
        for text in (report + ". " + gap, gap + ". " + report):
            before, during, after = (self.run_pilot(text, knowledge=k, budget=budget)
                                     for k in (self.base, extended, self.base))
            self.assert_state(before, "UNSUPPORTED")
            self.assertEqual(before, after)
            self.assert_state(during, "PARTIAL")
            self.assertEqual(focus_frame(during).quantity, (2, "ขวด"))
            self.assertTrue(any(rel.target == "เครื่องดื่ม" for rel in during.concept_evidence))
            self.assertFalse(during.graph_inferences)
            for control in (text.replace("ขวด", "คัน"), f"เขาพูดว่า“{text}”"):
                result = self.run_pilot(control, knowledge=extended, budget=budget)
                self.assertFalse(any(f.predicate == "ACQUIRE" and f.scope == "DIRECT" for f in result.frames))
        observed = supplement(self.base, "LEXICAL_ONLY", ("แมว", "รถยนต์", "โกโก้", "น้ำอัดลม", "กำไร"))
        self.assertEqual(observed.digest, "0ccf1cdc5cd21038026da781cb0468e694d434bcae7363eaeddc76559ccf8fd1")
        for text, budget in ((A2, Budget()), (A3, B512)):
            before, during, after = (self.run_pilot(text, knowledge=k, budget=budget)
                                     for k in (self.base, observed, self.base))
            self.assertEqual(before, after)
            self.assert_state(during, "PARTIAL")
            self.assertEqual((before.plan, before.unknown), (during.plan, during.unknown))
            self.assertEqual(tuple(c.graph_inferences for c in choose(before)),
                             tuple(c.graph_inferences for c in choose(during)))

    def test_publication_keeps_accepted_plan_and_memory_boundaries(self):
        def failed_flush():
            raise OSError("test flush failure")

        start = new_session("r35-publication")
        for text, knowledge, strategy in ((A2, self.base, "ACKNOWLEDGE_QUANTITY"),
                                           (F9, self.snapshot, "CLARIFY_PHRASE")):
            for failure in (None, "short", "flush"):
                with self.subTest(text=text, failure=failure):
                    sink = StringIO()
                    turn = step(start, text, knowledge=knowledge,
                                write=(lambda _: 0) if failure == "short" else sink.write,
                                flush=failed_flush if failure == "flush" else sink.flush)
                    self.assertEqual(turn.publication, "PUBLICATION_UNCONFIRMED" if failure else "PUBLISHED")
                    self.assertEqual((turn.strategy, turn.text), (strategy, turn.analysis.plan.text))
                    self.assertEqual(sink.getvalue(), "" if failure == "short" else turn.text)
                    self.assertIs(turn.state.memory, start.memory)
                    self.assertIsNone(turn.memory_proposal)
