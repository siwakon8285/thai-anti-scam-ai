# TASK-022 Fixture Provenance Repair

**OPEN · รอ Owner Full Suite และ Independent Review**

CPython 3.14.8 · เปลี่ยนเฉพาะ Test Fixtures และ Test Helpers พร้อมรายงานผล

## Root cause และขอบเขตที่ซ่อม

| กลุ่ม | จุดแรกที่ diverge และผล | วิธีซ่อมที่ทดสอบแล้ว |
| --- | --- | --- |
| A · Registration / Lexical Path | `build_lattice` ออก Lexeme ให้ TextView และ Snapshot ที่ระบุ `_registered_reading` ส่ง Candidate ไป `issue_candidate` ซึ่งตรวจ edge identity และปฏิเสธ Path ที่คัดลอกหรือออกจากคนละ Source ด้วย `FOREIGN_LEXICAL_PATH` เมื่อไม่มี Reading ที่ผ่าน จะเห็น `EXACT / LEXICAL_PATHS` พร้อม `readings=0` และ `UNSUPPORTED_CONSTRUCTION` ตามมา | GCX-K02 และ N05 ใช้สอง Path ที่ออกแยกกันจริงบน TextView และ Snapshot เดียวกัน แล้วเรียก Grammar และ Registration ปกติใน A/B และ B/A ส่วน FGI-A01 ดัดแปลงเฉพาะ Candidate ฝั่งลบใน `parse` ของ invocation ที่กำลังรัน Fixtures ที่ทดสอบ candidate faults บางชุด replay Path ที่ออกจริงกับ TextView และ Snapshot ต้นทาง ให้ Analyzer เปิด Origin และลงทะเบียนตามปกติ |
| B · Detached Owner Binding | `AnalysisSources.capture` หา authority จาก Origin จริงหรือ issuer ที่ยืนยันได้ หาก Fixture สร้าง Origin แยกให้ View ที่ผูกอยู่แล้ว หรือไม่มี issuer จะไม่มี Snapshot ของ owner เมื่อ B1 ตรวจ `admit_assessment` จึงไม่มี proof และ publication grant ที่ยืนยันได้ | ส่ง exact owner, origin และ snapshot จาก Analysis แล้วตรวจ owner selection ก่อน B1 ใช้ peer จาก Lattice และ Grammar จริงใน equal-value tests ใช้ Analysis คนละ invocation จริงสำหรับ stale controls และใช้ข้อบกพร่องของ Candidate เฉพาะฝั่งลบ |
| C · Planner SourceSelection | `plan` ปฏิเสธการเรียกแบบ source-bound ที่ขาด selection ด้วย `MISSING_SOURCE_SELECTION` ส่วน B1 ที่ไม่ผ่านให้ `ABSTAIN` และ `Plan.basis=()` ตาม guard | ทดสอบ Planner โดยตรงกับ `AnalysisSources.select` จาก Candidate ของ Analyzer ส่ง exact projection owner สำหรับ PARTIAL ตรวจ T10 ว่า symbolic paths เดิม resolve กลับไปยัง proof, clause และ Evidence ต้นทาง |

