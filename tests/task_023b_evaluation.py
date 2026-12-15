"""Explicitly invoked, non-frozen bilingual evaluation and process benchmark."""

import argparse
from collections import Counter
import json
from pathlib import Path
import platform
import resource
from statistics import median
import subprocess
import sys
from time import perf_counter_ns
import unittest

from .task_023b_fixture import EXTRA, OPENING, YESTERDAY, original_cases


ROOT = Path(__file__).resolve().parents[1]
CONTEXT_CASES = {"P08", "P09", "P10"}
COLD_ROUNDS = 7
WARM_ROUNDS = 20


def _published_step(state, text, *, fail=False):
    from experiments.thai_pilot.experimental_context import step

    def flush():
        if fail:
            raise OSError("controlled publication failure")

    return step(state, text, write=len, flush=flush)


def _facts(state):
    return state.memory.facts, state.conversation.name_state.name_fact


def invoke(case):
    from experiments.thai_pilot import analyze, experimental_context

    if case.id not in CONTEXT_CASES:
        return analyze(case.thai), (), True

    state = experimental_context.new_session("task-023b")
    if case.id == "P08":
        # The native store has no financial record slot for E1. Keep the real
        # correction turn observable with an empty store and flag the gap.
        turn = _published_step(state, case.thai)
        return turn.analysis, ({"setup": "E1_UNREPRESENTABLE", "update": turn.memory_status},), (
            _facts(turn.state) == _facts(state)
        )

    opened = _published_step(state, OPENING)
    paths = (("published_opening", opened, opened.state),)
    if case.id == "P10":
        failed = _published_step(state, OPENING, fail=True)
        paths = (("reset", opened, experimental_context.reset_session(opened.state)),
                 ("failed_flush", failed, failed.state))
    traces = []
    unchanged = True
    for label, opening, snapshot in paths:
        turn = _published_step(snapshot, case.thai)
        traces.append({"setup": label, "opening_publication": opening.publication,
                       "opening_pending": opening.state.conversation.dialogue.pending is not None,
                       "generation": snapshot.conversation.version.generation,
                       "follow_up_origin": turn.context_origin,
                       "follow_up_status": turn.analysis.status if turn.analysis else None})
        unchanged &= _facts(turn.state) == _facts(state)
    return turn.analysis, tuple(traces), unchanged


def inspect(case, analysis, traces, unchanged):
    from experiments.thai_pilot.lexicon import edge_is_issued, lattice_snapshot

    view = analysis.view
    sources = analysis._sources
    candidates = tuple(analysis.candidates[i] for i in analysis.selected_indices)
    snapshot = lattice_snapshot(view)
    verified_edges = [edge for edge in analysis.lexemes if snapshot is not None
                      and edge_is_issued(edge, view, snapshot)
                      and edge.evidence.raw_span is not None
                      and edge.evidence == view.span(edge.start, edge.end)]
    owners = sum(sources is not None and sources.origin.view is view
                 and sources.registered_owner(candidate) is not None for candidate in candidates)
    # Score typed output returned by the analyzer. Generic frames and lexical
    # cues cannot supply fields on behalf of a transaction record.
    records = [record for record in (analysis, *analysis.frames) if hasattr(record, "transaction_type")]
    record = records[0] if len(records) == 1 else None
    projected = {field: getattr(record, field) for field in case.checks if hasattr(record, field)}
    projected["state_unchanged"] = unchanged
    # These two fixtures explicitly require retaining a cue even when a
    # financial record cannot be produced. Keep cue scores separate from slots.
    if "date_cue" in case.checks and any(edge.surface == "เมื่อวาน" and edge.entry.kind == "TIME"
                                         for edge in verified_edges):
        projected["date_cue"] = "YESTERDAY"
    if "number_cue" in case.checks and any(edge.surface == case.checks["number_cue"]
                                           for edge in verified_edges):
        projected["number_cue"] = case.checks["number_cue"]
    checks = {field: field in projected and projected[field] == value for field, value in case.checks.items()}
    selected_owner = next((candidate for candidate in candidates
                           if any(frame is record for frame in candidate.frames)), None)
    owned = sources is not None and sources.origin.view is view and selected_owner is not None
    owned = owned and sources.registered_owner(selected_owner) is not None
    evidence = getattr(record, "evidence", ())
    source_preserved = bool(evidence) and all(item.raw_span is not None and
                                             item == view.span(*item.nfc_span) for item in evidence)
    checks.update(evidence_ownership=owned, source_provenance=source_preserved)
    exact = record is not None and all(checks.values())
    return {
        "id": case.id,
        "verdict": "BLOCKED" if case.id in {"P08", "P09"} else "PASS" if exact else "FAIL",
        "semantic_exact": exact,
        "transaction_record_count": len(records),
        "fields": checks,
        "status": analysis.status,
        "issues": analysis.issues,
        "acts": [act.function for act in analysis.acts],
        "frames": [{"predicate": frame.predicate, "concept": frame.concept, "actor": frame.actor,
                    "time": frame.time, "polarity": frame.polarity, "mode": frame.modality,
                    "quantity": frame.quantity} for frame in analysis.frames],
        "strategy": analysis.plan.strategy,
        "verified_lexemes": len(verified_edges),
        "lexemes": len(analysis.lexemes),
        "verified_selected_owners": owners,
        "selected": len(candidates),
        "unknown": [[a, b, view.nfc[a:b]] for a, b in analysis.unknown],
        "state_unchanged": unchanged,
        "context": traces,
    }


