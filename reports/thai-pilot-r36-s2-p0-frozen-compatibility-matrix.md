# TASK-022 · Frozen S2 Call-site Inventory และ P0 Compatibility Matrix

ตรวจ Frozen S2 **13 ไฟล์** ได้แก่เอกสารสัญญา 4 และ executable modules 9. ตารางลงหนึ่งแถวต่อ test method (**91 แถว**) และแยกความคาดหมายของแขนที่ตัดสินผลไว้ในหมายเหตุ. การนับ 91 methods ใน checkout กับ 91 case IDs ของ S2 Test Matrix เป็นคนละหน่วย. **402 subtests** จาก executable methods ใช้เป็นหลักฐานผล replay ปัจจุบัน. [Audit findings](thai-pilot-r36-s2-p0-frozen-compatibility-audit.md)

## Frozen contracts ที่กำกับ executable tests

| Frozen file | จุดที่ต้องรักษาเมื่อใช้ P0 Gate |
| --- | --- |
| [S2 Contract](../docs/thai-pilot-r36-s2-contract.md) | Candidate Owner ก่อน Arbitration, typed basis, Analysis Verdict แยกจาก Plan Validation, independent/shared partial เดิม และ legacy routes. Scope ของ Output Integrity อยู่แยก |
| [S2 Test Matrix](../docs/thai-pilot-r36-s2-test-matrix.md) | S2-N05/N06 ตรวจ owner/clause identity. regression guards รักษา PARTIAL, unknown, search verdict และ independent/shared focus. Case IDs ครอบข้อกำหนดเกิน suite ที่รัน |
| [Grammar Composition Contract](../docs/thai-pilot-r36-s2-grammar-composition-contract.md) | Parent policy, typed independent pair, retrospective license, cue และ endpoints. Legacy reverse envelope และ complete/quoted/question routes คงสัญญาเดิม |
| [Grammar Composition Test Matrix](../docs/thai-pilot-r36-s2-grammar-composition-test-matrix.md) | GC-C01/C02, G02, H01/H03, J01–J03 แยก public, isolated grammar, controlled owner กับ publication. กรณี positive proof และ negative reason ต่างมีผลต่อการตรวจรับ |

## วิธีอ่าน

ผลในตารางเป็นการเทียบ **ข้อผูกพัน** ของ proposed P0 กับ test input และ oracle ที่อ่านจริง พร้อม profile การเรียกใน Runtime ปัจจุบัน. ยังไม่มีผลรัน Runtime ที่เพิ่ม gate. สำหรับ method ที่มีหลายแขนใช้ผลของแขนที่จำเป็นต่อ oracle นั้น โดยเฉพาะ positive control ที่ต้องผ่านก่อนจะตรวจ mutant ได้. `S` ในช่อง P/A หมายถึงหลักฐานทางภาษาที่ตรวจพบใน path ใต้ขอบที่ระบุ. Snapshot/Invocation ที่ต้องให้สิทธิ์กับหลักฐานนั้นแยกใน K. ช่อง O/U/R อาจแสดง validation ของ S2 ที่ยังใช้แม้ fragment gate อยู่นอก scope.

| ค่า | ความหมาย |
| --- | --- |
| **S · SATISFIED** | พบหลักฐานตาม dimension ที่ระบุ หรือยืนยันว่า guard เดิมปฏิเสธ mutation ที่ oracle ต้องการในแขนที่อธิบาย |
| **N · NOT_APPLICABLE** | dimension ไม่เป็นเงื่อนไขของ route/ข้อยืนยันใน method นั้น |
| **M · MISSING_EVIDENCE** | record หรือ trace ปัจจุบันยังไม่มีหลักฐานที่ gate ต้องใช้. Positive ที่เกี่ยวข้องจะต้องตรวจใหม่ก่อนอ้าง compatibility |
| **C · CONTRACT_CONFLICT** | Frozen oracle ต้องให้ผ่านหรือ realize ในแขนที่ P0 ต้องปฏิเสธจาก source และ record ที่ตรึง |
| **T · NOT_TESTED** | dimension เกี่ยวข้องหรือถูกใช้ทางอ้อม แต่ oracle/probe ของ method ยังไม่ยืนยันข้อผูกพันนั้น |

| P | A | O | K | Cvr | U | R |
| --- | --- | --- | --- | --- | --- | --- |
| Predicate Authority | Argument Evidence | Candidate Ownership | Knowledge Snapshot Identity | Source Coverage | RAW/NFC Provenance | Relation Evidence |

