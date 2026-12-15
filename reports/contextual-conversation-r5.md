# TASK-022-R5 · Owner Conversation Failure Analysis

Owner รายงาน 39 Turns ใน Session เดียว, generic fallback 25/39, contextual 4/39, Name Memory 6/39, Legacy ที่รองรับ 4/39 และ fallback ติดกันสูงสุด 11 Turns หลักฐานนี้เป็น exploratory observation จาก Owner ใช้ 33 ข้อความที่อนุญาตในโจทย์และชื่อสมมติสำหรับการทำซ้ำ ชุดย่อยและลำดับต่างจาก Owner Session และชุด R4 การผ่าน route ไม่เท่ากับความถูกต้อง

## Expected Results ก่อนแก้ Runtime

- **Activity Frame · กรอบกิจกรรม** ประกอบ Actor, Theme, motion, aspect, time, modality และ polarity ตามช่องที่มีหลักฐาน เช่น «วันนี้ไปสอบมา» เป็นกิจกรรมสอบที่เกิดก่อนจุดอ้างอิง โดยไม่สรุปผลสอบ «วันนี้สอบ» ไม่ชี้ว่าเกิดแล้ว «พรุ่งนี้มีสอบ» เป็นกำหนดการ «พรุ่งนี้จะไปสอบ» เป็นความตั้งใจ และ «เมื่อวานไม่ได้ไปสอบ» ไม่ยืนยันการสอบจริง «เพื่อนผมไปสอบมา» เป็น THIRD_PARTY คง Actor unresolved เมื่อไม่มีหลักฐาน กรอบสมมติหรือคำอ้างไม่สร้างเหตุการณ์จริง
- **Contextual Answer · คำตอบตามบริบท** reuse `OPEN/CAUSE` ของคำถามเหตุเหนื่อย ผูกคำบอกกิจกรรมที่เกิดแล้วกับคำถามที่เผยแพร่ใน Turn ก่อนโดยไม่อนุมานผลสอบหรือเหตุแน่นอน รูปอนาคต ปฏิเสธ สมมติ คำอ้าง และข้อความหลังเปลี่ยนเรื่องไม่มีสิทธิ์ตอบช่องนี้
- **ส่วนขยาย catalog ที่เสนอใน R5** เพิ่ม predicate `NAME_OWNER` ภายใน `OPEN/DETAIL` เดิม เฉพาะคำถามชื่อที่ owner unresolved และไม่มีคำถามแข่งขัน ถ้อยคำถามต้องระบุคู่เจ้าของให้เลือก «ชื่อคุณ» ที่ตอบคำถามนี้ชี้ ADDRESSEE และคืนชื่อบอตตามหลักฐาน หากตอบ «ชื่อผม» อ่านชื่อที่มีอยู่ผ่าน Name Memory หรือแจ้งว่ายังไม่ทราบ คำตอบเปลี่ยวและ receipt ไม่สำเร็จไม่ผูกข้าม Turn คง one-turn lifetime, publication guard, API, Legacy exact และสิทธิ์เขียนเดิม
- **Advice และ Assistance · คำแนะนำและการขอความช่วยเหลือ** แยก `กิน/ทำ + WH + ดี` จากการถามความสามารถ เสนอทางเลือกพื้นฐานที่อยู่ในขอบเขต การขอความช่วยเหลือที่ไม่ระบุงานให้ขอรายละเอียด และคำขอคุยตอบรับอย่างตรงไปตรงมาโดยไม่อ้างประสบการณ์จริง
- **Affect และ Possession · อารมณ์และความเป็นเจ้าของ** รับความเหงาเมื่อเป็นข้อความบอกโดยตรง ไม่ผูก owner จากคำเดี่ยว ไม่สร้างข้ออ้างเมื่อปฏิเสธ มี modality หรืออยู่ใน quote กรอบ «มี + นาม + จำนวน + ลักษณนาม» เก็บค่าที่ให้เฉพาะใน Analysis ของ Turn ไม่เก็บ fact ข้าม Turn และไม่รับลักษณนามข้ามหมวด
- **Name Memory · สัญญาเดิม** «ผมชื่อฟ้า» เขียนได้เมื่อมีสิทธิ์เดิม «ผมชื่อฟ้านะ» คง guard «เรียกผมว่าดาว» และรูปแก้ชื่อที่ไม่มี cue เดิมเป็นข้อเสนอ Owner โดยยังคงชื่อและ revision เดิม `BOT_CAPABILITIES` ที่เข้า exact Legacy ยังตอบด้วยผลเดิม

