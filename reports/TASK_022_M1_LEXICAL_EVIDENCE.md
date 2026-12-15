# TASK-022 · Milestone 1 Lexical Evidence Preservation

**OPEN · Experimental Thai Pilot Track B · รอ Owner Verification และ Independent Review**

`feat/v0.1-contextual-conversation`

## ผลจาก Public Session

[Before · 25 Turn](TASK_022_M1_LEXICAL_BEFORE.json) · [After · 25 Turn คู่เดิม](TASK_022_M1_LEXICAL_AFTER.json) · [ฐาน H-199](TASK_022_TRACK_B_FAILURE_AUDIT.md)

Replay ผ่าน `experimental_context.new_session` และ `step` โดยส่งผลเข้า sink จริง. JSON เก็บ Input, actual response, lexical edges, exact paths ที่ Grammar ได้รับ, selected Frames, search และ failure evidence. Before ใช้ Runtime เดิมก่อนแก้และมีรูปแบบผลเดิม. After เพิ่ม `resource_boundaries` สำหรับขอบคำจากทรัพยากร.

| Input หรือชุดเทียบ | ก่อนพัฒนา | หลังพัฒนา |
| --- | --- | --- |
| «หมา», «หมาผม», «พาหมา» | ทาง exact มี `ห + มา` และไม่มี edge «หมา» | Grammar ได้ทางเลือก «หมา» [0,3), [0,3), [2,5) ตามลำดับ พร้อมทางแข่งขันเดิม. ทั้งสามยัง `UNSUPPORTED` ในกรอบ fragment |
| «โรงเรียน», «ห้าง», «ขนมหวาน» | ทาง exact ใช้ `โร + ง + เรียน`, `ห้า + ง` และ `ขนม + tail UNKNOWN` | Grammar ได้ exact resource boundaries [0,8), [0,4), [0,7). ทั้งสามยัง `UNSUPPORTED` เมื่อส่งคำเดี่ยว. «ห้า» ใน lattice เป็นทางแข่งขันและไม่มี Quantity Frame |
| «ผมชอบหมา» | `UNSUPPORTED` · «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `SUPPORTED` · «เข้าใจครับ เรื่องที่ชอบคือหมา». Selected Frame เป็น `PREFER / SPEAKER / หมา / PREFERRED` จาก role proof ของ WordNet dog sense |
| «ฉันชอบกระต่าย», «ฉันชอบแมว», «ผมไม่ชอบเต่า», «ผมชอบปลาวาฬ» | ทั้ง 4 เป็น `UNSUPPORTED` | ทั้ง 4 ได้ preference Frame และคำตอบตามกรอบเดิม. แมวและเต่ารักษา 2 synsets ต่อคำในกลุ่ม proof. เต่าได้ `NEGATIVE` และคำตอบจริง «เข้าใจครับ ข้อความนี้ปฏิเสธเรื่องเต่า» |
| «ผมชอบม้า» และ «ผมชอบตะพาบ» | `UNSUPPORTED` | คง `UNSUPPORTED`. ม้ามีหลาย sense ที่ยังรวมเป็น class เดียวไม่ได้. ตะพาบไม่มี WordNet noun proof ใน snapshot ที่ใช้ |
| «ผมชอบชา» และ «ผมชอบกินขนม» | Exact preference reading | Exact Frame และคำตอบเดิม. รอบกู้ขอบคำไม่เข้าสู่เส้นทางนี้ |

### ประโยคที่ยังตอบเหมือนเดิม

| Input | Failure point หลังเก็บขอบคำ |
| --- | --- |
| «ผมชอบเลี้ยงหมา» | ขอบ «เลี้ยง» และ «หมา» มีใน trace. ยังไม่มี licensed predicate/theme ของกิจกรรมเลี้ยงสัตว์ |
| «วันนี้หมาผมป่วย» | ขอบนามและคำบอกสภาวะไปถึง Grammar. ยังไม่มี admitted reading ที่ผูก possessor กับ predicate สภาวะ |
| «ผมต้องไปพาหมาไปหาหมอ» | ขอบ «พา», «หมา» และ operand ที่พบใน resources ถูกเก็บแยก. ยังไม่มี licensed argument/serial-verb composition |
| «ผมไปโรงเรียนไม่ได้» | exact span «โรงเรียน» มาถึง Grammar. `MOVE` ยังขาด place witness ที่เข้ากับ anchor และ suffix «ไม่ได้» ยังขาด construction ตาม H-199 |
| «ผมชอบกินขนมหวาน» | ขอบ «ขนมหวาน» และ synsets อยู่ใน trace. กราฟยังไม่ออก `FOOD` witness ภายใต้ anchor เดิม. ยังไม่มี admitted activity preference |

