# TASK-022E · Central Foundation Runtime Repair

**สถานะ `FOUNDATION_RUNTIME_REPAIR_NEEDS_REVISION`.** Experimental Pilot ใช้ Snapshot Authority, Candidate lineage, S/R/B/C และ publication gate แล้ว. ชุด Normative เดิมเปลี่ยน 39 RED เป็น PASS ครบ. Historical replay บน checkout หลังแก้ยังมีข้อขัดแย้งนอก 14 methods ที่ Owner adjudicate ไว้ จึงยังไม่เสนอรับ Runtime Repair. Frozen S1/S2 และ Expected Results เดิมคงทุกไบต์. [Baseline audit TASK-022D](NORMATIVE_RED_ROOT_CAUSE_CONSOLIDATION.md) · [Normative contract](../docs/thai-pilot-normative-exact-wire-test-contract.md)

## 1. Baseline และ Milestone Verification

อ่าน AGENTS, README, DESIGN ถึง H-154, TASK-022D, Exact Wire Contract, Matrix และ implementation ที่เกี่ยวข้อง. `PROJECT_CONTEXT.md` ไม่พบที่ root. ตรวจ 364 paths ก่อนแก้ พบรายงาน 022D ต่างจาก manifest ก่อนบันทึกคำสั่ง replay รายละเอียดหลังสุดของรอบก่อนหนึ่งไฟล์. Runtime, Resources และ oracles ตรงกัน. รัน baseline ด้วย CPython 3.14.8, Unicode 16.0.0 บน Darwin arm64 แบบ `-B`. ผล 18 methods / 106 subtests, PASS 58, RED 39, BLOCKED 9, Fixture Error 0, Test Error 0, General SKIP 0, Exit 1. [Audit baseline](NORMATIVE_RED_ROOT_CAUSE_CONSOLIDATION.md#2-baseline-และวิธีตรวจ)

| Milestone | สิ่งที่รันระหว่างแก้ | ผลและการตัดสินใจ |
| --- | --- | --- |
| 1 · Snapshot/ownership/cache | B-05, B-06, B-14, B-15, B-16 | 5 methods / 23 PASS, Exit 0. ป้องกัน Entry/Lexeme ที่ถูกสร้างใหม่, foreign path และ stale positive/empty พร้อมรักษา warm hit. Typed snapshot witnesses รอ wire ในช่วงแรก. |
| 2–3 · Role, Coverage และ component origins | ชุด Normative เต็มก่อนเพิ่ม publication decision, Frozen replay, R35 | Normative 95 PASS / 2 RED ที่ B-17 / 9 BLOCKED. Role/S/B/C, gap, tail, canonical reorder และ preserved source passed. R35 พบตัวเลขใน OPAQUE edge ที่ Grammar ใช้เป็น cardinal ถูกตัดโดย C. ซ่อมโดยตรวจ exact numeral/classifier evidence และปริมาณที่ใช้จริง. |
| 4 · Admission และ Arbitration | B-03/B-06/B-07/B-11/B-12/B-18 และ subset ของ Frozen | Valid peer ชนะ AB/BA, Role นอกสิทธิ์ไม่สร้าง ambiguity, Unknown สั้นไม่มีแต้ม, licensed ambiguity คงอยู่ และ multi-frame เก็บ S ราย Frame. Frozen fixtures ที่ไม่มี issuer เริ่มถูกปฏิเสธ. ระงับการเปลี่ยน compatibility oracle และแยกผลไว้ใน §7. |
| 5 · Planner และ exact delivery | B-17, Normative เต็ม, P0-F02, SAP-K02, Q2 | B-17 ทั้ง 6 contrasts PASS. Normative 97 PASS / 0 RED / 9 BLOCKED. F02, SAP-K02 และ Q2 ผ่าน. PublicationDecision แยก grant กับ denial. Regressions ของ spelling และจำนวนใน broad run ได้แก้ด้วย coverage ของ trusted derived evidence. |

Test-first controls ที่เพิ่มเป็น non-Frozen. การตรวจ detached origin ใช้ exact issued origin เป็น positive และใช้ origin ใหม่ที่คัดลอกค่าเดิมเป็น negative ตาม NF-A06. Frozen suite และชุด TASK-022C ไม่ถูกแก้. [Additional tests](../tests/test_thai_pilot_foundation_runtime_transfer.py) · [Snapshotless origin oracle](../tests/test_thai_pilot_r36_s2_p0_nonfrozen_fixtures.py#L311)

## 2. Architecture และ Data Flow

ก่อนแก้ `AnalysisOrigin` ยึด TextView กับ Turn. B1 ตรวจ exact records ในทะเบียนที่รับ path มา และคืน combined reason/proof. Grammar cache ใช้ identity ของ ordered lexical edges พร้อม scope/cue บางส่วน. Publication ใช้ combined proof ส่ง Frame ให้ Realizer. หลังแก้ gate ยึด issuer ของ lexical path, effective permissions, per-component source และ claim dependencies ก่อนออก grant. [เส้นทางก่อนแก้](NORMATIVE_RED_ROOT_CAUSE_CONSOLIDATION.md#4-แยกต้นเหตุร่วมและกลไกที่เกิดได้โดยอิสระ)

```mermaid
flowchart LR
    KG["Knowledge compiler · รวม Graph และ semantic permission"] --> A["Snapshot Authority · Resource Digest, Graph Fingerprint, instance"]
    V["TextView · RAW/NFC components"] --> O["AnalysisOrigin · ผูก exact Snapshot, view และ Turn"]
    A --> O
    O --> L["Lexical lattice · ออก exact lexical edges"]
    L --> G["Grammar · ประกอบ clauses และ licensed roles"]
    O --> H["Clause cache · คุม Snapshot และ Analysis scope"]
    G --> H
    H --> G
    G --> I["Admission · ตรวจ lineage และ C ทั้ง TextView"]
    I --> W["B1 wire · ตรวจ S, R และ B แยกราย claim"]
    W --> X["Arbitration · จัดกลุ่มเฉพาะ Candidate ที่ผ่าน"]
    W --> P["Planner · คง S และ verdict ของ claim"]
    X --> P
    P -->|PublicationGrant และ exact Frame| R["Assessment Realizer · เรียบเรียง"]
    P -->|Prerequisite ตก| AB["ABSTAIN · เก็บ valid proofs"]
```

1. **Snapshot Authority และ Cache.** Compiler ออก immutable authority handle หลัง finalize และออกใหม่เมื่อ overlay เปลี่ยน effective graph. Canonical manifest รวม lexical entries และ precedence, relation/class paths, effective complements/places กับ graph. Resource Digest ใช้ระบุ bundle. Snapshot identity เป็น handle แยก. Exact lexical edges ที่ lattice ออกผูก source object และ snapshot. Analysis ตรึง Turn และยืนยัน edge membership ก่อน bind CandidateOwner. Detached validation ใช้เฉพาะ fresh TextView ที่ compiler lattice แสดง issuer ได้ชุดเดียว. Native source ที่มี Analysis อยู่แล้วต้องใช้ origin ที่ออกจริง. Cache key เพิ่ม snapshot, Analysis, context และ policy โดยรักษา ordered lexical IDs. [Compiler](../experiments/thai_pilot/knowledge.py) · [Lattice](../experiments/thai_pilot/lexicon.py) · [Source binding](../experiments/thai_pilot/source_binding.py) · [Grammar cache](../experiments/thai_pilot/grammar.py)
2. **Authority ของ Role.** B1 ใช้ slot resolver เดียวกับ Grammar เพื่อทวน predicate, construction และ exact operand evidence แยกจากป้าย Role. Witness trace กลับถึง valency หรือ effective complement และ resource rows ที่ใช้. ตรวจ nested nominal lexemes กับ path ของเจ้าของ. B ของ independent claim อาศัย cue, Relation, endpoint Acts และ construction ที่ตรวจได้ แม้เอา Role annotation ออก. Relabelled Candidate ไม่ผ่าน combined admission แต่ report ยังเก็บ local S ได้. [Grammar slots](../experiments/thai_pilot/grammar.py) · [Role verifier](../experiments/thai_pilot/evidence_validation.py)
3. **Whole-source C และ RAW/NFC.** ตรวจ generated TextView กับ canonical component origins จาก RAW, รวม shared group และ natural UNAVAILABLE. Ledger ครอบ Grounded lexical, UNKNOWN, cue, boundary, whitespace และ punctuation. ตรวจ Unknown กับ operand จริงทั้งซ้ายและขวา. ช่องที่ spelling recovery ลบได้บันทึกด้วย edit witness จาก producer ของ invocation นั้น. Legacy cardinal ที่ Grammar ใช้จริงมี numeral/classifier proof. Typed claim ต้องจัดการ lexical content นอก Acts ผ่าน evidence หรือ source classification. [Coverage verifier](../experiments/thai_pilot/evidence_validation.py) · [Normalization](../experiments/thai_pilot/orthography.py)
4. **Admission และ Arbitration.** Structural shape, issued path, local S, Role R, B และ C ตรวจคนละขั้น. Coverage/Role/ownership ผิดถูกกันก่อน grouping/rank. B1 เก็บ reports แยก per-Frame ทั้งใน selected plan และ preflight ที่ถูกปฏิเสธ. Frozen wire `AssessmentAdmission.proof` แสดง combined admission. Typed local S อยู่ใน Report และ `semantic_proof` โดยไม่มีสิทธิ์เผยแพร่เอง. [Registration](../experiments/thai_pilot/__init__.py) · [B1](../experiments/thai_pilot/assessment_binding.py)
5. **Exact Wire และ Publication Gate.** Typed report ใช้ ACCEPTED, REJECTED, MISSING, NOT_EVALUATED และ NOT_APPLICABLE แยก scope. Planner ตรวจ current selection เทียบกับ exact issuer, owner, Frame, B/C และ dependency ของ R. ออก live grant เมื่อครบแล้วส่ง exact Frame เข้า assessment Realizer. B/C/provenance ที่ตกหรือ composed assessment ที่ยังไม่ปลอดภัยได้ ABSTAIN / 0 calls. Preview S1 มีทาง format แยกจาก grant. Existing JSON ตัด live proof, registry และ grant ออก. [Typed results](../experiments/thai_pilot/admission.py) · [Planner](../experiments/thai_pilot/planner.py) · [Legacy JSON](../experiments/thai_pilot/interactive.py)

## 3. RED → GREEN และ Root Cause Mapping

รัน `python3 -B -m unittest tests.test_thai_pilot_normative_exact_wire` ผ่าน guarded loader เทียบราย subtest. Final Exit 0 จาก 97 Behavioral PASS และ 9 BLOCKED_DEPENDENCY. Fixture Error, Test Error และ SKIP ทั่วไปเป็น 0. ไม่มี Frozen module imports ใน normative run. เลข 01–39 ด้านล่างตรงกับ subtest identifiers และ trace แต่ละรายการจาก Audit 022D. [Exact identifiers และ original outcomes](NORMATIVE_RED_ROOT_CAUSE_CONSOLIDATION.md#3-red-to-root-cause-mapping)

| Root Cause | RED เดิมตาม Audit | Milestone และผลสังเกตหลังแก้ |
| --- | --- | --- |
| Proof wire | 01–05, 14, 18, 25 | M2–M5 · B-03/07/12 PASS. แยก missing binding, wrong S, B missing, R rejected และ C rejected. Valid S คง exact owner/frame. |
| Role Authority | 06–07, 23–24, 26–27, 34–39 | M2/M4 · B-03/11/13/18 PASS. Relabel/borrowed argument/revoked license/bare F02 ถูกกันใน scope ที่ตรวจ. |
| Snapshot Authority | 08–09 | M1/M5 · B-04 PASS. Same digest ต่าง overlay แยก fingerprint; recompile graph เดิม fingerprint เท่าและ instance ต่าง. |
| Issuance | 10–13 | M1/M4 · B-05/06 PASS. Exact five slots ใช้ compiler-issued Entries. Foreign owner/edges ตกและ exact Frame ของ valid peer คงทั้งสอง order. |
| Full-source Coverage | 15–17, 19–20 | M3/M4 · B-07 PASS. ลบ/ตัด Unknown, gap และ tail ไม่ชนะ rank และไม่ถึง Realizer. |
| RAW/NFC | 21–22 | M3 · B-08/09 PASS. Component-origin transposition ถูกกัน และ Unicode canonical reorder/natural UNAVAILABLE controls ผ่าน. |
| Cache | 28–31 | M1 · B-15 PASS. Same-/different-digest ไม่คืน stale positive/empty. B-14 native warm hits คงเดิม. |
| Publication | 32–33 | M5 · B-17 PASS. Accepted grant อ้าง exact Frame และ owner. Rejected decision ไม่มี grant และ 0 calls. |

## 4. Generalization และ Public Pipeline Evidence

- ชุดใหม่ใช้ Public Analyzer กับ snapshots ที่ compile ใน RAM. เพิ่ม QUALITY sense สำหรับ «สุขุม» และ LINK «ตลอดจน» ใน construction COORDINATION เดิม. กลับค่า GROUND/LEXICAL_ONLY แยกกัน 2×2 โดยตรึง Runtime. Grounded QUALITY ให้ direct negative assessment พร้อม exact Entry. ทั้งสอง license จึงได้สอง Frames ผ่าน LINK และ Planner คง ABSTAIN/0 สำหรับ multi-frame. Positive PARTIAL ก่อนและหลัง unresolved fragment ยังตอบเฉพาะ focus ที่พิสูจน์ได้. [Development contrasts](../tests/test_thai_pilot_foundation_runtime_transfer.py)
- B-13 และ P0 resource contrasts ใช้ predicate รูปคำใหม่ภายใต้ existing fragment constructions. Valency และ complement เปลี่ยนสิทธิ์ independent of equal Entry values. B-04/B-15 ตรวจ same-digest overlay และ snapshot identity ต่างกัน. B-10/11/12/13 เก็บ spacing, Unknown, order, Shared PARTIAL และ legitimate ambiguity. [Normative suite](../tests/test_thai_pilot_normative_exact_wire.py)
- Legacy spelling, classifier/Arabic digit และ Thai digit regression ที่ตรวจพบระหว่างปรับ C ได้ rerun หลังผูก producer witnesses. Legacy runtime routes ยังใช้ภาษาที่ Grammar รองรับเดิม. การเพิ่ม construction ชนิดใหม่และ native opaque paragraph publication ยังไม่มีผลผ่านให้รับรอง. Guarded contrast ที่ถอน Role จาก **construction ที่มี authority เดิม** ทดสอบชั้น selected proof ได้ในขอบฉีดหลักฐาน. [Independent proof controls](../tests/test_thai_pilot_independent_proof.py)

## 5. Diagnostic Codec และ Historical Reference

Diagnostic v1 codec เป็น diagnostic adapter หลัง gate. Live in-memory publication ใช้ typed Report/Grant และตรวจ registry โดยตรง. คง 7 arms ของ B-02 เป็น BLOCKED_DEPENDENCY เพราะ decoder v1 ยังไม่มี. Legacy JSON round-trip และ registry-free replay denial ผ่านในขอบเดิม. B-01/B-18 อีก 2 arms รอ reference artifact ที่ Owner ออก. สถานะ `HISTORICAL_BASELINE_NOT_REPRODUCIBLE`. Replay บน checkout ที่ซ่อมเป็น `CURRENT_CHECKOUT_REPLAY`. [เก้า dependencies เดิม](NORMATIVE_RED_ROOT_CAUSE_CONSOLIDATION.md#5-blocked_dependency-ทั้ง-9) · [Historical identity](HISTORICAL_BASELINE_ISOLATION_AND_EXACT_WIRE_CLOSURE.md#3-historical-baseline-identity)


## 6. Regression Results

รันชุดเป้าหมายด้วย inline guarded `python3 -B -` และ named `unittest` loader. Guard กัน writes, network, subprocess และพาธต้องห้าม. ตัวเลข method ผ่านนับจาก `addSuccess` และแยก subtests จาก failure/error records ที่ unittest บันทึก. บางแถวมีเทสต์ชุดเดียวกัน จึงไม่รวม denominator. Broad replay ครอบ executable Pilot suite, SAP และ Publication/Session classes ในขอบ read-only. ยกเว้น CLI subprocess cases ของ R10/R12, Normative suite ซึ่งรันแยก และ Full Suite ที่มี Git.

| Suite | Methods ผ่าน / รัน | Subtests ผ่าน / FAIL / ERROR | Failure / Error / Skip records | Exit |
| --- | ---: | ---: | ---: | ---: |
| Normative Exact Wire | 18 methods / 106 subtests | 97 / 0 / 0 · BLOCKED 9 | 0 / 0 / 0 general | 0 |
| P0 Authority/Coverage รวม F02 | 27 / 47 | 355 / 10 / 30 | 10 / 30 / 0 | 1 |
| P0-F02 แยก | 1 / 1 | 6 / 0 / 0 | 0 / 0 / 0 | 0 |
| SAP-K02 แยก | 1 / 1 | 4 / 0 / 0 | 0 / 0 / 0 | 0 |
| Foundation Integrity + SAP + Independent Proof | 27 / 34 | 110 / 19 / 0 | 20 / 0 / 0 | 1 |
| Q2 Provenance | 3 / 3 | 10 / 0 / 0 | 0 / 0 / 0 | 0 |
| Grammar Composition | 17 / 27 | 99 / 16 / 0 | 17 / 0 / 0 | 1 |
| Cache Provenance | 6 / 9 | 41 / 7 / 0 | 7 / 0 / 0 | 1 |
| Shared PARTIAL | 3 / 7 | 5 / 4 / 0 | 5 / 1 / 0 | 1 |
| Multi-frame | 2 / 11 | 14 / 15 / 18 | 16 / 19 / 0 | 1 |
| R35 | 10 / 10 | 45 / 0 / 0 | 0 / 0 / 0 | 0 |
| CAUSE/REASON_FRAGMENT | 0 / 2 | 12 / 3 / 0 | 4 / 0 / 0 | 1 |
| Question และ NEG | 2 / 2 | 3 / 0 / 0 | 0 / 0 / 0 | 0 |
| Publication และ Session Isolation | 20 / 20 | 81 / 0 / 0 | 0 / 0 / 0 | 0 |
| Resource-only SAP-K01 และ GC-I03 | 2 / 2 | 20 / 0 / 0 | 0 / 0 / 0 | 0 |
| Transfer และ trusted-ingress controls ใหม่ | 3 / 3 | 24 / 0 / 0 | 0 / 0 / 0 | 0 |
| Milestones 1–3 เดิม | 9 / 13 | 97 / 8 / 0 | 8 / 0 / 0 | 1 |
| Frozen S1 | 36 / 42 | 202 / 7 / 0 | 7 / 1 / 3 | 1 |
| Frozen S2 · CURRENT_CHECKOUT_REPLAY | 43 / 91 | 287 / 66 / 30 | 75 / 34 / 0 | 1 |
| Broad Pilot + Session | 379 / 460 | 1,763 / 102 / 60 | 112 / 65 / 3 | 1 |

Broad มี 78 methods ที่มี failure/error และ 3 skipped methods. Broad denominator ต่างจากหลักฐาน 430/441 รอบก่อน จึงไม่ใช้ตัวเลขรวมเปรียบเทียบอัตราผ่าน. Error records ในชุดเก่าส่วนหนึ่งเกิดเมื่อ assertion/index ใน expected success path ไม่มี proof หรือ Candidate หลัง fail-closed. ยังคงนับเป็น Error ของชุดนั้น. ไม่พบ Error ใน Normative suite หรือ controls ที่เพิ่ม. Native R35 และ R8–R32 scoped regression ที่อยู่ใน final broad ไม่มีชื่อ method ค้าง failure หลังแก้ coverage ของ derived evidence. Prior Public controls ของ Grammar/CAUSE ยังแสดง pass รายแขนใน mixed methods; ช่อง failure ของ suite ยังต้อง adjudicate. [Frozen oracle mapping](thai-pilot-022a-frozen-s2-compatibility-mapping.md)

## 7. Frozen/Historical/Normative Mapping

**Verified previous incompatibility.** Frozen S2 48 methods มี failure/error. จับคู่กับ exact 14 Frozen methods ที่ TASK-022A ยืนยันไว้ได้ครบ 14. สัญญาเดิมให้ combined proof บน bare fixture `เขาไม่ดี.ซซซ` และบางแขนเรียก Realizer. Normative F02 ให้ no combined proof, forced ABSTAIN / 0 calls และ UNSUPPORTED ใน intake AB/BA. พิกัด [9,12) ยังผ่าน geometry control. [14-method Exact Wire](thai-pilot-022a-frozen-s2-compatibility-mapping.md#exact-replay-ของ-14-conflict-methods) · [F02 assertion](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L30)

**New acceptance blockers.** อีก 34 Frozen methods อยู่ข้างนอก exact 14 และยังไม่มี Owner decision ครอบคลุม. ตรวจพบทั้ง arms ที่ใช้ Lexeme ประกอบเอง, copy path ข้าม TextView หรือสร้าง `AnalysisOrigin` ใหม่หลัง native Analysis แล้วคาดให้ได้ proof. ตัวอย่าง GCX-K02 คาดรับสอง paths จาก view คนละ invocation รวม cloned edges ส่วน B-05/B-06 บังคับให้กัน clone และ path ของ donor. Q2 ผ่านเพราะห้า edges ออกโดย compiler lattice สำหรับ exact fresh TextView เดียวกัน. Registry เดิมที่บันทึก Analysis/Turn ใช้ตรวจ direct native proposal ได้. [GCX-K02](../tests/test_thai_pilot_r36_s2_cache_nested.py#L139) · [Q2 trusted lattice](../tests/test_thai_pilot_q2_provenance.py) · [B-05/B-06](../tests/test_thai_pilot_normative_exact_wire.py#L304)

อีกกรณีที่ต้องตัดสินชัดคือ NF-A06 บังคับให้ `AnalysisOrigin(source, turn)` ที่สร้างใหม่จาก native source ไม่ออก proof แม้ Candidate/path เป็นของเดิม. SAP-C01/S02 ใช้ `replace(origin, view=source)` สร้าง origin ใหม่ที่ seam เดียวกัน แล้วคาดให้ valid layout split เผยแพร่หรือ retained S เป็น trusted proof. การคัดลอกค่าไม่ได้เก็บ identity ของ issuer. Runtime คง fail-closed. B-03/B-07 และ bound-owner tests ครอบคลุม S ที่ยังอยู่เมื่อใช้ origin จริง. SAP-C01/S02 ยังเป็น unresolved oracle/ingress conflict. [NF-A06](../tests/test_thai_pilot_r36_s2_p0_nonfrozen_fixtures.py#L311) · [SAP forced projection](../tests/thai_pilot_semantic_admission_audit.py#L52)

รายการต่อไปนี้เป็น **unexpected failures หรือ incompatibilities ที่ยังต้องตรวจรับ**. การจับคู่ระดับ method ไม่ยืนยันว่าทุก failing arm ในแต่ละ method มีต้นเหตุเดียวกัน. Unittest จะหยุด assertion chain ของ arm ที่ตก จึงยังรับรองผลของ assertions ที่เหลือไม่ได้.

| Frozen module | 34 methods นอก exact historical conflict |
| --- | --- |
| [cache_nested](../tests/test_thai_pilot_r36_s2_cache_nested.py) | `test_gcx_b01_partial_boundaries_keep_unknown_contents_in_both_directions`<br>`test_gcx_b02_reverse_boundary_b1_rejects_overlap_and_equal_span_foreign_cue`<br>`test_gcx_k02_equivalent_candidate_intake_preserves_path_provenance` |
| [evidence_repair](../tests/test_thai_pilot_r36_s2_evidence_repair.py) | `test_multi_frame_abstention_keeps_admissions_and_analysis_verdict`<br>`test_direct_relation_checks_cue_role_position_and_endpoints`<br>`test_missing_or_stale_registration_cannot_rebind_old_candidate` |
| [final_integrity](../tests/test_thai_pilot_r36_s2_final_integrity.py) | `test_cause_matches_grammar_clause_roles_and_uses_licensed_cue`<br>`test_resource_only_link_and_quality_licensing`<br>`test_visible_endpoint_acts_do_not_replace_required_relation_proof`<br>`test_connected_clauses_without_registered_relation_do_not_compete`<br>`test_invalid_selected_indices_fail_closed_without_realization`<br>`test_multi_frame_regression_keeps_per_frame_proof_and_abstains` |
| [grammar_composition](../tests/test_thai_pilot_r36_s2_grammar_composition.py) | `test_gc_b01_boundary_and_grounded_link`<br>`test_gc_c01_public_and_isolated_argument_composition`<br>`test_gc_c02_independent_relation_requires_owned_boundary`<br>`test_gc_c03_cause_and_reason_frozen_controls`<br>`test_gc_g02_unknown_cannot_overlap_assertions_or_be_dependency`<br>`test_gc_h01_fixed_partial_projection_owner_survives_permutation`<br>`test_gc_h02_equal_meanings_and_distinct_polarities`<br>`test_gc_h03_stale_foreign_or_missing_owner_cannot_realize`<br>`test_gc_i02_search_budget_and_path_permutation`<br>`test_gc_j02_wrong_partial_projection_cannot_reach_realization` |
| [milestone3](../tests/test_thai_pilot_r36_s2_milestone3.py) | `test_m3_b01_b1_rejects_cue_used_as_unresolved_reference_evidence` |
| [partial_multiframe](../tests/test_thai_pilot_r36_s2_partial_multiframe.py) | `test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened`<br>`test_single_frame_requires_original_typed_assessment_and_realizes_only_that_frame`<br>`test_malformed_legacy_reference_cannot_break_candidate_grouping` |
| [phase1](../tests/test_thai_pilot_r36_s2_phase1.py) | `test_s2_m06_reorder_keeps_selection_source_and_plan`<br>`test_s2_m07_keeps_two_owned_readings_and_clarifies`<br>`test_s2_n05_accepts_matching_owner_control`<br>`test_s2_n05_equal_candidates_are_bound_before_semantic_coalescing`<br>`test_s2_n05_rejects_stale_owner`<br>`test_s2_n06_accepts_same_clause_control`<br>`test_s2_n06_rejects_cross_clause_sources`<br>`test_s2_t10_preserves_owned_pq_and_frozen_basis` |

Frozen S1-A02 ยัง unresolved. ใน checkout นี้ fixture ไม่ได้รับ owner จึงหยุดเร็วกว่าจุดตัดสิน retained lexical evidence ของ baseline เดิม. S1-A01 และ publication ambiguity control ยังมีผลต่างจาก provenance ใน fixture. S01–S03 ยังคง decoder skips เดิมสามรายการ. FGI-L01, L02 และ M01 ผ่านใน final broad. FGI-A01, C01, O01 และ P01 ยังมีผลต่างใน positive หรือ synthetic control ที่หายก่อนพิสูจน์ oracle รายกรณี. เก็บสถานะ Foundation gaps ตามข้อมูลจริง. [FGI และ S1 baseline](thai-pilot-r36-s2-p0-contract-repair.md#regression-baseline-mapping)

## 8. Foundation Gap Register และ NOT TESTED

| Gap | สถานะและขอบ |
| --- | --- |
| New Frozen incompatibilities | 34 Frozen S2 methods นอก exact conflict และ Frozen S1 paths ด้านบนยังต้อง Owner adjudicate. รักษา assertions เดิมและ strict authority gate. |
| Native role-free opaque paragraph | Exploratory IPS-F01 ยัง RED สองแขน. Ordinary dot/line break ไม่มีสิทธิ์แยก opaque clause โดยลำพัง. ยังไม่มี approved grammar policy สำหรับ native role-free path. [Contract decision](../docs/thai-pilot-independent-proof-contract.md) |
| Historical Reference | `HISTORICAL_BASELINE_NOT_REPRODUCIBLE`. รอ Owner artifact. |
| Diagnostic v1 และ older typed reader | BLOCKED 7 normative codec cases และ S1 decoder skips 3 รายการใน regression. In-memory gate ใช้งานได้และ legacy decode/replay ไม่ออก grant. |
| Full Output Integrity Gate | Phase 2, actual delivery integrity หลัง grant, telemetry/persistence และ deployment อยู่นอกขอบ. |
| NOT TESTED | All-construction transfer, broader Unicode adversarial combinations, cross-platform, concurrent stress, new partial-grammar routes, Held-out และ Human Evaluation, Mermaid rendering, Remote CI และ Owner Full Suite. |

ผล Normative รองรับกลไกที่ทดลอง. เกณฑ์ไม่มี unexpected regression ยังไม่ผ่าน จึงคง `FOUNDATION_RUNTIME_REPAIR_NEEDS_REVISION` และ TASK-022 คง unchecked. Owner และ ChatGPT ตรวจอิสระโดยให้ความสำคัญกับผลต่างทั้ง 34 methods และ detached/native provenance contract ก่อนรับ Runtime.

## 9. SHA-256, File Mode และ Symlink Integrity


เทียบ canonical compact JSON inventory จาก 364 paths ก่อนแก้กับ 368 หลังแก้. Existing 349 files ตรงทุกค่า. แก้ 13 Runtime files ใน Experimental Pilot, เพิ่ม 2 Runtime modules, 1 non-Frozen test module และรายงานนี้. README กับ DESIGN/H-155 อัปเดตตามหลักฐาน. ไม่มีการลบไฟล์. File mode เดิมและ symlink targets ตรงใน inventory. ไฟล์ใหม่เป็น `0644`. ไม่มี Git, network หรือการอ่านพื้นที่ private feedback ในการตรวจ.

| ขอบตรวจ | จำนวนไฟล์ ก่อน → หลัง | SHA-256 ก่อน | SHA-256 หลัง |
| --- | ---: | --- | --- |
| Runtime | 60 → 62 | `1339d363e0d7844ae5ef02b817b427790aa8a92a720993db90481c28ab46048a` | `ed99b2d914c67f149556d732a7b253813ce7cc3cfb1b4ac8cb4edb6e23fe3496` |
| Production | 24 → 24 | `8197ce94941d87561bacaa3792d8f3a705b6ff8837acecae5c7c965910d77a0a` | ตรงก่อนแก้ |
| Knowledge | 28 → 28 | `d8e30791d3826b0f91dfb688fa5beeffa53368de81f4380009d8f0b8249e6c37` | ตรงก่อนแก้ |
| Frozen S2 | 13 → 13 | `ebb067a71bcda8c8c4bbbb81e1d44e23839333fedc24e216d2287c3ad191780d` | ตรงก่อนแก้ |
| Frozen S1 | 4 → 4 | `ed1d89a298dbd65540233bbc2f0aef55598fceb6643bf1ff7552de741a594c2e` | ตรงก่อนแก้ |
| Existing tests | 92 → 92 | `7f6360306127fb09ab5469b80302b0dfbdd04d3d4f425b93c24f9aeea7e4d6dc` | ตรงก่อนแก้ |

Developer/Owner gate ยังต้องตรวจ independent review และ Full Suite ตามกระบวนการเดิม. [Development History](../DESIGN.md#h-155--featv01-contextual-conversation--task-022e-central-foundation-runtime-repair)
