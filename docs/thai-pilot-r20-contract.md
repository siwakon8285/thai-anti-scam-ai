# TASK-022-R20 · Joint lexical recovery contract

## Transfer evidence ก่อนแก้

R19 `build_lattice / KnowledgeBase.matches` เก็บ terminal prefixes และ senses จาก cluster boundaries อยู่แล้ว. ช่องว่างอยู่ที่ `Repairs.paths` หยุดเมื่อเจอ recognized fragment ทั่วไป. «คุณทำอไร» มี UNKNOWN «อ» ตามด้วย WH/NOUN «ไร»; «ฉันดื่มน้ำช» มี exact «น้ำ» แล้วช่วงขาด; «ฉันดื่มน้ ำชา» มี exact «ชา» แต่ spacing อยู่ในชื่อ compound. ทั้งสามให้ UNSUPPORTED ใน R19. หลักการ R20 คือสงวนอักขระของขอบคำที่ยืนยันได้ แล้วให้ grammar ประเมินขอบใหม่ร่วมกับ edit ที่มีดัชนี.

- ค้น exact lattice ครบตาม budget ก่อน. ถ้ามี complete reading เป็นไปได้ ห้ามสร้าง repair เพื่อบังคับความหมาย. ใช้ recovered path เฉพาะเมื่อมี UNKNOWN region และ harmless anchor ข้างเคียง. Merge ใช้ grounded candidate เดียวที่คงอักขระของ exact prefix/suffix, edit ต้องอยู่ใน uncertain span หรือรอยต่อด้านนั้น, และ kind ต้องตรง. WH ใช้ได้เฉพาะ anchor เดิมและ sense เดียวกัน. รักษา OPAQUE, ชื่อ, ตัวเลข, operator และพิกัด. Indexed one-edit ต่อ window; หลาย edit ได้ในหลายช่วงที่ไม่ทับกัน. งดสรุปเมื่อ mandatory budget หมด.
- เก็บ competing candidates จน grammar/semantics มีหลักฐานให้เลือก. รวม equivalent repaired paths ที่ให้ความหมายเดียวโดยเก็บ footprint ของหลาย edit. ห้ามยืนยัน edit เดียวเมื่อทางอ่านแข่งกันยังเปลี่ยนความหมาย. ไม่มี numeric confidence.
- «คับ/ค้าบ/คร้าบ» เป็น aliases ของ final particle sense «ครับ» ตามตำแหน่งที่ grammar อนุญาต โดยแยก CASUAL register ออกจาก politeness function. รูป «คับ» ที่หมายถึงความแน่นแยกเป็น lexical observation และยังไม่ license evaluative frame. ไม่มี global rewrite และ aliases ไม่ใช่ spelling proposals. «ดี + polite particle» คง SOCIAL_OPEN เดิมพร้อม unresolved pragmatic evidence: อาจเป็นการประเมินที่ละสิ่งอ้างถึง. ห้ามนับเป็นหลักฐานว่า resolve GREET ได้ทั่วไป.
- แสดง diagnostic regions ของ unknown, recognized/unresolved, orphan combining mark, construction gap และแข่งขันกัน; เมื่อหลักฐานแยก missing argument หรือ scope ไม่ได้ ให้คง construction/ambiguity diagnosis. คำถาม แผนตอบ และ event scope ใช้ Grammar/Planner เดิม. Protocol 2/3 คง scalar expectations.

## Matrix

[Public test oracle](../tests/test_thai_pilot_r20.py) ตรึงครอบครัว social, question, request, affect, activity และ scoped modal แยก exact variation, compound resegmentation, typo recall, sense/intent, response, exact preservation และ budget. Owner replay เป็น development evidence. คู่ที่ phrase มีชื่อหรือเลข, ขอบที่มีแต่ grounded senses และ semantic negative controls ต้องไม่เกิด accepted edit. Resource-only arm A/B เพิ่ม particle form ของ existing sense แล้วตรวจ transferable role ในสาม constructions. Fresh เขียนหลังตรึง Runtime.
