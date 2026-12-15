# TASK-022 · Generalized Classifier Compatibility and Transfer

**OPEN / NEEDS INDEPENDENT REVIEW**

ยืนยันว่า classifier ที่มีอยู่ใช้กับคำนามเพิ่มได้ผ่าน class relation และใช้ซ้ำใน counted POSSESS, ACQUIRE และอนุประโยคอิสระ การเพิ่มเฉพาะ `นม IS_A เครื่องดื่ม` ในหน่วยความจำอนุญาตให้ grounded sense เดิมใช้ «ขวด» ได้ การอาศัย edge ที่มีอยู่ของ «จักรยาน» และการเพิ่ม «เครื่อง» ผ่าน supplement ยังติดข้อจำกัดคนละจุด จึงเก็บผลพร้อมข้อเสนอโดยคง Python Runtime, schema, validation และ resources ที่จัดส่งเดิม

## Schema Audit และ Root Cause

| ชั้น | สิ่งที่ Runtime ใช้ |
| --- | --- |
| Lexical item | `Word.kind` ระบุ NOUN หรือ CLASSIFIER และ `Sense.concept` ระบุความหมาย. Classifier arguments อาจอ้าง lexeme ID โดยตรง เช่น «เล่ม» ให้สิทธิ์ `p.043` หนังสือ และ `p.153` สมุด. |
| Semantic concept และ class | Arguments แบบ `class.VEHICLE`, `class.ANIMAL`, `class.DRINK` เชื่อมกับ concept ภาษาไทยผ่าน `_CLASS_CONCEPT`. `quantity_part()` ตรวจ concept ตรงหรือเดิน `KnowledgeBase.ancestor_paths()` บน compiled resource relations. ระบบยังมีกรณี unit arguments ว่างซึ่งไม่มีเงื่อนไข class เพิ่มในฟังก์ชันนี้. |
| WordNet THEME | `infer_edges()` ใช้ classifier seam, anchor และ exact noun sense. `quantity_part()` ตรวจ anchor label ของ inferred head. Grammar ทวน predicate, role และ DIRECT scope. Grounded sense มี precedence ตาม R30. |
| Construction | `counted_part()` ประกอบ numeral และ classifier. Grammar จึงใช้ส่วนนี้กับ noun phrase เมื่อ predicate และ scope อนุญาต. หลักฐานเลข/หน่วยยังเก็บใน unresolved POSSESS ได้โดยไม่ยืนยัน THEME. CLASSIFY ใช้ grounded nominal complement ตามสัญญาเดิม. |
| Loader | `read_resource()` อ่าน schema `thai-lexical-kb.1` และต้องพบ source กับ form. `build_knowledge()` ตรวจ grounded endpoints, cycles, duplicates และเงื่อนไข supplement. Project Concept Graph ถูกประกอบเพิ่มจากไฟล์ R15. |

