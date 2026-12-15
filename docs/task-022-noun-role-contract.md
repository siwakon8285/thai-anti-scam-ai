# TASK-022 · สัญญา lexical noun และ counted THEME

ตรึง Development Oracle ก่อนทดลองและก่อนเปลี่ยน Runtime. ใช้ Public `experiments.thai_pilot.analyze` ด้วย snapshot และ flags เดียวกันทุกแขนของ A/B.

| ID | รูปภาษา | ผลที่คาด |
| --- | --- | --- |
| C01 | นี่ไม่ใช่หนังสือ | CLASSIFY · PROXIMAL · หนังสือ · NEGATIVE |
| C02 | นี่ไม่ใช่รถยนต์ | Baseline UNSUPPORTED, overlay CLASSIFY · PROXIMAL · รถยนต์ · NEGATIVE |
| C03 | นี่ไม่ใช่โทรศัพท์ | ใช้ grounded device sense เป็น complement ของ CLASSIFY− |
| Q01 | เขาได้รถยนต์มาสองคัน | ทั้งสอง snapshot คง ACQUIRE · THIRD_PARTY · รถยนต์ · 2 คัน · Graph-backed THEME |
| Q02 | เขาได้หนังสือมาสองเล่ม | ACQUIRE · หนังสือ · 2 เล่ม · lexical classifier license |
| Q03 | เขาได้โทรศัพท์มาสองเครื่อง | UNSUPPORTED ภายใต้ inventory ที่ไม่มี grounded classifier «เครื่อง» |
| X01 | รถยนต์เป็นสิ่งที่เขาได้รับมา | UNSUPPORTED ภายใต้ grammar ปัจจุบัน |
| X02 | เขาได้รถยนต์มา แต่สิ่งนี้ไม่ใช่รถยนต์ | งดเผยแพร่กรอบเต็มเมื่อไม่มีกฎ contrast นี้และไม่มีหลักฐานครบ |
| T01 | นั่นไม่ใช่แมว · เขามีแมวสามตัว | Local noun overlay รองรับ CLASSIFY− และคง Graph-backed POSSESS · 3 ตัว |
| N01 | เขาได้รถยนต์มาสองตัว · เขามีแมวสามคัน | ไม่มี counted Frame หรือ Grant ที่ classifier ขัดกับ noun class |
| N02 | เขาได้รถยนต์ · เขาไม่ใช่ครู. ผมอ่านปุ้มมา | ACQUIRE ที่มี grounded noun โดยไม่มีจำนวนคงใช้เส้นทาง lexical. Independent partial เก็บ unknown และเผยแพร่เฉพาะ classification |

Lexical category และ semantic concept มาจาก compiler binding. Classification ใช้ grounded complement. Counted THEME ต้องมี classifier compatibility จาก lexical license หรือเส้นทาง anchor ที่ Graph อนุญาตกับ predicate, role และ scope. เมื่อ grounded noun เพิ่มเข้ามา เส้นทาง Graph เดิมที่จำเป็นต้องใช้ยังต้องสร้าง witness จากหลักฐานของตัวเอง. การเพิ่ม noun อย่างเดียวไม่อนุญาต graph-backed classification, classifier ที่ใช้ผิด หรือการขยาย scope.

หลักฐานที่ต้องตรวจคือ exact selected Candidate, CandidateOwner, Frame, lexical path, NounProof และ Publication Grant จาก Analysis เดียวกัน รวมทั้ง A/B และ B/A ที่ผล semantic และสิทธิ์ไม่ขึ้นกับลำดับ snapshot.

## ข้อวินิจฉัยหลังเทียบ Frozen precedence

เก็บ oracle ฉบับแรกด้านบนเพื่ออธิบายผล RED. ข้อกำหนดให้ noun-only overlay คง WordNet proof ของคำนามที่เพิ่ง grounded ใน Q01/T01 ขัดกับ R30 และ R35 ที่ให้ grounded sense มีลำดับก่อน WordNet. การเปิด Graph สำหรับ generic grounded noun ทำให้ R30, R35 และ R36-S1 เปลี่ยนผล. ยึดสัญญาเดิมและคืน Runtime. [R30 Graph contract](thai-pilot-r30-graph-contract.md)

Oracle ของ Resource-only ใช้สามแขน. A คง snapshot เดิม, B1 เติม grounded noun อย่างเดียว, B2 เติม noun เดียวกันพร้อม `IS_A` ไปยัง class ที่ classifier เดิมตรวจได้. Q01 และ T01 ใน B2 ต้องคืนความหมายและจำนวนเดิม พร้อมหลักฐาน `IS_A` และ exact grounded head. A ต้องคง WordNet witness. B1 ไม่สามารถยืนยัน counted Frame. ใน B2 ต้องยืนยัน exact WordNet witness สำหรับ «เขาได้ช้างมาสองตัว». Probe ครั้งแรกพบว่า «เขาได้ลามาสองตัว» กำกวมใน A อยู่แล้ว จึงเก็บเป็น ambiguity control ที่ต้องงดเผยแพร่ Frame. เพิ่ม X03 ที่ใช้ classification และ acquisition คั่นด้วยจุดทั้งสองลำดับ. ทั้งสองกรอบต้องคง predicate, polarity, จำนวนและ owner เดียวกับ selected Candidate. X01/X02 คงขอบเดิม.
