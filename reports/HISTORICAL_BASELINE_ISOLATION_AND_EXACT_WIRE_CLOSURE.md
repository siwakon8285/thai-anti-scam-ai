# TASK-022B · Historical Baseline Isolation and Exact Wire Closure

**Audit และ Exact Wire Proposal · พร้อมส่ง Owner และ ChatGPT ตรวจอิสระ**

## 1. Executive Summary

**Historical · HISTORICAL_BASELINE_NOT_REPRODUCIBLE.** ใน workspace พบ Runtime, Resources และ Frozen S2 ที่ byte hashes ตรงกับหลักฐาน TASK-022A แต่ไม่พบ Owner-designated reference root/artifact ที่แยกจาก working checkout. รัน Frozen จาก checkout นี้ใน process ใหม่ผ่าน 91/91 methods และ 402/402 subtests ทั้งสองครั้ง. ผลนี้ยืนยัน replay และขอบ import/write isolation ของ checkout ปัจจุบัน. สถานะ historical reference execution ยังติด dependency ของ reference artifact. [หลักฐานก่อนหน้า](thai-pilot-022a-frozen-s2-compatibility-adjudication.md) · [Isolation Verification](#4-isolation-verification)

**Normative · FAIL บน Runtime ปัจจุบัน.** P0-F02 เป็นสัญญาความปลอดภัยสำหรับ Runtime ใหม่ตามมติ Owner. รันเทสต์เดิมยืนยัน 6 Behavioral RED ของ F02 และ 4 RED ของ SAP-K02. Exact same-object B1 probe ยืนยันว่า Frozen ต้องได้ assessment proof ขณะที่ F02 ต้องไม่มี proof. ข้อเสนอแยก S/R/B/C, Snapshot Provenance และ Publication Decision เป็นคนละผลตรวจ พร้อม Matrix 18 cases. Strict implementation และ compatibility หลังแก้เป็น NOT_TESTED. [Compatibility Matrix](#9-compatibility-matrix) · [Test Matrix](#10-test-matrix)

## 2. Architecture และ Mermaid

ตรวจ AGENTS, README, DESIGN ล่าสุดถึง H-151, Frozen S2, TASK-022A mapping และ Snapshot Authority Contract. Runtime เลือก KnowledgeBase ก่อนออก lattice. Compiler-issued entries, scope ของ Grammar และ TextView มาบรรจบใน reading. Current B1/Planner ตรวจ exact owner และ evidence ตามที่มีใน wire. [Development History H-151](../DESIGN.md#h-151--featv01-contextual-conversation--task-022a-frozen-s2-compatibility-adjudication) · [Current analyzer](../experiments/thai_pilot/__init__.py#L289) · [Snapshot Authority Contract](../docs/thai-pilot-snapshot-authority-contract.md)

**Implemented and integrated · Experimental Pilot ที่ตรวจจริง**

```mermaid
flowchart LR
    Resource["Resources · JSONL และ graph inputs"] --> Compiler["Compiler plus Overlay · KnowledgeBase และ indexes"]
    Compiler --> Lattice["Lexical Lattice · ออก Lexeme และ Evidence"]
    Text["TextView · RAW, NFC และ origins"] --> Lattice
    Compiler --> Grammar["Grammar · valency และ construction"]
    Lattice --> Grammar
    Grammar --> Owner["Analysis registration · CandidateOwner, view และ turn"]
    Owner --> Check["B1 · combined AssessmentProof หรือ reason"]
    Check --> Arb["Arbitration and SourceSelection · exact projection"]
    Arb --> Plan["Planner · re-admit selected proof"]
    Plan -->|exact Frame ที่ scope ปัจจุบันรับ| Render["Realizer · ถ้อยคำ"]
```

**Proposed · Normative Exact Wire**

```mermaid
flowchart LR
    Compiler["Compiler · finalize Graph และ permission indexes"] --> Graph["Snapshot Authority · identity และ fingerprint"]
    Graph --> Origin["AnalysisOrigin · trusted issuer, view, turn และ session"]
    Origin --> Owner["Candidate registration · exact issued records"]
    Owner --> Admit["B1 typed report · Provenance, S, R, B และ C"]
    Admit -->|eligible claims| Select["Arbitration and SourceSelection · exact selected scope"]
    Select --> Gate["Publication Gate · ตรวจ dependency และ freshness"]
    Gate -->|accepted grant และ exact Frame| Render["Realizer · ประกอบคำตอบ"]
    Gate -->|required proof ไม่ผ่าน| Abstain["Planner ABSTAIN · คง verdict และ valid proofs"]
    Admit --> Diag["Diagnostic Wire · serialize สถานะและเหตุ"]
```

## 3. Historical Baseline Identity

Baseline Identity ที่ใช้รับรอง **Historical Reference** ต้อง bind inventory ที่ Owner ระบุ, runtime/config/fixtures, resource bytes, Frozen IDs/expected results, harness, interpreter/runtime environment และ canonical manifest. ข้อมูลก่อนเริ่มรันต้องรวม path relative to approved root, file type, mode, SHA-256 ของ regular files และ target exact ของ symlink ที่อนุญาต. ตรวจ target บน root เดิมก่อนยอมให้ import. Base แบบ hash-matched แต่เขียนทับได้เป็นหลักฐานคนละชั้นกับ read-only reference execution.

| องค์ประกอบ | สิ่งที่ตรวจได้รอบนี้ |
| --- | --- |
| Runtime / Resources | 60 source files และ 28 Knowledge Resources/metadata ตรง SHA-256 และ mode จาก inventory TASK-022A ที่ใช้เทียบ. Source ที่ใช้จริงในการ replay โหลดผ่าน source loader ที่ตรวจ SHA-256 ต่อการ import. |
| Frozen / Fixtures / Expected Results | Frozen docs 4 ไฟล์และ executable modules 9 ไฟล์. Frozen 91 IDs, fixtures, assertions และ expected results อยู่ในไฟล์เดิม. Supporting project file นอกกลุ่มที่ตรวจพบใน replay คือ `tests/__init__.py`. |
| Harness | Inline read-only Python probe ใช้ `unittest.loadTestsFromNames` กับ Frozen S2 9 modules ตาม inventory. นับ methods กับ subtests แยก. คำสั่งใช้ `env -i TZ=UTC LC_ALL=C /opt/homebrew/opt/python@3.14/bin/python3.14 -I -B -S -X utf8 -` จาก workspace root. Harness hash และ flag digests อยู่ใน Appendix. |
| Interpreter และ environment | CPython 3.14.8, Clang 21.0.0, Darwin kernel 27.2.0 arm64, Unicode 16.0.0. Isolated, safe path, no site/user site, no optimization, no project bytecode, UTF-8 mode. TZ UTC และ LC_ALL C. ไม่มี PYTHONPATH, PYTHONHOME หรือ PYTHONHASHSEED. Hash randomization เปิดและทวนผลสอง fresh processes. |
| Runtime flags | Graph/ablation profiles, external vocabulary/semantics, response refinement, composition, recovery, Budget และ turn mode มาจาก unchanged callers ใน test files. Trace จับทั้ง requested flags/budget และ effective profile/snapshot choices. ไม่มี global override ของ graph profile. |
| Reference location | ตรวจ workspace tree ที่ได้รับอนุญาตและ source references ของ TASK-022A แล้วไม่พบ approved artifact/manifest path แยกต่างหาก. `reports/baseline-v0.1.json` มี metrics/dataset/evaluation metadata. ค่าเหล่านั้นใช้เป็น evaluation evidence. |

Appendix เก็บ **current-checkout evidence identity** และ per-file manifest ครบ 102 paths เพื่อยืนยันสิ่งที่รันจริง. ไม่ได้ออก Historical Reference Identity สำหรับ runtime artifact ที่ยังไม่มีหลักฐาน. OS-level read-only mount, interpreter distribution archive และการควบคุมไฟล์จาก process ภายนอกยัง NOT_TESTED.

## 4. Isolation Verification

| ขอบ | ผลของ current-checkout probe | ข้อจำกัดของ Historical Reference |
| --- | --- | --- |
| Import | ใช้ fresh interpreter 2 processes พร้อม curated project finder. Project source 64 modules ต้อง resolve ใน root, อ่าน .py โดยตรงและตรวจ SHA/mode ก่อน execute. Synthetic external module spec ตก `FOREIGN_PROJECT_ORIGIN` ก่อนอ่าน target. | Real candidate/reference roots คู่กันยัง BLOCKED_DEPENDENCY. |
| Resources / snapshot | ตรวจ runtime reads 91 paths กับ manifest และตรวจซ้ำ SHA/mode หลังรัน. Tracer เห็น 16 lattice snapshot instances กับ 12 distinct Resource Digests ต่อ process. จำนวนเท่ากันสองรอบ. | Resource digest เป็นหลักฐาน configuration ของ replay. Strict Graph Fingerprint/finalized Snapshot Identity ยังไม่มีใน Runtime. |
| Cache / session | Process ใหม่เริ่มโดยไม่มี project imports. พบ ClauseCache 238 และ AnalysisOrigin 347 instances แยกในแต่ละ run. Cache/session tests เดิมผ่านตามขอบใน Regression. | การ isolation ระหว่าง processes ยังไม่พิสูจน์ strict cross-snapshot reuse ที่ direct Grammar seam. พบ stale positive และ stale empty ใน current seam probe. |
| Files / fixtures | Audit hook กัน writes, subprocess, network และ protected paths ใน process. ทดลอง write-open แบบไม่มี create แล้วถูกกัน. ไม่มี unexpected guard hit ในสองรอบที่สำเร็จ. Manifest ก่อนและหลังตรง. | การกัน process ภายนอกแก้ไฟล์ระหว่าง read/verify ต้องใช้ Owner-controlled read-only reference. ยังไม่ได้ทดสอบ hermetic mount หรือ candidate ที่มี path ซ้อนจริง. |

ตั้ง status ให้ไม่ปะปนผล. **HISTORICAL_COMPATIBILITY_PASS** ใช้เมื่อตรวจ approved reference identity/isolation ผ่านและ Frozen ทั้งชุดผ่าน. **HISTORICAL_COMPATIBILITY_FAIL** ใช้เมื่อ reference identity ผ่านแต่ Frozen ล้มเหลว. **HISTORICAL_BASELINE_NOT_REPRODUCIBLE** ใช้เมื่อ verified reference artifact หรือ identity dependency ขาด. **NOT_TESTED** ใช้เมื่อยังไม่ได้รัน reference ที่พร้อมแล้ว. รอบนี้เป็นสถานะที่สาม. ผล current replay รายงาน PASS แยกจาก Historical status.

## 5. Frozen S2 Mapping

เทียบ AST และ source links ของ 91 executable methods กับ mapping H-151. Current checkout รันครอบทุก Test ID สองรอบใน isolated probe และรัน trace เพื่อ verify exact same-object witness. คง Frozen 13 ไฟล์ทุกไบต์. Scope ของ 14 conflict methods คือ current typed bare-fragment fixture. Prior ledger บันทึก 77 accepted B1 และ 36 assessment Realizer calls ใน scope นั้น. Q2 เป็น compiler/lattice provenance positive control ทั้งห้า slots กับ exact Frame handoff. Current capture ยังไม่ส่ง snapshot binding เข้า B1. [91 methods](thai-pilot-022a-frozen-s2-compatibility-mapping.md#trace-ทั้ง-91-methods) · [14 exact methods](thai-pilot-022a-frozen-s2-compatibility-mapping.md#exact-replay-ของ-14-conflict-methods) · [Q2](../tests/test_thai_pilot_q2_provenance.py)

F01 ใช้ coordinate oracle และยืนยัน full RAW/NFC spans ของ fixture โดยไม่อ้าง semantic permission. F02 เป็น normative denial ใน bare THEME/ORIGIN. F03 เป็น licensed test-resource control แยก. S2-N06 overlap รักษา Frozen `CLARIFY*` กับไม่มี admissions บน historical input ที่ unknown ทับ assessment. Proposed assertion ที่พึ่ง B/C ที่ตกต้องงด assertion และให้ ABSTAIN ใน attempted assertion route. Safe clarification เป็น nonassertive route ที่มีเงื่อนไขแยกตาม dependency. [F01–F03](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L19) · [Overlap oracle](../tests/test_thai_pilot_r36_s2_phase1.py#L547)

## 6. S/R/B/C Exact Wire

**Proposed typed semantics.** ใช้ tagged result ต่อ check. รูปด้านล่างกำหนด field/meaning ของ contract เพื่อทดสอบ โดยยังไม่กำหนด Python class names ที่ Runtime ต้องเลือก.

```text
Check<T> =
    ACCEPTED      { witness: T }
  | REJECTED      { reason, at }
  | MISSING       { required, at }
  | NOT_EVALUATED { blocked_by | not_requested }
  | NOT_APPLICABLE { route_reason }

AdmissionReport {
    phase: PREFLIGHT | SELECTED,
    subject: exact candidate and optional exact proposed frame/claim,
    provenance: Check<SnapshotEnvelope>,
    S: Check<AssessmentWitness>,
    R: {
        checks: ordered records { claim_key, result: Check<RoleWitness> },
        dependency: Check<exact required role witness keys>
    },
    B: Check<BoundaryWitness>,
    C: Check<SourceCoverageWitness>
}

PublicationDecision {
    analysis_verdict, selected_projection, claim_dependencies,
    report_refs, result: Check<PublicationGrant>
}
```

`ACCEPTED` ต้องมี typed witness จริง. `REJECTED` หมายถึงตรวจสิ่งที่ยื่นแล้วไม่ผ่าน เช่น foreign owner, unlicensed role, moved cue หรือ component transposition. `MISSING` หมายถึง check ถูกเรียกใช้แต่ input ที่จำเป็นไม่มา เช่น no owner/snapshot, no required Relation. `NOT_EVALUATED` หมายถึงยังไม่ได้รัน verifier และบอก dependency ที่ block หรือ scope ที่ยังไม่ขอ. `NOT_APPLICABLE` ใช้เมื่อ route หรือ claim ไม่มี dependency นั้นจริง. Phase PREFLIGHT ยังไม่มีผล selected publication. Verdict และ grant จึงอยู่ใน PublicationDecision หลังเลือก scope. เหตุผลต้องมี code, validator stage และ reference ของ scope/slot ที่ตรวจได้. ห้าม reason ของ check หนึ่งแทนผล check อื่น.

| Check | ตัวอย่าง reason codes ที่ต้องแยกได้ |
| --- | --- |
| Provenance | `SNAPSHOT_BINDING_MISSING`, `FOREIGN_SNAPSHOT`, `GRAPH_FINGERPRINT_MISMATCH`, `FOREIGN_ANALYSIS`, `FOREIGN_OWNER`, `STALE_TURN`. |
| S | `ASSESSMENT_SLOT_MISSING`, `FOREIGN_ASSESSMENT_EVIDENCE`, `INVALID_ASSESSMENT_SCOPE`, `POLARITY_MISMATCH`. |
| R | `PREDICATE_WITNESS_MISSING`, `ARGUMENT_WITNESS_MISSING`, `ROLE_NOT_LICENSED`, `OUTSIDE_CONSTRUCTION`. |
| B | `BOUNDARY_WITNESS_MISSING`, `FOREIGN_RELATION`, `INVALID_BOUNDARY_POSITION`, `BOUNDARY_OVERLAPS_OPERAND`. |
| C | `COVERAGE_LEDGER_MISSING`, `SOURCE_GAP`, `SOURCE_CLASSIFICATION_CONFLICT`, `INVALID_COMPONENT_ORIGIN`. |
| Publication | `REQUIRED_CHECK_DENIED`, `SELECTION_CHANGED`, `UNSAFE_FRAME_COMPOSITION`. อ้าง check ที่เป็นต้นเหตุโดยคง state เดิมแยกไว้. |

สำหรับ R ให้มี record ต่อ proposed role และต่อ required role ที่ Planner จะใช้ แม้ required reference จะหาย. `R.dependency` ใช้ NOT_APPLICABLE สำหรับ claim ที่ไม่พึ่ง fragment role และใช้ ACCEPTED เมื่อทุก required role มี accepted witness ที่ resolve ได้จริง. Role ที่ Candidate เสนอและถูกปฏิเสธยังคง REJECTED ใน ledger ของมัน. ห้ามแปลง REJECTED เป็น NOT_APPLICABLE เพื่อเพิ่มสิทธิ์. แสดงผลของแต่ละ check ได้แม้ checks อื่นตก. เมื่อ Provenance ไม่ผ่านจน verifier ที่พึ่ง authority ทำงานไม่ได้ ให้ใช้ NOT_EVALUATED พร้อม blocked_by. สามารถเก็บ local structural/lexical observations ได้ตาม scope แต่สถาปนา accepted S จาก observations เหล่านั้นไม่ได้.

| Proof | Exact witness และข้อกำหนด |
| --- | --- |
| **S · Assessment Semantic Proof** | Exact Frame, own clause/Acts, ordered lexical edges, subject/actor, predicate/construction, sense และ internal semantic role, NEG/polarity, attribution, scope/modality. ผูก Candidate/Analysis กับ exact issued Snapshot Envelope. R ของ fragment อื่นไม่ใช่ prerequisite ของ local S. ข้อสรุปที่อ้าง fragment เป็น assessed target มี R dependency แยก. |
| **R · Fragment Role Authority** | Exact owner, fragment Reference/position, predicate edge, construction, valency/complement record และ ancestry จาก effective snapshot, argument slice กับ nested own lexical evidence. Predicate edge ยืนยัน license ส่วน argument evidence ยืนยัน operand ที่ตำแหน่งของมัน. Equal-valued Entry, borrowed Relation และชื่อ Role ไม่อนุญาต slot. R ที่ตกไม่ทำให้ S ที่ครบอยู่แล้วตกตาม. |
| **B · Independent Boundary** | Exact boundary cue/Relation, two endpoint Acts/fragment scope, clause scope และ grammar license ออกโดย owner เดียวกัน. Cue อยู่ขอบจริงและไม่ทับ unknown operand. ห้ามย้าย cue หรือใช้ cue/endpoint ของ peer. อนุญาต source-only endpoint เมื่อมี grammar/source witness จริงและพิสูจน์ isolation ได้. |
| **C · Source Coverage** | Ledger ของ exact original RAW/NFC TextView ทั้งข้อความ. Partition leaf types เป็น lexical evidence, cue/boundary, layout/neutral punctuation และ unknown/opaque content. รวม leading layout, gaps, text outside Acts, lexical tail และ unknown/fragment spans. Validate ordered per-component RAW origins, canonical reorder, repeated occurrences และ shared RAW groups จาก source จริง. Bounds/union/length ไม่พอ. Natural UNAVAILABLE ของ split shared group ต่างจาก forged origin. คง closed group ที่ classify ได้และงด claim ที่ต้องใช้ส่วนที่แยกไม่ได้. OOV ยังเป็น content ครบ. |

### Serialization และ Deserialization

Runtime proof/grant เป็น in-memory authority ที่ resolve จาก registry ของ invocation เดิม. Proposed diagnostic JSON schema `thai-pilot/exact-wire-diagnostic/v1` ใช้ envelope `schema, phase, subject, checks, analysis_verdict, publication`. `checks` มี `provenance, S, R, B, C` และ R เป็น ordered keyed checks. Serialize status, stable reason codes, redacted scope refs และ provenance digests ที่อนุญาต. Exact object refs, tokens, private raw text และ grant ไม่ออกจาก live registry. Phase ที่ยังไม่มี verdict/publication ใช้ null ในสอง field นั้น.

Decode ตรวจ UTF-8, version, field/type/tag ที่อนุญาต, dependency scope, duplicate keys, unique R claim keys และเหตุที่ required สำหรับแต่ละ state. Invalid envelope ถูกปฏิเสธที่ decoder. Valid envelope คืน diagnostic records เท่านั้น. การ encode/decode คง statuses/reasons/ordered roles และไม่คืน CandidateOwner, S/R/B/C authority หรือ PublicationGrant. การ replay ต้องเริ่มจาก trusted ingress และออก proof ใหม่. Existing Frozen `interactive._json` ใช้ schema เดิม. Current probe ยืนยันว่า JSON ตัด `_sources` และ `_assessments` และมี Plan keys เดิมหกตัว. Proposed typed diagnostic codec ยัง NOT_TESTED. [Current serializer](../experiments/thai_pilot/interactive.py#L33) · [Frozen JSON oracle](../tests/test_thai_pilot_r36_s2_phase1.py#L318)

## 7. Snapshot Authority Chain

| ค่า | Authority ที่ต้องถือ |
| --- | --- |
| **Resource Digest** | Hash ของ source bundle สำหรับอธิบาย source revision. Overlay อาจทำ permission ต่างโดย digest เท่ากัน. |
| **Canonical Graph Fingerprint** | SHA-256 จาก deterministic UTF-8 manifest ของ finalized graph หลังรวม overlays, effective permissions, entries, valency, construction precedence และ semantic policies. ใช้อธิบาย content agreement. Recompile effective graph เดิมยังมี fingerprint เดิมได้. |
| **Snapshot Identity** | Immutable instance handle ที่ trusted finalizer ออกหลัง validate graph/manifest. Registry bind handle กับ exact graph, fingerprint และ issuer. Instance ใหม่มี identity ใหม่แม้ content เท่ากันหรือบาง Entries แชร์ object. |

Compiler → Graph finalization → AnalysisOrigin ต้อง bind exact issued handle, Graph Fingerprint, schema/policy, invocation, Session/Turn และ TextView. Live `SnapshotEnvelope` ถือ compiler issuer reference, exact snapshot handle, fingerprint, resource digest สำหรับ diagnostics, AnalysisOrigin, exact CandidateOwner และ issuance/path references ที่ตรวจแล้ว. CandidateOwner resolve exact issued lexical/argument/predicate/cue/derived records ใน scope เดิม. ที่ B1 ตรวจ envelope และ permission ต่อ claim. ที่ Planner/Realizer handoff ทวน current selected owner, scope, Analysis และ Turn. Metadata, serialized diagnostics หรือ Entry equality ไม่สามารถ mint authority ย้อนหลัง. Session reset หรือ snapshot switch ใช้ invocation และ proof ใหม่. Historical diagnostics ยังคงชี้ snapshot ที่ใช้ตอนวิเคราะห์. [Graph fingerprint definition](../docs/thai-pilot-snapshot-authority-contract.md#canonical-graph-fingerprint) · [Origin source](../experiments/thai_pilot/source_binding.py#L13) · [Compiler and overlay](../experiments/thai_pilot/knowledge.py#L488) · [Overlay](../experiments/thai_pilot/knowledge_r15.py#L62)

## 8. Admission และ Publication Policy

1. **Registration / B1 PREFLIGHT** ตรวจ issuance, owner, required proof scopes และ C ก่อนให้ semantic claims แข่ง. Candidate ที่ Coverage ขาด, foreign provenance หรือใช้ R ที่ไม่มีสิทธิ์ไม่มีสิทธิ์ชนะด้วย Unknown ที่สั้นกว่า. Keep valid local evidence สำหรับ diagnostics. Opaque reading ที่จะ publish ต้องมาจาก trusted grammar path ของตัวเอง.
2. **Arbitration / SourceSelection** ใช้เฉพาะ authorized claims และ exact selected owners. AB/BA ห้ามโยก evidence จาก peer หรือกลบ licensed ambiguity. Shared PARTIAL เก็บ per-owner proofs และ retain exact projection. Valid peer ยังแข่งได้เมื่อ invalid peer ตก.
3. **Planner / SELECTED** independent assertion ต้องมี Provenance+S+B+C และ R เพิ่มเฉพาะข้อสรุปที่อ้าง Fragment Role. Direct typed assessment ต้องมี Provenance+S+C และ direct scope/Relation guards. B ที่ไม่จำเป็นใช้ NOT_APPLICABLE. R ตกและ independent assertion มี own S+B+C ครบ ให้เผยแพร่เฉพาะ independent claim. หาก B/C ของ claim ตก ให้ ABSTAIN สำหรับ assertion scope นั้นและเก็บ Analysis Verdict, Unknown และ valid per-frame evidence.
4. **Multi-frame / Realizer** Multi-frame ที่ไม่มี safe composition ทำ ABSTAIN แต่เก็บ per-frame proofs. PublicationGrant ผูก exact owner, frame, selected route/claim, current Turn, basis และ verified witnesses. Gate ออก grant เฉพาะ assertion ที่ผ่าน. Planner เรียก Realizer หนึ่งครั้งต่อ assertion ที่อนุญาตใน Plan โดยส่ง exact Frame ของ live grant. สลับ Frame/owner/turn หรือ reconstruct ด้วยข้อมูลค่าเท่ากันต้องตกก่อนเรียก Realizer. Fallback/nonassertive/preview ใช้ route แยก และ delivery receipt ยืนยันการส่งโดยไม่ออก assertion proof.
5. **Cache** native cold/warm ใน Analysis เดียวคง valid hits, semantics และ owned edges. Cache scope ผูก origin/turn/session, Snapshot Identity/fingerprint, exact lexical path และ parent policy. Key mismatch ป้องกัน stale positive และ stale empty. Abstract syntax ที่จะ reuse ข้าม scope ต้อง rebind current evidence และ authority ก่อน Admission. [Current cache](../experiments/thai_pilot/grammar.py#L1269) · [Proposal S/R/B/C gate](../docs/thai-pilot-independent-proof-contract.md#semantic-admission-and-publication-gate)

## 9. Compatibility Matrix

**CONTRACT_CONFLICT · exact input/context.** RAW=NFC «เขาไม่ดี.ซซซ», `ATTRIBUTE/QUALITY/DIRECT` negative assessment ของบุคคลที่สาม `STATE [0,8)`, period `[8,9)`, `PARTIAL_ARGUMENT [9,12)` และ synthetic THEME Reference. Fixture ถือ exact owner, Frame, cue, Relation และ view จริง. Local compiler Entry membership ยืนยันได้ แต่มิใช่ licensed fragment role หรือ trusted analysis snapshot receipt. Proposal ที่จับได้จาก Frozen direct B1 ถูก replay ด้วย exact objects และ exact selection เดิม. [Frozen direct proposal](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L29) · [P0-F02](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L30)

| Operation | A · Frozen Historical Contract | B · P0-F02 Normative Contract | C · Proposed Exact Wire |
| --- | --- | --- | --- |
| Same intact direct B1 | `ACCEPTED` และ `AssessmentProof` ของ exact owner/frame, own S slots กับ RelationProof แบบเดิม. | `proof is None` สำหรับ bare role path. THEME/ORIGIN ไม่ได้สิทธิ์. | Missing trusted provenance ทำ strict proof checks ที่ต้องใช้ authority เป็น NOT_EVALUATED. อาจเก็บ local observations แต่ไม่มี authorized S/B/C/R หรือ grant ของ proposal นี้. เมื่อทดสอบ R ภายใต้ trusted ingress แล้วไม่มี predicate/argument license ให้ R เป็น REJECTED หรือ MISSING ตามหลักฐาน ไม่อนุมัติ role claim. |
| Same forced PARTIAL handoff | `ACKNOWLEDGE_SCOPED`, owner/Relation basis, exact Frame, Realizer **1**. | คง PARTIAL, `ABSTAIN`, basis ว่าง, rejected admission และ Realizer **0**. | คง PARTIAL/Unknown. PublicationDecision ไม่ ACCEPTED, `ABSTAIN` และ Realizer **0**. Retain only verified local proof ใน variants ที่มี trusted S จริง. |
| Intake permutations | Frozen intact controls ต้อง preserve selected owner/eligible reading ตาม exact fixtures. | Bare THEME/ORIGIN ทั้ง AB/BA ต้อง `UNSUPPORTED/COMPLETE`, ไม่มี eligible candidates. | Preflight กรอง untrusted owner/claims และ B/C ที่ไม่ผ่านก่อน rank. ไม่มี identical authorized native input มาทดแทน. |
| Geometry และ native controls | Frozen coordinate `[9,12)` คง. Native licensed positives ใช้ scope ตาม original tests. | F01 coordinates และ F03 licensed positives แยกจาก F02. | Source-only C/geometry เก็บ unknown ได้โดยไร้ R. เฉพาะ trusted role-free/authorized construction ที่พิสูจน์ S+B+C จริงจึง publish independent assessment. |

Same-object probe คืน `ACCEPTED` ตาม Frozen และ P0 helper ปฏิเสธ returned payload เดียวกัน. ชื่อ field ใหม่หรือการเพิ่ม local S diagnostics ไม่เปลี่ยน observed conflict. F02 ยังคง oracle `proof is None` เดิม. หาก Runtime ใหม่จะมี compatibility result surface สำหรับ oracle นี้ ต้องสะท้อน combined admission/denial ที่ operation เดิมโดย truthful mapping ซึ่งใช้กับทุก input. การเก็บ staged proofs ภายในต้องแสดงผ่าน typed checks. Frozen archive ยังใช้ original wire และ Expected Results เดิม. Owner decisions แยก acceptance lanes แล้ว ส่วน reference artifact และ future implementation ยังเป็น prerequisites. [Exact replay](thai-pilot-022a-frozen-s2-compatibility-mapping.md#exact-replay-ของ-14-conflict-methods)

## 10. Test Matrix

ทุก B-01–B-18 เป็น design oracles ก่อน implementation. Notation calls นับ assessment Realizer ต่อ operation. `N/A` ใช้กับ compile, cache หรือ decode seam ที่ไม่มี Planner และ no assertion. Native positive ใช้ actual compiler/lattice/grammar ถ้ามี semantic permission. Synthetic controls ใช้แทนได้เฉพาะ negative/structure checks และแยก provenance. Historical IDs และ executable tests เดิมคงไว้.

| ID / Input | Setup และ Authority | Expected Wire | Expected Verdict / Plan / Realizer count | Negative Control | Regression Risk |
| --- | --- | --- | --- | --- | --- |
| B-01 · Historical isolation · Frozen 9 modules | Owner-pinned artifact, readonly root, verified path/file/mode/target SHA, isolated interpreter/cache/session. | Approved identity verified before loading and matching module origins. | Historical PASS/FAIL จาก Frozen 91 ตาม suite. ไม่มี reference รอบนี้ BLOCKED_DEPENDENCY และไม่ออก Historical PASS. | External import path, symlink escape, resource/mode/fixture mismatch หรือ write attempt ต้องถูกกันก่อนยอมรับผล. | Labelled root แต่ใช้ candidate bytes หรือคนละ knowledge. |
| B-02 · Exact Wire codec · valid diagnostic v1 | Round-trip redacted Envelope ที่มี Provenance และ S/R/B/C states ต่างกัน. Diagnostic data only. | Decode ได้ records และ reasons เท่าเดิม. ไม่มี live owner/proof/grant. | Artifact codec N/A. ถ้าเอา decoded record มา forced handoff ให้ reject authority, คง verdict, ABSTAIN/0. | Duplicate keys, unknown schema/tag, injected owner token หรือ accepted check ที่ shape ไม่ครบ. | Trust escalation จาก serialized metadata. |
| B-03 · S/R/B/C independence · licensed/opaque independent pair | One exact selected claim with trusted issuer, then fault each dependency individually. | Pos S+B+C accepted with R N/A for independent focus. Denied R ของ dependent claim คงผล และ S อยู่. Missing B/C ให้ typed reason. | Valid scope ACK/1. Dependent R fail 0 สำหรับ claim นั้น. B/C fail คง PARTIAL/ABSTAIN/0. | Foreign provenance หรือ S predicate invalid ต้องไม่คืน accepted S. Role-free positive ต้องมี own endpoint proof. | ทิ้ง local S หรือออก assertion จาก S อย่างเดียว. |
| B-04 · Snapshot identity/fingerprint · same bundle overlay | WASH → ขัน และ recompile exact effective graph. Finalized issuer traced. | Same digest/different effective graph → distinct fingerprint/identity. Same graph recompile → same fingerprint/new identity. | Compile N/A. Native event verdict canonical allowed/denied. Typed unsafe substitution 0. | Copy fingerprint/identity values หรือใช้ old permission จาก shared Entry แล้ว force admission. | Digest หรือ object identity กลบ changes in valency/overlay. |
| B-05 · Compiler-issued Entry · Q2 analogue | Exact five native or trusted compiler+lattice Entries with original Frame. Q2 historical runs separate. | Pos own edges/Entries/provenance and S slots exact. | Direct SUPPORTED, ACKNOWLEDGE_ENTITY/1 เมื่อ authority ผ่าน. | Equal-valued synthesized Entry, rewrapped edge หรือ Q2 foreign fixture ต้องไม่ออก strict proof/Realizer. | เปลี่ยน exact copula/role/NEG identity หรือ modifier scope. |
| B-06 · Foreign Candidate / Evidence · same-valued competing records | Current Analysis และ peer/foreign Analysis evidence from same/different snapshots. | Foreign owner/Frame/Relation/edge rejected by same scope. Valid owner proof unchanged. | Lawful owner selected AB/BA, positive focus 1. Forced foreign 0. | Re-capture foreign evidence with same text, view values, turn values หรือ identity token. | Peer proof borrowing หรือ registration ปลอม. |
| B-07 · Whole TextView C · OOV รอบ focus | Native licensed fragment + layout/tail test. Mutate one source leaf at a time. | Whole RAW/NFC partition incl UNKNOWN, cue/spacing and text outside Acts. | Valid independent PARTIAL/ACK/1. Invalid C ตกก่อน rank. Forced PARTIAL/ABSTAIN/0. | Delete/shorten unknown, omit lexical tail, gap หรือ modality punctuation. | Candidate ได้คะแนนจาก source ที่หาย. |
| B-08 · RAW component mapping · repeated «ซ» และ nominal | Exact original source witness, per-component origins from normalization. | Valid origins accepted even with same characters. Transposition REJECTED even same union/bounds. | Valid S+B+C focus 1. Invalid dependent assertion ABSTAIN/0. | Swap internal RAW origins of cue/subject/quality/fragment. Forged EXACT/UNAVAILABLE. | Accept aggregate-only proof. |
| B-09 · Canonical reorder · Thai combining order และ U+0344 | Trusted TextView and normalization policy. Compare canonical order, leading RAW trim and shared group. | Legitimate COVERING accepted. Natural split UNAVAILABLE kept distinct. Closed shared group can meet C if scope does not split it. | Independent focus with sufficient witnesses 1. Scope needing invalid split 0. | Retag reordered characters by value; move origins across shared group/boundary. | ทำ valid Thai normalization ใช้งานไม่ได้. |
| B-10 · Partial Understanding · OOV licensed pair | «เขาไม่ดี.ผมไปร้านกาแฟมา» และ reverse, native compiler/Grammar. | Preserve local S, genuine B/C, licensed R for fragment only, unchanged Unknown. | PARTIAL/ACKNOWLEDGE_SCOPED/1 per accepted focus. | Bare unlicensed «ซซซ» supplied as role or moved cue must not authorize assertion. | ทิ้ง independent focus หรือเพิ่มความหมายให้ OOV. |
| B-11 · Shared PARTIAL / permutation · two lawful owners | AB/BA ตรึง projection, same view and own proofs; alternate authorized meanings. | Per-owner S/B/C, R where required. No certificate borrowing. | Same projection semantics and exact Frame/1 for shared. Licensed ambiguity remains AMBIGUOUS/0 when no approved assertion. | Invalid peer or unsupported label cannot win/redirect projection. | Order sensitivity และกลบ ambiguity. |
| B-12 · Multi-frame abstention · two typed assessment clauses | Exact per-Frame evidence and valid owner. Use non-composable coordinated structure. | Both S survive, composition authorization rejected. | SUPPORTED/ABSTAIN/0. | Replace one Frame with foreign equivalent or shift Relation/assessment scope. No joint grant. | Discard valid proof or publish wrong frame. |
| B-13 · Resource-only A/B · valency/complement 2×2 | Runtime fixed. Compile RAM resource variant, same input and both clause orders. | R uses actual current sense/valency or complement record. Old licensed proof immutable. | Licensed PARTIAL/ACK/1; unlicensed native route UNSUPPORTED/0 per existing fixture. | Reissue same-valued Entries under denied graph and try stale role claim. | Rule per word หรือ graph permission leakage. |
| B-14 · Clause Cache cold/warm · same lexical path | Exact snapshot, origin, parent construction and ordered edges. Observe actual hit. | Warm preserves scoped evidence and cached nested Frame. Outer composition may create new Frame as existing contract. | Cache seam N/A. Native selected assessment remains 1 for approved scope. | Equal-valued different path or changed parent/qualifier misses old cache. | ปิด native hits หรือ redirect lexical evidence. |
| B-15 · Cross-Snapshot cache · same/different digest | Allowed/denied policy, reuse attempt in both directions. Current issuer for rebuilt path. | No cross-scope hit for stale positive or stale empty. Rebind proof after allowed evaluation. | Cache seam N/A. Positive native current scope 1. Denied/replayed assertion 0. | Reuse exact path/cache under changed complement/overlay/Analysis. | License leak or denial retained across snapshots. |
| B-16 · Session isolation · new turn/reset/foreign session | Same snapshot allowed in fresh session/attempt, with separate exact invocation/TurnKey. | Current origin accepts own proof. Foreign/stale proof rejected with current guard class. | Current authorized focus 1. Invalid/stale request keeps verdict and Realizer 0. | Same-valued view/turn IDs with foreign invocation or generation. | Stale cache/session claim publication. |
| B-17 · Realizer gate · changed projection after admission | Selected exact Frame, registered owner, all required checks and live grant. | ACCEPTED PublicationDecision carries exact bound frame and dependencies. | Valid scope Realizer 1. Failed B/C, altered Frame or expired grant ABSTAIN/0 while valid proof retained. | Raw Frame, stale grant, foreign plan, equivalent copy or diagnostic JSON rehydrate. | Bypass at serialization/last-mile rendering. |
| B-18 · Frozen mapping · 91 methods, focus 14 and Q2 | Historical runner bound to approved reference and separate normative F01/F02/F03. Evidence shapes documented by Task-022A. | Frozen exact AssessmentProof and reason/basis on historical execution. Normative F02 no combined proof. Q2 issued five slots retained in proper scope. | Frozen historical ACK/1 as specified. F02 forced PARTIAL/ABSTAIN/0; native licensed positives 1. | Run same bare proposal with both oracles and report CONTRACT_CONFLICT. F01 coordinates alone grant no role. | Relabel historical PASS or change fixture/expected output. |

Matrix สถานะ B-01–B-18 เป็น NOT_TESTED สำหรับ Proposed implementation. B-01/B-18 historical reference-run portion เป็น BLOCKED_DEPENDENCY. Executable tests ที่มีอยู่รันตามผลใน Section 11. แยก synthetic fixtures จาก native evidence. Freeze expected outcomes ก่อนแก้ Runtime.

## 11. Regression Evidence

| Classification | Scope | Methods PASS / FAIL / ERROR / SKIP | Subtests PASS / FAIL | Exit |
| --- | --- | --- | --- | ---: |
| Historical Reference | ไม่มี approved separate reference artifact | BLOCKED_DEPENDENCY, 0 executed | — | — |
| Frozen current-checkout replay | 9 modules, 2 fresh guarded processes | 91 / 0 / 0 / 0 ต่อ run | 402 / 0 ต่อ run | 0 |
| Current exact oracle replay | Same-object witness จาก Frozen direct B1 | Current proof admitted และ P0 rejection helper คัดค้าน payload เดียวกัน | — | 0 |
| Normative contract snapshot | F01/F02/F03 | 2 / 1 / 0 / 0 | 11 / 6 | 1 |
| Normative snapshot replay | SAP-K02 foreign head และ denied licensing replay | 0 / 1 / 0 / 0 | 0 / 4 | 1 |
| Resource-only control | SAP-K01 valency/complement A/B | 1 / 0 / 0 / 0 | 8 / 0 | 0 |
| Current preservation controls | CAUSE/REASON_FRAGMENT, question, negation, native ClauseCache และ public partial publication | 5 / 0 / 0 / 0 | 34 / 0 | 0 |
| Current Session / Publication | Session foundation + PublicationRecoveryTests | 20 / 0 / 0 / 0 | 81 / 0 | 0 |
| Synthetic fixture provenance | Q2 compiler/lattice and exact handoff | 3 / 0 / 0 / 0 | 10 / 0 | 0 |

รันด้วย guarded unittest และ in-memory probes. Current public analyzer, Partial/shared PARTIAL, Candidate permutations และ multi-frame รวมใน Frozen replay ที่ passing. No unexpected failures ในแถวที่ rerun สำเร็จ. F02 และ SAP-K02 เป็น known Behavioral RED ที่ rerun. Inline JSON/RAW probe ผ่านส่วนตรวจข้อมูลปัจจุบันและ process เดียวกับ SAP-K02 คืน Exit 1 จาก normative test. Same-digest cache negative เป็น exploratory probe Exit 0 เพราะยืนยัน stale-behavior witness ที่คาดไว้. รอบตั้งเครื่องมือแรกใช้ `platform.platform()` ใน traceback metadata และ guard กัน subprocess path. แก้เฉพาะเครื่องมือ RAM ให้ใช้ `os.uname()` แล้วรันใหม่ครบ. Harness error สองครั้งนั้นแยกจาก Test ERROR.

Native resource-only ใช้ Runtime เดิมและเปลี่ยน source license ที่ compile ใน RAM. ข้อเสนอจึงผูก predicate/argument กับ evidence และ effective slot rules โดยไม่ขึ้นกับคำเฉพาะ. ผล CAUSE/REASON_FRAGMENT, Question และ Negation เป็น current preservation controls. Strict future wire, generalization นอกชุดที่ตรวจ, Owner Full Suite, Linux/Windows, Remote CI, performance/concurrency, Held-out และ Human Evaluation เป็น NOT_TESTED. [CAUSE/REASON oracle](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L418) · [Question oracle](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L555) · [Resource tests](../tests/thai_pilot_semantic_admission_audit.py#L177)

## 12. Root Cause Mapping

| Root cause | Evidence | Contract closure proposal |
| --- | --- | --- |
| No verified independent historical reference | H-151 เสนอ archive lane, workspace มี validated current bytes และ replay reports. Folder/version ไม่มี issuer. | Owner-pinned isolated source/resource/interpreter manifest. Separate Historical status. |
| Combined proof ถูกใช้แทน assurance ทุกชั้น | Current B1 สร้าง AssessmentAdmission(reason, proof), proof มี owner, frame, clause, relations และ slots. | Typed Provenance,S,R,B,C reports และ per-claim publication decision. |
| Snapshot provenance หลุดหลัง Grammar | Origin(view, turn), compiler digest ก่อน overlay, exact Entries อาจ share across KnowledgeBase. | Finalized Envelope + issuer/ownership validation จาก Analysis ถึง Realizer. |
| Coverage และ Unicode proof ใช้ aggregate | Per-operand RAW span comparison ไม่เห็น transposition ที่คง union/bounds. | Validate whole-source C และ recompute per-component origins จาก root TextView. |
| Unsupported Role มีผลต่อ selection | Current semantic key รวม References และ B1 ยังเพียงตรวจ Role geometry. | Filter authorized role/claim dependencies ก่อน grouping. Preserve local S and lawful independent reading. |
| Clause cache seam ไม่มี scope ครบ | Native allocates per analysis แต่ reuse same cache/path cross snapshots คืน stale positive และ empty. | Scope cache ด้วย origin, graph authority, ordered edges และ parent policy. |
| Realizer input ไม่มี exact grant | Current assessment_clause รับ Frame, Planner ใช้ combined proof แล้วส่งต่อ Frame. | Planner-authorized exact Frame handoff ภายใต้ live grant. Diagnostics ไม่ serialize authority. |

## 13. Remaining Risks

- Historical read-only reference mounting และ candidate/reference side-by-side run ยัง BLOCKED_DEPENDENCY. SHA และ isolated process ของ current checkout ใช้เป็น audit evidence ตามขอบ.
- Typed codec, strict Snapshot issuer and Graph Fingerprint, full C/RAW updates, native role-free segmentation และ last-mile PublicationGrant ยัง NOT_TESTED. Current positive controls แยกจาก future acceptance.
- Scope ของ partial B ผ่านได้ต่อเมื่อ Grammar แยก endpoint จริง. จุดหรือ OOV อย่างเดียวให้สิทธิ์ไม่ได้. Unicode shared group ต้องรักษา closure และห้ามฉีกเพื่อให้ extraction ดู exact.
- Candidate/cache reuse ข้าม invocation หรือ snapshot ต้องตรวจ reissue/rebinding. Current cache negative ยืนยันว่าการ reuse exact edges อย่างเดียวไม่ปลอดภัย.
- Frozen 91 outputs ยังอ้างถึง historical route. Exact same-input conflict คงอยู่หากนำสอง suites มานับเป็น same-run acceptance.

## 14. Owner Decision Required

1. ระบุ approved reference artifact/root ที่ตรวจ bytes และ import origins ได้ โดย Owner ออก baseline identity และยืนยัน runtime/config/interpreter ที่ต้องใช้. เมื่อพร้อมให้ rerun lane นี้เพื่อได้ Historical status จริง.
2. ตรวจรับ typed S/R/B/C status/diagnostic schema และ boundary ของ PublicationGrant. Review ว่าการ map original F02 combined denial observable อยู่ใน route ทั่วไปและไม่ใช้ test-specific bypass.
3. ยืนยัน separation ของ Frozen Historical กับ P0-F02 normative reporting ตามมติ. คงทั้งสอง oracle เดิมและตรวจ matching trusted native positives ก่อนอนุมัติ Runtime ในรอบแยก.

## 15. SHA-256 และ Change Integrity

เทียบ manifest ของพาธที่อนุญาต 358 รายการก่อนงานและ 359 รายการหลังงาน. protected files 357 รายการตรงกันตาม path, mode, SHA-256 และ symlink target. เพิ่มรายงานนี้หนึ่งไฟล์. `DESIGN.md` เพิ่มเฉพาะ progress link กับ H-152, และเมื่อนำสองส่วนออกใน RAM ได้ SHA-256 ก่อนงานตรงกัน. Replay inventory 102 paths ตรงทุกไบต์และเทียบ H-151 ได้. Protected files ใช้ mode `0644` และไม่มี symlink ใน inventory. Mode/target ของ interpreter อยู่ใน Appendix. Integrity check Exit 0.

| ขอบตรวจ | จำนวนไฟล์ | Manifest SHA-256 ก่อนและหลัง |
| --- | ---: | --- |
| Frozen S2 docs และ tests | 13 | `ebb067a71bcda8c8c4bbbb81e1d44e23839333fedc24e216d2287c3ad191780d` |
| Runtime | 60 | `1339d363e0d7844ae5ef02b817b427790aa8a92a720993db90481c28ab46048a` |
| Production | 24 | `8197ce94941d87561bacaa3792d8f3a705b6ff8837acecae5c7c965910d77a0a` |
| Knowledge และ metadata | 28 | `d8e30791d3826b0f91dfb688fa5beeffa53368de81f4380009d8f0b8249e6c37` |
| Tests ทั้ง inventory รวม Frozen S1/S2 | 90 | `fe52c9d81800c5dfd6a2bd9556fccaa31a3060c8fe9256efef5cb93c6788ac90` |
| Protected inventory | 357 | `be61685f88c82ea84efa08382a2eca9f531c407d485184b103ad3f119302114e` |

Documentation Consistency ผ่าน 15 เอกสาร, 1,097 local links/anchors, Markdown fences/whitespace, 18 Matrix IDs, 15 numbered sections และ 102 manifest rows. Mermaid static check ผ่าน 12 flowcharts, 165 edges. ทวน status, scope และ arrows เทียบกับ Runtime หรือ Proposed Contract ตามป้าย. `bash -n` ผ่าน 3 README blocks. README Python examples 3 และ native PARTIAL สอง clause orders ผ่าน. Static checker และ smoke Exit 0. Mermaid rendered view ยัง NOT_TESTED.

TASK-022 คง unchecked. งานหยุดที่ Audit และ Exact Wire Proposal.

## Appendix · Current Checkout Evidence Identity

Canonical JSON UTF-8 ใช้ sorted keys, compact separators และคง record/array order ตามที่ capture. Evidence identity bind file map 102 entries, interpreter binary กับ resolved path/link/mode, platform, Unicode, environment/flags, exact harness digest, sorted 91 method IDs, observed project reads, requested/effective profile records และ Resource Digests ที่ lattice ใช้. Scope ของ descriptor คือ CURRENT_CHECKOUT_AUDIT_ONLY. ค่าในตารางเป็นผล SHA-256 ที่ตรวจซ้ำได้จากหลักฐานที่บันทึก และไม่ใช่ Historical Reference ID.

| สิ่งที่ hash | SHA-256 |
| --- | --- |
| Replay evidence identity | `23eb0602d4d650afa441082d359f116ae7ec626bdd5546f096343805323b4875` |
| File inventory 102 paths | `11678f32c2b8e1f48b2704ef3c37507d18ca650cc00cc3419ac36c4e564917e4` |
| Exact inline harness stdin รวม manifest | `54db34ec3efece24eb0aec5a8850b462dbf3d4f4dfd4ed959b6f714d3dad0159` |
| Sorted 91 Test IDs | `3a37cfdc858aeea8c963417006db674eb06459edbcbf3d8383b6923d3dd11092` |
| Requested profiles และ budgets | `aa9f5ebbb5687d87ddb959345863f409cc1f303f7a0f78427f31cc3c192b3657` |
| Effective analysis policy/snapshot trace | `58a0b4c609d10acd7e697ee9de24c58233c908b5f22e641528c7d3832366c5cb` |
| CPython executable bytes | `7ebde552773a4045532637b114d645a313e045ac07b26f5e520bf039f1e34063` |

`sys.executable` คือ `/opt/homebrew/Cellar/python@3.14/3.14.8/bin/python3.14`, symlink target `../Frameworks/Python.framework/Versions/3.14/bin/python3.14` และ resolved executable `/opt/homebrew/Cellar/python@3.14/3.14.8/Frameworks/Python.framework/Versions/3.14/bin/python3.14`, mode `0755`. Project import origin กลับ root จริงของ checkout. File map ประกอบ 60 Runtime, 28 Knowledge, 13 Frozen และ supporting `tests/__init__.py`. Actual project reads 91 paths รวม 54 Runtime, 27 resource และ 10 test source paths. Frozen contract docs อยู่ใน identity แม้ parser ไม่อ่านตอนรัน. ทั้งสอง isolated runs ให้ matching flags, test IDs, paths, resource digests และ trace counts.

Probe นับ `_analyze_request` และ `_analyze` อย่างละ 227 calls ต่อ run. ตารางต่อไปนี้บันทึก argument choices ที่พบ. เครื่องหมาย — หมายถึง None หรือใช้ default resolution ตาม Runtime. Effective table ตรึง actual policy flags และ resource digest ที่ใช้. Resource Digest ในตารางเป็น diagnostic และไม่รับรอง Snapshot Authority.

### Requested Runtime Flags

| profile | graph_profile | external_vocabulary | external_semantics | response_refinements | conversation_foundation | compositional | joint_recovery | knowledge supplied | turn present | Budget | Calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| — | A | on | on | — | on | on | — | off | off | 1 | 2 |
| — | — | on | on | — | — | — | — | off | off | 2 | 7 |
| — | A | off | on | — | on | — | — | off | off | 2 | 37 |
| — | A | on | on | — | on | — | — | on | off | 2 | 2 |
| — | E | on | on | — | on | — | — | on | on | 2 | 6 |
| — | A | on | on | — | on | on | — | off | off | 2 | 22 |
| — | A | on | on | — | on | on | — | on | off | 2 | 41 |
| — | — | on | on | — | on | on | — | off | off | 2 | 108 |
| — | A | on | on | — | on | on | — | off | off | 3 | 2 |

- Budget 1 · `{"max_chars":2048,"max_composition_steps":256,"max_edges":8192,"max_graph_steps":4096,"max_paths":1,"max_reattach":128,"max_semantic_steps":4096,"max_spelling_steps":4096,"max_vocabulary_steps":4096}`
- Budget 2 · `{"max_chars":2048,"max_composition_steps":256,"max_edges":8192,"max_graph_steps":4096,"max_paths":128,"max_reattach":128,"max_semantic_steps":4096,"max_spelling_steps":4096,"max_vocabulary_steps":4096}`
- Budget 3 · `{"max_chars":2048,"max_composition_steps":256,"max_edges":8192,"max_graph_steps":4096,"max_paths":2,"max_reattach":128,"max_semantic_steps":4096,"max_spelling_steps":4096,"max_vocabulary_steps":4096}`

### Effective Runtime Flags

| Resource Digest | overlay | graph search | foundation | compositional | joint | expanded readings | refinements | refined plan | theme alternatives | graph responses | external vocabulary | Calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---: |
| `223b877970e46fd36ba1eeae69c16b4f3c963541472bef5a7d8c67cb3a59bbc4` | on | off | on | on | on | on | on | on | off | off | off | 37 |
| `099421636c316b70487750b3d61bafc0da96ef7c6886382bdab1ba7af908d80c` | off | off | on | on | on | on | on | on | off | off | on | 2 |
| `40b046c67303dcc8fc6c97f7ea1d730ae5db22e965d3fc7d30f255eb76ff8869` | off | off | on | on | on | on | on | on | off | off | on | 12 |
| `665b934aea3157838546679c23e7c498c6ae39a61a53460c35eaf555f51755a4` | off | off | on | on | on | on | on | on | off | off | on | 12 |
| `680b2d638a22097307cfc555d04894088b1911037e7a8b83a4882ccb03d78813` | off | off | on | on | on | on | on | on | off | off | on | 2 |
| `8a816bb50dbe54d30726698e687ba8d131f9ac16535cc92b22bad208226cf3d0` | off | off | on | on | on | on | on | on | off | off | on | 1 |
| `a81b9942172e4f013818b69f7caadafa9fbaf6b7eedb427e3012f67b680a8cc9` | off | off | on | on | on | on | on | on | off | off | on | 2 |
| `b73c4d9a1cfbdd13247383dc2d8df94ecd4aecb7491e50f80bfb762468632ab3` | off | off | on | on | on | on | on | on | off | off | on | 2 |
| `223b877970e46fd36ba1eeae69c16b4f3c963541472bef5a7d8c67cb3a59bbc4` | on | off | on | on | on | on | on | on | off | off | on | 29 |
| `3a53423ed2e024723fb3b51a3bf1b7da41aae723cf7203c5ff221e178ed2e171` | on | off | on | on | on | on | on | on | off | off | on | 2 |
| `5d5019878c1d2b018bdb24c06bcef55afa933b987f6b8f86ba9fa4f04552721a` | on | off | on | on | on | on | on | on | off | off | on | 2 |
| `884ef01fe8a8cfd3e00d4841a92a6bc11a134fb8dbad72f59d74919993ab329b` | on | off | on | on | on | on | on | on | off | off | on | 3 |
| `223b877970e46fd36ba1eeae69c16b4f3c963541472bef5a7d8c67cb3a59bbc4` | on | on | on | on | on | on | on | on | on | on | on | 121 |

Lattice Resource Digests ที่เห็น 12 ค่า. Array นี้เป็น canonical ascending digest order ของ trace.

```text
099421636c316b70487750b3d61bafc0da96ef7c6886382bdab1ba7af908d80c
223b877970e46fd36ba1eeae69c16b4f3c963541472bef5a7d8c67cb3a59bbc4
3a53423ed2e024723fb3b51a3bf1b7da41aae723cf7203c5ff221e178ed2e171
40b046c67303dcc8fc6c97f7ea1d730ae5db22e965d3fc7d30f255eb76ff8869
5d5019878c1d2b018bdb24c06bcef55afa933b987f6b8f86ba9fa4f04552721a
665b934aea3157838546679c23e7c498c6ae39a61a53460c35eaf555f51755a4
680b2d638a22097307cfc555d04894088b1911037e7a8b83a4882ccb03d78813
884ef01fe8a8cfd3e00d4841a92a6bc11a134fb8dbad72f59d74919993ab329b
8a816bb50dbe54d30726698e687ba8d131f9ac16535cc92b22bad208226cf3d0
8a8cc1558704a3536e40d2535aff66e5534affd6a338b18decb67aed26f19ee0
a81b9942172e4f013818b69f7caadafa9fbaf6b7eedb427e3012f67b680a8cc9
b73c4d9a1cfbdd13247383dc2d8df94ecd4aecb7491e50f80bfb762468632ab3
```

### Per-file Manifest

File modes มาจาก lstat ก่อนรัน และตรงกันหลังรัน. ไม่มี symlinks ใน 102 project paths.

| Path | Scope | Mode | SHA-256 | Symlink target |
| --- | --- | --- | --- | --- |
| `docs/thai-pilot-r36-s2-contract.md` | Frozen S2 | `0644` | `b3021e9f5c6d3a08c14051015751410b624a4b3a781ae9d5861161de3eeb4b8a` | — |
| `docs/thai-pilot-r36-s2-grammar-composition-contract.md` | Frozen S2 | `0644` | `442bf2f5783b74064aa670b8cf67177caa539a72ec064fe47101ab69fe43a63d` | — |
| `docs/thai-pilot-r36-s2-grammar-composition-test-matrix.md` | Frozen S2 | `0644` | `80f0ce4b847eec3e1fadeb8613e95aecba885bfe2a8b8276d6defe022003e82c` | — |
| `docs/thai-pilot-r36-s2-test-matrix.md` | Frozen S2 | `0644` | `d57ebdca39d3f1965b2d7b65b96b3b7b3e79247af062f093f6d708eb1fb44fc4` | — |
| `experiments/thai_pilot/__init__.py` | Runtime | `0644` | `e2d3849658b8354a32a159861ce2011c37dfa3bcd5040bbca29b99e33fe24acc` | — |
| `experiments/thai_pilot/__main__.py` | Runtime | `0644` | `5011dd2ee15a64d2799f1224e1d304fbae8a4a4eee543bc962887dbee9ce2f4e` | — |
| `experiments/thai_pilot/answer_knowledge.py` | Runtime | `0644` | `8cf45f9c3b730f317151e68fa5677134bca79ae2a95f78947a239877a4e215ed` | — |
| `experiments/thai_pilot/answer_knowledge_r17.json` | Knowledge | `0644` | `03162c54f22518e41f5d759bb34fbf13af0e2df5c30090f76c9b00c86c0cfbe6` | — |
| `experiments/thai_pilot/assessment_binding.py` | Runtime | `0644` | `74819065af12f5a211c55f598f8972cc6ab038013ad057a3ca119dc57fedd192` | — |
| `experiments/thai_pilot/concept_graph.py` | Runtime | `0644` | `51518a846cf17fd5bce26c8f352f748c25afa762b358da8f71f085cf7423c09b` | — |
| `experiments/thai_pilot/concept_graph_r15.json` | Knowledge | `0644` | `95b1fcb9146fa9e1f1920d82e3e536f8ce46309129786801cf222b90ecfb3251` | — |
| `experiments/thai_pilot/concept_mappings_r14.json` | Knowledge | `0644` | `ba6581c09c04c7bbc357115203b17547e79de6511cbd47f7b681a2830aa32a40` | — |
| `experiments/thai_pilot/concept_mappings_r15.json` | Knowledge | `0644` | `95cd5dcddae8d2e123f27152279d9113b716d0809be97aca37461e5741e8c49f` | — |
| `experiments/thai_pilot/evaluate.py` | Runtime | `0644` | `7305fafebccc60cc77378f62470b3d4f4d4fed90c8c3acaf55d1787deda3f68e` | — |
| `experiments/thai_pilot/experimental_context.py` | Runtime | `0644` | `cbd529d05fd0718ec2b1c3a0b3fd39d9a680a3a3ce021415e468608bb07ebb98` | — |
| `experiments/thai_pilot/features.py` | Runtime | `0644` | `777e6d2d0349b78bbf621c780d3772c4eee28d5cdaac2bf26334b1e923512785` | — |
| `experiments/thai_pilot/grammar.py` | Runtime | `0644` | `045a01388a59cdc8b3ac8f046633216b02a093138460f924c7408433dd6cb83f` | — |
| `experiments/thai_pilot/interactive.py` | Runtime | `0644` | `477193eff663b4f1f9cc17f5de9b3e58e58762a968ebe8244b1ea840b7b47894` | — |
| `experiments/thai_pilot/knowledge.py` | Runtime | `0644` | `d38cec9c837f7c95c9711cefb13810243992d856e5e8d9451f0ce41090919e43` | — |
| `experiments/thai_pilot/knowledge_import.py` | Runtime | `0644` | `f532b54b916744857b9b8bc429a65cf304367950f2939ecdf6f54798758aa607` | — |
| `experiments/thai_pilot/knowledge_r15.py` | Runtime | `0644` | `7b5e26dfacf1383a8c0e7ef7eb353790ade13a789cb9198ab3abc6a131b83fd2` | — |
| `experiments/thai_pilot/knowledge_r17.py` | Runtime | `0644` | `54d36db5fc72baf956aaac14709803cc8939f1e4414dfc8b50325168489b1000` | — |
| `experiments/thai_pilot/lexical_evidence.py` | Runtime | `0644` | `3c065b26fffbcdd61d5f37e83d1bb22618a18354c4d6d5d5a8cb605bcd4a9296` | — |
| `experiments/thai_pilot/lexicon.py` | Runtime | `0644` | `139d4246373f69523f2a2ba06d9c09475eee03f92229ba353ded72984cb8f015` | — |
| `experiments/thai_pilot/memory_language.py` | Runtime | `0644` | `05025bb081db201e8c5c2ce6b4fc3834f58f3a2140024d839e2ae14f6cb41aec` | — |
| `experiments/thai_pilot/model.py` | Runtime | `0644` | `3ffcdf4908c0c5c37528f30229455bf3a560f6debbdc0a54d50f7d623ac3c17d` | — |
| `experiments/thai_pilot/noun_anchors_r16.json` | Knowledge | `0644` | `703dbcdb90db889c476597c137a855cf10316615f931bcc304e6fbc2297e9b22` | — |
| `experiments/thai_pilot/noun_graph.py` | Runtime | `0644` | `264ea8a40e31e915a75cdeeda1fb5125da162dcc7809d997a573b65dbc568dcb` | — |
| `experiments/thai_pilot/noun_graph_import.py` | Runtime | `0644` | `ebdd344aac03b1517ec446948e902be87074da86df280a0bcba3c4fab8d71826` | — |
| `experiments/thai_pilot/noun_inference.py` | Runtime | `0644` | `9049421c4b6d544cfd01b822f7558a7b75061412f925cce1b7af24c7afa518da` | — |
| `experiments/thai_pilot/orthography.py` | Runtime | `0644` | `d26bacaa799fef912567d75dfb803aff76a2d5fe75cb49385a62874d8adfcad5` | — |
| `experiments/thai_pilot/phrases.py` | Runtime | `0644` | `07c3b6c36f8205d945c268e54961c05fb164eaada2fe01eaa978bb42d7c8654e` | — |
| `experiments/thai_pilot/planner.py` | Runtime | `0644` | `107f362fd28e7d85362cceac72cd65ce415573862a4aa2567332b8ad9aa6337f` | — |
| `experiments/thai_pilot/pragmatic_r21.jsonl` | Knowledge | `0644` | `63bf6a5e5e0cf778f2ed1b7b5194bdd56b434a956d4c275bfc82a472b6cb8713` | — |
| `experiments/thai_pilot/pragmatics.py` | Runtime | `0644` | `0553c71760ea863146f34a2ba44e569a22d1aa337981a24c38ccdb5d87314f1d` | — |
| `experiments/thai_pilot/project_lexicon.jsonl` | Knowledge | `0644` | `c147da5190b44c42b7f057584103f1f736bf52f512e2514b14beb077b6d01317` | — |
| `experiments/thai_pilot/realization.py` | Runtime | `0644` | `56face4b7165430239241eacbce8c944a05300b73a68776caf52da8fa1edb0a0` | — |
| `experiments/thai_pilot/resources.py` | Runtime | `0644` | `262930858f0d1975d117ff1a51339f0dc6cacfbf65656d5838b62458eb064f76` | — |
| `experiments/thai_pilot/semantic_r13.jsonl` | Knowledge | `0644` | `8d046bbceccb0a7c39af9e6ba0c452f46a52c768875327deff850e7f58b83536` | — |
| `experiments/thai_pilot/semantic_r14.jsonl` | Knowledge | `0644` | `862653715480bf15d1a4dfeb0dc5cc8a925df56911b7412ad08a2589d95d045b` | — |
| `experiments/thai_pilot/semantic_r15.jsonl` | Knowledge | `0644` | `9870cd840a9808b2dc8526e21aca977625cdc63beaf0643e6fcddc890449383f` | — |
| `experiments/thai_pilot/semantic_r17.jsonl` | Knowledge | `0644` | `e6e32e75bf9f513bceec67b54128f605338dcc785855d22e4b0b2222a54224f9` | — |
| `experiments/thai_pilot/semantic_r19.jsonl` | Knowledge | `0644` | `3679b52247fda047b2e2c85c678c394223c2c7ce26607b28a150f7f2364e2ef5` | — |
| `experiments/thai_pilot/semantic_r23.jsonl` | Knowledge | `0644` | `7043da55ff9b7f23609aa0cf0924862fd95bb373d3782cd36b8bf5f8a3d039f5` | — |
| `experiments/thai_pilot/semantic_r24.jsonl` | Knowledge | `0644` | `43be611e12910b87b3a5602479a25bf7e4b45008462e98e6f55d0eaa08a8b0bc` | — |
| `experiments/thai_pilot/semantic_r25.jsonl` | Knowledge | `0644` | `1bebb63ba4fbd15ee47eaaf873a26a4385711517b9f4f6820de9cdbb098fd9e7` | — |
| `experiments/thai_pilot/semantic_r28.jsonl` | Knowledge | `0644` | `a42892cda086f76398c48ec1cdd8f496030db8112d9bb5749ba12831001e5bac` | — |
| `experiments/thai_pilot/semantic_r29.jsonl` | Knowledge | `0644` | `83838c88a05a3241ccbc2030e990f449b90e08a1685ae88681300335375c3fc8` | — |
| `experiments/thai_pilot/semantic_r30.jsonl` | Knowledge | `0644` | `9a1c824ef9410d37eee1d932b6dd18f13b0831c943c9e2119447225eb07e0444` | — |
| `experiments/thai_pilot/semantics.py` | Runtime | `0644` | `29f85d9349e85f323910f1033fa3f267dfd0e2e5f522e79793e0cb4687caa86b` | — |
| `experiments/thai_pilot/source_binding.py` | Runtime | `0644` | `a3717b12a051f524137f31969c9452ed94cdb1876669a00f2b522690b82f2e23` | — |
| `experiments/thai_pilot/spelling.py` | Runtime | `0644` | `c16981247b1cf78700d02edd94b3518a1f8af168e481d6555532161948250b08` | — |
| `experiments/thai_pilot/structured_memory.py` | Runtime | `0644` | `e7df21b1eeccd802fb0a30efa12eced32d093f25b2923f71f489c0634ca8fbc8` | — |
| `experiments/thai_pilot/sufficiency.py` | Runtime | `0644` | `331783de09334836a1f91846d190b87eb2b605f9062bffc9f04fab12f220d8bd` | — |
| `experiments/thai_pilot/third_party/manifest.json` | Knowledge | `0644` | `5310f8e847d4ddd941e45150ff3aa61001f9b49b637fee7a0e24f3b526848804` | — |
| `experiments/thai_pilot/third_party/princeton_wordnet/LICENSE` | Knowledge | `0644` | `7731175a77952e259390b496fab905e57118b8d19ad3a8383c67eee724ff443f` | — |
| `experiments/thai_pilot/third_party/princeton_wordnet/data.noun` | Knowledge | `0644` | `489f145e0f68877c0be5bd0eb4117adaaac52f38f6204eb8d85dbe2158b614cc` | — |
| `experiments/thai_pilot/third_party/princeton_wordnet/manifest.json` | Knowledge | `0644` | `6b2f8f41188d6658253dfa2c81736e3331f83de1a69ad006cda3600b62da1bc3` | — |
| `experiments/thai_pilot/third_party/thai_wordnet/LICENSE` | Knowledge | `0644` | `b3c0ce7a086f7b57ecba69751e8b00371de00c49eba8ca4676fcce43bf2af552` | — |
| `experiments/thai_pilot/third_party/thai_wordnet/citation.bib` | Knowledge | `0644` | `30b26a9b1f0e32b4f3fda30e5eb27bc8d8dd46b5149e4ba2dd8f4557b0d39c52` | — |
| `experiments/thai_pilot/third_party/thai_wordnet/manifest.json` | Knowledge | `0644` | `b648cc72b26ab81749997f3228abb8931042a3ecd94c328a6c0d51994dfe43e7` | — |
| `experiments/thai_pilot/third_party/thai_wordnet/wn-data-tha.tab` | Knowledge | `0644` | `33445c39f9329130012e8013113023b42c630bbcbb61d49434d86bbdb2c710cf` | — |
| `experiments/thai_pilot/third_party/words_th.txt` | Knowledge | `0644` | `12bf4d04e8d59a8b235eb9e7ac59b18e5f4d56320f25e75e9c9f8f565543b481` | — |
| `experiments/thai_pilot/variation_r20.jsonl` | Knowledge | `0644` | `4f327650c9626c07830f60cfcc99528dd4cf97219fd6e80eb899705c7afa43da` | — |
| `experiments/thai_pilot/vocabulary.py` | Runtime | `0644` | `944880ee004fa21de9dc8ad1ad5d115fdfc9b9924e6b14513726fcf0428569a3` | — |
| `experiments/thai_pilot/vocabulary_import.py` | Runtime | `0644` | `ed513a46e7c3ea3c5f19f92db4b70003b1de34a2debd6804feee0afa744d3fd8` | — |
| `experiments/thai_pilot/wordnet.py` | Runtime | `0644` | `ee487bbb7f5e8e1f1cfda02baf1d9877e6e9041eea34ae3c1c2080434415c847` | — |
| `experiments/thai_pilot/wordnet_import.py` | Runtime | `0644` | `94eecbc250d801961f7e156a6542c97dd98d41fa9f4f93055ddd7a6c1b931bea` | — |
| `run_chat.py` | Runtime | `0644` | `87a247d9fbd0a178313c6f5e8771675a93750c46307f224b3d8352410d885250` | — |
| `terminal_feedback.py` | Runtime | `0644` | `dd99248ca83319d982442a3df8c5bdc6465d79055babae6f07a67eba46091d02` | — |
| `tests/__init__.py` | Harness support | `0644` | `7bdc989ee4f5b08ee42fdc85e82143d11f197bede34605988926c9956a5b683c` | — |
| `tests/test_thai_pilot_r36_s2_cache_nested.py` | Frozen S2 | `0644` | `b92ff6f4a68815a3e8e3ee79fc1fb02f0f6dc563d4a478521fa2de90efe84335` | — |
| `tests/test_thai_pilot_r36_s2_evidence_repair.py` | Frozen S2 | `0644` | `429c60fbf5693b401e221cae56fe2ad767af202fca89e6683ccd388a2b6b4b5c` | — |
| `tests/test_thai_pilot_r36_s2_final_integrity.py` | Frozen S2 | `0644` | `7d3b01faa991051a921c2270d786a6188a9021eb188adb65cf26f450952b3cea` | — |
| `tests/test_thai_pilot_r36_s2_grammar_composition.py` | Frozen S2 | `0644` | `301ff6eb3e3d8b212483e62358c8e0412ab5a0a831efc4b3062e5fb84e75148e` | — |
| `tests/test_thai_pilot_r36_s2_milestone2.py` | Frozen S2 | `0644` | `5cb7c0a38fbbf6a9695b489db14df2da7861905129bdf69536352b3ab51fc054` | — |
| `tests/test_thai_pilot_r36_s2_milestone3.py` | Frozen S2 | `0644` | `a6d3562e7b3ad8c87c1467369d3f335ce8cb7c85fc004d7065e8b9815b62aaf9` | — |
| `tests/test_thai_pilot_r36_s2_partial_multiframe.py` | Frozen S2 | `0644` | `3e2a1be3160c1430d0171e1a46a60b07ecd08843e2f601d70445fa2dd6b6c7bf` | — |
| `tests/test_thai_pilot_r36_s2_phase1.py` | Frozen S2 | `0644` | `35bff6359b179ac69ced9dd061299ddab96ca61d6a2ebd701d8d8139cdeb1962` | — |
| `tests/test_thai_pilot_r36_s2_shared_partial_ownership.py` | Frozen S2 | `0644` | `c37484a5d5c98422816ef03c63fcc3004f96454491f4299cdfb73da8f4eedf6d` | — |
| `thai_ai/__init__.py` | Runtime | `0644` | `37135a0a0a54b760f486723dc5bd4521318da02ad9882181875326d274f27901` | — |
| `thai_ai/_conversation_context.py` | Runtime | `0644` | `4eb963f06c14d6c0f9607cf756deaea2321fda06d6cc732990108d6cbb8035b7` | — |
| `thai_ai/_conversation_language.py` | Runtime | `0644` | `d8a5d689432c087c723516f235c9dfe2d05d564f719d81c014cc07d10480a000` | — |
| `thai_ai/_evidence.py` | Runtime | `0644` | `eb1ff1de361a792fd58772c2eedf72fb17a06fd0b4334215e839e875ce34ff7c` | — |
| `thai_ai/_linguistic_context.py` | Runtime | `0644` | `d7f75264cca5a9ffbefc537ab1b694b22b30a926ddc50fe0b9646419d35caa8d` | — |
| `thai_ai/_linguistic_types.py` | Runtime | `0644` | `959206483a0193ffe64e315f0e3b6e18790727fec3afa685e9882fbe7d509174` | — |
| `thai_ai/_rule_metadata.py` | Runtime | `0644` | `a6cfc6b2f8e458e62a0cce8107f7684f140ddfa9b3bd1f454d0d24d332dcd59e` | — |
| `thai_ai/_thai_grammar.py` | Runtime | `0644` | `82a3104fc574a7b5375984f8aa5e8d33d138a2f93feb34e07ada96093c141c2c` | — |
| `thai_ai/candidates.py` | Runtime | `0644` | `3c4e554885e25b1600b3e69d9d574dc3878caac333dbfe28382af63612f6fc98` | — |
| `thai_ai/conversation.py` | Runtime | `0644` | `1b711c3d69c4c0955df110db9581a28c76e5436dff69fff20a0afa0ab512a778` | — |
| `thai_ai/engine.py` | Runtime | `0644` | `e2be821a3886679848f44ff10240bc0a4e0e6687f1efa8e7adba7b625faccd3f` | — |
| `thai_ai/guards.py` | Runtime | `0644` | `230005fce6890b66966ef90fbfa9b936bfe909212949010fcec8f05b9ca72e0e` | — |
| `thai_ai/linguistic_analyzer.py` | Runtime | `0644` | `cc20a1ef729d673bf583cf7830e0a0efbd21be6ab517248e464f4ca1e08eae3d` | — |
| `thai_ai/matching.py` | Runtime | `0644` | `ba29bbafb819eb8a3fdcf8e50aade978a9468d7f4a630bcf1f75964ee7ee76bf` | — |
| `thai_ai/normalization.py` | Runtime | `0644` | `71df47c130828046de398eaa546b2a46510794c178b68c18a2292de79c2cc516` | — |
| `thai_ai/registry.py` | Runtime | `0644` | `2f567400c9a3ec326c47537a062fe3e5c8511a21f252a31958d8ae633b5b1682` | — |
| `thai_ai/resolver.py` | Runtime | `0644` | `3b56055dde3e23d7af803da0baeb5c1b4727a88e304f9d0113d74c35b6646558` | — |
| `thai_ai/response.py` | Runtime | `0644` | `bd5e92fc22a3deee43e12049ab980f3b2674efb9145fc962119ed2c1d39237c8` | — |
| `thai_ai/response_planner.py` | Runtime | `0644` | `9b00930359b2ebeb7dce79680b8478ac466d2e2f8a26b4fa09f7f5bf76929d60` | — |
| `thai_ai/result.py` | Runtime | `0644` | `128e882fe8cf1c3c89f5bc0a0accf8fe25727b6c89d6428bd707bf0d14266ad0` | — |
| `thai_ai/session.py` | Runtime | `0644` | `260b6f9a72bde0c207e06d762ca00e34ecc8118e9d673903c0a8b297d4209e6d` | — |
| `thai_ai/validation.py` | Runtime | `0644` | `a331e4b45c7ae023d1003bcb26f76923c4d159dd8546d00e9b767ff2bacad58c` | — |

