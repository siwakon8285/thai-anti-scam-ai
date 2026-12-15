"""Controlled public-session contrasts for bounded lexical preservation."""

from dataclasses import asdict, replace
from io import StringIO
from pathlib import Path
import json
import sys
import unittest
from unittest.mock import patch

from experiments import thai_pilot as engine
from experiments.thai_pilot import experimental_context as pilot
from experiments.thai_pilot.vocabulary import Vocabulary


GROUPS = {
    "boundaries": ("หมา", "หมาผม", "พาหมา", "โรงเรียน", "ห้าง", "ขนมหวาน"),
    "clauses": ("ผมชอบหมา", "ผมชอบเลี้ยงหมา", "วันนี้หมาผมป่วย", "ผมต้องไปพาหมาไปหาหมอ",
                "ผมไปโรงเรียนไม่ได้", "ผมชอบกินขนมหวาน"),
    "transfer": ("ฉันชอบกระต่าย", "ฉันชอบแมว", "ผมไม่ชอบเต่า", "ผมชอบปลาวาฬ", "ผมชอบม้า",
                 "ผมชอบตะพาบ", "ผมชอบชา", "ผมชอบกินขนม"),
    "scope": ('เขาบอกว่า "ผมชอบหมา"', "จำไว้ว่า ผมชอบหมา", "ฉันฝากจำว่าชอบอะไร",
              "ผมชื่อผา", "ผมชื่ออะไร"),
}


def replay(label, messages, *, inspect_grammar=False):
    state = pilot.new_session("lexical-" + label)
    for raw in messages:
        sink = StringIO()
        paths = set()

        def observe(frame, event, _value):
            if (event == "call" and frame.f_code.co_name == "parse"
                    and Path(frame.f_code.co_filename).name == "grammar.py"):
                paths.add(tuple((edge.surface, edge.entry.kind, edge.entry.source,
                                 edge.evidence.nfc_span) for edge in frame.f_locals["tokens"]))

        if inspect_grammar:
            sys.setprofile(observe)
        try:
            turn = pilot.step(state, raw, write=sink.write, flush=sink.flush)
        finally:
            if inspect_grammar:
                sys.setprofile(None)
        state = turn.state
        yield raw, turn, sink.getvalue(), sorted(paths)


