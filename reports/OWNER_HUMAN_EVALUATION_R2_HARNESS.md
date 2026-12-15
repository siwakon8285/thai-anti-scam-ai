# Owner Human Evaluation R2 Harness

**EVALUATION_HARNESS_READY_FOR_OWNER_REVIEW** · Human Evaluation ยัง NOT_TESTED.

## Public API และสถานะของข้อมูล

| Track | เส้นทางที่ Harness เรียก | ผลที่แสดง |
| --- | --- | --- |
| A · Pilot Standalone | `experiments.thai_pilot.analyze(text, compose_connectives=...)` จากบริบทว่าง. ค่าเริ่มต้นตาม Runtime. | Analysis verdict, lexical alternatives, selected indices, Frames, Acts, Relations, unknown spans และคำตอบจาก Plan. |
| B · Pilot Opt-in Multi-turn | `experimental_context.new_session(session_id)`, `step(state, text, key=..., write=..., flush=...)`, `reset_session(state)`. ใช้ adapter เดียวกับ Pilot CLI. | Analysis เมื่อมี, คำตอบและกลยุทธ์จาก Turn, antecedent, resolved Frames, publication และ memory operation/validation/status. |
| C · Production Conversation | `new_conversation`, `TurnKey`, `prepare_turn → accept_turn → deliver_reply`, `reset_conversation`. สรุป `Reply.analysis` ตาม record ที่ `linguistic_analyzer` เปิดเผย. | Acceptance, route, analysis/name status, selected frames, argument bindings, strategy, Context Resolution และ pending question หลังส่ง. Legacy route แสดง intent แยกจาก status. |
| D · Production Name Memory | `session.new_session`, `session.transition(text, state, session_id=..., turn_id=...)`, `session.reset_session`. | SessionResult status, response, decision reason, outcome และ Turn ที่มาของชื่อก่อนหน้าเมื่อมี. |

