# TASK-022-R4 · Conversational Quality

## Expected Results ก่อนแก้ Runtime

ขยายตัวอย่าง `ACTIVITY_STATUS / COMPLETION` ในสัญญา R2 ด้วย `ATTACH_DOCUMENT` และ `SEND_DOCUMENT` สำหรับขั้นตอนของผู้ใช้ที่มีหลักฐานจากกริยาและกรรมร่วมกับ `เหลือ` หรือ `ยังต้อง` ให้ถามยืนยันสถานะขั้นตอนเดียวเมื่อระบุผู้พูดได้หรือเป็นรูปละประธานของการเล่าโดยตรงที่ไม่มีเจ้าของคู่แข่ง ใช้ชนิดคำถามเดิมและ provenance จาก publication จริง คำตอบ «ยังเลย» ต้องแก้เฉพาะขั้นตอนที่ถาม การปฏิเสธ สถานะสำเร็จ ข้อความอ้าง คำถามสมมติ ขั้นตอนในอนาคต และหลายขั้นตอนที่กำกวมต้องไม่สร้างคำถาม completion ชนิดนี้ ไม่อ้างว่าบอตรับหรืออ่านไฟล์ ตรวจแล้ว หรือส่งแทนได้

รับคำประเมินเชิงขำที่ระบุสิ่งที่ประเมินกับขั้วบวกโดยตรง ใช้ lexical class ของมุก เรื่องตลก หรือคำแซวร่วมกับกริยาประเมินและส่วนขยาย ไม่ยืนยันว่าได้ฟังหรือรู้เนื้อหา ไม่สร้าง affect owner หรือ context จากเสียงหัวเราะลำพัง กรณีปฏิเสธ คำถาม คำอ้างและคำสมมติห้ามตอบรับเป็นคำประเมินบวก การรับเรื่องของหายต้องสะท้อนเฉพาะข้อมูลที่ผู้ใช้ให้ รวมถึงการเกิดซ้ำเมื่อมีหลักฐานเท่านั้น

คง Legacy C08 ให้ตอบตัวตนหรือความสามารถตามหลักฐานที่ resolver เลือก ผลเดิมของ `process_text()` และ Legacy route เป็นข้อกำหนด การรับคำทักเพิ่มด้วย Conversational Session จะต้องเสนอ Owner เป็นการเปลี่ยน precedence หรือสัญญาผลตอบ Legacy คง `revision`, Name Memory authorization, หน้าต่างบริบทหนึ่ง Turn และประวัติคำตอบสามรายการตามเดิม

ส่วนขยาย descriptor มี `theme` เป็นคำนามจาก catalog ที่ใช้ในคำถามจริง เพิ่มท้าย `question_wire` เฉพาะเมื่อ field มีค่า คำถามเดิมคง bytes และ digest เดิม คำถามที่ใช้ theme ต้องตรงกับ receipt ของ ticket ที่ accept แล้ว กรณี sink เขียนด้วย encoding ที่แสดงคำตอบไม่ได้หรือ stream ถูกปิด ให้ finalize เป็น unconfirmed เช่นเดียวกับ `OSError` โดยคงชื่อที่ commit แล้ว กรณีนี้จำกัดอยู่ใน callback สำหรับ write และ flush

## Fresh exploratory หลังตรึง Runtime

ล็อกความหมายจากตารางก่อนรัน กลุ่มละ Session ว่าง ใช้คำตอบและ receipt ของ Turn ก่อนจริงทุกครั้ง ตรวจเมื่อจบกลุ่มโดย Agent และแยกผลจากชุดพัฒนาและ Human Evaluation

