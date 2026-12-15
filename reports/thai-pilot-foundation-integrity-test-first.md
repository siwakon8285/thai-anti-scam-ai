# TASK-022 — Comprehensive Foundation Integrity Test-first Audit

## 1. Executive Summary

**`COMPREHENSIVE_FOUNDATION_INTEGRITY_TEST_FIRST_RED_READY_FOR_OWNER_REVIEW`**

ยืนยันข้อบกพร่องสามประเภทจาก Cross-Milestone Audit และพบเพิ่มสองประเภทที่ constituent ownership กับ coordination endpoint. ชุดใหม่รัน 8 methods และ 51 subtests. Behavioral RED 26, controls ผ่าน 25, fixture errors 0. Regression เดิมมีผล baseline เดิมและไม่พบ unexpected failure ในขอบที่รัน.

Branch ที่อ้างใน Development History คือ `feat/v0.1-contextual-conversation`. ขอบรอบนี้คือ `TEST_FIRST_RED_ONLY`. ใช้ Experimental Pilot ปัจจุบันหลัง Milestone 3 และผลฉีด Candidate จาก Cross-Milestone Foundation Audit ในบทสนทนาเป็นจุดเริ่มต้น. ผลในรายงานนี้ใช้ source และการรันรอบนี้. `PROJECT_CONTEXT.md` ไม่พบใน Workspace ที่อนุญาต.

## 2. Current Architecture และ Data Flow

```mermaid
flowchart LR
    T["TextView · RAW/NFC และ source coordinates"] --> L["Lexical Lattice · grounded paths"]
    L --> G["Shared Clause Evaluator · parent policy และ composition"]
    G --> C["Clause Cache · ผูกกับ edge identity ภายใน Analysis"]
    C --> G
    G --> O["Candidate Registration · Frame, Act, Relation และ unknown"]
    O --> B["B1 Intake · ตรวจ Candidate ก่อน Arbitration"]
    B --> A["Arbitration · กลุ่มความหมายและอันดับ"]
    A --> S["Source Selection · ตรวจเจ้าของของ projection"]
    S --> P["Planner B1 · ตรวจหลักฐานซ้ำ"]
    P -->|ผ่าน| R["Realizer · สื่อเฉพาะ proposition ที่รับรอง"]
```

