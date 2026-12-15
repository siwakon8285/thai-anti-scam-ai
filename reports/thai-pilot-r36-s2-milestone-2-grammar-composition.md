# TASK-022-R36-S2 — Milestone 2 Public Nested Grammar Composition

**ผ่านเกณฑ์ local ในขอบ Milestone 2 · รอ Owner และ ChatGPT ตรวจรับ**

## Cache Context Isolation ก่อน Implementation

| จุดตรวจ | ผลใน Public Pipeline ก่อนแก้ |
| --- | --- |
| Scope, cue และ reattach | คีย์ใช้ ordered lexical edge identities, scope, cue และ reattach mode. Entry ถือ edges ไว้ตลอดอายุของ identity key. Standalone ใช้ `ContextCue` ที่ส่งให้ evaluator โดยตรง ส่วน nested callers ในขอบเดิมใช้ scope และ cue ของตน |
| Resource snapshot และ licensing | `_analyze()` จับ `parse_path` กับ KnowledgeBase แบบ read-only ของรอบนั้น. `LEXICAL_ONLY` ยังปรากฏใน diagnostics และ lattice ใช้เฉพาะ sense ที่ grounded. Graph reparse และ orthography recovery ใช้เส้นทางตรวจของตน. `GCX-R02` ผ่าน A→B, B→A และ mixed snapshot |
| Analysis และ Session lifecycle | `_analyze()` สร้าง `ClauseCache` ใหม่ต่อ invocation. Session ส่ง TurnKey ไปสร้าง AnalysisOrigin ของแต่ละ turn. `GCX-K03` ยืนยันว่า evidence และ origin แยกกันแม้ attempt เท่ากัน |
| Native reuse | `GCX-K01/K02` และ R27 ผ่านระหว่าง baseline. หลักฐาน Milestone 1 ใช้ native lattice 78 invocations พบ 479 hits เท่าเดิมทั้งสอง implementation |

ผลตรวจในขอบนี้เปิดให้เริ่ม Milestone 2. Cache key ที่เพิ่มพร้อมงานนี้บันทึกสิทธิ์สร้าง assessment เพราะ nested `DIRECT` ใช้ได้ทั้งใน coordination และใน parent อื่นที่ใช้ legacy evaluator อย่างเดียว. [Milestone 1 และ native cache probe](thai-pilot-r36-s2-milestone-1-cache-evidence-integrity.md) · [Analysis lifecycle](../experiments/thai_pilot/__init__.py) · [Lexical licensing](../experiments/thai_pilot/lexicon.py)

## ข้อกำหนดและ Transfer Evidence ก่อนแก้ Runtime

`parse()` ใช้ `evaluate_clause()` กับ whole direct clause แต่ `simple()` ใช้ชุดอ่านเดิมโดยไม่ขอ typed assessment แม้ `_sequence()` พบ boundary แล้ว เมื่อ endpoint ไม่มี reading จะหยุดก่อน `_combine()` สัญญาที่ใช้กำหนดสิทธิ์ตาม parent construction และตามบทบาทของ endpoint โดยใช้ตัวประกอบ subject, quality, role และ NEG ของ S1 ร่วมกัน. [Behavioral Contract](../docs/thai-pilot-r36-s2-grammar-composition-contract.md) · [Frozen Test Matrix](../docs/thai-pilot-r36-s2-grammar-composition-test-matrix.md)