| กลุ่ม | ข้อความตามลำดับ | สิ่งที่ตรวจ |
| --- | --- | --- |
| X01 | «ฉันยังต้องแนบรูป» → «แล้ว» | ถามเฉพาะรูป และผูก `COMPLETE` กับคำถามนั้น |
| X02 | «ตอนนี้เหลือส่งงานคับ» → «ไม่รู้» | ถามสถานะส่งงานและรับว่าไม่ทราบ |
| X03 | «พี่เขายังเหลือแนบหลักฐาน» → «ยังเลย» | ไม่มีคำถามที่ยืนยันว่าเป็นงานของผู้ใช้ |
| X04 | «ผมวางสมุดสีแดงไว้» → «อันนั้นสีอะไร» → «อันนั้นสีอะไร» | ตอบสีจาก Turn แรก แล้วถามเมื่ออายุหลักฐานหมด |
| X05 | «ผมมีแก้วสีแดงกับแก้วสีฟ้า» → «อันนั้นสีอะไร» | คงสองผู้สมัครและถามให้เลือก |
| X06 | «ผมเบื่อครับ อยากคุยเรื่องนี้ต่อ» → «นิดหน่อย» | ผูกระดับกับคำถามเรื่องความเบื่อที่เพิ่งเผยแพร่ |
| X07 | «เพื่อนผมเสียใจครับ» → «ตอนนี้ฉันไม่เสียใจแล้ว» | เจ้าของและขั้วเปลี่ยนตามข้อความแต่ละ Turn |
| X08 | «คำแซวเมื่อครู่ฮาจริงนะ» → «ไม่ใช่แบบนั้น» | รับคำประเมินแล้วขอจุดแก้เมื่อมีการปฏิเสธถ้อยคำ |
| X09 | «เอกสารหายครั้งแรกเลย» → «อันนั้นกู้ได้ไหม» | รับปัญหาโดยไม่เติมว่าเกิดซ้ำ ไม่รับปากว่ากู้ได้ |
| X10 | «ตอนนี้ยังต้องอัปโหลดรูป» → «ยังเลย» | เข้าใจขั้นตอนอัปโหลดและผูกคำตอบกับขั้นตอนนั้น |
| X11 | «ฉันยังต้องแนบเอกสาร» → «เปลี่ยนเรื่องนะ สวัสดีครับ» → «ยังเลย» | คำถามเดิมไม่ตามข้ามหัวข้อ |
| X12 | «หวัดดีค้าบ คุณคือใคร แล้วทำอะไรได้» | รับคำทักและตอบสองคำถามโดยไม่เกินความสามารถ |

**ผล 9/12 กลุ่ม · 25 Turns · Exit 0** X01–X08 และ X11 ตรงจุดตรวจ X03 เลี่ยงการอ้างผิดแม้คำตอบแรกยัง generic X04 คืน `CONTEXT_EXPIRED`, X05 คืน `MULTIPLE_TARGETS`, X06 ผูก `LOW` กับคำถามจริง X07 ลำดับเจ้าของเป็น THIRD_PARTY → SPEAKER และขั้วเป็น POSITIVE → NEGATIVE X09 ขาดรูปกรรมและส่วนบอกครั้งแรกใน grammar ของการสูญหาย รวมถึงความสามารถให้คำแนะนำการกู้คืน X10 ขาดกริยาอัปโหลดใน catalog X12 มี GREET แต่คำถามประสมยังไม่ได้คำตอบครบ คงผลหลังรันโดยไม่ปรับกฎจากชุดนี้

## Before และ After ภายใต้เงื่อนไข R3

