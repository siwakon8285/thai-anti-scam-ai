# TASK-022 · Phase 1 Producer-Backed Fixture Ingress

**OPEN · รอ Independent Review และ Owner Full Suite**

CPython 3.14.8 · Runtime, ทรัพยากรและ Frozen Expected Results คงเดิม

## Root cause และ Change Boundary

| กลุ่ม | จุดแรกที่ล้มก่อนแก้ | สิ่งที่ซ่อมและผล |
| --- | --- | --- |
| S1 A02 | Lattice ของ fixture มี edges ที่ออกให้ TextView อื่น เมื่อ Grammar คืน Reading แล้ว Registration จึงปฏิเสธก่อนหมด budget | ใช้ `ผมไม่ได้เป็นครู` และจัดลำดับ branches ที่ Lattice ของ invocation ออกจริง ให้เส้นทางปฏิเสธบทบาทครูเข้า Registration ก่อน fan-out ของ «ไม่» และ «ได้». ตรวจ identity ทุก edge และ Snapshot ของ diagnostic owner. คง ROLE/ครู/NEGATIVE, `EXACT` limit หลัง 1 attempt, `ABSTAIN/INCOMPLETE`, และไม่มี Grant |
| GC-B01 | Sequence fixture ส่ง Path จาก TextView เดิมไป Analyzer ที่เปิด TextView ใหม่ | ใช้ Grammar ของ invocation จริงกับ foundation profile ที่สัญญา sequence probe ใช้อยู่แล้ว. สลับ lawful Candidate กับ Candidate ที่เปลี่ยนเฉพาะ Relation Evidence ทั้งสองลำดับ. Registration ปฏิเสธ `FOREIGN_RELATION_EVIDENCE` ทั้ง 4 ครั้ง และคง proof ของ lawful sibling. Public-period arm คง Oracle เดิมและยังรายงาน policy mismatch |
| GC-C03 | Clause readings มาจาก Grammar แต่ Path ที่ฉีดกลับเป็นของคนละ invocation | isolated `_sequence` ใช้ clause readings ที่ Grammar สร้างจาก exact Path ของ Analyzer invocation เดียวกัน ก่อน Registration และ B1. Positive ได้สอง proofs และ `ABSTAIN` เหมือน Oracle. Negative CAUSE สลับ endpoints ได้ `INVALID_RELATION_ENDPOINT`. Public CAUSE support คงเดิม |
| Direct Relation และ N06 | `capture()` ได้ Origin ที่สร้างจาก typed records โดยไม่มี Snapshot authority | Direct positive แยกใช้สอง Producer คือ COORDINATION และ licensed PARTIAL DISCOURSE_BOUNDARY. 6 negative arms เริ่มจาก admitted owner แล้วเปลี่ยน Relation. B1 ปฏิเสธตามเหตุผลจริงก่อนอ่าน proof, Publication ถูกปฏิเสธและ Realizer ไม่ทำงาน. N06 ใช้ two-clause producer สำหรับ cross-clause QUALITY, NEG และ Act. Positive Act ย้อนถึง owner เดิม. Three-clause-only arms ยังติดข้อจำกัดของ Producer |
| Equivalent paths และ T10 | Equal-value fixture เดิมใช้ synthetic lexical edges หรือ decoy | Equivalent-path helper ออกสอง Paths ภายใน invocation จริงโดยใช้ TextView และ Snapshot เดียวกัน. Grammar สร้าง Candidate ทั้งคู่โดยไม่มีการสร้าง Reading เพิ่มใน fixture. A/B และ B/A คง distinct owner identity กับ exact Frame/Relation ของตน. Peer ที่ไม่ถูกเลือกโดน `FOREIGN_OWNER`. T10 ใช้ peer ที่ออกจริงและยืนยัน final B1 proof object ที่ส่งเข้า Grant, selected owner, proof paths และ Realizer 1 ครั้ง |

