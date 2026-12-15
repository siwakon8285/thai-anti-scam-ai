# TASK-022 · Final Foundation Integrity Repair & Verification

**CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION · หยุดก่อนแก้ Runtime**

การแยก S ออกจาก Fragment Role ถูกต้องสำหรับ Frozen positive ทั้ง 14 methods. Trace ยืนยันว่า B1 คืน assessment/Relation proof และ Realizer ใช้ Frame ของ assessment โดยตรง. จุดที่ขัดกับงานซ่อมครั้งนี้อยู่ที่ **Knowledge Snapshot provenance ของ S เอง**. Frozen S2 อีกหนึ่ง method กำหนดให้ใช้ Entry ที่ fixture สร้างเองเป็น exact quality evidence และสร้างคำตอบจาก Frame นั้น ทั้งที่ Candidate ไม่มี snapshot witness และ Entry นั้นไม่ได้ออกมาจาก snapshot ใดในการรัน. การเปิด strict S/publication gate ภายใต้ข้อกำหนดปัจจุบันจึงจะเปลี่ยน Frozen outcome หรือยอมรับ proof ที่ยืนยัน provenance ไม่ได้. รอบนี้หยุดก่อนแก้ Runtime ตามเงื่อนไข Owner. [Exact Wire Contract](../docs/thai-pilot-independent-proof-contract.md#semantic-admission-and-publication-gate) · [Frozen S2 Matrix 91 methods](thai-pilot-independent-proof-frozen-mapping.md#oracle-separation--current-source-replay)

## พยานที่ขัดกับ strict S แม้ไม่มี Fragment Role

1. Frozen S2-T10 สร้าง Entry สำหรับ quality sense `fixture.q2` ด้วย constructor ใน fixture แล้ววางลงใน lexical path. Helper `planner_input` สร้าง registry ด้วย AnalysisOrigin(view, turn) และเข้า post-Arbitration ด้วย Candidate นั้น. ไม่มี Lattice/Grammar invocation หรือ snapshot ที่ออก Entry ตัวนี้. [Q2 fixture และ assertions](../tests/test_thai_pilot_r36_s2_phase1.py#L294) · [Planner fixture ingress](../tests/test_thai_pilot_r36_s2_phase1.py#L129)
2. Frozen assertion ต้องได้ B1 proof ที่ resolve quality slot กลับมาที่ **Entry instance เดิม**. ต้องได้ `ACKNOWLEDGE_ENTITY` พร้อมผู้ถือบทบาท/คุณสมบัติและ negation ของ «ไม่สุภาพ». การแยกผลเป็น diagnostic S ที่ยังไม่พิสูจน์, การใช้ Entry ที่ reparse ได้จาก snapshot อื่น หรือการ ABSTAIN จะไม่รักษา assertions เหล่านี้. [Exact Entry/Planner oracle](../tests/test_thai_pilot_r36_s2_phase1.py#L307)
3. รัน method เดิมด้วย `python3 -B -` + unittest และ `sys.setprofile` โดยสังเกต return objects และ call stack. Exit 0, 1/1 PASS. B1 ได้ `ACCEPTED`. Proof ไม่มี Relation, Candidate ไม่มี Fragment Reference, Frame มี DIRECT/ASSERTED และ modifier polarity NEGATIVE. Subject, copula, role-head และ negation resolve ถึง exact Entries ใน foundation snapshot. Quality slot resolve ถึง fixture Entry ตาม oracle แต่ lookup `foundation_knowledge().sense("fixture.q2")` ได้ 0. Realizer ได้ exact Frame จาก admission 1 ครั้ง. [Description ของ B1 fields](../experiments/thai_pilot/assessment_binding.py#L49) · [Scope/grounded slot check ปัจจุบัน](../experiments/thai_pilot/assessment_binding.py#L160) · [Realizer call](../experiments/thai_pilot/planner.py#L347)

ผลนี้เป็น conflict ที่แยกจาก P0-F02. การอนุญาต assessment ที่ไม่ได้ใช้ Fragment Role ยังต้องมี quality evidence ที่ snapshot ออกให้. การตีความ Q2 เป็น preview ก็ไม่รักษา expected proof identity และ Planner strategy เพราะ fixture เข้า actual selected-owner admission.

**Native contrast ของ source เดียวกัน «คุณเป็นนักเรียนไม่สุภาพ».** Default Public Analyzer ได้ `UNSUPPORTED`. ใช้ resource-only controls เดิมเติม `gc.suphap` ใน RAM โดยเลือก LEXICAL_ONLY หรือ GROUNDED. LEXICAL_ONLY ยัง UNSUPPORTED. GROUNDED ได้ `SUPPORTED/ACKNOWLEDGE_ENTITY` และ quality slot ใช้ exact Entry ของ snapshot ที่ compile. Python Runtime เดิมรองรับความหมายนี้ได้เมื่อ Knowledge มี provenance จริง. Positive native นี้ไม่ได้ออก `fixture.q2` และใช้แทน exact fixture identity ไม่ได้. [Resource fixture](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L811) · [Quality transfer](../tests/test_thai_pilot_r36_s2_milestone3.py#L74)

## Frozen S2 และบทบาทของ Evidence

ทวนครบ **91 methods / 402 subtests**, Exit 0. รัน exact payload trace ซ้ำกับ 14 positive methods และ negative-only peer. Trace ราย method ตรงกับ ledger เดิม. ใน 14 methods นี้ S ที่ตรวจได้ระดับ clause ใช้ PERSON/s.010, NEG/s.055 และ QUALITY/s.127 บน STATE [0,8). B ใช้ owned DISCOURSE_BOUNDARY/INDEPENDENT, cue [8,9) และ PARTIAL_ARGUMENT [9,12). Fragment edge เป็น UNKNOWN ไม่มี fragment predicate. Slots มาจาก foundation_knowledge() ใน fixture แต่ไม่มี snapshot binding ใน captured/injected CandidateOwner. Planner เก็บ AssessmentAdmission และให้ exact proof.frame กับ Realizer. S ไม่มี dependency ต่อ THEME หรือ ORIGIN. การมี Reference ใน Runtime ปัจจุบันเป็นเงื่อนไขของ B1/independent focus และ declared references ยังมีผลต่อ grouping. ทั้งสองอย่างต้องแยกจากการใช้ Role เป็น semantic operand. [14 methods, fields และ owner ต่อกรณี](thai-pilot-final-proof-adjudication.md#หลักฐานร่วมที่ตรวจได้ใน-14-methods) · [Current key และ intake](../experiments/thai_pilot/__init__.py#L41) · [Independent focus](../experiments/thai_pilot/sufficiency.py#L21)

| Method หรือกลุ่ม | B1 positive intake / Planner / direct · Realizer | การอ่าน Role ในเส้นทางที่ตรวจ |
| --- | ---: | --- |
| independent_boundary_is_retained, shared_partial_retains_each_proof | 0/1/0 · 1 และ 0/4/0 · 2 | THEME เป็น fragment reference ใน proof owner. S ใช้ slots ใน STATE. |
| foreign_or_incomplete_boundary, equivalent_registered_owners | 4/4/0 · 4 และ 4/2/0 · 2 | Reference อยู่ใน candidate key. Valid cue/owner และ separate polarity claims มี oracles ของตน. Realizer รับ assessment Frame. |
| mutable_nested_evidence | 0/0/2 · 0 | Direct B1 ตรวจ exact Relation และ immutability. S ไม่มี Fragment Role operand. |
| bad_candidate_shape | 16/16/0 · 16 | Intake/selection แยก good owner. Role เป็น metadata ของ fragment. |
| partial_projection_requires_unknown, registered_partial_boundary_is_required | 0/1/0 · 1 และ 0/1/1 · 1 | Projection และ boundary ต้องตรง owner. ไม่มี Role operand ในถ้อยคำ. |
| shared_independent_focus | 0/4/0 · 2 | เก็บ proof ของทั้งสอง owners. Relation เป็น boundary. |
| S2-N06 partial_evidence | 0/1/0 · 1 | Local assessment คง target/NEG. Unknown ที่ทับ assessment มี Frozen CLARIFY oracle แยก. |
| a_fixed_projection | 0/4/0 · 2 | Label THEME/ORIGIN ต่างได้ใน fixture key. Reply ใช้ exact Frame ของ A ทั้งสอง orders. |
| c_stale_or_foreign_binding | 0/1/1 · 0 | Intact direct และ positive peer มี proof. Stale/foreign path งด Realizer. |
| d_arbitration_binds_projection | 2/4/0 · 2 | Headless phrase ทำให้ fixture metadata ต่าง. การเลือก Reply อาศัย explicit owner แม้แชร์ Frame. |
| d_equal_keys_and_values | 0/4/0 · 2 | Equal value ไม่ redirect Frame/owner. S ไม่ใช้ Role. |

รวม 77 positive bare B1 calls. Trace ยืนยัน exact Frame ถึง Realizer 36 calls ใน 12 methods โดยไม่มี receipt ใน 14 methods นี้. Assessment Realizer อ่าน assessor/target/quality/polarity จาก Frame; wire ไม่ส่ง Fragment Reference เป็น operand. **B1 ACCEPTED ไม่ใช่ Role Admission**. P0-F02 ยังเป็น conflict ของ combined B1/Planner สำหรับ bare record (6 failing subtests) แต่การแก้ความหมายของ outcome นั้นเพียงอย่างเดียวยังไม่ปลด Q2. [Realizer source](../experiments/thai_pilot/realization.py#L18) · [P0-F02](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L30) · [Frozen positive B1](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L29)

## Pre-repair RED and Regression

รัน `python3 -B -` กับ unittest + sys.setprofile และ audit hook แบบเดิมบน CPython 3.14.8 / Unicode 16.0.0 / Darwin arm64. Guard hits 0. ตรวจ source path ตั้งแต่ TextView → Lattice → Grammar → registration/B1 → Arbitration/Source Selection → Planner/Realizer ตาม contracts ปัจจุบัน. Session receipt ทวนแยกจาก assertion. [Source audit และ suite scope](thai-pilot-semantic-admission-gate-reconciliation.md#source-audit) · [Delta ก่อนซ่อม](../tests/thai_pilot_semantic_admission_audit.py)

| ชุด | Methods PASS / RED / SKIP | Subtests PASS / RED | Exit |
| --- | ---: | ---: | ---: |
| Frozen S2 ทั้ง 91 รวม Cache Provenance, Nested Grammar, Shared PARTIAL และ multi-frame | 91 / 0 / 0 | 402 / 0 | 0 |
| Q2 focused trace | 1 / 0 / 0 | — | 0 |
| Frozen S1 / Phase 1 | 38 / 1 / 3 | 209 / 0 | 1 |
| R35 | 10 / 0 / 0 | 45 / 0 | 0 |
| Selected Session isolation / Publication | 66 / 0 / 0 | 483 / 0 | 0 |
| Terminal session live | 4 / 0 / 0 | — | 0 |
| Broad Regression | 416 / 8 / 3 | 1813 / 26 | 1 |
| P0 Contract | 7 / 12 / 0 | 42 / 78 | 1 |
| P0 Repair | 3 / 8 / 0 | 37 / 41 | 1 |
| P0 Closure | 3 / 3 / 0 | 20 / 18 | 1 |
| P0 Non-Frozen | 4 / 7 / 0 | 68 / 91 | 1 |
| IPS ที่เลือก | 7 / 7 / 0 | 22 / 13 | 1 |
| PSR Native | 6 / 0 / 0 | 38 / 0 | 0 |
| SAP | 3 / 4 / 0 | 12 / 14 | 1 |

**BASELINE_RED:** S1-A02 และ FGI 7 methods/26 subtests. **SKIP:** S1 typed decoder 3 methods. **Unexpected Failure:** 0 ใน scoped Regression. **Errors:** 0. ทุก Regression/P0/IPS/PSR/SAP outcome และ 14-method trace ตรงกับรอบก่อนใน selection เดียวกัน. SAP-S02 มี 1 method-level failure เพิ่มจาก 14 failed subtests. P0-R03 มี 1 method-level failure เพิ่มจาก 41 failed subtests. ตารางรันซ้ำนี้เป็น pre-repair evidence. Post-repair GREEN ไม่มีผลรันเพราะหยุดที่ contract conflict. [Scope, exclusions และ SAP matrix](thai-pilot-semantic-admission-gate-reconciliation.md#regression-and-risks)

## Foundation Evidence and Remaining Risks

| ชั้น | หลักฐานล่าสุด | งานที่ยังต้องตรวจ |
| --- | --- | --- |
| Source Coverage | SAP-C01 ที่ selected projection ยืนยัน invalid shortening, lost interval, gap และ lexical tail ทั้งสอง order ยังเรียก Realizer. Positive layout split ยัง pass. IPS-A01/FGI-C01 แยก role poisoning กับ invalid rank. | ต้องตรวจ full TextView partition ทั้งก่อน arbitration และก่อน publish; OOV ไม่ต้องมี lexical match. ผลตัด source ที่ทำให้รู้เพิ่มเทียมไม่มีสิทธิ์ชนะ ranking. [Coverage/RAW audit](thai-pilot-semantic-admission-gate-reconciliation.md#source-coverage-and-rawnfc-audit) |
| RAW/NFC component provenance | SAP-U01 สลับ origins ภายใน subject แล้วยังได้ EXACT aggregate และเผยแพร่ทั้งสอง order. IPS-U03 สลับ/ตัด origin ภายใน fragment ยัง RED. Native canonical reorder, shared RAW groups และ legitimate UNAVAILABLE ผ่านในขอบเดิม. | ต้อง resolve component sets จาก original TextView. Bounding span และ EXACT class อย่างเดียวไม่มี authority. |
| Knowledge Snapshot | Native 2×2 valency/complement ผ่าน 8 arms โดยใช้ Python เดิม. Lattice/Grammar ใช้ caller snapshot ถูกตัว. 12 B1 positive calls (รวม preflight/Planner) ยังไม่มี snapshot handle. Foreign edge และ snapshot-denied replay ยังตอบบน Runtime เดิม. | ต้องผูก S/R ด้วย snapshot ที่เกิดจริง. Q2/legacy ingress คือ blocker ของ strict gate. [Snapshot audit](thai-pilot-semantic-admission-gate-reconciliation.md#knowledge-snapshot-provenance-audit) |
| B และ S retention | Moved exact-owned punctuation ถูกกันทั้งสอง order. ถอน Relation ให้ MISSING_RELATION/ABSTAIN และ Realizer 0 แต่ S ที่ clause check พบไม่อยู่ในผลรวม. | แยก S/R/B outcomes, explicit dependency และ assertion permission. ห้ามยอมให้ใส่ legacy diagnostic basis แทน proof. |
| Native role-free | Public Analyzer ให้ UNSUPPORTED/COMPLETE และ Realizer 0 สำหรับ «เขาไม่ดี. ซซซ» และ «ซซซ. เขาไม่ดี» รวม LF/CRLF blank-line probes. Licensed READ/OOV slot ยัง PARTIAL/ACK ทั้งสอง order. | Role-free native positive: **NOT_VERIFIED**. OOV ที่ไม่มี R ต้องมี authorized structural B และ trusted S ก่อนเผยแพร่. |
| Resource-only และ regressions | PSR-K01, Native 2×2, R35, Frozen LINK/QUALITY และ Q2 RAM contrast ให้หลักฐานการถ่ายโอนในขอบที่ตรวจ. Native two-typed-frame ยัง ABSTAIN และเก็บสอง admissions. Session full/short write คง receipt semantics. | Post-repair cache/graph/recovery, selected owner, proof-bearing Reply และ multi-frame ต้องรันซ้ำหลัง Owner อนุมัติ. |

## Owner Decision

**ขออนุมัติเปลี่ยน trusted setup ของ Frozen witnesses ในงานแยก โดยรักษา assertions ของความหมาย, exact identity และผลตอบเดิม.** ให้ Fixture รับ quality Entry จาก snapshot ที่ compile ใน RAM และสร้าง Candidate ผ่าน authorized ingress. แขน Q2 ที่ต้องใช้ exact Entry ก็อ้างถึง Entry instance ที่ snapshot ออกให้จริง. สำหรับ bare-fragment positives ให้ตัดสินเกณฑ์ B ที่มีหลักฐานอิสระและคง source/coordinate semantics. แยก P0-F02 role denial ออกจาก outcome ของ S และ publication โดยไม่ลดมาตรฐาน evidence. ไม่มีกติกาเฉพาะคำหรือ test ID.

ถ้า Owner คง Frozen setup เดิมและ strict S provenance พร้อมกัน Q2 ไม่มีหลักฐานให้ผ่าน gate จึงยังติด **CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION**. งานรอบนี้ไม่ใช้ compatibility bypass และไม่เพิ่ม authority ให้ Entry จาก diagnostic หรือ capture. TASK-022 ยัง unchecked.

## NOT TESTED and Closing Gate

Post-repair Runtime, native role-free positive, proof-bearing Reply/ticket, Owner Full Suite, remote CI/Merge, clean clone, Linux/Windows/mobile, performance, human และ held-out evaluation ยัง NOT_TESTED. Full Suite มี Development Runner ที่ใช้ Git. การตรวจในรอบนี้ใช้ scoped regression เท่านั้น. [Full Suite](../scripts/run_tests.py) · [Development Runner](../scripts/development_runner.py)

- **Source integrity** · ตรวจ path, mode และ SHA-256 จากก่อนเริ่มงาน 349 entries. ตรง 345 entries รวม Runtime, Production, Knowledge Resources, Frozen tests, Expected Results และ CI. เปลี่ยน DESIGN, README, Behavioral Contract และ Frozen matrix note. เพิ่มรายงานนี้หนึ่งไฟล์และไม่มี entry หาย. ไม่มีการใช้ Git หรือเข้าถึง private paths.
- **Documentation / Architecture review** · ตรวจ 10 Markdown files, 855 local links/anchors, 91 Frozen source anchors, 14 focus rows, 6 Mermaid flowcharts/100 edges แบบ static. Current diagrams ตรงเส้นทางที่ inspect. Mermaid rendered view ยัง NOT_TESTED.
- **README and Session smoke** · Bash syntax ผ่าน 3 blocks, Python examples ผ่าน 3 รายการ, independent/OOV boundary probes ผ่าน 4 cases. `python3.14 --version` คืน 3.14.8. `PIP_DISABLE_PIP_VERSION_CHECK=1 .venv/bin/python -B -m pip check` คืน `No broken requirements found`. `.venv/bin/python -B -m unittest -q tests.terminal_session_live` ผ่าน 4/4. Exit 0 ในทุกคำสั่งขอบนี้.