def _accuracy(rows):
    totals = Counter(field for row in rows for field in row["fields"])
    correct = Counter(field for row in rows for field, ok in row["fields"].items() if ok)
    return {field: [correct[field], totals[field]] for field in sorted(totals)}


def evaluate():
    original = original_cases()
    rows = [inspect(case, *invoke(case)) for case in (*original, *EXTRA)]
    primary = rows[:len(original)]
    complete = [row for row in primary if row["verdict"] != "BLOCKED"]
    return {"rows": rows, "fields_all_targets": _accuracy(primary),
            "fields_comparable": _accuracy(complete),
            "comparable": len(complete), "exact": sum(row["semantic_exact"] for row in primary)}


def _rss_bytes():
    units = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return units if sys.platform == "darwin" else units * 1024 if sys.platform == "linux" else None


def _timings(samples):
    return {"n": len(samples), "median_ms": round(median(samples) / 1e6, 4),
            "min_ms": round(min(samples) / 1e6, 4), "max_ms": round(max(samples) / 1e6, 4)}


def benchmark():
    cold_wall, cold_call, cold_rss = [], [], []
    for _ in range(COLD_ROUNDS):
        started = perf_counter_ns()
        result = subprocess.run([sys.executable, "-B", "-m", __spec__.name, "--cold-worker"],
                                cwd=ROOT, capture_output=True, text=True, check=True, timeout=30)
        cold_wall.append(perf_counter_ns() - started)
        sample = json.loads(result.stdout)
        cold_call.append(sample["first_call_ns"])
        cold_rss.append(sample["peak_rss_bytes"])
    cases = original_cases()
    for case in cases:
        invoke(case)
    standalone, contextual = [], []
    for rotation in range(WARM_ROUNDS):
        offset = rotation % len(cases)
        for case in (*cases[offset:], *cases[:offset]):
            started = perf_counter_ns()
            invoke(case)
            times = contextual if case.id in CONTEXT_CASES else standalone
            times.append(perf_counter_ns() - started)
    return {"python": platform.python_version(), "platform": platform.platform(), "rounds": WARM_ROUNDS,
            "cold_process": _timings(cold_wall), "cold_analyzer_api": _timings(cold_call),
            "cold_peak_rss_max_bytes": max(cold_rss) if all(rss is not None for rss in cold_rss) else None,
            "warm_analyzer_api": _timings(standalone), "warm_session_scenario": _timings(contextual),
            "whole_worker_peak_rss_bytes": _rss_bytes()}


class EvaluationControls(unittest.TestCase):
    def test_original_fixture_is_pinned_and_checks_critical_deltas(self):
        p01, _, p03, p04, p05, p06, p07, _, p09, p10, *_ = original_cases()
        self.assertEqual(p01.checks["date_time"], YESTERDAY)
        self.assertEqual(p03.checks["negation_scope"], "transaction")
        self.assertEqual(p04.checks["intent"], "ASK_CONFIRM")
        self.assertEqual(p05.checks["requested_fields"], ("amount",))
        self.assertEqual(p06.checks["roles"]["payer"], p07.checks["roles"]["payee"])
        self.assertEqual(p09.thai, p10.thai)
        self.assertNotEqual(p09.checks["reference"], p10.checks["reference"])

    def test_supported_native_reference_requires_publication(self):
        from experiments.thai_pilot.experimental_context import new_session

        state = new_session("control-023b")
        successful = _published_step(state, "ทำไรได้")
        failed = _published_step(state, "ทำไรได้", fail=True)
        self.assertEqual(successful.publication, "PUBLISHED")
        self.assertEqual(failed.publication, "PUBLICATION_UNCONFIRMED")
        self.assertEqual(_published_step(successful.state, "ถามคุณครับ").context_origin, successful.turn_id)
        self.assertIsNone(_published_step(failed.state, "ถามคุณครับ").context_origin)

    def test_supported_native_evidence_has_an_issued_owner_and_raw_origin(self):
        from experiments.thai_pilot import analyze

        case = original_cases()[0]
        analysis = analyze("เขาไม่ดี. ผมเป็นครู")
        result = inspect(case, analysis, (), True)
        self.assertEqual(result["status"], "SUPPORTED")
        self.assertGreater(result["verified_selected_owners"], 0)
        self.assertEqual(result["verified_selected_owners"], result["selected"])
        self.assertGreater(result["verified_lexemes"], 0)
        self.assertEqual(result["verified_lexemes"], result["lexemes"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--benchmark", action="store_true")
    mode.add_argument("--cold-worker", action="store_true", help=argparse.SUPPRESS)
    mode.add_argument("--require-pass", action="store_true", help="fail if the Thai evaluation misses its oracle")
    args = parser.parse_args()
    if args.cold_worker:
        case = original_cases()[0]
        started = perf_counter_ns()
        invoke(case)
        result = {"first_call_ns": perf_counter_ns() - started, "peak_rss_bytes": _rss_bytes()}
    elif args.benchmark:
        result = benchmark()
    else:
        result = evaluate()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(args.require_pass and any(row["verdict"] != "PASS" for row in result["rows"]))


if __name__ == "__main__":
    raise SystemExit(main())
