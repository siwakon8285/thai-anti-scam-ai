# TASK-022 · Generalized Clause Composition

**OPEN / NEEDS INDEPENDENT REVIEW** · Experimental Thai Pilot Python API · CPython 3.14.8 on macOS arm64.

## Root cause and design choice

The lexical lattice already issued grounded `LINK` senses for `และ` (COORDINATION), `แต่` (CONTRAST) and `แล้ว` (TEMPORAL). The last word can also have an ASPECT reading. The lattice supplies alternatives. The position and the availability of two clause readings determine whether Grammar can use a link. [Project lexical senses](../experiments/thai_pilot/project_lexicon.jsonl#L102) · [Clause Grammar](../experiments/thai_pilot/grammar.py#L1244)

Two restrictions affected mixed frames. Before this change, `_sequence` opened local assessment readings only from an assessment-enabled coordination pair. `_direct_statement` accepted STATE and a narrowly scoped Graph-backed counted acquisition under SHARE. The Planner then required an exact period even when B1 had produced a valid proof for an AND pair. A new lexical sense alone could neither open CONTRAST in that Grammar branch nor authorize compound Publication. The earlier event-only CONTRAST and TEMPORAL paths already used `linked_clauses`. [H-187 baseline](TASK_022_INDEPENDENT_ACKNOWLEDGMENT.md) · [Runtime diff](TASK_022_GENERALIZED_CLAUSE_COMPOSITION_RUNTIME.diff)

The pinned PyBot reference separates normalization and clause splitting from intent and reply generation. That separation fits the existing Pilot architecture. Thai Discourse Treebank documents multiple form–sense pairings, which supports keeping the lexical sense separate from boundary and relation validation. A lexical alias table would leave the two runtime restrictions in place. Reusing Grammar, typed Relation and the admitted-owner Planner keeps the choice explainable and avoids a second clause parser. The experiment read the paper and the pinned source. [PyBot understanding snapshot](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/__init__.py) · [Prasertsom et al., 2024](https://aclanthology.org/2024.tacl-1.34/)

## Resource-only A/B/A

Before Runtime edits, A used `copula_knowledge()`. B used `build_knowledge(read_resource(StringIO(...)), base=A)` with two `LINK` forms, `อีกทั้ง` and `ทว่า`, both LEXICAL_ONLY. Calls used `analyze(text, knowledge=snapshot, graph_profile="E", conversation_foundation=True, acknowledge_independent=True)` on the same Runtime. The last replay used A again. A second B attempt declared each alias GROUNDED with its matching COORDINATION or CONTRAST concept. Both were rejected with `unreviewed_supplement_grounding`. [Supplement validation](../experiments/thai_pilot/knowledge.py#L408)

| Input | A | B | A replay |
| --- | --- | --- | --- |
| เขาไม่ดี และผมเป็นครู | SUPPORTED / ABSTAIN | Same | Same |
| เขาไม่ดี แต่ผมกินข้าว | UNSUPPORTED | Same | Same |
| เขาไม่ดี อีกทั้งผมเป็นครู | UNSUPPORTED | Same | Same |
| เขาไม่ดี ทว่าผมเป็นครู | UNSUPPORTED | Same | Same |

## Contract and Runtime trace

1. `analyze(..., compose_connectives=True)` propagates the policy to exact, orthographic and Graph-assisted parsing and the Planner. The default remains `False` to preserve prior profile behavior. [Public entry](../experiments/thai_pilot/__init__.py#L338) · [Graph reparse](../experiments/thai_pilot/__init__.py#L499)
2. Grammar requires a grounded lexical cue for the new pair, one direct asserted frame and one act per endpoint, and the supported coordination or contrast class. `_combine` carries the original actors, polarity, objects and quantity witnesses into the candidate and puts the cue on a typed Relation in source order. Registration and Admission still operate before Arbitration. [Grammar](../experiments/thai_pilot/grammar.py#L1244) · [Relation producer](../experiments/thai_pilot/grammar.py#L930) · [Registration](../experiments/thai_pilot/__init__.py#L50)
3. Planner keeps the exact B1 assessment proof for the selected owner. It checks the exact offered Frames, Acts and Relation against the registered candidate. It checks the issued LINK, source offsets, scope and endpoint ordering before issuing one Grant per supported Frame. `linked_clauses` receives the sanctioned relation and both clauses. Ambiguous selected candidates must share the same cue and the published Frame's exact evidence. The clarification only realizes the common Frame. [B1 cue validation](../experiments/thai_pilot/assessment_binding.py#L398) · [Planner](../experiments/thai_pilot/planner.py#L415) · [Realizer](../experiments/thai_pilot/realization.py#L197) · [Test-first contract](../docs/task-022-clause-connectives-contract.md)

## RED / GREEN and regression attribution

The behavioral RED ran the new test module in memory against the old public entry point with the future keyword omitted. It ran 5 methods, exited 1 with 12 failed subtests and 1 setup error. The copied-Relation control could not reach its intended assertion because the baseline produced no selected owner. The unsupported/nonboundary/TEMPORAL method passed in both runs. With the new keyword enabled, all 5 methods passed, including both source orders, exact WordNet witness, lexical possession quantity and rejection of copied or changed Relation. [Control source](../tests/test_thai_pilot_clause_connectives.py)

| Method in `ClauseConnectivesTests` | Baseline | Opt-in replay |
| --- | --- | --- |
| `test_coordination_and_contrast_preserve_clause_order_and_polarity` | FAIL, 4 subtests | PASS |
| `test_graph_acquisition_and_lexical_possession_keep_exact_quantities` | FAIL, 4 subtests | PASS |
| `test_ambiguous_peer_does_not_publish_the_competing_relation` | FAIL, 4 subtests | PASS |
| `test_nonboundaries_unknowns_and_unsupported_connectives_stay_bounded` | PASS | PASS |
| `test_foreign_relation_cannot_authorize_composite_reply` | ERROR, missing selected owner | PASS, both replaced Relations rejected |

```bash
PYTHONHASHSEED=0 /Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -B -m unittest -q \
  tests.test_thai_pilot_clause_connectives tests.test_thai_pilot_independent_acknowledgment \
  tests.test_thai_pilot_quantity_integrity tests.test_thai_pilot_concept_classifier
```

Focused run, **23 methods, exit 0**. The H-187 affected-suite replay plus the new module ran **214 methods**, exit 1. The comparator used record kind, full Test ID or Subtest ID, occurrence, status and terminal reason. All **877** historical records matched, with **23** new PASS records and **0 NEW_REGRESSION**. The 38 FAIL records and 4 ERROR records are **BASELINE_RED**. The 3 S1 typed-diagnostic skips are **BLOCKED_DEPENDENCY** and have the same reasons as H-187. The reused scope covers default A2/G6, R30, R35, R36, session R22, Snapshot/Graph ownership and quantity controls. [Per-ID regression ledger](TASK_022_GENERALIZED_CLAUSE_COMPOSITION_REGRESSION.json) · [Comparison baseline](TASK_022_INDEPENDENT_ACKNOWLEDGMENT_REGRESSION.json)

## Public Runtime and transfer

Called `analyze(text, compose_connectives=True)` on the following exploratory inputs. The expected interpretation came from the contract. These inputs were outside the RED examples. An observational spy delegated to the real Planner and Realizer. For each row with an assessment Grant, the proof seen by `_assessment_grant` was the same object returned in the plan's B1 admissions. The registered candidates selected in these rows passed Admission. Standard response deixis renders the input speaker as «คุณ».

| Input | Actual frame, relation and decision | Actual response |
| --- | --- | --- |
| เขาดีและผมไม่ได้กินข้าว | ATTRIBUTE positive + EAT negative (SPEAKER, ข้าว). COORDINATION. SUPPORTED, two Grants, one linked realization. **CORRECT** | เข้าใจครับ คุณกำลังประเมินคนที่พูดถึงว่า«ดี» และที่บอกคือคุณไม่ได้กินข้าว |
| ผมไม่ได้กินข้าวแต่เขาดี | EAT negative + ATTRIBUTE positive. CONTRAST. SUPPORTED, two Grants, one linked realization. **CORRECT** | เข้าใจครับ ที่บอกคือคุณไม่ได้กินข้าว แต่คุณกำลังประเมินคนที่พูดถึงว่า«ดี» |
| นี่ไม่ใช่หนังสือ แต่ผมดี | CLASSIFY negative (หนังสือ) + ATTRIBUTE positive. CONTRAST. SUPPORTED, two Grants, one linked realization. **CORRECT** | เข้าใจครับ ที่บอกคือสิ่งนี้ไม่ใช่หนังสือ แต่คุณกำลังประเมินตัวเองว่า«ดี» |
| เขาได้จักรยานมาสองคัน แต่ผมไม่ดี | ACQUIRE (จักรยาน, 2 คัน, Project `IS_A`) + ATTRIBUTE negative. CONTRAST. SUPPORTED, two Grants, one linked realization. **CORRECT** | เข้าใจครับ ที่บอกคือคนที่พูดถึงได้รับจักรยาน 2 คัน แต่คุณกำลังประเมินตัวเองว่า«ไม่ดี» |
| ผมดีและเขามีรถรางสองคัน | ATTRIBUTE positive + POSSESS (รถราง, 2 คัน, two Project `IS_A` edges). COORDINATION. SUPPORTED, two Grants, one linked realization. **CORRECT** | เข้าใจครับ คุณกำลังประเมินตัวเองว่า«ดี» และที่บอกคือคนที่พูดถึงมีรถราง 2 คัน |
| ผมดีแต่เขาได้ลามาสามตัว | AMBIGUOUS. Two admitted candidates, common positive ATTRIBUTE has the sole Grant. CLARIFY_INDEPENDENT, zero linked realizations. **PARTIAL** | เข้าใจครับ คุณกำลังประเมินตัวเองว่า«ดี». ส่วนที่ยังอ่านได้หลายแบบ ช่วยขยายความอีกนิดได้ไหมครับ? |
| ผมดีแต่ซซซ | UNSUPPORTED, preserves OOV range `(7, 10)`. No selected owner, Grant or linked realization. **UNSUPPORTED** | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? |
| ผมอ่านหนังสือแล้วเขากินข้าว | DO_ACTIVITY + EAT. TEMPORAL. SUPPORTED, two granted Frames, one linked realization through the existing event path. **CORRECT** | เข้าใจครับ ที่เล่าคือคุณอ่านหนังสือ แล้วคนที่พูดถึงกินข้าว |

Additional controls using the same entry point confirmed Project classifier evidence and WordNet THEME coexist when `เขามีจักรยานสามคัน` precedes `เขาได้ช้างมาสองตัว` with `และ`, and when the order is reversed with `แต่`. Both retained the 3 คัน and 2 ตัว quantities. `เขาดี แต่ผมมีหนังสือสองเครื่อง` remained UNSUPPORTED with no Grant. `เขาดีและผมกินข้าวแล้ว` realized COORDINATION and preserved the second clause's aspect. A clause with an omitted subject preserved the omission in both Frame and reply. Both punctuation A2 and G6 remained supported. The independent OOV period example `ผมไปร้านกาแฟมา. คุณทำอะไรได้` remained PARTIAL and retained the unknown span.

## Change integrity and closing gate

| Path | Before SHA-256 | After SHA-256 | Mode |
| --- | --- | --- | --- |
| `DESIGN.md` | `ef65ddf98eca587339c7f8ad25cadf3c26b7af2fe7462174b0a15c54a072dda0` | `c4b79c7c7852883902d68ab2e63ecbe4c3a905e8d2bc9bbd8207d1178593d711` | 0644 → 0644 |
| `README.md` | `b4e1f33740b7600148aff23210c56006726dc9a597992bc204a4ac9318d52467` | `f295d847c2092ff380be6047ad6e7f5c55a0e1acfdd6312ca965ff26c2b3b4e6` | 0644 → 0644 |
| `docs/task-022-clause-connectives-contract.md` | Absent | `db29d971aea053ad55bf2236d2a1b3df351acf798be8b1ef4e8af988fd1c9ae3` | 0644 |
| `experiments/thai_pilot/__init__.py` | `20b5b55560e90686a4c9d7f1fe50971561dfc09970bf58fcd75c90927ccc1c98` | `4be3efc1f1f6f7d52f9a193ae1542dbc8b1ccb6090ede64466d7fcbd043e8f08` | 0644 → 0644 |
| `experiments/thai_pilot/grammar.py` | `147db7f419a8a6a404f4bb567b0bc8b5122e14dbf05e43dbc6aae60811350087` | `9b738ac3a97d3106cad1d1ecc4078237be12c6f4d682de94a65708405ec7a61b` | 0644 → 0644 |
| `experiments/thai_pilot/planner.py` | `29976763dd9881dca7ee1b6a5dd75c44a31d1ab56408fa3bab029e98284b676d` | `8c7e26d96a8bc6656df49132a0bf62a4d289dd07e2fe73ab4086d89505a3d356` | 0644 → 0644 |
| `reports/TASK_022_GENERALIZED_CLAUSE_COMPOSITION_REGRESSION.json` | Absent | `f0bea479386cff3107215e599050fe3a90fa52418694c81cdd451ad799cd9483` | 0644 |
| `reports/TASK_022_GENERALIZED_CLAUSE_COMPOSITION_RUNTIME.diff` | Absent | `0b5e80c5d57347466b87a4b0fc738a7327e47d3706e545edfc1bb37742cb45a8` | 0644 |
| `tests/test_thai_pilot_clause_connectives.py` | Absent | `35d885361dd9aaf53ae076f676da02ab1f63dc4aaea7c256093521323204c7c4` | 0644 |

The inventory includes the Pilot, Production, tests, fixtures and expected results, datasets, scripts, documentation, existing reports and interpreter symlinks. Compared with the task-entry SHA-256, file-mode and symlink manifest, the changes are exactly those listed above plus this report. The original Frozen oracles and knowledge resources had identical content, modes and symlink targets. The Runtime diff was produced from the task-entry source verified against its recorded hashes.

Reviewed the affected README and DESIGN Mermaid nodes and arrows against the implemented paths. Mermaid rendering is NOT_TESTED. TASK-022 remains unchecked. The Owner's Full Suite entry point remains `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -B -m scripts.run_tests` after the Owner's Source Integrity verification.

## Remaining limitations

- The new assessment policy supports pairs of direct asserted clauses with grounded COORDINATION or CONTRAST through the Python opt-in. Missing or unsupported operands can leave the whole pair UNSUPPORTED. Mixed assessment plus TEMPORAL, coordination within a nominal phrase and arbitrary multi-link assessment chains remain outside the new contract.
- Generalization evidence covers these controlled and exploratory inputs. Owner Full Suite, broad replay beyond the affected suite, Remote CI, clean checkout, Linux, Windows, held-out evaluation and human naturalness evaluation are NOT_TESTED this round.
