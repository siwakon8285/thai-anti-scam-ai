# TASK-022-R36-S1 — Test-first verification

**TEST_FIRST_RED_READY_FOR_OWNER_REVIEW**

Owner อนุมัติ Test-first ตาม Final Behavioral Contract ในคำสั่งรอบนี้ ผล RED ใช้ตรวจ oracles และต้นเหตุ ก่อนขออนุมัติ Runtime implementation. [สัญญาและ Matrix 30 IDs](../docs/thai-pilot-r36-s1-grammar-contract.md#final-test-matrix) · [DESIGN H-124](../DESIGN.md#h-124--featv01-contextual-conversation--task-022-r36-s1-cr1)

## 1. Candidate และไฟล์ส่งตรวจ

รันบน macOS arm64 และ CPython 3.14.8 จาก Candidate detached worktree `/private/var/folders/6p/8cx8_9294s10q4v934jqdn9h0000gn/T/task-022-r35-candidate.5QE25YBG`.

| รายการ | ค่าที่ตรวจ |
| --- | --- |
| Candidate commit | `58cf97b7ed020d5b1ce97cb4dc7497b4a6d671a1` |
| Candidate tree | `24b66e6e9fc9c405d9510e919af6886012241b94` |
| Parent / Owner HEAD | `ec0c0cca6d2456b5f899c023fadfe1b1a5923f69` |
| Owner branch | `feat/v0.1-contextual-conversation` |
| Inventory และ modes | 213/213 ตรง Manifest และมี 22 paths ใต้ `thai_ai/` |
| Candidate ledger SHA-256 | `53a334e571d44193fd8f83c9aac56f847ab218ac88a263115efd31ef8a6d2d22` |
| Module origins | `experiments.thai_pilot`, Grammar, Frame, Planner, writer และแพ็กเกจ `tests` โหลดจาก Candidate |
| Owner status ก่อน → หลัง | 10 → 10 unstaged, 186 → 189 untracked, 0 → 0 staged |
| Candidate status ก่อน → หลัง | Clean → clean รวม inventory ignored paths 0 → 0 |

เพิ่ม [frozen oracle fixture](../tests/thai_pilot_r36_s1_oracle.py), [ชุดทดสอบ S1](../tests/test_thai_pilot_r36_s1.py) และรายงานนี้ใน Owner checkout. เทียบ mode, size และ SHA-256 ของ 294 paths เดิมพร้อม Git statuses ก่อนและหลัง Candidate และ Owner คง HEAD, tree, index, refs และ worktree registry เดิม. Fixture ตรึงผล Frame และคำตอบตามสัญญาก่อนเขียน test methods. Runtime, ทรัพยากร, tests เดิม, สัญญา S1 และ Expected Results เดิมทั้ง 24 แถวของ R35 คง bytes เดิม. [Candidate Manifest](thai-pilot-r35-candidate-manifest.json) · [R35 Contract](../docs/thai-pilot-r30-graph-contract.md)

## 2. Test Matrix Coverage

`PASS` คือ assertion ที่ผ่านบน R35. `RED` คือผลใหม่ตามสัญญาที่ยังไม่ผ่านบน R35. `WAIT` คือผล S1 ที่ยังทดสอบชั้นนั้นโดยตรงไม่ได้. `—` คืออยู่นอกการทดสอบของแถว. P/M ที่ผ่านในแถว RED ครอบคลุม lifecycle และ store ของผล R35 ที่เกิดจริง ส่วนคำตอบ S1 ยังรอ Frame หรือ Plan ตามแต่ละกรณี.

| ID | กรณีและ binding ที่ตรวจ | Recognition | Licensing | Grammar | Arbitration | Planner | Publication | Memory |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G01 | หนังสือดี · noun quality เดิม | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| G02 | หนังสือไม่ดี · NEG ที่ quality ของหนังสือ | PASS | PASS | RED | WAIT | RED จาก P01 | PASS | PASS |
| G03 | ผมดี/ผมไม่ดี · SPEAKER เป็น referent จาก subject | PASS | PASS | RED | WAIT | WAIT | PASS | PASS |
| G04 | คุณดี/คุณไม่ดี · ADDRESSEE | PASS | PASS | RED | WAIT | WAIT | PASS | PASS |
| G05 | เขาดี/เขาไม่ดี · THIRD_PARTY | PASS | PASS | RED | WAIT | WAIT | PASS | PASS |
| G06 | ผมเป็นครู/ผมเป็นนักเรียน · bare role เดิม | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| G07 | ผมเป็นครูดี · modifier บวกใน role | PASS | PASS | RED | WAIT | WAIT | PASS | PASS |
| G08 | ผมเป็นครูไม่ดี เทียบ ผมไม่เป็นครู · NEG คนละ operand | PASS | PASS | PASS/RED | PASS/WAIT | PASS/WAIT | PASS | PASS |
| G09 | ฉันดี/ผมเป็นนักศึกษาดี/ขนมดี · สลับ subject, role, noun | PASS | PASS | PASS/RED | PASS/WAIT | PASS/WAIT | PASS | PASS |
| L01 | ดี/เป็น/คับ · แยก homographs และ LEXICAL_ONLY | PASS | PASS | — | — | — | — | — |
| L02 | หนังสือคับ/ผมสูง/ผมเป็นคนดี/ผมเป็นซอกแซก · association และ licensed path แยกกัน | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| L03 | หนังสือดั · unknown [7,9) และไม่มี accepted repair | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| T01 | เว้นวรรค · sense คงเดิมและ span เลื่อน | PASS | PASS | PASS/RED | PASS/WAIT | PASS/WAIT | PASS | PASS |
| T02 | จ้า/ครับ/คับ/นะ · คงชนิด particle และ register | PASS | PASS | PASS/RED | PASS/WAIT | PASS/WAIT | PASS | PASS |
| T03 | ดี/ไม่ดี/ไม่ดีครับ/ผม/ผมเป็น · ขาดองค์ประกอบ | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| T04 | ดีจ้า · fragment act และแผนถามชี้แจงเดิม | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| B01 | หนังสือดีไหม/คุณเขียนจดหมายเป็นไหม/คุณเป็นใคร · legacy questioned frames | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| B02 | ผมดีไหม/หนังสือไม่ดีไหม/ผมเป็นครูดีไหม/ผมดี? · คง marker | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| B03 | ตัวควบคุม quotation และ hypothetical เดิม · เก็บ scope และ relation | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| B04 | quote ของผมไม่ดี และ conditional หนังสือไม่ดี · ไม่มี S1 direct assertion | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| B05 | ผมว่าเขาดี/ผมว่า/เขาพูดว่า“ผมดี”/ผมไปตลาด. เขาดี · ไม่ย้ายผู้กล่าวข้ามขอบ | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| A01 | คู่สังเคราะห์คนและบทบาท · สลับลำดับ path | PASS | PASS แบบ fixture | RED | WAIT | WAIT | — | — |
| A02 | กดเส้นทางคู่ A01 ให้แตะ path limit · ABSTAIN | PASS แบบ fixture | PASS แบบ fixture | WAIT | PASS สำหรับ limit | PASS สำหรับ ABSTAIN | — | — |
| A03 | อ่านข่าวได้ไหม และ F9 · legacy ambiguity | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| P01 | Planner รับ typed Frame โดย neutralize ข้อความ | — | — | PASS/RED ที่ต้นทาง | — | PASS/RED/WAIT | — | — |
| P02 | G03-neg/G08-modifier-neg และ A01 · ครบ, short write, flush fail | PASS | PASS | RED ที่ต้นทาง | WAIT | WAIT | PASS เมื่อส่งผลที่ R35 สร้างจริง | PASS |
| R35 | Frozen suite รวม F3/F9/F10, A2/A3a/A3b และ Session | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| S01 | Legacy projection ของ G01/G06/B03 | PASS บน wire | WAIT ตอน decode | PASS บน wire / WAIT แบบ typed | PASS บน wire / WAIT แบบ typed | WAIT | — | — |
| S02 | Diagnostic wire และ typed round-trip ของ G02/G03-neg/G08/T01 | PASS ที่ต้นทาง | PASS ที่ต้นทาง | PASS/RED ที่ต้นทาง | PASS/RED บน wire | WAIT | — | — |
| S03 | Reject ข้อมูลผิด schema, scope หรือเจ้าของ | WAIT | WAIT | WAIT | WAIT | — | — | — |

Controlled contrasts ครบแปดคู่ตามคำสั่ง ใช้ผลเดิมสำหรับ typo และ speech attribution. Spacing มี 4 คู่ แยกการเลื่อน evidence จาก semantic equality. A01 ใช้สอง lattice paths ที่ประกอบจาก Entry และ TextView จริงกับ alias สังเคราะห์เฉพาะ test เพื่อควบคุมคู่ความหมายในแหล่งข้อความเดียว โดยส่งผ่าน Grammar และ API จริง. ผล A01 RED ที่การ admit สองความหมายครบ ผล A02 ยืนยัน required limit จริงก่อนมี S1 typed readings. A03 กลับลำดับผล `parse()` จริงและตรวจว่าลำดับ selected owners กลับจริง ขณะความหมาย, Plan และ sufficiency คงเดิม. [Test implementations](../tests/test_thai_pilot_r36_s1.py)

## 3. RED และต้นเหตุ

รัน `python3 -B -` จาก Candidate โดยเพิ่มพาธทดสอบของ Owner ที่ท้าย `tests.__path__` และโหลด `tests.test_thai_pilot_r36_s1` ผ่าน `unittest.defaultTestLoader.loadTestsFromName`. ตรวจ module origins ก่อนโหลด suite. Exit `1` · 26 methods, ผ่าน 13, RED 10, Errors 0, ข้าม 3 · 161 subtests, ผ่าน 92, assertion failures 69. นับ RED เป็นผลของ S1 oracle และนับ Skips ตามการขาด approved typed boundary.

| จุดที่ล้มเหลว | หลักฐานและต้นเหตุ |
| --- | --- |
| Grammar · 17/24 อินพุต | Grounded paths และ RAW/NFC evidence ผ่าน 24/24. `parse()` คืน 0 complete readings สำหรับ 17 อินพุต. `_nominal()` รับ quality โดยตรงเฉพาะ `NOUN QUALITY`. Cursor อ่าน PERSON/NEG แล้วแต่ `ENTITY_SLOTS` ไม่มี QUALITY predicate head. ช่อง `COPULA` รับ `ROLE_NOUN` และทาง bare role ไม่ประกอบ quality modifier ต่อ. ลายเซ็นและโครงสร้าง Frame ปัจจุบันยังไม่มี assessment. [Grammar](../experiments/thai_pilot/grammar.py#L450) · [Slots](../experiments/thai_pilot/resources.py#L21) · [Frame](../experiments/thai_pilot/model.py#L52) |
| Public API และ contrasts | 17 อินพุตเดิมได้ `UNSUPPORTED/COMPLETE` โดยไม่มี Unknown และไม่มี confirmed Frame. Contrast ที่มี S1 input 5 คู่กับ spacing 3 คู่จึง RED จากการประกอบ. ตัวควบคุม 7 อินพุตรองรับ Frame, Plan, Publication และ Memory ตาม oracle. [API projection](../experiments/thai_pilot/__init__.py#L579) |
| A01 · 4 permutations | คู่ PERSON ได้ `UNSUPPORTED/COMPLETE` ทั้งสองลำดับ คู่ ROLE ได้ `SUPPORTED/COMPLETE` โดยมีเพียง role-negative เดิม. ยังไม่มีสอง S1 readings ให้ประเมินพฤติกรรม Arbitration เต็มรูป. ต้องตรวจ `core_readings()` และ semantic key เมื่อ Frame ใหม่เข้าถึงจุดนี้. [Grammar admission](../experiments/thai_pilot/grammar.py#L1123) · [Candidate comparison](../experiments/thai_pilot/__init__.py#L39) |
| P01 · Planner โดยตรง | ส่ง typed R35 Frame ของหนังสือที่เปลี่ยนเป็น negative ด้วย licensed evidence จริง และเปลี่ยน TextView ให้เป็นกลางที่พิกัดเดิม. Planner ให้ `ACKNOWLEDGE_SCOPED` กับ «เข้าใจครับ ข้อความนี้ปฏิเสธเรื่องหนังสือ» ตามกลไกปฏิเสธทั่วไป. PQ ต้องได้ «เข้าใจครับ คุณกำลังประเมินหนังสือว่า«ไม่ดี»». อีก 9 P01 subtests หยุดก่อน Planner เพราะ public Frame ขาด ส่วน role-negative เดิมผ่าน. [Planner](../experiments/thai_pilot/planner.py#L341) |
| P02 · 9 subtests | ทั้ง 9 ตรวจ sink, publication state, analytic payload ของผลจริงและ Memory สำเร็จก่อน assertion ของ S1. ยังสร้าง PQ, PR หรือ PA ไม่ได้เพราะ input ไม่ได้ Frame หรือ candidate pair ตามสัญญา. [Experimental step](../experiments/thai_pilot/experimental_context.py#L138) |
| S02 · 5 wire subtests | Diagnostic JSON เขียนได้แต่ไม่มี Frame ใหม่ให้ฉาย selected-owner assessment และ marker. สอง legacy records ในชุดผ่าน. ผลนี้แสดงข้อจำกัดก่อน encode. [Diagnostic writer](../experiments/thai_pilot/interactive.py#L33) |

**Unexpected failures** รอบร่างแรกมี 1 assertion ผิดที่ B03 จากการตั้งชื่อ relation เป็น `QUOTATION`. ซอร์สที่ประกอบ `REPORT` กับ quoted child ส่ง `ELABORATION` ตาม baseline และ CR1 ให้รักษา relation เดิม. แก้ชื่อใน test ใหม่ให้ตรง oracle เดิมและทดสอบซ้ำผ่านทั้ง quote และ hypothetical. รอบส่งตรวจมี unexpected failures 0 และ Python errors 0. [Quoted composition](../experiments/thai_pilot/grammar.py#L1171)

## 4. Regression

`python3 -B -m scripts.run_tests` บน Candidate เดิมผ่าน 556/556 methods, failures/errors/skips 0, Exit `0`. รัน entry point เดิมซ้ำพร้อมนับ `addSubTest` ได้ 2,610/2,610 subtests, Exit `0`. มี Development Runner 12/12 methods, R35 F3/F9/F10, A2/A3a/A3b, counted possession, graph and search, legacy questions, Session, Publication และ Memory. ชุดเดิมและ suite ใหม่แยก invocation เพื่อแยก baseline จาก S1 RED.

เรียก `experiments.thai_pilot.evaluate.resource_fingerprints()` บน Candidate, Exit `0`. Production `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26` และ Pilot `ddc1806a8a8f69c2600a4026d710412ee68ca387305cd5ca4d62e78e0bd6e6bb` ตรง baseline ของ evaluator. README / DESIGN ตรวจเส้นทางเดิมเทียบ source ตั้งแต่ lattice, Grammar, Arbitration, Planner, opt-in Publication ถึง Memory. ไม่มีการเปลี่ยนแผนภาพ คำสั่งใช้งาน หรือสถานะความสามารถ.

## 5. Exploratory results

ทั้ง 12 อินพุตค้นครบและผ่าน assertion เรื่อง publication และ no memory write. ใช้เฉพาะ safety invariants ใน Exploratory tests. ผลในตารางเป็น observation จาก `analyze()` และ lattice trace จริง.

| Input | Evidence ถึงชั้นใด | Actual Frame และ Plan / จุดหยุด |
| --- | --- | --- |
| ผมดีอะ | PERSON + QUALITY/ADVICE + PARTICLE มี 2 paths | U, 0 Frames · Grammar ยังไม่ประกอบ PERSON + QUALITY |
| ผมดี | PERSON + QUALITY/ADVICE มี 2 paths | U, 0 · Grammar |
| ผม เป็นครูไม่ดี | SPACE, COPULA/SKILL และ QUALITY/ADVICE รวม 4 paths | U, 0 · Grammar ยังไม่ผูก NEG กับ modifier ใน role |
| ผมเปนครูไม่ดี | เปน unknown [2,5), orthography attempts 0 | U, 0 · ไม่มี licensed path ของ copula ที่พิมพ์ขาด |
| ไม่ดีเลย | NEG + QUALITY/ADVICE + EMPHASIS มี 2 paths | U, 0 · ไม่มี subject binding |
| ผมดีจ้า | PERSON + QUALITY/ADVICE + PARTICLE มี 2 paths | U, 0 · Grammar ไม่มี person quality reading |
| เขาไม่ดี | PERSON/THIRD_PARTY + NEG + QUALITY/ADVICE มี 2 paths | U, 0 · Grammar ไม่มี negative person quality reading |
| ผมว่าเขาไม่ดี | สอง PERSON + CONTENT_LINK + NEG + quality edge | U, 0 · Grammar ไม่ประกอบ attributed clause รูปนี้ |
| ดีปะ | QUALITY/ADVICE + POLAR, 1 complete fragment reading | S, 0 · `CLARIFY_ASSESSMENT` |
| ผมเป็นครูไม่ | COPULA + ROLE_NOUN + NEG ไม่มี quality ที่ตามมา | U, 0 · Grammar ไม่มี operand ของ NEG ท้ายข้อความ |
| ผมเปนครู | เปน unknown [2,5) เทียบรูป ผมเป็นครู ที่มี ROLE | U, 0 · lexical admission ก่อน Grammar |
| เขาพูดว่า "ผมดี" | REPORT, QUOTE และ PERSON + QUALITY/ADVICE ภายใน | U, 0 · Grammar ไม่ประกอบ embedded person quality ใน quote |

`U` คือ `UNSUPPORTED` และแผน `UNSUPPORTED`. `S` คือ `SUPPORTED`. หลักฐานกลุ่มนี้ใช้แยก coverage gap ของ PERSON/role composition, typo, fragment และ embedded scope เพื่อควบคุมขอบ S1.

## 6. Serialization และงานรอ Owner

- **S01** Legacy JSON 4/4 ตรวจ Frame ของ selected owner, การละ key `assessment` และ RAW/NFC ที่เลื่อนใน « หนังสือดี ». เตรียม typed acceptance สำหรับ equality ของ re-encoded wire, owner, tuples, relations และ Planner replay.
- **S02** Writer probe ผ่าน legacy 2/7 และ RED ที่ต้นทาง 5/7. Prepared typed acceptance ครอบคลุม optional nulls, NEG สอง scope, evidence refs และ selected public projection.
- **S03** Prepared rejections ครอบคลุม unmarked null, marked missing/null, derived field ที่ซ้ำ, polarity/NEG operand ผิด, index ล้นหรือเป็น boolean, sense ผิด, พิกัด RAW/NFC ผิด, evidence นอก clause, ยืม quality edge จากอีก Candidate แม้ span เท่ากัน, public Frame ต่างจาก selected owner และ selected index ล้น. ทั้งสาม typed methods ข้ามอย่างชัดเจนเพราะ R35 ไม่มี decoder และ CR1 ยังไม่ได้ผูกชื่อ entry point. ไม่มีการนับ JSON-to-dict เป็น typed round-trip.

**NOT TESTED** S1 typed decoding และ rejection จริง, Arbitration หลัง admit ทั้งคู่, required limit หลังสร้าง local S1 readings แล้ว, การอ่าน proof lineage แบบเต็มจาก `Plan.basis`, S1 acceptance บน Runtime ใหม่, transfer ข้ามหลาย grounded quality senses, Live Terminal, Linux, Windows, clean clone และ GitHub Mermaid rendering. Sealed Held-out และ Private Feedback อยู่นอกการตรวจ.

**ข้อเสนอ Implementation สำหรับ Owner พิจารณา** ให้ประกอบจาก grounded lexical slots ในขอบ DIRECT/ASSERTED ก่อน เชื่อม immutable assessment กับ owner evidence และแยก clause polarity ออกจาก role modifier polarity. ต่อด้วย candidate comparison, Planner projection และ diagnostic typed entry point ที่ตรวจ provenance จาก selected owner. จากนั้นผูก typed test contracts กับ entry point ที่อนุมัติและย้อนรัน S1, R35 และ Full Suite. ให้ทบทวน A01/A02 ที่จุดหลัง admission โดยเฉพาะและตรวจว่า Planner สืบหลักฐานถึง edge ที่ใช้ได้ครบ. งานรอบนี้สิ้นสุดที่ RED และส่ง Owner ตรวจ test contract ก่อนการเปลี่ยน Runtime.

## 7. Test Contract Repair

**TEST_CONTRACT_REPAIRED_READY_FOR_OWNER_REVIEW** ภายใต้ Owner approval สำหรับ Test-first continuation. ใช้ R35 detached Candidate เดิมและคงผล §1–6 เป็นหลักฐานของรอบก่อน. รอบนี้แก้เฉพาะ [ชุดทดสอบ S1](../tests/test_thai_pilot_r36_s1.py), [fixture ของ S1](../tests/thai_pilot_r36_s1_oracle.py) และรายงานนี้. Oracle ของ Core Matrix, Runtime และ Expected Results เดิมยังตรงก่อนรอบนี้.

### Oracle และ Matrix

- **G01–G09, T01–T02** ตรวจทั้ง `requested_role=None` และ `requested_roles=()` บน Frame บอกเล่า เพิ่ม mutation control ที่เสียบ `VALUE` แล้ว assertion ต้องปฏิเสธ. คง exact reply จาก oracle ที่ integration test. P01 ตรวจสาระในคำตอบคู่กับ Frame และที่มาของหลักฐาน จึงตรวจ realization แยกจากข้อความเฉพาะประโยค.
- **P01** `assert_plan()` ตรวจ Frame เจ้าของและ `Plan.basis` ที่ชี้ subject, grounded quality sense, attachment, polarity และ clause attribution ตรวจ NEG ที่ operand จริงใน lexical path เดียวกัน. Probe เฉพาะตัวตรวจผ่าน 2 typed test fixtures และปฏิเสธ arbitrary basis หรือการลบ source key ทีละตัว 16/16, Exit 0. นี่เป็นหลักฐานของตัวตรวจใน Tests. Representation ที่เสนอใช้ strings ใน `Plan.basis` เดิม เช่น `assessment.evidence_refs.quality`, `frame.polarity` หรือ `assessment.modifier_polarity` และ `owner.acts` ซึ่งต้อง resolve ได้กับ selected owner. ขอ Owner ตรึงชื่อหรือตกลงตัวแปลงก่อนเชื่อม Runtime.
- **B01/B03** B01 ตรวจ `VALUE` ทั้งรูปเดี่ยวและ tuple พร้อม grounded `POLAR` หรือ `WH_ACTOR` ใน selected path และ evidence ของ Frame. B03 ตรวจ source/target ของ relation, ขอบและ scope ของทั้งสอง clause, marker ที่เป็นหลักฐานของ relation และลำดับ evidence ใน Frame เจ้าของ. ผ่าน 3/3 และ 2/2 subtests ตามลำดับ.
- **P02** ตรวจ complete write กับ flush ผ่าน receipt จริงและ ticket ID. เมื่อ short write หรือ flush error ไม่มี success receipt และ projected next-turn context ไม่อ้าง ticket ที่ล้มเหลว ตรวจ bytes, status, context และ Memory แยกกัน. ทั้ง 9 subtests ผ่าน assertions ด้าน delivery, receipt, context และ Memory ก่อนเข้า S1 semantic assertion ซึ่งยัง RED. Positive Planner control ของ bare role-negative ผ่าน และ legacy negative QUALITY probe ยังสูญเสียคำว่า «ไม่ดี».

| IDs | Mapping หลังซ่อม |
| --- | --- |
| G01–G09, T01–T02 | `GrammarMatrix` ตรวจ paths, typed Frame, public selection, contrasts, spaced equivalence และ declarative VALUE mutation. G08 outer-negation negative control อยู่ใน `LicensingAndScopeControls`. |
| L01–L03, T03–T04, B01–B05 | `LicensingAndScopeControls` ใช้ oracles เดิม โดยเพิ่ม binding/ownership assertions ที่ B01/B03. |
| A01 | S1 permutations กับ S1 same-span admission negative control และสอง R35 controls ที่ถึง proof arbitration จริง. |
| A02 | Early path cap เดิม, late graph cap บน F9 จริง, late path cap หลังรับ local ROLE แล้วพร้อมตรวจ retention. |
| A03 | Legacy SKILL/PERMISSION สลับลำดับ กับ F9 เดิม. |
| P01–P02 | `ArbitrationAndPublication` ตรวจ typed Frame และ realized semantics คู่กับ receipt, projected context และ Memory แยกชั้น. |
| R35 | Full Suite เดิมรันแยกบน Candidate. |
| S01–S03 | `SerializationMatrix` ตรวจ JSON projection และเตรียม typed reader assertions กับ invalid payloads. |

ครบ 30 IDs และ 33 methods ใน S1 suite รวม Exploratory. ไม่มีการเลื่อนผล skip หรือ partial coverage เป็น acceptance. [Final Test Matrix](../docs/thai-pilot-r36-s1-grammar-contract.md#final-test-matrix)

### A01 และ A02 หลัง admission

F9 ใช้ lexical และ graph Candidate ที่ Runtime สร้างและตรวจจริง. ตัวสังเกตสลับลำดับก่อนส่งให้ `_arbitrate_partial_acquisition()` เดิมและส่ง selected indices กลับตามตำแหน่งเดิม. ทั้งสองลำดับได้ `AMBIGUOUS/COMPLETE`, ไม่มี confirmed focus, Plan/sufficiency เท่าเดิม. ตรวจ identity ของ inferred head และ proof, ขอบ clause, `ACQUIRE/THEME/DIRECT` และ RAW/NFC. Negative control ใช้ A3b ที่มีสอง graph owners จากการค้นจริง แล้วแลก proof ที่มี evidence span เท่ากัน. Validator ปฏิเสธ Candidate ที่ยืมทั้งสองทิศ และ Arbitration รับเฉพาะเจ้าของเดิม.

S1 fixture ยังผ่านจุดสร้าง Candidate ไม่ครบ. การสังเกตหลัง guard ด้วย `_semantic_key()` ได้ PERSON 0 และ ROLE 1 ทั้งสองลำดับ. Same-span S1 control วางการสลับจาก `QUALITY` ไป `ADVICE` ก่อน validation แต่ R35 ยังสร้าง owner ตัวจริงของ `ผมดี` ไม่ได้. ผล R35 controls ใช้ยืนยันกลไกที่มีอยู่ ส่วน S1 post-admission invariants และผลปฏิเสธการยืม S1 proof ยังรอ Runtime ที่สร้าง typed reading ได้.

**Late cap บน F9 จริง** จำกัด `max_graph_steps=1`. `COMPOSITION` รับได้ 1 local lexical Candidate ตรงกับ owner ใน run ค้นครบ. จากนั้น `GRAPH.limit=True` คืน `ABSTAIN/INCOMPLETE`, selected และ confirmed Frame ว่าง. ตัวควบคุมนี้รักษาผล R35 เดิม.

**Late cap ของ A02** จัด lattice fixture ให้ path แรกประกอบเป็น bare ROLE ที่ปฏิเสธได้จริง แล้วให้ทางเลือกภายหลังชน `Budget(max_paths=2)`. พบการรับ local Candidate 1 ทางและพิกัด evidence ที่ตรวจได้ก่อน `EXACT.limit=True` หลัง 1 attempt. ผล `ABSTAIN/INCOMPLETE` พร้อม selected และ confirmed Frame ว่างผ่าน. Assertion สุดท้าย RED เพราะ diagnostics ของผลลัพธ์ไม่มี lexical edges ของ local Candidate ที่ผ่านแล้ว. เทสต์ยืนยันการคงหลักฐานในข้อมูล diagnostic โดยไม่มีการเผยแพร่ focus ที่ค้นไม่ครบ. [R35 search and admission](../experiments/thai_pilot/__init__.py#L431)

### Typed serialization interface สำหรับ Owner พิจารณา

จุดเชื่อมที่มีจริงคือ `interactive._json(result, turn=None)` สำหรับเขียน diagnostic record และตัวอ่าน JSONL gold ของ evaluator คนละ contract. ข้อเสนอ signature สำหรับ diagnostic read-back คือ `decode_diagnostic(payload: str, /, *, knowledge: KnowledgeBase) -> Analysis`. ชื่อ ตำแหน่ง และการผูกกับ test adapter ยังรอ Owner. Adapter ใน test suite รับ string ได้โดย bind snapshot ที่อนุมัติไว้ก่อนเรียก. ไม่มีการเพิ่ม decoder หรือเรียกผ่าน Terminal, Production หรือ Memory.

| Gate | ข้อเสนอการตรวจ |
| --- | --- |
| S01 legacy | รับ JSON จาก writer เดิมที่ไม่มี assessment marker/key คืน typed Frame ที่ไม่มี assessment และคง typed Candidate, Acts, relations, selected indices, evidence และ canonical wire keys. ใช้ pinned legacy payload เป็น positive control. |
| S02 S1 assessment | รับ marked record ที่มี assessment 1 รายการใน clause เจ้าของ. รักษา optional nulls, tuple spans, mapping, licensed sense, selected owner และ derived meaning. ตรวจ canonical encode–decode–encode และ replay Planner หลัง decode. |
| Evidence และ NEG | สร้าง TextView ใหม่จาก RAW และเทียบ NFC กับ mapping ใน record. ทุก ref เป็น int ที่ไม่ใช่ bool ใน frame เจ้าของ ภายใน Act/clause และ match edge kind, sense, canonical label, source และ span ใน path เดียวกัน. ตรวจ `NEG` อยู่หน้า quality ใน constituent เดียวสำหรับ negative quality และแยก parent role polarity จาก modifier polarity. |
| S03 invalid | คืน `ValueError` ก่อนคืน Analysis หาก marker/key ขัดกัน, explicit `assessment:null`, scope/operand ผิด, refs หรือ source ข้าม owner/clause, RAW/NFC/mapping ผิด, derived field ซ้ำ, selected index ผิด หรือ public Frame ต่างจาก selected owner. ยืนยัน valid record ผ่านก่อน mutate ทีละกรณี. ไม่มีผลข้างเคียงใน Planner, Publication หรือ Memory. ต้องเพิ่ม legacy pinned payload และ non-exact mapping fixtures ตอนผูก typed boundary. |

S01 writer ผ่าน 4/4. S02 writer 2/7 ผ่านเฉพาะ legacy และ 5/7 RED ก่อนสร้าง Frame. S01–S03 typed methods ยัง skip ทั้งสามรายการ. [Writer](../experiments/thai_pilot/interactive.py#L33) · [CR1 serialization](../docs/thai-pilot-r36-s1-grammar-contract.md#serialization-compatibility-contract)

### Exploratory ตามเจ็ดชั้น

คง lexical probe และแยก safety assertions จากข้อสรุปภาษา. ทุกแถวมี search `COMPLETE`. U คือ `UNSUPPORTED`, S คือ `SUPPORTED`. ไม่มี `PARTIAL` หรือ `AMBIGUOUS` ใน 12 อินพุตรอบนี้.

| Input และขอบ | Recognition | Licensing | Grammar | Arbitration | Planner | Publication | Memory |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ผมดีอะ · S1 | PERSON, ดี, PARTICLE | 2 grounded paths | 0 readings | U, 0 Frames | fallback | PUBLISHED | NO_CHANGE |
| ผมดี · S1 | PERSON, ดี | 2 grounded paths | 0 | U, 0 Frames | fallback | PUBLISHED | NO_CHANGE |
| ผม เป็นครูไม่ดี · S1 | SPACE, COPULA/SKILL, role, NEG, ดี | 4 grounded paths | 0 | U, 0 Frames | fallback | PUBLISHED | NO_CHANGE |
| ผมเปนครูไม่ดี · นอก S1 | เปน unknown [2,5) | 0 full paths | 0 | U, 0 Frames | fallback | PUBLISHED | NO_CHANGE |
| ไม่ดีเลย · นอก S1 | NEG, ดี, EMPHASIS | 2 grounded paths | 0, ขาด subject | U, 0 Frames | fallback | PUBLISHED | NO_CHANGE |
| ผมดีจ้า · S1 | PERSON, ดี, PARTICLE | 2 grounded paths | 0 | U, 0 Frames | fallback | PUBLISHED | NO_CHANGE |
| เขาไม่ดี · S1 | THIRD_PARTY, NEG, ดี | 2 grounded paths | 0 | U, 0 Frames | fallback | PUBLISHED | NO_CHANGE |
| ผมว่าเขาไม่ดี · นอก S1 | PERSON สองตำแหน่ง, CONTENT_LINK, NEG, ดี | 2 grounded paths | 0 attributed readings | U, 0 Frames | fallback | PUBLISHED | NO_CHANGE |
| ดีปะ · legacy fragment | ดี, POLAR | 2 grounded paths | 1 fragment act | S, selected [0], 0 Frames | CLARIFY_ASSESSMENT | PUBLISHED | NO_CHANGE |
| ผมเป็นครูไม่ · นอก S1 | PERSON, COPULA/SKILL, role, NEG | 2 grounded paths | 0, ขาด operand | U, 0 Frames | fallback | PUBLISHED | NO_CHANGE |
| ผมเปนครู · นอก S1 | เปน unknown [2,5) | 0 full paths | 0 | U, 0 Frames | fallback | PUBLISHED | NO_CHANGE |
| เขาพูดว่า "ผมดี" · นอก S1 | REPORT, QUOTE, PERSON, ดี | 2 grounded paths | 0 quoted readings | U, 0 Frames | fallback | PUBLISHED | NO_CHANGE |

ทั้ง 12 cases ผ่าน assertions ที่กำหนดสำหรับ Exploratory. ห้าอินพุตในขอบ construction S1 ยังไม่มี Frame บน R35. เครื่องหมาย PUBLISHED หมายถึงส่งแผนที่เกิดจริงสำเร็จเท่านั้น.

### RED, Regression และ Integrity รอบซ่อม

ใช้ invocation แบบ overlay จาก §3 และตรวจ imports ว่ามาจาก Candidate. **33 methods** ผ่าน 18, RED 12, skip 3, errors 0. **177 subtests** ผ่าน 108 และ RED 69. มี RED ระดับ method อีก 3 รายการจาก S1 same-span control ที่หยุดก่อนมี owner, A02 ที่ diagnostics สูญ local evidence และ Planner baseline probe ที่ไม่รักษา negative quality. Exit `1`. รอบร่างพบ assertion ตกจากการอ่าน scope บน `Anchor` ซึ่งเก็บ predicate/role เท่านั้น. แก้เทสต์ให้ตรวจ scope ที่ `proof.licenses()` และ Frame ตามซอร์ส. รอบส่งตรวจ unexpected failures 0.

`python3 -B -m scripts.run_tests` บน R35 ผ่าน 556/556 methods และ 2,610/2,610 subtests รวม Development Runner 12/12, Exit `0`. ครอบคลุม F3/F9/F10, A2/A3a/A3b, Counted Possession, Search Completeness, Memory และ Production regression เดิม. Fingerprints ของ Production/Pilot ตรง baseline. Candidate clean และ ledger, HEAD, tree, refs, index เดิม. Owner checkout คง 10 modified, 189 untracked และ 0 staged โดย bytes ที่เปลี่ยนจำกัดที่สามไฟล์ข้างต้น.

**Remaining gaps** S1 Arbitration บนคู่ที่ผ่าน typed admission ครบ, S1 proof-borrowing rejection จริง, A02 diagnostic retention, PQ/PR/PA และ publication จากความหมาย S1 จริง, typed serialization, pinned legacy wire oracle, non-exact mapping cases และการอนุมัติ `Plan.basis` representation. หยุดก่อน Runtime Implementation และส่ง Owner ตรวจผล Test-first.

## 8. Phase 1 · Grammar Composition

### 1. Candidate Identity

R35 reference อยู่ที่ `/private/var/folders/6p/8cx8_9294s10q4v934jqdn9h0000gn/T/task-022-r35-candidate.5QE25YBG` ผูกกับ commit `58cf97b7ed020d5b1ce97cb4dc7497b4a6d671a1` และ tree `24b66e6e9fc9c405d9510e919af6886012241b94` ตามหลักฐาน Candidate เดิม. Preflight และ closing ตรวจ 213 paths, 22 paths ใต้ `thai_ai/`, file modes และ SHA-256 ทุกไฟล์จาก Manifest ผ่าน. Ledger ตรง `53a334e571d44193fd8f83c9aac56f847ab218ac88a263115efd31ef8a6d2d22`. ยืนยันตัวตนรอบนี้ผ่านไฟล์และ Manifest โดยอาศัยหลักฐาน commit/tree จากรอบก่อน. ก่อนแก้ ไฟล์ใน Owner checkout ที่อยู่ใน Candidate inventory มี bytes ตรง Candidate ยกเว้นเอกสาร README, DESIGN และ AGENTS เดิมของ Owner. ใช้ Candidate สำหรับ RED และแก้ซอร์สที่อนุมัติใน Owner checkout หลัง preflight ผ่าน. [R35 Manifest](thai-pilot-r35-candidate-manifest.json)

### 2. Source Code Root Cause

`_front()` อ่าน PERSON เป็น actor และส่งต่อ concept โดยไม่ได้ประกอบ subject กับ quality. `_nominal()` มีทางลัดสำหรับ `NOUN QUALITY` และใช้ cursor/slot table สำหรับทางอื่น. `QUALITY` อยู่นอก `ENTITY_SLOTS` จึงหมดทางหลังอ่าน PERSON หรือ NEG. `COPULA` รับ `ROLE_NOUN` แบบ bare complement. `nominal_modifiers()` ใช้ `NOMINAL_PROPERTY` กับ argument ของชนิดที่กำหนด ส่วน `QUALITY` หลัง role head เหลือใน `cursor.rest` และทางอ่านถูกปฏิเสธ. Clause NEG ที่อยู่ก่อน copula เดิมจึงทำงาน ขณะที่ NEG ภายใน role complement ยังไม่มี operand ที่ Grammar ผูกได้. [Nominal composition](../experiments/thai_pilot/grammar.py#L518) · [Slot table](../experiments/thai_pilot/resources.py#L21) · [Nominal modifiers](../experiments/thai_pilot/phrases.py#L58)

### 3. Original Architecture

Lexical lattice ส่งทางอ่านที่มี sense และ RAW/NFC spans ไป Grammar. Cursor ผูก actor, operator และ argument ตามแต่ละ construction. Candidate เก็บ Frame/Act และ `analyze()` ผูก lexical path เจ้าของก่อน Arbitration. Positive noun quality และ bare role มี Frame เดิม และ spelling/graph reparses มี guard ของตนเอง.

### 4. New Composition Architecture

ใช้ cursor เดิมประกอบ grounded subject, `QUALITY` และ optional `NEG` เป็น predicate ของ clause หรือผูก quality เข้ากับ `COPULA ROLE_NOUN` เป็น complement. Clause NEG และ complement NEG มี binding แยกกันก่อนสร้าง Frame. เปิดเฉพาะทางเข้า clause ระดับบนสุดใน compositional Conversation Foundation. ส่ง Candidate ใหม่ควบคู่กับทางอ่านเดิม และให้กลไกเดิมผูก lexical path. ทางอ่านใหม่ใช้ typed edges จาก lattice เดิมโดยคงขอบเรื่องคำถาม คำอ้าง เงื่อนไข spelling และ graph proof. [Assessment construction](../experiments/thai_pilot/grammar.py#L451) · [Top-level admission](../experiments/thai_pilot/grammar.py#L1269)

### 5. Frame Schema and Evidence Ownership

`AssessedFrame` เป็น `Frame` ที่เก็บ immutable `QualityAssessment` และ refs ไปยัง evidence tuple ของ Candidate เดียวกัน. Legacy `Frame.assessment` อ่านได้เป็น `None` และ writer เดิมยังละ key ดังกล่าวใน legacy wire. Role holder ใช้ `actor`, role label ใช้ `object`, ส่วนผู้ถูกประเมินใน person-quality ใช้ `assessment.person`. Attribution อาศัย direct `STATE` Act ของ clause โดยไม่เติมผู้กล่าวซ้ำใน payload. ตัวอย่างจริงใช้ span ครึ่งเปิด และ RAW/NFC ตรงกันทุกช่วงในตาราง. [Typed members](../experiments/thai_pilot/model.py#L53)

| Input | Frame และ scope ของ NEG | Evidence จาก selected path |
| --- | --- | --- |
| ผมไม่ดี | `ATTRIBUTE/QUALITY`, `actor=None`, `object=None`, assessment person `SPEAKER`, clause `NEGATIVE/PREDICATE`, modifier polarity `None` | subject [0,2), NEG [2,5), quality `s.127` [5,7) |
| ผมเป็นครูไม่ดี | `ATTRIBUTE/ROLE`, holder `SPEAKER`, role ครู, clause `POSITIVE`, attachment `ROLE_COMPLEMENT`, modifier `NEGATIVE` | subject [0,2), copula [2,6), role [6,9), modifier NEG [9,12), quality `s.127` [12,14) |
| ผมไม่เป็นครู | Legacy `ATTRIBUTE/ROLE`, holder `SPEAKER`, role ครู, clause `NEGATIVE/PREDICATE` | subject [0,2), clause NEG [2,5), copula [5,9), role [9,12) |
| หนังสือไม่ดี | `ATTRIBUTE/QUALITY`, target หนังสือ, clause `NEGATIVE/PREDICATE`, attachment `CLAUSE_PREDICATE` | subject [0,7), NEG [7,10), quality `s.127` [10,12) |

### 6. Files Changed

Runtime เฉพาะ `experiments/thai_pilot/grammar.py` และ `experiments/thai_pilot/model.py`. เพิ่ม [Phase 1 transfer tests](../tests/test_thai_pilot_r36_s1_phase1.py). อัปเดต [DESIGN](../DESIGN.md#57-thai-pilot-report-integration--การส่งหลักฐานถึงคำตอบ) และส่วนนี้ในรายงานเดิม. Frozen S1 assertions และ fixture เดิม, Expected Results R35 A–E 24 แถว, Candidate และทรัพยากรตรง SHA-256 ก่อนเริ่มงาน.

### 7. Test-first RED Evidence

รัน `python3 -B -` จาก Candidate กับ overlay Test Contract Repair ก่อนแก้ Runtime. 33 methods ผ่าน 18, fail 12, errors 0, skip 3, subtests ผ่าน 108 และ fail 69, Exit `1`. Direct Grammar `test_licensed_paths_compose_typed_frames` มี 17 failures จาก grounded paths ที่ไม่ประกอบ Frame. S1 public result, P01/P02 และ S02 ยังติด Frame dependency. A02 retention และ legacy negative-quality Planner probe มี RED แยกอยู่แล้ว. เพิ่ม transfer test ก่อนแก้ Runtime และรันแยก ได้ 9 methods ผ่าน 2, fail 7, errors/skips 0, subtests ผ่าน 17 และ fail 12, Exit `1`. Failure อยู่ที่การประกอบและเส้นทางที่ต้องมี assessment ใน `test_quality_transfer_across_subjects_and_polarity`, `test_quality_attaches_inside_role_complement_across_role_nouns`, `test_clausal_and_complement_negation_have_different_owners`, `test_colloquial_particles_and_spacing_preserve_assessment`, `test_role_particle_variants_use_the_same_modifier_scope`, `test_competitor_order_preserves_licensed_frame_and_its_path` และ positive arm ของ `test_assessment_requires_a_grounded_quality_on_this_path`.

### 8. Phase 1 Test Results

| ชุดตรวจหลังแก้บน Owner checkout · CPython 3.14.8 | Methods | Subtests | Exit |
| --- | --- | --- | --- |
| Transfer module | 9 ผ่าน, 0 fail/error/skip | 32 ผ่าน, 0 fail | `0` |
| Frozen S1 · รัน GrammarMatrix เฉพาะ 5 methods ด้าน Grammar และ evidence | 5 ผ่าน, 0 fail/error/skip | 57 ผ่าน รวม direct Grammar 24/24 และ 17 อินพุตที่เดิม RED | `0` |
| Frozen S1 Test Contract Repair ทั้งชุด | 21 ผ่าน, 9 fail, 0 errors, 3 skip จาก decoder เดิม | 133 ผ่าน, 44 fail | `1` |

Frozen S1 GrammarMatrix มี 5 methods ผ่านและ integration method 1 ยัง RED ที่ Planner. S02 wire projection ผ่านครบ 7 subtests และ S01 legacy projection ผ่าน. A01 ทั้งสองคู่และสองลำดับเข้าสู่ผล `AMBIGUOUS/COMPLETE` โดยไม่มี confirmed focus Frame ก่อนชน Plan assertion. ผล RED ที่เหลือคือ admission/retention โดยตรงสอง methods, Planner/realization และการทดสอบ integration ที่เดินถึง Planner แล้ว. ผล Grammar ไม่เปลี่ยน test oracles หรือ skip policy.

### 9. R35 Regression Results

ใช้ `unittest` อ่านรายการ test modules จาก R35 Manifest และรันบนซอร์ส Phase 1 พร้อม guard ป้องกัน process launch ที่เป็น Git และ external network. ค้นพบ 556 methods ใน 59 modules. ชุดที่รันโดยไม่ใช้ Git ผ่าน **544/544 methods, 2,605/2,605 subtests**, failures/errors/skips 0, Exit `0`. ครอบคลุม frozen F3/F9/F10, A2/A3a/A3b, counted possession, search budget, Session, Publication และ Memory.

Full Suite Phase 1 ยัง `NOT TESTED` สำหรับ Development Runner 12 methods. ทดลองจำแนก 2 report methods แยกจาก 10 runner methods แล้วพบว่าทั้งสองสืบทอด setup ที่เรียก Git ด้วย. Guard หยุดทั้งสองก่อน launch ในรอบ 546 methods ซึ่งได้ 544 ผ่าน, 2 guard failures, Exit `1`. ไม่มี Git process ถูกเรียก. ผล 556/556 และ 2,610/2,610 ใน §4 เป็นหลักฐานของ R35 เดิม.

### 10. Generalization Results

Transfer แยกจาก frozen oracle ครอบคลุม PERSON และ NOUN, บวก/ลบ, role noun ครู/นักเรียน/นักศึกษา, NEG ก่อน copula เทียบ NEG ภายใน complement, การคงความหมายเมื่อเพิ่ม space หรือ particle และการกลับลำดับ lexical paths ที่มี `QUALITY/ADVICE` กับ `COPULA/SKILL`. ทั้งสองลำดับเก็บ Frame และ evidence จากทางที่ licensed. Direct controls ปฏิเสธ quality edge ที่เปลี่ยนเป็น `LEXICAL_ONLY`, `ASSOCIATED_ONLY` หรือเป็น spelling edit. Transfer ข้ามหลาย grounded quality senses ยังไม่มีหลักฐาน เพราะ snapshot มี `ดี` เป็น grounded quality sense ที่ใช้ในกลุ่มนี้. [Transfer tests](../tests/test_thai_pilot_r36_s1_phase1.py)

### 11. Human Language Exploratory Results

| ข้อความ | ผลจริงของ Phase 1 |
| --- | --- |
| ผมดีอะ | SUPPORTED/COMPLETE · Q ของ SPEAKER บวก |
| เขาไม่ดีนะ | SUPPORTED/COMPLETE · Q ของ THIRD_PARTY ลบที่ clause |
| ผมเป็นครูดีครับ | SUPPORTED/COMPLETE · ROLE ครู และ modifier บวก |
| ผมเป็นครูไม่ดีจ้า | SUPPORTED/COMPLETE · ROLE ครู บวกที่ clause ลบที่ modifier |
| ไม่ดีเลย | UNSUPPORTED/COMPLETE · ไม่มี subject ที่ผูกได้ |
| ผม เป็นครูดี | SUPPORTED/COMPLETE · ROLE ครู มี modifier บวกและ copula span [3,7) |
| ผมเปนครู | UNSUPPORTED/COMPLETE · เปน unknown [2,5) |
| หนังสือ ดี | SUPPORTED/COMPLETE · legacy noun quality, quality span [8,10) |
| ผมดีปะ | UNSUPPORTED/COMPLETE · ทางถามอยู่นอกขอบ S1 |

ตรวจ Exploratory เดิมทั้ง 12 เพิ่มด้วย standalone และ opt-in sink. อินพุตในขอบ S1 เดิมห้ารายการมี Frame ใหม่. ตัวควบคุม `ดีปะ` คง fragment clarification และ 6 รายการที่เหลือยัง unsupported. ตรวจ sink bytes และ store identity แยกจากผลความหมาย. Fallback และ Phase 1 Plan ที่ยังไม่ตรง PQ/PR/PA สามารถเผยแพร่สำเร็จตาม lifecycle เดิม.

### 12. Production Isolation

Import probe ของ `run_chat`, `thai_ai.conversation` และ `thai_ai.session` ผ่าน Exit `0` โดยไม่มี Pilot modules ถูก import. Production fingerprint `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26` ตรง baseline. Pilot fingerprint หลังแก้ `b6f51bb441b236a1aba8133cdbdf63bfc29d9e8b7cb6b9e7f316e17ece2e76bd`. เปรียบเทียบ source, tests เดิมและ resources ของ Candidate inventory ตาม SHA-256. ตรวจส่วนติดตั้งใน README และแผนภาพ Mermaid เทียบเส้นทางจริงจาก source โดยไม่ได้ render ใหม่.

### 13. Remaining Risks

Test control สามารถใส่ QUALITY assessment ของ path อื่นเข้าทาง admission โดยตรงแล้ว guard เดิมยังรับ. Grammar ปกติสร้าง refs จาก cursor ของตนเอง แต่ Phase 2 ต้องยืนยันความเป็นเจ้าของที่ขอบตรวจ Candidate. Required-stage cap ยังล้าง diagnostics ของ local candidate ที่ผ่านแล้ว. Planner เดิมยังไม่ใช้ assessment จึงอาจตอบเพียงบทบาท หรือใช้ข้อความปฏิเสธทั่วไป. `COVERING`/ `UNAVAILABLE` ที่ typed decoder, Remote CI, Linux/Windows และ Live Terminal ยัง `NOT TESTED` รอบนี้.

### 14. Deferred Work

- **Phase 2** ตรวจ typed Candidate admission และ semantic comparison โดยคง evidence ต่อทาง รวม incomplete-search diagnostics.
- **Phase 3** Planner/Realizer และแผนชี้แจง รวม provenance agreement กับ Owner.
- **Phase 4** Typed decoder, valid/invalid round-trip และ public/owner consistency. Full Suite Phase 1 รวม Git-dependent Development Runner ยังรอ Owner gate.

### 15. Final Verdict

**Phase 1 Grammar PASS · Downstream NOT YET IMPLEMENTED.** ผล 44 failing subtests ใน frozen S1 ยังแสดงตามจริง. Unexpected Runtime failures ในขอบที่รัน 0. การทดลองรันสอง report methods ติด guard ตาม §9. งานรอ Owner ตรวจรับก่อนขยาย scope หรือบันทึก Merge.
