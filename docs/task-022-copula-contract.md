# TASK-022 · Thai Copula และ Polarity

## Test-first behavioral scope

กรอบ `ใช่` ใช้ lexical class `CLASSIFICATION_COPULA`. เมื่อมีประธานระบุชัดและกรรมเป็น `ROLE_NOUN` หรือ `NOUN` ที่ grounded ให้ `CLASSIFY/IDENTITY_CLASS`. ถ้ากรรมเป็นสรรพนามระบุบุคคล ให้ `IDENTIFY/REFERENT`. ประธานชี้ใกล้หรือไกลรักษาความหมายเชิง deictic และไม่มีการระบุวัตถุจริงจากบริบทที่ไม่มี.

| Construction | Expected result |
| --- | --- |
| คุณไม่ใช่ครู · เขาไม่ใช่หมอ · เขาไม่ใช่ครู | `SUPPORTED`, negative classification ของประธานและประเภทที่ระบุ. `negates=PREDICATE` |
| นี่ไม่ใช่รถยนต์ | `UNSUPPORTED` ภายใต้ bundled snapshot เพราะยังไม่มี grounded nominal complement ที่ใช้ได้กับ classification. คง graph inference ของรถยนต์ใน counted acquisition เดิม |
| ใช่ครับ · ไม่ใช่ครับ | Positive/negative `POLAR_RESPONSE` โดยไม่มี actor, object หรือ antecedent ที่ระบบแต่งเพิ่ม |
| เขาไม่ใช่ครู แต่เป็นหมอ | Contrast ที่มีกรอบ negative classification และ positive role. ประธานของกรอบหลังใช้หลักฐานจากกรอบแรกผ่าน `SHARED_ACTOR` เฉพาะคู่ clause ที่มี grounded contrast. ไม่ใช้ข้ามจุดหรือ explicit subject |
| เขาไม่เป็นครู · เขาไม่ได้เป็นครู | Legacy negative `ATTRIBUTE/ROLE`, คง Actor, Frame และขอบการปฏิเสธ |
| คุณใช่ครูไหม | `QUESTIONED` classification, ไม่ยืนยันว่าผู้ถูกถามเป็นครู |
| เขาไม่ใช่แค่ครู · ไม่ใช่ว่าเขาไม่เก่ง · ผมไม่ได้บอกว่าเขาไม่ใช่ครู | `UNSUPPORTED` ในขอบนี้. ห้ามตัด focus particle หรือดึง clause ที่ฝังมาเป็นคำยืนยันโดยตรง |
| นี่ไม่ใช่หนังสือ · นั่นใช่สมุดไหม · ฉันไม่ใช่นักเรียน · คุณไม่ใช่ผม | Transfer ข้าม noun, deictic, role และ referent. ใช้ shape, polarity และ modality ที่ประกอบได้ |
| เขาไม่ใช่ครู. ผมอ่านปุ้มมา และลำดับกลับ | `PARTIAL`. คง unknown ของ fragment ที่มี THEME license และเผยแพร่เฉพาะ classification ซึ่งอยู่คนละ clause |

กลไกที่ตรวจคือ `_nominal()` ใน Grammar และ `ENTITY_SLOTS` ใน Resources. Existing role slot รอ ROLE_NOUN และไม่มี construction ตอบรับจาก copula เปล่า. Resource-only alias ให้ role reading ได้ทั้งครูและนักเรียน แต่ทำให้ classification ใช้ legacy role semantics และยังไม่มี polarity-response reading. การเติมรถยนต์เป็น grounded NOUN แบบกว้างทำให้ counted graph control เปลี่ยนผล. ขอบ implementation จึงใช้ lexical class เฉพาะสำหรับ head, รักษา legacy ROLE และให้ Grammar ประกอบจาก lexical classes. Exact head, subject, complement, negator, tail และ boundary ต้องอยู่ใน issued path. Publication ใช้ Candidate Admission และ exact Frame เดิม.

Negative controls ครอบคลุม missing complement, missing subject ในกรอบที่มี complement, suffix ที่ยังไม่ได้ license, quotation และ OOV. ถ้าได้กรอบบางส่วน ต้องมี independent boundary และ role license เดิม. กรณี quoted/report, nested negation, focus กับ แค่ และ exhaustive identity ยังไม่อยู่ใน scope. Transfer ใช้ข้อความที่ Agent แต่งขึ้นและไม่ใช่ Held-out.
