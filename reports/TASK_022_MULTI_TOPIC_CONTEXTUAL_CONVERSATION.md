# TASK-022 · Multi-topic Contextual Conversation

**OPEN · รอ Owner Verification และ Independent Review**

`feat/v0.1-contextual-conversation` · Experimental Thai Pilot Track B

## Public Session ก่อนและหลัง

[ก่อนพัฒนา 40 Turn](TASK_022_MULTI_TOPIC_PUBLIC_BEFORE.json) · [หลังพัฒนา 40 Turn คู่เดิม](TASK_022_MULTI_TOPIC_PUBLIC_AFTER.json) · [Semantic Memory baseline รอบ H-197](TASK_022_END_TO_END_SESSION_MEMORY.md)

แต่ละกลุ่มเริ่มด้วย `new_session()` แล้วใช้ state จาก `step()` ต่อจนครบ. ไฟล์มี Input, Actual Response, sink output, strategy, admission, antecedent, retrieved facts และ Store ของทุก Turn. ทั้งห้ากลุ่มใช้ข้อความสมมติชุดเดียวกันก่อน–หลัง.

| กลุ่ม | พฤติกรรมที่เห็นจากคำตอบจริงหลังพัฒนา |
| --- | --- |
| Project Continuity · 6 Turn | «ใช้ Python» เดิมตอบ «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» ตอนนี้ตอบ «เข้าใจครับ ใช้ Python». เมื่อสรุปได้ «โครงการ AI ภาษาไทย คุณบอกว่าใช้ Python และอยากให้ทีมเอาไปพัฒนาต่อ และติดตั้งง่ายครับ» จาก t1–t4. ถามหาแผนต่อได้ «คุณยังไม่ได้บอกแผนของโครงการนี้ครับ» |
| Multi-topic · 9 Turn | หลังคุยเรื่องความเหนื่อย «กลับมาเรื่องเดิม» ถาม «หมายถึงโครงการสวนดาดฟ้า หรือ ทางเดินครับ?» เมื่อตอบ «ทางเดิน» แล้วถาม «เรื่องนั้นมีเป้าหมายอะไร» ได้ «เป้าหมายที่บอกไว้คือเพิ่มร่มเงาครับ». Pending อยู่ t7, Topic ที่เลือกอยู่ t8 และ Goal มาจาก t2 |
| Cross-turn Reference · 7 Turn | «ตัวแรกมีแผนอะไร» คืน «แผนที่บอกไว้คือเปิดวันเสาร์ครับ» จากหัวข้อที่เปิด t1 แม้แผนล่าสุดอยู่ t2. «แผนที่คุยกันคืออะไร» สืบ Focus ที่เพิ่งยืนยัน. เมื่อเปิดสนามเด็กเล่น «มันมีแผนอะไร» อ่านแผนทาสีรั้ว. «แล้วอันนี้ล่ะ» ยังขาด slot จึงถามว่าต้องการถามเรื่องไหนหรือส่วนไหน |
| Topic Switching and Return · 9 Turn | หลังบอกชื่อ «ใช้ Rust» ถาม «หมายถึงโครงการไหนครับ?» และไม่เขียนทับวิธีทำ. «กลับมาเรื่องเดิม» ผูกแผนที่ชุมชน. «มันใช้อะไร» ตอบ «วิธีทำที่บอกไว้คือกระดาษครับ». เมื่อมีรายงานเหตุการณ์ ระบบอ่าน «คุณเล่าไว้ว่า…» ภายใต้หัวข้อเดิม |
| Correction and Context Update · 9 Turn | «เป้าหมายคือปลูกมะม่วง» ส่ง conflict และคงค่ากล้วย. «เปลี่ยนเป้าหมายเป็นปลูกมะม่วง» ตอบ «แก้เป้าหมายเป็นปลูกมะม่วงแล้วครับ». คำถามปัจจุบันคืนมะม่วง ส่วน «เป้าหมายของเดิมก่อนแก้คืออะไร» คืน «เป้าหมายก่อนแก้คือปลูกกล้วยครับ». โครงการห้องเรียนยังตอบ «เป้าหมายที่บอกไว้คือเพิ่มที่นั่งครับ» |

