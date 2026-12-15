# TASK-022F · Post-Repair Regression Attribution & Compatibility Audit

**พร้อมส่งตรวจอิสระในขั้น Audit.** รันซ้ำได้ตรงกับ TASK-022E. Frozen S2 ผ่าน **43/91** methods. Broad Regression ผ่าน **379/460** methods และแยก 81 non-PASS ครบ. Normative ผ่าน **97 subtests**, คง **9 BLOCKED_DEPENDENCY** และยืนยัน 39 RED เดิมเป็น PASS ราย ID. พบ regression จริงใน detached B1 จำนวน **4 methods / 8 subtests** เมื่อ significant lexical path เว้นเฉพาะ SPACE. การเผยแพร่ native assessment ที่อยู่คู่กับ fragment แบบ role-free ยัง **NOT_VERIFIED**. [แผนที่ราย method และ subtest](POST_REPAIR_FAILURE_MAPPING.md)

## 1. Scope และผล Replay

ตรวจ source, resources ที่ compiler ใช้, test fixtures, Frozen Expected Results, Exact Wire Contract และ Development History ถึง H-155. ไม่พบ `PROJECT_CONTEXT.md` ที่ root. ใช้ CPython 3.14.8, Unicode 16.0.0 บน Darwin arm64. รัน `python3 -B -` กับ named `unittest` loaders แบบเดียวกับ 022E ใน fresh processes. Guard กัน file writes, subprocess, network และพาธต้องห้าม. เก็บ `sys.setprofile` เพื่อแยกผลที่ issuer, registration, B1, selection, Planner และ Realizer. Traced replay และ replay ชุดเดิมตรงกัน. Broad ใช้ executable Pilot suite กับ SAP และ Session/Publication classes. แยก Normative และงด R10/R12 CLI subprocess tests เหมือน 022E. [Scope และผล 022E](CENTRAL_FOUNDATION_RUNTIME_REPAIR.md#6-regression-results) · [Exact Wire Contract](../docs/thai-pilot-normative-exact-wire-test-contract.md)

| Suite | Methods PASS / FAIL / ERROR / SKIP | Subtests PASS / FAIL / ERROR | Failure / Error / Skip records | Exit |
| --- | ---: | ---: | ---: | ---: |
| Frozen S2 · `CURRENT_CHECKOUT_REPLAY` | 43 / 37 / 11 / 0 | 287 / 66 / 30 | 75 / 34 / 0 | 1 |
| Broad Regression | 379 / 50 / 28 / 3 | 1,763 / 102 / 60 | 112 / 65 / 3 | 1 |
| Normative Exact Wire | 18 methods / 106 subtests | 97 / 0 / 0, BLOCKED 9 | 0 / 0 / 9 blocked | 0 |

Method ที่มีทั้ง FAIL กับ ERROR จัดเป็น ERROR ใน method breakdown. Records รวมทั้ง method-level และ subtest-level จึงสูงกว่าจำนวน methods. Broad มี Frozen non-PASS ทั้ง 48 methods โดยตรงกันทั้ง IDs และผล FAIL/ERROR ราย record รวม 109 records. ส่วนเกินคือ 33 methods ได้แก่ FAIL 13, ERROR 17 และ SKIP 3 รวม 71 records. Exact IDs และตำแหน่ง assertion อยู่ในแผนที่. [Frozen 48](POST_REPAIR_FAILURE_MAPPING.md#frozen-s2--48-methods) · [Broad-only 33](POST_REPAIR_FAILURE_MAPPING.md#broad-only--33-methods)

SHA-256 ของ sorted method IDs จาก rerun คือ `f8db17bbc3243029706f7f1225ecbb11c8a927863b3f27344f52f09cd58f60dc` สำหรับ Frozen และ `b6cb056a203e47243290cdf7358894c637e67ee79565a846cebacaca2cdc1dcf` สำหรับ Broad. ก่อนแก้ 022E มี Replay Frozen 91/91 และ Frozen S1 38/42 ตาม 022D. Broad 430/441 เป็น baseline คนละ selection จึงใช้เทียบได้เฉพาะ method/arm ที่มีหลักฐาน. รายการ 460-method หลัง 022E ใช้เป็น reproducibility baseline ของงานนี้. [Before-repair evidence](NORMATIVE_RED_ROOT_CAUSE_CONSOLIDATION.md#7-regression-preservation-matrix) · [FGI/S1 baseline mapping](thai-pilot-r36-s2-p0-contract-repair.md#regression-baseline-mapping)

## 2. Frozen Compatibility และ Owner Decision

| ขอบ | Method และ record count | การจัดประเภท |
| --- | --- | --- |
| Exact bare F02 ใน 14 methods เดิม | 38 failing/error records ใน 14 methods | Owner ให้ P0-F02 เป็น Normative Safety Contract และเก็บ Frozen เป็น Historical Oracle. Exact bare `เขาไม่ดี.ซซซ` ที่ขาด predicate/authority จึงต้อง fail-closed. Method-level Frozen failure ยังรายงานครบ. ไม่มีอนุมัติให้เปลี่ยนฐาน oracles หรือรับ historical PASS บน checkout ปัจจุบัน. |
| Nonbare arms ภายใน 14 methods เดิม | 2 FAIL ใน 1 method ที่ซ้อนกับแถวแรก | `test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous` แขน `distinct=True` ทั้ง AB/BA ใช้ «ผมไม่ดี». Oracle ต้อง AMBIGUOUS/CLARIFY_PHRASE. Intake ปัจจุบัน FOREIGN_LEXICAL_PATH แล้ว UNSUPPORTED. Exact F02 adjudication ไม่ครอบสอง arms นี้. |
| New Frozen layout regression | 4 methods / 8 FAIL | Compiler-issued path/owner จริงและ S/B ผ่าน แต่ C ปฏิเสธ verified layout ที่ไม่ได้ retain เป็น SPACE edges บน detached path. นี่เป็น structural compatibility regression ที่แก้ได้ภายใต้ existing coverage contract. |
| New Frozen provenance conflicts | 30 methods / 61 records ในกลุ่ม 34 นอกเดิม | 25 records หยุดที่ lexical issuance และ 36 records หยุดที่ snapshotless origin. ผลเข้ากับ strict authority gate แต่ historical control คาด trusted positive/semantic diagnostic บน fixture หรือ route ที่ยังไม่ออก authority. ยังไม่มี Owner approval ครอบ exact arms เหล่านี้. |

14 methods เดิมมีทั้ง first failure ที่ B1 และ early intake ที่ตัด fixture ก่อนถึง oracle ของ Planner. Trace ผูก exact raw input กับ record ที่ตก. Frozen methods ที่ error หลัง positive admission หายยังเป็น Error. มติยืนยันลำดับความสำคัญของ safety และการแยก suite ไม่ได้ยืนยันทุก changed behavior ใน method. [Exact historical conflict](thai-pilot-022a-frozen-s2-compatibility-mapping.md#exact-replay-ของ-14-conflict-methods) · [Owner decision register](HISTORICAL_BASELINE_ISOLATION_AND_EXACT_WIRE_CLOSURE.md#14-owner-decision-required) · [Mixed method](POST_REPAIR_FAILURE_MAPPING.md#frozen-12)

### Regression ที่พิสูจน์แล้ว · SPACE บน detached B1

ข้อผิดพลาดเกิดใน GCX-B01 (4), GCX-B02 (1), GC-C01 (2) และ M3-B01 (1). Source เดิมเป็น `TextView` ที่จริง. `lexical_paths` ของ isolated grammar ตัด SPACE สำหรับ significant path. Lattice ออก edges ที่เหลือจริงและ `AnalysisSources.capture` bind Snapshot/owner ได้. B1 ตรวจ S กับ B ผ่าน. จุดต่างแรกอยู่ที่ `source_coverage` เรียก `cover_repair_gap(start)` ซึ่งยอมให้เติมช่องด้วย deletion witness; original SPACE ที่ยังไม่มี leaf ถูกคืน `SOURCE_GAP`. นโยบาย C ต้อง classify layout จาก original view และห้ามเนื้อหาหาย การทิ้ง verified layout จากการพิจารณา semantic operand จึงไม่ควรเปลี่ยนสิทธิ์ในกรณีนี้. [Legacy lexical-path helper](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L79) · [Coverage verifier](../experiments/thai_pilot/evidence_validation.py#L27) · [Contract C](HISTORICAL_BASELINE_ISOLATION_AND_EXACT_WIRE_CLOSURE.md#6-srbc-exact-wire)

Controlled contrast ใช้ compiler snapshot, exact TextView, Frame, unknown, Relation และ owner origin เดียวกัน. เปลี่ยนเฉพาะการส่ง SPACE edges ที่ lattice ออกจริง. ตำแหน่งรอยต่อที่เว้นเป็น NFC [9,10), [15,16), [9,11) และ [15,17) สำหรับสองทิศและสอง spacing variants. Stripped path ได้ `provenance/S/B=ACCEPTED`, `C=REJECTED`, no combined proof ทั้งสี่. Full path ได้ C ACCEPTED และ combined proof ทั้งสี่. Contrast ใช้ detached B1 และไม่ได้เรียก Realizer. Public controls ทั้งสองทิศใช้ full path และผ่านตามเดิม. ไม่ควรใช้ผลนี้ยืนยันว่า omission ของ lexical tail, UNKNOWN หรือ cue ปลอดภัย.

## 3. Broad-only และการเทียบ Baseline

- **หน่วยรันจริง** 65 error records แยกเป็น FixtureError 29, KeyError 27, AttributeError 8 และ ValueError 1. เป็นผลหลัง positive owner/proof/control ไม่เข้าเงื่อนไขหรือไม่มีผลให้ dereference. ไม่พบ loader error, guard violation หรือ infrastructure failure. P0 FixtureError ที่ unmutated control ตกจึงยังไม่วัด negative B1 ใน arm นั้น. Skips 3 รายการเป็น S1 typed decoder เดิม. [รายการ Broad-only](POST_REPAIR_FAILURE_MAPPING.md#broad-only--33-methods)
- **Baseline FGI** A01/C01/O01/P01 เป็น method IDs ที่เคย RED แต่ห้ามใช้ baseline status เดิมปิด attribution ปัจจุบัน. A01/C01/O01 แขนแข่งขันตกที่ foreign path เพราะ `offer_readings` ส่ง path ภายใต้ source object คนละตัว. P01 แขน intact ตอนนี้ตกที่ snapshotless capture. เมื่อ probe ใช้ exact bound lineage แล้ว คง valid peer ทั้ง AB/BA. A01 ปฏิเสธ scope/modality ที่เปลี่ยนด้วย INVALID_RELATION_SEMANTICS ครบ 8 contrasts. C01 ตัด shortened unknown ด้วย SOURCE_GAP และคง original [0,13). O01 กัน nested clone ด้วย ROLE_NOT_LICENSED. P01 ใช้ exact bound origin แล้ว intact focus ACK/1. ผลนี้แยก validator behavior จาก fixture ingress. [FGI cases](../tests/test_thai_pilot_foundation_integrity.py#L158) · [Harness offer](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L102)
- **S1-A02 diagnostic retention** ยังเป็น baseline Runtime defect. ใน Frozen fixture ปัจจุบัน foreign path ทำให้ `local, = ...` หยุดด้วย ValueError ก่อน assertion เดิม. Probe แยกใช้ genuine native negative-quality path แล้วจำลอง required path-limit หลัง path แรกที่ผ่าน registration. พบ semantic key 1 รายการ, `EXACT/limit=True/attempts=1`, `ABSTAIN/INCOMPLETE`, selected 0, Realizer 0 แต่ diagnostic Lexemes 0 และ Candidate 0. ยืนยันว่า local evidence ยังหาย แม้ abstention ถูกต้อง. S1-A01 และ P02 ต่างจาก baseline 022D เพราะ positive mixed readings/candidate setup ตอนนี้ถูกตัดก่อน Arbitration. [S1-A02](../tests/test_thai_pilot_r36_s1.py#L745) · [CapacityLimit return](../experiments/thai_pilot/__init__.py#L627)
- **SAP-C01 / SAP-S02** C01 เคย RED ที่ missing content แล้ว **ผ่าน** layout-only split. ตอนนี้สอง layout positives ล้มที่ copied AnalysisOrigin ก่อน C. S02 เคย RED เพราะไม่เก็บ S ตอน B ตก ตอนนี้ snapshotless origin ทำให้ S NOT_EVALUATED. Probe ที่ใช้ origin จริงให้ C01 PARTIAL/ACK/1 และ S02 มี S ACCEPTED, B MISSING, PARTIAL/ABSTAIN/0. ความขัดแย้งอยู่ที่ provenance ของ control และต้องรักษา NF-A06. [Pre-repair SAP](thai-pilot-semantic-admission-gate-reconciliation.md) · [NF-A06](../tests/test_thai_pilot_r36_s2_p0_nonfrozen_fixtures.py#L311)
- **Existing baseline ที่มี evidence** IPS-F01 ทั้ง LF/CRLF เป็น UNSUPPORTED ก่อนแก้ด้วย. S1 typed decoder skips คงเดิม. P0-F02 และ SAP-K02 ซึ่งเคย RED ผ่านใน broad rerun. ส่วน P0 methods ที่ใช้ snapshotless helper มี exact failure/fixture stage ในแผนที่. บาง method มีทั้ง pass และ red ในหลักฐานเก่า จึงไม่อนุมานว่าทั้ง method เป็น regression ใหม่หรือ baseline ทั้งหมด. [Before-repair outcome](thai-pilot-independent-proof-reconciliation.md) · [P0 matrix](../docs/thai-pilot-r36-s2-p0-fragment-test-matrix.md)

## 4. Normative Conformance Verification

รัน `python3 -B -m unittest tests.test_thai_pilot_normative_exact_wire` และ guarded in-memory collector แยกสถานะ. ผล **97 PASS, 9 BLOCKED_DEPENDENCY, Fixture Error 0, Test Error 0, General SKIP 0**. เทียบ exact method/subtest labels กับ 39 rows ของ 022D ตรงกันและเป็น PASS ครบ. Normative run ไม่มี Frozen S2 modules import. [Executable suite](../tests/test_thai_pilot_normative_exact_wire.py) · [Original 39 exact REDs](NORMATIVE_RED_ROOT_CAUSE_CONSOLIDATION.md#3-red-to-root-cause-mapping)

| กลไกที่ trace จริง | ผล |
| --- | --- |
| Compiler / lattice / Source binding | 63 `begin_analysis`, 68 `build_lattice`, 77 `issue_candidate` และ 68 `_registered_reading` calls. B-04 แยก fingerprint จาก shared digest. B-05/06 ปฏิเสธ unissued/copy/foreign lexical path. B-16 เก็บ scope ของ Turn/Session. |
| B1 / Role และ Coverage | `admit_assessment` 147 calls, `role_authorities` และ `source_coverage` อย่างละ 129. PREFLIGHT มี ACCEPTED 50, ROLE_NOT_LICENSED 5, SOURCE_GAP 3 และ UNLICENSED_BOUNDARY_ENDPOINT 2. B-03/07/08/09/11/13 เปลี่ยน role, ownership และ origins จริงใน memory แล้วเข้า validator เดิม. |
| Planner / Realizer | `_publish_assessment` 62 calls และ `assessment_clause` 48 calls ในชุดรวม. B-17/B-18 ตรวจ exact Frame grant และ 0 calls เมื่อ prerequisites ตก. B-12 คง S ราย Frame เมื่อ ABSTAIN. Counts รวม positive controls และ checks ที่ซ้อนกันในแต่ละ method. |
| Scope ของหลักฐาน | B-14/15 ใช้ Grammar cache seam. B-18 ใช้ synthetic geometry/F02 negative และ native licensed positive แยกกัน. Public Analyzer trace ใน §6 ใช้เฉพาะ native input. ตรวจ source call sites พบ checks อยู่ที่ issuer, validator และ planner ตาม data flow. ไม่มี branching ตาม test ID ใน paths ที่ตรวจ. |

Trace แยกระหว่าง preflight และ selected report. Realizer ใช้ grant หลังตรวจ Snapshot/Analysis/Frame/coverage. Normative suite ยืนยัน contracts ในขอบ 18 methods ที่มีอยู่. Frozen historical conflict และ native role-free construction ต้องมีหลักฐานของตนเอง. [Issuer implementation](../experiments/thai_pilot/source_binding.py#L60) · [B1 wire](../experiments/thai_pilot/assessment_binding.py#L455) · [Publication gate](../experiments/thai_pilot/planner.py#L360)

## 5. BLOCKED_DEPENDENCY และ Historical Status

| ID / exact arm | ข้อจำกัดปัจจุบัน |
| --- | --- |
| B-02 · proposed codec round trip | ยังไม่มี v1 encoder/decoder. Legacy JSON diagnostics ผ่านเฉพาะ schema เดิม. |
| B-02 · invalid UTF-8 | ยังไม่มี v1 decoder boundary ที่รับ bytes ให้ทดสอบ. |
| B-02 · unknown schema | ยังไม่มี version/schema validator ของ codec. |
| B-02 · duplicate key | ยังไม่มี v1 parser ที่จะตรวจ duplicate keys ใน operation จริง. |
| B-02 · unknown state | มี in-memory typed B1 state แต่ยังไม่มี v1 decoder ตรวจ unknown tag. |
| B-02 · accepted without witness | ยังไม่มี v1 diagnostic validator ตรวจ shape ของ accepted witness. |
| B-02 · exported authority | Registry-free legacy replay ABSTAIN/0 ตาม publication gate. v1 injected authority field ยังไม่มี decoder ให้รัน. |
| B-01 · authenticated historical execution | ไม่มี Owner-designated runtime artifact ที่ pin original code/resources/fixtures และ isolated interpreter จริง. |
| B-18 · historical reference lane | ยังไม่มี artifact ชุดเดียวกันสำหรับรัน Frozen historical oracle แยก. |

B-02 ทั้งเจ็ดเป็น diagnostic capability dependency ของ Runtime ขอบ v1 ที่เสนอ. B-01/B-18 เป็น unavailable reference environment. Typed in-memory gate ทำงานแยกได้. Frozen S1 decoder skips 3 รายการของ broad เป็น oracle เดิมอีกชุดหนึ่ง. `HISTORICAL_BASELINE_NOT_REPRODUCIBLE` คงเดิม. [Original dependency classification](NORMATIVE_RED_ROOT_CAUSE_CONSOLIDATION.md#5-blocked_dependency-ทั้ง-9) · [Historical isolation rules](HISTORICAL_BASELINE_ISOLATION_AND_EXACT_WIRE_CLOSURE.md#4-isolation-verification)

## 6. Public Pipeline Generalization · Native Role-free NOT_VERIFIED

รัน `pilot.analyze` จริงด้วย foundation snapshot, graph profile A และ conversation-foundation/compositional flags โดยไม่ replace parser, view, lattice หรือ Candidate. Trace เริ่มที่ TextView และ compiler-issued lattice. หลักฐาน selected report ดู exact issuer handle, fingerprint, owner และ origin object. Realizer count มาจาก call trace จริง.

| Probe | Analysis / Plan / Realizer | Proof และ source |
| --- | --- | --- |
| «เขาไม่ดี» assessment เดี่ยว | SUPPORTED / ACKNOWLEDGE_SCOPED / 1 | Exact owner และ snapshot. S/C ACCEPTED, B และ R dependency NOT_APPLICABLE, C 3 lexical leaves. Positive direct control. |
| «เขาไม่ดี. ผมอ่านปุ้มมา» | PARTIAL / ACKNOWLEDGE_SCOPED / 1 | C 10 leaves, Unknown [10,22), B cue [8,9). THEME authority ACCEPTED สำหรับ fragment จริง. Assessment claim ไม่พึ่ง R. |
| «ผมมาจากปุ้มแล้ว. เขาไม่ดี» | PARTIAL / ACKNOWLEDGE_SCOPED / 1 | C 11 leaves, Unknown [0,15), B cue [15,16). ORIGIN authority ACCEPTED. Assessment claim ไม่พึ่ง R. |
| Bare OOV สองทิศ, single LF, linked และไม่มี separator | UNSUPPORTED / UNSUPPORTED / 0 ทั้ง 5 inputs | ไม่มี Candidate หรือ fabricated Role. Unknown พิกัดยังอยู่และ raw/nfc คงข้อความ. ไม่มี C witness หรือ grant. |
| «เขาไม่ดี.\n\nซซซ» และ «ฬฬฬ.\r\n\r\nฉันไม่ดี» | UNSUPPORTED / UNSUPPORTED / 0 ทั้ง 2 inputs | Unknown [11,14) และ [0,3). EXACT paths ลอง 2 ต่อ input, COMPOSITION ไม่มี attempt, ไม่มี registration/Arbitration candidate และไม่มี selected B1. |
| «เขาไม่. ผมอ่านปุ้มมา» ขาด assessment predicate | UNSUPPORTED / UNSUPPORTED / 0 | Grammar ลอง COMPOSITION 1 path ยังสร้าง candidate ไม่ได้. ไม่มี S, Role หรือ publication grant. |

Positive independent controls มี B+C+S ACCEPTED และ R dependency N/A. Report ยังมี accepted Fragment Role ของจริงในทั้งสองทิศ. ทั้งสาม positives ผูก exact compiler snapshot และ fingerprint prefix `62766aa78160` กับ same owner/source. Grant Frame เป็น object เดียวกับ frame ที่เลือก. Negative paragraphs เกิดก่อน Admission. `_analyze` คัด typed-clause composition จาก lexical features/links ที่มีสิทธิ์ และ Grammar ไม่มี approved source-only opaque endpoint ที่ตรง inputs ดังกล่าว. Dot และ layout ยังไม่อนุญาต B ด้วยตนเอง. ดังนั้น IPS-F01 เป็น **missing grammatical construction/policy เดิม**. ไม่มีหลักฐานว่า current authority gate เคยปฏิเสธ native role-free Candidate ที่สร้างและพิสูจน์ได้ครบ. [Composition scheduling](../experiments/thai_pilot/__init__.py#L550) · [Grammar clause generation](../experiments/thai_pilot/grammar.py) · [Role-free policy รอ Owner](../docs/thai-pilot-independent-proof-contract.md#role-free-fragment-contract)

## 7. Cross-Suite Root Cause และลำดับการตัดสินใจ

| Boundary | Frozen records | Broad-only records | ลำดับและผลกระทบ |
| --- | ---: | ---: | --- |
| Issued lexical path admission | 50 | 22 | แยก detached probe ที่ถือ actual issued path จาก fabricated/cloned/foreign path. Keep safety guard; verify real-source controls ก่อน adjudicate oracle. |
| Snapshot/Analysis origin binding | 51 | 44 | Same text และ Turn value ให้ authority ไม่ได้. ยืนยัน handoff จาก exact issuer ก่อนตรวจ R/B/C และเก็บ S. Shared cause ของ errors ที่ dereference proof/owner ที่ไม่ออก. |
| Source Coverage layout | 8 | 0 | Regression ที่แก้ได้ภายใต้สัญญาเดิม. เงื่อนไขถัดไปต้องรักษาการปฏิเสธ missing operand/UNKNOWN/cue และ malformed RAW origins. |
| Opaque paragraph grammar | 0 | 2 | รอ Owner policy ของ source-only endpoint และ independence. แยกจาก admission/codec fixes. |
| Typed S1 diagnostic decoder | 0 | 3 SKIP | Baseline skip. Normative v1 codec block อีก 7 รายการแยก. |
| Historical reference | 0 | 0 | อีก 2 normative blocked cases รอ artifact ที่ตรวจได้. |
| Search-budget local diagnostics | 0 | รวมอยู่ใน 22 path records | Frozen A02 มี historical diagnostic defect เพิ่มที่พิสูจน์ด้วย authorized contrast. เก็บ local Lexemes โดยคง ABSTAIN และ no selected Frame. |

```mermaid
flowchart LR
    O["Owner decision · Exact historical and normative scope"] --> X["Trusted fixture ingress · Verify path and Analysis"]
    X --> F["Re-run independent Frozen controls · Preserve expected oracles"]
    C["Layout coverage regression · Verified whitespace from TextView"] --> F
    F --> G["Compare Frozen replay, Normative and Broad lanes"]
    D["Search-limit diagnostics · Preserve local evidence"] --> G
    P["Opaque endpoint grammar · Owner policy"] --> N["Native role-free verification"]
    N --> G
    K["Codec and authentic reference · Separate prerequisites"] --> G
```

ลำดับเสนอหลังตรวจรับ. เริ่มจากควบคุม **layout regression** ด้วย C invariant ที่ตรวจ whitespace จาก exact TextView โดยไม่ข้าม global source validation. อีกสายให้ Owner แยกวัตถุประสงค์ของ old oracles และอนุมัติวิธีพิสูจน์ control ingress ก่อนแตะ compatibility. รักษา P0-F02 และ Frozen bytes. Search-limit diagnostic retention แก้ได้แยกจาก semantic publication. Native opaque grammar และ reference/decoder เป็นงานอิสระที่ต้องมี prerequisite ของตน. ไม่มี runtime changes ในรอบนี้.

## 8. Foundation Gap Register และ Change Integrity

- **Verified regression** 4 detached layout methods / 8 subtests. มี causal contrast ที่คง issuer, S, B และ Unknown แล้วเปลี่ยนเพียงการ retain SPACE.
- **Unresolved incompatibility** 30 other methods ในกลุ่ม Frozen ใหม่, 2 nonbare arms ใน method กลุ่มเดิม และ broad-only fixture/diagnostic differences ตามแผนที่. Negative branches ที่ stopped before intended assertion ยังคงไม่ผ่านการยืนยัน.
- **Verified baseline defect** S1-A02 local evidence ยังหายใต้ required search limit แม้ Realizer 0. S1 typed decoder skips เดิม. Native role-free opaque publication ยัง NOT_VERIFIED และต้องมี grammar/boundary policy.
- **NOT_TESTED** isolated historical artifact, actual v1 decoder, Owner Full Suite, Remote CI, cross-platform replay, concurrency, held-out/human evaluation และ post-fix compatibility ของ regression ที่พบ.


เทียบ manifest แบบ compact canonical JSON โดย sort ตาม path และเก็บ `[mode, kind, SHA-256 หรือ symlink target]`. เทียบก่อน 022E กับก่อน 022F พบการเปลี่ยนเฉพาะ Experimental Pilot Python, test ใหม่ตามอนุญาต, README/DESIGN และรายงาน 022E. ข้ามช่วง 022F ตรวจ 368 paths ก่อนงานและ 370 หลังงาน. เปลี่ยนเฉพาะ Development History ใน DESIGN และเพิ่มรายงาน audit สองไฟล์. 367 พาธเดิมนอก DESIGN ตรงทั้งหมด รวม source และ Contract เดิม. File modes เดิมคงเดิม. ไฟล์ที่ตรวจเป็น `0644` และไม่มี symlink targets เปลี่ยน.

| Protected group | Paths | SHA-256 manifest ก่อน/หลัง 022F |
| --- | ---: | --- |
| Production | 24 | `8197ce94941d87561bacaa3792d8f3a705b6ff8837acecae5c7c965910d77a0a` |
| Knowledge | 28 | `d8e30791d3826b0f91dfb688fa5beeffa53368de81f4380009d8f0b8249e6c37` |
| Frozen S2 | 13 | `ebb067a71bcda8c8c4bbbb81e1d44e23839333fedc24e216d2287c3ad191780d` |
| Frozen S1 | 4 | `ed1d89a298dbd65540233bbc2f0aef55598fceb6643bf1ff7552de741a594c2e` |
| Runtime นอก Pilot | 24 | `8197ce94941d87561bacaa3792d8f3a705b6ff8837acecae5c7c965910d77a0a` |
| All executable tests | 93 | `147a2b991abf864041deb89c60c2fe42c42d0c6025dd1dee5d229d51e2e8f721` |
| Pilot Python | 38 | `f40c2218f998af1bec859e7e73a85e175fb7eac0b9c68d70d53728f7c019eed0` |

Documentation closing gate ผ่าน 21 เอกสาร, 1,708 local links/anchors, 15 Mermaid flowcharts / 210 edges แบบ static และ README shell syntax 3 blocks. README Python examples 3 และ native PARTIAL ทั้ง 2 orders ผ่าน. Mermaid render ยัง NOT_TESTED.

**สถานะการส่งมอบ** · Audit ครบ 48 Frozen และ 81 Broad non-PASS methods. Runtime readiness ยัง `FOUNDATION_RUNTIME_REPAIR_NEEDS_REVISION` จาก regression และ unresolved compatibility ที่ยืนยันไว้. TASK-022 คง unchecked. หยุดรอ Owner และ ChatGPT ตรวจอิสระ. [Development History](../DESIGN.md#h-156--featv01-contextual-conversation--task-022f-post-repair-regression-attribution--compatibility-audit)
