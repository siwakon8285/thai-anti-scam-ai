# TASK-022H · Graph Evidence Retention at Search Limits

**พร้อมส่ง Owner ตรวจรับในขอบ Graph search budget**

## Root Cause และ Transfer Evidence ก่อนแก้ Runtime

Checkout มีการแก้ TASK-022H อยู่แล้ว. Guarded Replay ผ่าน 5/5 และชุดเสริมผ่าน 7/7 ก่อนเพิ่มกรณีใหม่. `_analyze.incomplete()` คืนหลักฐานที่อยู่ใน SearchEvidence ได้. ช่องว่างอยู่ก่อนถึง accumulator เมื่อ required Graph search ยังเดินอยู่. `noun_inference.infer_edges()` เก็บ Lexeme ที่ประกอบ `NounProof` เสร็จแล้วไว้ใน `results` จนจบการ traversal. เมื่อ `NounLimit` ถูกยกในรอบถัดไป ผลชุดนั้นไม่ถึง `_graph_readings()`. หาก Graph คืนครบแต่มีจำนวน edges เกินงบ `_graph_readings()` ยก `CapacityLimit` ก่อนส่งส่วนที่อยู่ในงบเข้า issuer เช่นกัน. [TASK-022H เดิม](SEARCH_BUDGET_EVIDENCE_PRESERVATION.md) · [Graph producer](../experiments/thai_pilot/noun_inference.py#L148) · [Graph intake](../experiments/thai_pilot/__init__.py#L453)

Trace ผ่าน Public Analyzer ใช้ Graph profile C, bundled resources และงบจริง. สำหรับ `เขาดื่มโกโก้. ผมกินแครอท` เริ่มพบหลักฐานเดิมหายที่ `max_graph_steps=17`. สลับ clause เดิมเป็น `ผมกินแครอท. เขาดื่มโกโก้` เริ่มพบที่ 22. งบ 22 ใช้ทดสอบได้ทั้งสองลำดับ. ก่อน exception มี exact inferred edge ที่ผ่านการตรวจเสร็จ 1 รายการ. ผลคืน 16 lexical edges จาก lattice และ 1 registered/validated Candidate ของ EXACT. Graph edges ในผลคืนเป็น 0 และ `GRAPH` limit มี readings 0 เพราะ cutoff เกิดก่อน Graph parse/registration. Profiler ตรวจฟังก์ชันใน Realizer ได้ 0 calls. งบปกติให้ inferred edges ครบทั้ง 2 ตามลำดับและ `PARTIAL/COMPLETE`. Trace เป็น observational probe ใน RAM.

ใช้หลักแยก cutoff จาก failure ที่ค้นครบและคง exact origin ตามกลไกที่ตรวจรับไว้ใน TASK-022H. ทางเลือกให้ producer ส่ง hypotheses ทีละรายการช่วยเก็บส่วนที่ผ่าน proof checks ก่อน cutoff โดยใช้พื้นที่ตาม edge budget. การ re-run หลัง cutoff ทำงานซ้ำและเปลี่ยน identity. การคืนทุก hypothesis โดยไม่ใช้ budget ทำให้คุมจำนวน evidence ไม่ได้. คง dedup key ของ Graph และทวนเงื่อนไขเดิม ได้แก่ slot anchor, sense/classification, competing domain และพิกัด TextView ก่อนรับ edge. Test oracle ใช้ `DRINK` และ `EAT` ร่วมทั้งสอง clause orders โดยคง Python และ Resources ระหว่าง A/B. ใช้ resource bundle และบททบทวนแหล่งเดิมที่ระบุ revision ในงานก่อนหน้า. [Transfer Evidence เดิมและแหล่งอ้างอิง](SEARCH_BUDGET_EVIDENCE_PRESERVATION.md#transfer-evidence-และ-expected-results-ก่อนแก้-runtime)

## Behavioral Contract ที่ตรึงก่อนซ่อม

| Control | Expected behavior |
| --- | --- |
| Graph search ครบ | คง status, path eligibility และ Graph evidence รูปเดิม. Duplicate semantic proof keys ใช้ลำดับและการแทนค่าเดิม. |
| Graph step cutoff หลังพบหลักฐาน | ส่ง exact inferred Lexeme ที่ทำ `NounProof` เสร็จแล้วและผ่าน issuer เดิมตามงบ. คง exact lexical Candidate, owner และ validated reading จาก stage ก่อนหน้า. |
| ไม่มีงบสำหรับ Graph edge เพิ่ม | เก็บแต่ส่วนที่อยู่ในงบ. Edge ที่เกินงบไม่มี issuance และหยุด traversal ที่จุดนั้น. |
| Cutoff ก่อนมี hypothesis ที่ตรวจครบ | คงเฉพาะ evidence จาก stages ที่เสร็จ. ไม่มี Graph Candidate/Frame หรือ inferred edge ที่สร้างทดแทน. |
| ทุก required cutoff | `ABSTAIN/INCOMPLETE` พร้อม `GRAPH_CAPACITY_LIMIT`, `GRAPH limit=True`, ไม่มี selected Frame, Realizer 0. Issuer/owner ผูกกับ invocation เดิม. |

## Test-first RED

Guarded `PYTHONHASHSEED=0 python3 -B -` และ `unittest` รัน `GraphSearchBudgetTests` ก่อนแก้ Runtime ได้ **1 PASS / 2 FAIL methods**, **4 failing subtests**, 0 ERROR/SKIP, Exit 1, Guard hits 0. Test สังเกต Lexeme ที่ Graph producer สร้างจริงและ CandidateOwner ที่ registration คืนจริง โดยเรียก Public Analyzer และใช้ budget จริง. ทั้งสอง Graph-step orders พบ exact edge แล้วแต่ผลคืน 0. `max_edges=17` คืน 16 แทน 17 ส่วน `max_edges=16` สร้าง hypotheses 2 รายการก่อนแจ้งงบเกินทั้งที่ควรหยุดที่รายการแรก. Early cutoff ผ่าน. ผลทั้งสี่เป็น Behavioral FAIL และไม่มี Fixture Error. [Non-Frozen controls](../tests/test_thai_pilot_search_budget_preservation.py)

## Runtime Change และ GREEN

`infer_edges()` ส่ง `(key, Lexeme)` ทีละรายการเมื่อสร้าง `NounProof` เสร็จ. `_graph_readings()` คงลำดับและการแทนค่าของ dedup key เดิม และหยุดเมื่อมี unique edge ถัดไปที่จะเกินงบรวม. เมื่อออกจากการสะสม จะส่งเฉพาะ exact Lexemes ที่อยู่ในงบให้ `_issue_edges` และ `SearchEvidence.derived_edges` ของ invocation เดิม. หากหยุดเพราะ budget ตัว handler เดิมประกอบ `Analysis` ที่มี diagnostic owners และ findings ที่ตรวจแล้ว. เมื่อสำรวจครบ Graph เดิน path, Grammar และ registration ตามเส้นทางเดิม. [Graph producer](../experiments/thai_pilot/noun_inference.py#L148) · [Graph collection](../experiments/thai_pilot/__init__.py#L453) · [Incomplete result](../experiments/thai_pilot/__init__.py#L546)

```mermaid
flowchart LR
    L["Lexical Lattice · exact edges ของ Analysis"] --> G["Graph inference · ตรวจ slot, sense และ NounProof"]
    G --> E["Graph collector · รับ unique edges ตามงบ"]
    E -->|ค้นครบ| P["Graph paths และ Grammar · ตรวจ Candidate"]
    E -->|NounLimit หรือ CapacityLimit| I["Incomplete result · คงหลักฐานที่ issuer รับแล้ว"]
    I --> D["Analysis diagnostics · คง owners และ readings ที่ตรวจแล้ว"]
    I --> A["Planner · งด assertion"]
```

คำสั่ง focused เดิมได้ **3/3 PASS**, 0 FAIL/ERROR/SKIP, Exit 0. ชุดเดิม 7 methods กับชุดใหม่รวมได้ 10/10 methods และ 12 successful subtests. Replay R1 ที่เก็บไว้ผ่าน 5/5 และ 11 subtests. [Test-first suite](../tests/test_thai_pilot_search_budget_preservation.py#L220) · [Authoritative Replay](SEARCH_BUDGET_AUTHORITATIVE_REPLAY.md)

| Public control หลังซ่อม | Lexemes เดิม / Graph | Registered / validated จาก stages ก่อนหน้า | GRAPH readings / limit | Realizer calls |
| --- | ---: | ---: | ---: | ---: |
| A→B, `max_graph_steps=22` | 16 / 1 `โกโก้` | 1 / 1 | 0 / true | 0 |
| B→A, `max_graph_steps=22` | 16 / 1 `แครอท` | 1 / 1 | 0 / true | 0 |
| A→B, `max_graph_steps=1` | 16 / 0 | 1 / 1 | 0 / true | 0 |
| A→B, `max_edges=16` | 16 / 0 | 1 / 1 | 0 / true | 0 |
| A→B, `max_edges=17` | 16 / 1 `โกโก้` | 1 / 1 | 0 / true | 0 |

Profiler ตรวจทุก call ใน Realizer และยืนยัน 0 ทั้ง 5 แขน. JSON ยังคง lexical และ graph proof diagnostics พร้อม limit โดยไม่มี live authority objects. Opt-in Session `graph-a` และ `graph-b` ผ่าน `step()` และใช้ memory sink. ทั้งสองคง exact inferred Lexeme ของตัวเองและไม่รับ Lexeme ของอีก Analysis. ได้ `ABSTAIN/INCOMPLETE`, Realizer 0, selected Frames ว่าง, memory state เดิม. `PUBLISHED` เป็น receipt ของข้อความงดสรุป. Probe Exit 0 และ Guard hits 0.

## Regression Matrix

รัน pre/post ด้วย CPython 3.14.8, Unicode 16.0.0, macOS arm64, `PYTHONHASHSEED=0 python3 -B -` และ guarded named `unittest` loaders. Audit hook กัน subprocess, network, file writes และ restricted paths. Broad ใช้ selection 460 methods เดิม โดยแยก Normative, TASK-022G, R1 และ preservation suite. เทียบ exact method/subtest IDs, outcome และรายละเอียด non-PASS ก่อน/หลัง. Guard hits 0 ทั้งสองรอบ. [Suite selection เดิม](NEUTRAL_SOURCE_COVERAGE_REPAIR.md#green-และ-broad-regression) · [Baseline mapping](POST_REPAIR_FAILURE_MAPPING.md)

| ชุดตรวจ | Methods | PASS | FAIL | ERROR | SKIP | BLOCKED | Exit |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| Authoritative Replay R1 | 5 | 5 | 0 | 0 | 0 | 0 | 0 |
| Preservation รวม new Graph controls | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| TASK-022G | 8 | 8 | 0 | 0 | 0 | 0 | 0 |
| Frozen S1-A02 | 3 | 2 | 0 | 1 | 0 | 0 | 1 |
| Frozen S1 | 42 | 36 | 2 | 1 | 3 | 0 | 1 |
| Frozen S2 | 91 | 47 | 33 | 11 | 0 | 0 | 1 |
| Normative Exact Wire | 18 | 15¹ | 0 | 0 | 0 | 9 subtests | 0 |
| Snapshot / Cache / Session B-04/05/06/14/15/16 | 6 | 6 | 0 | 0 | 0 | 0 | 0 |
| Publication และ Session Isolation | 20 | 20 | 0 | 0 | 0 | 0 | 0 |
| R35 | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| Broad Regression | 460 | 383 | 46 | 28 | 3 | 0 | 1 |

¹ Normative 15 methods จบแบบ PASS ทั้ง method. อีก 3 methods มี blocked subtests. ทั้งชุดได้ **97 PASS / 0 FAIL / 9 BLOCKED_DEPENDENCY** จาก 106 subtests. จำนวน methods กับ subtests ใช้คนละระดับ.

- **BASELINE_RED** · Frozen S1 มี 7 failure records (A01/P02), 1 fixture error และ 3 SKIP เดิม. Frozen S2 มี 67 failure และ 34 error records เดิม. Broad มี 104 failure, 65 error และ 3 SKIP records เดิม. ไม่มี unexpected regression.
- **Fixture Error** · Frozen S1-A02 ยังหยุดที่ unpack `local, = ...` ด้วย `ValueError: not enough values to unpack (expected 1, got 0)` เพราะ legacy fixture path ขาด issuance. อีก 2 methods ผ่าน. Non-Frozen Public Replay ใช้ exact native path และพิสูจน์การเก็บหลักฐานในพฤติกรรมเดียวกัน. [A02 Frozen](../tests/test_thai_pilot_r36_s1.py#L746) · [Attribution](SEARCH_BUDGET_AUTHORITATIVE_REPLAY.md#regression-mapping)
- **BLOCKED** · 7 normative diagnostic codec และ 2 historical artifact subtests ตาม baseline. 3 Frozen S1 SKIP เป็น typed decoder เดิม.

## Foundation Gap Register

| ประเด็น | สถานะและผลกระทบ |
| --- | --- |
| Lexical และ Grammar cutoff, owned Candidate และ preflight proof | `VERIFIED` · Authoritative Replay 5/5 และ preservation controls เดิม 7/7. |
| Required Graph inference cutoff ก่อนส่งคืน producer | `VERIFIED` · Graph steps และ edge slots, ทั้งสองลำดับ clause, exact issuance, session isolation และ Realizer 0. |
| Attachment / Orthography / Graph หลังแตะ stages อื่น | `PARTIALLY VERIFIED` · ชุดเดิมครอบ composition/cold-warm และ late graph cap. Attachment หลังรับ reading และทุก recovery budget permutation ยัง `NOT_TESTED` แยก. |
| Frozen compatibility | `BASELINE_RED` · Fixture ingress ของ S1-A02 และ Frozen S2 obligations คงแยกให้ Owner adjudicate ตามหลักฐานเดิม. |
| Diagnostic codec / historical oracle | `BLOCKED_DEPENDENCY` · Normative 9 subtests คงเดิม. |
| Public language scope และ Owner gates | Native role-free endpoint ยัง `NOT_VERIFIED` ตามหลักฐานเดิม. Concurrency, Linux/Windows, held-out/human evaluation, Owner Full Suite ที่ใช้ Git, CI และ Merge ยัง `NOT_TESTED`. [Baseline gap register](SEARCH_BUDGET_EVIDENCE_PRESERVATION.md#remaining-foundation-gap-register) |

## Change Integrity

ตรวจ `lstat`, SHA-256 ของ file bytes และ symlink targets จาก `readlink` ใน scopes ของ source, tests, resources, docs, reports, scripts, datasets, CI และ project root. Inventory **393 → 394 paths**, 388 unchanged, 5 modified, 1 report added, 0 deleted, 0 mode changes และไม่พบ symlinks. ไฟล์ที่แก้เป็น regular files mode `100644`. Production, Knowledge Resources, Frozen Tests, Expected Results และ Authoritative Replay ตรงก่อนเริ่ม. ไม่มีการใช้ Git หรือเข้าถึง private paths.

| ไฟล์ | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `experiments/thai_pilot/__init__.py` | `4078cd1e22f9adb0cbced1b85e0ebfae3727b82a09ded8578a12ee96ee49ce4f` | `70eac2e1e49485cd47ae97ebbb36423e922a53c2303d158cb3ab96518e4e539d` |
| `experiments/thai_pilot/noun_inference.py` | `9049421c4b6d544cfd01b822f7558a7b75061412f925cce1b7af24c7afa518da` | `b795e5b9923fc70e4a1d4b01259b85914fa326e5911179c293f43234f60c9cd8` |
| `tests/test_thai_pilot_search_budget_preservation.py` | `ebc84c1bb192050c5475d3140697835e770dafc0448aa2cb229feafb78a7361e` | `e1c82880253d240726aa8a6fe6250830c26494e4521dba81ff434300df340464` |

README และ DESIGN อธิบายเส้นทาง Graph ที่ใช้งานจริง. Development History คง TASK-022 เป็น `[ ]` สำหรับการตรวจรับตามกระบวนการ Owner. [Architecture](../README.md#system-architecture) · [Development History](../DESIGN.md#h-162--featv01-contextual-conversation--task-022h-graph-evidence-retention)

Documentation Closing Gate ใช้ `python3 -B -` ตรวจ 5 เอกสาร, local links/anchors 38 รายการ, Mermaid 9 flows/130 edges แบบ static, อ่าน AST ของ Runtime/test ที่เปลี่ยน 3 ไฟล์, `bash -n` สำหรับ README 3 blocks และรัน README Python examples 3 รายการ. Exit 0. ตรวจกราฟทิศทางและป้ายกับ source. Mermaid render, fresh installation และ Production interactive PTY ยัง `NOT_TESTED` ในรอบนี้.
