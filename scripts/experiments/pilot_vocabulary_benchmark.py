"""Compare R13 vocabulary off/on over the frozen R13 and R12 workloads."""

import gc
import json
import math
from statistics import median
from time import perf_counter_ns
import tracemalloc

from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.knowledge import default_knowledge
from experiments.thai_pilot.vocabulary import WORD_LIST, validate_word_list
from tests.test_thai_pilot_r13 import CASES

_R12 = (
    "คุณชื่อไร", "เขากินกล้วย", "พ่อไปห้องสมุด", "ทำไรอได้", "สวสดี", "อ่านข่าวได้ไหม",
    "ฉันอ่านนิยายแล้ว", "วันนี้กังวลมาก", "เขาล้างจาน", "เขากินกลวย", "กินปากกา", "ไรฝุ่น" * 10,
)


def _ns(action):
    start = perf_counter_ns()
    result = action()
    return perf_counter_ns() - start, result


def _compare(texts, enabled, knowledge):
    def run():
        for text in texts:
            yield analyze(text, knowledge=knowledge, external_vocabulary=enabled, external_semantics=False)

    initial = list(run())
    samples = []
    for _ in range(50):
        for text in texts:
            duration, _ = _ns(lambda: analyze(text, knowledge=knowledge, external_vocabulary=enabled, external_semantics=False))
            samples.append(duration)
    tracemalloc.start()
    for _ in run():
        pass
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return dict(p50_ms=median(samples) / 1e6,
                p95_ms=sorted(samples)[math.ceil(.95 * len(samples)) - 1] / 1e6,
                peak_bytes=peak,
                max_counts={key: max(len(getattr(row, key)) for row in initial) for key in
                            ("lexemes", "candidates", "spelling", "vocabulary", "vocabulary_hints")},
                limited=sum(row.vocabulary_limited for row in initial),
                abstain=sum(row.status == "ABSTAIN" for row in initial))


def main():
    read_ns, raw = _ns(WORD_LIST.read_bytes)
    tracemalloc.start()
    validate_ns, parsed = _ns(lambda: validate_word_list(raw))
    index_ns, index = _ns(parsed.index)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    del parsed, raw
    gc.collect()
    first_ns, _ = _ns(lambda: index.contains("จักรยาน"))
    warm_exact_ns, _ = _ns(lambda: sum(index.contains("จักรยาน") for _ in range(5000)))
    warm_prefix_ns, _ = _ns(lambda: sum(len(index.prefix("จักร", limit=4)) for _ in range(5000)))
    print(json.dumps(dict(read_ms=read_ns / 1e6, traced_validation_ms=validate_ns / 1e6,
                          traced_index_ms=index_ns / 1e6, load_peak_bytes=peak,
                          first_exact_us=first_ns / 1e3, warm_exact_us=warm_exact_ns / 5e6,
                          warm_prefix_us=warm_prefix_ns / 5e6)))
    del index
    knowledge = default_knowledge()
    for name, texts in (("R12", _R12), ("R13", tuple(text for text, _ in CASES))):
        for enabled in (False, True):
            print(name, enabled, json.dumps(_compare(texts, enabled, knowledge)))
    for text, budget in (("ศึกษาธิการ " * 40, Budget()), ("จักรยานต์", Budget(max_vocabulary_steps=1)),
                         ("กางเกงง", Budget()), ("ไปสอปมาแร้ว", Budget()),
                         ("ไรฝุ่น" * 10, Budget(max_paths=2))):
        result = analyze(text, budget=budget, external_semantics=False)
        print(repr(text[:20]), len(text), result.status, result.vocabulary_limited,
              len(result.lexemes), len(result.candidates), len(result.spelling),
              len(result.vocabulary), len(result.vocabulary_hints))


if __name__ == "__main__":
    main()
