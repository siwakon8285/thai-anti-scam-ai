# TASK-022 · Unified Concept-to-Classifier Resolution

**OPEN / NEEDS INDEPENDENT REVIEW**

กรอบจำนวนใช้ `IS_A` จาก Project Concept Graph ของ snapshot ได้เมื่อ classifier ประกาศ class ที่รองรับ. «จักรยาน/คัน» ใช้ edge เดิมใน POSSESS, ACQUIRE และคู่อนุประโยคอิสระ. รถรางและน้ำขิงยืนยันการใช้เส้นทางหลายขั้นด้วย resources เดิม. Candidate Admission ตรวจ exact graph records และปริมาณจาก lexical operands ที่ Analysis ออกให้. Schema, shipped resources, R30 precedence และ Frozen Expected Results คงเดิม.

## Root Cause และ Data Flow

1. `_semantic_indexes()` สร้าง `KnowledgeBase._relations` จาก JSONL lexical resources. `ancestor_paths()` อ่านเฉพาะดัชนีนี้.
2. `read_project_graph()` รวม relations จาก resources กับไฟล์ R15 เข้า immutable `ConceptGraph`. `attach_project_graph()` ติด Graph เข้ากับ snapshot และใช้มันสร้าง predicate/role licenses. จึงพบ reviewed `จักรยาน IS_A ยานพาหนะ` ผ่าน `snapshot.concept_graph.direct()` ขณะที่ `snapshot.ancestor_paths("จักรยาน")` ว่าง.
3. «คัน» ประกาศ `class.VEHICLE`. เดิม `quantity_part()` หา concept «ยานพาหนะ» ผ่าน `ancestor_paths()` เท่านั้น. เมื่อไม่พบ Grammar ปฏิเสธ counted phrase ก่อน Candidate Admission. การเพิ่ม edge เดิมผ่าน overlay ทำให้ Project Graph รับ key `(concept, relation, target)` ซ้ำจากสองแหล่งและหยุดด้วย `duplicate_concept_edge`. Resource-only replay ใน H-184 และ negative control รอบนี้ทำซ้ำผลนี้ได้.
4. ตอนนี้ `quantity_part()` ใช้ bounded project `IS_A` lookup เมื่อเส้นทางเดิมยังไม่ให้ class license. Quantity part และ Candidate เก็บ edge ต้นฉบับรวม provenance. Candidate validation ทวน operand, จำนวน, direction ของ path และ identity กับ snapshot เดียวกัน. WordNet ยังคงใช้ `GraphEdgeWitness` ตามเส้นทางเดิม. ทั้งสองหลักฐานอยู่ร่วมใน Candidate เดียวได้เมื่อคนละ clause มีหลักฐานของตนเอง.

