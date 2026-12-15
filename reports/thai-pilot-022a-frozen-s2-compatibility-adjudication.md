# TASK-022A · Frozen S2 Compatibility Adjudication

**`FROZEN_S2_COMPATIBILITY_PROPOSAL_READY_FOR_INDEPENDENT_REVIEW` · `CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION`**

## 1. Executive Summary

**VERIFIED.** Frozen S2 และ P0-F02 ให้ oracle ตรงข้ามกับ B1 proposal ที่มี **input, exact owner, view, Frame, Relation และ selection เดียวกัน**. Frozen ต้องได้ assessment proof และ publish จาก intact fixture ขณะที่ P0-F02 ต้องปฏิเสธ admission ของ bare fragment. ความขัดแย้งจึงอยู่ที่เกณฑ์ authority ของ operation เดียวกัน. การสร้าง fixture ให้รูปทรงเหมือน native หรือยืนยัน Entry identity เพิ่มอย่างเดียวไม่เปลี่ยน expected outcome ของ oracle เดิม. P0-F02 เป็น Normative Safety Contract ตามมติรอบนี้. [Same-object replay และ 14-method matrix](thai-pilot-022a-frozen-s2-compatibility-mapping.md#exact-replay-ของ-14-conflict-methods)

เสนอให้ **เก็บ Frozen S2 ทั้ง 13 ไฟล์และ 91 IDs เป็น Historical Compatibility Baseline บน reference Runtime ที่ตรวจได้**. ให้ runtime candidate และความสามารถใหม่รับรองจาก Normative Safety Suite โดยใช้ trusted ingress จริง และใช้ expected behavior ของ Frozen เป็นหลักฐานออกแบบ preservation controls แยกตาม scope. การเปลี่ยนสถานะและวิธีรายงาน quality gates ต้องให้ Owner ตรวจรับก่อน. [Migration Options](#7-compatibility-migration-options) · [Owner Decision Required](#10-remaining-risks-และ-owner-decision-required)

## 2. Source Architecture และ Mermaid

อ่าน AGENTS, README, DESIGN ถึง H-150 และ Frozen/P0/Snapshot Authority documents ล่าสุด. ใช้ executable Source จริงเป็นหลักฐาน. เส้นทางปัจจุบันเลือกหรือ compile snapshot ก่อน Lattice ใช้งาน. TextView กับ effective knowledge มาบรรจบที่ Lattice และ Grammar. Current B1 ใช้ owner และ path จาก registration. Planner เรียก B1 ซ้ำหลัง SourceSelection. [History H-150](../DESIGN.md#h-150--featv01-contextual-conversation--task-022-snapshot-authority-contract-reconciliation) · [Analyzer entry](../experiments/thai_pilot/__init__.py#L289) · [Analysis and lattice](../experiments/thai_pilot/__init__.py#L489)

**Implemented and integrated · Experimental Pilot ที่ตรวจในรอบนี้**

```mermaid
flowchart LR
    Input["TextView · RAW/NFC และพิกัด"] --> Lattice["Lexical Lattice · ออก Lexeme และ Evidence"]
    Bundle["Knowledge Resources · ระเบียนต้นทาง"] --> Compile["Compiler · สร้าง Entries และ permission indexes"]
    Compile --> Overlay["Graph Overlay · ประกอบ effective permissions"]
    Overlay --> Snapshot["Effective KnowledgeBase · digest ของ resource bundle"]
    Snapshot --> Lattice
    Snapshot --> Grammar["Grammar · ตรวจ construction, predicate และ complement"]
    Lattice --> Grammar
    Grammar --> Registry["Candidate Registration · owner, view และ turn"]
    Registry --> B1["B1 preflight · ตรวจ Frame, slots และ Relation"]
    B1 --> Arbitration["Arbitration · grouping และเลือก reading"]
    Arbitration --> Selection["SourceSelection · exact owner และ projection"]
    Selection --> Planner["Planner · ทวน current B1 และสร้าง Plan"]
    Planner -->|accepted proof และ exact Frame| Realizer["Realizer · สร้างข้อความ"]
```

- Compiler คำนวณ `KnowledgeBase.digest` จาก Resource bundle. `attach_project_graph` คืน KnowledgeBase instance ใหม่และอาจใช้ exact Entry table เดิมร่วมกัน ขณะที่ effective permission เปลี่ยน. Probe WASH → ขัน ยืนยัน digest/entries เดิมและได้ native verdict ต่างกันเมื่อสลับ overlay. Canonical Graph Fingerprint ของ effective graph และ finalized authority handle มีนิยามใน Proposed Contract และยังไม่อยู่ใน Runtime proof wire. [Compiler](../experiments/thai_pilot/knowledge.py#L488) · [Overlay](../experiments/thai_pilot/knowledge_r15.py#L62) · [Proposed canonical fingerprint](../docs/thai-pilot-snapshot-authority-contract.md#canonical-graph-fingerprint)
- Lattice direct match ใช้ exact compiler Entries แต่ structural UNKNOWN/punctuation มีแหล่งออกและหน้าที่ต่างกัน. Grammar อ่าน valency/complement เพื่อประกอบ predicate กับ argument. ปัจจุบัน `AnalysisOrigin` มี view และ turn. Registry และ B1 ตรวจ exact owner, Frame, slot edges, Relation/cue/endpoints และ source geometry ได้ในขอบที่มี. ไม่มีข้อมูลให้ตรวจว่า owner ถือ authorized issuer, finalized snapshot หรือ effective role permission ของ Analysis เดิม. [Lattice](../experiments/thai_pilot/lexicon.py#L72) · [Fragment licensing](../experiments/thai_pilot/grammar.py#L1022) · [Registry](../experiments/thai_pilot/source_binding.py#L13) · [B1](../experiments/thai_pilot/assessment_binding.py#L382)
- Planner เลือกจาก selected owner แล้วใช้ `proof.frame` และ `proof.paths`. Realizer รับ Frame ที่ได้รับอนุญาตผ่าน gate ปัจจุบันและประกอบข้อความ. Proposed gate ต้อง verify issuer และ S/B/C/R ที่ต้องใช้ก่อน handoff นี้. การแสดงผลกับ receipt ทำตามขอบ route เดิม. [Planner](../experiments/thai_pilot/planner.py#L347) · [Independent path](../experiments/thai_pilot/planner.py#L382) · [Realizer](../experiments/thai_pilot/realization.py#L18)

## 3. Frozen S2 Compatibility Mapping

**VERIFIED** ตรวจ AST, source anchors, fixture routes และ guarded execution ของ 91 methods ใน 9 modules ร่วมกับ Frozen docs 4 ไฟล์. รายงานแนบหนึ่งแถวต่อ method มี observed inputs, provenance, snapshot/lattice observation, owner lineage, accepted proof และ identity, Relation/Role/Unknown, B1 reasons, Planner และจำนวน Realizer. ส่วนเจาะลึก 14 methods จำกัด scope ที่ bare input เดียวกัน. Exact per-arm assertions และ source references คงตามต้นฉบับ. [91-method mapping](thai-pilot-022a-frozen-s2-compatibility-mapping.md#trace-ทั้ง-91-methods) · [14-method exact replay](thai-pilot-022a-frozen-s2-compatibility-mapping.md#exact-replay-ของ-14-conflict-methods)

**PARTIALLY VERIFIED** ในชั้น authority. Trace พบ accepted B1 432 calls ใน 64 methods และ exact Frame/owner/view ของทุก proof. Compiler Entry membership หรือ actual lattice issuance ตรวจได้เฉพาะ evidence ที่ profiler จับคู่ได้ใน run. Accepted payload ไม่ถือ effective snapshot/fingerprint, R proof หรือ C ledger. จำนวน 91/91 จึงรับรอง historical execution เท่านั้น. ควรเก็บ method อื่นที่มี provenance gap หรือ negative guard เป็น preservation evidence ตาม scope ใน mapping โดยไม่จัดให้ผ่าน normative gate ล่วงหน้า.

## 4. Trusted Ingress Evidence

| กรณี | ผลที่พิสูจน์ได้ | ส่วนที่ยังขาด |
| --- | --- | --- |
| 14 bare-fragment witnesses · VERIFIED | «เขาไม่ดี.ซซซ». Subject, NEG และ quality เป็น exact Entries ที่ helper ดึงจาก foundation snapshot แล้วสร้าง Lexemes เอง. จุดและ UNKNOWN มาจาก fixture. Owned Relation/Candidate/Frame ตรงจริงใน current proof. | ไม่มี issued fragment predicate หรือ license ให้ THEME/ORIGIN. Fixture capture และ injected intake ยังไม่ผูก authority ของ Analysis เข้ากับ records. |
| Q2 compiler positive · VERIFIED | «คุณเป็นนักเรียนไม่สุภาพ» มี compiler/lattice-issued five Entries จาก snapshot เดียวกัน. Exact role head, NEG, Frame, proof/basis และ Realizer 1 คงตาม Frozen. Foreign Entry/snapshot fixture control ตกก่อน Planner. | Q2 ประกอบ Candidate ใน fixture และเข้า post-Arbitration ผ่าน snapshotless `planner_input`. เป็น positive control ของ compiler provenance และ current wire. Strict B1 trusted ingress เป็น NOT TESTED. |
| Public comparator · PARTIALLY VERIFIED | Native «คุณเป็นนักเรียนไม่ดี» ได้ exact five foundation Entries และ Realizer 1. Native licensed partial «เขาไม่ดี.ผมไปร้านกาแฟมา» ยังได้ `PARTIAL/ACKNOWLEDGE_SCOPED` พร้อม Realizer 1. Native bare input เดียวกับ Frozen ได้ `UNSUPPORTED`, เก็บ `[9,12)` และ Realizer 0. | Current native wire ยังไม่ถือ Graph Fingerprint/issuer token หรือ verified R/C payload. ผล native ต่างจาก injected fixtures เพราะ Grammar/ingress จริงต่างกัน แต่ไม่ทำให้ exact B1 proposal ของ Frozen/P0 แตกต่าง. |

[Native/fixture distinctions](thai-pilot-022a-frozen-s2-compatibility-mapping.md#q2-provenance-positive-control) · [Q2 controls](../tests/test_thai_pilot_q2_provenance.py) · [Q2 planner_input](../tests/test_thai_pilot_r36_s2_phase1.py#L129)

## 5. S/B/C/R Proof Analysis

| Proof | Wire ปัจจุบันใน exact conflict | Normative invariant |
| --- | --- | --- |
| **S · Assessment Semantic Proof** | Local subject/NEG/quality อยู่ใน `STATE [0,8)`. Realizer ใช้ `ATTRIBUTE/QUALITY` Frame ของ clause นี้. ข้อความไม่ได้ยืนยันค่าของ «ซซซ». | เก็บ valid local S ได้เมื่อ B/C หรือ R ตกนอก dependencies ของ S. Local S อย่างเดียวไม่อนุญาต independent assertion. |
| **B · Independent Boundary** | Cue จุด `[8,9)` และ relation/endpoints เป็น owned objects. Current narrow admission ใช้ Reference geometry กับ `PARTIAL_ARGUMENT [9,12)`. | ตรวจ relation ตาม Grammar และ exact endpoints/view. จุดหรือ label อย่างเดียวไม่เป็น independent authority. Role-free path ต้องมี independent endpoint proof ที่ trusted ingress ออกจริง. |
| **C · Source Coverage** | Preserve unknown coordinate `[9,12)`. Trace ของ RAW transposition ที่คง union/bounds เดิมยังผ่าน B1 ทั้ง mutation ของ fragment และ quality. | Whole TextView ledger ครบทั้ง OOV, layout, cue และ component origins. Local S ที่ไม่ได้รับผลเก็บได้. B/C ตกใน independent assertion ใช้ no publication และ Realizer 0. |
| **R · Fragment Role Authority** | Reference ประกาศ THEME หรือ ORIGIN โดยไม่มี fragment predicate/argument license. Current proof ยังไม่มี R และ Role ไม่ใช่ input ของ assessment Realizer. | Gate R ก่อนใช้ ranking, selection, role-specific clarification หรือ claim ที่พึ่ง licensed role. Verified independent assessment ใช้ S+B+C และต้องใช้ R เพิ่มเมื่อ claim พึ่ง role. |

Coordinate Oracle แยกจาก Semantic Admission. F01 ยืนยัน RAW/NFC และ `[9,12)` โดยไม่อนุญาต Role. F03 และ native resource-only controls ยืนยันว่า compiler/Grammar ให้สิทธิ์ได้เมื่อ predicate และ resource license รองรับ. การเอาพิกัดผ่านไปใช้ยืนยัน semantic authorization ทำให้สูญเสียขอบเขตของหลักฐานแต่ละชุด. [F01–F03](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L19) · [S/R/B/C Exact Wire](../docs/thai-pilot-independent-proof-contract.md#exact-wire-contract--final-adjudication)

## 6. Root Cause และ Exact Wire Comparison

| Operation | Frozen oracle | P0-F02 normative oracle | สิ่งที่ตรวจได้ |
| --- | --- | --- | --- |
| Direct B1 · intact THEME proposal | Exact owner/Frame/Relation และ `proof is not None`. | `proof is None`. | Replay ด้วย exact same objects คืน `ACCEPTED` และ proof. P0 helper ปฏิเสธ returned payload เดียวกัน. เป็น exact irreconcilable outcome. |
| Forced PARTIAL handoff | คง PARTIAL และ owned basis. `ACKNOWLEDGE_SCOPED`, Realizer 1. | คง PARTIAL พร้อม `ABSTAIN`, basis ว่าง, rejected admission และ Realizer 0. | Frozen handoff ผ่าน exact Frame ด้วย current combined B1 proof. F02 ล้มเหลวทั้ง THEME และ ORIGIN. |
| Intake A/B และ B/A | Frozen counterparts ที่เกี่ยวข้องให้ selected Candidate ที่ intact แข่งได้และ preserve owner/claims. | ทั้งคู่ lack authority. ผล `UNSUPPORTED/COMPLETE`, no eligible candidates, Realizer 0. | Injection ผ่าน Runtime intake แต่ไม่มี fragment authority เพิ่ม. ทั้ง 2 orders ของ F02 เป็น Behavioral RED. |
| Coordinate และ overlap | Factual coordinate ยังคงเดิม. S2-N06 overlap ตรึง `CLARIFY*` และไม่มี proof. | F01 ตรวจ geometry แยก. F02 forced bare fixture ตรึง `ABSTAIN`. | Coordinate control ผ่าน. Overlap เป็น strategy oracle คนละ input กับ intact F02. ต้องเก็บ exact behavior ของแต่ละอันใน suite ที่สอดคล้อง. |

Compiler issuance สิ้นสุดที่ path construction ก่อน trace ถึง `AnalysisOrigin`. พร้อมกันนั้น B1 ใช้ combined local assessment และ boundary checks โดยไม่มี R/C wire ที่แยกผล. Exact owner identity จึงรักษา identity ของสิ่งที่ registry ได้รับ แต่ยังเปิด admission ให้ path ที่ไม่มี semantic authority. ข้อเสนอให้แยก proof ช่วยระบุ scope ที่เก็บหรือเผยแพร่ได้. Exact Frozen และ P0 outcome ยังต้องกำหนด lane ที่ตรวจคนละ contract. [Frozen B1 assertion](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L29) · [P0-F02](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L30) · [Proof construction](../experiments/thai_pilot/assessment_binding.py#L382)

## 7. Compatibility Migration Options

| ทางเลือก | คำตัดสินจากหลักฐาน | เงื่อนไขก่อนใช้ |
| --- | --- | --- |
| **A · Genuine Trusted Ingress** | **PARTIALLY VERIFIED** สำหรับ Q2 compiler/lattice และ native licensed controls. **NOT VERIFIED** ว่า exact bare Frozen proposal ได้ genuine authority เพิ่ม. Controlled context ที่มี authorized snapshot/path/B/C และ license ตาม claim เป็น input เชิง authority คนละกรณีกับ bare proposal. | ใช้ public compiler/Analysis path และ common verifier กับ candidate/fixtures ที่ออก evidence จริง. Preserve exact issued Entry/Frame และ separate role-free B/C proof. ในงานถัดไปอาจเสนอ non-Frozen companion controls โดยไม่แก้ Frozen. |
| **B · Historical Compatibility Contract** | **ข้อเสนอแนะนำ · HYPOTHESIS สำหรับ migration process.** Frozen 91 IDs สะท้อน historical contract และยังตรวจซ้ำได้บน reference Runtime ที่ hash/pin ครบ. Normative suite ตรวจ P0-F02 และ future compatibility controls บน candidate Runtime. | Owner อนุมัติ quality-gate split และ reference manifest ที่ reproducible. แยก test results, Runtime identities, config และ status คนละ lane. เก็บ historical FAIL/SKIP ตามเดิม. ผล historical ใช้ตรวจการคงหลักฐานและ semantics ตามขอบ ส่วน candidate ต้องมี Normative PASS ของตัวเอง. |
| **C · Irreconcilable Conflict** | **VERIFIED สำหรับ exact same B1 operation.** ผลเดียวไม่สามารถมี proof และ `proof is None` พร้อมกัน. การอนุญาตจาก Test ID, Fixture ID, ข้อความ, ช่องกรณีพิเศษ หรือการสร้าง authority ย้อนหลังขัดกับมติ. | ถ้า Owner ยังคงเกณฑ์ same-run green ทั้งสอง suite บน candidate Runtime ภายใต้ oracle เดิม ให้คง `CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION` และหยุด release gate. ทางเลือกที่สอดคล้องกับมติคือรับ B เป็น quality-gate decision. |

### ข้อเสนอในการแยกหลักฐานสองชุด

1. **Historical reference execution** · Owner กำหนด reference ของ Runtime/resources/Frozen bytes, interpreter version, graph profile และคำสั่งรันเดิม. เก็บ SHA-256, IDs, assertions, expected results และ denominators สำหรับ replay. เส้นทางนี้เป็นหลักฐานด้านการทดสอบ. Candidate Runtime ไม่เรียก reference implementation เพื่ออนุญาต assertion.
2. **Normative candidate execution** · P0-F02 และ negatives สำหรับ foreign analysis/snapshot/owner, unlicensed role, failed B/C และ incomplete source ต้องผ่านเมื่อมี implementation ที่ได้รับอนุมัติ. Positive controls ใช้ native licensed readings, genuine compiler/lattice ingress และ proof ที่เต็มตาม dependencies. Owner ตรวจแยกว่าการ preserve coverage, polarity, modality, receipt และ exact Frame ที่ยังเกี่ยวข้องวัดครบ.
3. **Semantic preservation** · แยก F01 coordinate, trusted direct/independent publication, shared PARTIAL, multi-frame, exact Q2 five-entry wire และ resource-only transfer ด้วย tests ที่ได้รับอนุมัติในรอบถัดไป. คง UNKNOWN ทั้งข้อความ, A/B กับ B/A, licensed ambiguity, native cache hits และ session isolation. หาก use case เดิมไม่มี authority ให้เก็บ S/diagnostics ตาม scope และงด assertion. Baseline 91 methods คงเดิมสำหรับ audit แล้วติดป้าย scope ของผล.
4. **Release evidence** · รายงาน historical and normative counts แยกกัน. ห้ามนับผลจาก reference Runtime เป็น candidate result หรือถือมติรอบนี้เป็นการอนุมัติ framework/CI, migration ของ fixture, oracles หรือ Runtime changes. [Current normative test matrix](../docs/thai-pilot-snapshot-authority-test-matrix.md) · [Compatibility evidence](thai-pilot-022a-frozen-s2-compatibility-mapping.md)

## 8. Regression Results

CPython 3.14.8, Unicode 16.0.0, macOS arm64. ใช้ `python3 -B -`, guarded `unittest`, `sys.setprofile` และ RAM probes. Guard ปิด subprocess, writes, network และ private paths ใน test/probe process. ผลต่อไปนี้แยกชุดและ scope.

| ชุดตรวจ | ผลที่ตรวจได้ | Exit |
| --- | --- | ---: |
| Frozen S2 inventory และ trace | 91/91 methods, 402/402 subtests PASS. 0 failures, errors, skips. 14-method scope มี 77 accepted B1 และ Realizer 36. | 0 |
| Exact wire contradiction / Q2 | Same-object B1 returned proof ผ่าน Frozen และทำ existing P0 rejection helper ล้มเหลวตาม witness. Q2 ผ่าน 3/3 methods, 10/10 subtests. | 0 |
| Focused P0-F01–F03 | 2/3 methods. 11 passing subtests และ 6 Behavioral RED ของ F02. | 1 |
| SAP-K01 / Resource-only | 1/1 method, 8/8 subtests. Native allowed arms ของ valency/complement 2×2 คง ownership และ Realizer ตาม license. | 0 |
| SAP-K02 / Snapshot replay | 1 method, 4 Behavioral RED. Foreign head และ replay บน denied snapshot ยังได้ scoped assertion ทั้ง fragment orders. RED เดิมที่ยืนยันซ้ำ. | 1 |
| Graph, RAW/NFC, cache และ native controls | Same-digest overlay เปลี่ยน native verdict. RAW origin transposition ยังผ่าน B1. Direct shared cache seam พบทั้ง stale positive กับ stale empty ทั้งคู่ same/different digest. Warm hit ใช้ exact cached nested Frame ขณะที่ outer REPORT Frame ถูกประกอบใหม่. Native bare 0 และ two licensed controls เรียก assessment Realizer 1 ต่อ case. | 0 |

Native/cache probe รอบแรกสมมติ outer Frame identity ต้องคงเดิมและหยุด. ตรวจ source แล้ววัด nested Frame กับ hit delta ตาม cache scope และรัน probe แยกจบ Exit 0. ผล cache seam เป็นหลักฐานเฉพาะ direct reuse ที่บังคับ. Public Analyzer มี cache ใหม่ต่อ Analysis. Existing session/turn และ shared PARTIAL tests ใน Frozen ผ่านบน Runtime ปัจจุบัน. Broad Regression และ Owner Full Suite ใช้หลักฐานย้อนหลัง. [Prior baseline](thai-pilot-snapshot-provenance-architecture-audit.md#13-regression-evidence) · [Current cross-snapshot replay test](../tests/thai_pilot_semantic_admission_audit.py#L200)

## 9. SHA-256 และ Change Integrity

เทียบ manifest 356 รายการก่อนงานกับ 358 รายการหลังงาน. ตรงกัน 355 รายการ. เพิ่มรายงานและ mapping ใหม่สองไฟล์ และเปลี่ยน `DESIGN.md` เฉพาะ progress link กับ History H-151. เมื่อนำข้อความสองส่วนนี้ออกเฉพาะใน RAM ได้ SHA-256 ของ DESIGN ก่อนงานตรงกัน. File modes และ symlink targets ตรวจด้วย `lstat` และ `readlink` ตามชนิดไฟล์. ไม่มี symlink ใน inventory ที่อนุญาตและ protected files ใช้ mode `0644` เดิม. SHA-256 ด้านล่างคำนวณจาก JSON manifest UTF-8 แบบ sorted keys และ compact separators. `python3 -B -` integrity checks Exit 0.

| Protected scope | ไฟล์ | Manifest SHA-256 ก่อนและหลัง |
| --- | ---: | --- |
| Frozen S2 docs และ tests | 13 | `ebb067a71bcda8c8c4bbbb81e1d44e23839333fedc24e216d2287c3ad191780d` |
| Runtime | 60 | `1339d363e0d7844ae5ef02b817b427790aa8a92a720993db90481c28ab46048a` |
| Production | 24 | `8197ce94941d87561bacaa3792d8f3a705b6ff8837acecae5c7c965910d77a0a` |
| Knowledge Resources และ metadata | 28 | `d8e30791d3826b0f91dfb688fa5beeffa53368de81f4380009d8f0b8249e6c37` |
| Test inventory | 90 | `fe52c9d81800c5dfd6a2bd9556fccaa31a3060c8fe9256efef5cb93c6788ac90` |
| Protected inventory ทั้งหมด | 355 | `28f62d6035575eac5bf98a5f32a1b30d681b50021e99b7e5af1016564438e78b` |

Documentation gate ผ่าน 14 เอกสาร, 1,069 local links/anchors, Markdown fences และ trailing whitespace. Mapping มี 91 unique rows และ 14 focused rows. Mermaid static check ผ่าน 10 flowcharts และ 146 edges. ทวน names, arrows, scope และป้าย status เทียบกับ Runtime/Contract. `bash -n` ผ่าน 3 README blocks. Python examples 3 และ native PARTIAL ทั้งสอง clause orders ผ่าน. Static checker และ README smoke Exit 0. Mermaid rendered view เป็น NOT TESTED.

## 10. Remaining Risks และ Owner Decision Required

- **CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION** · รับหรือปฏิเสธการใช้ reference-only Historical Compatibility lane แยกจาก Normative candidate gate. เก็บ P0-F02 เป็น operative safety contract ตามมติ. ถ้าต้องให้ exact legacy และ P0 oracle ผ่านใน same execution ให้คง gate blocked.
- **PARTIALLY VERIFIED** · Trusted Q2 ingress ต้องส่ง actual compiler/lattice lineage ถึง B1 ผ่าน common verifier. ตรวจ exact five Entries, Frame, proof และ response เหมือนเดิม. Fixture-negative ที่ผ่าน preflight ยังใช้เป็นหลักฐาน Runtime rejection ไม่ได้.
- **HYPOTHESIS** · Native role-free endpoint ที่แยก B/C จาก R อาจรักษา independent assessment โดยไม่รับ role ที่ไม่มีสิทธิ์. ต้องพิสูจน์ทั้ง grammar scope, component RAW/NFC, whole-source coverage และไม่มีตำแหน่ง phrase/quote ที่สร้าง independent boundary จาก cue อย่างเดียว. คง Frozen S2-N06 overlap ไว้ใน baseline และตัดสินวิธีตรวจ normative clarification กับ assertion denial โดยใช้ route และ evidence.
- **NOT TESTED** · Strict Graph Fingerprint/issuer implementation, relocated normative tests, native role-free ingress, source/RAW validator หลังแก้, isolation หลังปรับ cache, post-change Frozen compatibility, new quality-gate setup, performance/concurrency, Linux/Windows, Owner Full Suite, Remote CI, held-out และ Human Evaluation.

TASK-022 ยังคง unchecked และงานหยุดที่ Compatibility Migration Proposal เพื่อให้ Owner กับ ChatGPT ตรวจอิสระก่อนอนุมัติขั้นต่อไป.

