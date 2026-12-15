# TASK-022 · Milestone 3 Everyday Conversation

**Implemented and integrated · Experimental Track B · OPEN**

Track B ประกอบกิจกรรมกับจุดหมาย สถานที่ และผู้ร่วมกิจกรรมจาก lexical path เดียวกัน. ใช้ Event เดิมเพื่อรักษา Theme, เวลา, modality และขอบเขตคำปฏิเสธ. Planner เลือกกลยุทธ์จาก Frame และ Act ที่ผ่านการตรวจ. Realizer ใช้บทบาทที่มีหลักฐานสร้างข้อความตอบ. [Impact Matrix, root causes และ Python Reference Contracts](../docs/task-022-m3-everyday-conversation.md)

## Before and After

Replay ข้อความเดิมตามลำดับเดิม 27 Turn ผ่าน Public Track B และ sink จริง. จาก 19 Turn ที่เดิม `UNSUPPORTED` มี 16 Turn ที่ได้ `SUPPORTED` และอีก 3 Turn ยังอยู่สถานะเดิม. อีก 6 Turn คง `SUPPORTED` ส่วน `PARTIAL` และ `AMBIGUOUS` คงอย่างละ 1 Turn. คำตอบทั้ง 27 Turn ตรงกับค่าที่ sink รับทั้งสองรอบ.

| Input | Before | After |
| --- | --- | --- |
| วันนี้ผมอยากไปเที่ยวทะเลกับเพื่อน | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? | ขอให้สนุกกับการไปเที่ยวทะเลกับเพื่อนนะครับ |
| พรุ่งนี้ฉันจะไปเดินเล่นที่สวนกับแม่ | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? | ขอให้สนุกกับการไปเดินเล่นที่สวนกับแม่นะครับ |
| เมื่อวานไปเที่ยวตลาดกับพี่ | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? | เป็นยังไงบ้างครับ? |
| ผมไม่อยากไปเที่ยวทะเลกับเพื่อน | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? | เข้าใจครับ ที่เล่าคือคุณไม่อยากไปเที่ยวทะเลกับเพื่อน |
| ผมชอบกินกาแฟ | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? | มีแบบที่ชอบเป็นพิเศษไหมครับ? |
| วันนี้เหนื่อยมากเลย | ฟังดูเหนื่อยมากนะครับ พักสักหน่อยก็ได้นะ อยากเล่าว่าเกิดอะไรขึ้นไหมครับ? | ฟังดูเหนื่อยมากนะครับ พักสักหน่อยก็ได้นะ อยากเล่าว่าเกิดอะไรขึ้นไหมครับ? |
| วันนี้อยากไปเที่ยวที่ไหน | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? | มีที่ไหนในใจแล้วไหมครับ? |
| ไม่เอาครับ | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? | ได้ครับ ไว้ค่อยว่ากันครับ |

Turn แรกมี `DO_ACTIVITY/OUTING`, Actor `SPEAKER`, Time `PRESENT`, Modality `DESIRED`, Polarity `POSITIVE` และ Act `SHARE`. `DESTINATION` ใช้ sense ของ «ทะเล» ที่ RAW/NFC `[20,24)`. `COMPANION` ใช้ «กับ» `[24,27)` และ «เพื่อน» `[27,33)`. Candidate `ACTIVITY` ที่ index 0 ผ่าน Frame Grant. Planner เลือก `WELL_WISH` ด้วย goal `RESPOND_TO_SHARED_PLAN` และ sink รายงาน `PUBLISHED`. กรณีเหนื่อยใช้เส้นทางเห็นใจเดิมที่ Baseline ยืนยันแล้ว. [Before](TASK_022_M3_BEFORE.json) · [After และ Evidence Trace](TASK_022_M3_AFTER.json)

## Controlled Contrasts and Transfer