[Resource index](../experiments/thai_pilot/knowledge.py#L425) · [Project Graph assembly](../experiments/thai_pilot/knowledge_r15.py#L31) · [Duplicate validation](../experiments/thai_pilot/concept_graph.py#L44) · [Classifier resolution](../experiments/thai_pilot/phrases.py#L168) · [Admission](../experiments/thai_pilot/assessment_binding.py#L306) · [Resource-only result H-184](TASK_022_CLASSIFIER_COMPATIBILITY.md)

## Architecture Decision

| ทางเลือก | ความถูกต้อง ต้นทุน และ Explainability |
| --- | --- |
| A · Graph-authoritative พร้อม index ใหม่ | รวมจุดอ่านได้ แต่ต้องย้าย semantic paths และกำหนด precedence ใหม่. การ precompute เพิ่มข้อมูลต่อ snapshot โดย Graph ที่ immutable และ bounded รองรับการตาม edge เดิมอยู่แล้ว. ต้นทุน migration สูงและกระทบ legacy evidence shape. |
| B · Integration Contract ที่จุดตรวจ classifier | **เลือก.** รักษา lexical ID, direct concept, explicit JSONL paths และ WordNet anchor. Project Graph ให้ exact path เมื่อ classifier มี root class ที่อนุญาตและเส้นทางเดิมยังไม่ให้ license. ใช้ Graph traversal เดิมและทวนหลักฐานก่อน Admission. |
| C · ปรับ loading เพื่อใช้ relation เดิมร่วมกัน | การย้าย edge จาก R15 เข้า JSONL เปลี่ยน provenance และ profile ที่เห็นความสัมพันธ์. การ deduplicate overlay เปลี่ยน validation. การเพิ่ม superclass ทางอ้อมเฉพาะคำทำให้ข้อมูล taxonomy มีไว้แก้ช่องว่างของ consumer. เส้นทาง C ที่คง edge ต้นฉบับและ validation ล้วนยังต้องแก้ consumer หรือสร้าง index เพิ่ม. |

Project Graph ส่ง type evidence ได้เมื่อ unit มี class ที่ระบบรู้จัก และ Grammar อนุญาต counted construction. เส้นทาง `RELATED` และ `INSTANCE_OF` ไม่มีสิทธิ์ใน classifier inheritance. Explicit authored path มีลำดับเดิมพร้อมชนิด `ConceptRelation`. New project path ใช้ `GraphEdge`. หากหมดงบ traversal ใช้จุดหยุด `CapacityLimit` เดิม. ความสัมพันธ์ของข้อมูลจึงอยู่ใน snapshot เดิมและ explain ได้จาก records จริง.

อ่าน pinned PyBot `bot/knowledge/lookup.py::find` revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ผ่าน HTTPS. ซอร์สตรวจ compatibility กับ reading ก่อนเลือก entry. Singnoi อธิบายข้อกำหนดทาง syntax, semantics และ pragmatics ของ Thai noun-classifier constructions. นำหลักแยกเงื่อนไขของ construction ออกจาก lexical knowledge มาใช้กับ class gate และ exact source path ของ Pilot. [PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L4692) · [Singnoi](https://digital.car.chula.ac.th/manusya/vol11/iss1/6/)

## Test-first และ Public Runtime Evidence

ตรึง [oracle](../docs/task-022-concept-classifier-contract.md) ก่อนแก้ Runtime. รัน `unittest -q tests.test_thai_pilot_concept_classifier` ด้วย absolute interpreter ของ CPython 3.14.8. RED มี 5 methods, 7 failure records และ Exit 1. G1, G2, T1, T2 และ G3 ทั้งสองลำดับได้ UNSUPPORTED. N4 ติดที่ positive setup ซึ่งยังสร้าง project quantity ไม่ได้. หลังเชื่อม class path ทั้งหก positive cases เป็น GREEN. Negative control ของ N4 ที่ตัดหลักฐานออกพบ RED แยกหลังการแก้ขั้นแรก. Admission จึงทวนทั้ง class path ที่อ้างและ class path ที่จำเป็นจาก operand เดิม. Final suite รวม T4/T5 และ N4 ยืนยัน 6 PASS methods, 22 PASS subtests.

| ID / Family | Input และ Actual | Evidence |
| --- | --- | --- |
| G1/G2 · Vehicle | «เขามีจักรยานสามคัน» → POSSESS 3 คัน. «เขาได้จักรยานมาสองคัน» → ACQUIRE 2 คัน. | Exact `จักรยาน → ยานพาหนะ` พร้อม `R15_PROJECT_GRAPH`. Planner ตอบจำนวนจาก Frame ที่ผ่าน. |
| G3 · Independent clauses | «นี่ไม่ใช่จักรยาน. เขาได้จักรยานมาสองคัน» และลำดับกลับ → CLASSIFY− กับ ACQUIRE+. | Exact Grant ต่อ Frame อยู่กับ selected owner เดียวกัน. คำตอบหนึ่งลำดับคือ «เข้าใจครับ ที่เล่าคือสิ่งนี้ไม่ใช่จักรยาน และคนที่พูดถึงได้รับจักรยาน 2 คัน». |
| T1 · Vehicle transfer | «เขามีรถรางสองคัน» → POSSESS 2 คัน. | `รถราง → ยานพาหนะโดยสาร → ยานพาหนะ`. |
| T2/T4 · Beverage transfer | «เขาได้น้ำขิงมาสองขวด» → ACQUIRE 2 ขวด. «เขาดื่มน้ำขิงสองขวด» → DO_ACTIVITY/DRINK 2 ขวด. | `น้ำขิง → น้ำสมุนไพร → เครื่องดื่ม`. DRINK ใช้ทั้ง verb/THEME license และ classifier license. |
| T3/T5 · Graph composition | «เขาได้ช้างมาสองตัว. นี่ไม่ใช่จักรยาน» → ACQUIRE + CLASSIFY−. «เขามีจักรยานสามคัน. เขาได้ช้างมาสองตัว» และลำดับกลับ → POSSESS + ACQUIRE. | WordNet THEME ของช้างคง exact inference. T5 เก็บ exact Project Graph edge และ exact WordNet proof ใน Candidate เดียวพร้อม Grants ราย Frame. |
| Existing routes | รถยนต์ ACQUIRE 2 คัน, แมว POSSESS 3 ตัว, หนังสือ ACQUIRE 2 เล่ม, นม POSSESS 2 ขวด. | รถยนต์/แมวใช้ WordNet ใน default snapshot. หนังสือใช้ lexeme ID. นมใช้ authored `IS_A` จาก typed in-memory Resource. |
| Device boundary | «เขาได้โทรศัพท์มาสองเครื่อง» → UNSUPPORTED. | Snapshot ยังไม่มี grounded classifier «เครื่อง». |

Transfer probes ใช้ «รถราง», «น้ำขิง» และ «ช้าง» ที่มีหลักฐานจาก resources เดิม. ไม่มีไฟล์ resource ใหม่. ตรวจผ่าน Public `analyze()` ทั้ง default หรือ explicit snapshot เดียวกัน. Tests ตรวจ selected index, exact Frame/Grant, issued operands และ GraphEdge provenance. [Public test source](../tests/test_thai_pilot_concept_classifier.py)

## Negative Controls

- N1 ใช้ «ตัว» กับจักรยานและ «เครื่อง» กับโทรศัพท์แล้วไม่มี Frame/Grant. N3 เติม `RELATED` หรือ `INSTANCE_OF` ไปยังยานพาหนะผ่าน public builder แล้วโทรศัพท์ยังใช้ «คัน» ไม่ได้.
- N2 พยายามเพิ่ม project edge เดิมแล้วได้ `duplicate_concept_edge` ตามสัญญา. N4 ปฏิเสธ copied edge, same-value edge ต่าง snapshot, class proof ที่หาย และจำนวนที่เปลี่ยน โดย original admission ยังอยู่.
- N5 «เขาได้ลามาสองตัว» คง AMBIGUOUS. «เขามีซซซสองตัว» คง PARTIAL พร้อมช่วง OOV และการถามชี้แจง. ทั้งคู่ไม่มี counted assertion.

## Targeted Regression และ Change Integrity

ใช้ CPython 3.14.8 จาก `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14` พร้อม `-B`, `PYTHONHASHSEED=0` และ `unittest`. ขอบรวม R15, R22, R28, R30, R35, R36-S1 เฉพาะหก methods ที่ตรวจ proof/arbitration/publication และโมดูล copula, noun roles, graph ownership, detached selection และ snapshot graph. 90 methods, 0 failures/errors/skips, Exit 0. เทียบ `(kind, test ID, occurrence)` และรายละเอียดกับ H-182 ได้ 323 records เดิมตรงทั้งหมด และ 28 PASS records ใหม่. `NEW_REGRESSION=0` ในชุดที่ตรวจ. รอบนี้ไม่ได้รัน Broad Suite. [รายการ Test IDs และผลเปรียบเทียบ](TASK_022_CONCEPT_CLASSIFIER_REGRESSION.json)

ตรวจ SHA-256, file modes และ symlink targets เทียบ manifest ต้นรอบ. ขอบครอบคลุม `experiments/`, `thai_ai/`, `tests/`, `scripts/`, `docs/`, `reports/`, `datasets/`, root entry points/เอกสาร และ interpreter symlinks สามพาธ. Inventory 449 → 453. ไฟล์เดิมอื่นรวม shipped resources, Frozen Tests, Frozen Expected Results และ Production Runtime ตรงเดิม. ไม่มี path หายหรือ mode/target เดิมเปลี่ยน. ไฟล์เพิ่มมี mode `0644`.

| Path | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `experiments/thai_pilot/phrases.py` | `07c3b6c36f8205d945c268e54961c05fb164eaada2fe01eaa978bb42d7c8654e` | `a006ce89610907160fccc5e246d20ebea41e909900bc1a4014ff458a04eeeed6` |
| `experiments/thai_pilot/assessment_binding.py` | `bda60f9fa4a006a1374c7b4c2deb6c8e7040b2d3c14f00f147377d78b9daf840` | `04c80f05048e7e8c963e886ce217d92b4b64185fa7bb6ebaeb44b5f834070100` |
| `DESIGN.md` | `abc2ec9e062e8b82f4fd7b926ddd1d37260824283a507ad7ce4265c528d6b507` | `bdb884af7d4f48207ab705a5cc8cc6ded53f9c772d3a257a7e98c01554900b9f` |
| `README.md` | `dd859f5a7c90b8edd6a9a593fc9448a50219fdbabba9cf6600263e8c561e235e` | `1d36c9a0dc7d3a665af8a6590bee6f687b3e8210a9ade28fb38d99f356c6ffc6` |
| `docs/task-022-concept-classifier-contract.md` | — | `290286e28fac0aaf7334aa5bf51ae79d0883ccbb2873c2f31816547fb10bf5b3` |
| `tests/test_thai_pilot_concept_classifier.py` | — | `abb841d3e5949f85bc434b18fb40fdec114e3f7fb1fe6bb451a4d425c8c072ad` |
| `reports/TASK_022_CONCEPT_CLASSIFIER_REGRESSION.json` | — | `b186469cee13546f8eab310e7dae469efc5ef264e7db2c1765064008aaa50bc4` |
| รายงานนี้ | — | ตรวจ SHA-256 แยกจากเนื้อหารายงาน |

## Remaining Limitations

- «โทรศัพท์/เครื่อง» ยังไม่มี classifier license. Exploratory «เขาไม่ดี. เขาได้จักรยานมาสองคัน» ยัง UNSUPPORTED ตามเงื่อนไขคู่ assessment กับ SHARE/ACQUIRE ที่ต้องมี WordNet `graph_inferences`. Project class path ให้หลักฐานลักษณนาม. การขยายคู่ assessment ต้องตรวจ contract แยก. [Composition guard](../experiments/thai_pilot/grammar.py#L1200)
- ตรวจ README, DESIGN และแผนภาพแบบ static โดยเทียบเส้นทาง Snapshot → Quantity composition → Candidate validation กับซอร์ส. Mermaid rendering, Broad รอบนี้, Owner Full Suite, Remote CI, Held-out และ Human Evaluation ยัง `NOT_TESTED`. TASK-022 คง OPEN.
