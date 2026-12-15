# TASK-022-R36-S2 — Phase 1 Partial Admission & Multi-frame Integrity Repair

## สัญญาก่อนแก้ Runtime

อ้าง Final Phase 1 Evidence Integrity Verification ที่ Owner ส่งในบทสนทนา. รักษา direct preview ของ Frozen S1, direct clause projection ของ N06, independent/shared focus ของ R35 และการแยก Analysis Verdict จาก Plan. [Behavioral Contract](../docs/thai-pilot-r36-s2-contract.md) · [Final Test Matrix](../docs/thai-pilot-r36-s2-test-matrix.md) · [ผลรอบก่อน](thai-pilot-r36-s2-phase1-final-integrity.md)

| ช่องที่หลุด | ต้นเหตุและ invariant ที่ตรึง |
| --- | --- |
| PARTIAL | Proposal เคยกำหนดเองว่า boundary จำเป็นหรือไม่ และ Planner ใช้ `unknown` ของ projection เป็นเงื่อนไขเข้า partial route. กำหนดให้ resolve independent focus จาก Candidate ของ owner ที่ถูกเลือก. B1 ต้องใช้ boundary ตามทะเบียน รวม endpoints และ cue ที่ย้อนถึงเจ้าของนั้น. Projection ที่ละ unknown หรือ dependency งดสรุปโดยคง Analysis Verdict. Shared focus ใช้ proof แยกตาม owner. |
| Candidate shape | Shape ที่ immutable อาจยังผิด เช่น `Act.span=None`. ตรวจโครงสร้างและพิกัดก่อน unpack, dereference, independent focus และ semantic grouping. แยกเหตุผิดรูปจากหลักฐานไม่ครบและผิดเจ้าของ. Candidate ที่ปฏิเสธไม่ตัดสิทธิ์ Candidate ที่ถูกต้อง. |
| Multi-frame | Guard เดิมครอบคลุมแผนหนึ่ง Frame บางทาง. ตรวจ Frame ที่จำเป็นจาก owner selection แล้วเทียบ identity กับ projection ทุกขนาด. การลดหรือลบ typed Frame ไม่ลดขอบการตรวจ. เก็บ proof ของ Frame ที่ผ่าน และให้แผน `ABSTAIN` เมื่อแผนขาดหลักฐานหรือประกอบอย่างปลอดภัยไม่ได้. Direct clause projection ที่ระบุ focus แยกตั้งแต่ selection ยังคงสัญญา N06. |

การควบคุมแบบ test-first ใช้ Candidate ที่ประกอบจาก lexical slots และ fixtures เดิม เปลี่ยน owner, projection, span หรือ dependency ทีละอย่าง. ตรวจสองลำดับและทั้ง positive/negative controls. ไม่เปลี่ยน licensing หรือ grammar ของข้อความ. ใช้แค่แหล่งที่อยู่ใน repository ตามขอบ offline ของ Owner. การอ่าน reference ภายนอกและ Resource-only Transfer เพิ่มเป็น `NOT_TESTED` ในงานซ่อมกลไกขอบนี้.

## Test-first RED

`python3 -B -` โหลด `tests.test_thai_pilot_r36_s2_partial_multiframe` ด้วย guarded `unittest`. ก่อนแก้ Runtime ได้ Exit `1`. Methods 7 รายการ · PASS 1, FAIL 4, SKIP 0, ERROR 2. Subtests 44 รายการ · PASS 29, FAIL 9, SKIP 0, ERROR 6. Error ระดับ method เพิ่มอีกหนึ่งรายการจากกรณี Candidate ผิดรูปทั้งหมด. [Supplementary tests](../tests/test_thai_pilot_r36_s2_partial_multiframe.py)

การรันหลังแก้ครั้งแรกพบ `KeyError` จาก fixture ของกรณีผิดรูปทั้งหมดที่แทน lattice ด้วย dict ว่าง. ปรับให้กรณีนี้ใช้ lattice จริงและฉีดเฉพาะผล Grammar โดยคง assertions เดิม. การตรวจเพิ่มกับ legacy Candidate พบ reference ที่มี mutable role ทำให้ semantic key hash ไม่ได้. Test ใหม่ก่อนแก้ส่วนนี้จบ Exit `1` ด้วย 1 method ERROR และ 2 subtest errors ทั้งสองลำดับ.

พบช่องต่อเนื่องสองแห่งและบันทึก RED แยกก่อนปิดแต่ละช่อง. เมื่อ projection มี `None` แทน Frame เกิด `AttributeError` ก่อน B1 (Exit `1`, 1 method ERROR, 4 subtests แบ่งเป็น PASS 3 และ ERROR 1). เมื่อละทะเบียนและส่ง untyped projection ของ Candidate ที่มี assessment ระบบออก `ACKNOWLEDGE_SCOPED` พร้อม legacy basis (Exit `1`, 1 method FAIL, 0 subtests).

