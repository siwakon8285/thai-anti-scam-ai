# TASK-022 · Independent Proof Separation & Authority Reconciliation

**NEEDS_REVISION · CONTRACT_CONFLICT · ส่ง Owner และ ChatGPT ตรวจอิสระ**

## 1. Executive Summary

ข้อเสนออนุญาตให้ระบบเก็บความหมายของ assessment ที่พิสูจน์ได้ แม้ยังเข้าใจอีก fragment ไม่ครบ. Assessment Semantic Proof ตรวจ proposition ของ clause. Independent Boundary Proof ตรวจว่า clause นั้นเผยแพร่ได้อย่างอิสระ. Fragment Role Authority ตรวจว่า fragment อ้าง THEME, ORIGIN หรือ role อื่นได้หรือไม่. การเผยแพร่ independent assessment ต้องใช้ proof สองส่วนแรกจาก Candidate เจ้าของเดียวกัน.

Frozen S2 ปัจจุบันผ่าน **91/91 methods, 402/402 subtests**. ใน 14 methods ที่บังคับรับ assessment คู่ bare fragment การแยก Role Authority ช่วยรักษาเจตนาของ assertion ได้ แต่ record ที่ตรึงยังไม่มี trusted snapshot และ native opaque endpoint witness ตามสัญญาใหม่. นอกจากนี้ Frozen direct control บางกรณีใช้ synthetic sense ที่ไม่มีใน resource. **จึงยังรักษา Expected Results ทั้งหมดพร้อม strict ownership/snapshot ไม่ได้**. P0-F02 มี oracle ตรงข้าม Frozen ที่ B1, intake และ Realizer สำหรับ fixture เดียวกัน.

Test-first Delta บน Runtime เดิมให้ **9 ผ่าน, 10 มี RED จาก 19 methods**. สอง native paragraph controls ยังเป็น `UNSUPPORTED`. Licensed THEME/ORIGIN ยังให้ `AMBIGUOUS` ได้. การรันพบช่องว่าง Role arbitration, snapshot replay, coverage และ component origins. [Contract](../docs/thai-pilot-independent-proof-contract.md) · [Test Matrix](../docs/thai-pilot-independent-proof-test-matrix.md) · [Delta](../tests/test_thai_pilot_independent_proof.py)

## 2. Proof Separation Contract

