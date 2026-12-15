# TASK-022 · Milestone 2 Semantic Sufficiency and Dialogue Continuity

**OPEN · Experimental Thai Pilot Track B · รอ Owner Human Evaluation และ Independent Review**

## Input Integrity

ส่งข้อความทั้งสองฝั่งของความต่างที่ Owner พบครบ 8 รูปผ่าน Runner เดิมก่อนแก้และ Runner ใหม่หลังแก้. ทั้ง `StringIO`, process pipe, macOS PTY echo และ `INPUT` ตรงกับข้อมูลที่ส่ง. หลังแก้ `runtime_input` และ `pilot_raw` ตรงกับข้อมูลที่ส่ง 8/8. Normalization ให้รูปเดิมทั้ง 8 รูป เช่น «ไมได้» คง «ไมได้» และ «ฝบาย» คง «ฝบาย». ไม่มีการแก้ตัวอักษรที่ Runner. `INPUT_TRACE` แยกข้อความที่อ่านได้จาก stdin, ข้อความที่ส่งให้ API, matching text ของ Conversation และ `TextView.raw/nfc` เมื่อเข้า Pilot. กรอบ Name ใช้ Conversation route จึงไม่มี Pilot view.

สาเหตุของความต่างในรอบ Owner เป็น **UNKNOWN**. Probe ป้อน UTF-8 ที่กำหนดไว้และยังไม่ได้ตรวจการกดปุ่มผ่าน Thai IME หรือโปรแกรม Terminal ที่เกิดเหตุ. การตรวจ PTY ยืนยัน echo ของไดรเวอร์ใน probe นี้. [คำสั่งและวิธีตรวจ](TASK_022_M2_INPUT_CHECK.md) · [Before](TASK_022_M2_INPUT_BEFORE.json) · [After](TASK_022_M2_INPUT_AFTER.json)

## Root causes และ Runtime

| จุดเกิด | หลักฐานก่อนแก้ | การปรับ |
| --- | --- | --- |
| Resource → Grammar | Track B เก็บขอบ «พักผ่อน» ได้ แต่ Candidate เดิมยังแยก REST «พัก» กับ OOV «ผ่อน». «น่ารัก», «บอกลา» และกรอบรับลูกหมาแบบไม่มีจำนวนขาด sense ที่ใช้ใน construction นั้นได้ | `continuity.complete_reading` ส่ง reviewed overlay เข้า pipeline เดิม. ตรวจ complete selection, exact candidate owner และ Frame grant. Grammar รับ typed classes จาก JSONL. ใช้แนวเดียวกับ «ขี้เล่น», «ลูกแมว» และรูปคำตอบชี้แจงที่ประกาศใน resource |
| Partial → Planner | `planner._plan_unresolved_fragment` ใช้ช่วง OOV ทำคำถาม แม้มี REST, SPEAKER และ DESIRED แล้ว | `sufficiency.preserves_partial_meaning` ยอมรับทางอ่านที่ครบเมื่อรักษา Actor, Theme, Predicate, Negation, Polarity, Modality, Scope, เวลา และ Act เดิม. Unknown ที่ไม่มีหลักฐานยังเข้าสู่ fallback หรือ clarification เดิม |
| Planner → Published Session → Next Turn | คำถามสองทางของ `planner` ส่งเป็นข้อความและไม่มี Candidate set ที่ adapter เรียกใช้กับคำตอบ | `experimental_context.step` ใช้ published `QuestionDescriptor` เดิมร่วมกับ prior analysis หนึ่ง Turn. `continuity.resolve_choice` ตรวจ current answer และ Candidate Owner ของคำถามเดิม. Planner เลือกคำตอบจาก option ที่มีหลักฐาน |
| Acquisition → Description | จำนวนแบบ `1ตัว` เข้า ACQUIRE อยู่แล้ว แต่ uncounted ไม่มี Frame และคำบรรยายไม่มีตัวอ้าง | uncounted `ASPECT/PRIOR` ใช้เฉพาะ noun role ที่ resource ระบุ. `resolve_description` ใช้ Frame ที่มี grant และส่งคำตอบสำเร็จใน Turn ก่อนหน้า. Quantity เดิมคงเดิมและไม่มี Semantic Memory write จากการผูกคำบรรยาย |

Lexical trace ราย Turn แสดงพิกัด RAW/NFC, lexical source, selected path, rules, Frame และ grant. ตัวอย่างต่อไปนี้ใช้ผลจริงใน After trace.

