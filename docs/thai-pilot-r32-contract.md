# TASK-022-R32 · Bounded disclosure of partial evidence

ฐานงานคือ R31 บน Branch ล่าสุดที่ Owner ยืนยัน `feat/v0.1-contextual-conversation` และ working tree ที่มีงานเดิม. ตรวจไฟล์จริงและแก้เฉพาะจุด.

## Dependency map ก่อนแก้

| Producer → Consumer | Evidence contract |
| --- | --- |
| Orthography → Lexicon | RAW/NFC, cluster boundaries และ source spans. Grounded bindings เข้า lattice. Recognition-only, WordNet associations และ spelling hints มีระดับหลักฐานต่างกัน. |
| JSONL, concept graph และ WordNet → Grammar | Snapshot เห็น lexical alternatives และ class evidence. Graph edge ต้องผ่าน proof ของ role/anchor. Cache ของ clause อยู่ใน analysis เดียว. |
| Grammar → Arbitration | Candidate เก็บ Frame, Act, Relation, unresolved span/reference, lexical provenance และ proofs. Budget ที่หมดให้ ABSTAIN. |
| Selected candidate → Sufficiency → Planner | Reviewer ตัดสินใจจาก selected candidates. ใช้ clause ที่มีหลักฐานอิสระได้เมื่อทุกทางอ่านที่เลือกเห็นตรงกัน. Scope ที่ไม่ปิดและ uncertainty ยังแสดงใน analysis. |
| Planner/Realizer → Session → Publication | Realize จาก typed evidence. Caller หรือ published context แยกจาก substantive fact. เขียน structured Memory ได้จาก authorized proposal หลัง complete write และ flush. |

## Root cause และ frozen oracle

R31 «ผมไปร้านกาแฟมาเหนื่อยมาก» มี PARTIAL_AFFECT และ unresolved destination แล้ว. ต่อด้วยจุดและ «คุณทำอะไรได้» กลับ UNSUPPORTED เพราะ `_sequence` ยอมใช้ขอบอิสระเฉพาะ PARTIAL_ARGUMENT. ส่วน `independent_clause` กำหนดว่า frames ทุกกรอบต้องเป็นของ focus ทำให้ส่งกรอบปิดไม่ได้เมื่อยังมี affect fragment ที่ปลอดภัยอยู่ข้างกัน. เมื่อสองฝั่งต่างมี argument fragment ที่ Grammar รองรับ ทั้งคู่ถูกทิ้งใน `_sequence`.

1. ที่จุดคั่นเดียว ใช้เฉพาะ clause และ retrospective fragment ที่ Grammar รองรับอยู่แล้ว. เมื่อข้างหนึ่งเป็น PARTIAL_AFFECT ที่มี unresolved reference และอีกข้างปิดได้ เก็บทั้งคู่ ส่งเฉพาะ act/frame ภายในขอบของฝั่งปิดไปตอบเมื่อผู้สมัครที่เลือกเห็นตรงกัน. FRAGMENT affect ไม่ได้ actor/time จากฝั่งปิด และไม่สร้างเหตุหรือลำดับเหตุการณ์.
2. ถ้าทั้งสองข้างเป็น PARTIAL_ARGUMENT ที่มี reference ของตัวเอง ให้เก็บสองช่วงและขอบข้อความ. ถามข้อมูลเพิ่มโดยไม่มี selected fact/answer และไม่มีการผูก references ข้ามข้อ. จำกัดที่จุดเดียว. Quote, conditional, contrast, ช่องว่างทั่วไป และ token ที่ใกล้เคียงยังใช้ guard เดิม.
3. ใช้ทั้งสองลำดับ clause และ transfer ข้าม capability, FEEL และ counted possession. ตรวจเวลา ผู้ครอบครอง ปฏิเสธ modality ระดับ จำนวน หน่วย และ span. คง AMBIGUOUS เมื่อคนละผู้กระทำ และ ABSTAIN เมื่อการค้นหายังไม่ครบ. ทดสอบ Planner ด้วย typed evidence แยกจากข้อความจริง.
4. Resource-only A/B เพิ่ม subtype เครื่องดื่มพร้อม IS_A ใน snapshot ชั่วคราว. เมื่อ Grammar ใช้ proof ได้ รายงานส่วนปิดยังตอบได้แม้ส่วนอิสระอีกด้าน partial. ตรวจจำนวน หน่วย และ class proof. ใช้คำอ้างและ wrong classifier เป็นตัวควบคุม. ตรวจว่า snapshot เดิมวิเคราะห์เหมือนเดิมหลัง A/B.
5. ข้อความที่เผยแพร่ตรงกับ plan ที่เลือก. ผลความเข้าใจบางส่วนไม่มีสิทธิ์เปลี่ยน Memory และ unconfirmed publication ไม่ทำ SET สำเร็จ.