ตรวจ `run_chat.py` กับ CLI Pilot แล้วเลือกเรียก Public APIs โดยตรง. เครื่องมือ development/baseline เดิมอ่านชุดข้อมูลเพื่อประเมินตาม oracle. Harness รับข้อความจาก Owner และเก็บตารางใน RAM. B/C ใช้ sink `StringIO` กับวงจรส่งเดิม สิทธิ์ของ Plan และสถานะ publication จึงปรากฏแยกกัน. [เส้นทางการทำงาน](../DESIGN.md#owner-human-evaluation-r2-harness)

## วิธีอ่านและควบคุม

จากรากโครงการใช้ `python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 A` และเปลี่ยนตัวอักษรเป็น B, C หรือ D ตามรอบทดลอง. ใช้ `A --compose-connectives` เพื่อเปิด policy ของ Pilot แบบ opt-in. [คำสั่งใน README](../README.md#owner-human-evaluation-r2)

| Field | วิธีอ่าน |
| --- | --- |
| CASE, TRACK, SESSION, TURN, INPUT | เลขกรณี, Track, ASCII session ID, ลำดับ Turn และ `repr()` ของข้อความหลังตัด newline ของ Terminal. |
| STATUS, ERROR | สถานะที่ API คืน. `EXCEPTION` แสดงชนิดและข้อความ exception ที่ได้รับ. `UNSUPPORTED` ยังคงเป็น verdict ของ Runtime. |
| ACTS, FRAMES, ROLES, RELATIONS, UNKNOWN | โครงสร้างที่ API เปิดเผย. C ใช้ selected interpretations และ argument bindings. A/B แสดง unknown text พร้อม NFC span. |
| PLAN, RESPONSE, CONTEXT | Strategy, ข้อความตอบที่ Runtime คืน และหลักฐาน context ตาม API. B แสดง antecedent ส่วน D แสดงที่มาของ Name Memory. |
| PUBLICATION, DELIVERED, ACCEPTANCE, PENDING | ผลจากวงจรส่งและข้อความที่ sink รับ. `RESPONSE` ยังแสดงคำตอบที่เตรียมไว้เมื่อส่งไม่สำเร็จ. C เพิ่มผล accept และคำถามใน state หลังส่ง. |
| PLAN_AUTHORIZATION, ISSUES, LEXICAL, CANDIDATES, MEMORY, RESOLVED_FRAMES, ROUTE, INTENT | รายละเอียดเท่าที่ API เปิดเผย. Lexical/candidate previews สูงสุดกลุ่มละ 12 พร้อมจำนวนรวม. |

`NOT_EXPOSED` หมายถึง Track ไม่มีข้อมูลนั้นในผลของ Turn. `EMPTY` หมายถึง API คืนช่องนั้นเป็นค่าว่าง. Track B อาจแสดง `UNSUPPORTED` ในช่อง Analysis พร้อม memory operation สำเร็จในอีกช่อง. Harness แสดงสถานะตาม Runtime โดยไม่มีการคำนวณคะแนน.

`:new` เริ่ม session ID ใหม่และ Turn 1. `:reset` ใช้ reset API ของ session ปัจจุบันและคงเลข attempt ต่อเนื่อง. Track A เริ่มจากบริบทว่างทุกข้อความ. `:summary` แสดงดัชนีกรณีของ Track ปัจจุบัน. `:fail-next` ใช้กับ B/C ให้ sink คืนจำนวนอักขระเป็นศูนย์สำหรับข้อความถัดไป. API เป็นผู้ตัดสิน `PUBLICATION_UNCONFIRMED`. `:help` แสดงคำสั่งและ `:quit` ออกจากโปรแกรม. ไม่มีไฟล์ transcript หรือผลทดลองอัตโนมัติ.

## Controlled contrasts สำหรับ Owner

| สิ่งที่ต้องการสังเกต | ตัวอย่างเริ่มต้น |
| --- | --- |
| คำถามย่อกับรูปเต็ม | A/C · «ทำไรได้» / «คุณทำอะไรได้» และ «ชื่อไร» / «คุณชื่ออะไร». เปรียบเทียบ route, act, frame, role และข้อความตอบ. |
| บริบทเปลี่ยนความหมาย | B/C · ลอง «หรอครับ» และ «ดีครับ» หลัง `:new` และอีกครั้งหลังเผยแพร่ Turn ที่ตั้งบริบท. เทียบกับรอบที่ใช้ `:fail-next` ก่อน Turn ตั้งบริบท. |
| Name Recall และขอบ Session | D · «ผมชื่อผา» / «ผมชื่ออะไรนะ». เพิ่มการยืนยันและแก้ชื่อด้วยถ้อยคำของ Owner. ทวนหลัง reset และ new. |
| รูปสะกดกับ negation | A · «ผมไม่อยากไปเรียนครับ» / «ผมไม่อยากไปเรียนครัย». เทียบ lexical evidence, scope และส่วนที่ยังไม่เข้าใจ. |
| เหตุผลในข้อความเดียวกับการต่อ Turn | A/B/C · «ผมเหนื่อยมากเพราะเรียนหนักครับ» / «เรียนหนักครับ». สำหรับ B/C ลองหลังคำถามที่ส่งสำเร็จและหลังส่งไม่ครบ. |
| ความจำแบบมีจำนวน | B · SET แล้ว SIMULATE จากนั้น READ. ทวนหลังเปลี่ยน session และหลังการส่ง SET ไม่สำเร็จ. |

Owner ควรคิดสำนวนใหม่และกำหนดเกณฑ์ก่อนเปิดผล. เก็บ Held-out และ oracle นอก repository และ workspace ที่ Agent เข้าถึง. ประเมินความหมาย ความเป็นธรรมชาติ และผล Publication ตาม [Human Evaluation Contract](../docs/thai-pilot-human-evaluation-contract.md).

## ผลตรวจจริง

CPython 3.14.8 / macOS arm64. เขียน Harness tests ก่อน implementation. RED exit 1 เพราะยังไม่มีโมดูล. Focused 8 methods ครอบคลุม raw input, enum/record, missing/empty, Name Memory, track separation, publication, memory, reset/isolation, exception และ no persistent output. การตรวจ persistence ใช้ child Python พร้อม audit hook ที่ปฏิเสธ file writes, directory creation, network connection และ subprocess ภายใน child.

~~~bash
/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -B -m unittest -q \
tests.test_owner_human_evaluation_r2 \
tests.test_contextual_conversation.ConversationTests tests.test_contextual_conversation.IndependentContractChecks \
tests.test_conversation_publication.PublicationRecoveryTests tests.test_owner_conversation \
tests.test_structured_memory_r21 tests.test_thai_pilot tests.test_thai_pilot_r22
~~~

ผลร่วม **64 methods, 0 failures, 0 errors, 0 skips, exit 0**. ใช้ unittest โดยตรงและเลือกคลาสที่เกี่ยวข้อง. ชุดนี้ไม่เรียก Source Integrity Gate หรือคลาสที่เขียน feedback files.

| Track | Smoke test ผ่าน module entry point |
| --- | --- |
| A | ช่องว่างหัวท้ายแสดงครบ. เปิด opt-in แล้วข้อความที่มี `คับ` ได้ CONTRAST พร้อมคำตอบจริง. Exit 0. |
| B | SET ขนม 5 ชิ้น, SIMULATE หัก 3 ได้ 2 ชิ้น, READ ได้ 5 ชิ้น. ทุกคำตอบส่งผ่าน RAM sink. Exit 0. |
| C | คำถามที่ส่งไม่ครบได้ PUBLICATION_UNCONFIRMED. Turn ถัดไปไม่มี antecedent. รอบส่งสำเร็จได้ CONTEXT_MATCH กับ t1 แม้ข้อความตอบคล้ายกัน. Exit 0. |
| D | «ผมชื่อผา» ได้ SET, ถามได้ RECALLED จาก t1, หลัง reset ได้ UNKNOWN_NAME. Exit 0. |

ใน macOS PTY รัน Track B แบบ interactive ได้ prompt รับข้อความไทยสอง Turn และแสดง CONTEXT t1 ใน Turn ที่สอง. คำสั่ง :summary และ :quit ทำงาน โดย process จบ exit 0.

## ข้อจำกัดและสถานะ

- Production Analysis ไม่มี lexical lattice หรือ typed Relation/unknown spans แบบ Pilot ในผลที่ใช้. Track D ตรวจ Name Memory และผล delegate ตาม contract ของตน. Track B ใช้ policy เดียวกับ Pilot multi-turn API ซึ่งไม่มีพารามิเตอร์ compose_connectives.
- รับหนึ่งข้อความต่อบรรทัด. Terminal แบบ native นอก PTY ที่ตรวจ, Windows/Linux, Owner Full Suite, Remote CI, Mermaid rendering และ Human/Held-out Evaluation ยัง NOT_TESTED.
- เพิ่ม [Harness](../scripts/experiments/owner_human_evaluation_r2.py), [Harness tests](../tests/test_owner_human_evaluation_r2.py) และรายงานนี้. อัปเดต README กับ DESIGN. TASK-022 ยัง OPEN.
