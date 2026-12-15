# TASK-022-R24 · Generalized semantic composition

Experimental `thai-pilot.r24.1`. Standalone default and opt-in multi-turn use the existing commands. TASK-022 unchecked and TASK-012 Manual Review Pending 32/32. [Behavioral contract](../docs/thai-pilot-r24-contract.md)

## Root causes and reuse

| Subsystem | R23 gap reproduced | R24 implementation |
| --- | --- | --- |
| Lexical selection and predicate arguments | In «ฉันไปตลาดมาเหนื่อยมาก», «ตลาด» already has a grounded NOUN sense and a reviewed place declaration. «ห้าง» has external recognition but no selected place proof. | Reuse the lattice, typed noun/place checks and role-scoped graph. Neither place name was added or patched. `_nominal` assembles MOVE plus eligible aspect: destination PRIOR/COMPLETED and origin COMPLETED. Quantity, classifiers and event modifiers reuse their existing rules |
| Boundary, event and scope | `_affect_elaboration` in R23 required DO_ACTIVITY and an affect degree. Its partial route only accepted UNKNOWN complements. In R23 tests these constraints intentionally guarded against accepting «ห้าง → ล้าง». | `_implicit_elaboration` reuses the local parser on both sides, requires a positive prior/completed event, and recognizes MOVE, activity and ACQUIRE without a fixed set of activities or nouns. In `_analyze`, eligible exact paths can enter a COMPOSITION stage before spelling. The resulting frames preserve distinct scope, aspect and participants |
| Unresolved roles, re-segmentation and graph | The unresolved prefix was a span without typed argument evidence. Graph-assisted reparse originally required a single frame. | `_unresolved_motion` stores a candidate DESTINATION or ORIGIN with original evidence and a category only when supported. This carries no location inference. Exact external recognition protects the span from spelling substitution. Graph can reparse the same composition with one licensed proof when available. `_combine` retains the graph evidence |
| Multiple frames and omitted participants | `_sequence` combined whole lexical segments with simple clauses only, and adjacency offered little evidence of shared participants. | Reuse local recomposition inside supported explicit chains. Positive MOVE with an explicit participant can control the omitted subject of a dependent activity licensed by «เพื่อ». The child stays PURPOSE / INTENDED with SHARED_ACTOR evidence and no assertion that it happened. Affect keeps an unspecified experiencer. Existing context and memory adapters still handle published evidence independently |
| Pragmatic planning and realization | `_compose` gave a generic acknowledgment for mixed families such as POSSESS + FEEL even when both frames were correct. | `_report_chain` selects a one-to-one frame/act chain and relation-compatible content. Shared realization handles nominal quantities, event tense and aspect, affect degree, negation and connectives. A question routes through its existing answer strategy after compatible content acknowledgment. Unresolved content can prompt clarification without echoing an unverified argument |

