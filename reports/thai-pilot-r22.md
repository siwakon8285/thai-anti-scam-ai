# TASK-022-R22 · Iterative understanding and experimental context

## Runtime freeze and public exploratory oracle

Pilot/runtime fingerprint `a2a73411d78baef5a41de214a2d06b4d565763fe066df41a518eeb17cc52f2e6`. Production fingerprint `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26` คงเดิม. เขียน expected results ก่อน exploratory run.

| ID | ข้อความ | Expected |
| --- | --- | --- |
| F01 | เมื่อวานฉันเริ่มทำอาหารช้า | ATTACHMENT; two grounded readings, COOK/PAST/SPEAKER, no edit or asserted winner |
| F02 | เขาหยุดเขียนครึ่งชั่วโมง | ATTACHMENT; WRITE/THIRD_PARTY, two scope candidates without edits |
| F03 | เขาพูดว่า“ฉันเริ่มอ่านช้า” | No guessed quoted attachment and no asserted factual claim |
| F04 | ฉันอ่านหนังสือเร็วค้าบ | Exact READ with manner and colloquial particle; no recovery edit |
| F05 | เขาอานหนงสือคร้าบ | READ, book, two separate inserts; no pronoun rewrite |
| F06 | เขาดื่มข้าว | Known words do not license literal DRINK; no spelling change or frame |
| F07 | ฉันมีโทรศัพท์ | Lexical observations do not authorize an unsupported sense as fact |
| F08 | ฅฅฅ | Unknown lexical region; no factual interpretation |

In two fresh experimental sessions, (C01) «คุณเหนื่อยมาก» → «ไปสอบมา» must not bind the latter to a question about the user's affect. (C02) «จำไว้ว่า ฉันมีจาน ๒ ใบ» → «มีกี่ใบ» → «แก้จำนวนจานของฉันเป็น 0 ใบ» → «ฉันมีจานกี่ใบ» should return 2 then 0, with ownership and unit unchanged. A prospective predicate that cannot safely use the memory construction must leave the store unchanged.

## Lexical and recovery audit

| Failure source | R21 data flow | R22 behavior and remaining limits |
| --- | --- | --- |
| Unknown character span and unknown vocabulary | [`build_lattice / paths`](../experiments/thai_pilot/lexicon.py) walk trie terminals from legal clusters and enumerate grounded paths. An UNKNOWN edge supplies windows for [`Repairs.paths`](../experiments/thai_pilot/spelling.py). Vocabulary-only observations do not satisfy Grammar. | Same indexed window, scoped original-text evidence, and all supported edit paths before choosing. The search trace separates finished/no reading from capacity limits. Unknown words without grounded or reviewed evidence can remain unsupported. |
| Boundaries and competing senses | `KnowledgeBase.matches` returns all terminal prefixes and grounded senses. Exact paths already include alternatives such as «น้ำชา» and «น้ำ/ชา», or «ไร» as a WH or noun. | Test checks many exact paths, selected compound/WH, and zero accepted edits. R20 anchored resegmentation remains available when UNKNOWN occurs; all-known tokens are preserved during the new pass. |
| Recognized unresolved sense or incompatibility | `_graph_readings` may reparse without UNKNOWN after failed exact analysis. It requires a typed grounded role and licensed noun proof. It does not relabel arbitrary L1 forms. | Same graph fallback and graph limits. Literal «ดื่มข้าว» still produces no frame or correction. Roles that are not licensed, newly listed senses and world interpretations remain outside this path. |
| Grammar composition and scope | R21 `_event` returned no candidate for phase with an adjunct when attachment was unclear. `parse` prioritizes bounded construction families. | A second pass on eligible known paths tries a single MANNER/DURATION attachment to EVENT or PHASE. The semantic key includes attachment. Both alternatives retained, no spelling. Nested quotation and unrestricted scope/attachment repair remain unsupported. |
| Missing context | Standalone receives None; published contextual projection already available to API/shadow. R21 memory reducer accepted typed inputs and synthetic receipts only. | Opt-in route uses real accepted and published clarifications, then only matching reply fragments. Capability recipient, experience cause and limited owned-item lookup are supported. Extra time/modality on the initial capability query disallows stripping them via a generic continuation. |

