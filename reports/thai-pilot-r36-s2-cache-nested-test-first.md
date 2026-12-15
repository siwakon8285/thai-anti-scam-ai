# TASK-022-R36-S2 — Cache Provenance & Nested Grammar Test-first RED

**`CACHE_AND_NESTED_GRAMMAR_TEST_FIRST_RED_READY_FOR_INDEPENDENT_REVIEW`**

ชุดเสริม `GCX-` มี 8 IDs และ 8 methods. Oracle มาจาก Grammar Composition Contract, Final Test Matrix 27 IDs และ Independent Root Cause Audit ที่ Owner ตรวจรับ. ชุดเสริมตรวจหลักฐานที่ audit พบ โดยคง Matrix, Runtime และ Frozen Expected Results เดิม. Public, controlled lexical traversal, isolated sequence และ typed B1 fixtures ใช้คนละขอบทดสอบ. [Contract](../docs/thai-pilot-r36-s2-grammar-composition-contract.md) · [Final Test Matrix](../docs/thai-pilot-r36-s2-grammar-composition-test-matrix.md) · [Supplemental tests](../tests/test_thai_pilot_r36_s2_cache_nested.py)

## 1. Root cause และข้อกำหนดที่ตรวจ

| ระดับ | กลไกที่เป็นต้นเหตุ | Tests และ oracle |
| --- | --- | --- |
| P0 · Cache provenance | `simple()` ใช้ค่าของ `part` ใน cache key. สอง paths ที่มีค่าเท่ากันจึงคืน Frame ที่ยังอ้าง Evidence instances ของ path แรก. Registration สร้าง CandidateOwner ใหม่ แต่ไม่ผูก Frame evidence ใหม่ | `GCX-K01/K02` แยก hit บน path เดิมออกจาก equal-value path คนละ Evidence และสลับ A/B. `GCX-K03` ตรวจ Analysis และ opt-in Session isolation. `GCX-R02` คุม licensing status |
| P1 · Nested Grammar | `simple()` ไม่ขอ typed assessment เหมือน evaluator ของ whole direct clause. Scheduler ของ `COMPOSITION` ผูกกับ cues เดิม เช่น ASPECT/PURPOSE. การสลับ traversal ไม่ทำให้ eligible assessment เกิดขึ้น | `GC-B01/B02/D01` ยืนยัน Public RED เดิม. `GCX-G01` เปลี่ยน role noun เป็นนักเรียน เพิ่ม spacing contrast และกลับลำดับ paths ที่สร้างจาก lattice จริง |
| P1 · Partial boundary | `_argument_fragment()` เก็บ span ของ tokens ทั้ง fragment เมื่ออยู่หน้าจุดจึงครอบ punctuation ที่เป็น tail และทับ cue. B1 ปฏิเสธตามกติกาเดิม | `GCX-B01` ตรวจ Public สองทิศและ whitespace. `GCX-B02` ตรึง source/Frame/Acts แล้วเปลี่ยน unknown หรือ cue ทีละอย่างเพื่อพิสูจน์เหตุปฏิเสธ |
| Resource licensing | `LEXICAL_ONLY` ปรากฏใน diagnostics แต่ไม่เข้าสู่ composable lattice. Grounded NOUN ยังต้องเข้า `knowledge.places` หรือมี proof ที่ได้รับอนุญาตก่อนประกอบ MOVE destination | `GCX-R01` แยก NOUN กับ PLACE. `GCX-R02` แยก QUALITY สองสถานะและ mixed snapshot. `GC-I03` คง nested QUALITY transfer เป็น RED |

