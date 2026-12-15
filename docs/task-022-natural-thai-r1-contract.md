# TASK-022 · Natural Thai Generalization R1

ตรึงก่อนแก้ Runtime ใช้ Public Analyzer ด้วย `compose_connectives=True`. Scope คือคู่ direct asserted clauses ที่มี assessment และเชื่อมด้วย exact grounded COORDINATION หรือ CONTRAST. Event ที่มีคำลงท้ายหรือวรรคตอนที่ Grammar รับแล้วต้องคงหลักฐานนั้นภายใน Act ของอนุประโยคตนเอง. คง lexical cue, ลำดับ, RAW/NFC, polarity, actor, object, จำนวน และสิทธิ์ราย owner.

| ID | เงื่อนไข | ผลที่คาด |
| --- | --- | --- |
| R1-A | เปลี่ยนเฉพาะช่องว่าง ขึ้นบรรทัด หรือเครื่องหมาย `,` `.` `!` ที่ท้าย clause ในคู่ที่มี explicit LINK | คง relation จาก LINK และความหมายราย clause |
| R1-B | คำลงท้าย grounded `ครับ` `ค่ะ` `นะ` หรือ variant เดิม `คับ` กับ assessment และ Event ทั้งสองลำดับ | คง exact tail evidence ใน Act. Grant สอง Frame. คง negation ที่ predicate เดิม |
| R1-C | ละประธานหรือกรรมของ Event | คงช่องที่ละใน Frame และข้อความตอบ. ห้ามยืมบทบาทจากอีก clause |
| R1-D | คำถาม `?`, `ไหม`, `คะ` หรือ connective อยู่ใน noun phrase | ไม่มี Grant สำหรับการยืนยันสองข้อความ |
| R1-E | OOV, รูปสะกดคำเชื่อมที่ยังไม่ได้รับรอง และรูปคำลงท้ายซ้อนที่ Grammar ยังไม่รองรับ | คง unknown span เมื่อมี. ไม่มี Grant หรือ relation ที่เดาขึ้น |
| R1-F | คู่กำกวมและขอบจุดเดิม | ถามชี้แจงเมื่อมี common Frame. ขอบจุดใช้ policy เดิมและคงคำตอบแยกประโยค |

ต่อยอด lexical variant ที่ผูกกับ sense เดิมและรองรับรูปคำโดยไม่เปลี่ยนตัวอักษรต้นฉบับ. Resource overlay สามารถทดลองรูปใหม่แยกจาก Runtime. คำลงท้ายที่ผูกกับคำถามต้องคงความต่างจากคำลงท้ายบอกเล่า.
