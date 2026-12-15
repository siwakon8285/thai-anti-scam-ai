# TASK-022H-R1 · Authoritative Search Budget Replay

**SEARCH_BUDGET_AUTHORITATIVE_REPLAY_READY_FOR_INDEPENDENT_REVIEW**

Replay ยืนยันว่า required cutoff ทำให้หลักฐานที่พบแล้วหายไปจากผลวิเคราะห์. ทั้ง lexical และ grammar replay ตรวจพบ **8 Lexemes / 1 registered Candidate / 1 validated reading** ก่อนหยุด แต่ผลคืน **0 / 0 / 0**. Planner รับ selection ว่างและให้ `ABSTAIN` ตาม oracle. ผลนี้เป็น Test-first RED บน Experimental Pilot เดิม. TASK-022 ยังเปิดอยู่.

## Transfer Evidence และ Expected Results ก่อนรัน

Frozen S1-A02 ใช้ fixture ที่ส่ง edges จาก TextView คนละ object และมี alias ที่ lattice ของ invocation ปัจจุบันไม่ได้ออก. รักษา oracle และกติกา issuer เดิม. Replay ใหม่ใช้ Public `analyze()` กับ Compiler, TextView, lattice, Grammar และ Candidate Registration จริง. ตัวทดสอบเฝ้าดู exact objects แล้วจำลอง `CapacityLimit` ที่รอยต่อ traversal หลังผ่านการตรวจตามปกติ. [Frozen S1-A02](../tests/test_thai_pilot_r36_s1.py#L746) · [S1 Contract](../docs/thai-pilot-r36-s1-grammar-contract.md#final-test-matrix)

ข้อสัญญาที่ใช้คือการค้นครบต่างจากการพบทางอ่านหนึ่งทาง. เมื่อ required search ยังตรวจไม่ครบให้ `ABSTAIN/INCOMPLETE` พร้อมเก็บ lexical evidence และ local readings ที่ตรวจได้. จุดที่ต้องทวนคือ `_analyze()` สาขา `except CapacityLimit` ซึ่งส่งไปยัง `_result()` โดยไม่ได้ส่ง state ที่สะสมไว้. `SearchStage.readings` นับทางอ่านที่เข้า semantic grouping. `Analysis.lexemes` กับ `Analysis.candidates` และ registry ใช้ตรวจ lexical inventory และ registered owner แยกกัน. [S2 Contract](../docs/thai-pilot-r36-s2-contract.md#partial-understanding-และ-semantic-sufficiency) · [ผลตรวจ TASK-022G](NEUTRAL_SOURCE_COVERAGE_REPAIR.md#unexpected-failures-ระหว่างพัฒนา)

| Replay | Expected Results |
| --- | --- |
| Native search ปกติ | Negative ROLE เป็น `SUPPORTED/COMPLETE`. Licensed independent focus คง `PARTIAL/COMPLETE` พร้อม unresolved evidence และ exact Frame ที่ส่งให้ Realizer. |
| หยุดหลัง lexical path ที่ผ่าน registration | เก็บทุก Lexeme ที่ lattice ออก, Candidate ที่ผ่านและ exact owner เดิม. Stage limit มี 1 attempt และ 1 validated reading. |
| หยุดหลัง reading แรกจาก path ที่มีสอง meanings | เก็บ Lexemes, Candidate ที่ตรวจแล้วและ owner เดิม. Registry ใช้ดู diagnostics ได้และไม่ให้สิทธิ์เลือก Frame. เมื่อค้นครบทั้งคู่ให้ `AMBIGUOUS/COMPLETE` และ `CLARIFY_PERMISSION`. |
| หยุดก่อนตรวจ Candidate | เก็บ Lexemes ที่พบ. Registered Candidates และ validated readings เป็นศูนย์. ไม่มี selected Frame. |
| Foreign owner, foreign path และ foreign Frame evidence | ถูกปฏิเสธโดย guard เดิม. Valid owner จาก invocation ปัจจุบันยังผ่านและใช้ Frame ของตน. |
| ทุก required cutoff | `CAPACITY_LIMIT`, `ABSTAIN/INCOMPLETE`, selected indices และ public Frames ว่าง, Planner `ABSTAIN`, publication grant ว่างและ Realizer 0. |

## Candidate Ownership Trace และ CapacityLimit Data Flow

`SearchBudgetEvidenceTests.replay()` สังเกต `build_lattice`, `_registered_reading` และ `_remember_reading` โดยเรียกฟังก์ชันจริง. ยืนยัน identity ของ TextView และ snapshot กับ invocation ของ CandidateOwner. ตรวจทุก path edge ว่าเป็น object ในผล lattice, issuer รับรองจริง และ RAW/NFC Evidence ตรงตำแหน่ง. ตรวจ `Frame.evidence` ด้วย identity กับ Evidence ใน owned path. การเปรียบเทียบผลก่อนและหลัง cutoff ใช้ exact owner, Candidate และ Frame objects. [Non-Frozen replay](../tests/test_thai_pilot_search_budget_evidence.py)

- **Lexical cutoff** ใช้ «ผมไม่เป็นครู». Native path `PERSON NEG COPULA ROLE_NOUN` ให้ ROLE «ครู» แบบ NEGATIVE ตรงสาระของ S1-A02. ให้ path แรกผ่านจนถึง semantic grouping แล้วหยุดก่อนส่ง path ที่มี `SKILL` เข้า Grammar. Path ที่อยู่ข้างหน้ายังไม่มี Candidate ที่ตรวจแล้ว.
- **Grammar cutoff** ใช้ «อ่านข่าวได้ไหม». เมื่อค้นครบ Grammar คืน `SKILL/READ` และ `PERMISSION/READ` จาก live path และได้ `AMBIGUOUS/COMPLETE`. Replay หยุดหลัง reading แรกเข้า semantic grouping ขณะที่อีก reading ที่ Grammar สร้างยังไม่ได้ส่งเข้า registration. จึงเห็นความต่างระหว่างการพบทางอ่านหนึ่งทางกับการพิสูจน์ว่าทางอื่นใช้ไม่ได้.
- **ก่อน registration** ให้ Grammar สร้าง proposal จริงแล้วหยุดก่อนส่งเข้า registration. พบ lexical evidence 8 รายการ แต่ registered Candidate และ validated reading เป็นศูนย์.
- **Foreign controls** ใช้ donor จาก public invocation แยกที่อ่านข้อความเดียวกัน. ส่งคู่ donor Candidate และ donor path ไปยัง registration ของ invocation ปัจจุบันได้ `FOREIGN_LEXICAL_PATH`. เมื่อส่ง donor Candidate คู่กับ path ปัจจุบันที่พิกัดและค่าตรงกันได้ `FOREIGN_LEXICAL_EVIDENCE`. ส่ง donor owner ตรงถึง B1 ได้ `STALE_INVOCATION` และ Planner งดสรุป. Positive peer ผ่านและ Realizer ได้ exact Frame ของ current owner.

**Implemented and integrated · เส้นทาง Runtime ที่ตรวจในรอบ RED**

```mermaid
flowchart LR
    Input["Public analyze · เริ่ม Analysis จากข้อความ"] --> Lattice["Lexical Lattice · ออก edges บน TextView เดียวกัน"]
    Lattice --> Traversal["Traversal · ส่ง path ที่ออกจริงเข้า Grammar"]
    Traversal --> Grammar["Grammar · ประกอบ Candidate proposals"]
    Grammar --> Registration["Registration · ตรวจ Source และสร้าง owner"]
    Registration --> Grouping["Semantic grouping · เก็บ reading ที่ตรวจแล้ว"]
    Grouping -->|ค้นครบ| Selection["Selection · เลือกตามผล Arbitration"]
    Traversal -->|required cutoff| Catch["CapacityLimit · handler สร้างผลทอนข้อมูล"]
    Grammar -->|required cutoff| Catch
    Catch --> Result["Analysis result · มี stage limit และหลักฐานว่าง"]
    Result --> Plan["Planner · รับ selection ว่างและ ABSTAIN"]
```

จุดสูญหายคือ `_analyze()` ใน `except CapacityLimit`. ตัว handler เรียก `finish(source, "ABSTAIN", issues=("CAPACITY_LIMIT",))` โดยใช้ค่าเริ่มต้นว่างของ `lexemes`, `candidates` และ `sources` ใน `_result()` แล้วสร้าง `SearchStage(..., readings=0, limit=True)`. Planner ได้ผลที่หลักฐานหายไปแล้วและใช้ verdict งดสรุปตามสัญญา. Profiler แยกผ่าน `python3 -B -` ตรวจทุก function call ใน `experiments.thai_pilot.realization` พบ 0 calls ทั้งสาม cutoff arms และ exit 0. [CapacityLimit handler](../experiments/thai_pilot/__init__.py#L627) · [Analysis result](../experiments/thai_pilot/__init__.py#L128) · [Planner](../experiments/thai_pilot/planner.py#L455)

## Evidence Preservation Matrix และ Test-first RED

Counts เรียงเป็น **discovered Lexemes / registered Candidates / validated readings**. ค่าที่สามนับการเพิ่ม semantic key ที่สำเร็จใน `_remember_reading`. แต่ละ count จึงมีความหมายของตนเอง.

| Scenario | Counts เมื่อหยุด | Counts ที่คืน | Registry และ Publication | ผล |
| --- | ---: | ---: | --- | --- |
| Next lexical path หลัง valid ROLE | 8 / 1 / 1 | 0 / 0 / 0 | registry หาย, selected 0, Realizer 0 | 4 RED ได้แก่ Lexemes, Candidate, exact owner/Frame และ readings |
| Next grammar reading หลัง valid SKILL | 8 / 1 / 1 | 0 / 0 / 0 | registry หาย, PERMISSION ยังไม่ได้ validate, selected 0, Realizer 0 | 4 RED ได้แก่ Lexemes, Candidate, exact owner/Frame และ readings |
| ก่อน registration | 8 / 0 / 0 | 0 / 0 / 0 | ไม่มี registered Candidate ตามเงื่อนไข, selected 0, Realizer 0 | 1 RED ที่ Lexemes |
| Search ปกติ ROLE / Independent focus | ค้นครบทั้งสอง arms | Candidate และ owner เดิม resolve ได้ | ROLE `SUPPORTED/COMPLETE`, independent focus `PARTIAL/COMPLETE` และส่ง exact Frame ให้ Realizer 1 ครั้ง | PASS |
| Foreign path, foreign Evidence และ donor owner | ทดสอบระหว่าง search ที่ค้นครบ | `FOREIGN_LEXICAL_PATH`, `FOREIGN_LEXICAL_EVIDENCE`, `STALE_INVOCATION` | Current owner ใช้ได้, donor proposal `ABSTAIN` และ Realizer 0 | PASS |

ในทั้งสาม cutoff arms `EXACT/LEXICAL_PATHS` มี `attempts=1` และ `limit=True`. ข้อทดสอบ `CAPACITY_LIMIT`, `ABSTAIN/INCOMPLETE`, selected indices ว่าง, public Frames ว่าง และ Plan `ABSTAIN` ผ่านก่อนเข้า RED subtests. Registry oracle สำหรับ cutoff กำหนดให้ดู exact owner ได้และ selection ของ Candidate ที่คงไว้เพื่อ diagnostics ยังว่าง.

Guarded `python3 -B - h` รอบแรกได้ 5 methods, 2 PASS / 3 FAIL และ 7 RED subtests, exit 1. เพิ่มการตรวจ Lexemes และ registry สำหรับ grammar cutoff ให้ครอบคลุม oracle เดียวกับ lexical cutoff. รอบสุดท้ายได้ 5 methods, 2 PASS / 3 FAIL, 2 PASS / 9 RED subtests, 0 errors/skips, exit 1. รันซ้ำด้วย `python3 -B -m unittest -q tests.test_thai_pilot_search_budget_evidence` ได้ `Ran 5 tests` และ `FAILED (failures=9)`, exit 1. RED ทั้ง 9 เป็น assertion ของการสูญหายตามตาราง. Runtime และ Frozen Expected Results ใช้ bytes เดิมตลอดการรัน.

## Regression Mapping

CPython 3.14.8, Unicode 16.0.0, Darwin arm64. รันแยก process ด้วย `PYTHONHASHSEED=0 python3 -B - <suite>` ผ่าน named `unittest` loaders. Audit hook กัน restricted paths, file writes, subprocess และ network connection. Frozen selection และ Broad ใช้รายการ method เดียวกับ TASK-022G. Broad แยก Normative, Replay ใหม่ และ TASK-022G เพื่อให้ denominator เทียบเดิม. [รายการ Frozen และ Broad selection](NEUTRAL_SOURCE_COVERAGE_REPAIR.md#green-และ-broad-regression)

| Suite | Methods PASS / FAIL / ERROR / SKIP | Subtests PASS / FAIL / ERROR | Failure / Error / Skip records | Exit |
| --- | ---: | ---: | ---: | ---: |
| TASK-022H-R1 · `tests.test_thai_pilot_search_budget_evidence` | 2 / 3 / 0 / 0 | 2 / 9 / 0 | 9 / 0 / 0 | 1 |
| TASK-022G · `tests.test_thai_pilot_neutral_source_coverage` | 8 / 0 / 0 / 0 | 21 / 0 / 0 | 0 / 0 / 0 | 0 |
| Frozen S1-A02 · `ArbitrationAndPublication.test_a02_*` | 2 / 0 / 1 / 0 | 2 / 0 / 0 | 0 / 1 / 0 | 1 |
| Frozen S1 · `test_thai_pilot_r36_s1` และ `test_thai_pilot_r36_s1_phase1` | 36 / 2 / 1 / 3 | 202 / 7 / 0 | 7 / 1 / 3 | 1 |
| Frozen S2 · 9 modules | 47 / 33 / 11 / 0 | 295 / 58 / 30 | 67 / 34 / 0 | 1 |
| Normative Exact Wire | 18 / 0 / 0 / 0 | 97 / 0 / 0 และ 9 BLOCKED_DEPENDENCY | 0 / 0 / 0 general | 0 |
| Broad Regression without Git | 383 / 46 / 28 / 3 | 1,771 / 94 / 60 | 104 / 65 / 3 | 1 |

แยกสถานะด้วย exact method ID, subtest ID และ outcome. Suites ที่ทับกันรายงานผลตาม denominator ของตนเอง.

| Classification | หลักฐาน |
| --- | --- |
| Behavioral RED | 9 subtests ใน Non-Frozen replay ตามตาราง. มี Candidate ที่พิสูจน์ authority จริงก่อน cutoff ในสอง arms. |
| Fixture Error · Frozen S1-A02 | `test_a02_retains_unconfirmed_local_evidence_after_required_path_limit` หยุดที่ `local, = ...` ด้วย `ValueError: not enough values to unpack (expected 1, got 0)` หลัง issuer ปฏิเสธ path ของ fixture. อีกสอง A02 methods ผ่าน. [Frozen assertion](../tests/test_thai_pilot_r36_s1.py#L751) |
| Existing Baseline RED | Broad มี 104 failure records เดิม. Frozen S1 มี 7 failure records ใน A01 (4) และ P02 (3) เดิม. Frozen S2 มี 101 non-PASS records เดิม. [Baseline Mapping](POST_REPAIR_FAILURE_MAPPING.md) · [แปด Frozen records ที่แก้แล้วใน TASK-022G](NEUTRAL_SOURCE_COVERAGE_REPAIR.md#frozen-s2-compatibility) |
| Existing fixture และ test errors | Broad มี 65 error records เดิม ได้แก่ 29 `FixtureError`, 1 A02 `ValueError`, 8 `AttributeError` และ 27 `KeyError`. สองกลุ่มหลังเป็น exceptions ใน historical test routes ตามแผนที่เดิม. ชุด Replay ใหม่ไม่มี Test Error. |
| Existing SKIP / BLOCKED_DEPENDENCY | Frozen S1 decoder S01–S03 คง skip สามรายการใน Broad. Normative คง 7 diagnostic codec และ 2 historical artifact dependencies. |
| Unexpected Regression | 0 รายการ. Broad ทั้ง 172 non-PASS records และ Frozen ทั้งสองชุดตรงกับผล read-only ก่อนเพิ่ม Replay. |

SHA-256 ของ sorted method IDs (คั่นด้วย LF) คือ Frozen S1 `7fe2001b5b190f6a879f715de0888c3988d25debe7ca0b5466e07fc6ac8ca1e8`, Frozen S2 `f8db17bbc3243029706f7f1225ecbb11c8a927863b3f27344f52f09cd58f60dc` และ Broad `b6cb056a203e47243290cdf7358894c637e67ee79565a846cebacaca2cdc1dcf`.

## SHA-256 และ Change Integrity

ตรวจด้วย `python3 -B -` ใช้ `lstat` และ SHA-256 ของไฟล์ใน `thai_ai/`, `experiments/`, `tests/`, `scripts/`, `datasets/`, `docs/`, `reports/`, `.github/` และไฟล์โครงการที่ root. Inventory ข้าม caches และพื้นที่ส่วนตัว. ผล **373 → 375 paths**. รายการเดิมตรงทุก field 372 paths, เปลี่ยน DEVELOPMENT index/history ใน DESIGN.md 1 ไฟล์, เพิ่ม replay กับรายงาน 2 ไฟล์, ลบ 0, เปลี่ยน mode 0, symlinks 0. ไฟล์ที่ตรวจเป็น regular files mode `0644`.

| ไฟล์ที่เปลี่ยนหรือเพิ่ม | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `DESIGN.md` | `013171b524f717a97aa7c8d53644a2723399e026b6c3c660a4c3b878698ec0d9` | `57cffa9f2471e2ace80e2262311ab43cda025eff74a1c731c4fccb39aca12307` |
| `tests/test_thai_pilot_search_budget_evidence.py` | เพิ่ม | `3c81d488dc04c7fe1d2d35b33d5172c495c177f70a46c989f0fa67577e1d2688` |
| รายงานฉบับนี้ | เพิ่ม | แยกจาก aggregate SHA-256 ของ inventory เพื่อเลี่ยง self-reference |

ใช้ compact sorted UTF-8 JSON รูป `{path:[mode,kind,sha256_or_target]}` สำหรับ SHA-256 ของกลุ่ม. Digest รวม 374 paths โดยแยกรายงานคือ `a69fe3ccb3130890b50dd0fa11d3b87bc558791fbbae3d35e9e7d9afd006c91a`. ลบเฉพาะลิงก์ Progress และ H-158 ออกจาก DESIGN ในหน่วยความจำแล้วได้ SHA-256 ก่อนงานตรงเดิม.

| Protected group | Paths | SHA-256 manifest ก่อนและหลังตรงกัน |
| --- | ---: | --- |
| Experimental Pilot Python | 38 | `2efc090e0646b797269b87a994440bf233bf35281de26fbe8f5994827643ae0f` |
| Production Runtime | 24 | `f44c106afb00f41d433a4f22b522fdfb320842ec29ebeb026bd3c8b38b448463` |
| Knowledge Resources | 28 | `70bcacedbc2e4c80a330576858496f3d5528076b262a9cd265e808feee8c01dd` |
| Frozen S1 | 4 | `df9fd34efa3691a987ca476e3ff4fff6d29098d064fafdba42347bede65ecc49` |
| Frozen S2 | 13 | `a109926f02ecc571813ebe38fddcff0b098192bda97e5371820f96074c3219bc` |
| Existing test modules และ oracles | 94 | `08282b52d26a6f33b44d3c1180f756f8a14d6d485573ede2d33dfb2256a90907` |
| Datasets และ dependency pins | 7 | `d56603bb5dda012d3669f9f5726bcae6f09d64ca2fb6651d547c1f474cb9a795` |

## Closing Gate และขอบที่รอตรวจ

- Documentation Consistency และ Architecture Diagram Review แบบ static ผ่าน 7 เอกสาร, 512 local links/anchors, 5 Mermaid flowcharts / 84 edges, README shell blocks 3 ด้วย `bash -n`, compile Python examples 3 และ replay module 1. Exit 0 และ documentation issues 0. ตรวจเส้นทางกับ source โดยเฉพาะ cutoff handler, selection และ Planner. Mermaid rendering ยัง `NOT_TESTED`.
- รัน README Python examples ทั้งสามผ่าน `./.venv/bin/python -B -` (exit 0). ตัวอย่าง Pilot ได้ `SUPPORTED COORDINATION ABSTAIN`. `./.venv/bin/python -B --version` ให้ 3.14.8 และ `./.venv/bin/python -B -m pip --no-cache-dir check` ให้ `No broken requirements found.`. Candidate replay สอดคล้องกับ Python API ปัจจุบัน. Pilot CLI standalone และ opt-in multi-turn เริ่มและออกผ่าน `/exit` (exit 0 ทั้งคู่). Fresh install, Production interactive PTY, Linux และ Windows ยัง `NOT_TESTED`.
- Replay รอบนี้พิสูจน์เฉพาะ required cutoff ใน lexical traversal และการส่ง grammar readings. การรักษา state ของ Attachment, Orthography และ Graph เมื่อถึงงบยังต้องตรวจในขอบ implementation. Frozen fixture ingress และช่องว่างเดิมยังอยู่ใน Foundation Gap Register. [Gap Register](NEUTRAL_SOURCE_COVERAGE_REPAIR.md#remaining-foundation-gap-register)
- ขั้นถัดไปคือ independent review ของ replay และ RED. Runtime Implementation, Owner Full Suite, Remote CI และ Merge รอขั้นตรวจรับของตน. TASK-022 ยัง unchecked.
