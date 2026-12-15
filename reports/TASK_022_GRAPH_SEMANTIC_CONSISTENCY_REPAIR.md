# TASK-022 · Graph Semantic Consistency Repair

**READY_FOR_INDEPENDENT_REVIEW · TASK-022 OPEN**

## Root cause และกลไกที่แก้

Graph Producer ออก witness สำหรับ inferred edge จาก Analysis และ Snapshot เดิม. Grammar ใช้ edge เป็น THEME ของ counted Frame. Registration ตรวจ identity ของ witness, graph, path และ Frame Evidence ผ่าน `_graph_path_issue()` แต่ `GraphEdgeWitness.supports()` เดิมยืนยันเพียง predicate, role, scope และ Evidence identity. การตรวจ object และ quantity ใน partial recovery จึงไม่ครอบคลุม complete readings. [ผลตรวจต้นทาง H-173](TASK_022_FINAL_INDEPENDENT_VERIFICATION.md)

แก้ที่ `GraphEdgeWitness.supports()` ซึ่งเป็นจุดผูก semantic claim กับ Graph Evidence ก่อน Admission. สำหรับ counted predicate ต้องมี exact inferred THEME เป็น nominal head, object ตรงกับ concept ของ edge และ quantity part เดียวที่อ้าง lexical operands ใน Frame. Classifier ต้องตรงกับ anchor และค่าจำนวนที่คำนวณใหม่จาก lexical operands ต้องตรงทั้ง nominal part และ Frame. Registration ยังคงตรวจ issuer/owner/Snapshot ตามเดิมก่อน Planner และ Publication. [Runtime Diff](TASK_022_GRAPH_SEMANTIC_CONSISTENCY.diff)

## RED → GREEN และ Native Controls

`GSC-01` ใช้ `graph_replay()` เดิม. Positive control ตรวจ native CandidateOwner, exact producer witness, inferred edge, Snapshot และ Frame «รถยนต์ 2 คัน». Negative controls เปลี่ยนเฉพาะ claim `object=สมุด` หรือ `quantity=(3, 'คัน')` ในสำเนา Frame โดยคง proof, Path, Evidence และ issuer จริง. Public arms ใช้ grammar fault injection กับ native producer และตรวจ Candidate ที่ Registration รับ.

| Test ID / Subtest parameters | ก่อน | หลัง |
| --- | --- | --- |
| `GSC-01`, clause order A/B และ B/A × `field=object,quantity` × `order=valid-first,invalid-first`, `boundary=capture` | 8 RED | 8 PASS · มีเฉพาะ exact admitted owner ของ valid Candidate |
| `GSC-01`, axes เดียวกัน, `boundary=public` | 8 RED | 8 PASS · Registration ปฏิเสธทุก altered Candidate และยังเลือก valid Candidate. Mixed multi-frame answer คง abstention policy และ Grant/Realizer 0 |
| `AUD-GBA-01`, A/B และ B/A และ `AUD-GBA-02` native Graph Event | PASS | PASS · Native witness lineage และ owner คงเดิม |

รัน `tests.test_thai_pilot_independent_findings.IndependentFindingsTests.test_gsc_01_graph_semantics_preserve_valid_peer` ก่อนแก้ Exit `1`, 16 RED, 0 ERROR และหลังแก้ Exit `0`, 16 PASS, 0 ERROR. Independent Findings รวม 9/9 methods และ 48 PASS subtests. Fixture error 0 ในชุดใหม่. [Executable controls](../tests/test_thai_pilot_independent_findings.py)

## Regression

ใช้ wrapper H-172 บน CPython 3.12.13 / Darwin arm64 พร้อม deferred annotations ใน RAM และ guard ที่ปิด external process/socket. รันเฉพาะจุดก่อน Broad. Broad รันเพิ่มหนึ่งครั้งเพราะต้องรวม output จากสอง session chunks เพื่อเทียบราย ID. เทียบ Test ID/Subtest ID, status และ failure/skip message เท่ากับ H-172 ทุก record เดิม. [Baseline, wrapper และ scope](TASK_022_FOUNDATION_REPAIR_CONSOLIDATION.md#regression-comparison)

| ชุด | ผล | Exit |
| --- | --- | ---: |
| Graph Ownership / Authority, Graph/Search Budget | 9/9, 14/14, 15/15 methods | 0 |
| DAP / Event Evidence & Candidate Isolation / Cache-Session-Publication / R35 | 14/14, 9/9, 26/26, 10/10 methods | 0 |
| Frozen S1 / Frozen S2 | 36/42 และ 50/91 methods | 1 |
| Normative Exact Wire | 97 PASS / 9 BLOCKED subtests | 0 |
| Broad | 442/529 methods, 2,528 records ตรง baseline | 1 |

`NEW_REGRESSION=0`. Broad คง 115 failure records และ 65 errors เป็น `BASELINE_RED`. Decoder skips เดิม 3 รายการและ Normative historical/codec arms เดิม 9 รายการเป็น `BLOCKED_DEPENDENCY`. CPython 3.14.8 ไม่มี interpreter target ในเครื่อง และ Owner Full Suite มี Source Integrity steps ที่ใช้ Git ทั้งคู่ยัง `NOT_TESTED`.

## Change Integrity และข้อเสนอให้ Owner

เทียบ SHA-256, mode และ symlink targets จาก inventory ก่อนงาน 433 entries. ไฟล์เดิม 430 entries ตรงทั้งหมด. เปลี่ยนเฉพาะ `noun_inference.py`, เพิ่ม method ใน Non-Frozen test เดิม และ append Development History. เพิ่มรายงานและ diff รวม 435 entries. Production Runtime, Knowledge Resources, Frozen Tests และ Expected Results เดิมคงเดิม.

| ไฟล์ | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `DESIGN.md` | `fdeb60093ffff0bed0bf628d17f4860e749489a009161796cdfd3e541828243b` | `d014825c92e431605769394019e14c1c1ef4474145ec95751c367de96c7b1d34` |
| `experiments/thai_pilot/noun_inference.py` | `1511e8a1fb09165a745dcb6e2f14756befc91f502445feffa64dfbd01051252b` | `9bab6c3b12e427241f6c05b0665957b22fd3c6603e3347c804c5e200d5991e7d` |
| `tests/test_thai_pilot_independent_findings.py` | `f14ee20ea2b1b48c07994c2211b3c49fab3e45b13e7d6cf111b240466f956353` | `5bf4632bf56290bc785cec514a87215ea4e35bc19aeae4a5845448bd2f15fcc0` |

Runtime diff SHA-256 `534147a52ac83f9b4282356b9db509586d34d87b1cfb23fa21080cfbb1659a76`. Reverse dry-run ผ่าน Exit `0`. ขอบที่ยืนยันคือ counted Graph admission และ publication behavior ใน controls. Graph roles อื่นยังใช้ contract เดิม. เสนอให้ Owner และ ChatGPT ตรวจ semantic binding และเทียบผลบน interpreter อ้างอิงก่อนพิจารณาปิด TASK-022. [Development History](../DESIGN.md#h-174--featv01-contextual-conversation--task-022-graph-semantic-consistency-repair)

ค่า test SHA-256 ในตารางตรวจซ้ำจากไฟล์จริงและเป็น hexadecimal ครบ 64 ตัวอักษรทั้งก่อนและหลัง. ค่า DESIGN หลังงานในตารางอ้าง H-174 ก่อนเพิ่ม H-175. [Final Evidence Completion](TASK_022_FINAL_EVIDENCE_COMPLETION.md)
