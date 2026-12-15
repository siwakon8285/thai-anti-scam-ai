# TASK-022 · Generalized Help Request Composition R1

**GENERALIZED_HELP_REQUEST_COMPOSITION_READY_FOR_INDEPENDENT_REVIEW** · TASK-022 `OPEN` · Python 3.14.8, macOS 27.2.1 arm64. รอบนี้ใช้ข้อความสาธารณะจากโจทย์และข้อความสมมติใน unittest.

## Root cause และเส้นทางหลักฐาน

Owner R2 ส่งสามกรณีที่พบคำครบแต่ไม่มี Candidate. รัน `analyze()` ซ้ำก่อนแก้แล้วได้ `UNSUPPORTED / UNSUPPORTED_CONSTRUCTION` ทั้งสาม. Lexical lattice มี `r28.help.sense` (`VERB/HELP`, `R28_PROJECT_RESOURCE`, `BARE_BENEFICIARY`) และ `r17.help.sense` (`REQUEST_HELPER`, `R17_PROJECT_RESOURCE`) บนช่วง «ช่วย» เดียวกัน. `s.175` เป็น lexical-only. Actor, Recipient, softener, ability และ polar ที่กล่าวถึงอยู่ใน lattice ตามแต่ละข้อความ.

1. `grammar.parse().core_readings` เรียก `_interaction` ใน compositional path. Benefactive branch เดิมต้องพบ `WH` ก่อนหรือหลัง Recipient และจำกัด Actor ตามสัญญาคำถามเปิด.
2. ในทางเลือก `_clause`, `_event` รับ `NOUN` หรือ `WH` เป็น Theme. `PERSON` ที่อยู่หลัง HELP จึงเหลือใน `cursor.rest`. `_ability_or_permission` ตัด `ABILITY` แล้วเรียก `_event` จึงติดข้อจำกัดเดียวกัน. ส่วน `_nominal_advice` และ `_guidance` ใช้ sense ของคำช่วยนำหน้า construction แบบขอคำแนะนำ.
3. `_interaction` เรียก `_help_event` เพื่อประกอบ Actor → Recipient, scope ของ polarity, modality และ Act จาก path ที่อ่านครบ. `_frame_reading` ส่ง evidence จาก lexical edges เดิมและเก็บ softener แยกเป็น PragmaticEvidence. `__init__._registered_reading` และ `source_binding.admit_candidate` ตรวจ path, ownership และ coverage ก่อน Arbitration.
4. `planner._plan_with_frame_grants` ตรวจ exact Frame, Act และ Relation กับ owner ที่ผ่าน Admission. เมื่อมี Grant แล้ว `_help_reply` ใช้ผลตีความเลือกเป้าหมายการตอบ และ `realization.help_event_clause` รักษาผู้ช่วย ผู้รับ และขอบปฏิเสธในภาษาไทย. ทดสอบปฏิเสธ path ต่าง Analysis และ Frame/Act ที่ทำสำเนา.

เลือกประกอบผ่าน valency ที่มีอยู่เพื่อรักษาความต่างของสอง lexical senses และ trace ระดับ token. การเพิ่มข้อความสำเร็จรูปทำให้ต้องดูแลแยกตามคำลงท้ายและสรรพนาม. การเปลี่ยน generic Theme ให้รับบุคคลทุกกริยาจะกระทบ ACTOR/Theme ใน construction อื่น. การอนุมานจาก turn ก่อนต้องมีสัญญาเรื่อง antecedent. เส้นทางที่เลือกใช้ schema และ Standard Library เดิมสำหรับตรวจซ้ำและพอร์ต โดยไม่มีการเก็บหรือส่งข้อความเพิ่ม. [Behavioral Contract และแหล่งวิจัย](../docs/task-022-help-request-composition-contract.md)

## Public Runtime และ contrast

ผลจาก `python3 -B -` เรียก `experiments.thai_pilot.analyze` และ `experimental_context.step` ผ่าน sink ใน RAM.

| ID | Input | Act / ผลที่เผยแพร่ |
| --- | --- | --- |
| P1–P4 | คุณช่วยผมได้ไหม / คุณช่วยผมหน่อย / คุณช่วยผมหน่อยได้ไหม / คุณช่วยผมหน่อยได้ไหมครับ | REQUEST_ACTION · อยากให้ผมช่วยเรื่องอะไรครับ? |
| P5 | คุณช่วยเขาได้ไหม | CONFIRM · ขอทราบเรื่องที่ถามก่อนครับ จะได้บอกว่าผมช่วยคนที่พูดถึงได้แค่ไหน |
| P6 | ผมช่วยคุณได้ไหม | OFFER_ACTION · ขอบคุณที่เสนอจะช่วยผมครับ |
| N1 | คุณไม่ช่วยผม | SHARE · เข้าใจครับ ที่คุณบอกคือผมไม่ช่วยคุณ |
| N2 | คุณช่วยผมไม่ได้ | SHARE · เข้าใจครับ ที่คุณบอกคือผมช่วยคุณไม่ได้ |
| N3 | คุณช่วยได้ไหม | CONFIRM / SKILL_LIMIT · ผู้รับว่าง คงแผนเดิม |
| N4 | ช่วยผมหน่อย | UNSUPPORTED · คง lexical SPEAKER และไม่มี Grant |
| N5 | คุณช่วยเขาหน่อยได้ไหม | REQUEST_ACTION · อยากให้ผมช่วยคนที่พูดถึงเรื่องอะไรครับ? |

