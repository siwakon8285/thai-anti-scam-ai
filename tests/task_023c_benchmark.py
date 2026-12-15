"""Report scoped semantic outcomes and comparable local prototype timings."""

import argparse
from collections import Counter
import json
from math import ceil
from pathlib import Path
import platform
import resource
from statistics import median
import subprocess
import sys
from time import perf_counter_ns

from .task_023b_fixture import EXTRA, original_cases
from .task_023c_evaluation import (ABSTENTION, CONTRASTS, LANGUAGES, STATUSES, TODAY,
                                   api, observe, prepare_context, text_for)


ROOT = Path(__file__).resolve().parents[1]
COLD_ROUNDS = 7
WARM_ROUNDS = 40


def semantic_results():
    engine = api()
    original = original_cases()
    paired = {}
    for lang in LANGUAGES:
        fixtures = [(case.id, text_for(case, lang), prepare_context(engine, case, lang, seed=original[0]),
                     case.checks, STATUSES.get(case.id, "RESOLVED") if case.id.startswith("P") else
                     "RESOLVED" if case.id == "C01" else "AMBIGUOUS") for case in (*original, *EXTRA)]
        fixtures.extend((key, th if lang == "th" else en, engine.Snapshot(lang, TODAY), gold, status)
                        for key, th, en, status, gold in CONTRASTS)
        rows = []
        for key, text, snapshot, gold, status in fixtures:
            result = engine.analyze(text, snapshot)
            actual = observe(engine, result)
            comparisons = {name: value == actual[name] for name, value in gold.items()}
            comparisons.update(status=status == actual["status"], evidence=actual["evidence"])
            rows.append({"id": key, "exact": all(comparisons.values()), "checked": comparisons,
                         "meaning": result.meaning.projection(), "plan": engine.plan(result),
                         "lexical_proofs": len(result.evidence),
                         "provenance": actual["evidence"] and bool(result.evidence)})
        paired[lang] = rows
    report = {}
    for lang, rows in paired.items():
        primary = rows[:len(original)]
        totals = Counter(key for row in primary for key in row["checked"])
        correct = Counter(key for row in primary for key, ok in row["checked"].items() if ok)
        for selector, label in (({"P03", "T03"}, "negation_errors"),
                                ({"P06", "P07", "T04"}, "role_reversal_errors")):
            field = "negation_scope" if label == "negation_errors" else "roles"
            related = [row for row in rows if row["id"] in selector]
            wrong = sum(not row["checked"][field] or (
                label == "negation_errors" and not row["checked"]["polarity"]) for row in related)
            report.setdefault(lang, {})[label] = [wrong, len(related)]
        report[lang].update(
            primary_exact=[sum(row["exact"] for row in primary), len(primary)],
            contrast_exact=[sum(row["exact"] for row in rows[len(original):]), len(rows) - len(original)],
            field_matches={key: [correct[key], totals[key]] for key in sorted(totals)},
            primary_evidence=[sum(row["provenance"] for row in primary), len(primary)],
            abstention=[sum(row["plan"] in {"CLARIFY", "ABSTAIN", "NON_ASSERTION"}
                            for row in rows if row["id"] in ABSTENTION), len(ABSTENTION)], rows=rows,
        )
    report["equivalent_primary"] = sum(a["meaning"] == b["meaning"] for a, b in
                                       zip(paired["th"][:len(original)], paired["en"][:len(original)], strict=True))
    return report


def _summary(samples):
    ordered = sorted(samples)
    return {"n": len(samples), "median_ms": round(median(samples) / 1e6, 4),
            "p95_ms": round(ordered[ceil(len(samples) * .95) - 1] / 1e6, 4)}


def _rss_bytes():
    units = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return units if sys.platform == "darwin" else units * 1024 if sys.platform == "linux" else None


def cold_worker(lang):
    text = text_for(original_cases()[0], lang)
    start = perf_counter_ns()
    engine = api()
    result = engine.analyze(text, engine.Snapshot(lang, TODAY))
    elapsed = perf_counter_ns() - start
    if not engine.verify_evidence(result) or result.meaning.amount != "12050":
        raise RuntimeError("cold benchmark did not produce P01")
    return {"api_ns": elapsed, "peak_rss_bytes": _rss_bytes()}


def warm_worker(lang):
    engine = api()
    cases = original_cases()
    inputs = [(case.id, text_for(case, lang), prepare_context(engine, case, lang, seed=cases[0])) for case in cases]
    for _, text, snapshot in inputs:
        engine.analyze(text, snapshot)
    samples = []
    for rotation in range(WARM_ROUNDS):
        offset = rotation % len(inputs)
        for _, text, context in (*inputs[offset:], *inputs[:offset]):
            start = perf_counter_ns()
            result = engine.analyze(text, context)
            samples.append(perf_counter_ns() - start)
            if not engine.verify_evidence(result):
                raise RuntimeError("warm analysis lost evidence")
    return {"analyzer": _summary(samples), "peak_rss_bytes": _rss_bytes()}


def _worker(mode, lang):
    return subprocess.run([sys.executable, "-B", "-m", __spec__.name, mode, lang], cwd=ROOT,
                          check=True, capture_output=True, text=True, timeout=30)


def timings():
    wall, cold_api, rss = ({lang: [] for lang in LANGUAGES} for _ in range(3))
    for round_index in range(COLD_ROUNDS):
        order = LANGUAGES if round_index % 2 == 0 else LANGUAGES[::-1]
        for lang in order:
            start = perf_counter_ns()
            output = _worker("--cold-worker", lang)
            wall[lang].append(perf_counter_ns() - start)
            row = json.loads(output.stdout)
            cold_api[lang].append(row["api_ns"])
            rss[lang].append(row["peak_rss_bytes"])
    source = ROOT / "experiments/task_023c"
    common = sum((source / name).stat().st_size for name in ("analyzer.py", "contract.py", "lexical.py"))
    report = {"python": platform.python_version(), "platform": platform.platform(),
              "warm_rounds": WARM_ROUNDS, "common_source_bytes": common}
    for lang, adapter in zip(LANGUAGES, ("thai_lexicon.py", "english_lexicon.py"), strict=True):
        adapter_bytes = (source / adapter).stat().st_size
        report[lang] = {"cold_process_wall": _summary(wall[lang]), "cold_api": _summary(cold_api[lang]),
                        "cold_peak_rss_bytes": max(rss[lang]) if all(x is not None for x in rss[lang]) else None,
                        "warm": json.loads(_worker("--warm-worker", lang).stdout),
                        "language_source_bytes": adapter_bytes, "single_language_source_bytes": common + adapter_bytes}
    report["combined_source_bytes"] = common + sum(report[lang]["language_source_bytes"] for lang in LANGUAGES)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group(required=True)
    flags.add_argument("--semantics", action="store_true")
    flags.add_argument("--measure", action="store_true")
    flags.add_argument("--cold-worker", choices=LANGUAGES, help=argparse.SUPPRESS)
    flags.add_argument("--warm-worker", choices=LANGUAGES, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.cold_worker:
        result = cold_worker(args.cold_worker)
    elif args.warm_worker:
        result = warm_worker(args.warm_worker)
    elif args.measure:
        result = timings()
    else:
        result = semantic_results()
    print(json.dumps(result, ensure_ascii=False, indent=2))
