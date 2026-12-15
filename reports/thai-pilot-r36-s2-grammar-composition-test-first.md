# TASK-022-R36-S2 — Grammar Composition Test-first RED

**`GRAMMAR_COMPOSITION_TEST_FIRST_RED_READY_FOR_INDEPENDENT_REVIEW`**

ใช้ Grammar Composition Contract และ Final Test Matrix ที่ Owner อนุมัติเป็น oracle. เพิ่มหนึ่ง `unittest` module โดยฝัง fixtures ใน test module. Public arms เรียก `analyze()` หรือ Session `step()` จริง. Typed arms แยกทดสอบ Grammar sequence, pre-Arbitration admission, Arbitration หรือ Planner handoff ตาม ID. ตรวจโครงสร้างความหมายและการอ้างถึงหลักฐานโดย identity. การเทียบข้อความใน GC-J03 ใช้ข้อความของ Plan ใน turn เดียวกันเพื่อตรวจ delivery integrity. [Contract](../docs/thai-pilot-r36-s2-grammar-composition-contract.md) · [Final Test Matrix](../docs/thai-pilot-r36-s2-grammar-composition-test-matrix.md) · [Tests และ fixtures](../tests/test_thai_pilot_r36_s2_grammar_composition.py)

## 1. Root cause แยกตามชั้น

| ชั้น | หลักฐานที่รันจริง |
| --- | --- |
| Recognition, RAW/NFC และ Licensing | GC-B01 พบจุด `[8,9)` และ `และ/s.096 [9,12)` ตามแขน. GC-C01 พบ `ร้านกาแฟ [14,22)` ใน vocabulary แต่ foundation snapshot ไม่มี exact entry ของ `ร้านกาแฟ` หรือ `ร้าน`. Probe เก็บ `ร้า [14,17)` กับ `น [17,18)` เป็น unknown และ `กาแฟ/s.140 [18,22)` เป็น grounded constituent. พิกัดนี้เป็น RAW=NFC. Predicate และ aspect ให้ unresolved role `DESTINATION` โดยไม่มี nominal head หรือ MOVE Frame ที่ยืนยันปลายทาง. |
| Grammar และ scheduler | GC-B01 ทั้งสองแขน, GC-B02 และแขน qualified role ของ GC-D01 ได้ `UNSUPPORTED/COMPLETE` หลังพบ slot ที่ licensed. `EXACT` ให้ศูนย์ readings และไม่มี `COMPOSITION` retry สำหรับ input กลุ่มนี้. ในซอร์ส top-level เรียก evaluator พร้อมสิทธิ์สร้าง assessment ส่วน `simple()` ที่ใช้กับ clause ภายในเรียกโดยไม่มีสิทธิ์นี้. GC-C01 เข้าถึง `COMPOSITION` ทั้งสองทิศ แต่ 4 attempts ให้ 0 readings. Public lexical unknown คือ `[14,18)` และ `[4,8)` ตามลำดับ. |
| Parent construction และ Relation | Legacy Public controls ของ GC-B01 มีสอง `STATE` และ `COORDINATION 0→1`. เมื่อป้อน direct clause readings ให้ `_sequence()` แยกชั้น คู่จุดและคู่ LINK ได้ structural Relation เดียวกัน โดยมี cue และ endpoints ของแต่ละ Candidate. จุดกับ OOV ลอยไม่สร้าง Candidate. GC-C01 ที่ assessment อยู่ก่อนจุดได้ `DISCOURSE_BOUNDARY/INDEPENDENT 0→1` โดย B1 รับ `STATE [0,9)`, cue `[8,9)` และ endpoint `PARTIAL_ARGUMENT [10,24)` ที่มี owned unresolved reference. ทางกลับได้ Candidate unknown `[0,15)` ทับจุด `[14,15)` และ B1 ปฏิเสธ. |
| Cache | GC-I01 ตรวจ cold/warm, scope และลำดับประเมิน. คู่ nested direct ขาด reading ทั้ง cold และ warm. Probe แยกใช้ legacy composition ที่รองรับเพื่อแยกเหตุ cache แล้วพบว่าเมื่อป้อน lexical edges ที่ค่าเท่ากันแต่ evidence เป็นคนละ object, warm cache คืน Frame evidence ของ path แรก. คีย์ `(part, scope, cue, reattach)` เทียบค่า `part` และไม่มี identity ของ lexical evidence. ผลนี้ชี้ข้อบกพร่องด้าน provenance ที่ seam ของ cache. |
| Arbitration, B1 และ Planner | Typed GC-C02, GC-G02, GC-H01–H03, GC-I02 และ GC-J02 ผ่านการตรวจ cue, endpoint, unknown overlap, selected owner, cache-independent search budget และ stale bindings ตามแขนที่กำหนด. GC-B01 ตรึง owner และสลับ candidate order ภายในทะเบียนเดียวกันแล้ว proof ยัง resolve ถึง Relation ของ Candidate เจ้าของ. Public downstream ของ GC-J01 และ GC-J03 ยังติด prerequisites ของ Grammar. |

