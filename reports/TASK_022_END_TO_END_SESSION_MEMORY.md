# TASK-022 · End-to-end Session Memory & Natural Conversation

**OPEN · Owner Verification และ Independent Review ค้างอยู่**

`feat/v0.1-contextual-conversation` · Experimental Thai Pilot Track B

## Public Session ก่อนและหลัง

[ก่อนพัฒนา 54 turns](TASK_022_SESSION_MEMORY_PUBLIC_BEFORE.json) · [หลังพัฒนา 54 turns คู่เดิม และ 9 project turns เพิ่มเติม](TASK_022_SESSION_MEMORY_PUBLIC_AFTER.json) · [Baseline เดิม 52 turns](TASK_022_INTEGRATED_CONTEXTUAL_CONVERSATION.md)

รัน Input สมมติผ่าน `new_session()` และ `step()` ต่อเนื่องตาม returned state โดยส่งคำตอบเข้า `StringIO`. ไฟล์ผลมี Input, API reply, ข้อความที่ sink ได้รับ, สถานะ, active store และ revision ทุก Turn. แถว short write แสดงข้อความที่ API เตรียมและ sink ว่างแยกกัน. ฟิลด์ `retrieved` ของรอบก่อนว่างเพราะ API เดิมยังไม่มี output นี้. ตรวจผลอ่านก่อนพัฒนาจากข้อความที่ส่งจริงและ active record ใน Turn นั้น. รอบหลังมี `retrieved` และ `plan_basis` จาก Public API โดยตรง.

| Input และบริบท | ก่อนพัฒนา | หลังพัฒนาและหลักฐาน |
| --- | --- | --- |
| «จำไว้ว่า ดิฉันมีสมุด 7 ตัว» | «รับทราบครับ ผมจะจำข้อมูลนี้ไว้ในแชตนี้» · เขียน t1:r1 | «ลักษณนามนี้ใช้กับสิ่งที่ระบุไม่ได้ครับ ใช้ลักษณนามอะไรดีครับ?» · `INVALID_CLAIM / CLASSIFIER_COMPATIBILITY`. Store ว่าง |
| «ดิฉันมีสมุดกี่ตัว?» | «ข้อมูลที่จำไว้คือ 7 ตัว» · ค่าจาก t1 | «ในแชตนี้ยังไม่มีข้อมูลที่คุณฝากให้จำครับ» · `UNKNOWN` |
| «จำไว้ว่า ดิฉันมีสมุด 7 เล่ม» | «มีข้อมูลเดิมอยู่แล้วครับ ระบุให้แก้จำนวนโดยตรงได้» · `CONFLICT` | «จำไว้ให้แล้วครับ» · เขียน t3:r1. ถามซ้ำที่ t4 ตอบ «สมุดมี 7 เล่มครับ» |
| «เดิมมี 7 เล่ม แต่ตอนนี้เหลือ 9 เล่ม» ต่อจากถามจำนวนสมุด | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | «แก้เป็น 9 เล่มแล้วครับ» · binding t4 และ write t5:r2. เก็บ t3:r1 ใน superseded พร้อม Source เดิม. หลังคุยเรื่องเหนื่อย t8 ยังอ่าน 9 เล่ม. การอ้าง 7 เล่มมาแก้ซ้ำที่ t9 คงค่า 9 |
| «อันนั้นสีอะไร?» หลังฝากจำสีสมุด | «ข้อมูลที่จำไว้คือ สีเขียว» · ค่าจาก t1 และไม่มี `context_origin` | «หมายถึงชิ้นไหนครับ?» · `UNRESOLVED`, retrieved ว่าง. ผู้ใช้ระบุ «สมุด» จึงตอบ «สมุดสีเขียวครับ» โดยใช้ pending t2 กับ Fact t1. ถามซ้ำต่อใน t4 ใช้ antecedent t3. หลังเปลี่ยนหัวข้อ t9 ถามกลับอีกครั้ง |
| «สีอะไร?» เมื่อจำสีสมุดและหนังสือไว้ | «ผมจำไว้มากกว่าหนึ่งอย่าง หมายถึงสิ่งไหนครับ?» | «หมายถึงชิ้นไหนครับ?» · `AMBIGUOUS`. ตอบ «หนังสือ» จึงอ่านสีม่วงจาก Fact t5 |
| «ดิฉันมีสมุดกี่เล่ม?» ใน Session ใหม่ที่ใช้ ID ซ้ำ | «ยังไม่มีข้อมูลที่จำไว้สำหรับสิ่งนี้ครับ» | «ในแชตนี้ยังไม่มีข้อมูลที่คุณฝากให้จำครับ» · ไม่มี active record. Control เพิ่มตรวจ Reset, Close และการแทน snapshot จาก instance อื่น |
| «แล้วเป้าหมายล่ะ» หลังเปิดเรื่องทางเดินสีเขียวแบบระบุชื่อ | Baseline เดิม P07 เปิดเรื่องแบบระบุชื่อแล้ว fallback | «ที่ฝากให้จำไว้คือ เพิ่มร่มเงาครับ» · ใช้ antecedent t8 และ goal ที่เขียน t2. ชุดหลังพัฒนาแยกสวนดาดฟ้ากับทางเดินสีเขียว และถามกลับเมื่อไม่มีตัวอ้าง |