CLI แบบ pipe และ `--multi-turn` จบ Exit `0` และแสดงคำตอบ P4 กับ P6 ตามลำดับ. Session replay P3 → N4 → P6 ยืนยัน `PUBLISHED` ครบสาม Turn และ `NO_CHANGE` โดย memory object เดิมในแต่ละ Turn. ไม่มีการอนุมาน Actor ของ N4 จาก Turn ก่อน.

## Test-first, transfer และ regression

- **RED → GREEN** คำสั่ง `python3 -B -m unittest -v tests.test_generalized_help_request_composition`. ก่อนแก้ Runtime Exit `1`, 6 methods, 17 failures ได้แก่ P1–P6, N1/N2/N5, T1–T7 และ ownership method ที่ยังไม่มี supported control. หลังแก้ Exit `0`, ผ่าน 6/6 methods. คง Expected Results ที่ตรึงไว้ก่อนรัน.
- **Transfer** T1–T2 ผ่าน 2/2 สำหรับสรรพนาม `ฉัน`, spacing, alternative polar และเครื่องหมายคำถาม. T3–T7 ผ่าน 5/5 สำหรับผู้กระทำบุคคลที่สาม, ability negation, intended negation, assertion และ predicate-negated confirmation. เส้นทางเดิม WH beneficiary สองลำดับกับ advice ผ่าน 3/3. Controls สี่กรณีผ่าน 4/4 สำหรับ verb ที่ไม่มี license, ลำดับ softener ที่ไม่อนุญาต, OOV ท้าย clause และ quotation. ตรวจกับ public R28 และ Owner harness เพิ่มด้วย `python3 -B -m unittest -v tests.test_generalized_help_request_composition tests.test_thai_pilot_r28 tests.test_owner_human_evaluation_r2` ผ่าน 22/22, Exit `0`.
- **Candidate ownership** O1–O3 ผ่าน 3/3 สำหรับ copied Frame, copied Act และ projection ต่าง Analysis. Foreign lexical path ได้ `FOREIGN_LEXICAL_PATH`. Required edge-budget cutoff คืน `ABSTAIN` พร้อม Frame ว่างและไม่มี Grant.
- **Existing Regression** ใช้ `python3 -B -` กับ `unittest` discovery ของ `tests/test_*.py` และเก็บสถานะจาก `addSuccess`, `addFailure`, `addError`, `addSkip` และ `addSubTest` ด้วย `test.id()`. ยกเว้น focused suite ของงานนี้กับ module ที่ต้องใช้ Git. ก่อนและหลัง Exit `1` เท่ากัน. Methods 905 รายการ (pass 843, fail 52, error 4, skip 3) และ subtests 4,176 รายการ (pass 4,060, fail 103, error 4, skip 9) ในแต่ละรอบ. เมื่อ method มี subtest fail/error จะนับสถานะ method และ subtest แยกกัน.
- **NEW_REGRESSION** 0 Test IDs หรือ Subtest IDs ที่มีสถานะเปลี่ยน ถูกเพิ่ม หรือหาย.
- **BASELINE_RED** 56 methods และ 107 subtests มี Fail/Error เดิม. รายการมีปัญหาความเข้ากันได้ของ Planner, Source Binding และ assessment fixtures ที่พบก่อนแก้ HELP. [รายการ ID และสถานะ](TASK_022_HELP_REQUEST_REGRESSION.json)
- **BLOCKED_DEPENDENCY** 12 methods ใน `tests.test_development_runner` ต้องอ่าน Git checkout จริง. `python3 -B -m scripts.run_tests` รอ Owner ตาม Quality Gate. Remote CI, Commit, Push และ Merge รอหลักฐาน Owner.

## Closing gate, ขอบเขต และ Owner Evaluation