**ชนิดหลักฐาน** `PUB` Public lexical evidence, `INJ` Real lexical injected evidence, `SYN` Synthetic typed fixture, `LEG` Legacy partial/legacy branch ที่แยกในหมายเหตุ, `TIA` Typed independent assessment, `COORD` Coordinate-only assertion ภายใน mixed method. `COORD` ไม่ได้ทำให้ S2-N06 ทั้ง method เป็น coordinate-only. Oracle พิกัดล้วน NF-F01 อยู่ใน non-Frozen Delta.

**Call sites ที่ profile จับได้** `Pub` public/internal analyze entry, `G` parse, `Seq` relation composition, `F` argument fragment/role licensing, `Reg` registration, `Key` semantic key (อาจเรียกจากเทสต์โดยตรง), `Grp` actual grouping ก่อน rank, `Acq` legacy counted-acquisition arbitration, `Cap` capture registry, `Out` result projection, `Sel` source selection, `B1` admission, `Pl` Planner หรือ direct assessment helper, `Re` assessment Realizer จริง, `Map` TextView/span. Tags หมายถึงมีการเรียกอย่างน้อยหนึ่งแขน. absence อาจเกิดจาก negative early exit หรือ stub ที่ใช้ใน fixture. ชื่อ method ลิงก์ไปยัง source พร้อมบรรทัดเริ่ม.

## test_thai_pilot_r36_s2_cache_nested.py