Main source boundaries: [Candidate Registration](../experiments/thai_pilot/__init__.py#L50), [lattice issuer](../experiments/thai_pilot/lexicon.py#L43), [Snapshot and owner binding](../experiments/thai_pilot/source_binding.py#L180), [B1](../experiments/thai_pilot/assessment_binding.py#L546), [Planner and Grant](../experiments/thai_pilot/planner.py#L372), [P0 fixture contract](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#non-frozen-authority-fixtures).

## Before/After และ Regression

| Scope | ก่อนแก้ | หลังแก้ |
| --- | --- | --- |
| Cross-subsystem replay | 27 methods, 50 failures, 4 errors · exit 1 | 27 methods, 45 failures, 0 errors · exit 1 |
| Focused regression methods | 246 PASS, 20 FAIL, 3 ERROR, 6 SKIP | 250 PASS, 19 FAIL, 0 ERROR, 6 SKIP |
| Focused regression subtests | 888 PASS, 47 FAIL, 2 ERROR, 9 SKIP | 896 PASS, 41 FAIL, 0 ERROR, 9 SKIP |
| Shared Partial, HELP Admission/Composition, Snapshot/Graph | | 26/26 methods และ 78/78 subtests · exit 0 |

- `RESOLVED_FAILURE` ใน focused regression **4 methods และ 8 subtests** รวม 1 method-level และ 8 subtest records ที่ปรากฏใน Owner log. `PRE_EXISTING_FAILURE` ใน regression **19 methods และ 41 subtests**. `NEW_REGRESSION` **0** และ `UNCLASSIFIED` **0** ใน exact IDs ที่เทียบได้. Final three-frame method เปลี่ยน `ERROR → FAIL` เพราะแสดง `SNAPSHOT_BINDING_MISSING` ก่อน dereference. Oracle เรื่อง proof ยังแดง.
- Exact focused modules เดียวกับ [Fixture repair baseline](TASK_022_FIXTURE_PROVENANCE_REPAIR.md). ใช้ Python `-B`, in-memory unittest result collector และ audit hook ป้องกัน subprocess, การเขียนไฟล์และการเข้าถึง metadata ของ version control. Development Runner 11 records จาก Owner log ไม่ได้รัน เพราะต้องใช้ Owner source-integrity workflow.
- คำสั่งชุดที่ exit 0: `python3 -B -m unittest tests.test_thai_pilot_r36_s2_shared_partial_ownership tests.test_help_claim_admission tests.test_generalized_help_request_composition tests.test_thai_pilot_snapshot_graph_repair`.
- Focused method-level `RESOLVED_FAILURE` เพิ่มเติมที่ Owner log แสดงเป็น subtest records: `tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_direct_relation_checks_cue_role_position_and_endpoints`, `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_c03_cause_and_reason_frozen_controls`, และ `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_rejects_cross_clause_sources`.

## ข้อจำกัด

- **Ambiguity** · S1 A01/P02, S2 M07, GC-H02 opposite, GC-I02 budget 2 และ distinct-claims arms ของ Final Integrity ยังไม่มี Producer ที่ออกทั้งสอง semantic claims ตาม Oracle เดิม. คงการทดสอบเดิมและสถานะ blocked. Equal-value controls ที่ซ่อมแล้วทดสอบ ownership โดยยังคงข้อกำหนดให้ opposite claims ต่างความหมาย.
- **สาม Frame และพิกัดที่ตรึงไว้** · ยังไม่พบ Producer ที่ออกสาม typed Frames พร้อมสอง relations ตาม Multi-frame/Final/N06 fixtures. Shared PARTIAL เดิมบาง arms ต้องการ unknown `((9, 12),)` ของ bare OOV พร้อม authority ที่ Producer ไม่ออก. ชุด Shared Partial ที่ใช้ licensed THEME บน input จริงยังผ่าน. สอง negative relation controls ที่ต้องมีสาม clauses และ N06 nonadjacent endpoint controls ยังใช้ fixtures เดิม จึงยังไม่พิสูจน์ negative behavior เหล่านั้นกับ admitted three-clause anchor.
- **Direct Planner** · R19/R31 ยังขัดกับ Public Pipeline ที่ต้องส่ง SourceSelection. R19 producer-backed controls ที่ตรวจใน audit พบ phase attachment ambiguity. R31 producer ที่ตรวจได้คง lexical time cue แทนข้อความเวลา generic ตาม Oracle. คง tests และ Expected Results เดิม. T10 proof-to-Grant ผ่าน.
- **Policy** · คง Independent Frame Acknowledgment และ bare-OOV policy เดิม. Owner ต้องตัดสิน profile ของ period oracles และขอบสิทธิ์ของ role-free paragraph.
- **NOT_TESTED** · Owner Full Suite หลัง Phase 1, CI, Human Evaluation, Held-out และ Production behavior บนแพลตฟอร์มอื่น.

## Integrity

เทียบ SHA-256, file modes และ symlink targets ก่อนและหลัง ครอบคลุม 489 entries ก่อนเพิ่มรายงานนี้ ตรวจพบการเปลี่ยนใน tests 6 ไฟล์ ไม่มี symlink ไม่มีไฟล์เดิมถูกลบ ไม่มี Runtime, Resources, Frozen Expected Result files, README หรือ DESIGN ที่เปลี่ยนในรอบนี้

| ไฟล์ | Mode | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- | --- |
| [_pilot_provenance_fixtures.py](../tests/_pilot_provenance_fixtures.py) | `0o100644` | `9bf87fb8b34a2c9d8e04b1ef845207d4708d049fe51cfa214c3e80743af7c1da` | `5050c7c694f1126164142eefa9f11b955a18b3c1f863638a307fd67b02d3725a` |
| [test_thai_pilot_r36_s1.py](../tests/test_thai_pilot_r36_s1.py) | `0o100644` | `22a215e47f42ae7b3b8b21646cefcaa82b1bec21ef5cf9fe4396457c9fe914a6` | `b218099aa4561f6feb0a7c82670bed40a5eb55afb5abad5d40ab7e6d112fd99d` |
| [test_thai_pilot_r36_s2_evidence_repair.py](../tests/test_thai_pilot_r36_s2_evidence_repair.py) | `0o100644` | `e1b67bed29e7d68eec7b28ef78f4a1e4c4f14656887ae877144bf18ba40d7d29` | `0eaf208602af9351439fe66549dc86deae70e49b60f73b616cf12c412b013dc7` |
| [test_thai_pilot_r36_s2_final_integrity.py](../tests/test_thai_pilot_r36_s2_final_integrity.py) | `0o100644` | `b54d6a5fa8c5c57048d596c0ccd5c0b3f081c09927e7eb17e1ee2b0f24bcbdac` | `f718793f702c334bed1b7f08512ca3b7c7059f4241b1f7d67758162c7c2e6fef` |
| [test_thai_pilot_r36_s2_grammar_composition.py](../tests/test_thai_pilot_r36_s2_grammar_composition.py) | `0o100644` | `1a4dc19406ebd13f49c04e4142847531403e3266f77d4681c2249158002d1756` | `2cdba878b5b9f9bc0066fcff8e95e714de6a73bce2c2046284cb50240d03b0ed` |
| [test_thai_pilot_r36_s2_phase1.py](../tests/test_thai_pilot_r36_s2_phase1.py) | `0o100644` | `71b783b065aa9345d9e22bc0bb16e0bdbf42e8aeedbc87e746e91cb252dbc87e` | `b033d0fc5d73fcc5b3520c0a07be5060e41b884d4ab2ccd7786fd46bdfbbf3cb` |

## Exact IDs จาก Owner Full Suite ล่าสุด

รายการที่รันซ้ำแล้วยังแดงเป็น `PRE_EXISTING_FAILURE` และแยกตามสาเหตุด้านล่าง. สถานะ blocked เป็นผล audit โดยคง assertions และ subtest IDs เดิม.

### BLOCKED_DEPENDENCY · source integrity

- `tests.test_development_runner.DevelopmentRunnerTests.test_evidence_mismatch_keeps_primary_and_blocks_published_scores` · `ERROR → NOT_RUN`
- `tests.test_development_runner.DevelopmentRunnerTests.test_exception_snapshot_propagation_does_not_break_later_samples` · `ERROR → NOT_RUN`
- `tests.test_development_runner.DevelopmentReportTests.test_renderers_agree_on_computed_full_set_scores_and_matrix` · `FAIL → NOT_RUN`
- `tests.test_development_runner.DevelopmentReportTests.test_renderers_share_primary_gate_contract_review_and_baseline_values` · `FAIL → NOT_RUN`
- `tests.test_development_runner.DevelopmentRunnerTests.test_mapping_mismatch_detected_before_engine_invocation` · `FAIL → NOT_RUN`
- `tests.test_development_runner.DevelopmentRunnerTests.test_misattributed_but_tracked_source_file_blocks_the_engine` · `FAIL → NOT_RUN`
- `tests.test_development_runner.DevelopmentRunnerTests.test_missing_internal_evidence_does_not_block_matching_public_results` · `FAIL → NOT_RUN`
- `tests.test_development_runner.DevelopmentRunnerTests.test_retired_wording_fails_even_when_primary_and_evidence_agree` · `FAIL → NOT_RUN`
- `tests.test_development_runner.DevelopmentRunnerTests.test_source_changed_after_collection_keeps_primary_metrics` · `FAIL → NOT_RUN`
- `tests.test_development_runner.DevelopmentRunnerTests.test_two_real_engine_passes_receive_identical_unmodified_inputs` · `FAIL → NOT_RUN`
- `tests.test_development_runner.DevelopmentRunnerTests.test_unavailable_evidence_run_remains_distinct_from_a_runtime_exception` · `FAIL → NOT_RUN`

### RESOLVED_FAILURE

- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a02_retains_unconfirmed_local_evidence_after_required_path_limit` · `ERROR → PASS`
- `tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_direct_relation_checks_cue_role_position_and_endpoints (valid='COORDINATION')` · `ERROR → PASS`
- `tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_direct_relation_checks_cue_role_position_and_endpoints (valid='DISCOURSE_BOUNDARY')` · `ERROR → PASS`
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous (reversed=False)` · `FAIL → PASS`
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous (reversed=True)` · `FAIL → PASS`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_b01_boundary_and_grounded_link (route='sequence probe and permutation', text='เขาไม่ดี. ผมเป็นครู')` · `FAIL → PASS`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_b01_boundary_and_grounded_link (route='sequence probe and permutation', text='เขาไม่ดี และผมเป็นครู')` · `FAIL → PASS`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_c03_cause_and_reason_frozen_controls (route='sequence probe', text='เขาดีเพราะผมไม่ดี')` · `FAIL → PASS`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_rejects_cross_clause_sources (fault='Act from another clause')` · `FAIL → PASS`

### BLOCKED_DEPENDENCY · producer

- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_multi_frame_regression_keeps_per_frame_proof_and_abstains` · `ERROR → FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders (id='A01', role=False, reverse=False)` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders (id='A01', role=False, reverse=True)` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders (id='A01', role=True, reverse=False)` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders (id='A01', role=True, reverse=True)` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries (id='P02', case='A01', sink='complete')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries (id='P02', case='A01', sink='short')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries (id='P02', case='A01', sink='flush_error')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_multi_frame_abstention_keeps_admissions_and_analysis_verdict` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous (reversed=False, distinct=True)` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous (reversed=True, distinct=True)` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_visible_endpoint_acts_do_not_replace_required_relation_proof (fault='complete')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h02_equal_meanings_and_distinct_polarities (readings='opposite', first='POSITIVE')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h02_equal_meanings_and_distinct_polarities (readings='opposite', first='NEGATIVE')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_i02_search_budget_and_path_permutation (first='QUALITY', max_paths=2)` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_i02_search_budget_and_path_permutation (first='NEG', max_paths=2)` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='all')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='reordered')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='one untyped')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='foreign equal-value frame')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='one removed')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_shared_independent_focus_keeps_each_owner_and_unknown_fragment (reversed=False)` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_shared_independent_focus_keeps_each_owner_and_unknown_fragment (reversed=True)` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='clause-quality', reverse=False, check='alternatives')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='clause-quality', reverse=False, check='PA')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='clause-quality', reverse=True, check='alternatives')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='clause-quality', reverse=True, check='PA')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='role-quality vs role-predicate', reverse=False, check='alternatives')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='role-quality vs role-predicate', reverse=False, check='PA')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='role-quality vs role-predicate', reverse=True, check='alternatives')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='role-quality vs role-predicate', reverse=True, check='PA')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_accepts_same_clause_control` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_partial_evidence_stays_inside_its_clause (unknown_scope='independent fragment')` · `FAIL → FAIL`

