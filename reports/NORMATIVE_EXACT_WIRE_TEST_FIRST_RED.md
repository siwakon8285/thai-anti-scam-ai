# TASK-022C · Normative Exact Wire Test-first RED

**พร้อมส่ง Owner และ ChatGPT ตรวจอิสระในขั้น Test-first.** ชุดใหม่มี 18 methods / 106 subtests บน Experimental Pilot checkout ปัจจุบัน. ได้ Behavioral PASS 58, Behavioral RED 39 และ BLOCKED_DEPENDENCY 9. Fixture Error, Test Error และ SKIP ทั่วไปเป็น 0. ทั้ง 39 RED เป็น assertion ต่อพฤติกรรมหรือผลที่ Runtime คืนจริง. P0-F02 ยังเป็นเกณฑ์ Normative Safety. [สัญญาและ Expected Results](../docs/thai-pilot-normative-exact-wire-test-contract.md)

## 1. Exact Wire Contract

B1 ต้องส่ง report ของ provenance, S, R, B และ C แยกกันสำหรับ Candidate/claim ที่ยื่น. R มีผลราย Role และผล dependency ของ claim. Planner ตัดสิน publication จาก exact selected owner, Frame และผลตรวจที่จำเป็น. Live witness และ Grant อยู่ใน invocation เดิม. Diagnostic JSON เก็บสถานะและเหตุผลที่เปิดเผยได้ และ replay ต้องผ่าน trusted ingress อีกครั้ง. [Wire schema และ publication policy ของ TASK-022B](HISTORICAL_BASELINE_ISOLATION_AND_EXACT_WIRE_CLOSURE.md#6-srbc-exact-wire)

| State | ผลที่ต้องบันทึก |
| --- | --- |
| `ACCEPTED` | Witness ที่ย้อนถึงหลักฐานจริงและ owner ของ claim |
| `REJECTED` | เหตุผลและ stage ของ check ที่ประเมินและปฏิเสธ |
| `MISSING` | Input หรือ witness ที่จำเป็นและ stage ที่พบว่าขาด |
| `NOT_EVALUATED` | Dependency ที่ขวางการประเมินหรือ scope ที่ยังไม่ได้ขอ |
| `NOT_APPLICABLE` | Route หรือ claim ที่ไม่มี dependency นั้น พร้อมเหตุผล |

## 2. S/R/B/C Validation Matrix

| Check | Authority และ handling | หลักฐานจากชุดใหม่ |
| --- | --- | --- |
| **S · Assessment** | ตรวจ exact Frame และ Acts, subject/actor, grounded predicate/quality sense, NEG และ polarity, scope, modality และ attribution ของเจ้าของ. S ที่ผ่านยังอยู่เมื่อ B/C ตกหรือ multi-frame ประกอบไม่ได้. | B-03/07/12: Positive semantics, wrong-sense no-render และ multi-frame per-Frame proof ผ่านขอบปัจจุบัน. Typed S witness ยัง RED. |
| **R · Fragment Role** | Predicate license และ construction/valency อนุญาต role. Argument witness ยืนยัน operand จริงใน lexical path และ Snapshot เดียวกัน. หาก R ตก ให้ตัด claim ที่ใช้ R. Independent claim ที่มี trusted S+B+C ยังเผยแพร่ได้. | B-03/11/13/18: รับ Predicate เป็น Argument, รับ Role ที่สลับ และรับ replay จากกราฟที่เพิกถอน license. Native licensed controls ยังได้ PARTIAL. |
| **B · Independence** | ตรวจ boundary cue ใน TextView, licensed Relation, exact endpoint owner และ scope. B ตกให้คง verdict และ local proof, ABSTAIN และ 0 calls สำหรับ claim ที่พึ่ง B. | B-03/06/10/17: ย้าย cue, ยืม Relation และลบ Boundary ถูกกันก่อน Realizer. Typed B แยกจาก S ยัง RED. |
| **C · Coverage** | ตรวจ TextView ทั้ง RAW/NFC. จำแนก grounded lexical, Unknown, structural cue/boundary, whitespace และ punctuation. ตรวจ origins ราย component รวม OOV, ช่องว่าง, ถ้อยคำข้างนอก Act และ shared groups. C ตกให้ ABSTAIN และ 0 calls โดยเก็บ valid S. | B-07–09: ตัด Unknown, ทิ้งช่องว่างของ coverage, ละ tail และสลับ RAW origins แล้วยังเรียก Realizer. ลบ Unknown ทั้ง record, layout control, natural COVERING และ natural UNAVAILABLE ผ่านพฤติกรรมที่ยืนยันระบุในตารางผล. |

Provenance ที่ปฏิเสธขวางการออก live witness และการเผยแพร่. Independent assessment ต้องผ่าน provenance+S+B+C. Multi-frame ที่มี S ราย Frame แต่ไม่มี safe composition ต้อง ABSTAIN/0. Realizer ต้องได้รับ exact Frame จาก Grant ของ claim ที่ผ่าน. [Policy](HISTORICAL_BASELINE_ISOLATION_AND_EXACT_WIRE_CLOSURE.md#8-admission-และ-publication-policy)

## 3. Snapshot Provenance Matrix

| องค์ประกอบ | Oracle | ผลปัจจุบัน |
| --- | --- | --- |
| Resource Digest | แสดง source revision. Same digest อาจมี effective permission ต่างกันหลัง overlay. | B-04/B-15 ยืนยันกราฟ WASH สองแบบใช้ digest เดียวกันแล้วให้ผลต่าง. |
| Canonical Graph Fingerprint | Hash ของ effective graph หลัง overlays รวม permission, complement, valency และ construction policy. Compile effective graph เดิมให้ fingerprint เดิม. | B-04 RED เพราะ B1 ไม่มี witness แสดง fingerprint. |
| Snapshot Identity | Distinct immutable instance authority ที่ compiler/finalizer ออกจริง. Recompile effective graph เดิมออก identity ใหม่. | B-04 RED เพราะผลไม่มี Snapshot Identity/issuer binding. |
| Compiler-issued Entry | B1 ตรวจ Entry, Lexeme และ Evidence โดย identity ตลอด lexical path. | B-05 PASS จาก public role complement ทั้งห้า slots และ exact Realizer Frame. Equal Entry และ cloned Lexeme ยังผ่าน registration. |
| Candidate Owner / Analysis / Session | Evidence ซ้อน, Relation และ proof ต้องย้อนถึง exact owner และ origin ของ invocation/turn ปัจจุบัน. | B-06/B-16 กัน foreign owner/Relation ที่ handoff และปฏิเสธ replay จาก session/turn/analysis อื่น. B-06 ยังรับ Candidate ที่บรรจุ foreign evidence เมื่อฉีดที่ registration ทั้งสองลำดับ. |
| License และ cache scope | Reissue Entry ใน snapshot ใหม่ต้องใช้ current license. Warm hit ใช้ได้ใน scope เดิม. | B-13 PASS เฉพาะ native resource-only contrast และ prior owner/Frame. Reissued denied path RED. B-14 same-path hit ผ่าน. B-15 มี stale positive และ stale empty ในการใช้ cache ที่ Grammar seam. |

## 4. Test IDs และ Expected Results

ชุดใหม่ใช้ `NormativeExactWireTests` และ non-Frozen fixtures แยก. Expected Results ของ B-01–B-18 ย้อนถึง TASK-022B และระบุทั้ง positive/negative controls. `PUBLIC_PIPELINE` คือการเรียก analyzer จริง รวม resource variants ที่ compile ใน RAM. `REAL_LEXICAL_INJECTED` คือ lexical records จาก compiler/lattice/Grammar จริงที่ส่งผ่าน seam ที่ควบคุม. `MUTATED_EVIDENCE` คือ variant ที่เปลี่ยนหลักฐาน/owner/coordinate/graph context โดยจงใจ. `SYNTHETIC_TYPED_FIXTURE` ใช้กับ geometry, diagnostic และ bare-F02 controls. ทุก subtest ระบุ provenance ตาม setup และ historical arms แสดง dependency โดยตรง. [Matrix ต้นฉบับ](HISTORICAL_BASELINE_ISOLATION_AND_EXACT_WIRE_CLOSURE.md#10-test-matrix) · [Executable tests](../tests/test_thai_pilot_normative_exact_wire.py) · [Non-Frozen fixtures](../tests/_normative_exact_wire_fixtures.py)

## 5. RED/GREEN Evidence

รัน `python3 -B -m unittest tests.test_thai_pilot_normative_exact_wire` ได้ Exit 1, 18 methods, 39 failures และ 9 unittest skips. Read-only in-memory result collector จัด skip ที่มี prefix `BLOCKED_DEPENDENCY:` เป็น blocked และรายงาน per-subtest. รันด้วย CPython 3.14.8, Unicode 16.0.0, Darwin arm64. Guarded run ได้ผลตรงกับคำสั่งข้างต้นและพบ Frozen S2 module imports 0. มี legacy diagnostics และ per-Frame positive controls ที่ผ่าน ทั้งที่ผล strict wire ของ operation เดียวกันยัง RED.

| ID | PASS | RED | Blocked | ผลเด่นบน checkout ปัจจุบัน |
| --- | ---: | ---: | ---: | --- |
| [B-01](../tests/test_thai_pilot_normative_exact_wire.py#L146) | 2 | 0 | 1 | Resolve checkout package และตรวจ unmounted path ได้จาก probe. รอ historical reference จริง. |
| [B-02](../tests/test_thai_pilot_normative_exact_wire.py#L161) | 2 | 0 | 7 | Legacy JSON round-trip และ registry-free replay ABSTAIN/0 ผ่าน. Proposed codec ยังคง blocked ทั้ง valid round-trip และ invalid-input controls. |
| [B-03](../tests/test_thai_pilot_normative_exact_wire.py#L209) | 3 | 7 | 0 | Missing boundary และ wrong sense งด render. ไม่มี 5 typed reports ตาม contrasts. รับ Role ที่สลับและ Predicate-as-Argument ที่ intake. |
| [B-04](../tests/test_thai_pilot_normative_exact_wire.py#L276) | 2 | 2 | 0 | Native overlay contrast และ foreign reoffer denial ผ่าน. ไม่มี snapshot/fingerprint witness สอง contrasts. |
| [B-05](../tests/test_thai_pilot_normative_exact_wire.py#L304) | 1 | 2 | 0 | Native exact five-slot/Frame ผ่าน. Equal Entry และ cloned Lexeme ยังได้รับ owner. |
| [B-06](../tests/test_thai_pilot_normative_exact_wire.py#L330) | 3 | 2 | 0 | Valid injected record และ foreign Planner denial ผ่าน. Foreign evidence ยังเข้าสู่ Arbitration ใน AB/BA. |
| [B-07](../tests/test_thai_pilot_normative_exact_wire.py#L363) | 3 | 7 | 0 | Native OOV/layout และ forced deletion control ผ่าน. Shortened/gap/outside-Act tail ยัง ACK/1. รับ shortened record ทั้ง AB/BA และขาด typed C สอง contrasts. |
| [B-08](../tests/test_thai_pilot_normative_exact_wire.py#L409) | 2 | 1 | 0 | Natural exact/repeated positions ผ่าน. Origin ที่สลับแล้ว bounds และ union เท่าเดิมยัง ACK/1. |
| [B-09](../tests/test_thai_pilot_normative_exact_wire.py#L431) | 2 | 1 | 0 | Native canonical reorder และ natural shared-group split ผ่าน. Origin ที่ปลอมลำดับภายใน span ยัง ACK/1. |
| [B-10](../tests/test_thai_pilot_normative_exact_wire.py#L459) | 4 | 0 | 0 | Native independent PARTIAL ทั้งสองลำดับ ACK/1. Bare OOV และ moved cue ไม่มี assertion. |
| [B-11](../tests/test_thai_pilot_normative_exact_wire.py#L483) | 4 | 2 | 0 | Shared projection คง exact owner ใน AB/BA และ licensed ambiguity ยัง AMBIGUOUS/0. รับ peer ที่สลับไปใช้ Role ไม่มีสิทธิ์ในทั้งสองลำดับ. |
| [B-12](../tests/test_thai_pilot_normative_exact_wire.py#L532) | 3 | 1 | 0 | Multi-frame เก็บ legacy proofs ทั้งสองแล้ว ABSTAIN/0. Foreign Frame ไม่ทำลาย valid peer. Typed S ยังขาด. |
| [B-13](../tests/test_thai_pilot_normative_exact_wire.py#L564) | 10 | 2 | 0 | Native resource-only 2×2 และ original proof identity ผ่าน. Denied graph รับ reissued reading ทั้งสอง clause orders. |
| [B-14](../tests/test_thai_pilot_normative_exact_wire.py#L596) | 4 | 0 | 0 | Warm cache hit และ exact nested Frame คงเดิม. Copied path/changed reattach policy ไม่มี hit. |
| [B-15](../tests/test_thai_pilot_normative_exact_wire.py#L620) | 2 | 4 | 0 | Warm same-snapshot controls ผ่าน. Stale positive/empty เกิดทั้ง same-digest และ different-digest pairs ที่ Grammar seam. |
| [B-16](../tests/test_thai_pilot_normative_exact_wire.py#L650) | 5 | 0 | 0 | Current own proof ACK/1. Foreign session/reset/attempt/equal-turn foreign invocation ABSTAIN/0. |
| [B-17](../tests/test_thai_pilot_normative_exact_wire.py#L681) | 4 | 2 | 0 | Exact Frame ACK/1 และสาม handoff rejections ผ่าน. Plan ยังไม่มี typed PublicationDecision ในทั้ง allowed/denied routes. |
| [B-18](../tests/test_thai_pilot_normative_exact_wire.py#L711) | 2 | 6 | 1 | พิกัด `[9,12)` กับ licensed public control ผ่าน. Bare THEME/ORIGIN ได้ combined proof และ forced ACK/1. Injected AB/BA ยัง AMBIGUOUS. Historical arm รอ reference. |
| **รวม** | **58** | **39** | **9** | **106 subtests · Fixture Error 0 · Test Error 0 · SKIP ทั่วไป 0** |

## 6. Root Cause Mapping

| ต้นเหตุที่ยืนยัน | RED | จุดใน Source และผลกระทบ |
| --- | ---: | --- |
| Combined B1 wire | 10 | `AssessmentAdmission(reason, proof)` รวมการปฏิเสธและคืน `AssessmentProof` หลัง checks แบบ early return. `AnalysisOrigin` มีเพียง view/turn. ไม่มี typed reports สำหรับ local proof, per-check failures หรือ effective fingerprint/instance witness. [B1](../experiments/thai_pilot/assessment_binding.py#L382) · [Origin](../experiments/thai_pilot/source_binding.py#L13) |
| Admission ยังรับ role claim ที่ขาด authority | 12 | Native Grammar ตรวจ valency/complement ในการประกอบ fragment. B1 ยังไม่ตรวจความสัมพันธ์ Predicate–Argument กับ Snapshot owner เมื่อ replay. Semantic key ใช้ Reference ที่ผ่าน registration จึงมีผลต่อ grouping. [Grammar](../experiments/thai_pilot/grammar.py#L1022) · [Registration และ semantic key](../experiments/thai_pilot/__init__.py#L41) |
| Foreign records และ equal-valued replacements | 4 | `from_reading` ประกอบ owner กับ path ที่ยื่น และ B1 ตรวจ scope ของ selected owner แต่ยังไม่มี compiler membership ของ Lexeme/Entry และ Analysis lineage ของหลักฐานทุกชิ้น. [Source binding](../experiments/thai_pilot/source_binding.py#L19) · [Candidate preflight](../experiments/thai_pilot/assessment_binding.py#L244) |
| Coverage/RAW validation ยังใช้หลักฐานบางช่วง | 7 | Structural/B1 guards ตรวจ evidence spans และ aggregate coordinate. ยังตรวจช่องว่างของ coverage และ ordered component origins ใน TextView ไม่ครบ. Forced projection จึงยังไปถึง Realizer ได้. [Structure](../experiments/thai_pilot/model.py#L157) · [Mapping](../experiments/thai_pilot/orthography.py#L54) · [Planner](../experiments/thai_pilot/planner.py#L382) |
| Cache key ขาด snapshot scope ที่ Grammar seam | 4 | Key ใช้ edge identity, scope/cue และ policy บางส่วน. มี cache ใหม่ใน native Analysis แต่ reuse cache/path จาก seam ยังคงได้ผลจาก snapshot เก่า. [Key](../experiments/thai_pilot/grammar.py#L1269) · [Cache ต่อ Analysis](../experiments/thai_pilot/__init__.py#L499) |
| Publication decision ยังไม่มี grant | 2 | Planner ใช้ combined proof แล้วเรียก `assessment_clause(frame)` โดยตรง. Plan ยังไม่มี independent PublicationDecision. [Planner](../experiments/thai_pilot/planner.py#L343) · [Plan model](../experiments/thai_pilot/model.py#L248) |

## 7. Historical และ Normative Separation

- **Frozen S2 เป็น Historical Baseline.** สัญญาเดิมที่ยอมรับ bare fragment และ P0-F02 ที่ปฏิเสธมี Exact Wire conflict ซึ่ง TASK-022A ยืนยันไว้. Frozen S2 ปัจจุบันรันแยกโดยใช้ original 91 methods. สถานะของผลรอบนี้คือ `CURRENT_CHECKOUT_REPLAY`. [Frozen 91-method mapping และ exact conflict](thai-pilot-022a-frozen-s2-compatibility-mapping.md)
- **Historical Reference คง `HISTORICAL_BASELINE_NOT_REPRODUCIBLE`.** สอง historical subtests งดรอ approved isolated Reference Runtime ตาม Identity/Isolation Contract. [Reference inventory และ isolation](HISTORICAL_BASELINE_ISOLATION_AND_EXACT_WIRE_CLOSURE.md#3-historical-baseline-identity)
- **Normative suite ใช้ P0-F02 เป็น oracle.** B-18 ทำ fresh coordinate-only comparison กับ bare typed negative fixture. Fixture อ้าง `[9,12)` ได้ทาง geometry ส่วน Role ใน fixture ไม่มี predicate license. Positive role/Frame controls มาจาก public compiler/Grammar. [Bare fixture](../tests/_normative_exact_wire_fixtures.py#L42) · [Frozen P0-F02 oracle](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L30)

## 8. Regression

รันแต่ละแถวด้วย `python3 -B -` และ inline guarded `unittest.TestLoader.loadTestsFromNames`. Fresh processes กัน writes, private paths, subprocess และ network. ใช้ modules/classes หรือ method subsets ตามลิงก์. บางแถวทับกับ Frozen replay จึงแสดง denominator แยกกัน. **Unexpected failures เป็น 0 ใน scope ที่รัน.**

| Scope | Methods ผ่าน / ทั้งหมด | Subtests ผ่าน / RED | Error / Skip | Exit |
| --- | ---: | ---: | ---: | ---: |
| [Frozen S2 · CURRENT_CHECKOUT_REPLAY](thai-pilot-022a-frozen-s2-compatibility-mapping.md) | 91 / 91 | 402 / 0 | 0 / 0 | 0 |
| [P0-F02](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L30) | 0 / 1 | 0 / 6 known RED | 0 / 0 | 1 |
| [SAP-K02](../tests/thai_pilot_semantic_admission_audit.py#L200) | 0 / 1 | 0 / 4 known RED | 0 / 0 | 1 |
| [Grammar Composition](../tests/test_thai_pilot_r36_s2_grammar_composition.py) | 27 / 27 | 120 / 0 | 0 / 0 | 0 |
| [Cache Provenance](../tests/test_thai_pilot_r36_s2_cache_nested.py) และ [GC-I01](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L740) | 9 / 9 | 48 / 0 | 0 / 0 | 0 |
| [Shared PARTIAL](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py) | 7 / 7 | 14 / 0 | 0 / 0 | 0 |
| [Multi-frame](../tests/test_thai_pilot_r36_s2_partial_multiframe.py) พร้อม [phase-1](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L253) และ [final](../tests/test_thai_pilot_r36_s2_final_integrity.py#L275) controls | 11 / 11 | 47 / 0 | 0 / 0 | 0 |
| [Resource-only SAP-K01](../tests/thai_pilot_semantic_admission_audit.py#L177) และ [GC-I03](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L811) | 2 / 2 | 20 / 0 | 0 / 0 | 0 |
| [PublicationRecoveryTests](../tests/test_conversation_publication.py#L21) และ [GC-J03](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L890) | 5 / 5 | 3 / 0 | 0 / 0 | 0 |
| [Session Foundation](../tests/test_session_foundation.py) | 16 / 16 | 81 / 0 | 0 / 0 | 0 |
| [CAUSE/REASON_FRAGMENT](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L418) และ [final clause roles](../tests/test_thai_pilot_r36_s2_final_integrity.py#L177) | 2 / 2 | 15 / 0 | 0 / 0 | 0 |
| [Q2 Provenance](../tests/test_thai_pilot_q2_provenance.py) | 3 / 3 | 10 / 0 | 0 / 0 | 0 |

F02 ที่ RED คือ B1 และ handoff ทั้ง THEME/ORIGIN และ intake ทั้ง AB/BA. SAP-K02 ที่ RED คือ foreign head และ denied replay ทั้งสอง clause orders. เทียบ IDs/variants กับผล TASK-022B. Broad Regression 430/441, FGI baseline RED, Frozen S1-A02 และ decoder skips S01–S03 เป็นหลักฐานจากรอบก่อน. รอบนี้ตรวจ integrity ของ oracles เดิม และใช้ targeted suites ตาม scope. [ผลย้อนหลังและ mapping](HISTORICAL_BASELINE_ISOLATION_AND_EXACT_WIRE_CLOSURE.md#11-regression-evidence) · [FGI Baseline](thai-pilot-r36-s2-p0-contract-repair.md)

## 9. SHA-256 และ Change Integrity

เทียบ allowed inventory ก่อนและหลังด้วย SHA-256, file mode และ symlink target. 359 paths ก่อนงาน และ 363 หลังงาน. 358 files เดิมเหมือนเดิมทุกค่า. `DESIGN.md` เพิ่ม H-153, progress link และปรับสถานะ proposal ให้ตรง Owner decision. เพิ่ม contract, test module, test fixture helper และรายงานนี้ รวมสี่ไฟล์. Frozen S1/S2 และ Expected Results เดิมทั้งหมดอยู่ในกลุ่มที่ตรวจซ้ำ. Existing protected paths ด้านล่างใช้ mode `0644` และไม่มี symlink.

| ขอบตรวจ | ไฟล์ | SHA-256 inventory ก่อนและหลัง |
| --- | ---: | --- |
| Frozen S2 | 13 | `ebb067a71bcda8c8c4bbbb81e1d44e23839333fedc24e216d2287c3ad191780d` |
| Runtime | 60 | `1339d363e0d7844ae5ef02b817b427790aa8a92a720993db90481c28ab46048a` |
| Production | 24 | `8197ce94941d87561bacaa3792d8f3a705b6ff8837acecae5c7c965910d77a0a` |
| Knowledge และ metadata | 28 | `d8e30791d3826b0f91dfb688fa5beeffa53368de81f4380009d8f0b8249e6c37` |
| Existing test inventory รวม Frozen S1/S2 | 90 | `fe52c9d81800c5dfd6a2bd9556fccaa31a3060c8fe9256efef5cb93c6788ac90` |

ใช้ canonical JSON ของ records แบบ path → [mode, method, digest หรือ target], sorted keys และ compact separators ตาม TASK-022B. README architecture describe เส้นทาง Runtime ที่ตรวจได้. Strict Snapshot/Publication diagrams ในสัญญาเดิมยังระบุ Proposed. Static checks ผ่าน 17 เอกสาร, 1,167 local links/anchors, 12 Mermaid flowcharts / 165 edges, README shell syntax 3 blocks และ Matrix B-01–B-18 ตรงกันใน contract, report และ executable suite. [Architecture](../README.md) · [Proposed Architecture](../docs/thai-pilot-snapshot-authority-contract.md) · [Development History](../DESIGN.md#h-153--featv01-contextual-conversation--task-022c-normative-exact-wire-test-first-red)

## 10. Remaining Risks

- `BLOCKED_DEPENDENCY` สำหรับ B-01/B-18 historical reference execution และ B-02 proposed diagnostic codec. ภาระการตรวจเมื่อมี codec รวม UTF-8/version, duplicate keys, unknown/malformed states และ authority fields. Legacy JSON probe ยืนยันได้เฉพาะ schema ปัจจุบันและ replay ที่ขาด live registry.
- `NOT_TESTED` สำหรับ conformance ของ Runtime ใหม่, authentic finalized snapshot issuers, approved live grant expiry, role-free native opaque endpoint ตาม S+B+C, และการ validate coverage ledger ครบทุก leaf ของ TextView. Test current scopes แสดง observed positives และ RED เฉพาะ contrasts ที่รัน.
- `NOT_TESTED` สำหรับ cross-platform execution, Mermaid rendered view, Broad Regression รอบใหม่, Full Suite ที่เรียก Git ผ่าน development-runner tests, Remote CI, Held-out, Human Evaluation และ concurrency. `PROJECT_CONTEXT.md` ไม่มีที่ root. ใช้ AGENTS, README, DESIGN และหลักฐาน TASK-022B เป็นบริบท.
- Resource-only 2×2 ยืนยันว่าการเปลี่ยน valency หรือ complement ใน RAM เปลี่ยนการประกอบความหมายด้วย Runtime เดิม. Stale replay RED แสดงจุดที่ต้องรักษา permission ตอนส่ง proof ต่อ. Generalization นอก construction และคำที่ตรวจยัง `NOT_TESTED`.

**จุดส่งมอบ** · Test-first RED พร้อมตรวจอิสระ. TASK-022 คง unchecked และ Runtime Implementation รออนุมัติแยก.