S ตรวจ subject, predicate license, quality, negation operand, polarity, owned lexical evidence และ snapshot จาก clause เดิม. B ตรวจ owned cue, Relation, endpoints/opaque structure, TextView, unknown, full coverage และ component mapping. R ตรวจ exact fragment predicate, construction, argument/valency และ owner-bound resource. การถอน fragment Role ยังต้องคง S. การถอน predicate ของ assessment ต้องทำให้ S ตก แม้ fragment มี predicate. ถ้า S ผ่านแต่ B ตก ให้คง semantic analysis และงด assertion. [ข้อกำหนดและการส่งต่อ](../docs/thai-pilot-independent-proof-contract.md#proof-separation-contract)

## 3. Role-free Fragment Contract

แยก authorized, declared-but-unauthorized, unassigned reference, source-only opaque fragment และ no fragment record. Opaque endpoint คง original TextView, RAW/NFC spans/origins, ownership, unknown coverage และตำแหน่ง boundary. Native route เสนอ sentence-ending period ตามด้วย paragraph break ที่พิสูจน์ได้ เป็นเกณฑ์ระดับโครงสร้างข้อความ. IPS-F01 ใช้ native Grammar สองทิศและ LF/CRLF. IPS-F02 รักษาข้อปฏิเสธสำหรับ bare OOV, weak layout และ dependent LINK. [Role-free contract](../docs/thai-pilot-independent-proof-contract.md#role-free-fragment-contract) · [Frozen GC-G01](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L573)

## 4. Arbitration Contract

ใช้เฉพาะ semantic claims และ role ที่ผ่าน proof. Diagnostic labels, unassigned roles และ unlicensed phrase properties ไม่มีผลต่อ grouping, ranking, recovery หรือ role-specific clarification. รักษา competing licensed readings และ exact owner ของ explicit projection ผ่าน permutation. Malformed candidate ต้องไม่บัง valid reading. Snapshot/owner mismatch ต้องไม่ redirect proof แม้ Frame ใช้ instance เดียวกัน. [Arbitration contract](../docs/thai-pilot-independent-proof-contract.md#arbitration-contract)

## 5. Source Coverage Contract

ทำ interval partition ตลอด TextView. แยก lexical content, opaque/unknown, boundary components และ layout/punctuation. ตรวจช่องว่างและเนื้อหาที่หายก่อนใช้ unknown ranking. Punctuation ที่กำหนด scope หรือ question ต้องคงหน้าที่. OOV ที่เก็บครบใช้เป็น unknown ได้. [Source Coverage Contract](../docs/thai-pilot-independent-proof-contract.md#source-coverage-contract)

## 6. RAW/NFC Contract

ตรวจ component origins ย้อนต้นฉบับโดยตรง. รองรับ canonical reordering, shared RAW groups และ `UNAVAILABLE` ตามธรรมชาติของ Unicode. ใช้ whole closed group เมื่อพิสูจน์ได้. Scope ที่พึ่งพา component ที่ยืนยันไม่ได้ต้องงด assertion. IPS-U03 ยืนยันว่า Runtime ปัจจุบันยังรับ origin transposition และ omission ที่รักษา bounding span. [RAW/NFC Contract](../docs/thai-pilot-independent-proof-contract.md#rawnfc-contract)

## 7. Knowledge Snapshot Contract

Candidate, Owner, lexical evidence, licenses และ Proof ต้อง resolve trusted snapshot handle ของ invocation ที่สร้างหลักฐาน. Digest ใช้ audit และ Entry ใช้ตรวจ slot ภายใน snapshot. ทั้งสองอย่างไม่พอต่อการพิสูจน์ binding. READ A/B เปลี่ยนเฉพาะ complement rows ใน RAM. Native Grammar ปิด assertion เมื่อถอน license แต่ injected replay ที่สร้าง path จาก B เองยังผ่าน intake; R ยังไม่ได้ถูก rederive ที่ B1. `THEME_REQUIRED` A/B บนอีก verb family ผ่านใน native Grammar สองทิศ. [Snapshot Contract](../docs/thai-pilot-independent-proof-contract.md#knowledge-snapshot-contract) · [Audit snapshots และ digests](thai-pilot-r36-s2-p0-frozen-compatibility-audit.md#snapshot-trace-analysis)

## 8. Frozen S2 Compatibility Mapping

ตรวจ 91 executable methods กับ assertions และ call-site inventory. รัน targeted `python3 -B -` ด้วย `unittest` และ `sys.setprofile` ซ้ำใน 14 methods ที่ใช้ bare-fragment fixture. Exit `0`, ผ่าน 14/14. นับ B1 ที่คืน proof สำหรับ bare source ได้ 77 calls รวม preflight, intake และ handoff. Realizer ถูกเรียก 36 ครั้งจาก 12 methods. ตารางนี้รายงาน oracle ของแต่ละ method. Arm ปฏิเสธยังใช้เหตุเดิม เช่น Relation ที่หาย/ยืม, overlap, mutable evidence, invalid indices และ stale owner. ใช้ `ACK` แทน `ACKNOWLEDGE_SCOPED`.

| Frozen assertion | Current proof dependency | Proposed proof type | Required admission | Planner decision | Realizer behavior |
| --- | --- | --- | --- | --- | --- |
| `independent_boundary_is_retained_with_the_owning_clause` | B1 จาก exact STATE, period Relation และ THEME reference | S+B | S ผูก snapshot และ B ยืนยัน endpoint แยกจาก Role | ACK และ owner/relation identity; strict fixture ตก | Frozen 1, strict 0 |
| `shared_partial_retains_each_proof_after_permutation` | B1 สอง owners, Relations คนละ object | S+B ต่อ owner | same snapshot/origin, exact proofs ราย owner | ACK ทั้ง AB/BA และ retain proofs | Frozen 1 ต่อ order, strict 0 |
| `candidate_with_foreign_or_incomplete_boundary_cannot_hide_valid_reading` | B1 preflight และ handoff; good cue เทียบ missing/foreign | S+B | Cued owner เดิมชนะ malformed peer; S ต้อง bind | ACK เฉพาะ good record | Frozen 1 ต่อ good projection, strict 0 |
| `equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous` | Registry, grouping, retained peer proof และ B1 | S+B ต่อ owner | exact projection; equivalent กับ distinct claims แยกกัน | ACK ของ selected owner; distinct claims คง clarify | Frozen 1 ต่อ equivalent order; true ambiguity 0 |
| `mutable_nested_evidence_is_rejected_on_first_and_repeated_admission` | B1 stable proof และ immutable nested validation | S+B | immutable matching owner/Relation และ snapshot | Direct B1 ACCEPTED ใน stable arm; mutable guard คงเดิม | Method ไม่เรียก |
| `registered_partial_boundary_is_required_even_for_a_direct_proposal` | B1 กับ intact proposal เทียบขาด/ยืม Relation | S+B | Same-owner Relation, endpoints และ binding | Frozen intact ACCEPTED→ACK; faults ABSTAIN; strict intact ตก | Frozen intact 1, strict 0 |
| `partial_projection_requires_unknown_and_cannot_fall_through` | B1 หลัง exact unknown projection | S+B | coverage/unknown ตรงและ snapshot เดิม | Frozen intact ACK; changed/missing unknown ABSTAIN | Frozen intact 1, strict 0 |
| `shared_independent_focus_keeps_each_owner_and_unknown_fragment` | Shared PARTIAL กับ B1 สอง owners | S+B ต่อ owner | คง `[9,12)` และ proofs ของแต่ละ endpoint | Frozen ACK ทั้ง AB/BA | Frozen 1 ต่อ order, strict 0 |
| `bad_candidate_shape_is_discarded_before_focus_in_both_orders` | Shape gate และ intact bare-THEME B1 | S+B | Invalid rival ตกก่อน ranking; good owner ต้อง bind snapshot | Frozen ACK เฉพาะ good owner | Frozen 1 ต่อ good projection, strict 0 |
| `S2-N06 partial_evidence_stays_inside_its_clause` | B1 scope กับ `[9,12)` และ overlap `[6,12)` | S+B | Own clause slot provenance และ unknown ไม่ทับ operand | ACK สำหรับ intact; overlap คง CLARIFY | Frozen intact 1, strict 0 |
| `a_fixed_projection_survives_selected_order_change` | Raw key แยก THEME/ORIGIN; selected owner A และ B1 สองราย | S+B ต่อ owner | Preserve diagnostics และ explicit A; unauthorized label ไม่มีสิทธิ์ semantic | Frozen ACK จาก A ทั้งสอง orders | Frozen 1 ต่อ order, strict 0 |
| `c_stale_or_foreign_binding_at_admission` | B1 stable ACCEPTED และ stale/foreign rejection | S+B | Guard precedence เดิมและ trusted snapshot ใน intact | Intact B1 ต้อง ACCEPTED; stale/foreign Planner ABSTAIN | Intact ไม่เรียก Planner; negative 0 |
| `d_equal_keys_and_values_cannot_redirect_the_proof` | Equal keys กับ different object Evidence | S+B ต่อ owner | Proof ต้อง resolve exact projected A แม้ value เท่ากัน | Frozen ACK ทั้ง AB/BA | Frozen 1 ต่อ order, strict 0 |
| `d_arbitration_binds_the_projection_when_records_share_a_frame` | Raw key แยก headless phrase, selection `(0,1)`, explicit projection และ B1 | S+B ต่อ owner | หลักฐานอิสระต่อ source projection; Frame เดียวใช้แทน owner ไม่ได้ | Frozen ACK เมื่อ bind; omit owner ABSTAIN/MISSING_OWNER | Frozen 1 ต่อ intact order, strict 0 |

**Exact oracle conflict.** ใน typed capture ที่ตรึงไว้ `AnalysisOrigin(view, turn)` และ `AnalysisSources.capture` ไม่มี trusted snapshot และไม่ได้เรียก grammatically licensed opaque-fragment route. Owner ที่เก็บได้บ่งชี้ identity ของ record ที่ถูก capture. Owner ยังยืนยันไม่ได้ว่า snapshot ใดเป็นผู้ออก lexical path/assessment license. ส่วน public/intake arms ที่ฉีด Candidate เข้า Grammar ชี้ context ของ traversal ได้ แต่ไม่พิสูจน์ว่า path ที่ฉีดเกิดจาก snapshot นั้นจริง. สัญญา strict จึงไม่รับประกัน `ACCEPTED`, proof identity และ ACK ที่ Frozen ตรึง. ภายในอีก 77 methods ให้ระวัง exact positive Q2 ซึ่งสร้าง Entry `fixture.q2` เอง และ stitched partial controls ที่ไม่มี snapshot witness. [Full 91-method mapping](thai-pilot-independent-proof-frozen-mapping.md) · [Q2 Frozen fixture](../tests/test_thai_pilot_r36_s2_phase1.py#L294) · [Original B1 call trace](thai-pilot-r36-s2-p0-semantic-admission-adjudication.md#frozen-14-methods-audit)

**Arbitration compatibility.** `_semantic_key(A) != _semantic_key(B)` เป็น exact assertion ในสอง shared tests. Diagnostic comparison ที่ยังเห็นความต่างของ raw records สามารถรักษาข้อสังเกตนั้นได้ ถ้า semantic Arbitration ใช้ validated key แยก. แขน shared Frame ยังตรึง `selected_indices=(0,1)` ขณะที่ equivalent-readings อีก method มีหนึ่ง selected representative และ retained peer. ต้องพิสูจน์ความต่างจาก proof/structural projection ที่ตรวจได้และคง owner binding. การแยกตาม unauthorized Role หรือ invented headless phrase ทำให้ oracle ด้าน selection ไปผูกกับข้อมูลที่ไม่มี authority. ความเข้ากันได้ของ selection shape ภายใต้ projection ใหม่ยังไม่สรุปว่าผ่าน. [Shared Frame assertions](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L143) · [Equivalent owner assertions](../tests/test_thai_pilot_r36_s2_final_integrity.py#L100)

## 9. P0-F02 Reconciliation

| ชั้น | Oracle P0-F02 เดิม | Frozen oracle ที่ชน | ข้อเสนอ S/B/R |
| --- | --- | --- | --- |
| Fragment Role | THEME/ORIGIN บน bare OOV ไม่มี permission | Frozen ไม่ได้ assert ว่า role ได้รับอนุญาต | R ตกทั้งคู่. เก็บ coordinates และ diagnostic label ได้ |
| Direct B1 | THEME/ORIGIN ต้องเป็น no proof | Intact typed THEME จาก fixture เดียวกันต้องได้ proof ของ assessment | หาก S และ B มีหลักฐานครบ ควรได้ assessment assertion แม้ R ตก. สำหรับ frozen input นี้ strict guard ยังตกด้วย provenance/endpoint witness ที่ขาด |
| Forced handoff | `PARTIAL → ABSTAIN`, Realizer 0 | `PARTIAL → ACKNOWLEDGE_SCOPED`, Realizer 1 ใน intact arm | ห้าม publish ถ้า B ตก; คง S ที่พิสูจน์ได้. Assertion จึงขึ้นกับ S+B |
| Intake AB/BA | ไม่มี eligible Candidate จาก bare THEME/ORIGIN | Frozen ให้ดีพอเข้าสู่ grouping และ Planner ใน intact typed arms | Reject semantic role และ independent publication eligibility เมื่อไม่ผ่าน proof. เก็บ structural/semantic diagnostics ตามสิทธิ์ที่เหลือ |

**คำตัดสินระดับสัญญา** การไม่มี Fragment Role Authority ควรปฏิเสธ R เท่านั้น. S จะตกเมื่อหลักฐานของ clause เองหรือ provenance ที่ S พึ่งพาตก. B จะตกเมื่อยังพิสูจน์ขอบเขต/coverage/ownership ไม่ได้. P0-F02 ยังเป็น executable RED เดิม **หก subtests** (B1 สอง, handoff สอง, intake สอง). Frozen B1 intact กับ P0-F02 direct B1 ตรึงผลคนละด้านที่ seam เดียวกัน. การเปลี่ยนชื่อ payload อย่างเดียวแก้ Planner/Realizer oracle ไม่ได้. [P0-F02](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L30) · [Frozen direct intact proposal](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L29)

## 10. Test-first Matrix

ตรึง behavioral outcomes ก่อนรัน. เก็บ IPS-A04 (role-free, unassigned และ no record), IPS-P02 (opaque Session/receipt) และ cross-snapshot Planner arm ของ IPS-K04 เป็น proposal ที่ต้องใช้ seam จริง. IPS-X01 คือ Frozen replay ทั้งชุด. ข้อเสนอไม่ใช้ index, test ID, sentence literal หรือ fixture type เป็น gate. [Oracles, Test IDs และ Transfer Evidence](../docs/thai-pilot-independent-proof-test-matrix.md)

## 11. RED/GREEN Results

CPython 3.14.8, Unicode database 16.0.0, Darwin arm64. `python3 -B -m unittest -q tests.test_thai_pilot_independent_proof` พร้อม rerun แบบ guarded. Final Exit `1`, 19 methods: **9 PASS, 10 RED, 0 errors, 0 skips**; 33 passing / 19 failing subtests และหนึ่ง failing method-level assertion.

| ID | ผลที่ตรวจจริง |
| --- | --- |
| IPS-S01 / S02 | S01 ถอด Reference แล้วเป็น `UNSUPPORTED` ทั้ง READ และ MOVE/ORIGIN. S02 ถอน quality predicate แล้วงด assertion ทั้งสองครอบครัว |
| IPS-B01 | Boundary เสียแล้ว `PARTIAL/ABSTAIN` และ 0 Realizer. Frame ยังอยู่ แต่ไม่มี semantic proof แบบแยกใน admission |
| IPS-F01 / F02 | Native paragraphs สองทิศเป็น `UNSUPPORTED/COMPLETE`; weak cue controls ทั้งห้าไม่มี assertion |
| IPS-A01 / A02 / A03 | Invalid role เปลี่ยนผลเป็น `AMBIGUOUS/CLARIFY_PHRASE` ทั้ง AB/BA. คู่ authorized ambiguity ผ่าน. Frame-sharing control ที่ handoff คง exact A เมื่อเลือกชัดและงดเมื่อ binding หาย |
| IPS-K01 / K02 / K03 / K04 | K01 native bundled READ A/B ผ่าน ส่วน B-owned replay ยังตอบสองทิศ. K02 ยังตอบเมื่อ foreign edge มาลำพัง และ BA เลือก foreign head. K03 ขาด handle/digest paths. K04 native predicate license A/B ผ่านสี่แขน |
| IPS-U01 / U02 / U03 | RAW cue origin ปลอมถูกปฏิเสธ. Canonical reordering, whole shared group และ natural `UNAVAILABLE` ตรง oracle ของ TextView. Transposition และ omission ที่คง envelope ยังยอม assertion |
| IPS-C01 / C02 | Truncation/gap ยังตอบได้ทั้งสองทิศ. Deleted unknown, cue overlap และ cue inclusion ถูกกัน. Lexical tail นอก Acts ยังตอบ. Layout, question และ omitted-endpoint controls ผ่าน |
| IPS-P01 / N01 | Relation ที่ copy ถูกปฏิเสธ. Owned assertion เรียก Realizer ครั้งเดียว. งบไม่พอเป็น `ABSTAIN/INCOMPLETE`; multi-frame คง `SUPPORTED/ABSTAIN` |

**หลักฐานรอบแรกคงไว้.** รันแรก 17 methods Exit `1`, 19 failures และ 1 fixture error. Tail helper ต้องใช้ text ที่ตัด trailing padding เพื่อไม่ให้ path เดิมเหลื่อมกับ suffix ใหม่. Adapter ของ budget oracle เคยเขียน enum `LIMITED` ต่างจาก Frozen `INCOMPLETE`. แก้การสะกดใน Delta ตาม GC-I02 โดยคงข้อกำหนดงดสรุปเมื่อค้นไม่ครบ. เปลี่ยน native reverse stimulus จาก `ฉันดี` เป็น `ฉันไม่ดี` ให้ตรงแขน negated/scoped ที่ตั้งไว้. เพิ่ม handoff Frame-sharing, predicate A/B และ omission arm ตาม matrix. รอบคั่น 17 methods ให้ 7 PASS, 10 RED, 0 errors และ 25/17 subtests. ผล GREEN ของ proposed Runtime เป็น `NOT_TESTED`. [Frozen budget oracle](../docs/thai-pilot-r36-s2-grammar-composition-test-matrix.md#i-cache-search-budget-และ-resource-only-transfer)

## 12. Regression

รัน `python3 -B -` กับ `unittest` และ audit guard ที่ห้าม subprocess, network, writes และ private paths. อ่านชื่อ Frozen modules เก้าจาก audit inventory. Broad ใช้ `tests/test_thai_pilot*.py` กับ `test_conversation_publication`, `test_contextual_conversation`, `test_session_name`, `test_session_foundation`, `test_structured_memory_r21` โดยนับ module ซ้ำครั้งเดียวและแยก P0 สี่ modules, IPS และสี่ methods ที่ใช้ subprocess/temporary directories ออกจาก broad. Four excludes คือ `test_cli_default_and_toggles`, `test_cli_import_and_local_supplement`, `test_preview_matches_written_v3_for_contextual_and_mixed_selections` และ `test_context_preview_cancel_reset_and_reply_flush_failure`. Guard hits 0. ผลแต่ละชุดซ้อนขอบกันและไม่นำมาบวกเป็นจำนวน tests รวม.

| ชุด | Methods PASS / มี failure / skip | Subtests PASS / Fail | Exit |
| --- | ---: | ---: | ---: |
| Frozen S2 · 9 modules | 91 / 0 / 0 | 402 / 0 | 0 |
| Frozen S1 + S1 Phase 1 | 38 / 1 / 3 | 209 / 0 | 1 |
| R35 | 10 / 0 / 0 | 45 / 0 | 0 |
| Publication, contextual, session และ structured memory ที่เลือก | 66 / 0 / 0 | 483 / 0 | 0 |
| Terminal session live · `.venv/bin/python -B -m unittest -q tests.terminal_session_live` | 4 / 0 / 0 | — | 0 |
| Broad · 427 methods | 416 / 8 / 3 | 1813 / 26 | 1 |
| P0 Contract | 7 / 12 / 0 | 42 / 78 | 1 |
| P0 Repair | 3 / 8 / 0 | 37 / 41 | 1 |
| P0 Closure | 3 / 3 / 0 | 20 / 18 | 1 |
| P0 Non-Frozen Fixtures | 4 / 7 / 0 | 68 / 91 | 1 |

**BASELINE_RED** Broad เจอ Frozen S1-A02 method-level failure และ FGI-L01/L02/C01/M01/O01/A01/P01 เดิม (2/6/4/2/2/8/2 failing subtests). S01–S03 typed decoder ยัง skip เดิม. P0 เป็น contract RED เดิม รวม R03 method-level. ชื่อและจำนวน failure observations ตรงหลักฐานก่อนหน้าในขอบที่เลือก. Broad รอบนี้มี 427 methods ส่วนรอบ audit ก่อนหน้ามี 441 methods. ไม่พบ failure ใหม่ใน regression selection รอบนี้. [Baseline เดิมและ denominator](thai-pilot-r36-s2-p0-frozen-compatibility-audit.md#regression-baseline)

## 13. Foundation Gap Register

สถานะนับขอบที่ตรวจจริงใน Runtime ปัจจุบัน. `NOT VERIFIED` คือรันแล้วพบช่องว่าง. `PARTIALLY VERIFIED` คือ controls บางขอบผ่านและยังไม่ปิด obligation ทั้งหมด.

| ประเด็น | สถานะ | หลักฐานและสิ่งที่ต้องติดตาม |
| --- | --- | --- |
| Fragment Role Licensing | NOT VERIFIED | IPS-A01 และ FGI-L02 ยังให้ unlicensed label เข้าสู่ semantic arbitration; native licensed roles ผ่าน |
| Source Coverage | NOT VERIFIED | IPS-C01/C02 truncated/gap/tail ยังรอด. Cue overlap และ punctuation controls ผ่าน |
| RAW/NFC Component Mapping | NOT VERIFIED | IPS-U03 component origins ปลอมยังผ่าน; U01/U02 ตรวจ scope จำกัด |
| Knowledge Snapshot Binding | NOT VERIFIED | IPS-K01–K03 และ P0-R03; native licensing บางกรณีทำงาน |
| Nested Nominal Constituent Ownership | NOT VERIFIED | FGI-O01 และ NF-A04 ยัง RED; direct reference ownership control ที่ตรวจผ่าน |
| Typed Coordination Legacy Endpoint Scope/Modality | NOT VERIFIED | FGI-A01 ยังแดง 8 แขน; native GC scope controls ผ่าน |
| Candidate Arbitration Integrity | NOT VERIFIED | IPS-A01, K02 และ FGI-C01/A01; genuine ambiguity ผ่าน |
| Independent Boundary Proof | PARTIALLY VERIFIED | Frozen cue/Relation guards และ native licensed endpoints ผ่าน. IPS-B01/F01 และ coverage แสดงจุดที่ยังขาด |
| Shared PARTIAL Ownership | PARTIALLY VERIFIED | Frozen shared projections และ IPS-A03 ผ่านที่ handoff; ยังต้องพิสูจน์ role-free native shared projection และการจัดกลุ่มแบบใหม่ |
| Clause Cache Provenance | PARTIALLY VERIFIED | Frozen cache/warm-cold/parent policies ผ่าน. Snapshot-aware cache carrier และ recovery/graph ยังรอ |
| Resource-only Transfer | PARTIALLY VERIFIED | READ complement และ synthetic predicate valency A/B native ผ่าน. READ replay และ bound proof trace ยัง RED. Frozen QUALITY/LINK regression ผ่าน |
| Multi-frame Abstention | VERIFIED | IPS-N01, Frozen S2 complete multi-frame และ proofs เดิมผ่านในขอบนี้. Replay ของสัญญาใหม่รอ implementation |
| Publication และ Realizer Handoff | PARTIALLY VERIFIED | Existing receipt/session controls และ IPS-P01 ผ่าน. Forged snapshot/coverage ยังถึง Realizer และ opaque publication ยังรอ |

## 14. Change Integrity

- **Path, mode และ SHA-256** · จาก inventory เดิม 339 ไฟล์ตรงกัน 338 ไฟล์. `DESIGN.md` เปลี่ยนเฉพาะดัชนี, ย่อหน้าข้อเสนอ และ H-143. เพิ่ม Contract, Test Matrix, Delta, compatibility appendix และรายงาน รวม 5 ไฟล์. Frozen S2 13 files manifest digest แบบ sorted compact JSON ของ path, mode และ SHA-256 คือ `cee90e9512279d1ce1d401e513c3f0210e03f1ba906a1c6be256cb0455c0e3f4` ก่อนและหลังตรงกัน. Runtime/Production, resources, dependencies, all preexisting tests/expected results และ CI อยู่ใน protected inventory. [Development History](../DESIGN.md#h-143--featv01-contextual-conversation--task-022-independent-proof-separation)
- **Documentation Consistency** · ตรวจ README, DESIGN และเอกสารใหม่รวม 6 ไฟล์, local links/anchors 604 จุด, trailing whitespace/fences, 22 Matrix IDs และ crosswalk 91 methods ด้วย `python3 -B -`. Test method names ใหม่ 19 รายการไม่ชนกับชื่อเดิม. `bash -n` ผ่าน README shell blocks 3 รายการ. README Python examples 3 รายการและ independent clauses ทั้งสอง order ผ่าน. `python3.14 --version` คืน 3.14.8 และ `PIP_DISABLE_PIP_VERSION_CHECK=1 .venv/bin/python -B -m pip check` คืน `No broken requirements found`. Exit `0` สำหรับการตรวจเหล่านี้. ตรวจ installation evidence จาก venv เดิมและไม่ได้ติดตั้งใหม่.
- **Architecture Diagram Review** · Static syntax, node declarations, links และ subgroup balance ผ่าน 5 Mermaid flowcharts / 79 edges. เทียบ Production Terminal ผ่าน prepare/accept/deliver และ Pilot Grammar/cache → registry → arbitration → selection → B1 → Planner/Realizer กับ source. แผนภาพใหม่ระบุ Proposed โดยแยกจากแผนภาพปัจจุบันใน README/DESIGN. Mermaid rendered view ยัง `NOT_TESTED`. [Production lifecycle](../thai_ai/conversation.py) · [Pilot intake และ arbitration](../experiments/thai_pilot/__init__.py) · [Pilot Planner](../experiments/thai_pilot/planner.py)
- **Scope** · Full Suite discovery จะรวม IPS ที่ตั้งใจให้เป็น RED. ผลแยกจาก Regression และ BASELINE_RED ในรายงาน. Owner Full Suite และ Remote CI รอตรวจตามสิทธิ์. งานนี้ไม่มีการใช้ Git, เปิดอ่านเนื้อหา private paths, ใช้ held-out data หรือเพิ่ม telemetry/persistence.

## 15. NOT TESTED

Runtime implementation ของ S/B/R, proposed role-free Shared PARTIAL และ Session receipt end-to-end, stale-snapshot Planner API, cross-snapshot cache/recovery/graph, assertion เมื่อ natural `UNAVAILABLE` กระทบ scope, independent human review, held-out, performance, Phase 2, Linux, Windows, Android, iOS และ Owner clean clone. Owner Full Suite, Remote CI และ merge ยังไม่มีหลักฐาน. `scripts.run_tests` รวม tests ของ Development Runner ที่มีเส้นทางเรียก Git; ใช้ guarded suite ตามขอบงานนี้. [Development Runner](../scripts/development_runner.py) · [Full Suite discovery](../scripts/run_tests.py)

## 16. Recommendation

ให้ Owner และ ChatGPT ตรวจข้อเสนอทั้งสาม proofs กับ exact conflicts ก่อนอนุมัติ Runtime. ตรวจรับ native paragraph boundary เป็น public contract แยก และตัดสินวิธีให้ trusted provenance เข้ามาใน Frozen seams โดยรักษา assertions เดิม. ถ้า strict ownership กับ Frozen/P0 oracles ยังคงให้ผลตรงข้ามบน input เดียวกัน ให้คง `NEEDS_REVISION` จน Owner ตัดสินสัญญาที่ขัดกัน. งานถัดไปที่เสนอคือ adjudication และ replay ของ proposal ที่ตรวจรับแล้ว.
