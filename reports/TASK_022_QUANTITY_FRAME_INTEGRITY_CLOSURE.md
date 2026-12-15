# TASK-022 · Quantity Frame and Evidence Integrity Closure

**OPEN / NEEDS INDEPENDENT REVIEW**

Admission ปฏิเสธ Frame ที่อ้างจำนวนโดยไม่มี QUANTITY part ที่สอดคล้องกับหลักฐาน. กรณีจาก Independent Review ที่เอา nominal phrase ออกแล้วเปลี่ยน 2 เป็น 9 ขวดไม่ผ่าน Admission และไม่ได้ Publication Grant. Multi-hop Project Graph, WordNet THEME และ Candidate ที่ใช้หลักฐานสองแหล่งร่วมกันยังผ่าน. [Independent finding](TASK_022_PROJECT_GRAPH_CLASSIFIER_INDEPENDENT_REVIEW.md) · [Test-first contract](../docs/task-022-quantity-frame-integrity-contract.md)

## Root Cause และการซ่อม

1. **Producer** `grammar._nominal()` และ `_event()` อ่านจำนวนด้วย `quantity_part()` แล้วส่ง quantity เข้า Frame. `_nominal()` เดิมเก็บ QUANTITY part เฉพาะเมื่อ snapshot เปิด nominal modifiers จึงยังมี counted Frame ที่ขาด phrase structure ในเส้นทาง R23. ตอนนี้ producer เก็บ QUANTITY part เมื่ออ่านจำนวนสำเร็จ แม้ snapshot จะไม่มี nominal modifiers. ไม่มีการเพิ่ม construction. [Nominal producer](../experiments/thai_pilot/grammar.py#L604) · [Event producer](../experiments/thai_pilot/grammar.py#L226)
2. **Admission** ตัวตรวจเดิมคืนผ่านเมื่อ `argument_phrase=None`, ข้ามเมื่อไม่มี QUANTITY part และจำกัดการตรวจเปรียบเทียบจำนวนไว้กับ project graph path. `phrase_is_owned()` ตรวจเฉพาะ operands ที่มีอยู่. ตอนนี้ `_quantity_evidence_issue()` เริ่มจาก assertion ใน Frame และ QUANTITY part. ตรวจ canonical groundings, lexical span ของ cardinal run เต็มช่วง, classifier, Frame Evidence และค่าใน Part/Frame. ใช้ `quantity_part()` เดิมกับ snapshot ที่ bind ให้ owner แล้วเทียบ exact authoritative relations ใน Part. WordNet witness ยังคงทวน role และ Frame ผ่าน `_graph_path_issue()` ตามเดิม. [Admission](../experiments/thai_pilot/assessment_binding.py#L306) · [WordNet registration](../experiments/thai_pilot/source_binding.py#L157)
3. **Publication และ Realizer** Planner ตรวจ projected Frame, Act และ Relation ด้วย identity ของ admitted owner. ก่อนซ่อม Candidate ที่หลุด Admission สามารถได้ Grant และ `nominal_clause()` ใช้ fallback จำนวนจาก Frame ที่ไม่มี phrase. ตอนนี้ Candidate ลักษณะนี้ถูกปฏิเสธก่อนถึง Publication. Planner และ Realizer คงการ render exact admitted Frame และพฤติกรรม preview เดิม. [Frame Grant](../experiments/thai_pilot/planner.py#L474) · [Realizer](../experiments/thai_pilot/realization.py#L184)

R23 regression รอบระหว่างซ่อมพบ `test_same_runtime_with_local_noun_resource` เปลี่ยนเป็น FAIL เพราะ snapshot เก่าประกอบ count ได้โดยไม่สร้าง noun phrase. แก้ที่ producer ให้ส่ง operands เหมือน construction อื่น แล้ว replay คืนผล PASS โดยคง Expected Results เดิม.

อ่าน PyBot `lookup.py::find` ที่ revision เดิมเพื่อเทียบหน้าที่ของ guard ก่อนส่งผลเลือก. ใน Pilot ขอบตัดสินอยู่ที่ Admission ของ owner และรักษาหลักฐานผ่าน Publication. กลไกตรงกลางลดการตรวจซ้ำใน Planner และ Realizer. [PyBot reference](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L4692)

## Diagnostics Authority Assessment

`Candidate.concept_evidence` ถูกส่งผ่าน `used_class_relations()` ไปยัง `Analysis.concept_evidence` เพื่อแสดงผล. การตรวจแบบเดิมใช้ membership ของ canonical edges ใน tuple นี้ประกอบการอนุญาต ทั้งที่ path จริงอยู่ใน QUANTITY part. ตอนนี้ Admission ใช้ exact canonical path ใน Part จาก bound snapshot. การเพิ่ม copied edge เพื่อแสดงผลหรือละ diagnostic projection จึงคงสิทธิ์และคำตอบเดิม. การยืม edge ต่าง snapshot ใน authoritative Part ถูกปฏิเสธ. ข้อมูล diagnostics ยังคงผ่าน structural/immutability checks ที่มีอยู่. [Diagnostic projection](../experiments/thai_pilot/semantics.py#L165) · [Display](../experiments/thai_pilot/interactive.py#L179) · [Authority check](../experiments/thai_pilot/assessment_binding.py#L306)

## Test-first RED → GREEN

รัน CPython 3.14.8 จาก `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14`.

```sh
/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -B -m unittest -q +  tests.test_thai_pilot_quantity_integrity tests.test_thai_pilot_concept_classifier
```

| Control | ก่อน | หลัง |
| --- | --- | --- |
| Q1 ลบ phrase หรือ QUANTITY part × จำนวนเดิมหรือ 9 ขวด | 4 false admissions | 4 ปฏิเสธและไม่มี Grant. Native owner คงสิทธิ์ |
| Q2 เปลี่ยนจำนวน/ลักษณนามของ lexical-ID count | 2 false admissions | ทั้งสองปฏิเสธและไม่มี Grant. Controls ของ Project Graph, WordNet และ copied cardinal คงการปฏิเสธ |
| Q3 เหลือเฉพาะ «สอง» จาก «ยี่สิบสอง» | 1 false admission | ปฏิเสธ. Native Frame คง 22 ขวด |
| Q4 Frame ต่าง Analysis หรือ canonical path ต่าง snapshot | Positive/negative controls ผ่านอยู่แล้ว | คงปฏิเสธที่ Admission/Publication |
| D1 งด diagnostic projection ทั้งที่ Part มี canonical path | 1 false rejection | Admitted และ exact Grant ได้คำตอบเดิม. Diagnostic copy คงผลเดิม |
| QP/P0 | Native, possession, DO→COOK, multi-hop, WordNet และ mixed evidence controls ผ่าน | คง interpretation, exact owner และ Frame Grants ทั้ง A/B และ B/A |

ก่อนแก้ 12 methods มี 8 failing records และ Exit 1. หลังแก้ 12 methods ผ่าน, 0 failure/error/skip, Exit 0. [Development tests](../tests/test_thai_pilot_quantity_integrity.py) · [Graph and WordNet controls](../tests/test_thai_pilot_concept_classifier.py)

## Public Runtime Verification

| Input | Actual semantic result และคำตอบ |
| --- | --- |
| เขาได้น้ำขิงมาสองขวด | ACQUIRE 2 ขวด. «เข้าใจครับ ที่เล่าคือคนที่พูดถึงได้รับน้ำขิง 2 ขวด». คง Project Graph 2 hops. |
| เขาได้น้ำขิงมายี่สิบสองขวด | ACQUIRE 22 ขวด. «เข้าใจครับ ที่เล่าคือคนที่พูดถึงได้รับน้ำขิง 22 ขวด». |
| เขามีจักรยานสามคัน. เขาได้ช้างมาสองตัว และลำดับกลับ | POSSESS 3 คันกับ ACQUIRE 2 ตัว. Project Graph ของจักรยานและ WordNet THEME ของช้างคงแยกตาม Frame. |
| เขามีสมุดของเขา ๒ เล่ม | POSSESS 2 เล่ม. «เข้าใจครับ ที่เล่าคือคนที่พูดถึงมีสมุดของคนที่พูดถึง 2 เล่ม». |
| เขาทำขนมสองชิ้น | DO_ACTIVITY/COOK พร้อม 2 ชิ้นใน Frame. Realizer คงข้อความเดิม «เข้าใจครับ ที่เล่าคือคนที่พูดถึงทำอาหาร». |

Public probe ทั้งหก inputs ได้ SUPPORTED, selected index `(0,)` และ Publication Grant. ลำดับ pair สลับได้โดยไม่ย้าย quantity หรือ evidence ข้าม Frame.

## Regression Comparison และ Change Integrity

Targeted run ใช้ `PYTHONHASHSEED=0` และ `unittest` ตามรายการ selection ใน ledger. ผล **145 methods, 139 PASS, 6 baseline failures, 0 errors/skips, Exit 1**. ตรง H-185 ครบ 351 records (323 baseline matches และ 28 tests/subtests ที่เพิ่มใน H-185). ตรงชุดเสริม 130 records, มี 25 PASS records ใหม่, **NEW_REGRESSION=0**. 6 failures เดิมอยู่ใน detached Planner fixtures ของ R23, R24, R25, R26, R29 และ R32. รอบนี้ไม่รัน Broad Suite. [Ledger ราย Test ID/Subtest ID และคำสั่ง](TASK_022_QUANTITY_FRAME_INTEGRITY_REGRESSION.json)

เทียบ SHA-256, file modes และ symlink targets ในขอบ `experiments/`, `thai_ai/`, `tests/`, `scripts/`, `docs/`, `reports/`, `datasets/`, root entry points/เอกสาร และ interpreter symlinks. 455 → 459 records. Resources, Production Runtime, Tests ที่มีอยู่เดิม และ Frozen Expected Results ตรงฐานรอบนี้. ไม่มีการลบ path หรือเปลี่ยน file modes/symlink targets. ไฟล์ใหม่มี mode `0644`.

| Path | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `experiments/thai_pilot/assessment_binding.py` | `04c80f05048e7e8c963e886ce217d92b4b64185fa7bb6ebaeb44b5f834070100` | `5df7f7ef5462d7b649ac8da90bc41236935f58b42709e7fe987631495d560c52` |
| `experiments/thai_pilot/grammar.py` | `5cceedecf17bfcb5bed7c5dbd6500c50f6e536f111bbff15e87fb67e0cace074` | `147db7f419a8a6a404f4bb567b0bc8b5122e14dbf05e43dbc6aae60811350087` |
| `DESIGN.md` | `bdb884af7d4f48207ab705a5cc8cc6ded53f9c772d3a257a7e98c01554900b9f` | `78427063e2891b731765ed82e5cd2e482268e3a551e775541fa407223dde5dd9` |
| `docs/task-022-quantity-frame-integrity-contract.md` | — | `32fa314366f4b3d318cc3d9c3e77e5e62f9f7856f195d1481a287a7f679c5995` |
| `tests/test_thai_pilot_quantity_integrity.py` | — | `6ebf5ad9afe562372aecba0d5759a1dee2183dc10d1d999c613b24fc2aa73a78` |
| `reports/TASK_022_QUANTITY_FRAME_INTEGRITY_REGRESSION.json` | — | `5f6c2bb4ade2343803bbaeacd520924fefbcf4424187706e53473969cd40e9be` |
| รายงานนี้ | — | ตรวจแยกหลังเขียน |

## Remaining Limitations

- ขอบผลตรวจคือ counted Frame ที่อ้าง quantity และ Grant ของ admitted owner. Diagnostic representation คงความยืดหยุ่นและไม่มีสิทธิ์เพิ่ม. H-185 ยังมีข้อจำกัดเรื่อง classifier «เครื่อง» และ assessment + Project Graph acquisition.
- ตรวจ DESIGN, README และ Mermaid จากซอร์สแบบ static. เส้นทางในแผนภาพเดิมยังตรง Runtime โดย validation ใหม่อยู่ภายใน Candidate Validation stage. Broad Suite, Owner Full Suite, Remote CI และ Mermaid rendering ยัง `NOT_TESTED`. TASK-022 คง OPEN รอ Owner และ ChatGPT ตรวจรับ.
