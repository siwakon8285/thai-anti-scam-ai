# TASK-022 · P0 Gate & Frozen S2 Compatibility Audit

**`P0_FROZEN_COMPATIBILITY_NEEDS_REVISION` · `NEEDS_OWNER_DECISION`** · `feat/v0.1-contextual-conversation`

ตรวจ Frozen S2 ครบ 13 ไฟล์และลง Matrix ครบ 91 test methods. Replay บน Runtime ปัจจุบันผ่าน 91/91 methods และ 402/402 subtests. เมื่อเทียบ oracle กับ P0 Gate ที่เสนอ พบ **14 methods ที่ต้องการให้ B1 รับ typed partial control ที่ไม่มี predicate**. ข้อผูกพันนี้ขัดกับ P0 Role Authority ที่ต้องปฏิเสธ record เดียวกัน. ผล replay จึงยืนยัน baseline สำหรับ audit ส่วนการอนุมัติ Runtime ยังต้องให้ Owner กับ ChatGPT ตรวจรับ. [Call-site Inventory และ Compatibility Matrix](thai-pilot-r36-s2-p0-frozen-compatibility-matrix.md)

## Call-site Inventory และตำแหน่ง Gate

| ชั้น | จุดตรวจและผลจาก source |
| --- | --- |
| Coordinate / lexical | `view()` และ `TextView.span()` สร้าง RAW/NFC, component positions และ mapping kinds. `parse()`, `_sequence()` และ `_unresolved_argument()` ใช้ lexical path และ permission ตาม construction. พิกัดที่ถูกต้องยังไม่ให้สิทธิ์ Role |
| Candidate registration / Arbitration | `_registered_reading()` สร้าง owner จาก origin/path แล้วตรวจ shape และ assessment gate. `_remember_reading()` เก็บ owner ที่ผ่านและรวม semantic keys. rank ของ partial ใช้ผลรวมความยาว unknown. Frozen controls บางกลุ่ม capture registry โดยตรงเพื่อเข้า handoff |
| B1 admission / Source Selection | `AnalysisSources.select()` กับ `SourceSelection.owner_issue()` ตรวจ owner/Analysis/Turn. `admit_assessment()` ตรวจ typed Frame และ `_clause_relations()` ตรวจ cue/endpoints และ Reference containment/identity. B1 ปัจจุบันยังใช้ Reference ที่ไม่มี predicate ได้ และยังไม่มี snapshot-bound fragment trace |
| Planner / Realizer | `_result()` ส่ง Analysis Verdict กับ selection. `_plan_independent_assessment()` ทวน projected owner และ B1 ต่อ candidate ที่ใช้. `assessment_clause()` เรียบเรียงหลังรับ proof. ถ้า gate เปลี่ยนเฉพาะ Planner การรับ B ก่อน rank ยังอาจทำให้ทางอ่านที่ถูกต้องหาย |

