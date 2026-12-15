# TASK-022 · P0 Authority, Coverage & Provenance Contract Repair

**`P0_CONTRACT_REPAIR_NEEDS_REVISION`** · `feat/v0.1-contextual-conversation`

## Contract Consistency

Contract และ executable Test-first Matrix ในขอบ P0 ระบุ authority แยกจาก argument, ตรวจ coverage ทั้ง TextView และผูก proof กับ snapshot ของ owner. เงื่อนไขตรวจรับ Runtime ยังติด Frozen S2 ที่ใช้ fragment ไม่มี predicate และตรึงพิกัดเดิม. รอบนี้เสนอการย้าย fixture เพื่อให้ตรวจทานก่อน โดยรักษา Frozen Tests และ Expected Results ทุกไบต์. [Contract](../docs/thai-pilot-r36-s2-p0-fragment-contract.md) · [Matrix Delta](../docs/thai-pilot-r36-s2-p0-fragment-test-matrix.md#contract-repair-delta)

| ประเด็น | หลักฐานและผลต่อพฤติกรรม |
| --- | --- |
| Predicate Authority | A08 ย้าย head จากคนละ Analysis และ snapshot ที่ digest เท่ากัน. ทั้งสาม Role ยังผ่าน B1 บน Runtime ปัจจุบันและอาจ coalesce กับ A. A10 เปลี่ยน grounded MOVE เป็น VERB ที่ถูกต้องสำหรับ THEME และคง declared DESTINATION จึงแยกการเปลี่ยน predicate ออกจากการทำ lexical edge ว่าง |
| Argument Evidence | A09 ใช้ Evidence ของ predicate เจ้าของเดิมแทน argument. B1 รับผิดครบสาม Role เพราะตรวจ identity และ containment โดยยังไม่ตรวจหน้าที่ตาม construction. A06 เดิมคงการปฏิเสธ foreign Reference evidence และ Relation |
| Full Source Coverage | C09 มี SPACE และ UNKNOWN จริงใน lattice หลัง Act สุดท้าย. B1 ยังรับทั้งที่ช่วงค้างอยู่นอก unknown envelope. C10 ยืนยันว่าการตัดช่วง fragment ที่สองชนะได้ทั้ง AB/BA โดยคง fragment แรก. Positive controls รักษา whitespace, punctuation tail และ legacy diagnostic span |
| RAW/NFC Provenance | C12 สลับ RAW origins ขณะ bounding spans, union และ shared metadata เท่าเดิม. B1, intake และ handoff ยังรับ. C13 ใช้ shared canonical group จริงยืนยัน UNAVAILABLE ของ subspan และ COVERING ของกลุ่มเต็ม. Public Thai controls ที่มี mapping ถูกต้องคง independent focus |
| Knowledge Snapshot Binding | R02 เปลี่ยน complement row เพียงรายการเดียว. Public หยุดเมื่อ snapshot ไม่มี license แต่ intake ยังรับ claim ที่ส่งผ่าน lattice ของ inactive snapshot ซึ่งมี Entry ค่าเท่ากับ active. R03 ยัง resolve snapshot digest จาก proof ไม่ได้ |

## Frozen S2 Conflict และ Proposed Fixture Diff

`partial_reading()` เดิมสร้าง `PARTIAL_ARGUMENT` จาก «ซซซ» ล้วนและประกาศ `THEME` โดย B1 คาดให้รับ. สัญญา P0 ต้องมี actor, predicate, argument และ retrospective aspect บน lexical path จริง. ช่วง NFC `[9,12)` มีสาม code points จึงรองรับสี่องค์ประกอบที่ไม่ทับกันไม่ได้กับ construction ปัจจุบัน. นอกจากนี้ Shared PARTIAL test A เปลี่ยนเพียง Role ของ peer เป็น `ORIGIN`; ภายใต้ P0 ต้องให้ peer ใช้ทางอ่านที่มี ORIGIN authority ของตน. [Frozen helper](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L20) · [Frozen Shared PARTIAL](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py#L82)

**Proposed · fixture-only diff สำหรับ Owner review**. ใช้ `compiled()` ตาม payload ที่ทดลองใน test factory ใหม่ โดยในการย้ายจริงให้เก็บ factory ระดับ test fixtures เพื่อเลี่ยง circular import. ข้อความและ helper ด้านล่างเสนอไว้ในเอกสารเท่านั้น.

```diff
+LICENSED_PARTIAL_TEXT = "เขาไม่ดี.ผมลูมจากปุ้มมา"
+LICENSED_PARTIAL_SNAPSHOT = compiled(
+    ("ลูม", "MOVE", "ORIGIN", ("ACTOR", "THEME")),
+    ("ลูมจาก", "VERB", "P0_REPAIR_VERB", ("ACTOR", "THEME_REQUIRED")),
+)

-def partial_reading(source):
-    closed = negative_third_party(source, object()).record
-    end = closed.acts[0].span[1]
-    cue = Lexeme(".", Entry(".", "PUNCTUATION", "."), source.span(end, end + 1))
-    fragment = Lexeme(source.nfc[end + 1:], Entry("", "UNKNOWN", ""),
-                      source.span(end + 1, len(source.nfc)))
-    return replace(
-        closed, acts=(*closed.acts, Act("PARTIAL_ARGUMENT", fragment.evidence.nfc_span)),
-        unknown=(fragment.evidence.nfc_span,), lexical_path=(*closed.lexical_path, cue, fragment),
-        relations=(Relation("DISCOURSE_BOUNDARY", 0, 1, cue.evidence, "INDEPENDENT"),),
-        references=(UnresolvedReference("THEME", (fragment.evidence,)),),
-    )
+def partial_reading(source, *, role="THEME"):
+    analysis = analyze(source.raw, graph_profile="A", conversation_foundation=True,
+                       compositional=True, knowledge=LICENSED_PARTIAL_SNAPSHOT)
+    reading, = (item for item in analysis.candidates
+                if tuple(ref.role for ref in item.references) == (role,))
+    return reading

 # ใน caller ที่ทดสอบ distinct Roles ภายใต้ fixed projection
-    peer = replace(self.b, references=(replace(self.b.references[0], role="ORIGIN"),))
+    peer = partial_reading(self.source, role="ORIGIN")
```

Probe แบบ in-memory ใช้ source เดียวกันกับสอง lexical paths. THEME ใช้ «ลูมจาก» เป็น VERB ที่มี THEME_REQUIRED ส่วน ORIGIN ใช้ «ลูม» เป็น MOVE และ «จาก» เป็น cue. B1 ปัจจุบันรับทั้งคู่. Forced Shared PARTIAL handoff ได้ `PARTIAL/ACKNOWLEDGE_SCOPED` และ Realizer 1 ครั้งทั้ง AB และ BA พร้อม proof หลักของ THEME และ proof peer ของ ORIGIN. Probe Exit `0`. Snapshot SHA-256 `184819e23461edb64e7b23147352896ff67a7cef2b03a5ad2328820f48a14ea9`. ชุดนี้เป็น synthetic resource/ownership control; production resource files และ Frozen expected behavior ไม่เปลี่ยน. [Factory](../tests/test_thai_pilot_r36_s2_p0_contract_repair.py#L19)

ข้อเสนอมีผลกับผู้ใช้ helper ใน Evidence Repair, Final Integrity, Partial/Multiframe และ Shared PARTIAL. Phase 1 S2-N06 มี inline fixture แบบเดียวกันแยกต่างหาก. Fixture ใหม่ให้ unknown `[9,23)` และ cue ต้องหาโดย Relation evidence แทน `lexical_path[-2]`. Expected ownership, disjointness, fault rejection, PARTIAL และจำนวน realization ยังเป็น oracle เดิม. แต่ literal `[9,12)` และ overlapping contrast ที่อาศัยความยาวเดิมยังต้องให้ Owner ตัดสินวิธีรักษา frozen coordinate oracle ก่อนเปลี่ยน fixture ใด ๆ. Diff นี้จึงยังไม่ใช่ patch ที่เปิดใช้ได้กับทุก caller. การตรวจ snapshot-bound B1 หลังแก้ Runtime ต้องสร้างทะเบียนที่ผูก snapshot ของ fixture และตรวจ authority ใหม่ใน owner context จริง. [พิกัดที่ตรึงใน Partial/Multiframe](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L86) · [Phase 1 S2-N06](../tests/test_thai_pilot_r36_s2_phase1.py#L547)

## Semantic Oracle Repair

P0 เดิมตรวจ meaning ของ typed Frame, target, quality sense, polarity, NEG operand, scope และ modality จาก oracle ฝั่งเทสต์. รอบนี้ทวนหลักฐาน subject/NEG/quality ใน B1 proof และ frame ที่ Realizer ได้รับ. ลบ regex ที่ผูกคำเรียกหรือลำดับคำ และตรวจ identity ของ Lexeme/Evidence ภายใน path กับ Role ที่เป็น unresolved. คง expected behaviors และผลรายแขนของ P0 เดิม. Human Evaluation ของ speaker/attribution ที่สื่อผ่าน surface, คุณภาพภาษา และการงดเพิ่มข้อกล่าวอ้างยัง `NOT_TESTED`. [Semantic Oracle](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#semantic-oracle) · [Test assertions](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L125)

## Test Matrix Delta และผลตรวจ

CPython 3.14.8 · Darwin arm64 · Unicode 16.0.0. รัน `python3 -B -` ผ่าน stdin กับ guarded `unittest` และนับ methods/subtests แยก. Guard ปิด subprocess, network, file writes และ private paths. คำสั่งตรงคือ `python3 -B -m unittest -q` ตามด้วยชื่อ module ในตาราง.

| ชุด | Methods และผล | Subtests | Exit |
| --- | --- | --- | ---: |
| `tests.test_thai_pilot_r36_s2_p0_fragment_contract` | 19 · 7 ผ่าน, 12 มี RED | 42 PASS / 78 RED | 1 |
| `tests.test_thai_pilot_r36_s2_p0_contract_repair` | 11 · 3 ผ่าน, 7 มี RED, 1 BLOCKED_DEPENDENCY | 37 PASS / 41 RED | 1 |
| Broad Regression แยก P0 ทั้งสอง modules | 441 · 430 ผ่าน, 8 RED เดิม, 3 skips เดิม | 1,859 PASS / 26 RED | 1 |

ทั้งสามชุดมี Fixture Errors และ Test Errors 0. Delta RED แบ่งที่ B1 9, intake/arbitration 31 และ handoff 1. R03 ถูก skip แยกเป็น `BLOCKED_DEPENDENCY` เพราะ proof ยังไม่มี diagnostic path ของ snapshot digest. Scope ของ R03 เป็นการตรวจ proof trace โดยผล resource behavior ยังตรวจได้ใน R02.

| ID | PASS / RED | ที่มาของหลักฐาน |
| --- | ---: | --- |
| A08 | 0 / 12 | MUTATED_EVIDENCE · borrowed predicate head |
| A09 | 0 / 12 | MUTATED_EVIDENCE · owned predicate ในช่อง argument |
| A10 | 1 / 4 | PUBLIC_PIPELINE คู่ grounded senses; MUTATED_EVIDENCE คง Role เดิมของอีก sense |
| C09 | 1 / 3 | PUBLIC_PIPELINE whitespace control; MUTATED_EVIDENCE unassigned tail |
| C10 | 1 / 2 | PUBLIC_PIPELINE สอง unresolved fragments; MUTATED_EVIDENCE ตัด fragment ที่สอง |
| C11 | 2 / 0 | PUBLIC_PIPELINE พิกัดจุด, whitespace และ punctuation `!`/`?` |
| C12 | 1 / 4 | REAL_LEXICAL_INJECTED valid handoff; MUTATED_EVIDENCE สลับ RAW origins |
| C13 | 3 / 0 | SYNTHETIC_TYPED_FIXTURE Unicode coordinates 1; PUBLIC_PIPELINE Thai canonical controls 2 |
| R02 | 12 / 4 | PUBLIC_PIPELINE 8, REAL_LEXICAL_INJECTED active replay 4, MUTATED_EVIDENCE inactive replay 4 |
| R03 | — | PUBLIC_PIPELINE กับ proof trace ที่ยัง BLOCKED_DEPENDENCY |
| R04 | 16 / 0 | PUBLIC_PIPELINE ผ่าน compiled synthetic MOVE resource |

Contract SHA-256 ก่อนรัน `193ed7048ec7b1f0b98d64c5d5b58283ff122f3c2c0e973d5cef3ce310d1e148` และ Matrix `ed25136c53963d38d3135b09424cd115a13f313c586cb54d4f8b783ad59f1735`. หลังรันเพิ่มลิงก์และบันทึก Transfer Evidence กับ Frozen Fixture Proposal ในเอกสารโดยคง test oracles. [Executable Delta](../tests/test_thai_pilot_r36_s2_p0_contract_repair.py)

## Regression Baseline Mapping

Broad รัน `tests.test_thai_pilot*` ยกเว้น P0 สอง modules และเพิ่ม `PublicationRecoveryTests`, `tests.test_contextual_conversation`, `tests.test_session_foundation`, `tests.test_session_name` และ `tests.test_development_evaluation`. เว้นสาม methods เดิมที่ใช้ subprocess หรือ temporary directory ได้แก่ `test_cli_default_and_toggles`, `test_cli_import_and_local_supplement` และ `test_context_preview_cancel_reset_and_reply_flush_failure`. ผลราย method/subtest ตรง Independent Audit.

| ID · method | Failure events | Root cause และ baseline |
| --- | ---: | --- |
| FGI-L01 · `test_fgi_l01_oov_cannot_supply_a_fragment_role` | 2 subtests | Bare OOV ประกาศ role ได้โดยไม่มี predicate; Foundation Audit ยืนยันเดิม |
| FGI-L02 · `test_fgi_l02_licensed_role_survives_order_and_rejects_relabeling` | 6 subtests | B1 ไม่ทวน role กับ construction; Foundation Audit ยืนยันเดิม |
| FGI-C01 · `test_fgi_c01_lost_unknown_content_cannot_win_arbitration` | 4 subtests | Unknown ที่ถูกลดหรือมี gap ชนะ ranking; Foundation Audit ยืนยันเดิม |
| FGI-M01 · `test_fgi_m01_fragment_cue_and_frame_share_text_view_mapping` | 2 subtests | RAW ของ Reference และ path ผิดร่วมกันยังผ่าน; Foundation Audit ยืนยันเดิม |
| FGI-O01 · `test_fgi_o01_foreign_nested_nominal_evidence_cannot_coalesce` | 2 subtests | Nested nominal ตรวจ shape แต่ยังรับ Lexeme ของ peer; Foundation Audit ยืนยันเดิม |
| FGI-A01 · `test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination` | 8 subtests | Typed coordination ยังรับ legacy endpoint ที่ scope/modality ผิด; Foundation Audit ยืนยันเดิม |
| FGI-P01 · `test_fgi_p01_invalid_registered_fragment_cannot_reach_realizer` | 2 subtests | Planner ทวนกับ record ผิดในทะเบียนและ B1 รับซ้ำ; Foundation Audit ยืนยันเดิม |
| Frozen S1-A02 · `test_a02_retains_unconfirmed_local_evidence_after_required_path_limit` | 1 method | Required search limit ทิ้ง local evidence; S1 Test-first และ Milestone 3 ยืนยันเดิม |

S01–S03 แยกเป็น typed decoder skips เดิม 3 methods. R03 เป็น dependency ของ P0 Delta แยกจาก skips ของ Broad. Owner Full Suite รวม Development Runner ที่อ่าน Git จึงอยู่ใน Owner gate. [FGI Baseline](thai-pilot-foundation-integrity-test-first.md#7-reproduced-failures-และผลราย-test-id) · [S1 Baseline](thai-pilot-r36-s1-test-first.md#8-phase-1--grammar-composition) · [Milestone 3](thai-pilot-r36-s2-milestone-3-partial-boundary-integrity.md#test-first-redgreen-และ-regression)

## Generalization และ Resource-only Transfer

R01 ตรึง Runtime และเพิ่มเฉพาะ sense valency 8/8 controls. R02 ตรึง Entry values และเพิ่มเฉพาะ complement row 8/8 Public controls. R04 ใส่ MOVE form เดียวกันแล้วเปลี่ยนเฉพาะ role ของ sense ซึ่งทดสอบร่วมกับการมี/ไม่มี cue และสลับ order ทั้งสองแบบ 16/16. กลไกที่พิสูจน์ได้คือ compilation ของความรู้ใหม่ใน construction เดิม. การประกาศ construction ใหม่ผ่าน schema, resource transfer หลัง B1 enforcement, held-out และความเข้าใจภาษาไทยทั่วไปยัง `NOT_TESTED`.

## Remaining Risks

ให้ Owner และ ChatGPT ตัดสินสิ่งที่จะทำกับ Frozen fixture ที่ตรึงพิกัดและการตรวจ snapshot trace ก่อนอนุมัติ Runtime. รักษา native independent focus และ legacy diagnostic coordinates ในรอบ implementation. C13 แยก known-answer Unicode จาก Public Thai control; ยังไม่มี positive assertion ภายใต้ construction เดิมที่ใช้ `\u0344` ใน argument. Remote CI, held-out, human surface evaluation, Linux, Windows, clean install และ Phase 2 Output Integrity ยัง `NOT_TESTED`.

## Change Integrity

- **Source integrity** · `python3 -B -` เทียบ path, mode, file hash หรือ symlink target ก่อน/หลัง Exit 0. จาก 330 รายการเดิม มี 326 รายการตรงเดิม รวม Runtime, Production, Knowledge Resources, Frozen Tests/Expected Results, datasets, pins, CI และ README. Protected manifest SHA-256 `6d090d621b170b2ec433532022718e12b9d77640ca0791d2764a82512ef1aedc`. แก้ DESIGN, Contract, Matrix และ non-Frozen assertions เดิม; เพิ่ม Delta test module และรายงานนี้. ไฟล์เดิมไม่มีการลบ. ตรวจย้อนการเพิ่มใน DESIGN แล้วได้ SHA-256 ตรงกับฉบับก่อนงาน
- **หลักฐานส่งตรวจ** · Contract SHA-256 `52031ba14abca2569667edaa718a34cb8df50860e12d9ee6b7e215ad9af02826`; Matrix `e353865b362f1bf4b09733081adfc305b2b73871adaf7ae9e49175f8128e4653`; เทสต์ P0 เดิมหลังซ่อม assertion `caa62622b2257aadec3b04c62aa09cd66154f8812d1f3e82480bb8475d22b5b4`; Delta test `b66e029a0dca4fcbcde65531a53dfa414f155cf6667255d7a3d1060a484fb7ff`
- **Closing Gate** · `python3 -B -` ตรวจเอกสาร 12 ไฟล์, ลิงก์ 589 จุด (541 local targets/anchors), UTF-8, fences, trailing whitespace 0, Bash syntax 3 blocks, Python AST 2 ไฟล์ และ Mermaid 9 แผนภาพ / 118 ลูกศรแบบ static, Exit 0. เทียบชื่อ, ทิศทาง และขอบของเส้นทางเดิมกับ Intake, B1, Arbitration และ Planner จาก source. Contract Repair ใช้ป้าย Proposed. README Python examples 3 รายการและ independent clause สองทิศผ่าน Exit 0. `python3.14 --version` ได้ 3.14.8 และ `./.venv/bin/python -B -m pip check` ได้ `No broken requirements found`, Exit 0