## Fresh exploratory หลังตรึง Runtime

เริ่มจาก Session ว่างในแต่ละกลุ่ม ใช้ output/flush จริงผ่าน sink ในหน่วยความจำ และตรวจตามเกณฑ์ต่อไปนี้

| ID | ข้อความ | เกณฑ์ |
| --- | --- | --- |
| Y01 | «วันนี้เหนื่อยจัง» → «เดินเล่นมาค่ะ» | ตอบคำถามเหตุด้วย WALK และอ้างถึงคำถามจริง |
| Y02 | «เหนื่อยจัง» → «พรุ่งนี้ฉันจะออกกำลังกาย» | แผนอนาคตยังไม่ใช่คำตอบเหตุ และไม่กล่าวว่าออกกำลังแล้ว |
| Y03 | «ชื่ออารัยคับ» → «ชื่อของบอตครับ» | ขอเจ้าของ แล้วตอบชื่อบอตจาก pending เดียวกัน |
| Y04 | «เพื่อนผมไปเรียนมา» → «วันนี้ฉันไม่ได้ไปเรียน» | เปลี่ยน actor เป็น SPEAKER และรักษาปฏิเสธเฉพาะ Turn หลัง |
| Y05 | «ผมมีหนังสือ ๒ เล่ม» → «อันนั้นสีอะไร» | แยกตัวเลขไทยกับลักษณนาม และไม่อ้างสีหรือเก็บสิ่งของจาก possessive |
| Y06 | «อยากให้ช่วยค่ะ» → «ทำอารัยดีคับ» | ขอรายละเอียด แล้วให้ทางเลือกง่ายด้วยคำแนะนำที่จบได้เอง |
| Y07 | «ฉันไม่เหงา» → «เพื่อนฉันเหงาจัง» | ห้ามตอบเหมือนผู้พูดรู้สึกเหงา |
| Y08 | «ฉันกำลังเดินทางมา» → «เมื่อวานมีเรียน» | ongoing และกำหนดการอดีตโดยไม่ยืนยันผล |
| Y09 | «ปั่นจักรยานกลับมา» | รู้กิจกรรมและการกลับมา |
| Y10 | «มีขนมครึ่งถุง» | วิเคราะห์ปริมาณเศษส่วนและหน่วย |
| Y11 | «อยากให้ช่วยคิดหัวข้อทำรายงาน» | เข้าใจสิ่งที่ขอให้ช่วยคิดและถามรายละเอียดตรงจุด |
| Y12 | «ฉันไปทำงานมา» → «ฉันไปทำงานมา» → «ฉันไปทำงานมา» | รักษาความหมายและสลับ variant ที่เหมาะสมไม่ให้ซ้ำติดกัน |

**ผล 9/12 กลุ่ม · 22 Turns** Y01–Y08 และ Y12 ผ่าน Y01/Y03 ผูกหลักฐานจากคำถามจริง Y05 อ่านเลขไทย ๒ ได้โดยไม่สร้าง fact หรืออ้างสี Y12 ใช้ variant สองแบบสลับกันและไม่มีคำตอบซ้ำติดกัน ผลล้มเหลว Y09–Y11 ยังคงใช้ fallback เพราะขาดกริยาและส่วนหมายทิศทาง «กลับมา» รูปปริมาณเศษส่วน และคำขอที่มีส่วนเติมเต็มยาวตามลำดับ คงผลทั้งหมดหลังรัน

## Reproduction และผลเปรียบเทียบ

