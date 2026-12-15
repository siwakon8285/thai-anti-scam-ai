# TASK-022 · Compositional Identity, Copula & Negation Generalization

**OPEN / NEEDS INDEPENDENT REVIEW**

Experimental Thai Pilot เข้าใจ `ใช่` ตาม lexical class ในกรอบจำแนกประเภท ระบุบุคคล และตอบรับหรือปฏิเสธ. รักษา `เป็น` ในกรอบบทบาทเดิม. งานนี้ใช้ทรัพยากรที่สร้างในโครงการและ Standard Library. Expected Results เดิมคงอยู่.

## Root Cause และการตัดสินใจ

| ชั้น | หลักฐานก่อนแก้และการตัดสินใจ |
| --- | --- |
| Orthography → lexical matching | `view()` ให้ NFC และ RAW mapping สำหรับ «คุณไม่ใช่ครู». «ใช่» ไม่มี grounded binding ใน snapshot เดิม. Lattice ส่ง `UNKNOWN` ที่ตรงพิกัด. เมื่อเพิ่ม binding ใน RAM พิกัดเดิมอ่านได้ จึงไม่มีหลักฐานว่า normalization เป็นต้นเหตุ. [TextView](../experiments/thai_pilot/orthography.py#L108) · [Lexical lattice](../experiments/thai_pilot/lexicon.py#L98) |
| Lexical class → predicate | `ENTITY_SLOTS["COPULA"]` รับเฉพาะ `ROLE_NOUN` และ `_nominal()` สร้าง legacy `ATTRIBUTE` ตาม concept ของ head. Alias «ใช่» เป็น `COPULA/ROLE` จึงคืนกรอบบทบาท และคำเดี่ยวขาด complement. `_pragmatic_clause()` ของ identity เดิมใช้ WH actor กับ copula. ขาด construction ที่ให้ lexical head เดียวประกอบเป็น classification, referent identification หรือ polarity response ตาม operands. [Legacy slot](../experiments/thai_pilot/resources.py#L22) · [Grammar](../experiments/thai_pilot/grammar.py) |
| Predicate → scope | `_classification()` อ่านสรรพนามหรือ demonstrative, simple `NEG`, copula และ complement จาก issued path. คำนามให้ `CLASSIFY`, สรรพนามผู้ถูกอ้างถึงให้ `IDENTIFY`, bare copula ให้ `POLAR_RESPONSE`. Question tail คง `QUESTIONED`. ขอบ DIRECT ป้องกันการยก embedded reading มา assert. Bounded contrast ใช้ role clause ขวาที่ละ actor กับ left classification ที่มีผู้กระทำชัดเจน. `SHARED_ACTOR` ชี้ dependency กลับไปยังข้ออ้างซ้าย. ขอบจุดใช้ independent-clause อันเดิมและเก็บ licensed unknown. |
| Admission → response | ใช้ exact lexical path, CandidateOwner, Frame และ generic Frame Grant เดิม. Grammar ส่ง negator, actor, complement และ cue โดย identity. Planner แยกการรายงาน classification/identification, คำถามที่ยังยืนยันไม่ได้ และ polarity response ที่ไม่มี antecedent. Realizer เรียบเรียงจาก Frame. No changes to assessment B1 or Snapshot authority. [Candidate admission](../experiments/thai_pilot/source_binding.py#L224) · [Frame Grant](../experiments/thai_pilot/planner.py#L462) · [Realization](../experiments/thai_pilot/realization.py#L18) |

อ่าน pinned PyBot revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ใน understanding entry และ observer. พบการแยกขั้นตีความก่อนเลือกคำตอบ. นำหลักแบ่งหน้าที่มาใช้กับ typed Thai Frame ที่มีหลักฐานอยู่แล้ว. Wongwattana แยก predicational และ non-predicational copulas และอธิบายการใช้ «ใช่» ใน polar questions/response. Miestamo วิเคราะห์ตัวอย่าง Thai nominal negation ที่ operator และ nominal complement เป็นคนละหน่วย. โครงการใช้ข้อค้นพบเพื่อกำหนด slots และ guards ของตนเอง โดยรักษา legacy «ไม่เป็น/ไม่ได้เป็น» ตาม contract. แนวทาง resource alias มีต้นทุน code ต่ำแต่กลืน semantics และเปิด false equivalence. กลไก lexical-class เฉพาะมีขอบตรวจได้และพกไปใช้กับกรณีใหม่ได้. Nested scope และ focus negation ต้องมี representation ที่แยกต่างหากจึงเลื่อนออกไป. [PyBot understanding source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/__init__.py) · [Wongwattana, Complexities of Thai Copular Constructions](https://openresearch-repository.anu.edu.au/bitstreams/2753ce6b-0b83-4f12-9fac-fe998999475b/download) · [Miestamo, Negation](https://www.linguistics.berkeley.edu/~syntax-circle/syntax-group/spr08/miestamo.pdf)

## Resource-only A/B ก่อนแก้ Runtime

ใช้ `Resource` → `to_jsonl()` → `read_resource(StringIO(...))` → `_build_snapshot()` และ attach project graph เดิม. คง Runtime และ analyzer flags เดิมทั้งสาม lanes ด้วย `graph_profile="E", conversation_foundation=True, compositional=True, joint_recovery=True`. A คือ foundation snapshot. B1 เพิ่ม groundings ของ «หมอ» (ROLE_NOUN), «นี่» (DEMONSTRATIVE), «รถยนต์» (NOUN) และ «ใช่» (COPULA/ROLE). B2 เปลี่ยนเฉพาะ kind/concept ของ «ใช่» เป็น CLASSIFICATION_COPULA/IDENTITY_CLASS. ใช้ resources ที่สร้างใน RAM เท่านั้น.

| Contrast | A | B1 | B2 |
| --- | --- | --- | --- |
| คุณไม่ใช่ครู · เขาไม่ใช่หมอ · เขาไม่ใช่ครู | UNSUPPORTED | Legacy ROLE denial 3/3 | UNSUPPORTED |
| ฉันไม่ใช่นักเรียน · เขาไม่ใช่นักศึกษา | UNSUPPORTED | Legacy ROLE denial 2/2 ใน lexical family ที่ไม่ใช้เพิ่ม resource | UNSUPPORTED |
| คุณใช่ครูไหม | UNSUPPORTED | `ANSWER_ROLE` ของ legacy route | UNSUPPORTED |
| เขาไม่ใช่ครู แต่เป็นหมอ | UNSUPPORTED | Composite ROLE สองกรอบ โดย actor หลังยังว่าง | UNSUPPORTED |
| ใช่ครับ · ไม่ใช่ครับ · นี่ไม่ใช่รถยนต์ | UNSUPPORTED | UNSUPPORTED แม้ lattice ได้รูปคำเพิ่ม | UNSUPPORTED |
| เขาได้รถยนต์มาสองคัน | SUPPORTED + graph proof | UNSUPPORTED หลังเติม NOUN ทั่วไป | UNSUPPORTED หลังเติม NOUN ทั่วไป |

Python probe Exit `0`. ทั้ง alias และ lexical kind ใหม่ด้วย resource อย่างเดียวไม่ผ่าน oracle. Alias ให้ surface transfer 2/2 แต่ semantic transfer ตาม contract ใหม่ 0/2. จึงไม่เพิ่ม «รถยนต์» เป็น grounded noun ใน bundled overlay. ภายหลังตรึง Runtime ใหม่ Resource-only A/B และ B/A ของ test-only noun «ลูกข่าง» ให้ baseline UNSUPPORTED และ overlay CLASSIFY ด้วย exact compiler entry ครบ 4/4 แขน. [Resource-only transfer test](../tests/test_thai_pilot_copula.py#L114)

## Test-first และ Public Runtime evidence

[Contract ที่ตรึงก่อน Runtime](../docs/task-022-copula-contract.md) · [Test suite](../tests/test_thai_pilot_copula.py)

รัน `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -B -m unittest -q tests.test_thai_pilot_copula` ก่อน Runtime ได้ 7 methods, 18 failure records, Exit `1` จาก construction ใหม่ที่ยังขาด. หลังซ่อม 7 methods และ 29 subtests ผ่าน, Exit `0`. 18 RED เป็น GREEN และ 11 controls คง PASS. ตรวจ resource transfer สองลำดับและ independent PARTIAL สองลำดับ.

ตารางนี้มาจาก `experiments.thai_pilot.analyze(text)` โดยตรง. ทุกแถวที่มี Frame ได้ selected `(0,)`, exact Evidence owner และ Candidate Admission. Grant ของ PARTIAL ส่งเฉพาะ focus. แถว UNSUPPORTED ไม่มี selected Frame หรือ Grant. Common raw/NFC lexical path ของ «ไม่ใช่» คือ `ไม่/NEG + ใช่/CLASSIFICATION_COPULA`. ประธานใช้ PERSON หรือ DEMONSTRATIVE; กรรมใช้ ROLE_NOUN, NOUN หรือ PERSON.

| Input | Actual semantic result / Planner | Actual Response / Verdict |
| --- | --- | --- |
| คุณไม่ใช่ครู | CLASSIFY · ADDRESSEE · ครู · NEGATIVE/DIRECT/ASSERTED · predicate scope | เข้าใจครับ ที่บอกคือผมไม่ใช่ครู · CORRECT |
| เขาไม่ใช่หมอ | CLASSIFY · THIRD_PARTY · หมอ · NEGATIVE/DIRECT/ASSERTED | เข้าใจครับ ที่บอกคือคนที่พูดถึงไม่ใช่หมอ · CORRECT |
| ใช่ครับ / ไม่ใช่ครับ | POLAR_RESPONSE · +/− · ไม่มี proposition/antecedent ที่ระบุเอง | รับทราบครับ คุณตอบรับ / รับทราบครับ คุณตอบปฏิเสธ · CORRECT |
| เขาไม่ใช่ครู แต่เป็นหมอ | CLASSIFY− และ ROLE+ · CONTRAST/SHARED_ACTOR · ใช้ผู้ถูกกล่าวถึงคนเดิม | เข้าใจครับ ที่เล่าคือคนที่พูดถึงไม่ใช่ครู แต่เป็นหมอ · CORRECT |
| เขาไม่เป็นครู / เขาไม่ได้เป็นครู | Legacy ATTRIBUTE/ROLE · NEGATIVE · polarity เดิม | เข้าใจครับ ข้อความนี้ปฏิเสธเรื่องครู · CORRECT |
| เขาไม่ใช่ครู / ฉันไม่ใช่นักเรียน | CLASSIFY− · THIRD_PARTY/SPEAKER · roles จาก resource เดิม | เข้าใจครับ ที่บอกคือคนที่พูดถึงไม่ใช่ครู / เข้าใจครับ ที่บอกคือคุณไม่ใช่นักเรียน · CORRECT |
| คุณใช่ครูไหม / นั่นใช่สมุดไหม | CLASSIFY · QUESTIONED · ไม่ assert ประเภท | ผมยังยืนยันเรื่องที่ถามจากข้อความนี้ไม่ได้ครับ · CORRECT |
| นี่ไม่ใช่หนังสือ | CLASSIFY− · PROXIMAL · grounded NOUN | เข้าใจครับ ที่บอกคือสิ่งนี้ไม่ใช่หนังสือ · CORRECT |
| คุณไม่ใช่ผม | IDENTIFY− · ADDRESSEE → SPEAKER · grounded PERSON | เข้าใจครับ ที่บอกคือผมไม่ใช่คุณ · CORRECT |
| เขาไม่ใช่ครู. ผมอ่านปุ้มมา / ลำดับกลับ | PARTIAL · unresolved THEME คงอยู่ · Grant เฉพาะ CLASSIFY− | เข้าใจครับ ที่บอกคือคนที่พูดถึงไม่ใช่ครู · PARTIAL ทั้งสองลำดับ |
| นี่ไม่ใช่รถยนต์ / เขาไม่ใช่แค่ครู / ไม่ใช่ว่าเขาไม่เก่ง / ผมไม่ได้บอกว่าเขาไม่ใช่ครู | UNSUPPORTED · ไม่มี classification/identity ที่หลุด scope | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? · UNSUPPORTED |
| เขาได้รถยนต์มาสองคัน | ACQUIRE · รถยนต์ 2 คัน · graph proof เดิมและ Grant | เข้าใจครับ ที่เล่าคือคนที่พูดถึงได้รับรถยนต์ 2 คัน · CORRECT |
| เขาไม่ดี. เขาได้รถยนต์มาสองคัน | SUPPORTED · graph-backed quantity และ assessment · ABSTAIN ที่ Publication | ผมยังยืนยันความหมายส่วนที่กำลังประเมินไม่ได้ครับ · CORRECT ตาม composition policy |
| เขาไม่ดี.ซซซ | UNSUPPORTED · OOV preserved | ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ? · UNSUPPORTED |

Probe 22 inputs Exit `0`. สรุปตามขอบที่ตรึงคือ 15 CORRECT, 2 PARTIAL, 5 UNSUPPORTED และ 0 INCORRECT. นี่เป็น controlled cases ที่เปิดเผยแล้ว. `experimental_context.step()` และ CLI pipe ทั้งสองโหมดเผยแพร่ classification จาก Public Runtime จริง, Exit `0`.

## Regression และ snapshot isolation

Broad รอบแรกหลัง append resource เข้า pinned foundation พบ R35 F7/F8 และ F9 ตกที่ expected digest. แยก resource เป็น current `copula_knowledge()` overlay สำหรับ default analyzer/CLI/Session. คง foundation ที่ R35 pin และเคารพ explicit `knowledge=`. Expected Results ทั้งสองไฟล์เดิมคงไว้. Replay สุดท้าย R35 ผ่าน 10/10.

| ชุด | ผลจริง |
| --- | --- |
| Focused | 100 methods, 0 failure/error, 9 dependency skip records, Exit 0 |
| Broad H-180 ก่อน | 797 PASS จาก 858 methods, 120 failures, 6 errors, 12 skips, Exit 1 |
| Broad หลัง | 804 PASS จาก 865 methods, 120 failures, 6 errors, 12 skips, Exit 1 |
| Exact ID comparison | 797 PASS methods และ 3,924 passing subtests เดิมคงผ่าน. เพิ่ม 7 PASS methods และ 29 passing subtests. ไม่มี existing ID เปลี่ยนสถานะ. `NEW_REGRESSION=0` |

Focused คือ copula suite, หกโมดูล H-179, event evidence isolation, independent findings และ R35. Broad ใช้ `PYTHONHASHSEED=0`, unittest discovery ยกเว้น Development Runner ที่เรียก Git. `BASELINE_RED` คงสถานะเดิม. [H-180 baseline](TASK_022_ROOT_CAUSE_AFTER_IDS.json) · [Current Broad ledger](TASK_022_COPULA_AFTER_IDS.json) · [Runtime diff](TASK_022_COPULA_RUNTIME.diff)

## SHA-256 และข้อจำกัด

Inventory ก่อนแก้ 426 ไฟล์ หลังเพิ่ม report 432 ไฟล์. Runtime diff สร้างจากซอร์สก่อนแก้ที่ตรวจ SHA-256 ตรง baseline แล้ว. Frozen Tests, Expected Results เดิม, Production Runtime, Development Runner และ resource เดิมมี SHA-256 ตรง baseline. เพิ่ม resource ภายในโครงการเพียงชั้นเดียวและ test module ใหม่.

| Path | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `DESIGN.md` | `da83f3fdc92248f8f98a98541aef8c7088d346a5569882c0946055028ce623a1` | `799064fc899b6345f4fbce8dc430216bc69a5896af4c636d18d0e73dc6a6bef0` |
| `README.md` | `68ce6661fbd39b7852767248c1c6e3c1ea1592dd3b787cdc1677ff8816b800f5` | `0bd833e1439396c6a0607a416ed8f36b2c7064a2056d30e3c613b0ec6942d43e` |
| `docs/task-022-copula-contract.md` | — | `a66988b74752c761d2acfccb99561ebd3839740fd6cda8e7accd04ac8282f188` |
| `experiments/thai_pilot/__init__.py` | `106e736e07c39fd3dc5ef476640d2fd96bd5a05d407d1cbacffd30c1062351d0` | `1a6e360a92150958f7cf0b7f9a15226a562bf63e1529e6665321f5923a1d472a` |
| `experiments/thai_pilot/copula.jsonl` | — | `7f4e7e97246b6ede856c76abde1aaf3d02236126447d57e5a51e3ed2625bd0d8` |
| `experiments/thai_pilot/experimental_context.py` | `4165b1c8f1a79af44a426b7dcb9fc1767a281ccdbee2f15ae98afab1225e017f` | `a61b63171202692d22da707f77cbf26f9a7fe91284ceefad283ca47904adecee` |
| `experiments/thai_pilot/grammar.py` | `d7a996b9bbdad9edf98b4b6c0fe702c4cb2493cd392db3ec3dc7c0f8e5db269f` | `5cceedecf17bfcb5bed7c5dbd6500c50f6e536f111bbff15e87fb67e0cace074` |
| `experiments/thai_pilot/interactive.py` | `48aa92ead710c4ffc3a25ea21dbdd61eebaa84239027c53c1286e5c2b8d85fc5` | `2b315164d6a46f862d094e19eb712aa6998a9aed1649a286e47817bf2c673af2` |
| `experiments/thai_pilot/knowledge_r17.py` | `54d36db5fc72baf956aaac14709803cc8939f1e4414dfc8b50325168489b1000` | `cc395c346d8a0356deb4ae6cc47a6df8bab4acee3c5fdc5e55295b8952716ffc` |
| `experiments/thai_pilot/planner.py` | `ba16d51feb29d68b80b3b526e2f310fa2aeb63e6b02a8bc5020980c28baa6505` | `3bdaaf72328aeb219a37f2affc60e1c7da8bb4a7a56d8b28d06a545a04c7f30f` |
| `experiments/thai_pilot/realization.py` | `39fe2cd81f4db4ddf09a6353eb2751db634af9d2deefdaadff9f57ac657f0ec8` | `8476f7d780ad624cea1321ac9ea59a3046204959d6bfb7864651db784b062aca` |
| `reports/TASK_022_COPULA_AFTER_IDS.json` | — | `6593e0d1bd3514892cf04e48effc7617b8057ea37b4ff6709994f14820d44e08` |
| `reports/TASK_022_COPULA_RUNTIME.diff` | — | `f6f6fc66e7d8fd02041b5b1bd1c8bfc4aa98baa53e7ce902e22286e004b1376d` |
| `tests/test_thai_pilot_copula.py` | — | `c1ec8afce9bf100279fb63deb59b8c2b946141f986030e6710720e6083f2d5a3` |

ยังไม่รองรับ nested/report scope, focus «แค่», generic ellipsis ข้าม clause และ classification กับ noun ที่ไม่มี grounded license. การยืนยัน knowledge นี้จำกัดใน development controls และ synthetic resource A/B. `NOT_TESTED` ได้แก่ held-out, human evaluation, performance, Owner Full Suite, Remote CI, Linux/Windows และ Mermaid rendering. README, DESIGN และ Scope contract อัปเดตแล้ว. TASK-022 คง OPEN รอ Owner และ ChatGPT ตรวจรับ.
