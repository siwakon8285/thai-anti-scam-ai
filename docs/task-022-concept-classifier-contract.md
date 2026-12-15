# TASK-022 · Project Concept Graph กับสิทธิ์ลักษณนาม

อ้างต้นเหตุที่ H-184 ตรวจพบ. ตรึง Development oracle ก่อนแก้ Runtime. คง existing lexeme ID license, direct concept, authored resource class path และ WordNet proof precedence. เมื่อ counted construction มี unit ที่ประกาศ class ที่ระบบรู้จักและ grounded noun ยังไม่มีเส้นทางที่เข้าเงื่อนไข ให้ตรวจ directed `IS_A` ใน Project Concept Graph ของ Snapshot เดียวกัน. เก็บ exact `GraphEdge` พร้อม provenance และผูกจำนวน, head และ unit กับ lexical path ที่ออกให้ Analysis. `RELATED` และ `INSTANCE_OF` อยู่นอก classifier inheritance. Duplicate concept และ foreign graph evidence ถูกปฏิเสธ.

| ID | Input / Control | Expected |
| --- | --- | --- |
| G1 | เขามีจักรยานสามคัน | POSSESS 3 คัน พร้อม exact project edge |
| G2 | เขาได้จักรยานมาสองคัน | ACQUIRE 2 คัน พร้อม exact project edge |
| G3 | นี่ไม่ใช่จักรยาน. เขาได้จักรยานมาสองคัน และลำดับกลับ | CLASSIFY− กับ ACQUIRE คง object, polarity, จำนวน และ per-frame Grant |
| T1 | เขามีรถรางสองคัน | POSSESS 2 คัน จาก project path สองขั้นไปยังยานพาหนะ |
| T2 | เขาได้น้ำขิงมาสองขวด | ACQUIRE 2 ขวด จาก project path สองขั้นไปยังเครื่องดื่ม |
| T3 | เขาได้ช้างมาสองตัว. นี่ไม่ใช่จักรยาน | WordNet THEME สำหรับช้างคง exact witness; grounded classification อยู่ใน clause ของจักรยาน |
| N1 | เขาได้จักรยานมาสองตัว / เขาได้โทรศัพท์มาสองเครื่อง | งด counted assertion เมื่อ classifier ผิดหรือไม่มี license |
| N2 | เพิ่ม project edge ของจักรยานซ้ำ | ปฏิเสธ snapshot ด้วย `duplicate_concept_edge` |
| N3 | `RELATED` หรือ `INSTANCE_OF` จากโทรศัพท์ไปยังยานพาหนะ | ไม่ได้สิทธิ์ใช้ «คัน» |
| N4 | เปลี่ยน GraphEdge ของ quantity เป็นสำเนาหรือ edge จาก snapshot อื่น | ไม่ได้ Candidate Admission. Exact owner เดิมคงสิทธิ์ |
| N5 | เขาได้ลามาสองตัว / เขามีซซซสองตัว | คง AMBIGUOUS และ PARTIAL ตามลำดับ. ไม่มี counted assertion และเก็บ OOV |

Resource เดิมทุกไฟล์และ frozen Expected Results คงเดิม. «นม/ขวด» ใช้ sandbox ในหน่วยความจำจาก H-184 เป็น positive control ของ authored relation. «หนังสือ/เล่ม» ใช้ lexical ID. «รถยนต์/คัน» และ «แมว/ตัว» ใช้ WordNet ใน default snapshot. รถรางและน้ำขิงเป็น transfer probes จาก Graph เดิม. คำเหล่านี้อยู่ใน development cases ที่เปิดเผย.

## Transfer probes เพิ่มเติม

- T4 ตรวจ `เขาดื่มน้ำขิงสองขวด` ว่า verb ต้องมี DRINK/THEME และ classifier license แยกกัน แล้วได้ DO_ACTIVITY กับ 2 ขวด.
- T5 ตรวจ `เขามีจักรยานสามคัน. เขาได้ช้างมาสองตัว` และลำดับกลับ. Candidate เดียวต้องเก็บ exact Project Concept edge ของจักรยานและ exact WordNet THEME proof ของช้างตาม Frame ตนเอง.
- N4 เพิ่มกรณีตัด class proof ออกจาก quantity part และเปลี่ยนจำนวนใน Frame. Admission ต้องทวนเส้นทางจาก operands ของ owner เดิมและปฏิเสธค่าที่เปลี่ยน.
