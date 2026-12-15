# TASK-022 · Graph Proof Ownership Closure · Test-first

**สถานะ `TEST_FIRST_RED_READY_FOR_INDEPENDENT_REVIEW` · Runtime Repair และ post-repair GREEN รอการตรวจรับ**

ยืนยันต้นเหตุที่ Registration และ Graph grouping ด้วย `NounProof` จาก Public Analysis จริง. Lexeme ที่ path ใช้เป็นของ Analysis ปัจจุบันได้ แม้ `Candidate.graph_inferences` อ้าง proof จากอีก Analysis. อีก control ยืนยันว่า exact outer proof ที่ Lexeme ถือยังมี nested Evidence ผิด Analysis ได้. เทสต์ใหม่ **3 PASS / 6 Behavioral RED methods**, รวม 6 failing subtests และ 3 method-level failures, **0 Fixture Error / 0 Test Error / 0 SKIP**. Runtime, Knowledge Resources และ Frozen Expected Results คงเดิม. [NounProof Ownership Contract](../docs/thai-pilot-graph-proof-ownership-contract.md) · [Independent audit](INDEPENDENT_GRAPH_SEARCH_BUDGET_AUDIT.md)

## Root Cause และ Authority Trace

| ผู้สร้างหรือผู้ใช้ | หลักฐานที่มีและจุดที่ตรวจ |
| --- | --- |
| Compiler และ Analysis | `_finalize_snapshot()` เก็บ `SnapshotAuthority` ต่อ exact `KnowledgeBase` instance. `begin_analysis()` ผูก AnalysisOrigin กับ Snapshot, authority, original/canonical TextView และ Turn. `NounSearch` ใช้ Princeton noun graph ที่ตรวจ artifact และ cache ของ search instance. Effective Snapshot fingerprint เป็น provenance ของ policy และ graph ใน KnowledgeBase ส่วน noun graph ที่ traversal ใช้เป็น artifact แยก. [Snapshot compiler](../experiments/thai_pilot/knowledge.py#L490) · [Analysis binding](../experiments/thai_pilot/source_binding.py#L78) · [Noun graph loader](../experiments/thai_pilot/noun_graph.py#L278) |
| Graph producer | `infer_edges()` ใช้ lexical head, reviewed anchor, competing-domain policy, WordNet และ graph path. สร้าง `NounProof(surface, evidence, synset, anchor, path, head_span)` และส่ง exact Evidence เดียวกับ Lexeme. `head_span` เป็นพิกัด. `NounProof.licenses()` ตรวจพิกัด head, predicate/role และ scope. [NounProof](../experiments/thai_pilot/noun_inference.py#L39) · [Producer](../experiments/thai_pilot/noun_inference.py#L191) |
| Issuer และ Grammar | `_graph_readings()` เก็บ hypotheses ภายในงบแล้วใช้ `_issue_edges()` กับ TextView/Snapshot ที่ให้สิทธิ์. `Lexeme.inference` ถือ exact `NounProof`. Grammar ใช้ proof กับ argument แล้วส่งต่อผ่าน `Candidate.graph_inferences`. [Issue edges](../experiments/thai_pilot/lexicon.py#L37) · [Graph collection](../experiments/thai_pilot/__init__.py#L453) · [Grammar handoff](../experiments/thai_pilot/grammar.py#L347) |
| Registration | `issue_candidate()` ตรวจ exact issued Lexemes จาก path กับ current invocation. Model ตรวจ type และพิกัดของ `Candidate.graph_inferences`. `validate_candidate_evidence()` ตรวจ ownership ของ nominal phrases ส่วน coverage ตรวจ `proof.evidence` เทียบ TextView spans ด้วยค่า. จึงรับ path ที่ถูกต้องพร้อม graph claim หรือ nested Evidence ผิดเจ้าของได้. [Admission](../experiments/thai_pilot/source_binding.py#L116) · [Graph shape](../experiments/thai_pilot/model.py#L242) · [Preflight](../experiments/thai_pilot/assessment_binding.py#L274) · [Coverage](../experiments/thai_pilot/evidence_validation.py#L42) |
| Arbitration และ Planner | `_graph_readings()` ใช้ `reading.graph_inferences` เลือก synset/anchor สำหรับ grouping. Foreign proof จึงเปลี่ยนจำนวน meaningful alternatives หรือกลายเป็น representative ตามลำดับได้. Planner ใช้ผลของ Arbitration. Normal ambiguous Graph ใช้ `CLARIFY_GRAPH_SENSE`. เมื่อเหลือ group เดียวบน complete search การเข้าเส้นทางตอบรับทำให้ Realizer ถูกเรียก. [Grouping](../experiments/thai_pilot/__init__.py#L504) · [Planner](../experiments/thai_pilot/planner.py#L455) · [Graph clarification](../experiments/thai_pilot/planner.py#L564) |

**Before · Current data flow ที่ตรวจแล้ว**

```mermaid
flowchart LR
    I["Graph inference · ออก NounProof และ Evidence"] --> L["Issued Lexeme · ผูก TextView กับ Snapshot"]
    L --> G["Grammar · เสนอ lexical path กับ graph claims"]
    G --> X["Registration · ตรวจ exact Lexeme และ evidence coordinates"]
    X -->|graph claim ยังขาด exact provenance check| A["Arbitration · จัดกลุ่มจาก synset หรือ anchor"]
    A --> P["Planner · ใช้ verdict และ selected Candidate"]
    P --> R["Realizer · สร้างข้อความตามแผน"]
```

**After · Proposed data flow สำหรับตรวจรับ** ผูก exact graph proof กับ issuer, head/argument evidence, Analysis และ Snapshot ก่อนเข้าชุด validated readings. Arbitration ใช้เฉพาะ claim ที่ผ่าน. Counted merge เก็บการอ้างถึง original owners และ retained graph proofs ของแต่ละ path. Expected Result หลังซ่อมและ Mermaid อยู่ที่ [Proposed data flow](../docs/thai-pilot-graph-proof-ownership-contract.md#proposed-data-flow).

## Test-first RED และ Scope ของ Controls

`PYTHONHASHSEED=0 python3 -B -` ใช้ named `unittest` loader กับ `tests.test_thai_pilot_graph_proof_ownership`. รันด้วย audit hook กัน file writes, restricted paths, subprocess และ network. Donor และ receiving Analyses สร้างผ่าน `analyze()` หรือ opt-in `step()` จริงโดยใช้ bundled graph. Draft รอบแรกและรอบที่ตรึงคง 9 failure observations เดิม. ปรับข้อความ assertion ให้แสดงจำนวนและตรวจ same-value proof membership เพิ่มก่อนบันทึก hash ของ oracle. Expected outcomes คงเดิม. รอบที่ตรึง Exit 1 และ guard hits 0. [Test suite](../tests/test_thai_pilot_graph_proof_ownership.py)

| Method / contrasts | Oracle สำหรับตรวจรับ | ผลบน Runtime ปัจจุบัน |
| --- | --- | --- |
| `test_public_owned_proofs_preserve_both_graph_alternatives` | สอง native synsets ถือ exact Lexeme, evidence และ owner ที่ออกสิทธิ์. `AMBIGUOUS`, Realizer 0 | PASS |
| `test_counted_merge_preserves_real_proofs_from_original_readings` | Counted Native `ACKNOWLEDGE_QUANTITY` และ Graph proof อย่างน้อยสองตัว โดยแต่ละตัวอ้าง exact source path ที่ Registration รับจริง | PASS |
| `test_graph_cache_keeps_issuer_identity_cold_and_warm_across_snapshots` | Cold/warm Graph memo คืน exact tuple ภายใน search เดิม. A/B/B/A มี 4 search instances และไม่ใช้ issuer ข้าม source | PASS |
| `test_same_value_foreign_analysis_proof_is_rejected_in_both_offer_orders` | Bad-first และ good-first. ปฏิเสธ foreign `NounProof` ค่าเท่ากันก่อน grouping และคงทั้งสอง native alternatives | RED 2 subtests · รับครบ 3 proposals ทั้งสอง orders. Bad-first เลือก representative ที่ถือ donor แต่ verdict ยัง `AMBIGUOUS`; good-first เลือก owner ปัจจุบัน |
| `test_foreign_synset_cannot_change_a_complete_ambiguity_or_publish_alone` | มี licensed peers ครบให้คงความกำกวม. เมื่อเสนอเฉพาะ foreign proofs ต้องไม่มี admitted Graph Candidate, selected Frames หรือ Realizer calls | RED 2 subtests · foreign synset ผ่าน. Foreign-only รับ 2, เลือก index 0, มี Frame 1 และเรียก Realizer 2. Probe ได้ `SUPPORTED/COMPLETE / ACKNOWLEDGE_EVENT` |
| `test_exact_outer_graph_proof_cannot_launder_foreign_nested_evidence` | exact `Lexeme.inference` ที่ nested Evidence มาจาก donor ถูกปฏิเสธ และ peer ที่ถูกต้องยังอยู่. ฉีดที่ Lexeme constructor ก่อนส่งเข้า collector | RED ระดับ method · exact outer alias ผ่าน Registration ทั้งที่ `proof.evidence is not edge.evidence` |
| `test_different_snapshot_proof_is_rejected_in_a_b_and_b_a` | A/B และ B/A ใช้ Lexical-only supplement ใน RAM ให้ Snapshot Authority ต่างกันและ graph proof มีค่าเท่ากัน. ปฏิเสธ donor ในทั้งสองทิศ | RED 2 subtests · ผ่านทั้ง A→B และ B→A |
| `test_session_cannot_publish_with_a_proof_from_another_session` | Opt-in `step()` ของ session ใหม่งด assertion เมื่อ graph proofs ทั้งหมดเป็น donor. ถ้าส่ง fallback ให้ receipt ตาม delivery เดิม | RED ระดับ method · รับ 2, เลือก index 0, Realizer 2 calls. Probe ได้ `SUPPORTED / ACKNOWLEDGE_EVENT / PUBLISHED` จาก memory sink ส่วน memory object คงเดิม |
| `test_graph_cutoff_retains_exact_valid_reading_without_foreign_proof` | Controlled cutoff หลัง current owner ผ่าน `record_reading`. คง exact good reading/lexical evidence, `ABSTAIN/INCOMPLETE`, selected 0 และ Realizer 0 | RED ระดับ method · abstention และ exact good owner ผ่าน แต่ `validated_readings` มี 2 แทน 1 เพราะรับ foreign proof ด้วย |

Probe เพิ่มที่ใช้ watcher เดิมยืนยัน result strategy, representative identity และ `nominal_label` 2 calls ทั้ง standalone/session foreign-only. Exit 0 ของ probe หมายถึงสังเกตผลตามที่ทวน. Nested-Evidence probe เปลี่ยน immutable proof ที่จะถูกห่อใน Lexeme โดยคง Evidence ต้นทางของ Lexeme. การฉีดอยู่ที่ producer seam เพื่อทวน defense in depth. Foreign `NounProof` กรณีอื่นฉีดที่ Grammar handoff และใช้ registration จริง. Public text ปกติยังคง `AMBIGUOUS`; ยังไม่พบหลักฐานจากรอบนี้ว่าข้อความล้วนทำให้เกิด foreign proof.

**GREEN หลัง Runtime Repair · รอตรวจรับ.** Positive controls ผ่านบน checkout ปัจจุบัน. การตรวจรับ RED ต้องมาก่อน Runtime edit ตามคำสั่ง Owner.

## Regression Comparison

Guarded `PYTHONHASHSEED=0 python3 -B -` ก่อนและหลังเพิ่มเทสต์ ได้ผลตรงกันทั้ง summary, method IDs และ non-PASS records. ใช้ selection เดียวกับ Graph Budget Audit โดยแยก Non-Frozen ownership suite ออกจาก Broad เพื่อรักษา denominator เดิม. CPython 3.14.8, Unicode 16.0.0, macOS arm64. Guard hits 0. [Prior audit baseline](INDEPENDENT_GRAPH_SEARCH_BUDGET_AUDIT.md#6-regression-comparison)

| Suite | ก่อนและหลัง Test-first | Exit |
| --- | --- | ---: |
| Graph Budget focused | 3/3 PASS และ 4 PASS subtests | 0 |
| Preservation รวม Graph controls | 10/10 PASS | 0 |
| Authoritative Replay | 5/5 PASS | 0 |
| TASK-022G | 8/8 PASS | 0 |
| Cache/Session Provenance | 6/6 PASS | 0 |
| Publication/Session isolation | 20/20 PASS | 0 |
| R35 | 10/10 PASS | 0 |
| Frozen S1-A02 | 2 PASS, 1 Fixture Error เดิม | 1 |
| Frozen S1 | 36 PASS, 2 FAIL methods, 1 ERROR, 3 SKIP | 1 |
| Frozen S2 | 47 PASS, 33 FAIL methods, 11 ERROR | 1 |
| Normative Exact Wire | 97 PASS, 0 FAIL, 9 BLOCKED subtests | 0 |
| Broad | 383 PASS, 46 FAIL methods, 28 ERROR, 3 SKIP | 1 |

Frozen S1-A02 fixture error เดิมเกิดเมื่อ foreign lexical path ถูกปฏิเสธและ fixture ไม่มี reading ให้ unpack. แยกจาก Behavioral RED ของ new suite. Broad non-PASS 172 records, Frozen S1 11 records และ Frozen S2 101 records ตรง baseline. Normative 9 BLOCKED มาจาก codec 7 และ historical artifact 2. ไม่พบ unexpected failures ใน baseline comparison. [Failure mapping](POST_REPAIR_FAILURE_MAPPING.md) · [Frozen S1-A02](../tests/test_thai_pilot_r36_s1.py#L746)

## Remaining Foundation Gaps

| สถานะ | ขอบที่เหลือ |
| --- | --- |
| Behavioral RED | Graph claim และ nested Evidence ยังไม่ได้รับตรวจ exact issuer ก่อน grouping. ต้องพิสูจน์ foreign proof rejection โดยคง valid owners, graph ambiguity และหลักฐานที่ตรวจแล้วเมื่อหมดงบ. |
| PARTIALLY VERIFIED | Counted merge ให้ผลเดิมและใช้ proofs ที่ตามกลับไป original registrations ได้ใน test instrumentation. Runtime projected Candidate ยังมี representative path เดียว. ต้องให้ verifier ของผลรวมรักษา provenance ต่อ proof. |
| BLOCKED | Runtime Repair และ post-repair GREEN รอ Owner และ ChatGPT ตรวจรับ RED. Normative 9 subtests ยังมี dependency เดิม. |
| NOT TESTED | การย้าย proof ข้าม noun graph artifacts คนละชุด, concurrency, performance หลังซ่อม, Mermaid render, platform อื่น, Owner Full Suite, Remote CI และ Merge. |

## SHA-256 และ Change Integrity

ตรวจ path, SHA-256, `lstat` file mode และ symlink targets ก่อนและหลังงานในขอบโครงการที่อนุญาต. Inventory **395 → 398 paths**, คงเดิม 394, เปลี่ยน Development History ใน `DESIGN.md` หนึ่งไฟล์ และเพิ่ม Contract, Report และ Non-Frozen suite สามไฟล์. ไม่พบ files ที่หาย, mode changes หรือ symlinks. Frozen oracles, Experimental/Production Runtime, Knowledge Resources, README, CI และ dependency pins ตรงกับ inventory ก่อนเริ่ม. TASK-022 คง `[ ]`. ไม่มีการใช้ Git. [Development History](../DESIGN.md#h-163--featv01-contextual-conversation--task-022-graph-proof-ownership-test-first)

| รายการ | File mode | SHA-256 |
| --- | ---: | --- |
| `tests/test_thai_pilot_graph_proof_ownership.py` · oracle ที่ตรึง | `100644` | `1dd18c81da0573c39a10d7c2d4569707dcf5f904f81ab91049c6931caca18f44` |
| `experiments/thai_pilot/__init__.py` · ก่อนและหลังตรงกัน | `100644` | `70eac2e1e49485cd47ae97ebbb36423e922a53c2303d158cb3ab96518e4e539d` |
| `experiments/thai_pilot/noun_inference.py` · ก่อนและหลังตรงกัน | `100644` | `b795e5b9923fc70e4a1d4b01259b85914fa326e5911179c293f43234f60c9cd8` |

Documentation Closing Gate ผ่าน Exit 0. ตรวจ 8 เอกสาร, 102 local links/anchors, Mermaid 12 flows/155 edges แบบ static, Bash syntax 3 blocks และ README Python examples 3 รายการ. Current diagram ตรงกับ Runtime, แผนภาพหลังซ่อมมีป้าย Proposed. Mermaid render, fresh installation และ Production interactive PTY ยัง NOT TESTED.
