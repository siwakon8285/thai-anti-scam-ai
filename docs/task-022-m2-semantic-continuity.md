# TASK-022 · Semantic Sufficiency and Clarification Resolution

**OPEN · Experimental Pilot Track B**

## Transfer evidence ก่อนแก้ Runtime

Milestone 1 ยืนยันว่า exact resource boundary เดินถึง Grammar ได้ แต่ boundary ไม่อนุญาต Semantic Frame เอง. Public baseline ใหม่แยก `ผมอยากพักผ่อน` ที่ได้ partial REST, scope DESIRED, tail «ผ่อน» ออกจาก `น่ารักมาก` ที่ยังไม่มี Frame. `planner._plan_unresolved_fragment` ยังถามตาม unknown span. `experimental_context.step` เก็บ pending เฉพาะที่มี route เดิม. `grammar._nominal` ประกอบ counted «ลูกหมา … 1 ตัว» ผ่าน Graph ได้ แต่ uncounted กับ prior ยังขาดทางครบ. [Milestone 1](../reports/TASK_022_M1_LEXICAL_EVIDENCE.md) · [Public oracle](../tests/test_task_022_m2_continuity.py)

## Semantic Sufficiency Contract

Track B ทดลอง reviewed lexical overlay เฉพาะเมื่อผลอ่านเดิมเป็น UNSUPPORTED หรือ PARTIAL และมี exact form บน TextView. Retry ผูก source turn/snapshot ของตัวเองและต้องได้ complete selected candidate ที่ใช้ reviewed sense จริง. เมื่อเดิมมี partial Frame ต้องรักษา Actor, Predicate, Theme, Polarity, Negation, Modality, Scope, เวลา และ Act หลัก. Boundary-only/competing/abstained reading ไม่อนุญาต acknowledgment. ไม่ใช้ข้อมูลจาก TextView คนละ Analysis ผูกเป็น Candidate เดียว.

- Unknown ที่อาจเป็น Actor หรือ Theme, polarity/modality cue, หรือ operator ที่ไม่มีหลักฐานให้คง clarification/fallback.
- Unknown ที่เป็นส่วนของคำหรือวลีอนุญาตให้หาทางครบจาก reviewed lexical boundary. ทดสอบข้าม REST statements, polarity และคำถามในกรอบเดียว. Unknown ภายนอกขอบที่พิสูจน์แล้วไม่ถูกยกเว้นด้วยตำแหน่งท้ายประโยคเพียงอย่างเดียว.
- หาก admitted Frame ครบ ให้ Planner เลือก acknowledgment จาก modality จริง. Chapter นี้ยังจำกัด partial acknowledgment ที่มีอยู่ผ่าน publication grant เดิม.
- ชื่อผู้ใช้คง authorization เดิม. รูปติด «นะ» ที่กำกวมไม่ตัดตัวสะกดชื่อ. ต้องตรวจ NameFact และ recall หลังข้อความแนะนำตัวที่ผ่าน guard.
- ขอบคำ, lexical sense, Graph/role witness, frame grant และการรับส่งข้อความเป็นหลักฐานคนละชั้น. Semantic Store และ scope ที่อนุญาตเขียนคงเดิม.

## Clarification Resolution Contract

Candidate set ต้องมาจาก selected admitted owners ของคำถามเดิม. Track B เก็บ typed alternatives และ source Turn โดยอาศัย published question lifecycle เดิม. การแก้ ambiguity รองรับ discourse action contrasts CLOSE/MEET และ STOP_TOPIC/CLOSE. Answer ต้องเป็น exact admitted discourse act หรือ reviewed lexical choice ที่ยืนยัน option เดียว. ปฏิเสธ ambiguous/mismatching replies, source จาก Session/generation อื่น, failed sink และ question ที่หมดอายุ. ใช้ option เดิมวางแผนตอบและรายงานที่มาของคำถาม. ไม่มีการสร้างนัดหมายหรือตีความใหม่จากสตริงคำตอบ.

Published direct positive acquisition ของผู้พูดที่มี exact frame grant สามารถเป็นตัวอ้างสำหรับคำบรรยายที่ละหัวนามใน Turn ถัดไป. ใช้ object/quantity จาก frame เดิมตามขอบที่จำเป็น. Description คง attribution ต่อผู้พูด. Context ล้างเมื่อมี Turn ใหม่ที่ยืนยันหัวข้ออื่น, failed delivery หรือ reset. ห้ามนำไปใช้เขียน Semantic Store อัตโนมัติ.

Adapter เก็บ Analysis เดิมได้สูงสุดหนึ่ง Turn ใน RAM ผูกกับ Conversation snapshot ที่เผยแพร่สำเร็จ. ใช้ได้เฉพาะ Turn ถัดไปที่หมายเลข attempt ต่อกันใน Session และ generation เดิม. คำตอบที่อ้างเหตุการณ์ใช้ grant ของ source event และ grant ของ description แยกกัน. คำตอบที่เลือกความหมายตรวจซ้ำจาก Candidate Owners ทั้งสอง Turn. `DIALOGUE_LINK` แสดง Source Turn, question ID เมื่อมี, ชื่อกฎ และพิกัด RAW ของทั้งคู่. ช่วงพิกัดเป็นแบบรวมต้นและไม่รวมปลาย.

ตรึง controlled contrasts ก่อนแก้ Runtime. ทบทวนขอบการใช้คำตอบชี้แจงจาก Purver และแนว short references ที่ขึ้นกับข้อความก่อนหน้าจาก PyBot snapshot. เลือก exact question, exact answer act และ bounded antecedent เพื่อจำกัด false links และตรวจ provenance ได้. [Answering Clarification Questions](https://aclanthology.org/W03-2103/) · [PyBot reference resolver](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py#L391)
