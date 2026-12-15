# TASK-022-R36-S2 — Phase 1 Final Evidence Integrity Repair

## สัญญาก่อนแก้ Runtime

ใช้ Independent Repair Verification ที่ Owner ส่งในบทสนทนาและหลักฐานจาก Phase 1 รอบก่อน. รักษาขอบ typed assessment, legacy isolated projection ของ N06, R35 graph-backed focus และข้อตกลง Frozen S1. Phase 2 แยกตรวจรับภายหลัง. [Repair รอบก่อน](thai-pilot-r36-s2-phase1-evidence-repair.md) · [Behavioral Contract](../docs/thai-pilot-r36-s2-contract.md) · [Final Test Matrix](../docs/thai-pilot-r36-s2-test-matrix.md)

| จุดที่เสียหลักฐาน | ต้นเหตุและ Expected Results ที่ตรึง |
| --- | --- |
| Arbitration | Candidate intake ตรวจ Frame กับ lexical slots ก่อนรวม semantic key แต่ยังไม่ตรวจ Relation และอำนาจของ independent focus. Candidate assessment ต้องได้ทะเบียนและผ่านตัวตรวจเดียวกับ Planner ก่อนเข้ากลุ่ม. Candidate ที่ผิดเจ้าของหรือขาด dependency ไม่มีสิทธิ์แข่งขัน. กลุ่มความหมายเดียวคงตัวแทนตามสัญญาเดิมและเก็บ owner records รายทางใน RAM. ทางอ่านที่ต่างสาระยังเป็น ambiguity. |
| Relation completeness | Admission เดิมตรวจเฉพาะ Relation ที่ผู้เรียกส่งมา. Relation ที่ผูกกับ clause และมี endpoint Acts ทั้งสองใน projection เป็น dependency ที่ต้องตรงกับ Relation object เดิม. การตอบ independent focus ต้องมี boundary ที่พิสูจน์แล้วเสมอ. Projection ที่มีเพียง Act อิสระตาม Frozen N06 ยังใช้ได้. |
| Relation semantics | Grammar ตรวจกติกา CAUSE และ CORRECTION แยกจาก Admission เดิม. ใช้กติกาความหมายเดียวกันกับ grounded cue, ชนิด Relation, ขอบและทิศของ endpoint Acts. สำหรับ CAUSE ใน construction เดิม เฉพาะ proposition ที่ระบุผลทางซ้ายต้องเป็นบวก และทั้งสอง clauses ต้องเป็น asserted. คำปฏิเสธใน proposition ทางขวาไม่ได้ถูกห้ามโดยกติกานี้. |
| Selection indices | Python ยอมใช้ boolean และ negative index ก่อนตรวจทะเบียน. ตรวจ tuple ของ built-in int ที่ไม่ซ้ำและอยู่ในขอบ ก่อน dereference ทุกครั้ง. ข้อมูลผิดรูปแบบให้ได้แผน `ABSTAIN` โดยคง Analysis Verdict. |
| Immutable evidence | Proof อ้างถึง Candidate เดิม แต่ Admission ไม่ตรวจ recursive graph ของข้อมูลที่เข้าถึงได้จาก Candidate โดยเฉพาะ unresolved references. ตรวจ immutable record types และข้อมูลซ้อนทั้งหมดก่อนรับ assessment. คง owner และ Evidence object เดิมเมื่อผ่าน. |
| Multi-frame control | คง `SUPPORTED` ของ Analysis และให้แผน `ABSTAIN` พร้อมเก็บ proof และ symbolic paths ของแต่ละ Frame. |

Transfer controls ใช้ Relation และ sense ที่มีอยู่ ได้แก่ CAUSE, COORDINATION, CONTRAST และ QUALITY. เปลี่ยนสถานะ sense ใน snapshot ใน RAM ทีละรายการและตรึง Runtime. ทดสอบ Content/Admission จาก typed fixture และ QUALITY ผ่าน public Analyzer. ทรัพยากรเดิมไม่มีการแก้ และไม่มีการขยาย Grammar ของ assessment. ขอบงาน offline ตาม Owner ใช้ซอร์สและแหล่งอ้างอิงที่มีใน Repository สำหรับตรวจสัญญาปัจจุบัน.

## Test-first RED

`python3 -B -` ใช้ guarded `unittest` โหลด `tests.test_thai_pilot_r36_s2_final_integrity`. ก่อนแก้ Runtime จบ Exit `1`. Methods 8 รายการ · PASS 2, FAIL 4, SKIP 0, ERROR 2 โดย method ที่มีทั้ง failure และ error นับใน ERROR. Subtests 39 รายการ · PASS 15, FAIL 17, SKIP 0, ERROR 7. Errors มาจากการ dereference ดัชนีผิดชนิดหรือเกินขอบ 5 แขน และการเข้าถึงทะเบียนทางอ่านเทียบเท่าที่ยังไม่ถูกเก็บอีก 2 แขน. [Supplementary tests](../tests/test_thai_pilot_r36_s2_final_integrity.py)