- Source trace A: [Lattice issuer](../experiments/thai_pilot/lexicon.py#L98) → [Grammar.parse](../experiments/thai_pilot/grammar.py#L1410) → [registration](../experiments/thai_pilot/__init__.py#L50) → [issue_candidate](../experiments/thai_pilot/source_binding.py#L180)
- Source trace B/C: [begin_analysis at Analyzer ingress](../experiments/thai_pilot/__init__.py#L581) → [capture](../experiments/thai_pilot/source_binding.py#L322) → [select](../experiments/thai_pilot/source_binding.py#L380) → [B1](../experiments/thai_pilot/assessment_binding.py#L546) → [Planner handoff](../experiments/thai_pilot/__init__.py#L153) → [Planner guard](../experiments/thai_pilot/planner.py#L669)
- Positive และ negative controls ใช้ผลที่ตรึงไว้ก่อนแก้ Fixtures ตรวจ Shared Partial proof identity, การสลับ A/B และ B/A, `FOREIGN_OWNER`, `STALE_ANALYSIS`, `STALE_TURN`, `FOREIGN_SESSION`, `FOREIGN_ACT`, foreign Frame/Evidence, detached Snapshot, และ equal-key/equal-value replay ชุด Shared Partial ยังตรวจช่อง Publication และว่า Realizer ไม่ถูกเรียกเมื่อปฏิเสธ หลักฐาน Lexical จากคนละ Snapshot หรือ View ถูกปฏิเสธที่ issuer gate ในเส้นทางนี้ ส่วน detached Origin ให้ `SNAPSHOT_BINDING_MISSING`
- `เขาไม่ดี. ผมอ่านปุ้มมา` ยังได้ `PARTIAL`, unknown `((10, 22),)` และ `ACKNOWLEDGE_SCOPED` Bare-OOV สัญญาเดิมยังได้ `UNSUPPORTED` โดยไม่มี Candidate, proof หรือ publication grant

## การรันและผลเทียบ Baseline

| สโคป | RED ก่อนแก้ · PASS / FAIL / ERROR / SKIP | หลังแก้ · PASS / FAIL / ERROR / SKIP | Exit ก่อน → หลัง |
| --- | --- | --- | --- |
| Focused regression methods | 217 / 48 / 4 / 6 | 246 / 20 / 3 / 6 | 1 → 1 |
| Focused regression subtests | 826 / 99 / 4 / 9 | 888 / 47 / 2 / 9 | 1 → 1 |
| Shared Partial หลังแก้ | | 9/9 methods, 16/16 subtests | 0 |
| HELP Claim Admission + Generalized Help หลังแก้ | | 12/12 methods, 46/46 subtests | 0 |
| Snapshot/Graph repair ภายใน focused regression หลังแก้ | | 5/5 methods, 16/16 subtests | module ทุก method ผ่าน |

- คำสั่งชุด Shared Partial และ HELP: `python3 -B -m unittest -v tests.test_thai_pilot_r36_s2_shared_partial_ownership tests.test_help_claim_admission tests.test_generalized_help_request_composition` exit 0
- Focused regression ใช้ `python3 -B -` กับ in-memory `unittest.TestResult` ซึ่งเก็บ method IDs และ subtest IDs ใช้ modules ที่มี red ใน Owner rerun ยกเว้น Development Runner และรวม Shared Partial, HELP สอง modules, Normative Exact Wire และ Snapshot/Graph repair ใช้ audit hook ป้องกัน subprocess, การเขียนไฟล์และการเข้าถึง metadata ของ version control รัน module set เดียวกันทั้งก่อนและหลัง
- `RESOLVED_FAILURE` **29 methods และ 54 subtests** จาก RED ที่รันซ้ำเป็น PASS มี 8 subtests ได้รันต่อหลัง assertion ก่อนหน้าผ่าน `NEW_REGRESSION` **0 ภายใน focused scope ที่เทียบได้** `BASELINE_RED` **23 methods และ 49 subtests** นับ parent method และ subtest แยกกัน
- Owner logs ก่อนการซ่อม Fixtures ในรอบนี้มี 929 methods, 132 failures, 8 errors, 12 skips และ rerun มี 931 methods, 126 failures, 8 errors, 12 skips ตามลำดับ เทียบ exact ID พบ 6 Shared Partial records หายจากรายการแดงและ 0 red IDs เพิ่มใน Owner rerun เท่านั้น เทียบ rerun กับ local after พบ PASS ตาม exact red records 15 method-level records และ 54 subtest records รายการ Development Runner 11 รายการเป็น `BLOCKED_DEPENDENCY` ในการตรวจครั้งนี้ จึงไม่มีผล Owner Full Suite หลัง patch
- SHA-256 Owner logs: `TASK-022-owner-full-suite.log` `833bc563b69c329a8b8cc2d9970662424a4cc85b4277b7975f5d421805649359` และ `TASK-022-owner-full-suite-rerun.log` `82156bec3efbd17082b374c8a3c3b4a0a458b036fa4736d3ff943e5929892c17`

## ข้อจำกัดและงานถัดไป

1. FGI-A01 แบบคั่นด้วยจุดซ่อม ingress แล้ว แต่ Negative Controls 4 subtests ยังพบ `ACKNOWLEDGE_INDEPENDENT` เมื่อ Expected Result เป็น `ABSTAIN` ส่วนแบบ `และ` ทั้งสี่ subtests ผ่าน ให้ Owner ตัดสิน policy ก่อนแก้ Expected Results หรือ Runtime
2. Multi-frame ขนาดสองได้ proof-owner ครบตาม Oracle ส่วนขนาดสามและ legacy relation fixtures ที่ต้องการสอง relation พร้อมสาม assessed frames ยังแดง การลองรูปเดิมและรูปใกล้เคียงผ่าน native Analyzer ให้ `UNSUPPORTED` แม้ลองเปิด `compose_connectives` แล้ว ยังไม่พบ producer-backed fixture ที่ให้ semantics ครบชุด ควรยืนยัน contract และหา positive input ที่ออกจริงก่อนเปลี่ยน test fixture ที่เหลือ
3. บาง ambiguity / lexical-boundary cases เดิมสร้าง lexical alternatives ที่ไม่มี issuer จึงยังแดง เช่น S1 A01/A02, S2 M07, GC-H02 opposite polarity และ GC-I02 ต้องหาหลักฐานสำหรับแต่ละทางเลือกจาก Producer จริงก่อนย้าย Fixture รวมถึงความต่าง POSITIVE/NEGATIVE ที่ต้องคงไว้
4. Planner R19 และ R31 ยังต้องหาหลักฐาน Producer ที่รักษาข้อความเวลาแบบ generic ตาม Oracle รูปเวลาที่ทดสอบจริงออก cue เฉพาะหรือการอ่านคลุมเครือ ส่วน positive Bare-OOV legacy ที่คาด PARTIAL พร้อมพิกัดเดิมยังต้องรอ Owner แยกสัญญาตามที่กำหนด
5. Development Runner ข้าม source-integrity gate ใน Owner rerun ไม่สำเร็จ พบ `Runtime source file list differs from HEAD` ตาม log จึงยังไม่พิสูจน์การเรียก engine, mapping หรือ metrics ของ Runner หลังแก้
6. `NOT_TESTED` Owner Full Suite หลัง patch, CI, แพลตฟอร์มอื่น, Owner Human Evaluation, Held-out และการขยายความสามารถภาษาไทย README, DESIGN และ diagram ตรงกับเส้นทาง Runtime เดิม จึงคงเอกสารสถาปัตยกรรมเดิม

## Changed files และ Integrity

เทียบ binary SHA-256, file mode และ symlink target จาก inventory ก่อนและหลังที่ตัด metadata ของ version control, virtualenv และ bytecode caches ออก ขอบเขตที่ตรวจมี 487 entries ก่อนแก้ พบเดิม 470 entries ตรงกัน แก้ tests 17 ไฟล์ เพิ่ม helper หนึ่งไฟล์ และเพิ่มรายงานนี้หนึ่งไฟล์ Runtime, Resources, และ Frozen Expected Result files ตรงกันทั้งหมด ไม่พบ symlink ใน inventory รายงานนี้แสดง hash ของไฟล์โค้ดที่เปลี่ยนและไม่รวม hash ของตัวรายงานเอง

| ไฟล์ | Mode | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- | --- |
| [_pilot_provenance_fixtures.py](../tests/_pilot_provenance_fixtures.py) | `0o100644` | เพิ่มไฟล์ | `9bf87fb8b34a2c9d8e04b1ef845207d4708d049fe51cfa214c3e80743af7c1da` |
| [test_thai_pilot_foundation_integrity.py](../tests/test_thai_pilot_foundation_integrity.py) | `0o100644` | `bf93f80432a2829f81285645e3ad074eea193e6e6bb1516fd622af2731d78243` | `673b287c7fa4eadd3e1bd66b53adeffa9a8a96288c924465eca6f8fad4090b6f` |
| [test_thai_pilot_r17.py](../tests/test_thai_pilot_r17.py) | `0o100644` | `9a822077f7369d9d7a468a26217d7c071f401be4a64252e3fef7fbae8a552c6f` | `81c42d7d376d426078347bbe27cececb983ec52fefd3061456336020ec30e496` |
| [test_thai_pilot_r21.py](../tests/test_thai_pilot_r21.py) | `0o100644` | `8efb7ef2757b3c08e43d865f13573da04f892abb9016e61b952920e236b44536` | `50747a9499522db7272e756b3046dd97507a0c81c7282773d1bee9d3d5e0c047` |
| [test_thai_pilot_r23.py](../tests/test_thai_pilot_r23.py) | `0o100644` | `df94b94532ff73bbece0cd0426c5da4937a48e916e655a989cc05c27f67ed197` | `a2009f1f067b8a5c4baadb54dfe83fee79d3cd0431f6d4b54f45cc7cc37f3e8d` |
| [test_thai_pilot_r24.py](../tests/test_thai_pilot_r24.py) | `0o100644` | `d31439dbbf59498d76f3a06f81c63bc6231bb1cf34b520a21972e9791b0cd7c8` | `7e8d2946b9a961d662a1a3e23c7039727b3ac60073d561210fc37bcf6f673a44` |
| [test_thai_pilot_r25.py](../tests/test_thai_pilot_r25.py) | `0o100644` | `791b135658c467e0b0fd89f6e16afba5699ef9120bfe2a13e28768eca9f677db` | `3559e859bc49b20982ff8ce3f72ced08e3b8e2eb259a8c432d60153cc76a3d84` |
| [test_thai_pilot_r26.py](../tests/test_thai_pilot_r26.py) | `0o100644` | `a48d9e5db42666321342ded33d588efb305e8607da976cf4c2ea175602181d13` | `fceac551f74bfb44b175d353948a8b9f4bcfabd23f954d14ea59713d3da7f8bd` |
| [test_thai_pilot_r27.py](../tests/test_thai_pilot_r27.py) | `0o100644` | `94229a643ea91361372e363723c990aadb1983a91053c533c53f70f4534b780d` | `d93134e32ea4ea2bfa2e156843e8b17d2a9f02e769f1ccdd7325a245d2d04e6b` |
| [test_thai_pilot_r29.py](../tests/test_thai_pilot_r29.py) | `0o100644` | `34b74585c291492357ed1ee186aab474baad47e8cfc53d4fd8df59c9507773f5` | `e7259fb256b31105386ca7d8c6890a29d7ef12c8e74a5716b61383f8ed0661ce` |
| [test_thai_pilot_r30_integration.py](../tests/test_thai_pilot_r30_integration.py) | `0o100644` | `0cd63455e003d45ea1014231d88ddb3021b897c199541df387e3114141b93494` | `4544bb1ac62b6b3ff916b6cbe05569e742a0d1444aff0259aaaaec229d514eb0` |
| [test_thai_pilot_r32.py](../tests/test_thai_pilot_r32.py) | `0o100644` | `8d26ab891a17995ce4feba237032ff76ef302f3a93fdb221a5502a8b5b7ff8c5` | `b5639b58ec0d0edeb115b057deefb1054ab9f6a40332d65418959b6824ea658a` |
| [test_thai_pilot_r36_s2_cache_nested.py](../tests/test_thai_pilot_r36_s2_cache_nested.py) | `0o100644` | `b92ff6f4a68815a3e8e3ee79fc1fb02f0f6dc563d4a478521fa2de90efe84335` | `db79f55570e89ca90ace04ee2743b3047b04a5faa82ef3f62e3da77eb8975628` |
| [test_thai_pilot_r36_s2_evidence_repair.py](../tests/test_thai_pilot_r36_s2_evidence_repair.py) | `0o100644` | `4d9307946275a5a90aa452fdb91c31174a71ccedfa82abc1da0a90e191acbf2e` | `e1b67bed29e7d68eec7b28ef78f4a1e4c4f14656887ae877144bf18ba40d7d29` |
| [test_thai_pilot_r36_s2_final_integrity.py](../tests/test_thai_pilot_r36_s2_final_integrity.py) | `0o100644` | `302e8034df952cd640bb17598531237dcc15ae02b1012411997f0818c4c7173d` | `b54d6a5fa8c5c57048d596c0ccd5c0b3f081c09927e7eb17e1ee2b0f24bcbdac` |
| [test_thai_pilot_r36_s2_grammar_composition.py](../tests/test_thai_pilot_r36_s2_grammar_composition.py) | `0o100644` | `d800ec8c3fa9671dcfc5dd2260e19da21400fac2c956b79970fde16126b50cbd` | `1a4dc19406ebd13f49c04e4142847531403e3266f77d4681c2249158002d1756` |
| [test_thai_pilot_r36_s2_partial_multiframe.py](../tests/test_thai_pilot_r36_s2_partial_multiframe.py) | `0o100644` | `94160ca4074d12405357af0d158d487962225fdc6c3616d4461b0ff3aebdd245` | `f4102fbcae7ea2ad41afcc82250c0a68dff8b05ad1c1a457878d37bf3e412ea5` |
| [test_thai_pilot_r36_s2_phase1.py](../tests/test_thai_pilot_r36_s2_phase1.py) | `0o100644` | `cfa9442d7b1ce74fcef3b41260c555bcc770cec6c910124bfb1304a599e22863` | `71b783b065aa9345d9e22bc0bb16e0bdbf42e8aeedbc87e746e91cb252dbc87e` |

## Exact IDs

### RESOLVED_FAILURE · Methods

- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_c01_lost_unknown_content_cannot_win_arbitration` · FAIL → PASS
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_o01_foreign_nested_nominal_evidence_cannot_coalesce` · FAIL → PASS
- `tests.test_thai_pilot_r17.R17Tests.test_independent_advice_planning_with_and_without_answer` · FAIL → PASS
- `tests.test_thai_pilot_r17.R17Tests.test_independent_event_realization` · FAIL → PASS
- `tests.test_thai_pilot_r21.PragmaticsTests.test_planner_independent_of_input_register` · FAIL → PASS
- `tests.test_thai_pilot_r23.SemanticCompositionR23.test_independent_planner_and_publication_guards` · FAIL → PASS
- `tests.test_thai_pilot_r24.CompositionR24Tests.test_independent_planner_uses_frames_not_input_words` · FAIL → PASS
- `tests.test_thai_pilot_r25.PhraseR25Tests.test_independent_planner_and_published_memory_authority` · FAIL → PASS
- `tests.test_thai_pilot_r26.RecursiveR26Tests.test_independent_phrase_tree_realization` · FAIL → PASS
- `tests.test_thai_pilot_r27.SufficiencyR27Tests.test_independent_projection_and_disagreement` · FAIL → PASS
- `tests.test_thai_pilot_r29.FoundationR29Tests.test_response_preserves_modifiers_when_actor_is_omitted` · FAIL → PASS
- `tests.test_thai_pilot_r30_integration.FoundationIntegrationR30Tests.test_planner_consumes_frame_instead_of_reclassifying_surface` · FAIL → PASS
- `tests.test_thai_pilot_r32.EvidenceR32Tests.test_planner_does_not_recover_frame_from_surface` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_k02_equivalent_candidate_intake_preserves_path_provenance` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_independent_boundary_is_retained_with_the_owning_clause` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_shared_partial_retains_each_proof_after_permutation` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_candidate_with_foreign_or_incomplete_boundary_cannot_hide_valid_reading` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_mutable_nested_evidence_is_rejected_on_first_and_repeated_admission` · ERROR → PASS
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_c02_independent_relation_requires_owned_boundary` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_g02_unknown_cannot_overlap_assertions_or_be_dependency` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h03_stale_foreign_or_missing_owner_cannot_realize` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_single_frame_requires_original_typed_assessment_and_realizes_only_that_frame` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_partial_projection_requires_unknown_and_cannot_fall_through` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_registered_partial_boundary_is_required_even_for_a_direct_proposal` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n05_accepts_matching_owner_control` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n05_equal_candidates_are_bound_before_semantic_coalescing` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n05_rejects_stale_owner` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_t10_preserves_owned_pq_and_frozen_basis` · FAIL → PASS

### RESOLVED_FAILURE · Subtests

- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='ฉันเป็นนักศึกษา และ คุณไม่ดีนะ', field='scope', invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='ฉันเป็นนักศึกษา และ คุณไม่ดีนะ', field='scope', invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='ฉันเป็นนักศึกษา และ คุณไม่ดีนะ', field='modality', invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='ฉันเป็นนักศึกษา และ คุณไม่ดีนะ', field='modality', invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_c01_lost_unknown_content_cannot_win_arbitration (unknown=((0, 1),), invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_c01_lost_unknown_content_cannot_win_arbitration (unknown=((0, 1),), invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_c01_lost_unknown_content_cannot_win_arbitration (unknown=((0, 6), (10, 13)), invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_c01_lost_unknown_content_cannot_win_arbitration (unknown=((0, 6), (10, 13)), invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_o01_foreign_nested_nominal_evidence_cannot_coalesce (fault='nominal constituent', invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_o01_foreign_nested_nominal_evidence_cannot_coalesce (fault='nominal constituent', invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_r17.R17Tests.test_independent_event_realization (raw='เมื่อวานเขาไม่ได้ไปสอบ')` · FAIL → PASS
- `tests.test_thai_pilot_r17.R17Tests.test_independent_event_realization (raw='วันนี้ผมกำลังไปทำงาน')` · FAIL → PASS
- `tests.test_thai_pilot_r17.R17Tests.test_independent_event_realization (raw='ฉันไม่อยากไปเรียน')` · FAIL → PASS
- `tests.test_thai_pilot_r17.R17Tests.test_independent_event_realization (raw='ฉันอยากไม่ไปเรียน')` · FAIL → PASS
- `tests.test_thai_pilot_r17.R17Tests.test_independent_event_realization (raw='พรุ่งนี้เขาจะไม่ไปเรียน')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_k02_equivalent_candidate_intake_preserves_path_provenance (order='A/B')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_k02_equivalent_candidate_intake_preserves_path_provenance (order='B/A')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_shared_partial_retains_each_proof_after_permutation (reverse=False)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_shared_partial_retains_each_proof_after_permutation (reverse=True)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_candidate_with_foreign_or_incomplete_boundary_cannot_hide_valid_reading (fault='foreign cue', invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_candidate_with_foreign_or_incomplete_boundary_cannot_hide_valid_reading (fault='foreign cue', invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_candidate_with_foreign_or_incomplete_boundary_cannot_hide_valid_reading (fault='missing boundary', invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_candidate_with_foreign_or_incomplete_boundary_cannot_hide_valid_reading (fault='missing boundary', invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_mutable_nested_evidence_is_rejected_on_first_and_repeated_admission (immutable=True, repeated=False)` · ERROR → PASS
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_mutable_nested_evidence_is_rejected_on_first_and_repeated_admission (immutable=True, repeated=True)` · ERROR → PASS
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_c02_independent_relation_requires_owned_boundary (fault='none')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h02_equal_meanings_and_distinct_polarities (readings='equivalent')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h03_stale_foreign_or_missing_owner_cannot_realize (reason='ACCEPTED')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='Act span absent', invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='Act span absent', invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='Act span wrong type', invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='Act span wrong type', invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='Act span out of bounds', invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='Act span out of bounds', invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='Relation endpoint wrong type', invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='Relation endpoint wrong type', invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='Relation endpoint out of bounds', invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='Relation endpoint out of bounds', invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='unknown span wrong shape', invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='unknown span wrong shape', invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='nested evidence wrong type', invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='nested evidence wrong type', invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='RAW span out of bounds', invalid_first=True)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.CandidateStructureTests.test_bad_candidate_shape_is_discarded_before_focus_in_both_orders (fault='RAW span out of bounds', invalid_first=False)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=2, fault='all')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=2, fault='reordered')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=2, fault='one untyped')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=2, fault='foreign equal-value frame')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=2, fault='one removed')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_single_frame_requires_original_typed_assessment_and_realizes_only_that_frame (expected='ACKNOWLEDGE_SCOPED', projected=1)` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_partial_projection_requires_unknown_and_cannot_fall_through (fault='intact')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_registered_partial_boundary_is_required_even_for_a_direct_proposal (fault='intact')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_t10_preserves_owned_pq_and_frozen_basis (check='PQ')` · FAIL → PASS
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_t10_preserves_owned_pq_and_frozen_basis (check='frozen symbolic paths')` · FAIL → PASS

### BASELINE_RED · Methods

- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination` · FAIL
- `tests.test_thai_pilot_independent_proof.IndependentProofTests.test_ips_f01_native_role_free_paragraphs_are_independent` · FAIL
- `tests.test_thai_pilot_r19.CompositionalEventTests.test_independent_planner_representation` · FAIL
- `tests.test_thai_pilot_r31.FoundationR31Tests.test_planner_alone_uses_typed_frame` · FAIL
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders` · FAIL
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a02_retains_unconfirmed_local_evidence_after_required_path_limit` · ERROR
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries` · FAIL
- `tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_g01_public_nested_assessment_keeps_scope_under_real_path_reordering` · FAIL
- `tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_direct_relation_checks_cue_role_position_and_endpoints` · ERROR
- `tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_multi_frame_abstention_keeps_admissions_and_analysis_verdict` · FAIL
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous` · FAIL
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_multi_frame_regression_keeps_per_frame_proof_and_abstains` · ERROR
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_visible_endpoint_acts_do_not_replace_required_relation_proof` · FAIL
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_b01_boundary_and_grounded_link` · FAIL
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_c03_cause_and_reason_frozen_controls` · FAIL
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h02_equal_meanings_and_distinct_polarities` · FAIL
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_i02_search_budget_and_path_permutation` · FAIL
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened` · FAIL
- `tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_shared_independent_focus_keeps_each_owner_and_unknown_fragment` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_accepts_same_clause_control` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_partial_evidence_stays_inside_its_clause` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_rejects_cross_clause_sources` · FAIL

### BASELINE_RED · Subtests

- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='scope', invalid_first=False)` · FAIL
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='scope', invalid_first=True)` · FAIL
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='modality', invalid_first=False)` · FAIL
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='modality', invalid_first=True)` · FAIL
- `tests.test_thai_pilot_independent_proof.IndependentProofTests.test_ips_f01_native_role_free_paragraphs_are_independent (text='เขาไม่ดี.\n\nซซซ')` · FAIL
- `tests.test_thai_pilot_independent_proof.IndependentProofTests.test_ips_f01_native_role_free_paragraphs_are_independent (text='ฬฬฬ.\r\n\r\nฉันไม่ดี')` · FAIL
- `tests.test_thai_pilot_r19.CompositionalEventTests.test_independent_planner_representation (changes={})` · FAIL
- `tests.test_thai_pilot_r19.CompositionalEventTests.test_independent_planner_representation (changes={'actor': 'THIRD_PARTY', 'time': 'FUTURE'})` · FAIL
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders (id='A01', role=False, reverse=False)` · FAIL
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders (id='A01', role=False, reverse=True)` · FAIL
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders (id='A01', role=True, reverse=False)` · FAIL
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders (id='A01', role=True, reverse=True)` · FAIL
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries (id='P02', case='A01', sink='complete')` · FAIL
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries (id='P02', case='A01', sink='short')` · FAIL
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries (id='P02', case='A01', sink='flush_error')` · FAIL
- `tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_g01_public_nested_assessment_keeps_scope_under_real_path_reordering (cue='.', route='public')` · FAIL
- `tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_g01_public_nested_assessment_keeps_scope_under_real_path_reordering (cue='.', route='reversed lattice traversal')` · FAIL
- `tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_direct_relation_checks_cue_role_position_and_endpoints (valid='COORDINATION')` · ERROR
- `tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_direct_relation_checks_cue_role_position_and_endpoints (valid='DISCOURSE_BOUNDARY')` · ERROR
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous (reversed=False)` · FAIL
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous (reversed=True)` · FAIL
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous (reversed=False, distinct=True)` · FAIL
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous (reversed=True, distinct=True)` · FAIL
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_visible_endpoint_acts_do_not_replace_required_relation_proof (fault='complete')` · FAIL
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_b01_boundary_and_grounded_link (route='public', text='เขาไม่ดี. ผมเป็นครู')` · FAIL
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_b01_boundary_and_grounded_link (route='sequence probe and permutation', text='เขาไม่ดี. ผมเป็นครู')` · FAIL
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_b01_boundary_and_grounded_link (route='sequence probe and permutation', text='เขาไม่ดี และผมเป็นครู')` · FAIL
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_c03_cause_and_reason_frozen_controls (route='sequence probe', text='เขาดีเพราะผมไม่ดี')` · FAIL
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h02_equal_meanings_and_distinct_polarities (readings='opposite', first='POSITIVE')` · FAIL
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h02_equal_meanings_and_distinct_polarities (readings='opposite', first='NEGATIVE')` · FAIL
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_i02_search_budget_and_path_permutation (first='QUALITY', max_paths=2)` · FAIL
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_i02_search_budget_and_path_permutation (first='NEG', max_paths=2)` · FAIL
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='all')` · FAIL
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='reordered')` · FAIL
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='one untyped')` · FAIL
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='foreign equal-value frame')` · FAIL
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='one removed')` · FAIL
- `tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_shared_independent_focus_keeps_each_owner_and_unknown_fragment (reversed=False)` · FAIL
- `tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_shared_independent_focus_keeps_each_owner_and_unknown_fragment (reversed=True)` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='clause-quality', reverse=False, check='alternatives')` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='clause-quality', reverse=False, check='PA')` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='clause-quality', reverse=True, check='alternatives')` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='clause-quality', reverse=True, check='PA')` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='role-quality vs role-predicate', reverse=False, check='alternatives')` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='role-quality vs role-predicate', reverse=False, check='PA')` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='role-quality vs role-predicate', reverse=True, check='alternatives')` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='role-quality vs role-predicate', reverse=True, check='PA')` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_partial_evidence_stays_inside_its_clause (unknown_scope='independent fragment')` · FAIL
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_rejects_cross_clause_sources (fault='Act from another clause')` · FAIL

