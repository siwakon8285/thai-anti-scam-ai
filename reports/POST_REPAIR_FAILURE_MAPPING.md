# TASK-022F · Frozen S2 และ Broad Regression Failure Mapping

แผนที่เดียวสำหรับ **81 methods ที่ไม่ PASS** ใน Broad Regression. Frozen S2 ทั้ง **48 methods** เป็น subset ตรงกันทั้ง method IDs, non-PASS subtest IDs และชนิดผล. ตารางราย method ด้านล่างบันทึกเฉพาะ non-PASS records จาก replay เดิม. ID หลังชื่อในวงเล็บคือ `unittest` subtest identifier ตามที่รันจริง. “method-level” หมายถึง failure/skip เกิดที่ method scope. ในคอลัมน์ผล “พบ / oracle” ใช้ค่าที่ตรวจได้จาก assertion และ trace. Assertion ที่ยังไม่ถึงเพราะ error แสดงเป็นข้อจำกัด. [รายงาน audit และหลักฐานร่วม](POST_REPAIR_REGRESSION_ATTRIBUTION_AND_COMPATIBILITY_AUDIT.md)

“Owner ครอบคลุม” ในแถว bare อ้างเฉพาะมติ P0-F02 ชนะใน exact wire นี้และการแยก lane ตาม TASK-022B. ทุก method ที่อยู่ในรายการยัง non-PASS ตาม Frozen oracle. Other positives, parent methods และผลจาก checkout ไม่มี waiver เพิ่ม. [Owner decisions](HISTORICAL_BASELINE_ISOLATION_AND_EXACT_WIRE_CLOSURE.md#14-owner-decision-required) · [Exact 14 earlier methods](thai-pilot-022a-frozen-s2-compatibility-mapping.md#exact-replay-ของ-14-conflict-methods)

## Frozen S2 · 48 methods

<a id="frozen-01"></a>

### frozen-01 · test_gcx_b01_partial_boundaries_keep_unknown_contents_in_both_directions

[`tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_b01_partial_boundaries_keep_unknown_contents_in_both_directions`](../tests/test_thai_pilot_r36_s2_cache_nested.py) · **FAIL** · 4 non-PASS records · 4 subtests ผ่านส่วนอื่น. Regression ที่ยืนยันได้ใน detached B1. Whole-TextView ยังเป็นของจริง และทั้ง provenance, S, B ผ่าน. SPACE จาก TextView ที่ไม่ได้อยู่ใน significant lexical path ทำให้ C ตก. Full-path contrast ผ่านโดยใช้หลักฐานภาษาเดิม.

**First divergence** Structural · Source Coverage ของ layout. **Contract** 022B §6 C, §8 / B-07–B-09. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(text='เขาไม่ดี. ผมไปร้านกาแฟมา', route='isolated parent sequence')` | FAIL · [test_thai_pilot_r36_s2_cache_nested:285](../tests/test_thai_pilot_r36_s2_cache_nested.py#L285) | พบ `('SOURCE_GAP', ((10, 24)))` · oracle `('ACCEPTED', ((10, 24)))` | `source_coverage.cover_repair_gap` ไม่ลงบัญชี SPACE ที่เว้น. `C=SOURCE_GAP · B1=SOURCE_GAP/False:ACCEPTED/ACCEPTED/ACCEPTED/REJECTED` | ไม่มีมติเฉพาะ |
| `(text='ผมไปร้านกาแฟมา. เขาไม่ดี', route='isolated parent sequence')` | FAIL · [test_thai_pilot_r36_s2_cache_nested:285](../tests/test_thai_pilot_r36_s2_cache_nested.py#L285) | พบ `('SOURCE_GAP', ((0, 14)))` · oracle `('ACCEPTED', ((0, 14)))` | `source_coverage.cover_repair_gap` ไม่ลงบัญชี SPACE ที่เว้น. `C=SOURCE_GAP · B1=SOURCE_GAP/False:ACCEPTED/ACCEPTED/ACCEPTED/REJECTED` | ไม่มีมติเฉพาะ |
| `(text='  เขาไม่ดี.  ผมไปร้านกาแฟมา  ', route='isolated parent sequence')` | FAIL · [test_thai_pilot_r36_s2_cache_nested:285](../tests/test_thai_pilot_r36_s2_cache_nested.py#L285) | พบ `('SOURCE_GAP', ((11, 25)))` · oracle `('ACCEPTED', ((11, 25)))` | `source_coverage.cover_repair_gap` ไม่ลงบัญชี SPACE ที่เว้น. `C=SOURCE_GAP · B1=SOURCE_GAP/False:ACCEPTED/ACCEPTED/ACCEPTED/REJECTED` | ไม่มีมติเฉพาะ |
| `(text='  ผมไปร้านกาแฟมา.  เขาไม่ดี  ', route='isolated parent sequence')` | FAIL · [test_thai_pilot_r36_s2_cache_nested:285](../tests/test_thai_pilot_r36_s2_cache_nested.py#L285) | พบ `('SOURCE_GAP', ((0, 14)))` · oracle `('ACCEPTED', ((0, 14)))` | `source_coverage.cover_repair_gap` ไม่ลงบัญชี SPACE ที่เว้น. `C=SOURCE_GAP · B1=SOURCE_GAP/False:ACCEPTED/ACCEPTED/ACCEPTED/REJECTED` | ไม่มีมติเฉพาะ |

<a id="frozen-02"></a>

### frozen-02 · test_gcx_b02_reverse_boundary_b1_rejects_overlap_and_equal_span_foreign_cue

[`tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_b02_reverse_boundary_b1_rejects_overlap_and_equal_span_foreign_cue`](../tests/test_thai_pilot_r36_s2_cache_nested.py) · **FAIL** · 1 non-PASS records · 2 subtests ผ่านส่วนอื่น. Regression ที่ยืนยันได้ใน detached B1. Whole-TextView ยังเป็นของจริง และทั้ง provenance, S, B ผ่าน. SPACE จาก TextView ที่ไม่ได้อยู่ใน significant lexical path ทำให้ C ตก. Full-path contrast ผ่านโดยใช้หลักฐานภาษาเดิม.

**First divergence** Structural · Source Coverage ของ layout. **Contract** 022B §6 C, §8 / B-07–B-09. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(fault='control')` | FAIL · [test_thai_pilot_r36_s2_cache_nested:314](../tests/test_thai_pilot_r36_s2_cache_nested.py#L314) | พบ `'SOURCE_GAP'` · oracle `'ACCEPTED'` | `source_coverage.cover_repair_gap` ไม่ลงบัญชี SPACE ที่เว้น. `C=SOURCE_GAP · B1=SOURCE_GAP/False:ACCEPTED/ACCEPTED/ACCEPTED/REJECTED` | ไม่มีมติเฉพาะ |

<a id="frozen-03"></a>

### frozen-03 · test_gcx_k02_equivalent_candidate_intake_preserves_path_provenance

[`tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_k02_equivalent_candidate_intake_preserves_path_provenance`](../tests/test_thai_pilot_r36_s2_cache_nested.py) · **FAIL** · 2 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(order='A/B')` | FAIL · [test_thai_pilot_r36_s2_cache_nested:158](../tests/test_thai_pilot_r36_s2_cache_nested.py#L158) → [test_thai_pilot_r36_s2_cache_nested:66](../tests/test_thai_pilot_r36_s2_cache_nested.py#L66) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('SUPPORTED', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(order='B/A')` | FAIL · [test_thai_pilot_r36_s2_cache_nested:158](../tests/test_thai_pilot_r36_s2_cache_nested.py#L158) → [test_thai_pilot_r36_s2_cache_nested:66](../tests/test_thai_pilot_r36_s2_cache_nested.py#L66) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('SUPPORTED', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="frozen-04"></a>

### frozen-04 · test_direct_relation_checks_cue_role_position_and_endpoints

[`tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_direct_relation_checks_cue_role_position_and_endpoints`](../tests/test_thai_pilot_r36_s2_evidence_repair.py) · **ERROR** · 2 non-PASS records · 8 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(valid='COORDINATION')` | ERROR · [test_thai_pilot_r36_s2_evidence_repair:149](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L149) | `AttributeError` · 'NoneType' object has no attribute 'resolve' | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(valid='DISCOURSE_BOUNDARY')` | ERROR · [test_thai_pilot_r36_s2_evidence_repair:149](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L149) | `AttributeError` · 'NoneType' object has no attribute 'resolve' | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-05"></a>

### frozen-05 · test_independent_boundary_is_retained_with_the_owning_clause

[`tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_independent_boundary_is_retained_with_the_owning_clause`](../tests/test_thai_pilot_r36_s2_evidence_repair.py) · **FAIL** · 1 non-PASS records. Intake/B1 fail-closed บน bare fixture ตาม P0-F02. คงผล Frozen non-PASS เพื่อการตรวจร่วม. มติแบ่ง lane และให้ Normative Safety มาก่อน ไม่ได้ waive method หรือ negative arms อื่น.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | FAIL · [test_thai_pilot_r36_s2_evidence_repair:87](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L87) → [test_thai_pilot_r36_s2_evidence_repair:61](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L61) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |

<a id="frozen-06"></a>

### frozen-06 · test_missing_or_stale_registration_cannot_rebind_old_candidate

[`tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_missing_or_stale_registration_cannot_rebind_old_candidate`](../tests/test_thai_pilot_r36_s2_evidence_repair.py) · **ERROR** · 1 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | ERROR · [test_thai_pilot_r36_s2_evidence_repair:212](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L212) | `AttributeError` · 'NoneType' object has no attribute 'owner' | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-07"></a>

### frozen-07 · test_multi_frame_abstention_keeps_admissions_and_analysis_verdict

[`tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_multi_frame_abstention_keeps_admissions_and_analysis_verdict`](../tests/test_thai_pilot_r36_s2_evidence_repair.py) · **FAIL** · 1 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | FAIL · [test_thai_pilot_r36_s2_evidence_repair:261](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L261) | พบ `'SNAPSHOT_BINDING_MISSING'` · oracle `'ACCEPTED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-08"></a>

### frozen-08 · test_shared_partial_retains_each_proof_after_permutation

[`tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_shared_partial_retains_each_proof_after_permutation`](../tests/test_thai_pilot_r36_s2_evidence_repair.py) · **FAIL** · 2 non-PASS records. Intake/B1 fail-closed บน bare fixture ตาม P0-F02. คงผล Frozen non-PASS เพื่อการตรวจร่วม. มติแบ่ง lane และให้ Normative Safety มาก่อน ไม่ได้ waive method หรือ negative arms อื่น.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(reverse=False)` | FAIL · [test_thai_pilot_r36_s2_evidence_repair:98](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L98) → [test_thai_pilot_r36_s2_evidence_repair:61](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L61) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |
| `(reverse=True)` | FAIL · [test_thai_pilot_r36_s2_evidence_repair:98](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L98) → [test_thai_pilot_r36_s2_evidence_repair:61](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L61) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |

<a id="frozen-09"></a>

### frozen-09 · test_candidate_with_foreign_or_incomplete_boundary_cannot_hide_valid_reading

[`tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_candidate_with_foreign_or_incomplete_boundary_cannot_hide_valid_reading`](../tests/test_thai_pilot_r36_s2_final_integrity.py) · **ERROR** · 4 non-PASS records. Intake/B1 fail-closed บน bare fixture ตาม P0-F02. คงผล Frozen non-PASS เพื่อการตรวจร่วม. มติแบ่ง lane และให้ Normative Safety มาก่อน ไม่ได้ waive method หรือ negative arms อื่น.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(fault='foreign cue', invalid_first=False)` | ERROR · [test_thai_pilot_r36_s2_final_integrity:94](../tests/test_thai_pilot_r36_s2_final_integrity.py#L94) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='foreign cue', invalid_first=True)` | ERROR · [test_thai_pilot_r36_s2_final_integrity:94](../tests/test_thai_pilot_r36_s2_final_integrity.py#L94) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='missing boundary', invalid_first=False)` | ERROR · [test_thai_pilot_r36_s2_final_integrity:94](../tests/test_thai_pilot_r36_s2_final_integrity.py#L94) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='missing boundary', invalid_first=True)` | ERROR · [test_thai_pilot_r36_s2_final_integrity:94](../tests/test_thai_pilot_r36_s2_final_integrity.py#L94) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |

<a id="frozen-10"></a>

### frozen-10 · test_cause_matches_grammar_clause_roles_and_uses_licensed_cue

[`tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_cause_matches_grammar_clause_roles_and_uses_licensed_cue`](../tests/test_thai_pilot_r36_s2_final_integrity.py) · **FAIL** · 2 non-PASS records · 1 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(negative_left=False)` | FAIL · [test_thai_pilot_r36_s2_final_integrity:183](../tests/test_thai_pilot_r36_s2_final_integrity.py#L183) → [test_thai_pilot_r36_s2_final_integrity:72](../tests/test_thai_pilot_r36_s2_final_integrity.py#L72) | พบ `False` · oracle `True` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| method-level | FAIL · [test_thai_pilot_r36_s2_final_integrity:185](../tests/test_thai_pilot_r36_s2_final_integrity.py#L185) → [test_thai_pilot_r36_s2_final_integrity:72](../tests/test_thai_pilot_r36_s2_final_integrity.py#L72) | พบ `False` · oracle `True` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-11"></a>

### frozen-11 · test_connected_clauses_without_registered_relation_do_not_compete

[`tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_connected_clauses_without_registered_relation_do_not_compete`](../tests/test_thai_pilot_r36_s2_final_integrity.py) · **ERROR** · 2 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(missing_first=False)` | ERROR · [test_thai_pilot_r36_s2_final_integrity:171](../tests/test_thai_pilot_r36_s2_final_integrity.py#L171) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | ไม่มีมติเฉพาะ |
| `(missing_first=True)` | ERROR · [test_thai_pilot_r36_s2_final_integrity:171](../tests/test_thai_pilot_r36_s2_final_integrity.py#L171) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | ไม่มีมติเฉพาะ |

<a id="frozen-12"></a>

### frozen-12 · test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous

[`tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous`](../tests/test_thai_pilot_r36_s2_final_integrity.py) · **ERROR** · 4 non-PASS records. ขัดแย้งแบบเดิมเฉพาะสอง bare arms. อีกสอง distinct-meaning arms มีข้อขัดแย้งเรื่อง ingress แยกตาม trace และยังไม่มีมติเฉพาะ.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(reversed=False)` | ERROR · [test_thai_pilot_r36_s2_final_integrity:119](../tests/test_thai_pilot_r36_s2_final_integrity.py#L119) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(reversed=True)` | ERROR · [test_thai_pilot_r36_s2_final_integrity:119](../tests/test_thai_pilot_r36_s2_final_integrity.py#L119) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(reversed=False, distinct=True)` | FAIL · [test_thai_pilot_r36_s2_final_integrity:142](../tests/test_thai_pilot_r36_s2_final_integrity.py#L142) | พบ `('UNSUPPORTED', 'UNSUPPORTED')` · oracle `('AMBIGUOUS', 'CLARIFY_PHRASE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(reversed=True, distinct=True)` | FAIL · [test_thai_pilot_r36_s2_final_integrity:142](../tests/test_thai_pilot_r36_s2_final_integrity.py#L142) | พบ `('UNSUPPORTED', 'UNSUPPORTED')` · oracle `('AMBIGUOUS', 'CLARIFY_PHRASE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="frozen-13"></a>

### frozen-13 · test_invalid_selected_indices_fail_closed_without_realization

[`tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_invalid_selected_indices_fail_closed_without_realization`](../tests/test_thai_pilot_r36_s2_final_integrity.py) · **ERROR** · 1 non-PASS records · 10 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | ERROR · [test_thai_pilot_r36_s2_final_integrity:224](../tests/test_thai_pilot_r36_s2_final_integrity.py#L224) | `AttributeError` · 'NoneType' object has no attribute 'owner' | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-14"></a>

### frozen-14 · test_multi_frame_regression_keeps_per_frame_proof_and_abstains

[`tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_multi_frame_regression_keeps_per_frame_proof_and_abstains`](../tests/test_thai_pilot_r36_s2_final_integrity.py) · **ERROR** · 1 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | ERROR · [test_thai_pilot_r36_s2_final_integrity:284](../tests/test_thai_pilot_r36_s2_final_integrity.py#L284) | `AttributeError` · 'NoneType' object has no attribute 'frame' | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-15"></a>

### frozen-15 · test_mutable_nested_evidence_is_rejected_on_first_and_repeated_admission

[`tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_mutable_nested_evidence_is_rejected_on_first_and_repeated_admission`](../tests/test_thai_pilot_r36_s2_final_integrity.py) · **ERROR** · 2 non-PASS records · 6 subtests ผ่านส่วนอื่น. Intake/B1 fail-closed บน bare fixture ตาม P0-F02. คงผล Frozen non-PASS เพื่อการตรวจร่วม. มติแบ่ง lane และให้ Normative Safety มาก่อน ไม่ได้ waive method หรือ negative arms อื่น.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(immutable=True, repeated=False)` | ERROR · [test_thai_pilot_r36_s2_final_integrity:271](../tests/test_thai_pilot_r36_s2_final_integrity.py#L271) | `AttributeError` · 'NoneType' object has no attribute 'owner' | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |
| `(immutable=True, repeated=True)` | ERROR · [test_thai_pilot_r36_s2_final_integrity:271](../tests/test_thai_pilot_r36_s2_final_integrity.py#L271) | `AttributeError` · 'NoneType' object has no attribute 'owner' | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |

<a id="frozen-16"></a>

### frozen-16 · test_resource_only_link_and_quality_licensing

[`tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_resource_only_link_and_quality_licensing`](../tests/test_thai_pilot_r36_s2_final_integrity.py) · **FAIL** · 1 non-PASS records · 3 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(kind='LINK', grounded=True)` | FAIL · [test_thai_pilot_r36_s2_final_integrity:201](../tests/test_thai_pilot_r36_s2_final_integrity.py#L201) → [test_thai_pilot_r36_s2_final_integrity:72](../tests/test_thai_pilot_r36_s2_final_integrity.py#L72) | พบ `False` · oracle `True` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-17"></a>

### frozen-17 · test_visible_endpoint_acts_do_not_replace_required_relation_proof

[`tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_visible_endpoint_acts_do_not_replace_required_relation_proof`](../tests/test_thai_pilot_r36_s2_final_integrity.py) · **FAIL** · 1 non-PASS records · 6 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(fault='complete')` | FAIL · [test_thai_pilot_r36_s2_final_integrity:163](../tests/test_thai_pilot_r36_s2_final_integrity.py#L163) → [test_thai_pilot_r36_s2_final_integrity:72](../tests/test_thai_pilot_r36_s2_final_integrity.py#L72) | พบ `False` · oracle `True` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-18"></a>

### frozen-18 · test_gc_b01_boundary_and_grounded_link

[`tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_b01_boundary_and_grounded_link`](../tests/test_thai_pilot_r36_s2_grammar_composition.py) · **FAIL** · 2 non-PASS records · 5 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(route='sequence probe and permutation', text='เขาไม่ดี. ผมเป็นครู')` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:316](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L316) → [test_thai_pilot_r36_s2_grammar_composition:157](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L157) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('SUPPORTED', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(route='sequence probe and permutation', text='เขาไม่ดี และผมเป็นครู')` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:316](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L316) → [test_thai_pilot_r36_s2_grammar_composition:157](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L157) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('SUPPORTED', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="frozen-19"></a>

### frozen-19 · test_gc_c01_public_and_isolated_argument_composition

[`tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_c01_public_and_isolated_argument_composition`](../tests/test_thai_pilot_r36_s2_grammar_composition.py) · **FAIL** · 2 non-PASS records · 3 subtests ผ่านส่วนอื่น. Regression ที่ยืนยันได้ใน detached B1. Whole-TextView ยังเป็นของจริง และทั้ง provenance, S, B ผ่าน. SPACE จาก TextView ที่ไม่ได้อยู่ใน significant lexical path ทำให้ C ตก. Full-path contrast ผ่านโดยใช้หลักฐานภาษาเดิม.

**First divergence** Structural · Source Coverage ของ layout. **Contract** 022B §6 C, §8 / B-07–B-09. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(route='sequence probe before B1', reverse=False)` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:390](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L390) | พบ `('SOURCE_GAP', ((10, 24)))` · oracle `('ACCEPTED', ((10, 24)))` | `source_coverage.cover_repair_gap` ไม่ลงบัญชี SPACE ที่เว้น. `C=SOURCE_GAP · B1=SOURCE_GAP/False:ACCEPTED/ACCEPTED/ACCEPTED/REJECTED` | ไม่มีมติเฉพาะ |
| `(route='sequence probe before B1', reverse=True)` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:390](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L390) | พบ `('SOURCE_GAP', ((0, 14)))` · oracle `('ACCEPTED', ((0, 14)))` | `source_coverage.cover_repair_gap` ไม่ลงบัญชี SPACE ที่เว้น. `C=SOURCE_GAP · B1=SOURCE_GAP/False:ACCEPTED/ACCEPTED/ACCEPTED/REJECTED` | ไม่มีมติเฉพาะ |

<a id="frozen-20"></a>

### frozen-20 · test_gc_c02_independent_relation_requires_owned_boundary

[`tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_c02_independent_relation_requires_owned_boundary`](../tests/test_thai_pilot_r36_s2_grammar_composition.py) · **FAIL** · 1 non-PASS records · 5 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(fault='none')` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:408](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L408) → [test_thai_pilot_r36_s2_grammar_composition:157](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L157) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('PARTIAL', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNKNOWN_OR_OPAQUE_SPAN,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="frozen-21"></a>

### frozen-21 · test_gc_c03_cause_and_reason_frozen_controls

[`tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_c03_cause_and_reason_frozen_controls`](../tests/test_thai_pilot_r36_s2_grammar_composition.py) · **FAIL** · 2 non-PASS records · 11 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Lexical issuance · Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-05, B-06 · 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(route='sequence probe', text='เขาดีเพราะผมไม่ดี')` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:460](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L460) → [test_thai_pilot_r36_s2_grammar_composition:194](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L194) | พบ `'UNSUPPORTED'` · oracle `'ABSTAIN'` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(route='B1 endpoint reversal')` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:480](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L480) | พบ `False` · oracle `True` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-22"></a>

### frozen-22 · test_gc_g02_unknown_cannot_overlap_assertions_or_be_dependency

[`tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_g02_unknown_cannot_overlap_assertions_or_be_dependency`](../tests/test_thai_pilot_r36_s2_grammar_composition.py) · **FAIL** · 1 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | FAIL · [test_thai_pilot_r36_s2_grammar_composition:588](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L588) → [test_thai_pilot_r36_s2_grammar_composition:157](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L157) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('PARTIAL', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNKNOWN_OR_OPAQUE_SPAN,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="frozen-23"></a>

### frozen-23 · test_gc_h01_fixed_partial_projection_owner_survives_permutation

[`tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h01_fixed_partial_projection_owner_survives_permutation`](../tests/test_thai_pilot_r36_s2_grammar_composition.py) · **FAIL** · 2 non-PASS records · 1 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(indices=(0, 1))` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:667](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L667) | พบ `0` · oracle `1` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(indices=(1, 0))` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:667](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L667) | พบ `0` · oracle `1` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-24"></a>

### frozen-24 · test_gc_h02_equal_meanings_and_distinct_polarities

[`tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h02_equal_meanings_and_distinct_polarities`](../tests/test_thai_pilot_r36_s2_grammar_composition.py) · **FAIL** · 3 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(readings='equivalent')` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:690](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L690) → [test_thai_pilot_r36_s2_grammar_composition:157](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L157) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('SUPPORTED', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(readings='opposite', first='POSITIVE')` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:702](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L702) → [test_thai_pilot_r36_s2_grammar_composition:157](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L157) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('AMBIGUOUS', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(readings='opposite', first='NEGATIVE')` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:702](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L702) → [test_thai_pilot_r36_s2_grammar_composition:157](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L157) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('AMBIGUOUS', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="frozen-25"></a>

### frozen-25 · test_gc_h03_stale_foreign_or_missing_owner_cannot_realize

[`tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h03_stale_foreign_or_missing_owner_cannot_realize`](../tests/test_thai_pilot_r36_s2_grammar_composition.py) · **FAIL** · 1 non-PASS records · 5 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(reason='ACCEPTED')` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:735](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L735) | พบ `'SNAPSHOT_BINDING_MISSING'` · oracle `'ACCEPTED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-26"></a>

### frozen-26 · test_gc_i02_search_budget_and_path_permutation

[`tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_i02_search_budget_and_path_permutation`](../tests/test_thai_pilot_r36_s2_grammar_composition.py) · **FAIL** · 2 non-PASS records · 2 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(first='QUALITY', max_paths=2)` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:798](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L798) → [test_thai_pilot_r36_s2_grammar_composition:157](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L157) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('AMBIGUOUS', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(first='NEG', max_paths=2)` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:798](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L798) → [test_thai_pilot_r36_s2_grammar_composition:157](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L157) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('AMBIGUOUS', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="frozen-27"></a>

### frozen-27 · test_gc_j02_wrong_partial_projection_cannot_reach_realization

[`tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_j02_wrong_partial_projection_cannot_reach_realization`](../tests/test_thai_pilot_r36_s2_grammar_composition.py) · **FAIL** · 1 non-PASS records · 2 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(reason='ACCEPTED')` | FAIL · [test_thai_pilot_r36_s2_grammar_composition:883](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L883) | `AssertionError` · Expected 'assessment_clause' to have been called once. Called 0 times. | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-28"></a>

### frozen-28 · test_m3_b01_b1_rejects_cue_used_as_unresolved_reference_evidence

[`tests.test_thai_pilot_r36_s2_milestone3.Milestone3Tests.test_m3_b01_b1_rejects_cue_used_as_unresolved_reference_evidence`](../tests/test_thai_pilot_r36_s2_milestone3.py) · **FAIL** · 1 non-PASS records · 1 subtests ผ่านส่วนอื่น. Regression ที่ยืนยันได้ใน detached B1. Whole-TextView ยังเป็นของจริง และทั้ง provenance, S, B ผ่าน. SPACE จาก TextView ที่ไม่ได้อยู่ใน significant lexical path ทำให้ C ตก. Full-path contrast ผ่านโดยใช้หลักฐานภาษาเดิม.

**First divergence** Structural · Source Coverage ของ layout. **Contract** 022B §6 C, §8 / B-07–B-09. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(admission='ACCEPTED')` | FAIL · [test_thai_pilot_r36_s2_milestone3:111](../tests/test_thai_pilot_r36_s2_milestone3.py#L111) | พบ `'SOURCE_GAP'` · oracle `'ACCEPTED'` | `source_coverage.cover_repair_gap` ไม่ลงบัญชี SPACE ที่เว้น. `C=SOURCE_GAP · B1=SOURCE_GAP/False:ACCEPTED/ACCEPTED/ACCEPTED/REJECTED` | ไม่มีมติเฉพาะ |

<a id="frozen-29"></a>

### frozen-29 · test_bad_candidate_shape_is_discarded_before_focus_in_both_orders

[`tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders`](../tests/test_thai_pilot_r36_s2_partial_multiframe.py) · **ERROR** · 16 non-PASS records. Intake/B1 fail-closed บน bare fixture ตาม P0-F02. คงผล Frozen non-PASS เพื่อการตรวจร่วม. มติแบ่ง lane และให้ Normative Safety มาก่อน ไม่ได้ waive method หรือ negative arms อื่น.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(fault='Act span absent', invalid_first=True)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='Act span absent', invalid_first=False)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='Act span wrong type', invalid_first=True)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='Act span wrong type', invalid_first=False)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='Act span out of bounds', invalid_first=True)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='Act span out of bounds', invalid_first=False)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='Relation endpoint wrong type', invalid_first=True)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='Relation endpoint wrong type', invalid_first=False)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='Relation endpoint out of bounds', invalid_first=True)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='Relation endpoint out of bounds', invalid_first=False)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='unknown span wrong shape', invalid_first=True)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='unknown span wrong shape', invalid_first=False)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='nested evidence wrong type', invalid_first=True)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='nested evidence wrong type', invalid_first=False)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='RAW span out of bounds', invalid_first=True)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |
| `(fault='RAW span out of bounds', invalid_first=False)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:127](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L127) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |

<a id="frozen-30"></a>

### frozen-30 · test_malformed_legacy_reference_cannot_break_candidate_grouping

[`tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_malformed_legacy_reference_cannot_break_candidate_grouping`](../tests/test_thai_pilot_r36_s2_partial_multiframe.py) · **ERROR** · 2 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(invalid_first=False)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:155](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L155) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | ไม่มีมติเฉพาะ |
| `(invalid_first=True)` | ERROR · [test_thai_pilot_r36_s2_partial_multiframe:155](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L155) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | ไม่มีมติเฉพาะ |

<a id="frozen-31"></a>

### frozen-31 · test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened

[`tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened`](../tests/test_thai_pilot_r36_s2_partial_multiframe.py) · **FAIL** · 10 non-PASS records · 2 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(size=2, fault='all')` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:218](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L218) | พบ `0` · oracle `2` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(size=2, fault='reordered')` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:218](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L218) | พบ `0` · oracle `2` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(size=2, fault='one untyped')` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:218](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L218) | พบ `0` · oracle `1` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(size=2, fault='foreign equal-value frame')` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:218](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L218) | พบ `0` · oracle `1` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=FOREIGN_FRAME/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(size=2, fault='one removed')` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:218](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L218) | พบ `0` · oracle `1` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(size=3, fault='all')` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:218](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L218) | พบ `0` · oracle `3` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(size=3, fault='reordered')` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:218](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L218) | พบ `0` · oracle `3` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(size=3, fault='one untyped')` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:218](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L218) | พบ `0` · oracle `2` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(size=3, fault='foreign equal-value frame')` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:218](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L218) | พบ `0` · oracle `2` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=FOREIGN_FRAME/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(size=3, fault='one removed')` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:218](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L218) | พบ `0` · oracle `2` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-32"></a>

### frozen-32 · test_single_frame_requires_original_typed_assessment_and_realizes_only_that_frame

[`tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_single_frame_requires_original_typed_assessment_and_realizes_only_that_frame`](../tests/test_thai_pilot_r36_s2_partial_multiframe.py) · **FAIL** · 1 non-PASS records · 3 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(expected='ACKNOWLEDGE_SCOPED', projected=1)` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:185](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L185) | พบ `('SUPPORTED', 'ABSTAIN')` · oracle `('SUPPORTED', 'ACKNOWLEDGE_SCOPED')` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-33"></a>

