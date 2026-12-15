# TASK-022 · P0 Fragment Authority & Source Coverage Test-first Results

**`P0_FRAGMENT_AUTHORITY_AND_COVERAGE_CONTRACT_READY_FOR_OWNER_REVIEW`** · `feat/v0.1-contextual-conversation` · 2026-12-07

ขอบตรวจคือ typed independent assessment กับ `PARTIAL_ARGUMENT` ใน Experimental Thai Pilot. งานต่อยอดจาก P0 ใน Foundation Integrity Audit โดยตรึงสิทธิ์ของ Role, Source Coverage, RAW/NFC, boundary และ handoff แยกราย owner. เกณฑ์และที่มาของแต่ละเทสต์อยู่ใน Matrix. [Foundation Audit](thai-pilot-foundation-integrity-test-first.md) · [Behavioral Contract](../docs/thai-pilot-r36-s2-p0-fragment-contract.md) · [Test-first Matrix](../docs/thai-pilot-r36-s2-p0-fragment-test-matrix.md)

## ผล Test-first

CPython 3.14.8 · Darwin arm64 · Unicode 16.0.0. ใช้ `python3 -B -` กับ `unittest.loadTestsFromName("tests.test_thai_pilot_r36_s2_p0_fragment_contract")` และ `TextTestResult` นับ methods/subtests. Audit guard ปิด subprocess, network, file writes และ private paths. รัน `python3 -B -m unittest -q tests.test_thai_pilot_r36_s2_p0_fragment_contract` ซ้ำได้ `Ran 19 tests` และ `FAILED (failures=78)`, Exit 1.

**Exit 1 · 19 methods** ผ่าน 7 methods และ 12 methods มี Behavioral RED. จาก 120 subtests มี **Behavioral RED 78**, **Positive Control PASS 15**, **Negative Control PASS 23** และ synthetic coordinate controls ผ่าน 4. Fixture Error 0, Test Error 0, Blocked Dependency 0, Skip 0 รอบส่งตรวจ. B1 มี 17 RED, intake/arbitration 51, handoff 10. การเรียก B1 ตรงกับการรัน pipeline เป็นคนละจุดตรวจของ mutation เดียวกัน.

| Provenance | PASS / RED | ขอบหลักฐาน |
| --- | ---: | --- |
| `PUBLIC_PIPELINE` | 16 / 0 | A01 ทั้งสาม Role, C02 spacing, C07 canonical reorder, R01 สองลำดับ snapshot. R01 ใช้ synthetic resource ใน RAM กับ compiled grounded evidence |
| `REAL_LEXICAL_INJECTED` | 3 / 0 | H01 ส่ง record จริงเข้าจุด intake/handoff, H03 สลับ owner ของ Shared PARTIAL |
| `SYNTHETIC_TYPED_FIXTURE` | 4 / 0 | C08 ตรวจ Evidence RAW/NFC ด้วย Unicode known answers |
| `MUTATED_EVIDENCE` | 19 / 78 | เปลี่ยน lexical evidence, role, cue, unknown, mapping หรือ projected record ตาม Matrix |

| Cases | PASS / RED | ผลที่สังเกต |
| --- | ---: | --- |
| A01, R01 | 14 / 0 | Public ยืนยัน independent assessment และ headless Role ตาม predicate ทั้งสองทิศ. เพิ่มเฉพาะ `THEME_REQUIRED` ใน compiled test resource ได้ THEME ทั้งสี่แขนที่มี license. อีกสี่แขนเป็น `UNSUPPORTED/COMPLETE` พร้อม 0 realization. Snapshot SHA-256 ตามลำดับไม่มี/มี license คือ `e5bea387ecfc1c501ba56f2b5d7f6610a81c8c47a92cdabad3be967ee22e9ece` และ `31955faf0a3f3d05a297fbfae90ce76f79669481f971a85b96923b1c16122a5a` |
| A02–A05, A07 | 0 / 44 | ไม่มี grounded predicate, path ขาดหัวกริยา, Reference ลอย, Role สลับ, aspect หรือ ORIGIN cue หาย ยังผ่าน B1. เปลี่ยน Role ทั้งหกคู่ทำให้ A กับ B ติด `AMBIGUOUS` ในทั้งสองลำดับ. เมื่อ predicate หายแต่ semantic key เดิม B ถูกเก็บร่วมกับ A และ BA เลือก lexical path ของ B เป็นตัวแทน |
| A06 | 8 / 0 | Predicate Evidence และ Relation ของ peer ที่มีค่าเท่ากันถูกปฏิเสธ. A ยังถูกเลือกทั้งสองลำดับ |
| C01–C03 | 5 / 12 | A รักษาช่องว่างภายในและ trim. ช่วงเต็ม `[10,21)` ถูกแทนด้วย `[10,14)` ทั้ง AB และ BA ใน C01 และยังเรียก Realizer 1 ครั้ง. C03 ลบ record ทั้งหมดแล้วถูกปฏิเสธ แต่เหลือสองช่วงรอบ gap แล้วยังผ่าน |
| C04–C06 | 4 / 8 | Unknown ทับ cue ถูกปฏิเสธทั้งสองลำดับ. Orphan role กับ lexical RAW span ที่สั้นกว่าหลักฐานจริงยังผ่าน |
| C07/C08 | 5 / 5 | Public canonical reorder ให้ `COVERING` และ RAW เดิม. การลบ RAW position กลางช่วงโดยคง bounding spans ยังผ่าน B1/intake และไปถึง Realizer. C08 ยืนยัน `UNAVAILABLE` เมื่อแบ่ง shared RAW group |
| H01–H03 | 6 / 9 | ละ Relation, Act หรือ unknown ที่ handoff แล้ว Plan งด assertion และคง Analysis Verdict. เมื่อ record เจ้าของเองถือ role สลับ, unknown สั้น หรือ path ขาด predicate จะยัง realization 1 ครั้งทั้ง owner เดี่ยวและ Shared PARTIAL ที่ฉีด peer ผิด. Positive Shared PARTIAL คง A ที่ตรึงไว้และ proof แยกของ B |