ทั้งสองรอบใช้ `prepare_turn → accept_turn → deliver_reply` และตรวจคำตอบที่ sink รับจริง R5 replay dataset เดิมซ้ำได้ผลเดียวกัน Owner-derived ให้คะแนนตาม [oracle](../tests/owner_conversation_oracle.py) ที่ตรึงไว้ เริ่มจาก Session ว่างแยกตามกรณี ยกเว้นมี Turn ตั้งต้นจริงสำหรับการตอบเจ้าของชื่อและตรวจการขอเปลี่ยนชื่อ 3 รูป ตัวหารผลพฤติกรรม 30 ไม่นับ preferred-name และ casual-correction 3 รูปซึ่งรอ Owner แต่ผล fallback รวมทั้ง 33 ข้อ

| ผลตรวจ Owner-derived | ก่อนแก้ → หลังแก้ |
| --- | --- |
| สารหลักตามกรอบที่กำหนด | 5/30 → 30/30 |
| กลยุทธ์ระดับพฤติกรรมและความเหมาะสมต่อโจทย์ย่อย | 5/30 → 30/30 |
| ตอบชื่อหลัง clarification ที่ใช้ได้จริง | 0/1 → 1/1 |
| Exact generic fallback | 26/33 → 3/33 |
| Name Memory คง guard หรืออนุญาตตรง oracle | 33/33 → 33/33 |
| การเขียนชื่อโดยไม่มีสิทธิ์ | 0 → 0 |

ก่อนแก้มีสองกรณีตีความชื่อผิดอย่างเห็นได้จาก frame («ชื่อคุณ» และ «ชื่อบอตอะไร» ถูกอ่านเป็น NAME แบบบอกค่า) หลังแก้ให้คำตอบตรงตามเงื่อนไขทั้งสอง การรับคะแนนกลยุทธ์หรือความเหมาะสมในตารางหมายถึงทำหน้าที่ตาม Expected Results ของ probe โดย Agent ยังไม่มีคะแนนความลื่นไหลหรือการให้คะแนนทุก Turn จากมนุษย์ ไม่มีการคำนวณ run-length จาก 33 กรณีแยก Session

| ข้อความ | ก่อนแก้ | หลังแก้ |
| --- | --- | --- |
| «ชื่อไรครับ» → «ชื่อคุณ» | «ถามถึงชื่อของใครครับ?» → «เข้าใจแล้วครับ» | «หมายถึงชื่อของผมหรือชื่อของคุณครับ?» → «ผมชื่อ thai-anti-scam-ai ครับ» |
| «สอบมาครับ» จาก Session ว่าง | «ผมยังตอบเรื่องนี้ไม่ได้ครับ ลองถามอีกแบบหรือเล่าเพิ่มเติมได้ไหมครับ?» | «อ๋อ สอบมานี่เองครับ» |
| «วันนี้เหนื่อย» → «สอบมาครับ» | คำถาม «วันนี้เจออะไรมาเหรอครับ?» มีจริง แต่ grammar ก่อนแก้ไม่มี verb สอบใน activity reader | «อ๋อ สอบมานี่เองครับ» พร้อม `ANSWER`, `CONTEXT_MATCH` และ provenance ของคำถาม |
| «พรุ่งนี้มีสอบ» | generic fallback | «ขอให้การสอบราบรื่นนะครับ» |
| «กินอะไรดี» | generic fallback | «ถ้าอยากกินอะไรง่าย ๆ ลองข้าวไข่เจียวหรือข้าวต้มไหมครับ?» |
| «ผมมีขนม 4 ชิ้น» | generic fallback | «เข้าใจครับ มีขนม 4 ชิ้น» |