[Scheduler](../experiments/thai_pilot/__init__.py#L525) · [Sequence และ Relation guard](../experiments/thai_pilot/grammar.py#L1104) · [Clause dispatch และ cache](../experiments/thai_pilot/grammar.py#L1211) · [Unresolved argument](../experiments/thai_pilot/grammar.py#L1019) · [B1 Relation admission](../experiments/thai_pilot/assessment_binding.py#L320)

ตัวอย่าง failure output จากการรันสุดท้าย

```text
GC-B01 public            ('UNSUPPORTED', 'COMPLETE') != ('SUPPORTED', 'COMPLETE')
GC-C01 reverse probe     ('INVALID_INDEPENDENT_BOUNDARY', ((0, 15),)) != ('ACCEPTED', ((0, 14),))
GC-I01 distinct evidence False is not true : warm cache returned Frame evidence from the other lexical path
GC-I03 grounded nested   ('UNSUPPORTED', 'COMPLETE') != ('SUPPORTED', 'COMPLETE')
```

## 2. ผลราย Test ID

รัน **27 IDs และ 27 methods**. สถานะราย ID คือ `PASS` 19, `FAIL` 6, `BLOCKED_DEPENDENCY` 2. มี **120 subtests** แบ่งเป็นผ่าน 104, behavioral failures 11 และ blocked 5. มี behavioral assertion ที่ระดับ method อีก 1 รายการใน GC-B02. `unittest` แสดง `failures=12`, `errors=0`, `skipped=5`, exit `1`.

| ID | ผล | Subtests ผ่าน / ล้มเหลว / blocked | ขอบตรวจ |
| --- | --- | --- | --- |
| GC-A01 | PASS | 4 / 0 / 0 | Standalone typed และ owned semantic slots |
| GC-A02 | PASS | 2 / 0 / 0 | Legacy noun quality และ bare role NEG |
| GC-B01 | FAIL | 5 / 2 / 0 | Public ขาดทั้งสองแขน. Legacy controls, isolated sequence, ownership permutation และ punctuation-only negative ผ่าน |
| GC-B02 | FAIL | — | Public หยุดก่อนสอง Frames แม้ LINK และ quality edges ครบ |
| GC-B03 | PASS | 2 / 0 / 0 | Complete motion คง `SHARE` และอยู่พ้นขอบ assessment composition |
| GC-C01 | FAIL | 2 / 3 / 0 | Standalone fragment และ assessment-first probe ผ่าน. Public สองทิศขาด Candidate. Reverse probe ถูก B1 ปฏิเสธที่ unknown ทับ cue |
| GC-C02 | PASS | 6 / 0 / 0 | Typed positive, missing Relation, unlicensed cue, invalid/foreign endpoint และ boundary overlap |
| GC-C03 | PASS | 13 / 0 / 0 | Public ทั้งหกแขน, sequence probe, `clause_link_allowed()` และ B1 endpoint reversal |
| GC-D01 | FAIL | 1 / 1 / 0 | Nested role modifier NEG ขาด Frame. Legacy role-predicate NEG ผ่าน |
| GC-D02 | PASS | — | Outer NEG ไม่ให้ modified role assertion |
| GC-E01 | PASS | 2 / 0 / 0 | Attribution fallback |
| GC-E02 | PASS | 3 / 0 / 0 | Legacy quotation และ protected person-quality inputs |
| GC-F01 | PASS | 3 / 0 / 0 | Hypothetical scope และ consequent modality |
| GC-F02 | PASS | 3 / 0 / 0 | Question marker และ nonassertive routes |
| GC-G01 | PASS | 4 / 0 / 0 | OOV ลอย, unmatched spans และ spacing |
| GC-G02 | PASS | 5 / 0 / 0 | Unknown ทับ subject/NEG/quality และ unresolved dependencies |
| GC-G03 | PASS | 6 / 0 / 0 | Exploratory informal controls ในขอบ lexicon ปัจจุบัน |
| GC-G04 | PASS | 2 / 0 / 0 | RAW/NFC offsets เลื่อนตาม whitespace โดยคงความหมาย |
| GC-H01 | PASS | 3 / 0 / 0 | Fixed Projection Owner และ Realizer calls เมื่อสลับ order |
| GC-H02 | PASS | 3 / 0 / 0 | Equivalent owners เก็บ proof แยก. Opposite polarity คง ambiguity |
| GC-H03 | PASS | 6 / 0 / 0 | Stale Analysis, Turn, Session, donor และ missing owner |
| GC-I01 | FAIL | 12 / 3 / 0 | Nested reading ขาดสองลำดับ. Distinct evidence objects ถูก cache ใช้ข้าม path หนึ่งแขน |
| GC-I02 | PASS | 4 / 0 / 0 | 1/2 path budget และ traversal สองลำดับ. S1-A02 ตรวจแยก |
| GC-I03 | FAIL | 10 / 2 / 0 | Resource A/B, standalone และ question controls ผ่าน. Grounded nested composition ขาดทั้ง A→B และ B→A |
| GC-J01 | BLOCKED_DEPENDENCY | 0 / 0 / 2 | GC-C01 และ GC-B02 ไม่มี Public composed proof ให้ Planner |
| GC-J02 | PASS | 3 / 0 / 0 | Typed accepted projection, missing boundary และ foreign cue |
| GC-J03 | BLOCKED_DEPENDENCY | 0 / 0 / 3 | Session รับ fallback ในทุก arm. ตรวจ receipt, short/flush และ memory เบื้องต้นบน fallback ได้ แต่ Public partial assessment ยังขาด |

ปัญหารอบตั้งต้นที่แก้ใน test harness ได้แก่ fixture ไม่ใส่ period evidence ใน Frame และ path ไม่ครบ, injected grammar lookup ไม่รองรับ recovery calls ที่ไม่ได้เสนอ reading, ใช้ชื่อ strategy ไม่ตรง branch ของ Planner เดิม และสับสนระหว่าง vocabulary inspection กับ resource entry ที่ Analyzer รายงานใน `lexemes`. ผลจากข้อผิดพลาดเหล่านี้ไม่ถูกนับเป็น behavioral RED. หก Public CAUSE/reason arms มี expected verdict และ Relation ตาม Matrix เดิม. Guard ที่ต้องการผลฝั่งซ้ายบวกและ endpoints แบบ `DIRECT/ASSERTED` มีขอบเฉพาะ Pilot นี้.

## 3. Resource-only Transfer

ใช้ fixture resource ผ่าน JSONL reader และ compiler ที่ใช้สร้าง project-authored foundation snapshots. รูป, sense ID `gc.suphap`, source, Runtime และ flags เหมือนกัน. เปลี่ยนเฉพาะ `status` กับ `concept` ตาม schema. เรียก Public `analyze()` ด้วย snapshot โดยไม่มี parse หรือ Candidate injection ในแขน A/B. ใช้ `graph_profile="A"`, `conversation_foundation=True`, `compositional=True`, budget และ flags อื่นตามค่าเดียวกัน. รันทั้งสองลำดับ.

| Input | A · LEXICAL_ONLY | B · GROUNDED |
| --- | --- | --- |
| `ฉันสุภาพ` | เห็นรูปและพิกัดใน lexical diagnostics. ไม่มี sense นี้ใน composable path และเป็น `UNSUPPORTED/COMPLETE` | Sense เข้าสู่ path. ได้ typed Q(SPEAKER,+), `SUPPORTED/COMPLETE` และ proof resolve ถึง entry ของ B |
| `เขาเป็นนักเรียนไม่สุภาพและผมดี` | พบรูป `[18,23)` ใน diagnostics. ไม่มี license และไม่มี Candidate | Edge `[18,23)` เข้า path และ NEG `[15,18)` ยังอยู่. EXACT 4 attempts, 0 readings. ผลยัง `UNSUPPORTED/COMPLETE` |
| `ฉันสุภาพไหม` | `ไหม/s.088 [8,11)` คงอยู่. `UNSUPPORTED/COMPLETE` | ถึงแม้ sense เข้า path แล้ว question guard ยังป้องกัน direct assertion. `UNSUPPORTED/COMPLETE` |

- SHA-256 ของ snapshot A คือ `665b934aea3157838546679c23e7c498c6ae39a61a53460c35eaf555f51755a4`.
- SHA-256 ของ snapshot B คือ `40b046c67303dcc8fc6c97f7ea1d730ae5db22e965d3fc7d30f255eb76ff8869`.

Probe แยกของ `build_knowledge(resource, base=...)` รับ lexical-only และปฏิเสธ grounded QUALITY ด้วย `unreviewed_supplement_grounding` ตาม policy เดิมของ supplement API. Project-authoring snapshot probe ใช้เส้นทาง compile ของ foundation และไม่เปลี่ยน policy ดังกล่าว. ผลยืนยันการส่งต่อจาก Resource ถึง standalone Grammar และ Planner เฉพาะรูปกับ snapshot ที่ตรวจ. Nested Resource-only Transfer ยัง RED ที่ Grammar. [Resource compiler และ supplement policy](../experiments/thai_pilot/knowledge.py#L395) · [Foundation compiler](../experiments/thai_pilot/knowledge_r17.py#L128) · [Lexical licensing](../experiments/thai_pilot/lexicon.py#L97)

## 4. Baseline Regression

รันบน macOS arm64 / CPython 3.14.8 ด้วย `python3 -B - <module names>`. ตัวโหลดใช้ `unittest.defaultTestLoader.loadTestsFromNames` และ `TextTestRunner` พร้อมนับ method กับ subtest แยกกัน. Process guard ระงับ subprocess, network, file writes และ private paths. สั่งรันชุดใหม่โดยตรงได้ด้วย `python3 -B -m unittest -v tests.test_thai_pilot_r36_s2_grammar_composition`.

| ชุดที่รัน | Methods ผ่าน / ล้มเหลว / skip | Subtests ผ่าน | Exit |
| --- | --- | ---: | ---: |
| `tests.test_thai_pilot_r36_s1` และ `tests.test_thai_pilot_r36_s1_phase1` | 38 / 1 / 3 จาก 42 | 209 | 1 |
| `tests.test_thai_pilot_r35`, `tests.test_thai_pilot_r8`, `tests.test_thai_pilot_r17`, `tests.test_conversation_publication.PublicationRecoveryTests` และ modules ในกลุ่ม `tests.test_thai_pilot_r36_s2_{phase1,evidence_repair,final_integrity,partial_multiframe,shared_partial_ownership}` | 77 / 0 / 0 จาก 77 | 262 | 0 |

Frozen S1-A02 ทำซ้ำ `BASELINE_RED_UNCHANGED` ด้วยข้อความ `search limit discarded already admitted local evidence`. S01–S03 ยัง skip ตาม decoder boundary. ใน invocation ตั้งต้นของ Publication module เต็ม มีสอง subtests ของ Terminal Feedback ที่ต้องสร้าง temporary directory และถูก guard ระงับก่อนเขียน. สองรายการนั้นอยู่นอกผล regression 77 methods และไม่นับเป็น Runtime failure. [หลักฐาน Frozen S1 รอบก่อน](thai-pilot-r36-s2-shared-partial-ownership.md#ผลรัน-regression-รอบนี้)

## 5. Change integrity และข้อจำกัด

เปรียบเทียบ SHA-256 ของ bytes, file modes และ symlink targets ก่อนและหลังใน 1,431 รายการนอกขอบที่เข้าถึงได้. Runtime ทั้ง Pilot และ Production, Knowledge Resources, README, DESIGN, Frozen contracts/tests/expected results และ dependency files ตรงเดิม. เพิ่มเฉพาะ test module กับรายงานฉบับนี้. ไม่ใช้คำสั่ง Git หรือเข้าถึง private paths ที่ห้าม.

| Artifact | SHA-256 |
| --- | --- |
| Test module | `301ff6eb3e3d8b212483e62358c8e0412ab5a0a831efc4b3062e5fb84e75148e` |
| Approved Grammar Composition Contract | `442bf2f5783b74064aa670b8cf67177caa539a72ec064fe47101ab69fe43a63d` |
| Approved Final Test Matrix | `80f0ce4b847eec3e1fadeb8613e95aecba885bfe2a8b8276d6defe022003e82c` |

ตรวจ README/DESIGN และแผนภาพกับเส้นทางจริงที่ทดสอบแล้ว. แผนภาพ architecture ยังคงแยก proposed composition จาก Runtime ที่ใช้งานอยู่. **NOT TESTED** คือ independent human evaluation ของ Surface Text, Full Suite, Remote CI, Linux/Windows, Phase 2, Held-out และ Merge. Public Planner/Publication/Memory acceptance สำหรับ composed PARTIAL มีสถานะ `BLOCKED_DEPENDENCY` ตาม GC-J01/GC-J03. หยุดรอ Owner และ ChatGPT ตรวจผล RED ก่อนการอนุมัติ Runtime แยกต่างหาก.
