# TASK-022 · P0 Non-Frozen Fixture Separation & Test Integrity Closure

**`P0_NONFROZEN_AUTHORITY_FIXTURES_READY_FOR_OWNER_REVIEW`** · `feat/v0.1-contextual-conversation`

เพิ่มชุดทดสอบ Predicate Authority, Argument Evidence, Source Coverage และ owner-bound proof จาก bundled knowledge จริง. Frozen S2 และ P0 สามชุดเดิมตรวจรักษาทุกไบต์. ส่ง Test Foundation ให้ Owner และ ChatGPT ตรวจรับก่อน Runtime Implementation. [Behavioral Contract](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#non-frozen-authority-fixtures) · [Test Matrix Delta](../docs/thai-pilot-r36-s2-p0-fragment-test-matrix.md#non-frozen-fixture-delta)

## Frozen S2 Integrity

ตรวจ SHA-256 ก่อนและหลังของ S2 executable modules 9 ไฟล์และ Frozen Contract/Matrix 4 ไฟล์. ทุกไฟล์ตรงกัน รวม IDs, fixtures, expected results, assertions และ `[9,12)`. รัน 9 modules แยกด้วย guarded `unittest` ผ่าน **91/91 methods และ 402/402 subtests**, Exit `0`, Errors 0, Skips 0. Proposed Diff จากรอบก่อนเก็บในประวัติและไม่ได้ใช้กับ Frozen Files. [Frozen ownership fixture](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L20) · [Frozen S2-N06](../tests/test_thai_pilot_r36_s2_phase1.py#L547)

NF-F01 ใช้ TextView «เขาไม่ดี.ซซซ» โดยตรง. RAW/NFC ตรงกัน พิกัดจุด `[8,9)` และ «ซซซ» `[9,12)` เป็น EXACT. เทสต์นี้มี 2 coordinate controls และไม่มี Candidate หรือ Role. ชุดใหม่ไม่ import Frozen helpers. ผล Frozen S2 เป็นหลักฐาน compatibility ของ Runtime ปัจจุบัน. [New test module](../tests/test_thai_pilot_r36_s2_p0_nonfrozen_fixtures.py)

## Non-Frozen Fixture Design

NF-A01 ใช้ `analyze()` และ foundation snapshot จริง. ตัวอย่าง focus-first มี trim สอง code points ทำให้ RAW offsets เท่ากับ NFC +2 ในตาราง. อีกทิศตรวจจริงกับ TextView ของ Analysis ของตน. ทั้งหกแขนได้ `PARTIAL/COMPLETE`, owned Relation/Acts และ Realizer 1 ครั้ง. «ปุ้ม» คง headless unresolved. [Project lexicon](../experiments/thai_pilot/project_lexicon.jsonl) · [Foundation snapshot](../experiments/thai_pilot/knowledge_r17.py#L128)

| Role | Actor และ predicate authority · NFC spans | Argument, aspect และ construction |
| --- | --- | --- |
| DESTINATION | «ผม» `[14,16)`; «ไป» `[16,18)`, grounded `MOVE/s.129` | «ปุ้» `[18,21)` + «ม» `[21,22)`; «มา» `[23,25)`, `ASPECT/s.065`; ไม่มี origin cue |
| ORIGIN | «ฉัน» `[14,17)`; «มา» `[17,19)`, grounded `MOVE/s.130`; «จาก» `[19,22)`, `s.131` | «ปุ้» `[22,25)` + «ม» `[25,26)`; «แล้ว» `[26,30)`, `ASPECT/s.066`; origin cue ผูกกับ source slot |
| THEME | «ผม» `[14,16)`; «อ่าน» `[16,20)`, grounded `VERB/READ/s.025` และ READ complements | «ปุ้» `[20,23)` + «ม» `[23,24)`; «มา» `[24,26)`, `ASPECT/s.065`; verb-argument construction |

จุด `[10,11)` เป็น cue ของ `DISCOURSE_BOUNDARY/INDEPENDENT 0→1`. Fixture ทวน head Entry กับ snapshot จริง, Reference/argument กับ lexical instances ใน owner, และ B1 proof กับทะเบียนของ Analysis. Snapshot identity ที่ตรวจจาก **ผล resolve ของ proof** แยกจากการตรวจต้นทางของ fixture.

| Provenance | ขอบหลักฐาน |
| --- | --- |
| `PUBLIC_PIPELINE` | Public parse ด้วย bundled snapshot และ resource-only control. Spy ตรวจการเรียก Realizer โดยใช้ implementation จริง |
| `REAL_LEXICAL_INJECTED` | Shared PARTIAL ใช้ Grammar และ registration จริงบน Analysis เดียวกัน. Test seam จัด selected set เพื่อทวน owner. Native arbitration ของ control เก็บ representative และ equivalent owner |
| `SYNTHETIC_TYPED_FIXTURE` | Coordinate known-answer เท่านั้น |
| `MUTATED_EVIDENCE` | เปลี่ยน record, lexical edge, origin หรือ proposal ตาม test ID. Wrapper สังเกตผล `_registered_reading` จริงก่อน Arbitration |

## Predicate Authority, Argument Evidence และ Root Cause Mapping

| ข้อกำหนดและ Test IDs | ผลที่ตรวจจริงและต้นเหตุ |
| --- | --- |
| Predicate ตรง Role และเป็นของ Candidate · NF-A02/A03 | B1 ยังรับการสลับ Role, predicate ที่กลายเป็น UNKNOWN และ equal-valued Lexeme จากอีก Analysis ใน snapshot เดียวกัน. Grammar รู้ head/path ตอน parse. B1 ยังตรวจเฉพาะ fragment shape, relation และ Reference evidence |
| Owned and complete argument · NF-A04 | Foreign direct spans และ empty direct evidence ถูกปฏิเสธอย่างละ 12 แขน. Foreign nested constituents และ nonempty argument ที่ถูกตัดยังผ่านอย่างละ 12 แขน. Nominal validator ตรวจชนิดข้อมูล ส่วน B1 ทวน direct pieces ของ Reference โดยยังขาด ownership/coverage ของ argument slice |
| Foreign Candidate/Relation · NF-A05 | Public owner, foreign Frame, endpoint Act และ Relation contrasts ผ่าน 8/8 แขน. Guard ปัจจุบันปฏิเสธ proposal records ต่างเจ้าของในขอบนี้ |
| Missing Snapshot Binding · NF-A06 | Public owner ให้ proof 3/3. Re-register record เดิมกับ `AnalysisOrigin` ที่มีเฉพาะ view/turn ยังผ่าน intake 3/3, B1 3/3 และเรียก Realizer ที่ forced handoff 3/3. Origin/owner ปัจจุบันยังไม่มี snapshot authority ให้ทวน |
| Whole-source coverage · NF-C15/C16 | ลบ unknown ทั้งหมดใน C15 แล้วตก gate. Gap และ truncation ยังผ่าน. OOV tail นอก Act ผ่าน registration ทั้ง AB/BA. Containment และ overlap ยังไม่ตรวจ source inventory ทั้ง TextView |
| Missing trace · NF-R06/R03 | Compile และ Grammar ใช้ knowledge จริง. Resolver ยังขาด fragment paths ของ snapshot, predicate, license, valency, complements และ Reference |

[Grammar authority](../experiments/thai_pilot/grammar.py#L1022) · [B1 fragment checks](../experiments/thai_pilot/assessment_binding.py#L352) · [Nominal validation](../experiments/thai_pilot/model.py#L187) · [Origin and owner](../experiments/thai_pilot/source_binding.py#L12)

## Knowledge Snapshot Trace

Resource A คือ foundation snapshot SHA-256 `223b877970e46fd36ba1eeae69c16b4f3c963541472bef5a7d8c67cb3a59bbc4`. Resource B ถอนเฉพาะ READ complement records 7 แถวใน RAM แล้ว compile ได้ SHA-256 `6579bdbf7bbf6bd4479b14d5c9794f1fbc35c90f4499ad6bd06fdee3b3c1f787`. READ/s.025 ยัง grounded, Entry value และ valency `("ACTOR", "THEME")` เท่ากัน. Active ให้ THEME ที่ unresolved. Inactive เป็น UNSUPPORTED ทั้งที่มี lexical edge ของ «อ่าน». Public controls ผ่าน 8/8 จากสองลำดับ clause และสองลำดับ snapshot.

หลังประเมิน inactive ซ้ำ เทสต์ทวนว่า proof จาก active ยังคง owner เดิม และขอ six diagnostic paths จาก proof จริง. Trace ขาดทั้งหกใน 4/4 แขน จึงเป็น Behavioral RED. R03 เดิมคง Expected RED ระดับ method. Harness ไม่มี mock binding. [Snapshot Binding Contract](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#knowledge-snapshot-binding)

## Candidate A/B และ B/A

คู่เปรียบเทียบใช้ TextView เดียวกันและตรวจผลของ registration ก่อน ranking. จาก 58 arms ที่สลับ invalid competitor ได้ **18 PASS / 40 RED**. Foreign direct Evidence, missing argument, foreign Relation และ whole-unknown deletion controls ตัด B และเลือก A ได้. Wrong Role, missing/borrowed predicate, foreign nested evidence, incomplete argument, gap/truncation และ unassigned tail ยังมี B ที่ผ่าน intake. ตัวเลขนี้เป็นส่วนย่อยของ Delta.

Shared PARTIAL แยกอีก 4/4 PASS. ทั้งสอง owner มาจาก real Grammar path ใน Analysis เดียวกัน. เมื่อให้ทั้งสองอยู่ใน selected set ของ handoff แล้วสลับ AB/BA พร้อมตรึง primary ทีละ owner, proof หลักคง Frame ของ primary, proof peer ย้อน Relation ของตน และ Realizer เรียก 1 ครั้ง. [Tests](../tests/test_thai_pilot_r36_s2_p0_nonfrozen_fixtures.py)

## Partial Understanding Controls

NF-C15 ตรวจ NFC spans, lexical path, RAW trim และ unknown เทียบกับ proof ของ focus. OOV ก่อนและหลัง focus คง `PARTIAL` ใน valid controls. Probe ของ gap พบ unknown เต็ม `[14,26)` ถูกแทนด้วย `[14,20) ∪ [23,26)` เมื่อ fragment ตามหลัง focus และ `[0,12)` ถูกแทนด้วย `[0,6) ∪ [9,12)` เมื่อมาก่อน. Record ที่สูญ content ชนะ AB และ BA. Probe Exit 0 และยืนยันว่า rank ใช้ความยาว unknown หลัง Candidate ผ่าน intake.

NF-C16 รับ whitespace และ non-operand `!` แยกจากจุด boundary. `?` งด assertion. Candidate ที่ยังมี lexical tail SPACE + UNKNOWN แต่วาง UNKNOWN ไว้นอกทุก Act และละจาก coverage ยังผ่าน intake. Whole-source contract แยก `GROUNDED_LEXICAL`, `UNKNOWN / UNRESOLVED`, `BOUNDARY`, `WHITESPACE` และ `PUNCTUATION`. Valid coverage ให้ independent focus ตอบได้ขณะที่ nominal ยังไม่ทราบค่า. [Coverage Contract](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#source-coverage-model) · [Arbitration](../experiments/thai_pilot/__init__.py#L675)

## Test Matrix Delta

CPython 3.14.8 / Darwin arm64. รัน `python3 -B -` กับ guarded `unittest` ที่นับ methods/subtests แยก. Guard ปิด subprocess, network, file writes และ private paths. Delta รันซ้ำได้ด้วย `python3 -B -m unittest -q tests.test_thai_pilot_r36_s2_p0_nonfrozen_fixtures`.

| Test | PASS / RED subtests | ขอบ |
| --- | ---: | --- |
| NF-F01 | 2 / 0 | Coordinate only |
| NF-A01 | 6 / 0 | Bundled public controls |
| NF-A02 | 0 / 12 | Role relabel |
| NF-A03 | 0 / 24 | Missing/foreign predicate |
| NF-A04 | 24 / 24 | Direct/nested argument ownership and completeness |
| NF-A05 | 8 / 0 | Foreign Frame/Act/Relation |
| NF-A06 | 3 / 9 | Actual owner เทียบ origin ที่ไม่ผูก snapshot |
| NF-H01 | 5 / 0 | Registered equivalents และ Shared PARTIAL |
| NF-R06 | 8 / 4 | Real complement transfer กับ missing trace |
| NF-C15 | 10 / 16 | OOV, gap, truncation, deletion |
| NF-C16 | 2 / 2 | Punctuation controls และ unassigned tail |

Expectation ตรึงก่อนรัน. รอบแรกได้ 68 PASS / 91 RED. เพิ่ม observation ที่ registration เพื่อแยกว่าข้อผิดพลาดเกิดก่อน ranking แล้วรันซ้ำได้ผลเท่าเดิม. Final Delta **11 methods · 4 ผ่าน, 7 มี RED, 159 subtests · 68 ผ่าน, 91 RED, Fixture Errors 0, Test Errors 0, Skips/Blocked 0, Exit 1**. [Oracles](../docs/thai-pilot-r36-s2-p0-fragment-test-matrix.md#non-frozen-fixture-delta)

## Regression Baseline

| กลุ่ม | Methods | Subtests PASS / RED | Exit |
| --- | --- | ---: | ---: |
| P0 เดิม | 19 · 7 ผ่าน, 12 มี RED | 42 / 78 | 1 |
| Contract Repair Delta | 11 · 3 ผ่าน, 8 มี RED รวม R03 ระดับ method | 37 / 41 | 1 |
| Contract Closure | 6 · 3 ผ่าน, 3 มี RED | 20 / 18 | 1 |
| Broad Regression แยก P0 ทั้งสี่ modules | 441 · 430 ผ่าน, RED เดิม 8, skips เดิม 3 | 1,859 / 26 | 1 |
| Frozen S2 แยก 9 modules | 91/91 ผ่าน | 402 / 0 | 0 |

ทุกกลุ่มมี Errors 0. Broad ใช้ selection เดิม ยกเว้นแยก Delta ใหม่. FGI-L01 2, FGI-L02 6, FGI-C01 4, FGI-M01 2, FGI-O01 2, FGI-A01 8 และ FGI-P01 2 failing subtests; Frozen S1-A02 เป็น baseline RED ระดับ method. S01–S03 คง typed decoder skips 3. [Baseline method mapping](thai-pilot-r36-s2-p0-contract-repair.md#regression-baseline-mapping)

## Remaining Risks

Frozen S2 ยังคงตรวจ compatibility ของ fixture เดิมกับ Runtime ปัจจุบัน. ผลผ่านให้หลักฐานตาม oracle เดิม. ก่อนอนุมัติ Runtime ให้ Owner กับ ChatGPT ตรวจผลของ strict P0 gate ต่อ legacy Frozen call sites แยกจาก authority fixtures ใหม่. หลักฐาน transfer ครอบคลุม bundled senses และ construction ที่ระบุ. Held-out, Human Surface Evaluation, Phase 2, Linux/Windows และ Remote CI ยัง `NOT_TESTED`. Owner Full Suite มี Development Runner ที่อ่าน Git จึงอยู่ใน owner gate.

## SHA-256 Change Integrity

- **Change inventory** · `python3 -B -` เทียบ path, mode, SHA-256 หรือ symlink target ก่อน/หลัง Exit `0`. จาก 334 รายการเดิม มี 331 รายการตรงกัน รวม Runtime, Production, Knowledge Resources, พาธเทสต์เดิมทั้งหมด, dependency pins, datasets, CI และ README. Protected manifest SHA-256 `06b5fd1be5244af3cf01b5be2f11b26ffec0171a1d2577897f84035d2fb623e1`. แก้ DESIGN, non-Frozen P0 Contract/Matrix และเพิ่มเฉพาะ Delta test module กับรายงานนี้. ไม่มีไฟล์เดิมถูกลบ. ย้อนเฉพาะดัชนีและบันทึกที่เพิ่มใน DESIGN ได้ SHA-256 ตรงฉบับก่อนงาน.
- **Test-first freeze** · Contract SHA-256 `3592b2da4d4fc68ea960201e4642bcfe8cf1067adaa053f0ee876121dc49f80d`; Matrix `57defaa42ae9eb6f9bb83a677046deda9c752852aedabf799f95da86de6c112d`; Delta module รอบสุดท้าย `5c889802a478f25521d1650c05b6ee2121e2cddb3cc43621a9ccca7a7abb4da4`.
- **Closing Gate** · `python3 -B -` ตรวจเอกสาร 14 ไฟล์, 638 ลิงก์ (590 local targets/anchors), UTF-8, fences, trailing whitespace 0, Bash syntax 3 blocks, Python AST 4 ไฟล์ และ Mermaid 9 แผนภาพ / 118 ลูกศรแบบ static, Exit `0`. เทียบเส้นทางและป้ายสถานะกับ Runtime เดิม. README Python examples 3 รายการและ independent clause ทั้งสองทิศผ่าน Exit `0`. `python3.14 --version` ได้ 3.14.8. `./.venv/bin/python -B -m pip check` ได้ `No broken requirements found`, Exit `0`.

Frozen S2 manifest SHA-256 ก่อนและหลังเท่ากันที่ `4a38efec9fdfd47cfb5f75b2be0f48e81770838f42805c1521b34e2749eb45f8`.

| Frozen file | SHA-256 ก่อน = หลัง |
| --- | --- |
| `docs/thai-pilot-r36-s2-contract.md` | `b3021e9f5c6d3a08c14051015751410b624a4b3a781ae9d5861161de3eeb4b8a` |
| `docs/thai-pilot-r36-s2-grammar-composition-contract.md` | `442bf2f5783b74064aa670b8cf67177caa539a72ec064fe47101ab69fe43a63d` |
| `docs/thai-pilot-r36-s2-grammar-composition-test-matrix.md` | `80f0ce4b847eec3e1fadeb8613e95aecba885bfe2a8b8276d6defe022003e82c` |
| `docs/thai-pilot-r36-s2-test-matrix.md` | `d57ebdca39d3f1965b2d7b65b96b3b7b3e79247af062f093f6d708eb1fb44fc4` |
| `tests/test_thai_pilot_r36_s2_cache_nested.py` | `b92ff6f4a68815a3e8e3ee79fc1fb02f0f6dc563d4a478521fa2de90efe84335` |
| `tests/test_thai_pilot_r36_s2_evidence_repair.py` | `429c60fbf5693b401e221cae56fe2ad767af202fca89e6683ccd388a2b6b4b5c` |
| `tests/test_thai_pilot_r36_s2_final_integrity.py` | `7d3b01faa991051a921c2270d786a6188a9021eb188adb65cf26f450952b3cea` |
| `tests/test_thai_pilot_r36_s2_grammar_composition.py` | `301ff6eb3e3d8b212483e62358c8e0412ab5a0a831efc4b3062e5fb84e75148e` |
| `tests/test_thai_pilot_r36_s2_milestone2.py` | `5cb7c0a38fbbf6a9695b489db14df2da7861905129bdf69536352b3ab51fc054` |
| `tests/test_thai_pilot_r36_s2_milestone3.py` | `a6d3562e7b3ad8c87c1467369d3f335ce8cb7c85fc004d7065e8b9815b62aaf9` |
| `tests/test_thai_pilot_r36_s2_partial_multiframe.py` | `3e2a1be3160c1430d0171e1a46a60b07ecd08843e2f601d70445fa2dd6b6c7bf` |
| `tests/test_thai_pilot_r36_s2_phase1.py` | `4b86f9cf7c9e61b29cecb2231ae39e1fed3436dcee040d5764868096e924baba` |
| `tests/test_thai_pilot_r36_s2_shared_partial_ownership.py` | `c37484a5d5c98422816ef03c63fcc3004f96454491f4299cdfb73da8f4eedf6d` |

