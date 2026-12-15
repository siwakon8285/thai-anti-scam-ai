# TASK-022-R27 · Semantic sufficiency and communicative intent

Experimental `thai-pilot.r27.1`. Standalone default and opt-in multi-turn retain their commands. TASK-022 unchecked and TASK-012 Manual Review Pending 32/32. [Behavioral contract](docs/thai-pilot-r27-contract.md)

## Audit and implementation

- **Composition.** In R26, `grammar._sequence` combined partial readings only in specific asserted contrasts and coordination. Its local pass did not expose the bounded retrospective argument fragment as an independently closed clause. For «ผมไปร้านกาแฟมา. คุณทำอะไรได้», R26 exact/composition/orthography/graph attempts were 24/6/24/29 with zero readings. Standalone «ผมไปร้านกาแฟมา» already produced a typed PARTIAL. R27 reuses that fragment under one explicit period and a fully parsed independent clause, carrying both Acts and an INDEPENDENT relation.
- **Intent and response.** `planner.plan` previously clarified the unresolved span before checking whether another act was sufficient. R27 `independent_focus` requires every surviving best reading to agree on the complete independent act and frames. It checks scope and disjoint evidence. Planner uses existing intent strategies on that projection, can realize polarity/time for an independent reported event, and asks about the actor if the focal question itself lacks an actor. The overall analysis stays PARTIAL.
- **Required information versus answer availability.** `_nominal_advice` uses the explicit helper, advice verb and softener around a typed nominal slot. An unresolved topic licenses a request and a focused question. A grounded topic can still have no relevant recommendation; Planner states the limit. The selected clause and missing detail remain separately inspectable.
- **Search and lexical limitations.** The R26 nested «วันนี้ฉันไปบ้านใหม่ของเพื่อนของคุณมาเหนื่อยมาก» still hits the default path budget before search completes: the pre-R27 trace has EXACT 123 attempts with CAPACITY_LIMIT. The lattice includes overlapping readings such as «ขอ» / «ของ» and must preserve candidates. R27 caches repeated subclause evaluations per turn, keyed by lexical edges, scope, cue and attachment mode. Cache entries are bounded by the existing edge budget; path counting and abstention are unchanged. Generic lexical-sense expansion is deferred. «คุณอ่านสมุดเก่าของพี่ของฉันไหม» remains outside the current READ complement licenses. An unknown place or compound can retain a role without gaining a grounded identity.
- **Coverage metadata.** The JSON inspection exposes search, lexical-path coverage, grammar, semantic status, intent resolution, unresolved dependency, answer availability and response outcome separately. Semantic status describes the original utterance. Final published strategy and context provenance continue to be shown separately in multi-turn. An exact search may be complete when auxiliary external diagnostic lookups are limited. The existing aggregate-only evaluator wire schema remains unchanged.

