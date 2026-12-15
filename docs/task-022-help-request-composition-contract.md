# TASK-022 · Generalized Help Request Composition R1

## ขอบเขตและหลักฐานก่อนแก้ Runtime

Pilot แบบ compositional ใช้ lexical path ที่มี `VERB/HELP` แบบ grounded และ argument license `BARE_BENEFICIARY`. `r28.help.sense` ใช้ผู้รับความช่วยเหลือเป็น argument. `r17.help.sense` เป็น `REQUEST_HELPER` สำหรับนำหน้า construction อย่างการขอคำแนะนำ. `s.175` เป็น lexical-only. ทั้งสามคงแหล่งที่มาของตนเอง.

`grammar._interaction` ต้องมี `WH` สำหรับเส้นทาง benefactive เดิม. `_event` รับ `NOUN` หรือ `WH` ในช่อง Theme และทิ้ง path ที่เหลือ `PERSON`. `_ability_or_permission` เรียก `_event` โดยตัดท้าย ability ออก จึงติดข้อจำกัดเดียวกันเมื่อมีผู้รับ. ช่องว่างอยู่ก่อน `_frame_reading` และ Candidate Registration. ใช้ `Frame.actor` และ `Frame.recipient_label` ที่สัญญา R28 มีอยู่แล้ว. [สัญญา R28](thai-pilot-r28-contract.md)

