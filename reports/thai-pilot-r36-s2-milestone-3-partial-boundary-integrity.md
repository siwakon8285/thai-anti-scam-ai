# TASK-022-R36-S2 — Milestone 3 Partial Boundary Integrity

**ผ่านเกณฑ์ local ในขอบ Milestone 3 · รอ Owner และ ChatGPT ตรวจรับ**

## Root Cause และเส้นทางก่อนแก้

`grammar._sequence()` เก็บ punctuation edge ไว้ท้าย lexical slice ฝั่งซ้าย เพื่อรักษา Act span และ clause-final semantics. `_unresolved_argument()` อ่านส่วนเนื้อหาผ่าน `_tail()` จึงเก็บเฉพาะหลักฐาน argument ใน `UnresolvedReference`. แต่ `_argument_fragment()` ใช้ `_span(tokens)` ของ slice เต็มเป็นทั้ง Act span และ `Candidate.unknown`. `_combine()` ส่ง unknown เดิมต่อพร้อม Relation ที่ถือ Evidence ของจุด. ฝั่งขวาเริ่มหลังจุดจึงไม่เกิด overlap แบบเดียวกัน. [Grammar](../experiments/thai_pilot/grammar.py) · [Contract](../docs/thai-pilot-r36-s2-grammar-composition-contract.md#partial-understanding-and-boundaries)

`Candidate.unknown` ใน Pilot เป็นคู่ขอบบน NFC. `TextView.span()` คืน RAW span และ mapping ตามต้นฉบับ ส่วน Relation และ Reference ถือ `Evidence` ของ lexical path. `independent_reading()` หา focus จาก Act และ Frame ฝั่งที่ unknown ไม่ทับ. เมื่อ registration เรียก B1 ก่อน Arbitration, `_clause_relations()` ตรวจว่า unknown อยู่ใน fragment และไม่ทับ cue. ในทิศ fragment-first ช่วง `[0,15)` จึงตกที่เงื่อนไข overlap กับจุด `[14,15)`. Planner ยังไม่ได้รับ Candidate นี้. [TextView](../experiments/thai_pilot/orthography.py) · [Independent reading](../experiments/thai_pilot/sufficiency.py) · [B1](../experiments/thai_pilot/assessment_binding.py) · [Planner](../experiments/thai_pilot/planner.py)

```mermaid
flowchart LR
    L["Lexical path · fragment และจุด"] --> S["Sequence · เก็บจุดท้าย slice ฝั่งซ้าย"]
    S --> F["Argument Fragment · Act และ unknown ใช้ span เดียว"]
    S --> C["Boundary Cue · จุดจาก lexical path"]
    F --> R["Independent Relation · ถือ unknown และ endpoints"]
    C --> R
    R --> B["B1 Admission · unknown ทับ cue จึงปฏิเสธ"]
```

## Transfer Evidence และ Oracle ก่อนแก้ Runtime

เลือกให้ parent ที่พิสูจน์ boundaries แล้วใช้ lexical slice ของเนื้อหาเป็นฐานสร้าง unknown ของ typed independent argument. ใช้เฉพาะกรณีที่ unknown ต้นทางเป็น span เต็มของ fragment ฝั่งซ้ายพอดีและระบุ edge ของจุดท้าย slice ได้. กลไกนี้รักษาคำและช่วงภายใน fragment, `PARTIAL_ARGUMENT` Act, Reference, lexical Evidence และ Relation endpoints. การปรับ span ใน B1 จะเปลี่ยนหลักฐานหลังออก owner แล้ว ส่วนการเปลี่ยน fragment constructor ทุก caller จะกระทบ legacy reverse control ที่เก็บ span เดิมตาม Contract. [Final Matrix](../docs/thai-pilot-r36-s2-grammar-composition-test-matrix.md) · [Milestone 1 cache](thai-pilot-r36-s2-milestone-1-cache-evidence-integrity.md) · [Milestone 2 baseline](thai-pilot-r36-s2-milestone-2-grammar-composition.md)

`_clauses()` ของ PyBot revision `7d63c7f` ให้ตัวแบ่งมีบทบาทตามหลักฐานของ clause ข้างเคียงใน token view. ใช้เป็นกรณีศึกษาเรื่องการตัดสิน boundary ที่ชั้นโครงสร้าง. UAX #15 ระบุการจัด canonical order และ NFC. Pilot ใช้ TextView เดิมในการย้อน offsets จึงรักษา RAW แม้รูปอักขระใน NFC เปลี่ยน. การใช้ lexical slice เดิมรักษา provenance และใช้ Standard Library โดยไม่มีการเพิ่มแหล่งข้อมูลหรือการเก็บข้อความ. [PyBot _clauses()](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L5359) · [Unicode UAX #15](https://www.unicode.org/reports/tr15/#Norm_Forms)

| กลไก | Oracle และ contrasts |
| --- | --- |
| Composed span | `GC-C01/GCX-B01` ต้องผ่านทั้งสองทิศและ spacing controls. `M3-G01` ประกอบ `DESTINATION/ORIGIN/THEME` กับ noun predicate NEG และ qualified role modifier NEG. สลับทิศ, เว้นวรรค และ canonical order. ตรวจ unknown ทั้งชิ้นใน RAW/NFC, `PARTIAL/COMPLETE`, owned Frame/Act/Relation และ headless reference |
| B1 ownership | `GC-C02/G02/H01/H03/J02`, `GCX-B02` คุม overlap, endpoint, foreign/missing relation, stale analysis, unselected owner และ candidate permutation. `M3-B01` ตรึง valid unknown แล้วเพิ่ม cue ที่อยู่ใน lexical path ของ owner เป็น Reference evidence. B1 ต้องปฏิเสธ เพราะตำแหน่งเดียวกันเป็นหลักฐาน separator |
| Resource transfer | `M3-R01` ใช้ QUALITY fixture เดิม `LEXICAL_ONLY/GROUNDED` กับ `ORIGIN` ทั้งสองทิศและสองลำดับ snapshot. Lexical-only ไม่มี selected assessment, grounded คง `PARTIAL/COMPLETE` พร้อม S1 proof และ Reference เดิม. `GC-I03/M2-R01` คง transfer controls ของ QUALITY, LINK และ Question |
| Invariants | Legacy reverse control, cache cold/warm และ identity, complete coordination, CAUSE/reason, report/quote, hypothetical, question และ publication lifecycle คงตาม suite เดิม. Unknown ที่ทับ content หรือ cue จริงใน Candidate ที่ส่งเข้า B1 ยังคงถูกปฏิเสธ |

## Implementation และเส้นทางหลังแก้

`_compose_independent_boundary()` รับ slice จริงและ cue จาก `_sequence()`. เมื่อ fragment อยู่ทางซ้าย, focus ทางขวามี typed assessment, และ unknown เท่ากับ Act span ของ slice ทั้งหมด จะคำนวณช่วง unknown จาก lexical content ที่อยู่ก่อน cue. ช่องว่างระหว่าง token เนื้อหายังคงอยู่ใน span. ช่องว่างที่คั่นระหว่างท้ายเนื้อหากับจุดอยู่นอก unknown. Act ยังคงพิกัดรวม tail และ `_combine()` ใช้ cue object เดิม. Fragment หลังจุดมีช่วงเนื้อหาอยู่แล้ว. Clause Cache ใช้ identity, scope และ policy เดิมก่อนเข้าสู่การประกอบ.

`_clause_relations()` ตรวจ B1 เพิ่มว่าชิ้นหลักฐานของ unresolved reference อยู่นอกช่วง cue แม้จะเป็น object จาก lexical path เจ้าของเอง. เงื่อนไขเดิมยังตรวจ lexical provenance, RAW/NFC, endpoint Acts, selected owner และ unknown ที่ทับ cue หรือ focus. การส่ง Reference ที่มี cue แทรกจึงตกแม้ unknown span ถูกต้อง. `_plan_independent_assessment()` ใช้ projection และ B1 ของเจ้าของเดิมเพื่อยืนยัน focus. เมื่อ projection ขาดหลักฐาน Planner งด assertion และคง Analysis Verdict. [Grammar composition](../experiments/thai_pilot/grammar.py#L1136) · [B1 boundary and references](../experiments/thai_pilot/assessment_binding.py#L352) · [Planner gate](../experiments/thai_pilot/planner.py#L382)

```mermaid
flowchart LR
    L["Lexical path · content edges และ punctuation"] --> S["Sequence · เลือกคู่ independent"]
    S --> U["Content span · unknown กับ unresolved reference"]
    S --> R["Independent Relation · เก็บ cue และตำแหน่ง Acts"]
    U --> O["Candidate registration · ผูก record กับเจ้าของ"]
    R --> O
    O --> B["B1 Admission · ตรวจช่วงแยกและหลักฐานรายเจ้าของ"]
    B -->|ผ่าน| A["Arbitration · รักษา PARTIAL กับ unknown"]
    A --> P["Planner · ตรวจ proof ซ้ำแล้วตอบ focus เดียว"]
```

## Test-first RED/GREEN และ Regression

ใช้ macOS arm64 และ CPython 3.14.8. รันผ่าน `python3 -B` กับ `unittest` และ `TextTestResult` ที่นับ methods และ subtests แยก. Guard ปิด subprocess, network, file writes และการเข้าถึง private paths. ชุดด้านล่างบางชุดเป็นส่วนย่อยของ broad regression.

| ชุด | ก่อนแก้ | หลังแก้ |
| --- | --- | --- |
| Final Matrix · 27 IDs | `PASS` 26, `FAIL` 1. Subtests 118 ผ่าน / 2 RED. Exit 1 | `PASS` 27/27, subtests 120/120. Exit 0 |
| Supplemental · 8 IDs | `PASS` 7, `FAIL` 1. Subtests 29 ผ่าน / 4 RED. Exit 1 | `PASS` 8/8, subtests 33/33. Exit 0 |
| M3 · Public transfer และ controlled B1 | `FAIL` 3. Subtests 31 ผ่าน / 27 RED. Exit 1 | `PASS` 3/3, subtests 58/58. Exit 0 |
| Milestone 2 LINK และ cache policy | `PASS` 2/2 และ 14/14. Exit 0 | `PASS` 2/2 และ 14/14. Exit 0 |
| Shared PARTIAL และ S2 evidence integrity | ใช้ผลฐานจาก broad suite | `PASS` 51/51 และ 177/177. Exit 0 |
| Frozen S1 + S1 Phase 1 + R35 + R27 | ใช้ผลฐานจาก broad suite | `PASS` 56/60 และ 261 subtests. `BASELINE_RED` 1, decoder skips 3. Exit 1 |
| Publication, Contextual, Session Foundation และ Session Name | ใช้ผลฐานจาก broad suite | `PASS` 59/59 และ 474/474. Exit 0 |
| Guarded Pilot และ Session regression | `PASS` 368/372 และ 1,554 subtests. `BASELINE_RED` 1, skip 3. Exit 1 | ผลราย method เดิม. Unexpected failures 0. Exit 1 |

หลังแก้ `FAIL` และ `BLOCKED_DEPENDENCY` เป็น 0 ในทุกชุดที่รัน. Errors 0 ทั้งก่อนและหลัง. S1-A02 คง `BASELINE_RED_UNCHANGED` ด้วย `search limit discarded already admitted local evidence`. S01–S03 คง skip ที่ typed decoder. RED ของ Milestone 3 ประกอบด้วย Public fragment-first 24 แขน, grounded Resource fragment-first 2 แขน และ B1 รับ cue ที่ถูกใส่เป็น reference evidence 1 แขน. ทั้ง 6 แขนที่เลื่อนมาจาก Milestone 2 ผ่าน oracle เดิม.

`GC-C02/G02` และ `GCX-B02` ยืนยันว่าการปฏิเสธยังทำงานเมื่อ unknown ทับ cue หรือ assessment endpoint. `GC-H01/H03/J02` และ Shared PARTIAL ยืนยัน owner หลังสลับลำดับ, ปฏิเสธ stale/foreign/unselected owner และห้ามใช้ missing Relation, foreign Relation หรือ endpoint Acts ของ Candidate อื่น. `GC-J01/J03` ผ่าน Planner, publication/short write/flush และ Memory controls. `GC-C03` ผ่าน CAUSE/REASON_FRAGMENT ทั้งหก Public arms.

คำสั่งตรงสำหรับสามชุดหลักคือ `python3 -B -m unittest -q` ตามด้วย `tests.test_thai_pilot_r36_s2_grammar_composition`, `tests.test_thai_pilot_r36_s2_cache_nested` หรือ `tests.test_thai_pilot_r36_s2_milestone3`. Broad regression ใช้ `loadTestsFromNames` กับ `tests.test_thai_pilot*` โดยรัน Matrix, Supplemental และ M2/M3 แยก. เพิ่ม `tests.test_conversation_publication.PublicationRecoveryTests`, `tests.test_contextual_conversation`, `tests.test_session_foundation` และ `tests.test_session_name`. เว้น `test_cli_default_and_toggles`, `test_cli_import_and_local_supplement` และ `test_context_preview_cancel_reset_and_reply_flush_failure` ซึ่งเรียก subprocess หรือสร้าง temporary directory. [Milestone 3 tests](../tests/test_thai_pilot_r36_s2_milestone3.py) · [Final Matrix tests](../tests/test_thai_pilot_r36_s2_grammar_composition.py) · [Supplemental tests](../tests/test_thai_pilot_r36_s2_cache_nested.py)

## Public API และ RAW/NFC Evidence

```python
from experiments.thai_pilot import analyze

for text in ("ผมไปร้านกาแฟมา. เขาไม่ดี", "เขาไม่ดี. ผมไปร้านกาแฟมา"):
    result = analyze(text)
    boundary, = result.relations
    unknown, = result.unknown
    fragment = result.view.span(*unknown)
    print(result.status, result.sufficiency.search, result.plan.strategy)
    print(boundary.kind, boundary.source, boundary.target,
          boundary.evidence.nfc_span, boundary.evidence.raw_span, fragment.nfc_span, fragment.raw_span)
```

```text
PARTIAL COMPLETE ACKNOWLEDGE_SCOPED
DISCOURSE_BOUNDARY 0 1 (14, 15) (14, 15) (0, 14) (0, 14)
PARTIAL COMPLETE ACKNOWLEDGE_SCOPED
DISCOURSE_BOUNDARY 0 1 (8, 9) (8, 9) (10, 24) (10, 24)
```

ในทิศ fragment-first, Act `PARTIAL_ARGUMENT [0,15)` ยังรวมจุด ขณะที่ unknown `[0,14)` เก็บข้อความ «ผมไปร้านกาแฟมา» ครบ. B1 `ACCEPTED` โดย `STATE [16,24)` เป็น focus และ `DESTINATION` ยังคง `UNRESOLVED`. ทิศกลับใช้ `STATE [0,9)` กับ `PARTIAL_ARGUMENT [10,24)`. ทั้งสองทิศมี endpoint `0→1` ตามลำดับข้อความและ `Plan.basis` resolve กลับไปที่ Candidate ที่เลือก. Legacy control `ผมไปร้านกาแฟมา. เขาเป็นครู` คง `PARTIAL/COMPLETE` และ unknown `[0,15)` ตามสัญญาเดิม.

## Resource-only Transfer และ Exploratory Generalization

- **Resource-only · 8/8 subtests** ใช้ form และ sense ของ `สุภาพ` เดิม เปลี่ยนเพียง status และ concept ตาม schema ผ่าน compiler ใน RAM. `LEXICAL_ONLY` เห็น form ใน diagnostics แต่ไม่มี assertion. `GROUNDED` ประกอบกับ fragment `ORIGIN` ได้ทั้งสองทิศ โดย `PARTIAL/COMPLETE` และ resolved Quality evidence ชี้ไปที่ Entry ของ snapshot นั้น. SHA-256 คือ `665b934aea3157838546679c23e7c498c6ae39a61a53460c35eaf555f51755a4` และ `40b046c67303dcc8fc6c97f7ea1d730ae5db22e965d3fc7d30f255eb76ff8869` ตามลำดับ.
- **Public composition · 48/48 subtests** ตรวจกับ `DESTINATION`, `ORIGIN`, `THEME`, noun predicate NEG และ qualified role modifier NEG โดยสลับทิศ เพิ่ม spacing และเปรียบเทียบลำดับ combining marks สองแบบ. เช่น `ผมมาจากปุ้มแล้ว  .   คุณเป็นนักศึกษาไม่ดี` ให้ unknown NFC/RAW `[0,15)` แบบ `COVERING` โดย RAW ยังเป็น «ปุ้ม» ส่วน cue NFC/RAW `[17,18)` แบบ `EXACT`. ตรวจ Frame semantics, preserved unknown content, reference identity และ owned endpoints ทุกแขน.
- **Public traversal probe · 3/3** สลับลำดับ paths จาก lattice จริงในตัวอย่างสาม role. Verdict, unknown, Frame meanings, Relation shape และ Plan basis เท่ากัน พร้อมตรวจว่าหลักฐาน resolve ถึง Candidate ของ Analysis ปัจจุบัน. **Controlled cold/warm probe · 3/3** ใช้ lexical edge instances ชุดเดิมต่อ case. Cold และ warm ให้ Candidate values เท่ากัน, warm hits 2 ต่อ case และ Frame, cue และ Reference evidence เดิม. Legacy reverse 1/1. Probe exit 0.
- **Controlled B1 · 2/2 subtests** ยอมรับ Candidate ที่มี span ถูกต้อง แล้วปฏิเสธ Candidate ที่นำ cue จริงไปเป็น Reference evidence ด้วย `INVALID_INDEPENDENT_BOUNDARY`. ผลนี้ตรวจ guard ที่ถูกแยกออกจาก Public traversal.

## Change Integrity และ Closing Gate

SHA-256 manifest ของ 322 รายการนอกขอบตรงกันก่อนและหลังที่ `f90d7ee4d837c1b4c490a2feec730be774565da56cddfb31d4addb529568df45`. Manifest รวม path, file mode, file digest หรือ symlink target. ขอบตรวจครอบคลุม Production, Knowledge Resources, Frozen Contracts, Expected Results, Tests และ dependency pins. การแก้ Runtime อยู่ในไฟล์ Pilot เดิมสองไฟล์.

| ไฟล์ | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `experiments/thai_pilot/grammar.py` | `f419c38c5ef5200a352edef0b58e8230f59a980579d78ea9be7d4945135b731b` | `045a01388a59cdc8b3ac8f046633216b02a093138460f924c7408433dd6cb83f` |
| `experiments/thai_pilot/assessment_binding.py` | `9ccaf8463ff75a64e794d087f094e33c1bb96e02ee9e301b12f1b55933599237` | `74819065af12f5a211c55f598f8972cc6ab038013ad057a3ca119dc57fedd192` |
| `tests/test_thai_pilot_r36_s2_milestone3.py` | ไฟล์ใหม่ | `a6d3562e7b3ad8c87c1467369d3f335ce8cb7c85fc004d7065e8b9815b62aaf9` |
| `README.md` | `d9790fa2d135e5272bd8cd9b9e0d90e78309d88f2763f28b25e43cdc6e7623e4` | `fe6bae2bf3869763231e8dfe6662a8c5b0d0f2adbc8e01875425ae0e106baa87` |
| `DESIGN.md` | `a848313af3182fd094f7c9f23eb888a5fb4b75aa07493959c17582e51a56d0d8` | `1151e5757c381ab3b07041c6d8ccbc675962a03841fd191787249e16c72ce68b` |
| รายงานนี้ | ไฟล์ใหม่ | คำนวณที่จุดส่งมอบ |

Pilot CLI ที่เปิด `/debug` ผ่านทั้ง standalone และ `--multi-turn`. กรณี fragment-first แสดง `PARTIAL`, B1 `ACCEPTED`, unknown เดิมทั้ง fragment และ cache hits 8 ต่อ route. Opt-in แสดง `PUBLISHED` และ `NO_CHANGE` ของ Memory. `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` ผ่าน 4/4, Exit 0. `pip check` และ `pip install --dry-run --no-index -r requirements-chat.txt` บน venv เดิมผ่าน Exit 0.

Documentation Consistency ตรวจคำสั่ง Python, `venv --help`, Bash syntax และรัน Python examples ของ README กับรายงาน. ตรวจ 457 link occurrences ใน README, DESIGN, Contract และรายงาน โดยตรวจ local targets และ anchors. Architecture Diagram Review ตรวจ syntax subset ที่ใช้กับ Mermaid flowcharts 7/7 แบบ static และเทียบทิศทางลูกศรกับ Grammar, registration, B1 และ Planner. Trailing whitespace 0 และ exit 0.

## ข้อจำกัดและ NOT TESTED

การแยก span ใหม่จำกัดที่ typed independent `PARTIAL_ARGUMENT` ตาม Contract. จุดเพียงอย่างเดียวไม่ license focus และ legacy unknown ยังใช้ขอบของเส้นทางเดิม. ผล generalization ครอบคลุมชุดรูปและ roles ที่ประกาศไว้. **NOT TESTED** Owner Full Suite ที่รวม Development Runner ซึ่งเรียก Git, staged/committed Source Integrity gates, Merge, Remote CI, Linux/Windows, clean install, GitHub Mermaid rendering, latency, held-out และ human evaluation.

TASK-022 ยัง unchecked. ส่ง Milestone 3 ให้ Owner และ ChatGPT ตรวจรับอิสระ.
