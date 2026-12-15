# TASK-022 · Independent Findings Test-first RED

**`NEEDS_REVISION` · TASK-022 OPEN · รอ Owner และ ChatGPT ตรวจรับ Contract**

รัน executable Non-Frozen ชุดใหม่ได้ **18 PASS / 12 RED / 0 ERROR / 2 BLOCKED subtests** จาก 8 methods, Exit `1`. Regression ก่อนและหลังเพิ่มเทสต์ตรงกัน **95/96 methods** และ Non-Frozen เดิมคง **39 PASS / 2 BLOCKED subtests**. Contract ด้าน exact Frame, isolation, semantic evidence และ grounding ตรึงไว้ก่อนรันชุดใหม่. [Proposed Test Contract](../docs/task-022-independent-findings-test-contract.md) · [Executable Tests](../tests/test_thai_pilot_independent_findings.py)

## Root Cause และ Exact Frame Authorization

| Test ID / Subtest ID | สถานะ | หลักฐานจากซอร์สและผลรัน |
| --- | --- | --- |
| `AUD-PUB-01` · `check=meaning` | PASS | `READ/ADDRESSEE/QUESTIONED`, 2 เล่ม, `CONFIRM` และ `CONFIRM_LIMIT/UNAVAILABLE` ตรง oracle |
| `AUD-PUB-01` · `check=exact-realizer-frame` | RED | `_plan_with_frame_grants()` ออก Grant ก่อน render จากนั้น confirmation branch ใช้ `replace(frame, modality=…)` และส่ง object `DIRECT/ASSERTED` ใหม่ให้ `nominal_label`, `event_message` และ `_time_label`. Trace ไม่พบ exact accepted Grant ของ object ที่ทั้งสามรับ. [Grant gate](../experiments/thai_pilot/planner.py#L462) · [Confirmation](../experiments/thai_pilot/planner.py#L750) |
| `AUD-PUB-02` · `check=meaning` | PASS | Goal คง `PURPOSE/INTENDED`, shared actor และ Relation `PURPOSE/SHARED_ACTOR` ใน Analysis. ข้อความตอบยังสื่อ purpose |
| `AUD-PUB-02` · `check=exact-realizer-frame` | RED | `_report_chain()` สร้าง goal Frame ใหม่ที่ actor ว่างและ modality เป็น `ASSERTED`. `nominal_label`, `event_message` และ `_time_label` รับ Frame ใหม่ที่ไม่มี exact accepted Grant. [Purpose rendering](../experiments/thai_pilot/planner.py#L872) |

สองข้อแรกใช้ Public Analyzer โดยไม่แทน parser หรือ Realizer. Profiler บันทึก object ของ Grant ตอน constructor คืนค่าและบันทึก Frame พร้อม Grant ที่มีอยู่ ณ เวลา Realizer เริ่มทำงาน. Oracle ทวน accepted witness, admitted owner, exact TextView และ Snapshot. เกณฑ์เปิดทางให้ derived Frame ที่ได้รับ authorization และ Grant ของตนเอง.

## Candidate Isolation Matrix

`AUD-ISO-01` เสนอ native A และ B ที่ใช้ lexical path ของ A แต่เปลี่ยน nested Operator Evidence เป็น object ค่าเท่ากันจาก Analysis อื่น. `candidate_structure_issue()` ยอมรับรูปทรงของ B. `capture()` กัน B ที่ Admission. `_result()` กรอง indices ได้ A ในรอบแรก แต่เมื่อเห็น Frame ที่ไม่มีใน selected candidates ก็ล้างทั้ง selection. [Binding](../experiments/thai_pilot/source_binding.py#L274) · [Result filter](../experiments/thai_pilot/__init__.py#L150)

| Subtest projection | A/B | B/A | ผลที่สังเกต |
| --- | --- | --- | --- |
| `capture` | PASS | PASS | A เป็น admitted owner เดียว |
| `A-only` | PASS | PASS | `_result()` คง `(0,)` หรือ `(1,)` และส่ง exact A Frame |
| `A+B` | RED | RED | ทั้งคู่คืน `()` และไม่ออก Grant แม้ projection มี exact A Frame และ Act โดยไม่มี Relation |
| `B-only` | RED | RED | ทั้งคู่คืน `()` และไม่ออก Grant. การงดเผยแพร่ถูกต้อง แต่ selection ของ A หายไป |

## Semantic Evidence Validation Matrix

`AUD-SEM-01` เป็น **Internal Fault Injection**. เปลี่ยน `START → STOP` โดยใช้ object Evidence ของ «เริ่ม» จาก issued path เดิม. ตัวตรวจใน `validate_candidate_evidence()` ยืนยัน identity ของหลักฐานและ Coverage โดยยังไม่ตรวจความหมายของ Event phase เทียบ lexical entry. ผล Public seam ยืนยันการรับ Candidate จาก Grammar handoff ที่ถูกเปลี่ยนในเทสต์. Native public text ถูกตรวจแยกใน `AUD-SEM-02`. [Event evidence validation](../experiments/thai_pilot/assessment_binding.py#L274)

| Test ID | Subtest ID | สถานะ | ผลที่สังเกต |
| --- | --- | --- | --- |
| `AUD-SEM-01` | `handoff=grammar-seam` | PASS | Handoff ได้ phase `STOP` และ exact Evidence เดิมทุก Operator ตาม contrast |
| `AUD-SEM-01` | `handoff=registration` | RED | Registered owner ถูกสร้างและไม่มี rejection reason |
| `AUD-SEM-01` | `handoff=capture` | RED | Candidate ที่แก้ phase ได้ admitted owner หนึ่งรายการ |
| `AUD-SEM-01` | `handoff=planner` | RED | Direct Planner คืน PublicationDecision `ACCEPTED` |
| `AUD-SEM-01` | `handoff=public-intake` | RED | Public Registration รับข้อเสนอจาก Grammar seam |
| `AUD-SEM-01` | `handoff=public-publication` | RED | Public Pipeline คืน PublicationDecision `ACCEPTED` |
| `AUD-SEM-02` | `phase=START`, `phase=STOP` | PASS 2/2 | Native public controls คง phase และข้อความตาม lexical evidence พร้อม exact accepted Grant |

## Answer Grounding Matrix และ Exploratory

`AUD-GRD-01` ตรวจ semantic field จาก Frame และ cue ที่ข้อความตอบใช้. สำหรับ «ฉันอ่านแล้ว» Frame มี `object=None`, แต่ `_activity_label()` คืน `_ACTIVITY["READ"]` เป็น «อ่านหนังสือ» และ fallback นำไปปรากฏในคำตอบ. ข้อกล่าวอ้างจาก lexical fallback จึงเจาะจงกว่าหลักฐานที่วิเคราะห์ได้. [Activity label](../experiments/thai_pilot/planner.py#L36) · [Response fallback](../experiments/thai_pilot/planner.py#L801)

| Subtest field | `case=present` | `case=omitted` |
| --- | --- | --- |
| `object` | PASS · กล่าวถึง «สมุด» ที่อยู่ใน Frame | RED · คำตอบ «เข้าใจครับ เรื่องอ่านหนังสือที่เล่า» เพิ่ม «หนังสือ» |
| `actor` | PASS · อ้าง actor ที่มีหลักฐาน | PASS · ไม่เติมผู้กระทำ |
| `amount` | PASS · ระบุ 2 เล่ม | PASS · ไม่เติมจำนวน |
| `time` | PASS · คง «เมื่อเช้า» | PASS · ไม่เติมเวลา/วันที่ที่ตรวจใน oracle |
| `relation` | PASS · คง cue «เพื่อ» | PASS · ไม่เติม purpose |

`AUD-EXP-01` รัน Public Analyzer เพิ่มด้วย `external_vocabulary=False`, Exit `0`. «เมื่อเช้าฉันอ่านสมุด» ได้ `SUPPORTED / PAST / SHARE / ACKNOWLEDGE_EVENT` พร้อม Grant ส่วน «ฉันอ่านสมุดเมื่อเช้า» ได้ `UNSUPPORTED` และไม่มี Frame, Act หรือ Grant. ผลนี้เป็น Exploratory ด้านตำแหน่ง time adjunct. Absolute-date probes «วันนี้วันจันทร์» และ «เมื่อวานวันจันทร์» ได้ `UNSUPPORTED` ทั้งคู่ จึงยังไม่มี positive control สำหรับ absolute-date grounding.

## Graph-backed Assessment Status

| Test ID / Subtest ID | สถานะ | Native public trace |
| --- | --- | --- |
| `AUD-GBA-01` · `order=A/B` | BLOCKED | «เขาไม่ดี. เขาได้รถยนต์มาสองคัน» · producer witness 1, reparse 16 calls, candidates 0, typed assessments 0, `UNSUPPORTED` |
| `AUD-GBA-01` · `order=B/A` | BLOCKED | «เขาได้รถยนต์มาสองคัน. เขาไม่ดี» · producer witness 1, reparse 16 calls, candidates 0, typed assessments 0, `UNSUPPORTED` |
| `AUD-GBA-02` · method | PASS | Graph Event «เขาได้รถยนต์มาสองคัน» ผูก exact producer witness, edge, proof, Evidence, Analysis, TextView และ Snapshot กับ admitted owner |

Graph reparse ทั้งสอง order ใช้ `conversation_foundation=False` เพราะ call site ส่ง `compositional` และ options อื่น แต่ไม่ส่ง `conversation_foundation`. Grammar เปิด typed Assessment เมื่อทั้งสอง flags เป็นจริง. จุดหยุดที่ trace เห็นอยู่ก่อน Candidate Admission. การ forward flag ยังเป็นสมมติฐานที่ต้องตรวจด้วย native graph-backed Assessment ในรอบซ่อม. Graph probes ส่งคืนผลเดิมของ producer และ parser. [Graph reparse](../experiments/thai_pilot/__init__.py#L465) · [Assessment mode](../experiments/thai_pilot/grammar.py#L1353)

## Regression Comparison

รันจาก repository root ก่อนเพิ่มไฟล์เทสต์และหลังเพิ่มไฟล์. ใช้ `PYTHONHASHSEED=0 python3.12 -B -` บน Darwin arm64, CPython 3.12.13, in-memory deferred annotations และ guard ที่กัน external process กับ socket. Collector ใช้ `unittest.TestResult.addSubTest` ทำให้เทียบได้ทั้ง PASS, FAIL, ERROR และ skip รายแขน. สำหรับชุดใหม่ให้เลือก `tests.test_thai_pilot_independent_findings` ใน replay wrapper. [Focused replay wrapper และ Test Mapping](TASK_022_EVENT_EVIDENCE_LINEAGE_AND_CANDIDATE_ISOLATION.md#การรันซ้ำ)

| ชุด | ก่อน → หลัง | Exit |
| --- | --- | --- |
| Non-Frozen เดิม | 9 methods, 39 PASS / 2 BLOCKED → ผลเดิม | `0 → 0` |
| DAP / Graph Authority / Graph Ownership | 14/14, 14/14, 9/9 → ผลเดิม | `0 → 0` |
| Graph/Search Budget / Cache-Session-Publication / R35 | 15/15, 26/26, 10/10 → ผลเดิม | `0 → 0` |
| Frozen S1/S2 focused | 7/8 → 7/8. `BASELINE_RED` เดิมคือ `test_a02_retains_unconfirmed_local_evidence_after_required_path_limit` ที่ unpack ไม่สำเร็จ (`ERROR`) | `1 → 1` |
| Normative Exact Wire | 18 methods, 97 PASS / 9 BLOCKED → ผลเดิม. B-01/B-18 historical arms และ B-02 codec ทั้ง 7 arms ยัง BLOCKED | `0 → 0` |
| Independent Findings ใหม่ | 8 methods, 18 PASS / 12 RED / 2 BLOCKED subtests. Method PASS 2, RED 5, BLOCKED 1 | `1` |

เทียบ Test ID, Subtest ID และ outcome ตรงกันทุกแถวใน regression เดิม **336 records**, Non-Frozen เดิม **49 records** และ Normative **121 records**. `NEW_REGRESSION=0` ในชุดที่มี baseline. ข้อผิดพลาด 12 แขนของชุดใหม่เป็น Behavioral RED สำหรับ Contract รอบนี้. [Regression Matrix ราย ID](TASK_022_EVENT_EVIDENCE_LINEAGE_AND_CANDIDATE_ISOLATION.md#regression-mapping-ราย-test-id-และ-subtest-id) · [H-170 baseline](TASK_022_EVENT_PUBLICATION_FOUNDATION_REPAIR.md#regression-comparison)

## Proposed Runtime Repair Plan

1. ส่ง exact granted Frame ผ่าน Realizer และแยก rendering options ของ CONFIRM/PURPOSE ออกจาก semantic Frame. หากต้องมี derived Frame ให้ตรึงเกณฑ์ version, owner, scope และ Grant สำหรับ object ที่จะถูกใช้จริง.
2. แยกการกรอง selected indices จากการตรวจ projection ใน `_result()`. รักษา exact A projection ที่ตอบได้โดยอิสระ. ตรวจ endpoint และ dependency ก่อนเปลี่ยน projection หลาย Frame. เมื่อประกอบต่อไม่ได้ ให้งดเผยแพร่พร้อมเก็บ admitted selection.
3. ตรวจ phase kind/value และ lexical license ด้วย exact Evidence ก่อน Admission. คง lexical scope และข้อยกเว้นของ operators หลายตัวโดยทดสอบ START/STOP controls และ replay Frozen.
4. ให้ Activity label ใช้กริยาที่รักษาบทบาทว่างเมื่อ Theme ขาด. ตรวจข้อกล่าวอ้างเรื่อง actor, object, amount, time และ relation จาก Frame หรือ Context ที่มีสิทธิ์ ก่อนขยายรูปถ้อยคำ.
5. ตรวจการส่ง conversation foundation policy จาก Analyzer สู่ graph reparse แล้วหาหลักฐาน native จาก producer ถึง Assessment Admission. เก็บ `BLOCKED` จนได้ exact owner และ witness ของ Candidate ที่มี Assessment จริง. ทบทวน time adjunct ท้ายประโยคเป็นข้อเสนอคนละขอบกับ repairs ข้างต้น.

## Change Integrity และข้อจำกัด

- Manifest ก่อนงานมี **427 entries** ครอบคลุม 405 files, 19 directories และ symlinks ของ interpreter 3 รายการ. SHA-256 `17b23509032c2d0d0cedf6fce3a61dbca6a8a34141e52c5eb249b33f615b7534`. เปรียบเทียบ path, file-content SHA-256, mode และ symlink target. Existing entries **426/427** ตรงทั้งหมด. การเปลี่ยนไฟล์เดิมมีเฉพาะ Development History/Progress ใน `DESIGN.md` จาก SHA-256 `79632769673770b506f8de1be82c0ecd7a34669f3d73e1b80a0d56a9354a03d0` เป็น `f847dccfd9f79e22584e084199d0c1daade5803417ed76e5c562c948d8cd332a`. เพิ่ม test, contract และรายงาน รวม **430 entries** หลังงาน. Runtime, resources, Frozen Tests, Expected Results เดิม และ dependency pins ตรงก่อนงาน.
- Documentation Consistency และ Architecture Diagram Review แบบ static ได้ Exit `0`. Python examples ใน README ผ่าน 3/3, syntax ของ test ผ่าน AST parse และ local links/anchors ใหม่ 19 จุดผ่าน. README มี 1 Mermaid flowchart / 36 arrows และ DESIGN มี 3 / 51. แผนภาพแสดงตำแหน่ง Gate ตามซอร์ส ส่วนผลหลัง Gate ที่ต่างจากสัญญาอยู่ใน Root Cause ข้างต้น. Mermaid rendering และ interactive Terminal ยัง `NOT_TESTED`.
- `CPython 3.14.8`, Owner Full Suite, Remote CI, Windows, Linux และ cross-platform replay ยัง `NOT_TESTED`. Symlink ของ reference interpreter มี target เดิม แต่ไฟล์ target ไม่มีในเครื่อง. Owner Full Suite มีเส้นทางที่เรียก Git. TASK-022 ยัง OPEN. [Development History](../DESIGN.md#h-171--featv01-contextual-conversation--task-022-independent-findings-test-first-consolidation)