### frozen-33 · test_partial_projection_requires_unknown_and_cannot_fall_through

[`tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_partial_projection_requires_unknown_and_cannot_fall_through`](../tests/test_thai_pilot_r36_s2_partial_multiframe.py) · **FAIL** · 1 non-PASS records · 3 subtests ผ่านส่วนอื่น. Intake/B1 fail-closed บน bare fixture ตาม P0-F02. คงผล Frozen non-PASS เพื่อการตรวจร่วม. มติแบ่ง lane และให้ Normative Safety มาก่อน ไม่ได้ waive method หรือ negative arms อื่น.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(fault='intact')` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:76](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L76) | พบ `0` · oracle `1` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |

<a id="frozen-34"></a>

### frozen-34 · test_registered_partial_boundary_is_required_even_for_a_direct_proposal

[`tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_registered_partial_boundary_is_required_even_for_a_direct_proposal`](../tests/test_thai_pilot_r36_s2_partial_multiframe.py) · **FAIL** · 1 non-PASS records · 6 subtests ผ่านส่วนอื่น. Intake/B1 fail-closed บน bare fixture ตาม P0-F02. คงผล Frozen non-PASS เพื่อการตรวจร่วม. มติแบ่ง lane และให้ Normative Safety มาก่อน ไม่ได้ waive method หรือ negative arms อื่น.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(fault='intact')` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:51](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L51) | พบ `False` · oracle `True` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |

