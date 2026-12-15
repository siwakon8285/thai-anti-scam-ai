# TASK-022 Diagnostic / Admission / Publication Separation

**`DIAGNOSTIC_ADMISSION_PUBLICATION_RED_READY_FOR_INDEPENDENT_REVIEW` · 2026-12-08**

ทดสอบ Runtime ปัจจุบันด้วย Non-Frozen oracle ได้ **6 PASS / 5 Behavioral RED methods** และ **24 PASS / 7 RED subtests**. Fixture Error, Test Error และ SKIP เป็น 0. ยืนยันว่า diagnostic owner เปิดทางให้ rejected Event ไปถึง Realizer ได้ และ rejected Assessment ทำให้ valid Assessment งดเผยแพร่ทั้ง A/B และ B/A. Runtime Repair และการยืนยัน GREEN รอ Owner กับ ChatGPT ตรวจรับ. TASK-022 คง OPEN. [Proposed Contract](../docs/thai-pilot-graph-authority-detached-selection-contract.md#proposed-diagnostic-admission-และ-publication-separation)

## Root Cause และ Exact Replay

ใช้ Graph Candidate จาก Public Analyzer เก็บ exact AnalysisOrigin, Snapshot, lexical path และ Graph Lexeme เดิม. ใน RAM ล้าง `graph_inferences` แล้วห่อ Event Frame เป็น `AssessedFrame` ที่ `assessment=None`. Registration ปฏิเสธตามที่ควร แต่ detached handoff ยังนำ payload ไปถึง Planner. Guarded replay ได้ Exit 0 ตามเงื่อนไขการสังเกต ซึ่งยืนยันพฤติกรรมผิดเดิม. Expected Results ในชุดอัตโนมัติกำหนดให้ปฏิเสธการเผยแพร่.

| จุดตรวจ | Actual Runtime |
| --- | --- |
| Registration | `FOREIGN_GRAPH_PROOF` ขณะที่ exact Graph Lexeme ยังอยู่ใน lexical path |
| `capture()` และ `select()` | diagnostic owner 1, admitted owners 0 |
| Publication receipt check | `CANDIDATE_NOT_ADMITTED` |
| Direct Planner | `ACKNOWLEDGE_EVENT`, 2 Realization calls |
| `_result()` ผ่าน detached capture | `SUPPORTED / ACKNOWLEDGE_EVENT`, `selected_indices=(0,)`, 1 Frame, 2 Realization calls |

`_assessment_proposal()` ใช้ชนิด `AssessedFrame` กับรายการ `graph_inferences` ที่ผู้ส่งระบุ จึงรับ wrapper ที่ไม่มี Assessment payload แม้ Graph Lexeme ยังอยู่ใน path. จากนั้นด่าน Event ใน Planner ใช้การมี diagnostic owner เป็นเงื่อนไขให้ข้ามการตรวจ exact Frame. เมื่อ `_plan_supported_assessments()` ไม่พบ `.assessment` จึงคืนการควบคุมให้ Event route. `_result()` ใช้ classifier เดียวกันเพื่อคง index และ Frame แม้ `admitted_owners()` ว่าง. [Classifier](../experiments/thai_pilot/source_binding.py#L338) · [Planner guard](../experiments/thai_pilot/planner.py#L463) · [Result projection](../experiments/thai_pilot/__init__.py#L134)

กรณี Assessment จริงยังมีปัญหาอีกด้านหนึ่ง. Native independent Assessment ที่มี Admission แข่งกับ diagnostic record ที่ถูกปฏิเสธด้วย `ROLE_NOT_LICENSED`. `independent_readings()` รับ owner ทั้งสองเข้าไปประเมิน. B1 รายงาน `ACCEPTED` ให้ exact valid owner และ `ROLE_NOT_LICENSED` ให้ rejected peer แต่ Planner นำการปฏิเสธของ peer ไปใช้ตัดสิทธิ์ทั้งกลุ่ม. ได้ `PARTIAL / ABSTAIN`, indices `(0, 1)` และ 0 Realizer ทั้งสองลำดับ. [Partial assessment planner](../experiments/thai_pilot/planner.py#L417) · [PARTIAL handoff](../experiments/thai_pilot/planner.py#L492)

## Test-first Matrix

ชื่อ methods อยู่ใน `tests.test_thai_pilot_diagnostic_publication_separation`. Direct Planner และ `_result()` เป็น controlled handoff ใน RAM. Public tests แยก native controls จากกรณีฉีดข้อมูลที่ Grammar → Registration. Realizer counter นับการเข้า functions ของ Realization module โดยไม่แทนค่าที่ฟังก์ชันคืน. [Non-Frozen tests](../tests/test_thai_pilot_diagnostic_publication_separation.py)

| Test ID | Expected | Actual ราย Subtest ID |
| --- | --- | --- |
| `test_dap_01_frame_wrapper_does_not_create_assessment_proposal` | Frame type และ Graph claim ที่หายไปไม่ทำให้ `assessment=None` กลายเป็น typed proposal | `frame='event'` PASS. `frame='empty assessment wrapper'` RED เพราะ classifier คืน `True` |
| `test_dap_02_diagnostic_owner_has_no_receipt` | diagnostic owner ไม่มี receipt และไม่ได้ Admission จาก capture | PASS |
| `test_dap_03_planner_authority_is_invariant_under_wrapper_and_diagnostic_owner` | งดเผยแพร่และ 0 Realizer ทุกคู่ `wrapped × diagnostic_owner` | PASS สำหรับ `(False, False)`, `(False, True)`, `(True, False)`. RED สำหรับ `(True, True)` ได้ `ACKNOWLEDGE_EVENT` และ 2 calls |
| `test_dap_04_result_authority_is_invariant_under_wrapper_and_diagnostic_capture` | 0 selected indices, 0 Frames, 0 calls ทุกคู่ `wrapped × detached_capture` | PASS เมื่อ `wrapped=False` ทั้งสองแขน. RED เมื่อ `wrapped=True`, `detached_capture=False` ได้ `((0,), 1, 0)` และ `True` ได้ `((0,), 1, 2)` |
| `test_dap_05_foreign_and_path_only_events_cannot_realize` | foreign NounProof และ path ที่ผ่าน issuance แต่ตก coverage ไม่มีสิทธิ์เผยแพร่ | PASS ทั้ง 4 คู่ `case='foreign'/'coverage' × handoff='planner'/'result'`. Path-only issuance ผ่านในแขน coverage ตามที่กำหนด |
| `test_dap_06_mixed_detached_event_preserves_only_authorized_candidate` | เพิ่ม rejected diagnostic แล้ว valid Event คง Plan, exact Frame และ selected owner | PASS ทั้ง 8 คู่ `case='missing graph claim'/'foreign lexical path' × invalid_first=False/True × handoff='planner'/'result'` |
| `test_dap_07_rejected_typed_assessment_retains_diagnostic_without_publication` | rejected typed Assessment ไม่มีสิทธิ์เผยแพร่. คง PARTIAL verdict พร้อม 0 selected indices และ Frames | `handoff='planner'` PASS. `handoff='result'` RED ได้ `((0,), 1, 0)` |
| `test_dap_08_mixed_typed_assessment_preserves_authorized_partial_projection` | คง valid exact Frame, `PARTIAL / ACKNOWLEDGE_SCOPED` และ selected index ของ valid owner เพียงรายการเดียว | RED ทั้ง `invalid_first=False` และ `True`. ได้ `PARTIAL / ABSTAIN`, indices `(0, 1)` และ 0 calls |
| `test_dap_09_native_event_and_independent_assessment_publish` | Public Event และ independent Assessment ใช้ exact admitted Frames เผยแพร่ได้ | PASS ทั้ง `case='event'` และ `'assessment'`. Assessment ใช้ `assessment_clause` 1 ครั้งและยังมี unknown span |
| `test_dap_10_native_graph_ambiguity_retains_both_admitted_alternatives` | คง 2 licensed alternatives, 2 Synsets และ 0 calls | PASS · `AMBIGUOUS / CLARIFY_GRAPH_SENSE` |
| `test_dap_11_public_intake_rejects_wrapped_graph_fault_and_preserves_valid_competitor` | Registration ปฏิเสธ wrapper. valid Event คงเดิมเมื่อแข่ง และ lexical PARTIAL ที่มีสิทธิ์คงอยู่เมื่อไม่มี valid Graph hypothesis | PASS ทั้ง `offer='invalid only'`, `'valid first'` และ `'invalid first'` |

| ชุด | PASS methods | Behavioral RED methods | PASS subtests | RED subtests | Fixture Error | Test Error | SKIP | Exit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Diagnostic / Admission handoff | 3 | 5 | 19 | 7 | 0 | 0 | 0 | 1 |
| Public Pipeline | 3 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |
| รวม | 6 | 5 | 24 | 7 | 0 | 0 | 0 | 1 |

```sh
PYTHONHASHSEED=0 python3 -B -m unittest -v tests.test_thai_pilot_diagnostic_publication_separation
```

ผลราย Subtest ใช้ `unittest` ผ่าน `python3 -B -` ใน RAM เพื่อแยก Fixture Error กับ Test Error. CPython 3.14.8 บน macOS arm64, Unicode 16.0.0. Audit hook กั้น subprocess, sockets, writes และพาธต้องห้าม โดย `Guard hits []`.

## Public Pipeline Replay

Public Analyzer โดยไม่มี fault injection เผยแพร่ unique Graph Event และ independent Assessment ตาม exact owners. Ambiguous Graph text ยังคง 2 alternatives และไม่เรียก Realizer. ใน fault injection ที่ Grammar นั้น Public Registration ปฏิเสธ wrapper ด้วย `FOREIGN_GRAPH_PROOF` ทั้งสามลำดับ. แขน valid-first และ invalid-first ยังได้ valid Event.

แขน invalid-only ของ Graph มี lexical Candidate อิสระที่ได้ `PARTIAL / CLARIFY`, `UNKNOWN_COMPLEMENT` และ 0 calls. คำอ่านนั้นตรงกับ Public replay ที่งดส่ง Graph hypotheses. รอบแรกของ Non-Frozen DAP-11 เคยกำหนดให้ทั้ง Analysis เป็น `ABSTAIN` หรือ `UNSUPPORTED` และได้ RED 1 subtest เพิ่ม. การสังเกต control ยืนยันว่าเงื่อนไขนั้นจะทำให้คำอ่านที่ได้รับ Admission สูญหาย. จึงตรึง oracle ให้ตรงพฤติกรรมที่ต้องรักษา โดยเทียบกับ lexical control และตรวจ exact owner กับ Frame. ผลรอบแรกคือ 5 PASS / 6 RED methods และ 19 PASS / 8 RED subtests. หลังปรับ DAP-11 ได้ 6 PASS / 5 RED methods และ 20 PASS / 7 RED subtests. จากนั้นเพิ่ม foreign lexical path controls ใน DAP-06 ซึ่งผ่านอีก 4 subtests. Frozen Expected Results ตรงเดิม.

## Frozen Diagnostic Wire

`SharedPartialProjectionTests.test_b_projection_owner_is_registered_but_not_selected` ใช้ Frozen diagnostic projection และกำหนด `selected_indices=(1,)` พร้อม `ABSTAIN / FOREIGN_OWNER`. Probe ของ fixture นี้ใน RAM คืน diagnostic owner 1, admitted owners 0 และตรง oracle เดิม. การล้าง `selected_indices` ทุกกรณีโดยดู receipt อย่างเดียวจะขัดกับ diagnostic wire นี้. DAP-04 และ DAP-07 กำหนดผลของ authoritative selection เมื่อใช้ native Candidate จาก Analysis และ Snapshot จริงที่ Registration ปฏิเสธ. ก่อนแก้ Runtime ให้ตรวจแยกสอง wire ตามหน้าที่โดยคง Frozen Assertions. หากจำเป็นต้องเปลี่ยนความหมายของ Frozen field ให้ Owner ตัดสินก่อนดำเนินการ. [Frozen exact assertion](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L86)

## Regression Comparison

รันก่อนและหลังเพิ่ม Non-Frozen Tests. ใช้ Test ID inventory และรายการ FAIL, ERROR, SKIP, BLOCKED ราย Test ID/Subtest ID. ตรงกันทั้ง 23 บรรทัดของ 11 ชุดที่ใช้ตัวกรองเดิม รวมทั้งตรงกับ Independent Runtime Verification. Broad คง denominator 460 โดยแยก targeted suites. PASS subtests ของ broad suites เทียบเป็นยอดรวมตามข้อมูล baseline. Full Suite ที่เรียก DevelopmentRunner สำหรับ Git อยู่ในขอบ Owner. [Regression scope เดิม](GRAPH_AUTHORITY_DETACHED_SELECTION_RUNTIME_REPAIR.md#regression-matrix)

| ชุด | PASS / ทั้งหมด | FAIL methods | ERROR methods | SKIP methods | BLOCKED subtests | Exit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Graph Authority / Detached Selection | 14/14 | 0 | 0 | 0 | 0 | 0 |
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

Frozen S1-A02 คง Fixture Error เดิมจาก `FOREIGN_LEXICAL_PATH` ก่อน unpack. Frozen S1/S2 และ Broad คง `BASELINE_RED` และ SKIP เดิม. Normative มี 18 methods โดย 15 PASS ครบและ 3 มี BLOCKED subtests. Unexpected Regression ในชุดเดิม = 0.

## Change Integrity

ตรวจ SHA-256, file mode และ symlink targets ก่อนและหลังใน inventory ที่อนุญาต. ก่อน 405 paths หลัง 407 paths. เปลี่ยน `DESIGN.md` และ Authority Contract เดิม. เพิ่มรายงานนี้และ Non-Frozen test อย่างละ 1 ไฟล์. 403 paths เดิมตรงกันทุกค่า, 0 deletions, 0 mode changes และ 0 symlink target changes. Runtime, Production, Knowledge Resources, Tests เดิม และ Frozen Expected Results ตรงเดิม. Oracle ใหม่มี SHA-256 `d7c86a89e4da19ceb6bdf85afead58f5982faed98c460e4d6b46162655a47969`. ไม่มี Git, dependencies หรือ datasets เพิ่ม. History H-167 คง TASK-022 `[ ]`. [Development History](../DESIGN.md#h-167--featv01-contextual-conversation--task-022-diagnostic-admission-publication-test-first)

ตรวจความสอดคล้องของ README usage, DESIGN และ Contract กับซอร์สปัจจุบัน. Link/anchor check 71 รายการ, Mermaid structure 17 แผนภาพ, README shell syntax 3 blocks และ Python examples 3 blocks ได้ Exit 0. README คงเดิมในรอบ RED. แผนภาพใหม่มีป้าย Proposed. การ render Mermaid เป็น `NOT_TESTED`.

## NOT_TESTED

GREEN หลังซ่อม Publication Gate, การเข้าถึงช่องโหว่ด้วยข้อความล้วน, Human Evaluation, held-out, แพลตฟอร์มอื่น และ Remote CI ยังไม่ได้ทดสอบ. ขอบผลตรวจ Public Pipeline คือ Development/Regression controls ที่ระบุและ fault injection ที่ Grammar. สัญญาและ RED พร้อมให้ Owner และ ChatGPT ตรวจรับก่อน Runtime Repair.