ระหว่างตรวจเส้นทางเพิ่ม พบว่า Candidate ที่ขาด Relation ตั้งแต่ต้นทางยังแข่งได้เมื่อมี cue และ Act ทั้งสอง. ตรึง control ให้ทางที่มี Relation ครบเป็นทางที่เลือกได้เพียงทางเดียวทั้งสองลำดับ. รัน method ใหม่นี้ก่อนแก้เพิ่มได้ Exit `1`, FAIL 1 method และ FAIL 2 subtests, SKIP/ERROR 0.

## เส้นทางก่อนและหลังซ่อม

**ก่อนซ่อม · จาก Independent Repair Verification**

```mermaid
flowchart LR
    G["Grammar · สร้าง Candidate"] --> A["Arbitration · รวมตาม semantic key"]
    A --> S["Selection · ใช้ดัชนีจากผลเลือก"]
    S --> V["Admission · ตรวจเฉพาะ Relation ที่ proposal ส่งมา"]
    V --> P["Planner and Realizer · เลือกแผนและเรียบเรียง"]
```

**หลังซ่อม · Implemented and integrated ใน Experimental Pilot**

```mermaid
flowchart LR
    G["Grammar · ใช้กติกา clause roles"] --> R["Candidate registration · ผูก Analysis และ Turn"]
    R --> B["Assessment admission · ตรวจ owner, immutable evidence และ Relation"]
    B --> A["Arbitration · จัดกลุ่มและเก็บหลักฐานราย Candidate"]
    A --> S["Selection validation · ตรวจดัชนีและทะเบียน"]
    S --> V["Projection validation · ตรวจ dependency ที่ Planner ได้จริง"]
    V --> P["Planner and Realizer · เรียบเรียงจาก proof หรือเลือกงดสรุป"]
```

Exact, Attachment, Composition, Orthography และ Graph intake ใช้จุดลงทะเบียนร่วมก่อนเปรียบเทียบ key. กลุ่ม assessment ที่เทียบเท่ากันเก็บ Candidate Owner แต่ละรายพร้อม lexical path และ Relation เดิม. ตัวแทนของกลุ่มคง index ตาม diagnostic contract. การเลือกตัวแทนไม่ให้สิทธิ์ใช้หลักฐานของทางอื่น. Orthography เก็บ spelling variants รายเจ้าของ assessment. แขน graph ของ R35 ยังคงนโยบายเดิม.

Admission ตรวจ Candidate graph และข้อมูลซ้อนก่อนสร้าง proof โดยอ้าง records เดิม. Relation ที่มีอยู่ใน Candidate และมี endpoint Acts ของ clause ที่แสดงร่วมกันต้องปรากฏใน proposal. ตัวเชื่อมที่ได้รับสิทธิ์ระหว่าง projected clauses ต้องมี Relation ต้นทาง เพื่อกันกรณีขาด Relation ตั้งแต่ intake. Independent focus ส่ง boundary dependency โดยตรง. Grammar และ Admission ใช้กติกา CAUSE/CORRECTION ร่วมกันโดยยังตรวจทิศ ขอบ cue และ identity ของ endpoints ใน Admission. [Candidate intake](../experiments/thai_pilot/__init__.py) · [Relation และ immutable evidence](../experiments/thai_pilot/assessment_binding.py) · [Grammar](../experiments/thai_pilot/grammar.py)

## ผลตรวจหลังซ่อม

ใช้ CPython 3.14.8 / macOS 27.2.1 arm64. แต่ละแถวใช้ `python3 -B -` กับ `unittest.defaultTestLoader.loadTestsFromNames` จาก repository root. Guard ของเจ็ดชุดหลักปิดการเขียนไฟล์ การเริ่ม process และเครือข่าย. Counts ของ subtest แยกจาก method ที่ครอบอยู่.

| ชุด | Methods PASS / FAIL / SKIP / ERROR | Subtests PASS / FAIL / SKIP / ERROR | Exit |
| --- | ---: | ---: | ---: |
| `tests.test_thai_pilot_r36_s2_phase1` · S2-T10, M06, M07, N05, N06 | 13 / 0 / 0 / 0 | 29 / 0 / 0 / 0 | `0` |
| `tests.test_thai_pilot_r36_s2_evidence_repair` | 13 / 0 / 0 / 0 | 46 / 0 / 0 / 0 | `0` |
| `tests.test_thai_pilot_r36_s2_final_integrity` | 9 / 0 / 0 / 0 | 41 / 0 / 0 / 0 | `0` |
| `tests.test_thai_pilot_r36_s1` | 29 / 1 / 3 / 0 | 177 / 0 / 0 / 0 | `1` |
| `tests.test_thai_pilot_r36_s1_phase1` | 9 / 0 / 0 / 0 | 32 / 0 / 0 / 0 | `0` |
| `tests.test_thai_pilot_r35` | 10 / 0 / 0 / 0 | 45 / 0 / 0 / 0 | `0` |
| Publication and Session Isolation · ชุด in-memory เดียวกับรอบก่อน | 74 / 0 / 0 / 0 | 483 / 0 / 0 / 0 | `0` |
| Pilot regression เพิ่มอีก 27 โมดูล | 212 / 0 / 0 / 0 | 649 / 0 / 0 / 0 | `0` |