- **Event roles** ตรวจการสลับ Actor กับ Time และ Location กับ Companion การละ Actor รูป «คับ» และ Theme ร่วมกับสถานที่. Exploratory transfer ผ่าน 3/3 ครอบคลุม RUN, READ และ WALK.
- **Scoped responses** ตรวจการย้าย «ไม่» ข้าม modal การสลับอดีตกับอนาคต การอ้างบุคคลอื่น และคำถามแบบยืนยัน. Exploratory transfer ของ modality และ negation ผ่าน 2/2. Preference ผ่าน 1/1 ข้ามจากเครื่องดื่มไปกิจกรรมอ่าน.
- **Role query and abstention** คำถามผู้ร่วมกิจกรรมผ่าน 1/1 และการงดอวยพรเมื่อพบผู้ร่วมกิจกรรมนอกคลังผ่าน 1/1. ชุดควบคุมครอบคลุมคำถามสถานที่ สถานที่ผิดประเภท ผู้ร่วมกิจกรรมซ้ำ และการหมดงบค้นทางแบ่ง.
- **Resource-only A/B/A** เพิ่ม lexeme, sense, form และ place ของ «ลานชมดาว» ใน snapshot แล้วผลเปลี่ยนจากไม่อวยพร → อวยพร → ไม่อวยพรด้วย Runtime เดิม. อีกชุดเพิ่ม sense ของ «สวน» ที่มี display label เดียวกัน. เมื่อ concept เป็นส่วนของบทบาท ระบบเก็บ 2 ทางอ่านและถามชี้แจง.
- **Authority and context** การแก้ label หลัง Grammar ถูกปฏิเสธ. การเปลี่ยนหัวข้อจากคำถามกำกวมไปเล่าแผนใหม่ไม่ยืมตัวอ้างเดิม. ถ้อยคำปฏิเสธแบบสั้นแยกจากการลาและจากรายงานถึงบุคคลอื่น. การแก้ข้อมูลและการอ้างกลับยังตรวจในชุด Memory และ Multi-topic.

ผล transfer ใช้ถ้อยคำที่เตรียมสำหรับการทดลอง. ผลความเป็นธรรมชาติและความเข้าใจภาษาไทยนอกกรอบยังรอ Owner และผู้ตรวจอิสระ. [Controlled tests](../tests/test_task_022_m3_everyday.py) · [Exploratory transfer 8 Turn](TASK_022_M3_TRANSFER.json)

## Regression and Integrity

ตรวจบน CPython 3.14.8, macOS 27.2.1 arm64.

| การตรวจ | ผลรัน |
| --- | --- |
| Focused TASK-022 และ Owner API | Exit `0`, 62 tests ผ่าน, failure 0, error 0, skip 0 |
| Broad Non-Git ก่อนและหลัง | Exit `1` ทั้งสองรอบ, 950 methods ต่อรอบ. ผ่าน 928 methods, RED 19, skipped methods 3. Output `failures=45, skipped=12` รวม subtest callbacks. `NEW_REGRESSION=0` จาก method ID และ failure/skip subtest ID ในชุดที่ตรวจ |
| Owner Runner แบบ pipe และ Pilot CLI multi-turn | Exit `0` ทั้งคู่. ตรวจข้อความตอบจริงและ trace ใน Runner |
| Full Suite, Source Integrity, Remote CI | รอ Owner ดำเนินการตาม Quality Gate |

ชุด Broad รอบกลางถดถอยหนึ่ง method เพราะ profile ใหม่ข้าม policy independent acknowledgment ที่เคยอาศัย identity ของ snapshot. ระบุ policy เดิมที่จุดเข้า Track B แล้วผลกลับมาตรง Baseline ราย ID. [Before](TASK_022_M3_REGRESSION_BEFORE.json) · [Intermediate](TASK_022_M3_REGRESSION_INTERMEDIATE.json) · [Final](TASK_022_M3_REGRESSION_AFTER.json)