| กลไก | Oracle ที่ตรึงก่อนแก้ | Invariants และ negative controls |
| --- | --- | --- |
| Complete coordination | `GC-B01/B02/D01`, `GCX-G01` ต้องได้สอง `DIRECT/ASSERTED/STATE` และ Relation ที่อ้าง cue และ endpoint ของ Candidate เดียวกัน ทั้งจุดและ grounded `LINK/COORDINATION`. เทียบ predicate NEG, role polarity และ modifier NEG | `GC-B03/C03/E01/E02/F01/F02/G01` คุม SHARE, CAUSE, quote, report, hypothetical, question และ OOV. Chain และตัวแบ่งที่อยู่นอก policy ไม่มีสิทธิ์ใหม่ |
| Independent focus | `GC-C01`, `GCX-B01` แขน assessment ก่อน fragment ต้องได้ `PARTIAL`, unresolved role และ unknown ที่แยกจาก cue ก่อน B1 และถึง Planner ตาม `GC-J01/J03` | ใช้ `PARTIAL_ARGUMENT` เดิมและคง reference เป็น unresolved. `GC-C02/GCX-B02` คุม cue, endpoint และ overlap. Fragment ก่อนจุดที่ unknown ครอบ cue เป็น Milestone 3 ตามขอบ Owner |
| Resource transfer | `GC-I03/GCX-R02` สลับ license ของ QUALITY และคุม question. `M2-R01` เพิ่ม form ของ LINK ผ่าน snapshot เดิมและสลับ `LEXICAL_ONLY`, `GROUNDED/CAUSE`, `GROUNDED/COORDINATION` โดยผลเฉพาะแขนสุดท้ายได้สอง Assessments และ owned Relation | ตรึง Runtime, flags และทุก row นอกจาก sense ที่ระบุ. Sense ต้อง resolve ถึง snapshot ของผลนั้น และ CAUSE คง scope policy เดิม |
| Cache และ search | `GC-I01/I02`, `GCX-K01–K03`, R27 และ `M2-K01` คุม cold/warm และสลับ evaluation order. `M2-K01` ส่ง prefix lexical objects เดียวกันเข้า coordination และ CAUSE โดยใช้ `DIRECT` ทั้งคู่ | อ่านแบบมีสิทธิ์ต้องเกิดใน coordination เท่านั้น. Native hits ต้องเกิดเมื่อใช้ path และ policy เดิม. Search ที่ใช้ budget ไม่ครบยังต้องงดสรุป |

## Root Cause และเส้นทางข้อมูล