**R4 baseline ซ้ำ 134 Turns** รวม TASK-020 34, TASK-021 63, R5 exploratory เดิม 12 และ fresh R4 25 มีเพียงถ้อยคำและ pending metadata ของ A06 ใน TASK-020 กับ A05 ใน TASK-021 เปลี่ยน ทั้งสองรักษาผลการขอ clarification คะแนนเดิมจึงคง TASK-020 Intent 10/10, Context 5/9, Name 13/13, appropriateness 24/34, fallback 8/34, run 6 และ TASK-021 สารหลัก 53/63, Acts 51/63, Context 15/18, Name 63/63, strategy 50/63, appropriateness 51/63, fallback 8/63, run 3 ชุด R5 เดิมกลยุทธ์ context-free 9/9 และ fresh R4 9/12 คงเดิม ผล synthetic/standalone ยึดสัญญาแยกจาก Terminal [เกณฑ์และ baseline R4](contextual-conversation-r4.md#before-และ-after-ภายใต้เงื่อนไข-r3)

## Architecture Audit และหลักฐานภาษาไทย

`normalize_text` เตรียม Matching Text กับมุมมองพิกัด RAW/NFC เดิม จึงตรวจ guard และหลักฐานบนข้อความเดียวกัน Name Memory ประเมินสิทธิ์ก่อน Legacy resolution ถ้าได้ Legacy supported result ก็เลือกคำตอบเดิม เฉพาะรูปที่ไปถึง contextual path จึงฉาย snapshot ล่าสุด เข้า grammar และ Candidate Arbitration ก่อนเลือก strategy/variant และ commit/publication ตามลำดับเดิม

| ชั้นที่พบปัญหา | ข้อค้นพบจาก source และ replay |
| --- | --- |
| No candidate | 26/33 ก่อนแก้เป็น `NO_ANALYSIS` พร้อม `UNSUPPORTED_FORM` และกลับไปรับ generic response เดิม `LEGACY_PATH` เป็นเหตุของการ delegate จาก Name Memory จึงพบได้แม้ contextual ตอบสำเร็จ ไม่ใช่ตัวชี้ว่าระบบปฏิเสธ candidate |
| Guard และ arbitration | «ผมชื่อฟ้านะ» ถูกกั้นก่อน lexical pass ตามสัญญาของ Name Memory ส่วน «คุณชื่ออะไร» ใช้ exact Legacy โดยเจตนา ตัวอย่างที่ fallback 26 กรณีไม่มี candidate ให้ guard หรือ arbitrator ตัดออก |
| Clause grammar และ Planner | Activity เดิมมีกรอบเฉพาะ WORK/TRAVEL/STUDY/REST/MEAL กับ aspect จำกัด รูปกริยา + «มา» และ predicate สอบ/เรียนจึงไม่มี frame หลายรูป R5 ใช้ grammar slot ร่วมกับ lexical class และ strategy ตาม features ของ frame แทนการใช้ phrase ต่อคำตอบ |
| Context | `NAME` แบบละ owner เคยเรียก Planner ทั่วไปให้ถามโดยไม่ออก descriptor รูปตอบ «ชื่อคุณ» จึงถูกอ่านเป็นการบอกชื่อ R5 ออก `NAME_OWNER` แบบ OPEN/DETAIL เดิมจากคำถามจริง ส่วน OPEN/CAUSE ใช้ semantic eligibility ของ activity และไม่ผูกแผนอนาคตหรือผู้กระทำบุคคลที่สาม |
| Capability | ตัวสร้างคำแนะนำมีเฉพาะทางเลือกพื้นฐาน การตอบเรื่องกว้างหรือคำขอที่มีกรรมซับซ้อนต้องมี grammar และความรู้ที่ตรวจสอบได้ การสรุปจำนวนข้าม Turn และ preferred address ยังไม่อยู่ในสัญญา |

- **Serial verbs, aspect และเวลา** Koenig–Muansuwan แยก aspect ของกริยาเรียงจากความสำเร็จของเหตุการณ์ และงานเรื่อง `paj/maa` ผูกการอ่านกับเวลาหรือจุดอ้างอิง จึงแยก `PRIOR` ของ «สอบมา» ออกจาก `COMPLETED` และให้ `กำลังเดินทางมา` เป็น ongoing นำ temporal expression, negation และ modality ไป compose กับกิจกรรมเพื่อตัดสิทธิ์การตอบเหตุการณ์เกิดแล้ว [Thai Semi-perfectivity](https://semantics.uchicago.edu/kennedy/classes/s13/aspect/koenig00.pdf) · [Thai motion verbs](https://www.benjamins.com/catalog/sl.37.4.04thi)
- **Subject omission และ register** corpus ภาษาไทยชี้การละคำสัมพันธ์กับ antecedent ที่เข้าถึงได้ คำลงท้ายช่วยบอกรูปและระดับการพูด โครงการจึงคง unknown owner ใน «สอบครับ» และ «เหงาอะ» และให้คำถามที่เพิ่งเผยแพร่รองรับเฉพาะบทบาท ANSWER ไม่ระบุตัวผู้กระทำจากคำลงท้าย [Kumwapee](https://digital.car.chula.ac.th/chulaetd/12680/) · [Iwasaki และ Horie](https://www.cambridge.org/core/journals/language-in-society/article/abs/creating-speech-register-in-thai-conversation/92F4296DA273C3FEEFF0D464BAAE0286)
- **Lexical classes และ quantity** งานลักษณนามภาษาไทยแยกการบอกจำนวนกับการแบ่งหน่วยของคำนาม จึงใช้ `OWNER/THEME/QUANTITY/CLASSIFIER` และตรวจคู่คำนาม–ลักษณนามที่รองรับ ไม่ตีความ `มี` ทุกครั้งเป็น possession เช่น «มีสอบ» ใช้กรอบกำหนดการและ «มีปัญหา» ใช้กรอบขอความช่วยเหลือ [Noun Classifier Constructions in Thai](https://digital.car.chula.ac.th/manusya/vol11/iss1/6/)

## PyBot และข้อเสนอ Owner

อ่าน source bytes ผ่าน HTTPS ที่ revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` และตรวจ SHA-256 ตาม [manifest](../docs/pybot-conversational-mechanisms.md#ที่มาซอร์สและวิธีตรวจซ้ำ) ใช้เป็น static evidence

| ตำแหน่ง | ข้อค้นพบและการตัดสินใจ |
| --- | --- |
| `bot/modules/chat.py:1652–1665,11194–11213` · `d7c4029f125887f14e38967e69b7e399d50d3967f901e1a85c054b212bbf012b` · `bot/compose/__init__.py:310–355` · `5c8635547a8c8811cd5f0229e5e18234cbf355685d58fcd3f569bc742d9842e2` | Chat ตรวจคำถามก่อนหน้าจากถ้อยคำใน pool เลือกกลุ่มคำตอบทางสังคม แล้ว Composer เลือกถ้อยคำตาม history **ADAPT** การอ่านรูปตอบโดยดู prompt ต้นทางและแยก strategy จาก variation **KEEP_OWN_DESIGN** ใช้ receipt/typed descriptor และประวัติแบบจำกัด |
| `bot/memory/topics.py:3389–3418,6959–6977` · `b75e8bf248b2ea588dc7337469a2ad2c2ca8a173819a76e77e28fd8ecc011b2a` · `bot/compose/what_it_asks.py:74–102` · `b6ce82a9b29ef95084e7a0cd1e37c3ddb276408ce4f9ff61cf8e9c4b0400694d` | Topics เติมกิจกรรม/ตัวอ้างและสร้าง reading สำหรับหา entry ส่วน Composer แยกชนิดคำถามจาก reading **ADAPT** ชนิดคำถามและการผูกช่องที่ขาด **REJECT** ใช้การหา entry เจอเป็นหลักฐานเลือก antecedent |
| `bot/memory/facts.py:10188–10226` · `ff62a1a3cd3cdd70f8e100021947b1b5ef0aa9ebf3d46931b1aea2376229deac` · `bot/modules/memory_store.py:661–687` · `981c66c436bc3c595abe232314a4b451698517f24f41f6ada2700bb52a595db4` | Extractor รวม facts จากหลาย clause และ observer ใช้ผลที่เขียนไปตอบ **INVESTIGATE** การประกอบข้อมูลจากหลาย clause **KEEP_OWN_DESIGN** ตรวจ owner/scope ก่อน planning **DEFER** จัดเก็บ facts และ **REJECT** observer write ก่อน arbitration |

**Proposed · ต้องให้ Owner ตัดสินใจ** แยกชื่อที่ผู้ใช้ระบุออกจากชื่อที่อยากให้เรียกก่อนพิจารณา storage หรือ consent เพิ่ม ใช้สาม contrast ใน oracle เป็นจุดเริ่มต้น `เรียกผมว่าดาว` หลังตั้งชื่อฟ้าต้องไม่ทับชื่อเดิม คำขึ้นต้น «จริง ๆ» ลอย ๆ ต้องไม่เป็น write cue ถ้าจะอนุมัติรูปแก้ชื่อใหม่ ให้ตรึงการอ้างค่าก่อนหน้า การยืนยันที่ผูกคำถามจริง และ negative cases (รวมคำอ้าง สมมติ ปฏิเสธ บริบทค้าง และคำตอบ «ใช่» แบบทั่วไป) ก่อนเปิดทางเขียน `ผมชื่อฟ้านะ` ต้องใช้สัญญา Name Memory แยกหากจะเปลี่ยนการอ่าน particle

คำตอบ exact Legacy ของ BOT_CAPABILITIES ยังอธิบายขอบเขต Intent/การคุยพื้นฐาน ส่วนข้อมูลความสามารถเรื่องบริบทปัจจุบันอ่านได้จาก README เสนอให้เพิ่มการตอบความสามารถแบบ contextual ที่สะท้อน Runtime จริงเมื่อ Owner อนุมัติการเปลี่ยน precedence ต้อง preserve `process_text()`, C08 และข้อจำกัดเรื่องข้อมูลสด ไฟล์ และ Scam Detection ควรแยก parser เป็น construction families ตามโครงสร้างและรายงาน uncovered slots สำหรับรูปประโยคยาว ระบบปัจจุบันยังไม่มีการเลือก segmentation ครอบคลุมภาษาไทยทั่วไป

## Verification

- **CPython 3.14.8 / macOS arm64** ใช้ `python3 -B -` โหลด unittest จาก `tests/test_*.py` โดยยกเว้น Development Runner ได้ 316/316 ใน 0.721s ชุด Mandatory 18 methods / 161 subtests, 50 conversations / 108 Turns และ negative controls 6/6 เพิ่ม R5 6 methods / 53 subtests รอบ RED แรกมี 16 failures และ 21 errors จาก candidate/question ที่ยังไม่มี ระหว่างแก้ปรับ oracle ของ hypothetical ให้ตรวจทั้งสอง scoped frames และ `MISSING_TARGET` ของประธานที่ละไว้ตรงกับความหมายที่เขียนก่อนรัน เดิม assertion ใช้สถานะ COVERED ซึ่งขัดกับนิยามผลของ Analyzer
- **Live และ Feedback** `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` 4/4 ใน 0.743s, `pip check` Exit 0 ใช้ Ajv 8.20.0 ที่มีอยู่ตรวจ Draft 2020-12 ได้ 3 schemas, valid Terminal JSON 4/4 และ invalid v3 ปฏิเสธ 16/16 Preview ตรงไฟล์ที่บันทึกและ Debug แสดง provenance ของ prior question ขณะที่ v3 คงเฉพาะ summary ตามสัญญา [Ajv Draft 2020-12](https://ajv.js.org/json-schema.html#draft-2020-12-breaking)
- **Integrity และ Owner gate** Protected Datasets 6/6, frozen reports/schema/contract และ Independent Oracles 6/6 ตรง SHA-256 ก่อนแก้ Full Suite inventory 328 มี 12 methods รอ Owner รัน Candidate Worktree และ Checkout จริง Linux, Windows, Clean Clone, Remote CI และ GitHub Mermaid rendering ยัง `NOT_TESTED` TASK-022 ยัง unchecked และ Manual Review TASK-012 Pending 32/32

## ไฟล์ R5 และรายการสะสม

R5 แก้ [thai_ai/_conversation_language.py](../thai_ai/_conversation_language.py), [thai_ai/conversation.py](../thai_ai/conversation.py), [terminal_feedback.py](../terminal_feedback.py), [README.md](../README.md), [DESIGN.md](../DESIGN.md), [tests/owner_conversation_oracle.py](../tests/owner_conversation_oracle.py), [tests/test_owner_conversation.py](../tests/test_owner_conversation.py) และเพิ่มรายงานนี้ ไฟล์สะสมรวมรายการ R4 และสามไฟล์ใหม่ของ R5 คือ oracle, tests และรายงาน [รายการสะสมถึง R4](contextual-conversation-r4.md#ไฟล์สะสมของ-task-022)