### SKIP · Focused Methods และ Subtests

- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b01_historical_reference_isolation` · SKIP
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority` · SKIP
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b18_frozen_coordinate_witness_and_normative_f02_denial` · SKIP
- `tests.test_thai_pilot_r36_s1.SerializationMatrix.test_s01_legacy_json_to_typed_frame` · SKIP
- `tests.test_thai_pilot_r36_s1.SerializationMatrix.test_s02_typed_assessment_preserves_scope_and_optional_nulls` · SKIP
- `tests.test_thai_pilot_r36_s1.SerializationMatrix.test_s03_invalid_schema_scope_and_evidence_ownership_are_rejected` · SKIP
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b01_historical_reference_isolation (arm='authenticated historical execution')` · SKIP
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='proposed codec round trip')` · SKIP
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='invalid UTF-8')` · SKIP
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='unknown schema')` · SKIP
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='duplicate key')` · SKIP
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='unknown state')` · SKIP
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='accepted without witness')` · SKIP
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='exported authority')` · SKIP
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b18_frozen_coordinate_witness_and_normative_f02_denial (arm='historical reference lane')` · SKIP

### BLOCKED_DEPENDENCY · จาก Owner log เท่านั้น

- `tests.test_development_runner.DevelopmentRunnerTests.test_evidence_mismatch_keeps_primary_and_blocks_published_scores` · Owner ERROR → ไม่รันใน local focused suite
- `tests.test_development_runner.DevelopmentRunnerTests.test_exception_snapshot_propagation_does_not_break_later_samples` · Owner ERROR → ไม่รันใน local focused suite
- `tests.test_development_runner.DevelopmentReportTests.test_renderers_agree_on_computed_full_set_scores_and_matrix` · Owner FAIL → ไม่รันใน local focused suite
- `tests.test_development_runner.DevelopmentReportTests.test_renderers_share_primary_gate_contract_review_and_baseline_values` · Owner FAIL → ไม่รันใน local focused suite
- `tests.test_development_runner.DevelopmentRunnerTests.test_mapping_mismatch_detected_before_engine_invocation` · Owner FAIL → ไม่รันใน local focused suite
- `tests.test_development_runner.DevelopmentRunnerTests.test_misattributed_but_tracked_source_file_blocks_the_engine` · Owner FAIL → ไม่รันใน local focused suite
- `tests.test_development_runner.DevelopmentRunnerTests.test_missing_internal_evidence_does_not_block_matching_public_results` · Owner FAIL → ไม่รันใน local focused suite
- `tests.test_development_runner.DevelopmentRunnerTests.test_retired_wording_fails_even_when_primary_and_evidence_agree` · Owner FAIL → ไม่รันใน local focused suite
- `tests.test_development_runner.DevelopmentRunnerTests.test_source_changed_after_collection_keeps_primary_metrics` · Owner FAIL → ไม่รันใน local focused suite
- `tests.test_development_runner.DevelopmentRunnerTests.test_two_real_engine_passes_receive_identical_unmodified_inputs` · Owner FAIL → ไม่รันใน local focused suite
- `tests.test_development_runner.DevelopmentRunnerTests.test_unavailable_evidence_run_remains_distinct_from_a_runtime_exception` · Owner FAIL → ไม่รันใน local focused suite

