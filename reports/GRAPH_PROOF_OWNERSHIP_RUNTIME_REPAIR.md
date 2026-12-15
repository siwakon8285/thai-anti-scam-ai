# TASK-022 · Graph Proof Ownership Runtime Repair

**`GRAPH_PROOF_OWNERSHIP_REPAIR_READY_FOR_INDEPENDENT_REVIEW`**

Experimental Thai Pilot ตรวจ Graph proof กับ exact issued Lexeme และ Evidence ก่อนใช้ใน Arbitration. เทสต์ Ownership ผ่าน 9/9 และทั้ง 6 RED subtests เปลี่ยนเป็น PASS. Graph Budget ผ่าน 3/3 และ Broad คง 383/460 ตาม baseline. [ผล Test-first เดิม](GRAPH_PROOF_OWNERSHIP_TEST_FIRST.md) · [Development History](../DESIGN.md#h-164--featv01-contextual-conversation--task-022-graph-proof-ownership-runtime-repair)

## Transfer Evidence ก่อนแก้ Runtime

Owner อนุมัติให้ซ่อมหลังตรวจ Test-first RED. รันซ้ำด้วย `PYTHONHASHSEED=0 python3 -B -` และ guarded `unittest`. ผล 9 methods คือ 3 PASS, 6 Behavioral RED, 0 Fixture Error/Test Error/SKIP. RED ครอบคลุม 6 failing subtests และ 3 method-level failures. Test module ที่ตรึงมี SHA-256 `1dd18c81da0573c39a10d7c2d4569707dcf5f904f81ab91049c6931caca18f44`. [Approved contract](../docs/thai-pilot-graph-proof-ownership-contract.md) · [RED baseline รายกรณี](GRAPH_PROOF_OWNERSHIP_TEST_FIRST.md#test-first-red-และ-scope-ของ-controls)

`issue_candidate()` ตรวจกำเนิดของ Lexeme ใน path แต่ยังไม่ทวน `Candidate.graph_inferences` กับ proof ที่ producer ออกให้ path นั้น. `source_coverage()` ตรวจ nested Evidence ด้วยพิกัด จึงไม่ยืนยัน Analysis เจ้าของ. `_graph_readings()` ใช้ proof synset/anchor จาก proposal ดิบคำนวณกลุ่ม. Counted merge เดิมสร้าง representative ใหม่และใส่ proofs ของอีก reading เข้า path เดิมในชั้นผลรวม. [Registration](../experiments/thai_pilot/source_binding.py#L116) · [Source Coverage](../experiments/thai_pilot/evidence_validation.py#L42) · [Graph grouping](../experiments/thai_pilot/__init__.py#L504)

ใช้ authority ต่อ Analysis ที่มีอยู่เป็นขอบเดียวสำหรับออก graph witness จาก exact Lexeme, predicate/head, `NounProof`, nested Evidence, anchor และ taxonomy path. ใช้ exact Snapshot และ noun graph จาก invocation. ตรวจ graph claims ก่อน Registration ใช้ owner. ปฏิเสธ witness ที่ไม่สมบูรณ์โดยไม่กันพื้นที่ของ graph edges ที่ใช้ได้. ให้ counted alternatives คง original owners และรวมรายการ proofs ที่ใช้ได้เมื่อแสดงผลของกลุ่มที่เลือก. Exposed `Analysis.graph_inferences` คงความสามารถเดิม และ selection ไม่ได้สวม owner จาก peer. การเพิ่มเพียง `is` ของ outer proof ไม่ผ่าน nested challenge. การใช้ resource hash หรือพิกัดอย่างเดียวไม่แยก Analysis. ไม่สร้าง lexical rules หรือ reparse หลัง cutoff.

ทวน PyBot รุ่นที่ตรึง `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ผ่าน HTTPS. Runtime แยก proposal จาก arbitration และให้ arbiter เลือกข้อความ. Pilot ตรวจ typed graph claims ก่อนเข้า arbitration ตามสัญญาของโครงการ. ใช้ตาราง `_Invocation` ที่มี `AnalysisOrigin` แบบ identity equality อยู่แล้ว และเก็บ references ของ evidence ภายใน invocation เพื่อรักษาเจ้าของ. เอกสาร Python ระบุว่า `WeakKeyDictionary` ใช้ equality ของ key จึงคงวิธีแยก identity ที่มีอยู่และไม่ใช้ `NounProof` ที่เทียบค่ามาเป็น key ของ authority. [PyBot Runtime](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/runtime.py#L57) · [Arbiter](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py#L196) · [Python weak references](https://docs.python.org/3.14/library/weakref.html#weakref.WeakKeyDictionary)

## Runtime Changes และ Data Flow

**Before** Lexeme ที่ออกใน Analysis ปัจจุบันพา foreign proof ผ่านการตรวจ path และพิกัด. Graph grouping อ่าน synset/anchor ของ candidate โดยยังไม่ได้ตรวจว่า proof ตัวนั้นเป็นของ path. ใน foreign-only controlled probe ผลจากสองทางอ่านถูกจัดเป็น group เดียวและ Planner ใช้ `ACKNOWLEDGE_EVENT`. [Before diagram และ trace](GRAPH_PROOF_OWNERSHIP_TEST_FIRST.md#root-cause-และ-authority-trace)

**After · Implemented and integrated**

```mermaid
flowchart LR
    N["AnalysisOrigin · Snapshot และ noun graph"] --> W["GraphEdgeWitness · exact Lexeme, proof, head, operands และ taxonomy path"]
    W -->|ตรวจ witness ก่อนนับงบ| I["Issuer · บันทึก graph edge ใน invocation"]
    I --> G["Grammar · ประกอบ Candidate"]
    G --> V["Registration · ตรวจ exact path, proof และ Frame operands"]
    V -->|ผ่าน| A["Arbitration · ใช้ proof ของ admitted owner"]
    V -->|ปฏิเสธ claim| D["Diagnostics · คง issued edges และ valid owners"]
    I -->|required cutoff| D
    A --> P["Planner · คงความกำกวมเมื่อมี licensed alternatives"]
    D -->|required cutoff| B["ABSTAIN/INCOMPLETE · ไม่มี selected Frame"]
```

- **Issuer** `GraphEdgeWitness` จับ references จาก `infer_edges()` ตอน proof และ Lexeme ถูกสร้าง. ตรวจว่า proof, operand/head Evidence, anchor และ taxonomy path ยังตรง object เดิม. Collector ตรวจ witness และ exact noun graph/head ก่อนคิด edge budget. ใน `finally` คืนเฉพาะ hypotheses ที่อยู่ในงบและผูกกับ Snapshot ของ current invocation. Issued graph Lexemes คงอยู่ใน `SearchEvidence.derived_edges`. [Derivation witness](../experiments/thai_pilot/noun_inference.py#L53) · [Bounded collection](../experiments/thai_pilot/__init__.py#L453) · [Issuer](../experiments/thai_pilot/source_binding.py#L121)
- **Registration** `issue_candidate()` ตรวจ lexical issuance เดิม แล้วตรวจชุด `NounProof` ตรงชุด proof ที่ออกให้ inferred edges ของ lexical path ด้วย identity. ตรวจ graph binding ของ edge, exact predicate/head ใน path, nested lineage, predicate/scope และการใช้ exact operand/head Evidence ร่วมใน Frame ที่จะกล่าว. Reject ก่อน owner เข้า grouping และก่อนบันทึก validated reading. Value/span ใช้ตรวจ consistency ภายใน lineage ที่ตรวจแล้ว. [Graph path validation](../experiments/thai_pilot/source_binding.py#L133) · [Frame binding](../experiments/thai_pilot/noun_inference.py#L74)
- **Arbitration และ projection** `_graph_readings()` ใช้ `owner.candidate` ที่ผ่าน Registration สร้าง grouping key. Counted alternatives อยู่ใน group เดียวตามเกณฑ์เดิม โดยคง exact CandidateOwner ของแต่ละ reading. `Analysis.graph_inferences` รวม proofs จาก owners ที่ลงทะเบียนใน Analysis เดียวกัน. `Candidate.graph_inferences` ของ representative แสดงเฉพาะ proofs ที่ Candidate นั้นถือ. ทางเลือกที่ผ่านยังย้อนถึงเจ้าของเดิมผ่าน registry. [Grouping](../experiments/thai_pilot/__init__.py#L507) · [Graph projection](../experiments/thai_pilot/source_binding.py#L228)

## RED/GREEN ราย Test และ Subtest

รันคำสั่งเดิม `PYTHONHASHSEED=0 python3 -B -` กับ guarded named `unittest` loader ก่อน/หลัง runtime edit. Test-first suite คง hash เดิม. ก่อนแก้ Exit 1, หลังแก้ Exit 0 และ guard hits 0 ทั้งสองรอบ. ตารางแสดง 6 subtests และ 3 method-level failures แยกตาม oracle. [Non-Frozen oracle](../tests/test_thai_pilot_graph_proof_ownership.py)

| Test / Subtest | ก่อนแก้ | หลังแก้ |
| --- | --- | --- |
| `test_same_value_foreign_analysis_proof_is_rejected_in_both_offer_orders` · `foreign_first=False` | RED · รับ foreign claim ค่าเท่ากัน | PASS · ปฏิเสธ claim และคง two owned alternatives |
| method เดียวกัน · `foreign_first=True` | RED · รับและเลือก representative ที่อ้าง donor | PASS · เลือก current owners ทั้งสองตามหลักฐาน |
| `test_different_snapshot_proof_is_rejected_in_a_b_and_b_a` · `source_is_foundation=True` | RED · Snapshot A→B ผ่าน | PASS · foreign claim ตกและ ambiguity คงเดิม |
| method เดียวกัน · `source_is_foundation=False` | RED · Snapshot B→A ผ่าน | PASS · ผลตรงอีกลำดับ |
| `test_foreign_synset_cannot_change_a_complete_ambiguity_or_publish_alone` · `valid_alternatives_present=True` | RED · synset ผิด path ผ่าน intake | PASS · `AMBIGUOUS/CLARIFY_GRAPH_SENSE` และ Realizer 0 |
| method เดียวกัน · `valid_alternatives_present=False` | RED · รับ 2, selected 1, Frame 1, Realizer 2 | PASS · รับ 0, selected 0, Frame 0, Realizer 0 |
| `test_exact_outer_graph_proof_cannot_launder_foreign_nested_evidence` | RED · exact outer alias พา foreign Evidence ผ่าน | PASS · ปฏิเสธที่ issuer/collector และยังใช้ peer ที่ตรวจได้ |
| `test_session_cannot_publish_with_a_proof_from_another_session` | RED · foreign-only Session ตอบ `ACKNOWLEDGE_EVENT`, Realizer 2 | PASS · `UNSUPPORTED` และ Realizer 0. Receipt `PUBLISHED` ตรงข้อความ fallback |
| `test_graph_cutoff_retains_exact_valid_reading_without_foreign_proof` | RED · `validated_readings` มี 2 | PASS · คง exact good owner 1, `ABSTAIN/INCOMPLETE`, Selected Frame 0 และ Realizer 0 |

| Positive control | ก่อน / หลัง |
| --- | --- |
| `test_public_owned_proofs_preserve_both_graph_alternatives` | PASS / PASS |
| `test_counted_merge_preserves_real_proofs_from_original_readings` | PASS / PASS |
| `test_graph_cache_keeps_issuer_identity_cold_and_warm_across_snapshots` | PASS / PASS |

รวม **9/9 PASS methods, 6/6 PASS subtests, 0 FAIL/ERROR/SKIP**. Fixture Error และ Test Error เป็น 0.

## Ownership และ Provenance Verification

- `เขาดื่มน้ำอัดลม` มี native graph alternatives `07927512-n` และ `07936548-n`. ทวน bad-first และ good-first ด้วย same-valued donor. หลังแก้รับเฉพาะ current registrations 2 ชุด, ทั้งสอง `AMBIGUOUS/CLARIFY_GRAPH_SENSE` และ selected proof ไม่มีตัวจาก donor. Foreign-only ใน standalone และ session จบ `UNSUPPORTED`, selected index ว่าง และ Realizer 0. ทวนด้วย controlled injection และ real Planner/Realizer call tracing. Exit 0.
- Producer probes สลับ exact taxonomy path มาเป็น tuple ค่าเท่ากันของอีก Analysis และส่ง witness ที่อ้าง noun graph object คนละตัวแต่ข้อมูลเท่ากัน. ทั้งสองถูกกันก่อนใช้ edge budget. เมื่อกำหนด `max_edges=9` ยังเก็บ peer graph edge `07936548-n` ที่ออกให้ใน Analysis ปัจจุบันได้. Probe เพิ่มที่สลับเฉพาะ predicate Evidence ใน Frame ถูกปฏิเสธที่ Registration. สอง valid alternatives ยังให้ `AMBIGUOUS`, Realizer 0. Exit 0.
- Native counted case `เขาได้แมวมาสองตัว` ได้ `ACKNOWLEDGE_QUANTITY`. Selected CandidateOwner เป็น object เดียวกับที่ Registration คืน. `Analysis.graph_inferences` มี proof 2 ตัวและแต่ละ proof ย้อนผ่าน registry ถึง exact owner, Lexeme และ predicate ของตัวเอง. Exit 0.
- รัน six graph-budget boundary probes ซ้ำ ตั้งแต่ก่อนสร้าง proof จนหลัง validated reading. Lexeme/Reading counts และ identity คงตาม baseline. ทั้งหกแขนใช้ `ABSTAIN/INCOMPLETE`, Selected Frames 0 และ Realizer 0. Exit 0. [Independent capacity boundaries](INDEPENDENT_GRAPH_SEARCH_BUDGET_AUDIT.md#3-capacity-boundary-matrix)

## Regression Comparison

CPython 3.14.8, Unicode 16.0.0, Darwin arm64. รัน `PYTHONHASHSEED=0 python3 -B -` ผ่าน guarded named `unittest` loaders โดยคง suite selection และแยก ownership delta จาก Broad. เปรียบเทียบ method IDs, subtest IDs, outcome และ summary ของทั้ง 11 กลุ่ม. Broad 172 non-PASS records, Frozen S1 11 records และ Frozen S2 101 records ตรง baseline. [Baseline selection](GRAPH_PROOF_OWNERSHIP_TEST_FIRST.md#regression-comparison)

| ชุดตรวจ | ก่อนและหลัง | Exit |
| --- | --- | ---: |
| Graph Budget focused | 3/3 PASS และ 4 PASS subtests | 0 |
| Preservation รวม Graph Budget | 10/10 PASS และ 12 PASS subtests | 0 |
| Authoritative Replay | 5/5 PASS | 0 |
| TASK-022G | 8/8 PASS | 0 |
| Cache/Session Provenance B04/B05/B06/B14/B15/B16 | 6/6 PASS | 0 |
| Publication และ Session isolation | 20/20 PASS | 0 |
| R35 | 10/10 PASS | 0 |
| Frozen S1-A02 | 2 PASS, 1 Fixture Error เดิม | 1 |
| Frozen S1 | 36 PASS, 2 FAIL methods, 1 ERROR, 3 SKIP | 1 |
| Frozen S2 | 47 PASS, 33 FAIL methods, 11 ERROR | 1 |
| Normative Exact Wire | 97 PASS, 0 FAIL, 9 BLOCKED subtests | 0 |
| Broad Regression | 383 PASS, 46 FAIL methods, 28 ERROR, 3 SKIP | 1 |

**Unexpected Regression** 0. S1-A02 ยังเข้า fixture error จาก `FOREIGN_LEXICAL_PATH` ก่อน preserve oracle. Broad/Frozen non-PASS คงเป็น baseline. Normative BLOCKED เดิมแยกเป็น diagnostic codec 7 และ historical artifacts 2. [Fixture classification](INDEPENDENT_GRAPH_SEARCH_BUDGET_AUDIT.md#6-regression-comparison) · [Failure mapping](POST_REPAIR_FAILURE_MAPPING.md)

## Change Integrity

ตรวจ SHA-256, `lstat` file modes และ symlink targets ใน inventory ก่อน/หลัง **398 → 399 paths**. ไฟล์เดิมตรง 392, เปลี่ยน 6, เพิ่มรายงาน 1, ลบ 0, mode changes 0 และไม่พบ symlink. เปลี่ยน Experimental Runtime สามไฟล์ด้านล่าง, README, DESIGN/History และสถานะการนำ Contract ไปใช้. Production, Knowledge Resources, Frozen tests/fixtures/Expected Results, Non-Frozen oracle ที่ตรึง, dependency pins และ CI ใช้ bytes เดิม. ไม่มี Git, dependency หรือ dataset เพิ่ม.

| ไฟล์ runtime หรือ oracle | Mode | SHA-256 ก่อน | SHA-256 หลัง |
| --- | ---: | --- | --- |
| `experiments/thai_pilot/noun_inference.py` | `100644` | `b795e5b9923fc70e4a1d4b01259b85914fa326e5911179c293f43234f60c9cd8` | `28fffc0cd113a96ce2f09efdd2ed735f5aaebf3e06b93e47327e022f6eb5b3cc` |
| `experiments/thai_pilot/source_binding.py` | `100644` | `e17f644ce08a979cbe8a2b3bfcd0855103df8ef7bb47b2c4f1dc95b21c7d122b` | `43e427655519bfa0176588d1624273d48660896896251a2ef873ad25ec6c9894` |
| `experiments/thai_pilot/__init__.py` | `100644` | `70eac2e1e49485cd47ae97ebbb36423e922a53c2303d158cb3ab96518e4e539d` | `778687db86c5a18f88e4aec1082c1d4b43cf2c048ef85613f5cf6a817621e7dc` |
| `tests/test_thai_pilot_graph_proof_ownership.py` | `100644` | `1dd18c81da0573c39a10d7c2d4569707dcf5f904f81ab91049c6931caca18f44` | `1dd18c81da0573c39a10d7c2d4569707dcf5f904f81ab91049c6931caca18f44` |

Documentation Closing Gate ผ่าน Exit 0. ตรวจ 9 เอกสาร, 122 local links/anchors, Mermaid 13 flows/164 edges แบบ static, Bash syntax 3 blocks, README Python examples 3 รายการ และ AST ของโมดูล runtime/test 4 ไฟล์. README และ DESIGN แสดง graph witness ในเส้นทางที่ยืนยันจาก Runtime.

## Remaining Foundation Gaps

| ขอบ | ผล |
| --- | --- |
| Graph Proof Ownership และ Search Budget | `VERIFIED` ใน native และ controlled contrasts ตามรายงาน. Diagnostic projections ติดตาม exact owners ใน RAM. |
| Frozen compatibility | `BASELINE_RED` · S1-A02 fixture ingress และ historical S2 compatibility ยังแยกให้ Owner adjudicate ตามเดิม. |
| Diagnostic codec / historical oracle | `BLOCKED_DEPENDENCY` · 9 normative subtests เดิม. |
| ขอบการตรวจเพิ่ม | `NOT TESTED` · Graph artifacts คนละเนื้อหา, concurrency, performance/retention profile, Linux/Windows, Native role-free positives, Mermaid render, Owner Full Suite, Remote CI และ Merge. |

TASK-022 คง `[ ]` ระหว่างรอ Owner และ ChatGPT ตรวจอิสระ. [Development History](../DESIGN.md#h-164--featv01-contextual-conversation--task-022-graph-proof-ownership-runtime-repair)
