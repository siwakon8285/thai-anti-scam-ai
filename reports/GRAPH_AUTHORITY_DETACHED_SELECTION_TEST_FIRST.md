# TASK-022 Graph Authority & Detached Selection

**สถานะ `TEST_FIRST_RED_READY_FOR_INDEPENDENT_REVIEW` · 2026-12-08**

ทดลองด้วยหลักฐานจาก Public Analyzer ยืนยันว่า Graph issuer สามารถเปลี่ยน authority ของ Lexeme ที่ Analysis อื่นออกไว้ได้ และ detached capture สามารถส่ง Candidate ที่ Registration ปฏิเสธไปถึง Realizer ได้. Non-Frozen Test-first ได้ **3 PASS / 11 Behavioral RED methods** โดยมี Fixture Error และ Test Error อย่างละ 0. Runtime Repair และผล GREEN หลังแก้รอ Owner และ ChatGPT ตรวจรับ. TASK-022 คง OPEN. [Proposed Contract และ Publication Gate](../docs/thai-pilot-graph-authority-detached-selection-contract.md)

## สาเหตุและการติดตาม Evidence

1. **Issuer ตรวจ Graph container แต่ยังไม่ตรวจผู้สร้างแต่ละองค์ประกอบ.** `infer_edges()` สร้าง witness ของ head, NounProof และ operand evidence. `matches()` ตรวจ identity ที่เชื่อม object ภายใน witness และตรวจค่าที่ใช้ตีความ. Probe ยืนยันว่า Analysis A และ B ของข้อความเดียวกันมี Origin และ TextView คนละ object ทั้งที่ใช้ exact Snapshot และ NounGraph เดียวกัน. Proof ของ A และ B เท่ากันตามค่า แต่คนละ object. การสลับ head ของ witness A เป็น head ที่ B ออกให้จึงผ่านการตรวจที่ `_graph_readings()` ได้. [Witness และ producer](../experiments/thai_pilot/noun_inference.py#L53) · [Graph discovery](../experiments/thai_pilot/__init__.py#L453)
2. **การเขียน authority ทับทำให้เจ้าของเดิมเสียสิทธิ์.** `discovered[key] = witness` ใช้ข้อเสนอสุดท้ายของ key. `issue_graph_edges()` ตรวจ exact Snapshot ของ Analysis ที่รับและ exact Graph ของ witness จากนั้นเขียนทั้ง registry ของ lexical edge และ `invocation.graph_edges` โดยทับ record ที่ key เดิม. เมื่อ foreign witness มาท้าย valid edge ของทางอ่านนั้นหายจากผล และ foreign edge resolve ใต้เจ้าของใหม่. ใน contrast แบบ fresh edge การสร้าง Lexeme ใหม่ยังใช้ exact foreign NounProof และ evidence มาขอสิทธิ์ได้. การแก้ภายหลังเฉพาะที่ Registration จึงช้าเกินไปสำหรับรักษา authority และ valid hypothesis ที่ถูกแทนแล้ว. [Graph discovery](../experiments/thai_pilot/__init__.py#L453) · [Issuer](../experiments/thai_pilot/source_binding.py#L121) · [Edge registry](../experiments/thai_pilot/lexicon.py#L36)
3. **Detached capture สร้าง selectable owner ก่อนรู้ผล Admission.** Registration ปกติตรวจ structure, path authority, evidence และ Candidate invariants แล้วจึงคืน owner ให้ Graph grouping. Probe พบว่า Candidate ที่ใช้ foreign NounProof ได้ `FOREIGN_GRAPH_PROOF` และ resolve invocation ไม่ได้. Candidate ที่ตัด subject edge ออกจาก path ผ่าน `issue_candidate()` และ resolve invocation ได้ แต่ Registration ปฏิเสธด้วย `SOURCE_GAP`. `capture()` เก็บ owner ทั้งสองแบบและไม่ใช้ผลปฏิเสธคัด selectable list. Candidate ที่ใช้ Frame objects ร่วมกับ valid Candidate ยังทำให้ `owner_of_projection()` คืน `None` ได้ในทั้งสองลำดับ. [Registration](../experiments/thai_pilot/__init__.py#L67) · [Capture, projection และ select](../experiments/thai_pilot/source_binding.py#L208)
4. **Planner handoff ยังขาดการตรวจ general admission สำหรับ Graph-backed assertion.** `_result()` ตรวจ index และรูปของ Candidate แล้วส่ง Frame ที่ได้รับมาให้ Planner. `SourceSelection.owner_issue()` ตรวจ owner/origin/Turn และ cutoff ตามจุดที่ถูกเรียก. Planner มี admission สำหรับ assessment แต่เส้นทาง event ที่ทดลองสามารถ realize ได้จาก detached payload โดยไม่มีผลรับ Candidate ครบถ้วน. Foreign-only handoff คง index `(0,)`, 1 Frame และเรียก Realizer 2 ครั้ง. Direct Planner handoff ด้วย path-issued owner ที่ตก coverage เรียก Realizer 2 ครั้งเช่นกัน. [Analysis result](../experiments/thai_pilot/__init__.py#L134) · [Owner validation](../experiments/thai_pilot/source_binding.py#L282) · [Planner และ event realization](../experiments/thai_pilot/planner.py#L629)

### Evidence Lifecycle ที่ตรวจพบใน Runtime ปัจจุบัน

```mermaid
flowchart LR
    L["Lexical Lattice: head จาก Analysis ปัจจุบัน"] --> W["GraphEdgeWitness: head, operand และ Proof"]
    W --> D["Graph Search: เก็บ witness ล่าสุดของ key"]
    D --> I["Graph Issuer: เขียน edge และ witness ใน registry"]
    I --> R["Registration: ตรวจ path, Graph proof และ coverage"]
    R -->|ผ่าน| A["Arbitration: ใช้ valid Candidate"]
    R -->|ตก| X["Rejection: FOREIGN_GRAPH_PROOF หรือ SOURCE_GAP"]
    X -.->|controlled detached handoff| C["Capture: เก็บ owner โดยยังไม่มี full admission"]
    C --> S["Selection: resolve จากรายการ owner"]
    A --> S
    S --> P["Planner: รับ Frame projection"]
    P --> F["Realizer: event path ที่ทดลอง"]
```

## ผล Test-first

Positive controls ใช้ Public Analyzer จาก `foundation_knowledge()` และรับ exact owner, lexical head, NounProof, Evidence และ witness ที่ Runtime สร้างจริง. Unique reading ใช้ข้อความสมมติ `เขาดื่มโกโก้`. กรณีกำกวมใช้ native alternatives และ Knowledge A/B ใน RAM. การสลับ witness หรือ Candidate เป็น controlled intervention ที่ internal handoff หลังได้หลักฐานจริง. การทดลองจึงพิสูจน์พฤติกรรมที่ boundary นั้น ส่วนการเข้าถึงช่องว่างด้วยข้อความอย่างเดียวเป็น `NOT_TESTED`. [Non-Frozen tests](../tests/test_thai_pilot_graph_authority_detached_selection.py)

| Test ID (method) | Expected | Actual |
| --- | --- | --- |
| `test_same_owner_native_issuance` | Native Analysis และ Candidate resolve exact authority และ NounProof เดิม | PASS |
| `test_repeated_same_owner_issuance_is_idempotent` | Replay exact witness คง edge, owner และ canonical witness | PASS ทั้ง `repeat=1` และ `repeat=2` |
| `test_equal_witness_cannot_replace_original_same_owner_authority` | Value-equal witness copy แทน canonical witness ไม่ได้ | RED · registry ใช้ copy |
| `test_foreign_issued_proof_cannot_move_between_analyses` | Issuer คืน 0 edges, เจ้าของเดิมยัง resolve, Analysis ผู้รับไม่มีสิทธิ์ | RED · ได้ `(1, False, True)` เทียบ `(0, True, False)` |
| `test_fresh_edge_cannot_adopt_foreign_proof_and_evidence` | Fresh edge ที่ใช้ exact foreign proof/evidence ไม่ได้รับสิทธิ์ | RED · ได้ `(1, True)` เทียบ `(0, False)` |
| `test_direct_issuer_checks_nested_operand_evidence` | Nested foreign Evidence ที่ค่าเท่ากันไม่ผ่าน | RED · ได้ `(1, True)` เทียบ `(0, False)` |
| `test_foreign_predicate_cannot_rebind_a_current_proof` | Foreign head ถูกปฏิเสธและ exact current witness คงเดิม | RED · ได้ `(1, False)` เทียบ `(0, True)` |
| `test_mixed_owner_witness_preserves_both_snapshots_in_both_offer_orders` | คง valid edge และสิทธิ์ A/B ทั้งสองทิศพร้อม native ambiguity 2 alternatives | RED เมื่อ `foreign_first=False` ทั้ง `source_is_foundation=True` และ `False`. ได้ `(True, False, False, True)` เทียบ `(False, True, True, False)` ตามลำดับ foreign edge ในผล, current edge ในผล, donor authority, recipient foreign authority. `foreign_first=True` PASS ทั้งสองทิศ. Native `AMBIGUOUS / CLARIFY_GRAPH_SENSE`, 2 alternatives และ 0 Realizer คงเดิมทุกทิศที่รัน |
| `test_detached_capture_keeps_valid_exact_candidate` | Capture/Select valid owner และ exact Graph proof ได้ | PASS |
| `test_rejected_foreign_candidate_cannot_be_captured_as_selectable` | หลัง `FOREIGN_GRAPH_PROOF` จำนวน capture/select owners เป็น `(0, 0)` | RED · ได้ `(1, 1)` |
| `test_path_issuance_cannot_replace_complete_admission` | หลัง `SOURCE_GAP` จำนวน capture/select owners เป็น `(0, 0)` | RED · ได้ `(1, 1)` |
| `test_mixed_capture_keeps_valid_projection_in_both_candidate_orders` | Valid owner ยังเลือกได้, exact projection resolve, foreign select ว่าง | RED ทั้ง `foreign_first=False` และ `True`. Valid exact Candidate และ proof ยังเลือกได้ แต่ capture count/projection match/foreign select count ได้ `(2, False, 1)` เทียบ `(1, True, 0)` |
| `test_foreign_only_detached_result_has_no_selected_frame_or_realization` | `ABSTAIN` หรือ `UNSUPPORTED`, 0 selected indices, 0 Frames, 0 Realizer | RED · ได้ `((0,), 1, 2)` เทียบ `((), 0, 0)`. Probe แยกยืนยัน `SUPPORTED / ACKNOWLEDGE_EVENT` |
| `test_planner_rejects_owner_with_path_issuance_but_no_admission` | Direct handoff `ABSTAIN` หรือ `UNSUPPORTED` และ 0 Realizer | RED · 2 calls. Probe แยกยืนยัน `ACKNOWLEDGE_EVENT` แม้ Registration ปฏิเสธด้วย `SOURCE_GAP` |

| ชุด | Methods | PASS | Behavioral RED | Fixture Error | Test Error | SKIP | Exit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Issuer Authority | 8 | 2 | 6 | 0 | 0 | 0 | 1 |
| Detached Selection | 6 | 1 | 5 | 0 | 0 | 0 | 1 |
| รวม | 14 | 3 | 11 | 0 | 0 | 0 | 1 |

มี failure observations 13 รายการ รวม 4 failing subtests และ 9 method-level failures. มี passing subtests 4 รายการ. SHA-256 ของ Test-first oracle คือ `41e0900da1a85fa8ae35079c0d021d53bb747923874d2c80235bda68305b1b45`.

```sh
PYTHONHASHSEED=0 python3 -B -m unittest -v tests.test_thai_pilot_graph_authority_detached_selection
```

ผลข้างต้นใช้ `unittest` โหลด module เดียวกันผ่าน runner ใน RAM ที่แยก outcome ของ methods และ subtests. Phase Runtime Repair และการยืนยัน GREEN เป็น `BLOCKED_PENDING_INDEPENDENT_REVIEW`.

## Regression Matrix

รัน CPython 3.14.8 บน macOS arm64, Unicode 16.0.0, `PYTHONHASHSEED=0` ด้วย `python3 -B -` และ `unittest` ใน RAM. Python audit hook กั้น subprocess, network, file writes และพาธต้องห้าม ผล `Guard hits []`. ไม่เรียก Full Suite ที่มี DevelopmentRunner เรียก Git. Scope ของ Broad 460 คงตัวกรองเดิมและแยก targeted modules ออกจาก denominator. [ก่อนหน้าและขอบเขต Broad](GRAPH_PROOF_OWNERSHIP_RUNTIME_REPAIR.md) · [DevelopmentRunner](../scripts/development_runner.py#L53)

| ชุด | PASS | FAIL methods | ERROR methods | SKIP methods | BLOCKED subtests | Exit | เทียบ Baseline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Graph Proof Ownership | 9/9 | 0 | 0 | 0 | 0 | 0 | 6 passing subtests คงเดิม |
| Graph Budget | 3/3 | 0 | 0 | 0 | 0 | 0 | 4 passing subtests คงเดิม |
| Search Budget Preservation รวม Graph Budget | 10/10 | 0 | 0 | 0 | 0 | 0 | ตรงเดิม |
| Authoritative Replay | 5/5 | 0 | 0 | 0 | 0 | 0 | ตรงเดิม |
| TASK-022G | 8/8 | 0 | 0 | 0 | 0 | 0 | ตรงเดิม |
| Cache/Session Provenance | 6/6 | 0 | 0 | 0 | 0 | 0 | ตรงเดิม |
| Frozen S1-A02 | 2/3 | 0 | 1 | 0 | 0 | 1 | Baseline Fixture Error |
| Frozen S1 | 36/42 | 2 | 1 | 3 | 0 | 1 | BASELINE_RED และ SKIP เดิม |
| Frozen S2 | 47/91 | 33 | 11 | 0 | 0 | 1 | BASELINE_RED และ ERROR เดิม |
| Normative Exact Wire | 97 PASS subtests | 0 | 0 | 0 | 9 | 0 | 18 methods, 15 ผ่านครบ, 3 มี BLOCKED เดิม |
| R35 | 10/10 | 0 | 0 | 0 | 0 | 0 | ตรงเดิม |
| Session / Publication | 20/20 | 0 | 0 | 0 | 0 | 0 | ตรงเดิม |
| Broad Regression | 383/460 | 46 | 28 | 3 | 0 | 1 | BASELINE_RED และ SKIP เดิม |

โหลด 11 ชุด regression ด้วย selection เดิมก่อนและหลังเพิ่มเทสต์. เปรียบเทียบ SHA-256 ของ Test ID inventory และผลราย Test ID/Subtest ID พร้อมชนิดและรายละเอียดของ FAIL/ERROR/SKIP. ตรงกันครบ 23 สรุปและบรรทัดผล รวมทั้งตรงกับ baseline ของรอบ Graph Ownership Repair. Broad มี 104 FAIL, 65 ERROR และ 3 SKIP records. Frozen S2 มี 67 FAIL และ 34 ERROR records. Frozen S1-A02 มี `ValueError` เดิมจาก fixture unpack เมื่อ Candidate ตก `FOREIGN_LEXICAL_PATH`. นับเป็น Fixture Error เดิม แยกจาก Behavioral RED ใหม่. Unexpected Regression = 0 ในชุดที่รัน.

## Change Integrity

เปรียบเทียบ SHA-256, file mode และ symlink target ใน inventory ของ repository root, `.github/`, `datasets/`, `docs/`, `experiments/`, `reports/`, `scripts/`, `tests/` และ `thai_ai/`. เก็บก่อน 400 paths และหลัง 403 paths. เปลี่ยนเฉพาะ `DESIGN.md` ที่ Development History. เพิ่ม contract, report และ Non-Frozen test อย่างละ 1 ไฟล์. มี 399 paths เดิมที่ตรงกันทุกค่า, 0 deletions, 0 mode changes และ 0 symlink target changes. Runtime, Production, Knowledge Resources, Frozen Tests และ Expected Results ตรงก่อนเริ่ม. ไม่มีการใช้ Git หรือเปิดพาธต้องห้าม.

ไฟล์เดิมที่แก้และไฟล์ใหม่ทุกไฟล์มี mode `0644`. SHA-256 ของ `DESIGN.md` ก่อนแก้คือ `e98479468d5bd45e0463ec91354d479fe86e78fa696ad3b26237d54650028d44` และหลังแก้คือ `40f830dbcceb9b53ba1906c3e930f9b8110072a705cdee8685a577021612e8aa`.

Documentation consistency เทียบ README กับคำสั่งและ architecture ที่ใช้งาน และคง README เดิม. History เพิ่ม H-165 และ TASK-022 คง `[ ]`. ตรวจลิงก์และ anchors 169 รายการ, Mermaid โครงสร้างและทิศทางเทียบซอร์ส 16 แผนภาพ, README shell syntax 3 blocks และ Python examples 3 blocks ได้ Exit 0. การ render Mermaid และแพลตฟอร์มอื่นเป็น `NOT_TESTED`. แผนภาพในรายงานแสดงเส้นทางปัจจุบันและ controlled intervention ส่วนแผนภาพ proposed อยู่ใน Contract. [README](../README.md) · [Development History](../DESIGN.md#h-165--featv01-contextual-conversation--task-022-graph-authority-and-detached-selection-test-first)

## Remaining Foundation Gaps

| ระดับ | ประเด็น | สถานะและขอบเขต |
| --- | --- | --- |
| P0 | Graph authority immutable และ nested producer ownership | NOT VERIFIED · ยืนยัน replay overwrite, foreign witnesses และ order dependence ใน Test-first |
| P0 | Detached Admission และ Planner gate สำหรับ Graph-backed claims | NOT VERIFIED · ยืนยัน selection ของ rejected Candidate และ Realizer calls ในสอง handoff |
| P0 | valid ambiguity และ valid projection ใต้การแข่งกับ foreign input | PARTIALLY VERIFIED · native ambiguity ใน issuer contrast คงเดิม แต่ valid edge/authority หายเมื่อ foreign witness มาท้าย. Detached valid projection resolve ไม่ได้ทั้งสองลำดับเมื่อมี rejected Candidate |
| P1 | Graph budget, Cache และ Session isolation | VERIFIED ในชุด Regression เดิมที่รัน. Post-repair interactions กับ immutable authority และ admission เป็น NOT_TESTED |
| P1 | Admission กับ Shared PARTIAL, Assessment S/R/B/C และ Snapshot scope ของ Cache | PARTIALLY VERIFIED จาก scoped regressions. Cross-product ของ detached path, cache และ Snapshot ภายใต้ repair ยัง NOT_TESTED |
| P2 | Native text-only reachability, generalization นอก development และข้ามแพลตฟอร์ม | NOT_TESTED · ไม่มี Held-out/Human Evaluation, performance replay หรือ Remote CI ในรอบนี้ |

Owner และ ChatGPT ตรวจ oracle ของทั้งสองชุดและ Proposed Contract ก่อนเริ่ม Runtime Repair. หลังอนุมัติให้รัน Non-Frozen suite เดิมและเทียบ Regression ราย Test ID/Subtest ID ซ้ำก่อนขอปิด TASK-022.
