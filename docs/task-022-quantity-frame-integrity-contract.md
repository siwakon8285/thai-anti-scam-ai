# TASK-022 · Quantity Frame and Evidence Integrity

ตรึงก่อนซ่อม Admission. Frame ที่ยืนยัน quantity ต้องมี QUANTITY part เดียวที่ nominal head. ค่าใน Frame และ Part ต้องตรงกับ numeral และ classifier ที่อ่านจาก exact issued operands. ต้องใช้ช่วง numeral-to-classifier ครบตาม lexical path และอ้างหลักฐานใน Frame เดียวกัน. Grammar ปัจจุบันไม่มี counted possessor. WordNet THEME คง witness gate เดิม. Project Graph และ authored class paths ใช้หลักฐานต้นฉบับจาก bound Snapshot ใน QUANTITY part.

| ID | Control | ผลคาดหมาย |
| --- | --- | --- |
| QP | น้ำขิง 2 ขวด, Project multi-hop, WordNet THEME และคู่ Project/WordNet ทั้งสองลำดับ | คงจำนวนและ exact Frame/owner Grants |
| P0 | Lexical-ID count, numeral หลาย token, possessive phrase และ DO → COOK | คง interpretation ที่ Runtime รองรับเดิม |
| Q1 | ลบ nominal phrase หรือ QUANTITY part แม้จำนวนยังเป็น 2; ลบ phrase แล้วเปลี่ยนเป็น 9 | Admission ปฏิเสธก่อนออก Grant |
| Q2 | เปลี่ยนจำนวนหรือ classifier ทั้งใน Frame และ Part, หรือเปลี่ยน cardinal Lexeme | Admission ปฏิเสธก่อนออก Grant |
| Q3 | ใช้บางส่วนของ numeral ที่ออกให้จริง เช่น ใช้เฉพาะ «สอง» จาก «ยี่สิบสอง» | Admission ปฏิเสธก่อนออก Grant |
| Q4 | เสนอ Frame ของ Candidate ต่าง Analysis หรือยืม canonical GraphEdge จาก Snapshot ที่ค่าเท่ากัน | ห้ามออก Grant |
| D1 | Diagnostic projection เพิ่ม copied edge หรืองดแสดง projection ทั้งที่ QUANTITY part เก็บ exact canonical path | คง Grant และข้อความเดิม. Authoritative part ไม่รับ copied edge |

Admission ตัดสิน authority จาก Candidate ที่ immutable และ bound owner. Publication ตรวจ exact projection ของ owner ที่ผ่าน Admission. Top-level concept evidence เป็น diagnostics; สนับสนุนตรวจสอบย้อนหลังแต่ไม่เพิ่มสิทธิ์เผยแพร่.