`TextView.span()` map NFC กลับ RAW และแยก EXACT/COVERING. Lattice เก็บ grounded edges สำหรับ parse และรายงาน lexical-only ใน diagnostics. `simple()` ใช้ cache ต่อ Analysis. `_sequence()` ให้สิทธิ์ตาม parent และแยก cue ออกจาก unknown ของ typed independent fragment. `_registered_reading()` ผูก Candidate กับ lexical path ที่เสนอและเรียก B1 ก่อน semantic grouping. Planner ตรวจ proposal ของ selected owner อีกครั้งก่อน Realizer. [TextView](../experiments/thai_pilot/orthography.py#L61) · [Grammar](../experiments/thai_pilot/grammar.py#L1136) · [Intake](../experiments/thai_pilot/__init__.py#L65) · [Planner](../experiments/thai_pilot/planner.py#L382)

## 3. Confirmed Defects

1. Fragment ที่ไม่มี predicate license และ fragment ที่เปลี่ยน role จากที่ construction ให้สิทธิ์ ผ่าน Admission.
2. การลด unknown หรือเว้นช่องว่างในช่วงเนื้อหาทำให้ Candidate ผิดรูปชนะในการจัดอันดับ.
3. RAW span ผิดของ unresolved reference ผ่าน เมื่อ direct Evidence object ผูกกับ lexical path ของ Candidate.
4. Nominal constituent ที่มีค่าเท่ากันกับ edge ต้นทางแต่เป็นคนละ object เข้าทะเบียนและถูกจัดกลุ่มร่วมกับ Candidate ถูกต้อง.
5. Legacy endpoint ที่เปลี่ยนเป็น `QUOTED` หรือ `QUESTIONED` ทำให้ valid typed coordination กลายเป็น `AMBIGUOUS`.

ผลของข้อ 1 และ 2 ผ่าน pre-Arbitration ตามการฉีด Grammar output. เมื่อฉีดที่ Planner handoff แยกกัน ทั้งสองยังเรียก Realizer ได้จาก Candidate ที่ผ่านทะเบียนใน fixture. กรณี OOV แบบ native ยังงด assertion.

## 4. ตำแหน่งต้นเหตุ

- **Role licensing · P0** `_unresolved_argument()` ใช้ predicate, argument role และ retrospective aspect เพื่อสร้าง ref. B1 ของ independent focus ตรวจ containment, cue overlap และ evidence identity ของ ref แต่ยังไม่ยืนยันว่าหลักฐานเหล่านั้นให้สิทธิ์ role ที่ Candidate ประกาศ. [Grammar](../experiments/thai_pilot/grammar.py#L1022) · [Admission](../experiments/thai_pilot/assessment_binding.py#L352)
- **Unknown coverage · P0** B1 ตรวจว่า unknown อยู่ใน fragment และแยกจาก cue. ไม่มีเงื่อนไขว่าช่วงนั้นครอบคลุมเนื้อหาที่ fragment เก็บว่า unresolved. `_analyze()` จัด rank ตามผลรวมความยาว unknown หลัง admission. [Admission](../experiments/thai_pilot/assessment_binding.py#L352) · [Arbitration](../experiments/thai_pilot/__init__.py#L675)
- **RAW/NFC และ constituent ownership · P1** B1 ใช้ `TextView.span()` กับ assessment clause และ cue. ฝั่ง unresolved reference เช็กพิกัดเชิงขอบและ object identity ของ direct evidence. `candidate_structure_issue()` ตรวจ shape ของ nominal parts แต่ไม่ได้ยืนยันว่า Lexeme ใน part มาจาก lexical path ของ owner นั้น. [Clause validation](../experiments/thai_pilot/assessment_binding.py#L199) · [Independent Relation](../experiments/thai_pilot/assessment_binding.py#L320) · [Nominal structure](../experiments/thai_pilot/model.py#L157)
- **Coordination endpoint · P1** Grammar จำกัด typed complete coordination ที่สอง direct asserted STATE clauses. B1 ยืนยัน typed Frame และ Relation แต่ตรวจ semantics ของทั้งสอง endpoints แบบเฉพาะสำหรับ CAUSE/CORRECTION. Legacy Frame ที่อยู่ข้าง typed assessment ใน COORDINATION ยังเปลี่ยน scope หรือ modality แล้วเข้าสู่ Arbitration ได้. [Composition policy](../experiments/thai_pilot/grammar.py#L1146) · [B1 relation roles](../experiments/thai_pilot/assessment_binding.py#L320)
- **Planner และ Realizer · P0 เมื่อใช้ fragment ที่ไม่มีสิทธิ์** `_plan_independent_assessment()` เปรียบเทียบ projected unknown กับของ owner และเรียก B1 ชุดเดียวกับ intake. ถ้าข้อมูลผิดอยู่ใน record เจ้าของตั้งแต่ต้น การเทียบกับตัวเองไม่ตรวจ licensing หรือ coverage เพิ่ม. [Planner B1](../experiments/thai_pilot/planner.py#L382) · [Realization](../experiments/thai_pilot/realization.py#L18)

## 5. Severity และขอบ Behavioral Invariants

ตรึง Oracle ก่อนเพิ่ม test module. Valid focus ต้องรอดจาก invalid competitor โดยรักษา Verdict, unknown, role, NEG, attribution, relation และ owner. การฉีด fault เปลี่ยน Grammar output หรือ projection เฉพาะจุดที่ตรวจ. Admission, Arbitration, Planner และ Realizer ใช้ Runtime จริง. Positive public controls ใช้ lattice และ Grammar จริงทั้งเส้นทาง.

Frozen S2 มี `partial_reading()` ที่สร้าง nominal fragment จาก OOV แบบย่อเพื่อทดสอบ downstream ownership. บางชุดส่ง fixture ผ่าน analyzer พร้อม lattice ที่จำลอง. ชุดใหม่ผูก oracle เข้ากับ path ที่สร้างจาก lattice จริง และ full nominal records ที่มาจาก Grammar หรือถูกสร้างด้วยตัวประกอบจริงสำหรับ fault. ขอบ fixture เดิมยังเป็นเงื่อนไขที่ Owner ต้องพิจารณาตอนอนุมัติการซ่อม. [Frozen fixture](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L20) · [Frozen intake fixtures](../tests/test_thai_pilot_r36_s2_final_integrity.py#L84)

## 6. Test Matrix และ Expected Behavior ก่อนรัน

| ID · Severity | Input หรือ Fixture | ชั้นและ Expected Behavior · สิ่งที่คงหรือปฏิเสธ |
| --- | --- | --- |
| `FGI-L01` · P0 | OOV ลอยคั่นจุดกับ assessment สองทิศ. Fault เสนอ DESTINATION จาก path จริงที่ไม่มี motion predicate | Native และ injected ต้องคง nonassertive `UNSUPPORTED/COMPLETE`. ปฏิเสธ advertised role ก่อนเลือก และ Realizer 0 ครั้ง |
| `FGI-L02` · P0 | Native DESTINATION, ORIGIN และ THEME ทั้งสองทิศ. Fault เปลี่ยนเฉพาะ role ไปยังอีก construction | Positive `PARTIAL/COMPLETE`, owner และ focus เดิม. Reject wrong license ที่ intake. NEG และ attribution เดิมถึง Realizer เฉพาะ positive |
| `FGI-C01` · P0 | `ฉันอ่านปุ้มมา  .   คุณไม่ดีนะ` สลับลำดับ valid กับช่วง `[0,1)` หรือ gap ภายใน fragment | Intake ตัด Candidate ที่ทำ content หายก่อน rank. เลือก unknown `[0,13)`, owned Relation, PARTIAL และ Realizer 1 ครั้ง |
| `FGI-M01` · P1 | Exact กับ reordering แบบ COVERING โดยมี leading/internal spacing. ตรึง NFC แล้วแทน RAW ของ fragment, cue หรือ focus | Positive ทุก span resolve กลับ TextView. Fault ทุกชั้นของพิกัดต้องไม่ให้ owner มีสิทธิ์ assertion และ Realizer 0 ครั้ง |
| `FGI-O01` · P1 | เปลี่ยน direct reference หรือ nominal constituent เป็น evidence ค่าเท่ากันคนละ object. สลับ A/B สำหรับ nominal constituent ที่ semantic key เดิม | Reject foreign direct evidence และ nested evidence. เก็บทะเบียนเฉพาะ valid owner และให้ Realizer ใช้ Frame ของรายนั้น |
| `FGI-A01` · P1 | Typed coordination แบบจุดและ LINK. เปลี่ยนเฉพาะ legacy endpoint เป็น QUOTED หรือ QUESTIONED. สลับ A/B | Candidate ผิด endpoint ไม่มีสิทธิ์แข่ง. Candidate เดิมยัง `SUPPORTED/COMPLETE`, ครบสอง STATE และคง multi-frame abstention กับ owned proof |
| `FGI-P01` · P0 | Planner รับ projection ของ record ที่ตรึง owner ไว้. เปรียบเทียบ valid กับ role ผิด, unknown หด และ borrowed Relation | คง `PARTIAL/COMPLETE`. Fault ไม่มี accepted proof และ Realizer 0 ครั้ง. Positive เรียก Realizer 1 ครั้งจาก frame ที่ resolve ถึง owner เดิม |
| `FGI-X01` · Control | `ฉันไม่สุภาพค่ะ รวมทั้ง คุณเป็นนักศึกษา` เปลี่ยน licensing ของสอง sense อย่างอิสระใน snapshots ใน RAM และสลับลำดับรัน | เฉพาะ grounded ทั้ง QUALITY และ LINK ได้ `SUPPORTED/COMPLETE`, owned COORDINATION, speaker predicate NEG และ multi-frame `ABSTAIN`. แขนอื่นงด assertion. Runtime และ flags เดิมทุกแขน |

## 7. Reproduced Failures และผลราย Test ID

ใช้ macOS arm64 และ CPython 3.14.8. คำสั่งตรงคือ `python3 -B -m unittest -v tests.test_thai_pilot_foundation_integrity`. การรันเพื่อเก็บตัวเลขใช้ `python3 -B`, `loadTestsFromNames` และ `TextTestResult` ที่นับ subtests. Audit guard ปิด subprocess, network, file writes และ private paths. Exit **1** ตาม Behavioral RED. `ERROR` 0, Fixture Errors 0, `SKIP` 0 และ `BLOCKED_DEPENDENCY` 0 ใน module ใหม่.

| ID | ผลและ subtests PASS / FAIL | Actual Behavior |
| --- | --- | --- |
| `FGI-L01` | `FAIL` · 2 / 2 | Native OOV ผ่าน control ทั้งสองทิศ. Injected DESTINATION ได้ `PARTIAL/COMPLETE`, B1 `ACCEPTED` และ Realizer 1 ครั้ง |
| `FGI-L02` | `FAIL` · 6 / 6 | Positive คง role, focus owner, NEG และ target ทั้งสองทิศ. Relabel `DESTINATION → ORIGIN`, `ORIGIN → THEME`, `THEME → DESTINATION` ยังได้ `ACCEPTED` และ assertion |
| `FGI-C01` | `FAIL` · 0 / 4 | Candidate ที่ลด coverage เป็น `[0,1)` หรือ `[0,6) ∪ [10,13)` ชนะทั้ง A/B และ B/A. ผลยังเป็น `PARTIAL` แต่ unknown ของ Candidate ถูกต้อง `[0,13)` ถูกแทน |
| `FGI-M01` | `FAIL` · 6 / 2 | NFC `[7,10)` ของ ref ตรง RAW `[9,12)` ใน controls ทั้ง EXACT และ COVERING. แทน RAW เป็น `[0,1)` ใน path/ref/constituent ของ owner เดียวกันแล้วยัง `ACCEPTED`. การแทน RAW ของ cue และ assessment frame ถูกปฏิเสธครบสี่แขน |
| `FGI-O01` | `FAIL` · 1 / 2 | Direct reference คนละ Evidence object ถูกปฏิเสธ. Nominal constituent คนละ Lexeme/Evidence แต่ค่าเท่ากันยังถูก retain ในกลุ่มเดิมทั้งสองลำดับ. Invalid-first ให้ record ผิดเป็น representative |
| `FGI-A01` | `FAIL` · 0 / 8 | ทั้งจุดและ LINK ยอมให้ endpoint ที่เปลี่ยน scope หรือ modality เข้าแข่งขัน. `SUPPORTED/ABSTAIN` ของ valid reading กลายเป็น `AMBIGUOUS/CLARIFY` ทั้งสองลำดับ |
| `FGI-P01` | `FAIL` · 2 / 2 | Valid projection เรียก Realizer 1 ครั้ง. Foreign Relation คง `PARTIAL/ABSTAIN` และ 0 ครั้ง. Role ผิดและ unknown หดได้ `ACKNOWLEDGE_SCOPED` และ 1 ครั้งทั้งสองแขน |
| `FGI-X01` | `PASS` · 8 / 0 | เฉพาะ grounded ทั้งสอง sense ได้สอง `STATE` ผ่าน owned coordination. Quality slot และ Relation cue resolve ถึง Entry ของ snapshot ที่ใช้ ส่วน Planner คง multi-frame abstention |

รวม **1 method ผ่าน / 7 methods มี RED** และ **25 / 26** subtests. การรัน exploratory ก่อนสร้าง suite เคย unpack จำนวน nominal parts ผิด. เปลี่ยน probe ให้เลือก part ที่ทดสอบอย่างชัดเจนก่อนนำมาเป็น fixture. ผลในตารางใช้ assertions จาก suite ใหม่ที่รันโดยไม่มี test error. [Executable tests](../tests/test_thai_pilot_foundation_integrity.py)

## 8. Regression Results

รัน module เดิมซ้ำภายใต้ guard เดียวกัน. Broad suite ใช้ `tests.test_thai_pilot*` โดยแยก module ใหม่, Final Matrix, Supplemental และ Milestone 2–3 ออกจาก broad count. เพิ่ม `tests.test_conversation_publication.PublicationRecoveryTests`, `tests.test_contextual_conversation`, `tests.test_session_foundation` และ `tests.test_session_name`. เว้นสาม methods เดิมที่เรียก subprocess หรือใช้ temporary directory ได้แก่ `test_cli_default_and_toggles`, `test_cli_import_and_local_supplement` และ `test_context_preview_cancel_reset_and_reply_flush_failure`.

| ชุด | Methods และ Subtests | Exit |
| --- | --- | ---: |
| Final Grammar Composition Matrix | `PASS` 27/27 IDs, 120/120 subtests | 0 |
| Supplemental Cache/Nested Matrix | `PASS` 8/8 IDs, 33/33 subtests | 0 |
| Milestone 2 LINK/Cache Policy และ Milestone 3 Boundary | `PASS` 2/2 และ 3/3 methods, 14/14 และ 58/58 subtests | 0 ทั้งสอง |
| R35, S1 Phase 1, R27, Shared PARTIAL และ Publication Recovery · focused subset | `PASS` 38/38 methods, 98/98 subtests | 0 |
| Guarded Pilot และ Session regression | 368/372 methods ผ่าน, 1,554 subtests ผ่าน. `BASELINE_RED_UNCHANGED` 1, `SKIP` 3, `ERROR` 0 | 1 |

**Existing Baseline Failures** Frozen S1-A02 ยังรายงาน `search limit discarded already admitted local evidence`. Frozen S1-S01–S03 ยัง skip ที่ typed decoder. ทั้งสองเป็นผลฐานเดิม. `BLOCKED_DEPENDENCY` ของชุด Matrix ที่รันเป็น 0.

**NOT REPRODUCED ในขอบ controls** ไม่พบความถดถอยของ cache cold/warm, duplicate owner separation, NEG, CAUSE/REASON_FRAGMENT, quote/hypothetical, Shared PARTIAL หรือ publication. Probe ปัจจุบันแบบสลับ real lattice traversal 3/3, cold/warm 3/3, fixed shared projection 3/3 และ public scope 6/6 ผ่าน Exit 0. Frozen matrix ตรวจ missing/foreign Relation, boundary overlap, stale/unselected owner, both directions, multi-frame abstention, Resource-only Transfer และ Session isolation. [Frozen Matrix](../docs/thai-pilot-r36-s2-grammar-composition-test-matrix.md) · [Supplemental IDs](thai-pilot-r36-s2-cache-nested-test-first.md)

## 9. ข้อจำกัดในการซ่อมและ Hypotheses

Frozen S2 `partial_reading()` เป็น synthetic projection ที่ประกาศ role โดยย่อ. ใช้ตรวจ ownership และ precedence โดยคง Expected Results เดิม. ถ้านำข้อกำหนดใหม่ไปใช้ที่ทุก B1 caller โดยไม่มีขอบ authority ที่ชัดเจน ชุด fixture เดิมมีความเสี่ยงจะเสียพฤติกรรม. ยังไม่ได้ทดลอง implementation หรือกำหนดว่าจะส่งหลักฐานของ role ข้าม handoff ในรูปใด. งานซ่อมต้องผ่าน Owner Review แยกตามขอบนี้.

ข้อสันนิษฐานที่ยังไม่ยืนยันคือความผิดรูปแบบเดียวกันอาจเข้ามาจาก recovery หรือ graph reparse และอาจกระทบทาง legacy ที่ไม่มี typed assessment. การทดสอบรอบนี้ยืนยันที่ typed intake/Planner seam ในขอบที่ระบุ. ยังไม่มี Public native failure สำหรับ fault ที่ต้องฉีด record ในชุดใหม่.

## 10. NOT TESTED และ Untested Risks

Owner Full Suite `python3 -B -m scripts.run_tests` เพราะรวม Development Runner ที่เรียก Git, ชุดต้องเขียนไฟล์หรือเรียก subprocess ที่เว้นไว้, Remote CI, Merge, Linux/Windows, clean install, held-out, human surface evaluation, latency และ Phase 2 Output Integrity. ผล Resource-only ใช้ fixture ที่มีอยู่และชุดประโยคพัฒนาที่ระบุ.

## 11. Change Integrity และ SHA-256

ก่อนและหลังงาน manifest ของ **328 รายการเดิมตรงกัน** โดยรวม path, file mode และ SHA-256 หรือ symlink target. Manifest digest คือ `0daa4241f949d8cb837e4eebc9199eedefed1ca8bf092af43731a13a2d832faa`. แถวด้านล่างบันทึกค่า SHA-256 เดียวกันก่อนและหลังสำหรับไฟล์ตัวแทนในเส้นทางที่ตรวจ.

| ไฟล์เดิม | SHA-256 ก่อน = หลัง |
| --- | --- |
| `experiments/thai_pilot/__init__.py` | `e2d3849658b8354a32a159861ce2011c37dfa3bcd5040bbca29b99e33fe24acc` |
| `experiments/thai_pilot/grammar.py` | `045a01388a59cdc8b3ac8f046633216b02a093138460f924c7408433dd6cb83f` |
| `experiments/thai_pilot/assessment_binding.py` | `74819065af12f5a211c55f598f8972cc6ab038013ad057a3ca119dc57fedd192` |
| `experiments/thai_pilot/orthography.py` | `d26bacaa799fef912567d75dfb803aff76a2d5fe75cb49385a62874d8adfcad5` |
| `experiments/thai_pilot/source_binding.py` | `a3717b12a051f524137f31969c9452ed94cdb1876669a00f2b522690b82f2e23` |
| `experiments/thai_pilot/sufficiency.py` | `331783de09334836a1f91846d190b87eb2b605f9062bffc9f04fab12f220d8bd` |
| `experiments/thai_pilot/planner.py` | `107f362fd28e7d85362cceac72cd65ce415573862a4aa2567332b8ad9aa6337f` |
| `experiments/thai_pilot/realization.py` | `56face4b7165430239241eacbce8c944a05300b73a68776caf52da8fa1edb0a0` |
| `tests/test_thai_pilot_r36_s1.py` | `22a215e47f42ae7b3b8b21646cefcaa82b1bec21ef5cf9fe4396457c9fe914a6` |
| `tests/test_thai_pilot_r35.py` | `8cc67ee95e2e06dbb64c6766fc681836199fc16cdb24d592d7d19269950e0b4b` |
| `tests/test_thai_pilot_r36_s2_grammar_composition.py` | `301ff6eb3e3d8b212483e62358c8e0412ab5a0a831efc4b3062e5fb84e75148e` |
| `tests/test_thai_pilot_r36_s2_cache_nested.py` | `b92ff6f4a68815a3e8e3ee79fc1fb02f0f6dc563d4a478521fa2de90efe84335` |

เพิ่มสองไฟล์คือ `tests/test_thai_pilot_foundation_integrity.py` (SHA-256 `99fee06ed4243f5f623fa34a0cc0eba6bc1174c34c3db7a3db8d7f20291d464d`) และ `reports/thai-pilot-foundation-integrity-test-first.md` (คำนวณที่จุดส่งมอบ). ประวัติ TASK-022 รอบนี้บันทึกใน test-only report ตามขอบที่ Owner อนุมัติ. `DESIGN.md` คง checksum เดิมและ TASK-022 ยัง unchecked.

Documentation Consistency ตรวจ Python examples และ Bash syntax ของ README พร้อม local link targets และ anchors ในเอกสารที่ตรวจ. ตรวจ 460 link occurrences และ Mermaid flowcharts 6/6 ด้วย static syntax checks. Architecture Diagram Review เทียบเส้นทาง Grammar, registration, B1, Arbitration และ Planner กับ source และผล probes. Trailing whitespace 0, Exit 0.

## 12. Recommendation สำหรับขั้นต่อไป

ให้ Owner และ ChatGPT ตรวจรับ Oracle และขอบของ Frozen synthetic fixtures ก่อนอนุมัติแก้ Runtime. ใช้หลักฐาน predicate, role และขอบเนื้อหาจากกลไก Grammar กลางเพื่อทวน fragment ใน B1 ก่อน Arbitration. ตรวจ source mapping ด้วย `TextView.span()` สำหรับ evidence ที่ใช้จริงทุกชั้น และตรวจ identity ของ nominal constituents ตาม path เจ้าของ. สำหรับ mixed typed coordination ให้ตรวจ scope, modality และ Act ของทั้งสอง endpoints ตาม parent policy ก่อนรับเข้า selection.

เกณฑ์ตรวจรับงานซ่อมรอบถัดไปคือ RED ทั้ง 26 แขนเปลี่ยนเป็น GREEN โดยคง controls 25 แขน, Frozen Expected Results, PARTIAL verdict, owner proofs, multi-frame abstention และผล Resource-only เดิม. สถานะรอบนี้คือส่งชุดทดสอบ RED และรายงานเพื่อรอตรวจรับ.