### ร่องรอยการตรวจ Test Harness

ตรึง Contract และ Matrix ก่อนรัน. ตัวนับรอบแรกเปิด stream แบบอ่านอย่างเดียวและหยุดด้วย `io.UnsupportedOperation: not writable` (Exit 1). เปลี่ยนเป็น `StringIO` แล้วได้ 19 methods, 99 failing assertions, 19 passing subtests, errors/skips 0. ใน 99 failures มี 33 ที่เกิดจาก assertion เกินสัญญาซึ่งบังคับให้ทวนประโยค «เขาไม่ดี» ตรงตัว แม้คำตอบรักษาผู้ถูกประเมินและ polarity. แก้ assertion ให้ตรวจ attribution และ negation ตาม oracle เดิม.

รอบถัดมาพบ 84 failures และ 34 passing subtests. ในผลนั้น 8 failures มาจาก harness เสนอ Candidate เดิมซ้ำใน composition retry ทั้งที่ mutation ถูกปฏิเสธ. จำกัดการฉีดให้ส่ง Candidate ที่ประกอบแล้วครั้งเดียวต่อ path. รอบนี้ได้ 76 Behavioral RED และ 42 passes ก่อนเพิ่ม C07 การสลับ AB/BA บน view ที่เสีย ซึ่งเพิ่ม 2 RED. ข้อกำหนดว่าจะยืนยันอะไร, รับหรือปฏิเสธ Candidate ใด และ frozen oracles เดิมคงตามสัญญา.

Contract SHA-256 ที่ตรึงก่อนรัน `f39fceb07a570ce3f822efee5af0da5634ac4e7a18bf0eb9569b3b9a710ba0e3` และรอบส่งตรวจ `5b802603e7c0de38fd01e58c25fa85cb05407aa104a6bfc88e97a2126b75e8b9` หลังจัด whitespace. Matrix ก่อนรันรอบแรก `d9d72d107738ae179f0b9e08006c99a865a10027c596c1b0cd1cc659fc22fd41` และรอบส่งตรวจ `04506705f6591efe89d3645c369af3123609d411f80a0a3e79b6ce15810dc7d9` หลังเพิ่มลิงก์ audit เดิมและระบุ C07 AB/BA. [Executable test](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py)

## Regression

ใช้ guarded `python3 -B -` กับ `unittest.loadTestsFromNames`. Broad suite ใช้ modules `tests.test_thai_pilot*` ยกเว้น P0 supplement ที่มีผลแยก และเพิ่ม `tests.test_conversation_publication.PublicationRecoveryTests`, `tests.test_contextual_conversation`, `tests.test_session_foundation`, `tests.test_session_name`, `tests.test_development_evaluation`. เว้นสาม methods ที่ใช้ subprocess/temporary directory ได้แก่ `test_cli_default_and_toggles`, `test_cli_import_and_local_supplement`, `test_context_preview_cancel_reset_and_reply_flush_failure`.

| Regression กลุ่มเดิม | Methods PASS / Ran | Subtests PASS / RED | Exit |
| --- | ---: | ---: | ---: |
| Grammar Composition Matrix | 27 / 27 | 120 / 0 | 0 |
| Cache/Nested Supplemental | 8 / 8 | 33 / 0 | 0 |
| Milestone 2 และ Milestone 3 แยก modules | 2 / 2 และ 3 / 3 | 14 / 0 และ 58 / 0 | 0 ทั้งคู่ |
| Shared PARTIAL และ R35 แยก modules | 7 / 7 และ 10 / 10 | 14 / 0 และ 45 / 0 | 0 ทั้งคู่ |
| Foundation Integrity Audit | 1 / 8 | 25 / 26 | 1 |
| Broad Pilot, Session และ Evaluation Core | 430 / 441 | 1,859 / 26 | 1 |