ใช้ `python3 -B -` กับ guarded `unittest` และ `sys.setprofile` ตรวจ call sites ของ Runtime จริง 91 methods, 402 subtests, Exit `0`. Profile แยก actual grouping จากการเรียก semantic key ในเทสต์ และแยกทะเบียนจากการ capture ที่ seam. Matrix ระบุ public, injected, synthetic, legacy, typed independent และ coordinate assertion ตามแขนที่ใช้หลักฐาน. [TextView](../experiments/thai_pilot/orthography.py#L54) · [Grammar licensing](../experiments/thai_pilot/grammar.py#L1022) · [Registration](../experiments/thai_pilot/__init__.py#L65) · [Owner selection](../experiments/thai_pilot/source_binding.py#L82) · [B1](../experiments/thai_pilot/assessment_binding.py#L352) · [Planner](../experiments/thai_pilot/planner.py#L382)

## Frozen Contract Conflict

`partial_reading()` และ inline S2-N06 ใช้ source «เขาไม่ดี.ซซซ». `[9,12)` เป็น EXACT และมี UNKNOWN edge เท่านั้น. `THEME` มาจาก declared Role. Shared PARTIAL มีแขนเปลี่ยน label เป็น `ORIGIN` ด้วย. Probe อ่าน source เดิมและส่ง record ผ่าน Registry/B1/Planner จริง. ทั้งสอง Role ได้ `PARTIAL/ACKNOWLEDGE_SCOPED`, B1 `ACCEPTED` และ Realizer 1 ครั้งบน Runtime ปัจจุบัน. Public input เดิมตามเส้นทางปกติเป็น `UNSUPPORTED/COMPLETE` พร้อม unknown `[9,12)`. Probes Exit `0`. [Frozen fixture](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L20) · [Frozen positive assertion](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L60) · [S2-N06](../tests/test_thai_pilot_r36_s2_phase1.py#L547) · [P0 Role Authority](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#role-authority-mapping)

| Frozen module | จำนวน methods ที่มีข้อขัดแย้งตรง | สิ่งที่ Frozen oracle ต้องให้คงไว้ |
| --- | ---: | --- |
| Evidence Repair | 2 | Owner proof และ assertion ของ standalone/selected shared partial |
| Final Integrity | 3 | Bare-THEME positive ชนะ foreign/missing cue, equivalent owners, immutable repeated proof |
| Partial/Multiframe | 4 | Direct B1 positive, intact handoff, shared assertion และ shape-mutation competition |
| Phase 1 | 1 | S2-N06 positive คง `PARTIAL`, `[9,12)` และ PQ/bound owner |
| Shared Partial Ownership | 4 | Fixed projection, intact B1, equal-key owner และ shared arbitration projection |

Profile พบ B1 รับ fragment ที่ไม่มี predicate ใน 15 methods. ใน 14 methods ตาราง Frozen oracle ต้องการผล positive นั้น. Method ที่ 15 คือ `test_e_rejects_projection_evidence_with_the_actual_b1_reason` ซึ่งกำหนดผล nonassertion และ reason ของการปฏิเสธ. การรับ peer ระหว่างตรวจเป็นพฤติกรรมภายในที่ method ไม่ได้กำหนด. ตารางแยก method นี้ออกจาก CONTRACT_CONFLICT และระบุความเสี่ยงเรื่อง guard precedence. [Exact negative oracle](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L172) · [Matrix ราย method](thai-pilot-r36-s2-p0-frozen-compatibility-matrix.md)

Positive controls ที่มี predicate จริงเป็นอีกกลุ่ม. Public GC-C01/J01/J03, Milestone 3 และ lexical sequence probes มี head, role, argument และ cue ที่ตรวจย้อนกลับได้. ส่วน stitched `typed_partial()` มี lexical MOVE และ argument ในช่วงจริง แต่ registry/handoff ที่ใช้ใน Frozen ยังขาด trusted snapshot context. เหล่านี้จัดเป็น MISSING_EVIDENCE ใน dimension K และต้องประเมินใหม่เมื่อมี trace. [Stitched fixture](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L117) · [Genuine lexical controls](../tests/test_thai_pilot_r36_s2_milestone3.py#L61)

## Coordinate, Legacy และ Typed Assessment Strategy

- **Coordinate contract** รักษา RAW/NFC ของ «ซซซ» `[9,12)` และ Exact mapping และแยกการทวน source positions จาก semantic permission. NF-F01 ยืนยันพิกัดล้วน. Oracle เก่าที่รวมพิกัดกับ successful B1 ยังขัดกันแม้เพิ่ม coordinate-only test แยก.
- **Legacy partial** เก็บ output/diagnostic envelope ตาม route เดิม และจัดประเภท cue/unknown ใน coverage inventory ตาม Source จริง. Probe «ผมไปร้านกาแฟมา. เขาเป็นครู» ได้ `PARTIAL/COMPLETE`, unknown `[0,15)`, cue `[14,15)`, `ACKNOWLEDGE_ENTITY` และไม่มี typed assessment proof. คู่ typed «ผมไปร้านกาแฟมา. เขาไม่ดี» ได้ unknown `[0,14)` และ `ACKNOWLEDGE_SCOPED`. การเก็บพิกัด legacy กับการตรวจ typed operand จึงอยู่คนละข้อผูกพัน.
- **Typed independent assessment** ใช้ construction, owner และ snapshot จริงเป็นเกณฑ์เดียวกันทั้ง intake และ B1 ที่ handoff. Guard shape/owner/Relation เดิมยังมีหน้าที่ก่อนออก proof. คง exact negative reason เมื่อเหตุเดิมเป็นตัวตัดสิน. ตรวจ whole-source coverage ก่อน ranking และคง Analysis Verdict เมื่อ Plan ปฏิเสธ.
- **Owner decision** Frozen synthetic positives ใช้ `AssessedFrame`, `PARTIAL_ARGUMENT`, `DISCOURSE_BOUNDARY/INDEPENDENT` และ B1 เดียวกับขอบที่เสนอ. การแยก legacy route ตาม construction ไม่ทำให้ synthetic positives เหล่านี้ย้ายออกจาก typed contract ได้. ภายใต้ข้อกำหนดให้คง Frozen assertions ทั้งหมดและใช้ P0 โดยเสมอกัน ทั้งสองผลอยู่ร่วมกันไม่ได้. ให้คง Gate เป็น Proposed จนมี compatibility contract ที่ Owner ตรวจรับ. สัญญานั้นต้องรักษา Coordinate Oracle และ semantic authority โดยไม่ใช้ Fixture/Test ID เป็นเงื่อนไข.

[Legacy/typed span contract](../docs/thai-pilot-r36-s2-grammar-composition-contract.md#partial-understanding-and-boundaries) · [Frozen coordinate and ownership oracles](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#frozen-s2-coordinate-และ-ownership-oracles)

## Non-Frozen RED Classification และ Root Cause

ตรวจ parameters และ assertion path ของ **91 failing subtests** จาก Non-Frozen Fixture Delta. จำนวนด้านล่างเป็น observations รายแขน. คอลัมน์ Intake นับ AB, BA และ unopposed ของ mutation เดียวกันแยก observation. เกณฑ์ `CONFIRMED` หมายถึงตรวจพบช่องว่างที่ seam ที่รันและระบุได้ว่าหลักฐานใดเปลี่ยน.

| กลุ่ม | Test ID / mutation | B1 | Intake | Handoff | Trace | RED | สถานะและเหตุ |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Borrowed Predicate Authority | NF-A03 · equal-valued head จากอีก Analysis | 3 | 9 | 0 | 0 | 12 | CONFIRMED · ไม่มี predicate identity check เทียบ trusted authority path |
| Nested Argument Ownership | NF-A04 · foreign nominal constituent | 3 | 9 | 0 | 0 | 12 | CONFIRMED · shape/Reference checks ยังไม่ทวน nested Lexeme owner |
| Incomplete Source Coverage | NF-C15 · gap | 2 | 6 | 0 | 0 | 8 | CONFIRMED · unknown containment รับ gap ในสองทิศ |
| Incomplete Source Coverage | NF-C15 · truncated | 2 | 6 | 0 | 0 | 8 | CONFIRMED · ยอมให้ช่วงสั้นกว่าครอบ content ไม่ครบ |
| Incomplete Source Coverage | NF-C16 · unassigned UNKNOWN นอก Act | 0 | 2 | 0 | 0 | 2 | CONFIRMED · ไม่มี whole-TextView coverage ให้ปฏิเสธ |
| Snapshot Trace | NF-R06 · active proof resolve six paths ไม่ได้ | 0 | 0 | 0 | 4 | 4 | CONFIRMED · Runtime proof ยังไม่มี paths |
| Other · Role licensing | NF-A02 · mismatched Role | 3 | 9 | 0 | 0 | 12 | CONFIRMED · B1 เช็ก Reference geometry แทนการทวน Role กับ construction |
| Other · Missing predicate | NF-A03 · predicate เปลี่ยนเป็น UNKNOWN | 3 | 9 | 0 | 0 | 12 | CONFIRMED · lexical position เดิมยังผ่านแม้ไม่มี head ให้สิทธิ์ |
| Other · Incomplete argument | NF-A04 · direct Reference มีเพียง prefix | 3 | 9 | 0 | 0 | 12 | CONFIRMED · มีอย่างน้อยหนึ่ง owned piece จึงผ่านแม้ argument slice ไม่ครบ |
| Other · Missing snapshot binding | NF-A06 · owner ถูก capture ใหม่โดยไม่มี snapshot | 3 | 3 | 3 | 0 | 9 | CONFIRMED · Origin ตรวจ view/turn ได้ แต่ยังไม่มี snapshot authority ให้ตรวจ |
| **รวม Delta** | | **22** | **62** | **3** | **4** | **91** | ทุก RED จำแนกได้ตาม tested seam |

**ยังต้องตรวจเพิ่ม** หลังมี Runtime ที่อนุมัติ ได้แก่ natural parser/recovery สามารถสร้าง bad path เองได้หรือไม่, การทวน provenance เมื่อใช้ clause cache/graph reroute และผลของ gate ต่อ exact reason ใน mixed negative fixtures. Audited seams ฉีด Candidate/paths ตาม test contract. ผลเหล่านี้ยังไม่ยืนยัน failure ที่เกิดจาก native parsing. [Non-Frozen test source](../tests/test_thai_pilot_r36_s2_p0_nonfrozen_fixtures.py)

## Snapshot Trace Analysis

Probe ใช้ bundled `READ/s.025` ใน foundation snapshot A และ B ที่ถอนเฉพาะ READ complements 7 แถวใน RAM. `Entry` ของ «อ่าน» ค่าเท่ากันและ valency `("ACTOR", "THEME")` เท่ากัน. Snapshot A SHA-256 `223b877970e46fd36ba1eeae69c16b4f3c963541472bef5a7d8c67cb3a59bbc4`. B `6579bdbf7bbf6bd4479b14d5c9794f1fbc35c90f4499ad6bd06fdee3b3c1f787`. ไม่มีการแก้ resource files.

| สิ่งที่ตรวจ | หลักฐานและผล |
| --- | --- |
| Snapshot Identity | Public Grammar ใช้ snapshot ที่ผู้เรียกส่งจริง. A ให้ PARTIAL/THEME และ B เป็น UNSUPPORTED ทั้งสองลำดับ clause. B1 proof ยัง resolve digest เจ้าของไม่ได้ |
| Predicate License และ Valency | «อ่าน» grounded ทั้งสองชุดและไม่มี THEME_REQUIRED. Head เป็น Entry instance ของ snapshot ตาม lattice จริง |
| Complement License | A มี READ complement licensing ส่วน B ไม่มี. สร้าง injected replay บน lattice ของ B ใหม่โดยผูก Entry และ Argument Evidence จาก B ไม่ยืม active Entry |
| Candidate Owner และ Evidence Provenance | Runtime registration ของ B ยังรับ injected role claim และส่ง proof ที่ชี้ owner ของ B. Plan ตอบ ACKNOWLEDGE_SCOPED และ Realizer 1 ครั้งทั้งสองทิศ. Owner identity เพียงอย่างเดียวจึงรับรองสิทธิ์จาก snapshot ไม่ได้ |

ผล A/B native ยืนยันการบังคับ license **ใน Grammar**. ผล injected replay ระบุช่องว่างที่ intake/B1. Probe Exit 0. B1 trace ของ A ขาดทั้งหก paths ตาม NF-R06. R03 คง **Expected RED ระดับ method** ใน Contract Repair. Harness อ่าน proof จริงและไม่ได้แทน snapshot binding. [Snapshot trace contract](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#knowledge-snapshot-binding) · [R03](../tests/test_thai_pilot_r36_s2_p0_contract_repair.py#L273) · [NF-R06](../tests/test_thai_pilot_r36_s2_p0_nonfrozen_fixtures.py#L374)

## Regression Baseline

CPython 3.14.8 / Darwin arm64. รันแยกด้วย `python3 -B -` และ guarded `unittest` ที่ปิด subprocess, network, file writes และ private paths. Broad ใช้ selection เดิมและไม่นับ P0 สี่ modules. Frozen รันเก้า modules โดยตรง. ทุกชุดมี Fixture Errors และ Test Errors 0.

| ชุด | Methods | Subtests PASS / RED | Exit |
| --- | --- | ---: | ---: |
| Non-Frozen Fixture Delta | 11 · 4 ผ่าน, 7 มี RED | 68 / 91 | 1 |
| P0 เดิม | 19 · 7 ผ่าน, 12 มี RED | 42 / 78 | 1 |
| Contract Repair | 11 · 3 ผ่าน, 8 มี RED รวม R03 ระดับ method | 37 / 41 | 1 |
| Contract Closure | 6 · 3 ผ่าน, 3 มี RED | 20 / 18 | 1 |
| Broad Regression | 441 · 430 ผ่าน, RED เดิม 8, skips เดิม 3 | 1,859 / 26 | 1 |
| Frozen S2 | 91/91 ผ่าน, Skip 0 | 402 / 0 | 0 |

FGI-L01 2, FGI-L02 6, FGI-C01 4, FGI-M01 2, FGI-O01 2, FGI-A01 8 และ FGI-P01 2 failing subtests ตรง baseline เดิม. Frozen S1-A02 คง RED ระดับ method เพราะ search cap ทิ้ง local evidence. S01–S03 คง typed decoder skips เดิมสามรายการ. R03 และ Non-Frozen trace RED แยกจาก baseline. [Baseline mapping](thai-pilot-r36-s2-p0-contract-repair.md#regression-baseline-mapping)

## Remaining Risks

Runtime ใหม่ยัง `NOT_TESTED`. ต้องตัดสินข้อขัดแย้ง 14 methods ก่อนรับ scope การแก้ Runtime และทวน trusted snapshot carrier, failure precedence, lexical recovery/graph callers, legacy diagnostics และ repeated Shared PARTIAL แยก. Human Surface Evaluation, held-out, Phase 2, Linux/Windows, Remote CI และ Owner Full Suite ที่รวม Git-dependent Development Runner ยัง `NOT_TESTED`.

## Change Integrity

- **Source integrity** · `python3 -B -` เทียบ path, mode และ SHA-256 หรือ symlink target ก่อน/หลัง Exit `0`. จาก 336 รายการเดิม ตรงกัน 335 รายการ รวม Runtime, Production, Knowledge Resources, tests/Expected Results ทั้งหมด, README, pins, datasets และ CI. แก้ DESIGN เฉพาะดัชนีและประวัติ เพิ่ม audit กับ matrix. ไม่มีไฟล์เดิมถูกลบ. Protected manifest SHA-256 `10632169223892d9e07db7540d8129131e35743e7435b2ed3bd99e771a8aea03`. Frozen S2 manifest 13 ไฟล์ก่อน/หลังตรงกันที่ `4a38efec9fdfd47cfb5f75b2be0f48e81770838f42805c1521b34e2749eb45f8`. ย้อนส่วนเพิ่มของ DESIGN ได้ digest ก่อนงานตรงกัน.
- **Matrix integrity** · `python3 -B -` เทียบ source anchor กับ AST และ current profile. ได้ 91/91 methods ที่ไม่ซ้ำ, 7 dimensions และ 14 CONTRACT_CONFLICT rows, Exit `0`. Matrix SHA-256 `3aac619b213ffe6927a5503188a1ce0e1599ee1af3a117f7768e5e4e3ce2be33`.
- **Closing Gate** · `python3 -B -` ตรวจเอกสาร 16 ไฟล์, ลิงก์ 760 จุด (712 local targets/anchors), UTF-8, fences, trailing whitespace 0, Bash syntax 3 blocks, Python AST 4 ไฟล์ และ Mermaid flowcharts 9 แผนภาพ / 118 ลูกศรแบบ static, Exit `0`. เทียบ current diagram กับ Runtime และระบุ Gate เป็น Proposed. README Python examples 3 รายการและ independent clause 2 ทิศผ่าน Exit `0`. `python3.14 --version` ได้ 3.14.8 และ `./.venv/bin/python -B -m pip check` ได้ `No broken requirements found`, Exit `0`.
