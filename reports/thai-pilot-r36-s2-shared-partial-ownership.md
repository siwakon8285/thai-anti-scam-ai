# TASK-022-R36-S2 — Shared PARTIAL Projection Ownership Repair

`SHARED_PARTIAL_PROJECTION_OWNERSHIP_REPAIR_READY_FOR_INDEPENDENT_REVIEW`

## ต้นเหตุและ RED

ข้อค้นพบจาก Independent Audit ที่ Owner ส่งในคำสั่งงานทำซ้ำได้ที่ `_plan_independent_assessment()`. โค้ดเดิมใช้ `readings[0]` เป็นเจ้าของ Projection และส่ง public Acts กับ Relations ให้ทางอ่านนั้น. เมื่อคง Frame, Acts, Relation, unknown spans และทะเบียนเดิมไว้แล้วสลับเพียง `selected_indices` จาก `(0, 1)` เป็น `(1, 0)` ทางอ่าน B เข้ามาเป็นเจ้าของแทน A. Planner คืน `MISSING_ASSESSMENT` ก่อนตรวจหลักฐานด้วย B1. เทสต์สอง permutation ในรอบก่อนใช้ `ordered[0]` สร้าง Projection ใหม่ทุกครั้ง จึงไม่จับกรณี Projection คงเดิม. รายงานล่าสุดใน checkout คือ Partial Admission and Multi-frame Integrity Repair. ข้อค้นพบ Independent Audit รอบนี้มาจากข้อความ Owner. [Behavioral Contract](../docs/thai-pilot-r36-s2-contract.md) · [Final Test Matrix](../docs/thai-pilot-r36-s2-test-matrix.md) · [Repair รอบก่อน](thai-pilot-r36-s2-phase1-partial-multiframe.md)

ก่อนแก้ Runtime รัน `python3 -B -m unittest -v tests.test_thai_pilot_r36_s2_shared_partial_ownership` ได้ exit `1`. จาก 6 methods ผ่าน 1 และล้มเหลว 5. จาก 12 subtests ผ่าน 5 และล้มเหลว 7. `unittest` รายงาน `failures=9` ซึ่งรวม assertion ที่ระดับ method 2 รายการ. Error และ skip เป็น 0.

- A และ D ได้ `ACKNOWLEDGE_SCOPED` เมื่อ A อยู่ก่อน แต่ได้ `ABSTAIN` เมื่อ B อยู่ก่อน ทั้งในคู่ที่ semantic key ต่างกันและคู่ที่ key กับค่า Frame เท่ากัน.
- B ได้ `MISSING_ASSESSMENT` เมื่อเจ้าของ A อยู่ในทะเบียนแต่หลุดจาก selected set. C ได้ `CLARIFY` เมื่อไม่มี binding. Stale binding ที่เข้าทาง B1 โดยตรงถูกปฏิเสธอยู่แล้ว.
- E ทั้งห้าแขนได้ `MISSING_ASSESSMENT` ก่อนถึงการตรวจ Relation, endpoint Act, ขอบ clause และ lexical cue.

## Runtime และผลของการตรึง Projection

Arbitration ส่ง `CandidateOwner` ที่ผูกกับ Projection ตอนสร้างผล `PARTIAL`. สำหรับ handoff ที่ส่ง Frame reference โดยไม่มี binding แยก ให้ `AnalysisSources` resolve เฉพาะเมื่อ Frame objects ชี้ถึงเจ้าของรายเดียวในทะเบียนเดิม. ถ้าหลาย Candidate ใช้ Frame object เดียวกัน ต้องใช้ binding จาก Arbitration. ไม่มีการออก Candidate Identity ใหม่ที่ Planner. `SourceSelection.owner_issue()` ตรวจ Analysis, Turn, Session, source view และสมาชิกของ selected set ก่อนให้ B1 ตรวจ proof. [Arbitration และ handoff](../experiments/thai_pilot/__init__.py) · [Source binding](../experiments/thai_pilot/source_binding.py)

Planner ส่ง Frame, Acts และ Relations ของ Projection ให้ B1 ภายใต้เจ้าของ A. สำหรับทางอ่านอื่นที่ยืนยันความหมายร่วม Planner ส่ง proof ของแต่ละ Candidate แยกกัน. เมื่อผ่านครบ Realizer รับ Frame ของ A หนึ่งครั้ง และ `Plan.basis` ใช้ paths ของ proof A. การตรวจ lexical cue, Relation, endpoints และ independent boundary ใช้กติกา B1 เดิม. ส่วน legacy `independent_focus()` ยังใช้สมาชิกตัวแทนเพื่อคำนวณความหมายร่วมในขอบ R35. [Planner](../experiments/thai_pilot/planner.py) · [Evidence Admission](../experiments/thai_pilot/assessment_binding.py)

