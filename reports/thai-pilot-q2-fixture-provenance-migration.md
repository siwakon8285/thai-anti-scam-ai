# TASK-022 Fixture Provenance Migration

**สถานะ `FIXTURE_PROVENANCE_MIGRATION_READY_FOR_INDEPENDENT_REVIEW`**

`fixture.q2` ใช้ quality Entry ที่ Snapshot Compiler สร้างจริง ทางอ่านทั้งห้าตำแหน่งมาจาก snapshot เดียวกันและใช้ object เดิมจนถึง Assessment Proof. Planner ส่ง Frame เดิมให้ Realizer และได้ข้อความเดิมทุกอักขระ. Frozen S2 ผ่าน 91/91 และผล Regression เท่ากับ baseline. [Development History](../DESIGN.md#h-148--featv01-contextual-conversation--task-022-fixture-provenance-migration)

## ต้นเหตุและการย้าย Fixture

Fixture เดิมสร้าง `Entry("สุภาพ", "QUALITY", "QUALITY", sense_id="fixture.q2")` โดยตรงและต่อเข้ากับสี่ตำแหน่งที่ใช้ `foundation_knowledge()`. Snapshot ดังกล่าวค้น `fixture.q2` ได้ศูนย์ผล. B1 ตรวจ CandidateOwner, Frame และหลักฐานใน lexical path แล้วได้ `ACCEPTED` ตามสัญญาปัจจุบัน. B1 จึงคืน exact Entry ที่ Fixture สร้างโดยตรงและ Planner ส่ง Frame ให้ Realizer ได้. Q2 เป็น `ROLE_COMPLEMENT` ภายใน Assessment โดยมี `role_head` เป็น `นักเรียน`. Candidate มี Fragment Reference และ Relation อย่างละศูนย์. [Q2 preflight](thai-pilot-final-foundation-integrity-repair.md) · [Frozen S2 mapping](thai-pilot-independent-proof-frozen-mapping.md#oracle-separation--current-source-replay) · [Exact Wire Contract](../docs/thai-pilot-independent-proof-contract.md#semantic-admission-and-publication-gate)

Fixture ใหม่ประกาศ `Source`, `Word`, `Sense` และ `Form` ในหน่วยความจำ. `read_resource(StringIO(...))` ตรวจ Resource ก่อน `_build_snapshot` ประกอบเข้ากับ `foundation_knowledge().resources`. ใช้เส้นทาง compile resource bundle เดียวกับ knowledge profiles ของ Pilot. Public `build_knowledge(..., base=...)` สำหรับ local supplement ใช้ข้อจำกัดอีกชุดสำหรับ grounded `QUALITY`. Fixture ใช้ bundle ใน RAM ตามขอบที่อนุมัติและ Resource ต้นฉบับคงเดิม. Lattice สร้าง Lexeme จาก snapshot และ TextView ต้นฉบับ. Fixture เลือกทางอ่านเต็มข้อความ `PERSON COPULA ROLE_NOUN NEG QUALITY` ที่ quality Entry ตรงกับ `snapshot.sense("fixture.q2")` ด้วย `is`. [Fixture setup](../tests/test_thai_pilot_r36_s2_phase1.py#L294) · [Fixture compiler call](../tests/test_thai_pilot_r36_s2_phase1.py#L570) · [Compiler](../experiments/thai_pilot/knowledge.py#L488) · [Foundation profile](../experiments/thai_pilot/knowledge_r17.py#L128) · [Lexical Lattice](../experiments/thai_pilot/lexicon.py#L72)

```mermaid
flowchart LR
    subgraph Before ["ก่อนย้าย Fixture"]
        BO["Foundation Snapshot · สี่ตำแหน่ง"] --> BC["Fixture Candidate"]
        BQ["Manual Entry · quality ไม่มี Snapshot เจ้าของ"] --> BC
        BC --> BP["B1 · AssessmentProof"]
        BP --> BL["Planner · proof และ basis"]
        BL --> BR["Realizer · exact Frame"]
    end
    subgraph After ["หลังย้าย Fixture · เส้นทางที่รันจริง"]
        AO["Fixture Resource ใน RAM"] --> AS["Snapshot Compiler · ออก Entry"]
        AS --> AL["Lexical Lattice · ใช้ Entry เดิมทั้งห้าตำแหน่ง"]
        AL --> AC["Fixture Candidate และ Registry"]
        AC --> AP["B1 · AssessmentProof"]
        AP --> AG["Planner · proof และ basis"]
        AG --> AR["Realizer · exact Frame"]
    end
```

Q2 เข้า Runtime ที่ `planner_input` ซึ่งเป็น handoff หลัง Arbitration และใช้ `AnalysisSources.capture`, B1, Planner และ Realizer จริง. เทสต์ตรวจ Fixture นี้ตั้งแต่ compiler และ lattice โดยใช้ Candidate ที่ setup ทดสอบประกอบ. การเลือกทางอ่านของ Public Grammar และ Arbitration สำหรับ Q2 อยู่นอกเส้นทางนี้. [Fixture handoff](../tests/test_thai_pilot_r36_s2_phase1.py#L129) · [B1](../experiments/thai_pilot/assessment_binding.py#L382) · [Planner](../experiments/thai_pilot/planner.py#L347) · [Realizer](../experiments/thai_pilot/realization.py#L18)

## Entry Ownership และ Semantic Handoff

Replay Frozen method จากไฟล์ก่อนแก้ใน RAM เทียบกับไฟล์หลังแก้. Trace ตรวจ `is` ย้อนจาก `AssessmentProof.slots` ถึง Candidate, ผล Lattice และ Entry ที่ `KnowledgeBase.sense` คืนจริง. Snapshot ก่อนแก้สำหรับสี่ตำแหน่งคือ `223b877970e46fd36ba1eeae69c16b4f3c963541472bef5a7d8c67cb3a59bbc4`. หลังแก้ทั้งห้าตำแหน่งอ้างถึง snapshot ที่ compile ครั้งเดียวใน trace คือ `8a8cc1558704a3536e40d2535aff66e5534affd6a338b18decb67aed26f19ee0`. Digest บอกชุดข้อมูลที่ใช้. เทสต์ใช้ object identity ตรวจเจ้าของ.

| Proof slot | Sense ID | RAW และ NFC ก่อน/หลัง | Entry ตรง snapshot ก่อน | Entry ตรง snapshot หลัง |
| --- | --- | --- | --- | --- |
| subject | `s.009` | `[0, 3)` `EXACT` | ใช่ | ใช่ |
| copula | `s.120` | `[3, 7)` `EXACT` | ใช่ | ใช่ |
| role_head | `s.134` | `[7, 15)` `EXACT` | ใช่ | ใช่ |
| negation | `s.055` | `[15, 18)` `EXACT` | ใช่ | ใช่ |
| quality | `fixture.q2` | `[18, 23)` `EXACT` | ขาด Entry ใน snapshot | ใช่ |

เทียบก่อนและหลังแล้ว Frame, clause, RAW/NFC evidence values, semantic fields ของ Entry, selected indices, proof paths และ Plan ตรงกัน. ในแต่ละ replay `proof.frame` และ Frame ที่ Realizer รับเป็น object เดียวกับ Candidate Frame. ทุก slot ใช้ Lexeme เดียวกับที่ Candidate เก็บ และใช้ Evidence object เดียวกับ Frame. `Plan.basis` ตรงกับ `proof.paths`. Assessment อยู่ใน `DIRECT` scope, `ASSERTED` modality โดย polarity ของ Frame เป็น `POSITIVE` และ modifier เป็น `NEGATIVE`. ผล `ACKNOWLEDGE_ENTITY` คือ `เข้าใจครับ คุณบอกว่าผมเป็นนักเรียน และประเมินบทบาทนั้นว่า«ไม่สุภาพ»`. Replay ก่อน/หลัง Exit 0.

`AssessmentProof` ปัจจุบันมี `owner`, `frame`, `clause`, `relation_bindings` และ `slots`. `AnalysisOrigin` เก็บ `view` กับ `turn`. การย้อนถึง Snapshot ข้างต้นจึงใช้การสังเกต object ที่ compiler/lattice ส่งออกภายในเทสต์. Runtime ยังตรวจ Knowledge Snapshot ownership จาก Proof ด้วยตัวเองไม่ได้. Negative control ที่สลับ Snapshot ตรวจการคัดทางอ่านใน Fixture setup. SAP-K02 ยัง RED 4 subtests ที่ Runtime intake. [Proof fields](../experiments/thai_pilot/assessment_binding.py#L57) · [AnalysisOrigin](../experiments/thai_pilot/source_binding.py#L13) · [SAP-K02](../tests/thai_pilot_semantic_admission_audit.py#L200)

## Test-first RED/GREEN

รัน `python3 -B -m unittest -v tests.test_thai_pilot_q2_provenance` ก่อนเปลี่ยน Fixture. รันซ้ำหลังเปลี่ยน โดยใช้ expected results ของเทสต์ชุดเดียวกัน. [Non-Frozen tests](../tests/test_thai_pilot_q2_provenance.py)

| Non-Frozen check | ก่อนย้าย | หลังย้าย |
| --- | --- | --- |
| `test_q2_path_uses_exact_compiler_entries_from_one_snapshot` | FAIL · compiler ออก Q2 snapshot 0 ชุด | PASS · compiler ออก 1 ชุดและออก exact Entry ทั้ง 5 ตำแหน่ง |
| `test_q2_keeps_candidate_frame_evidence_and_realizer_identity` | PASS · Planner และ Realizer คง exact Frame | PASS · exact owner, Frame, Evidence และ proof paths คงเดิม |
| `test_q2_fixture_rejects_equal_entries_from_a_different_snapshot` | FAIL · setup เดิมไม่เข้า Lattice seam และไม่ยก `ValueError` | PASS · compile Resource ชุดเดิมซ้ำได้ Entry ค่าเท่ากันและ digest เดียวกัน แต่คนละ object. คัดทางอ่านนี้ออกก่อน `planner_input` |
| รวม PASS / FAIL / SKIP / ERROR · Exit | **1 / 2 / 0 / 0 · 1** | **3 / 0 / 0 / 0 · 0** |

## Regression

รัน pre/post ด้วย `python3 -B -` ใช้ `unittest`, `sys.setprofile` และ audit hook บน CPython 3.14.8, Unicode 16.0.0, macOS arm64. Guard hits 0 ทั้งสองรอบ. Frozen S2 ใช้ 9 โมดูล `tests.test_thai_pilot_r36_s2_{cache_nested,evidence_repair,final_integrity,grammar_composition,milestone2,milestone3,partial_multiframe,phase1,shared_partial_ownership}`. Broad ใช้ `tests/test_thai_pilot*.py` และ Session/Publication modules ตาม baseline เดิม โดยแยก P0, IPS และ Q2 ออก. คงขอบ read-only โดยเว้น `test_cli_default_and_toggles`, `test_cli_import_and_local_supplement`, `test_preview_matches_written_v3_for_contextual_and_mixed_selections` และ `test_context_preview_cancel_reset_and_reply_flush_failure`. [Baseline และขอบชุดตรวจ](thai-pilot-final-foundation-integrity-repair.md#pre-repair-red-and-regression) · [14-method trace](thai-pilot-final-proof-adjudication.md#หลักฐานร่วมที่ตรวจได้ใน-14-methods)

ตัวเลขในคอลัมน์ผลเรียงเป็น PASS / FAIL / SKIP / ERROR ในระดับ method. FAIL รวม method ที่มี failing subtest. ชุดที่ซ้อนกันแสดงแยกตามขอบตรวจ.

| ชุด | ก่อนย้าย · Exit | หลังย้าย · Exit | Subtests PASS / FAIL หลังย้าย |
| --- | ---: | ---: | ---: |
| Frozen S2 รวม Cache, Nested Grammar, Shared PARTIAL, Multi-frame | 91 / 0 / 0 / 0 · 0 | 91 / 0 / 0 / 0 · 0 | 402 / 0 |
| Frozen S2 14 methods ที่เคยขัดกับ P0-F02 | 14 / 0 / 0 / 0 · 0¹ | 14 / 0 / 0 / 0 · 0 | 58 / 0 |
| Frozen S1 และ Phase 1 | 38 / 1 / 3 / 0 · 1 | 38 / 1 / 3 / 0 · 1 | 209 / 0 |
| R35 | 10 / 0 / 0 / 0 · 0 | 10 / 0 / 0 / 0 · 0 | 45 / 0 |
| Session Isolation และ Publication | 66 / 0 / 0 / 0 · 0 | 66 / 0 / 0 / 0 · 0 | 483 / 0 |
| Broad Regression | 416 / 8 / 3 / 0 · 1 | 416 / 8 / 3 / 0 · 1 | 1813 / 26 |
| P0 Fragment Contract | 7 / 12 / 0 / 0 · 1 | 7 / 12 / 0 / 0 · 1 | 42 / 78 |
| P0 Contract Repair | 3 / 8 / 0 / 0 · 1 | 3 / 8 / 0 / 0 · 1 | 37 / 41 |
| P0 Contract Closure | 3 / 3 / 0 / 0 · 1 | 3 / 3 / 0 / 0 · 1 | 20 / 18 |
| P0 Non-Frozen Fixtures | 4 / 7 / 0 / 0 · 1 | 4 / 7 / 0 / 0 · 1 | 68 / 91 |
| IPS ที่เลือก | 7 / 7 / 0 / 0 · 1 | 7 / 7 / 0 / 0 · 1 | 22 / 13 |
| PSR Native | 6 / 0 / 0 / 0 · 0 | 6 / 0 / 0 / 0 · 0 | 38 / 0 |
| SAP | 3 / 4 / 0 / 0 · 1 | 3 / 4 / 0 / 0 · 1 | 12 / 14 |
| Resource-only Transfer · focused replay | รวมในชุดข้างต้น | 7 / 0 / 0 / 0 · 0 | — |
| Q2 Frozen method · focused trace | 1 / 0 / 0 / 0 · 0 | 1 / 0 / 0 / 0 · 0 | — |

¹ ก่อนย้ายสกัด 14 outcomes จากรอบ 91 methods. หลังย้ายรัน 14 methods แยก. รายการเดิมให้ positive B1 admissions 77 ครั้ง (intake 26, Planner 47, direct 4) และส่ง exact Frame ถึง Realizer 36 ครั้งในแต่ละรอบ. Publication receipts ใน 14 methods เป็น 0 ทั้งสองรอบ. Resource-only replay ยืนยันชุด R35, Frozen LINK/QUALITY, Cache Mixed Snapshot, Nested Grammar, PSR-K01 และ SAP-K01 ครบ 7 methods ด้วย Python เดิม. [R35 Transfer](../tests/test_thai_pilot_r35.py#L313) · [Frozen Resource-only](../tests/test_thai_pilot_r36_s2_final_integrity.py#L189) · [Native Resource-only](../tests/thai_pilot_proof_reconciliation_audit.py#L126)

- **BASELINE_RED** · S1-A02 จำนวน 1 method-level failure. Broad รวม S1-A02 และ FGI 7 methods/26 failing subtests. P0/IPS/SAP คงผล RED ตาม baseline รวม P0-F02 6 subtests. P0-R03 และ SAP-S02 มี method-level failure อย่างละ 1 นอกตัวเลข subtests.
- **SKIP** · 3 methods เดิมใน S1 และ Broad ได้แก่ S1-S01/S02/S03 กลุ่ม typed decoder.
- **Unexpected Failure / ERROR** · 0 ใน scoped Regression. เทียบชุดเดิมด้วย method ID, failure count, skip ID และ exact trace. การตรวจ README ครั้งแรกใช้ strategy ผิดสำหรับ PARTIAL สองทิศ. Frozen oracle ระบุ `ACKNOWLEDGE_SCOPED` และการตรวจซ้ำตาม oracle เดิมผ่าน. [Frozen partial strategy](../tests/test_thai_pilot_r36_s2_cache_nested.py#L266)

## Change Integrity และ Closing Gate

ตรวจ path, SHA-256 และ file mode ก่อน/หลังในขอบโครงการที่อนุญาต. จาก 350 ไฟล์ตั้งต้น 348 ไฟล์ตรงกัน รวม Experimental Runtime, Production, Knowledge Resources, Frozen ไฟล์อื่น, Expected Results และ CI. เปลี่ยน 2 ไฟล์คือ Phase 1 fixture setup และ Development History. เพิ่มรายงานนี้กับ Non-Frozen test 2 ไฟล์. ไม่มีรายการหายและไม่มี symlink ใน inventory ที่ตรวจ. การตรวจ symlink ใช้ target จาก `readlink` เมื่อพบ link. ใช้คำสั่ง filesystem และ Python ภายในขอบที่อนุมัติ. การใช้ Git เป็นศูนย์.

| ไฟล์ | Mode ก่อน/หลัง | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- | --- |
| `tests/test_thai_pilot_r36_s2_phase1.py` | `100644` / `100644` | `4b86f9cf7c9e61b29cecb2231ae39e1fed3436dcee040d5764868096e924baba` | `35bff6359b179ac69ced9dd061299ddab96ca61d6a2ebd701d8d8139cdeb1962` |

เทียบ byte segments ของ Phase 1 แล้วต่างเฉพาะบรรทัด setup 296–300 และ helper หลัง EOF เดิม. Assertions และ expected values เดิมตรงทุกไบต์. ทั้ง 13 method IDs และตำแหน่งเดิมในไฟล์คงอยู่. Frozen mapping ทั้ง 91 source anchors ยังตรงกับ method จริง. [Frozen mapping](thai-pilot-independent-proof-frozen-mapping.md#oracle-separation--current-source-replay)

README และแผนภาพ Runtime เดิมยังตรงกับซอร์สในขอบงานนี้. ทวน Python examples 3 รายการและ Public Pilot 5 กรณี ผ่านด้วย Exit 0. `python3.14 --version` ให้ 3.14.8 และ `.venv/bin/python -B -m pip check` รายงาน `No broken requirements found`. ตรวจ 11 Markdown files, 884 local links, Mermaid 7 flowcharts/111 edges แบบ static และ Bash 3 blocks ผ่าน Exit 0. แผนภาพในรายงานระบุเส้นทาง Fixture ที่รันจริง. TASK-022 คง `[ ]` ระหว่างรอการตรวจอิสระและ Merge ที่ Owner ยืนยัน. [README](../README.md) · [Development Progress](../DESIGN.md#development-progress)

## ข้อจำกัดและ NOT TESTED

- การตรวจ Snapshot authority ที่ B1/Planner ของ Runtime ยังอยู่ใน gap เดิมตาม SAP-K02. ผล Q2 รอบนี้พิสูจน์การย้อนจาก exact Proof Entry ถึง snapshot เจ้าของใน Fixture. การปิด gate นี้ใน Runtime อยู่นอกขอบ migration.
- `NOT TESTED` สำหรับ Public Grammar สร้าง exact `fixture.q2` Candidate, post-repair Runtime gate, หรือ Native role-free positive. Public OOV smoke สองทิศคืน `UNSUPPORTED` และขอบ unknown ตรงตามตัวอย่างใน README.
- `NOT TESTED` สำหรับ Owner Full Suite ที่รวม Git-dependent Development Runner, Terminal live/relocation, remote CI/Merge, clean clone, Linux/Windows/mobile, Mermaid แบบ render, performance, Human Evaluation และ Held-out Evaluation. [Quality Gate](../AGENTS.md#source-integrity-ก่อน-commit-และ-push) · [Development Runner](../scripts/development_runner.py)