การรัน RED แรกพบว่า fixture A/B หมดงบเมื่อประกอบทั้งสองส่วน. ก่อนเปลี่ยน Runtime จึงเพิ่ม `max_paths=1024` ให้เท่ากันทั้ง A, B และ controls. Trace รอบถัดมายืนยันว่าคอขวดจริงมาจาก ORTHOGRAPHY ไม่ใช่จำนวน lexical paths จึงตั้ง `max_spelling_steps=65536` เฉพาะ fixture A/B และตรวจว่า default ยัง ABSTAIN. Expected semantic outcomes และงบ default ของ Runtime คงเดิม.

เพิ่ม control หลังพบว่ากรอบอารมณ์ที่คงอยู่ทำให้ branch ถามตัวอ้างของ Planner เห็นสอง frames และหลุดไปคำถามทั่วไปเกี่ยวกับวลี (CLARIFY_PHRASE). หากทุกทางอ่านมี focus เดียวกันและ frame ของ focus ต่างเฉพาะ ADDRESSEE/THIRD_PARTY ให้ถามตัวอ้างเท่านั้น. ยังคงสอง candidates และ AMBIGUOUS.

## Fresh exploratory oracle หลังตรึง Runtime

| Input | Expected outcome |
| --- | --- |
| เขาไปร้อยเอ็ดมาสนุกมาก. เมื่อวานฉันไม่ได้อ่านหนังสือ | PARTIAL, negative timed READ ในคำตอบ |
| เมื่อกี้เขาเหงามาก. ผมไปห้างมาสนุกมาก | PARTIAL, FEEL ที่มีหลักฐานเวลาของตัวเอง |
| ฉันมีแก้วเก่าของเพื่อนสามใบ. ฉันไปห้างมาเหนื่อยมาก | PARTIAL, จำนวนและผู้ครอบครองครบในคำตอบ |
| ฉันไปห้างมา. ผมไปร้อยเอ็ดมา | PARTIAL, retained references 2 และถามชี้แจง |
| ผมไปร้อยเอ็ดมา เมื่อวานเขาเศร้ามาก | UNSUPPORTED ตามข้อจำกัดขอบและ affect sense |
| ผมไปร้านกาแฟมาแล้วเหนื่อยมาก | UNSUPPORTED ตามข้อจำกัด temporal fragment |
| ผมมีหนังสือใหม่ 2 เล่ม แต่จำไม่ได้ว่าเล่มไหนเป็นของใคร | UNSUPPORTED ในกรอบ ownership ที่ยังไม่ปิด |
| ผมไปห้างมาสนุกมาก. คุณทำอะไรได้ | ABSTAIN เมื่อ max_paths=1 และไม่มี frame |

PyBot `clause.shape` ใช้ขอบ clause เพื่อกู้เป้าหมายที่มีหลักฐานและรักษาการอ่านที่แข็งแรงกว่าไว้. งานศึกษาขอบอนุประโยคในภาษาไทยชี้ว่าการวางติดกันให้นัยได้หลายแบบ. Pilot จึงใช้ single explicit period และ constituent ที่มี license อยู่แล้ว. ไม่ใช้ heuristic เว้นวรรคหรือตัด substring เป็นคำตอบ. แนวนี้ใช้ representation และงบเดิมและไม่ขยาย public API หรือ authorization. [Pinned PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py) · [Thai Universal Dependencies study](https://aclanthology.org/2025.tacl-1.18/)
