# TASK-022 · R2-B Stage 2 Resource-to-Semantics Transfer

**OPEN · Experimental Thai Pilot B · Python Reference.** ผลในรายงานเป็น Local Verification บน CPython 3.14.8. Owner Human Evaluation, Independent Review, Full Suite และ Remote CI ยังรอผล. Linux, Windows และ Owner clean clone คง `NOT_TESTED`.

## Contract และ Source Compatibility

- `_analyze` เก็บ Reading และ Path จาก Resource Overlay และใช้ `_registered_reading`, Construction Evidence และ `admit_candidate` เดิม. เก็บทางเลือกที่ค้นจริงและ Owner ของ Reading ที่ผ่านตรวจ. Boundary และ Synset ยังคงเป็นหลักฐานขอบคำ. [Runtime diff](TASK_022_R2B_STAGE2_RUNTIME.diff)
- Stage 2 ตรวจความพอของหลักฐานสำหรับการตอบรับแผนเคลื่อนไหวที่ Strategy เดิมรองรับ. ตรวจ Act, Actor, Verb, Direction, Modality, Polarity, Scope, พิกัดก่อน Unknown และ Cue ที่แข่งขันกัน. หากมีหลายกลุ่มทางอ่าน ผล Overlay ไม่ได้รับสิทธิ์ตอบเชิงความหมายจากกลไกใหม่นี้. `SAFE_PARTIAL_RESPONSE` รักษา `PARTIAL`, เว้นค่าจุดหมาย และไม่ให้สิทธิ์เขียน Memory. `CLARIFY_ONLY` ผูกกับ Unknown Span ที่ตรวจได้. `COMPLETE_FRAME` ใช้กับทางอ่านเดิมที่ผ่าน Admission และ Selection. `NO_SEMANTIC_GRANT` ใช้เมื่อไม่มีสิทธิ์จากกลไกนี้. เก็บ Publication Grant จาก Planner และ Ticket/Receipt ของ Session เป็นคนละชั้น.
- Search Domain ใช้ Snapshot/Resource Manifest, ช่วง Gap, Producer Stages, Role Hypotheses ที่มี License, Budget, Frontier, Path/Reading/Owner counters และเหตุปฏิเสธ. ตัวนับ Path และ Grammar Reading เป็นของ Resource Overlay ส่วน Graph Retry มี counters ใน Producer Stage. `COMPLETE_WITH_READING` และ `COMPLETE_WITHOUT_READING` อ้างถึง Domain ที่ตรวจเท่านั้น. หากชนเพดานของ Domain ที่ผล Stage 2 ต้องใช้ กลไกเดิมจะเก็บ Diagnostics และงด Selection. กรณี Overlay เป็นเพียงเส้นทางเสริมที่ยังไม่มี Reading และไม่มีรูปคำขึ้นต้นที่เข้าข่ายการตอบรับแผนเคลื่อนไหว คงสถานะ `INCOMPLETE_BUDGET_EXHAUSTED` ใน Manifest และใช้ routing ก่อนหน้าได้. ตัวอย่างคือคำขอ Memory ที่ใช้หลักฐานคนละชุด. ผล First broad attempt พบร่องรอย Regression จากการให้ Overlay cutoff ปิดทั้ง Turn, การทับ Owner ซ้ำ และฟิลด์ที่เกิน Diagnostic Format เดิม รวม 7 methods. แก้ที่ขอบ Handoff, Registry View และ Output Adapter แล้วตรวจอีกครั้งโดยใช้ Oracle เดิม.
- `RUN` ที่เก็บได้มี `actor=None` และไม่มี Role Slot ที่ใช้ถามผู้กระทำ. เก็บ Unknown Tail เป็น Diagnostic และส่ง `ABSTAIN` ใน T10 เพราะ Strategy เดิมไม่แสดง Claim Dependencies สำหรับ Projection นี้. การส่งคำถามทั่วไปสำเร็จไม่สร้าง Pending ใหม่. Track B ใช้ Memory และ Publication Lifecycle เดิม.

## Baseline Observed Results และ Target Oracle

ตรึง [T01–T13 Test Source](../tests/test_task_022_r2b_semantic_transfer.py) และ [Oracle SHA-256](TASK_022_R2B_STAGE2_ORACLE.sha256) ก่อนแก้ Runtime. ผลที่เห็นก่อนแก้และผลเป้าหมายเก็บแยกใน [ผลราย Target Test ID](TASK_022_R2B_STAGE2_TARGET_BY_ID.json). Frozen Expectations เดิมไม่มีการแก้ไข.

