# TASK-022 · Independent Findings Test-first Contract

**Proposed · รอ Owner และ ChatGPT ตรวจรับ · TASK-022 OPEN**

ขอบเขตคือ Experimental Thai Pilot จาก Public Analyzer, Candidate Registration และ detached handoff ถึง Realizer. ใช้ข้อความสมมติและผลตรวจเชิงกลไก. ออราเคิลตรวจ identity และ semantic fields โดยตรง และตรวจถ้อยคำเฉพาะหน่วยที่สื่อ actor, object, amount, time และ relation.

## Exact Frame Authorization

| Test ID | Controlled input | Expected |
| --- | --- | --- |
| `AUD-PUB-01` | «คุณอ่านหนังสือสองเล่มไหม» | Analysis คง `READ/QUESTIONED/CONFIRM` และจำนวน 2 เล่ม. Plan คงการตอบแบบจำกัดการยืนยัน. ทุก Frame ที่ถึง Realizer ต้องมี exact Grant ที่ออกก่อนเรียกและผูกกับ admitted owner และ Snapshot เดิม. |
| `AUD-PUB-02` | «ฉันไปห้องสมุดเพื่ออ่านสมุด» | Analysis คง `PURPOSE/INTENDED/SHARED_ACTOR` และ Relation ต้นทาง. ข้อความตอบสื่อ purpose. ทุก Frame ที่ Realizer รับต้องมี exact Grant ของตน. |

Grant ของ original Frame ใช้ยืนยัน object นั้น. ถ้าออกแบบ derived Frame ให้ตรวจความสัมพันธ์กับ original owner, intent และ scope ก่อนออก Grant ใหม่. Test ยอมรับ original หรือ derived ที่ได้รับสิทธิ์จริงและปรากฏใน PublicationDecision. การตรวจด้วย value equality ใช้สำหรับค่าเชิงความหมายเท่านั้น.

## Candidate Isolation

`AUD-ISO-01` ใช้ native Event A กับ B ที่เปลี่ยนเฉพาะ nested Operator Evidence เป็น Evidence ค่าเท่ากันจากอีก Analysis. ทั้งคู่มี issued lexical path ของ A และตรวจ A/B กับ B/A.

| Projection | Expected |
| --- | --- |
| Capture | A คง admitted owner และ B ไม่ผ่าน Admission |
| A เท่านั้น | คง original index ของ A และเผยแพร่ exact A Frame |
| A+B กับ exact Act ของ A และไม่มี Relation | คง original index ของ A และเผยแพร่ A ที่ตอบได้อิสระ. B ไม่มี Grant และ Realizer ไม่รับ B |
| B เท่านั้น | คง original index ของ A. งดตอบจาก projection ที่ไม่มี Frame ของ A. Grant 0 และ Realizer 0 |

## Semantic Evidence Validation

`AUD-SEM-01` เปลี่ยนเฉพาะ typed phase `START` เป็น `STOP` ใน native Event จาก «ฉันกำลังเริ่มอ่านสมุด». คง Evidence object ของ «เริ่ม», exact lexical path, Snapshot และโครงสร้างที่ตรวจได้. Registration, capture, direct Planner และ Public Analyzer ที่ใช้ Grammar handoff seam ต้องปฏิเสธ phase ที่ขัดกับ lexical evidence. Planner และ Public seam ต้องไม่มี Grant หรือ Realizer call. ผลนี้อยู่ในขอบ **Internal Fault Injection**.

`AUD-SEM-02` ใช้ **Native Public Input** «ฉันกำลังเริ่มอ่านสมุด» และ «ฉันกำลังหยุดอ่านสมุด». ทั้งสองต้องคง `START` และ `STOP` ตามลำดับและตอบจากหลักฐานของตัวเอง. Evidence ของ Operator ต้องเป็น object ที่ path ใช้จริง และ lexical entry ต้องรองรับ phase ที่กล่าวถึง.

## Answer Grounding

`AUD-GRD-01` ตรวจทั้ง typed Frame และข้อความตอบจาก Public Pipeline โดยเทียบคำหรือหน่วยความหมายของข้อกล่าวอ้าง.

| มิติ | แขนมีหลักฐาน | แขนละหลักฐาน |
| --- | --- | --- |
| Object | «ฉันอ่านสมุดแล้ว» กล่าวถึงสมุดได้ | «ฉันอ่านแล้ว» คง object ว่างและไม่เติมสมุดหรือหนังสือ |
| Actor | «เมื่อเช้าฉันอ่านสมุด» ใช้ actor ผู้พูด | «เมื่อเช้าอ่านสมุด» ไม่เติมผู้กระทำ |
| Amount | «ฉันมีสมุดสองเล่ม» คงจำนวน 2 เล่ม | «ฉันมีสมุด» ไม่เติมจำนวน |
| Time/date | «เมื่อเช้าฉันอ่านสมุด» คงเวลาเมื่อเช้า | «ฉันอ่านสมุดแล้ว» คง aspect ที่บอกว่าทำแล้วและไม่เติมเวลา/วันที่เจาะจง |
| Relation | «ฉันไปห้องสมุดเพื่ออ่านสมุด» คง purpose | «ฉันไปห้องสมุด» ไม่เติมจุดประสงค์ |

ข้อกล่าวอ้างเรื่อง Actor, Object, Amount, Date และ Relation ต้องมีที่มาจาก Frame หรือ Context ที่ตรวจสิทธิ์แล้ว. แขนที่ละหลักฐานใช้การสนทนารอบเดียวและไม่มี Context. การตรวจ token เหล่านี้เป็น oracle สำหรับ controlled contrasts ที่ระบุ. ฐานคำทั่วไป การผันถ้อยคำ และภาษาที่เป็นธรรมชาติทั้งหมดอยู่นอก denominator นี้.

## Graph-backed Assessment และ Exploratory

`AUD-GBA-01` พยายามสร้าง native graph-backed typed Assessment สองลำดับ ด้วยคู่ dot-separated assessment และ counted acquisition จาก Public Analyzer. เมื่อมี fixture ต้องยืนยัน exact producer witness, emitted Edge, Evidence, Owner, TextView และ Snapshot. หาก pipeline ไม่สร้าง combined Candidate ให้รายงาน `BLOCKED` พร้อม stage counts. `AUD-GBA-02` เป็น native Graph Event positive control ของ witness และ owner ด้วย mechanism เดียวกัน.

`AUD-EXP-01` เปรียบเทียบ «เมื่อเช้าฉันอ่านสมุด» และ «ฉันอ่านสมุดเมื่อเช้า» ด้าน verdict, time, semantic Frame และ act. ใช้เป็น Exploratory. การรองรับ adjunct ท้ายประโยคยังรอ Owner รับ Contract จึงอยู่นอก Behavioral RED และ Frozen.
