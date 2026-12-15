# TASK-022 · Multi-topic Discourse and Reference Contract

**Implemented and integrated · TASK-022 OPEN · Experimental Thai Pilot Track B**

อ้างอิง [Semantic Session Memory](task-022-integrated-contextual-conversation-contract.md#9-implemented-session-behavior) และ [Public oracle](../tests/test_task_022_multi_topic.py). Transfer รอบนี้เริ่มที่ `experimental_context._next_session` ซึ่งทิ้ง Focus เมื่อเข้าเรื่องอื่น, `_memory_decision` ซึ่งผูก pointer กับ predicate เดียว และ `memory_language._semantic_reading` ซึ่งอ่าน project goal แยกจาก turn ต่อเนื่อง. ชื่อโครงการที่ตรวจแล้วใน Store ใช้ตรวจ membership ได้ แต่ Store ไม่มีหลักฐานลำดับการเปิดเรื่องหรือคำสั่งที่อนุญาตให้เลือกเรื่องที่พักไว้.

## Discourse Context

| ส่วน | Contract |
| --- | --- |
| Current Turn Context | คง TextView และ RAW/NFC spans ของ Analysis. Construction แบบจำกัดออก operation, ชนิด slot, ชื่อหรือตัวอ้าง, polarity และ modality โดยผูกกับ Turn และ Snapshot เดิม. Analysis ที่หมดงบไม่ให้สิทธิ์ route นี้ |
| Discourse Context | ขยาย Focus เดิมให้ใช้ identity ของโครงการข้าม slot ได้เมื่อ anchor ยังเป็น active revision. ลำดับโครงการถือเฉพาะ identity, label และ Source ของการเปิดเรื่องที่ส่งสำเร็จ. ตรวจ membership กับ Store ก่อนใช้. ข้อความเปลี่ยนเรื่องหรือที่ตีความไม่พอพัก Focus. การบันทึกแบบ explicit remember ลงทะเบียนโครงการได้โดยไม่เปิดเรื่องที่กำลังคุยเอง |
| Session Semantic Memory | Reducer เดิมบันทึก explicit project introduction และข้อความต่อเนื่องจาก construction ที่มี licensed subject. รายการจากบทสนทนาใช้ `DISCOURSE` และแสดงเป็นข้อมูลที่ผู้พูดบอก. Intent, opinion, plan, reported event และ assertion มี slot/modality แยก. การกล่าวความต้องการไม่ยืนยันว่าเหตุการณ์เกิดแล้ว. ค่าที่ขัดกันใช้ conflict; ต้องใช้ correction เพื่อ supersede. ไม่มีการเขียนจาก reply |
| Memory Retrieval | Resolver ผูกชื่อ, Focus หรือลำดับที่ตรวจได้ก่อนเลือกค่าจาก Store. Summary ประกอบสูงสุด 8 รายการใน project ID เดียว. Historical query อ่าน immediate predecessor ที่มี lineage ตรงกับ active revision และยังมี evidence |
| Dialogue State | Planner แยกคลาดตัวอ้าง, ตัวอ้างแข่งกัน, ขาดข้อมูล, ข้อมูลปัจจุบัน และข้อมูลก่อนแก้. ใช้ accepted ticket และ published clarification เดิม. Reply ที่เขียนไม่ครบไม่ก่อ topic, pending หรือ fact |

## Reference Resolution

1. Explicit project name ใช้ exact normalized label. รูปเว้นวรรคของ label ใช้ช่องว่างเดี่ยวและรูปศัพท์ `โครงการ`, `โปรเจกต์`, `โปรเจ็กต์`, `โปรเจค` อยู่ใน lexical class เดียวกัน. ชื่อที่สะกดผิดนอกกลุ่มนี้ไม่ถูกแก้เพื่อเขียน Memory.
2. Direct pronoun และ zero subject ใน grammar ที่รองรับใช้ Focus ที่ยังมี exact active revision และเข้ากับ project slot. Bare pointer อย่าง «แล้วอันนี้ล่ะ» ยังไม่มี slot ให้ตอบ จึงถามเฉพาะส่วนที่ขาด. ไม่มีสิทธิ์ผูกกับนามคนละชนิดจากความใหม่ของ Turn.
3. Explicit return «กลับมาเรื่องเดิม» อาจใช้ active project หรือ topic ที่พักไว้เมื่อ membership เหลือทางเดียว. ถ้ามีหลายเรื่อง ให้ถามโดยใช้ชื่อที่มีหลักฐาน และรับชื่อที่ผู้ใช้ระบุใน Turn ถัดไปเฉพาะเมื่อคำถามเผยแพร่สำเร็จ. Direct pronoun หลัง topic shift ใช้กฎข้อ 2.
4. Ordinal ใช้ลำดับ semantic introductions ที่เผยแพร่แล้ว และต้องมีอย่างน้อยสอง project IDs. การเปิดซ้ำหรือแก้ข้อมูลไม่เรียงลำดับใหม่. การหายของข้อมูล predecessor ยกเลิกคำตอบเชิงประวัติของ revision นั้น.
5. ชื่อ, published turn ของ binder และ Source Turn ของแต่ละ fact เป็นหลักฐานคนละส่วน. Writes ผ่าน admission และ receipt เดิม. New session, Reset และ Close ล้างตัวอ้างและลำดับ. Topic index ใช้เพดานเดียวกับ active records.
6. การถาม slot ที่ยังไม่มีข้อมูลคงหัวข้อได้เมื่อชื่อหรือตัวอ้างผูกกับ project ที่ยืนยันแล้ว. คำตอบชี้แจงแบบสั้นต้องตรงกับชื่อโครงการจริงใน Store. ข้อความอื่นกลับเข้าเส้นทางวิเคราะห์ปกติและพัก Focus ตามบริบทใหม่.

## Controlled and metamorphic oracle

ตรึง Project Continuity, Multi-topic, Cross-turn Reference, Topic Switching and Return และ Correction and Context Update ก่อนแก้ Runtime. คู่เทียบใช้การสลับลำดับ slots, ผู้พูด explicit/ละประธาน, lexical variant, layout, foreign actor, unknown spelling, cross-topic fragment, conflicting value, failed sink, duplicate public ID, capacity และ supersession. ใช้ Public Session ก่อนและหลัง พร้อม actual replies. แนวทางอ้างอิงจาก [PyBot reference resolver](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py#L391), [Grosz และ Sidner](https://aclanthology.org/J86-3001/) และ [Thai anaphoric expressions corpus study](https://www.sciencedirect.com/org/science/article/pii/S0859992024000010).
