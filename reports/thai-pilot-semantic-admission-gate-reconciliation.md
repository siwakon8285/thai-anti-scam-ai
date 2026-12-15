# TASK-022 · Semantic Admission & Publication Gate Reconciliation

**CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION**

ข้อเสนอแยกผล S, R และ B พร้อม gate ของ assertion โดยแยก clause-local assessment จากข้อสรุปที่ต้องใช้ fragment role. Test-first ใหม่ยืนยันว่า cue ที่ถูกย้ายถูกกันได้ แต่ Projection ที่ตัด unknown หรือมี lexical tail นอก Act ยังถึง Realizer. การสลับ RAW origins ภายใน subject ของ assessment ยังผ่านเมื่อ aggregate mapping คงเดิม. Native Grammar ใช้ valency หรือ complement license ได้ทั้งสองทิศใน resource-only 2×2 แต่ proof ที่ถึง Planner ยังไม่มี snapshot binding. Frozen S2 ผ่าน 91/91 บน Runtime ปัจจุบัน. Frozen positive และ P0-F02 ยังตรึง B1 outcomes ตรงข้ามกัน. [Behavioral/Exact Wire Contract](../docs/thai-pilot-independent-proof-contract.md#semantic-admission-and-publication-gate) · [Mermaid Data Flow](../docs/thai-pilot-independent-proof-contract.md#proof-separation-contract) · [Test-first Matrix](../docs/thai-pilot-independent-proof-test-matrix.md#semantic-admission-and-publication-gate--test-first)

## Source Audit

| จุดใน Runtime | หลักฐานที่สร้างหรือใช้ และจุดขาด |
| --- | --- |
| TextView → Lattice | TextView เก็บ original RAW/NFC และ per-component source groups. Lattice รับ KnowledgeBase สร้าง Lexeme ด้วย Entry ของ snapshot และ span ของ TextView. Evidence ที่ edge ส่งต่อมี aggregate span และ mapping. Component provenance ยังไม่ได้รับรองซ้ำเมื่อ Candidate ถือ TextView ที่ปลอมภายใน. [TextView](../experiments/thai_pilot/orthography.py#L54) · [Lattice](../experiments/thai_pilot/lexicon.py#L72) |
| Grammar | Assessment Frame ใช้ lexical slots ของ subject/predicate/negation. Fragment slot มาจาก predicate, construction, valency หรือ complement และ argument slice. Grammar สร้าง Relation กับ cue ตอนประกอบ endpoints. UnresolvedReference เก็บ role/argument slices โดยไม่มี explicit R proof. [Assessment construction](../experiments/thai_pilot/grammar.py#L454) · [Argument licensing](../experiments/thai_pilot/grammar.py#L1022) · [Boundary construction](../experiments/thai_pilot/grammar.py#L1136) |
| Registration → B1 | Registration ผูก CandidateOwner และ ordered path. Shape gate ตรวจ record/index/bounds. B1 ตรวจ clause-local slots แล้วตรวจ Relation/independent focus. Failure ของ B1 คืน reason และ proof=None แม้ clause-local check ผ่าน. Origin เก็บ view/turn และไม่ผูก KnowledgeBase. [Intake](../experiments/thai_pilot/__init__.py#L65) · [Owner](../experiments/thai_pilot/source_binding.py#L13) · [Clause check](../experiments/thai_pilot/assessment_binding.py#L199) · [B1](../experiments/thai_pilot/assessment_binding.py#L382) |
| Arbitration → Source Selection | Semantic key รวม references. Shared PARTIAL อ่าน role และ phrase properties. Recovery อ่าน reference spans. Rank รวมความยาว unknown. Registry ยังตรวจ exact owner และ selected projection แต่ไม่มี prevalidated source partition หรือ authorized-role view. [Key](../experiments/thai_pilot/__init__.py#L41) · [Shared PARTIAL](../experiments/thai_pilot/__init__.py#L107) · [Recovery](../experiments/thai_pilot/__init__.py#L589) · [Rank/selection](../experiments/thai_pilot/__init__.py#L675) |
| Planner → Realizer → Publication | Planner ตรวจ selected owner และ B1 ซ้ำ. Source Coverage ถูกตรวจเชิง local/geometry และการเทียบ projection กับ Candidate. Assessment Realizer รับ Frame เมื่อ admission ผ่าน. Session Reply/ticket ใช้ข้อความกับ delivery identity. Coverage และ snapshot ที่ขาดใน proof ไม่ถูกตรวจเพิ่มเติมตอนส่งข้อความ. [Planner](../experiments/thai_pilot/planner.py#L382) · [Realizer](../experiments/thai_pilot/realization.py#L18) · [Session Reply](../experiments/thai_pilot/experimental_context.py#L50) · [Delivery](../thai_ai/conversation.py#L393) |

**Exact wire ที่รันยืนยัน:** B1 คืน AssessmentAdmission(reason, proof). Positive proof มี owner, frame, clause, relation_bindings, slots. ไม่มี R outcome, snapshot handle หรือ full-source B proof. Planner ใช้ verified record ตาม B1 แบบรวม. S/R/B wire ที่เสนอให้ S เป็นข้อสรุปที่มีขอบเขต และให้ R เป็น dependency เฉพาะ claim ที่ต้อง resolve ผ่าน fragment slot. เมื่อ R ตก ให้เก็บ clause-local S ที่ตรวจได้และปิดเฉพาะ dependent claim. เมื่อ B ตก ให้คง S ที่ผ่านและงด realization. [Field-level wire ที่ตรงกับ trace](thai-pilot-final-proof-adjudication.md#exact-wire-and-frozen-s2)

## Controlled Test-first RED/GREEN

`python3 -B -m unittest -q tests.thai_pilot_semantic_admission_audit` Exit 1. Guarded run นับ **7 methods, 3 PASS, 4 RED, errors/skips 0**, 12 passing และ 14 failing subtests พร้อมหนึ่ง method-level RED (SAP-S02). ใช้ `sys.setprofile` รันซ้ำเพื่อแยก native fixture setup, intake mutation และ selected-projection Realizer calls. Exit 1 ตรงกับ Test-first RED. [Executable delta](../tests/thai_pilot_semantic_admission_audit.py)

| ID | ผลจริง |
| --- | --- |
| SAP-S01 · S ตก / valid licensed slot และ cue เดิม | PASS. เปลี่ยนเฉพาะ sense ID ที่ Frame อ้าง. Clause Relation check ยังคงผ่าน. Planner ให้ INCONSISTENT_ASSESSMENT/ABSTAIN และ Realizer 0 จาก projection ที่ผิด. |
| SAP-S02 · local S ผ่าน / R ตก / B ตก | RED. เปลี่ยน role เป็น ORIGIN โดยคง READ path และถอน offered Relation. Local S ได้ exact clause/slot instances เดิม. Planner ได้ MISSING_RELATION/ABSTAIN และ Realizer 0 แต่ไม่คืน semantic_proof แยก. |
| SAP-B01 · Boundary ถูกย้าย | PASS ทั้งสอง order. Same-owner punctuation ด้านท้ายเป็นจุดจริงและ RAW/NFC span ถูกต้อง แต่ไม่อยู่ระหว่าง endpoints. Planner ให้ INVALID_RELATION_EVIDENCE, ABSTAIN, 0 Realizer. |
| SAP-C01 · Source coverage | RED เฉพาะ content/tail faults. Layout-only split ผ่านสองแขน. Shortened unknown, gap over OOV, deleted partition และ tail นอก Act ยัง ACK และ Realizer 1 ต่อแขน รวม 8 faults ทั้งสอง order. |
| SAP-U01 · Subject component origins | RED ทั้งสอง order. สลับ Raw origins ภายใน subject edge ของ S และคง same aggregate EXACT Evidence. Planner ยัง ACK และ Realizer 1 ต่อ arm. |
| SAP-K01 · Native resource 2×2 | PASS ทั้ง 8 arms. มี valency หรือ complement อย่างน้อยหนึ่งอย่างแล้วได้ licensed THEME และ native PARTIAL. ไม่มีทั้งสองอย่างเป็น UNSUPPORTED. |
| SAP-K02 · Cross-snapshot intake | RED 4 arms. Foreign equal-valued head และ target rebuild ที่ไม่มี complement ยัง ACK และ Realizer 1 ต่อ arm ทั้งสอง order. |

ทวน FPA controlled probes บน Runtime เดิมด้วย `python3 -B -` Exit 0 สำหรับการเก็บผล. Relabel THEME → ORIGIN คง exact S data/cue และยังได้ ACK ทั้งคู่. IPS-A01 ยืนยัน label ที่ไม่มี license เปลี่ยน Arbitration เป็น AMBIGUOUS ทั้งสอง order เมื่อแข่งกับ valid reading. ถอด Reference อย่างเดียว local S ยังผ่าน แต่ combined intake เป็น UNSUPPORTED. Case ที่ S ผ่าน, R ไม่จำเป็น และ B ผ่านทาง native opaque fragment ยัง NOT_VERIFIED. Multi-frame «เขาไม่ดี. ฉันไม่ดี» เก็บ typed proof สองรายแล้ว ABSTAIN และ Realizer 0. กรณีสอง Frames ที่หนึ่งเป็น legacy «เขาไม่ดี. ผมเป็นครู» เก็บ proof ของ typed Frame ที่มีและ ABSTAIN.

**ประวัติ harness:** รันแรกและรอบตรวจ resource serializer ได้ Exit 1 และ setup errors 2. ตัวแรกใช้ production supplement API ซึ่งปฏิเสธ unreviewed grounding ตามสัญญา. ปรับให้ใช้ validated in-RAM compile path ของ tests และแก้ตำแหน่ง explicit Complement field ใน synthetic fixture. คง behavioral oracles เดิม. Final projection tests ใช้เส้นทาง _result → Source Selection → Planner จริงสำหรับ forced projections. ไม่มีการแก้ Runtime หรือ expected results เดิม.

## Source Coverage and RAW/NFC Audit

Full TextView path และ coverage partition เป็นคนละหลักฐาน. Layout-only split ใน native READ fragment «ผมอ่าน ปุ้มมา» คง content และ exact assessment. การตัดช่วง unknown หรือวาง tail นอก Acts ยังสร้าง approved projection เมื่อ path ดูครบ. Planner เทียบ unknown ของ projection กับ unknown ที่ Candidate ประกาศ จึงยังยอมรับได้เมื่อข้อมูลที่ผิดตรงกันทั้งสองฝั่ง. OOV ไม่มี lexical match และยังต้องคงอยู่ใน partition. [Coverage contract](../docs/thai-pilot-independent-proof-contract.md#source-coverage-contract)

SAP-B01 ตรวจ moved cue ที่เป็น owned PUNCTUATION จริงจึงแยก **contextual boundary position** จากการ reject foreign Evidence. SAP-U01 แยกความผิดของ component ใน **assessment slot** ออกจาก bound/RAW hull ที่ยัง EXACT. IPS-U03/FPA ตรวจช่องว่างเหมือนกันใน fragment; IPS-U02/PSR-N03 ทวน canonical reorder (รวม Thai marks), legitimate COVERING และ shared RAW group ที่ whole group map ได้แต่ subrange UNAVAILABLE. Guard ที่ตรวจเฉพาะ envelope หรือ reject non-1:1 mapping จะไม่พอ. [Moved boundary/forced coverage](../tests/thai_pilot_semantic_admission_audit.py#L109) · [Canonical/shared controls](../tests/test_thai_pilot_independent_proof.py#L254)

## Knowledge Snapshot Provenance Audit

ใช้ Resource compile path ใน RAM, lexical surface «ตึม», sense ID sap.verb.sense และ predicate concept SAP_ACTIVITY คงที่. Snapshot rows สลับ arguments เป็น ACTOR หรือ ACTOR+THEME_REQUIRED และสลับ explicit complement row SAP_ACTIVITY/หนังสือ/SAP_ACTIVITY. Native _unresolved_argument ใช้ complement หรือ THEME_REQUIRED ยืนยันชนิด unresolved slot. การมี complement row ไม่ยืนยันว่า OOV คือ «หนังสือ». [Resource index](../experiments/thai_pilot/knowledge.py#L424) · [Fragment gate](../experiments/thai_pilot/grammar.py#L1022)

| Valency / Complement | Snapshot digest prefix | Native ผลทั้งสอง order |
| --- | --- | --- |
| ไม่มี / ไม่มี | 9bef4034e68d | UNSUPPORTED, 0 Realizer |
| ไม่มี / มี | 83948554167e | PARTIAL/ACK, 1 Realizer ต่อ order |
| มี / ไม่มี | 84b0c592b8a1 | PARTIAL/ACK, 1 Realizer ต่อ order |
| มี / มี | 8b856e166c46 | PARTIAL/ACK, 1 Realizer ต่อ order |

Trace ผ่าน `python3 -B -` Exit 0. ใน 8 arms Lattice, parse และ _unresolved_argument ได้ snapshot object ที่ caller ส่งจริงทุกครั้ง. 6 positive arms เลือก fragment head Entry instance ของ snapshot ตรงกัน. B1 คืน 12 proofs รวม preflight และ Planner แต่ AnalysisOrigin ทั้ง 12 ไม่มี snapshot binding. SAP-K02 ยืนยันว่า complement-only กับ neither ให้ head Entry ค่าเท่ากันแต่คนละ object. Foreign head ใน allowed invocation และ target-owned replay ใน denied invocation ยังเผยแพร่ได้ทั้งสอง order. จึงหยุดรับรอง lineage ที่ lexical/grammar input และ selected edge. Publication-grade verification ของ sense, valency และ complement ยัง NOT_VERIFIED. [SAP-K01/K02](../tests/thai_pilot_semantic_admission_audit.py#L177) · [AnalysisOrigin](../experiments/thai_pilot/source_binding.py#L13)

## Frozen S2 Compatibility and Owner Decision

รัน Frozen S2 ครบเก้า modules, 91 methods และ 402 subtests, Exit 0. Trace ต่อ method ตรงกับรอบ adjudication เดิมทุกแถวที่เป็น bare-positive/peer-negative และ exact payload. 14 positive methods มี ACCEPTED proof 77 calls (intake 26, Planner 47, direct 4), exact Frame ถึง Realizer 36 calls ใน 12 methods และไม่มี receipt ในกลุ่มนี้. Negative-only peer method แยกต่างหาก. ทั้ง 14 ใช้ assessment/Relation proof และไม่มี trusted R หรือ snapshot proof. Coordinate, Candidate ownership และ publication requirements ของ Frozen คงเดิม. [Matrix 91 methods](thai-pilot-independent-proof-frozen-mapping.md#oracle-separation--current-source-replay) · [14 exact case rows](thai-pilot-final-proof-adjudication.md#หลักฐานร่วมที่ตรวจได้ใน-14-methods)

**Owner ต้องตัดสิน outcome ของ B1/Planner ที่ตรึงไว้.** Frozen positive ต้องคืน proof และสร้าง reply สำหรับ typed proposal เดียวกับที่ P0-F02 ตรึง no-proof และไม่เรียก Realizer. การแยก S/R/B ช่วยกำหนดว่า Role denial ต้องไม่ลบ local semantics แต่ไม่ได้แก้ oracle conflict เดิมด้วยการเปลี่ยนชื่อผล. เสนอให้รับ S/R/B เป็นสัญญาเป้าหมายและแยกงาน reconciliation ของ trusted ingress/provenance กับ Frozen/P0 oracle ให้ Owner อนุมัติ. เก็บผลเดิม, legacy preview/strategy และ semantics ที่ทดสอบได้ไว้ใน scope ที่ Owner ตัดสิน. **สถานะ CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION.**

## Native Public Pipeline

Rerun public `analyze()` ด้วย instrumentation ตาม FPA; Exit 0 สำหรับการเก็บข้อมูล. «เขาไม่ดี. ซซซ» และ «ซซซ. เขาไม่ดี» รวมแขน LF/CRLF blank line ใช้ Lattice และ Grammar จริง. Grammar ไม่สร้าง Candidate ในแขนเหล่านี้และ Planner ให้ UNSUPPORTED/COMPLETE, Realizer 0. Licensed READ สองลำดับยัง PARTIAL/ACK, registered Candidate หนึ่งราย และ B1 positive 2 calls ต่อแขน. Native role-free positive ยัง **NOT_VERIFIED**. Synthetic/forced-projection evidence ใช้ทวน gates เท่านั้น. Session probe พบ full sink ของ fallback ให้ PUBLISHED แม้ Realizer 0. Licensed positive ที่ short write จบ PUBLICATION_UNCONFIRMED. [Native probes เดิมและ entry path](thai-pilot-final-proof-adjudication.md#native-role-free-public-pipeline--not_verified)

## Regression and Risks

CPython 3.14.8, Unicode 16.0.0, Darwin arm64. `python3 -B -` ใช้ guarded unittest แบบเดิม ปิด network, subprocess, writes และ private paths. Guard hits 0. Selection กว้างและ exclusions เท่าเดิม. [Selection และ baseline](thai-pilot-proof-contract-reconciliation.md#redgreen-และ-regression)

| ชุด | Methods PASS / RED / SKIP | Subtests PASS / RED | Exit |
| --- | ---: | ---: | ---: |
| Frozen S2 รวม Cache / Nested Grammar / Shared PARTIAL / multi-frame | 91 / 0 / 0 | 402 / 0 | 0 |
| Frozen S1 / Phase 1 | 38 / 1 / 3 | 209 / 0 | 1 |
| R35 | 10 / 0 / 0 | 45 / 0 | 0 |
| Session isolation / Publication ที่เลือก | 66 / 0 / 0 | 483 / 0 | 0 |
| Terminal session live | 4 / 0 / 0 | — | 0 |
| Broad | 416 / 8 / 3 | 1813 / 26 | 1 |
| P0 Contract | 7 / 12 / 0 | 42 / 78 | 1 |
| P0 Repair | 3 / 8 / 0 | 37 / 41 | 1 |
| P0 Closure | 3 / 3 / 0 | 20 / 18 | 1 |
| P0 Non-Frozen | 4 / 7 / 0 | 68 / 91 | 1 |
| IPS ที่เลือก | 7 / 7 / 0 | 22 / 13 | 1 |
| PSR Native | 6 / 0 / 0 | 38 / 0 | 0 |
| SAP ใหม่ | 3 / 4 / 0 | 12 / 14 | 1 |

**BASELINE_RED** · S1-A02 และ FGI 7 methods / 26 failed subtests ตรงเดิม. **SKIP** · typed decoder 3 ตรงเดิม. **Unexpected failures 0** ใน Regression ชุดเดิม, errors 0 ใน guarded final run. P0-F02 คง 6 failing subtests และ P0/IPS ที่รันตรง prior results. SAP RED แยกจาก Regression. GREEN หลังแก้ Runtime ยัง NOT_TESTED.

| ความเสี่ยง | ผลตัดสิน |
| --- | --- |
| Role ทำให้ claim/arbitration เปลี่ยนโดยไม่มี authority | NOT_VERIFIED. IPS-A01 และ foreign/denied replay ยังผ่านบางชั้น. คง licensed ambiguity และ exact owner guards เป็น regression. |
| S ขาดเมื่อ Relation หรือ Role evidence เสีย | NOT_VERIFIED. SAP-S02 ยังไม่เก็บ S proof แยก. R-dependent claim design ยัง NOT_TESTED. |
| Evidence สูญหายก่อน publish | NOT_VERIFIED. SAP-C01 และ U01 ถึง Realizer. Cue relocation, genuine canonical/shared cases และ layout controls ผ่านในขอบเดิม. |
| Snapshot authority | PARTIALLY_VERIFIED ที่ Lattice/Grammar. Planner B1 binding และcross-snapshot denial ยัง NOT_VERIFIED. |
| Native role-free, reply proof gate และ cache/legacy behavior | Role-free และ proof-bearing output wire ยังรอ. รักษา exact Frozen reasoning, receipt/memory isolation, per-frame abstention และ legacy scope controls. |

## NOT TESTED

Runtime ใหม่, native role-free positive, R-dependent assessment claim ที่ bind exact R proof, proof-bearing Reply/ticket, shared RAW groups ที่พาด role/scope, human/held-out, performance, clean clone, Linux/Windows/mobile, CI/Merge และ Owner Full Suite ที่รวม Git-dependent Development Runner. ใช้ scoped regression ตามกติกา Owner. [Full Suite discovery](../scripts/run_tests.py) · [Development Runner](../scripts/development_runner.py)

## Change Integrity and Documentation Gate

- **Source integrity** · ตรวจ path, mode และ SHA-256 ของ inventory เดิม 347 entries. ตรง 342 entries รวม Runtime, Knowledge Resources, Frozen tests/Expected Results, existing executable tests และ CI. เปลี่ยน DESIGN, README, Behavioral Contract, Test Matrix และ Frozen matrix notes. เพิ่มรายงานนี้และ non-Frozen SAP audit module. ไม่มี entry หาย. Test module ใช้ explicit invocation โดยไม่ได้เปลี่ยน Full Suite discovery. TASK-022 ยัง unchecked.
- **Documentation/Architecture** · Static checks ผ่าน 9 Markdown files, 828 local links/anchors, 6 Mermaid flowcharts/100 edges, Frozen overlay 91 methods, 14 focus rows และ 7 SAP IDs. Mermaid ในสัญญาระบุ Proposed และเพิ่ม dependency เฉพาะ licensed R. Current README/DESIGN architecture ตรวจเทียบกับ Runtime ที่รันจริง. Rendered Mermaid ยัง NOT_TESTED.
- **README usage** · Bash blocks ผ่าน syntax 3 รายการ. Python examples 3 และ boundary examples 4 ผ่าน. `python3.14 --version` คืน 3.14.8. `PIP_DISABLE_PIP_VERSION_CHECK=1 .venv/bin/python -B -m pip check` คืน `No broken requirements found`. `tests.terminal_session_live` ผ่าน 4/4 ใน venv เดิม. Exit 0 ทุกคำสั่งในส่วนนี้.
