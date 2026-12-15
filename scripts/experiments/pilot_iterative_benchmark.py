"""Measure the R22 search and opt-in session with public synthetic inputs."""

import json
from time import perf_counter_ns
import tracemalloc

from experiments.thai_pilot import analyze, experimental_context as route
from experiments.thai_pilot.knowledge_r17 import pragmatic_knowledge
from scripts.experiments.pilot_noun_graph_benchmark import R16_TEXTS
from scripts.experiments.pilot_pragmatic_benchmark import _samples
from scripts.experiments.pilot_semantic_benchmark import _memory


REANALYSIS = (
    "ฉันเริ่มอ่านช้า", "ฉันเริ่มทำงานเร็ว", "ฉันหยุดวิ่งสองชั่วโมง", "ฉันอานหนงสือค้าบ",
    "ฉันอ่านข่าว", "ฉันดื่มข้าวช้า", "แกเป็นใคร", "คุณทำอไร",
)


def standalone(texts, knowledge):
    def run(i):
        return analyze(texts[i % len(texts)], knowledge=knowledge, graph_profile="E", conversation_foundation=True)

    runs = tuple(run(i) for i in range(len(texts)))
    measure = _samples(run, 50 * len(texts))
    tracemalloc.start()
    try:
        for i in range(len(texts)):
            run(i)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    return dict(**measure, peak_bytes=peak, max_candidates=max(len(r.candidates) for r in runs),
                max_exact_paths=max(r.recovery[0].attempts for r in runs),
                max_reparse_paths=max((stage.attempts for r in runs for stage in r.recovery[1:]
                                       if stage.stage in ("ATTACHMENT", "ORTHOGRAPHY")), default=0))


def multipass(knowledge):
    def step(state, text):
        return route.step(state, text, write=len, flush=lambda: None, knowledge=knowledge)

    cold_start = perf_counter_ns()
    step(route.new_session("bench"), "ฉันทำไร")
    cold_ms = (perf_counter_ns() - cold_start) / 1e6
    state = route.new_session("bench")
    for name in ("หนังสือ", "สมุด", "จักรยาน", "จาน", "ปากกา"):
        result = step(state, f"จำไว้ว่า ฉันมี{name} 1 ชิ้น")
        assert result.memory_status == "WRITE", name
        state = result.state
    frozen = state

    def query(i):
        return step(frozen, "ฉันมีหนังสือกี่ชิ้น" if i % 2 else "มีกี่ชิ้น")

    timing = _samples(query, 240)
    retained = {}
    tracemalloc.start()
    try:
        for i in range(1, 81):
            result = step(state, f"แก้จำนวนหนังสือของฉันเป็น {i + 1} ชิ้น")
            assert result.memory_status == "WRITE"
            state = result.state
            del result
            if i in (1, 20, 80):
                retained[i] = tracemalloc.get_traced_memory()[0]
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert len(state.memory.facts) == 5 and state.conversation.pending_ticket is None
    assert not route.reset_session(state).memory.facts
    return dict(**timing, first_turn_ms=cold_ms, retained_bytes=retained, peak_bytes=peak,
                fact_count=len(state.memory.facts), dialogue_referents=len(state.conversation.dialogue.referents))


def main():
    start = perf_counter_ns()
    knowledge = pragmatic_knowledge()
    analyze("เขากินทุเรียน", knowledge=knowledge, graph_profile="E", conversation_foundation=True)
    cold_ms = (perf_counter_ns() - start) / 1e6
    print(json.dumps(dict(cold_ms=cold_ms, baseline_workload=standalone(R16_TEXTS, knowledge),
                          reanalysis=standalone(REANALYSIS, knowledge), multi_turn=multipass(knowledge),
                          rss=_memory()), sort_keys=True))


if __name__ == "__main__":
    main()