- «ผมอยากพักผ่อน» ใช้ sense `m2.rest.sense` ที่ RAW/NFC `[6,13)` ใน resource `CONTINUITY_PROJECT_RESOURCE`. Grammar ใช้กิจกรรม REST, Actor=SPEAKER, Modality=DESIRED. การเติม sense รักษา NEGATIVE ใน contrast «ฉันไม่อยากพักผ่อน».
- «บอกลาครับ» ใช้ `m2.close.sense` ที่ `[0,5)`. คำถาม Turn 1 มี `SOCIAL_MEETING` และ `SOCIAL_CLOSE`. คำตอบเลือก `SOCIAL_CLOSE` และ trace ผูก `t1-q1` กับ spans คนละ Turn.
- «วันนี้ผมได้ลูกหมามา» ใช้ `m2.puppy.sense` ที่ `[11,17)` กับ role `ACQUISITION_THEME`. Trace ของ «น่ารักมาก» ใช้ `m2.cute.sense` ที่ `[0,6)` และ `DEGREE=HIGH`. Link อ้าง ACQUIRE เดิมพร้อมพิกัดของบรรทัดทั้งสอง. แบบ `1ตัว` ยังได้ quantity `(1, ตัว)` จากเส้นทางเดิม.
- «คุณคือใคร» ใช้ lexical class `IDENTITY_COPULA` ใน construction `COPULAR_IDENTITY`. Contrast «เขาคือใคร» มี Actor อื่นและ Planner แจ้งว่าขาดข้อมูลชื่อของบุคคลนั้น.

[สัญญาและ Transfer evidence](../docs/task-022-m2-semantic-continuity.md) · [Runtime unified diff](TASK_022_M2_RUNTIME.diff)

## Public Conversation Before/After

Public `new_session` และ `step` ผ่าน sink จริง ใช้ 40 Turn ใน 5 กลุ่มก่อนและหลังด้วย input ชุดเดียวกัน. เก็บข้อความที่ส่งจริงทั้งคู่, lexical evidence, semantic Frames, Name Fact, provenance และ Memory revision. ตารางยกตัวอย่างจาก trace. ข้อความ «ใช้คำตอบจาก Turn ก่อนหน้า» ยืนยันจาก `origin` และ `dialogue_link` ใน After trace.

| Input | Before | After |
| --- | --- | --- |
| ผมอยากพักผ่อน | คำว่า «ผ่อน» ตรงนี้หมายถึงอะไรครับ? | เข้าใจครับ ที่เล่าคืออยากพัก |
| ผมอยากพักซซซ | คำว่า «ซซซ» ตรงนี้หมายถึงอะไรครับ? | คำว่า «ซซซ» ตรงนี้หมายถึงอะไรครับ? |
| วันนี้ดึกแล้ว | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? | ดึกแล้วนะครับ คุยต่อทีหลังก็ได้ครับ |
| เจอกันครับ | หมายถึงบอกลา หรือคุยเรื่องนัดพบครับ? | หมายถึงบอกลา หรือคุยเรื่องนัดพบครับ? |
| บอกลาครับ | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? | แล้วเจอกันนะครับ |
| วันนี้ผมได้ลูกหมามา | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? | เข้าใจครับ สิ่งที่ได้รับคือลูกหมา |
| น่ารักมาก หลัง Turn รับลูกหมา | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? | ลูกหมาน่ารักมากเลยสินะครับ |
| น่ารักมาก เมื่อไม่มีตัวอ้าง | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? | หมายถึงอะไรที่น่ารักครับ? |
| คุณคือใคร | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? | ผมชื่อ thai-anti-scam-ai ครับ |

[Before ทุก Turn](TASK_022_M2_BEFORE.json) · [After ทุก Turn](TASK_022_M2_AFTER.json) · [Controlled contrasts](../tests/test_task_022_m2_continuity.py) · [Exploratory transfer](TASK_022_M2_TRANSFER.json)

Transfer เพิ่ม 6 กลุ่ม 14 Turn. «นัดเจอ», «พักเรื่องนี้» และ «จบบทสนทนา» เชื่อมกับคำถามที่เผยแพร่จริง 3/3. คำตอบปฏิเสธและการคั่นด้วยหัวข้ออื่นไม่มี link. ประโยคเปิด «เจอกันนะครับ» ยังไม่สร้าง ambiguity ที่ Planner ใช้ได้. การประเมินนี้ใช้กับคำและ construction ที่รายงาน. Name Memory รับ «ผมชื่อผา» เป็น NameFact ที่ t6 และเรียกชื่อเดิมที่ t7 ในกลุ่ม identity. เมื่อ Runner เปิด `:new` ผลถามชื่อเปลี่ยนเป็น «ผมยังไม่ทราบชื่อของคุณครับ ลองแนะนำตัวให้ผมรู้จักได้เลย».

## Regression และ Change Integrity

CPython 3.14.8, Darwin arm64. Baseline ของ Milestone 1 เทียบด้วย Test ID และ failure/skip subtest ID. Test-first ใหม่มี RED ก่อนแก้ 5/7 methods และ GREEN หลังแก้ 7/7.

| ผล | จำนวนและขอบเขต |
| --- | --- |
| `EXISTING_PASS` | Broad 928 methods |
| `RESOLVED_FAILURE` | Broad 0. แก้ช่องว่างที่ oracle ใหม่ตรวจ 5 methods แยกจาก frozen baseline |
| `BASELINE_RED` | Broad 19 methods. Failures 45 callbacks, errors 0, skipped 12 callbacks รวม subtests. ตรง baseline ทุก ID |
| `NEW_REGRESSION` | Broad 0 ในชุดที่ตรวจ |
| Focused | 47 tests ผ่าน รวม controlled conversations, Owner Runner, Name Memory regression ที่เกี่ยวข้อง, Structured Memory และ TASK-022 suites |
| Terminal live | 4 tests ผ่าน |