Research used Muansuwan's distinction between directional constructions and linear order, and Sudmuk's evidence that motion sequences can admit both temporal and purposive interpretations. R24 therefore uses an overt purpose cue and keeps the existing rules for implicit directional activities. The project does not assume adjacency signals causal or shared-subject relations. [Muansuwan, Directional Serial Verb Constructions in Thai](https://web.stanford.edu/group/cslipublications/cslipublications/HPSG/HPSG00/hpsg00muansuwan.html) · [Sudmuk, Syntax and Semantics of Serial Verb Constructions in Thai](https://web.stanford.edu/~bresnan/cholthicha-HANDOUT2.pdf)

Reiter and Dale distinguish content determination, ordering, sentence aggregation and realization. R24 applies this separation with the existing Plan plus ordered Acts and typed Relations, avoiding a second AST or knowledge source. Static inspection of PyBot `bot/compose/clause.py` at `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` shows clause-local question inference guarded by strong earlier intent. The project uses that general arbitration principle. The reference was neither run nor copied. [Reiter and Dale, Building Applied NLG Systems](https://www.cambridge.org/core/journals/natural-language-engineering/article/abs/building-applied-natural-language-generation-systems/FEB374A3FF652F06D8567A6FAB2EF36E) · [Pinned PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py)

## Runtime flow

```mermaid
flowchart LR
    Lex["Shared lexical lattice · คำและ sense ที่แข่งขันกัน"] --> Phrase["Typed phrase slots · จุดหมาย ต้นทาง จำนวน และส่วนขยาย"]
    Phrase --> First["First-pass grammar · ทางอ่านอนุประโยคและขอบเขต"]
    First -->|ยังไม่ครบและมี cue| Retry["Bounded clause re-analysis · ประกอบทางเลือกจากหลักฐานเดิม"]
    Retry -->|พบช่องที่ยังตีความไม่ได้| Partial["Partial frame and candidate role · รักษาหลักฐานและความไม่แน่นอน"]
    Retry --> Arbitration["Arbitration · กรอบ ฉากความหมาย และความสัมพันธ์"]
    First --> Arbitration
    Partial --> Arbitration
    First -->|UNKNOWN ที่แก้ได้| Recovery["Orthographic recovery · ไม่แทนที่คำที่รู้จักโดยพลการ"]
    Recovery --> Arbitration
    Arbitration --> Plan["Response planning · เลือกเป้าหมายและเนื้อหา"]
    Plan --> Sentence["Sentence planning · ลำดับกรอบและคำเชื่อม"]
    Sentence --> Thai["Thai realization · ผู้กระทำ เวลา ขั้วและระดับ"]
    Thai --> Display["Standalone or opt-in publication · แสดงคำตอบและ provenance"]
```

## Evaluation

- **RED → GREEN.** Initial six methods produced 10 failed assertions and one error. Two development examples were clarified before Runtime edits to test unmarked elaboration rather than the explicit temporal cue «แล้ว»; the unresolved-role oracle was corrected to the actual half-open Unicode span [4,8). Final eight methods pass, including independent Planner frames, bounded exhaustion, context publication and resource-only transfer.
- **Paired R23 → R24 development.** On the six new-workload probes below, full frame coverage was **2/6 → 5/6**, partial **1/6 → 1/6**, unsupported **3/6 → 0/6**. The quantity/affect contrast already had its frames and relation in R23; R24 adds content from both to the reply. «ฉันไปตลาดมาเหนื่อยมาก» gives EXACT 12/0, COMPOSITION 8/1, no orthographic stage. «ผมไปห้างมาสนุกมาก» gives EXACT 12/0 and COMPOSITION 8/1 partial, ORTHOGRAPHY 0/0 and GRAPH 38/0, with the candidate role only. Counts are attempts/readings; an attempted graph inspection is not a selected proof. The public regression covers unchanged source-coordinate and context behavior.
- **Controlled transfer.** Destination/origin and aspect 3/3; event/affect composition 4/4 (MOVE, reading, work, acquisition); multi-frame chain and question planning 2/2; explicit purpose and controlled actor 2/2 with two purpose negatives; standalone partial and mixed partial 2/2 with four scope controls. Quantity, contrast, degree and negation are checked with independently constructed frames.
- **Resource-only.** With the same Python and local JSONL only, sense-grounded phrase → role → frame → reply transfer **0/4 → 4/4**. A local place inherits a reviewed location class and enters single movement, elaboration and purpose. A distinct activity surface enters both prior-event and purpose constructions. The competing «แก» actors remain AMBIGUOUS 1/1; the mismatched classifier stays UNSUPPORTED 1/1. The fixture is embedded in the test and not part of the runtime knowledge base.
- **Fresh Agent exploratory after freeze.** Expected status/relations matched **8/9** target probes (**7 full**, **1 safe partial**); the expected response fragments also matched **8/9**. Four controls covering conditional, reported, question and different-subject purpose returned unsupported without a false interpretation. No accepted overcorrection was seen across these 13 probes. The unhandled «ผมไปร้านกาแฟมาเหนื่อยมาก» exposes an unresolved multi-token complement: `_unresolved_motion` accepts a single noun edge or an all-UNKNOWN run; a mixed complement still fails. These are public Agent results, separate from Owner evaluation.
- **Integrated Pilot.** In a real pipe using `--multi-turn`, the two Owner-derived motion probes reported COMPOSITION and published with memory NO_CHANGE. `ทำอะไรได้ → ถามคุณ` still used a published clarification antecedent. The publication test checks a partial plus quantity, a typed but unresolved noun and a purpose frame against the same RAM snapshot. Ordinary semantic frames and candidate references have no memory authorization.

Fresh targets: «เมื่อเช้าเขาไปสถานีมาเบื่อมาก», «ฉันมาจากตลาดแล้ว», «เขาไปสถานีเพื่อทำงาน», «ผมมีแก้ว 2 ใบ แต่เขาไม่เหนื่อยมาก», «พรุ่งนี้ฉันจะไปห้องสมุดเพื่ออ่านหนังสือ», «เขาไปบ้านมาดีใจมาก และฉันมีขนม 3 ชิ้น», «ผมได้ขนมมา๗ชิ้นสนุกมาก», «ผมไปห้างมาเหนื่อยมาก», «ผมไปร้านกาแฟมาเหนื่อยมาก». Controls: «ถ้าฉันไปตลาดมาเหนื่อยมาก», «เขาพูดว่า“ฉันไปตลาดมาเหนื่อยมาก”», «ฉันไปห้างมาเหนื่อยมากไหม», «ผมไปตลาดเพื่อเขาอ่านหนังสือ».

## Performance and scope

macOS, venv Python 3.14.8. Each row uses 240 warm analyses (six prompts × 40), one traced batch of six results, and high-water RSS in the same process. Candidate and stage-attempt counts are for one six-input pass. Comparisons use the actual pre-edit R23 Runtime. Process RSS is observational.

| Workload | p50 / p95 ms R23 → R24 | Traced peak KiB | Process max RSS MB | Candidates | Stage attempts |
| --- | --- | --- | --- | --- | --- |
| Prior greeting, clarification, outing, affect and phase workload | 0.176 / 0.209 → 0.203 / 0.225 | 50.5 → 51.0 | 98.25 → 96.24 | 7 → 7 | 19 → 19 |
| Motion, aspect, purpose and mixed-frame workload | 0.520 / 0.718 → 0.448 / 0.926 | 146.8 → 115.2 | 98.25 → 96.35 | 3 → 6 | 124 → 129 |

The second set used «ผมไปห้างมาสนุกมาก», «ฉันไปตลาดมาเหนื่อยมาก», «เมื่อวานผมมาจากสถานีแล้ว», «ฉันไปห้องสมุดเพื่ออ่านหนังสือ», «ผมมีสมุด 2 เล่ม แต่เขาเหนื่อยมาก», «วันนี้ผมไปทำงานมาเหนื่อยมาก». The prior set used «สวสดี», «ทำอะไรได้», «ถามคุณ», «วันนี้ผมไปเที่ยวมา», «สนุกมาก», «เริ่มวิ่งช้า». Serialized interpretations and recovery traces matched in 48/48 repeated comparisons. Exhaustion of the existing composition budget leaves no selected frame.

Coverage remains limited for mixed unresolved compounds, arbitrary nested clauses, uncued purpose and resultatives, multiple competing discourse referents, and purpose mixed with another relation. Scoped complex hypotheses/reports can remain unsupported. Relation paths are linear for the new Planner chain; existing comparison, answer-knowledge and scope strategies remain available. The Owner-held-out evaluator protocol and criteria are unchanged; neither this report nor the public suite establishes naturalness or broad language coverage.

## Verification and file inventory

- Guarded unittest discovery: **457/457** without Git (Exit 0, 3.880 s), including **135/135 Pilot**. Full Suite inventory **469 methods**, with 12 reserved for Owner's candidate worktree. The latest Owner Full Suite is R16 **FAILED, 9 failures / 2 errors**. Source Integrity and assertions remain in place.
- Live **4/4** (Exit 0, 0.767 s), pip check Exit 0, Protected artifacts **6/6** by SHA-256, and Feedback schemas **3/3** through Ajv (four valid accepted, three invalid rejected, existing v2 strictTypes warning). Production imported with a Pilot import blocker active.
- Documentation Consistency and Architecture Diagram Review verified the changed data flows, including the separate partial and complete reanalysis paths. Mermaid 10.9.3 parsed **22/22** checked Markdown diagrams. Linux, Windows, clean clone, GitHub rendering, Remote CI, Merge and independent Owner evaluation remain unverified.
- Freeze receipt from the existing evaluator: Pilot `5fb00e19e12e39ce5caec7fd1fa2be744aa45a0c93b25fc0f843653ba795c68b`, Production `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`.
- R24 runtime files: `__init__.py`, `evaluate.py`, `experimental_context.py`, `grammar.py`, `interactive.py`, `knowledge_r17.py`, `model.py`, `planner.py`, `realization.py` and the new `semantic_r24.jsonl` under `experiments/thai_pilot`. Tests and documentation: `tests/test_thai_pilot_r24.py`, README, DESIGN, R24 contract and this report.
