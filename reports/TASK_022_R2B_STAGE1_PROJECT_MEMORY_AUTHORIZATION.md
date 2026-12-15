# TASK-022 R2-B Stage 1 · Project Memory Authorization

**Implemented and integrated · Experimental Thai Pilot Track B · OPEN**

## Root Cause and Source Trace

| จุดตัดสิน | ซอร์สและข้อค้นพบ |
| --- | --- |
| Cue → Reading | เดิม `_PROJECT_DETAIL` อ่าน «อยากให้» ตามด้วยข้อความทั่วไปเป็น `SET:INTENT`. `_project_continuation` กำหนด `ACTIVE` แม้ข้อความไม่มีตัวอ้างโครงการ. `_project_command` สร้างค่า `DESIRED` และ source spans. รอบนี้แยก desire ออกจากส่วน generic และให้ `_project_desire` ตรวจโครงสร้างที่ระบุบทบาทของโครงการและพิกัด operand. [Pattern เดิมใน diff](TASK_022_R2B_STAGE1_RUNTIME.diff) · [`_PROJECT_DETAIL`](../experiments/thai_pilot/memory_language.py#L47) · [`_project_command`](../experiments/thai_pilot/memory_language.py#L268) · [`_project_desire`](../experiments/thai_pilot/memory_language.py#L306) · [`_project_continuation`](../experiments/thai_pilot/memory_language.py#L332) |
| Reading → Project | `read` ใช้ `Analysis` แยกจาก Pilot Plan. Adapter ส่ง project subject สำหรับ INTENT เมื่อ Focus เป็น Turn ก่อนใน Session/generation เดียวกัน. `_bind_project` ตรวจ fact/revision แล้วผูก entity และ antecedent. [`read`](../experiments/thai_pilot/memory_language.py#L389) · [`_active_project` และ `_bind_project`](../experiments/thai_pilot/experimental_context.py#L150) · [`step`](../experiments/thai_pilot/experimental_context.py#L330) |
| Validated reading → plan | `_memory_decision` สร้าง command ให้ `memory.prepare` ตรวจ preview. ก่อนแก้ `plan_memory` เห็น `UNRESOLVED` ของ Project slot จึงถามชื่อโครงการ. เมื่อ Reader ไม่ออก Reading ให้ความต้องการทั่วไป Adapter ใช้ Pilot Plan. [`_memory_decision`](../experiments/thai_pilot/experimental_context.py#L194) · [`prepare`](../experiments/thai_pilot/structured_memory.py#L254) · [`plan_memory`](../experiments/thai_pilot/planner.py#L1179) |
| Delivery → commit | `deliver_reply` ต้องเขียนครบและ flush สำเร็จ. Adapter ใช้ผลรับส่งจริงสร้าง receipt ให้ `commit` ตรวจ proposal และ base snapshot เดิม. [`deliver_reply`](../thai_ai/conversation.py#L393) · [Receipt](../experiments/thai_pilot/experimental_context.py#L410) · [`commit`](../experiments/thai_pilot/structured_memory.py#L258) |

[Memory Authorization Contract และ Transfer Evidence](../docs/task-022-r2b-project-memory-authorization.md)

## Before and After

Public Track B API ผ่าน sink จริง 14 Turn จาก 7 กลุ่มด้วย input เดียวกัน. Pilot verdict และ Semantic Frames ตรงทั้งสองรอบครบ 14/14. Candidate ของข้อความที่พบปัญหายังคงไม่มี. ข้อมูลเต็มเก็บ `INPUT`, `STATUS`, `FRAMES`, Reading พร้อม provenance, Write Proposal, Memory revision/status, `PLAN_TRACE`, `RESPONSE`, `DELIVERED` และ `PUBLICATION`. [Before](TASK_022_R2B_STAGE1_BEFORE.json) · [After](TASK_022_R2B_STAGE1_AFTER.json)

| กรณี | Before | After |
| --- | --- | --- |
| Session ว่าง · ผมอยากให้หมูกินเยอะๆ | `SET:INTENT` / `UNRESOLVED` · «หมายถึงโครงการไหนครับ?» | ไม่มี Reading หรือ Write Proposal · `NO_CHANGE` · «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» |
| Active Project · ผมอยากให้หมูกินเยอะๆ | `WRITE`, revision 1 → 2 · «เข้าใจครับ อยากให้หมูกินเยอะๆ» | ไม่มี Reading หรือ Write Proposal · `NO_CHANGE`, revision 1 → 1 · ใช้ Pilot fallback |
| Active Project · วันนี้ผมอยากไปเที่ยวทะเลกับเพื่อน | `WELL_WISH`, `NO_CHANGE` | `WELL_WISH`, `NO_CHANGE` · «ขอให้สนุกกับการไปเที่ยวทะเลกับเพื่อนนะครับ» |
| ฝากจำและแก้เป้าหมายแบบระบุโครงการ | `WRITE` ทั้งสอง Turn | `WRITE` ทั้งสอง Turn และ revision ของการแก้ยังอ้างรายการเดิม |
| ห้องสมุด · อยากให้มันติดตั้งง่ายด้วย → อยากให้หาเล่มง่าย | `WRITE` ทั้งสอง Turn | `WRITE` ทั้งสอง Turn · Source แสดง `PROJECT_OPERATION` และ `VOLUME_LOOKUP` ตามลำดับ ค่าคง modality `DESIRED` พร้อม antecedent |
| ส่งคำตอบของ Project INTENT ไม่ครบ | Proposal `PREPARED`, `PUBLICATION_UNCONFIRMED`, revision 1 → 1 | ผลเดิมทั้งสามช่อง · `DELIVERED` ว่าง |

Focused contrasts ยืนยันการส่งต่อของ constituent classes 8 inputs ในสี่กลุ่ม ทั้งคำเรียกทีม คำบอกการปรับปรุง คำอ้างโครงการ ลักษณะพื้นที่ และการค้นเล่ม. Negative controls ครอบคลุมผู้กระทำอื่น อาหาร คำถามทางเลือก payload ที่มีข้อความต่อท้าย รูป «มัน» ที่เข้ากับกิจกรรมทั่วไป และลักษณะพื้นที่หรือการค้นเล่มที่ไม่ตรงกับโครงการ. ทั้งสอง instance ที่ใช้ Session ID เดียวกัน การ reset และ Turn ที่ข้าม attempt ไม่ใช้ Focus ข้ามขอบ. [ชุดตรวจ](../tests/test_task_022_r2b_project_authorization.py)

## Regression Results

ใช้ CPython 3.14.8 บน macOS arm64.

| การตรวจ | ผลจริง |
| --- | --- |
| Stage 1 Test-first | Exit `1` ก่อนแก้. 9 methods, 10 failure callbacks และ 1 error จาก Runner ยังไม่มีฟิลด์ใหม่. [RED](TASK_022_R2B_STAGE1_RED.txt) |
| Stage 1, Model/Session Memory, Publication Recovery, Owner Runner, Milestone 2/3 และ Independent Acknowledgment | Exit `0`, 90 tests ผ่าน, failure 0, error 0, skip 0. [Output](TASK_022_R2B_STAGE1_FOCUSED.txt) |
| Broad Non-Git | 950 methods ต่อรอบ. ก่อนและหลัง Exit `1`, ผ่าน 928 methods, baseline RED 19 methods, skip 3 methods. รวม failure callbacks 45, error 0, skip callbacks 12. ผลราย method และ subtest ตรงกัน, `NEW_REGRESSION=0` ในชุดนี้. [Before](TASK_022_R2B_STAGE1_REGRESSION_BEFORE.json) · [After](TASK_022_R2B_STAGE1_REGRESSION_AFTER.json) |
| Public replay และ Owner Runner แบบ pipe | Exit `0` ทั้งคู่. การส่งปกติมี `PUBLISHED` และ sink ตรงข้อความ. ทดสอบ failed delivery แยกใน replay. [Runner output](TASK_022_R2B_STAGE1_OWNER_RUNNER.txt) |
| Owner Full Suite และ Remote CI | ยังรอ Owner ตาม Quality Gate. |

```bash
python3.14 -B -m tests.test_task_022_r2b_project_authorization --replay
python3.14 -B -m unittest -v tests.test_task_022_r2b_project_authorization tests.test_task_022_multi_topic tests.test_task_022_session_memory tests.test_session_foundation tests.test_structured_memory_r21 tests.test_owner_human_evaluation_r2 tests.test_conversation_publication.PublicationRecoveryTests tests.test_task_022_m2_continuity tests.test_task_022_m3_everyday tests.test_thai_pilot_independent_acknowledgment
set -o pipefail
/usr/bin/awk '/^\x60\x60\x60python$/{p=1;next} /^\x60\x60\x60$/{if(p)exit} p' reports/TASK_022_M2_REGRESSION_CHECK.md | /usr/bin/sed s/TASK_022_M1_LEXICAL_REGRESSION/TASK_022_R2B_STAGE1_REGRESSION_BEFORE/ | python3.14 -B -
```

ตรวจ README, DESIGN และสัญญาเทียบกับซอร์สและคำสั่งที่รันได้. ตรวจ syntax ของแผนภาพแบบ static รวม node IDs, endpoints, ขอบระหว่างการตรวจสิทธิ์กับ Project binding และทิศลูกศรเมื่อใช้ Pilot Plan. ตรวจ relative links, anchors และ whitespace. [Runtime diff](TASK_022_R2B_STAGE1_RUNTIME.diff) · [SHA-256](TASK_022_R2B_STAGE1_SHA256.json)

## Owner Interactive Evaluation

```bash
python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 B
```

ให้ลองข้อความใหม่ตามบริบทที่ต้องการ. อ่าน `FRAMES` กับ `MEMORY.reading` เพื่อแยกความหมายจากการจัดเส้นทาง. `MEMORY.write_proposal` แสดงการเตรียมเขียน ส่วน `MEMORY.status` และ `PUBLICATION` แสดงผลหลังส่ง. `PLAN_TRACE` แสดง Pilot Plan กับ Memory Plan. ใช้ `:new`, `:reset` หรือ `:fail-next` สำหรับตรวจขอบของ Session และการรับส่ง.

## Known Limitations

- Project desire รองรับกรอบที่ระบุและ Focus จาก Turn ก่อนเท่านั้น. การโยงความต้องการทั่วไปเข้ากับโครงการโดยใช้เจตนาหรือชื่อหัวข้อที่อยู่นอกกรอบยังไม่รองรับ.
- ขั้นนี้คุม `SET:INTENT` จาก desire cue. ช่องทาง Method, Opinion และ Project slots อื่นยังใช้สัญญาเดิม. กรณีให้อาหารและ semantic composition ที่พบใน Foundation Audit ยังอยู่นอกขอบนี้.
- Linux, Windows, macOS Thai IME, Mermaid rendering และ Remote CI เป็น `NOT_TESTED` ในรอบนี้. Owner Human Evaluation และ Independent Review ยังรอผล.