| การตรวจ | ผลที่วัดได้ |
| --- | --- |
| Test-first ก่อนแก้ Runtime | Exit `1`, 15 methods, PASS 4, FAIL 1, ERROR 10. ส่วนใหญ่เป็นผลที่ยังไม่มี Selection หรือ Interface ใหม่. [RED output](TASK_022_R2B_STAGE2_TARGET_RED.txt) |
| Focused หลังแก้ | Exit `0`, PASS 127/127, FAIL 0, ERROR 0, SKIP 0. รวม Oracle ใหม่ 15 methods. [Output](TASK_022_R2B_STAGE2_FOCUSED.txt) |
| Broad Non-Git ราย ID | ก่อนและหลัง Exit `1` เท่ากัน. 950 methods ต่อรอบ, PASS 928, baseline RED 19, SKIP 3. มี 45 failure callbacks, ERROR 0, 12 skip callbacks. ไม่มี delta ของ Method หรือ Subtest. [ก่อน](TASK_022_R2B_STAGE2_REGRESSION_BEFORE.json) · [หลัง](TASK_022_R2B_STAGE2_REGRESSION_AFTER.json) |
| Track B Runner จริงผ่าน stdin | ก่อนและหลัง Exit `0`, 16 Turn ต่อรอบและไม่มี EXCEPTION. ผล 9 Turn ของขั้นตอน Stage 1 ตรงกันใน Session/Turn, Verdict, Plan, Response, Delivery และ Memory. [Input](TASK_022_R2B_STAGE2_RUNNER_INPUT.txt) · [Before](TASK_022_R2B_STAGE2_PUBLIC_BEFORE.txt) · [After](TASK_022_R2B_STAGE2_PUBLIC_AFTER.txt) · [Before/After ราย Turn](TASK_022_R2B_STAGE2_PUBLIC_COMPARISON.json) |
| Delivery Receipt และ Transfer Probe | Exit `0`, 6 กรณี. จับ Receipt ของ T01 และผล `PUBLICATION_UNCONFIRMED` ของ T11 จาก Delivery API เดิม. Short write จบก่อนสร้าง Receipt แบบ `PUBLISHED`. «ผมจะไปเดินเล่นห้าง» โอนกลไกจาก OUTING ไป WALK ได้. «ผมจะไปเที่ยวห้างไม่ได้» และ «ผมจะไปเที่ยวห้างไหม» ไม่ได้ Grant. [Receipt และ Transfer Trace](TASK_022_R2B_STAGE2_RECEIPTS_AND_TRANSFER.json) |

Focused ครอบคลุม Exact, Graph, Lexical Evidence, Frozen Frames, Assessment, Independent Clause, Negation, Modality, Memory, Session Isolation, Publication และ Search Budget. Broad รันเฉพาะรายชื่อที่ตรวจแล้วจาก Stage 1 ด้วยคำสั่งใน [Non-Git runner specification](TASK_022_M2_REGRESSION_CHECK.md) โดยใช้ไฟล์ Stage 1 After สำหรับ Before และไฟล์ Stage 2 Before สำหรับ After. `python3 -B -m scripts.run_tests` ยังรอ Owner เพราะรวม Git integrity tests.

```bash
python3.14 -B -m unittest -v tests.test_task_022_r2b_semantic_transfer.SemanticTransferTests \
  tests.test_task_022_lexical_evidence tests.test_task_022_r2b_project_authorization \
  tests.test_task_022_multi_topic tests.test_task_022_session_memory tests.test_session_foundation \
  tests.test_structured_memory_r21 tests.test_owner_human_evaluation_r2 \
  tests.test_conversation_publication.PublicationRecoveryTests tests.test_task_022_m2_continuity \
  tests.test_task_022_m3_everyday tests.test_thai_pilot_independent_acknowledgment \
  tests.test_thai_pilot_search_budget_preservation tests.test_thai_pilot_search_budget_evidence
python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 B < reports/TASK_022_R2B_STAGE2_RUNNER_INPUT.txt
```

## Public Before/After และ Owner Instructions

| กรณี | Before | After |
| --- | --- | --- |
| «ผมจะไปเที่ยวห้าง» | `UNSUPPORTED` | `PARTIAL`, `SAFE_PARTIAL_RESPONSE`, `ACKNOWLEDGE_EVENT`. ส่ง «เข้าใจครับ คุณจะไปเที่ยว» โดยไม่มีค่าจุดหมาย. |
| «วิ่งมาเป็นฝูง» | `UNSUPPORTED` | `PARTIAL` ใน Analysis. เก็บ `RUN` และ Unknown RAW/NFC `[4,13)` ใน Admission Trace. `NO_SEMANTIC_GRANT`, ส่ง `ABSTAIN`. |
| «หมายถึงประเทศจีนครับ» | `UNSUPPORTED` | คงคำตอบทั่วไปพร้อม `INCOMPLETE_BUDGET_EXHAUSTED` ใน Search Domain. ไม่มีสิทธิ์ Semantic ใหม่. |
| `:fail-next` ก่อน «ผมจะไปเที่ยวห้าง» | สถานะส่งไม่ยืนยัน | เตรียม Plan จาก Partial ได้ แต่ยัง `PUBLICATION_UNCONFIRMED`, `DELIVERED=EMPTY`, Memory `NO_CHANGE`. |