สถานะของทุกแถวในตารางนี้เป็น `UNSUPPORTED` ทั้งสองรอบ โดยยังตอบ fallback เดิม. ตลอด 25 paired turns คำตอบเปลี่ยนจริง 5 Turn และทั้ง 5 มี selected preference Frame. กรณีอื่นได้หลักฐานขอบคำเพิ่มเท่าที่ปรากฏใน trace. ผลนี้วัดกับชุดที่กำหนดและยังไม่มีผล Human Evaluation.

## Root Cause และ Runtime Diff

ขั้นเดิมให้ compiled lexical senses เข้า lattice ส่วน Word List และ WordNet recognition มาหลังการค้น Semantic Candidate. จึงเกิดทาง `ห + มา` ทั้งที่ทรัพยากรเดิมมี «หมา». ขั้นเสริมเปิดใน Track B หลังการค้นเดิมไม่มี admitted reading และพบช่วงไม่รู้จัก. Word List และ WordNet ออก exact written-unit spans พร้อม RAW/NFC mapping. Grammar เห็นแขนงเหล่านี้กับทางเดิมโดยยังไม่ใช้ recognition เป็น noun license. `Analysis.resource_boundaries` เปิดหลักฐานเสริมให้แยกจาก diagnostic OOV เดิม.

การตอบ preference ใช้ grounded `PREFER` และ exact WordNet noun senses ที่ตรวจ ANIMAL taxonomy ได้ทุก sense ในช่วงที่ผูก. ใช้ Graph Admission และ Construction Evidence เดิมเพื่อตรวจเจ้าของ lexical path, role และ Frame ก่อนให้สิทธิ์เผยแพร่. กลุ่ม sense ที่เห็นพ้องกันใน Proposition คง proof ของแต่ละ reading. Lexical supplements ใช้งบจำกัด. หากค้นขอบคำไม่ครบ เก็บสิ่งที่พบและคงผลเดิม. ถ้าค้น role proof ที่เริ่มแล้วหมดงบ ผลยังเข้า gate `ABSTAIN` เดิม. [Runtime contract](../docs/task-022-lexical-evidence-milestone1.md) · [Runtime diff](TASK_022_M1_LEXICAL_RUNTIME.diff)

## Transfer, Regression และ Integrity

- Boundary coverage ได้ 6/6 กรณี และตรวจช่องทาง Grammar จริงโดยสังเกต args ตอน Public Session เรียก `parse`. เทียบคำตอบหลักซ้ำผ่าน Public Session ปกติ.
- Transfer ข้ามกลุ่มสัตว์ได้ 4/4 ในกลุ่มที่ระบุ. 2 controls ที่ขาดหรือมี competing sense คง verdict เดิม. การใช้ «ดิฉัน» ตัดออกจาก transfer oracle ก่อนแก้ Runtime หลัง grounded control «ดิฉันชอบชา» ยืนยันช่องว่าง pronoun ในฐานเดิม. RED ฉบับแรกยังเก็บไว้.
- Resource A/B ตรึง Runtime และเพิ่มเฉพาะรายการ «กรอมชล» ใน Word List ใน RAM. B มี exact edge [0,6) ถึง Grammar. A ไม่มี edge นั้น. ทั้งคู่คง `UNSUPPORTED` และ Store ว่าง. การทดลองนี้ยืนยัน resource-driven boundary และไม่ได้ใช้เป็น held-out.
- Ownership control พบว่า graph witness ที่มีอยู่ในรอบพัฒนาแรกยังอาจถูกผูก Frame ที่เปลี่ยน Actor. แก้ด้วย exact construction claim แล้ว control ปฏิเสธ Candidate. [Authority RED](TASK_022_M1_LEXICAL_AUTHORITY_RED.txt)
- คง Source/Expected Results ของ Frozen tests, bundled resources, datasets และ CI. ผลรอบพัฒนากลางเคยรบกวน exact Analysis และ Typed Memory เมื่อขั้นเสริมแทน verdict เดิม. การเก็บ boundary evidence แยกจาก published result และการคง verdict เดิมเมื่อ supplemental search หมดงบแก้ผลกระทบเหล่านี้. [Intermediate exact-ID results](TASK_022_M1_LEXICAL_REGRESSION_INTERMEDIATE.json)

