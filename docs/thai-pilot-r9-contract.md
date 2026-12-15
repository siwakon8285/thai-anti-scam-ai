# TASK-022-R9 · Experimental spelling-aware interpretation contract

## Behavioral specification ก่อน Implementation

- วิเคราะห์ข้อความเดิมแบบ R8 ก่อน ผล SUPPORTED หรือ AMBIGUOUS ที่มีหลักฐานครบมีสิทธิ์ก่อน spelling edits. เก็บ PARTIAL เดิมเมื่อหาคำอ่านที่ครบกว่าไม่ได้. คง RAW/NFC และ edge เดิมในการตรวจสอบ. ใช้ candidate จาก project lexicon เท่านั้น.
- เสนอ insertion, deletion, substitution, adjacent transposition และช่องว่างภายในคำจากตำแหน่งที่มี UNKNOWN บน exact path. หนึ่ง edit ต่อ lexical edge และประกอบหลาย edge ต่อ Turn ได้. ใช้ขอบ written cluster ของ Pilot และเก็บพิกัด operation เป็น half-open NFC พร้อม RAW mapping จาก span เดิม. พิกัด insertion เป็นช่วงว่างและ RAW span เป็น null. ต้นฉบับอยู่ใน RAW/NFC view ตลอด.
- รูปแปรที่มีหลักฐานด้าน register/degree อยู่ใน lexicon หรือกลไก repetition แยกจาก spelling edits. «หวัดดีคับ» เป็น GREET, «วันนี๊เหนื่อยมากกก» รักษา PRESENT/HIGH และ expressive, «ผ่านแร้ว» เป็น OUTCOME/PASS/COMPLETED โดยยังไม่ระบุเหตุการณ์, «ทำไรอะ» เป็น REQUEST_INFO, «โอเคปะ» เป็น CONFIRM, «เออๆเจอกัน» และ «พอละ» คง ambiguity, «ขี้เกียจว่ะ» คง CASUAL.
- ชื่อ เลข รหัส รวมถึง polarity/modality/time/question/owner cues ที่อ่านได้เป็นข้อมูลป้องกันการแก้. ไม่สร้าง operator เหล่านี้ผ่าน edit. ไม่มี NameFact หรือการอนุญาต state update. เก็บความต่างของ ข่าว/ข้าว เหงา/เหงื่อ ไกล/ใกล้ และ ไม่/ไหม. ข้อความที่ไม่มีหลักฐานพอคง UNSUPPORTED หรือ PARTIAL. หาก grammar ให้ความหมายแข่งกันและหลักฐานแยกไม่ได้ ให้ AMBIGUOUS โดยแสดงเฉพาะส่วนร่วม.
- `Analysis.spelling` เป็น tuple ของ proposals. แต่ละรายการมี `surface`, `canonical`, `source`, `kind`, `concept`, `evidence`, `edit`, `decision`, `rules`. `edit` มี `operation`, `evidence`, `before`, `after`. สถานะ ACCEPTED คือใช้ในคำอ่านที่เลือกครบ, COMPETING คือใช้ในคำอ่านครบที่ยังแข่งขัน, REJECTED คือไม่ผ่าน grammar/semantic guards สำหรับคำอ่านครบ. `rules` อ้างกฎของคำอ่านที่ผ่าน. ไม่มี probability.
- `Budget.max_spelling_steps` จำกัดงานค้นและขยาย candidate. งบเดิมของ edges, paths และ composition ยังใช้. ถ้างบตัด enumeration ให้ ABSTAIN / CAPACITY_LIMIT โดยไม่เผยแพร่ winning frames หรือ spelling edits. การแก้รูปสะกดไม่มีสิทธิ์ทำให้เกิดการผูก Turn เดิมผ่าน ContextCue.
- Interactive inspector แสดงหลักฐานใน JSON แต่ละบรรทัด standalone และไม่มี transcript/telemetry. Owner evaluator protocol 2 คง scoring เดิม. Protocol 3 แบบ opt-in เพิ่ม gold accepted edits (NFC spans/canonical), การนับ overcorrection สำหรับ gold ว่าง และ semantic field/structure counts แบบ aggregate. Owner ยังคงตรึงชุดนอก workspace ของ Agent.

[Independent development oracle](../tests/thai_pilot_r9_oracle.py) แยก expected candidate กับ typed interpretation. ข้อความเป็นตัวอย่างสมมติ ตรวจตามคำอ่านที่มีหลักฐานในบริบทและเก็บผล fresh หลังตรึง Runtime แยกต่างหาก.

## Inspection และ Owner evaluation

`Candidate.spelling_variants` อ้างดัชนีศูนย์ฐานของ `Analysis.spelling` ตามแต่ละชุด edit ที่ให้ความหมายเดียวกัน เมื่อมีคำอ่านความหมายเดียว แต่ใช้ชุด edit ต่างกัน จะยืนยันเฉพาะ edit ที่ทุกทางอ่านใช้ร่วมกัน การเสนอ edit ที่เข้ากับบางคำอ่านครบจะแสดงเป็น COMPETING เมื่อยังแยกทางเลือกนั้นไม่ได้ REJECTED หมายถึงไม่มีคำอ่านครบที่ใช้ข้อเสนอนั้น หลักฐาน grammar ใช้ชนิดคำ ความสัมพันธ์ของ predicate กับ arguments, scope และกฎจำเพาะของ construction

Owner ใช้คำสั่งเดิมสำหรับ protocol 2 ส่วน protocol 3 เพิ่มช่องวัดโดยใช้เกณฑ์ R8 เดิม [เกณฑ์ R8](thai-pilot-r8-contract.md#เกณฑ์ก่อน-independent-evaluation)

```bash
python3 -B -m experiments.thai_pilot.evaluate --protocol 3 /owner/local/sealed.jsonl
```

ตัวอย่างสมมติที่มีช่วง NFC `[0, 3)`

```json
{"slice":"A","turns":[{"text":"สอปมา","status":"SUPPORTED","frames":[{"concept":"EXAM","aspect":"PRIOR"}],"acts":["SHARE"],"spelling":[{"start":0,"end":3,"canonical":"สอบ"}]}]}
```

ใช้ `"spelling":[]` สำหรับ negative control และละ key เมื่อ Turn นั้นไม่มี gold spelling จัดรายการตามพิกัดและเก็บช่วงไม่ทับกัน การรายงานแยก Turn totals, exact turns, gold/accepted/correct/missing/unexpected edits และ overcorrected negative-control turns เฉพาะที่มี gold ฟิลด์ความหมายเทียบ frame, relation และ act ตามลำดับและ antecedent แบบตรงค่า แสดง correct, wrong, missing และจำนวนโครงสร้างเกินแยกจาก Critical fields เดิม ผลกลไกใช้คัดกรณีให้ Owner ตรวจ false interpretation ตามเกณฑ์มนุษย์ Output รวมเฉพาะตัวเลขต่อ slice, เวอร์ชัน และ digest ใช้ชุด sealed ที่ Owner ตรึงภายนอก workspace ของ Agent ตามเดิม