ในการจำลองขนม short write ที่ t7 มี preview 6 ชิ้น แต่ระหว่างนั้นอ่าน t8 ยังได้ 8 ชิ้น. เมื่อ t9 ส่งสำเร็จจึงเขียน 6 ชิ้นพร้อม prior t6. t10 จำลองหัก 2 เป็น 4 ชิ้น โดย t11 ยังอ่าน 6 ชิ้น.

## ต้นเหตุและการแก้

- **Admission** `memory_language.read` เดิมตรวจ noun กับ unit แยกกัน แล้วส่ง `SET` ตรงเข้า Store. Exclusive key ยึดค่าแรกแม้ classifier ผิด. ตอนนี้กรอบเขียนตรวจ operands ที่มาจาก Turn และเรียก classifier license เดียวกับ Quantity Grammar. Invalid claim หยุดก่อน proposal. Noun-specific compatibility อยู่ใน Knowledge Resources และ Graph. [Memory Grammar](../experiments/thai_pilot/memory_language.py) · [Classifier composition](../experiments/thai_pilot/phrases.py)
- **Reference** `_memory_response` เดิมนับรายการก่อนตรวจ Discourse. เส้นทางใหม่ส่งเฉพาะ matching active revision ที่ผูกได้เข้า Planner. Published pending, explicit referent และ Source Turn เป็นหลักฐานคนละส่วน. Typed project slots และ admitted role, preference, event และ plan ใช้ reducer เดียว. [Session adapter](../experiments/thai_pilot/experimental_context.py) · [Dialogue Planner](../experiments/thai_pilot/planner.py)
- **Lifecycle** Reducer ใช้ exact Store base, same instance, TurnKey, revision และผล accepted ticket. `new_session` เริ่ม Store ใหม่แม้ ID ซ้ำ. History แบบ RAM เก็บค่าก่อนหน้าและ evidence ตามเพดาน. [Reducer](../experiments/thai_pilot/structured_memory.py) · [Runtime contract และ retention](../docs/task-022-integrated-contextual-conversation-contract.md#9-implemented-session-behavior)
- **Trace** ตัวอย่าง `classifier_transfer` t2 เก็บ `WRITE` พร้อม subject, Source Turn, Snapshot digest, spans ของ cue/actor/noun/cardinal/classifier และ graph path. `counts` t5 มี prior operand spans จาก Turn ใหม่. `references` t3 มี context origin t2 และ retrieved source t1. Open question อยู่ใน epistemic status `OPEN`.

อ่าน PyBot ที่ revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ผ่าน HTTPS. `references.resolve` เริ่มด้วยตัวอ้างว่างและอาศัย Turn ก่อนหน้า. `memory/saving.py` ใช้รูปแก้ไขพร้อมตัวชี้บริบทเฉพาะงาน. นำหลักการเรื่องการยืนยันตัวอ้างก่อนอ่านมาทดลองกับหลักฐาน exact ของโครงการ และใช้ generic reducer เพื่อลดการผูก revision กับ business domain. การตรวจนี้เป็น static source reading. [PyBot reference resolution](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py#L391) · [PyBot correction construction](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/saving.py#L59)

งานด้าน Dialog State Tracking ให้กรอบประเมิน state ต่อเนื่องผ่านหลาย Turn. งานการบ่งกลุ่มนามในภาษาไทยอธิบายว่าลักษณนามมีหน้าที่ในวลี. จึงเลือกตรวจ unit กับ noun ใน construction เดียว และทดสอบ state ที่เปลี่ยนหลังส่งคำตอบจริง. ทางเลือกแบบอ่านตามจำนวนรายการใน Store ประหยัดขั้นตอนแต่สร้าง false recall ที่พบใน baseline. ทางเลือกใช้ประวัติข้อความทั้งหมดเพิ่มพื้นที่เก็บและการเปิดเผยข้อมูล. Snapshot กับ revision แบบมีเพดานใช้ข้อมูลเท่าที่จำเป็นต่อกรอบนี้และพอร์ตตัว reducer ได้โดยไม่เพิ่ม dependency. [Dialog State Tracking review](https://aclanthology.org/2016.dnd-7.5/) · [Nominal-class Marking in Thai](https://so05.tci-thaijo.org/index.php/psujssh/article/view/75980)

## Test-first, transfer และ regression

| การตรวจบน CPython 3.14.8 / Darwin arm64 | Exit | ผลจริง |
| --- | ---: | --- |
| `python3 -B -m tests.test_task_022_session_memory --replay` ก่อนและหลัง | 0 ทั้งสองรอบ | 54 paired turns และ 9 supplemental project turns จาก API |
| `python3 -B -m unittest tests.test_task_022_session_memory` ก่อนแก้ Runtime | 1 | 5 methods · 35 failure callbacks, 5 error callbacks. [ผล RED](TASK_022_SESSION_MEMORY_TEST_FIRST.txt) |
| Test-first เพิ่มสำหรับ project reentry, closed/capacity, pending, scope และ opaque project slots | 1 ในรอบ RED | [Supplemental RED](TASK_022_SESSION_MEMORY_SUPPLEMENTAL_TEST_FIRST.txt) · [Scope RED](TASK_022_SESSION_MEMORY_SCOPE_TEST_FIRST.txt) · [Project RED](TASK_022_SESSION_MEMORY_PROJECT_TEST_FIRST.txt) |
| `python3 -B -m unittest tests.test_task_022_session_memory tests.test_thai_pilot_r22 tests.test_structured_memory_r21 tests.test_thai_pilot_r30 tests.test_thai_pilot_r30_integration` | 0 | 43 passed, 0 failed, 0 skipped |
| Broad suite ผ่าน `python3 -B -` และ `unittest` จาก `tests/test_*.py` ตามพาธเรียงลำดับ ยกเว้น `test_development_runner` ที่เรียก Git และ suite ใหม่ที่วัดแยก | 1 ทั้งสองรอบ | 940 methods ก่อน–หลัง. 918 methods ไม่มี failure หรือ full skip, 19 methods มี failure, 3 methods skipped. รวม 45 failure callbacks และ 12 skip callbacks (รวม subtests). ทั้งหมดตรงตาม ID |
| README `python3.14 -B -m experiments.thai_pilot --multi-turn` แบบ pipe | 0 | จำ 5 ชิ้น → จำลอง 2 ชิ้น → อ่าน 5 ชิ้น. คำชี้ถามกลับ → ระบุสมุด → อ่านสีเขียว. `/reset` แล้วไม่พบสีเดิม. `/debug` แสดง evidence ของ Plan |
| README `python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 B` แบบ pipe และ Python examples | 0 | Track B เขียนและอ่านความชอบน้ำชา. Engine ตอบทักทาย, Name API อ่าน «เมฆ» และ Pilot ตัวอย่างให้ `SUPPORTED COORDINATION ACKNOWLEDGE_INDEPENDENT` |

| การจัดประเภท Broad ครั้งสุดท้าย | ผล |
| --- | --- |
| EXISTING_PASS | 918 methods ตามขอบที่รัน |
| RESOLVED_FAILURE | 0 ใน Frozen broad. ปัญหา classifier และ false recall แก้ได้ใน Public oracle ใหม่ |
| BASELINE_RED | 19 methods ได้แก่ 4 failures ที่ method และ 15 methods ที่มี subtest failures รวม 45 failure callbacks |
| NEW_REGRESSION | 0 ในรอบสุดท้าย. รอบพัฒนาพบ R30 «มีกี่ชิ้น» หลังการจำลองไม่เห็นขนม เพราะไม่ได้ส่งตัวอ้างจาก simulation. แก้ให้ simulation ส่ง referent ของ fact เดิมและคงค่าจำนวนเดิม. [รอบกลาง](TASK_022_SESSION_MEMORY_REGRESSION_AFTER.json) |
| Skips | 3 full-method skips และ 9 subtest skips คงเดิม |

[Before exact IDs](TASK_022_SESSION_MEMORY_REGRESSION_BEFORE.json) · [Final exact IDs](TASK_022_SESSION_MEMORY_REGRESSION_FINAL.json) · [SHA-256](TASK_022_SESSION_MEMORY_SHA256.json)

ตัวเก็บผล Broad บันทึก `TestCase.id()` และ ID ของ subtest ที่ fail หรือ skip. ตรวจด้วย audit hook ที่กันการเรียก Git. Python Frozen tests ตรง SHA-256 ทุกไฟล์. Oracle ใหม่แยก `INVALID_CLAIM` ใน validation จาก `NO_CHANGE` ในผล correction ตาม Frozen R30. ผล RED แรกเก็บไว้พร้อม expectation ที่เขียนในรอบนั้น.

Transfer ในชุดที่ประกาศใช้ classifier ที่ผูกคำนามแบบ explicit 2 คู่ (สมุด + เล่ม/ตัว), Project Graph 3 คู่ตรวจ (จักรยาน + เล่ม/คัน และ correction + ตัว) และหน่วยเปิด 1 family (ขนม + ชิ้น โดยทดสอบ failed receipt, correction และ simulation). หลักฐานนี้ครอบคลุมวิธีตรวจในชุดดังกล่าว. Broad Regression รวม Name, Structured Memory, Session Isolation, Partial/Shared Ownership, HELP, Project Graph, WordNet, Negation และ Contextual Conversation.

### Documentation Consistency และ Architecture Diagram Review

ทวน README, DESIGN และสัญญาที่ได้รับผลกระทบกับ Public API, CLI และโครงสร้างแพ็กเกจ. `python3.14 --version` ให้ 3.14.8, `python3 -B -m pip check` ให้ `No broken requirements found` ใน environment ปัจจุบัน และ compile ผ่าน 61 ไฟล์ด้วย Standard Library. ทั้งหมด Exit 0. ตรวจ relative links/anchors 573 จุดและ trailing whitespace ในเอกสารห้าไฟล์ ได้ 0 ปัญหา. ตรวจ Mermaid แบบ static ได้ 40 declarations, 61 arcs, subgraphs สมดุล และทิศทางจาก Admission/Retrieval ผ่าน Planner แล้วจึง commit ตาม receipt. ตรวจชื่อและป้าย `Implemented and integrated` กับซอร์ส. Mermaid rendering คง `NOT_TESTED`.

## ข้อสังเกตและขอบรอตรวจ

- ผู้ใช้แก้จำนวนที่ให้มาผิดได้โดยส่งคำสั่งเต็มใหม่ และทวนค่าหลังออกนอกหัวข้อได้. คำตอบตรงอย่าง «สมุดมี 9 เล่มครับ» และ «สมุดสีเขียวครับ» สั้นลง. คำถาม «หมายถึงชิ้นไหนครับ?» มีประโยชน์เมื่อขาดตัวอ้าง. หลักฐานนี้มาจากบทสนทนาควบคุมกับ Runtime จริง.
- คำตอบข้อสรุปและเป้าหมายยังใช้ «ที่ฝากให้จำไว้คือ …». ระบบยังบอกลำดับงานแรกของโครงการจาก goal อย่างเดียวไม่ได้. ข้อความซับซ้อนอย่างการเริ่มทำกิจกรรมและ negated completed event อยู่นอกกรอบการจำแบบย่อ. กรอบที่อ่านไม่ได้บางส่วนยังใช้ fallback ทั่วไป. การถามชี้แจงในหลายแผน/เหตุการณ์ยังไม่มีการผูกคำตอบสั้นข้ามทุกชนิด. คำสั่งจำนวนแบบคำอ่าน, การย้าย legacy snapshots, ประวัติแบบถามภาษาธรรมชาติ และตัวอ้างข้ามหลายหัวข้อยังอยู่นอกขอบ.
- Human naturalness, Owner held-out, Independent Review, Owner Full Suite/Clean Clone, Remote CI, Linux/Windows และ Mermaid rendering เป็น `NOT_TESTED` ในรอบนี้. Owner Commit/Push/Merge ยังไม่มีหลักฐาน. งานถัดไปที่เสนอคือ Owner ตรวจบทสนทนาและตรวจ Full Suite ราย ID ใน Branch ปัจจุบันก่อนตัดสินสถานะ TASK-022.