| คำสั่งบน CPython 3.14.8 / Darwin arm64 | Exit | ผล |
| --- | ---: | --- |
| `python3 -B -m tests.test_task_022_lexical_evidence --replay` | 0 ก่อนและหลัง | 25 paired turns พร้อม sink output และ paths |
| `python3 -B -m unittest tests.test_task_022_lexical_evidence` ก่อนแก้ Runtime | 1 | 5 methods. 6 boundary failures และ 5 errors จาก Frame ที่ยังไม่มี. [RED](TASK_022_M1_LEXICAL_RED.txt) · [Initial RED](TASK_022_M1_LEXICAL_RED_INITIAL.txt) |
| `python3 -B -m unittest tests.test_task_022_lexical_evidence tests.test_task_022_session_memory tests.test_task_022_multi_topic tests.test_owner_human_evaluation_r2 tests.test_thai_pilot_graph_proof_ownership tests.test_structured_memory_r21 tests.test_thai_pilot_r22` | 0 | 60 pass, 0 fail, 0 skip |
| Broad ผ่าน `python3 -B -` และ `unittest` เทียบ H-199 | 1 | 950 methods. `EXISTING_PASS=928`, `BASELINE_RED=19` methods, `RESOLVED_FAILURE=0`, `NEW_REGRESSION=0`. มี 45 failure callbacks และ 12 skip callbacks ตรงฐานทุก ID |
| Track B interactive smoke ผ่าน pipe | 0 | «ห้าง» แสดงขอบคำเต็มร่วมกับทาง «ห้า». «ฉันชอบสุนัข» ได้คำตอบตรงและ role proofs. สลับไปเรื่องเหนื่อยแล้วกลับมาบอกความชอบเชิงลบได้ |

Broad เทียบชุดเดิมที่ยกเว้น `test_development_runner` ซึ่งเรียก Git และ suite multi-topic ที่รันแยก. Suite milestone ใหม่รันแยกใน focused. [Final regression IDs](TASK_022_M1_LEXICAL_REGRESSION.json) · [SHA-256 และ Change Integrity](TASK_022_M1_LEXICAL_SHA256.json)

### Documentation Consistency และ Architecture Diagram Review

ตรวจ README, DESIGN, สัญญา และคู่มือรันเทียบกับ Public Session. ตรวจ relative links/anchors 557 จุด และ trailing whitespace ในเอกสาร 5 ไฟล์ ได้ Exit 0. ทวนทิศทางและขอบของ Mermaid แบบ static ทั้ง README (41 declarations, 65 links) และ DESIGN (31 declarations, 56 links). เส้นทางเสริมเข้า Grammar และ Graph ตามซอร์ส. Compile ผ่าน 62 Python files. `python3.14 -B -m pip check` คืน `No broken requirements found`. Mermaid renderer ยัง `NOT_TESTED`.

## Owner Interactive Evaluation

```bash
python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 B
```

พิมพ์ข้อความของ Owner เองได้ต่อเนื่อง. เปลี่ยนหัวข้อหรือใช้ภาษาพูดได้ตามที่ต้องการตรวจ. `RESPONSE` แสดงคำตอบจริง และ `DELIVERED` แสดงข้อความที่ถึง sink. `LEXICAL.resource_boundaries` ให้แหล่งและพิกัด ส่วน `LEXICAL.role_proofs` แสดง lexical role ที่ผ่านพร้อม synset. `UNKNOWN` ยังเป็น diagnostic ของทางอ่านหลัก. `:summary` ทวนผลใน RAM, `:reset` ล้าง Session และ `:quit` ออก. Smoke test ที่รันใช้ข้อความควบคุมเพื่อยืนยันการทำงานของ Runner. Owner Human Evaluation และ held-out ยัง `NOT_TESTED`.

## ขอบที่ยังเหลือ

ขั้นเสริมทำงานใน Experimental Track B เมื่อทางอ่านเดิมยังไม่มี Candidate ที่ใช้ได้. ช่วง OPAQUE/NAME และข้อความมี quote ใช้เส้นทางที่คง guards เดิม. การปรับ Meaning ของ Negation, cross-turn event projection, capability Actor และ lexical roles นอก preference ยังอยู่นอก Milestone นี้. คำตอบเชิงลบยังใช้ข้อความเดิมของ Planner ซึ่งสื่อความปฏิเสธได้แต่ยังฟังเป็นภาษาระบบ. Owner Full Suite, Remote CI, Linux/Windows, Owner Human Evaluation และ Independent Review ยังรอตรวจ. TASK-022 คง OPEN.