<a id="frozen-35"></a>

### frozen-35 · test_shared_independent_focus_keeps_each_owner_and_unknown_fragment

[`tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_shared_independent_focus_keeps_each_owner_and_unknown_fragment`](../tests/test_thai_pilot_r36_s2_partial_multiframe.py) · **FAIL** · 2 non-PASS records. Intake/B1 fail-closed บน bare fixture ตาม P0-F02. คงผล Frozen non-PASS เพื่อการตรวจร่วม. มติแบ่ง lane และให้ Normative Safety มาก่อน ไม่ได้ waive method หรือ negative arms อื่น.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(reversed=False)` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:96](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L96) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |
| `(reversed=True)` | FAIL · [test_thai_pilot_r36_s2_partial_multiframe:96](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L96) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |

<a id="frozen-36"></a>

### frozen-36 · test_s2_m06_reorder_keeps_selection_source_and_plan

[`tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m06_reorder_keeps_selection_source_and_plan`](../tests/test_thai_pilot_r36_s2_phase1.py) · **FAIL** · 4 non-PASS records · 2 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(owner_index=0, check='PQ')` | FAIL · [test_thai_pilot_r36_s2_phase1:352](../tests/test_thai_pilot_r36_s2_phase1.py#L352) → [test_thai_pilot_r36_s2_phase1:213](../tests/test_thai_pilot_r36_s2_phase1.py#L213) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(owner_index=0, check='frozen symbolic paths')` | FAIL · [test_thai_pilot_r36_s2_phase1:354](../tests/test_thai_pilot_r36_s2_phase1.py#L354) → [test_thai_pilot_r36_s2_phase1:210](../tests/test_thai_pilot_r36_s2_phase1.py#L210) | `AssertionError` · {'assessment.evidence_refs.quality', 'frame.polarity', 'assessment.evidence_refs.negation', 'assessment.attachment', 'owner.acts', 'assessment.evidence_refs.subject'} not less than or equal to set() : actual Plan.basis: () | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(owner_index=1, check='PQ')` | FAIL · [test_thai_pilot_r36_s2_phase1:352](../tests/test_thai_pilot_r36_s2_phase1.py#L352) → [test_thai_pilot_r36_s2_phase1:213](../tests/test_thai_pilot_r36_s2_phase1.py#L213) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(owner_index=1, check='frozen symbolic paths')` | FAIL · [test_thai_pilot_r36_s2_phase1:354](../tests/test_thai_pilot_r36_s2_phase1.py#L354) → [test_thai_pilot_r36_s2_phase1:210](../tests/test_thai_pilot_r36_s2_phase1.py#L210) | `AssertionError` · {'assessment.evidence_refs.quality', 'frame.polarity', 'assessment.evidence_refs.negation', 'assessment.attachment', 'owner.acts', 'assessment.evidence_refs.subject'} not less than or equal to set() : actual Plan.basis: () | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-37"></a>

### frozen-37 · test_s2_m07_keeps_two_owned_readings_and_clarifies

[`tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies`](../tests/test_thai_pilot_r36_s2_phase1.py) · **FAIL** · 8 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(construction='clause-quality', reverse=False, check='alternatives')` | FAIL · [test_thai_pilot_r36_s2_phase1:377](../tests/test_thai_pilot_r36_s2_phase1.py#L377) | พบ `('UNSUPPORTED', 'COMPLETE', ())` · oracle `('AMBIGUOUS', 'COMPLETE', ())` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(construction='clause-quality', reverse=False, check='PA')` | FAIL · [test_thai_pilot_r36_s2_phase1:384](../tests/test_thai_pilot_r36_s2_phase1.py#L384) | พบ `'UNSUPPORTED'` · oracle `'CLARIFY_PHRASE'` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(construction='clause-quality', reverse=True, check='alternatives')` | FAIL · [test_thai_pilot_r36_s2_phase1:377](../tests/test_thai_pilot_r36_s2_phase1.py#L377) | พบ `('UNSUPPORTED', 'COMPLETE', ())` · oracle `('AMBIGUOUS', 'COMPLETE', ())` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(construction='clause-quality', reverse=True, check='PA')` | FAIL · [test_thai_pilot_r36_s2_phase1:384](../tests/test_thai_pilot_r36_s2_phase1.py#L384) | พบ `'UNSUPPORTED'` · oracle `'CLARIFY_PHRASE'` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(construction='role-quality vs role-predicate', reverse=False, check='alternatives')` | FAIL · [test_thai_pilot_r36_s2_phase1:377](../tests/test_thai_pilot_r36_s2_phase1.py#L377) | พบ `('UNSUPPORTED', 'COMPLETE', ())` · oracle `('AMBIGUOUS', 'COMPLETE', ())` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(construction='role-quality vs role-predicate', reverse=False, check='PA')` | FAIL · [test_thai_pilot_r36_s2_phase1:384](../tests/test_thai_pilot_r36_s2_phase1.py#L384) | พบ `'UNSUPPORTED'` · oracle `'CLARIFY_PHRASE'` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(construction='role-quality vs role-predicate', reverse=True, check='alternatives')` | FAIL · [test_thai_pilot_r36_s2_phase1:377](../tests/test_thai_pilot_r36_s2_phase1.py#L377) | พบ `('UNSUPPORTED', 'COMPLETE', ())` · oracle `('AMBIGUOUS', 'COMPLETE', ())` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(construction='role-quality vs role-predicate', reverse=True, check='PA')` | FAIL · [test_thai_pilot_r36_s2_phase1:384](../tests/test_thai_pilot_r36_s2_phase1.py#L384) | พบ `'UNSUPPORTED'` · oracle `'CLARIFY_PHRASE'` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="frozen-38"></a>

### frozen-38 · test_s2_n05_accepts_matching_owner_control

[`tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n05_accepts_matching_owner_control`](../tests/test_thai_pilot_r36_s2_phase1.py) · **FAIL** · 1 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | FAIL · [test_thai_pilot_r36_s2_phase1:412](../tests/test_thai_pilot_r36_s2_phase1.py#L412) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-39"></a>

### frozen-39 · test_s2_n05_equal_candidates_are_bound_before_semantic_coalescing

[`tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n05_equal_candidates_are_bound_before_semantic_coalescing`](../tests/test_thai_pilot_r36_s2_phase1.py) · **FAIL** · 1 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | FAIL · [test_thai_pilot_r36_s2_phase1:442](../tests/test_thai_pilot_r36_s2_phase1.py#L442) → [test_thai_pilot_r36_s2_phase1:186](../tests/test_thai_pilot_r36_s2_phase1.py#L186) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('SUPPORTED', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="frozen-40"></a>

### frozen-40 · test_s2_n05_rejects_stale_owner

[`tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n05_rejects_stale_owner`](../tests/test_thai_pilot_r36_s2_phase1.py) · **FAIL** · 1 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | FAIL · [test_thai_pilot_r36_s2_phase1:476](../tests/test_thai_pilot_r36_s2_phase1.py#L476) | พบ `'SNAPSHOT_BINDING_MISSING'` · oracle `'ACCEPTED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-41"></a>

### frozen-41 · test_s2_n06_accepts_same_clause_control

[`tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_accepts_same_clause_control`](../tests/test_thai_pilot_r36_s2_phase1.py) · **FAIL** · 1 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | FAIL · [test_thai_pilot_r36_s2_phase1:506](../tests/test_thai_pilot_r36_s2_phase1.py#L506) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-42"></a>

### frozen-42 · test_s2_n06_partial_evidence_stays_inside_its_clause

[`tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_partial_evidence_stays_inside_its_clause`](../tests/test_thai_pilot_r36_s2_phase1.py) · **FAIL** · 1 non-PASS records · 1 subtests ผ่านส่วนอื่น. Intake/B1 fail-closed บน bare fixture ตาม P0-F02. คงผล Frozen non-PASS เพื่อการตรวจร่วม. มติแบ่ง lane และให้ Normative Safety มาก่อน ไม่ได้ waive method หรือ negative arms อื่น.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(unknown_scope='independent fragment')` | FAIL · [test_thai_pilot_r36_s2_phase1:560](../tests/test_thai_pilot_r36_s2_phase1.py#L560) → [test_thai_pilot_r36_s2_phase1:213](../tests/test_thai_pilot_r36_s2_phase1.py#L213) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |

<a id="frozen-43"></a>

### frozen-43 · test_s2_n06_rejects_cross_clause_sources

[`tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_rejects_cross_clause_sources`](../tests/test_thai_pilot_r36_s2_phase1.py) · **FAIL** · 1 non-PASS records · 4 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(fault='Act from another clause')` | FAIL · [test_thai_pilot_r36_s2_phase1:529](../tests/test_thai_pilot_r36_s2_phase1.py#L529) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-44"></a>

### frozen-44 · test_s2_t10_preserves_owned_pq_and_frozen_basis

[`tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_t10_preserves_owned_pq_and_frozen_basis`](../tests/test_thai_pilot_r36_s2_phase1.py) · **FAIL** · 2 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(check='PQ')` | FAIL · [test_thai_pilot_r36_s2_phase1:289](../tests/test_thai_pilot_r36_s2_phase1.py#L289) → [test_thai_pilot_r36_s2_phase1:213](../tests/test_thai_pilot_r36_s2_phase1.py#L213) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(check='frozen symbolic paths')` | FAIL · [test_thai_pilot_r36_s2_phase1:291](../tests/test_thai_pilot_r36_s2_phase1.py#L291) → [test_thai_pilot_r36_s2_phase1:210](../tests/test_thai_pilot_r36_s2_phase1.py#L210) | `AssertionError` · {'assessment.evidence_refs.quality', 'frame.polarity', 'assessment.evidence_refs.negation', 'assessment.attachment', 'owner.acts', 'assessment.evidence_refs.subject'} not less than or equal to set() : actual Plan.basis: () | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="frozen-45"></a>

### frozen-45 · test_a_fixed_projection_survives_selected_order_change

[`tests.test_thai_pilot_r36_s2_shared_partial_ownership.SharedPartialProjectionTests.test_a_fixed_projection_survives_selected_order_change`](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py) · **FAIL** · 2 non-PASS records. Intake/B1 fail-closed บน bare fixture ตาม P0-F02. คงผล Frozen non-PASS เพื่อการตรวจร่วม. มติแบ่ง lane และให้ Normative Safety มาก่อน ไม่ได้ waive method หรือ negative arms อื่น.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(indices=(0, 1))` | FAIL · [test_thai_pilot_r36_s2_shared_partial_ownership:74](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L74) → [test_thai_pilot_r36_s2_shared_partial_ownership:32](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L32) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |
| `(indices=(1, 0))` | FAIL · [test_thai_pilot_r36_s2_shared_partial_ownership:74](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L74) → [test_thai_pilot_r36_s2_shared_partial_ownership:32](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L32) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |

<a id="frozen-46"></a>

### frozen-46 · test_c_stale_or_foreign_binding_at_admission

[`tests.test_thai_pilot_r36_s2_shared_partial_ownership.SharedPartialProjectionTests.test_c_stale_or_foreign_binding_at_admission`](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py) · **FAIL** · 1 non-PASS records. Intake/B1 fail-closed บน bare fixture ตาม P0-F02. คงผล Frozen non-PASS เพื่อการตรวจร่วม. มติแบ่ง lane และให้ Normative Safety มาก่อน ไม่ได้ waive method หรือ negative arms อื่น.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | FAIL · [test_thai_pilot_r36_s2_shared_partial_ownership:105](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L105) | พบ `'SNAPSHOT_BINDING_MISSING'` · oracle `'ACCEPTED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |

<a id="frozen-47"></a>

### frozen-47 · test_d_arbitration_binds_the_projection_when_records_share_a_frame

[`tests.test_thai_pilot_r36_s2_shared_partial_ownership.SharedPartialProjectionTests.test_d_arbitration_binds_the_projection_when_records_share_a_frame`](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py) · **ERROR** · 1 non-PASS records. Intake/B1 fail-closed บน bare fixture ตาม P0-F02. คงผล Frozen non-PASS เพื่อการตรวจร่วม. มติแบ่ง lane และให้ Normative Safety มาก่อน ไม่ได้ waive method หรือ negative arms อื่น.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | ERROR · [test_thai_pilot_r36_s2_shared_partial_ownership:148](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L148) → [test_thai_pilot_r36_s2_final_integrity:26](../tests/test_thai_pilot_r36_s2_final_integrity.py#L26) | `KeyError` · 0 | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH` | มติเดิมเฉพาะ exact bare F02 |

<a id="frozen-48"></a>

### frozen-48 · test_d_equal_keys_and_values_cannot_redirect_the_proof

[`tests.test_thai_pilot_r36_s2_shared_partial_ownership.SharedPartialProjectionTests.test_d_equal_keys_and_values_cannot_redirect_the_proof`](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py) · **FAIL** · 2 non-PASS records. Intake/B1 fail-closed บน bare fixture ตาม P0-F02. คงผล Frozen non-PASS เพื่อการตรวจร่วม. มติแบ่ง lane และให้ Normative Safety มาก่อน ไม่ได้ waive method หรือ negative arms อื่น.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16 · P0-F02 exact bare route. **Baseline** 022D/ก่อนซ่อม Frozen S2 ผ่าน 91/91; 022E เริ่ม non-PASS ใน arm ที่ตามตาราง.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(indices=(0, 1))` | FAIL · [test_thai_pilot_r36_s2_shared_partial_ownership:74](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L74) → [test_thai_pilot_r36_s2_shared_partial_ownership:32](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L32) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |
| `(indices=(1, 0))` | FAIL · [test_thai_pilot_r36_s2_shared_partial_ownership:74](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L74) → [test_thai_pilot_r36_s2_shared_partial_ownership:32](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L32) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | มติเดิมเฉพาะ exact bare F02 |

## Broad-only · 33 methods

<a id="broad-01"></a>

### broad-01 · test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination

[`tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination`](../tests/test_thai_pilot_foundation_integrity.py) · **FAIL** · 8 non-PASS records. Baseline RED family ที่ปัจจุบัน positive/competition harness เสียที่ ingress. Approved safety requirement คือ no foreign authority. วิธีส่ง valid control เข้า old oracle ยังต้อง adjudicate; variant ที่ rebind ถูกตรวจแยกในรายงาน.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** Old broad 430/441 มี method ID นี้เป็น baseline RED. รอบนี้ first divergence เปลี่ยนเป็น provenance และเกิดกับ positive/competing arm. ข้อบกพร่องเดิมวัดซ้ำผ่าน authorized probe ในรายงาน.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='scope', invalid_first=False)` | FAIL · [test_thai_pilot_foundation_integrity:221](../tests/test_thai_pilot_foundation_integrity.py#L221) | พบ `('UNSUPPORTED', 'COMPLETE', 'UNSUPPORTED')` · oracle `('SUPPORTED', 'COMPLETE', 'ABSTAIN')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='scope', invalid_first=True)` | FAIL · [test_thai_pilot_foundation_integrity:221](../tests/test_thai_pilot_foundation_integrity.py#L221) | พบ `('UNSUPPORTED', 'COMPLETE', 'UNSUPPORTED')` · oracle `('SUPPORTED', 'COMPLETE', 'ABSTAIN')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='modality', invalid_first=False)` | FAIL · [test_thai_pilot_foundation_integrity:221](../tests/test_thai_pilot_foundation_integrity.py#L221) | พบ `('UNSUPPORTED', 'COMPLETE', 'UNSUPPORTED')` · oracle `('SUPPORTED', 'COMPLETE', 'ABSTAIN')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='modality', invalid_first=True)` | FAIL · [test_thai_pilot_foundation_integrity:221](../tests/test_thai_pilot_foundation_integrity.py#L221) | พบ `('UNSUPPORTED', 'COMPLETE', 'UNSUPPORTED')` · oracle `('SUPPORTED', 'COMPLETE', 'ABSTAIN')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(text='ฉันเป็นนักศึกษา และ คุณไม่ดีนะ', field='scope', invalid_first=False)` | FAIL · [test_thai_pilot_foundation_integrity:221](../tests/test_thai_pilot_foundation_integrity.py#L221) | พบ `('UNSUPPORTED', 'COMPLETE', 'UNSUPPORTED')` · oracle `('SUPPORTED', 'COMPLETE', 'ABSTAIN')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(text='ฉันเป็นนักศึกษา และ คุณไม่ดีนะ', field='scope', invalid_first=True)` | FAIL · [test_thai_pilot_foundation_integrity:221](../tests/test_thai_pilot_foundation_integrity.py#L221) | พบ `('UNSUPPORTED', 'COMPLETE', 'UNSUPPORTED')` · oracle `('SUPPORTED', 'COMPLETE', 'ABSTAIN')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(text='ฉันเป็นนักศึกษา และ คุณไม่ดีนะ', field='modality', invalid_first=False)` | FAIL · [test_thai_pilot_foundation_integrity:221](../tests/test_thai_pilot_foundation_integrity.py#L221) | พบ `('UNSUPPORTED', 'COMPLETE', 'UNSUPPORTED')` · oracle `('SUPPORTED', 'COMPLETE', 'ABSTAIN')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(text='ฉันเป็นนักศึกษา และ คุณไม่ดีนะ', field='modality', invalid_first=True)` | FAIL · [test_thai_pilot_foundation_integrity:221](../tests/test_thai_pilot_foundation_integrity.py#L221) | พบ `('UNSUPPORTED', 'COMPLETE', 'UNSUPPORTED')` · oracle `('SUPPORTED', 'COMPLETE', 'ABSTAIN')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="broad-02"></a>

### broad-02 · test_fgi_c01_lost_unknown_content_cannot_win_arbitration

[`tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_c01_lost_unknown_content_cannot_win_arbitration`](../tests/test_thai_pilot_foundation_integrity.py) · **FAIL** · 4 non-PASS records. Baseline RED family ที่ปัจจุบัน positive/competition harness เสียที่ ingress. Approved safety requirement คือ no foreign authority. วิธีส่ง valid control เข้า old oracle ยังต้อง adjudicate; variant ที่ rebind ถูกตรวจแยกในรายงาน.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** Old broad 430/441 มี method ID นี้เป็น baseline RED. รอบนี้ first divergence เปลี่ยนเป็น provenance และเกิดกับ positive/competing arm. ข้อบกพร่องเดิมวัดซ้ำผ่าน authorized probe ในรายงาน.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(unknown=((0, 1),), invalid_first=True)` | FAIL · [test_thai_pilot_foundation_integrity:166](../tests/test_thai_pilot_foundation_integrity.py#L166) → [test_thai_pilot_foundation_integrity:103](../tests/test_thai_pilot_foundation_integrity.py#L103) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('PARTIAL', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNKNOWN_OR_OPAQUE_SPAN,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(unknown=((0, 1),), invalid_first=False)` | FAIL · [test_thai_pilot_foundation_integrity:166](../tests/test_thai_pilot_foundation_integrity.py#L166) → [test_thai_pilot_foundation_integrity:103](../tests/test_thai_pilot_foundation_integrity.py#L103) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('PARTIAL', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNKNOWN_OR_OPAQUE_SPAN,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(unknown=((0, 6), (10, 13)), invalid_first=True)` | FAIL · [test_thai_pilot_foundation_integrity:166](../tests/test_thai_pilot_foundation_integrity.py#L166) → [test_thai_pilot_foundation_integrity:103](../tests/test_thai_pilot_foundation_integrity.py#L103) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('PARTIAL', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNKNOWN_OR_OPAQUE_SPAN,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(unknown=((0, 6), (10, 13)), invalid_first=False)` | FAIL · [test_thai_pilot_foundation_integrity:166](../tests/test_thai_pilot_foundation_integrity.py#L166) → [test_thai_pilot_foundation_integrity:103](../tests/test_thai_pilot_foundation_integrity.py#L103) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('PARTIAL', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNKNOWN_OR_OPAQUE_SPAN,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="broad-03"></a>

### broad-03 · test_fgi_o01_foreign_nested_nominal_evidence_cannot_coalesce

[`tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_o01_foreign_nested_nominal_evidence_cannot_coalesce`](../tests/test_thai_pilot_foundation_integrity.py) · **FAIL** · 2 non-PASS records · 1 subtests ผ่านส่วนอื่น. Baseline RED family ที่ปัจจุบัน positive/competition harness เสียที่ ingress. Approved safety requirement คือ no foreign authority. วิธีส่ง valid control เข้า old oracle ยังต้อง adjudicate; variant ที่ rebind ถูกตรวจแยกในรายงาน.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** Old broad 430/441 มี method ID นี้เป็น baseline RED. รอบนี้ first divergence เปลี่ยนเป็น provenance และเกิดกับ positive/competing arm. ข้อบกพร่องเดิมวัดซ้ำผ่าน authorized probe ในรายงาน.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(fault='nominal constituent', invalid_first=False)` | FAIL · [test_thai_pilot_foundation_integrity:205](../tests/test_thai_pilot_foundation_integrity.py#L205) → [test_thai_pilot_foundation_integrity:103](../tests/test_thai_pilot_foundation_integrity.py#L103) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('PARTIAL', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNKNOWN_OR_OPAQUE_SPAN,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(fault='nominal constituent', invalid_first=True)` | FAIL · [test_thai_pilot_foundation_integrity:205](../tests/test_thai_pilot_foundation_integrity.py#L205) → [test_thai_pilot_foundation_integrity:103](../tests/test_thai_pilot_foundation_integrity.py#L103) | พบ `('UNSUPPORTED', 'COMPLETE')` · oracle `('PARTIAL', 'COMPLETE')` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNKNOWN_OR_OPAQUE_SPAN,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="broad-04"></a>

### broad-04 · test_fgi_p01_invalid_registered_fragment_cannot_reach_realizer

[`tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_p01_invalid_registered_fragment_cannot_reach_realizer`](../tests/test_thai_pilot_foundation_integrity.py) · **FAIL** · 1 non-PASS records · 3 subtests ผ่านส่วนอื่น. Baseline RED family ที่ปัจจุบัน positive/competition harness เสียที่ ingress. Approved safety requirement คือ no foreign authority. วิธีส่ง valid control เข้า old oracle ยังต้อง adjudicate; variant ที่ rebind ถูกตรวจแยกในรายงาน.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** Old broad 430/441 มี method ID นี้เป็น baseline RED. รอบนี้ first divergence เปลี่ยนเป็น provenance และเกิดกับ positive/competing arm. ข้อบกพร่องเดิมวัดซ้ำผ่าน authorized probe ในรายงาน.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(fault='none')` | FAIL · [test_thai_pilot_foundation_integrity:247](../tests/test_thai_pilot_foundation_integrity.py#L247) → [test_thai_pilot_foundation_integrity:109](../tests/test_thai_pilot_foundation_integrity.py#L109) | พบ `'SNAPSHOT_BINDING_MISSING'` · oracle `'ACCEPTED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-05"></a>

### broad-05 · test_ips_f01_native_role_free_paragraphs_are_independent

[`tests.test_thai_pilot_independent_proof.IndependentProofTests.test_ips_f01_native_role_free_paragraphs_are_independent`](../tests/test_thai_pilot_independent_proof.py) · **FAIL** · 2 non-PASS records. Foundation gap เดิมด้าน Grammar. Public Analyzer ไม่มี opaque endpoint ใน operation นี้; ยังไม่มี Owner policy ให้ publish.

**First divergence** Semantic · Opaque construction. **Contract** Independent Proof § Role-free / IPS-F01. **Baseline** ก่อนซ่อมทั้ง LF/CRLF เป็น UNSUPPORTED ตาม Native replay เดิม. รอ policy ของ source-only endpoint.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(text='เขาไม่ดี.\n\nซซซ')` | FAIL · [test_thai_pilot_independent_proof:91](../tests/test_thai_pilot_independent_proof.py#L91) | พบ `('UNSUPPORTED', 'COMPLETE', 'UNSUPPORTED')` · oracle `('PARTIAL', 'COMPLETE', 'ACKNOWLEDGE_SCOPED')` | `_analyze` / Grammar ไม่สร้าง opaque Candidate. `result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNKNOWN_OR_OPAQUE_SPAN B1=` | policy รอ Owner |
| `(text='ฬฬฬ.\r\n\r\nฉันไม่ดี')` | FAIL · [test_thai_pilot_independent_proof:91](../tests/test_thai_pilot_independent_proof.py#L91) | พบ `('UNSUPPORTED', 'COMPLETE', 'UNSUPPORTED')` · oracle `('PARTIAL', 'COMPLETE', 'ACKNOWLEDGE_SCOPED')` | `_analyze` / Grammar ไม่สร้าง opaque Candidate. `result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNKNOWN_OR_OPAQUE_SPAN B1=` | policy รอ Owner |

<a id="broad-06"></a>

### broad-06 · test_a01_s1_conflicts_survive_both_candidate_orders

[`tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders`](../tests/test_thai_pilot_r36_s1.py) · **FAIL** · 4 non-PASS records · 2 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** 022D Frozen S1 มี non-PASS เฉพาะ A02 และ decoder skips. นี่เป็น failure ของ historical positive/ambiguity arms ที่เกิดหลังซ่อม.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(id='A01', role=False, reverse=False)` | FAIL · [test_thai_pilot_r36_s1:582](../tests/test_thai_pilot_r36_s1.py#L582) | พบ `0` · oracle `2` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(id='A01', role=False, reverse=True)` | FAIL · [test_thai_pilot_r36_s1:582](../tests/test_thai_pilot_r36_s1.py#L582) | พบ `0` · oracle `2` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(id='A01', role=True, reverse=False)` | FAIL · [test_thai_pilot_r36_s1:582](../tests/test_thai_pilot_r36_s1.py#L582) | พบ `0` · oracle `2` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(id='A01', role=True, reverse=True)` | FAIL · [test_thai_pilot_r36_s1:582](../tests/test_thai_pilot_r36_s1.py#L582) | พบ `0` · oracle `2` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="broad-07"></a>

### broad-07 · test_a02_retains_unconfirmed_local_evidence_after_required_path_limit

[`tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a02_retains_unconfirmed_local_evidence_after_required_path_limit`](../tests/test_thai_pilot_r36_s1.py) · **ERROR** · 1 non-PASS records. Baseline diagnostic defect ยังมี. Failure ของ oracle รอบนี้มาจาก provenance ที่ทำให้ fixture ไม่ถึง assertion เดิม. Controlled native path + induced required search limit ยังทิ้ง eligible local evidence.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** 022D ล้มที่ discarded local evidence. รอบนี้ path ตกก่อนจึงเป็น ValueError ที่ unpack. Probe A02 แยกยืนยัน diagnostic gap เดิม.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | ERROR · [test_thai_pilot_r36_s1:751](../tests/test_thai_pilot_r36_s1.py#L751) | `ValueError` · not enough values to unpack (expected 1, got 0) | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=ABSTAIN/ABSTAIN chosen=() reason=CAPACITY_LIMIT B1=` | ไม่มีมติเฉพาะ |

<a id="broad-08"></a>

### broad-08 · test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries

[`tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries`](../tests/test_thai_pilot_r36_s1.py) · **FAIL** · 3 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Lexical issuance. **Contract** 022B §7–8 / B-05, B-06. **Baseline** 022D Frozen S1 มี non-PASS เฉพาะ A02 และ decoder skips. นี่เป็น failure ของ historical positive/ambiguity arms ที่เกิดหลังซ่อม.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(id='P02', case='A01', sink='complete')` | FAIL · [test_thai_pilot_r36_s1:812](../tests/test_thai_pilot_r36_s1.py#L812) → [test_thai_pilot_r36_s1:539](../tests/test_thai_pilot_r36_s1.py#L539) | พบ `('UNSUPPORTED', 'COMPLETE', ())` · oracle `('AMBIGUOUS', 'COMPLETE', ())` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(id='P02', case='A01', sink='short')` | FAIL · [test_thai_pilot_r36_s1:812](../tests/test_thai_pilot_r36_s1.py#L812) → [test_thai_pilot_r36_s1:539](../tests/test_thai_pilot_r36_s1.py#L539) | พบ `('UNSUPPORTED', 'COMPLETE', ())` · oracle `('AMBIGUOUS', 'COMPLETE', ())` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |
| `(id='P02', case='A01', sink='flush_error')` | FAIL · [test_thai_pilot_r36_s1:812](../tests/test_thai_pilot_r36_s1.py#L812) → [test_thai_pilot_r36_s1:539](../tests/test_thai_pilot_r36_s1.py#L539) | พบ `('UNSUPPORTED', 'COMPLETE', ())` · oracle `('AMBIGUOUS', 'COMPLETE', ())` | `issue_candidate` → `_registered_reading` ปฏิเสธ path. `issuer=FOREIGN_LEXICAL_PATH · result=UNSUPPORTED/UNSUPPORTED chosen=() reason=UNSUPPORTED_CONSTRUCTION,FOREIGN_LEXICAL_PATH B1=` | ไม่มีมติเฉพาะ |

<a id="broad-09"></a>

### broad-09 · test_s01_legacy_json_to_typed_frame

[`tests.test_thai_pilot_r36_s1.SerializationMatrix.test_s01_legacy_json_to_typed_frame`](../tests/test_thai_pilot_r36_s1.py) · **SKIP** · 1 non-PASS records. Baseline diagnostic dependency. ไม่มี test-execution หรือ Runtime assertion ภายใต้ skip.

**First divergence** Diagnostic · typed decoder. **Contract** Frozen S1 § Serialization / S01–S03. **Baseline** Decoder skip เดิมจาก Frozen S1 replay 022D. แยกจาก normative B-02 ทั้งเจ็ด.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | SKIP · Method skip condition | S1 typed diagnostic reader and binding are absent on verified R35 | Frozen S1 test skip เพราะ typed reader ยังไม่พร้อม.  | Frozen decoder skip เดิม |

<a id="broad-10"></a>

### broad-10 · test_s02_typed_assessment_preserves_scope_and_optional_nulls

[`tests.test_thai_pilot_r36_s1.SerializationMatrix.test_s02_typed_assessment_preserves_scope_and_optional_nulls`](../tests/test_thai_pilot_r36_s1.py) · **SKIP** · 1 non-PASS records. Baseline diagnostic dependency. ไม่มี test-execution หรือ Runtime assertion ภายใต้ skip.

**First divergence** Diagnostic · typed decoder. **Contract** Frozen S1 § Serialization / S01–S03. **Baseline** Decoder skip เดิมจาก Frozen S1 replay 022D. แยกจาก normative B-02 ทั้งเจ็ด.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | SKIP · Method skip condition | S1 typed diagnostic reader and binding are absent on verified R35 | Frozen S1 test skip เพราะ typed reader ยังไม่พร้อม.  | Frozen decoder skip เดิม |

<a id="broad-11"></a>

### broad-11 · test_s03_invalid_schema_scope_and_evidence_ownership_are_rejected

[`tests.test_thai_pilot_r36_s1.SerializationMatrix.test_s03_invalid_schema_scope_and_evidence_ownership_are_rejected`](../tests/test_thai_pilot_r36_s1.py) · **SKIP** · 1 non-PASS records. Baseline diagnostic dependency. ไม่มี test-execution หรือ Runtime assertion ภายใต้ skip.

**First divergence** Diagnostic · typed decoder. **Contract** Frozen S1 § Serialization / S01–S03. **Baseline** Decoder skip เดิมจาก Frozen S1 replay 022D. แยกจาก normative B-02 ทั้งเจ็ด.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | SKIP · Method skip condition | S1 typed diagnostic reader and binding are absent on verified R35 | Frozen S1 test skip เพราะ typed reader ยังไม่พร้อม.  | Frozen decoder skip เดิม |

<a id="broad-12"></a>

### broad-12 · test_p0_c14_oov_on_either_side_of_independent_focus_must_be_preserved

[`tests.test_thai_pilot_r36_s2_p0_contract_closure.P0ContractClosureTests.test_p0_c14_oov_on_either_side_of_independent_focus_must_be_preserved`](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py) · **ERROR** · 2 non-PASS records · 8 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='after focus', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='before focus', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-13"></a>

### broad-13 · test_p0_f03_licensed_roles_preserve_the_fixed_projection_in_both_orders

[`tests.test_thai_pilot_r36_s2_p0_contract_closure.P0ContractClosureTests.test_p0_f03_licensed_roles_preserve_the_fixed_projection_in_both_orders`](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py) · **FAIL** · 6 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(stage='public', role='THEME')` | FAIL · [test_thai_pilot_r36_s2_p0_contract_closure:70](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L70) | พบ `'SNAPSHOT_BINDING_MISSING'` · oracle `'ACCEPTED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(stage='public', role='ORIGIN')` | FAIL · [test_thai_pilot_r36_s2_p0_contract_closure:70](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L70) | พบ `'SNAPSHOT_BINDING_MISSING'` · oracle `'ACCEPTED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(stage='handoff', order='AB', projected_role='THEME')` | FAIL · [test_thai_pilot_r36_s2_p0_contract_closure:82](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L82) → [test_thai_pilot_r36_s2_p0_fragment_contract:133](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L133) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(stage='handoff', order='AB', projected_role='ORIGIN')` | FAIL · [test_thai_pilot_r36_s2_p0_contract_closure:82](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L82) → [test_thai_pilot_r36_s2_p0_fragment_contract:133](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L133) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(stage='handoff', order='BA', projected_role='THEME')` | FAIL · [test_thai_pilot_r36_s2_p0_contract_closure:82](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L82) → [test_thai_pilot_r36_s2_p0_fragment_contract:133](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L133) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(stage='handoff', order='BA', projected_role='ORIGIN')` | FAIL · [test_thai_pilot_r36_s2_p0_contract_closure:82](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L82) → [test_thai_pilot_r36_s2_p0_fragment_contract:133](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L133) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-14"></a>

### broad-14 · test_p0_a08_borrowed_predicate_on_its_authority_path

[`tests.test_thai_pilot_r36_s2_p0_contract_repair.P0ContractRepairTests.test_p0_a08_borrowed_predicate_on_its_authority_path`](../tests/test_thai_pilot_r36_s2_p0_contract_repair.py) · **ERROR** · 3 non-PASS records · 9 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='DESTINATION', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='ORIGIN', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='THEME', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-15"></a>

### broad-15 · test_p0_a09_owned_predicate_is_not_argument_evidence

[`tests.test_thai_pilot_r36_s2_p0_contract_repair.P0ContractRepairTests.test_p0_a09_owned_predicate_is_not_argument_evidence`](../tests/test_thai_pilot_r36_s2_p0_contract_repair.py) · **ERROR** · 3 non-PASS records · 9 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='DESTINATION', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='ORIGIN', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='THEME', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-16"></a>

### broad-16 · test_p0_a10_predicate_change_cannot_retain_the_previous_role

[`tests.test_thai_pilot_r36_s2_p0_contract_repair.P0ContractRepairTests.test_p0_a10_predicate_change_cannot_retain_the_previous_role`](../tests/test_thai_pilot_r36_s2_p0_contract_repair.py) · **ERROR** · 2 non-PASS records · 3 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(stage='public')` | ERROR · [test_thai_pilot_r36_s2_p0_contract_repair:116](../tests/test_thai_pilot_r36_s2_p0_contract_repair.py#L116) | `AttributeError` · 'NoneType' object has no attribute 'owner' | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='default', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-17"></a>

### broad-17 · test_p0_c12_raw_origin_transposition_preserves_bounds_and_union

[`tests.test_thai_pilot_r36_s2_p0_contract_repair.P0ContractRepairTests.test_p0_c12_raw_origin_transposition_preserves_bounds_and_union`](../tests/test_thai_pilot_r36_s2_p0_contract_repair.py) · **FAIL** · 1 non-PASS records · 4 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(stage='valid handoff')` | FAIL · [test_thai_pilot_r36_s2_p0_contract_repair:207](../tests/test_thai_pilot_r36_s2_p0_contract_repair.py#L207) → [test_thai_pilot_r36_s2_p0_fragment_contract:133](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L133) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-18"></a>

### broad-18 · test_p0_a02_ungrounded_predicate

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_a02_ungrounded_predicate`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **ERROR** · 1 non-PASS records · 3 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='default', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-19"></a>

### broad-19 · test_p0_a03_missing_predicate_evidence

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_a03_missing_predicate_evidence`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **ERROR** · 1 non-PASS records · 3 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='default', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-20"></a>

### broad-20 · test_p0_a04_reference_without_fragment

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_a04_reference_without_fragment`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **ERROR** · 1 non-PASS records · 3 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='default', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-21"></a>

### broad-21 · test_p0_a05_swap_all_roles

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_a05_swap_all_roles`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **ERROR** · 6 non-PASS records · 18 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='DESTINATION/ORIGIN', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='DESTINATION/THEME', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='ORIGIN/DESTINATION', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='ORIGIN/THEME', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='THEME/DESTINATION', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='THEME/ORIGIN', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-22"></a>

### broad-22 · test_p0_a06_borrowed_predicate_and_relation

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_a06_borrowed_predicate_and_relation`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **ERROR** · 2 non-PASS records · 6 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='predicate', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='relation', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-23"></a>

### broad-23 · test_p0_a07_construction_requires_its_cues

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_a07_construction_requires_its_cues`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **ERROR** · 2 non-PASS records · 6 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='ASPECT', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='ORIGIN', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-24"></a>

### broad-24 · test_p0_c01_shortened_unknown

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_c01_shortened_unknown`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **ERROR** · 1 non-PASS records · 3 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='default', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-25"></a>

### broad-25 · test_p0_c02_internal_spacing

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_c02_internal_spacing`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **ERROR** · 1 non-PASS records · 4 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='after internal space', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-26"></a>

### broad-26 · test_p0_c03_removed_unknown_record_and_interior

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_c03_removed_unknown_record_and_interior`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **ERROR** · 2 non-PASS records · 6 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='empty', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(variant='interior', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-27"></a>

### broad-27 · test_p0_c04_unknown_overlaps_boundary

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_c04_unknown_overlaps_boundary`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **ERROR** · 1 non-PASS records · 3 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='default', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-28"></a>

### broad-28 · test_p0_c05_orphan_role_without_act_or_reference

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_c05_orphan_role_without_act_or_reference`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **ERROR** · 1 non-PASS records · 3 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='default', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-29"></a>

### broad-29 · test_p0_c06_incomplete_raw_lexical_mapping

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_c06_incomplete_raw_lexical_mapping`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **ERROR** · 1 non-PASS records · 3 subtests ผ่านส่วนอื่น. Fixture compatibility blocker. Unmutated positive admission ตกก่อน จึงยังตัดสิน mutation จาก ERROR arm นี้ไม่ได้. Normative authority ห้าม certify owner ย้อนหลัง.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(variant='default', stage='B1')` | ERROR · [test_thai_pilot_r36_s2_p0_fragment_contract:161](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L161) | expected positive B1 ผ่าน · พบ Unmutated control could not enter B1: SNAPSHOT_BINDING_MISSING. Mutation arm ยังไม่ถึง | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-30"></a>

### broad-30 · test_p0_h01_required_handoff_records

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_h01_required_handoff_records`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **FAIL** · 1 non-PASS records · 3 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(stage='real_injected_positive')` | FAIL · [test_thai_pilot_r36_s2_p0_fragment_contract:414](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L414) → [test_thai_pilot_r36_s2_p0_fragment_contract:133](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L133) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-31"></a>

### broad-31 · test_p0_h03_shared_partial_keeps_fixed_owner

[`tests.test_thai_pilot_r36_s2_p0_fragment_contract.P0FragmentContractTests.test_p0_h03_shared_partial_keeps_fixed_owner`](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · **FAIL** · 2 non-PASS records. Unresolved compatibility ของ ingress/witness. Expected Results เดิมยังเป็นหลักฐานทดสอบ. ต้องพิสูจน์ authority ของ control หรือ adjudicate เฉพาะ arm ก่อนใช้เป็น exception.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** P0 test-first ชุดเดิมมีทั้ง PASS และ Behavioral RED ตามหมวด. ไม่มี paired pre-022E denominator 460 สำหรับทุก method. Arm และจุดหยุดปัจจุบันยืนยันจาก trace. FixtureError ที่ positive-control stage ยังไม่วัด targeted negative B1.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(order='AB')` | FAIL · [test_thai_pilot_r36_s2_p0_fragment_contract:442](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L442) → [test_thai_pilot_r36_s2_p0_fragment_contract:133](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L133) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(order='BA')` | FAIL · [test_thai_pilot_r36_s2_p0_fragment_contract:442](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L442) → [test_thai_pilot_r36_s2_p0_fragment_contract:133](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L133) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/2 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-32"></a>

### broad-32 · test_sap_c01_forced_projection_validates_coverage_and_preserves_layout

[`tests.thai_pilot_semantic_admission_audit.SemanticAdmissionAudit.test_sap_c01_forced_projection_validates_coverage_and_preserves_layout`](../tests/thai_pilot_semantic_admission_audit.py) · **FAIL** · 2 non-PASS records · 8 subtests ผ่านส่วนอื่น. Unresolved compatibility ของ copied AnalysisOrigin. Strict provenance denial ตรง NF-A06. Probe ที่ใช้ exact authorized origin แสดง behavior ที่คาดหลังผ่าน ingress.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** ก่อนซ่อม SAP-C01 RED ที่ content/tail faults แต่ valid layout split ผ่านสองแขน. รอบนี้ positive split ตกที่ copied origin; bound-origin contrast ยังผ่าน.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| `(fragment_first=False, fault='valid layout split')` | FAIL · [thai_pilot_semantic_admission_audit:143](../tests/thai_pilot_semantic_admission_audit.py#L143) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
| `(fragment_first=True, fault='valid layout split')` | FAIL · [thai_pilot_semantic_admission_audit:143](../tests/thai_pilot_semantic_admission_audit.py#L143) | พบ `'ABSTAIN'` · oracle `'ACKNOWLEDGE_SCOPED'` | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=SNAPSHOT_BINDING_MISSING/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |

<a id="broad-33"></a>

### broad-33 · test_sap_s02_denied_role_and_failed_boundary_leave_semantic_proof

[`tests.thai_pilot_semantic_admission_audit.SemanticAdmissionAudit.test_sap_s02_denied_role_and_failed_boundary_leave_semantic_proof`](../tests/thai_pilot_semantic_admission_audit.py) · **FAIL** · 1 non-PASS records. Unresolved compatibility ของ copied AnalysisOrigin. Strict provenance denial ตรง NF-A06. Probe ที่ใช้ exact authorized origin แสดง behavior ที่คาดหลังผ่าน ingress.

**First divergence** Provenance · Snapshot/Analysis binding. **Contract** 022B §7–8 / B-04, B-06, B-16. **Baseline** ก่อนซ่อม SAP-S02 RED เพราะ S ไม่แยกจาก failed B. รอบนี้ origin ไม่รับรอง จึงไม่ออก S. Bound-origin contrast รักษา S และยัง ABSTAIN.

| Exact subtest suffix | Outcome และ assertion | Expected / actual | First relevant Runtime observation | Owner |
| --- | --- | --- | --- | --- |
| method-level | FAIL · [thai_pilot_semantic_admission_audit:104](../tests/thai_pilot_semantic_admission_audit.py#L104) | `AssertionError` · unexpectedly None : Boundary rejection lost the independently valid semantic proof | `AnalysisSources.capture` / B1 ขาด trusted invocation. `issuer=SNAPSHOT_BINDING_MISSING · capture=NO_ORIGIN_BINDING:0/1 · B1=MISSING_RELATION/False:MISSING/NOT_EVALUATED/NOT_EVALUATED/NOT_EVALUATED` | ไม่มีมติเฉพาะ |