เปิด Runner จากราก Repository ด้วย `python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 B`. เปรียบเทียบ `INPUT`, `STATUS`, `PLAN_TRACE`, `MEMORY`, `PUBLICATION` และ `DELIVERED`. ใช้ `:new` ก่อนเริ่มแต่ละกลุ่มและ `:quit` เพื่อออก. ทดลอง T01, T10 และ T11 ตามตาราง แล้วใช้ข้อความใหม่ที่มีโครงสร้างใกล้กันเพื่อประเมินการตอบ. ประเมินว่าคำตอบรักษา Actor, Modality และ Role ที่ตรวจได้โดยไม่บังคับถ้อยคำตายตัว.

### Stage 1 Owner Verification เดิม 13 ขั้นตอน

| ขั้น | คำสั่งหรือข้อความ | ผลคาดหวังเดิม |
| --- | --- | --- |
| 1 | `:new` | เริ่ม Session ใหม่ |
| 2 | ฉันกำลังทำโครงการห้องสมุด | `WRITE`, `PUBLISHED` |
| 3 | ผมอยากให้หมูกินเยอะๆ | `NO_CHANGE`, Reading/Write Proposal ว่าง, ใช้แผน Pilot |
| 4 | กลับมาเรื่องโครงการห้องสมุด | `TOPIC`, ส่งสำเร็จ |
| 5 | อยากให้หาเล่มง่าย | `WRITE` สำหรับ `INTENT`, อ้าง Focus จากข้อ 4 |
| 6 | จำไว้ว่า เป้าหมายโครงการห้องสมุดคือเปิดวันเสาร์ | `PREPARED`, `PUBLISHED` |
| 7 | เป้าหมายโครงการห้องสมุดที่ฉันฝากจำไว้คืออะไร | `FOUND`, เปิดวันเสาร์, เก็บ Source Turn และ Revision |
| 8 | `:fail-next` | จำลองการส่ง Turn ถัดไปไม่ครบ |
| 9 | แก้เป้าหมายโครงการห้องสมุดเป็นเปิดวันอาทิตย์ | เตรียม `WRITE`, `PUBLICATION_UNCONFIRMED`, `DELIVERED=EMPTY` |
| 10 | เป้าหมายโครงการห้องสมุดที่ฉันฝากจำไว้คืออะไร | `FOUND`, เปิดวันเสาร์, Source Turn/Revision ตรงข้อ 7 |
| 11 | `:new` | Session ID เปลี่ยน |
| 12 | เป้าหมายโครงการห้องสมุดที่ฉันฝากจำไว้คืออะไร | `UNKNOWN`, ไม่มี Source จาก Session ก่อน |
| 13 | `:quit` | ออกจาก Runner |

Codex replay ตรวจลำดับนี้ได้ ส่วน Owner Verification รอผลการทดลองของ Owner โดยตรง.

## Known Limitations และ Closing Gate

ขอบเขตตอบรับ Partial ใหม่จำกัดที่แผนเคลื่อนไหวโดยตรงของผู้พูดที่มีหลักฐาน `INTENDED` และไม่มี Operator คู่แข่งที่กระทบ Claims ที่ตอบ. การแสดง Diagnostics หรือผล `COMPLETE_WITH_READING` ยังไม่ให้ Grant โดยอัตโนมัติ. เก็บการตีความ Argument ที่ซับซ้อนและการตอบคำชี้แจงข้าม Turn ไว้ตามขอบเขตเดิม. Transfer ที่รายงานเป็น Development Probe ในสองตระกูลกริยา. ยังไม่มีผล Held-out หรือข้อสรุปด้านความเข้าใจภาษาไทยทั่วไป.

ตรวจคำสั่งใช้งาน, ข้อจำกัดแพลตฟอร์ม, สถานะ OPEN, ลิงก์, whitespace และ Mermaid แบบ static เทียบซอร์ส. แผนภาพใช้ขอบจาก Selection ผ่าน Semantic Authorization ก่อน Frame Grant และคง Ticket/Receipt ที่ Delivery. ไม่มีการรัน Mermaid renderer. [README](../README.md#system-architecture) · [DESIGN](../DESIGN.md#h-204--featv01-contextual-conversation--task-022-r2-b-stage-2-resource-to-semantics-transfer) · [SHA-256](TASK_022_R2B_STAGE2_SHA256.json)