### CONTRACT_MISMATCH

- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='scope', invalid_first=False)` · `FAIL → FAIL`
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='scope', invalid_first=True)` · `FAIL → FAIL`
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='modality', invalid_first=False)` · `FAIL → FAIL`
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='modality', invalid_first=True)` · `FAIL → FAIL`
- `tests.test_thai_pilot_independent_proof.IndependentProofTests.test_ips_f01_native_role_free_paragraphs_are_independent (text='เขาไม่ดี.\n\nซซซ')` · `FAIL → FAIL`
- `tests.test_thai_pilot_independent_proof.IndependentProofTests.test_ips_f01_native_role_free_paragraphs_are_independent (text='ฬฬฬ.\r\n\r\nฉันไม่ดี')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r19.CompositionalEventTests.test_independent_planner_representation (changes={})` · `FAIL → FAIL`
- `tests.test_thai_pilot_r19.CompositionalEventTests.test_independent_planner_representation (changes={'actor': 'THIRD_PARTY', 'time': 'FUTURE'})` · `FAIL → FAIL`
- `tests.test_thai_pilot_r31.FoundationR31Tests.test_planner_alone_uses_typed_frame` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_g01_public_nested_assessment_keeps_scope_under_real_path_reordering (cue='.', route='public')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_g01_public_nested_assessment_keeps_scope_under_real_path_reordering (cue='.', route='reversed lattice traversal')` · `FAIL → FAIL`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_b01_boundary_and_grounded_link (route='public', text='เขาไม่ดี. ผมเป็นครู')` · `FAIL → FAIL`
