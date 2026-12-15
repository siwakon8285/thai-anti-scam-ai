# TASK-022 · Clause Composition with Grounded Connectives

ตรึง oracle ก่อนแก้ Runtime. เปิด policy ผ่าน Public Analyzer ด้วย `compose_connectives=True`. ฐาน H-187 และ Frozen profiles ใช้ policy เดิมเมื่อไม่ได้เปิด. ใช้ existing grounded LINK sense, Clause Evaluator, Graph reparse, Candidate Registration และ B1. Policy ใหม่อนุญาต COORDINATION/CONTRAST ระหว่างสอง direct asserted clauses ที่ตีความเองได้. Clause boundaries ใช้ exact issued cue และ endpoints. คง actor, object, polarity, quantity, clause order, Analysis status และ source provenance. Temporal link เดิมใช้ grammar ที่มีอยู่. Mixed assessment/temporal ยังอยู่นอกขอบ.

| ID | Input หรือ control | Expected |
| --- | --- | --- |
| C1 | «เขาไม่ดี และผมเป็นครู» และลำดับกลับ | COORDINATION จาก «และ», exact Grants สองรายการและคำตอบตาม source order |
| C2 | «เขาไม่ดี แต่ผมกินข้าว» และลำดับกลับ | CONTRAST จาก «แต่», assessment กับ EAT, คง negation ที่ assessment |
| C3 | «เขาได้รถยนต์มาสองคัน แต่ผมไม่ดี» และลำดับกลับ | CONTRAST พร้อม exact WordNet THEME และ quantity 2 คัน |
| C4 | «เขาไม่ดี แต่ผมมีสมุดสองเล่ม» | CONTRAST พร้อม lexical classifier license และ quantity 2 เล่ม |
| C5 | «เขาไม่ดี และเขาได้ลามาสองตัว» และลำดับกลับ รวมคู่ใช้ «แต่» | AMBIGUOUS. Grant เฉพาะ common exact assessment. ถามชี้แจง acquisition โดยไม่พูด relation ที่ยังมี endpoint กำกวม |
| N1 | «เขาไม่ดี แต่ซซซ», «เขาไม่ดี หรือผมเป็นครู» | คง UNSUPPORTED, เก็บ OOV ตาม source, ไม่มี Grant หรือ invented Relation |
| N2 | «ผมกินข้าวแล้ว», «เขาอ่านหนังสือและสมุด» | ASPECT เมื่อ «แล้ว» เป็นท้าย clause. Noun coordination ยังไม่เข้า clause grammar |
| N3 | «ผมกินข้าวแล้วผมอ่านหนังสือ» | TEMPORAL จาก LINK sense เดิม; คงลำดับเดิม |
| N4 | exact Relation ถูกแทนด้วย copy หรือเปลี่ยน kind | ไม่ออก Grant |

Existing period pair และ licensed PARTIAL period คง behavior เดิม. ไม่สร้าง shared subject, consensus acquisition, temporal order จาก AND/CONTRAST หรือ implicit relation เมื่อ missing cue.