การรัน Pilot เพิ่มรอบแรกจบ Exit `1`, methods 210 PASS / 2 FAIL และ subtests 649 PASS จาก guard ที่ปิด pipe ของ R10 และ directory ชั่วคราวของ R12. รันซ้ำทั้ง 212 methods ผ่าน โดยเปิดเฉพาะ Python CLI/importer เดิมและไฟล์ synthetic supplement ใน directory ชั่วคราวภายใน repository. Assertions และ Runtime เดิมของทั้งสองเทสต์คงเดิม. Production import isolation ใน process ใหม่ผ่าน Exit `0` โดยไม่โหลด Pilot. [รายการชุด Publication](thai-pilot-r36-s2-phase1-evidence-repair.md#ผลตรวจหลังซ่อม)

Frozen S1 ยังคง `BASELINE_RED_UNCHANGED` ที่ assertion A02 บรรทัด 766. Search limit คืน `ABSTAIN/INCOMPLETE` และไม่มี confirmed Frame แต่ local evidence ที่พบแล้วหายจาก diagnostics. สาม skips คงสาเหตุ typed decoder binding เดิม. [A02 และ Decoder](../tests/test_thai_pilot_r36_s1.py#L746)

## Transfer และ Self-audit

- **A/B ใน RAM** เปลี่ยนสถานะ sense เดิมจาก `GROUNDED` เป็น `LEXICAL_ONLY` ทีละรายการ. COORDINATION (`s.096`) ผ่าน Relation admission ใน A และถูกปฏิเสธก่อน Realizer ใน B. QUALITY (`s.127`) ใช้ public Analyzer และมี proof เฉพาะ A. ทดสอบ CONTRAST เดิมควบคู่กับการเปลี่ยนเฉพาะชนิด Relation แล้วพบว่าบทบาทผิดถูกปฏิเสธ. ขอบทดสอบนี้วัดการถ่ายทอดตาม licensing และ structure ที่มีอยู่.
- **ตรวจแยกหลังซ่อม** Inline probes ผ่าน 5/5, Exit `0`. CAUSE ที่ clause ขวาเป็นลบยังผ่าน Grammar และ Admission พร้อมทิศจากเหตุไปผล. เมื่อ endpoint ถูกเปลี่ยน scope หรือ modality admission ปฏิเสธ. CORRECTION เดิมยังผ่าน และข้อความธรรมชาติแบบเว้นวรรคกับคำลงท้ายยัง resolve ผู้ถูกประเมินและ NEG ถึง Candidate เจ้าของ.
- **ความเสี่ยง regression** การเก็บ owner หลายรายภายในกลุ่มเพิ่ม record ที่คงไว้ตามขอบ search เดิม. Diagnostic wire ยังใช้ตัวแทนที่แยกจากรายการเจ้าของทั้งหมด และ Frozen S2 ที่ตรวจ shape ผ่าน. กลไก R35 ใช้ proof กับ focus ตามสัญญาเดิม. การตรวจแบบ recursive ปฏิเสธ record ซ้อนที่ไม่รองรับ จึงต้องทวนหลักฐานเมื่อเพิ่มชนิดข้อมูลใหม่ให้ assessment.

Documentation Consistency และ Architecture Diagram Review ผ่าน Exit `0`. ตรวจ Python syntax 5/5 ไฟล์ ตัวอย่าง Engine/Session ใน README 2/2 และ CLI แบบ Standalone กับ opt-in ผ่าน. ตรวจ Mermaid แบบ static 4/4 แผนภาพ รวมทิศทางและขอบเขตเทียบ Runtime, relative links/anchors 23/23 และ whitespace ในส่วนที่แก้. SHA-256 ตรง baseline 10/10 สำหรับ Frozen Contracts, ชุดทดสอบที่มีอยู่ และเอกสารก่อนหน้าที่ตรวจ. Production fingerprint และ foundation knowledge digest ตรงก่อนซ่อม.

## ขอบที่ยังรอตรวจรับ

Full Suite ที่รวม Git-dependent Development Runner, Remote CI, Clean Clone, Linux/Windows, Mermaid rendering, Final Matrix ครบ 91 IDs, Human Evaluation และ concurrency stress ของ admission ยัง `NOT_TESTED`. หลักฐาน Resource-only Transfer ครอบคลุม sense ที่ทดลองกับ typed Relation และ public QUALITY. Typed PARTIAL และ multi-frame controls ใช้ fixtures ตามขอบ Grammar เดิม. Phase 2 Output Integrity ยังรอขอบอนุมัติ.

**`PHASE1_EVIDENCE_INTEGRITY_REPAIR_READY_FOR_INDEPENDENT_REVIEW`** รอ Owner และ ChatGPT ตรวจอิสระ.