## Architecture Impact Matrix

| ขั้น | ช่องว่างจาก H-197 | Runtime หลังพัฒนา |
| --- | --- | --- |
| Input | Public Session รับทีละ Turn | ใช้ `step()`, TurnKey และ receipt เดิม |
| Normalization | RAW/NFC spans ใช้ได้ แต่ตัวอ้างยังเป็นข้อความ | ใช้ TextView เดิมและ canonical layout ของ project label. Source เก็บ spans จากข้อความจริง |
| Lexical Analysis | «มัน» และ «ตัวแรก» ไม่มีสิทธิ์เลือก project จาก lattice เพียงอย่างเดียว | Construction ใช้กลุ่ม lexical cues และชนิดช่องคำถาม. Native lattice และ budget คงเดิม |
| Grammar | Route เดิมอ่าน named goal และตัวอ้าง goal ในขอบแคบ | Project grammar ประกอบ operation, topic/ref, slot และ value แยกกัน |
| Semantic Frame | «ใช้ Python» ไม่มี project identity จาก Turn เดียว | Typed Memory Reading เก็บ role/slot และ modality. กรณีละตัวอ้างต้อง resolve ก่อนเสนอค่า |
| Candidate Admission | Native Candidate Grant ตรวจผลอ่านของ Analysis | Native route ใช้ gate เดิม. Typed project route ตรวจ current spans, scope และชนิด operand ก่อนส่ง reducer. `ABSTAIN` ปิด route นี้ |
| Discourse Context | `_next_session` สร้าง snapshot ใหม่และเสีย Focus เมื่อสลับเรื่อง | Focus เดิมถือ active revision. ดัชนีที่ bounded เก็บ identity, label และ Source ของการเปิดหัวข้อที่เผยแพร่แล้ว |
| Session Memory Retrieval | ค้นทีละ predicate. Topic lookup ผูกกับ Goal | อ่าน slots ของโครงการเดียวผ่าน Store เดิม. Summary จำกัดสูงสุด 8 records. ประวัติอ่านตาม `prior_origin` ที่ยังเก็บอยู่ |
| Reference Resolution | `_memory_decision` ต้องให้ predicate ของ Focus ตรงคำถาม | Resolver ตรวจ topic compatibility, explicit mention, active revision, ordinal หรือ return cue. คำตอบชี้แจงต้องตรงกับ project ที่มีหลักฐาน |
| Dialogue Planning | Planner รับผลอ่านช่องเดียว | Planner รับ selected revision และ binding outcome. แยกถามตัวอ้าง, ไม่มี slot, สรุป และย้อน revision |
| Response Realization | ตอบทีละค่า | Realize typed slot พร้อม modality. ความต้องการใช้ «อยากให้» และเหตุการณ์ที่ผู้ใช้รายงานใช้ «คุณเล่าไว้ว่า» |
| Session Update | Receipt อนุญาตเขียน Memory. ข้อมูลการเปิดหัวข้อหายเมื่อออกเรื่อง | commit ก่อน update Focus/Topic metadata ตาม receipt. Reset/Close ล้าง context, Store และประวัติ |

## Root Cause และ Runtime Diff

ต้นเหตุหลักอยู่ที่ `experimental_context._next_session` และ `_memory_decision`. Focus เดิมเป็น pointer ไปยัง fact เพียงช่องเดียว. เมื่อเปลี่ยนเรื่องจึงขาดหลักฐานแยก project ที่พักไว้ และช่องใหม่อย่าง Method ผูกกับ Goal เดิมไม่ได้. `memory_language._semantic_reading` ไม่มีโครงให้ตัวอ้างกับช่องข้อมูลแยกกัน.

`memory_language.py` ประกอบ project constructions และ typed slots. `experimental_context.py` ขยาย Focus เดิมและผูกตัวอ้างก่อนอ่านค่า. `structured_memory.py` เพิ่ม slot types, INTENT membership และ Source antecedent ให้ reducer เดิม. ค่าที่ผู้พูดให้ระหว่างบทสนทนาใช้ `DISCOURSE`. `planner.py` เรียบเรียงจากผล binding และ retrieval. Track B แสดง basis และ Source Turn/revision ของค่าที่อ่าน. [Runtime diff](TASK_022_MULTI_TOPIC_RUNTIME.diff) · [Discourse และ Reference Contract](../docs/task-022-multi-topic-contract.md)

