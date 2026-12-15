# TASK-022-R8 · Experimental composition contract

ส่วนขยายของ [R7](thai-pilot-r7-contract.md) แยกจาก Production Terminal ใช้ผล RAW/NFC, lexical lattice, immutable context cue และสถานะเดิม

- `Frame.requested_roles` เก็บ WH slots ตามลำดับ ACTOR, THEME หรือ VALUE ค่า `requested_role` เดิมยังใช้ได้สำหรับช่องเดียวและเป็น null เมื่อมีหลายช่อง ประธานละไว้ยังเป็น null การปฏิเสธที่มาก่อน modal ใช้ `negates=MODAL` ส่วนหลัง modal ใช้ operand ของ predicate หรือ degree รูป negative WH ที่ยังตัดสินไม่ได้ให้คงข้อจำกัดเดิม
- `Relation(kind, source, target, evidence, qualifier)` อ้างดัชนีศูนย์ฐานของ **acts ใน candidate เดียวกัน** จึงเชื่อม ACK กับ MEET/CLOSE ได้แม้ ACK ไม่มี frame ขอบเขต cue ใช้ evidence เดิม ความสัมพันธ์ที่รองรับคือ COORDINATION, CONTRAST, CAUSE, COMPARISON, TEMPORAL, CONDITION, CORRECTION และ ELABORATION ตามรูปเชื่อมที่ตรวจได้ CAUSE ชี้จากเหตุไปผล COMPARISON ใช้ LESS_THAN สำหรับ «ไม่…เท่า» ร่วมกับ TIME reference ขั้ว NEGATIVE มี operand COMPARISON และ reference ไม่เป็นข้อยืนยันอารมณ์ในอดีต อ่าน THAI «ค่อย» เป็น DEFERRED โดยไม่สร้างนัดที่สำเร็จแล้ว
- CONDITION ประกอบ antecedent และ consequent แบบ HYPOTHETICAL โดยไม่มีการผูกคำถามก่อนหน้า คำอ้างยึด QUOTED scope ข้อตกลง R7 การเล่าเรื่องผสมคำถามเก็บทั้งสอง act โดยเลือกกลยุทธ์ตอบคำถามและรักษาสารที่เล่าไว้ใน trace
- PARTIAL อาจเก็บกิจกรรมและ modality ที่รู้จักเมื่อส่วนท้ายทั้งหมดเป็น UNKNOWN ช่วง OOV ไม่มี concept ที่เดาขึ้นมา คำที่รู้จักแต่ผิด valency, Opaque และ negative WH ที่ยังไม่มีกฎตัดสินยังไม่รองรับ การ parse ใช้ budget สำหรับงานประกอบและจำนวน candidate พร้อม ABSTAIN เมื่อเกินขอบ
- `python3 -B -m experiments.thai_pilot` เปิด line inspector แสดง EXPERIMENTAL, clusters, lexical edges, ทางอ่านของ candidate, components, frames, relations, evidence และคำตอบทดลอง แต่ละบรรทัดใช้ standalone context ว่าง ใช้ `/exit` หรือ EOF เพื่อจบ เก็บข้อมูลในหน่วยความจำขณะคำนวณหนึ่งบรรทัด
- Aggregate-only evaluation ใช้ [format เดิม](thai-pilot-r7-contract.md#isolated-shadow-และ-owner-only-evaluation) และเพิ่ม gold relations, requested roles และ critical-field denominators. [Independent oracle](../tests/thai_pilot_r8_oracle.py) ตรึงก่อน Implement

## เกณฑ์ก่อน independent evaluation

Owner ตรึงชุดและเวอร์ชัน evaluator, resource digest, gold fields, protocol และขนาด slice ก่อนดูผล เก็บชุดนอก workspace ของ Agent ใช้ MATCH สำหรับสถานะและ semantic constraints ที่ครบ นับ correct partial และ correct abstention แยกจาก full interpretation รายงาน UNSUPPORTED และ MISMATCH พร้อมตัวหาร Turn ที่มี gold แต่ละประเภท ความผิดด้าน actor, polarity และ modality ตรวจเป็นรายช่องจากกรณีที่มี gold เท่านั้น ถ้าขาด frame ให้นับ missing แยกจาก assertion ผิด

Owner ตรวจความเหมาะสมของคำตอบด้วย rubric แยก โดยนับคำตอบที่รับสาร/ตอบคำถาม/ถามชี้แจงได้เหมาะสมจากจำนวนที่ปิดการประเมินแล้ว และแยก false interpretation ที่คนยืนยันจาก MISMATCH แบบกลไก เกณฑ์ที่เสนอสำหรับพิจารณา adoption คือ critical assertions ผิดเป็นศูนย์ใน safety slice ที่กำหนดล่วงหน้า, ผ่าน Legacy/Name/publication gates, มีผลครอบคลุมเพิ่มขึ้นแบบจับคู่ใน slice ที่เสนอเปิดใช้โดยไม่มี critical regression และคำตอบที่เหมาะสมไม่ลดลงใน slice เดียวกัน ต้องทบทวนขนาด sample และกรณีเห็นต่างก่อนเลือก rollout ยังไม่มีเกณฑ์เปอร์เซ็นต์รวมที่อ้างว่าครอบคลุมภาษาไทยทั่วไป
