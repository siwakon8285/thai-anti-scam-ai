# TASK-022 · Final Proof Separation & Frozen Compatibility Adjudication

**CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION · Read-only audit**

Frozen S2 ผ่าน 91/91 methods บน Runtime ปัจจุบัน. ใน 14 conflicting positive methods B1 รับ **assessment พร้อม Relation binding ที่ใช้เลือก independent clause** และส่ง exact Frame ถึง Realizer จริง. Wire ไม่มี Role Admission และไม่มี Knowledge Snapshot binding. การแยก S/R/B รักษา assessment ที่พิสูจน์ได้แม้ Role ตกได้ในระดับสัญญา. Controlled replay แสดงว่า local clause check ยังผ่านเมื่อถอด Reference หรือ offered Relation แต่ Runtime ยังไม่ส่งผลตรวจ clause เป็น S proof แยก. Frozen ต้องการ B1/Planner outcome คนละด้านกับ P0-F02 สำหรับ typed fixture เดียวกัน. [Behavioral Contract](../docs/thai-pilot-independent-proof-contract.md#exact-wire-contract--final-adjudication) · [Frozen S2 Compatibility Matrix ครบ 91 methods](thai-pilot-independent-proof-frozen-mapping.md#oracle-separation--current-source-replay)

## Exact Wire and Frozen S2

### Wire ที่สังเกตจาก payload

Instrument ด้วย `sys.setprofile` ใน process ที่รัน Frozen tests จริง. นับการคืน proof และการเข้า body ของ Realizer. ตรวจ identity ของ fields ก่อนสรุปผล. Schema ด้านล่างมาจาก dataclass fields ของ objects ที่จับได้จริง ไม่ได้ infer จาก reason string.

```text
AssessmentProposal(owner, frame, acts, relations, independent_boundary)
    -> AssessmentAdmission(reason, proof)
       -> AssessmentProof(owner, frame, clause, relation_bindings, slots)
          -> RelationProof(relation, source, target, cue)
          -> CandidateOwner(origin, candidate, identity)
             -> AnalysisOrigin(view, turn)
```

| Admission | สิ่งที่ wire ให้และวิธีใช้งาน |
| --- | --- |
| Assessment | Proof ผูก exact owner, Frame, clause และ slots กับ selected Lattice path. Intake ใช้ pass/fail. Planner ตรวจซ้ำจาก projection และเก็บ admitted result ใน Plan._assessments. |
| Role | Reference อยู่ใต้ owner.candidate เท่านั้น. B1 ตรวจว่ามี Reference และ evidence ของมันผูก path/อยู่ใน fragment โดยไม่มี proof ของ predicate หรือ role licensing. Label ยังเข้า semantic grouping และ fallback decision ใน Runtime ปัจจุบันตาม source/IPS-A01. |
| Boundary | RelationProof ผูก exact Relation, source/target Acts และ Lexeme cue. ใช้ยืนยัน independent focus ตามเงื่อนไขปัจจุบัน. ไม่มี whole-TextView coverage ledger หรือ RAW origins ราย component ใน wire. |
| Publication | _assessment_reply ส่ง proof.frame ที่เป็น object เดิมให้ Realizer และส่ง proof.paths เป็น basis. JSON ของ Plan มี answer_availability, answer_source, basis, goal, strategy, text โดยไม่ serialize _assessments. Session Reply/ticket เก็บข้อความกับ delivery identity. Receipt ของ fallback ออกได้และไม่รับรอง assertion. |

Basis ที่สังเกตใน bare fixture มี `owner.acts`, `assessment.attachment`, `frame.polarity`, `assessment.evidence_refs.subject`, `assessment.evidence_refs.negation`, `assessment.evidence_refs.quality` และ `owner.relations`. การอ่าน paths เหล่านี้จาก JSON ยืนยัน diagnostic shape เท่านั้น. การ resolve object จริงเกิดบน in-memory proof ของ owner ที่เลือก.

[Source ของ B1](../experiments/thai_pilot/assessment_binding.py#L37) · [Payload check](../experiments/thai_pilot/assessment_binding.py#L382) · [Planner handoff](../experiments/thai_pilot/planner.py#L343) · [JSON projection](../experiments/thai_pilot/interactive.py#L33) · [Reply และ ticket](../thai_ai/conversation.py#L47)

### หลักฐานร่วมที่ตรวจได้ใน 14 methods

- Positive bare trace ใช้ RAW/NFC «เขาไม่ดี.ซซซ». Frame เป็น ATTRIBUTE/QUALITY, NEGATIVE, negates PREDICATE, DIRECT/ASSERTED, THIRD_PARTY. Slots ของ STATE [0,8) คือ subject PERSON/s.010 [0,3), negation NEG/s.055 [3,6), quality QUALITY/s.127 [6,8). RAW และ NFC ตรงกันแบบ EXACT. Cue «.» เป็น DISCOURSE_BOUNDARY/INDEPENDENT, 0→1, RAW/NFC [8,9). Endpoint ที่สองเป็น PARTIAL_ARGUMENT [9,12).
- Candidate แต่ละรายถือ exact Evidence ที่ Frame/Relation อ้าง. Trace ยืนยัน Frame, clause, slot Lexemes, cue และ endpoints ย้อนถึง exact CandidateOwner ทุก positive call. Fragment path มี UNKNOWN เพียง edge เดียวและ sense ID ว่าง. 75 จาก 77 calls ประกาศ THEME, อีกสองประกาศ ORIGIN. Headless phrase ในหนึ่ง shared test ยังใช้ UNKNOWN เดิม. ทั้งสามรูปไม่มี Fragment Predicate Authority.
- Source ของ slot Entries ใน fixture คือ foundation_knowledge() จาก helper lexical_path. จุดและ UNKNOWN สร้างใน RAM ตาม fixture. AnalysisOrigin เก็บ view และ turn เท่านั้น. Synthetic capture และ injected registration ใน 14 methods ยังไม่ยืนยันว่า snapshot ใดอนุญาตการประกอบ Candidate. Invocation/TurnKey identity ยืนยันขอบของ record ได้ แต่ใช้แทน Knowledge Snapshot binding ไม่ได้. [Fixture Entries](../tests/test_thai_pilot_r36_s2_phase1.py#L44) · [Bare fragment fixture](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L20) · [Owner schema](../experiments/thai_pilot/source_binding.py#L13)

ในตาราง **I/P/D** คือ positive B1 calls ที่ intake preflight, Planner และ direct B1 ตามลำดับ. **Rlz** นับเมื่อ exact Frame จาก proof ถูกส่งให้ assessment Realizer จริง. `ACK` ย่อจาก `ACKNOWLEDGE_SCOPED`. ทั้ง 14 methods ทดสอบ combined assessment+boundary wire และไม่มี R proof ตามหลักฐานร่วมด้านบน.

| Frozen method | Owner / fragment contrast | I/P/D · Rlz | Oracle ที่ต้องรักษา |
| --- | --- | ---: | --- |
| [independent_boundary_is_retained](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L82) | Standalone, exact STATE/Relation/cue | 0/1/0 · 1 | ACK และ proof resolve ไปยัง Act/Relation เดิม |
| [shared_partial_retains_each_proof](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L89) | Standalone สอง owners, equal-valued candidates และ Relations คนละ object | 0/4/0 · 2 | AB/BA คง proof แยกตามเจ้าของและ ACK |
| [foreign_or_incomplete_boundary](../tests/test_thai_pilot_r36_s2_final_integrity.py#L84) | หนึ่ง good owner เทียบ copied cue และ missing Relation ทั้งสอง order | 4/4/0 · 4 | Valid reading ชนะและ ACK. Foreign/incomplete rival ถูกกัน |
| [equivalent_registered_owners](../tests/test_thai_pilot_r36_s2_final_integrity.py#L100) | Standalone equivalent owners ใน registry. อีกแขน distinct polarity | 4/2/0 · 2 | ACK จาก owner ที่เลือก. Peer ไม่มีสิทธิ์แทน. Distinct claims คง ambiguity |
| [mutable_nested_evidence](../tests/test_thai_pilot_r36_s2_final_integrity.py#L226) | Direct stable record เทียบ mutable nested evidence | 0/0/2 · 0 | Stable B1 proof ต้องผ่านซ้ำ. Mutants ได้ INVALID_EVIDENCE_RECORD |
| [bad_candidate_shape](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L107) | Standalone good owner เทียบ shape faults ทั้งสอง order | 16/16/0 · 16 | Good candidate เป็น selected เดี่ยวและ ACK |
| [partial_projection_requires_unknown](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L61) | Standalone exact unknown เทียบ altered/deleted projection | 0/1/0 · 1 | Intact ACK. Wrong projection คง PARTIAL และ ABSTAIN |
| [registered_partial_boundary_is_required](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L29) | Same exact standalone owner เทียบ omitted/copied/foreign Relation | 0/1/1 · 1 | Intact direct proof และ ACK. Faults ไม่คืน proof และไม่เรียก Realizer |
| [shared_independent_focus](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L86) | สอง standalone owners มี exact endpoint คนละชุด | 0/4/0 · 2 | Unknown [9,12), shared focus, proofs ของทั้งสอง owners และ ACK |
| [S2-N06 partial_evidence](../tests/test_thai_pilot_r36_s2_phase1.py#L547) | TurnKey, inline fragment เทียบ unknown ที่ทับ assessment | 0/1/0 · 1 | Intact ได้ PQ/owner. Overlap ของ Frozen wire ต้อง CLARIFY และไม่มี admission |
| [a_fixed_projection](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L82) | TurnKey, THEME และ relabeled ORIGIN, fixed A | 0/4/0 · 2 | สลับ indices แล้วยังใช้ proof/Frame ของ A และ basis เดิม |
| [c_stale_or_foreign_binding](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L100) | TurnKey, intact direct B1 และ accepted peer ในแผนที่งด | 0/1/1 · 0 | Intact B1 ACCEPTED. Planner/Realizer ของ stale/foreign arms ต้องงด |
| [d_arbitration_binds_projection](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L143) | Standalone สอง Candidate ถือ Frame instance เดียว. Peer มี headless phrase | 2/4/0 · 2 | Selected indices (0,1). Explicit owner คง basis ในสองลำดับ. Missing binding งด |
| [d_equal_keys_and_values](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L136) | TurnKey, equal keys กับ Evidence คนละ object, fixed A | 0/4/0 · 2 | Value equality ใช้ redirect owner ไม่ได้. ACK จาก exact A |

รวม I/P/D = **26/47/4**, exact Frame ถึง Realizer **36 calls จาก 12 methods**, publication receipt **0** ในกลุ่มนี้. Method ที่ 15 คือ [e_rejects_projection_evidence_with_the_actual_b1_reason](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L172). Trace พบ B1 accepted ของ peer 6 ครั้ง แต่ oracle ของ method เป็นการปฏิเสธ projection และ exact reason จึงไม่มี positive assertion ที่ขัด. [Matrix ทั้ง 91 methods และ call counts ต่อ method](thai-pilot-independent-proof-frozen-mapping.md#oracle-separation--current-source-replay)

## Proof Separation Compatibility Matrix

ใช้ `python3 -B -` รัน controlled probes ใน RAM ผ่าน source check, B1, Planner และ Realizer เดิม. Exit 0 ของ probe หมายถึงสังเกตผลสำเร็จ. Runtime gaps แสดงในคอลัมน์ผล. ทั้งสอง order ใช้ native licensed READ focus เพื่อ anchor และคง Frame/Lexemes/Relation เดิมเมื่อปรับเฉพาะ Reference. Snapshot replay ที่สร้าง path ใหม่รักษาค่า proposition โดยสร้าง Evidence instances ใหม่ตาม snapshot.

| Contrast | Assessment check | Role / Boundary / Publication ที่ตรวจจริง | ผลเทียบสัญญา |
| --- | --- | --- | --- |
| Licensed READ intact ทั้งสอง order | Local slots ผ่านจาก exact Frame | THEME จาก native Grammar. B1 ACCEPTED, ACK, Realizer 1 ต่อ arm | Native licensed positive |
| เปลี่ยน THEME label → ORIGIN อย่างเดียว | Frame, Relation และ path ใช้ instances เดิม. Local slots ผ่าน | ไม่มี ORIGIN construction. Intake รับและ ACK ทั้งสอง. เมื่อแข่งกับ licensed reading IPS-A01 เปลี่ยน verdict เป็น AMBIGUOUS ใน AB/BA | ช่องว่าง R. Label ที่ไม่ licensed ยังมีผล downstream |
| ถอด Reference อย่างเดียว | Local slots เดิมผ่านทั้งสอง order | Intake เป็น UNSUPPORTED และ Realizer 0. ไม่มี opaque endpoint หรือ persisted S | ช่องว่าง S retention. การถอด Reference ไม่ได้พิสูจน์ B |
| ถอด offered Relation อย่างเดียวจาก registered Candidate เดิม | Local check ยังคืน exact clause กับ slot Lexemes เดิม | B1 MISSING_RELATION และ proof=None. Planner ABSTAIN และ Realizer 0 ทั้งสอง order | Boundary gate งด assertion ได้. Payload ทำผล S หาย |
| Foreign owner, equal-valued TextView คนละ instance, copied Relation | Local clause shape ยังอ่านได้ | STALE_INVOCATION, FOREIGN_SOURCE_VIEW และ FOREIGN_RELATION ตามลำดับ. ทุกแขน ABSTAIN / 0 Realizer | Exact owner/view/Relation guards ทำงานในขอบนี้ |
| Same-digest snapshot คนละ object ใช้ READ head ต่าง snapshot | Frame/path ส่วน S เดิมผ่าน | Foreign head ค่าเท่ากันแต่คนละ instance. Replay รับ PARTIAL/ACK และ Realizer 1 ทั้งสอง order | ช่องว่าง snapshot edge authority |
| A เทียบ B ที่ถอนเฉพาะ READ complements | Entry ของ READ ค่าเท่ากัน. Path ที่ rebuild ใน B ให้ local slots ผ่าน | Native B งดทั้งสอง order. B-owned replay ของ claim เดิมยัง PARTIAL/ACK และ Realizer 1 ทั้งสอง order | Native Grammar gate ทำงาน. Intake/B1 ยังไม่ตรวจ R/license ซ้ำ |
| Complete 2 typed assessments / 1 typed + legacy | 2 Frames. มี accepted proofs 2 และ 1 ตาม typed scope | ทั้งคู่ SUPPORTED/ABSTAIN และ Realizer 0 | คง multi-frame และหลักฐานของ typed Frames |

Snapshot A digest `223b877970e46fd36ba1eeae69c16b4f3c963541472bef5a7d8c67cb3a59bbc4`. B digest `6579bdbf7bbf6bd4479b14d5c9794f1fbc35c90f4499ad6bd06fdee3b3c1f787`. A/B compile ใน RAM โดยใช้ Runtime เดิม. [Existing controls](../tests/test_thai_pilot_independent_proof.py) · [Replay เฉพาะ path ของ B](../tests/test_thai_pilot_r36_s2_p0_contract_repair.py#L47)

## Native Role-free Public Pipeline · NOT_VERIFIED

เรียก public `pilot.analyze` จริงและ instrument build_lattice, grammar.parse, Candidate Registration, B1, Planner และ Realizer ด้วย `sys.setprofile`. Exit 0. ทุกแถวผ่าน Lattice และ Planner หนึ่งครั้ง. บรรทัดว่างเป็น exploratory contrast ที่ยังติด Owner policy.

| Control / input | Grammar calls / produced / registered | ผลจริง |
| --- | ---: | --- |
| Standalone «เขาไม่ดี» | 2 / 1 / 1 | SUPPORTED, exact selected Frame, ACK, Realizer 1 |
| Assessment → dot → OOV «เขาไม่ดี. ซซซ» | 2 / 0 / 0 | UNSUPPORTED/COMPLETE, unknown [10,13), no selected candidate, Realizer 0 |
| OOV → dot → Assessment «ซซซ. เขาไม่ดี» | 2 / 0 / 0 | UNSUPPORTED/COMPLETE, unknown [0,3), no selected candidate, Realizer 0 |
| สองทิศเมื่อเติม LF blank line / CRLF blank line | 2 / 0 / 0 ต่อ order | ทั้งสอง UNSUPPORTED/COMPLETE, ไม่มี candidate เข้าสู่ registry หรือ B1, Realizer 0 |
| Dependent LINK «เขาไม่ดีและซซซ» | 2 / 0 / 0 | UNSUPPORTED/COMPLETE, Realizer 0 |
| Assessment → dot → licensed READ «เขาไม่ดี. ผมอ่านปุ้มมา» | 6 / 1 / 1 | PARTIAL, unknown [10,22), THEME, B1 ผ่าน 2 ครั้ง, Realizer 1 |
| Licensed READ → dot → Assessment «ผมอ่านปุ้มมา. เขาไม่ดี» | 6 / 1 / 1 | PARTIAL, unknown [0,12), THEME, B1 ผ่าน 2 ครั้ง, Realizer 1 |

Positive สองแถวท้ายมี **licensed unresolved slot**. Native role-free ยังไม่มี positive control. Synthetic controls ใช้ตรวจ gates. Session probe พบ full sink ของ bare OOV ได้ PUBLISHED สำหรับ fallback และไม่มี assessment Realizer. Licensed arm เรียก Realizer 1 และ short sink คืน PUBLICATION_UNCONFIRMED. Memory ส่งคืน snapshot เดิมทุก arm. [Native controls](../tests/thai_pilot_proof_reconciliation_audit.py) · [Session publication](../thai_ai/conversation.py#L393)

## Source Coverage and RAW/NFC Audit

| หลักฐานและสิ่งที่เปลี่ยน | ผลตรวจ / ความเสี่ยง |
| --- | --- |
| Intact licensed partial ทั้งสอง order | Native claims คง exact owner, boundary cue, unknown envelope และ RAW/NFC ของ fragment. Native PSR-N03 เทียบ reordered Thai marks และ shift ของ whitespace. |
| Short unknown และช่องว่างที่เกิดจากตัดเนื้อหา | Assessment-first [10,22) ลดเป็น [10,16) หรือ [10,16)∪[19,22). Fragment-first [0,12) ลดเป็น [0,6) หรือ [0,6)∪[9,12). ทั้งสี่ controlled arms ยัง ACK และ Realizer 1 ต่อ arm. Lexical path เดิมไม่หาย แต่ annotation ของ unknown สูญ content. |
| Lexical tail นอก Acts | วาง tail ต่อจาก native anchor. Last edge จบ 26/26 NFC code points แต่ Acts จบที่ 22. ทั้งสอง order ยัง ACK และ Realizer 1. Full lexical path ไม่รับรองว่า content ทุกส่วนได้รับการจัดประเภท. |
| Boundary/punctuation และ ownership | Unknown ทับจุดถูกกันทั้งคู่. เมื่อ overlap ลามเข้า STATE ได้ local INCOMPLETE_CLAUSE. Copied Relation ถูกปฏิเสธ FOREIGN_RELATION. IPS-U01 ยืนยัน wrong RAW cue ถูกกัน. PSR-N02 ตรวจ abbreviation/decimal โดยไม่มี independent assertion. |
| RAW/NFC ราย component | Swapping origin sets ของ OOV และ dropping interior origin คง RAW hull ของ reference. Swapped mapping ยัง EXACT. Dropped component derive เป็น COVERING แต่ legacy Evidence ยังได้ B1. สี่ controlled arms ยัง ACK และ Realizer 1. |
| Canonical / shared group | `a\u0315\u0300` เป็น `à\u0315` และมี origins ((0,2),(1,)). First component COVERING, second EXACT. `\u0344` เป็น diaeresis กับ acute และมี origins ((0,),(0,)). Whole group COVERING. ส่วนย่อยทั้งสอง UNAVAILABLE ตามธรรมชาติ. |

Whole TextView validation และ component ownership **NOT_VERIFIED**. Controlled probes ยืนยันจุดรับข้อมูลที่ยอมให้ loss/forgery ผ่าน. การตรวจ fault ทำที่ Candidate admission seam หลังได้ native anchor. Gate ที่เสนอใช้ partition ของ original TextView, exact ownership และ mapping ที่ derive จาก RAW ก่อน ranking และก่อน publication โดยไม่เพิ่ม eligibility จาก unknown ที่สั้นลง. [TextView](../experiments/thai_pilot/orthography.py#L54) · [Structure guard](../experiments/thai_pilot/model.py#L157) · [Coverage และ RAW/NFC Contract](../docs/thai-pilot-independent-proof-contract.md#source-coverage-contract)

## Regression Report

ใช้ CPython 3.14.8, Unicode 16.0.0, Darwin arm64. รัน `python3 -B -` กับ unittest และ audit guard ปิด subprocess, network, writes และ private paths. Guard hits 0. Frozen profile อ่านเก้า executable modules. Broad ใช้ชุด Pilot + Session/Publication ตาม scope เดิม แยก IPS และ P0 ออกจากชุดหลัก. [Regression scope และ exclusions](thai-pilot-independent-proof-reconciliation.md#12-regression)

| ชุด | Methods PASS / RED / SKIP | Subtests PASS / RED | Exit |
| --- | ---: | ---: | ---: |
| Frozen S2 · Cache, Nested Grammar, Shared PARTIAL, Resource-only และ Publication | 91 / 0 / 0 | 402 / 0 | 0 |
| Frozen S1/Phase 1 | 38 / 1 / 3 | 209 / 0 | 1 |
| R35 | 10 / 0 / 0 | 45 / 0 | 0 |
| Selected Session/Publication | 66 / 0 / 0 | 483 / 0 | 0 |
| Terminal session live | 4 / 0 / 0 | — | 0 |
| Broad | 416 / 8 / 3 | 1813 / 26 | 1 |
| P0 Fragment Contract | 7 / 12 / 0 | 42 / 78 | 1 |
| P0 Repair | 3 / 8 / 0 | 37 / 41 | 1 |
| P0 Closure | 3 / 3 / 0 | 20 / 18 | 1 |
| P0 Non-Frozen | 4 / 7 / 0 | 68 / 91 | 1 |
| IPS ที่เลือกตามรอบก่อน | 7 / 7 / 0 | 22 / 13 | 1 |
| PSR Native controls | 6 / 0 / 0 | 38 / 0 | 0 |

- **BASELINE_RED** · S1-A02 method failure เดิมและ FGI-L01/L02/C01/M01/O01/A01/P01 รวม 26 failing subtests.
- **SKIP** · S1-S01/S02/S03 typed decoder ตามเดิม. Errors 0. **Unexpected Failure 0** ใน selected Regression. Collector รอบแรกจับ Frame forwarding เฉพาะ direct caller. รันใหม่โดยเดิน call stack ผ่าน mock wrappers จึงยืนยัน exact forwarding ครบ 36 calls. ผล unittest และ Expected Results คงเดิม.
- **Contract replay แยกจาก Regression** · P0-F02 คง 6 failing subtests. P0-R03 มีหนึ่ง method-level failure เพิ่มจาก 41 failed subtests ของ Repair. IPS มีหนึ่ง method-level failure เพิ่มจาก 13 failed subtests. Disputed IPS-F01/S01/A03/K01 ยัง OWNER_DECISION_REQUIRED และไม่อยู่ใน selected run นี้.
- **Resource-only** · PSR-K01 ทวนสอง MOVE constructions ทั้งสอง order ผ่านการเพิ่มคำใน snapshot RAM. Frozen LINK/QUALITY transfer และ R35 ผ่าน. ขอบที่ตรวจยังไม่ยืนยัน role-free opaque path หรือ snapshot proof ที่ B1/Planner.

## Root Cause and Remaining Risk Register

| ประเด็น | สถานะและหลักฐาน | สิ่งที่คงต้องตรวจ |
| --- | --- | --- |
| S/B coupling | NOT_VERIFIED · B1 มี slots แล้วทิ้งเมื่อ Relation ตก | Preserve independent semantic result และเปลี่ยนเฉพาะ assertion permission |
| Role authority และ candidate arbitration | NOT_VERIFIED · ORIGIN relabel ไม่มี construction, IPS-A01 และ baseline FGI RED | แยก authorized roles จาก diagnostics ทุก consumer. คง ambiguity ของสอง licensed readings |
| Boundary และ native role-free | PARTIALLY_VERIFIED สำหรับ licensed paths, role-free NOT_VERIFIED | ต้องมี native structural witness ทั้งสองทิศและรักษา GC-G01 semantics |
| Whole-source coverage และ component mapping | NOT_VERIFIED · shortening/gap/tail และ forged hull ผ่าน | Validate partition, canonical/shared group และ proof-bound selection |
| Snapshot provenance | NOT_VERIFIED · same-digest foreign head และ no-complement B replay ผ่าน | Trusted snapshot identity ที่ออก license และ candidate proof. ห้าม recapture หรือเทียบ Entry value เพื่อให้สิทธิ์ |
| Cache, Nested Grammar, Shared PARTIAL, R35 | VERIFIED ใน Frozen scope. Legacy endpoint ownership/argument guards ยังมี baseline RED | Replay exact ownership, cache policy, Graph/repair และ no borrowing หลังแยก proofs |
| Multi-frame, Session และ publication | VERIFIED ใน regression scope เดิม. Output proof wire ยังไม่ผ่านการตรวจรับ | เก็บ S ราย typed Frame. ส่ง assertion เฉพาะ eligible selected owner. คง receipt semantics |

## Owner Decision

**Exact witness** · สร้าง Candidate และ Frame หนึ่งครั้งแล้วส่ง object เดิมผ่านสอง helpers ที่ Frozen positive และ P0-F02 ใช้. `python3 -B -` คืน Exit 0. ทั้งสอง helpers ได้ ACCEPTED, identical Candidate/Frame และ slot witnesses เท่ากัน แม้แต่ละ helper สร้าง owner ของ invocation ตนเอง. Planner ของ exact Frozen proposal ให้ ACKNOWLEDGE_SCOPED และ Realizer 1. Frozen ตรึงผลนี้ ส่วน P0-F02 ตรึง no proof สำหรับ input เดียวกันที่ seam ของตน. ความขัดแย้งจึงอยู่ที่ exact executable expectations ไม่ใช่การตีความชื่อสถานะ.

**เสนอให้รับโมเดล S/R/B เป็นเป้าหมายและอนุมัติ reconciliation แยกก่อน Runtime.** P0 ควรทดสอบการปฏิเสธ Role Authority โดยตรง. การอนุญาต assessment ต้องมี S และ B ที่พิสูจน์ได้จริงแม้ไม่มี R. Positive fixtures ต้องมี trusted ingress และรักษา assertions ที่ยืนยันความสามารถเดิมตามขอบที่ Owner ตกลง. งานแยกต้องระบุ exact APIs ที่เปลี่ยนได้ รวม P0-F02 combined outcome, provenance ของ Frozen typed captures, S1 preview และ CLARIFY/ABSTAIN wire. ห้ามใช้ข้อยกเว้นตามคำ ประโยค fixture หรือ test ID.

ถ้า Owner คง Frozen S2 กับ P0-F02 เป็น exact executable gates พร้อมกัน โดยยังใช้ proposal/Planner input เดียวกัน ผลที่กำหนดไว้ขัดกันโดยตรง. การเปลี่ยนชื่อ proof หรือ artifact shape ไม่แก้ผล B1/Realizer ที่บังคับต่างกัน. Strict rejection ของทุก snapshotless/opaque capture ก็ทำให้ positive Frozen arms ตก. **หยุดที่ CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION และส่ง review ให้ Owner กับ ChatGPT.** [P0-F02](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L30) · [Frozen B1 positive](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L29)

## NOT TESTED and Change Integrity

ยังไม่ทดสอบ Runtime ที่แยก S/R/B จริง, native role-free positive, trusted snapshot ผ่าน Reply/ticket, end-to-end scope ที่พาด shared Unicode group, performance, human evaluation, held-out, Linux/Windows/mobile, clean clone, Owner Full Suite, remote CI และ Merge. Full Suite รวม Development Runner ที่เรียก Git จึงใช้ guarded selection ตาม scope. [Full Suite](../scripts/run_tests.py) · [Development Runner](../scripts/development_runner.py)

- **Change integrity** · เทียบ SHA-256, mode และ path ของ inventory เดิม 346 entries. ตรง 342 entries รวม Runtime, Production, Knowledge Resources, Frozen tests/Expected Results, other executable tests และ CI. เปลี่ยนเฉพาะ DESIGN, Behavioral Contract, Test Matrix และ Frozen mapping. เพิ่มรายงานนี้หนึ่งไฟล์. ไม่มี entry หาย. TASK-022 ยัง unchecked. [Development Progress](../DESIGN.md#development-progress)
- **Documentation and Diagram Review** · Static checks ผ่าน Markdown 8 ไฟล์, ลิงก์และ anchors, 6 Mermaid flowcharts/99 edges, 91 Frozen source anchors, 14 focus rows และ 6 FPA IDs. เทียบ current diagrams กับ intake/arbitration/Planner และ Session lifecycle ที่ audit. Rendered Mermaid ยัง NOT_TESTED.
- **README Consistency** · `bash -n` ผ่าน shell blocks 3 รายการ, Python examples ผ่าน 3 รายการและ Public Pipeline boundary examples ผ่าน 4 รายการ. `python3.14 --version` ให้ 3.14.8. `PIP_DISABLE_PIP_VERSION_CHECK=1 .venv/bin/python -B -m pip check` ให้ `No broken requirements found`. `.venv/bin/python -B -m unittest -q tests.terminal_session_live` ผ่าน 4/4. Exit 0 ทุกคำสั่งในส่วนนี้บน venv เดิม.