อ่าน `references.resolve` และ `topics.py` ของ PyBot ที่ revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ผ่าน HTTPS. Reference ใช้ข้อมูลจากข้อความก่อนหน้าและยอมให้ตัวอ้างว่าง. Topic ใช้คำบ่งชี้ร่วมกับคะแนนและตำแหน่งคำ. งาน discourse ของ Grosz และ Sidner ให้กรอบแยกลำดับข้อความออกจาก Focus. งาน corpus ภาษาไทยพบตัวอ้างหลายรูป รวมการละประธานและ demonstrative. รอบนี้เลือกใช้ bound focus ร่วมกับ cue ของผู้พูด. วิธีเลือกด้วย Turn ล่าสุดอย่างเดียวไม่ครอบ interruption ใน Public replay. Transcript memory เพิ่มพื้นที่เก็บและปริมาณข้อมูลที่ต้องตรวจสิทธิ์. ดัชนีแบบมีเพดานเก็บเฉพาะหลักฐานที่ใช้ผูกหัวข้อ และทวนข้อมูลกับ Store เดิม. [PyBot resolver](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py#L391) · [PyBot topics](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/topics.py#L1) · [Discourse structure](https://aclanthology.org/J86-3001/) · [Thai anaphora corpus study](https://www.sciencedirect.com/org/science/article/pii/S0859992024000010)

## Generalization และ Integrity

- **Composition** 2 permutations ของ Method, Intent และ Opinion ให้ชุด typed values เท่ากัน ครอบคลุม explicit/ละประธาน รูปเขียน «โปรเจค» และช่องว่างต่างกัน. การสลับลำดับเปิดโครงการ 2 แบบ สลับผลของ «ตัวแรก» และ «ตัวที่สอง» ตามลำดับที่มีหลักฐาน.
- **Negative controls** Foreign actor และการสะกดนอก lexical variants 2 กรณีทำให้ไม่เกิด project record. 10 ข้อความทดสอบคำถาม คำสมมติ conjunction และ scope ของผู้พูดไม่เพิ่มค่าผิด. เมื่อคำถามชี้แจงกำลังค้าง การเปลี่ยนไปพูดเรื่องความเหนื่อยยังได้คำตอบเรื่องความเหนื่อย.
- **State integrity** Failed sink ไม่ก่อ project/pending. Session ใหม่และ Reset คืนผล unbound แม้ใช้ Public ID เดิม. การแทน Store ข้าม instance ถูกปฏิเสธ. เพดาน 2 records ทดสอบ capacity, correction และ eviction. เมื่อ immediate predecessor ถูกทิ้ง คำถามเชิงประวัติคืน `UNKNOWN`. โครงการอื่นและลำดับการเปิดหัวข้อคงอยู่.

| คำสั่งตรวจบน CPython 3.14.8 · Darwin arm64 | Exit | ผล |
| --- | --- | --- |
| `python3 -B -m tests.test_task_022_multi_topic --replay` ก่อนและหลัง | 0 ทั้งสองรอบ | 40 คู่ Turn ในห้ากลุ่ม |
| `python3 -B -m unittest tests.test_task_022_multi_topic` ก่อนแก้ Runtime | 1 | 6 methods, 35 failure callbacks. [RED](TASK_022_MULTI_TOPIC_RED.txt) |
| 2 suites ย่อยผ่าน `python3 -B -m unittest` ก่อนแก้ scope และ continuity | 1 ทั้งสองรอบ | 6 failure callbacks ใน scope และ 2 ใน continuity. [Scope RED](TASK_022_MULTI_TOPIC_SCOPE_RED.txt) · [Continuity RED](TASK_022_MULTI_TOPIC_CONTINUITY_RED.txt) |
| `python3 -B -m unittest tests.test_task_022_multi_topic tests.test_task_022_session_memory tests.test_owner_human_evaluation_r2 tests.test_thai_pilot_r22 tests.test_structured_memory_r21 tests.test_thai_pilot_r30_integration` | 0 | 52 pass, 0 fail, 0 skip |
| Broad ผ่าน `python3 -B -` และ `unittest` ใช้ `tests/test_*.py` ยกเว้น `test_development_runner` ที่เรียก Git และ suite ใหม่ที่ตรวจแยก | 1 ทั้งสองรอบ | 950 methods. `EXISTING_PASS=928`, `BASELINE_RED=19` methods, `RESOLVED_FAILURE=0`, `NEW_REGRESSION=0`. 3 method skips และ 9 subtest skips คงเดิม. เทียบ method/subtest IDs ตรงกันทุกสถานะ |

[Regression before](TASK_022_MULTI_TOPIC_REGRESSION_BEFORE.json) · [Regression after](TASK_022_MULTI_TOPIC_REGRESSION_AFTER.json) · [SHA-256 และ Change Integrity](TASK_022_MULTI_TOPIC_SHA256.json)

## Owner Interactive Evaluation

รันจากรากโครงการด้วย CPython 3.14.8.

```bash
python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 B
```

เปิดโครงการสมมติสองเรื่องแล้วสลับไปหัวข้อส่วนตัว. ลองกลับโดยไม่บอกชื่อก่อน แล้วเลือกชื่อในคำตอบถัดไป. เพิ่มรายละเอียด ลองให้ค่าขัดกัน แล้วออกคำสั่งแก้และถามค่าก่อนแก้. ใช้ `:fail-next` ดูผลเมื่อคำตอบไม่ถึง sink และใช้ `:reset` หรือ `:new` ตรวจ isolation. เทียบ `CONTEXT` ซึ่งเป็น Turn ของตัวอ้าง กับ `MEMORY.sources` ซึ่งเป็น Source Turn และ revision ของค่าที่ตอบ. `:summary` แสดงผลที่อยู่ใน RAM และ `:quit` ออกจากโปรแกรม.

Smoke test ของ Track B และ Pilot `--multi-turn` ผ่าน Exit 0. Track B สรุปค่าจาก t1–t3 และแสดงหลักฐานแยกจาก Focus t3. หลัง `:reset` และ `:new` คำถามตัวอ้างคืน `UNRESOLVED`. CLI ตัวอย่างใน README ผ่านการสลับเรื่องและกลับมาอ่านวิธีทำจากแผนที่ชุมชน.

## Documentation Consistency และ Architecture Diagram Review

ตรวจ README, DESIGN และสัญญาที่เปลี่ยนกับ Public API และ CLI. ตรวจลิงก์และ anchors 567 จุดในเอกสารห้าไฟล์ และ trailing whitespace ผ่าน Exit 0. แผนภาพ Mermaid ผ่าน static check 40 declarations, 62 arcs และขอบ subgraph สมดุล. ทวนเส้นทาง Store → Discourse → Retrieval และ Planner → Delivery → Focus/Store กับซอร์ส. `python3.14 -B -m pip check` ได้ `No broken requirements found` และ compile ผ่าน 62 ไฟล์. ทั้งสองคำสั่ง Exit 0.

## ขอบที่ยังรอตรวจ

- Project composition รองรับกลุ่ม construction ที่ประกาศ. คำย่อหรือสะกดผิดนอก lexical variants, ตัวอ้างในวลียาวหลายอนุประโยค, และการสรุปหลายโครงการพร้อมกันยังอยู่นอกขอบ. คำถาม «แล้วอันนี้ล่ะ» ยังต้องระบุหัวข้อหรือส่วนที่ถามเมื่อหลักฐานไม่ชี้ช่องเดียว. ถ้อยคำตอบยังมีรูปซ้ำใน read ของ slot เดียวกัน.
- Human Naturalness, Owner held-out, Owner Full Suite/Clean Clone, Remote CI, Linux/Windows และ Mermaid renderer เป็น `NOT_TESTED`. ผล Local อยู่บน macOS arm64. Owner Commit/Push/Merge ยังรอหลักฐาน. งานถัดไปใน Branch ปัจจุบันคือ Owner ประเมินข้อความใหม่ผ่าน Track B และตรวจ Full Suite.
