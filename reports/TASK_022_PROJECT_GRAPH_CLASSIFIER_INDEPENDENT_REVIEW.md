# TASK-022 · Independent Review of Project Graph Classifier Resolution

**OPEN / NEEDS_REVISION**

Public Analyzer รักษา exact GraphEdge ในเส้นทางสองขั้นและรักษา ownership ของ Project Graph กับ WordNet ใน Candidate เดียวกันทั้งสองลำดับ. ผลตรวจ Admission ภายในพบช่องว่างเมื่อเอา nominal phrase ออกทั้งก้อนหรือเอา QUANTITY part ออก. เมื่อเอา phrase ออกและเปลี่ยน Frame จาก 2 เป็น 9 ขวด ตัวตรวจยัง admit Candidate และ Planner ออก Grant ให้ exact Frame ที่ถูกเปลี่ยน. นี่เป็น controlled internal probe. Public `analyze()` ที่รันตามปกติคืน 2 ขวด. ยังยืนยันสัญญา Admission integrity แบบครอบคลุมไม่ได้. [Actual evidence](TASK_022_PROJECT_GRAPH_CLASSIFIER_INDEPENDENT_EVIDENCE.json)

## Source-level Architecture Trace

| ขั้น | Function และเงื่อนไข |
| --- | --- |
| Project Concept Graph | `knowledge_r15.read_project_graph()` รวม JSONL relations และ R15 edges พร้อม provenance. Hierarchy endpoints ต้องเป็น grounded nouns. `ConceptGraph.build()` ตรวจ endpoints, type, self-loop, duplicate key และ cycle ก่อน freeze. `attach_project_graph()` ติด graph กับ snapshot และ compile predicate slots ตาม policy เดิม. [Compiler](../experiments/thai_pilot/knowledge_r15.py#L21) · [Validation](../experiments/thai_pilot/concept_graph.py#L33) |
| Snapshot authority | `knowledge._finalize_snapshot()` ออก authority. `source_binding._bind_origin()` ผูก invocation กับ exact snapshot และ source. `lexicon.edge_is_issued()` ตรวจ identity ของ edge, TextView และ knowledge. [Authority](../experiments/thai_pilot/knowledge.py#L503) · [Binding](../experiments/thai_pilot/source_binding.py#L83) · [Edge issuer](../experiments/thai_pilot/lexicon.py#L43) |
| Supported class | `phrases.classifier_classes()` อ่าน arguments ที่ขึ้นต้นด้วย `class.`. `_CLASS_CONCEPT` เชื่อม ANIMAL, VEHICLE และ DRINK กับ concept roots. Grounded concept ตรง root ใช้ได้. `KnowledgeBase.ancestor_paths()` ของ authored JSONL มีลำดับก่อน Project Graph fallback. [Class map](../experiments/thai_pilot/phrases.py#L14) · [Class extraction](../experiments/thai_pilot/phrases.py#L95) · [Resource hierarchy](../experiments/thai_pilot/knowledge.py#L324) |
| IS_A resolution | `ConceptGraph.ancestors()` เดิน breadth-first ด้วย outgoing edges ที่เรียงแบบ deterministic และ visited ต่อ target. Call นี้ใช้ `allow_instance=False`. `RELATED` ไม่เข้าดัชนี hierarchy. Path เก็บ edge objects เดิมและมี step/depth limits. [Traversal](../experiments/thai_pilot/concept_graph.py#L68) |
| Classifier Compatibility และ Quantity Part | `quantity_part()` อ่าน numeral และ CLASSIFIER. `counted_part()` ใช้ `_count_value()` แล้วสร้าง QUANTITY. Unit arguments ว่างหรือระบุ lexeme ID เป็นเส้นทางเดิม. Inferred noun ใช้ WordNet anchor class. Grounded noun ที่ต้องใช้ class path รับเฉพาะ root ที่ unit อนุญาต. เก็บ exact path ใน `PhrasePart.class_evidence`. [Quantity construction](../experiments/thai_pilot/phrases.py#L130) |
| Frame composition | `grammar._nominal()` และ `_event()` ใส่ QUANTITY ใน argument phrase, ใส่จำนวนใน Frame และส่ง class evidence ไป Candidate. `_combine()` รวม class evidence ของ clauses และเก็บ WordNet `graph_inferences` แยก. Frame ถูกสร้างก่อน Admission และ Planner ใช้ exact Frame ที่ admitted owner ถืออยู่. [Event](../experiments/thai_pilot/grammar.py#L226) · [Nominal](../experiments/thai_pilot/grammar.py#L599) · [Clause composition](../experiments/thai_pilot/grammar.py#L931) |
| Candidate Admission และ Publication | `_registered_reading()` ส่ง owner จาก lexical path เข้า `admit_candidate()`. `issue_candidate()` ตรวจ exact lexical path; `_graph_path_issue()` ตรวจ WordNet witness. `validate_candidate_evidence()` ทวน phrase operands และ Frame Evidence. `_classifier_evidence_issue()` คำนวณ quantity ซ้ำเมื่อพบ QUANTITY part และมี project path ที่ถูกอ้างหรือจำเป็น. `_plan_with_frame_grants()` ใช้ admitted owner และ exact Frame, Act และ Relation. [Native call](../experiments/thai_pilot/__init__.py#L50) · [Registration](../experiments/thai_pilot/source_binding.py#L157) · [Classifier preflight](../experiments/thai_pilot/assessment_binding.py#L306) · [Publication](../experiments/thai_pilot/planner.py#L474) |

## Multi-hop และ Evidence Ownership

| Public input | Actual และหลักฐาน |
| --- | --- |
| เขามีรถรางสองคัน | POSSESS 2 คัน. `รถราง → ยานพาหนะโดยสาร → ยานพาหนะ`. ทั้งสอง hop ตรง exact edge ใน graph เดิมและมี provenance `R15_PROJECT_GRAPH`. |
| เขาได้น้ำขิงมาสองขวด | ACQUIRE 2 ขวด. `น้ำขิง → น้ำสมุนไพร → เครื่องดื่ม`. แต่ละ edge อยู่ใน Quantity Part, Candidate และ Analysis ด้วย identity. |
| เขามีจักรยานสามคัน. เขาได้ช้างมาสองตัว | A/B คง POSSESS 3 คันและ ACQUIRE 2 ตัว. Project Graph edge อยู่กับจักรยาน. WordNet THEME proof `pwn:3.0:02503517-n` อยู่กับช้าง. |
| เขาได้ช้างมาสองตัว. เขามีจักรยานสามคัน | B/A คง ACQUIRE 2 ตัวและ POSSESS 3 คัน. Witness ตรง Frame ตามลำดับใหม่. เปลี่ยนเป็น same-value WordNet proof จากอีก Analysis แล้วถูกปฏิเสธด้วย `FOREIGN_GRAPH_PROOF` ทั้งสองลำดับ. |

ทั้งสี่ cases ใช้ selected index `(0,)`. ตรวจ exact Frame, Grant owner และ issued head/numeral/classifier ใน Frame Evidence. ทั้งสอง hop ในแต่ละ multi-hop case มี `IS_A` และ endpoints ตรง snapshot records. ตรวจ `witness.matches()` และ `supports(frame)` สำหรับ WordNet. Overlay ว่างที่ compile ใหม่มี fingerprint และ edge value เท่ากับ baseline แต่ edge object คนละตัว. การยืม hop จาก snapshot นี้ถูกปฏิเสธ. [Ownership records](TASK_022_PROJECT_GRAPH_CLASSIFIER_INDEPENDENT_EVIDENCE.json)

## Ambiguity และ Authorization Matrix

Public probes ใช้ CPython 3.14.8 และ profile E. Typed resources ใน RAM ใช้สร้าง topology และ homographs สมมติสำหรับตรวจขอบ. ไม่มีการจัดส่งความสัมพันธ์จาก fixture.

| กรณี | Probe | Actual |
| --- | --- | --- |
| สอง IS_A paths ถึง class เดียวกัน | เติม `รถราง → จักรยาน`. ทั้งเส้นทางผ่าน «จักรยาน» และ «ยานพาหนะโดยสาร» ไป VEHICLE ยาวสองขั้น. | SUPPORTED ด้วย Frame เดียว. เลือกทางผ่าน «จักรยาน» ตามลำดับ traversal. Export หนึ่ง path ที่ใช้. |
| Direct authored path และ Project multi-hop | เติม `รถราง → ยานพาหนะ` ผ่าน resource. | SUPPORTED ด้วย authored `ConceptRelation` หนึ่งขั้น. Baseline ใช้สอง Project Graph edges. |
| หลาย classes ของ concept เดียว | สมมติ `น้ำขิง → ยานพาหนะ` เพิ่มจากเส้นทางเครื่องดื่มเดิม. | «คัน» ผ่านทาง VEHICLE, «ขวด» ผ่านทาง DRINK, «เล่ม» UNSUPPORTED. Unit กำหนด class ที่ใช้. |
| Conflicting compatibility ระหว่างสอง senses | ผูกรูปสมมติ «ปุ้มพาหนะ» กับ «จักรยาน» และ «เครื่องดื่ม». | «คัน» คง Frame จักรยาน. «ขวด» คง Frame เครื่องดื่ม. |
| สอง senses รองรับ unit เดียวกัน | เปลี่ยน concepts ของ fixture เป็น «จักรยาน» และ «รถราง». | «เขามีปุ้มพาหนะสองคัน» เป็น AMBIGUOUS. มีสอง candidate objects, `CLARIFY_PHRASE`, ไม่มี Frame Grant. |
| Missing หรือ wrong classifier | «เขาได้โทรศัพท์มาสองเครื่อง» และ «เขาได้จักรยานมาสองตัว». | UNSUPPORTED ทั้งคู่. «เครื่อง» คง unknown. |
| Unsupported relation | เติม `โทรศัพท์ RELATED ยานพาหนะ` หรือ `INSTANCE_OF`. | «เขาได้โทรศัพท์มาสองคัน» ยัง UNSUPPORTED. |
| Duplicate concept edge | เติม `จักรยาน IS_A ยานพาหนะ` ซ้ำกับ bundled graph. | `duplicate_concept_edge`. |
| Cross-store cycle | เติม `ยานพาหนะ IS_A จักรยาน`. | `cyclic_concept_hierarchy`. |
| Resource cycle | เติม `โทรศัพท์ IS_A หนังสือ` และ `หนังสือ IS_A โทรศัพท์`. | `cyclic_concept_class`. |

## Candidate Admission Negative Controls

ใช้ Candidate จริงจาก «เขาได้น้ำขิงมาสองขวด». เปลี่ยนทีละส่วนใน RAM แล้วเสนอ owner ใหม่ผ่าน `admit_candidate()`. สำหรับกรณีที่ผ่าน ใช้ controlled `SourceSelection` และ Planner เดิมตรวจ Grant. Original owner คง admitted ทุกครั้ง.

| สิ่งที่เปลี่ยน | Actual |
| --- | --- |
| Exact control | ACCEPTED. Exact Grant และคำตอบ 2 ขวด. |
| Copy hop ที่สอง, hop ต่าง snapshot, ตัด hop, สลับ hops หรือล้าง path ใน QUANTITY part | `FOREIGN_CLASSIFIER_EVIDENCE`. |
| เอา path ออกจาก Candidate projection โดยคง exact path ใน part | `FOREIGN_CLASSIFIER_EVIDENCE`. |
| Copy cardinal Lexeme หรือยืม classifier Lexeme ต่าง Analysis | `FOREIGN_NOMINAL_EVIDENCE`. |
| เปลี่ยน amount ใน part, amount ใน Frame หรือ Frame.object โดยคง QUANTITY part | `FOREIGN_CLASSIFIER_EVIDENCE`. |
| เสนอ Candidate เดิมด้วย origin ต่าง Analysis | `FOREIGN_LEXICAL_PATH`. |
| เพิ่ม same-value copied GraphEdge ที่ท้าย Candidate projection โดยคง canonical path ใน part | **ACCEPTED.** คำตอบยัง 2 ขวด. `used_class_relations()` คืน copied edge เพิ่มใน diagnostics; identity checks เป็น `[true, true, false]`. |
| ลบ QUANTITY part ทั้งก้อนและเปลี่ยน Frame.quantity เป็น 9 ขวด | **ACCEPTED.** ได้ exact Grant สำหรับ altered Frame. คำตอบกล่าวถึงน้ำขิงโดยไม่ออกเสียงจำนวน. |
| ลบ nominal phrase ทั้งก้อนและเปลี่ยน Frame.quantity เป็น 9 ขวด | **ACCEPTED.** ได้ exact Grant และ Planner ตอบ «เข้าใจครับ ที่เล่าคือคนที่พูดถึงได้รับน้ำขิง 9 ขวด». |

`_classifier_evidence_issue()` คืนผ่านเมื่อ `argument_phrase is None` และข้ามเมื่อไม่มี QUANTITY part. `phrase_is_owned()` ตรวจ identity เฉพาะ operands ที่มีอยู่. การตรวจ projection ใช้ membership ของ canonical edges จึงยังผ่านเมื่อเติม copied edge เพิ่ม. Planner ทวน exact Frame ที่ owner ถือหลัง Admission. [Classifier check](../experiments/thai_pilot/assessment_binding.py#L306) · [Nominal ownership](../experiments/thai_pilot/evidence_validation.py#L171) · [Projection](../experiments/thai_pilot/semantics.py#L165) · [Planner guard](../experiments/thai_pilot/planner.py#L474)

### Minimal replay ของ finding หลัก

ใช้ repository root และ interpreter `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -B`. นำโค้ดนี้เข้า stdin. Exit 0 หมายถึง probe พบเงื่อนไขที่บันทึกไว้.

```python
from dataclasses import replace
from experiments.thai_pilot import analyze
from experiments.thai_pilot.planner import plan
from experiments.thai_pilot.source_binding import CandidateOwner, SourceSelection, admit_candidate

result = analyze("เขาได้น้ำขิงมาสองขวด")
seed, = (result.candidates[index] for index in result.selected_indices)
owner = result._sources.registered_owner(seed)
original, = seed.frames
changed = replace(original, argument_phrase=None, quantity=(9, "ขวด"))
candidate = replace(seed, frames=(changed,), concept_evidence=())
proposed = CandidateOwner(owner.origin, candidate)
assert admit_candidate(proposed)[0] is None
selection = SourceSelection(owner.origin, (proposed,), projection_owner=proposed)
reply = plan(result.view, "SUPPORTED", (candidate,), candidate.frames, candidate.acts,
             candidate.unknown, candidate.relations, refined=True,
             conversation_foundation=True, _selection=selection)
grant = reply.publication_decision.result.witness
assert grant.owner is proposed and grant.frame is changed
print(result.plan.text)
print(reply.text)
```

## Regression Scope และ Integrity

- อ้าง H-185 **90 methods, 0 failure/error/skip, Exit 0**, baseline ตรง **323 records** และเพิ่ม 28 PASS records. SHA-256 ของ ledger ตรง H-185. รอบนี้รันเฉพาะ independent probes. `NEW_REGRESSION=0` เป็นข้อสรุปในขอบ ledger เดิม. Findings ใหม่ตรวจ mutations ที่ suite นั้นไม่ได้ตรวจ. [H-185 ledger](TASK_022_CONCEPT_CLASSIFIER_REGRESSION.json)
- Broad Suite ของ H-185, Owner Full Suite และ Remote CI ยัง `NOT_TESTED`.
- เทียบ SHA-256, mode และ symlink target ก่อนและหลัง audit ใน `experiments/`, `thai_ai/`, `tests/`, `scripts/`, `docs/`, `reports/`, `datasets/`, root entry points/เอกสาร และ interpreter links สามรายการ. 453 → 455 records จากรายงานและ JSON evidence. ไฟล์เดิมทุกไฟล์ตรง manifest ต้นรอบ รวม Runtime, Resources, Tests และ Frozen Expected Results.

| Artifact ที่ตรวจเทียบ H-185 | SHA-256 |
| --- | --- |
| `experiments/thai_pilot/phrases.py` | `a006ce89610907160fccc5e246d20ebea41e909900bc1a4014ff458a04eeeed6` |
| `experiments/thai_pilot/assessment_binding.py` | `04c80f05048e7e8c963e886ce217d92b4b64185fa7bb6ebaeb44b5f834070100` |
| `tests/test_thai_pilot_concept_classifier.py` | `abb841d3e5949f85bc434b18fb40fdec114e3f7fb1fe6bb451a4d425c8c072ad` |
| `reports/TASK_022_CONCEPT_CLASSIFIER_REGRESSION.json` | `b186469cee13546f8eab310e7dae469efc5ef264e7db2c1765064008aaa50bc4` |

Evidence JSON มี SHA-256 `a2bffd32ff9785ca058d430e6476237511dd0300c16b5341b831a2cad3ae60cb`. รายงานตรวจ SHA-256 แยกหลังเขียน.

## Remaining Risks และคำวินิจฉัย

1. **Quantity Admission contract ยังไม่ครบ.** การลบ nominal structure ทั้งก้อนหลุดจากตัวตรวจที่ผูกกับ QUANTITY part. Probe ยืนยันถึง internal Publication Grant. Public `analyze()` รับข้อความและ config แล้วสร้าง Candidate เอง. ยังไม่มีหลักฐานว่าข้อความผ่าน public entry point ทำให้เกิด mutated payload เดียวกัน.
2. **Concept projection ownership ยังตรวจไม่ครบ.** Quantity Part ใช้ exact path. Candidate projection รับสำเนาเพิ่มได้แม้คำตอบยังถูก. Diagnostics จึงยังไม่รับประกัน exact ownership ครบทุก edge.
3. **Ambiguity scope.** ผลยืนยันสำหรับ topology และ senses ที่ระบุ. Graph traversal เก็บหนึ่ง route ต่อ target. ยังไม่ได้ประเมิน classifier inventory อื่น.

**NEEDS_REVISION สำหรับข้ออ้าง Admission integrity. TASK-022 คง OPEN** รอ Owner และ ChatGPT ตรวจรับ.