[Clause cache](../experiments/thai_pilot/grammar.py#L1226) · [Candidate registration](../experiments/thai_pilot/__init__.py#L65) · [Scheduler](../experiments/thai_pilot/__init__.py#L544) · [Argument fragment](../experiments/thai_pilot/grammar.py#L1096) · [B1 boundary](../experiments/thai_pilot/assessment_binding.py#L352)

ทางเลือกสำหรับขั้นตรวจรับถัดไปคือเก็บการตัดสินเชิงความหมายที่ใช้ซ้ำได้แยกจาก Frame evidence หรือจำกัด cache entry ที่ถือ evidence ให้ใช้ซ้ำเฉพาะเมื่อยังผูกกับ path และ source authority เดิม. ทั้งสองทางต้องรักษา hit บน path เดิมและตรวจ scope, parent policy และ resource context. Tests ตรึงผลด้าน provenance และการ reuse โดยเปิดวิธีแก้ไว้ให้ Owner ตรวจรับ.

## 2. Cache Provenance Test Matrix

| ID | Controlled contrast และ oracle | ผล |
| --- | --- | --- |
| GCX-K01 | Cold → warm บน path เดิม เทียบ warm ที่สลับเป็น path ใหม่ค่าเท่ากัน. ทำ A/B และ B/A. เทียบ semantic key, RAW/NFC และ Evidence identity แยกกัน | **FAIL** · 2 ผ่าน / 2 RED. Path เดิม hit และรักษาหลักฐาน. Path ใหม่ใช้ Frame evidence จาก path แรก แม้ cold บน path ใหม่ผูกหลักฐานถูกต้อง |
| GCX-K02 | ส่ง paths ค่าเท่ากันสองรายเข้า Analyzer โดยเปลี่ยนเพียง traversal. ทั้งคู่ต้องลงทะเบียนคนละ Owner Identity ภายใน Analysis เดียวและถือ proof ของตนก่อนจัดกลุ่ม | **FAIL** · 0 ผ่าน / 2 RED. ได้สอง identities และ semantic key เท่ากัน แต่ Candidate รายที่สองผ่าน registration พร้อม Frame ที่อ้าง path แรกทั้งสองลำดับ |
| GCX-K03 | สลับลำดับ Public Analysis แล้วเรียก input เดิมซ้ำ. เทียบ opt-in Sessions ที่ใช้ attempt number เท่ากัน | **PASS** · 3 ผ่าน. Analysis origins และ Evidence objects แยกกัน |
| GCX-R02 | `LEXICAL_ONLY → GROUNDED` และลำดับกลับ เทียบกับ snapshot เดียวที่มีทั้งสองสถานะคนละ sense | **PASS** · 6 ผ่าน. Path และ B1 ใช้เฉพาะ grounded sense ของ snapshot ต้นทาง |

ข้อบกพร่องด้าน Cache ทำซ้ำได้ที่ controlled traversal และ Candidate intake. การทดสอบครั้งนี้ยังไม่แสดงว่า lattice ปกติสร้างคู่ equal-value/different-evidence เอง หรือว่า Planner เผยแพร่ความหมายผิดจากคู่ดังกล่าว.

## 3. Public Grammar และ Partial Boundary

| ID | Public หรือ isolated | ผล |
| --- | --- | --- |
| GCX-G01 | Public คู่จุดและ `และ` กับ role noun นักเรียน ใช้ลำดับ lattice traversal จริงและลำดับกลับ | **FAIL** · 4 RED. พบ NEG, quality และ cue พร้อม RAW/NFC ที่คาด แต่ผลยัง `UNSUPPORTED/COMPLETE`. Expected `SUPPORTED/COMPLETE`, สอง `STATE`, owned `COORDINATION 0→1`, clause NEG เกาะ quality ฝั่งซ้าย และ multi-frame `ABSTAIN` พร้อม proof |
| GCX-B01 | Public สองทิศของ `เขาไม่ดี` กับ `ผมไปร้านกาแฟมา` ทั้งรูปเดิมและมี whitespace เพิ่ม | **FAIL** · 4 RED ที่ Public. ไม่มี Candidate ให้ตรวจ Public B1 หรือ Planner downstream |
| GCX-B01 | Isolated parent sequence กับ direct readings ตามสองทิศและ whitespace ข้างต้น | 2 ผ่าน / 2 RED. Assessment-first รักษา `PARTIAL_ARGUMENT`, unresolved role `DESTINATION`, known cue, endpoints และ Evidence ของ constituents ทั้งสาม. Fragment-first คง unknown `[0,15)` ทับ cue `[14,15)`, ได้ `INVALID_INDEPENDENT_BOUNDARY` ทั้งสองรูป |
| GCX-B02 | Typed B1 บน fragment-first fixture ตรึง source, scope และ Frame. ใช้ช่วง fragment `[0,14)`, ทดสอบ unknown ทับจุด และแทน cue ด้วย Evidence ค่าเท่ากันคนละ object | **PASS** · 3 ผ่าน. Control ได้ `ACCEPTED`, overlap ได้ `INVALID_INDEPENDENT_BOUNDARY`, foreign cue ได้ `FOREIGN_RELATION_EVIDENCE` |

GCX-B02 เป็น guard control ที่กำหนด unknown ตาม fixture ให้ตรวจ B1 ได้ ส่วน GCX-B01 ตรวจพิกัดที่ production sequence คืนจริงโดยไม่แก้ unknown ก่อน B1. ข้อสังเกตของ Public และ isolated probe จึงมีคนละขอบหลักฐาน. [Public และ isolated fixtures](../tests/test_thai_pilot_r36_s2_cache_nested.py#L250)

ตัวอย่างผล assertion จาก invocation สุดท้าย

```text
GCX-K01/K02: False is not true : Frame uses evidence outside its lexical path at (0, 7)
GCX-G01:    ('UNSUPPORTED', 'COMPLETE') != ('SUPPORTED', 'COMPLETE')
GCX-B01:    ('INVALID_INDEPENDENT_BOUNDARY', ((0, 15),)) != ('ACCEPTED', ((0, 14),))
```

## 4. Resource-only Transfer

ทุกแขนตรึง Runtime และส่ง snapshot เข้า Public Analyzer ด้วย `graph_profile="A"`, `conversation_foundation=True`, `compositional=True` และ budget เดียวกัน. ไม่มีการเปลี่ยน data files.

| Test | การเปลี่ยน resource เท่านั้น | ผลที่ตรวจได้ |
| --- | --- | --- |
| GCX-R01, ผ่าน 3/3 | `ร้านกาแฟ` จาก lexical-only เป็น grounded NOUN แล้วเพิ่ม `PLACE` โดยตรึง noun/sense เดิม | Lexical-only อยู่ใน observations. Grounded NOUN เข้าสู่ lattice แต่ standalone ยัง `PARTIAL_ARGUMENT` และ destination ยัง unresolved. เมื่อเพิ่ม PLACE ได้ `MOVE/DESTINATION(ร้านกาแฟ)` และ `SHARE`; legacy pair เปลี่ยนจาก independent partial เป็น complete `COORDINATION`. Typed nested `เขาไม่ดี. ผมไปร้านกาแฟมา` ที่ฝั่งขวาเป็น SHARE ยังอยู่พ้น scope ที่เสนอ |
| GCX-R02, ผ่าน 6/6 | `สุภาพ` จาก lexical-only เป็น grounded QUALITY, สลับลำดับ และเพิ่ม lexical-only sense คู่แข่งใน snapshot เดียว | Grounded sense ให้ standalone role-complement quality ลบ โดย clause polarity บวก. B1 resolve Entry ถึง snapshot ปัจจุบัน. Lexical-only ไม่มี path ที่อนุญาตให้สร้าง Frame |
| GC-I03 เดิม | A/B บน standalone, nested และ question | Standalone transfer และ question negative ผ่าน. Nested grounded quality ยัง RED สองลำดับ. ยังไม่ผ่าน Foundation Transfer สำหรับ nested Public Pipeline |

| Snapshot fixture | SHA-256 |
| --- | --- |
| NOUN lexical-only | `3a53423ed2e024723fb3b51a3bf1b7da41aae723cf7203c5ff221e178ed2e171` |
| NOUN grounded | `5d5019878c1d2b018bdb24c06bcef55afa933b987f6b8f86ba9fa4f04552721a` |
| NOUN grounded + PLACE | `884ef01fe8a8cfd3e00d4841a92a6bc11a134fb8dbad72f59d74919993ab329b` |
| QUALITY lexical-only | `665b934aea3157838546679c23e7c498c6ae39a61a53460c35eaf555f51755a4` |
| QUALITY grounded | `40b046c67303dcc8fc6c97f7ea1d730ae5db22e965d3fc7d30f255eb76ff8869` |
| QUALITY grounded + lexical-only sense | `680b2d638a22097307cfc555d04894088b1911037e7a8b83a4882ccb03d78813` |

QUALITY ใช้ project-authored snapshot compiler ตาม fixture เดิม. การทดสอบนี้ไม่เปลี่ยน policy ของ supplemental resource API. [Resource compiler](../experiments/thai_pilot/knowledge.py#L477) · [MOVE licensing](../experiments/thai_pilot/grammar.py#L601)

## 5. Regression, RED และ Test Errors

ใช้ macOS arm64 / CPython 3.14.8, `python3 -B` และ `unittest` โดยนับ methods กับ subtests แยกกัน. รันใต้ guard ที่ปิด file writes, subprocess, network และ private paths. คำสั่งรันชุดเสริมโดยตรงคือ `python3 -B -m unittest -v tests.test_thai_pilot_r36_s2_cache_nested`.

| ชุด | Methods หรือ IDs | Subtests | Errors | Exit |
| --- | --- | --- | ---: | ---: |
| GCX supplemental | 8 IDs / 8 methods. ผ่าน 4, RED 4, blocked 0 | 33 ทั้งหมด. ผ่าน 19, behavioral failures 14 | 0 | 1 |
| Final Test Matrix เดิม | 27 IDs / 27 methods. ผ่าน 19, RED 6, blocked 2 | ผ่าน 104, behavioral failures 11, blocked 5. มี failure ระดับ method อีก 1 ใน GC-B02 | 0 | 1 |
| Frozen S1 และ S1 Phase 1 | 42 methods. ผ่าน 38, baseline RED 1, decoder skips 3 | ผ่าน 209 | 0 | 1 |
| R35, R8, R17, Publication Recovery และ S2 Phase 1, Evidence Repair, Final Integrity, Partial Multiframe, Shared PARTIAL Ownership | ผ่าน 77/77 methods | ผ่าน 262 | 0 | 0 |

Negative controls เดิมของ quotation, hypothetical, question, attribution, independent focus, multi-frame abstention และ stale/foreign evidence ผ่านในขอบที่รัน. GC-C03 ผ่าน 13 subtests รวม Public CAUSE/REASON_FRAGMENT ทั้งหกแขน โดยคง Expected Results เดิม. Frozen S1-A02 ทำซ้ำ `BASELINE_RED_UNCHANGED`. S01–S03 ยัง skip ที่ decoder boundary. GC-J01 และ GC-J03 ยัง `BLOCKED_DEPENDENCY` เพราะ Public Grammar ไม่ส่ง typed Candidate. ไม่มี Import, collection, fixture หรือ test error ในชุดผลสุดท้าย. [ผลเดิมและชุด regression](thai-pilot-r36-s2-grammar-composition-test-first.md#4-baseline-regression)

## 6. Change Integrity และ NOT TESTED

เพิ่มเฉพาะ test module และรายงานนี้. เปรียบเทียบ SHA-256, file modes และ symlink targets ของ 1,433 รายการนอกขอบก่อนและหลัง. Runtime, Production, Knowledge Resources, Frozen Tests/Expected Results, README, DESIGN และเอกสาร Contract คงเดิม. ตรวจแผนภาพที่เกี่ยวข้องเทียบกับขอบ Runtime ปัจจุบัน โดยคงภาพ proposed composition แยกจากเส้นทางที่ใช้งานจริง. ไม่มีการใช้ Git, เข้าถึง private paths หรือเพิ่ม dependency.

| ไฟล์ | SHA-256 |
| --- | --- |
| Supplemental test module | `b92ff6f4a68815a3e8e3ee79fc1fb02f0f6dc563d4a478521fa2de90efe84335` |
| Final Test Matrix module เดิม | `301ff6eb3e3d8b212483e62358c8e0412ab5a0a831efc4b3062e5fb84e75148e` |
| Approved Grammar Composition Contract | `442bf2f5783b74064aa670b8cf67177caa539a72ec064fe47101ab69fe43a63d` |
| Approved Final Test Matrix | `80f0ce4b847eec3e1fadeb8613e95aecba885bfe2a8b8276d6defe022003e82c` |

**NOT TESTED** การเกิด equal-value/different-evidence จาก lattice ปกตินอก controlled traversal, ผลหลังซ่อม Runtime, independent Surface Text evaluation, Full Suite, Remote CI, Linux/Windows และ Phase 2. หยุดรอ Owner และ ChatGPT ตรวจรับผล RED ก่อนอนุมัติ Runtime แยกต่างหาก.
