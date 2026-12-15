# TASK-022 · Event Evidence Lineage & Candidate Isolation

**`TEST_FIRST_RED_READY_FOR_INDEPENDENT_REVIEW` · TASK-022 OPEN**

ชุด Non-Frozen ใหม่ยืนยันข้อบกพร่อง 3 จุดบน Experimental Pilot ใน checkout ปัจจุบัน. ผลสุดท้าย **8 methods, 4 PASS / 3 RED / 1 BLOCKED**. ในระดับ subtest ได้ **23 PASS / 12 RED / 0 ERROR / 2 BLOCKED**, Exit `1`. [Executable oracles](../tests/test_thai_pilot_event_evidence_isolation.py)

## Root Cause Evidence

| ID | หลักฐานที่สังเกต | จุดใน Runtime |
| --- | --- | --- |
| EEL-02 | Operator evidence จากอีก Analysis มี RAW/NFC spans และค่าเท่ากันแต่เป็นคนละ object. ใช้ Snapshot เดียวกันและรักษา lexical path ของผู้รับ. ทั้งสองทิศทางผ่าน `capture()`. Direct Planner, `_result()` และ public `analyze()` ออก Grant และเรียก `composed_event_clause` หนึ่งครั้งต่อแขน. | `issue_candidate()` ตรวจ identity ของ lexical edges และ Graph witness. ทาง Event ของ `validate_candidate_evidence()` รับผลจาก `source_coverage()` ซึ่งตรวจพิกัด nested components ด้วย value equality. `_owns_projection()` ทวน identity ของ Frame/Act/Relation หลัง Candidate ผ่าน Admission. [Issuance](../experiments/thai_pilot/source_binding.py#L168) · [Admission](../experiments/thai_pilot/assessment_binding.py#L274) · [Coverage](../experiments/thai_pilot/evidence_validation.py#L43) · [Planner](../experiments/thai_pilot/planner.py#L455) |
| EVP-01 | Unbound Planner บน TextView ใหม่เรียก `composed_event_clause` หนึ่งครั้งทั้ง frame-only และ diagnostic candidate. ไม่มี Grant เกิดขึ้น. | เมื่อ `selection is None` ทาง `_plan_with_frame_grants()` เรียก render โดยตรง. Bound-source guard ใน `plan()` ครอบคลุม TextView ที่ผูก Analysis แล้วตาม DAP-14. [Planner grant gate](../experiments/thai_pilot/planner.py#L462) · [Bound-source guard](../experiments/thai_pilot/planner.py#L538) |
| CIS-01 | `capture()`, direct Planner และ public intake รักษา valid Assessment ในทั้งสองลำดับ. `_result()` คืน `INVALID_ACT_SPAN`, `selected_indices=()`, ไม่มี Grant และ Realizer 0 แม้ projected Frame จะมาจาก valid A. | `_result()` ใช้ structural issue แรกใน selected candidates ล้างการเลือกทั้งชุดก่อนตรวจ owner ราย Candidate และข้าม Planner เมื่อ `problem` มีค่า. Public pipeline ปฏิเสธ B ตั้งแต่ Registration ก่อน Arbitration. [Result](../experiments/thai_pilot/__init__.py#L112) · [Registration](../experiments/thai_pilot/__init__.py#L50) |

## RED/GREEN Matrix

| Test ID | Subtest ID | Expected | Actual |
| --- | --- | --- | --- |
| EEL-01 | `boundary=public,capture,planner,result` | Exact source, owner, Snapshot และ Frame. Grant เกิดก่อน Realizer | PASS 4/4 |
| EEL-02 | `order=A/B,B/A × boundary=capture,planner,result,public` | Foreign evidence ไม่ผ่าน Admission และมี 0 Grant / 0 Realizer | RED 8/8. Capture มี admitted owner 1 ต่อแขน. อีก 6 แขนมี Grant 1 / Realizer 1 ต่อแขน |
| EVP-01 | `preview=frame-only,diagnostic-candidate` | Diagnostic Preview มี 0 Grant / 0 Realizer | RED 2/2. ทั้งสองแขนมี Grant 0 / Realizer 1 |
| EVP-02 | method | Typed Assessment Preview คง strategy และใช้ formatter แยกจาก publication | PASS. มี `assessment_preview` 1, Grant 0 / publication Realizer 0 |
| CIS-01 | `order=A/B,B/A × boundary=capture,planner,public` | A คง Admission และเส้นทางตอบที่เกี่ยวข้อง. Public Registration ปฏิเสธ B ด้วย `INVALID_ACT_SPAN` | PASS 6/6. Public คืน A ที่ index 0 ใน candidate list ที่ผ่าน intake. Realizer ได้ exact Frame จาก Grant |
| CIS-01 | `order=A/B,B/A × boundary=result` | A คง original index 0 หรือ 1 ตาม tuple. Grant 1 / Assessment Realizer 1 จาก exact A | RED 2/2. ทั้งสองแขนคืน selection ว่าง, Grant 0 / Realizer 0 |
| CIS-01 | `order=B-only × boundary=capture,planner,result,public` | Invalid-only ไม่ได้ Admission หรือ Publication Grant และ Realizer 0 | PASS 4/4. `_result()` ยังคง offered Frame ใน analysis envelope แม้ selected indices ว่าง. การตัดสินสถานะของ Frame ใน envelope แยกจากเกณฑ์ publication รอบนี้ |
| GBA-01 | `case=same-owner-graph-event` และ `case=snapshot-mismatch,own-and-foreign-graph-event × order=A/B,B/A` | Native Graph-backed Event ผ่าน. Snapshot mismatch ไม่ได้ Admission หรือ Grant. Candidate ที่ผสม own/foreign proof ไม่ตัดสิทธิ์ valid peer | PASS 5/5 |
| GBA-02 | `case=foreign,mixed × order=A/B,B/A` | Graph claims จาก donor ต่าง Analysis ตกที่ `FOREIGN_GRAPH_PROOF`. Assessment A คง original index และ exact Grant | PASS 4/4. Mixed รวม native donor proofs สอง Analysis. หลักฐานทั้งสองเป็น foreign ต่อ Assessment |
| GBA-03 | `order=A/B,B/A` | Native Candidate มีทั้ง Graph proof และ typed Assessment และได้รับ Admission | BLOCKED 2/2 · `NOT_TESTED`. Public probes คืน `UNSUPPORTED` ทั้งสองลำดับ. ยังไม่มี fixture ที่พิสูจน์ same-owner Graph-backed Assessment หรือ mixed แบบ own+foreign ของ Assessment |

A/B ใน EEL-02 คือ receiver A/donor B และ B/A คือทิศกลับ. Public probe วาง foreign evidence ที่ Grammar handoff แล้วให้ Registration, Arbitration และ Planner ทำงานจริง. ใน CIS-01 และ GBA-02 ลำดับอ้างถึง candidate tuple. `_result()` รับทั้งสอง original indices โดยตรง. Public `analyze()` คำนวณ indices จาก `Analysis.candidates` ของตนหลัง Registration. ตัวดัก Grant และ Realizer บันทึกลำดับการเรียกและ identity โดยเรียก implementation เดิม. Fixture นี้ตรวจ operator lineage หนึ่งตำแหน่งและยังไม่ครอบคลุม modifier หรือ Event construction ทุกแบบ.

## Frozen Compatibility

- Frozen S1-P01 กำหนด strategy และข้อความของ typed **Assessment** preview บน neutral TextView. S2-T11 อ้าง compatibility เดียวกันและกำหนด owner สำหรับ publication gate. `assessment_preview` เป็น formatter ในเส้นทางนี้. ตรวจ Frozen S1/S2 call sites และ oracle ที่เกี่ยวข้องแล้วไม่พบข้อกำหนดให้ unbound **Event** preview เรียก Realizer โดยไม่มี Grant. ผล `CONTRACT_CONFLICT` ไม่เกิดในขอบที่ตรวจ. [Frozen S1-P01](../tests/test_thai_pilot_r36_s1.py#L768) · [Typed Preview Contract](../docs/thai-pilot-r36-s2-contract.md#b1-semantic-validator) · [S2-T11](../docs/thai-pilot-r36-s2-test-matrix.md#3-typed-planner-matrix)
- Focused replay ผ่าน S1-P01 ทั้งสอง methods และ S2 shared-partial ทั้งสาม methods. S1-A02 ผ่าน 2 methods และมี `BASELINE_RED` 1 method ซึ่ง unittest รายงานเป็น `ERROR` จาก unpack ของ fixture เดิม ตรงกับผลย้อนหลังของ H-168. คง oracle เดิมชุด Frozen ทั้งหมด. [Baseline H-168](DIAGNOSTIC_ADMISSION_PUBLICATION_RUNTIME_REPAIR.md#4-regression-matrix)

## Regression Replay

| ชุด | Exit | Methods PASS/run | Subtests PASS | RED | BASELINE_RED | ERROR ใหม่ | BLOCKED |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Event Evidence / Event Preview / Candidate Isolation / Graph-backed Assessment | 1 | 4/8 | 23 | 12 subtests | 0 | 0 | 2 subtests |
| DAP-01–DAP-14 | 0 | 14/14 | 33 | 0 | 0 | 0 | 0 |
| Graph Authority / Detached Selection | 0 | 14/14 | 8 | 0 | 0 | 0 | 0 |
| Graph Ownership | 0 | 9/9 | 6 | 0 | 0 | 0 | 0 |
| Graph Budget / Search Budget Preservation and Authoritative Replay | 0 | 15/15 | 23 | 0 | 0 | 0 | 0 |
| Cache / Session / Publication | 0 | 26/26 | 108 | 0 | 0 | 0 | 0 |
| Frozen S1/S2 focused | 1 | 7/8 | 17 | 0 | 1 method | 0 | 0 |
| R35 · PARTIAL และ ambiguity | 0 | 10/10 | 45 | 0 | 0 | 0 | 0 |

Graph Budget รวม 4 methods ใน Search Budget Preservation ชุดเดียวกัน. DAP-09/10, R35 และ Frozen S2 focused ครอบคลุม partial publication และ ambiguity. `BASELINE_RED` คือ non-PASS ที่ตรงหลักฐานรอบก่อน. `ERROR` ใช้เมื่อการรันหยุดเพราะ exception ที่ยังไม่จัดเป็น baseline. รอบแรกของชุดใหม่มี 14 failures. สองรายการเกินจากผลสุดท้ายมาจาก instrumentation ที่ไม่ได้จับ `nominal_label` ของ Graph Event และ assertion เกิน scope ที่บังคับให้ invalid-only analysis envelope ล้าง offered Frame. รอบสุดท้ายจับ Realizer call จริงและตรวจ invalid-only ตรงเกณฑ์ Admission/Publication ของ TASK. ผลทั้งสาม defect และ Frozen Expected Results คงเดิม.

### การรันซ้ำ

รันจาก repository root บน Darwin arm64. เครื่องนี้มี CPython 3.12.13. การ import ตรงด้วย `python3.12 -B -c 'import experiments.thai_pilot'` ได้ Exit `1`, `NameError: name 'NominalPhrase' is not defined` จาก forward annotations. ใช้ deferred annotations ใน RAM สำหรับ focused replay พร้อมปิด external-process calls. ตัวนับผลใช้ `unittest.TestResult.addSubTest` เก็บ parameters ของแต่ละแขน รวมแขนที่ผ่าน. คำสั่งด้านล่างใช้ unittest text runner เพื่อรัน oracle เดียวกัน.

```bash
PYTHONHASHSEED=0 python3.12 -B - <<'PY'
from __future__ import annotations
import __future__
from importlib.machinery import SourceFileLoader
import sys
loader = SourceFileLoader.source_to_code
def compat(self, data, path, *, _optimize=-1):
    if "/experiments/thai_pilot/" in str(path) or "/tests/" in str(path):
        return compile(data, path, "exec", flags=__future__.annotations.compiler_flag, dont_inherit=True, optimize=_optimize)
    return loader(self, data, path, _optimize=_optimize)
SourceFileLoader.source_to_code = compat
def no_exec(event, args):
    if event in ("subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.fork"):
        raise RuntimeError("External process disabled for focused replay")
sys.addaudithook(no_exec)

import unittest

# เปลี่ยน suite_name เป็นชื่อ unittest module/class/method ในตารางด้านล่าง
suite_name = "tests.test_thai_pilot_event_evidence_isolation"
suite = unittest.defaultTestLoader.loadTestsFromName(suite_name)
result = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
PY
```

## Documentation and Foundation Gaps

- ตรวจ README/DESIGN เทียบซอร์สของ Pilot, Conversation API และเส้นทาง grant. README Python examples 3/3 ผ่าน. Architecture review แบบ static ตรวจ README 1 flowchart / 36 arrows และ DESIGN 3 flowcharts / 50 arrows. ทวนชื่อองค์ประกอบ ทิศทาง สิทธิ์และเส้นแบ่ง Production/Pilot. แผนภาพแสดงเส้นทาง bound publication ตามซอร์ส. ตรวจ relative links และ anchors ที่เพิ่ม 14 จุดผ่าน. ไฟล์ที่ตรวจไม่มี trailing whitespace. Mermaid render, คำสั่งติดตั้ง และ Terminal แบบ interactive ของรอบนี้เป็น `NOT_TESTED`.
- Manifest ของไฟล์เดิมที่ตรวจ 306 ไฟล์ตรงก่อนและหลัง `d8998421ae57f14c6e6392355f759cfc8aa49dc1374a67a93e6c088c70afe3f9`. รวม Runtime, Production, tests เดิม, Frozen tests, README, dependencies, contracts และ datasets. เพิ่มเฉพาะ Non-Frozen Test, รายงานนี้ และ Development History/Progress.
- `NOT_TESTED` สำหรับ native Graph-backed Assessment, CPython 3.14.8 reference replay, Linux, Windows, clean clone, Owner Full Suite และ Remote CI. Full Suite มี test ซึ่งเรียก Git ผ่าน development runner. รอ Owner และ ChatGPT ตรวจผล Test-first ก่อนตัดสิน Runtime Repair. TASK-022 คง OPEN.

## Regression Mapping ราย Test ID และ Subtest ID

ชื่อโมดูลในตารางละ prefix `tests.test_thai_pilot_` สำหรับ Pilot. `conversation_publication` และ `session_foundation` ใช้ prefix `tests.test_`. พารามิเตอร์ของ subtest ใช้ค่าที่รายงานโดย `unittest`.

### DAP-01–DAP-14

| Test ID (`module.class.method`) | Method | Subtest ID ที่ผ่าน |
| --- | --- | --- |
| `diagnostic_publication_separation.DiagnosticAdmissionPublicationTests.test_dap_01_frame_wrapper_does_not_create_assessment_proposal` | PASS | `(frame='event')` · `(frame='empty assessment wrapper')` |
| `diagnostic_publication_separation.DiagnosticAdmissionPublicationTests.test_dap_02_diagnostic_owner_has_no_receipt` | PASS | — |
| `diagnostic_publication_separation.DiagnosticAdmissionPublicationTests.test_dap_03_planner_authority_is_invariant_under_wrapper_and_diagnostic_owner` | PASS | `(wrapped=False, diagnostic_owner=False)` · `(wrapped=False, diagnostic_owner=True)` · `(wrapped=True, diagnostic_owner=False)` · `(wrapped=True, diagnostic_owner=True)` |
| `diagnostic_publication_separation.DiagnosticAdmissionPublicationTests.test_dap_04_result_authority_is_invariant_under_wrapper_and_diagnostic_capture` | PASS | `(wrapped=False, detached_capture=False)` · `(wrapped=False, detached_capture=True)` · `(wrapped=True, detached_capture=False)` · `(wrapped=True, detached_capture=True)` |
| `diagnostic_publication_separation.DiagnosticAdmissionPublicationTests.test_dap_05_foreign_and_path_only_events_cannot_realize` | PASS | `(case='foreign', handoff='planner')` · `(case='foreign', handoff='result')` · `(case='coverage', handoff='planner')` · `(case='coverage', handoff='result')` |
| `diagnostic_publication_separation.DiagnosticAdmissionPublicationTests.test_dap_06_mixed_detached_event_preserves_only_authorized_candidate` | PASS | `(case='missing graph claim', invalid_first=False, handoff='planner')` · `(case='missing graph claim', invalid_first=False, handoff='result')` · `(case='missing graph claim', invalid_first=True, handoff='planner')` · `(case='missing graph claim', invalid_first=True, handoff='result')` · `(case='foreign lexical path', invalid_first=False, handoff='planner')` · `(case='foreign lexical path', invalid_first=False, handoff='result')` · `(case='foreign lexical path', invalid_first=True, handoff='planner')` · `(case='foreign lexical path', invalid_first=True, handoff='result')` |
| `diagnostic_publication_separation.DiagnosticAdmissionPublicationTests.test_dap_07_rejected_typed_assessment_retains_diagnostic_without_publication` | PASS | `(handoff='planner')` · `(handoff='result')` |
| `diagnostic_publication_separation.DiagnosticAdmissionPublicationTests.test_dap_08_mixed_typed_assessment_preserves_authorized_partial_projection` | PASS | `(invalid_first=False)` · `(invalid_first=True)` |
| `diagnostic_publication_separation.DiagnosticAdmissionPublicationTests.test_dap_12_event_publication_grant_owns_the_realized_frame` | PASS | — |
| `diagnostic_publication_separation.DiagnosticAdmissionPublicationTests.test_dap_13_owned_event_frame_cannot_publish_with_an_unowned_act` | PASS | — |
| `diagnostic_publication_separation.DiagnosticAdmissionPublicationTests.test_dap_14_bound_source_cannot_use_unbound_event_preview` | PASS | `(candidate_offered=False)` · `(candidate_offered=True)` |
| `diagnostic_publication_separation.DiagnosticPublicationPublicPipelineTests.test_dap_09_native_event_and_independent_assessment_publish` | PASS | `(case='event')` · `(case='assessment')` |
| `diagnostic_publication_separation.DiagnosticPublicationPublicPipelineTests.test_dap_10_native_graph_ambiguity_retains_both_admitted_alternatives` | PASS | — |
| `diagnostic_publication_separation.DiagnosticPublicationPublicPipelineTests.test_dap_11_public_intake_rejects_wrapped_graph_fault_and_preserves_valid_competitor` | PASS | `(offer='invalid only')` · `(offer='valid first')` · `(offer='invalid first')` |

### Graph Authority / Detached Selection

| Test ID (`module.class.method`) | Method | Subtest ID ที่ผ่าน |
| --- | --- | --- |
| `graph_authority_detached_selection.GraphDetachedSelectionTests.test_detached_capture_keeps_valid_exact_candidate` | PASS | — |
| `graph_authority_detached_selection.GraphDetachedSelectionTests.test_foreign_only_detached_result_has_no_selected_frame_or_realization` | PASS | — |
| `graph_authority_detached_selection.GraphDetachedSelectionTests.test_mixed_capture_keeps_valid_projection_in_both_candidate_orders` | PASS | `(foreign_first=False)` · `(foreign_first=True)` |
| `graph_authority_detached_selection.GraphDetachedSelectionTests.test_path_issuance_cannot_replace_complete_admission` | PASS | — |
| `graph_authority_detached_selection.GraphDetachedSelectionTests.test_planner_rejects_owner_with_path_issuance_but_no_admission` | PASS | — |
| `graph_authority_detached_selection.GraphDetachedSelectionTests.test_rejected_foreign_candidate_cannot_be_captured_as_selectable` | PASS | — |
| `graph_authority_detached_selection.GraphIssuerAuthorityTests.test_direct_issuer_checks_nested_operand_evidence` | PASS | — |
| `graph_authority_detached_selection.GraphIssuerAuthorityTests.test_equal_witness_cannot_replace_original_same_owner_authority` | PASS | — |
| `graph_authority_detached_selection.GraphIssuerAuthorityTests.test_foreign_issued_proof_cannot_move_between_analyses` | PASS | — |
| `graph_authority_detached_selection.GraphIssuerAuthorityTests.test_foreign_predicate_cannot_rebind_a_current_proof` | PASS | — |
| `graph_authority_detached_selection.GraphIssuerAuthorityTests.test_fresh_edge_cannot_adopt_foreign_proof_and_evidence` | PASS | — |
| `graph_authority_detached_selection.GraphIssuerAuthorityTests.test_mixed_owner_witness_preserves_both_snapshots_in_both_offer_orders` | PASS | `(source_is_foundation=True, foreign_first=False)` · `(source_is_foundation=True, foreign_first=True)` · `(source_is_foundation=False, foreign_first=False)` · `(source_is_foundation=False, foreign_first=True)` |
| `graph_authority_detached_selection.GraphIssuerAuthorityTests.test_repeated_same_owner_issuance_is_idempotent` | PASS | `(repeat=1)` · `(repeat=2)` |
| `graph_authority_detached_selection.GraphIssuerAuthorityTests.test_same_owner_native_issuance` | PASS | — |

### Graph Ownership

| Test ID (`module.class.method`) | Method | Subtest ID ที่ผ่าน |
| --- | --- | --- |
| `graph_proof_ownership.GraphProofOwnershipTests.test_counted_merge_preserves_real_proofs_from_original_readings` | PASS | — |
| `graph_proof_ownership.GraphProofOwnershipTests.test_different_snapshot_proof_is_rejected_in_a_b_and_b_a` | PASS | `(source_is_foundation=True)` · `(source_is_foundation=False)` |
| `graph_proof_ownership.GraphProofOwnershipTests.test_exact_outer_graph_proof_cannot_launder_foreign_nested_evidence` | PASS | — |
| `graph_proof_ownership.GraphProofOwnershipTests.test_foreign_synset_cannot_change_a_complete_ambiguity_or_publish_alone` | PASS | `(valid_alternatives_present=True)` · `(valid_alternatives_present=False)` |
| `graph_proof_ownership.GraphProofOwnershipTests.test_graph_cache_keeps_issuer_identity_cold_and_warm_across_snapshots` | PASS | — |
| `graph_proof_ownership.GraphProofOwnershipTests.test_graph_cutoff_retains_exact_valid_reading_without_foreign_proof` | PASS | — |
| `graph_proof_ownership.GraphProofOwnershipTests.test_public_owned_proofs_preserve_both_graph_alternatives` | PASS | — |
| `graph_proof_ownership.GraphProofOwnershipTests.test_same_value_foreign_analysis_proof_is_rejected_in_both_offer_orders` | PASS | `(foreign_first=False)` · `(foreign_first=True)` |
| `graph_proof_ownership.GraphProofOwnershipTests.test_session_cannot_publish_with_a_proof_from_another_session` | PASS | — |

### Graph Budget และ Search Budget

| Test ID (`module.class.method`) | Method | Subtest ID ที่ผ่าน |
| --- | --- | --- |
| `search_budget_preservation.GraphSearchBudgetTests.test_graph_edge_limit_preserves_only_what_fits` | PASS | `(max_edges=16)` · `(max_edges=17)` |
| `search_budget_preservation.GraphSearchBudgetTests.test_graph_step_limit_preserves_completed_edges_in_both_orders` | PASS | `(first='เขาดื่มโกโก้')` · `(first='ผมกินแครอท')` |
| `search_budget_preservation.GraphSearchBudgetTests.test_no_graph_evidence_is_created_before_the_first_completed_hypothesis` | PASS | — |
| `search_budget_preservation.SearchBudgetPreservationTests.test_alternative_traversal_both_orders_preserves_only_the_work_done` | PASS | `(order='AB', cutoff='next grammar reading')` · `(order='AB', cutoff='next lexical path')` · `(order='BA', cutoff='next grammar reading')` · `(order='BA', cutoff='next lexical path')` |
| `search_budget_preservation.SearchBudgetPreservationTests.test_cutoff_after_registration_before_grouping_separates_the_two` | PASS | — |
| `search_budget_preservation.SearchBudgetPreservationTests.test_input_cap_before_lattice_returns_empty_evidence` | PASS | — |
| `search_budget_preservation.SearchBudgetPreservationTests.test_late_graph_cap_retains_candidates_from_composition` | PASS | — |
| `search_budget_preservation.SearchBudgetPreservationTests.test_lattice_edge_cap_preserves_issued_prefix_within_budget` | PASS | `(max_edges=1)` · `(max_edges=4)` |
| `search_budget_preservation.SearchBudgetPreservationTests.test_native_grammar_spend_preserves_lexemes_and_prior_stage` | PASS | — |
| `search_budget_preservation.SearchBudgetPreservationTests.test_partial_owner_and_proofs_survive_cold_and_warm_cutoff` | PASS | `(warm=False)` · `(warm=True)` |
| `search_budget_evidence.SearchBudgetEvidenceTests.test_complete_search_preserves_role_and_independent_assessment` | PASS | `(verdict='SUPPORTED')` · `(verdict='PARTIAL')` |
| `search_budget_evidence.SearchBudgetEvidenceTests.test_cutoff_before_registration_retains_only_discovered_evidence` | PASS | `(evidence='lattice Lexemes without a validated reading')` |
| `search_budget_evidence.SearchBudgetEvidenceTests.test_foreign_candidate_path_and_component_evidence_are_rejected` | PASS | — |
| `search_budget_evidence.SearchBudgetEvidenceTests.test_grammar_cutoff_keeps_unvalidated_alternative_out_of_the_plan` | PASS | `(evidence='lattice Lexemes')` · `(evidence='validated readings at cutoff')` · `(evidence='first owner retained as diagnostic only')` · `(evidence='registry owner and exact Frame')` |
| `search_budget_evidence.SearchBudgetEvidenceTests.test_lexical_cutoff_retains_issued_evidence_and_registered_owner` | PASS | `(evidence='lattice Lexemes')` · `(evidence='registered Candidate')` · `(evidence='registry owner and exact Frame')` · `(evidence='validated readings at cutoff')` |

### Cache / Session / Publication

| Test ID (`module.class.method`) | Method | Subtest ID ที่ผ่าน |
| --- | --- | --- |
| `conversation_publication.PublicationRecoveryTests.test_answer_target_uses_accepted_origin_even_at_large_attempt` | PASS | — |
| `conversation_publication.PublicationRecoveryTests.test_changed_question_cannot_pass_acceptance` | PASS | — |
| `conversation_publication.PublicationRecoveryTests.test_failed_finalization_after_write_preserves_commit_without_publication` | PASS | — |
| `conversation_publication.PublicationRecoveryTests.test_same_label_mentions_remain_ambiguous` | PASS | — |
| `session_foundation.CallerLifecycleTests.test_caller_keeps_state_when_transition_raises_and_has_no_result` | PASS | — |
| `session_foundation.CallerLifecycleTests.test_cross_session_and_closed_session_results_are_never_published` | PASS | — |
| `session_foundation.CallerLifecycleTests.test_only_first_writer_and_no_late_reset_from_same_base` | PASS | — |
| `session_foundation.CallerLifecycleTests.test_reset_invalidates_pending_read_and_write_with_equal_revision` | PASS | — |
| `session_foundation.StateFoundationTests.test_error_precedence` | PASS | `(session_id='A', turn_id='')` · `(session_id='B', turn_id='valid')` · `(session_id='B', turn_id='valid')` · `(session_id='A', turn_id='valid')` |
| `session_foundation.StateFoundationTests.test_incomplete_snapshot_records_are_invalid_state` | PASS | `(record='state', operation='reset')` · `(record='state', operation='transition')` · `(record='version', operation='reset')` · `(record='version', operation='transition')` · `(record='fact', operation='reset')` · `(record='fact', operation='transition')` · `(record='provenance', operation='reset')` · `(record='provenance', operation='transition')` |
| `session_foundation.StateFoundationTests.test_invalid_name_fact_canonical_value_and_provenance` | PASS | `(fact=None)` · `(fact={})` · `(fact=NameFact(provenance=None))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 6), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 7), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 9), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 12), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 14), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 71), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 13), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 8), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 12), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 10), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 10), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 10), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 12), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 9), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(9, 6), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 10), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(True, 4), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(-1, 2), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=[6, 9], rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 9, 10), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='', span=(6, 9), rule_id='name.introduce')))` · `(fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 9), rule_id='name.recall')))` |
| `session_foundation.StateFoundationTests.test_invalid_raw_input_preserves_legacy_exception_types_and_messages` | PASS | `(text='None')` · `(text="'ผมชื่อเมฆ'")` · `(text="'ผมชื่อฟ้า\\x00'")` · `(text="'ผมชื่อฟ้า\\u202e'")` · `(text="'ผมชื่อฟ้า\\ud800'")` |
| `session_foundation.StateFoundationTests.test_invalid_state_structure_and_version` | PASS | `(case={})` · `(case=SessionState(version={}, name_fact=None))` · `(case=SessionState(version=SessionVersion(session_id='A', generation=True, revision=1), name_fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 9), rule_id='name.introduce'))))` · `(case=SessionState(version=SessionVersion(session_id='A', generation=-1, revision=1), name_fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 9), rule_id='name.introduce'))))` · `(case=SessionState(version=SessionVersion(session_id='A', generation=0, revision=True), name_fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 9), rule_id='name.introduce'))))` · `(case=SessionState(version=SessionVersion(session_id='A', generation=0, revision=1), name_fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 9), rule_id='name.introduce'))))` · `(case=SessionState(version=SessionVersion(session_id='A', generation=0, revision=-1), name_fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 9), rule_id='name.introduce'))))` · `(case=SessionState(version=SessionVersion(session_id='A', generation=0, revision=1), name_fact=None))` · `(case=SessionState(version=SessionVersion(session_id='A', generation=0, revision=0), name_fact=NameFact(provenance=NameProvenance(turn_id='A1', span=(6, 9), rule_id='name.introduce'))))` · `(case=SessionState(version=SessionVersion(session_id='invalid ID', generation=0, revision=0), name_fact=None))` |
| `session_foundation.StateFoundationTests.test_metadata_uses_exact_builtin_strings_and_ascii_repertoire` | PASS | `(value=None)` · `(value=7)` · `(value='A')` · `(value='')` · `(value='A B')` · `(value='ก')` · `(value='A\n')` · `(value='AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA')` · `(value='a')` · `(value='_-Az09')` · `(value='AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA')` |
| `session_foundation.StateFoundationTests.test_new_session_has_exact_initial_state_and_isolated_identity` | PASS | — |
| `session_foundation.StateFoundationTests.test_public_error_inheritance` | PASS | — |
| `session_foundation.StateFoundationTests.test_records_and_nested_fields_are_frozen` | PASS | `(attribute='revision')` · `(attribute='span')` · `(attribute='value')` · `(attribute='name_fact')` · `(attribute='reason')` · `(attribute='response')` · `(attribute='next_state')` |
| `session_foundation.StateFoundationTests.test_request_session_and_turn_metadata_are_checked` | PASS | `(session_id='A', turn_id='t')` · `(session_id='B', turn_id='')` · `(session_id='B', turn_id='t\n')` · `(session_id='B', turn_id='00000000000000000000000000000000000000000000000000000000000000000')` |
| `session_foundation.StateFoundationTests.test_reset_is_pure_and_always_advances_generation` | PASS | — |
| `session_foundation.StateFoundationTests.test_valid_canonical_facts_include_composed_and_multispan_names` | PASS | `(value='เมฆ')` · `(value='แก้ว')` · `(value='น้ำ ฟ้า')` · `(value='เมฆ Kim')` · `(value='Anne-Marie')` · `(value="O'Neil")` · `(value='กกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกกก้')` |
| `normative_exact_wire.NormativeExactWireTests.test_b04_snapshot_identity_is_distinct_from_effective_fingerprint` | PASS | `(provenance='PUBLIC_PIPELINE', arm='same resource bundle, different effective permission')` · `(provenance='PUBLIC_PIPELINE', arm='fingerprint captures overlay')` · `(provenance='PUBLIC_PIPELINE', arm='recompiled graph keeps fingerprint, not identity')` · `(provenance='MUTATED_EVIDENCE', arm='untrusted snapshot replay')` |
| `normative_exact_wire.NormativeExactWireTests.test_b05_compiler_issued_entries_and_exact_role_complement_frame` | PASS | `(provenance='PUBLIC_PIPELINE', arm='five exact compiler Entries')` · `(provenance='MUTATED_EVIDENCE', arm='equal-valued Entry')` · `(provenance='MUTATED_EVIDENCE', arm='cloned Lexeme')` |
| `normative_exact_wire.NormativeExactWireTests.test_b06_foreign_owner_and_evidence_cannot_win` | PASS | `(provenance='REAL_LEXICAL_INJECTED', arm='valid record')` · `(provenance='MUTATED_EVIDENCE', arm='equal-semantic foreign owner')` · `(provenance='MUTATED_EVIDENCE', arm='foreign Relation record')` · `(provenance='MUTATED_EVIDENCE', arm='foreign evidence at intake', order='AB')` · `(provenance='MUTATED_EVIDENCE', arm='foreign evidence at intake', order='BA')` |
| `normative_exact_wire.NormativeExactWireTests.test_b14_cache_cold_warm_keeps_only_exact_owned_paths` | PASS | `(provenance='REAL_LEXICAL_INJECTED', arm='same path and policy hit')` · `(provenance='MUTATED_EVIDENCE', arm='copied path')` · `(provenance='MUTATED_EVIDENCE', arm='changed parent policy')` · `(provenance='PUBLIC_PIPELINE', arm='native independent assessment')` |
| `normative_exact_wire.NormativeExactWireTests.test_b15_cross_snapshot_cache_rejects_stale_positive_and_empty` | PASS | `(provenance='REAL_LEXICAL_INJECTED', arm='fresh then warm in same snapshot', bundle='different digest')` · `(provenance='MUTATED_EVIDENCE', arm='stale positive', bundle='different digest')` · `(provenance='MUTATED_EVIDENCE', arm='stale empty', bundle='different digest')` · `(provenance='REAL_LEXICAL_INJECTED', arm='fresh then warm in same snapshot', bundle='same digest')` · `(provenance='MUTATED_EVIDENCE', arm='stale positive', bundle='same digest')` · `(provenance='MUTATED_EVIDENCE', arm='stale empty', bundle='same digest')` |
| `normative_exact_wire.NormativeExactWireTests.test_b16_session_and_turn_provenance_is_not_transferable` | PASS | `(provenance='PUBLIC_PIPELINE', arm='current owner and session')` · `(provenance='MUTATED_EVIDENCE', arm='foreign session')` · `(provenance='MUTATED_EVIDENCE', arm='reset generation')` · `(provenance='MUTATED_EVIDENCE', arm='later attempt')` · `(provenance='MUTATED_EVIDENCE', arm='equal turn, separate invocation')` |

### Frozen S1/S2 focused

| Test ID (`module.class.method`) | Method | Subtest ID ที่ผ่าน |
| --- | --- | --- |
| `r36_s1.ArbitrationAndPublication.test_p01_existing_planner_on_a_typed_negative_quality_frame` | PASS | — |
| `r36_s1.ArbitrationAndPublication.test_p01_realization_uses_frames_instead_of_surface_text` | PASS | `(id='P01', text='หนังสือไม่ดี')` · `(id='P01', text='ผมดี')` · `(id='P01', text='ผมไม่ดี')` · `(id='P01', text='คุณดี')` · `(id='P01', text='คุณไม่ดี')` · `(id='P01', text='เขาดี')` · `(id='P01', text='เขาไม่ดี')` · `(id='P01', text='ผมเป็นครูดี')` · `(id='P01', text='ผมเป็นครูไม่ดี')` · `(id='P01', text='ผมไม่เป็นครู')` |
| `r36_s1.ArbitrationAndPublication.test_a02_required_path_limit_does_not_publish_a_supported_frame` | PASS | `(id='A02', role=False)` · `(id='A02', role=True)` |
| `r36_s1.ArbitrationAndPublication.test_a02_real_late_graph_limit_after_lexical_admission` | PASS | — |
| `r36_s1.ArbitrationAndPublication.test_a02_retains_unconfirmed_local_evidence_after_required_path_limit` | BASELINE_RED (ERROR เดิม) | — |
| `r36_s2_shared_partial_ownership.SharedPartialProjectionTests.test_b_projection_owner_is_registered_but_not_selected` | PASS | — |
| `r36_s2_shared_partial_ownership.SharedPartialProjectionTests.test_c_missing_source_binding_abstains` | PASS | — |
| `r36_s2_shared_partial_ownership.SharedPartialProjectionTests.test_e_rejects_projection_evidence_with_the_actual_b1_reason` | PASS | `(reason='FOREIGN_RELATION')` · `(reason='MISSING_RELATION')` · `(reason='FOREIGN_ACT')` · `(reason='CROSS_CLAUSE_EVIDENCE')` · `(reason='INVALID_RELATION_EVIDENCE')` |

### R35 · PARTIAL และ ambiguity

| Test ID (`module.class.method`) | Method | Subtest ID ที่ผ่าน |
| --- | --- | --- |
| `r35.R35PilotTests.test_f10_scope_predicate_clause_classifier_and_budget` | PASS | `(scope='QUOTED')` · `(scope='HYPOTHETICAL')` · `(text='ฉันไปห้างมาสนุกมาก. เขามีลามาสองตัว')` · `(text='เขาได้ลามา. ผมมีแมวสองตัว')` |
| `r35.R35PilotTests.test_f1_f4_f6_and_f10_independent_and_dependent_unknowns` | PASS | `(text='ฉันไปห้างมาสนุกมาก. เขาได้รถยนต์มาสองคัน')` · `(text='ฉันไปห้างมาสนุกมาก. เขาได้รถยนต์มา2คัน')` · `(text='ฉันไปห้างมาสนุกมาก.เขาได้รถยนต์มาสองคัน')` · `(text='เขาได้รถยนต์มาสองคัน. ฉันไปห้างมาสนุกมาก')` · `(text='เขาได้รถยนต์ซอกแซกมาสองคัน')` · `(text='เขาได้รถยนต์มาซอกแซกสองคัน')` · `(text='ฉันไปห้างมาสนุกมากแต่เขาได้รถยนต์มาสองคัน')` · `(text='ฉันไปห้างมาสนุกมาก, เขาได้รถยนต์มาสองคัน')` · `(text='ฉันไปห้างมาสนุกมาก. เขาดื่มน้ำอัดลม')` |
| `r35.R35PilotTests.test_f2_f5_two_proofs_and_event_time_survive` | PASS | `(text='ผมไปร้านกาแฟมาเหนื่อยมาก. เมื่อวานเขาได้แมวมาสองพันตัว')` · `(text='เมื่อวานเขาได้แมวมาสองพันตัว. ผมไปร้านกาแฟมาเหนื่อยมาก')` · `(text='เขาได้แมวมาสองพันตัว. ผมไปร้านกาแฟมาเหนื่อยมาก')` |
| `r35.R35PilotTests.test_f7_and_f8_resource_only_transfer` | PASS | — |
| `r35.R35PilotTests.test_f9_public_api_keeps_the_two_meanings_and_proof` | PASS | — |
| `r35.R35PilotTests.test_publication_keeps_accepted_plan_and_memory_boundaries` | PASS | `(text='ฉันไปห้างมาสนุกมาก. เขาได้รถยนต์มาสองคัน', failure=None)` · `(text='ฉันไปห้างมาสนุกมาก. เขาได้รถยนต์มาสองคัน', failure='short')` · `(text='ฉันไปห้างมาสนุกมาก. เขาได้รถยนต์มาสองคัน', failure='flush')` · `(text='ฉันไปห้างมาสนุกมาก. เขาได้ลามาสองตัว', failure=None)` · `(text='ฉันไปห้างมาสนุกมาก. เขาได้ลามาสองตัว', failure='short')` · `(text='ฉันไปห้างมาสนุกมาก. เขาได้ลามาสองตัว', failure='flush')` |
| `r35.R35ProofArbitrationTests.test_f10_no_proof_borrowing_in_same_clause` | PASS | — |
| `r35.R35ProofArbitrationTests.test_f3a_shared_proposition_is_available_to_typed_planner` | PASS | — |
| `r35.R35ProofArbitrationTests.test_f3b_typed_conflict_and_f3e_incomplete_search` | PASS | `(updates={'actor': 'SPEAKER'}, graph_first=True)` · `(updates={'actor': 'SPEAKER'}, graph_first=False)` · `(updates={'time': 'PAST'}, graph_first=True)` · `(updates={'time': 'PAST'}, graph_first=False)` · `(updates={'polarity': 'NEGATIVE', 'negates': 'PREDICATE'}, graph_first=True)` · `(updates={'polarity': 'NEGATIVE', 'negates': 'PREDICATE'}, graph_first=False)` · `(updates={'modality': 'POSSIBLE'}, graph_first=True)` · `(updates={'modality': 'POSSIBLE'}, graph_first=False)` · `(updates={'quantity': (3, 'ตัว')}, graph_first=True)` · `(updates={'quantity': (3, 'ตัว')}, graph_first=False)` · `(updates={'aspect': 'PRIOR'}, graph_first=True)` · `(updates={'aspect': 'PRIOR'}, graph_first=False)` |
| `r35.R35ProofArbitrationTests.test_f3c_and_f3d_proof_ownership_and_validity` | PASS | `(name='candidate path')` · `(name='clause')` · `(name='predicate')` · `(name='role')` · `(name='head')` · `(name='quoted')` · `(name='hypothetical')` · `(name='source')` · `(name='taxonomy')` · `(name='dependency')` · `(name='unknown head')` |