Clark and Brennan's grounding criterion relates the required evidence to the current communicative purpose. R27 uses this principle as a response criterion over explicit grammatical evidence. Pinned PyBot `bot/compose/clause.py` at `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` limits a secondary clause inference to suitable weaker readings and protects established question types. R27 preserves the same general ordering of evidence and uses the Pilot's typed analysis. Research sources were inspected without importing resources or executing reference code. [Clark–Brennan](https://web.stanford.edu/~clark/1990s/Clark%2C%20H.H.%20_%20Brennan%2C%20S.E.%20_Grounding%20in%20communication_%201991.pdf) · [Pinned PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py)

```mermaid
flowchart LR
    Lattice["Lexical lattice · ทางอ่านและพิกัดหลักฐาน"] --> Clauses["Clause grammar · ประกอบวลีและขอบเขต"]
    Clauses --> Cache["Per-turn clause cache · ใช้ผลอนุประโยคซ้ำ"]
    Cache --> Composition["Typed composition · กรอบสมบูรณ์และช่องที่ยังขาด"]
    Composition --> Arbitration["Candidate arbitration · ตรวจความครบถ้วนของการค้นหา"]
    Arbitration --> Sufficiency["Semantic sufficiency · ตรวจเจตนาและข้อมูลที่จำเป็น"]
    Arbitration -->|เกินงบ| Abstain["Abstain · ยังสรุปไม่ได้"]
    Sufficiency --> Plan["Planner · ตอบ รับฟัง หรือถามชี้แจง"]
    Plan --> Publication["Existing publication · คำตอบและหลักฐานบริบท"]
```

## Evaluation

- **RED → GREEN.** Initial four methods showed six failed assertions and one missing-metadata error. Final R27 group **8/8**. The independent Planner test constructs frames and spans separately and checks that a competing actor blocks an answer. It uses an unrelated surface to verify that RAW is not reinterpreted.
- **Matched public transfer.** Independent-clause recovery **5/5** across affect, ability question in both orders, attention and counted possession. Required-topic clarification **2/2** and grounded topic with unavailable advice **1/1**. The same unresolved place prompts clarification when standalone, while the independent question is answered or asks about its actual missing actor. Five scope controls prevent unsafe intent projection. One low-budget case confirms abstention, and the Actor ambiguity remains a focused clarification. No accepted overcorrection in the matched examples.
- **Resource-only.** Two distinct local noun roots transfer **2/2**, one from partial advice to a complete request with unavailable answer knowledge, one from unsupported to a grounded quantity response within a partial turn. Actor ambiguity and invalid-classifier controls remain ambiguity and unsupported respectively. Runtime unchanged between snapshots.
- **Fresh Agent exploratory after freeze.** **9/9** matched the frozen outcome and strategy. The cohort comprises **1 complete**, **4 partial** (two sufficient acknowledgments or answers and two focused clarifications), **1 ambiguous** with actor clarification, and **3 unsupported** with generic fallback. No accepted overcorrection, false interpretation or unsafe partial assertion was observed in this cohort. The four partial cases did not add unnecessary clarification of an unrelated place. Completeness, request goal and answer knowledge were assessed separately. Human naturalness and Owner-held-out performance remain unverified.
- **Actual publication.** An opt-in pipe showed `SUFFICIENT / OPTIONAL` on a partial capability response and `CLARIFY / REQUIRED` for the missing advice topic. Both published without a memory update. The existing `ทำอะไรได้ → ถามคุณ` published clarification resolved the next turn with its original antecedent. Publication reports distinguish the final plan from standalone sufficiency inspection. The independent context path has no additional writes or persistence.

Fresh cases: «ฉันมาจากร้านหนังสือแล้ว. ผมชอบอ่านหนังสือ», «เขากินข้าวหน้าปลาแล้ว. คุณทำอะไรได้», «ผมไปห้างมาสนุกมาก», «ฉันมาจากร้านหนังสือแล้ว. ทำอะไรได้», «ช่วยแนะนำสมุดเก่าของพี่หน่อย», «ช่วแนะนำหนังสือหน่อย», «ผมไปร้านกาแฟมา แต่คุณทำอะไรได้», «ฉันมาจากร้านหนังสือแล้ว. แกทำอะไร», «ผมไปร้านกาแฟมา. วันนี้เหนื่อยมาก. คุณทำอะไรได้».

## Performance and limits

macOS, project venv Python 3.14.8. A/B compares the same R27 Runtime with the per-turn cache table disabled (size zero) or enabled. Each row uses six inputs repeated 40 times with a traced six-result batch and high-water RSS. Candidate and attempt counts are per pass. Interpretations, plans and recovery traces matched across cache modes **12/12** ignoring cache-hit telemetry and across repeat runs **96/96**.

| Workload | Cache off → on p50/p95 ms | Traced peak KiB | Max process RSS MB | Candidates / stage attempts | Reused clause evaluations |
| --- | --- | --- | --- | --- | --- |
| Existing greeting, clarification and simple/partial composition | 0.260/0.973 → 0.254/0.828 | 94.8 → 94.3 | 108.27 → 108.28 | 6 / 101 both | 18 |
| Independent clause, partial request and nested budget-exhaustion probes | 1.359/2.881 → 1.021/2.322 | 166.3 → 195.8 | 108.36 → 108.38 | 5 / 310 both | 146 |

Existing prompts: «สวสดี», «ทำอะไรได้», «ผมไปร้านกาแฟมาเหนื่อยมาก», «ฉันมีสมุดใหม่ 2 เล่ม», «ผมอ่านหนังสือของเขา», «ฉันไปบ้านเก่ามาเหนื่อยมาก». New prompts: «ผมไปร้านกาแฟมา. คุณทำอะไรได้», «ผมไปร้านกาแฟมา. วันนี้เหนื่อยมาก», «ฉันมาจากร้านหนังสือแล้ว. ฉันมีสมุดใหม่ 2 เล่ม», «ช่วยแนะนำเครื่องกรองฝุ่นหน่อย», «คุณทำอะไรได้. ผมไปร้านกาแฟมา», «วันนี้ฉันไปบ้านใหม่ของเพื่อนของคุณมาเหนื่อยมาก». The search-exhaustion example gives no selected focus. R26 nested budgets and its resource fixtures remain regression-tested. The cache does not broaden composition depth or reduce lexical-path counts.

R27's optional-gap handling is deliberately scoped to one proven period boundary and one focal act. It does not infer independence at arbitrary punctuation or repair an unrecognized speech-act marker. Implicit elaboration, general clause graphs and composing several partly understood goals still require further work. Existing context is used only where the previously approved publication rules license a binding.

The controlled repeated-relational-head probe retained depth/attempt values **3/4**, **6/32** and **8/128** at the default path budget. For the next tested shape (depth 10 under a larger budget in R26), R27 stopped at 124 completed path attempts with the default and selected no frame.

## Verification and file inventory

- Guarded unittest discovery without Git **482/482** (Exit 0, 4.068 s), including **160/160 Pilot**. Full Suite inventory **494 methods**, with 12 reserved for the Owner candidate worktree. The latest Owner Full Suite is still R16 **FAILED, 9 failures / 2 errors**. Source Integrity and assertions remain applicable.
- Live **4/4** (Exit 0, 0.783 s), pip check Exit 0, Protected artifacts SHA-256 **6/6**, Feedback schemas **3/3** via Ajv (four valid and three invalid synthetic fixtures, with the existing v2 strictTypes warning). Production import succeeded with the Pilot import blocker.
- Documentation Consistency and Architecture Diagram Review checked the changed scope and flow. Mermaid 10.9.3 parsed **25/25** Markdown diagrams. Linux, Windows, clean clone, GitHub rendering, Remote CI, Merge and independent Owner evaluation remain unverified.
- Freeze fingerprints: Pilot `1a6a46005308e0bddd519eb4217da98b74d86c17183ed5ecdde40878acc6fa85`, Production `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`.
- R27 Pilot files: `__init__.py`, `grammar.py`, `interactive.py`, `model.py`, `planner.py` and new `sufficiency.py`. Tests/documents: `tests/test_thai_pilot_r27.py`, README, DESIGN H-115, R27 contract and report. No resource, dependency, evaluator wire or Production change.