| Control | ผลที่ยืนยันหลังแก้ |
| --- | --- |
| A · คง Projection | สองลำดับให้ strategy, ข้อความและ symbolic basis เหมือนกัน. Owner, Frame, Act, Relation และ lexical cue ย้อนถึง A. Realizer ถูกเรียกหนึ่งครั้งต่อแขน. |
| B · A อยู่นอก selected set | `FOREIGN_OWNER` และ `ABSTAIN`. ไม่มี proof ที่ยืนยัน assessment และ Realizer ถูกเรียกศูนย์ครั้ง. คง `PARTIAL/COMPLETE` กับ selected indices. |
| C · Missing, stale และ owner mismatch | `MISSING_OWNER`, `STALE_ANALYSIS`, `STALE_TURN` และ `FOREIGN_SESSION` รวมกรณี Session ต่างกันแต่ Turn attempt เท่ากัน. การชี้ไปยัง owner อื่นกับ Acts ของ A ได้ `FOREIGN_ACT`. การคัดลอก owner object แม้คง token เดิมได้ `FOREIGN_OWNER`. ทุกแขนงดยืนยันก่อน Realizer. |
| D · หลักฐานเท่ากัน | Equal keys และ spans คง owner แยก. Typed grammar fixture ที่ใช้ Frame object เดียวกันยืนยันว่า Arbitration ส่ง owner ของ Projection จริง. เมื่อขาด binding ในกรณีที่ resolve ได้หลาย owner ให้ `MISSING_OWNER`. |
| E · Evidence Admission | ได้ `FOREIGN_RELATION`, `MISSING_RELATION`, `FOREIGN_ACT`, `CROSS_CLAUSE_EVIDENCE` และ `INVALID_RELATION_EVIDENCE` ตาม fault. แขนเสริมเปลี่ยน Quality evidence เป็นชิ้นจากอีก clause ภายใต้ binding เดิมและถูก B1 ปฏิเสธ. ไม่มี assertion หรือ Realizer call ในกรณีผิด. |

[Executable controls A–E](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py)

## ผลรัน Regression รอบนี้

รันด้วย CPython 3.14.8 บน macOS 27.2.1 arm64 ผ่าน `python3 -B -` และ `unittest.defaultTestLoader.loadTestsFromNames` โดยติด audit guard ของ Python สำหรับ private paths, file writes, subprocess และ network. จำนวน methods กับ subtests แยกกัน.

| ชุด | Methods PASS / FAIL / SKIP / ERROR | Subtests PASS | Exit |
| --- | ---: | ---: | ---: |
| Shared PARTIAL Projection Ownership | 7 / 0 / 0 / 0 | 14 | 0 |
| S2 Phase 1 เดิม 5 IDs | 13 / 0 / 0 / 0 | 29 | 0 |
| Phase 1 Evidence Integrity Repair | 13 / 0 / 0 / 0 | 46 | 0 |
| Final Integrity Repair | 9 / 0 / 0 / 0 | 41 | 0 |
| Partial และ Multi-frame Repair | 9 / 0 / 0 / 0 | 47 | 0 |
| Frozen S1 | 29 / 1 / 3 / 0 | 177 | 1 |
| S1 Grammar | 9 / 0 / 0 / 0 | 32 | 0 |
| Frozen R35 | 10 / 0 / 0 / 0 | 45 | 0 |
| Publication และ Session Isolation | 74 / 0 / 0 / 0 | 483 | 0 |

Subtests ทุกชุดไม่มี FAIL, SKIP หรือ ERROR. Frozen S1-A02 ทำซ้ำ `BASELINE_RED_UNCHANGED` ด้วย assertion `search limit discarded already admitted local evidence`. S01–S03 ยัง skip เพราะ typed diagnostic reader ยังไม่มี. Publication ใช้ชุดเดียวกับรายงาน Evidence Integrity. [Frozen S1](../tests/test_thai_pilot_r36_s1.py) · [รายการ Publication suite](thai-pilot-r36-s2-phase1-evidence-repair.md#ผลตรวจหลังซ่อม)

## Change Integrity และขอบตรวจรับ

แก้ Runtime เฉพาะ `__init__.py`, `source_binding.py`, `assessment_binding.py` และ `planner.py` ใน Experimental Pilot. เพิ่ม Test module และรายงานฉบับนี้. อัปเดต `DESIGN.md` ตามเส้นทางข้อมูลปัจจุบัน. การเทียบ inventory ก่อน–หลังครอบคลุม SHA-256, file mode และ symlink target ของรายการนอกขอบแก้ 1,422 รายการ รวม Production, Knowledge Resources, Frozen Tests และ Expected Results. Contract และ Matrix คงเดิม. ใช้ไฟล์และ dependencies ที่มีใน checkout โดยไม่เรียก Git หรือเข้าถึง `.git/`, `feedback/` หรือ Sealed Held-out. [Development History](../DESIGN.md#h-132--featv01-contextual-conversation--task-022-r36-s2-shared-partial-projection-ownership-repair)

**Foundation Gap** Public API ให้ `UNSUPPORTED/COMPLETE` กับ «เขาไม่ดี.ซซซ» และรูปเว้นวรรคที่ตรวจ. Control «เขาไม่ดี» ได้ `SUPPORTED/COMPLETE` พร้อม proof และตัวอย่าง R35 «ผมไปร้านกาแฟมาเหนื่อยมาก. คุณทำอะไรได้» คง `PARTIAL/COMPLETE` กับ `CAPABILITY_LIMIT`. Typed shared assessment ผ่านด้วย fixture ที่ส่ง Candidate จาก Grammar boundary. การสร้าง typed PARTIAL assessment จากข้อความผ่าน Public Grammar ยังไม่มี positive evidence ในรอบนี้.

**`NOT_TESTED`** Full Suite ที่ Owner รัน, Remote CI และ Phase 2 Output Integrity. เสนอรับ repair เฉพาะการรักษา Projection Ownership ที่พิสูจน์ได้ และคง Foundation Gap กับ Frozen S1 limits แยกจากผลนี้. รอ Owner และ ChatGPT ตรวจรับ.