[Classifier composition](../experiments/thai_pilot/phrases.py#L167) · [Grammar](../experiments/thai_pilot/grammar.py#L599) · [Classifier and noun graph inference](../experiments/thai_pilot/noun_inference.py#L158) · [Loader and authority](../experiments/thai_pilot/knowledge.py#L408) · [R30 contract](../docs/thai-pilot-r30-graph-contract.md)

### ข้อจำกัดที่ทำซ้ำได้

1. **จักรยาน/คัน** `concept_graph.direct("จักรยาน")` มี reviewed edge ไป «ยานพาหนะ» แต่ `ancestor_paths("จักรยาน")` ว่าง. Quantity ใช้ดัชนีหลัง. การเพิ่ม `IS_A` คู่เดิมผ่าน JSONL ทำให้ `read_project_graph()` ส่ง edge เดียวกันจากสองแหล่งเข้า `ConceptGraph.build()` และถูกปฏิเสธด้วย `duplicate_concept_edge`. จึงสร้าง snapshot สำหรับ L1/L2 ตาม oracle แรกไม่ได้. Overlay ที่รับได้ยังให้ UNSUPPORTED ในสองกรณีนี้. [R15 edge](../experiments/thai_pilot/concept_graph_r15.json#L8) · [Graph attachment](../experiments/thai_pilot/knowledge_r15.py#L31) · [Duplicate validation](../experiments/thai_pilot/concept_graph.py#L44)
2. **โทรศัพท์/เครื่อง** Device sense มีอยู่และ Project Graph จัดโทรศัพท์เป็นอุปกรณ์. Inventory ไม่มี grounded CLASSIFIER «เครื่อง». การเติม sense ที่อนุญาตเฉพาะ `r15.phone` และ sense ที่ใช้ `class.DEVICE` ถูกปฏิเสธทั้งคู่ด้วย `unreviewed_supplement_grounding`. แบบ `LEXICAL_ONLY` โหลดได้และยังคืน UNSUPPORTED สำหรับ counted ACQUIRE. นอกจากนี้ `_CLASS_CONCEPT` ไม่มี DEVICE และ WordNet DEVICE anchor ที่มีเป็น USE/THEME. [Supplement validation](../experiments/thai_pilot/knowledge.py#L408) · [Class map](../experiments/thai_pilot/phrases.py#L14) · [Reviewed anchors](../experiments/thai_pilot/noun_anchors_r16.json#L9)
3. **Relation-only transport** Typed `Resource` ที่เพิ่มเฉพาะ relation ของ «นม» ผ่าน `build_knowledge()` ได้. การ round-trip Resource เดียวกันผ่าน JSONL reader ถูกปฏิเสธด้วย `empty_lexical_resource` เพราะไม่มี form. การทดลองหลักจึงใช้ JSONL ที่มีรายการ «น้ำเปล่า» และ relations ของทั้งน้ำเปล่าและนม. ใช้ typed relation-only แยกเพื่อแยกสาเหตุจากการเพิ่มรูปคำ. [JSONL reader](../experiments/thai_pilot/knowledge.py#L226)

**ข้อเสนอสำหรับการตรวจรับครั้งถัดไป** พิจารณาให้ compiled classifier compatibility ดึง approved type evidence จากแหล่งเดียวที่รักษา provenance. ตรึง precedence, scope, duplicate validation และ negative controls ก่อนเปลี่ยนกลไก. สำหรับ classifier ใหม่ ให้พิจารณาช่องทางที่ตรวจ review, target lexeme/class และขอบ construction อย่างชัดเจน. การอนุมัติ classifier class ควรมีหลักฐานว่าขอบนั้นใช้ได้จริง รวมทั้งข้อยกเว้นที่จำเป็น แทนการอนุมานจาก taxonomy เพียงอย่างเดียว.

## Resource-only A/B/A และ Cross-family Matrix

**A** คือ `copula_knowledge()`. **B** โหลด `noun_roles.jsonl` แล้วเพิ่ม `น้ำเปล่า` แบบ grounded และ `IS_A เครื่องดื่ม` ของน้ำเปล่ากับนมผ่าน schema เดิมในหน่วยความจำ. **Reverted A** ใช้ baseline snapshot เดิมและ flags เดิม. Fingerprint ของ A ก่อนและหลังตรงกันที่ `d93bc62bafcf8698653785e299ca6659a2fd948a22734222abd02c22cc44a73c`. B คือ `cc0633dc67f83f6c37935a97a7b1d846680f866b1e0e7a369e48fbba0545a7ad`. รัน A/B/A 31 inputs. A ทั้งสองครั้งตรงกันในทุก field ที่ audit เก็บ 31/31. 29/31 ตรง oracle เดิมของรอบนี้. L1/L2 เป็นข้อจำกัดจักรยานที่แยกไว้ข้างต้น. Evidence invariants 9/9 และ loader controls 4/4 ได้ผลตามที่คาด.

| Family / IDs | Classification | Quantity / Acquisition | Independent clauses และแหล่ง license |
| --- | --- | --- | --- |
| Vehicle V1–V3 | «นี่ไม่ใช่รถยนต์» ได้ CLASSIFY− ใน B. | «เขาได้รถยนต์มาสามคัน» คง ACQUIRE 3 คันใน A/B. | «เขามีรถยนต์สามคัน. นี่ไม่ใช่รถยนต์» ได้สอง Frames ใน B. A ใช้ WordNet VEHICLE ใน V2; B ใช้ `IS_A`. |
| Animal A1–A3 | «นี่ไม่ใช่แมว» ได้ CLASSIFY− ใน B. | «เขามีแมวสี่ตัว» คง POSSESS 4 ตัว. «เขาได้แมวมาสี่ตัว» อยู่ในคู่อนุประโยคที่ตรวจ. | «นี่ไม่ใช่แมว. เขาได้แมวมาสี่ตัว» คง CLASSIFY− และ ACQUIRE 4 ตัวใน B. A ใช้ WordNet ANIMAL ใน A2; B ใช้ `IS_A`. |
| Beverage B1–B3 | «นี่ไม่ใช่น้ำเปล่า» ได้ CLASSIFY− ใน B. | «เขาได้น้ำเปล่ามาสามขวด» คง ACQUIRE 3 ขวด. | «นี่ไม่ใช่น้ำเปล่า. เขามีน้ำเปล่าสองขวด» ได้สอง Frames ใน B. A ใช้ WordNet DRINK ใน B2; B ใช้ `IS_A`. |
| Document P1–P3 | «นี่ไม่ใช่หนังสือ» คง CLASSIFY−. | «เขาได้หนังสือมาสามเล่ม» คง ACQUIRE 3 เล่ม. | «เขามีสมุดสามเล่ม. นี่ไม่ใช่หนังสือ» คงสอง Frames ทั้ง A/B โดยใช้ lexeme ID license. |
| Device D1–D3 | «นี่ไม่ใช่โทรศัพท์» คง CLASSIFY−. | «เขาได้โทรศัพท์มาสามเครื่อง» UNSUPPORTED ทั้ง A/B. คง unknown «เครื่อง». | «เขาได้โทรศัพท์. นี่ไม่ใช่โทรศัพท์» คง uncounted ACQUIRE และ CLASSIFY− ทั้ง A/B. |
| Independent relation L1–L4 | เดิมมี grounded «นม» และ «จักรยาน». | «เขามีนมสองขวด» ได้ POSSESS 2 ขวดหลังเพิ่มเฉพาะ relation. «เขามีจักรยานสามคัน» ยัง UNSUPPORTED. | «นี่ไม่ใช่นม. เขาได้นมมาสามขวด» ได้ CLASSIFY− และ ACQUIRE 3 ขวด. คู่จักรยานติดข้อจำกัด edge ซ้ำ. `RELATED` ของนมไม่ให้สิทธิ์ counted POSSESS. |
| Untouched T1–T3 | «นี่ไม่ใช่น้ำผลไม้» ใช้ grounded sense เดิมในคู่ T3. | «เขาได้ช้างมาสามตัว» คง exact graph proof และ «เขามีชาเย็นสามขวด» คง class path สองขั้น. | «นี่ไม่ใช่น้ำผลไม้. เขาได้น้ำผลไม้มาสองขวด» คงทั้งสอง Frames. |

แบ่ง denominator ตามสิ่งที่ใช้สร้าง resource. รถยนต์/แมว/น้ำเปล่าเป็นคำที่มี entries ใน overlay ให้ผล semantic ใหม่ 6 กรณี และคงความหมายจำนวน 3 กรณีขณะเปลี่ยน provenance ตาม R30. นมเป็น relation-only control ให้ผลใหม่ 2/2. จักรยานเป็น control ที่ถูกบล็อก 2/2. Positive controls นอก B จำนวน 8/8 จากหนังสือ/สมุด โทรศัพท์แบบไม่ระบุจำนวน ช้าง ชาเย็น และน้ำผลไม้ คงผล A/B ทุก field ที่เก็บ. กรณีโทรศัพท์แบบนับแยกเป็น unsupported boundary. ชุดนี้เป็น controlled development cases.

Public Analyzer ใช้ exact compiled snapshot และ R30 policy เดิม. Evidence JSON บันทึก semantic frames, lexical paths, selected indices, class evidence, WordNet role/predicate/path, exact ownership, planner strategy และคำตอบ. ตัวอย่าง L4 ตอบ «เข้าใจครับ ที่เล่าคือสิ่งนี้ไม่ใช่นม และคนที่พูดถึงได้รับนม 3 ขวด». T1 คง `pwn:3.0:02503517-n` และ exact THEME witness. [Replay source](TASK_022_CLASSIFIER_COMPATIBILITY_REPLAY.py) · [Actual results](TASK_022_CLASSIFIER_COMPATIBILITY_EVIDENCE.json)

```sh
/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -B -m reports.TASK_022_CLASSIFIER_COMPATIBILITY_REPLAY
```

Replay ออก Exit 1 เพราะเก็บ L1/L2 ที่ไม่ตรง oracle แรกตามจริง.

### Negative Controls

| IDs | Actual |
| --- | --- |
| N1–N3 | «รถยนต์สองตัว», «หนังสือสองเครื่อง», «โทรศัพท์สองคัน» ไม่มี Frame/Grant ทั้ง A/B. ใน B ยังคง exact noun edges. «เครื่อง» คง unknown. |
| N4–N6 | Wrong classifiers ในรูป ACQUIRE/POSSESS เต็มยังไม่ได้ counted Frame, Graph claim หรือ Grant. |
| N7 | «เขามีซซซสองตัว» เป็น PARTIAL คง unknown «ซซซ» และ quantity `(2, "ตัว")` ใน unresolved THEME. คำตอบถามว่า «2 ตัว ที่บอก หมายถึงสิ่งไหนครับ?» โดยงด assertion. |
| N8 | «เขาได้ลามาสองตัว» คง AMBIGUOUS และไม่มี Frame Grant. |
| N9 | «เขาไม่ใช่ครู. ผมอ่านปุ้มมา» คง PARTIAL และ unknown fragment. Grant อยู่ที่ classification เท่านั้น. |

## Oracle Reconciliation จาก H-183

รัน artifact H-183 ซ้ำด้วย CPython 3.14.8. Exit 1 และ stdout ตรงกับ JSON เดิมทุกไบต์. คง `expected`, `passed=false` และผล adjudication เดิมของทั้งสองรายการ.

| H-183 ID | Expected เดิม | Actual และการวินิจฉัย |
| --- | --- | --- |
| N3 «เขาดื่มช้าง» | `NO_ASSERTION` ทั้ง A/B | ทั้งสอง lane ได้ PARTIAL, `DO_ACTIVITY` โดย object ว่าง, ไม่มี Graph proof หรือ THEME assertion. มี Grant ของ activity ที่ใช้ถามชี้แจง. Oracle ครอบคลุมกว้างเกินเงื่อนไขห้าม assign THEME. มีข้อจำกัด Runtime แยกต่างหากที่ selected path อ่าน `ช้า/MANNER + ง/UNKNOWN` และ Planner ถามเฉพาะ «ง». ความต่างเกิดทั้ง A และ B จึงไม่ใช่ผลของ overlay. |
| R2 «เขามีน้ำเปล่าสองขวด» | C ให้ POSSESS 2 ขวด และเงื่อนไขใน harness คาด B ไม่มี assertion | B ให้ POSSESS 2 ขวดผ่าน WordNet DRINK/THEME `pwn:3.0:07936263-n`. C ให้ POSSESS จำนวนเดิมผ่าน grounded head และ `IS_A`. Oracle พลาดความสามารถ baseline. Resource เปลี่ยนที่มาหลักฐานตาม R30. |

[H-183 original evidence](TASK_022_CROSS_CONSTRUCTION_EVIDENCE.json) · [PARTIAL result](../experiments/thai_pilot/__init__.py#L796) · [Clarification](../experiments/thai_pilot/planner.py#L544)

## Targeted Regression และ SHA-256 Integrity

รัน `PYTHONHASHSEED=0` บน CPython 3.14.8 ด้วย `unittest` เฉพาะ noun roles, copula, R30 graph, graph proof ownership, graph authority detached selection, snapshot graph repair, R35 และหก methods ของ R36-S1 ด้าน proof/arbitration/publication. ผล 60 methods, 0 failures/errors/skips, Exit 0. เทียบ `(kind, ID, occurrence)` และผล/รายละเอียดตรง 213 records. `NEW_REGRESSION=0` ในขอบนี้. รอบนี้ไม่มี Broad replay. [Targeted ledger และรายการ Test IDs](TASK_022_CLASSIFIER_COMPATIBILITY_REGRESSION.json)

เทียบ manifest ต้นรอบด้วย SHA-256, file mode และ symlink target. ขอบครอบคลุม `experiments/`, `thai_ai/`, `tests/`, `scripts/`, `docs/`, `reports/`, `datasets/`, root entry points/เอกสาร และ interpreter symlinks สามรายการ. Inventory 445 → 449. Python Runtime, schema, shipped resources, frozen tests และ frozen oracles ตรงฐานต้นรอบ. Modes/targets เดิมตรงและไม่มีการลบ path. ไฟล์เพิ่มเป็น `0644` ทั้งหมด.

| Path | ก่อน | หลัง |
| --- | --- | --- |
| `DESIGN.md` | `6b393a3d2461f331f829641cc0a51b015029af43eb5cac80fd9e7f5a4672f32c` | `abc2ec9e062e8b82f4fd7b926ddd1d37260824283a507ad7ce4265c528d6b507` |
| `reports/TASK_022_CLASSIFIER_COMPATIBILITY_REPLAY.py` | — | `b88c5fcc902b7cca32794bc119c5063ccceac4401d34e379075806aa19b7c549` |
| `reports/TASK_022_CLASSIFIER_COMPATIBILITY_EVIDENCE.json` | — | `ed4623664e4aad9b27d6aa99d46dfd6eaac9af3b97e165bf964b6cf90a49ef9b` |
| `reports/TASK_022_CLASSIFIER_COMPATIBILITY_REGRESSION.json` | — | `889e8f7acefebaa5e9b5852216b778f1e7265403306d4da2824f1471caa565fd` |
| รายงานนี้ | — | ตรวจแยกจากเนื้อหารายงาน |

## Remaining Limitations

- «เครื่อง» ยัง BLOCKED สำหรับ resource-only supplement. «จักรยาน/คัน» ยัง BLOCKED สำหรับการนำ reviewed graph edge เดิมมาใช้ใน classifier path. ผลสำหรับ «ขวด» จำกัดที่ project class license และ count constructions ที่ตรวจ.
- ตรวจ README, DESIGN และ Mermaid diagrams แบบ static. Architecture path ของ runtime เดิมครอบคลุมสิ่งที่ทดลอง. Mermaid rendering, Owner Full Suite, remote CI, Linux/Windows, held-out และ human evaluation ยัง `NOT_TESTED`.
- TASK-022 คง OPEN. ข้อเสนอปรับกลไกกลางรอ Owner และ ChatGPT ตรวจรับ.