Broad รวม focused modules ด้านบนและคง RED เดิม 8 methods ได้แก่ FGI 7 ตาม audit เดิม และ Frozen S1-A02 ที่ search limit ทิ้ง local evidence. S1 typed decoder S01–S03 skip ตามเดิม. Error 0. Owner Full Suite `python3 -B -m scripts.run_tests` รวม Development Runner ที่อ่าน Git จึงอยู่ใน Owner gate. Remote CI, commit และ merge ยังรอหลักฐานจาก Owner.

## Change Integrity และ Closing Gate

- **Change Integrity** · `python3 -B -` เทียบ path, mode และ SHA-256 หรือ symlink target ก่อน/หลัง Exit 0. จากเดิม 326 รายการ มี 325 รายการตรงเดิม รวม README, Runtime, Production, Knowledge Resources, dependency pins, Frozen Contracts/Expected Results, tests เดิม, CI และ datasets ที่อนุญาต. Protected manifest SHA-256 `4d3b076a6f1b7020aec965215e31a303ba3984430efb4c65b8a969a7e86704d9`. แก้ DESIGN.md เฉพาะดัชนี, สถานะ Proposed และ History ใหม่. ตัดเฉพาะรายการเพิ่มในการตรวจได้ SHA-256 ของ DESIGN เดิมตรงทุกไบต์. เพิ่ม Contract, Matrix, test module และรายงานนี้. ไม่มีไฟล์เดิมถูกลบ. Test module SHA-256 `6d5ce3474cf43ed5217035d7d3fc72dbab799cf1a414a3f36687151310195ed1`.
- **Documentation Consistency** · `python3 -B -` ตรวจ UTF-8, Markdown fences, 569 ลิงก์ (521 local targets/anchors), trailing whitespace 0, Bash syntax 3 blocks และ Python AST ของ test module, Exit 0. รันตัวอย่าง Python ใน README 3 รายการและ independent clause สองทิศ Exit 0. `python3.14 --version` ได้ 3.14.8, `python3.14 -B -m venv --help` แสดง usage และ `./.venv/bin/python -B -m pip check` ได้ `No broken requirements found`, Exit 0. Smoke ผ่าน `./.venv/bin/python -B -m experiments.thai_pilot` และคำสั่งเดียวกันพร้อม `--multi-turn`, Exit 0 ทั้งคู่. Standalone ตอบเฉพาะ assessment. Opt-in จำ 5 ชิ้น จำลองได้ 2 และเรียกคืน 5.
- **Architecture Diagram Review** · ตรวจ Mermaid flowcharts 9 แผนภาพ 118 ลูกศรแบบ static, Exit 0. เทียบ Production routing กับ Conversation API และ receipt lifecycle. เทียบ Pilot edges กับ TextView, grammar/cache, intake, B1, arbitration, selection, planner และการ commit memory หลัง receipt. ป้าย Proposed แยกข้อกำหนด P0 ออกจากเส้นทางที่ใช้งานอยู่ใน [DESIGN](../DESIGN.md#57-thai-pilot-report-integration--การส่งหลักฐานถึงคำตอบ).

## Remaining Risks และ Recommendation

1. Behavioral RED เกิดที่ test seam ของ typed independent assessment. ขอบจริงของ recovery, graph reparse และ legacy routes ที่ไม่มี typed assessment ยังต้องประเมินก่อนใช้กติกาเดียวกันนอกขอบนี้. Frozen fixtures ที่สังเคราะห์ role ต้องคง oracles เดิมและต้องตีความผลตาม provenance. FGI P1 เรื่อง nominal-constituent ownership และ typed coordination endpoints ยังอยู่ใน audit เดิม.
2. ให้ Owner และ ChatGPT ตรวจ Role Authority และ Source Coverage model โดยเฉพาะ valency จาก snapshot, RAW positions ที่ bounding spans มองไม่เห็น และขอบของ synthetic fixtures. เมื่ออนุมัติ Runtime แยก ให้นำ proof ที่ตรวจได้จาก owner เดียวใช้ก่อน arbitration และที่ B1/handoff แล้วรัน P0 RED และ regression ซ้ำ. เกณฑ์รับคือปฏิเสธ invalid records โดยคง public focus, Shared PARTIAL, role ที่ resource ให้สิทธิ์ และ 0 realization เมื่อหลักฐานไม่พอ.
3. **NOT_TESTED** Linux, Windows, clean install/clean clone, remote CI, GitHub Mermaid rendering, held-out, human evaluation, latency, full production terminal interaction และ Phase 2 Output Integrity. ผล Resource-only จำกัดที่ valency fixture และ snapshot ที่ระบุ.
