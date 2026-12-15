# TASK-022 · Independent Graph Proof Ownership Audit

**ผลตรวจ `FAIL` ที่ขอบการออกสิทธิ์ซ้ำและ detached selection · Graph Candidate Registration ปกติผ่านชุดที่ตรวจ**

การซ่อมตรวจ Graph claim กับ exact lexical path ก่อนสร้าง synset keys ได้ใน Public Analyzer. การตรวจเพิ่มพบสองช่องว่าง. Graph Lexeme ที่ออกให้ Analysis หนึ่งแล้วสามารถถูกย้ายสิทธิ์ไปยัง Analysis อื่นได้จาก controlled producer handoff และ Analysis เดิมสูญสิทธิ์ใน edge นั้น. อีกด้านหนึ่ง `AnalysisSources.capture()` ทำให้ Candidate ที่ถูกปฏิเสธจาก `issue_candidate()` ไปถึง Planner ได้เมื่อใช้ detached handoff. ผลยืนยันจำกัดที่ internal seams ซึ่งทดสอบแยกจากพฤติกรรมข้อความผ่าน Public Pipeline ปกติ. รอบนี้เพิ่มเฉพาะรายงานและหยุดก่อนแก้ Runtime. [NounProof Ownership Contract](../docs/thai-pilot-graph-proof-ownership-contract.md) · [Runtime Repair baseline](GRAPH_PROOF_OWNERSHIP_RUNTIME_REPAIR.md) · [Development History](../DESIGN.md#h-164--featv01-contextual-conversation--task-022-graph-proof-ownership-runtime-repair)

## 1. Independent Ownership และ Source-level Evidence Trace

ตรวจ Runtime และชุดทดสอบจาก checkout ปัจจุบัน. Harness ใช้ Public Analyzer profiles ที่รองรับ Graph, bundled graph และ Snapshot A จาก `foundation_knowledge()`. Snapshot B ใช้ R30 Lexical-only supplement ใน RAM ฉบับเดิม. เปรียบเทียบด้วย `is` หรือ `id` โดยถือ references ของทุก object ระหว่างตรวจ. ใช้ value equality เพื่อยืนยัน negative control ว่าค่าและพิกัดสามารถตรงกันได้แม้เจ้าของต่างกัน. รัน probes ด้วย `PYTHONHASHSEED=0 python3 -B -` พร้อม audit hook ปิด file writes, process creation, network และ private paths. [RAM resource helper](../tests/test_thai_pilot_r30_graph.py#L13)

| ความสัมพันธ์ | Source และหลักฐานจาก object identity |
| --- | --- |
| Analysis → Lexical Path | `_analyze()` สร้าง AnalysisOrigin จาก original TextView และผูก Snapshot. `issue_candidate()` ตรวจ exact edges ทุกตัวด้วย `edge_is_issued`. หลัง grouping `CandidateOwner.candidate` เป็น Candidate ตัวที่ Registration คืน และ `owner.origin is result._sources.origin`. [Origin](../experiments/thai_pilot/__init__.py#L533) · [Registration](../experiments/thai_pilot/source_binding.py#L153) |
| Analysis → Predicate | `GraphEdgeWitness.head` เป็น exact issued predicate Lexeme ใน path ของ owner. `head_evidence` เป็น Evidence object เดียวกับ `head.evidence` และ Frame ที่ใช้ proof ถือทั้ง head Evidence และ operand Evidence. `supports()` ทวน predicate/role/scope ก่อนรับ. [Graph witness](../experiments/thai_pilot/noun_inference.py#L53) · [Graph path gate](../experiments/thai_pilot/source_binding.py#L133) |
| Analysis → NounProof | `owner_invocation(owner).graph_edges` resolve exact owning edge. ใน direct readings `witness.proof is edge.inference is candidate.graph_inferences[0]`. `matches()` ตรวจ exact outer alias ควบคู่กับ nested references. [Issuer](../experiments/thai_pilot/source_binding.py#L121) · [Witness checks](../experiments/thai_pilot/noun_inference.py#L65) |
| NounProof → Nested Evidence | `witness.evidence is edge.evidence is proof.evidence`, `witness.anchor is proof.anchor` และ `witness.path is proof.path`. Controlled substitutions ที่เปลี่ยนเฉพาะ operand Evidence, taxonomy path, noun graph object หรือ predicate head ของ witness อันเดียวถูกกันไว้เมื่อ mixed กับ native witness เดิม. [Producer](../experiments/thai_pilot/noun_inference.py#L228) · [Graph collector](../experiments/thai_pilot/__init__.py#L458) |
| Analysis → Graph / Snapshot | `invocation.snapshot is` Snapshot ที่ส่งเข้าจริงและ `invocation.authority is snapshot_authority(snapshot)`. `witness.graph is invocation.noun_graph`. A และ B มี Snapshot Authority ต่างกันแม้ใช้ bundled noun graph instance เดียว. [Snapshot binding](../experiments/thai_pilot/source_binding.py#L81) · [Noun graph loader](../experiments/thai_pilot/noun_graph.py#L278) |
| Counted aggregation → Original owners | Native `เขาได้แมวมาสองตัว` คง `ACKNOWLEDGE_QUANTITY` และ `Analysis.graph_inferences` 2 proofs. ทั้งสอง resolve ถึงคนละ exact registered owner. Selected Candidate เก็บ proof ของตน 1 ตัว. [Equivalent owners](../experiments/thai_pilot/__init__.py#L507) · [Projection](../experiments/thai_pilot/source_binding.py#L228) |

## 2. Before/After Registration Flow และ Arbitration Integrity

**ก่อน repair ตาม baseline** Lexeme ใน lexical path ได้รับการตรวจ issuance. Foreign `Candidate.graph_inferences` ที่มีพิกัดตรงสามารถผ่าน preflight และ synset/anchor ของมันเข้า grouping. [Before trace](GRAPH_PROOF_OWNERSHIP_TEST_FIRST.md#root-cause-และ-authority-trace)

**หลัง repair · Native path ที่ตรวจจริง**

```mermaid
flowchart LR
    W["Graph witness · exact operand, head, proof และ graph"] --> I["Issuer · ผูกกับ Analysis และ Snapshot"]
    I --> G["Grammar · เสนอ Candidate"]
    G --> V["Registration · ตรวจ graph proof และ Frame Evidence"]
    V -->|ผ่าน| S["Synset / anchor keys · อ่านจาก admitted owner"]
    V -->|ผิดเจ้าของ| X["Reject · ไม่เข้า validated readings"]
    S --> A["Grouping และ alternative count"]
    A --> P["Arbitration / Planner · ใช้ accepted alternatives"]
```

ใช้ Python line trace ที่ `proof_keys` ถูกสร้างหลัง `registered_paths()` และ wrapper ที่เรียก `_registered_reading()`, `_remember_reading()` และ Planner จริง. Retained owner ทุกตัวเกิดตาม `registered → synset/anchor key → group`. Foreign proposals ที่ป้อนที่ Grammar handoff กลับจาก intake ด้วย `FOREIGN_GRAPH_PROOF` และไม่เกิด event ของ owner ที่ grouping หรือ Planner selection. ทั้งนี้การอ่าน synset ก่อนหน้านี้ใน Graph traversal เป็นส่วนของการสร้าง proof. จุดที่ตรวจคือการสร้าง **semantic key สำหรับ Arbitration**. [Registration](../experiments/thai_pilot/__init__.py#L67) · [Admission-to-key](../experiments/thai_pilot/__init__.py#L484) · [Key-to-count](../experiments/thai_pilot/__init__.py#L507)

## 3. A/B และ B/A ของ Native Registration Boundary

รัน 24 arms บน `เขาดื่มน้ำอัดลม`. ใช้คู่ Snapshot A→A, A→B และ B→A; แต่ละคู่ทวนทั้ง native traversal และลำดับสลับ Graph edges ที่ producer ส่งจริง. สำหรับ mixed cases สลับทั้งลำดับเสนอ valid/foreign และลำดับ licensed alternatives. สังเกตสอง synsets ของ native reading และตรวจ exact owner/candidate จาก Registration ถึง selected owners.

| Control | Intake rejects / Graph keys / groups ต่อ arm | ผลในทั้งสองลำดับ |
| --- | ---: | --- |
| Same-owner public control | 0 / 2 / 2 | `AMBIGUOUS`, `CLARIFY_GRAPH_SENSE`, selected owners ถูกต้อง 2 |
| Native สองทางอ่าน + same-value foreign proof | 1 / 2 / 2 | รักษา exact owners ทั้งสอง ไม่มี donor proof ใน selected owner |
| Native สองทางอ่าน + foreign proof ที่อ้างคนละ synset | 1 / 2 / 2 | `AMBIGUOUS` และเท่ากับ valid peer control |
| Foreign-only บน current lexical paths | 2 / 0 / 0 | `UNSUPPORTED`, selected Frames 0, Realizer 0 |

เพิ่ม 8 arms ที่ producer ให้ทั้ง valid witness และ witness ที่เสียทีละชั้น (operand Evidence, taxonomy tuple, graph object, predicate head) ก่อน/หลังกัน. ทั้งสองลำดับต่อ fault มี 2 issued graph edges ที่ถูกต้อง, พอดี `max_edges=10`, ไม่มี cutoff เทียม และ `AMBIGUOUS`. ตรวจว่าพื้นที่ใน budget และ dedup key ยังให้ witness เดิม. กรณีปกติที่ตรวจทั้งหมดมี Realizer 0. Probe runners Exit 0, guard hits 0. ผลนี้ตรวจ Graph claim ที่เสนอจาก Grammar และการเปลี่ยน nested fields ที่ระบุ. ช่องว่างเพิ่มเติมเกิดเมื่อกรณีเปลี่ยน provenance ที่ขอบลึกกว่านั้น.

## 4. ช่องว่างใหม่ที่ต้องตรวจรับ

### FAIL A · Reissue exact foreign Lexeme ที่ producer handoff

เริ่มจาก native Analysis ต้นทางที่มี `NounProof` และ Lexeme ออกสิทธิ์แล้ว จากนั้นเริ่ม Analysis ปัจจุบันที่ข้อความและ noun graph เหมือนเดิมโดยสลับ Snapshot A/B. จาก wrapper ที่เรียก `infer_edges()` จริง ส่ง **อีก witness ใน dedup key ของ native witness เดิม**. ใช้ exact donor Lexeme, `NounProof`, operand Evidence, anchor และ taxonomy path ทั้งชุด โดยเปลี่ยนเฉพาะ `head/head_evidence` ให้เป็น exact predicate ของ Analysis ปัจจุบัน. จึงเป็นกรณีที่ nested graph operands ยังตรงกันกับตัวเองและ `witness.matches()` ผ่าน. การทดลองอยู่ที่ producer handoff และใช้ data จาก native analyses สองชุด.

| Snapshot route | ลำดับเสนอ witness | ผลใน Analysis ที่รับ | Recheck owner ของ Analysis ต้นทาง |
| --- | --- | --- | --- |
| A→B | foreign ก่อน native | เก็บ native proof | Issuance เดิมยังผ่าน |
| A→B | native ก่อน foreign | เก็บ exact foreign proof เข้า selected Graph Candidate | Issuance เดิมหาย. `issue_candidate` ได้ `FOREIGN_LEXICAL_PATH` |
| B→A | foreign ก่อน native | เก็บ native proof | Issuance เดิมยังผ่าน |
| B→A | native ก่อน foreign | เก็บ exact foreign proof เข้า selected Graph Candidate | Issuance เดิมหาย. `issue_candidate` ได้ `FOREIGN_LEXICAL_PATH` |

**Root cause** `GraphEdgeWitness.matches()` ตรวจ alias ภายในพยานและ metadata เหมาะสมกับตัวพยาน. Collector ตรวจ exact issuance ของ `head` เท่านั้นก่อนรับ operand เข้ากลุ่ม. `issue_graph_edges()` ตรวจ graph ของ witness แล้ว `_issue_edges()` เขียนทับตาราง issuer ของ exact Lexeme ด้วย key `id(edge)`. การอ้าง head ปัจจุบันจึงเปิดทางให้ edge/proof/Evidence ที่เคยออกให้ Analysis ต้นทางถูกออกสิทธิ์ซ้ำ เมื่อรายการนั้นอยู่ท้าย dedup key. ทั้งสี่ arms ยัง `AMBIGUOUS` และ Realizer 0 เพราะทดสอบ synset เดิม. ผลที่ผิดคือ selected proof owner ขึ้นกับลำดับ และ Analysis เดิมสูญ issuance ของหลักฐานที่เคยตรวจผ่าน. [Collector](../experiments/thai_pilot/__init__.py#L458) · [Graph issuance](../experiments/thai_pilot/source_binding.py#L121) · [Exact-edge registry](../experiments/thai_pilot/lexicon.py#L36)

### FAIL B · `capture()` ยังส่ง owner ที่ถูกปฏิเสธเข้า detached Planner ได้

ใช้ native `เขาดื่มโกโก้` สอง Analysis ซึ่งทั้งคู่ให้ `SUPPORTED`. ใน receiving Candidate เปลี่ยนเพียง `graph_inferences` เป็น proof ค่าเท่ากันจาก donor. `_registered_reading()` ปฏิเสธ Candidate ดังกล่าวด้วย `FOREIGN_GRAPH_PROOF` ตามสัญญา. ส่ง Candidate เดิมไปที่ internal `AnalysisSources.capture()` โดยใช้ exact origin ของ receiving Analysis. `capture()` เรียก `issue_candidate()` แต่คืน tuple `owners` ที่รวมรายการที่ไม่ผ่าน. ตรวจได้ว่า `owner_invocation(captured) is None` และ `graph_proofs(candidate)` คืนว่าง. แต่ `select()` ยังคืน owner ดังกล่าว และ `SourceSelection.owner_issue()` ให้ `None`.

เรียก `_result` ด้วย status จาก native receiving result, Candidate/Frame เดิมที่สลับเพียง graph claim และ selection จาก `capture`. ได้ selected index `(0,)`, `ACKNOWLEDGE_EVENT` และ Realizer `nominal_label` 2 calls. ใน checkout ที่ตรวจ `capture()` มี callers ใน test/handoff fixtures. ไม่พบ caller จาก Public Analyzer ปกติ. **Root cause** รายการ `owners` ของ detached capture รวม record ที่ไม่ผ่าน issuance แล้วถูกใช้เป็นสิทธิ์เลือก. Generic non-assessment Planner ใช้ Frame ที่ส่งเข้า handoff เมื่อ status เป็น `SUPPORTED`. การทดสอบนี้ไม่อ้างว่า Public text ทำให้เกิด detached handoff. [Capture](../experiments/thai_pilot/source_binding.py#L207) · [Selection](../experiments/thai_pilot/source_binding.py#L254) · [Projection and handoff](../experiments/thai_pilot/__init__.py#L134) · [Planner](../experiments/thai_pilot/planner.py#L455)

ทั้งสอง failure probes จบ Exit 0 เพราะ assertions ตรวจยืนยัน observations. ผลต่อ ownership contract คือ FAIL. หยุดที่การวิเคราะห์และรายงานตามขอบ READ-ONLY.

## 5. Regression Matrix

Guarded named `unittest` loaders ใช้ CPython 3.14.8, Unicode 16.0.0, Darwin arm64 และ `PYTHONHASHSEED=0 python3 -B -`. เทียบ 23 summary/record lines จาก baseline หลัง repair ตรงกัน รวม exact method/subtest IDs และชนิด FAIL/ERROR/SKIP. Broad 172, Frozen S1 11, Frozen S2 101 non-PASS records และ Normative 9 blocked records ตรงตัวเดิม. Graph Ownership suite แยกรันและผ่าน 6 subtests ที่เคย RED. Guard hits 0. [Baseline ที่ใช้](GRAPH_PROOF_OWNERSHIP_RUNTIME_REPAIR.md#regression-comparison)

| Suite | ผลตรวจ | Exit |
| --- | --- | ---: |
| Graph Ownership | 9/9 PASS, 6 PASS subtests, 0 Fixture/Test Error | 0 |
| Graph Budget focused | 3/3 PASS, 4 PASS subtests | 0 |
| Preservation รวม controls | 10/10 PASS | 0 |
| Authoritative Replay | 5/5 PASS | 0 |
| TASK-022G | 8/8 PASS | 0 |
| Cache/Session Provenance | 6/6 PASS, 27 PASS subtests | 0 |
| Publication/Session Isolation | 20/20 PASS | 0 |
| R35 | 10/10 PASS | 0 |
| Frozen S1-A02 | 2 PASS, 1 Fixture Error เดิม | 1 |
| Frozen S1 | 36 PASS, 2 FAIL methods, 1 ERROR, 3 SKIP | 1 |
| Frozen S2 | 47 PASS, 33 FAIL methods, 11 ERROR | 1 |
| Normative Exact Wire | 97 PASS, 0 FAIL, 9 BLOCKED subtests | 0 |
| Broad Regression | 383 PASS, 46 FAIL methods, 28 ERROR, 3 SKIP | 1 |

Frozen S1-A02 fixture error เกิดก่อน preservation oracle ตาม baseline. Normative BLOCKED เป็น codec/artifact dependencies เดิม. ไม่มี unexpected regression ใน suite ที่รัน. Failures ของ Gate A/B ที่พบใน audit เป็น controlled observations นอกชุด baseline.

## 6. Change Integrity

ตรวจ SHA-256, `lstat` file modes และ symlink targets ในขอบโครงการที่อนุญาต. ไฟล์เดิม **399 paths** ตรงกันทุก field, mode changes 0, deleted 0, symlinks 0. Runtime และ Tests เปลี่ยน **0 ไฟล์** ในรอบ audit. รายการเหนือ baseline คือรายงานนี้ 1 ไฟล์. Production, Knowledge Resources, Frozen Expected Results, README และ Development History คงตาม checkout ก่อน audit. ไม่มีการใช้ Git.

| Runtime/Oracle ที่ทวน | Mode | SHA-256 ก่อนและหลัง audit |
| --- | ---: | --- |
| `experiments/thai_pilot/__init__.py` | `100644` | `778687db86c5a18f88e4aec1082c1d4b43cf2c048ef85613f5cf6a817621e7dc` |
| `experiments/thai_pilot/noun_inference.py` | `100644` | `28fffc0cd113a96ce2f09efdd2ed735f5aaebf3e06b93e47327e022f6eb5b3cc` |
| `experiments/thai_pilot/source_binding.py` | `100644` | `43e427655519bfa0176588d1624273d48660896896251a2ef873ad25ec6c9894` |
| `tests/test_thai_pilot_graph_proof_ownership.py` | `100644` | `1dd18c81da0573c39a10d7c2d4569707dcf5f904f81ab91049c6931caca18f44` |

Documentation Closing Gate ผ่าน Exit 0. ตรวจ 10 เอกสาร, 150 local links/anchors, Mermaid 14 flows/171 edges แบบ static และ README Python examples 3 รายการ. ตรวจเส้นทางในแผนภาพกับ source ปัจจุบันและยืนยัน TASK-022 ยังเป็น `[ ]`.

## 7. Remaining Foundation Gaps

| สถานะ | ขอบและหลักฐาน |
| --- | --- |
| VERIFIED | Native Grammar→Registration กัน foreign proof ก่อน synset keys, grouping และ alternative counting. Retain exact owners และ Budget preservation ผ่านในขอบที่ตรวจ. |
| FAIL | Producer handoff รับ GraphEdgeWitness ที่ประกอบ head ปัจจุบันกับ graph operand จาก Analysis อื่น. Exact edge ถูก reissue และ owner ต้นทางเสีย authority. ต้องทวน issuer lineage และการห้ามย้ายสิทธิ์โดยไม่ลดเกณฑ์รักษา valid edges. |
| FAIL | Detached `capture → select → _result` อนุญาต owner ที่ `issue_candidate()` ปฏิเสธ. ต้องแยก diagnostic capture จาก selection และทวน generic Graph Planner. |
| BLOCKED | Normative 9 subtests และ Frozen fixture/compatibility decisions เดิม. |
| NOT TESTED | ความเป็นไปได้ที่จะกระตุ้นสอง seams จากข้อความ public เพียงอย่างเดียว, Graph artifacts คนละเนื้อหา, concurrency, performance, platform อื่น, rendered Mermaid, Owner Full Suite, Remote CI และ Merge. |

TASK-022 ยังอยู่ระหว่างตรวจรับ. ส่งสอง root causes ให้ Owner และ ChatGPT ตรวจอิสระก่อนพิจารณา Runtime Repair เพิ่ม.
