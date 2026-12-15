# TASK-022 · Milestone 1 Lexical Evidence Contract

**Implemented and integrated · Experimental Thai Pilot Track B · TASK-022 OPEN**

## Transfer Evidence ก่อนแก้ Runtime

ฐาน H-199 ระบุว่า `lexicon.build_lattice` และ `_analyze_request` สร้างทางอ่านจาก compiled senses ก่อนตรวจ L1/L2. รูปคำเต็มจาก bundled resources จึงไม่เข้าถึง Grammar. `_uncovered` รายงานเศษจากทางที่มีอยู่. นักอ่านพบ «ห้า» อยู่ใน «ห้าง» แต่ไม่มี Semantic Candidate ที่อ่านเป็นจำนวน. กรอบ preference ของ `grammar._nominal` ต้องการ noun complement ที่ได้รับสิทธิ์. กลไกนี้จะเพิ่มทางอ่านจาก exact resource spans โดยให้หลักฐานประเภทคำและ taxonomy ทำหน้าที่ต่างจากหลักฐานขอบคำ. [Track B audit](../reports/TASK_022_TRACK_B_FAILURE_AUDIT.md)

| กลไก | Expected delta และขอบ |
| --- | --- |
| Exact boundaries | เพิ่ม UNKNOWN edges ที่มี source provenance และ exact RAW/NFC spans สำหรับคำเต็มจาก Word List หรือ WordNet เมื่อเกิดช่องว่างในทางอ่าน. เก็บขอบแข่งขันเดิม. เส้นทางใหม่ต้องเดินถึง Grammar ภายใต้ budget. สิทธิ์ทางความหมายของ edge ยังคงระดับ evidence-only |
| Preference theme | ให้ noun ที่มีหลักฐาน WordNet ครบและทุก sense ตรง ANIMAL เข้าทาง Graph witness ของ grounded preference head. ใช้สิทธิ์ THEME เฉพาะ direct preference. ไม่เลือกเพียงเพราะรูปคำอยู่ในพจนานุกรม. เก็บหลาย sense ที่ให้ Proposition เดียวกัน. ชื่อสัตว์ในโจทย์และ lexical family ที่ใช้ทดสอบ transfer ต้องใช้กฎเดียวกัน |
| Invariants | คง reading เดิมที่ผ่าน admission, lexical scope, opaque/quote/name guards และ Memory admission. Unknown/OOV หรือคำหลายความหมายที่ยังแยก class ไม่ได้ไม่มี semantic write. ถ้ารอบเสริมสำหรับหาขอบคำหมดงบให้คงหลักฐานที่ออกแล้วและผลของทางอ่านเดิม. ถ้าการค้น role proof ที่เริ่มแล้วหมดงบให้ใช้ `ABSTAIN` |
| Outside this milestone | Actor resolution, cross-turn event projection และกรอบ negation ที่ขาดใน H-199. Pronoun possessive และ serial-verb meanings ที่ยังไม่รองรับต้องอธิบายจากผลจริง |

ตรึง [Public oracle](../tests/test_task_022_lexical_evidence.py) ก่อน Runtime. ตรวจ full spans, lattice alternatives, Grammar handoff, preference response, polarity, conflicting senses, resource-only negative และ Name/Memory controls. Controlled transfer ใช้คำนามสัตว์คนละ family และหลาย sense. รายงาน lexical-only delta แยกจาก selected Frame และ actual response.

หลักฐานจาก PyBot snapshot ยืนยันว่า lexical inventories แยกจากวิธีอ่าน. งาน Thai lexical-semantic segmentation ให้เหตุผลในการรักษาทางแบ่งหลายแบบจนมีหลักฐานบริบท. เลือก exact spans กับ role proof ที่ตรวจย้อนกลับได้เพื่อรักษา budget และ provenance ของระบบเดิม. [PyBot lexicon](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/lexicon.py#L1) · [Thai Word Segmentation](https://aclanthology.org/2005.mtsummit-posters.2/)

## Runtime contract

Public `experimental_context.step` เปิดขั้นเสริมหลังการอ่านเดิมไม่มี admitted candidate หรือ graph partial และพบ unresolved span. Resource edges ใช้ written-unit boundaries ที่มี RAW/NFC mapping. Word List ให้หลักฐานรูปคำ ส่วน WordNet ให้ชุด synsets exact. ถ้า edge ครอบช่วงเดียวกับ UNKNOWN เดิม ให้เพิ่มแหล่งอ้างอิงให้ขอบนั้น. ขอบช่วงอื่นที่แข่งขันกันยังอยู่. `Analysis.resource_boundaries` ส่งหลักฐานเสริมให้ Track B โดยคงฟิลด์ diagnostic เดิมสำหรับผู้เรียกปัจจุบัน.

Grammar ตรวจทางอ่านที่มี resource edges. Boundary-only path ไม่ได้รับ publication grant จากการพบรูปคำ. Graph recovery ใช้ grounded `PREFER` กับ exact WordNet noun senses ในช่วงเดียวกันและตรวจ taxonomy ทุก sense ที่เกี่ยวข้อง. Sense ที่เข้ากันและให้ interpretation เดียวกันรวมเป็นกลุ่มโดยรักษา proof ของแต่ละ owner. Producer registration ผูก Frame, Act และ lexical path ที่ใช้จริงเพื่อกันการเปลี่ยน Actor หรือ proposition หลังเกิด proof. Routine ของ Name และ Semantic Store ใช้ admission เดิม. [ผลตรวจ Milestone 1](../reports/TASK_022_M1_LEXICAL_EVIDENCE.md)
