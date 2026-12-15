# TASK-022 · Cross-Construction Knowledge Generalization

**OPEN / NEEDS INDEPENDENT REVIEW**

Public Analyzer ใช้ resource เดิมของ «รถยนต์» และ «แมว» กับการยืนยันประเภท การครอบครองหรือการได้มาแบบนับ และคู่อนุประโยคที่ยังไม่ได้ใช้สร้าง resource. คำนามนอก overlay คงผลที่ตรวจใน 12/12 cases. การทดลองแยกกับ «น้ำเปล่า» ในหน่วยความจำแสดงว่า schema เดิมใช้หลักเดียวกันกับกลุ่มเครื่องดื่มได้. รอบนี้คง Python Runtime, schema, resource ที่จัดส่ง และสัญญา R30.

## Knowledge Coverage Audit

| Family | Lexical category และ semantic concept | ความสัมพันธ์และ classifier | WordNet THEME และ construction |
| --- | --- | --- | --- |
| Vehicle · รถยนต์ | A ไม่มี exact project binding. B ใช้ grounded NOUN `noun-roles.car.sense`. | B มี `IS_A ยานพาหนะ`. «คัน» ใช้ `class.VEHICLE`. | A ใช้ VEHICLE ใน counted POSSESS. B ใช้ class path ใน construction เดิมและ grounded complement ใน CLASSIFY. |
| Animal · แมว | A ไม่มี exact project binding. B ใช้ grounded NOUN `noun-roles.cat.sense`. | B มี `IS_A สัตว์`. «ตัว» ใช้ `class.ANIMAL`. | A ให้สอง compatible WordNet proofs ใน counted ACQUIRE ที่ตรวจ. B เลือก grounded noun และ class path. |
| Books · หนังสือ, สมุด | ทั้งสอง snapshot มี grounded NOUN `s.043` และ `s.153`. | «เล่ม» อนุญาต lexeme IDs `p.043` และ `p.153` โดยตรง. | CLASSIFY, counted ACQUIRE/POSSESS และคู่อนุประโยคผ่าน lexical evidence. |
| Device · โทรศัพท์ | Grounded device NOUN `r15.phone.device` และ lexical-only verb ที่แยกกัน. | Project Concept Graph มี `โทรศัพท์ → อุปกรณ์`. ทั้ง A และ B ไม่มี grounded classifier «เครื่อง». | CLASSIFY และ uncounted ACQUIRE ผ่าน. Counted ACQUIRE ยัง UNSUPPORTED. DEVICE anchor ของ WordNet ผูกกับ USE/THEME และไม่ได้ให้ classifier license แก่ ACQUIRE. |
| Animal · ช้าง | ทั้ง A และ B ไม่มี exact grounded binding. | «ตัว» ใช้ ANIMAL anchor กับหลักฐานจำนวน. | ACQUIRE/POSSESS และ independent clause มี exact THEME witness. CLASSIFY ยัง UNSUPPORTED. |
| Beverage · ชาเย็น | Grounded NOUN `r14.iced_tea.noun` ใน A/B. | `ชาเย็น → เครื่องดื่มเย็น → เครื่องดื่ม`. «ขวด» ใช้ `class.DRINK`. | CLASSIFY และ counted ACQUIRE/POSSESS ใช้ grounded noun และ class path สองขั้น. |
| Beverage · น้ำเปล่า | A/B ไม่มี exact project binding. C สร้าง grounded noun ใน RAM. | C เพิ่ม `IS_A เครื่องดื่ม` และใช้ «ขวด» เดิม. | B ให้ counted POSSESS ผ่าน DRINK/THEME อยู่แล้ว. C เพิ่ม classification และคู่อนุประโยค พร้อมคงความหมายของจำนวนด้วยหลักฐาน lexical class. |

