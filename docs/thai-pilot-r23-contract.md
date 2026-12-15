# TASK-022-R23 · ขอบเขตและเกณฑ์ก่อนแก้ Runtime

Owner replay เป็นชุดวินิจฉัยสาธารณะ. Protocol 2/3 คงเดิม. ประเมินโครงสร้างและคำตอบแยกจากกัน และตรวจผลเทียบ R22 ด้วย local development cases.

| Subsystem / root cause | กลไกและ oracle ที่ตรึง |
| --- | --- |
| `spelling.Repairs.paths` ใช้ชนิดคำและหน้าต่างที่ไม่รับ orphan mark ภายใน WH และไม่รับ particle ท้ายข้อความ | ลบ combining mark ที่ไม่มีพยัญชนะรองรับเฉพาะเมื่อได้ grounded surface และ Grammar ผ่าน. ท้ายข้อความเสนอเฉพาะ polite particle ที่ขาดพยัญชนะตัวสุดท้าย. เก็บ edit เหนือข้อความเดิมและอนุญาตให้ใช้สอง edits คนละช่วง. ไม่เปลี่ยนข้อความที่มี complete exact reading |
| `grammar._pragmatic_clause` และ `_event` ขาด slot สำหรับการเรียกผู้ฟัง คำขอที่ยังไม่ระบุกิจกรรม และขอบเขตคำถาม | ADDRESSEE เดี่ยวพร้อม particle ได้ attention; สรรพนามที่แข่งขันกับบุคคลที่สามต้องไม่ถูกสรุปเป็นการเรียก. WH + ability + range รักษา question/ability. WH + benefactive + participant + softener รักษาผู้รับประโยชน์และถามกิจกรรมที่ยังไม่ระบุ |
| `grammar._nominal` ไม่รับ opaque numeral ต่อท้าย noun | grounded noun + ASCII หรือ Thai digit (ประเภทเดียวกัน 1–10 หลัก) + nominal classifier ที่ระบุชื่อ lexeme หรือใช้หน่วยชิ้นทั่วไป. เก็บจำนวน 0 แยกจากไม่ทราบ. รองรับ PRIOR หลังกรรมของ acquisition. ไม่เปลี่ยนการอนุญาตเขียน Memory |
| `grammar._sequence` ต้องมีตัวเชื่อม | การกล่าวถึงเหตุการณ์ที่เพิ่งเกิดตามด้วย affect เป็น elaboration แบบไม่ผูกเหตุ/เจ้าของอารมณ์. ถ้ากรรมสถานที่ยังไม่รู้ความหมาย ให้เก็บ affect suffix เป็น PARTIAL/UNRESOLVED_SCOPE และช่วงที่ยังไม่ตีความ. การปฏิเสธ คำถาม สมมติฐาน คำพูดที่ยกมา หรือการสะกดที่ยังการแข่งขันอยู่ไม่ให้ยืนยันเหตุการณ์หรืออารมณ์ |
| `experimental_context.step` เติมคำถามหลัง plan | แสดงว่า final text มาจาก Planner, context, memory หรือ follow-up. คำตอบ affect ที่ละประธานไม่รับ actor หรือ antecedent จากการอยู่ติดกันเพียงอย่างเดียว. Capability clarification ที่เผยแพร่สำเร็จยังใช้ได้ |

Transfer ตรวจข้าม affect / WH, activity / request, actor และรูปเลข รวมทั้ง resource-only กับ noun ซึ่งไม่เคย grounded. Negative controls ตรวจ polarity, hypothesis, reported speech, classified quantity, name route และ Memory authorization. Partial/quantity/ขอบเขตคำถามเป็นข้อมูลของ Pilot; เกณฑ์เดิมของ evaluator คง schema และไม่วัด fields ใหม่โดยตรง.

### การใช้จำนวนและบริบท

หน่วยแบบสมาชิก เช่น «เล่ม» อ้าง lexeme IDs ที่โครงการตรวจแล้ว. «ชิ้น» เปิดรับคำนาม grounded สำหรับการนับรายชิ้น โดยไม่มีข้อสรุปความเป็นไปได้ในโลกจริง. ข้อความบอกว่าผู้รับสารมีสิ่งของพร้อมจำนวนยังไม่รองรับใน Pilot ตาม negative control ของ R11. ชื่อยังผ่านเส้นทาง NameFact เดิม; คำสะกดที่เสนอและ partial frame ไม่มีสิทธิ์เขียน. ฟิลด์ `publication` ใน JSON แบบ multi-turn แยก final text, status และ provenance จาก `plan` และแสดง resolved frames เมื่อมีการใช้บริบท. `PUBLISHED_FOLLOW_UP` หมายถึงส่วนประกอบคำตอบที่เตรียมเป็นคำถาม ถ้าการส่งล้มเหลวให้ตรวจ `publication.status` ก่อนอ้างว่าได้เผยแพร่.

### ข้อเสนอรอ Owner

สำหรับชื่อที่ลงท้ายด้วยคำลงท้ายเชิงสนทนา ให้พิจารณา pending confirmation แบบแยก proposal จากการเขียน NameFact. คำถามยืนยันต้องมาจากคำตอบที่ส่งสำเร็จ ผูก generation/revision และหมดอายุเมื่อเปลี่ยนหัวข้อหรือ reset. ให้ผู้ใช้ยืนยันตามสัญญาใหม่ที่ Owner อนุมัติ หรือพิมพ์ใหม่ตามรูปประโยคเดิมที่มีสิทธิ์เขียน. ห้ามแปลงคำลงท้ายหรือสะกดชื่อใหม่เพื่อนำไปเขียนทันที. รอบนี้ยังไม่มี pending confirmation นี้.

Protocol 2/3 ยังเปรียบเทียบสถานะและกรอบแกนเดิม. หาก Owner ต้องการคะแนนแยกเสนอ schema รุ่นถัดไปให้ตรวจ `quantity`, `question_range`, ขอบเขต unresolved และพิกัด evidence รวมถึงความเหมาะสมของคำตอบที่เผยแพร่จริง. ใช้ aggregate-only และแยกผล standalone จากผลที่อาศัย published context. สัญญารุ่นเดิมยังใช้เทียบกับรายงานย้อนหลังได้.