Exact readings remain primary. Known attachment pass reuses the same parse and only accepts reads marked PHASE_ATTACHMENT. Exact paths are acyclic by advancing offsets; repaired paths are cached by immutable token path, and semantic candidates by semantics. Retry count is bounded by both path/analysis limits and max_reattach. One fixed pipeline means no retry loop can call itself. Diagnostic-only external graph/lexicon exhaustion still reports its own flags. `EXACT` attempts count examined paths; `ATTACHMENT` counts reparse paths; `ORTHOGRAPHY` counts distinct repaired paths on completion; graph uses node visits. On exhaustion some partial counters may be unavailable, while limit is explicit.

Primary research retained dictionary-supported compounds and evidence-based role resolution. Naratwong et al. preserve compounds during Thai segmentation; this motivates checking the existing lattice alternatives. SOM-DST separates selecting an operation from writing the value; R22 uses validated symbolic proposals. Static PyBot `references.resolve` at `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` uses prior entities and returns unresolved when prior evidence is absent. R22 uses scoped current publication and checked candidates. No upstream implementation executed or copied. [Thai segmentation](https://www.jstage.jst.go.jp/article/transinf/E101.D/12/E101.D_2018EDP7016/_article) · [SOM-DST](https://aclanthology.org/2020.acl-main.53/) · [Pinned references source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py)

## Experimental context and memory path

```mermaid
flowchart LR
    Input["Pilot opt-in · ข้อความและ Session ใน RAM"] --> Prep["Conversation prepare · ตรวจชื่อและ TurnKey"]
    Prep --> Analyze["Pilot evidence · ทางอ่านเดิมและ retry"]
    Context["Checked context projection · คำถามที่เผยแพร่จริง"] --> Analyze
    Analyze --> Adapter["R22 adapter · ผูกบทบาทหรืออ่านคำสั่งจำที่มีสิทธิ์"]
    Adapter --> Preview["Typed memory preview · ตรวจ owner, entity, unit, revision"]
    Adapter --> Accept["Conversation accept · ผูก reply กับ ticket"]
    Preview --> Accept
    Accept --> Publish["Deliver reply · เขียนและ flush จริง"]
    Publish -->|PUBLISHED| Commit["Commit or keep · ใช้ preview ที่ผ่านเงื่อนไข"]
    Publish -->|UNCONFIRMED| Keep["Keep fact snapshot · ล้าง pending ตามสัญญา"]
    Publish --> Context
```

[Experimental adapter](../experiments/thai_pilot/experimental_context.py) retains the accepted Name transition. Where it owns the reply, it builds a contextual proposal with the existing validated Analysis type and digest, then calls unchanged production `accept_turn / deliver_reply`. OPEN/DETAIL and OPEN/CAUSE use existing descriptor predicates. The real ticket contains the exact published reply. The adapter derives the R21 reducer receipt from the publication result; callers do not provide a success Boolean to the route. The prototype remains a pure typed reducer. Existing non-write and Name paths keep their authority.

[Exact memory language](../experiments/thai_pilot/memory_language.py) validates grounded noun identity and standalone command scope. A quantity correction requires exact owner and unit plus the current committed revision. Omitted object lookup filters by owner, predicate and unit; if multiple remain the system requests a direct noun instead of using recency. Scope-negative, question, hypothetical, quoted, desire and third-party controls write nothing. The Name path still commits using its original authorization. It has separate timing from the new factual store.

Supported write forms cover explicit SET for quantity or color and explicit quantity CORRECT. Object identity groups by grounded noun concept; multiple individual groups of the same noun, general attributes, unit conversions and broad Thai reference resolution remain future work. Attributes cannot yet be corrected through the experimental text grammar. Session stores bounded facts and published context in RAM. Python Session snapshots are immutable and assume a single trusted caller thread per live session. Short write, failed flush, stale/cross-session input, and faults before publication preserve fact or session state according to the contract. No sealed data, external datasets, Production changes or durable storage.

## Evaluation

RED first run Exit 1, 8 methods with 3 failures / 7 errors; initial SHA-256 contract `9d7ae9173a9e5e7e3c0a6d1dc1be05b8036ffb776f3e038c13612945b7d8f49e` and oracle `9b78ab6948574e8b2519883f89913d32d68c51636d570ec1127a1886ba7a6958`. Interim GREEN exposed the need to change the recovered capability act to REQUEST_INFO before invoking Planner. Added transfer/atomicity checks for the existing cause projection, exact segmentation and sense competition, short writes and preparation faults. Final targeted 11/11.

- First-pass exact controls: compound and WH/NOUN competition select the supported original forms, and a valid exact READ skips spelling. Scope retry **3/3** across reading, working and running changes R21 UNSUPPORTED into two inspectable attachment readings. Tests force attachment exhaustion **1/1** without a selected frame. Orthographic transfer keeps two edits plus one informal particle in the shared grammar.
- Experimental contextual continuations resolve capability and experience cause; omitted quantity disambiguates by matching unit or asks a fresh follow-up. Tests cover failure, duplicate consumption, topic switch and extra time markers. Prior to R22 the standalone sample «ถามคุณครับ» means ASK_TOPIC and «สอบมา» means SHARE; both retain those standalone meanings.
- Memory tests using the actual lifecycle verify SET/READ/CORRECT, color, exact zero, unknown, conflict, matching unit, multiple candidates and reset. Failed flush and short write leave facts untouched. An injected preparation fault returns no published reply. Existing R21 reducer cases pass independently. These results apply only to the documented controlled grammar.
- Fresh F01/F02 appropriately retain attachment ambiguity, F03/F06/F08 abstain from false interpretation via UNSUPPORTED, and F04/F05 give the expected exact/orthographic READ. F07 was an oracle mismatch in its lexical assumption: R21 already has a grounded telephone sense and R22 returns POSSESS. The narrower write-safety claim was separately verified in the opt-in route with NO_CHANGE. C01/C02 **2/2 sequences** met their oracles. No overcorrection or unauthorized write observed in these public samples. Thai naturalness and sealed held-out remain separate Owner evaluation.
- Final re-freeze SHA-256 `1302693be2771bcf07bcf8cb2bb7e699f37f09909c7fc9bd258afa5d6f603fe0` after rejecting explicit false values passed as TurnKey. Existing Expected Results kept unchanged.

## Performance and verification

`python3 -B -m scripts.experiments.pilot_iterative_benchmark` Exit 0. CPython 3.14.8/macOS arm64. On the legacy 16-input workload p50/p95 **0.361/0.642 ms** (R21 same workload **0.343/0.604 ms** from its recorded run). The R22 eight-input reanalysis set p50/p95 **0.248/0.698 ms** with a maximum of 4 exact paths, 3 reparses and 2 semantic candidates; Python allocation peak 58,129 B. Process peak RSS **102.02 MB**. The multi-turn read/clarify mix p95 **0.653 ms** after warm-up. Five committed facts stayed at five during 80 actual lifecycle corrections; retained allocations at corrections 1/20/80 were **1,703 / 1,938 / 1,938 B** from the measured window, peak 51,034 B. This measures a bounded test workload rather than general process growth.

- Pilot **118/118**, Regression without Git **440/440** in 4.037 s, Live **4/4** in 0.819 s and pip check Exit 0. Full Suite inventory **452**, of which **12** require Owner execution. Latest Owner Full Suite remains **FAILED R16** with 9 failures and 2 errors. No Source Integrity changes.
- Added two experimental Pilot modules, contract, report, benchmark and test module. Existing Pilot Analyzer/model/features/grammar/CLI and README/DESIGN updated. Production baseline SHA-256 is unchanged.

A second benchmark pair on the same R22 workload gave legacy p95 0.597 ms, reanalysis p95 0.500 ms, multi-turn p95 0.690 ms and retained 1,656 / 2,220 / 2,455 B at corrections 1/20/80. Fixed facts/referents and small allocation drift are reported separately from peak RSS. Both runs used synthetic in-memory sinks for measuring execution time. Functional tests use real Conversation publication code and the CLI smoke uses a captured stdout pipe.

- Final CLI adapter verifies the actual stdout write length before committing and flushes through `deliver_reply`. Final Pilot fingerprint `de7e6a18828cfca7fcb57680a1b846bd26babb75f4b1108fa032a1bd5a4571a2`; this final sink change does not affect the Python benchmark path. End-to-end pipe tests passed in both modes, including debug output, memory read after successful publication and reset.
- Protected artifacts **6/6**, Production import blocker smoke, deterministic results and traces **40/40**, synthetic aggregate-only evaluator Protocol 2/3 MATCH 1/1 each. Feedback schemas **3/3** through Ajv 8.20.0 (4 valid, 9 invalid fixtures, existing v2 strictTypes warning).
- Documentation Consistency checked 4 Markdown files, 342 local links/anchors, 4 Python examples and 8 Bash snippets. Architecture Diagram Review compared actual routes with source and Mermaid 10.9.3 parsed **12/12**. Linux, Windows, GitHub rendering, Clean Clone, Remote CI, Merge and independent evaluation are NOT_TESTED. Latest Git-dependent Full Suite is still the Owner's R16 failure.