macOS arm64 / CPython 3.14.8 ใช้ [วิธี replay จาก R3](contextual-conversation-r3.md#วิธีทำซ้ำ) กับข้อมูลเดิม 109 Turns เริ่ม session ว่างและตรวจข้อความที่ sink รับทุก Turn รัน R4 ซ้ำและเทียบผลแบบ deterministic แยกเกณฑ์ระดับ frame/act, การเลือกกลยุทธ์, ความเหมาะสมของถ้อยคำ และหลักฐานข้าม Turn

| มิติ | TASK-020 · 34 Turns | TASK-021 · 63 Turns / 38 Sessions | R5 fresh เดิม · 12 Turns |
| --- | --- | --- | --- |
| Main interpretation | Intent 10/10 คงเดิม | 51/63 → 53/63 | รันครบ 12/12 |
| Dialogue Acts | — | 49/63 → 51/63 | — |
| Context ตามเกณฑ์ชุดเดิม | 5/9 คงเดิม | 14/18 → 15/18 | F07–F09 เป็นคนละเงื่อนไข |
| Cross-turn binding จาก resolution ที่มี origin | 0 คงเดิม | 2 → 3 | 0 คงเดิม |
| Name Memory | 13/13 คงเดิม | 63/63 คงเดิม | 12/12 คงชื่อว่าง |
| Response strategy | 5 SOCIAL_ACK, 4 CONTEXT_CLARIFY คงเดิมบน contextual route | 50/63 คงเดิม | 8/9 → 9/9 เมื่อเทียบเฉพาะ context-free |
| Response appropriateness | 24/34 คงเดิม | 48/63 → 51/63 | 8/9 → 9/9 เมื่อเทียบเฉพาะ context-free |
| Exact generic fallback | 8/34 คงเดิม | 10/63 → 8/63 | 1/12 → 0/12 |
| คำตอบเดิมซ้ำติดกันสูงสุด | 6 | 3 | 1 |

- TASK-020 ทั้ง 34 Turns คงเดิม TASK-021 แยกผลสารหลักและ Acts เป็น ดีขึ้น 2 (S24, D01) คงเดิม 61 ถดถอย 0 ด้านบริบทดีขึ้น 1 (D02) คงเดิม 17 ถดถอย 0 ด้านความเหมาะสมดีขึ้น 3 (S24, D01, D02) คงเดิม 60 ถดถอย 0 ใน **strategy ตามฉลากเดิม** ดีขึ้น 1 (S24) คงเดิม 61 ถดถอย 1 (D02 ใช้ SOCIAL_ACK หลังได้คำตอบชัด ฉลากเดิมคือ CONTEXT_CLARIFY) D01 ใช้คำถามสถานะเฉพาะเรื่องแทน SOCIAL_ACK ตามฉลาก จึงยังไม่ให้คะแนน strategy ในกรณีนั้น
- TASK-021 ตรวจ ownership เพิ่มบนผล integrated ของทั้งสองรอบ ชื่อ 9/9 คงเดิม (Name Memory เรียกผู้พูด USER) อารมณ์ S16–S23 ได้ 5/8 คงเดิม (S16, S17, S18, S20 และ S23 ที่ควรรักษา ambiguity) เป็นคู่ตรวจเพิ่ม ไม่มีคะแนน ownership integrated ในรายงาน R3 เดิม ไม่พบ unauthorized writes ใน 109 Turns ตรวจค่าชื่อและสามจุดที่ TASK-021 อนุญาตให้เขียนครบ A02/A09/E02
- R5 fresh เดิมดีขึ้น 1 (F11) และคงเดิม 8 ใน 9 กรณีที่เทียบได้ F07/F09 ยังไม่มี antecedent ใน Session ว่าง F08 ถามชี้แจงได้เหมือนปลายทางเดิม แต่เหตุเป็น `MISSING_TARGET` แทน `CONTEXT_EXPIRED` เมื่อใช้ fixture การรัน standalone ซ้ำได้ 8/9 ที่ context-free กับ 3/3 ที่ใช้ synthetic fixtures โดย F11 ยัง unsupported ใน standalone API

## Root causes ตามหลักฐาน

| กรณี | หลักฐานและผลกระทบ |
| --- | --- |
| 020 B02/B04 | FEEL อ่านอารมณ์ได้ B02 มี PASS_EXAM แยก แต่ทั้งสอง frame ไม่มี owner ที่ resolve B04 มี FEEL ที่ละประธาน Planner จึงเลือกคำถามกว้าง ควรแยกการรับฟังออกจากการตั้ง owner |
| 020 B03/B05/B06 | `UNSUPPORTED_FORM` ทั้งช่วง แม้มีพจนานุกรม affect อยู่แล้ว เพราะส่วนเล่าเหตุ/ความสับสน/คำติที่ต่อท้ายไม่เข้า clause grammar การเพิ่ม keyword อย่างเดียวอาจชี้เจ้าของผิด |
| 020 B07–B10 | B07 ไม่มี frame การลองทำขนมและสิ่งที่ลืม B08/B09 จึงไม่มี antecedent และรูปถามแนวทาง/ความเป็นไปได้ก็ยังไม่รองรับ B10 ไม่มี act ปฏิเสธคำแนะนำพร้อมขอระดับง่ายกว่า การตอบวิธีแก้ต้องทราบชนิดและขั้นตอนของขนม |
| 020 B14 | รูป «แล้วล่ะ» ขาดทั้งส่วนเติมเต็มและตัวชี้เรื่องเดิม ปัจจุบัน `UNSUPPORTED_FORM` ช่องว่างอยู่ที่การถามกลับแบบเฉพาะจุด |
| 021 S21/S22 | S21 เลือก FEEL หนึ่งกรอบและมี `UNCOVERED_SEGMENT`/เจ้าของ unresolved S22 ผูกความหงุดหงิดกับการพิมพ์และซ่อมความเข้าใจไม่ได้ ครอบคลุม affect เดี่ยวอยู่แล้วแต่ขาด coordination ของหลาย act |
| 021 S23/S24, R5 F11 | S23 เข้า LOSE แม้ parse น้ำเสียงกำกวม การตอบเดิมเติมเหตุการณ์ซ้ำหรือทึกทักอารมณ์ได้เมื่อ frame ไม่รองรับ R4 สะท้อนเฉพาะ recurrence ที่อ่านได้ S24/F11 จาก no analysis เป็น SHARE ของการประเมินมุกโดยไม่มี affect owner หรือความทรงจำว่าฟังมุก |
| 021 S25/S30/S31 | S25 ขาดการตอบชื่อเชิงเงื่อนไขและยังรักษา write guard S30 ขาดกรอบความตั้งใจและปฏิเสธของ BUY ทั้งคู่ S31 ขาด completion frame สำหรับกริยาทั่วไปที่ละกรรม |
| 021 S28 / Fresh X12 | S28 มี `C08_INTRO_QUESTION` จาก GREETING และ BOT_IDENTITY ผ่าน exact Legacy และไม่เข้า Planner จึงตอบตัวตนอย่างเดียว X12 อยู่นอก C08 ที่พิสูจน์ได้ครบและ Planner ตอบทักอย่างเดียว ควรเสนอ Owner เรื่องสัญญาการตอบหลาย act ผ่านเส้นทาง Conversational Session |
| 021 A06/B03 | A06 ส่งคำขอแก้ชื่อเต็มประโยคตาม Name guard จึงไม่ตรง strategy ของ standalone B03 จับการเปลี่ยนหัวข้อและล้างบริบทได้ แต่กรอบคิดว่าจะส่งงานกลุ่มไม่ครบ คำตอบรับการเปลี่ยนหัวข้ออย่างเดียว |
| 021 C03/C04 | C03 ผูกตัวเลือกจากคำถามที่เผยแพร่จริง แต่ metadata เก็บการเลือก ไม่มี continuation สำหรับคำขอ STORE จึงรับชื่อสิ่งของอย่างเดียว C04 ไม่รองรับการปฏิเสธ referent แบบระบุค่า ต้องมีหลักฐานทางบวกก่อนคงหรือเลือกอีกชิ้น ห้ามอนุมานจากเพียงการตัดตัวเลือก |
| 021 D01–D05 | R3 ไม่มี frame ของขั้นตอนที่เหลือและไม่มี pending จึงทำให้ D02 ถามแบบกว้าง R4 แยกกำหนดส่งออกจากขั้นตอนแนบและผูก `NOT_YET` กับคำถามที่เผยแพร่จริง D03 ยังขาดโครงสร้าง completion ที่ละกรรมร่วมกับความไม่แน่ใจในการส่ง D04 ต้องตีความขอบเงื่อนไขและแจ้งว่าการแก้หลังส่งขึ้นกับระบบนั้น D05 ขาดการประกอบปฏิเสธ แผนจะถามบุคคลอื่น และขอบคุณ |
| R5 F07–F09/F05 | โครงสร้างคำถาม F07–F09 มีแต่ target ขาดตั้งแต่เริ่มเมื่อไม่มี fixture F05 เก็บเจ้าของอารมณ์สองคนได้แต่ถ้อยคำรับเฉพาะอารมณ์ของผู้พูด เป็นข้อจำกัดของ composition และควรให้คนตรวจความเหมาะสม |

R4 แก้จุดที่มีหลักฐานตรงเรื่องและมี minimal contrasts แล้ว ส่วนการต่อคำขอหลังเลือก referent, การครอบคลุมกริยาและกรรมเพิ่ม, การประกอบคำตอบหลาย act และ knowledge เกี่ยวกับระบบส่งงานเป็นข้อเสนอสำหรับรอบต่อไป ความสามารถจัดการไฟล์จริงยังไม่รองรับ

## หลักฐานวิจัยและการถ่ายโอน

ตรวจ PyBot revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` อ่าน bytes ผ่าน HTTPS และยืนยัน digest จาก [manifest](../docs/pybot-conversational-mechanisms.md#ที่มาซอร์สและวิธีตรวจซ้ำ) กับ [R1](../docs/v0.1-context-adapter-research.md) การอ่านเป็น static

- **ADAPT** `bot/memory/pending.py:133–172` hash `2fced6762951942ce7812a58f29acb15642df59c03e74a53a0d61afa73b46ac5` จากข้อความที่ระบุสิ่งขาด สร้างคำถามโดยนัย แล้วส่งให้ understanding และ lookup เมื่อพบ entry จึงใช้ plan โครงการใช้ idea การตรวจสิ่งที่ขาด และเก็บ action/กรรมเป็น typed metadata ของคำถามที่แสดงจริง ใช้ evidence และ receipt แทนการสร้าง context จากข้อความคำตอบย้อนหลัง [ซอร์ส pinned](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/pending.py)
- **KEEP_OWN_DESIGN** `bot/modules/chat.py:692–731` hash `d7c4029f125887f14e38967e69b7e399d50d3967f901e1a85c054b212bbf012b` ใช้ previous turns และ cue เพื่อแยกปฏิกิริยาจากข้อความที่มีหัวเรื่องของตัวเอง ภาษาไทยใน R4 รับข้อความประเมินที่มีสิ่งอ้างชัดโดยไม่ผูกกับสิ่งที่บอตเพิ่งพูด และยังคงความกำกวมถ้าคำอ้างไม่มีหลักฐาน [ซอร์ส pinned](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/chat.py)
- หลัก **Competition** และ **Unity** จากงานภาษาไทยสนับสนุนการตรวจเจ้าของคู่แข่งเมื่อประธานละไว้ หลัก **functional dependence** ช่วยแยกคำตอบสั้นที่พึ่งคำถามจริงออกจาก utterance ที่เปิดเรื่องเอง การเลือก adjacency หนึ่ง Turn และขอบเขต catalog เป็นข้อจำกัดของโครงการตามสัญญาเดิม [Kumwapee และ Chanchaochai](https://digital.car.chula.ac.th/manusya/vol27/iss1/17/) · [Bunt et al.](https://aclanthology.org/2020.lrec-1.69/)

## Verification และ Human Evaluation

- **Core และ Terminal** Regression ไม่เรียก Git 310/310 (0.721s) ด้วย `python3 -B -` และ `unittest` โหลดทุก `tests/test_*.py` ยกเว้น Development Runner Mandatory 18 methods / 161 subtests, 50 conversations / 108 Turns, negative controls 6/6 ชุด R4 เพิ่ม 10 methods / 33 subtests Live PTY `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` 4/4 (0.746s) และ `pip check` ผ่าน Exit 0, Failure/Error/Skip 0 Full Suite inventory 322 methods มี 12 methods รอ Owner รันใน Candidate Worktree และ Checkout จริง
- **State และ publication** ทวน `session.py`, `resolver.py`, `linguistic_analyzer.py`, Terminal และ exporter ตาม data flow จริง stale/duplicate/reset/close/isolation, partial write, flush/finalization, invalidated question และ no automatic retry ผ่านชุดเดิมและชุดใหม่ พบกรณี stream ปิดและ encoding ทำให้หลุดก่อน finalize ใน R3 เพิ่ม reproducer และจัดเป็น unconfirmed ใน R4 หลัง commit ชื่อยังอยู่ Late receipt ถูกปฏิเสธ รอบ regression กลางงานพบ digest คำถามเดิมเปลี่ยนเมื่อเติม null ปรับ serialization ให้คำถามเดิมคง digest และ bind theme ของคำถามใหม่
- **Feedback v1/v2/v3** ใช้ Ajv 8.20.0 ที่มีอยู่ในเครื่อง โหมด Draft 2020-12 และ resolve v2 ใน registry เดียวกัน ตรวจ schema 3 ฉบับ, เอกสารจาก exporter 4 แบบ (v1, v2 mixed, v3 contextual-only, v3 mixed) ผ่าน และเอกสาร v3 ผิดเงื่อนไข 16 แบบถูกปฏิเสธ ใช้ข้อมูลสมมติ Exit 0 กรณี discriminator, required fields, types, oneOf/contains, enum, bounds, uniqueness, extra fields และ consent ผ่านตามคาด Application ตรวจพิกัดกับความยาวข้อความและ allowlist เพิ่มจาก schema ชุด Terminal ตรวจ Preview เท่ากับ JSON, consent/cancel, reset และ Debug/Trace ตามความเป็นส่วนตัว ไม่มี dependency เพิ่ม [Ajv Draft 2020-12](https://ajv.js.org/json-schema.html#draft-2020-12-breaking)
- **Integrity** hash ชุดข้อมูล 6/6 ตรง manifest `d95eba6852d4008dca2d5f696a54b2bab4fa9d43aeea662a064add0051dfe0ec` และเอกสาร R1–R3 กับ independent oracles 6 ไฟล์ hash ตรงค่าเปิดงาน Manual Review TASK-012 Pending 32/32
- **Terminal smoke** รัน default Chat ด้วยอินพุตสมมติ ตรวจ `/debug`, `/trace`, provenance `PUBLISHED_ASSISTANT t1 age=1`, payload v3 ตรง Preview ทุก byte และ Reset ล้างคู่ก่อนหน้า Exit 0
- **การทดลองโดยสมัครใจ** ใช้ Terminal 5–10 นาที เริ่มจากเรื่องที่สนใจ เช่น ชีวิตประจำวัน กิจกรรม งานอดิเรก หรือเหตุการณ์สมมติ ลองตอบสั้น เปลี่ยนเรื่อง และย้อนอ้างสิ่งที่เพิ่งเล่า ให้คะแนนความเข้าใจ ความต่อเนื่อง ความเป็นธรรมชาติ และความเหมาะสมอย่างละ 1–5 พร้อมจดว่าตั้งใจสื่ออะไรและจุดไหนควรถามกลับ ใช้ `/report` เฉพาะคู่ที่สมัครใจแชร์ ตรวจ Preview และงดข้อมูลระบุตัวบุคคลหรือข้อมูลลับ ใช้ `/reset` ระหว่าง Session หากต้องการ ตัวเลขข้างต้นเป็น Agent review ส่วน Human Evaluation ยังรอผล

## ไฟล์สะสมของ TASK-022

- Root · [README.md](../README.md), [DESIGN.md](../DESIGN.md), [run_chat.py](../run_chat.py), [terminal_feedback.py](../terminal_feedback.py)
- Runtime · [thai_ai/conversation.py](../thai_ai/conversation.py), [thai_ai/_conversation_context.py](../thai_ai/_conversation_context.py), [thai_ai/_conversation_language.py](../thai_ai/_conversation_language.py), [thai_ai/linguistic_analyzer.py](../thai_ai/linguistic_analyzer.py), [thai_ai/resolver.py](../thai_ai/resolver.py), [thai_ai/session.py](../thai_ai/session.py)
- สัญญาและงานวิจัย · [docs/v0.1-context-adapter-research.md](../docs/v0.1-context-adapter-research.md), [docs/v0.1-context-adapter-r2-contract.md](../docs/v0.1-context-adapter-r2-contract.md), [docs/v0.1-context-adapter-test-spec.md](../docs/v0.1-context-adapter-test-spec.md), [docs/feedback-schema-v3.json](../docs/feedback-schema-v3.json)
- รายงาน · [reports/contextual-conversation-r3.md](contextual-conversation-r3.md), reports/contextual-conversation-r4.md
- Tests · [tests/conversation_contract_oracle.py](../tests/conversation_contract_oracle.py), [tests/test_contextual_conversation.py](../tests/test_contextual_conversation.py), [tests/test_conversation_publication.py](../tests/test_conversation_publication.py), [tests/test_conversation_quality.py](../tests/test_conversation_quality.py), [tests/test_run_chat.py](../tests/test_run_chat.py), [tests/test_terminal_session_integration.py](../tests/test_terminal_session_integration.py)
