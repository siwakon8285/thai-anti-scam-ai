# TASK-022 · Snapshot Binding and Lexical Lattice Root Cause Consolidation

**OPEN / NEEDS OWNER VERIFICATION**

บน CPython 3.14.8 จาก Python Framework ยืนยันสองต้นเหตุจาก Fixture. ซ่อมให้คงทะเบียนจาก Analysis จริงและให้ Producer สร้าง lattice จริง. Local replay ลด 29 Snapshot fixture errors และ 27 invalid adjacency errors เหลือศูนย์. **27 methods กลับมาผ่าน**. Runtime และ Frozen Expected Results คงเดิม.

## Root Cause และ Source Trace

1. **Snapshot Binding.** `real_anchor()` เดิมคืนเฉพาะ TextView กับ Candidate. `direct_admission()` สร้าง `AnalysisOrigin(source, None)` ใหม่ แล้ว `AnalysisSources.capture()` ไม่สถาปนา authority ใหม่ให้ view ที่ถูก bind แล้ว. Original Candidate เคยผ่าน B1 แต่ owner ที่ Fixture เพิ่งสร้างอยู่คนละ invocation. Fixture จึงตก `SNAPSHOT_BINDING_MISSING` ตั้งแต่ unmutated control. ตอนนี้ส่งต่อ Analysis และ registry เดิม. Direct B1 ใช้ exact registered owner ของ positive ก่อนทดสอบแต่ละ mutation. Negative Candidate เข้า validation กับ origin เดิมและยังต้องผ่าน path, evidence, coverage และ role checks. [P0 fixture](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L45) · [B1 control](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L163) · [Source binding](../experiments/thai_pilot/source_binding.py#L270)
2. **Lexical Lattice.** `analyze_readings()` และ equivalent-reading Fixture เดิมแทนผล `build_lattice()` ด้วย `({}, path)` ทั้งที่ TextView ไม่ว่าง. เมื่อ injected Candidate ตก Registration จริง Analyzer ไปถึง `_uncovered()` และปฏิเสธ adjacency ขาดที่ 0. Fixture ใช้ Producer จริงแล้วเก็บ exact TextView และ snapshot สำหรับ lexical edges. Connected-relation fixture ใช้ Lexeme ที่ compiler ออก ส่วน malformed legacy reference ถูก inject คู่กับ positive ที่ parser สร้างบน native path. Invalid test payload ยังคงตก. [Fixture boundary](../tests/test_thai_pilot_r36_s2_final_integrity.py#L24) · [Producer](../experiments/thai_pilot/lexicon.py#L98) · [Structural check](../experiments/thai_pilot/__init__.py#L194)
3. **Downstream.** F03 และ H03 ใช้ registered owners จาก Analysis เดียวกันและคง exact Frame/Relation checks ใน A/B และ B/A. FGI-P01 และ stale/invalid-index positives ใช้ทะเบียนที่มี Admission จริง. `NoneType.owner` ของ stale registration และ invalid selected indices หายเมื่อ positive ได้ proof จากต้นทาง. หลังซ่อมยังมี 5 `NoneType` records ใน legacy fixtures ที่ใช้ handcrafted evidence หรือ unlicensed fragment และ 1 S1 unpack error เดิม. Multi-frame normative control B-12 ยังคง per-frame proofs และ ABSTAIN ตามสัญญา. [Shared owners](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L447) · [Stale test](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L206) · [Normative multi-frame](../tests/test_thai_pilot_normative_exact_wire.py#L532)

Public pipeline สำหรับ `เขาไม่ดี.ซซซ` คืน UNSUPPORTED และรักษา OOV span. Normative F02 ยืนยันว่าพิกัด OOV ล้วนไม่ให้ role license. ภายหลังแก้ Graph stub แล้ว 23 records ที่เคย ERROR ไปถึง assertion เดิมและตกเป็น FAIL. ในกลุ่มนี้ historical tests ยังต้องการ scoped publication จาก unlicensed/handcrafted positive fixture. คง assertion และข้อความใน historical case ไว้เพื่อให้ Owner adjudicate ความเข้ากันได้. การเปลี่ยน error เป็น assertion failure ไม่ใช่การกู้ PASS. [Frozen/Normative F02](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L30) · [Established compatibility conflict](../docs/thai-pilot-independent-proof-contract.md#exact-wire-contract--final-adjudication)

## Test-first และ Regression Evidence

รัน exact methods และ subtests เดิมก่อนแก้ Fixture ด้วย `PYTHONHASHSEED=0` และ CPython 3.14.8. Broad ใช้ unittest discovery จาก repository root โดยแยก `tests.test_development_runner` ซึ่งเรียก Git. Wrapper บันทึก `TestResult` และอนุญาตเฉพาะ Python subprocess ของ tests ที่ตรวจไว้. [Before IDs](TASK_022_ROOT_CAUSE_BEFORE_IDS.json) · [After IDs](TASK_022_ROOT_CAUSE_AFTER_IDS.json)

| ชุด | Methods / Success | Failure / Error / Skip records | Exit |
| --- | --- | --- | --- |
| Broad ก่อนแก้ | 858 / 770 | 112 / 65 / 12 | 1 |
| Broad หลังแก้ | 858 / 797 | 120 / 6 / 12 | 1 |
| Focused หลังแก้ | 106 methods | 0 / 0 / 9 | 0 |
| P0 Fragment, Repair, Closure | 36 methods | 0 / 0 / 0 | 0 |

เทียบทุก Test ID และ Subtest ID พร้อม occurrence. 770 existing PASS methods คง PASS. กู้คืน 27 methods และ 51 failure/error records เดิม. 65 error records ก่อนแก้แยกเป็น 36 recovered, 23 ยังตกในรูป assertion failure และ 6 errors คงเดิม. จาก 112 failure records ก่อนแก้ กู้ 15 และเหลือ 97. พบ 6 passing subtests ที่ไปถึงได้หลังซ่อม precondition. ไม่พบเดิมที่ PASS แล้วตก หรือ ID ใหม่ที่ FAIL/ERROR จึงได้ `NEW_REGRESSION=0` ในขอบนี้.

- **Snapshot RED → GREEN.** 29 `SNAPSHOT_BINDING_MISSING` fixture errors เปลี่ยนเป็น PASS. รวม P0-C14 A/B และ B/A, P0-A08 borrowed predicate, shared PARTIAL และ FGI-P01. Unmutated control ได้ exact owner ก่อน mutation. Donor owner และ copied evidence ยังคงไม่ได้ Publication.
- **Graph RED → GREEN.** Adjacency errors 27 รายการหาย. Connected-clause control และ malformed legacy reference กู้ได้ 4 ordered subtests. อีก 23 รันถึง semantic assertion และคง BASELINE_RED. ชุด Graph Contract ตรวจ valid sparse adjacency, malformed adjacency, OOV spans และ lexical boundaries ผ่านใน Focused. [Graph controls](../tests/test_thai_pilot_snapshot_graph_repair.py#L21)
- **Owner 121 failures.** ข้อมูลที่ได้รับในรอบนี้เป็นจำนวนรวมและอาการหลัก. Local replay บันทึกและเทียบครบทั้ง 112 failure records ก่อนแก้และ 120 หลังแก้. ยังไม่มี Owner stdout/stderr ครบราย ID จึงยังจับคู่ 121 records หรือยืนยันส่วนต่างว่าเกิดจาก Development Runner ทั้งหมดไม่ได้.

Focused ใช้หกโมดูลตาม [H-179](TASK_022_FINAL_VERIFICATION.md#2-focused-replay-results) รวม P0 สามโมดูลและ targeted methods ด้านล่าง. ทุกคำสั่ง run ใช้ `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -B`.

- `test_fgi_p01_invalid_registered_fragment_cannot_reach_realizer`
- `test_connected_clauses_without_registered_relation_do_not_compete`
- `test_malformed_legacy_reference_cannot_break_candidate_grouping`
- `test_missing_or_stale_registration_cannot_rebind_old_candidate`
- `test_invalid_selected_indices_fail_closed_without_realization`

## Development Runner

`_check_snapshot()` ตรวจ pinned hashes, Runtime inventory เทียบ HEAD และ blob SHA-256 ก่อน Engine และ report generation. ผล `Runtime source file list differs from HEAD` เกิดในขั้น inventory. Development Runner tests delegate HEAD/inventory ไปยัง checkout จริง. งานนี้ไม่เปลี่ยน Runner, transport หรือ Source Integrity Gate.

Controlled filesystem check พบ Runtime 22 paths และ SHA-256 ตรง H-175 manifest. `_read_inputs()` ตรวจ pinned inputs 5 ไฟล์และ `_mapped_inputs()` คืน 32 cases. Render report JSON/Markdown จาก historical report artifact ได้ Exit `0`. ใช้ guard ที่ยุติหากมีการเรียก Git. ไม่มี HEAD จำลองและไม่ได้ใช้ผล renderer เป็นผล Engine run. Actual Source Integrity gate และ Developer Runner end-to-end ต้องใช้ candidate checkout ที่ Owner รับรอง. [Inventory gate](../scripts/development_runner.py#L84) · [Evaluation flow](../scripts/development_runner.py#L398) · [Owner command](TASK_022_FINAL_VERIFICATION.md#5-owner-full-suite-command)

## Changed Files และ SHA-256

Runtime diff ว่าง. เทียบ filesystem SHA-256 กับ H-179 inventory ก่อนทำงาน พบการเปลี่ยนใน test fixtures 7 ไฟล์และดัชนี H-180. เพิ่ม ledgers สองไฟล์และรายงานฉบับนี้. Production, Pilot Runtime, Knowledge Resources, Development Runner, README และ AGENTS ตรง baseline. Frozen executable files ที่อยู่ในกลุ่มนี้มีการแก้เฉพาะ setup/fixture. Assertions และ Expected Results เดิมคงอยู่. ค่าของรายงานที่บรรจุตารางเว้นไว้เพื่อหลีกเลี่ยง self-reference.

| Path | ก่อน | หลัง |
| --- | --- | --- |
| `reports/TASK_022_ROOT_CAUSE_AFTER_IDS.json` | เพิ่มใหม่ | `54c77934bfd520460d571a7465eb783d2a4982f40c8614153bedfab549c0ab74` |
| `reports/TASK_022_ROOT_CAUSE_BEFORE_IDS.json` | เพิ่มใหม่ | `427d35886f0788f428813c8621442afff29d8867e20bfd6c0a6237eb98c5d5ec` |
| `tests/test_thai_pilot_foundation_integrity.py` | `99fee06ed4243f5f623fa34a0cc0eba6bc1174c34c3db7a3db8d7f20291d464d` | `bf93f80432a2829f81285645e3ad074eea193e6e6bb1516fd622af2731d78243` |
| `tests/test_thai_pilot_r36_s2_evidence_repair.py` | `429c60fbf5693b401e221cae56fe2ad767af202fca89e6683ccd388a2b6b4b5c` | `4d9307946275a5a90aa452fdb91c31174a71ccedfa82abc1da0a90e191acbf2e` |
| `tests/test_thai_pilot_r36_s2_final_integrity.py` | `7d3b01faa991051a921c2270d786a6188a9021eb188adb65cf26f450952b3cea` | `302e8034df952cd640bb17598531237dcc15ae02b1012411997f0818c4c7173d` |
| `tests/test_thai_pilot_r36_s2_p0_contract_closure.py` | `bea25beabaf98c496c8beb6627cad270a9ba49a343d69d1a576a346616cf50be` | `3982da0a4daf0e15f562a8f90ed7a10563830893b6ee63d5a54319e46697bef9` |
| `tests/test_thai_pilot_r36_s2_p0_contract_repair.py` | `454a202b839c90b7bb26b25788425eb0a497d62238ca2d501938aa734289a501` | `d588a49e8e1fcea5ebb3973615e02b5e4fe04ff01094836caecac6ad3e248775` |
| `tests/test_thai_pilot_r36_s2_p0_fragment_contract.py` | `caa62622b2257aadec3b04c62aa09cd66154f8812d1f3e82480bb8475d22b5b4` | `df9e3c0cb08a6b6e83f7ead5b5eb7db96039dfe927bd4258591222ae42c6b497` |
| `tests/test_thai_pilot_r36_s2_partial_multiframe.py` | `3e2a1be3160c1430d0171e1a46a60b07ecd08843e2f601d70445fa2dd6b6c7bf` | `94160ca4074d12405357af0d158d487962225fdc6c3616d4461b0ff3aebdd245` |
| `DESIGN.md` | `0d00d9456bdc0e64ca7df6de3b4d9b835fada8cf9f522e660698a34279fb5a20` | `da83f3fdc92248f8f98a98541aef8c7088d346a5569882c0946055028ce623a1` |

## Closing Gate

ตรวจ README, DESIGN, AGENTS และแผนภาพ architecture กับ Runtime. การแก้ fixture ไม่เปลี่ยน Production/API หรือ data flow. `NOT_TESTED` สำหรับ Owner staged/clean Full Suite, actual HEAD Source Integrity, Remote CI, Linux/Windows, live Terminal และ Held-out. Normative historical/codec skips คง `BLOCKED_DEPENDENCY`. TASK-022 คง OPEN. ใช้ Owner Full Suite log ครบราย ID เพื่อสรุป suite ภายนอกและ adjudicate legacy BASELINE_RED.
