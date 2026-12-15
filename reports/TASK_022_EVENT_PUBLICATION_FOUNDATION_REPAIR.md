# TASK-022 · Event Publication Foundation Repair

**`EVENT_PUBLICATION_REPAIR_READY_FOR_INDEPENDENT_REVIEW` · TASK-022 OPEN**

ผล Non-Frozen รอบสุดท้าย **39 PASS / 0 RED / 0 ERROR / 2 BLOCKED subtests** จาก 9 methods, Exit `0`. ครบทั้ง 12 RED เดิมที่เปลี่ยนเป็น GREEN, 23 PASS เดิมที่คงผล และ 4 lineage controls ที่เพิ่ม. Regression ที่กำหนด **95/96 methods** ตรง baseline ทุก Test ID/Subtest ID. [Test-first RED และ Regression Mapping](TASK_022_EVENT_EVIDENCE_LINEAGE_AND_CANDIDATE_ISOLATION.md) · [Executable tests](../tests/test_thai_pilot_event_evidence_isolation.py)

## Root Cause และการแก้

| ขอบ | สาเหตุจาก RED | Runtime Repair |
| --- | --- | --- |
| Event Evidence Lineage | Coverage ตรวจค่า RAW/NFC จึงรับ Evidence คนละ object. การสร้าง Analysis ใหม่ด้วย TextView, Snapshot และ Turn เดิมยังใช้ lexical path ชุดเดิมเพื่อขอ Event Admission ได้ | Event Admission ตรวจ Frame Evidence, Operator และ Modifier ด้วย identity ใน lexical path ที่ issuer ตรวจด้วย exact TextView และ Snapshot. Binding แรกของ TextView ให้สิทธิ์ Event แก่ Analysis นั้น. Analysis อีก instance ที่ใช้ TextView และ Turn object เดิมยังใช้เส้นทางตรวจ Assessment เดิมในขอบที่รองรับ แต่ไม่มีสิทธิ์ Event จาก TextView นี้. Planner ใช้ receipt เดิมและ exact Frame/Act/Relation ก่อนออก Grant. [Source binding](../experiments/thai_pilot/source_binding.py#L62) · [Admission](../experiments/thai_pilot/assessment_binding.py#L274) |
| Event Preview | Frame projection ที่ `selection is None` ยังไปถึง render callback | Frame-derived publication ต้องมี SourceSelection. Planner คง Frozen typed Assessment และ bare role preview. Detached R35 counted acquisition แสดง typed quantity ในข้อความ diagnostic ตาม strategy เดิมโดยไม่มี Grant หรือ Event Realizer. [Grant gate](../experiments/thai_pilot/planner.py#L462) · [Preview routing](../experiments/thai_pilot/planner.py#L566) |
| Candidate Isolation | Structural issue แรกใน selected tuple ล้าง indices ทั้งหมดก่อน Admission lookup | `_result()` กรอง structural rejection ราย index และบันทึกเหตุผล. Candidate ที่เหลืออ้าง indices เดิมของ `Analysis.candidates` และยังต้องผ่าน Admission กับ exact projection gate. Public Pipeline ใช้ Registration ปฏิเสธ invalid candidate ก่อน Arbitration ตามเดิม. [Result](../experiments/thai_pilot/__init__.py#L112) · [Registration](../experiments/thai_pilot/__init__.py#L50) |

PyBot snapshot `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` แยก responder proposals กับการเลือกผล และข้าม responder ที่เกิด exception เป็นรายตัว. รอบนี้คง Registry และ typed lineage ของ Pilot เพราะการทำสำเนา state หรือเทียบพิกัดด้วยค่าไม่ได้ยืนยัน identity ของ Evidence. Python นิยาม `is` เป็นการตรวจ object identity จึงใช้ identity ใน lexical path ที่ตรวจ issuer แล้ว โดยให้ Coverage ตรวจพิกัดต่อไป. ไม่มีการเลือกหรือขยายกฎภาษาและ resource. [PyBot runtime ต้นฉบับ](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/runtime.py) · [Python identity comparisons](https://docs.python.org/3.14/reference/expressions.html#identity-comparisons)

## ผลราย Test ID และ Subtest ID

| ID | Subtest parameters | ก่อน → หลัง | หลักฐานหลังซ่อม |
| --- | --- | --- | --- |
| EEL-01 | `boundary=public,capture,planner,result` | 4 PASS → 4 PASS | exact owner และ Snapshot. เส้นทางเผยแพร่ออก Grant ก่อนส่ง exact Frame ให้ Realizer |
| EEL-02 | `order=A/B,B/A × boundary=capture,planner,result,public` | 8 RED → 8 PASS | Foreign Evidence ไม่มี Admission, Grant 0 และ Realizer 0 |
| EEL-03 | `case=foreign-frame,foreign-modifier,missing-modifier-evidence,same-view-snapshot-and-turn-but-new-analysis` | 4 RED → 4 PASS | ตรวจ Frame และ Modifier เพิ่มจาก Operator. ทั้งสี่กรณีไม่มี Admission, Grant หรือ Realizer |
| EVP-01 | `preview=frame-only,diagnostic-candidate` | 2 RED → 2 PASS | Grant 0 และ Realizer 0 |
| EVP-02 | method | PASS → PASS | เรียก Assessment formatter และคง strategy โดยไม่มี Grant |
| CIS-01 | `order=A/B,B/A × boundary=capture,planner,public` | 6 PASS → 6 PASS | Valid A คงสิทธิ์. Public ปฏิเสธ B ด้วย `INVALID_ACT_SPAN` |
| CIS-01 | `order=A/B,B/A × boundary=result` | 2 RED → 2 PASS | `(0,)` และ `(1,)` ตามลำดับจริง, Grant 1 และ Assessment Realizer 1 พร้อม exact A Frame |
| CIS-01 | `order=B-only × boundary=capture,planner,result,public` | 4 PASS → 4 PASS | Admission 0, Grant 0 และ Realizer 0 |
| GBA-01 | `case=same-owner-graph-event`; `case=snapshot-mismatch,own-and-foreign-graph-event × order=A/B,B/A` | 5 PASS → 5 PASS | คง native Graph proof และ exact Frame ของ valid Event. ปฏิเสธ mismatch และ mixed peer |
| GBA-02 | `case=foreign,mixed × order=A/B,B/A` | 4 PASS → 4 PASS | Foreign graph claims ตกที่ `FOREIGN_GRAPH_PROOF`. Assessment A คง indices และ Grant |
| GBA-03 | `order=A/B,B/A` | 2 BLOCKED → 2 BLOCKED | `NOT_TESTED` สำหรับ native Graph-backed Assessment เนื่องจากยังไม่มี native fixture |

## Regression Comparison

เปรียบเทียบข้อมูลก่อนและหลังแบบ exact Test ID, Subtest parameters และผล unittest รวม **336 records**. Regression 95/96 methods, 240 PASS subtests และ `NEW_REGRESSION=0` ใน suite ที่กำหนด. Frozen S1-A02 เป็น `BASELINE_RED` เดิมและ unittest รายงานเป็น 1 ERROR จาก unpack ของ fixture. รายการราย ID ทั้งหมดตรงกับ Test-first report. [Regression Mapping ราย ID](TASK_022_EVENT_EVIDENCE_LINEAGE_AND_CANDIDATE_ISOLATION.md#regression-mapping-ราย-test-id-และ-subtest-id)

| ชุด | Exit ก่อน → หลัง | Methods PASS/run ก่อน → หลัง | Subtests PASS ก่อน → หลัง |
| --- | --- | --- | --- |
| DAP-01–DAP-14 | 0 → 0 | 14/14 → 14/14 | 33 → 33 |
| Graph Authority / Detached Selection | 0 → 0 | 14/14 → 14/14 | 8 → 8 |
| Graph Ownership | 0 → 0 | 9/9 → 9/9 | 6 → 6 |
| Graph Budget / Search Budget Preservation and Authoritative Replay | 0 → 0 | 15/15 → 15/15 | 23 → 23 |
| Cache / Session / Publication | 0 → 0 | 26/26 → 26/26 | 108 → 108 |
| Frozen S1/S2 focused | 1 → 1 | 7/8 → 7/8 | 17 → 17 |
| R35 · PARTIAL และ ambiguity | 0 → 0 | 10/10 → 10/10 | 45 → 45 |

ตรวจเพิ่มทั้ง Normative Exact Wire หลังแก้ด้วย `tests.test_thai_pilot_normative_exact_wire`. Exit `0`, 18 methods, 97 PASS และ 9 BLOCKED subtests. BLOCKED อยู่ที่ B-01 และ B-18 สำหรับ historical artifact และ B-02 ทั้ง 7 codec arms. ระหว่างแก้พบชั่วคราวว่า guard ที่ห้ามใช้ TextView ซ้ำทุก route กระทบ B-06 3 แขน และการปิด generic preview ทำให้ Frozen S1-P01 bare role ตก 1 แขน. จำกัดสิทธิ์ใหม่ที่ Event Admission และคง explicit role preview แล้วรันซ้ำผ่านทั้งสองกลุ่ม. [Frozen Preview Contract](../docs/thai-pilot-r36-s2-contract.md#b1-semantic-validator)

รันจาก repository root ด้วย `PYTHONHASHSEED=0 python3.12 -B -` บน Darwin arm64, CPython 3.12.13. ใช้ in-memory annotation loader และปิด external-process calls ตาม Test-first replay. รัน `tests.test_thai_pilot_event_evidence_isolation` ก่อนและหลัง. รัน EEL-03 บน Runtime เดิมทันทีหลังเพิ่ม test ได้ Exit `1`, 4 RED / 0 ERROR. รัน final suite ได้ Exit `0`, 9 methods / 39 PASS / 2 BLOCKED subtests. ผ่าน `unittest.TestResult.addSubTest` เพื่อเทียบ successful subtests ด้วย parameters เดิม. [คำสั่ง replay](TASK_022_EVENT_EVIDENCE_LINEAGE_AND_CANDIDATE_ISOLATION.md#การรันซ้ำ)

## Change Integrity

ตรวจ SHA-256 ก่อนและหลังกับ inventory 404 ไฟล์เดิม. 398 ไฟล์ตรงทุกไบต์ โดย canonical manifest digest ของชุดนี้คือ `f93e401e64ec70440f3e06b4083be7b071ce9af33e72bfb566e22d0cdce8f28a`. รวม Production, Knowledge Resources, datasets, Frozen tests, dependencies, CI, README และรายงานเดิม. เมื่อตัดเฉพาะ method EEL-03 ที่เพิ่มออกจากไฟล์ทดสอบ ได้ SHA เดิมตรงทุกไบต์. Runtime inventory คงเดิม. เพิ่มรายงานไฟล์นี้หนึ่งไฟล์.

| ไฟล์ | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `DESIGN.md` | `444aaffd020a4303c0446230db4faf771ff55bd4d75381f9ed39aec87a8c8fcd` | `79632769673770b506f8de1be82c0ecd7a34669f3d73e1b80a0d56a9354a03d0` |
| `experiments/thai_pilot/__init__.py` | `e55c2b8cb09d478b47fc5b6f8f31627a77f65121d23d0ae19fee9fc64c826a2d` | `d5cc79f320316c18994a68e00c9b580fe09e9f0979556001ba843871715508bd` |
| `experiments/thai_pilot/assessment_binding.py` | `55b985122d067e10baaa08ba2e7f995b5f47ebf6bb49a14ba5499e8cdecb06a8` | `89988c512fa6a67785e4aa0b8fffb59942dee625ce5eaf0189e53148a0a2fa63` |
| `experiments/thai_pilot/planner.py` | `d13ac381658bc7ea2a9d0319eccb2473f9d2201cd1065c743ed5b25383f3aa00` | `69e52f453f9ffda40b07cf536f33834ae99409410b7d54a3221d3322984dc1d6` |
| `experiments/thai_pilot/source_binding.py` | `19fa1d0314f006b4c59d5fc3216c6ff72db4d08bee569ff7ed2bc1e450c3a525` | `89682a59bb0fb39f4823324bacac7d49816465d91fff16379924f2de08ace748` |
| `tests/test_thai_pilot_event_evidence_isolation.py` | `7b3bbce0fa8ea0ab93f1702fe4ea5152e4b632d8f566ce8e9e8b1325b0f968b0` | `4158dc42519b7b41df9de120532c5caa14a7aa87a6556c820ce3c9338b30b1f0` |

## Remaining Foundation Gaps

- Native Graph-backed Assessment ทั้งสองลำดับยัง `NOT_TESTED`. Graph-backed Event ที่มี native provenance, foreign/mixed Graph controls และ Snapshot mismatch ผ่านในขอบที่ตรวจ.
- การเปลี่ยน preview ใช้กับ unbound Planner frame projection. Legacy typed Event preview นอก focused baseline ที่คาดข้อความจาก Event Realizer อยู่ในขอบ compatibility ที่ยังไม่ได้ replay. ผลรอบนี้ยืนยัน precise evidence identity, Admission และ exact Frame handoff เท่าที่ oracles ครอบคลุม.
- CPython 3.14.8, Owner Full Suite, Remote CI, Linux, Windows, clean clone และ historical reference replay เป็น `NOT_TESTED`. Full Suite มีเส้นทางตรวจ Source Integrity ที่เรียก Git จึงอยู่ใน Owner Gate.
- ตรวจ README/DESIGN และ Architecture Diagram แบบ static เทียบเส้นทาง Runtime. README Python examples ผ่าน 3/3. ตรวจ Mermaid structure ของ README 1 flowchart / 36 arrows และ DESIGN 3 flowcharts / 51 arrows. ทวน Event Grant ก่อน Realizer, ทิศลูกศร และขอบ Pilot/Production. ตรวจ local links/anchors 13 จุด และ trailing whitespace ผ่าน. คำสั่งตรวจคืน Exit `0`. Mermaid rendering, interactive Terminal และคำสั่งติดตั้งของรอบนี้ยัง `NOT_TESTED`. TASK-022 คง OPEN ระหว่างรอ Owner และ ChatGPT ตรวจอิสระ. [Development History](../DESIGN.md#h-170--featv01-contextual-conversation--task-022-event-publication-foundation-repair)
