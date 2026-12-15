# TASK-022 · HELP_BENEFACTIVE Claim-to-Evidence Admission Repair

**TASK-022 OPEN · รอ Owner Review** · CPython 3.14.8, macOS 27.2.1 arm64

## ต้นเหตุและกลไก

Independent Frame Role Audit (ผลที่ส่งในบทสนทนาก่อนหน้า) ทำซ้ำกรณี recapture Candidate บน path เดิมแต่เปลี่ยน Recipient หรือ Negation Target. `grammar._help_event` ใช้ตำแหน่ง `PERSON` ก่อนและหลัง grounded HELP verb เพื่อกำหนด Actor และ Recipient. คำปฏิเสธหน้า verb ผูกกับ predicate ส่วน `ไม่ได้` และ `ABILITY_NEG` หลัง Recipient ผูกกับความสามารถ. `_frame_reading` สร้าง Frame และ Act จาก slots เหล่านี้.

ก่อนซ่อม `source_binding.issue_candidate` ตรวจว่า path ออกจาก lattice สำหรับ TextView และ Snapshot ที่ผูกกับ Analysis. `assessment_binding.validate_candidate_evidence` ตรวจ coverage และ evidence identity. การตรวจ operator เพิ่มเติมใช้เมื่อ Frame มี `EventComposition` ส่วน role proof เดิมใช้กับ fragment references. HELP_BENEFACTIVE ไม่มีทั้งสองอย่าง. `AnalysisSources.capture` จึงลงทะเบียน Candidate ที่อ้าง edges เดิมแต่เปลี่ยน claims ได้ และ Planner ตรวจ identity ของ Frame กับ owner ที่เพิ่งผ่าน Admission โดยยึดผลนั้นเป็นฐานสร้าง Grant.

หลังซ่อม `grammar.parse().finish` ส่ง reading ที่สร้างเสร็จให้ `source_binding.record_construction_readings` เมื่อ path มี HELP_BENEFACTIVE. บันทึกจำกัดอายุใน Analysis เดิมและใช้ exact Snapshot ที่ผูกอยู่. Admission ยังตรวจ source และ coverage ตามเดิม แล้วตรวจว่าค่าของ Candidate ตรงกับ grammar reading และใช้ exact lexical edges, Frame, Act, Relation และ PragmaticEvidence ที่ออกคู่กัน. Path ที่มีค่าเท่ากันจะเข้าการตรวจด้วย แต่การออก edge ชุดใหม่ให้ค่าเท่ากันยังต้องมีผลจาก Grammar ของตน. การลบชื่อกฎจาก Candidate บน path ที่ผูกไว้จึงไม่เปิดทางผ่าน. ตรวจทั้ง reading ที่ประกอบหลาย clause เพื่อคง scope และตำแหน่ง. Spelling recovery ใช้ Analysis origin เดิมและยังเพิ่ม variant indices เป็น diagnostics ได้.

