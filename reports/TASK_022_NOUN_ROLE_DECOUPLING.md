# TASK-022 · Knowledge Type and Semantic Role Decoupling

**OPEN / NEEDS INDEPENDENT REVIEW**

เพิ่ม resource เสริมแบบ opt-in ให้ «รถยนต์» และ «แมว» ใช้ได้ทั้งใน classification และ counted argument. ใช้ `IS_A` ที่ compiler และ classifier ตรวจได้อยู่แล้ว. Default profile คงการนับรถยนต์และแมวผ่าน WordNet. เมื่อเปิด overlay การนับสองคำนี้ใช้ class evidence จาก resource. ใน snapshot เดียวกัน «เขาได้ช้างมาสองตัว» ยังใช้ WordNet witness ที่ผูกกับ THEME.

## Root Cause และ Resource Schema

| ชั้น | ตัวแทนและกฎที่ตรวจ |
| --- | --- |
| Lexical category | `Word.kind` แยก NOUN จาก VERB เช่น «โทรศัพท์» มี grounded device sense และ lexical-only verb sense. Compiler ประกอบ `Word/Sense/Form` เป็น exact `Entry` ใน snapshot. [Compiler](../experiments/thai_pilot/knowledge.py#L362) · [Phone senses](../experiments/thai_pilot/semantic_r15.jsonl#L12) |
| Semantic concept | `Sense.concept` ระบุว่าคำนามแทนอะไร. `ConceptRelation(IS_A)` ระบุ superclass แยกจากคำนามและ sense. Compiler ตรวจ reference, grounded noun ทั้งสองฝั่ง, duplicate และ cycle ก่อนเผยแพร่ snapshot. Supplement เพิ่ม self-named NOUN ได้และปฏิเสธการเขียนทับ grounded form เดิม. [Validation](../experiments/thai_pilot/knowledge.py#L408) |
| Construction eligibility | `grammar._classification()` ใช้ grounded complement. `_nominal()` ประกอบ head และ nominal phrase จาก slot ของ predicate. `phrases.quantity_part()` ตรวจจำนวนและ classifier จาก lexeme ID หรือ class/ancestor path ที่อนุญาต. «เล่ม» มีเล่มสำหรับหนังสือจาก resource เดิม. «คัน» และ «ตัว» อ้าง VEHICLE และ ANIMAL ตามลำดับ. [Grammar](../experiments/thai_pilot/grammar.py#L522) · [Quantity composition](../experiments/thai_pilot/phrases.py#L167) |
| Semantic role และ Graph compatibility | `noun_inference._counted_anchors()` ใช้ predicate และ numeral/classifier seam เพื่อขอ THEME. `infer_edges()` ข้าม exact GROUNDED lemma ตาม R30. Noun-only overlay จึงปิดเส้นทาง WordNet ทั้งที่ lexical leg ยังขาด classifier license. นี่เป็นผลร่วมของ precedence และข้อมูล class ที่ขาด. `GraphEdgeWitness.supports()` ตรวจ exact THEME, predicate, scope, object และจำนวน. [Inference](../experiments/thai_pilot/noun_inference.py#L158) · [Graph contract](../docs/thai-pilot-r30-graph-contract.md) |
| Evidence authority | Registration ตรวจผู้ผลิตและ exact evidence ของ Graph; Planner ส่ง Frame ที่ Candidate เดียวกันมีสิทธิ์ไปยัง Publication. Role เกิดจาก construction ต่อแต่ละครั้ง. Resource ไม่ได้กำหนด role ตายตัวให้คำนาม. [Registration](../experiments/thai_pilot/source_binding.py#L132) |

อ่าน PyBot `bot/understanding/senses.py` revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ผ่าน HTTPS. `senses()` ใช้ cues ในข้อความเพื่อเลือก reading และงดเลือกเมื่อเสมอ. งานทดลองของ Carpenter แยกตำแหน่ง post-numeral ออกจากคุณสมบัติของสิ่งที่ noun อ้างถึง. หลักที่นำมาใช้คือเก็บ sense, classifier compatibility และ role evidence แยกกัน. ใช้ project-authored relations ที่ตรวจย้อนกลับได้และ grammar ภาษาไทยเดิม. [PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/senses.py) · [Carpenter](https://www.cambridge.org/core/journals/journal-of-child-language/article/abs/later-rather-than-sooner-extralinguistic-categories-in-the-acquisition-of-thai-classifiers/A0A193A82965003D69DBD38AF186581C)

## Resource-only A/B และการตัดสินใจ

A ใช้ `copula_knowledge()`. B1 เพิ่มไฟล์เดียวกันหลังตัดเฉพาะ `relations` ในหน่วยความจำ. B2 ใช้ resource ครบ. ทั้งสามแขนใช้ CPython 3.14.8, Analyzer flags และ Runtime เดียวกัน. Fingerprints จาก `snapshot_authority(snapshot).graph_fingerprint` ตามลำดับ A, B1 และ B2

- A `d93bc62bafcf8698653785e299ca6659a2fd948a22734222abd02c22cc44a73c`
- B1 `3fdef283e78add66dd7b3accf63e60790debc665dc3c6db6c837dd8010b8b5ea`
- B2 `617874a1c1257432de11539ef9c0b596c130a8a8358324ba2857e21f414489b0`

| Input | A | B1 | B2 |
| --- | --- | --- | --- |
| นี่ไม่ใช่รถยนต์ | UNSUPPORTED | CLASSIFY− | CLASSIFY− |
| เขาได้รถยนต์มาสองคัน | ACQUIRE 2 คัน · WordNet VEHICLE | UNSUPPORTED | ACQUIRE 2 คัน · IS_A ยานพาหนะ |
| นั่นไม่ใช่แมว | UNSUPPORTED | CLASSIFY− | CLASSIFY− |
| เขามีแมวสามตัว | POSSESS 3 ตัว · WordNet ANIMAL | UNSUPPORTED | POSSESS 3 ตัว · IS_A สัตว์ |
| เขาได้รถยนต์มาสองคัน. นี่ไม่ใช่รถยนต์ · สลับลำดับ | UNSUPPORTED 2/2 | UNSUPPORTED 2/2 | ACQUIRE+ และ CLASSIFY− 2/2 |
| เขาได้ช้างมาสองตัว | ACQUIRE 2 ตัว · WordNet ANIMAL | ผลเดิม | ผลเดิมพร้อม exact witness |
| เขาได้ลามาสองตัว | AMBIGUOUS · งดเผยแพร่ Frame | ผลเดิม | ผลเดิม |

ทดลอง Runtime แบบให้ counted seam เปิด WordNet inference หลังพบ generic grounded noun. ทางนี้แก้ 4 แขนของ oracle แรก แต่ละเมิด grounded precedence และทำให้เกิด regression 7 methods ได้แก่ R30 grounded precedence, R35 F3b/F3e, F9, F10 และ publication boundaries, R36-S1 A01/A03. R35 F9 เปลี่ยน exact noun sense จาก `r35.conflict.donkey.sense` เป็น WordNet และ R35 fixture ได้ Graph candidates 4 แทน 1. Broad ของการทดลองได้ 128 failure records และ 8 errors. คืน Python Runtime ให้ตรง SHA-256 ก่อนทดลอง. เลือก B2 ซึ่งให้ประโยชน์ด้านความหมายและใช้ validation เดิม โดยคงหลักฐาน exact ของแต่ละเส้นทาง. [Oracle ฉบับแรกและข้อวินิจฉัย](../docs/task-022-noun-role-contract.md)

## Public Runtime Replay

จาก repository root ใช้ CPython 3.14.8 ผ่าน Python Framework. การส่ง `knowledge=` ต้องเปิด profile flags เหล่านี้เพื่อเทียบกับความสามารถ Pilot ปัจจุบันอย่างสม่ำเสมอ.

```python
from experiments.thai_pilot import analyze
from experiments.thai_pilot.knowledge import load_knowledge
from experiments.thai_pilot.knowledge_r17 import copula_knowledge

snapshot = load_knowledge("experiments/thai_pilot/noun_roles.jsonl", base=copula_knowledge())
result = analyze(
    "เขาได้รถยนต์มาสองคัน. นี่ไม่ใช่รถยนต์",
    knowledge=snapshot, graph_profile="E", conversation_foundation=True,
    compositional=True, joint_recovery=True,
)
print(result.status, result.selected_indices, result.plan.strategy, result.plan.text)
```

| ID | Input | Actual ใน B2 |
| --- | --- | --- |
| C01/C02/C03 | นี่ไม่ใช่หนังสือ / นี่ไม่ใช่รถยนต์ / นี่ไม่ใช่โทรศัพท์ | SUPPORTED · CLASSIFY−, PROXIMAL, DIRECT · «เข้าใจครับ ที่บอกคือสิ่งนี้ไม่ใช่…» ตาม object แต่ละแถว. โทรศัพท์เลือก grounded device sense. |
| Q01/Q02 | เขาได้รถยนต์มาสองคัน / เขาได้หนังสือมาสองเล่ม | SUPPORTED · ACQUIRE+, THIRD_PARTY · `ACKNOWLEDGE_QUANTITY` · «เข้าใจครับ ที่เล่าคือคนที่พูดถึงได้รับรถยนต์ 2 คัน» / «เข้าใจครับ ที่เล่าคือคนที่พูดถึงได้รับหนังสือ 2 เล่ม» |
| Q03 | เขาได้โทรศัพท์มาสองเครื่อง | UNSUPPORTED · เก็บ «เครื่อง» ใน unknown `(19, 26)` · ไม่มี Frame/Grant |
| X01/X02 | รถยนต์เป็นสิ่งที่เขาได้รับมา / เขาได้รถยนต์มา แต่สิ่งนี้ไม่ใช่รถยนต์ | UNSUPPORTED · «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · ไม่มี Frame/Grant |
| X03 | เขาได้รถยนต์มาสองคัน. นี่ไม่ใช่รถยนต์ · สลับลำดับ | SUPPORTED · `ACKNOWLEDGE_COMPOSITE` · «เข้าใจครับ ที่เล่าคือคนที่พูดถึงได้รับรถยนต์ 2 คัน และสิ่งนี้ไม่ใช่รถยนต์» และสลับส่วนตามลำดับ input |
| T01 | นั่นไม่ใช่แมว / เขามีแมวสามตัว | SUPPORTED · CLASSIFY−, DISTAL / POSSESS+, THIRD_PARTY และ 3 ตัว · «เข้าใจครับ ที่บอกคือสิ่งนั้นไม่ใช่แมว» / «เข้าใจครับ ที่เล่าคือคนที่พูดถึงมีแมว 3 ตัว» |
| T02 | เขาได้ช้างมาสองตัว | SUPPORTED · ACQUIRE+, THIRD_PARTY และ 2 ตัว · WordNet `pwn:3.0:02503517-n` · «เข้าใจครับ ที่เล่าคือคนที่พูดถึงได้รับช้าง 2 ตัว» |
| N01 | เขาได้รถยนต์มาสองตัว / เขามีแมวสามคัน | UNSUPPORTED · ไม่มี counted Frame/Grant |
| N02 | เขาไม่ใช่ครู. ผมอ่านปุ้มมา | PARTIAL · เก็บ fragment `(14, 26)` และเผยแพร่ CLASSIFY− เท่านั้น |
| N03 | ใช่ครับ / ไม่ใช่ครับ | POLAR_RESPONSE +/− · «รับทราบครับ คุณตอบรับ» / «รับทราบครับ คุณตอบปฏิเสธ» |
| N04 | เขาไม่ดี. เขาได้ช้างมาสองตัว | Analysis SUPPORTED พร้อม assessment และ Graph-backed quantity. Planner ใช้ ABSTAIN และตอบ «ผมยังยืนยันความหมายส่วนที่กำลังประเมินไม่ได้ครับ» ตาม policy ของคู่หลายกรอบ. |

Path ของ X03 แยก `เขา/PERSON → ได้/ACQUIRE → รถยนต์/NOUN → มา/ASPECT → สอง/CARDINAL_WORD → คัน/CLASSIFIER` จาก `นี่/DEMONSTRATIVE → ไม่/NEG → ใช่/CLASSIFICATION_COPULA → รถยนต์/NOUN`. ทั้งสอง clause คง lexical operands ตามลำดับจริง. Single-frame และ composite ที่ยืนยันใช้ selected index `(0,)`. Tests ตรวจ exact Grant owner และ Frame, Evidence จาก lexical path, compiler entry เดียวกันที่ใช้ข้าม construction และการปฏิเสธ exact inferred edge เมื่อเปลี่ยน Snapshot หรือ TextView. ขอบ transfer ที่ยืนยันคือ 2 lexical families, 2 counted predicates, 2 clause orders และ 1 WordNet control ที่อยู่นอก overlay. [Public tests](../tests/test_thai_pilot_noun_roles.py)

## Test-first และ Regression

`/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -B -m unittest -q tests.test_thai_pilot_noun_roles`. Resource RED มี 4 methods, 6 failing subtests, Exit 1. หลังเพิ่มเฉพาะสอง `IS_A` rows มี 4 PASS methods, 25 PASS subtests ใน Broad ledger. ราย ID ที่เปลี่ยนใน Test-first

| Test method ใน `NounRoleTests` | Subtest IDs ที่ RED → GREEN |
| --- | --- |
| `test_classification_and_counted_theme_keep_semantics_in_both_snapshot_orders` | `noun='รถยนต์'` และ `noun='แมว'` × `overlay_first=False/True`, `enabled=True` รวม 4 |
| `test_independent_clauses_keep_classification_and_acquisition_in_both_orders` | `order=('เขาได้รถยนต์มาสองคัน', 'นี่ไม่ใช่รถยนต์')` และลำดับกลับ รวม 2 |

Focused CPython 3.14.8 รัน `python3.14 -B -m unittest -q` ตามด้วย `tests.test_thai_pilot_` เติม suffix `noun_roles copula r30_graph graph_proof_ownership graph_authority_detached_selection snapshot_graph_repair r35` เป็นรายโมดูล. ผล 54 methods, 0 failures/errors/skips, Exit 0. รอบรวม `r36_s1` เพิ่มเป็น 87 methods, 7 failure records, 1 error, 3 skips, Exit 1. ราย IDs ของ failure และ error เทียบได้กับ H-181.

Broad ใช้ `PYTHONHASHSEED=0` และ `unittest` discovery พร้อมเก็บ method/subtest IDs และแยก `tests.test_development_runner` ตามขอบ H-181. เทียบ `(kind, ID, occurrence)` ทีละรายการ

| ประเภท | ผล |
| --- | --- |
| Existing PASS | 804 methods และ 3,953 subtests คง PASS |
| Recovered PASS | 0 ใน Broad. RED/GREEN ของงานนี้เป็น new tests |
| Existing BASELINE_RED | 51 FAIL methods และ 4 ERROR methods. 120 failure และ 6 error records คงสถานะราย ID |
| Skip | 12 records เดิม รวม 9 subtests |
| NEW_REGRESSION | 0 ในขอบ Broad |
| Newly Added | 4 PASS methods และ 25 PASS subtests |
| Broad Exit | 1 ทั้งก่อนและหลัง. หลังรัน 869 methods, 808 PASS |

[H-181 baseline ledger](TASK_022_COPULA_AFTER_IDS.json) · [H-182 final ledger](TASK_022_NOUN_AFTER_IDS.json)

## SHA-256 และ Change Integrity

ตรวจ inventory กับ snapshot ต้นรอบด้วย SHA-256, file modes และ symlink targets. ขอบคือ `experiments/`, `thai_ai/`, `tests/`, `scripts/`, `docs/`, `reports/`, `datasets/` และเอกสาร/entry point ระดับ root ที่เกี่ยวข้อง. 432 → 437 paths รวมรายงานนี้. ไม่มีการลบพาธ, เปลี่ยน mode เดิม หรือเปลี่ยน symlink ในขอบที่ตรวจ. Python Runtime, Frozen Tests, Frozen Expected Results, existing resources และ Development Runner ตรง SHA-256 เดิม. Runtime diff หลังคืนการทดลองเป็นชุดว่าง.

| Path | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `DESIGN.md` | `799064fc899b6345f4fbce8dc430216bc69a5896af4c636d18d0e73dc6a6bef0` | `13084712447d49037cc620e9cd99eb6abfb7cfbba7beaf5d87cb560bf0588338` |
| `README.md` | `0bd833e1439396c6a0607a416ed8f36b2c7064a2056d30e3c613b0ec6942d43e` | `dd859f5a7c90b8edd6a9a593fc9448a50219fdbabba9cf6600263e8c561e235e` |
| `docs/task-022-noun-role-contract.md` | — | `5c438c8932090d77e82a97cbc6b9c09254d1719285e468a10373f0b1b4dde87a` |
| `experiments/thai_pilot/noun_roles.jsonl` | — | `626fd3cf48a4aba1a31cfeb61779a087a0079444451e2bfc16a54b47519f8a45` |
| `tests/test_thai_pilot_noun_roles.py` | — | `955684e438fd92aa474f2b659c3b7f0eb415bc0b49b6068b213e19bd85e47ca8` |
| `reports/TASK_022_NOUN_AFTER_IDS.json` | — | `1d87d2dcc0c24fc7e8ac534c7a30637ffab9d41ed4f0b4833e128d5a34516455` |
| รายงานนี้ | — | ตรวจแยกจากเนื้อหารายงาน |

## Known Limitations และ NOT_TESTED

- Default Analyzer และ pinned snapshots ใช้ inventory เดิม. โหลด overlay ผ่าน API ในตัวอย่าง. การเพิ่มคำแบบ B1 อย่างเดียวไม่ได้สิทธิ์ counted role. คำที่โยง WordNet อยู่แล้วต้องคง precedence ของ grounded sense. «เครื่อง» ยังไม่มี license ในขอบนี้. Relative clause, demonstrative «สิ่งนี้» และ contrast ตาม X01/X02 ยังคง UNSUPPORTED.
- ตรวจสถาปัตยกรรมจาก source และ Mermaid flow แบบ static. Resource ใหม่นำเข้าช่อง Knowledge compiler เดิม จึงไม่มีลูกศรใหม่. Mermaid rendering, Held-out/Human Evaluation, Linux/Windows, Owner Full Suite และ Remote CI เป็น `NOT_TESTED`. Owner ตรวจ clean checkout ตาม AGENTS.md โดยใช้ interpreter absolute path. [Owner verification](TASK_022_FINAL_VERIFICATION.md#5-owner-full-suite-command)
- TASK-022 คง OPEN รอ Owner และ ChatGPT ตรวจรับ.