class LexicalEvidenceTests(unittest.TestCase):
    def test_whole_resource_spans_reach_grammar_with_competing_exact_paths(self):
        for index, (raw, turn, sink, paths) in enumerate(replay("boundaries", GROUPS["boundaries"],
                                                                    inspect_grammar=True)):
            surface = "หมา" if index < 3 else raw
            offset = raw.index(surface)
            with self.subTest(raw=raw):
                self.assertEqual(sink, turn.text)
                result = turn.analysis
                self.assertFalse(result.frames)
                self.assertIn("LEXICAL_EVIDENCE", {step.stage for step in result.recovery})
                evidence = [edge for edge in result.resource_boundaries if edge.surface == surface
                            and edge.entry.status == "LEXICAL_ONLY"]
                self.assertTrue(evidence)
                self.assertTrue(all(edge.evidence.raw_span == (offset, offset + len(surface)) for edge in evidence))
                self.assertTrue(any(any(s == surface and k == "UNKNOWN" and src != "R7_PROJECT_RESOURCE"
                                         for s, k, src, _ in path) for path in paths))
                competitor = ("มา", "มา", "มา", "เรียน", "ห้า", "ขนม")[index]
                self.assertTrue(any(any(s == competitor and k != "UNKNOWN" for s,k,_,_ in path) for path in paths))

    def test_licensed_preference_improves_actual_response(self):
        raw, turn, delivered, _ = next(replay("dog", GROUPS["clauses"][:1]))
        frame, = turn.analysis.frames
        self.assertEqual((frame.predicate, frame.actor, frame.object, frame.modality),
                         ("PREFER", "SPEAKER", "หมา", "PREFERRED"))
        self.assertEqual(turn.analysis.status, "SUPPORTED")
        self.assertEqual(turn.strategy, "ACKNOWLEDGE_ENTITY")
        self.assertIn("หมา", delivered)
        self.assertEqual(delivered, turn.text)
        self.assertEqual({p.anchor.role for p in turn.analysis.graph_inferences}, {"THEME"})
        self.assertEqual(turn.memory_status, "NO_CHANGE")

    def test_transfer_across_animals_and_equivalent_senses(self):
        expected = (("กระต่าย", "POSITIVE"), ("แมว", "POSITIVE"), ("เต่า", "NEGATIVE"), ("ปลาวาฬ", "POSITIVE"))
        for (_, turn, delivered, _), (word, polarity) in zip(
            replay("transfer", GROUPS["transfer"][:4]), expected, strict=True
        ):
            with self.subTest(word=word):
                frame, = turn.analysis.frames
                self.assertEqual((frame.object, frame.polarity), (word, polarity))
                self.assertIn(word, delivered)
                self.assertTrue(turn.analysis.graph_inferences)
                if word in ("แมว", "เต่า"):
                    self.assertEqual(len({p.synset for p in turn.analysis.graph_inferences}), 2)

    def test_resource_boundaries_do_not_license_a_sense_or_memory(self):
        for raw, turn, _, _ in replay("unsupported", (*GROUPS["clauses"][1:], *GROUPS["transfer"][4:6])):
            with self.subTest(raw=raw):
                self.assertFalse(turn.analysis.frames)
                self.assertFalse(turn.retrieved)
                self.assertEqual(turn.memory_status, "NO_CHANGE")
        scoped = list(replay("scope", GROUPS["scope"]))
        self.assertFalse(scoped[0][1].analysis.graph_inferences)
        self.assertEqual(scoped[1][1].memory_status, "NO_CHANGE")
        self.assertEqual(scoped[2][1].memory_status, "UNKNOWN")
        self.assertIn("ผา", scoped[-1][2])

    def test_existing_grounded_preference_remains_exact(self):
        for raw, turn, _, _ in replay("grounded", GROUPS["transfer"][-2:]):
            with self.subTest(raw=raw):
                self.assertEqual(turn.analysis.status, "SUPPORTED")
                self.assertFalse(turn.analysis.graph_inferences)
                self.assertNotIn("LEXICAL_EVIDENCE", {step.stage for step in turn.analysis.recovery})

    def test_valid_resource_proof_cannot_authorize_a_different_speaker(self):
        register = engine._registered_reading

        def alter_actor(origin, candidate, path, rejections):
            if any(proof.anchor.predicate == "PREFER" for proof in candidate.graph_inferences):
                frame, = candidate.frames
                candidate = replace(candidate, frames=(replace(frame, actor="ADDRESSEE"),))
            return register(origin, candidate, path, rejections)

        with patch.object(engine, "_registered_reading", side_effect=alter_actor):
            _, turn, _, _ = next(replay("actor-authority", ("ผมชอบหมา",)))
        self.assertEqual(turn.analysis.frames, ())
        self.assertIn("PREFERENCE_CLAIM_EVIDENCE_MISMATCH", turn.analysis.issues)
        self.assertFalse(turn.state.memory.facts)

    def test_word_list_ab_changes_boundaries_without_granting_meaning(self):
        word = "กรอมชล"
        results = []
        for inventory in ((), (word,)):
            index = Vocabulary(inventory, len(word))
            with patch.object(engine, "bundled_vocabulary", return_value=index):
                _, turn, _, paths = next(replay("resource-ab", (word,), inspect_grammar=True))
            self.assertEqual(turn.analysis.status, "UNSUPPORTED")
            self.assertEqual(turn.analysis.frames, ())
            self.assertFalse(turn.state.memory.facts)
            results.append((turn.analysis.resource_boundaries, paths))
        (before, before_paths), (after, after_paths) = results
        self.assertFalse(any(edge.surface == word for edge in before))
        self.assertTrue(any(edge.surface == word and edge.entry.source == "PYTHAINLP_WORDS_TH" for edge in after))
        whole = ((word, "UNKNOWN", "PYTHAINLP_WORDS_TH", (0, len(word))),)
        self.assertNotIn(whole, before_paths)
        self.assertIn(whole, after_paths)


def transcript():
    groups = {}
    for label, messages in GROUPS.items():
        rows = []
        for raw, turn, sink, paths in replay(label, messages, inspect_grammar=True):
            result = turn.analysis
            record = {"input": raw, "reply": turn.text, "delivered": sink, "strategy": turn.strategy,
                      "publication": turn.publication, "memory_status": turn.memory_status,
                      "turn": turn.turn_id}
            if result is not None:
                record.update(nfc=result.view.nfc, status=result.status, unknown=result.unknown, issues=result.issues,
                              lexemes=[dict(surface=e.surface, kind=e.entry.kind, span=asdict(e.evidence),
                                            source=e.entry.source, status=e.entry.status,
                                            sense=e.entry.sense_id, source_review=e.entry.source_review,
                                            arguments=e.entry.arguments) for e in result.lexemes],
                              grammar_paths=paths, frames=[asdict(f) for f in result.frames],
                              resource_boundaries=[asdict(e) for e in result.resource_boundaries],
                              lexical_recognition=[asdict(r) for r in result.vocabulary],
                              associations=[asdict(s) for s in result.semantic_associations],
                              graph_inferences=[asdict(p) for p in result.graph_inferences],
                              selections=result.selected_indices,
                              search=[asdict(s) for s in result.recovery])
            rows.append(record)
        groups[label] = rows
    return groups


if __name__ == "__main__":
    if sys.argv[1:] == ["--replay"]:
        print(json.dumps(transcript(), ensure_ascii=False, indent=2))
    else:
        unittest.main()