`HELP_CLAIM_EVIDENCE_MISMATCH` ใช้เมื่อ Candidate ไม่ตรงกับ reading ที่ผูกไว้. `HELP_CLAIM_EVIDENCE_MISSING` ใช้เมื่อ Candidate อ้าง construction นี้แต่ไม่มี reading ที่ออกให้บน path. `AnalysisSources.capture` เก็บรหัสนี้ใน `search_rejections`. Candidate ที่ตกไม่อยู่ใน admitted selection และไม่ถึง HELP Realizer. Frame Grant, Planner และ public schema เดิมยังใช้ได้ตามเส้นทางปกติ. [Behavioral Contract](../docs/task-022-help-request-composition-contract.md#claim-to-evidence-admission) · [Snapshot Authority](../docs/thai-pilot-snapshot-authority-contract.md#analysis-ownership-และ-candidate-registration)

ตรวจ PyBot `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ที่ `turn()` จากซอร์ส HTTPS แบบอ่านอย่างเดียว. PyBot จับผลตอบกับ state ของผู้ผลิตจนถึงการเลือก. W3C PROV-DM แยกการใช้ input ออกจากการได้ output ที่มี derivation จาก input นั้น. นำหลักการผูกผลกับ producer มาใช้กับ Grammar และ lexical edges เดิม. วิธีนี้รักษา trace และไม่ต้องรัน Grammar อีกครั้งใน Admission ซึ่งจะต้องส่งต่อ profile, scope และ budget ให้ครบ. การตรวจทุก predicate พร้อมกันเพิ่มผลกระทบต่อ Graph และ Partial โดยไม่จำเป็นสำหรับงานนี้. ข้อมูล authority อยู่ใน RAM ของ Analysis และไม่เพิ่ม public schema หรือ dependency. [PyBot Runtime](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/runtime.py) · [W3C PROV-DM](https://www.w3.org/TR/prov-dm/#term-Derivation)

## RED, GREEN และขอบ Transfer

- ก่อนแก้ `python3 -B -m unittest -v tests.test_help_claim_admission` รัน 5 methods กลุ่มควบคุมที่เปลี่ยน claims หรือชื่อกฎ Fail 15 กรณี, Exit `1`. ทั้งหมดใช้ lexical path จาก Producer จริง. ทดสอบเพิ่มด้วย reissued edges ที่มีค่าเท่ากันพบ RED 1 กรณี, Exit `1` บนฉบับระหว่างแก้. หลังปิดช่องนั้น การยืนยันรหัสบน recapture ยัง Fail 16 กรณี, Exit `1` จนเพิ่มการส่ง diagnostics. เก็บ Expected Results เดิมทุกกรณี.
- รอบสุดท้ายคำสั่งเดิมผ่าน 6/6 methods, Exit `0`. Negative controls ผ่าน 16/16 ครอบคลุม Actor, Recipient, ทั้งสองรูป requested role, polarity, modality, embedded modality, ability, negation target, scope, Act, การตัดชื่อกฎ, การอ้างชื่อกฎบน WH path, reissued edges และ HELP ในหลาย clause. ทั้ง 16 กรณีไม่มี admitted owner, Grant ถูกปฏิเสธ และ HELP Realizer ถูกเรียก 0 ครั้ง. Positive controls ทั้งห้าออก Grant และรับ Candidate ใหม่ที่ใช้ records เดิม. [Tests](../tests/test_help_claim_admission.py)
- Focused Regression ใช้ `python3 -B -m unittest -q tests.test_help_claim_admission tests.test_generalized_help_request_composition tests.test_thai_pilot_r28 tests.test_thai_pilot_graph_proof_ownership tests.test_thai_pilot_event_evidence_isolation` หลังแก้ผ่าน 38/38 methods, Exit `0`. ก่อนแก้ชุดเดียวกันที่ตัด tests ใหม่ออกผ่าน 32/32 methods, Exit `0`.
- Probe ด้วย `python3 -B -` รัน `analyze()` กับรูปแทนสรรพนาม คำลงท้ายและ alternative polar, `ไม่ไหว`, WH Benefactive ทั้งสองลำดับ, Advice, ละ Theme, ละผู้รับ, ละ Actor, กริยาที่ไม่มี license และ clause composition. `ช่วยผมหน่อย` กับ `คุณอ่านผมหน่อยได้ไหม` คง `UNSUPPORTED`. `คุณช่วยได้ไหม` คง `SKILL_LIMIT` และผู้รับว่าง. ทั้ง WH และ Advice ใช้เส้นทางเดิม. Standalone pipe และ `--multi-turn` ผ่าน `python3 -B -m experiments.thai_pilot` และจบ Exit `0`.

| Positive control | Actor → Recipient | Act / Role | Modality / Negation | ข้อความเดิมที่ตรวจได้ |
| --- | --- | --- | --- | --- |
| คุณช่วยเขาหน่อยได้ไหม | ADDRESSEE → THIRD_PARTY | REQUEST_ACTION / THEME | REQUESTED + ABLE | อยากให้ผมช่วยคนที่พูดถึงเรื่องอะไรครับ? |
| ผมช่วยคุณได้ไหม | SPEAKER → ADDRESSEE | OFFER_ACTION / ∅ | QUESTIONED + ABLE | ขอบคุณที่เสนอจะช่วยผมครับ |
| เขาช่วยผมได้ไหม | THIRD_PARTY → SPEAKER | CONFIRM / VALUE | QUESTIONED + ABLE | ผมยังยืนยันไม่ได้ครับว่าคนที่พูดถึงช่วยคุณได้หรือไม่ |
| คุณไม่ช่วยผม | ADDRESSEE → SPEAKER | SHARE / ∅ | ASSERTED / PREDICATE | เข้าใจครับ ที่คุณบอกคือผมไม่ช่วยคุณ |
| คุณช่วยผมไม่ได้ | ADDRESSEE → SPEAKER | SHARE / ∅ | ABLE / MODAL | เข้าใจครับ ที่คุณบอกคือผมช่วยคุณไม่ได้ |

## Regression ราย ID

ใช้ `python3 -B -` กับ `unittest` discovery ของ `tests/test_*.py` และเก็บ outcomes จาก callbacks ของ TestResult โดยใช้ `test.id()` และ `subtest.id()`. แยก focused module ใหม่ออกจากการเทียบ Existing Regression. ยกเว้น module ที่เรียก Git. ก่อนและหลัง Exit `1` จาก `BASELINE_RED` เดิม. [Baseline RED, skips, outcome changes และ blocked IDs](TASK_022_HELP_CLAIM_ADMISSION_REGRESSION.json)

| กลุ่ม | Methods | Subtests |
| --- | ---: | ---: |
| Existing PASS | 849 | 4,088 |
| BASELINE_RED | 52 fail + 4 error | 103 fail + 4 error |
| Existing SKIP | 6 | 9 |
| NEW_REGRESSION | 0 | 0 |
| BLOCKED_DEPENDENCY | 12 ใน `tests.test_development_runner` | — |

เทียบครบ 911 methods และ 4,204 subtests โดยไม่พบ ID ใหม่ หาย หรือเปลี่ยน outcome ใน Existing Regression. ผล subtest กับสถานะ method รายงานแยกกัน. Full Suite `python3 -B -m scripts.run_tests` รอ Owner เพราะชุดเต็มเรียก Git.

## Closing gate และข้อจำกัด

ตรวจ README กับ Public API และ Pilot CLI จริง. ขอบความสามารถภาษา คำสั่ง และผลตอบของ Positive Controls คงเดิม จึงใช้ README เดิม. ตรวจ Mermaid สถาปัตยกรรมของ DESIGN และ README แบบ static ทั้ง syntax ใน flowchart ที่เกี่ยวข้อง, node, ทิศทาง, ขอบเขต Pilot และเส้นทางก่อน Arbitration. Mermaid rendering, Remote CI, Owner Full Suite, Human Evaluation, Production Terminal แบบ interactive, Linux, Windows และ macOS x86_64 เป็น `NOT_TESTED`. รอบนี้ไม่ได้วัดเวลาและ RAM และไม่ได้อ้างการปรับปรุงภาษาไทยทั่วไป. Construction อื่นยังใช้ Admission ตามสัญญาของตน.

เสนอให้ Owner ตรวจผลรอบนี้และรัน Full Suite ก่อนตัดสินใจเรื่องการรับงาน. งานถัดไปที่เสนอคือให้ Track B แสดง Recipient และ embedded modality สำหรับ review เพื่อแยกข้อมูลที่ไม่ปรากฏใน summary ออกจาก claim ที่ไม่ผ่าน Admission. ข้อเสนอนี้ต้องอนุมัติแยก.

## Changed files และ SHA-256

ตรวจ SHA-256, mode และ symlink target ด้วย Python Standard Library. Inventory 484 → 487 รายการ. พบ 8 ไฟล์ที่เปลี่ยนตามขอบเขต. ไม่มีไฟล์เดิมหายหรือเปลี่ยน mode. พบ symlink 0 รายการใน inventory. ขอบตรวจตัด Git metadata, local venv และ bytecode cache ออก. Python syntax, Markdown links/anchors ที่เพิ่ม, trailing whitespace และ Mermaid static checks ผ่าน Exit `0`.

| File | Mode | SHA-256 |
| --- | --- | --- |
| [DESIGN.md](../DESIGN.md) | `100644` | `e6ba667c18796a6497521f81de80b4c7b2b90386a4f745a44f03281a64d8087a` |
| [task-022-help-request-composition-contract.md](../docs/task-022-help-request-composition-contract.md) | `100644` | `027a2d2174c0366d34f760fe6c713960b96d57519c1b0a047960fddb689b6413` |
| [__init__.py](../experiments/thai_pilot/__init__.py) | `100644` | `c61baee20d9629efa95a92f7339a7c221312dafe4f43e6fcee48c9513ffc4182` |
| [grammar.py](../experiments/thai_pilot/grammar.py) | `100644` | `d87b8647ca85ec49136c804241394082021201a37203bc761a5578b3a6725488` |
| [source_binding.py](../experiments/thai_pilot/source_binding.py) | `100644` | `19306e263cea51d24b288598696715d9c8fa2bcd163dc9de90570169ba6c431b` |
| [TASK_022_HELP_CLAIM_ADMISSION_REGRESSION.json](TASK_022_HELP_CLAIM_ADMISSION_REGRESSION.json) | `100644` | `0766679b3ad9f4d81ee2661b60240499b3b0b5bb5f3c9abd8709f87f4d1b9545` |
| [test_help_claim_admission.py](../tests/test_help_claim_admission.py) | `100644` | `47b723054af55c57ce133d8c7b4083d410991ab171267bbb56b1719465ca64dd` |

SHA-256 ของรายงานอยู่ในข้อความส่งมอบ.
