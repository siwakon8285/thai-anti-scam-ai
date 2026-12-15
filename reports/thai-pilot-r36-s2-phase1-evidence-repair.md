# TASK-022-R36-S2 — Phase 1 Evidence Integrity Repair

## สัญญาก่อนแก้ Runtime

อ้าง Independent Runtime Audit ที่ Owner ส่งในบทสนทนา และผล Phase 1 ที่บันทึกใน DESIGN. ใช้ Contract และ Final Test Matrix เดิมสำหรับ S2-T10, M06, M07, N05 และ N06 รวมทั้ง compatibility ของ typed preview ใน S1. [Phase 1](../DESIGN.md#h-128--featv01-contextual-conversation--task-022-r36-s2-phase-1) · [Behavioral Contract](../docs/thai-pilot-r36-s2-contract.md) · [Final Test Matrix](../docs/thai-pilot-r36-s2-test-matrix.md)

| จุดที่เสียหลักฐาน | ต้นเหตุและ invariant ที่ตรึง |
| --- | --- |
| PARTIAL | `independent_focus()` เลือกจาก Relation แต่ให้ Planner เพียง Act และ Frames. ให้ส่ง Relation และ Candidate เดิมของทุกทางอ่านเข้า assessment admission. เมื่อหลายทางยืนยันข้อความเดียวกัน ให้ตรวจขอบและหลักฐานรายเจ้าของก่อนตอบ. Projection ที่ละหรือเปลี่ยน Relation ไม่มีสิทธิ์ให้ยืนยัน. |
| Relation cue | `_clause_relations()` เดิมตรวจ concept เฉพาะเมื่อ cue เป็น LINK. ใช้เงื่อนไขตามการสร้าง Relation จริงใน Grammar. Explicit LINK ต้อง grounded และ concept ตรง อยู่ระหว่าง Acts ที่ติดกันและเรียงตามชนิด relation. Punctuation coordination ใช้ตัวคั่นท้าย clause ตาม Grammar. Independent discourse ใช้จุดที่แบ่ง closed clause จาก fragment โดยตรวจ cue, ลำดับ endpoints และขอบ unknown. ชนิดหรือโครงสร้างที่ไม่มีข้อตกลงใน assessment admission ให้ปฏิเสธ. |
| Source registry | `_result()` สร้าง owner จาก selected Candidate ที่ไม่มี registry. กำหนดให้ใช้เฉพาะ owner ที่ลงทะเบียนก่อน Arbitration โดย origin ของ handoff ต้องตรง และการ reorder ต้องอ้าง Candidate เดิมด้วย identity. Typed preview ของ Frozen S1 ทดสอบได้ใน `plan()` โดยไม่มีสิทธิ์จาก Analyzer. |
| Immutability | frozen dataclass รับ list ได้และ proof เดิมเก็บ references. ปฏิเสธชนิด mutable ในขอบที่ใช้ตรวจหรือเรียบเรียง assessment โดยคง immutable records เดิมเพื่อรักษา identity. |
| Multi-frame | Planner ตรวจหลาย assessment แล้วตกเข้า generic composition ที่ละ admissions. ให้ใช้แผนงดสรุปพร้อมผล admission ราย Frame เมื่อยังไม่มี composition ที่รักษา source และ scope ได้ คง Analysis Verdict เดิม. |

Transfer controls ครอบคลุม independent/share ของ typed assessment และกลไก independent focus เดิมของ R35 ผ่านชุด Frozen. ใช้ controlled cue substitutions, lexical alias และสลับ Candidate ทั้งสองลำดับ. ชุดสำรวจภาษาไทยใช้บุรุษ ผู้ถูกประเมิน กับ role noun ที่มีหลักฐานเดิม รวมคำลงท้ายและการเว้นวรรค. เปลี่ยนเฉพาะกลไกตรวจและส่งหลักฐานใน Pilot. งานนี้เป็นการซ่อม integrity โดยใช้ซอร์สและทรัพยากรในเครื่องตามข้อกำหนด offline ของ Owner. การศึกษา PyBot เพิ่มและ Resource-only Transfer อยู่นอกการตรวจรอบนี้.

## Test-first RED

`python3 -B -` โหลด `tests.test_thai_pilot_r36_s2_evidence_repair` ด้วย `unittest` จาก repository root. Guard ปิดการเขียนไฟล์ การเริ่ม process การเชื่อม network และพาธต้องห้าม. ก่อนแก้ Runtime ได้ Exit `1`. Methods 11 รายการ · PASS 1, FAIL 10, SKIP 0, ERROR 0. Subtests 43 รายการ · PASS 16, FAIL 27, SKIP 0, ERROR 0. มี failure ระดับ method เพิ่ม 3 รายการจาก proof ของ independent boundary, mutable Frame evidence และ composite fallback. [Supplementary tests](../tests/test_thai_pilot_r36_s2_evidence_repair.py)

Self-audit เพิ่มกรณีช่วง unknown ทับ boundary และ Relation ที่มี span ผิดชนิด. ก่อนแก้สองกรณีนี้ได้ Exit `1`. Methods 13 รายการ · PASS 11, FAIL 1, SKIP 0, ERROR 1. Subtests 45 รายการ · PASS 44, FAIL 0, SKIP 0, ERROR 1. หลังแก้แขน direct แล้วเพิ่มแขน `PARTIAL` ที่รับ span ผิดชนิด ได้ Exit `1` ด้วย `TypeError` ใน focus projection. Methods 13 รายการ · PASS 12, FAIL 0, SKIP 0, ERROR 1. Subtests 46 รายการ · PASS 45, FAIL 0, SKIP 0, ERROR 1. Expected Results ของทั้งสามรอบคงเดิม.

## เส้นทางหลักฐานก่อนและหลัง

**ก่อนซ่อม · หลักฐานจาก Independent Runtime Audit**

```mermaid
flowchart LR
    A["Arbitration · ผลและทางอ่าน"] --> F["Independent focus · ใช้ Relation เลือก clause"]
    F -->|ส่ง Frame และ Act| B["Admission · รับหลักฐานของ clause"]
    B --> C["Planner · เรียบเรียงหรือใช้ composite fallback"]
```

**หลังซ่อม · Implemented and integrated ใน Experimental Pilot**

```mermaid
flowchart LR
    R["Candidate registration · ลงทะเบียนกับ Analysis และ Turn"] --> A["Arbitration · เลือก owner"]
    A -->|direct| B["Assessment admission · ตรวจ owner, clause และ cue"]
    A -->|partial| F["Independent readings · คง Frame, Act และ Relation ราย owner"]
    F --> B
    B -->|proof ต่อ Frame| P["Planner · เก็บผลตรวจ"]
    P -->|assessment เดียวที่ตรวจครบ| Z["Realizer · เรียบเรียงจาก Frame"]
    P -->|ตรวจไม่ครบหรือประกอบไม่ได้| S["Abstain · งดสรุป"]
```

ทะเบียนที่ขอบ Analyzer ต้องตรงกับ `AnalysisOrigin` ปัจจุบัน. Planner ส่ง Relation ของแต่ละทางอ่านให้ admission พร้อม owner และ Acts. Admission เก็บ `RelationProof` ที่ชี้ไปยัง Relation, source Act, target Act และ lexical cue จริง. เมื่อหลายทางอ่านสนับสนุน assessment เดียวกัน แผนเก็บ proof แยกตาม owner. `owner.relations` ยัง resolve เป็นชุด Relation เดิมผ่าน symbolic path. แผนงดสรุปหลาย Frame เก็บผล admission ไว้ภายในโดยไม่มี assertion basis. [Projection](../experiments/thai_pilot/sufficiency.py) · [Admission](../experiments/thai_pilot/assessment_binding.py) · [Planner](../experiments/thai_pilot/planner.py)

ขอบ immutable ตรวจชนิด record และสมาชิกของ tuples ที่ใช้รับ assessment รวม Frame, Acts, Relations, lexical edges และพิกัดต้นทาง. ใช้ object เดิมของ Grammar และ Candidate เป็นหลักฐาน. การทดสอบเดิมของ S2 ปรับเฉพาะ fixture setup ของ `planner_input` ให้ส่งทะเบียนก่อนเรียกขอบ post-Arbitration. Test methods, assertions และ Expected Results ทั้งห้า IDs คงเดิม. ชุด Frozen S1, S1 Grammar, oracle, R35 และ S2 Contract/Final Matrix ตรง SHA-256 ก่อนซ่อม.

## ผลตรวจหลังซ่อม

สภาพแวดล้อม CPython 3.14.8 / macOS 27.2.1 arm64. แต่ละแถวใช้ `python3 -B -` กับ guarded `unittest.defaultTestLoader.loadTestsFromNames`. คอลัมน์ subtests นับผล subtest ที่รันจริงแยกจาก methods.

| ชุด | Methods PASS / FAIL / SKIP / ERROR | Subtests PASS / FAIL / SKIP / ERROR | Exit |
| --- | ---: | ---: | ---: |
| `tests.test_thai_pilot_r36_s2_phase1` · S2-T10, M06, M07, N05, N06 | 13 / 0 / 0 / 0 | 29 / 0 / 0 / 0 | `0` |
| `tests.test_thai_pilot_r36_s2_evidence_repair` | 13 / 0 / 0 / 0 | 46 / 0 / 0 / 0 | `0` |
| `tests.test_thai_pilot_r36_s1` | 29 / 1 / 3 / 0 | 177 / 0 / 0 / 0 | `1` |
| `tests.test_thai_pilot_r36_s1_phase1` | 9 / 0 / 0 / 0 | 32 / 0 / 0 / 0 | `0` |
| `tests.test_thai_pilot_r35` | 10 / 0 / 0 / 0 | 45 / 0 / 0 / 0 | `0` |
| Publication and Session Isolation | 74 / 0 / 0 / 0 | 483 / 0 / 0 / 0 | `0` |

Publication and Session Isolation โหลด `PublicationRecoveryTests`, `ConversationTests`, `IndependentContractChecks`, `tests.test_session_foundation`, `tests.test_session_name`, `ContextAndMemoryTests` ของ R22, `tests.test_structured_memory_r21`, R23 `test_final_provenance_and_context_boundary` และ R27 `test_actual_publication_does_not_write_or_infer_context`. ชุดนี้ใช้ in-memory sinks.

Frozen S1 เป็น `BASELINE_RED_UNCHANGED` หนึ่ง method ที่ตรวจ diagnostic retention ของ A02 บรรทัด 766. ยังได้ `ABSTAIN/INCOMPLETE` และไม่มี confirmed focus แต่ lexical evidence ที่พบก่อน search limit หายจาก diagnostics. สาม skips เป็น typed reader ของ S01, S02 และ S03. [Baseline A02](thai-pilot-r36-s1-test-first.md#a01-และ-a02-หลัง-admission) · [Frozen assertion](../tests/test_thai_pilot_r36_s1.py#L746)

Independent self-audit ผ่าน stdin 6/6, Exit `0`. ข้อความธรรมชาติ «ฉัน ไม่ดี อะ» คงผู้ถูกประเมินและ NEG เดิม. ประกอบ partial fixture จาก lexical edges และ Frame ที่สร้างโดย Lexer กับ Grammar จริง แล้วตรวจ identity ของ Relation/Act/cue ใน Plan ที่เรียบเรียงจาก Frame ที่ผ่านการตรวจ. สี่แขนที่ละหรือคัดลอก Relation และที่ขาดหรือใช้ทะเบียนเก่า ถูกระงับก่อนเรียบเรียง. ชุดเสริมมีตัวอย่างภาษาไทยที่กำหนดความหมายไว้ 4 กรณี และ negative controls 2 กรณี. ผลนี้ครอบคลุม fixtures และถ้อยคำที่รัน.

Production import isolation จาก `./.venv/bin/python -B -c` ผ่าน Exit `0` เมื่อ import `run_chat`, `thai_ai.conversation` และ `thai_ai.session` เพราะไม่โหลด Pilot. Pilot CLI ผ่านทั้ง Standalone และ `--multi-turn` ด้วย Exit `0`. ตัวอย่าง memory ได้ 5 → 2 → 5 ตาม README. `pip check` ใน venv เดิมได้ `No broken requirements found.`, Exit `0`.

Documentation Consistency และ Architecture Diagram Review ใช้ `python3 -B -`, Exit `0`. ตรวจ Python syntax 8/8 ไฟล์และตัวอย่าง Engine/Session ใน README 2/2. ตรวจ grammar ของ Mermaid แบบ static 4/4 แผนภาพ พร้อมชื่อองค์ประกอบ ทิศลูกศรและขอบเขตเทียบซอร์ส. Relative links, anchors และ trailing whitespace ผ่านในส่วนที่แก้. SHA-256 ของ frozen artifacts ตรงเดิม 6/6. ตรวจว่าไฟล์ Phase 1 ตรง baseline ทุกไบต์เมื่อย้อนเฉพาะการปรับ fixture setup. Production fingerprint และ foundation knowledge digest ตรงก่อนซ่อม.

## ขอบที่ยังรอตรวจรับ

Owner Full Suite รวม Development Runner, Remote CI, clean clone, Linux/Windows, Mermaid rendering, Human Evaluation, Resource-only Transfer และ Final Matrix ทั้ง 91 IDs ยัง `NOT_TESTED`. การทดลองนี้ตรวจ mutation ผ่าน alias ของ record ตาม Python API และตรวจ structural rejection ที่ขอบ Planner. ยังไม่มี stress test ของ concurrent calls. Grammar ยังประกอบ typed assessment ตามขอบ S1 เดิม. Typed PARTIAL และหลาย assessment ใช้ fixtures เพื่อตรวจกลไกที่ขอบ Planner.

Standalone Output Integrity, Opt-in Reply/Ticket Integrity, stale Plan ที่ขอบส่งคำตอบ และ surface mutation เป็น Phase 2. Typed preview ของ Frozen S1 ยังใช้กับจุดเรียก Planner สำหรับตรวจ compatibility. [ขอบ Phase 2](../docs/thai-pilot-r36-s2-contract.md#b4-output-integrity-gate)

**`PHASE1_EVIDENCE_INTEGRITY_REPAIR_READY_FOR_INDEPENDENT_REVIEW`** รอ Owner และ ChatGPT ตรวจรับ.