Sources of truth คือ `Word.kind` สำหรับ category, `Sense.concept` สำหรับ concept, `ConceptRelation` สำหรับความสัมพันธ์ และ classifier arguments สำหรับ lexical ID หรือ class ที่ใช้ได้. `_semantic_indexes()` ตรวจ endpoints, grounded noun ของ `IS_A`, duplicates และวงจร. `quantity_part()` ตรวจรูป numeral/classifier และ ancestor path. `_counted_anchors()` และ `infer_edges()` ใช้ seam, predicate, exact lemma, scope และ WordNet anchor เพื่อขอ THEME. Semantic role เกิดจาก construction ของ occurrence นั้น. `_classification()` ใช้ grounded nominal complement จึงไม่ยืม inferred THEME สำหรับ CLASSIFY. [Compiler](../experiments/thai_pilot/knowledge.py#L408) · [Classifier](../experiments/thai_pilot/phrases.py#L167) · [Inference](../experiments/thai_pilot/noun_inference.py#L158) · [Classification](../experiments/thai_pilot/grammar.py#L522) · [R30](../docs/thai-pilot-r30-graph-contract.md)

## Resource-only A/B และ Public Runtime Evidence

- **A** ใช้ `copula_knowledge()`. **B** โหลด `noun_roles.jsonl` จาก H-182 ตามเดิม. ตรึง CPython 3.14.8, `thai-lexical-kb.1`, profile E และ flags ของ Pilot. รัน A/B/A ต่อ input ทั้ง 27 รายการ. ผล A รอบแรกและรอบสุดท้ายตรงกันในทุก field ที่ audit เก็บ 27/27.
- **C** เพิ่มคำนาม «น้ำเปล่า» และ `IS_A เครื่องดื่ม` เข้า B ในหน่วยความจำ. ใช้ schema เดิมและ classifier «ขวด» เดิม. นับแยกจาก A/B. «น้ำเปล่า» เป็นคำที่ใช้สร้าง resource C จึงจัดเป็นการตรวจกลไกกับ resource ใหม่.
- **Transfer นอก resource** คัด «หนังสือ», «สมุด», «โทรศัพท์», «ช้าง» และ «ชาเย็น» ซึ่งไม่ได้ใช้สร้าง B หรือ C. ตรวจกรณีผสมที่ประกอบจากคำนามเหล่านี้เพิ่มเติม. ชุดนี้เป็น controlled development/exploratory มี input เปิดเผย.

รันจาก repository root ด้วยคำสั่งด้านล่าง. ผล oracle ฉบับแรกได้ Exit 1 จาก N3 และ R2 ตามรายละเอียดถัดไป. JSON เก็บ expected และ actual แยกกัน พร้อม lexical paths, selected indices, semantic frames, class path, WordNet path, evidence spans, grants, strategy และ actual response. ตรวจ CandidateOwner, Frame, Evidence และ Graph edge ด้วย object identity จาก Analysis จริง. สำหรับ Graph proofs ที่เทียบเท่ากัน รวบรวม exact edges จาก registered equivalent owners ของ selected owner ด้วย. [Replay](TASK_022_CROSS_CONSTRUCTION_REPLAY.py) · [Public evidence](TASK_022_CROSS_CONSTRUCTION_EVIDENCE.json)

```sh
/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -B -m reports.TASK_022_CROSS_CONSTRUCTION_REPLAY
```

### Cross-Construction Transfer Matrix

| Family และ Test IDs | Classification | Acquisition / possession และ classifier | Independent clauses | Evidence และผล |
| --- | --- | --- | --- | --- |
| รถยนต์ V1–V3 | «นั่นใช่รถยนต์» ให้ CLASSIFY+ ใน B. | «เขามีรถยนต์ ๓ คัน» ให้ POSSESS 3 คัน ทั้ง A/B. | «นี่ไม่ใช่รถยนต์. เขามีรถยนต์สามคัน» ให้ CLASSIFY− และ POSSESS ใน B. | A ใช้ WordNet; B ใช้ `IS_A`. Construction transfer 3/3. |
| แมว A1–A3 | «นี่ใช่แมว» ให้ CLASSIFY+ ใน B. | «เขาได้แมวมาสี่ตัว» ให้ ACQUIRE 4 ตัว ทั้ง A/B. | «เขาได้แมวมาสี่ตัว. นั่นไม่ใช่แมว» ให้ ACQUIRE และ CLASSIFY− ใน B. | A คงสอง compatible WordNet witnesses; B ใช้ `IS_A`. Construction transfer 3/3. |
| หนังสือ/สมุด P1–P3 | «นั่นใช่หนังสือ» ให้ CLASSIFY+. | «เขามีสมุดสามเล่ม» ให้ POSSESS 3 เล่ม. | «นี่ไม่ใช่สมุด. เขาได้หนังสือมาสองเล่ม» คง CLASSIFY− และ ACQUIRE. | Exact lexical ID license. ผล A/B ตรง 3/3. |
| โทรศัพท์ D1–D4 | «นี่ไม่ใช่โทรศัพท์» ให้ CLASSIFY−. | «เขาได้โทรศัพท์» ให้ ACQUIRE. «เขาได้โทรศัพท์มาสองเครื่อง» ยัง UNSUPPORTED. | «นี่ไม่ใช่โทรศัพท์. เขาได้โทรศัพท์» คงทั้งสอง Frame. | Grounded device sense. ผล A/B ตรง 3/3 positive controls. Counted boundary แยก 1 case. |
| ช้าง E1–E4 | «นี่ไม่ใช่ช้าง» ยัง UNSUPPORTED. | «เขาได้ช้างมาสองตัว» และ «เขามีช้างสามตัว» คง 2 และ 3 ตัว. | «เขาได้ช้างมาสองตัว. นี่ไม่ใช่สมุด» คงทั้ง ACQUIRE และ CLASSIFY−. | Exact WordNet THEME `pwn:3.0:02503517-n`. ผล A/B ตรง 3/3 positive controls. Classification boundary แยก 1 case. |
| ชาเย็น B1–B3 | «นี่ไม่ใช่ชาเย็น» ให้ CLASSIFY−. | «เขามีชาเย็นสองขวด» ให้ POSSESS 2 ขวด. | «นี่ไม่ใช่ชาเย็น. เขาได้ชาเย็นมาสองขวด» คงทั้งสอง Frame. | Grounded noun พร้อม class path สองขั้น. ผล A/B ตรง 3/3. |
| น้ำเปล่า R1–R3 | «นี่ไม่ใช่น้ำเปล่า» จาก UNSUPPORTED ใน B เป็น CLASSIFY− ใน C. | «เขามีน้ำเปล่าสองขวด» คง POSSESS 2 ขวด. | «นี่ไม่ใช่น้ำเปล่า. เขามีน้ำเปล่าสองขวด» จาก UNSUPPORTED ใน B เป็นสอง Frame ใน C. | ความสามารถเพิ่ม 2/3. R2 คงความหมายและเปลี่ยนหลักฐานจาก WordNet เป็น `IS_A` ตาม precedence. |

จาก 6 construction cases บนคำใน B ได้ semantic gains 4 และคงผลจำนวน 2. จาก 12 positive cases บนคำที่ไม่ได้เติมใน B ได้ผลเท่าเดิมทุก field ที่เก็บทั้ง 12. Provenance ของกรณี Graph ของช้างคงอยู่ 3/3. ตัวอย่าง V3 ตอบ «เข้าใจครับ ที่เล่าคือสิ่งนี้ไม่ใช่รถยนต์ และคนที่พูดถึงมีรถยนต์ 3 คัน». E4 ตอบ «เข้าใจครับ ที่เล่าคือคนที่พูดถึงได้รับช้าง 2 ตัว และสิ่งนี้ไม่ใช่สมุด». ทั้งคู่ส่งสอง exact Frame Grants จาก selected owner เดียวกัน ส่วน construction ที่ยัง UNSUPPORTED ไม่รวมใน positive counts.

### Negative Controls และ Oracle Discrepancies

| ID | สิ่งที่ตรวจ | Actual |
| --- | --- | --- |
| N1/N2 | รถยนต์ + ตัว และหนังสือ + คัน | UNSUPPORTED ทั้ง A/B ไม่มี Frame/Grant. |
| N3 | «เขาดื่มช้าง» · Invalid THEME | ทั้ง A/B คืน PARTIAL และ `DO_ACTIVITY` แบบ object ว่าง. ไม่มี Graph proof ของช้าง. Actual คือ «คำว่า ‹ง› ตรงนี้หมายถึงอะไรครับ?» ด้วย `CLARIFY`. การงดสรุป THEME ผ่าน ส่วนคำถามตัดเศษคำเป็นข้อจำกัด. |
| N4 | «เขาได้ลามาสองตัว» · Ambiguity | AMBIGUOUS ทั้ง A/B และงดเผยแพร่ Frame. |
| N5 | «ซซซ» · OOV | เก็บช่วง OOV ทั้งช่วง. UNSUPPORTED และไม่มี Grant. |
| N6/N7 | CLASSIFY + OOV fragment ทั้งสองลำดับ | PARTIAL เก็บ «ผมอ่านปุ้มมา» ครบ และให้ exact Grant ของ CLASSIFY− เท่านั้น. |
| N8/N9 | ใช้ `RELATED` แทน `IS_A` | Compiler รับ relation ที่ endpoints ถูกต้อง. POSSESS แบบนับ UNSUPPORTED. CLASSIFY− ยังใช้ grounded noun ได้. |
| N10/N11 | ปิด Graph ใน profile ablation | ช้างไม่มี counted Frame/Grant. รถยนต์ยังนับผ่าน explicit class evidence ของ B. |
| N12 | `IS_A` อ้าง concept ที่ไม่มีทะเบียน | Compiler ปฏิเสธด้วย `invalid_concept_relation` ก่อนเผยแพร่ snapshot. |

oracle แรกตรง 33/35 cases. N3 คาดงดเผยแพร่ทุก Frame แต่จริงมี bounded clarification grant ที่ไม่มี THEME. R2 คาดว่า B ยังนับไม่ได้ แต่ B มี WordNet DRINK proof `pwn:3.0:07936263-n`. JSON รักษาค่า expected และ `passed=false` ทั้งสองรายการ และบันทึกผล narrower checks ใน `adjudicated`. Audit collector รุ่นแรกใน A2 มองเฉพาะ selected owner จึงไม่เห็น proof ของ registered equivalent owner. การแก้ collector ทำให้ตรวจ exact proof ได้ครบทั้งสองรายการ. ผล evidence invariants 5/5.

## Regression Comparison

ใช้ CPython 3.14.8 ที่พาธ Python Framework. Focused รัน `unittest -q` กับ `tests.test_thai_pilot_{noun_roles,copula,r30_graph,graph_proof_ownership,graph_authority_detached_selection,snapshot_graph_repair,r35}` แบบระบุรายโมดูล ผล 54 methods, 0 failures/errors/skips, Exit 0.

Broad ใช้ `PYTHONHASHSEED=0`, unittest discovery และขอบเดียวกับ H-182 โดยแยก `tests.test_development_runner`. จำกัด subprocess ให้เรียกเฉพาะ Pilot CLI, Pilot knowledge import และ baseline evaluation ด้วย interpreter เดิม. เทียบ `(kind, test ID, occurrence)` รวม outcome และ detail ได้ตรง 4,985 records. คง 808 passing methods และ 3,978 passing subtests. มี 120 baseline failure records, 6 baseline error records และ 12 skips. Broad Exit 1 และ `NEW_REGRESSION=0`. [H-182 IDs](TASK_022_NOUN_AFTER_IDS.json) · [Reconciliation result](TASK_022_CROSS_CONSTRUCTION_REGRESSION.json)

## Change Integrity

เทียบ SHA-256, mode และ symlink target กับ manifest ต้นรอบในขอบ `experiments/`, `thai_ai/`, `tests/`, `scripts/`, `docs/`, `reports/`, `datasets/`, entry points, เอกสาร root ที่เกี่ยวข้อง และ interpreter symlinks สามพาธ. Inventory 441 → 445 records. Python Runtime, schema, frozen tests, expectations, resource เดิม, README และ AGENTS ตรงฐานต้นรอบ. ไม่มี path ถูกลบและ modes/targets เดิมตรงทั้งหมด. ไฟล์ที่เพิ่มมี mode `0644`.

| Path | ก่อน | หลัง |
| --- | --- | --- |
| `DESIGN.md` | `13084712447d49037cc620e9cd99eb6abfb7cfbba7beaf5d87cb560bf0588338` | `6b393a3d2461f331f829641cc0a51b015029af43eb5cac80fd9e7f5a4672f32c` |
| `reports/TASK_022_CROSS_CONSTRUCTION_REPLAY.py` | — | `69773562d245518f80ce745c12ff3c0913becd3a957e92d4185de690fe69640d` |
| `reports/TASK_022_CROSS_CONSTRUCTION_EVIDENCE.json` | — | `7079e25e4788acd11a3b1ab74add1d5bf67c9547085b3e6b5af96988b0ae322e` |
| `reports/TASK_022_CROSS_CONSTRUCTION_REGRESSION.json` | — | `b1697eeab09dd3643860a514b9c1ebf08e17ec38399065ec2ef408d7c2a8137c` |
| รายงานนี้ | — | ตรวจแยกจากเนื้อหารายงาน |

## Known Limitations

- B ต้องโหลดแบบ opt-in. C เป็นการทดลองใน RAM. ผลรองรับจำกัดอยู่ที่ construction และ classifier license ที่ตรวจ. การเติม grounded noun หยุด WordNet inference ของ lemma นั้นตาม R30. กรณีรถยนต์ แมว และน้ำเปล่าจึงใช้ class evidence เมื่อเปิด resource.
- «เครื่อง» ยังไม่มี grounded classifier ใน inventory ที่ตรวจ. Device relation ที่มีอยู่ให้ข้อมูล concept แต่ไม่อนุญาตการนับใน construction นี้. «ช้าง» มี Graph THEME เฉพาะขอบที่ทดสอบ. การเข้าใจถ้อยคำซ้อน การตีความเปรียบเปรย และความเป็นธรรมชาติของ clarification ยังอยู่นอกขอบผลบวก.
- ทวน README/DESIGN และแผนภาพแบบ static. เส้นทาง resource → Knowledge compiler → Analyzer → Admission → Publication ยังตรงกับระบบจริง. Renderer, Owner Full Suite, Remote CI, Linux/Windows, held-out และ human evaluation คง `NOT_TESTED`. TASK-022 คง OPEN รอ Owner และ ChatGPT ตรวจรับ.