ตรวจ README กับ public Python API และ CLI แบบ pipe โดยใช้ Python ที่ติดตั้งอยู่. `./.venv/bin/python` ใน checkout นี้เรียกไม่ได้ และ interpreter ที่ใช้ทดสอบไม่มี `prompt_toolkit` และ `wcwidth`. Production Terminal แบบ interactive จึงเป็น `NOT_TESTED` สำหรับรอบนี้. Linux, Windows และ macOS x86_64 เป็น `NOT_TESTED`. ตรวจ Mermaid ใน README และ DESIGN แบบ static เทียบ node, ทิศทาง, ขอบเขต Pilot และเส้นทาง Grammar → Candidate Admission → Frame Grant → Planner. Mermaid rendering เป็น `NOT_TESTED`.

ข้อจำกัดหลักคือขอบ direct clause, การละ Actor, รูปสลับตำแหน่งนอก grammar ที่ทดสอบ และคำตอบต่อเนื่องเมื่อผู้ใช้ระบุหัวข้อใน Turn ถัดไป. N3 ยังใช้คำตอบ generic ของ SKILL เดิม. รูปถามเชิงอ้อมที่มีบุคคลที่สามใช้ softener เป็น cue แยกคำขอจากคำถามความสามารถ คำถามจริงอาจใช้บริบท น้ำเสียง และเจตนาต่างจากตัวอ่านครั้งเดียว. การบอกว่า «จะไม่ช่วย» เก็บเจตนาที่จะไม่ทำและ scope โดยยังไม่มีการยืนยัน antecedent สำหรับการปฏิเสธข้อเสนอ. ผลชุดพัฒนาและ regression มีขอบตาม oracle ที่ตรึงไว้.

เสนอให้ Owner replay P1–P6 และ N1–N5 ใน Track A แล้วใช้ตัวอย่างใหม่ที่ Owner เก็บแยกวัด role assignment, intended speech act, scope, appropriateness และความเป็นธรรมชาติ. ใน Track B ควรให้คะแนนแยกกรณีที่มี antecedent ชัด, การละผู้ช่วย/ผู้รับ และการตอบด้วยรายละเอียดหลังคำถามกลับ. Track C ใช้เป็นข้อมูลเทียบสำหรับ Production Conversation ตามสัญญา harness. ผล aggregate ของ Owner ใช้ตัดสินการรับงาน ส่วนชุดและคำตอบ Held-out อยู่กับ Owner. [Owner Human Evaluation R2](OWNER_HUMAN_EVALUATION_R2_HARNESS.md)

## File integrity

ตรวจด้วย Python Standard Library จาก Repository Root. SHA-256, file modes และ symlink targets เทียบกับ inventory ก่อนแก้. ขอบเขตตัด Git metadata, local venv และ bytecode caches ออก. ตรวจเป้าหมายลิงก์ Python ของ venv แยกและพบว่า target ของ `python3.14` ไม่มีอยู่ในเครื่อง.

Inventory 480 → 484 รายการ. พบไฟล์เปลี่ยนตามขอบเขต 9 รายการ ไม่มีไฟล์เดิมหายหรือเปลี่ยน mode. Symlinks ใน inventory 0 รายการ. Python syntax, Mermaid static syntax/paths, Markdown links ที่เพิ่ม และ trailing whitespace ผ่าน Exit `0`.

| File | Mode | SHA-256 |
| --- | --- | --- |
| [DESIGN.md](../DESIGN.md) | `100644` | `dd30c92d8575d48e3a8c3b4f289911e3d99b2e7d79a71c4ed0ccbf04734915f1` |
| [README.md](../README.md) | `100644` | `0c339f2f82a57632448d7903b67c0989ed613940d0160caee3b0fd22a44c799f` |
| [task-022-help-request-composition-contract.md](../docs/task-022-help-request-composition-contract.md) | `100644` | `7b2a835154d7e96a444850eb732e177868963b998c900dbce8e373f3e30b8110` |
| [grammar.py](../experiments/thai_pilot/grammar.py) | `100644` | `41ed3d8d63152ecfc2f18712cc56f04e7ea0fd7aa8fd939a6a1d9d3dd5e62d57` |
| [planner.py](../experiments/thai_pilot/planner.py) | `100644` | `01f5b40ee130743acd97c62e14eea52a8688ce0d1a07116ec934ced6db7a3287` |
| [realization.py](../experiments/thai_pilot/realization.py) | `100644` | `ddb4ebf6a41eafd6b0f48e19bea8f9c7473e19968d1b0f19798c8024fe70bb64` |
| [TASK_022_HELP_REQUEST_REGRESSION.json](TASK_022_HELP_REQUEST_REGRESSION.json) | `100644` | `9c502c2b1ecd28e333a82ab575bcd1ecaefa5c778afc9e59d773598cd32b63da` |
| [test_generalized_help_request_composition.py](../tests/test_generalized_help_request_composition.py) | `100644` | `02556c0e0780b14ce6feb8cde8493139024bcf48afe0eae2817bca9251bd2132` |

SHA-256 ของรายงานฉบับนี้อยู่ในข้อความส่งมอบ.