งานศึกษาวัจนกรรมอ้อมและคำแสดงการถามภาษาไทยรองรับการแยกรูปคำถามจากหน้าที่การสื่อสาร. ข้อกำหนดด้านล่างเป็นการเลือกอ่านใน Pilot จากบทบาทและคำประกอบที่มีในข้อความ. [คำแสดงการถามในภาษาไทย](https://so03.tci-thaijo.org/index.php/jletters/article/view/130926) · [วัจนกรรมอ้อมของผู้พูดภาษาไทย](https://so05.tci-thaijo.org/index.php/spurhs/article/view/116251)

PyBot snapshot `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` แยกการอ่านข้อความจากการจัดประเภทคำตอบที่ผู้ใช้ต้องการใน `observe` และเว้นช่องเมื่อหลักฐานไม่พอ. Pilot ใช้หลักการแยกการตีความและแผนตอบ และตรึงสิทธิ์ไว้ที่ Candidate ของข้อความปัจจุบัน. [PyBot intent observer](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/intent.py)

## Expected Semantics ที่ตรึงก่อนแก้ Runtime

ใช้คำบ่งชี้บุคคลก่อนกริยาเป็น Actor และหลัง head เป็น Recipient. คำปฏิเสธตำแหน่งหน้ากริยาครอบ predicate. `ไม่ได้` ตำแหน่งท้ายหลัง Recipient และ `ABILITY_NEG` ครอบความสามารถ. `จะไม่` ระบุเจตนาที่จะไม่ทำ ใช้ reported event และเก็บ `INTENDED`; การยืนยันว่าเป็นวัจนกรรมปฏิเสธข้อเสนอที่เกิดก่อนหน้าต้องมีหลักฐานเพิ่ม. คำลงท้ายสุภาพคงอยู่ใน evidence และ register. `หน่อย` คงอยู่ใน pragmatic evidence. `ได้` ในคำถามหรือคำขอคง `ability=True` และ `embedded_modality=ABLE`. เมื่อเป็นการบอกเล่าความสามารถโดยตรง modality อยู่ที่ Frame.

| ID | ข้อความ | Act และ Frame modality | Actor → Recipient | ขอบเขต |
| --- | --- | --- | --- | --- |
| P1 | คุณช่วยผมได้ไหม | REQUEST_ACTION / REQUESTED | ADDRESSEE → SPEAKER | ABLE อยู่ในคำถามที่ใช้ขอ |
| P2 | คุณช่วยผมหน่อย | REQUEST_ACTION / REQUESTED | ADDRESSEE → SPEAKER | softener |
| P3 | คุณช่วยผมหน่อยได้ไหม | REQUEST_ACTION / REQUESTED | ADDRESSEE → SPEAKER | softener และ ABLE |
| P4 | คุณช่วยผมหน่อยได้ไหมครับ | REQUEST_ACTION / REQUESTED | ADDRESSEE → SPEAKER | softener, ABLE, POLITE |
| P5 | คุณช่วยเขาได้ไหม | CONFIRM / QUESTIONED | ADDRESSEE → THIRD_PARTY | ถามความสามารถเป็นค่าเริ่มต้นเมื่อไม่มี softener |
| P6 | ผมช่วยคุณได้ไหม | OFFER_ACTION / QUESTIONED | SPEAKER → ADDRESSEE | เสนอช่วยในรูปคำถาม ABLE |
| N1 | คุณไม่ช่วยผม | SHARE / ASSERTED | ADDRESSEE → SPEAKER | NEGATIVE / PREDICATE |
| N2 | คุณช่วยผมไม่ได้ | SHARE / ABLE | ADDRESSEE → SPEAKER | NEGATIVE / MODAL |
| N3 | คุณช่วยได้ไหม | CONFIRM / QUESTIONED | ADDRESSEE → ∅ | คง SKILL เดิม ไม่มีผู้รับ |
| N4 | ช่วยผมหน่อย | UNSUPPORTED | ∅ → ∅ ในผลเชิงความหมาย | คง lexical SPEAKER และไม่อนุมาน Actor |
| N5 | คุณช่วยเขาหน่อยได้ไหม | REQUEST_ACTION / REQUESTED | ADDRESSEE → THIRD_PARTY | softener ทำให้เป็นคำขอช่วยบุคคลที่สาม |

## Transfer Evidence และ Invariants

ประกอบ direct clause ด้วย slot บุคคล, predicate ที่มี beneficiary license และ cues ที่ได้รับอนุญาตตามตำแหน่ง. เมื่อไม่มีคำขอหรือคำถาม ให้รับรู้เป็นเหตุการณ์เมื่ออ่านครบ. คำถามที่มี POLAR หรือ `?` แต่ขาด cue สำหรับคำขอหรือข้อเสนอให้คง CONFIRM. ใช้ `REQUESTED` เฉพาะ Actor ADDRESSEE ที่มี softener หรือคำถามความสามารถที่มี Recipient SPEAKER. `OFFER_ACTION` ต้องมีคำถามความสามารถและคู่ SPEAKER → ADDRESSEE. กรณีละ Actor ที่มี Recipient, คำพูดอ้างตรง, ส่วนท้ายไม่ครบ และขอบเขตที่ไม่รองรับต้องไม่มีคำขอ HELP ที่นำไปตอบ. คำถาม Benefactive แบบ WH และคำขอคำแนะนำด้วย REQUEST_HELPER รักษาสัญญาเดิม.

Transfer ใช้การแทนสรรพนาม คำถามคนละรูป ช่องว่าง ขั้วปฏิเสธคนละตำแหน่ง และเปรียบเทียบกับ WH/advice และกิจกรรมที่ไม่มี beneficiary license. หลักฐานต้องมาจาก lexical path ของ Candidate ที่ได้รับ Admission. Planner ต้องรับ exact Frame และ Act จาก owner เดียวกัน. NIL, copied Frame, copied Act และ path ต่าง Analysis ใช้ให้สิทธิ์เผยแพร่ไม่ได้.

คำขอที่ขาดหัวข้อให้ถามต่อโดยอ้างถึง Recipient ตามหลักฐาน. คำเสนอให้รับรู้ข้อเสนอ. คำถามความสามารถคงขอบเขตคำถามและขอรายละเอียดเท่าที่จำเป็น. คำปฏิเสธให้กล่าวถึงความหมายที่ผู้ใช้สื่อโดยไม่ยืนยันว่าเหตุการณ์หรือความสามารถนั้นเป็นข้อเท็จจริง. ข้อความส่วนนี้เป็นสัญญาระดับความหมายและแผนตอบ. ข้อความตอบทดสอบด้วยส่วนที่ยืนยันความหมายและการไม่สลับบทบาท.

## Claim-to-Evidence Admission

ก่อนแก้ Runtime กำหนดให้ผลจาก Grammar เป็นหลักฐานของ construction สำหรับ exact Analysis, Snapshot, TextView และ lexical path เดิม. Candidate จะผ่าน HELP_BENEFACTIVE Admission ได้เมื่อ Frame, Act, scope และ claim ประกอบตรงกับ reading ที่ Grammar ผลิตบน path นั้น. การสร้าง Candidate ใหม่ด้วย records ที่ถูกต้องยังผ่านได้. การเปลี่ยน Actor, Recipient, Act, requested roles, polarity, modality, embedded modality, ability, negation target หรือ scope ต้องคืน `HELP_CLAIM_EVIDENCE_MISMATCH`. การตัดชื่อกฎยังต้องถูกปฏิเสธเมื่อ path นั้นมี HELP_BENEFACTIVE ที่ Grammar ออกหลักฐาน. กรณีเสนอชื่อกฎโดยไม่มี reading จาก Grammar บน path นั้นคืน `HELP_CLAIM_EVIDENCE_MISSING`. Candidate ที่ถูกปฏิเสธไม่มี Frame Grant และไม่ถึง HELP Realizer.

หลักฐานถ่ายทอดข้ามสรรพนาม, ผู้รับ, รูปคำถาม, ขั้วปฏิเสธ และหลายอนุประโยค โดยตรึง Frame และ Act ที่มีสิทธิ์พร้อมขอบ clause เดิม. WH Benefactive สองลำดับ, Advice, Graph, Independent Clause และ Partial ใช้สัญญาเดิม. หลักฐานก่อนแก้จาก Independent Frame Role Audit ชี้ที่ `source_binding.admit_candidate` และ `assessment_binding.validate_candidate_evidence` ซึ่งตรวจ identity กับ coverage แต่ HELP ไม่มี typed Event หรือ fragment reference ให้ตรวจค่าของ claim ต่อ. เมื่อ recapture Candidate ใหม่ Planner จึงได้รับสิทธิ์จาก owner ใหม่แม้ค่า Recipient หรือ Negation Target ไม่ตรงกับ grammar slots.