| Test method | Evidence | Call sites | P | A | O | K | Cvr | U | R | ผลต่อ oracle |
| --- | --- | --- | :--: | :--: | :--: | :--: | :--: | :--: | :--: | --- |
| [test_gcx_k01_equal_value_paths_keep_their_own_evidence_when_warm](../tests/test_thai_pilot_r36_s2_cache_nested.py#L109) | INJ | G, Seq, Key, Map | N | N | S | N | N | S | N | Cold/warm cache คืน Frame และ edge identity ของ path ที่เรียกเอง. มี coordinate checks ใน method |
| [test_gcx_k02_equivalent_candidate_intake_preserves_path_provenance](../tests/test_thai_pilot_r36_s2_cache_nested.py#L139) | INJ | Pub, G, Seq, Reg, Key, Grp, Out, Sel, Pl, Map | N | N | S | N | N | T | N | Equivalent intake เก็บสอง owner ก่อนรวม. ไม่มี partial operand |
| [test_gcx_k03_analysis_and_invocation_order_do_not_reuse_authority](../tests/test_thai_pilot_r36_s2_cache_nested.py#L175) | PUB | Pub, G, Seq, Reg, Key, Grp, Out, Sel, Pl, Map | N | N | S | N | N | T | N | Analysis และ opt-in turn แยก origin และ owner. ไม่มี fragment license ที่ต้องตรวจ |
| [test_gcx_g01_public_nested_assessment_keeps_scope_under_real_path_reordering](../tests/test_thai_pilot_r36_s2_cache_nested.py#L201) | PUB, INJ | Pub, G, Seq, Reg, Key, Grp, Out, Sel, B1, Pl, Map | N | N | S | N | N | S | S | สลับ real lexical paths ของ nested coordination. หลักฐาน NEG, RAW/NFC และ owned Relation คงเดิม |
| [test_gcx_b01_partial_boundaries_keep_unknown_contents_in_both_directions](../tests/test_thai_pilot_r36_s2_cache_nested.py#L250) | PUB, INJ, TIA | Pub, G, Seq, F, Reg, Key, Grp, Cap, Out, Sel, B1, Pl, Re, Map | S | S | S | M | S | S | S | Public และ sequence probe ทั้งสองทิศคง DESTINATION, full unknown, cue และ Realizer. Trace ของ snapshot ยังขาด |
| [test_gcx_b02_reverse_boundary_b1_rejects_overlap_and_equal_span_foreign_cue](../tests/test_thai_pilot_r36_s2_cache_nested.py#L292) | INJ, TIA | G, Seq, F, Cap, Sel, B1, Map | S | S | S | M | S | S | S | Real predicate/argument ของ positive B1. ปฏิเสธ overlap และ equal-span foreign cue. Positive B1 ต้องผูก snapshot |
| [test_gcx_r01_grounded_noun_and_place_are_separate_destination_permissions](../tests/test_thai_pilot_r36_s2_cache_nested.py#L320) | PUB, LEG | Pub, G, Seq, F, Reg, Key, Grp, Out, Sel, Pl, Map | S | N | N | N | S | S | S | Standalone/legacy DESTINATION แยก grounded noun กับ place license ผ่าน resource. คง legacy relation/span ตามเดิม |
| [test_gcx_r02_quality_status_switch_and_mixed_snapshot_keep_licensing](../tests/test_thai_pilot_r36_s2_cache_nested.py#L363) | PUB | Pub, G, Seq, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | S | S | Quality-only snapshot contrast และ mixed LINK. ทดสอบ sense/owner ของ assessment ครบกรอบโดยไม่มี fragment authority |

## test_thai_pilot_r36_s2_evidence_repair.py

| Test method | Evidence | Call sites | P | A | O | K | Cvr | U | R | ผลต่อ oracle |
| --- | --- | --- | :--: | :--: | :--: | :--: | :--: | :--: | :--: | --- |
| [test_independent_boundary_is_retained_with_the_owning_clause](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L82) | SYN, TIA | Cap, Out, Sel, B1, Pl, Re, Map | C | M | S | M | S | S | S | Frozen positive ต้องได้ ACCEPTED และ ACKNOWLEDGE_SCOPED จาก bare OOV ที่ประกาศ THEME |
| [test_shared_partial_retains_each_proof_after_permutation](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L89) | SYN, TIA | Cap, Out, Sel, B1, Pl, Re, Map | C | M | S | M | S | S | S | Shared positive สอง owner ต้องมี proof และตอบทั้ง AB/BA แม้ไม่มี predicate ทั้งคู่ |
| [test_partial_does_not_use_a_relation_missing_or_borrowed_at_the_handoff](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L100) | SYN, TIA | Cap, Out, Sel, B1, Pl, Map | M | M | S | M | T | S | S | Negative-only ที่ handoff ละหรือยืม Relation และกลับ endpoints. ต้องคง PARTIAL และงด assertion |
| [test_partial_checks_relation_in_each_registered_candidate](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L115) | SYN, TIA | Cap, Out, Sel, B1, Pl, Map | M | M | S | M | T | T | S | Malformed candidate relations และ shared peer มี borrowed cue. expected nonassertion. ไม่มี positive assertion ที่ต้องรักษาใน method นี้ |
| [test_direct_relation_checks_cue_role_position_and_endpoints](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L142) | SYN | Cap, Sel, B1, Map | N | N | S | N | N | T | S | Complete clause positive/negative ของ cue, position, role และ endpoints. B1 Relation oracle เดิม |
| [test_relation_must_have_grounded_unambiguous_cue](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L165) | SYN | Cap, Sel, B1, Map | N | N | S | N | N | T | S | Complete link ที่ lexical-only, sense หาย หรือ edit ต้องถูกปฏิเสธ |
| [test_unknown_evidence_cannot_include_the_boundary_that_authorizes_focus](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L179) | SYN, TIA | Cap, Out, Sel, B1, Pl, Map | M | M | S | M | S | T | S | Unknown ทับ boundary ต้องงด assertion. Role ใน control เป็น bare OOV. method ต้องการ negative outcome |
| [test_malformed_relation_evidence_is_rejected_without_raising](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L187) | SYN, TIA | Cap, Out, Sel, B1, Map | M | M | S | M | T | S | S | Malformed relation coordinates/type ของ complete และ partial ต้อง fail closed. คง PARTIAL ใน forced projection |
| [test_missing_or_stale_registration_cannot_rebind_old_candidate](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L206) | SYN | Cap, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | N | Stale/missing registry หรือ equal unregistered record ถูกปฏิเสธใน direct assessment |
| [test_mutation_of_input_path_cannot_invalidate_an_accepted_proof](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L223) | SYN | Cap, Sel, B1, Map | N | N | T | N | N | T | N | Mutable path contrast. ถ้าเกิด proof ต้องถือ immutable evidence เดิม. ไม่มี fragment admission |
| [test_mutable_frame_evidence_is_rejected_before_proof_creation](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L243) | SYN | Cap, Sel, B1, Map | N | N | S | N | N | T | N | Nested mutable Frame evidence ต้อง fail ก่อน proof |
| [test_multi_frame_abstention_keeps_admissions_and_analysis_verdict](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L253) | SYN | Cap, Out, Sel, B1, Pl, Map | N | N | S | N | N | T | S | Complete multi-frame คง verdict และ admitted proofs แต่ ABSTAIN |
| [test_exploratory_thai_forms_keep_meaning_and_source](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L265) | PUB | Pub, G, Seq, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | S | N | Exploratory grounded assessment คง subject/sense กับ evidence จาก TextView |

## test_thai_pilot_r36_s2_final_integrity.py

| Test method | Evidence | Call sites | P | A | O | K | Cvr | U | R | ผลต่อ oracle |
| --- | --- | --- | :--: | :--: | :--: | :--: | :--: | :--: | :--: | --- |
| [test_candidate_with_foreign_or_incomplete_boundary_cannot_hide_valid_reading](../tests/test_thai_pilot_r36_s2_final_integrity.py#L84) | SYN, TIA | Pub, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | C | M | S | M | S | S | S | Frozen ต้องเลือก bare-THEME control เหนือ foreign/missing boundary ใน AB/BA และ realize |
| [test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous](../tests/test_thai_pilot_r36_s2_final_integrity.py#L100) | SYN, TIA | Pub, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | C | M | S | M | S | T | S | Equivalent bare-THEME owners ต้องอยู่ใน registry ทั้งสองและ selected proof ต้อง realize. distinct complete claims ยัง ambiguous เป็นคนละแขน |
| [test_visible_endpoint_acts_do_not_replace_required_relation_proof](../tests/test_thai_pilot_r36_s2_final_integrity.py#L146) | SYN | Cap, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | S | Complete projected endpoint Acts ใช้แทน required Relation ไม่ได้. positive proof ของ Relation เดิม |
| [test_connected_clauses_without_registered_relation_do_not_compete](../tests/test_thai_pilot_r36_s2_final_integrity.py#L166) | SYN | Pub, Reg, Key, Grp, Out, Sel, B1, Pl, Map | N | N | S | N | N | T | S | Reject missing relation ก่อน grouping ของ complete paired clauses. valid pair คง SUPPORTED/ABSTAIN |
| [test_cause_matches_grammar_clause_roles_and_uses_licensed_cue](../tests/test_thai_pilot_r36_s2_final_integrity.py#L177) | SYN, INJ | Seq, Cap, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | S | CAUSE direction และ grounded licensed cue ตาม legacy contract. Positive/negative ไม่ใช้ unresolved argument |
| [test_resource_only_link_and_quality_licensing](../tests/test_thai_pilot_r36_s2_final_integrity.py#L189) | PUB, SYN | Pub, G, Seq, Reg, Key, Grp, Cap, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | S | Resource-only LINK/QUALITY และ composed relation controls บน complete readings |
| [test_invalid_selected_indices_fail_closed_without_realization](../tests/test_thai_pilot_r36_s2_final_integrity.py#L207) | SYN | Cap, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | N | Invalid selection indices ต้องงด Realizer. positive single direct Frame คง owner |
| [test_mutable_nested_evidence_is_rejected_on_first_and_repeated_admission](../tests/test_thai_pilot_r36_s2_final_integrity.py#L226) | SYN, TIA | Cap, Sel, B1, Map | C | M | S | M | S | T | S | Mutable negative คง INVALID_EVIDENCE_RECORD. immutable bare-THEME ต้องได้ B1 proof ทั้งสองครั้ง จึงขัดใน positive arms |
| [test_multi_frame_regression_keeps_per_frame_proof_and_abstains](../tests/test_thai_pilot_r36_s2_final_integrity.py#L275) | PUB | Cap, Out, Sel, B1, Pl, Map | N | N | S | N | N | T | S | Complete multi-frame ยัง ABSTAIN พร้อม proof ราย Frame |

## test_thai_pilot_r36_s2_grammar_composition.py

| Test method | Evidence | Call sites | P | A | O | K | Cvr | U | R | ผลต่อ oracle |
| --- | --- | --- | :--: | :--: | :--: | :--: | :--: | :--: | :--: | --- |
| [test_gc_a01_standalone_typed_assessments](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L244) | PUB | Pub, G, Seq, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | S | N | Standalone typed assessment ตรวจ grounded slots กับ source และ Realizer เดิม |
| [test_gc_a02_legacy_noun_and_bare_role](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L264) | PUB | Pub, G, Seq, Reg, Key, Grp, Out, Sel, Pl, Map | N | N | N | N | N | T | N | Legacy noun quality/bare role คง Frame และเส้นทาง legacy |
| [test_gc_b01_boundary_and_grounded_link](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L280) | PUB, INJ | Pub, G, Seq, Reg, Key, Grp, Cap, Out, Sel, B1, Pl, Map | N | N | S | N | N | S | S | Complete period/LINK, nested evaluation และ bare role controls. Raw offsets และ owned Relation |
| [test_gc_b02_two_assessments_keep_separate_neg_operands](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L327) | PUB | Pub, G, Seq, Reg, Key, Grp, Out, Sel, B1, Pl, Map | N | N | S | N | N | T | S | Complete สอง assessments คง NEG operands แยก, B1 proofs และ multi-frame abstention |
| [test_gc_b03_share_is_not_a_partial_argument](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L334) | PUB | Pub, G, Seq, Reg, Key, Grp, Out, Sel, Pl, Map | N | N | N | N | N | T | N | SHARE ของ grounded destination คงเดิม. ไม่แปลงเป็น typed partial |
| [test_gc_c01_public_and_isolated_argument_composition](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L346) | PUB, INJ, LEG, TIA | Pub, G, Seq, F, Reg, Key, Grp, Cap, Out, Sel, B1, Pl, Re, Map | S | S | S | M | S | S | S | Native และ isolated typed DESTINATION สองทิศมี authority จาก path จริง แต่ assertion trace ขาด. แยก standalone fragment และ legacy reverse envelope |
| [test_gc_c02_independent_relation_requires_owned_boundary](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L395) | SYN, TIA | Pub, Reg, Key, Grp, Cap, Out, Sel, B1, Pl, Re, Map | S | S | S | M | S | S | S | Stitched control มี grounded ไป/DESTINATION และ argument positions. positive intake ต้องมี trusted snapshot. Foreign/missing Relation และ endpoint arms คง fail closed |
| [test_gc_c03_cause_and_reason_frozen_controls](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L418) | PUB, INJ, LEG | Pub, G, Seq, Reg, Key, Grp, Cap, Out, Sel, B1, Pl, Map | N | N | S | N | N | T | S | Legacy CAUSE/reason และ isolated context controls คง direction, role และ Relation เดิม |
| [test_gc_d01_nested_modifier_and_bare_role_negation](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L483) | PUB | Pub, G, Seq, Reg, Key, Grp, Out, Sel, B1, Pl, Map | N | N | S | N | N | T | S | Role modifier NEG และ bare-role predicate NEG ใน complete coordination แยกกัน |
| [test_gc_d02_outer_negation_does_not_attach_to_quality](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L505) | PUB | Pub, G, Seq, Out, Pl, Map | N | N | N | N | N | T | N | Outer negation ที่ไม่เข้า grammar คง unsupported. ไม่เปิด typed gate |
| [test_gc_e01_reported_assessment_stays_unsupported](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L511) | PUB | Pub, G, Seq, Out, Pl, Map | N | N | N | N | N | S | N | Reported input คง unsupported พร้อม lexical cue ที่พิกัด RAW/NFC เดิม |
| [test_gc_e02_quotation_does_not_turn_into_assertion](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L519) | PUB | Pub, G, Reg, Key, Grp, Out, Sel, Pl, Map | N | N | N | N | N | T | S | Quotation และ legacy QUOTED scope คงเดิม |
| [test_gc_f01_hypothetical_keeps_own_scope_and_modality](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L537) | PUB | Pub, G, Reg, Key, Grp, Out, Sel, Pl, Map | N | N | N | N | N | T | S | Hypothetical antecedent และ intended outcome คง CONDITION |
| [test_gc_f02_question_markers_do_not_license_assessment](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L555) | PUB | Pub, G, Seq, Reg, Key, Grp, Out, Sel, Pl, Map | N | N | N | N | N | T | N | Question markers คง QUESTIONED/unsupported ตาม route. ไม่มี direct assertion ใหม่ |
| [test_gc_g01_oov_and_whitespace_do_not_license_a_boundary](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L573) | PUB | Pub, G, Seq, Out, Pl, Map | S | N | N | N | S | S | N | Bare OOV และ whitespace ไม่ license boundary. คง unknown spans และไม่มี independent assertion |
| [test_gc_g02_unknown_cannot_overlap_assertions_or_be_dependency](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L585) | SYN, TIA | Pub, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | S | S | S | M | S | S | S | Positive stitched reading ต้องมี snapshot binding. overlap/dependency controls งด assertion |
| [test_gc_g03_exploratory_informal_inputs_keep_licensing](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L612) | PUB | Pub, G, Seq, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | S | N | Informal particles และ spelling controls. grounded direct assessment แยก unlicensed form |
| [test_gc_g04_spacing_moves_offsets_without_moving_semantics](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L636) | PUB | Pub, G, Seq, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | S | N | Offsets ย้ายตาม spacing และ owner รอบใหม่. Standalone direct assessment |
| [test_gc_h01_fixed_partial_projection_owner_survives_permutation](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L654) | SYN, TIA | Cap, Out, Sel, B1, Pl, Re, Map | S | S | S | M | S | S | S | Fixed projection ของ stitched candidates ใน selected permutation ต้องมี trusted provenance. unselected owner คงการปฏิเสธ |
| [test_gc_h02_equal_meanings_and_distinct_polarities](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L681) | SYN | Pub, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | N | Equivalent/competing complete assessments คง owner proofs และ ambiguity |
| [test_gc_h03_stale_foreign_or_missing_owner_cannot_realize](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L711) | SYN, TIA | Cap, Out, Sel, B1, Pl, Re, Map | S | S | S | M | S | T | S | Stitched positive คาด ACCEPTED. stale/foreign/missing owner exact-reason arms ต้องรักษาลำดับ guard เดิม |
| [test_gc_i01_cache_respects_scope_parent_and_owned_edges](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L740) | INJ | G, Seq, Map | N | N | S | N | N | T | N | Clause-cache scope, parent policy, lexical edge identity. Isolated Grammar ไม่มีการขอ partial assertion |
| [test_gc_i02_search_budget_and_path_permutation](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L785) | INJ, SYN | Pub, G, Reg, Key, Grp, Out, Sel, B1, Pl, Map | N | N | S | N | N | T | N | Capacity limit และ path permutations คง incomplete/ambiguous verdicts |
| [test_gc_i03_resource_only_licensing_and_transfer](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L811) | PUB, INJ | Pub, G, Seq, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | S | Resource-only QUALITY/LINK/question controls ใน complete paths. Proof ของ assessment sense เดิม |
| [test_gc_j01_planner_uses_public_composed_proof](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L856) | PUB, TIA | Pub, G, Seq, F, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | S | S | S | M | S | S | S | Public single independent assessment กับ multi-frame complete abstention. Partial trace ยังขาด |
| [test_gc_j02_wrong_partial_projection_cannot_reach_realization](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L867) | SYN, TIA | Cap, Out, Sel, B1, Pl, Re, Map | S | S | S | M | S | S | S | Stitched positive ต้อง bind snapshot. missing/foreign Relation controls คง exact reason และ Realizer 0 |
| [test_gc_j03_public_partial_publication_and_memory](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L890) | PUB, TIA | Pub, G, Seq, F, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | S | S | S | M | S | S | S | Typed partial publication/memory arms คง owner/receipt. ขาด fragment snapshot trace ก่อน Realizer |

## test_thai_pilot_r36_s2_milestone2.py

| Test method | Evidence | Call sites | P | A | O | K | Cvr | U | R | ผลต่อ oracle |
| --- | --- | --- | :--: | :--: | :--: | :--: | :--: | :--: | :--: | --- |
| [test_m2_r01_resource_only_coordination_link](../tests/test_thai_pilot_r36_s2_milestone2.py#L24) | PUB | Pub, G, Seq, Reg, Key, Grp, Out, Sel, B1, Pl, Map | N | N | S | N | N | S | S | Resource-only grounded LINK, complete two assessments และ multi-frame ABSTAIN |
| [test_m2_k01_shared_slice_isolated_across_parent_policies](../tests/test_thai_pilot_r36_s2_milestone2.py#L58) | INJ | G, Seq, Map | N | N | S | N | N | T | N | Shared slice cache แยก parent policy. ไม่มี assessment partial gate ที่จุดนี้ |

## test_thai_pilot_r36_s2_milestone3.py

| Test method | Evidence | Call sites | P | A | O | K | Cvr | U | R | ผลต่อ oracle |
| --- | --- | --- | :--: | :--: | :--: | :--: | :--: | :--: | :--: | --- |
| [test_m3_g01_public_order_spacing_and_canonical_equivalence](../tests/test_thai_pilot_r36_s2_milestone3.py#L61) | PUB, TIA | Pub, G, Seq, F, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | S | S | S | M | S | S | S | สาม real roles, reversal, spacing, canonical reorder. Proof snapshot binding ยังขาดแม้ evidence พร้อม |
| [test_m3_r01_grounded_quality_transfers_to_both_sides](../tests/test_thai_pilot_r36_s2_milestone3.py#L74) | PUB, TIA | Pub, G, Seq, F, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | S | S | S | M | S | S | S | Quality resource transfer กับ ORIGIN fragment สองทิศ. Fragment snapshot trace ยังขาด |
| [test_m3_b01_b1_rejects_cue_used_as_unresolved_reference_evidence](../tests/test_thai_pilot_r36_s2_milestone3.py#L96) | INJ, TIA | G, Seq, F, Cap, Sel, B1, Map | S | S | S | M | S | S | S | Real lattice-sequence positive และ owned cue-as-argument negative. ต้องคง rejection ของ cue overlap |

## test_thai_pilot_r36_s2_partial_multiframe.py

| Test method | Evidence | Call sites | P | A | O | K | Cvr | U | R | ผลต่อ oracle |
| --- | --- | --- | :--: | :--: | :--: | :--: | :--: | :--: | :--: | --- |
| [test_registered_partial_boundary_is_required_even_for_a_direct_proposal](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L29) | SYN, TIA | Cap, Sel, B1, Pl, Re, Map | C | M | S | M | S | T | S | Direct B1 intact bare-THEME ต้อง ACCEPTED/Realizer 1. negative proposals ต้องงด |
| [test_partial_projection_requires_unknown_and_cannot_fall_through](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L61) | SYN, TIA | Cap, Out, Sel, B1, Pl, Re, Map | C | M | S | M | S | S | S | Intact projection ต้องตอบ bare-THEME. missing/changed unknown arms คง PARTIAL/ABSTAIN |
| [test_shared_independent_focus_keeps_each_owner_and_unknown_fragment](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L86) | SYN, TIA | Cap, Out, Sel, B1, Pl, Re, Map | C | M | S | M | S | S | S | Shared bare-THEME ต้อง accept ทั้งสอง proofs และคง `[9,12)` พร้อม realization |
| [test_bad_candidate_shape_is_discarded_before_focus_in_both_orders](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L107) | SYN, TIA | Pub, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | C | M | S | M | S | T | S | Shape faults ต้องตกก่อน ranking และ bare-THEME control ต้องชนะ AB/BA. P0 จะไม่อนุญาต control นี้ |
| [test_all_malformed_readings_produce_safe_diagnostic](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L134) | SYN, TIA | Pub, Reg, Out, Pl, Map | M | M | N | M | N | T | N | All malformed arms ถูก shape gate ด้วย INVALID_ACT_SPAN. ไม่ถึง valid fragment authority |
| [test_malformed_legacy_reference_cannot_break_candidate_grouping](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L146) | PUB, SYN | Pub, G, Seq, Reg, Key, Grp, Out, Sel, Pl, Map | N | N | S | N | N | T | N | Malformed legacy Reference ถูก shape gate. Bare-role legacy control คงผลเดิม |
| [test_missing_registry_and_untyped_projection_still_require_assessment](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L162) | SYN | Out, Pl, Map | N | N | S | N | N | T | N | Missing registry กับ untyped projection ต้อง MISSING_OWNER. standalone assessment |
| [test_single_frame_requires_original_typed_assessment_and_realizes_only_that_frame](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L173) | SYN | Cap, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | N | Direct single Frame ต้องเป็น original typed owner. non-owner ไม่ realize |
| [test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L194) | SYN | Cap, Out, Sel, B1, Pl, Map | N | N | S | N | N | T | S | Shortened multi-frame projection ยังตรวจทุก owner record. คง complete abstention |

## test_thai_pilot_r36_s2_phase1.py

| Test method | Evidence | Call sites | P | A | O | K | Cvr | U | R | ผลต่อ oracle |
| --- | --- | --- | :--: | :--: | :--: | :--: | :--: | :--: | :--: | --- |
| [test_s2_t10_decoy_is_not_offered_as_owner](../tests/test_thai_pilot_r36_s2_phase1.py#L272) | SYN | Cap, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | N | Selected owner ที่ไม่ใช่ decoy ของ complete direct assessment |
| [test_s2_t10_preserves_owned_pq_and_frozen_basis](../tests/test_thai_pilot_r36_s2_phase1.py#L285) | SYN | Cap, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | S | N | Owned PQ และ Frozen symbolic basis ของ direct assessment |
| [test_s2_t10_qualified_role_binds_a_different_licensed_sense](../tests/test_thai_pilot_r36_s2_phase1.py#L294) | SYN | Cap, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | N | Qualified role ของ alternate Quality sense. Clause assertion ไม่พึ่ง unresolved fragment |
| [test_s2_t10_opt_in_plan_uses_actual_turn_and_retains_diagnostic_wire](../tests/test_thai_pilot_r36_s2_phase1.py#L318) | PUB | Pub, G, Seq, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | S | N | Opt-in actual turn และ diagnostic legacy keys ของ standalone assessment |
| [test_s2_m06_reorder_keeps_selection_source_and_plan](../tests/test_thai_pilot_r36_s2_phase1.py#L335) | SYN | Cap, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | N | Permutation ของ complete selected records คง source and proof |
| [test_s2_m07_keeps_two_owned_readings_and_clarifies](../tests/test_thai_pilot_r36_s2_phase1.py#L357) | SYN, INJ | Pub, Reg, Key, Grp, Out, Sel, B1, Pl, Map | N | N | S | N | N | T | N | สอง complete readings ที่ต่าง claim คง owner set และ clarify |
| [test_s2_n05_accepts_matching_owner_control](../tests/test_thai_pilot_r36_s2_phase1.py#L399) | SYN | Cap, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | N | Equal records อนุญาตเฉพาะ selected owner ใน positive/foreign contrasts |
| [test_s2_n05_equal_candidates_are_bound_before_semantic_coalescing](../tests/test_thai_pilot_r36_s2_phase1.py#L420) | SYN, INJ | Pub, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | N | Intake จดทะเบียน equal complete Candidates ก่อน coalescing |
| [test_s2_n05_rejects_equal_cross_owner_evidence_and_missing_owner](../tests/test_thai_pilot_r36_s2_phase1.py#L446) | SYN | Key, Cap, Out, Sel, B1, Pl, Map | N | N | S | N | N | T | N | Equal foreign Evidence และ missing owner fail closed ก่อน direct assertion |
| [test_s2_n05_rejects_stale_owner](../tests/test_thai_pilot_r36_s2_phase1.py#L470) | SYN | Cap, Sel, B1, Pl, Map | N | N | S | N | N | T | N | Stale/foreign session/turn rejected ตาม owner precedence |
| [test_s2_n06_accepts_same_clause_control](../tests/test_thai_pilot_r36_s2_phase1.py#L497) | SYN | Cap, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | S | Same complete clause control คง owned Relation ที่ขอบ selected focus |
| [test_s2_n06_rejects_cross_clause_sources](../tests/test_thai_pilot_r36_s2_phase1.py#L513) | SYN | Cap, Out, Sel, B1, Pl, Re, Map | N | N | S | N | N | T | S | Complete cross-clause source mutation ถูกปฏิเสธ. valid direct focus คงเดิม |
| [test_s2_n06_partial_evidence_stays_inside_its_clause](../tests/test_thai_pilot_r36_s2_phase1.py#L547) | SYN, TIA, COORD | Cap, Out, Sel, B1, Pl, Re, Map | C | M | S | M | S | S | S | S2-N06 แขนบวกรวมพิกัด `[9,12)` กับ bare-THEME proof และ reply. แขน overlap คง `[6,12)` และ CLARIFY |

## test_thai_pilot_r36_s2_shared_partial_ownership.py

| Test method | Evidence | Call sites | P | A | O | K | Cvr | U | R | ผลต่อ oracle |
| --- | --- | --- | :--: | :--: | :--: | :--: | :--: | :--: | :--: | --- |
| [test_a_fixed_projection_survives_selected_order_change](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L82) | SYN, TIA | Key, Cap, Out, Sel, B1, Pl, Re, Map | C | M | S | M | S | S | S | Frozen Shared PARTIAL ต้องรับ bare-THEME และ ORIGIN peer ที่เปลี่ยนแต่ label |
| [test_b_projection_owner_is_registered_but_not_selected](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L87) | SYN, TIA | Cap, Out, Sel, Pl, Map | M | M | S | M | S | T | S | Owner อยู่ registry แต่ unselected. ต้อง FOREIGN_OWNER ก่อน assertion |
| [test_c_missing_source_binding_abstains](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L95) | SYN, TIA | Out, Pl, Map | M | M | S | M | S | T | S | Missing source binding ต้อง MISSING_OWNER. ไม่มี positive fragment ใน arm นี้ |
| [test_c_stale_or_foreign_binding_at_admission](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L100) | SYN, TIA | Cap, Out, Sel, B1, Pl, Map | C | M | S | M | S | T | S | Intact bare-THEME control ต้อง ACCEPTED. stale/foreign arms คง reason precedence |
| [test_d_equal_keys_and_values_cannot_redirect_the_proof](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L136) | SYN, TIA | Key, Cap, Out, Sel, B1, Pl, Re, Map | C | M | S | M | S | S | S | Equal keys/values ของ bare-THEME ต้องยังมี successful fixed projection แบบเดิม |
| [test_d_arbitration_binds_the_projection_when_records_share_a_frame](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L143) | SYN, TIA | Pub, Reg, Key, Grp, Out, Sel, B1, Pl, Re, Map | C | M | S | M | S | T | S | Arbitration ต้องเลือกสอง bare-fragment owners และ realize proof ที่ตรึง แม้ records share Frame |
| [test_e_rejects_projection_evidence_with_the_actual_b1_reason](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L172) | SYN, TIA | Cap, Out, Sel, B1, Pl, Map | M | M | S | M | T | T | S | Expected top-level ABSTAIN และ exact B1 reason. Trace มี accepted bare peer ภายใน แต่ Frozen method ไม่ต้องการ assertion หรือ accepted peer เป็นผลส่งออก |