Test-first รักษา log ของ Baseline, decline, competition, embedded preference และ CLI. การทดลอง competition ครั้งแรกตกที่ schema เพราะประกาศ lexeme ซ้ำ. ปรับ fixture ให้ใช้ lexeme เดิมพร้อม sense ใหม่ โดยคง expected ambiguity. [Baseline](TASK_022_M3_RED.txt) · [Decline](TASK_022_M3_DECLINE_RED.txt) · [Competition fixture](TASK_022_M3_COMPETITION_RED.txt) · [Competition behavior](TASK_022_M3_COMPETITION_BEHAVIOR_RED.txt) · [Embedded preference](TASK_022_M3_EMBEDDED_RED.txt) · [CLI](TASK_022_M3_CLI_RED.txt) · [Focus output](TASK_022_M3_GREEN.txt)

```bash
python3.14 -B -m unittest -v tests.test_task_022_m3_everyday tests.test_task_022_m2_continuity tests.test_task_022_lexical_evidence tests.test_task_022_session_memory tests.test_task_022_multi_topic tests.test_owner_human_evaluation_r2 tests.test_structured_memory_r21
set -o pipefail
/usr/bin/awk '/^\x60\x60\x60python$/{p=1;next} /^\x60\x60\x60$/{if(p)exit} p' reports/TASK_022_M2_REGRESSION_CHECK.md | /usr/bin/sed s/TASK_022_M1_LEXICAL_REGRESSION/TASK_022_M3_REGRESSION_BEFORE/ | python3.14 -B -
```

[Runtime unified diff](TASK_022_M3_RUNTIME.diff) · [SHA-256 manifest](TASK_022_M3_SHA256.json)

ตรวจ README, DESIGN, สัญญา และรายงานเทียบกับซอร์ส. คำสั่ง help ของ Runner และ Pilot รวมถึง entry point แบบ pipe ออกด้วย Exit `0`. ตรวจ Mermaid แบบ static บนแผนภาพที่แก้ทั้งสองภาพ โดยทวน node IDs, endpoints และทิศของลูกศรจาก Grammar ผ่าน Admission ไปถึง Planner, Realizer และ Session Adapter. ตรวจ relative links, anchors ที่เพิ่ม และ trailing whitespace.

## Owner Interactive Evaluation

```bash
python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 B
```

พิมพ์ข้อความใหม่ตามลำดับที่ต้องการ ลองสลับเรื่อง บอกความชอบ ถาม หรือปฏิเสธ. ดู `RESPONSE`, `DELIVERED` และ `PUBLICATION` เพื่อยืนยันคำตอบจริง. อ่าน `FRAMES`, `ROLES`, `CANDIDATES` และ `PLAN_TRACE` เพื่อย้อนจากคำตอบไปถึงเหตุผลและที่มาของคำ. ใช้ `:new` หรือ `:reset` เพื่อแยกช่วงทดลอง และ `:quit` เพื่อออก. [Runner output](TASK_022_M3_OWNER_RUNNER.txt)

## Known Limitations

- จุดหมายแบบไม่มีตัวเชื่อมรองรับหลัง motion verb ในกรอบ OUTING/WALK. สถานที่หลัง `ที่` และ companion ใช้ lexical licenses ที่ระบุ. ชื่อเฉพาะ ตัวอ้างผู้ร่วมกิจกรรม และ adjunct ซ้อนยังอยู่นอกกรอบ. คำถามเรื่องแผนส่วนตัวบางแบบตอบเพียงขอบเขตหรือถามความชัดเจน.
- การเชื่อมคำตอบต่อคำถามชวนคุยกับ preference เดิมยังไม่มีสัญญา. การเพิ่มข้อมูลและการแก้ข้อมูลข้าม Turn ใช้กรอบ Memory และ Dialogue Continuity ที่มีอยู่.
- กลยุทธ์เห็นใจและอวยพรมีข้อความจำนวนน้อย. กรณีคำอ้างหลาย Turn การเล่าเหตุการณ์ซับซ้อน และความเป็นธรรมชาติยังต้องวัดเพิ่ม.
- Linux, Windows, macOS Thai IME, rich Terminal UI, clean checkout, Mermaid rendering และ Remote CI เป็น `NOT_TESTED` ในรอบนี้. `.venv/bin/python` ชี้ไปยัง interpreter ที่ไม่มีในเครื่องนี้ การตรวจใช้ `python3.14` จาก Python Framework.
