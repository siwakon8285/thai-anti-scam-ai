# TASK-022 · Independent Frame Acknowledgment

Current Experimental Thai Pilot แยกคำรับรู้ราย clause เมื่อ Analysis มี exact period boundary และสอง direct asserted Frames ที่ผ่าน Admission. ส่งคำตอบเป็นคนละประโยคตามลำดับข้อความ. รูปที่อนุญาตในรอบนี้คือ assessment, grounded role, classification/identification และ counted acquisition. Assessment ต้องผ่าน B1 จาก selection เดิมและใช้ proof เดียวกันสร้าง Grant. Non-assessment ต้องอยู่กับ exact admitted owner. ห้ามใช้ frame ที่ขาด evidence หรือเพิ่ม causal, temporal, shared actor หรือ coreference.

| ID | กรณี | ผลคาดหมาย |
| --- | --- | --- |
| M1 | Assessment–ROLE และกลับลำดับ | SUPPORTED คงสอง Frame, polarity และ actor. สอง Grants. รับรู้แยกประโยค |
| M2 | Assessment–Graph ACQUIRE และกลับลำดับ | SUPPORTED คง quantity และ exact WordNet THEME. สอง Grants |
| M3 | Assessment–licensed unresolved argument | PARTIAL คง unknown. Grant เฉพาะ assessment เดิม |
| M4 | Assessment หรือ classification ร่วมกับ «เขาได้ลามาสองตัว» | AMBIGUOUS. รับรู้ common Frame เฉพาะเมื่อทุก admitted candidate เห็นตรงกันทั้งความหมายและหลักฐาน exact และมี period boundary เดียวกัน. ถามชี้แจงอีก clause |
| N1 | ความสัมพันธ์ที่ไม่ใช่ period boundary หรือ relation ที่ถูกละ/เปลี่ยน | งด route นี้. ห้ามเพิ่มการเชื่อมเหตุการณ์ |
| N2 | ส่ง Frame ต่าง owner หรือ copy | ไม่ออก Grant และไม่ realize payload นั้น |
| N3 | Search ไม่ครบหรือไม่มี selected authorized Frame | คง ABSTAIN หรือ UNSUPPORTED ตามผล Analysis |

Frozen profiles และ detached planner แบบเดิมคง response policy. Current Pilot snapshot ใน profile E ที่เปิด joint recovery ใช้ capability นี้. Snapshot อื่นใช้ `acknowledge_independent=True` เพื่อขอ behavior ใหม่ผ่าน Python API. Session ไม่ย้าย facts หรือ proof ข้าม turn. กรณีที่ Grammar ยังสร้าง independent Analysis ไม่ได้คงขอบเดิม.