RED รอบแรกเกิดจาก independent boundary ที่เสนอไม่ครบ 2 กรณี, unknown ที่หายหรือเปลี่ยน 3 กรณี, projection ที่ตัด assessment 4 กรณี และ span ผิดรูปที่ทำให้ Runtime ล้ม 6 subtests กับ 1 method. การรักษา shared focus จากสอง owner ผ่านตั้งแต่รอบ RED และยังตรวจเป็น positive control.

## Data flow และหลักฐานหลังแก้

```mermaid
flowchart TD
    subgraph Before["ก่อนแก้"]
        B1["Candidate owner · ลงทะเบียนทางอ่าน"] --> B2["Focus and grouping · อ่าน span ก่อนพบ guard"]
        B2 --> B3["Planner projection · ใช้ unknown และ Frame ที่ได้รับ"]
        B3 --> B4["Admission บางเส้นทาง หรือ legacy fallback"]
    end
    subgraph After["หลังแก้"]
        A1["Candidate owner · ผูก Grammar records เข้ากับ Analysis"] --> A2["Structure and evidence validation · ตรวจพิกัดและ B1 ก่อนจัดกลุ่ม"]
        A2 --> A3["Arbitration and Source Selection · ตรวจดัชนีและขอบที่ลงทะเบียน"]
        A3 -->|PARTIAL| A4["Independent focus · คืน Frame และ boundary ของ owner เดิม"]
        A3 -->|SUPPORTED| A5["Frame completeness · เทียบ projection กับขอบที่เลือก"]
        A4 --> A6["B1 · ตรวจ Frame, Relation, endpoint Acts และ cue"]
        A5 --> A6
        A6 -->|assertion ที่ compose ได้| A7["Typed proof and basis · ส่ง Frame ที่รับแล้วให้ Realizer"]
        A6 -->|ขาดหลักฐานหรือ compose ไม่ได้| A8["ABSTAIN · คง Verdict และเก็บ proof ที่รับแล้ว"]
    end
```

| กลไก | หลักฐานจากซอร์สและการทดสอบ |
| --- | --- |
| PARTIAL admission | `SourceSelection.independent_assessment()` คืน focus จาก Candidate ในทะเบียน. `admit_assessment()` ใช้ `candidate.unknown` ของ owner เป็นตัวกำหนด dependency จึงตรวจ exact boundary แม้ลบ Relation และ marker ออกจาก proposal. B1 ตรวจ object identity ของ Relation, endpoint Acts และ cue จาก lexical path ด้วยกลไกเดิม. Planner เข้ากิ่ง PARTIAL จาก Verdict แล้วเทียบ unknown กับ Candidate ก่อน realize. Fixture ที่มี typed assessment, boundary และ unknown สมบูรณ์ใช้ Realizer หนึ่งครั้ง. Shared focus ทั้งสองลำดับมี proof แยกตามเจ้าของ. Projection ที่เสียหลักฐานไม่เรียก Realizer. [Source Selection](../experiments/thai_pilot/source_binding.py) · [B1](../experiments/thai_pilot/assessment_binding.py) · [Planner](../experiments/thai_pilot/planner.py) |
| Candidate validation | `_registered_reading()` ใช้ `candidate_structure_issue()` ก่อนให้ทางอ่านเข้าสู่ exact/recovery/graph grouping. ตรวจชนิดและขอบของ spans, พิกัด RAW/NFC, รูปร่างของ Frame/Act/Relation, endpoint indices และหลักฐานซ้อนก่อน dereference หรือ hash. Guard ของ B1 ตรวจความไม่เปลี่ยนแปลงและความเป็นเจ้าของแยกจาก shape. กรณีผิดรูปทั้งหมดให้ `UNSUPPORTED` พร้อม issue เช่น `INVALID_ACT_SPAN`. สองลำดับผสมยังได้ Frame และ proof ของ Candidate ที่ถูกต้อง. [Analyzer](../experiments/thai_pilot/__init__.py) · [Model](../experiments/thai_pilot/model.py) · [Sufficiency](../experiments/thai_pilot/sufficiency.py) |
| Multi-frame | `_plan_supported_assessments()` เทียบ Frame ตาม identity กับ typed scope ของ Source Selection ทุกจำนวน. Focus ที่ระบุเจาะจงต้องเป็น Frame ของ Candidate ที่ครบและเลือกแล้ว. Missing, duplicate หรือ foreign Frame ไม่สร้าง assertion. กรณีสองหรือสาม Frame ที่ผ่าน B1 ทุกตัวคง `SUPPORTED` และ `ABSTAIN` เพราะยังไม่ประกอบ composite assessment. `Plan.basis` ของ assertion หนึ่งกรอบใช้ paths ของ proof. `Plan.basis` ของ abstention ว่าง และ paths ยัง resolve แยกใน proof ของแต่ละ Frame ที่ผ่าน. Composite ที่ไม่เกี่ยวกับ assessment ใช้เส้นทางเดิม. [Planner](../experiments/thai_pilot/planner.py) · [Tests](../tests/test_thai_pilot_r36_s2_partial_multiframe.py) |

