# TASK-022 · Independent Graph Search Budget Audit

**ผลตรวจ `FAIL` ด้าน Graph Proof Ownership · กลไกเก็บหลักฐานเมื่อหมดงบผ่านตามขอบที่ตรวจ**

การแก้ TASK-022H เก็บ exact Lexeme, `NounProof`, CandidateOwner และ Reading ได้ตามขั้นที่ทำเสร็จจริง. กรณี required cutoff ยัง `ABSTAIN/INCOMPLETE` ไม่มี Selected Frame หรือ Publication Grant และ Realizer 0 calls. พบข้อบกพร่องแยกที่ Candidate intake. หาก lexical path ถูกต้อง ระบบยังรับ `NounProof` จากอีก Analysis ได้. เมื่อเปลี่ยน proof ของทางอ่านหนึ่งให้ใช้ synset ของคู่แข่ง Arbitration รวมสองทางอ่านเป็นทางเดียวและ Planner ตอบยืนยัน. ทำซ้ำได้ทั้งก่อนและหลัง Graph budget repair โดยฉีดเฉพาะ proof ที่จุดส่งจาก Grammar ไป Registration. Public Pipeline ปกติของกรณีเดียวกันคง `AMBIGUOUS`. TASK-022 ยังรอ Owner และ ChatGPT ตรวจรับ. [Root Cause ของ repair](SEARCH_BUDGET_GRAPH_EVIDENCE_RETENTION.md) · [Development History](../DESIGN.md#h-162--featv01-contextual-conversation--task-022h-graph-evidence-retention)

## 1. Independent Root Cause Verification

อ่าน AGENTS, README, DESIGN/History และรายงาน TASK-022H/R1 แล้วตรวจ `NounSearch`, `infer_edges`, `_graph_readings`, Candidate Registration, validation, Analysis result และ Planner/Realizer. รัน probes ผ่าน CPython 3.14.8 บน macOS arm64 และใช้ bundled WordNet/graph เดิม. Python audit hook ปิด file writes, restricted paths, subprocess และ network. การสังเกต identity ใช้ `is` หรือ `id` ขณะที่ยังถือ object reference. จุดฉีด cutoff ที่ไม่เกิดจากงบจริงระบุเป็น controlled seam ใน Matrix. [AGENTS](../AGENTS.md) · [README](../README.md) · [Authoritative Replay](SEARCH_BUDGET_AUTHORITATIVE_REPLAY.md)

ย้อนเฉพาะสองส่วนที่ซ่อมใน RAM จากซอร์สปัจจุบัน. SHA-256 ตรงกับก่อนแก้ในรายงาน ได้แก่ `noun_inference.py` = `9049421c4b6d544cfd01b822f7558a7b75061412f925cce1b7af24c7afa518da` และ `__init__.py` = `4078cd1e22f9adb0cbced1b85e0ebfae3727b82a09ded8578a12ee96ee49ce4f`. Compile เฉพาะสองฟังก์ชันเดิมแล้วเรียกผ่าน Public Analyzer ใน process ทดสอบ. Producer เดิมเก็บ Graph Lexemes ไว้ใน local `results`. `NounLimit` ทำให้ call จบก่อนส่งคืน. ในกรณี edge cap เดิม `_graph_readings` ตรวจขนาดรวมก่อน `_issue_edges` จึงทิ้งทุก graph edge แม้บางตัวอยู่ในงบ. หลังแก้ producer yield ทีละรายการและ collector ส่งส่วนที่รับแล้วให้ issuer กับ `SearchEvidence` ตอนจบงานหรือคลายออกจาก cutoff. [Producer](../experiments/thai_pilot/noun_inference.py#L148) · [Collector](../experiments/thai_pilot/__init__.py#L453) · [Incomplete result](../experiments/thai_pilot/__init__.py#L546)

| Native input และ budget | ก่อนแก้ · Graph Lexeme ที่สร้าง / คืน | ปัจจุบัน · สร้าง / คืน |
| --- | ---: | ---: |
| `เขาดื่มโกโก้. ผมกินแครอท`, steps 22 | 1 / 0 | 1 / 1 · exact `โกโก้` |
| `ผมกินแครอท. เขาดื่มโกโก้`, steps 22 | 1 / 0 | 1 / 1 · exact `แครอท` |
| `เขาดื่มโกโก้. ผมกินแครอท`, max edges 17 | 2 / 0 | 2 / 1 · exact `โกโก้` |

ผลทุกแขนยังมี lexical Candidate กับ validated Reading จาก EXACT อย่างละ 1, `ABSTAIN/INCOMPLETE` และ Realizer 0. Before/after probe ผ่าน Exit 0 และ guard hits 0. Exit 0 แปลว่า probe ยืนยันพฤติกรรมก่อนและหลังตามที่ระบุ รวมผลข้อมูลหายบน Runtime ก่อนแก้.

## 2. Evidence Lifecycle Diagram

**Implemented and integrated · เส้นทางที่สังเกตจริง**

```mermaid
flowchart LR
    S["Graph Search · traversal และ budget"] --> P["NounProof · sense, anchor, graph edges และ TextView Evidence"]
    P --> L["Lexeme · อ้าง exact NounProof"]
    L -->|yield และผ่านจำนวน unique edges| I["Issuer · ผูก Lexeme กับ View และ Snapshot"]
    I --> C["Candidate Registration · ตรวจ lexical path และ preflight"]
    C --> R["Reading Validation · จดเจ้าของที่เข้ากลุ่ม"]
    R -->|ค้นครบ| A["Arbitration · ใช้ graph proof keys"]
    I -->|required cutoff| D["Analysis diagnostics · เก็บ objects ที่ผ่านแต่ละขั้น"]
    C -->|required cutoff| D
    R -->|required cutoff| D
    D --> B["Planner · ABSTAIN และ Selected Frame ว่าง"]
```

Trace ยืนยัน `Lexeme.inference is NounProof` และ `Lexeme.evidence is NounProof.evidence` สำหรับทุก retained edge ใน Matrix. Graph Candidate ที่ผ่านปกติใน probe ใช้ proof ตัวเดิมใน lexical path. Registration สร้าง owned Candidate ครั้งแรกด้วย `CandidateOwner.from_reading`. หลัง cutoff `Analysis.candidates`, diagnostic validation records และ `validated_readings` อ้าง Candidate/Owner เดียวกับที่บันทึกไว้. `edge_is_issued` ตรวจ exact Lexeme, TextView และ KnowledgeBase object. Cutoff result ตรวจ issuer อีกครั้งและไม่ส่ง candidate diagnostics เข้า public selected Frames. [NounProof creation](../experiments/thai_pilot/noun_inference.py#L191) · [Issuer](../experiments/thai_pilot/lexicon.py#L39) · [Registration and grouping](../experiments/thai_pilot/__init__.py#L67) · [CandidateOwner](../experiments/thai_pilot/source_binding.py#L19)

## 3. Capacity Boundary Matrix

Public Analyzer ใช้ profile C. แขนแรกถึงแขนที่สี่ใช้คู่ `เขาดื่มโกโก้. ผมกินแครอท`. แขนหลัง registration/reading ใช้ `เขาดื่มน้ำอัดลม` เพื่อให้ Graph สร้าง Candidate ที่มี proof จริง. Probe หยุดด้วย `NounLimit` หรือ `CapacityLimit` หลังเรียกฟังก์ชันจริง ณ จุดที่ระบุ. ไม่สร้าง Candidate, Reading หรือ owner ทดแทน. นับ Lexemes ทั้งหมด/Graph และ registrations/validated owners แยกจาก `.recovery[-1].readings` ซึ่งนับ semantic readings ของ GRAPH stage.

| จุดหยุด | วิธีและสิ่งที่เกิดขึ้นก่อนหยุด | Lexemes ทั้งหมด / Graph ที่คืน | Registered / validated ที่คืน | GRAPH readings | ผล |
| --- | --- | ---: | ---: | ---: | --- |
| ก่อน NounProof และ Lexeme | งบจริง `max_graph_steps=1`. Graph สร้าง 0 proofs และ 0 edges | 16 / 0 | 1 / 1 จาก EXACT | 0 | PASS |
| หลังสร้าง NounProof ตัวที่ 2 ก่อน Lexeme | Controlled constructor seam. มี proof 2 ตัว แต่มี edge ที่ yield แล้ว 1 ตัว | 17 / 1 | 1 / 1 จาก EXACT | 0 | PASS |
| หลังสร้าง Lexeme ตัวที่ 2 ก่อน yield | Controlled constructor seam. สร้าง 2 proofs และ 2 edges. ตัวที่ 2 ยังไม่ถึง collector | 17 / 1 | 1 / 1 จาก EXACT | 0 | PASS |
| หลัง yield และ collector รับ Lexeme ตัวแรก | งบจริง `max_graph_steps=22`. สร้างและรับ 1 edge ก่อน graph search หมดงบ | 17 / 1 | 1 / 1 จาก EXACT | 0 | PASS |
| หลัง Candidate Registration สำเร็จ | Controlled `_registered_reading` seam. กรอบ Graph แรกลงทะเบียนแล้วก่อนเข้ากลุ่ม | 10 / 2 | 1 / 0 | 0 | PASS |
| หลัง Reading Validation และบันทึก owner | Controlled `SearchEvidence.record_reading` seam. อ่านแล้วหนึ่งในสอง Graph alternatives | 10 / 2 | 1 / 1 | 1 | PASS |

ทุกแขนคืน `GRAPH_CAPACITY_LIMIT`, `GRAPH/ROLE_INFERENCE/limit=True`, `ABSTAIN/INCOMPLETE`. Profiler ตรวจ call ใน module `realization` ได้ 0 ทั้งหกแขน รวมการส่ง exact diagnostic owner กลับเข้า Planner แบบ forced `SUPPORTED` พร้อม `SourceSelection`. Source Selection คืน owner ว่าง และ `owner_issue` ของ owner ที่ถูกส่งตรงให้ `SEARCH_INCOMPLETE`. Probe Exit 0. [Scope guard](../experiments/thai_pilot/source_binding.py#L201) · [Planner guard](../experiments/thai_pilot/planner.py#L455)

## 4. Ownership และ Provenance Findings

### Ordering, Cache, Snapshot และ Session controls

- **PASS · A/B และ B/A** ข้อความคู่เดิมสลับ clause. ค้นครบได้ `PARTIAL/COMPLETE` และ Graph hypotheses ทั้งสองชุด. งบ 22 คงหลักฐานที่เสร็จก่อนและงดสรุปทั้งสองลำดับ. การกลับลำดับ predicate heads ที่ส่งเข้า Graph producer โดยตรึงข้อความเปลี่ยน diagnostic prefix จาก `โกโก้` เป็น `แครอท`. ผลปกติยังมีสอง hypotheses เดิม. เมื่อกลับลำดับ `_taxonomy` adjacency ผล verdict และ hypothesis set ตรงทั้งสองลำดับ clause. `เขาดื่มน้ำอัดลม` คงสอง synsets และ `AMBIGUOUS/CLARIFY_GRAPH_SENSE` ทั้ง taxonomy orders. ค่าที่เทียบคือ proposition/ambiguity และสิทธิ์เผยแพร่. ลำดับ evidence ที่พบก่อน budget หมดเปลี่ยนได้ตามจริง. [Graph traversal](../experiments/thai_pilot/noun_graph.py#L121)
- **PASS · Cold/Warm และ Snapshot A/B/BA** ใช้ `foundation_knowledge()` กับ RAM supplement จาก R30 helper ที่ ground `โกโก้` ใน B. A คืน Graph `โกโก้` กับ `แครอท` และ `PARTIAL/COMPLETE`. B คืน Graph `แครอท` อย่างเดียวและ `UNSUPPORTED/COMPLETE` ตาม policy ของ Snapshot B. รัน A/B/B/A ได้ 4 `NounSearch` instances. แต่ละ search มี native cache hit 1 ครั้ง. บังคับอ่าน cache อุ่นซ้ำภายใน instance เดิมได้ exact tuple และไม่ตัดงบเพิ่ม 11/10/10/11 ครั้ง. ทุก derived edge resolve issuer เฉพาะ TextView/Snapshot เจ้าของ. Clause Cache scope และ exact evidence รันแยกใน Normative B14/B15. [R30 helper](../tests/test_thai_pilot_r30_graph.py#L13) · [Graph cache](../experiments/thai_pilot/noun_graph.py#L121) · [Clause Cache controls](../tests/test_thai_pilot_normative_exact_wire.py#L596)
- **PASS · Session Isolation และ Foreign Lexeme** ใช้ Opt-in `step` จริงสอง sessions กับ memory sink ส่ง `ABSTAIN` และรับ `PUBLISHED` ของข้อความงดสรุป. ทั้งสองมี exact inferred edge ของตัวเอง, Realizer 0, resolved Frames ว่าง และ memory object เดิม. การเสนอ owner ข้าม session ได้ `FOREIGN_SESSION`. การเปลี่ยน graph Lexeme ใน path ให้เป็น donor edge จากอีก Analysis ได้ `FOREIGN_LEXICAL_PATH`. Public flow ที่เหลือใช้ทางอ่านปัจจุบันที่ผ่านการตรวจ. [Session](../experiments/thai_pilot/experimental_context.py#L138) · [Path issuance check](../experiments/thai_pilot/source_binding.py#L116)

### FAIL · Foreign NounProof ใช้ lexical path ปัจจุบันแล้วเข้า Arbitration ได้

ใช้ donor จาก Native Analysis ของ `เขาดื่มน้ำอัดลม` ที่คืน 2 ทางอ่าน ได้แก่ `pwn:3.0:07927512-n` และ `pwn:3.0:07936548-n`. เรียก Public Analyzer ใหม่โดยใช้ Grammar, Lattice และ Registration จริง. Probe wrapper เปลี่ยนเฉพาะ `Candidate.graph_inferences` ของทางอ่าน Graph ที่เลือก. `Lexeme` และ `Lexeme.inference` ใน path ปัจจุบันคงตัวเดิม. Donor proof และ Evidence คนละ object จาก `current_edge.inference` แม้ Evidence มีพิกัดและค่าเท่ากัน. ไม่มีการออกสิทธิ์ให้ donor edge ใหม่ใน harness.

| Controlled contrast | ผล intake | ผลต่อการวิเคราะห์และ Realizer |
| --- | --- | --- |
| Native ไม่มีการฉีด | รับสอง owned graph readings | `AMBIGUOUS/COMPLETE`, `CLARIFY_GRAPH_SENSE`, selected 2, Realizer 0 |
| สลับทั้ง Lexeme ใน path เป็น foreign object | `FOREIGN_LEXICAL_PATH` สำหรับ reading ที่ถูกสลับ | เหลือทางอ่านปัจจุบันที่ผ่าน validation หนึ่งทาง |
| สลับเฉพาะ `NounProof` เป็น foreign object ค่าเท่ากัน | รับทั้งสอง และ Candidate หนึ่งชี้ donor จริง | คง `AMBIGUOUS` แต่ provenance ของ reading ผิด |
| สลับ proof ของ synset ที่สองให้เป็น donor synset แรก | รับสอง Candidate แม้ path ของตัวที่สองยังมี `07936548-n` | Proof key ถูกเปลี่ยนและรวม semantic group. ผล `SUPPORTED/COMPLETE`, `ACKNOWLEDGE_EVENT`, selected 1. Realizer `nominal_label` 2 calls. ผู้ชนะเป็นทางแรกที่มี proof จริง แต่ความกำกวมถูกลบโดยตัวที่ถือ proof ผิด |
| สลับ proof ค่าเท่ากัน และหยุดหลัง `record_reading` | foreign proof อยู่กับ exact registered/validated owner | คง `ABSTAIN/INCOMPLETE`, selected 0 และ Realizer 0 แต่ diagnostic Reading พก proof ที่ผิดเจ้าของ |

Root cause มีสามชั้น. `issue_candidate()` ตรวจ issuance ของ **Lexemes ใน `lexical_path`**. `candidate_structure_issue()` ตรวจ type/pointers และ `source_coverage()` ตรวจพิกัดของ `candidate.graph_inferences` ด้วย value equality. `validate_candidate_evidence()` ยังไม่ตรวจว่า `NounProof` ที่อ้างเป็น object เดียวกับ `Lexeme.inference` ที่ owner ใช้จริง หรือเป็นหลักฐานจาก aggregate ที่ลงทะเบียนเจ้าของไว้. จากนั้น `_graph_readings()` สร้าง grouping key จาก `reading.graph_inferences` โดยใช้ synset หรือ anchor label. Probe จึงเปลี่ยน grouping ได้โดยไม่แตะ path. [Issuance](../experiments/thai_pilot/source_binding.py#L116) · [Structure check](../experiments/thai_pilot/model.py#L242) · [Coverage check](../experiments/thai_pilot/evidence_validation.py#L42) · [Preflight](../experiments/thai_pilot/assessment_binding.py#L274) · [Grouping](../experiments/thai_pilot/__init__.py#L504)

รัน probe เดียวกันกับก่อนแก้ทั้งสองฟังก์ชันที่ตรวจ SHA-256 ตรงใน RAM ได้ผล foreign proof ทั้งสามแขนเหมือนกัน. เป็นช่องว่างที่พบเพิ่มใน audit และมีอยู่ก่อน Graph budget repair. Proof ที่ถูกฉีดเกิดที่จุดส่งจาก Grammar ไป Registration ใน harness. กรณีนี้ไม่ได้ทดสอบหรือยืนยันว่าข้อความผู้ใช้เพียงอย่างเดียวสร้าง foreign proof ใน Public Pipeline ได้. Probes จบ Exit 0 เพราะ assertions ของ audit ตรวจยืนยัน observations. สถานะของข้อกำหนด ownership คือ FAIL.

Native counted coalescence แสดงอีกเหตุให้รักษา lineage ทั้งราย proof และราย owner. `เขาได้แมวมาสองตัว` ได้ `SUPPORTED`. ตัวแทนถือสอง `NounProof` จาก graph lattice ปัจจุบัน แต่หนึ่ง proof อยู่นอก lexical path ของตัวแทน. Code รวม `graph_inferences` ในเส้นทาง counted ด้วย `replace` และตรวจ `issue_candidate(updated)`. หลักฐานนี้แยกจาก foreign donor. หากซ่อมในอนาคต ควรทวน exact proof ที่ออกให้ owner/edge หรือเก็บ source owner ของ alternate ที่อนุญาตให้รวม โดยรักษา counted-alternative oracle. [Counted coalescence](../experiments/thai_pilot/__init__.py#L507) · [R30 counted oracles](../tests/test_thai_pilot_r30_graph.py)

## 5. Planner และ Publication Safety

ทุก required cutoff ใน native และ staged probes ไปถึง `mark_search_incomplete` ก่อนประกอบผล. `AnalysisSources.select` ปิด selection และ Planner ออก ABSTAIN ก่อนดู semantic frames. `_result` คืน diagnostic Candidate list โดย public Frames/Acts/Relations ไม่ได้ตั้งค่าจาก list นี้. Session `PUBLISHED` ยืนยัน delivery ของข้อความงดสรุป และไม่ได้ใช้ Graph proof เขียน memory. ผล `SUPPORTED/ACKNOWLEDGE_EVENT` จาก foreign-synset contrast เกิดเมื่อ search เดินครบหลัง intake รับ proof ผิด จึงเป็น evidence ว่า gate การหมดงบผ่าน แต่ provenance gate ยังมีข้อบกพร่อง. [Result assembly](../experiments/thai_pilot/__init__.py#L546) · [Planner](../experiments/thai_pilot/planner.py#L455) · [Publication](../experiments/thai_pilot/experimental_context.py#L199)

## 6. Regression Comparison

รัน `PYTHONHASHSEED=0 python3 -B -` ด้วย named `unittest` loaders และ audit hook. Broad ใช้ selection เดียวกับ TASK-022H ที่มี 460 methods. SHA-256 ของ sorted method IDs `b6cb056a203e47243290cdf7358894c637e67ee79565a846cebacaca2cdc1dcf` ตรง baseline. เทียบ exact test IDs และ subtest IDs พร้อมชนิด `FAIL/ERROR/SKIP` แล้วตรงครบ Broad 172 records, Frozen S1 11 records, Frozen S2 101 records และ Normative 9 blocked records. Guard hits 0. [Selection และ baseline](SEARCH_BUDGET_GRAPH_EVIDENCE_RETENTION.md#regression-matrix) · [Failure mapping](POST_REPAIR_FAILURE_MAPPING.md)

| ชุดตรวจ | ผลที่รันจริง | Exit |
| --- | --- | ---: |
| Graph Budget Repair · focused | 3/3 PASS | 0 |
| Preservation รวม Graph tests | 10/10 PASS และ 12 PASS subtests | 0 |
| Authoritative Replay | 5/5 PASS และ 11 PASS subtests | 0 |
| TASK-022G | 8/8 PASS และ 21 PASS subtests | 0 |
| Cache/Session Provenance B04/B05/B06/B14/B15/B16 | 6/6 PASS และ 27 PASS subtests | 0 |
| Publication/Session isolation | 20/20 PASS และ 81 PASS subtests | 0 |
| R35 | 10/10 PASS และ 45 PASS subtests | 0 |
| Frozen S1-A02 | 2 PASS, 1 Fixture Error | 1 |
| Frozen S1 | 36 PASS, 2 FAIL methods, 1 ERROR, 3 SKIP | 1 |
| Frozen S2 | 47 PASS, 33 FAIL methods, 11 ERROR | 1 |
| Normative Exact Wire | 97 PASS, 0 FAIL, 9 BLOCKED subtests | 0 |
| Broad | 383 PASS, 46 FAIL methods, 28 ERROR, 3 SKIP | 1 |

ทดสอบ Graph focused กับ before image ใน RAM ได้ 1/3 PASS, 4 failing subtests, 0 error/skip, Exit 1. IDs ที่ RED ตรงรายงาน repair ได้แก่ `test_graph_edge_limit_preserves_only_what_fits` ทั้ง `max_edges=16` และ `17` กับ `test_graph_step_limit_preserves_completed_edges_in_both_orders` ทั้งสองค่า `first`. บน Runtime ปัจจุบันทั้งสี่ผ่านและ early cutoff control ยังผ่าน. [Frozen-free controls](../tests/test_thai_pilot_search_budget_preservation.py#L220)

รัน Frozen S1-A02 ที่ error แยกและสังเกตเหตุจาก intake ได้ `FOREIGN_LEXICAL_PATH`. Method หยุดที่ unpack `local, = ...` ด้วย `ValueError` ก่อนถึง preservation assertion. จึงบันทึกเป็น **Fixture Error เดิม**. Broad/Frozen non-PASS ที่ตรง baseline ไม่เพิ่มจากการแก้ budget. **FAIL ใหม่ใน audit** คือ probe graph proof ownership. Probe นี้อยู่นอก assertions ของชุด frozen/targeted เดิม. [Frozen S1-A02](../tests/test_thai_pilot_r36_s1.py#L746)

## 7. Change Integrity

ตรวจ SHA-256, `lstat` file mode และ symlink targets ของโครงการก่อน/หลังใน scopes ที่อนุญาต. ไฟล์เดิม **394 รายการ** ตรงกันทุก field, mode changes 0, deletions 0 และ symlinks 0. รายงานนี้เป็นไฟล์เพิ่ม 1 รายการ. Runtime, Production, Tests, Frozen Expected Results, Knowledge Resources, README/Design และ Development History ตรง baseline ก่อน audit. ไฟล์ source/test ด้านล่างเป็น regular files mode `100644`. SHA-256 ตรงกับผลหลัง repair. ไม่มีการใช้ Git.

| รายการ | SHA-256 ก่อนและหลัง audit |
| --- | --- |
| `experiments/thai_pilot/__init__.py` | `70eac2e1e49485cd47ae97ebbb36423e922a53c2303d158cb3ab96518e4e539d` |
| `experiments/thai_pilot/noun_inference.py` | `b795e5b9923fc70e4a1d4b01259b85914fa326e5911179c293f43234f60c9cd8` |
| `tests/test_thai_pilot_search_budget_preservation.py` | `e1c82880253d240726aa8a6fe6250830c26494e4521dba81ff434300df340464` |
| `tests/test_thai_pilot_search_budget_evidence.py` | `3c81d488dc04c7fe1d2d35b33d5172c495c177f70a46c989f0fa67577e1d2688` |

Documentation Closing Gate ผ่าน Exit 0. ตรวจ 6 เอกสาร, 72 local links/anchors, Mermaid 10 flows/140 edges แบบ static, Bash syntax 3 blocks และ README Python examples 3 รายการ. ตรวจทิศของแผนภาพกับ source และยืนยันว่า TASK-022 ยังเป็น `[ ]`.

## 8. Remaining Foundation Gaps และ Audit Gate

| สถานะ | ขอบและหลักฐาน |
| --- | --- |
| PASS | Native budget preservation, all six capacity boundaries, normal traversal permutations, cache/snapshot/session isolation, exact owner retention และ abstention gate ตาม probes |
| FAIL · P0 ownership | Foreign `NounProof` ผ่าน preflight และเปลี่ยน complete semantic arbitration ได้เมื่อ injected ที่ Grammar handoff. Audit ระบุ root cause แล้วและหยุดก่อนแก้ Runtime. การตรวจรับรอบถัดไปควรแยก foreign path, foreign proof ค่าเท่ากัน, foreign synset และ native counted merge โดยตรึง Frozen oracles. |
| PARTIALLY VERIFIED | Native counted coalescence ถือ exact Graph proofs จาก Lattice เดียวกัน. Proof ที่เพิ่มไม่มี lexical owner แยกรายตัวใน projected Candidate. ต้องรักษา legitimate alternatives ระหว่างตรวจ provenance. |
| BLOCKED | Normative 9 subtests เดิม (diagnostic codec 7, historical artifact 2). Legacy Frozen fixture error และ Frozen S2 compatibility แยกจากผล budget preservation. |
| NOT TESTED | การสร้าง foreign proof ผ่าน public text ล้วน, traversal permutation ทุก topology, concurrency, platform อื่น, Mermaid render, Owner Full Suite, Remote CI และ Merge |

ส่งหลักฐานให้ Owner และ ChatGPT ตรวจอิสระก่อนพิจารณาการซ่อมกลไก Graph ownership. TASK-022 ยังอยู่ระหว่างตรวจรับ.
