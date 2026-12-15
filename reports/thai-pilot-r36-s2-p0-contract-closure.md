# TASK-022 · Frozen S2 & Knowledge Snapshot Contract Closure

**`P0_AUTHORITY_COVERAGE_PROVENANCE_CLOSURE_READY_FOR_OWNER_REVIEW`** · `feat/v0.1-contextual-conversation`

ข้อเสนอแยก Frozen Coordinate Oracle ออกจากการตรวจ ownership ที่ต้องผ่าน Predicate Authority จริง. เทสต์คู่ประกบแสดงว่าการแยกนี้รักษาพิกัดเดิมและความหมายที่ส่งถึง Realizer ได้ในขอบที่ตรวจ. Contract กำหนด snapshot trace ที่ทวนได้จาก proof เจ้าของและรวมการที่ trace ยังไม่มีใน Expected RED. Frozen Fixture migration และ Runtime Implementation รอ Owner กับ ChatGPT ตรวจรับ. [Behavioral Contract](../docs/thai-pilot-r36-s2-p0-fragment-contract.md) · [Closure Matrix](../docs/thai-pilot-r36-s2-p0-fragment-test-matrix.md#contract-closure-delta)

## Frozen S2 Before/After

ใช้พิกัด Unicode code points แบบครึ่งเปิด. RAW และ NFC ของ source ทั้งสองชุดตรงกันทุกตำแหน่ง. ตาราง Before แสดง Frozen THEME และ contrast ที่เปลี่ยนเฉพาะ role เป็น ORIGIN ในหน่วยความจำ. After แสดง licensed companion fixture ที่ใช้เดียวกันทั้งสอง Role. [Frozen helper](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L20) · [Companion tests](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py)

| รายการ | Before · Frozen fixture | After · Licensed THEME | After · Licensed ORIGIN |
| --- | --- | --- | --- |
| RAW / NFC | `เขาไม่ดี.ซซซ` | `เขาไม่ดี.ผมลูมจากปุ้มมา` | `เขาไม่ดี.ผมลูมจากปุ้มมา` |
| Assessment source | «เขา» `[0,3)`, «ไม่» `[3,6)`, «ดี» `[6,8)` | พิกัดและ sense เดิม | พิกัดและ sense เดิม |
| Boundary / fragment envelope | «.» `[8,9)`, «ซซซ» `[9,12)` | «.» `[8,9)`, «ผมลูมจากปุ้มมา» `[9,23)` | ตรงกับ THEME |
| Coordinate `[9,12)` | EXACT, ข้อความ «ซซซ» เป็น UNKNOWN | «ผมล» เป็น prefix ของ source ใหม่ ส่วน oracle «ซซซ» ยังตรวจบน source เดิม | ตรงกับ THEME |
| Actor / predicate / aspect | ทั้งสามส่วนไม่มีหลักฐานใน fragment. «เขา» เป็น target ของ assessment | «ผม» `[9,11)` SPEAKER; «ลูมจาก» `[11,17)` VERB; «มา» `[21,23)` PRIOR | «ผม» `[9,11)` SPEAKER; «ลูม» `[11,14)` MOVE; «มา» `[21,23)` PRIOR |
| Predicate authority / construction | ไม่มี head หรือ valency. Assigned Role มาจาก Reference. แม้มี Relation ที่คั่น clause ก็ให้สิทธิ์ Role ไม่ได้ | Grounded `p0.repair.s1` และ `THEME_REQUIRED` ใน verb-argument construction; «จาก» เป็นส่วนของ predicate form | Grounded `p0.repair.s0` MOVE/ORIGIN พร้อม cue «จาก» `[14,17)` `s.131` ใน origin construction |
| Argument evidence / Role | Evidence «ซซซ» `[9,12)` ชิ้นเดียว; THEME ใน Frozen fixture และ ORIGIN ใน contrast ยังไม่มี authority | «ปุ้» `[17,20)` กับ «ม» `[20,21)` exact owned edges; THEME, headless, UNRESOLVED | Argument เดิมของทางอ่านนี้; ORIGIN, headless, UNRESOLVED |
| Relation และ endpoints | `DISCOURSE_BOUNDARY/INDEPENDENT 0→1`; STATE และ PARTIAL_ARGUMENT ที่สร้างใน fixture | `DISCOURSE_BOUNDARY/INDEPENDENT 0→1`; STATE `[0,9)` กับ PARTIAL_ARGUMENT `[9,23)` จาก parser | Relation และ Acts ของ owner รายนี้ พิกัดตรงกับ THEME |
| Knowledge Snapshot | Foundation lexical entries สำหรับ assessment; fragment และ B1 proof ไม่มี snapshot authority | Compiled synthetic snapshot เดียวกันของ lexical path; digest ด้านล่าง. B1 ยังขาด snapshot trace | Snapshot เดียวกันกับ THEME, แต่ predicate sense และ construction แตกต่าง |
| Candidate Owner / B1 บน Runtime ปัจจุบัน | Capture owner ของ record ที่สร้างในเทสต์; B1 ยัง ACCEPTED ทั้ง THEME เดิมและ ORIGIN ที่เปลี่ยน Role | Own Frame, Act, Relation, cue และ Reference จาก analysis path. B1 ACCEPTED และ proof resolve owner records ได้ | B1 ACCEPTED และ proof ย้อนถึง owner รายนี้แยกจาก THEME |

Read-only probe ของ After ได้ compiled snapshot SHA-256 `184819e23461edb64e7b23147352896ff67a7cef2b03a5ad2328820f48a14ea9`. Public Analyzer คง `AMBIGUOUS` เมื่อทั้งสองทางอ่านแข่งขันกัน. Controlled handoff ที่มี selected owners สองรายและตรึง primary ทีละ Role คง `PARTIAL/COMPLETE`, proof แยกราย owner และ Realizer 1 ครั้งทั้ง AB และ BA. การย้าย unknown ให้ทับ assessment ใน **registered owner record** ตาม Phase 1 S2-N06 คง `PARTIAL/CLARIFY`, 0 proof และ 0 realization สำหรับ Frozen contrast และ licensed ทั้งสอง Role. Probes Exit 0.

## Coordinate Oracle Preservation

สาม code points ของ `[9,12)` ใน Frozen fragment รองรับสี่ส่วนที่ไม่ทับกันตาม construction เดิมไม่ได้ ได้แก่ actor, predicate, argument และ aspect. ข้อเสนอจึงตรึง `[9,12)` กับ Raw/NFC เดิมใน coordinate test และย้ายข้อผูกพันด้าน ownership ไปทดสอบด้วย fragment ที่มี authority. F01 ตรวจพิกัดเดิมผ่าน, F02 ตรึงการปฏิเสธ Role ที่ไม่มี authority, F03 ตรวจ lawful ownership แยก. ทั้งสามเป็น non-Frozen companion tests.

**Proposed Diff · รอ Owner Approval** ตัวอย่างแยกหน้าที่ของ Frozen Phase 1 S2-N06. `licensed_partial_fixture(role)` ในข้อเสนอคืน source และ record ที่เลือกตาม Role ด้วย compiled snapshot แบบ F03. จุดตรวจพิกัดยึดข้อมูลต้นฉบับโดยตรง. การย้าย caller ที่เหลือใช้หลักเดียวกัน.

```diff
+    def test_s2_n06_frozen_source_coordinates(self):
+        source = view("เขาไม่ดี.ซซซ")
+        self.assertEqual(source.span(9, 12).raw_span, (9, 12))
+        self.assertEqual(source.nfc[9:12], "ซซซ")
+        self.assertEqual(source.span(6, 12).raw_span, (6, 12))
+
     def test_s2_n06_partial_evidence_stays_inside_its_clause(self):
-        source, analysis = view("เขาไม่ดี.ซซซ"), object()
+        source, record = licensed_partial_fixture("THEME")
+        analysis = object()
         main = negative_third_party(source, analysis)
-        pause = Lexeme(".", Entry(".", "PUNCTUATION", "."), source.span(8, 9))
-        unknown = Lexeme("ซซซ", Entry("", "UNKNOWN", ""), source.span(9, 12))
-        record = replace(main.record, acts=(*main.record.acts, Act("PARTIAL_ARGUMENT", (9, 12))),
-                         unknown=((9, 12),), lexical_path=(*main.record.lexical_path, pause, unknown),
-                         relations=(Relation("DISCOURSE_BOUNDARY", 0, 1, pause.evidence, "INDEPENDENT"),),
-                         references=(UnresolvedReference("THEME", (unknown.evidence,)),))
         with self.subTest(unknown_scope="independent fragment"):
             owner = replace(main, record=record)
             result = planner_input(source, (owner,), owner, status="PARTIAL")
-            self.assertEqual((result.status, result.unknown), ("PARTIAL", ((9, 12),)))
+            self.assertEqual((result.status, result.unknown), ("PARTIAL", ((9, 23),)))
             self.assert_pq(result.plan)
             self.assert_bound_to(result, record)
         with self.subTest(unknown_scope="overlaps assessment"):
-            owner = replace(main, record=replace(record, unknown=((6, 12),)))
+            owner = replace(main, record=replace(record, unknown=((6, 23),)))
             result = planner_input(source, (owner,), owner, status="PARTIAL")
-            self.assertEqual((result.status, result.unknown), ("PARTIAL", ((6, 12),)))
+            self.assertEqual((result.status, result.unknown), ("PARTIAL", ((6, 23),)))
             self.assertTrue(result.plan.strategy.startswith("CLARIFY"))
             self.assertFalse(result.plan._assessments)
```

ใน Shared PARTIAL ให้สร้าง ORIGIN peer จาก licensed path แยก. ใน Evidence Repair, Final Integrity และ Partial/Multiframe ให้หา cue ใน lexical path ด้วย identity ของ `relation.evidence` ตามเนื้อหาของ oracle เดิม และคงการตรวจ extent/index ของ source เดิมใน coordinate side. ตัวเลข `[9,23)` และ `[6,23)` เป็น known answers ของ source ใหม่ ส่วน `[9,12)` และ `[6,12)` ยังคงทดสอบกับ source เดิม. Diff ยังไม่ได้ใช้กับ Frozen Files. เมื่อทบทวนทุก caller ต้องยืนยัน ownership, fault rejection, reason ที่ตรึง, verdict และจำนวน Realizer เดิมก่อนรับ migration. [S2-N06 เดิม](../tests/test_thai_pilot_r36_s2_phase1.py#L547) · [Shared Partial เดิม](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L82)

## Predicate Authority Verification

F02 ทำซ้ำว่า B1 ปัจจุบันยังรับ bare OOV ทั้ง THEME และ ORIGIN. ใน AB และ BA ของ records ที่ขาด authority ยังมีทางอ่านที่เข้าแข่งขัน และ forced handoff ยังเรียก Realizer. F03 ใช้ predicate ที่ license ตรงกับ construction จริงและให้ assertion เฉพาะ independent focus ที่ผ่าน proof. A02–A05 และ A08–A10 เดิมคงการตรวจ predicate ที่หาย, ถูกยืม หรือเปลี่ยนแล้ว Role ยังเท่าเดิม. เกณฑ์ใช้กับ predicate และ relation ตาม owner จริงที่ intake/B1/Planner. [Authority matrix](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#role-authority-mapping)

## Argument Evidence Verification

Argument ของ licensed pair คือ «ปุ้» และ «ม» ที่ย้อนถึง owned unknown edges `[17,20)` และ `[20,21)`. Actor, predicate, origin cue, aspect และ boundary มีหน้าที่แยกกัน. Role คง headless `UNRESOLVED`; Realizer ได้เฉพาะ Frame ของ «เขาไม่ดี». Repair A09 ยัง RED เมื่อย้าย owned predicate มาสวมแทน argument. ใช้ argument slice + authority ร่วมตัดสินผล โดยทวน Evidence กับ owner ก่อนใช้. [Authority/Argument Contract](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#predicate-authority-และ-argument-evidence)

## Snapshot Trace Contract

ต้นเหตุอยู่ที่ Runtime handoff. `_unresolved_argument()` ใช้ knowledge ใน Grammar แต่ `AnalysisOrigin` เก็บ view/turn และ `AssessmentProof.resolve()` ยังเปิดเฉพาะ assessment และ owner paths เดิม. Harness เรียก resolver จริงได้ตามปกติ. Closure ตรึง paths สำหรับ snapshot digest, predicate, license, valency, complements และ argument Reference. Digest เป็นตัวอ้าง resource; owner/Analysis/Turn และ Evidence identity ตัดสินว่าหลักฐานนั้นมาจาก reading ที่กำลังใช้. [Grammar](../experiments/thai_pilot/grammar.py#L1022) · [Origin](../experiments/thai_pilot/source_binding.py#L13) · [Proof resolver](../experiments/thai_pilot/assessment_binding.py#L57) · [Trace Contract](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#knowledge-snapshot-binding)

R03 เปลี่ยนจาก BLOCKED_DEPENDENCY เป็น Expected RED ระดับ method โดยคง assertion ว่า digest ต้องตรง snapshot เจ้าของ. R05 รัน Resource-only AB/BA บนข้อความเดียวกัน. A ใช้ valency ใน sense, B ใช้ complement row. Public role controls ผ่าน 4/4; trace ขาดทั้งหก paths ใน 4/4 แขน. ไม่มีการจำลอง digest หรือ trace ใน B1. R02 ยังตรวจ equal-valued Entry กับ inactive complement replay แยกจาก R05. [R03](../tests/test_thai_pilot_r36_s2_p0_contract_repair.py#L273) · [R05](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L117)

## Source Coverage

Contract ตรวจ `GROUNDED_LEXICAL`, `UNKNOWN / UNRESOLVED`, `BOUNDARY`, `WHITESPACE` และ `PUNCTUATION` ตลอด TextView. C14 เพิ่มสองทิศบน source ที่มี trim และ spacing. Public controls คง partial focus. AB/BA ของ Candidate ที่ตัด OOV ออกจาก unknown ยังเลือก record ผิดใน Runtime ปัจจุบัน. Probe พบ gap `[18,21)` เมื่อ fragment ตามหลัง focus และ `[4,7)` เมื่อ fragment มาก่อน. C09 เก็บ contrast สำหรับ UNKNOWN นอกทุก Act, C03 ครอบ missing record/gap, C10 ครอบหลาย fragment และ C11 แยก boundary, whitespace กับ punctuation tail `!` เทียบ `?`. Gate ต้องตัด Candidate ที่ coverage ไม่ครบก่อน ranking โดยไม่ทำให้ independent focus ของ Candidate ถูกต้องหาย. [Coverage Contract](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#source-coverage-model)

## RAW/NFC Provenance

F01 รักษา EXACT ของ Frozen spans. C12 ตรวจ COVERING จาก canonical reorder และสลับ RAW origins `((22,), (21,))` เป็น `((21,), (22,))` โดยคง RAW span `[20,23)`, union และ shared groups. Probe ยังได้ B1 ACCEPTED จึงมี Behavioral RED. C08/C13 ตรวจ shared RAW group ที่ทั้งกลุ่ม COVERING แต่ subspan เป็น UNAVAILABLE ตามธรรมชาติ. Contract ให้เก็บความไม่แน่นอนนั้นในกลุ่มที่ย้อนแหล่งได้ครบและรักษา focus ที่ไม่พึ่ง subspan. Positive Thai canonical controls ยังตอบเฉพาะ independent assessment. [RAW/NFC Invariants](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#rawnfc-และ-boundary-invariants)

## Semantic Oracle

S01 ผ่าน 3/3 สำหรับ target SPEAKER, ADDRESSEE และ THIRD_PARTY. ตรวจว่า assessment ย้อนถึง input ของผู้ใช้ผ่าน owner, target ตรง owned subject, Role ของ fragment คง unresolved, quality sense และ negative predicate scope คงเดิม และ Frame เป็น DIRECT/ASSERTED. ตรวจ Realizer ด้วยจำนวนการเรียกและ identity ของ Frame. การกล่าว attribution ในข้อความตอบ, การถอดความ และความเป็นธรรมชาติยังเป็น Human Evaluation `NOT_TESTED`. [Semantic Oracle](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#semantic-oracle)

## Test Matrix Delta

รันบน CPython 3.14.8 / Darwin arm64 ด้วย `python3 -B -` และ guarded `unittest` ที่ปิด subprocess, network, file writes และ private paths. Commands ซ้ำใช้ `python3 -B -m unittest -q` กับ module ในตาราง. แสดง denominator แยกตาม suite.

| ชุด | Methods | Subtests PASS / RED | Exit |
| --- | --- | ---: | ---: |
| `tests.test_thai_pilot_r36_s2_p0_fragment_contract` | 19 · 7 ผ่าน, 12 มี RED | 42 / 78 | 1 |
| `tests.test_thai_pilot_r36_s2_p0_contract_repair` | 11 · 3 ผ่าน, 8 มี RED รวม R03 ระดับ method | 37 / 41 | 1 |
| `tests.test_thai_pilot_r36_s2_p0_contract_closure` | 6 · 3 ผ่าน, 3 มี RED | 20 / 18 | 1 |
| Broad Regression แยก P0 ทั้งสาม modules | 441 · 430 ผ่าน, RED เดิม 8, decoder skips 3 | 1,859 / 26 | 1 |

สี่ชุดมี Fixture Errors และ Test Errors 0. P0 ทั้งสามชุดมี skipped/blocked 0 ในรอบนี้. Contract Repair เดิมบันทึก R03 เป็น blocked; ผลรอบ Closure แทนด้วย Expected RED ระดับ method โดยคง 78 subtests. Closure F01 5/0, F02 0/6, F03 6/0, C14 2/8, R05 4/4, S01 3/0. แหล่งหลักฐานระบุใน Matrix. [Matrix Delta](../docs/thai-pilot-r36-s2-p0-fragment-test-matrix.md#contract-closure-delta) · [ผล Repair เดิม](thai-pilot-r36-s2-p0-contract-repair.md#test-matrix-delta-และผลตรวจ)

## Regression Baseline

Broad ใช้ selection เดิม ยกเว้นแยก P0 Closure ออกจากกลุ่ม Broad เช่นเดียวกับสองชุด P0 ก่อนหน้า. ทำซ้ำ FGI-L01 2, FGI-L02 6, FGI-C01 4, FGI-M01 2, FGI-O01 2, FGI-A01 8 และ FGI-P01 2 failing subtests. RED ลำดับที่แปดคือ Frozen S1-A02 ซึ่งเป็น failure ระดับ method เรื่อง required search limit ทิ้งหลักฐาน local. S01–S03 คง typed decoder skip ทั้งสามแยกจาก RED. Root cause และ prior evidence ราย method คงตาม baseline mapping. [Baseline Mapping](thai-pilot-r36-s2-p0-contract-repair.md#regression-baseline-mapping)

## Remaining Risks

Closure พร้อมให้ตรวจรับในระดับ Contract/Test-first. Owner ต้องตรวจ proposed split ก่อนย้าย Frozen Fixtures และตรวจรับ scope ก่อนเริ่ม Runtime. Snapshot trace, whole-source gate และ rejecting unauthorized owners ที่ Runtime หลังเปลี่ยนยังรอ implementation. Human Surface Evaluation, typed decoder, Owner Full Suite ที่รวม Git-dependent Development Runner, Remote CI, Linux/Windows และ held-out ยัง `NOT_TESTED`.

## Change Integrity

- **Source integrity** · `python3 -B -` เทียบ path, mode, file hash และ symlink target ก่อน/หลัง Exit 0. จาก 332 รายการเดิม มี 328 รายการตรงเดิมรวม Runtime, Production, Knowledge Resources, Frozen Fixtures/Expected Results, README, dependency pins, datasets และ CI. Protected manifest SHA-256 `5ff17085322b98144c16a442eabb91c863d4bd066dc9e66264c2959dc847662a`. แก้ DESIGN, Contract, Matrix และการจำแนก R03 ใน non-Frozen test; เพิ่ม Closure module และรายงาน. ไม่มีไฟล์เดิมถูกลบ. ตัดเฉพาะการเพิ่ม/ปรับดัชนีใน DESIGN เพื่อเปรียบเทียบได้ SHA-256 ฉบับก่อนงานตรงกัน.
- **Oracle integrity** · ก่อนรัน Contract SHA-256 `f5f9f97f927acb7ccab8c35d81463d8022c992eb0a4b5ed5b092cf91e7ffdfab` และ Matrix `b7cb115a3c00e526ce1e54178d8995d95171cf72be0b71dcc77e2d0ebae77b1e`. หลังรันเพิ่มเฉพาะ Transfer Evidence ใน Contract โดยได้ SHA-256 `0a0dd315337a7d72324c89b721bb05999fbd50cb8d09d16e6c74c114bc0db45f`. Closure module SHA-256 `bea25beabaf98c496c8beb6627cad270a9ba49a343d69d1a576a346616cf50be`.
- **Closing Gate** · `python3 -B -` ตรวจเอกสาร 13 ไฟล์, ลิงก์ 614 จุด (566 local targets/anchors), fences, trailing whitespace 0, Bash syntax 3 blocks, Python AST 3 ไฟล์ และ Mermaid 9 แผนภาพ / 118 ลูกศรแบบ static, Exit 0. แผนภาพ Runtime เทียบกับ source ปัจจุบันและแยกข้อเสนอ Closure ด้วยป้าย Proposed. README Python examples 3 รายการและ independent clause สองทิศผ่าน Exit 0. `python3.14 --version` ได้ 3.14.8 และ `./.venv/bin/python -B -m pip check` ได้ `No broken requirements found` Exit 0.