## Test contract integrity

ผลย้อนหลังของ Final Integrity Repair มาจาก RED เดิม Exit `1`, 39 subtests แบ่งเป็น PASS 15, FAIL 17 และ ERROR 7. ตารางนี้จำแนก 7 errors จาก traceback เดิม. ผลปัจจุบันอยู่ในตาราง GREEN ด้านล่าง. [รายงานรอบก่อน](thai-pilot-r36-s2-phase1-final-integrity.md#test-first-red)

| ประเภท | จำนวน | สิ่งที่ผิดและวิธีตรวจปัจจุบัน |
| --- | ---: | --- |
| Runtime `IndexError` | 2 | `(0,)` บน Candidate set ว่าง และ `(2,)` บน Candidate set 2 รายการ. ตรวจชนิดและขอบก่อน index. |
| Runtime `TypeError` | 3 | `(0.0,)`, `("0",)` และ `None` เคยผ่านถึง indexing หรือ iteration. สัญญาต้องเป็น tuple ของ `int` จริงและตรวจทุกค่าก่อนเลือก. |
| Test observation `AttributeError` | 2 | ทั้งสอง permutation อ่าน `equivalent_groups` โดยตรงก่อนที่ record นี้จะมีอยู่. การจัดเก็บกลุ่มเป็นรายละเอียดภายใน. เทสต์ปัจจุบันสังเกต owner ที่ลงทะเบียนจริง, ตรวจ exact Frame/Relation/lexical path ของทั้งสอง owner, ตรวจ proof ของ owner ที่ถูกเลือก และทดสอบว่า equivalent owner ที่ไม่ได้เลือกไม่มีสิทธิ์เลือกหรือยืม proof. ผลทางความหมายและ assertions เรื่องเจ้าของยังอยู่. |

ปรับเฉพาะ setup ของเทสต์ S2 ที่เคยเจาะ direct clause เดียวจากหลาย Frame ให้ส่ง exact `assessment_focus` ตอน Source Selection และเปลี่ยนวิธีสังเกตทะเบียนตามตาราง. N06 ยังมี positive control ของ direct focus ที่ตั้งใจเลือก และเทสต์ใหม่ตรึงว่า default projection ลด Frame โดยพลการไม่ได้. Frozen S1, S1 Grammar, Frozen R35, S1 oracle และ R36-S2 Contract/Matrix ตรง SHA-256 ก่อนแก้. [S2 Phase 1](../tests/test_thai_pilot_r36_s2_phase1.py) · [Repair](../tests/test_thai_pilot_r36_s2_evidence_repair.py) · [Final Integrity](../tests/test_thai_pilot_r36_s2_final_integrity.py)

## GREEN และ Regression

รันทุกแถวใหม่บน CPython 3.14.8 / macOS 27.2.1 arm64. ใช้ `python3 -B -` กับ `unittest.defaultTestLoader.loadTestsFromNames` จาก repository root. Guard ของชุดหลักปิดการเขียนไฟล์ การเริ่ม process และเครือข่าย. ตัวเลขแต่ละช่องเรียง PASS / FAIL / SKIP / ERROR. ถ้า method มีทั้ง failure และ error นับ method ใน ERROR โดยยังนับ subtest แยกตามผลจริง.

| ชุด | Methods | Subtests | Exit |
| --- | ---: | ---: | ---: |
| R36-S2 Phase 1 เดิมทั้ง 5 IDs | 13 / 0 / 0 / 0 | 29 / 0 / 0 / 0 | 0 |
| Phase 1 Evidence Integrity Repair | 13 / 0 / 0 / 0 | 46 / 0 / 0 / 0 | 0 |
| Final Integrity Repair | 9 / 0 / 0 / 0 | 41 / 0 / 0 / 0 | 0 |
| Partial Admission, Candidate Shape, Multi-frame Integrity | 9 / 0 / 0 / 0 | 47 / 0 / 0 / 0 | 0 |
| Frozen S1 | 29 / 1 / 3 / 0 | 177 / 0 / 0 / 0 | 1 |
| S1 Grammar | 9 / 0 / 0 / 0 | 32 / 0 / 0 / 0 | 0 |
| Frozen R35 | 10 / 0 / 0 / 0 | 45 / 0 / 0 / 0 | 0 |
| Publication and Session Isolation | 74 / 0 / 0 / 0 | 483 / 0 / 0 / 0 | 0 |
| Multi-frame focused rerun · ซ้อนกับ Final/New ด้านบน | 4 / 0 / 0 / 0 | 16 / 0 / 0 / 0 | 0 |
| Pilot regression เพิ่ม 27 modules (R8–R32 และ foundations) | 212 / 0 / 0 / 0 | 649 / 0 / 0 / 0 | 0 |

Frozen S1-A02 เป็น `BASELINE_RED` ที่ assertion `search limit discarded already admitted local evidence` บรรทัด 766. S01–S03 ยัง skip ด้วยข้อความ `S1 typed diagnostic reader and binding are absent on verified R35`. สถานะตรงกับรายงานก่อนหน้า. Publication ใช้รายการเดิมใน Repair Report. Multi-frame rerun ใช้ `MultiFrameIntegrityTests` และ `test_multi_frame_regression_keeps_per_frame_proof_and_abstains`. ชุด Pilot เพิ่มอนุญาตเฉพาะ CLI/importer เดิมและ scratch ของ synthetic supplement จาก fixture เดิม. [Frozen S1](../tests/test_thai_pilot_r36_s1.py) · [รายการชุด Publication](thai-pilot-r36-s2-phase1-evidence-repair.md#ผลตรวจหลังซ่อม)

Production imports 6 modules ใน process ใหม่จบ Exit `0` และไม่โหลด `experiments`. Pilot CLI Standalone และ opt-in multi-turn อย่างละ Exit `0` ผ่าน stdin ตาม README. ครั้งแรกที่ส่งข้อความเป็น CLI argument ได้ Exit `2` จาก argparse จึงรันใหม่ตามรูปแบบการใช้งานจริง. Production fingerprint ตรงก่อนซ่อม (`4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`) และ foundation knowledge digest ตรงเดิม (`223b877970e46fd36ba1eeae69c16b4f3c963541472bef5a7d8c67cb3a59bbc4`). Pilot fingerprint หลังแก้คือ `a232fecba16f642bc86a88f955f34017080392725f47b507d986e78762095537`.

Documentation Consistency และ Architecture Diagram Review จบ Exit `0`. ตรวจ syntax Python 10 ไฟล์, ลิงก์และ anchors ที่เกี่ยวข้อง 23 จุด, whitespace ส่วนที่แก้, Mermaid แบบ static 5 แผนภาพ และตัวอย่าง Python Engine/Session จาก README 2 ตัวอย่าง. เทียบทิศทางของเส้นทางรับหลักฐานกับซอร์สที่รัน.

## ข้อจำกัดและสิ่งที่ยังรอตรวจ

- Typed PARTIAL positive controls ฉีด Grammar Candidate ที่ประกอบหลักฐานครบแล้วและใช้ Arbitration, Admission และ Realizer จริง. Public Analyzer ยืนยัน `เขาไม่ดี` และ `เขาไม่ดีครับ` เป็น `SUPPORTED` มี proof และตัวอย่าง R35 `ผมไปร้านกาแฟมาเหนื่อยมาก. คุณทำอะไรได้` ยังเป็น `PARTIAL` กับ `CAPABILITY_LIMIT`. `เขาไม่ดี.ซซซ` และรูปเว้นวรรคเป็น `UNSUPPORTED` จาก Grammar ปัจจุบัน. ผลชุดนี้จึงยืนยันกลไกรับหลักฐานและพฤติกรรม partial เดิมภายใต้ขอบ Grammar ที่มี.
- การเรียบเรียงหลาย assessment เป็นข้อความเดียวและการขยาย licensing ของ Grammar อยู่นอกขอบ repair. `NOT_TESTED` สำหรับ Resource-only Transfer รอบใหม่, Full Matrix 91 IDs, Owner Development Runner ที่ใช้ Git, Remote CI, platform นอกสภาพแวดล้อมข้างต้น, render ของ Mermaid และ Phase 2 Output Integrity.
- Frozen S1 ยังมีข้อบกพร่อง A02 เดิมและ typed diagnostic decoder coverage ที่ skip. ผลตรวจรอบนี้ส่งให้ Owner และ ChatGPT ทบทวนอิสระก่อนตัดสิน Phase 1.

`PHASE1_PARTIAL_AND_MULTIFRAME_INTEGRITY_REPAIR_READY_FOR_INDEPENDENT_REVIEW`
