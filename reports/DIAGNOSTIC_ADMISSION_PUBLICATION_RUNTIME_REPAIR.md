# TASK-022 Diagnostic Admission Publication Runtime Repair

**`DIAGNOSTIC_ADMISSION_PUBLICATION_REPAIR_PENDING_REFERENCE_REPLAY` · 2026-12-10**

Experimental Thai Pilot แยก diagnostic inspection ออกจาก Candidate Admission และ Publication Authority แล้ว. ปิด Diagnostic Publication Bypass ทั้ง **5 methods / 7 subtests** จากชุด Test-first เดิมโดยรักษา positive controls, index semantics และ Frozen diagnostic wire. ชุด Diagnostic Publication ผ่าน **14/14 methods และ 33/33 subtests**, Frozen focused ผ่าน **3/3 methods**, และไม่มี unexpected regression ในชุดที่รัน. รันตรวจสอบในสภาพแวดล้อมนี้ด้วย **CPython 3.12.13** พร้อม deferred annotations ใน RAM เนื่องจากไม่มี CPython 3.14.8 binary ในเครื่อง; การตรวจซ้ำบน CPython 3.14.8 เป็น `PENDING_REFERENCE_REPLAY`. TASK-022 คง OPEN. [Test-first RED](DIAGNOSTIC_ADMISSION_PUBLICATION_TEST_FIRST.md) · [Contract](../docs/thai-pilot-graph-authority-detached-selection-contract.md#proposed-diagnostic-admission-และ-publication-separation) · [Development History](../DESIGN.md#h-168--featv01-contextual-conversation--task-022-diagnostic-admission-publication-runtime-repair)

## 1. Root Cause และกลไกที่แก้

| จุดตรวจใน Runtime | Root Cause เดิม | การซ่อมใน Experimental Pilot |
| --- | --- | --- |
| `_assessment_proposal()` | ตรวจเพียงชนิด `AssessedFrame` และไม่มี `graph_inferences` ทำให้ wrapper ที่ `assessment=None` และ path ที่มี `GRAPH_INFERRED` เข้าช่อง diagnostic assessment ได้ | ตรวจทั้ง `not candidate.graph_inferences`, ไม่มี `Lexeme` ที่มี `inference` หรือ `status == "GRAPH_INFERRED"` ใน `lexical_path`, และต้องมี `AssessedFrame` ที่ `type(frame.assessment) is QualityAssessment`. [Classifier](../experiments/thai_pilot/source_binding.py#L348-L359) |
| `AnalysisSources.capture()` และ `owner_of_projection()` | การถือ diagnostic owner ทำให้ valid peer แข่งกันหรือ projection resolution สับสนเมื่อมี candidate ที่ตก admission | `capture()` เก็บเฉพาะ admitted owners หรือ `_assessment_proposal` เพื่อตรวจย้อนหลังโดยไม่เพิ่มลง `invocation.admitted`. `owner_of_projection()` เลือกจาก `candidate_is_admitted(owner)` ก่อน และ fallback ไป `_assessment_proposal` เฉพาะเมื่อ `not eligible and inspect_assessment`. [Source binding](../experiments/thai_pilot/source_binding.py#L272-L326) |
| `SourceSelection`, `admitted_owners()` และ `publication_issue()` | การมี owner ใน `SourceSelection.owners` ถูกนำไปใช้ต่อใน Planner แม้ไม่มี admission receipt | `admitted_owners(view)` คืนเฉพาะ owner ที่ `publication_issue(view, owner) is None` ซึ่งทวน `owner_issue(view, owner)` และ `candidate_is_admitted(owner)` ครบทุกชั้น. [Selection](../experiments/thai_pilot/source_binding.py#L363-L407) |
| `Planner`, Event fallback และ `PublicationGrant` | `plan()` ไม่ได้กรอง diagnostic peers ออกจาก valid admitted owners และ Event route ยังขาด `PublicationGrant` กับการตรวจ exact `Frame`/`Act`/`Relation` ก่อน Realizer | `plan()` ตรวจ `view_has_analysis_binding(view)` เมื่อ `_selection is None`, กรอง `_selection.owners` เป็น `admitted` เมื่อมี valid owner, และส่งทุก non-assessment projection ผ่าน `_plan_with_frame_grants()` เพื่อตรวจ `admitted_owners`, `_owns_projection()` (`is` identity), ห้าม `frame.assessment is not None`, และออก `PublicationGrant` ก่อน Realizer. [Planner](../experiments/thai_pilot/planner.py#L455-L643) · [Admission](../experiments/thai_pilot/admission.py#L70-L84) |
| `_result()` | ยอมให้ rejected wrapper/assessment คง `selected_indices` และไหลเข้า Planner Event fallback หรือปนกับ valid owner | คง `inspection_frames` สำหรับ B1 ขณะกรอง `selected_indices` และ `selected` ตาม `admitted` เมื่อ `len(admitted) != len(selected)` และ `(has_analysis_binding(origin) or not assessment_projection)` พร้อมล้าง `frames` เมื่อไม่มี owner ที่ได้รับสิทธิ์. [Result](../experiments/thai_pilot/__init__.py#L112-L176) |

```mermaid
flowchart LR
    C["Candidate Registration"] -->|ปฏิเสธ| D["Diagnostics · ไม่มี admission receipt"]
    C -->|ผ่านครบ| A["Admission · exact CandidateOwner ใน invocation.admitted"]
    D -->|เฉพาะ typed QualityAssessment| B1["B1 Inspection · บันทึกเหตุปฏิเสธ"]
    A --> S["SourceSelection.admitted_owners()"]
    S -->|Assessment| BA["admit_assessment + _publish_assessment"]
    S -->|Event / Fragment| FG["_plan_with_frame_grants + _owns_projection"]
    BA -->|ผ่าน S/R/B/C และ publication_issue| G["PublicationGrant · exact Frame"]
    FG -->|ผ่าน exact Frame/Act/Relation และไม่มี assessment| G
    G --> R["Realizer"]
    D -.->|ถูกปฏิเสธทุก boundary| X["ABSTAIN หรือ UNSUPPORTED · 0 Realizer"]
```

## 2. RED → GREEN Evidence

เทียบผล Test-first RED จาก [รายงาน RED](DIAGNOSTIC_ADMISSION_PUBLICATION_TEST_FIRST.md) (11 methods, 24 PASS / 7 RED subtests) กับการรันซ้ำบน Runtime ปัจจุบันด้วย CPython 3.12.13 (deferred annotations ใน RAM, `PYTHONHASHSEED=0`, `tests.test_thai_pilot_diagnostic_publication_separation`, **14 methods / 33 subtests**):

| Test ID | ก่อนแก้ (RED) | หลังแก้ (CPython 3.12.13 ใน RAM) |
| --- | --- | --- |
| `test_dap_01_frame_wrapper_does_not_create_assessment_proposal` | 1 PASS / 1 RED subtest (`empty assessment wrapper`) | PASS (2/2 subtests) |
| `test_dap_02_diagnostic_owner_has_no_receipt` | PASS | PASS |
| `test_dap_03_planner_authority_is_invariant_under_wrapper_and_diagnostic_owner` | 3 PASS / 1 RED subtest (`wrapped=True, diagnostic_owner=True`) | PASS (4/4 subtests) |
| `test_dap_04_result_authority_is_invariant_under_wrapper_and_diagnostic_capture` | 2 PASS / 2 RED subtests (`wrapped=True` ทั้ง 2 แขน) | PASS (4/4 subtests) |
| `test_dap_05_foreign_and_path_only_events_cannot_realize` | PASS (4/4 subtests) | PASS (4/4 subtests) |
| `test_dap_06_mixed_detached_event_preserves_only_authorized_candidate` | PASS (8/8 subtests) | PASS (8/8 subtests) |
| `test_dap_07_rejected_typed_assessment_retains_diagnostic_without_publication` | 1 PASS / 1 RED subtest (`handoff='result'`) | PASS (2/2 subtests) |
| `test_dap_08_mixed_typed_assessment_preserves_authorized_partial_projection` | 0 PASS / 2 RED subtests (`invalid_first=False/True`) | PASS (2/2 subtests) |
| `test_dap_09_native_event_and_independent_assessment_publish` | PASS (2/2 subtests) | PASS (2/2 subtests) |
| `test_dap_10_native_graph_ambiguity_retains_both_admitted_alternatives` | PASS | PASS |
| `test_dap_11_public_intake_rejects_wrapped_graph_fault_and_preserves_valid_competitor` | PASS (3/3 subtests) | PASS (3/3 subtests) |
| `test_dap_12_event_publication_grant_owns_the_realized_frame` | เพิ่มหลัง RED | PASS · ยืนยัน `PublicationGrant` อ้าง exact `owner`, `origin` และ `frame` |
| `test_dap_13_owned_event_frame_cannot_publish_with_an_unowned_act` | เพิ่มหลัง RED | PASS · copied `Act` ไม่ผ่าน `_owns_projection` และได้ 0 Realizer |
| `test_dap_14_bound_source_cannot_use_unbound_event_preview` | เพิ่มหลัง RED | PASS (2/2 subtests) · bound view ปฏิเสธ unbound Event preview |
| **รวม** | **6 PASS / 5 RED methods (24/7 subtests)** | **14/14 PASS methods, 33/33 PASS subtests, 0 FAIL, 0 ERROR, 0 SKIP (Exit 0)** |

## 3. Positive / Negative Controls และ Cross-type Probes

- **Positive Controls**: Native Event (`เขาดื่มโกโก้` → `SUPPORTED / ACKNOWLEDGE_EVENT`, 1 Frame), Native Independent Assessment (`PARTIAL / ACKNOWLEDGE_SCOPED`, 1 `assessment_clause`), Licensed PARTIAL (`tests.test_thai_pilot_r35` 10/10 methods / 45 subtests), Graph Ambiguity (`AMBIGUOUS / CLARIFY_GRAPH_SENSE`, 2 alternatives, 0 Realizer), Resource-only Transfer (`tests.test_thai_pilot_foundation_runtime_transfer` 3/3 PASS).
- **Cross-type Mixed & Direct Assessment Probes (RAM)**:
  - Valid Event + Rejected Assessment Peer (ทั้ง `A/B` และ `B/A` บน `capture()`/`_result()` และ direct `plan()`): คง `ACKNOWLEDGE_EVENT` และ Realizer ทำงานเฉพาะ valid Event.
  - Valid Assessment (`PARTIAL`) + Rejected Event Peer (ทั้ง `A/B` และ `B/A` บน `capture()`/`_result()` และ direct `plan()`): คง `ACKNOWLEDGE_SCOPED` และ `assessment_clause` 1 ครั้ง.
  - Same-view Lexical Event (`เขากินข้าว`) + Rejected Assessment Peer (`selected_indices=(0, 1)`): กรองเหลือ index ของ valid Event และคง `ACKNOWLEDGE_EVENT`.
  - Direct `SUPPORTED` Assessment (`เขาไม่ดี`) + Rejected Assessment Peer (`selected_indices=(0, 1)`): กรองเหลือ index ของ valid Assessment และคง `ACKNOWLEDGE_SCOPED` (1 `assessment_clause`).
- **Frozen Diagnostic Wire**: `SharedPartialProjectionTests.test_b_projection_owner_is_registered_but_not_selected` ยังคง `selected_indices=(1,)` และ `ABSTAIN / FOREIGN_OWNER` (0 Realizer).

## 4. Regression Matrix

รันด้วย **CPython 3.12.13** + deferred annotations ใน RAM (`PYTHONHASHSEED=0`, ไม่มี Git) เทียบกับ [Baseline ก่อนแก้](DIAGNOSTIC_ADMISSION_PUBLICATION_TEST_FIRST.md#regression-comparison):

| ชุดทดสอบ | Baseline ก่อนแก้ | หลังแก้ (CPython 3.12.13 ใน RAM) | Delta เทียบ Baseline |
| --- | --- | --- | --- |
| Diagnostic Publication (`test_thai_pilot_diagnostic_publication_separation`) | 6/11 (24 PASS / 7 RED subtests) | **14/14** (33/33 subtests, 0 fail/err/skip) | +5 RED เป็น GREEN และ +3 tests ใหม่ |
| Frozen Focused (`SharedPartialProjectionTests` · `test_b`, `test_c_missing`, `test_e`) | 3/3 | **3/3** (จากทั้งหมด 3/7 ในไฟล์) | คงเดิม |
| Graph Authority / Detached Selection (`test_thai_pilot_graph_authority_detached_selection`) | 14/14 | **14/14** (8/8 subtests) | คงเดิม |
| Graph Proof Ownership (`test_thai_pilot_graph_proof_ownership`) | 9/9 | **9/9** (6/6 subtests) | คงเดิม |
| Graph Budget (filtered from `test_thai_pilot_search_budget_preservation`) | 3/3 | **4/4** (4/4 subtests; filter `'graph'` ในชื่อจับได้ 4 methods) | คงเดิม |
| Search Budget Preservation (`test_thai_pilot_search_budget_preservation`) | 10/10 | **10/10** (12/12 subtests) | คงเดิม |
| Authoritative Replay (`test_thai_pilot_search_budget_evidence`) | 5/5 | **5/5** (11/11 subtests) | คงเดิม |
| TASK-022G (`test_thai_pilot_neutral_source_coverage`) | 8/8 | **8/8** (21/21 subtests) | คงเดิม |
| Cache/Session Provenance (`B04/B05/B06/B14/B15/B16`) | 6/6 | **6/6** (27/27 subtests) | คงเดิม |
| Frozen S1-A02 (`test_a02_` ใน `test_thai_pilot_r36_s1`) | 2/3 (0 fail / 1 err) | **2/3** (0 fail / 1 err) | คง Baseline Fixture Error เดิม |
| Frozen S1 (`test_thai_pilot_r36_s1*`) | 36/42 (2 fail / 1 err / 3 skip) | **36/42** (202 subtests pass, 7 fail / 1 err / 3 skip) | คง Baseline เดิม |
| Frozen S2 (9 modules, 91 methods) | 47/91 (67 fail / 34 err records) | **50/91** (302 subtests pass, 60 fail / 34 err records) | **+3 methods ฟื้นเป็น PASS**, 0 newly failing |
| Normative Exact Wire (`test_thai_pilot_normative_exact_wire`) | 15/18 (97 PASS / 9 BLOCKED) | **15/18** (97 PASS / 9 BLOCKED, 0 fail/err) | คงเดิม |
| R35 (`test_thai_pilot_r35`) | 10/10 | **10/10** (45/45 subtests) | คงเดิม |
| Session / Publication (`PublicationRecoveryTests` + `test_session_foundation`) | 20/20 | **20/20** (81/81 subtests) | คงเดิม |
| Broad Regression (460-method selection without Git) | 383/460 (104 fail / 65 err / 3 skip) | **386/460** (1,778 subtests pass, 97 fail / 65 err / 3 skip) | **+3 methods ฟื้นเป็น PASS**, 0 newly failing |
| Core / Production / Session (28 modules) | — | **308/308** (0 fail / 0 err / 0 skip) | ผ่านทั้งหมด |

สาม methods ใน Frozen S2 และ Broad ที่ฟื้นจาก FAIL เป็น PASS หลังแก้คือ `test_gc_h01_fixed_partial_projection_owner_survives_permutation`, `test_gc_j02_wrong_partial_projection_cannot_reach_realization` และ `test_s2_m06_reorder_keeps_selection_source_and_plan` ซึ่งเดิมถูก rejected diagnostic peer ตัดสิทธิ์เช่นเดียวกับ DAP-08. ไม่พบ regression ใหม่ในทุกชุดที่ตรวจ.

## 5. Change Integrity

- **Production Runtime (`thai_ai/`, 22 ไฟล์)**: SHA-256 group digest `1459600c6e1d2ebf22be940a7382e150a436f1906cbaf218a6e4522396da3b63` (ไม่เปลี่ยนแปลง).
- **Knowledge Resources (28 ไฟล์)**: SHA-256 group digest `66671e62689bde0c86ac1486845007629a63538303575f2dfd0ed3b2cf2db815` (ไม่เปลี่ยนแปลง).
- **Frozen S1 (2 ไฟล์) / Frozen S2 (13 ไฟล์)**: `b68fc9c4efa0d6572beca210f9e2aec471bf053120afca7382c6b2c776d1e9bd` และ `bc4cf674f06e2418cbf23bed15f1e64a4f4ce9616c2bad8a352a7b6767540921` (คงเดิม; S2 รวม Fixture Migration ที่ Owner อนุมัติแล้ว).
- **Experimental Pilot ที่แก้ในรอบซ่อม**:
  - `experiments/thai_pilot/__init__.py`: `e55c2b8cb09d478b47fc5b6f8f31627a77f65121d23d0ae19fee9fc64c826a2d`
  - `experiments/thai_pilot/source_binding.py`: `19fa1d0314f006b4c59d5fc3216c6ff72db4d08bee569ff7ed2bc1e450c3a525`
  - `experiments/thai_pilot/planner.py`: `d13ac381658bc7ea2a9d0319eccb2473f9d2201cd1065c743ed5b25383f3aa00`
- **Tests และ Documentation**:
  - `tests/test_thai_pilot_diagnostic_publication_separation.py`: `649cfb04856008f20d7b52ee3419b4e3d90b645546e4d291cdf37e85c26732d8`
  - README Python examples 3/3 ผ่านบน CPython 3.12.13 (deferred annotations ใน RAM) และไม่มี trailing whitespace ในไฟล์ที่ตรวจ. ไม่มีการใช้ Git, ไม่เพิ่ม dependencies และไม่เพิ่ม datasets.

## 6. Remaining Foundation Gaps และ NOT_TESTED

| ประเด็น | สถานะ | ขอบเขตและข้อจำกัด |
| --- | --- | --- |
| Reference Interpreter Replay | `NOT_TESTED` | `.venv/bin/python3.14` ชี้ไปยัง `/opt/homebrew/opt/python@3.14/bin/python3.14` ที่ไม่มีในเครื่อง จึงรันด้วย CPython 3.12.13 + deferred annotations ใน RAM; ต้องรันซ้ำบน CPython 3.14.8 ก่อนปิด Gate |
| Owner Full Suite (`scripts.run_tests`) และ Git/CI | `NOT_TESTED` | ชุดตรวจที่เรียก Git (`test_development_runner`, `test_run_tests`) และ Remote CI อยู่ในขอบ Owner |
| Diagnostic Codec / Historical Reference | `BLOCKED_DEPENDENCY` | 9 subtests เดิมใน Normative Exact Wire และ 3 decoder skips ใน Frozen S1 |
| Remaining Frozen Incompatibilities | `BASELINE_RED` | 41 non-PASS methods ใน Frozen S2 และ S1-A02 Fixture Error เดิมยังรอการตัดสินจาก Owner |
| Human Evaluation, Held-out, Linux/Windows, Mermaid Render | `NOT_TESTED` | ยังไม่ได้ทดสอบบนแพลตฟอร์มอื่น, ชุด held-out หรือการประเมินโดยมนุษย์ |