```bash
python3.14 -B -m unittest -v tests.test_task_022_m2_continuity tests.test_task_022_lexical_evidence tests.test_task_022_session_memory tests.test_task_022_multi_topic tests.test_owner_human_evaluation_r2 tests.test_structured_memory_r21
python3.14 -B -m tests.test_task_022_m2_continuity --replay
./.venv/bin/python -B -m unittest -q tests.terminal_session_live
set -o pipefail
awk '/^```python$/{p=1;next} /^```$/{if(p)exit} p' reports/TASK_022_M2_REGRESSION_CHECK.md | python3 -B -
```

Focused และ replay exit 0. Broad exit 1 จาก baseline red. Live exit 0 หลังใช้ CPython 3.14.8 ใน temporary venv ที่ link แพ็กเกจเดิม `prompt_toolkit` และ `wcwidth` โดยไม่ติดตั้งเพิ่ม. Interpreter symlink ของ `.venv` ใน checkout นี้ชี้ไปยัง Homebrew path ที่ไม่มี. การลองใช้ Python ตรง ๆ พบ missing chat dependency และ `PYTHONPATH` ใช้กับ child `-E` ไม่ได้. Full Suite และ Source Integrity Gate ที่ใช้ Git เป็นขั้นตรวจของ Owner. [Baseline RED ใหม่](TASK_022_M2_RED.txt) · [Focused output](TASK_022_M2_FOCUSED.txt) · [Terminal live](TASK_022_M2_LIVE.txt) · [Regression by ID](TASK_022_M2_REGRESSION.json)

Protected inventory จาก Track B audit ปรับฐาน hashes ตาม Milestone 1 แล้วเทียบ 218 paths. พบความต่างเฉพาะ 5 ไฟล์ Runtime/Runner เดิมที่แก้ในรอบนี้. ไฟล์ Runtime/Resource ใหม่ 2 ไฟล์แสดงใน diff และ manifest. [SHA-256](TASK_022_M2_SHA256.json)

Documentation Consistency ตรวจ README, DESIGN, สัญญา และรายงาน. ตรวจ relative links รวมถึง anchor แบบเลขบรรทัด และ trailing whitespace. Architecture Diagram Review ตรวจ Mermaid fences, node IDs, ขอบลูกศร และทิศทางของ overlay, publication receipt และ adjacent evidence เทียบ Runtime. การตรวจเป็นแบบ static และ Mermaid rendering ยัง `NOT_TESTED`.

## Owner Interactive Evaluation

```bash
python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 B
```

พิมพ์ข้อความใหม่แล้วกด Enter. อ่าน `RESPONSE` ควบคู่กับ `DELIVERED` และ `PUBLICATION`. ตรวจพิกัดข้อความใน `INPUT_TRACE`, การตีความใน `LEXICAL` และ `CANDIDATES`, คำถามใน `PENDING` และที่มาของการเชื่อม Turn ใน `DIALOGUE_LINK`. ใช้ `:new` หรือ `:reset` ตรวจการแยก Session และ `:fail-next` ตรวจผลเมื่อส่งคำตอบไม่สำเร็จ. `:summary` ทวนดัชนี Turn และ `:quit` ออกจากโปรแกรม. [Actual Runner smoke](TASK_022_M2_OWNER_RUNNER.txt)

## Known Limitations

- «ผมชื่อผานะ» ยังถามยืนยันตาม Name Memory contract เพราะ «นะ» อาจเป็นส่วนชื่อ. «เจอกันนะครับ» และ «บาย» ยังไม่มีผลอ่านที่ตอบได้ในชุดที่ตรวจ.
- «คุณอยากพักผ่อนไหม» เข้าใจ REST และคำถาม แต่คำตอบ «ผมยังยืนยันเรื่องพักจากข้อความนี้ไม่ได้ครับ» ยังแข็ง. คำตอบรับ uncounted acquisition ยังทวนสิ่งที่ผู้ใช้เล่า. การตัดสินความเป็นธรรมชาติรอ Owner.
- รองรับคำตอบต่อคำถามชี้แจงแบบเลือกความหมายในสองกลุ่ม และคำบรรยายที่ละหัวนามหลังการรับสิ่งของโดยตรง. การชี้แจงอ้างอิงหรือความหมายระดับอื่น การย้อนไกล การแข่งหลายตัวอ้าง และ description ที่มี negation หรือ modality อยู่นอกขอบที่ตรวจ. การสะกดผิดยังใช้พฤติกรรมเดิม.
- macOS Thai IME ต้นทาง, Linux, Windows, clean clone, GitHub rendering, Remote CI, Commit, Push และ Merge เป็น `NOT_TESTED` หรือยังไม่มีหลักฐานยืนยัน. Owner Human Evaluation และ Independent Review ยังรอผล. Broad suite มี baseline red จึงคงสถานะ `OPEN`.