### Owner log ก่อนและหลังการซ่อม Shared Partial รอบก่อน

- `tests.test_thai_pilot_r36_s2_shared_partial_ownership.SharedPartialProjectionTests.test_a_fixed_projection_survives_selected_order_change (indices=(0, 1))` · FAIL → ไม่ปรากฏในรายการ FAIL/ERROR ของ Owner rerun
- `tests.test_thai_pilot_r36_s2_shared_partial_ownership.SharedPartialProjectionTests.test_a_fixed_projection_survives_selected_order_change (indices=(1, 0))` · FAIL → ไม่ปรากฏในรายการ FAIL/ERROR ของ Owner rerun
- `tests.test_thai_pilot_r36_s2_shared_partial_ownership.SharedPartialProjectionTests.test_c_stale_or_foreign_binding_at_admission` · FAIL → ไม่ปรากฏในรายการ FAIL/ERROR ของ Owner rerun
- `tests.test_thai_pilot_r36_s2_shared_partial_ownership.SharedPartialProjectionTests.test_d_arbitration_binds_the_projection_when_records_share_a_frame` · FAIL → ไม่ปรากฏในรายการ FAIL/ERROR ของ Owner rerun
- `tests.test_thai_pilot_r36_s2_shared_partial_ownership.SharedPartialProjectionTests.test_d_equal_keys_and_values_cannot_redirect_the_proof (indices=(0, 1))` · FAIL → ไม่ปรากฏในรายการ FAIL/ERROR ของ Owner rerun
- `tests.test_thai_pilot_r36_s2_shared_partial_ownership.SharedPartialProjectionTests.test_d_equal_keys_and_values_cannot_redirect_the_proof (indices=(1, 0))` · FAIL → ไม่ปรากฏในรายการ FAIL/ERROR ของ Owner rerun