ก่อนแก้ path ของคู่จุดและคู่ LINK พบ lexical edges ครบ แต่ `EXACT` ได้ 0 readings. `COMPOSITION` retry เดิมคัดตาม ASPECT และ PURPOSE เป็นหลัก จึงไม่ได้ถูกเรียกสำหรับคู่ assessment สมบูรณ์. ส่วนคู่ assessment กับ argument fragment เข้า `COMPOSITION` แล้วได้ 0 readings เพราะฝั่ง assessment ยังไม่มีทางอ่าน. [RED และพิกัดรายกรณี](thai-pilot-r36-s2-grammar-composition-test-first.md#1-root-cause-แยกตามชั้น)

```mermaid
flowchart LR
    A["Lexical path · grounded edges"] --> W["Whole clause · เปิด assessment สำหรับ standalone"]
    A --> S["Sequence · แบ่ง clause ตาม cue"]
    S --> E["Nested evaluator · อ่าน clause แบบเดิม"]
    E --> X["No clause reading · ไม่มี typed endpoint ให้ประกอบ"]
    W -->|standalone ที่อ่านได้| O["Candidate registration · ผูกเจ้าของ"]
```

หลังแก้ `_sequence()` ให้สิทธิ์สร้าง assessment เมื่อมี boundary เดียวและ cue เป็นจุดหรือ grounded `LINK/COORDINATION`. ทั้ง standalone และ nested ใช้ `evaluate_clause()` กับ `_assessment_reading()` เดิม. คู่สมบูรณ์เข้าสู่ `_sequence()` ในขั้น EXACT จึงไม่พึ่ง retry ที่เปิดด้วย ASPECT. Clausal retry ใช้ predicate และ aspect licensing เดิมหา `PARTIAL_ARGUMENT` แล้วประกอบเป็น independent focus เมื่อคู่มี `STATE` ที่ครบและใช้จุด. `_combine()` เก็บ Frames, Acts, references และ cue ของ path เดิม ก่อน Candidate registration และ B1. Roles และ NEG scope ใช้ constructor เดิม. Quote, condition, standalone reason และ CAUSE ยังคงใช้ semantic policy ของแต่ละ construction.

การเปิด assessment ใน clause ย่อยทุกครั้งจะให้สิทธิ์กับบาง parent ที่เรียก `simple(..., "DIRECT", ...)` เพื่อสร้าง scope อื่นภายหลัง เช่น reason fragment. การแยก evaluator ใหม่จะต้องทำซ้ำการอ่าน subject, role, quality, NEG และหลักฐาน. ทางที่ใช้เพิ่ม policy ที่ caller เดิมและตรวจ endpoint ก่อนส่งให้ Admission จึงรักษา proof structure, privacy และ runtime dependencies ของเส้นทางเดิม. Cache ยังคืน immutable reading ที่ผูกกับ ordered edge objects ของเจ้าของ. [Grammar](../experiments/thai_pilot/grammar.py) · [Candidate registration และ search](../experiments/thai_pilot/__init__.py) · [B1 Admission](../experiments/thai_pilot/assessment_binding.py)

อ่าน `references._asks_about()` จาก PyBot revision `7d63c7f` พบว่าการตรวจ question พิจารณาจาก clause และคำที่อยู่ใน clause เดียวกัน. สารบัญของ Iwasaki และ Ingkaphirom จัด reported speech, conditional และ polar questions เป็นหัวข้อแยก. UAX #15 ระบุ normalization forms ส่วนการผูก RAW/NFC spans ใช้ TextView ของ Pilot. ข้อสรุปที่นำมาใช้เฉพาะที่นี่คือส่งขอบและสิทธิ์จาก parent เข้า evaluator แล้วเก็บ proof ตาม lexical path เดิม. [PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py#L188) · [A Reference Grammar of Thai](https://assets.cambridge.org/97805216/50854/frontmatter/9780521650854_frontmatter.pdf#page=9) · [Unicode UAX #15](https://www.unicode.org/reports/tr15/#Norm_Forms)

```mermaid
flowchart LR
    A["Lexical path · grounded edges และ cue"] --> P["Parent construction · ให้สิทธิ์ราย clause"]
    P --> E["Shared Clause Evaluator · สร้าง Frame และ Act"]
    E <-->|อ่านซ้ำเมื่อ path และ policy ตรงกัน| C["Clause Cache · ภายใน Analysis"]
    E --> S["Sequence · ตรวจ endpoints และประกอบ Relation"]
    E -->|standalone| O["Candidate registration · ผูกเจ้าของกับ path"]
    S --> O
    O --> B["Admission · ตรวจ Frame, Relation และ independent boundary"]
    B -->|ผ่าน| R["Arbitration · เลือกความหมายพร้อมรักษา proof"]
    R --> L["Planner · ใช้ focus เดียวหรืองดสรุปหลายกรอบ"]
```

## Test-first RED/GREEN และ Regression

รันบน macOS arm64 และ CPython 3.14.8 ผ่าน `python3 -B` กับ `unittest`. ตัวนับ `TextTestResult` บันทึก method และ subtest แยกกัน. Process guard ปิด subprocess, network, file writes และ private paths. คำสั่งราย suite อยู่ใต้ตาราง.

| ชุดและจำนวน IDs / methods | RED ก่อนแก้ | ผลหลังแก้ |
| --- | --- | --- |
| Final Matrix · 27 | `PASS` 19, `FAIL` 6, `BLOCKED_DEPENDENCY` 2. Subtests ผ่าน 105, fail 10, blocked 5. Failure ระดับ method อีก 1. Exit 1 | `PASS` 26, `BASELINE_RED` 1, `FAIL` 0, `BLOCKED_DEPENDENCY` 0. Subtests ผ่าน 118 และ deferred 2. Exit 1 |
| Supplemental · 8 | `PASS` 6, `FAIL` 2. Subtests ผ่าน 23 และ fail 10. Exit 1 | `PASS` 7, `BASELINE_RED` 1, `FAIL` 0. Subtests ผ่าน 29 และ deferred 4. Exit 1 |
| M2 LINK และ parent cache policy · 2 | `FAIL` 2. Subtests ผ่าน 8 และ fail 6. Exit 1 | `PASS` 2/2 และ 14/14 subtests. Exit 0 |
| Guarded Pilot และ Session regression · 372 | `PASS` 368, `BASELINE_RED` 1, skip 3. Subtests ผ่าน 1,554. Exit 1 | จำนวนและรายการเดิมทั้งหมด. Unexpected failures 0. Exit 1 |

คำสั่งแบบตรงคือ `python3 -B -m unittest -q` ตามด้วย `tests.test_thai_pilot_r36_s2_grammar_composition`, `tests.test_thai_pilot_r36_s2_cache_nested` หรือ `tests.test_thai_pilot_r36_s2_milestone2` ทีละ module. การรันแบบ guarded ใช้ `loadTestsFromNames` กับ modules `tests.test_thai_pilot*` โดยรันสามชุด Matrix แยก. เพิ่ม `tests.test_conversation_publication.PublicationRecoveryTests`, `tests.test_contextual_conversation`, `tests.test_session_foundation` และ `tests.test_session_name`. เว้น `test_cli_default_and_toggles`, `test_cli_import_and_local_supplement` และ `test_context_preview_cancel_reset_and_reply_flush_failure` ที่เรียก subprocess หรือสร้าง temporary directory.

- `GC-B01/B02/D01`, `GC-I01/I03` และ `GCX-G01` ผ่านทั้ง Public Analyzer และ order controls ตามแต่ละ fixture. `GC-C01/GCX-B01` ผ่านทุกแขนที่ assessment อยู่ก่อน fragment. `GC-J01/J03` ผ่านครบทั้งห้า subtests ที่เคยติด prerequisite รวม published, short write, flush failure และ Memory ตาม oracle เดิม.
- `GC-C03` ผ่านครบ 13 subtests รวม Public CAUSE/REASON_FRAGMENT ทั้งหกแขน. `GC-E01/E02/F01/F02` และ question arm ของ `GC-I03` ผ่าน. Ownership และ search controls ผ่านรวม reversals, equal-value evidence, invalid cue และ candidate selection.
- Frozen S1-A02 คง `BASELINE_RED_UNCHANGED` ด้วยข้อความ `search limit discarded already admitted local evidence`. S01–S03 คง skip ที่ typed decoder. การรัน R35, S1 Phase 1, R27, R8 และ R17 แยกผ่าน 39/39 methods และ 124/124 subtests, Exit 0. Final และ Supplemental Matrix เดิมคง SHA-256 ตามรายงานก่อนหน้า. [Baseline และ Frozen controls](thai-pilot-r36-s2-milestone-1-cache-evidence-integrity.md#test-first-redgreen-และ-regression)
- Fixture ของ `M2-R01` ใช้ `คุณ` เพื่อคง oracle `ADDRESSEE` หลัง probe พบว่า `เธอ` ขาด grounded PERSON. ใช้ baseline Grammar ที่ตรวจ SHA-256 ตรงก่อนแก้เพื่อรัน fixture ที่แก้แล้วซ้ำ. Harness รอบตั้งต้นมีข้อผิดพลาดที่ชื่อ field ของ Sense, ขอบ supplement compiler และการ rebind import ของ baseline probe. ตารางใช้ผลหลังแก้ harness ซึ่งไม่มี errors และคง Expected Results ของชุดเดิมทุก ID.

## Public API Examples

```python
from experiments.thai_pilot import analyze

for text in ("เขาไม่ดี. ผมเป็นครู", "เขาไม่ดี และผมเป็นครู", "เขาไม่ดี. ผมไปร้านกาแฟมา"):
    result = analyze(text)
    relation, = result.relations
    print(result.status, relation.kind, relation.source, relation.target, result.plan.strategy)
```

```text
SUPPORTED COORDINATION 0 1 ABSTAIN
SUPPORTED COORDINATION 0 1 ABSTAIN
PARTIAL DISCOURSE_BOUNDARY 0 1 ACKNOWLEDGE_SCOPED
```

สองแถวแรกมี `STATE` สอง Acts และ B1 `ACCEPTED` หนึ่ง typed Frame. `ไม่` ผูกกับ `QUALITY` ของ `THIRD_PARTY`; `SPEAKER` มี `ROLE/ครู` แบบบวก. Cue RAW/NFC อยู่ที่ `[8,9)` และ `[9,12)` ตามลำดับ. แถวสุดท้ายมี `STATE [0,9)`, cue `[8,9)`, `PARTIAL_ARGUMENT [10,24)`, unknown `[10,24)` และ unresolved `DESTINATION`. B1 `ACCEPTED` โดย Plan มี basis ของ assessment ที่ resolve ถึง owner เดิม.

## Resource-only Transfer

ตรึง Runtime, flags, งบ และ inputs แล้ว compile project-authored snapshots ใน RAM ผ่าน JSONL reader. ตารางแสดงผลของทั้งสองลำดับ. `GCX-R01/R02` ยังคุม NOUN/PLACE และ mixed licensing. `M2-R01` เพิ่ม form ของ LINK ที่ base snapshot ไม่มี.

| เปลี่ยนเฉพาะ sense | ผล Public Analyzer |
| --- | --- |
| QUALITY `สุภาพ` lexical-only → grounded | แขนบวก standalone และ nested qualified role ผ่าน. Nested ผูก modifier NEG กับ `สุภาพ` และคง clause polarity บวก พร้อม assessment อีกฝั่งหนึ่ง. `ฉันสุภาพไหม` คง `UNSUPPORTED/COMPLETE` ทั้งสอง snapshots |
| LINK `รวมทั้ง` lexical-only → grounded COORDINATION | diagnostics เห็น form ทั้งสองแบบ. Grounded coordination ของ `คุณไม่ดีรวมทั้งฉันดี` ได้สอง owned Assessments และ relation ที่ proof resolve ถึง entry ของ snapshot นั้น |
| LINK เดิม grounded CAUSE | Form และ offsets ตรงเดิม. CAUSE control คง `UNSUPPORTED/COMPLETE` ตาม policy ของ typed assessment |

SHA-256 ของ QUALITY snapshots ตรงกับผลเดิม. LINK snapshot digests คือ `a81b9942172e4f013818b69f7caadafa9fbaf6b7eedb427e3012f67b680a8cc9` (lexical-only), `b73c4d9a1cfbdd13247383dc2d8df94ecd4aecb7491e50f80bfb762468632ab3` (CAUSE) และ `099421636c316b70487750b3d61bafc0da96ef7c6886382bdab1ba7af908d80c` (coordination). [QUALITY fixture และ digests](thai-pilot-r36-s2-grammar-composition-test-first.md#3-resource-only-transfer) · [LINK test](../tests/test_thai_pilot_r36_s2_milestone2.py)

## Exploratory Generalization

Oracle ก่อนรัน probe ใช้ฝั่งซ้ายสามแบบ `ฉันไม่ดีค่ะ` (speaker predicate NEG), `อาหารไม่ดี` (noun predicate NEG), `คุณเป็นนักศึกษาไม่ดี` (addressee modifier NEG, clause polarity บวก). จับคู่กับ `คุณดีนะ` และ `ฉันไม่เป็นครู` ผ่านจุดและ `และ` เป็น 12 แขน. ทุกแขนควรได้ `SUPPORTED/COMPLETE`, Frame ตาม oracle ของสอง clause, สอง `STATE`, owned `COORDINATION 0→1` และแผน `ABSTAIN` พร้อมหลักฐาน. ใช้ฝั่งซ้ายชุดเดิมกับ `ผมไปร้านกาแฟมา` หลังจุดอีก 3 แขน คาด `PARTIAL/COMPLETE`, owned `INDEPENDENT`, unresolved `DESTINATION` และ assertion เฉพาะฝั่งซ้าย.

Negative controls คือ `ฉันไม่ดีไหม. คุณดี`, `คุณดี, ฉันไม่เป็นครู`, `ฉันดีและคุณดีและเขาดี`, `ฉันไม่ดีเพราะคุณดี`, `ฉันไม่ดี. ดิฉันดี` และ `อาหารไม่ดี. ซซซ`. คาดไม่มี selected assessment และไม่มี assertion. ทดสอบ complete pair ที่ลด `max_composition_steps` เหลือ 1 แยกหนึ่งแขน คาด `ABSTAIN/INCOMPLETE`. ชุดนี้เป็น exploratory ภายใน workspace.

ผ่าน 12/12 coordination, 3/3 independent focus, 6/6 negatives และ 1/1 budget control. Exit 0. ตรวจ predicate NEG และ modifier NEG แยกกัน พร้อม Frame, Relation, endpoint และ cue ตามเจ้าของ. ชุดนี้วัด transfer ข้าม pronoun, noun, role และตัวแบ่งในเงื่อนไขที่ประกาศ. การรองรับ fragment ใช้ licensed construction เดียวกับ Matrix.

## ข้อจำกัดและ NOT TESTED

เมื่อ fragment อยู่ก่อนจุด Grammar สร้าง Candidate พร้อม typed assessment ได้แล้ว แต่ unresolved span `[0,15)` ทับจุด `[14,15)`. B1 จึงรายงาน `INVALID_INDEPENDENT_BOUNDARY` และ Public Analyzer งด assertion. หก subtests ทิศนี้ของ `GC-C01/GCX-B01` เป็น `BASELINE_RED` ในขอบ Milestone 3. ใน Public arms เหตุที่หยุดเปลี่ยนจากขาด Candidate เป็นการปฏิเสธ boundary. Isolated arms ยังแสดงเหตุและพิกัดเดิม. ไม่มีการแก้ oracle หรือเริ่มซ่อม boundary.

**NOT TESTED** Full Suite ที่รวม Development Runner ซึ่งเรียก Git, staged/committed Source Integrity gates, Remote CI, Merge, Linux/Windows, clean install, held-out, human evaluation ของถ้อยคำ และ latency. เกณฑ์ Output Integrity และ multi-frame realization ทั้งสัญญายังอยู่นอกงานรอบนี้.

## Change Integrity และ Closing Gate

Manifest ของ 320 รายการที่ป้องกันตรงกันก่อนและหลัง โดยรวม path, file mode และ SHA-256 หรือ symlink target เป็น digest `9985cd77e41b53da3f2c61e00a2ba953b7906c414f4457b9c98a587517a09a80`. ขอบตรวจรวม Production Runtime, Knowledge Resources, Frozen Tests, Contracts และ dependency pins. `experiments/thai_pilot/__init__.py` ตรวจแยกและได้ SHA-256 ตรงกัน `e2d3849658b8354a32a159861ce2011c37dfa3bcd5040bbca29b99e33fe24acc`.

| ไฟล์ | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `experiments/thai_pilot/grammar.py` | `e48aaa2f118a7d8a8f1141fd8573018d10b5f2610e8141ed2362d7f595b2f5c0` | `f419c38c5ef5200a352edef0b58e8230f59a980579d78ea9be7d4945135b731b` |
| `tests/test_thai_pilot_r36_s2_milestone2.py` | ไฟล์ใหม่ | `5cb7c0a38fbbf6a9695b489db14df2da7861905129bdf69536352b3ab51fc054` |
| `README.md` | `a7234cfb8e8ab39a29014d2ef447408fd8defe3e084f9ca91912442b09a6f627` | `d9790fa2d135e5272bd8cd9b9e0d90e78309d88f2763f28b25e43cdc6e7623e4` |
| `DESIGN.md` | `a6627ba6d950fa7667ab315fcf57c9a7bff229b6a0d9183e82a4ac660265a5c4` | `a848313af3182fd094f7c9f23eb888a5fb4b75aa07493959c17582e51a56d0d8` |
| รายงานนี้ | ไฟล์ใหม่ | คำนวณที่จุดส่งมอบ |

Documentation Consistency ตรวจ interpreter, `venv --help`, `pip check` และ `pip install --dry-run --no-index -r requirements-chat.txt` บน venv เดิม. Exit 0. README Python examples และ Pilot CLI ทั้ง standalone กับ opt-in Session ให้ผลตามเส้นทางในเอกสาร. Legacy control แสดง native cache hits 2 ต่อ route. `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` ผ่าน 4/4, Exit 0.

Architecture Diagram Review ตรวจ flowcharts 7/7 ด้วย static check ของ Mermaid syntax subset ที่ใช้ แล้วเทียบชื่อ component, ทิศทางลูกศร, owner boundaries และป้ายสถานะกับซอร์ส. ตรวจลิงก์ 454 จุดใน README, DESIGN, Contract และรายงาน โดยตรวจ target กับ anchor สำหรับ local links. Bash syntax ของ README และ Python examples ใน README กับรายงานผ่าน. Trailing whitespace 0 และ exit 0. การ render ด้วย GitHub ยัง `NOT_TESTED`.

TASK-022 ยัง unchecked. ส่งหลักฐาน local ให้ Owner และ ChatGPT ตรวจรับก่อนพิจารณา Milestone 3.
