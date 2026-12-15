# TASK-022 Graph Authority & Detached Selection Runtime Repair

**`GRAPH_AUTHORITY_DETACHED_SELECTION_REPAIR_READY_FOR_INDEPENDENT_REVIEW` · 2026-12-08**

Experimental Thai Pilot ปฏิเสธ foreign และ mixed-owner witness ก่อนใช้ key ใน Graph Search และคง authority ของ exact witness เดิม. Candidate ที่ผ่านเพียง lexical path หรือถูก Registration ปฏิเสธไม่สามารถสร้าง Graph assertion ผ่าน detached capture. Test-first ผ่าน **14/14 methods และ 8/8 subtests**. Regression ตรง baseline ในชุดที่รัน. TASK-022 คง OPEN. [Test-first baseline](GRAPH_AUTHORITY_DETACHED_SELECTION_TEST_FIRST.md) · [Authority และ Admission Contract](../docs/thai-pilot-graph-authority-detached-selection-contract.md)

## สาเหตุและ Runtime Changes

| ขอบเขต | สาเหตุก่อนแก้ | พฤติกรรมหลังแก้ |
| --- | --- | --- |
| Graph Producer และ Issuer | Graph instance ใช้ร่วมกันได้หลาย Analysis. `matches()` ตรวจความสอดคล้องภายใน witness แต่ยังยืม object ที่ตรงกันทั้งชุดได้. Issuer เดิมเขียน registry ทับ | Producer จด exact witness กับ AnalysisOrigin, TextView และ Snapshot ใน RAM โดยใช้ weak references สำหรับอายุของ witness และ Analysis. Issuer ตรวจที่มานี้, Snapshot authority, Graph, head และ nested Evidence. Replay ใช้ canonical witness เดิม. [Producer](../experiments/thai_pilot/noun_inference.py#L181) · [Issuer](../experiments/thai_pilot/source_binding.py#L122) |
| Graph collection และ budget | Foreign witness ที่มาทีหลังทับ valid hypothesis ซึ่งมี key เดียวกัน ก่อน Grammar เห็นผล | Collector ตรวจ producer ก่อนจัดกลุ่มและก่อนใช้โควตา derived edges. เมื่อหมดงบ การส่งต่อใน `finally` เก็บเฉพาะ completed witnesses ที่ได้รับสิทธิ์. [Graph search](../experiments/thai_pilot/__init__.py#L445) |
| Registration และ detached capture | `capture()` เก็บ owner แม้ `issue_candidate()` ล้มเหลว. Candidate ที่ผ่าน path authority ยังอาจตก Source Coverage | `admit_candidate()` ใช้ structure, path ownership, evidence/coverage และ Candidate invariants เดิมก่อนจด admission ให้ exact owner. Capture ใช้ owner ที่ผ่านแล้ว หรือเรียก validation เดียวกัน. Spelling-variant projection ผ่าน Admission กับ Candidate record ที่อัปเดตแล้ว. [Admission](../experiments/thai_pilot/source_binding.py#L214) · [Capture](../experiments/thai_pilot/source_binding.py#L264) |
| Source Selection และ Planner | รายการ owner, ดัชนี และ Frame projection ทำให้ Graph-backed event เข้า Realizer ได้โดยขาด full admission | `SourceSelection.admitted_owners(view)` ทวน exact owner, source, Turn, cutoff และ receipt ของ Snapshot/path ปัจจุบัน. `_result()` ตัด selection ที่ไม่มีสิทธิ์และงดส่ง Frame เมื่อเหลือแต่ทางอ่านที่ตก. Planner ตรวจ receipt และ exact Frame ก่อนใช้ source-backed projection. Assessment publication ตรวจ receipt คู่กับ S/R/B/C. [Analysis result](../experiments/thai_pilot/__init__.py#L112) · [Selection](../experiments/thai_pilot/source_binding.py#L353) · [Planner](../experiments/thai_pilot/planner.py#L455) |

Frozen S2 และ Normative มีการเรียก B1 เพื่อตรวจ Assessment projection โดยตรง แม้ต่อมาจะปฏิเสธหลักฐานบางส่วน. Runtime คง owner และ projection ของ typed Assessment เพื่อให้ตรวจเหตุผลเดิมได้. สิทธิ์เผยแพร่มาจาก exact owner ใน admission registry และ proof ที่ Planner ตรวจซ้ำ. Graph-backed Candidate ที่ถูกปฏิเสธไม่มีสิทธิ์ใช้เส้นทางวินิจฉัย Assessment เพื่อเลือก Frame. [Ownership Data Flow](../docs/thai-pilot-graph-authority-detached-selection-contract.md#ownership-data-flow)

## RED → GREEN ราย Test ID

ใช้ไฟล์ Non-Frozen เดิมและคง SHA-256 ของ oracle `41e0900da1a85fa8ae35079c0d021d53bb747923874d2c80235bda68305b1b45`. รัน `unittest` แบบ guarded ใน RAM ด้วย CPython 3.14.8, macOS arm64, Unicode 16.0.0 และ `PYTHONHASHSEED=0`. [Exact tests](../tests/test_thai_pilot_graph_authority_detached_selection.py)

| Test ID ใน `tests.test_thai_pilot_graph_authority_detached_selection` | Baseline | หลังแก้ |
| --- | --- | --- |
| Issuer · `test_same_owner_native_issuance` | PASS | PASS · exact producer authority |
| Issuer · `test_repeated_same_owner_issuance_is_idempotent` | `repeat=1` PASS, `repeat=2` PASS | PASS ทั้ง 2 · canonical witness เดิม |
| Issuer · `test_equal_witness_cannot_replace_original_same_owner_authority` | RED | PASS · copy แทน canonical witness ไม่ได้ |
| Issuer · `test_foreign_issued_proof_cannot_move_between_analyses` | RED | PASS · donor คง authority, ผู้รับได้ 0 edges |
| Issuer · `test_fresh_edge_cannot_adopt_foreign_proof_and_evidence` | RED | PASS · fresh edge ที่ยืม proof ไม่ได้ authority |
| Issuer · `test_direct_issuer_checks_nested_operand_evidence` | RED | PASS · foreign nested Evidence ถูกปฏิเสธ |
| Issuer · `test_foreign_predicate_cannot_rebind_a_current_proof` | RED | PASS · foreign head ถูกปฏิเสธและ witness เดิมอยู่ |
| Issuer · `test_mixed_owner_witness_preserves_both_snapshots_in_both_offer_orders` | A→B และ B→A กรณี `foreign_first=False` RED, กรณี `foreign_first=True` PASS | PASS ทั้ง 4 subtests · คง authority ของทั้งสองฝั่งและความกำกวม |
| Detached · `test_detached_capture_keeps_valid_exact_candidate` | PASS | PASS · exact owner และ Proof เดิม |
| Detached · `test_rejected_foreign_candidate_cannot_be_captured_as_selectable` | RED | PASS · 0 capture/select owners |
| Detached · `test_path_issuance_cannot_replace_complete_admission` | RED | PASS · `SOURCE_GAP` ได้ 0 selectable owners |
| Detached · `test_mixed_capture_keeps_valid_projection_in_both_candidate_orders` | `foreign_first=False` RED, `foreign_first=True` RED | PASS ทั้ง 2 · valid projection resolve, rejected select ว่าง |
| Detached · `test_foreign_only_detached_result_has_no_selected_frame_or_realization` | RED | PASS · 0 selected indices, 0 Frames, 0 Realizer |
| Detached · `test_planner_rejects_owner_with_path_issuance_but_no_admission` | RED | PASS · งดเผยแพร่และ 0 Realizer |

Issuer 2 PASS / 6 RED → 8 PASS. Detached 1 PASS / 5 RED → 6 PASS. ผลหลังแก้มี 0 FAIL, 0 SKIP, 0 Fixture Error และ 0 Test Error. Exit 1 ก่อนแก้และ Exit 0 หลังแก้.

```sh
PYTHONHASHSEED=0 python3 -B -m unittest -v tests.test_thai_pilot_graph_authority_detached_selection
```

## Public Pipeline และ Internal Fault Injection

Public controls ส่งข้อความจาก Development/Regression ผ่าน `analyze()` ด้วยโปรไฟล์ E และตรวจ identity ของ owner, Snapshot และ derived Lexeme. ใช้ profiler ใน RAM นับการเข้า Realization functions โดยคงผลของฟังก์ชันเดิม. Exit 0.

| Public control | Analysis / Planner | Selected indices / Frames | Realization function calls |
| --- | --- | ---: | ---: |
| Unique Graph reading | `SUPPORTED / ACKNOWLEDGE_EVENT` | 1 / 1 | 2 |
| Graph ambiguity · Snapshot A | `AMBIGUOUS / CLARIFY_GRAPH_SENSE` | 2 / 0 | 0 |
| Graph ambiguity · Snapshot B จาก resource overlay ใน RAM | `AMBIGUOUS / CLARIFY_GRAPH_SENSE` | 2 / 0 | 0 |
| Shared independent acquisition · R35 | `PARTIAL / ACKNOWLEDGE_QUANTITY` | 2 / 2 | 11 |
| Graph budget · `max_graph_steps=1` | `ABSTAIN / INCOMPLETE` | 0 / 0 | 0 |

Controlled internal probes ตรวจเพิ่มว่า A/B และ B/A ของ exact valid Candidate แข่งกับ foreign NounProof หรือ path ที่ตก coverage แล้ว valid owner ยังถูกเลือกทั้ง 4 กรณี. Direct Planner handoff ที่ selection ว่างหรือส่ง foreign Frame แม้จะมี valid owner คนอื่นได้ `ABSTAIN` และ 0 Realizer ทั้ง 3 กรณี. การส่ง Graph payload แบบไม่มีดัชนีหรือดัชนีผิดชนิดได้ 0 Frames และ 0 Realizer ทั้ง 2 กรณี. Probes ใช้ object จาก Public Analyzer แล้วปรับเฉพาะ payload ที่ boundary ใน RAM. การรันนี้เป็น Internal Fault Injection. [Test fixture และ provenance](GRAPH_AUTHORITY_DETACHED_SELECTION_TEST_FIRST.md#ผล-test-first)

## Graph Budget Preservation

Graph Budget 3/3 methods, 4/4 subtests ตรวจว่าขอบ derived-edge cap เก็บเฉพาะงานที่อยู่ในงบ, การหมด graph steps เก็บ completed edges ในทั้งสอง traversal orders และการหมดงบก่อน hypothesis แรกไม่มี Graph evidence. Search Budget Preservation ทั้งชุดผ่าน 10/10. Diagnostics คงหลักฐานที่ตรวจแล้ว แต่ required cutoff ไม่มี selected Frame และไม่ส่ง Realizer. [Budget test source](../tests/test_thai_pilot_search_budget_preservation.py)

## Regression Matrix

Baseline และหลังแก้ใช้ selection เดียวกันผ่าน `python3 -B -` และ `unittest` ใน RAM. Audit hook กั้น subprocess, network, write และพาธต้องห้าม. `Guard hits []`. เปรียบเทียบ inventory digest ของ Test IDs, FAIL/ERROR/SKIP/BLOCKED ราย Test ID และ Subtest ID และยอด PASS subtests ของแต่ละชุด. สรุปและรายการ outcome ตรงกันทั้ง 23 บรรทัดใน 11 regression groups. Full Suite ที่เรียก DevelopmentRunner เป็นขอบ Owner. [Baseline scope](GRAPH_AUTHORITY_DETACHED_SELECTION_TEST_FIRST.md#regression-matrix)

| ชุด | PASS ก่อนและหลัง | FAIL methods | ERROR methods | SKIP methods | BLOCKED subtests | Exit ก่อนและหลัง |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Graph Proof Ownership | 9/9 | 0 | 0 | 0 | 0 | 0 |
| Graph Budget | 3/3 | 0 | 0 | 0 | 0 | 0 |
| Search Budget Preservation รวม Graph Budget | 10/10 | 0 | 0 | 0 | 0 | 0 |
| Authoritative Replay | 5/5 | 0 | 0 | 0 | 0 | 0 |
| TASK-022G | 8/8 | 0 | 0 | 0 | 0 | 0 |
| Cache/Session Provenance | 6/6 | 0 | 0 | 0 | 0 | 0 |
| Frozen S1-A02 | 2/3 | 0 | 1 | 0 | 0 | 1 |
| Frozen S1 | 36/42 | 2 | 1 | 3 | 0 | 1 |
| Frozen S2 | 47/91 | 33 | 11 | 0 | 0 | 1 |
| Normative Exact Wire | 97 PASS subtests | 0 | 0 | 0 | 9 | 0 |
| R35 | 10/10 | 0 | 0 | 0 | 0 | 0 |
| Session / Publication | 20/20 | 0 | 0 | 0 | 0 | 0 |
| Broad | 383/460 | 46 | 28 | 3 | 0 | 1 |

Frozen S1-A02 คง Fixture Error เดิมเมื่อ `FOREIGN_LEXICAL_PATH` ทำให้ไม่มี Candidate สำหรับ unpack. Frozen S1/S2 และ Broad คง `BASELINE_RED` และ SKIP ตามตาราง. Normative มี 18 methods, 15 methods ผ่านครบ และ 3 methods มี BLOCKED subtests. Unexpected Regression หลังแก้ = 0 ในชุดที่รัน. ระหว่างพัฒนาเคยพบ Regression จากการตัด typed inspection records ก่อน B1 และการตรวจ projection ก่อนรายงาน `MISSING_OWNER`. การแก้แยก inspection authority ออกจาก publication authority และคืนลำดับ reason เดิม โดยใช้ oracle เดิมทุกครั้ง.

## Change Integrity

Inventory ก่อนเริ่ม 403 paths และหลังแก้ 405 paths ใน project root และ approved directories. ไฟล์เดิมเปลี่ยน 7, ไฟล์เดิมตรงกัน 396, เพิ่มเอกสาร 2, ลบ 0. เปรียบเทียบ SHA-256, file modes และ symlink targets. ทุกไฟล์ที่แก้และเพิ่มมี mode `0644`. ผล mode changes และ symlink target changes เป็น 0. Production, Knowledge Resources, Tests, Frozen Expected Results และรายงาน RED เดิมตรงก่อนเริ่ม. ไม่มี Git, external dependencies หรือ datasets เพิ่ม.

| Runtime file | SHA-256 ก่อนแก้ | SHA-256 หลังแก้ |
| --- | --- | --- |
| `experiments/thai_pilot/__init__.py` | `778687db86c5a18f88e4aec1082c1d4b43cf2c048ef85613f5cf6a817621e7dc` | `3a0f5ecf0a4d43b2ff09aa754a9112a92cc0c9d6b79bbf62ef88970962ae6e07` |
| `experiments/thai_pilot/noun_inference.py` | `28fffc0cd113a96ce2f09efdd2ed735f5aaebf3e06b93e47327e022f6eb5b3cc` | `1511e8a1fb09165a745dcb6e2f14756befc91f502445feffa64dfbd01051252b` |
| `experiments/thai_pilot/planner.py` | `678b863745a7c0dbfbd29b8aace9b0e59280bae12f2115cf2c726f2483064b35` | `111669763eb5a46c0e7b664049cec67fa1d582b92dbf8f1d8008cb452b121e88` |
| `experiments/thai_pilot/source_binding.py` | `43e427655519bfa0176588d1624273d48660896896251a2ef873ad25ec6c9894` | `2f8198c4abf977ae07f3056ef1df0db7b3c849a016288ee6d858a2fc8db8ab33` |

อัปเดต README architecture, DESIGN และ Authority Contract ตามเส้นทาง Runtime. ตรวจลิงก์และ anchors 59 รายการ, โครงสร้าง Mermaid 16 แผนภาพ, README shell syntax 3 blocks และ Python examples 3 blocks ได้ Exit 0. เพิ่มรายงานนี้และ Human Evaluation Contract. Development History H-166 เก็บสถานะรอ Independent Review. [README](../README.md) · [Development History](../DESIGN.md#h-166--featv01-contextual-conversation--task-022-graph-authority-and-detached-selection-runtime-repair)

## Foundation Gap Register และ Human Evaluation

| ประเด็น | สถานะ | ขอบเขต |
| --- | --- | --- |
| Graph issuer identity, canonical replay และ A/B order | VERIFIED | Mixed/foreign witness และ same-owner control ใน Runtime ปัจจุบัน |
| Detached Graph Admission, source projection และ Planner/Realizer | VERIFIED | Foreign-only, source-gap, valid/foreign mixed และ direct handoff controls |
| Cache/Turn isolation, Shared PARTIAL และ Graph Budget | VERIFIED | ภายใน targeted และ regression cases ที่รัน |
| ภาษาที่รองรับและ cross-construction, RAW/NFC component, Role/Scope และ Snapshot coverage นอก regression | PARTIALLY VERIFIED | มีหลักฐานจาก cases เดิมตาม Regression Matrix. การรันนี้ไม่ขยายขอบผลตรวจ Foundation ไปยังทุก construction |
| Unbound typed previews | PARTIALLY VERIFIED | Typed R35 และ Frozen S1 คงผลเดิม. ขอบนี้มีไว้ตรวจ typed Planner projections โดยไม่มี publication authority ของ Public Analysis |
| Real User Validation, sealed held-out, perf/cross-platform, Mermaid rendering และ Remote CI | NOT_TESTED | ยังไม่มีข้อมูลจากคนหรือ Human Evaluation จริงในรอบนี้ |

แผนรอบถัดไปให้ Owner ใช้ข้อความที่คนเขียนเองโดยยินยอม เก็บชุด blind นอก workspace และแยกคะแนน semantics, เหตุผลของการงดสรุป และความเป็นธรรมชาติของคำตอบ. ใช้ผล Public Regression และ fault injection เป็นหลักฐานทางวิศวกรรมก่อน Human Evaluation. [Human Evaluation Contract](../docs/thai-pilot-human-evaluation-contract.md)
