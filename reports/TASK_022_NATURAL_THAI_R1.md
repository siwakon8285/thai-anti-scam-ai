# TASK-022 · Natural Thai Generalization R1

**OPEN / NEEDS INDEPENDENT REVIEW** · Experimental Thai Pilot Python opt-in · CPython 3.14.8 on macOS arm64.

## Root cause and architecture

`TextView` preserves RAW positions through NFC. The lattice already emits SPACE, punctuation and grounded `LINK` edges. Existing `คับ` resolves to the `ครับ` sense with its own surface, span and `PARTICLE_SPELLING` provenance. Contiguous, spaced and line-broken pairs already worked. An unlicensed form such as `เเต่` has no grounded CONTRAST edge. Neither whitespace nor a similar-looking spelling supplies a semantic relation. [Orthography](../experiments/thai_pilot/orthography.py#L108) · [Lattice](../experiments/thai_pilot/lexicon.py#L98)

`_event` removed a recognized tail for parsing, preserved it in `Frame.evidence` and ended the `Act` at the predicate's last operand. If that event came first, B1 saw non-layout content between the Act and LINK and rejected it with `INVALID_RELATION_EVIDENCE`. If it came second, B1 could prove the assessment but the Planner saw event evidence outside the Act and rejected joint publication with `UNSAFE_FRAME_COMPOSITION`. `_linked_statement` now gives the pre-registration asserted endpoint the full span when its own Frame already carries the exact tail evidence. It verifies the recognized core and suffix and blocks a question marker or final `คะ` from this assertion route. No role is supplied for an omitted subject or object. Evidence validation, B1 and the Planner continue to check the exact original Frames and link. [Event producer](../experiments/thai_pilot/grammar.py#L147) · [Endpoint repair](../experiments/thai_pilot/grammar.py#L1212) · [B1](../experiments/thai_pilot/assessment_binding.py#L398) · [Planner](../experiments/thai_pilot/planner.py#L449)

The pinned PyBot normalization module illustrates collecting surface variation at a single entry point. Here, surface variation already has an evidence-preserving lexical representation. Thai studies distinguish question particles from statement particles and document written variation between `คะ` and `ค่ะ`, especially with `นะ`. Folding those forms together would make assertion less predictable. A global normalization or a relaxed Planner span check would also leave the endpoint error in B1. The grammar-level repair applies the existing tail analysis and preserves source roles and scope. [Pinned PyBot normalization](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py) · [Tiratanti, 2022](https://so04.tci-thaijo.org/index.php/abc/article/view/237206) · [Thai Discourse Treebank](https://aclanthology.org/2024.tacl-1.34/)

## Resource-only A/B/A before Runtime edits

A used `copula_knowledge()`. B added one in-memory form using `build_knowledge(read_resource(StringIO(...)), base=A)`. The resource declared a local synthetic source and a form `ฮะ`, sense `s.081`, register `CASUAL`, variant `PARTICLE_SPELLING`. A2 replayed A. All calls used `knowledge=snapshot, graph_profile="E", conversation_foundation=True, compose_connectives=True`. The overlay illustrates an existing resource capability. It remains an exploratory hypothesis about a surface form and has no bundled entry.

| Input | A | B | A2 |
| --- | --- | --- | --- |
| เขาดีฮะแต่ผมไม่ได้กินข้าว | UNSUPPORTED, unknown `ฮะ` | SUPPORTED / ACKNOWLEDGE_INDEPENDENT, issued `ฮะ` edge | UNSUPPORTED |
| เขาดีคับแต่ผมไม่ได้กินข้าว | SUPPORTED / ACKNOWLEDGE_INDEPENDENT | Same | Same |
| เขาดีแต่ผมไม่ได้กินข้าวค่ะ | SUPPORTED / ABSTAIN | Same | Same |
| เขาดีนะครับแต่ผมไม่ได้กินข้าว | UNSUPPORTED | Same | Same |

The existing schema can express a licensed particle variant. The overlay cannot correct an Act whose span excludes evidence already held by its Frame, or introduce a stack grammar. [Supplement validation](../experiments/thai_pilot/knowledge.py#L408)

## Test-first and regression

The [behavioral contract](../docs/task-022-natural-thai-r1-contract.md) and five methods were written before the Runtime edit. Both RED and GREEN called the real public entry point with `compose_connectives=True`. The focused module used exit 1 before the edit and exit 0 after it.

| Test method | RED | GREEN |
| --- | --- | --- |
| `test_layout_and_nonquestion_punctuation_keep_explicit_relation` | 6 punctuation subtests failed. Contiguous, spaced and newline controls passed. | PASS |
| `test_final_markers_and_reviewed_variant_transfer_in_both_orders` | 8 subtests failed across both clause orders | PASS |
| `test_elliptical_event_does_not_borrow_roles` | FAIL when the elliptical event had a final particle | PASS |
| `test_question_unsupported_alias_and_nonboundary_do_not_assert` | 2 `คะ` cases had a supported reading | PASS |
| `test_unknown_ambiguous_and_independent_clause` | PASS | PASS |

```bash
PYTHONHASHSEED=0 /Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -B -m unittest -q \
  tests.test_thai_pilot_natural_thai_r1 tests.test_thai_pilot_clause_connectives \
  tests.test_thai_pilot_independent_acknowledgment tests.test_thai_pilot_quantity_integrity \
  tests.test_thai_pilot_concept_classifier
```

Focused **28 methods, exit 0**. Targeted replay **219 methods, exit 1**. Compared by record type, Test ID or Subtest ID, occurrence, status and reason. All **900** H-188 records matched. Added **32** passing records (5 methods, 27 subtests). **NEW_REGRESSION 0**, **BASELINE_RED 38 FAIL records and 4 ERROR records**. The **3 BLOCKED_DEPENDENCY** records are the existing R36 S1 typed diagnostic reader/binding skips. The replay covers explicit and punctuation pairs, Candidate isolation, Graph and WordNet, quantity, negation, R22 Session, Snapshot/Proof and OOV/partial. [Per-ID ledger](TASK_022_NATURAL_THAI_R1_REGRESSION.json) · [H-188 baseline ledger](TASK_022_GENERALIZED_CLAUSE_COMPOSITION_REGRESSION.json)

## Public Runtime and cross-construction transfer

The inputs below were exploratory probes outside the RED module. For comparison, replayed the same API, options and resources in a fresh process using the task-entry `_sequence` definition in memory. The current runs observed the real `linked_clauses` and assessment Grant calls. All selected owners passed Candidate Admission. Where there was an assessment Grant, the observed proof was the exact B1 object with the registered Snapshot. In complete explicitly linked pairs the observer saw one linked realization.

| Input | Before → Actual | Frames, ownership and relation | Actual response |
| --- | --- | --- | --- |
| คุณไม่ดีคับและเขาดื่มน้ำขิงสองขวดค่ะ | UNSUPPORTED → SUPPORTED, **CORRECT** | Negative ATTRIBUTE (ADDRESSEE) plus positive DO_ACTIVITY (THIRD_PARTY, น้ำขิง, 2 ขวด). COORDINATION. Two Grants and two Project class edges. | เข้าใจครับ คุณกำลังประเมินผมว่า«ไม่ดี» และที่บอกคือคนที่พูดถึงดื่มน้ำขิง 2 ขวด |
| ผมไม่ได้อ่านคับแต่เขาดีค่ะ | UNSUPPORTED → SUPPORTED, **CORRECT** | Negative DO_ACTIVITY (SPEAKER, omitted object) plus positive ATTRIBUTE (THIRD_PARTY). CONTRAST, two Grants. | เข้าใจครับ ที่บอกคือคุณไม่ได้อ่าน แต่คุณกำลังประเมินคนที่พูดถึงว่า«ดี» |
| เขาได้ช้างมาสามตัวครับ, แต่ผมดีนะ | SUPPORTED → SUPPORTED, **CORRECT** | ACQUIRE (THIRD_PARTY, ช้าง, 3 ตัว, WordNet THEME) plus positive ATTRIBUTE (SPEAKER). CONTRAST, two Grants. | เข้าใจครับ ที่บอกคือคนที่พูดถึงได้รับช้าง 3 ตัว แต่คุณกำลังประเมินตัวเองว่า«ดี» |
| ผมมีรถรางสองคันครับและเขาดีค่ะ | SUPPORTED → SUPPORTED, **CORRECT** | POSSESS (SPEAKER, รถราง, 2 คัน, two Project class edges) plus positive ATTRIBUTE (THIRD_PARTY). COORDINATION, two Grants. | เข้าใจครับ ที่บอกคือคุณมีรถราง 2 คัน และคุณกำลังประเมินคนที่พูดถึงว่า«ดี» |
| ผมดีครับแต่เขาได้ลามาสามตัว | AMBIGUOUS → AMBIGUOUS, **PARTIAL** | Two admitted owners. One exact common ATTRIBUTE Grant, no published relation and zero linked realizations. | เข้าใจครับ คุณกำลังประเมินตัวเองว่า«ดี». ส่วนที่ยังอ่านได้หลายแบบ ช่วยขยายความอีกนิดได้ไหมครับ? |
| เขาดีคะแต่ผมมีหนังสือ | SUPPORTED assertion → UNSUPPORTED, **UNSUPPORTED** | No admitted selection, Relation or Grant. The earlier assertion misread a question cue under the R1 contract. | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? |
| เขาดีครับแต่ฟฟฟ | UNSUPPORTED → UNSUPPORTED, **UNSUPPORTED** | Keeps `(12, 15)` for the OOV segment. No candidate selection, Relation or Grant. | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? |

`เขาดีครับ. ผมเป็นหมอ` retained the period-separated response. `ผมกินข้าวครับแต่เขาอ่านหนังสือค่ะ` retained the event-only composite path. `เขาอ่านแต่สมุด` did not promote a noun-phrase use of the cue to a clause relation. `เขาดีคับแต่เขาอ่านหนังสือ?` also withheld assertion. These probes establish observed transfer across lexical families and constructions in the stated scope.

## Change integrity and closing gate

| Path | Before SHA-256 | After SHA-256 | Mode |
| --- | --- | --- | --- |
| `DESIGN.md` | `c4b79c7c7852883902d68ab2e63ecbe4c3a905e8d2bc9bbd8207d1178593d711` | `ff20bfaa177ac61741f315d69cde44471ab0883d75eeb1b006c0e7d247b91c68` | 0644 → 0644 |
| `README.md` | `f295d847c2092ff380be6047ad6e7f5c55a0e1acfdd6312ca965ff26c2b3b4e6` | `f2ba26ee92f7a2f141c68dc7fccbb0a426c961b66801061c42462eaf4d06bdbb` | 0644 → 0644 |
| `docs/task-022-natural-thai-r1-contract.md` | Absent | `38be575bae957c4370b2690abba70701f320d5c81ea3dbe4b3388a0a6b2b9fcd` | 0644 |
| `experiments/thai_pilot/grammar.py` | `9b738ac3a97d3106cad1d1ecc4078237be12c6f4d682de94a65708405ec7a61b` | `1a3b0a86420847c388f5bc54789628358db2d67e3b39228509f68b46a4f1203c` | 0644 → 0644 |
| `reports/TASK_022_NATURAL_THAI_R1_REGRESSION.json` | Absent | `294a51104bf89f2d643354634ec93dcefd09fb673c022698676db0a6c92a66bb` | 0644 |
| `reports/TASK_022_NATURAL_THAI_R1_RUNTIME.diff` | Absent | `e9c8f7e435f1635d71800cd4b9044389fa8cb6acd5f2a262b149c490bcee5047` | 0644 |
| `tests/test_thai_pilot_natural_thai_r1.py` | Absent | `24ec8c2cd0408dca291bb1c8fa5cfc6ddc2f30dda0f3bd85f5ec97ff60c41e19` | 0644 |

The task-entry manifest covers Runtime, resources, tests and Frozen Expected Results, datasets, scripts, documentation, reports and the interpreter symlinks. Only the paths listed above and this report changed. Existing mode bits and symlink targets matched, as did the hashes of Frozen assets, Knowledge Resources and Production. The diff uses the captured source verified against the task-entry SHA-256. [Runtime diff](TASK_022_NATURAL_THAI_R1_RUNTIME.diff)

The README and DESIGN diagrams were reviewed against the grammar-to-registration path. External Mermaid rendering remains NOT_TESTED.

## Owner evaluation preparation

1. Write your own messages outside the repository and record the intended relation, event participants, omitted roles and negation scope before seeing any output. Include a second wording of each intended meaning.
2. Include a paired contrast that changes only question punctuation or a final particle, an event with quantity and a new noun, a genuinely ambiguous clause, and a naturally occurring nonboundary use of a connective. Include a free-form sample with none of these prompts to measure exposure to other gaps.
3. Run `analyze(text, compose_connectives=True)` from the repository root with `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -B`. Score semantic accuracy, completeness, inappropriate assertion and naturalness of the reply separately. Preserve unexpected and unsupported examples in the denominator. Share aggregate results while keeping held-out messages and their oracle outside the agent workspace.

## Remaining limitations

- Stacked endings such as `นะครับ`, unlicensed spellings `เเต่` / `เเละ`, semicolons at clause boundaries and unrestricted connective uses remain outside R1. The system preserves tail evidence in the covered pair and the existing Realizer does not reproduce register or punctuation emphasis from that evidence.
- Ellipsis support preserves omitted roles in otherwise licensed readings. Recovering omitted roles from discourse remains outside this scope. OOV and ambiguous clauses can still produce limited output or no interpretation.
- Owner Full Suite, Remote CI, broad replay beyond the affected suite, clean checkout, Linux, Windows, human naturalness and held-out generalization remain NOT_TESTED. TASK-022 remains unchecked.
