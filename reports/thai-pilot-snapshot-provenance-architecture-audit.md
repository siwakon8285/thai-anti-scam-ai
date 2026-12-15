# TASK-022 Snapshot Provenance Architecture Audit

**`SNAPSHOT_PROVENANCE_AUDIT_READY_FOR_INDEPENDENT_REVIEW`**

## 1. Executive Summary

Pilot ตรวจ Candidate, Frame, TextView, Relation และ Turn ด้วย object identity ได้ในเส้นทาง Assessment ที่ตรวจแล้ว. Knowledge Snapshot กำหนด sense และ Complement License ใน Lattice และ Grammar แต่ `AnalysisOrigin` มีเพียง `view` กับ `turn`. เมื่อทางอ่านเข้าสู่ Candidate Registration ระบบจึงตรวจได้ว่า Entry อยู่ใน path ที่ Candidate ถืออยู่ แต่ยืนยันไม่ได้ว่า Entry ออกโดย Snapshot ที่ใช้วิเคราะห์ หรือ Snapshot นั้นให้สิทธิ์ทางอ่านจริง. Controlled probes พบ foreign Entry ค่าเท่ากันและ Entry ที่สร้างสำเนาเองผ่าน B1 ที่ intake และ Planner จนถึง Realizer. อีก probe พิสูจน์ว่า Concept Graph overlay ใช้ Entry objects และ resource digest เดิม ทั้งที่ effective complements เปลี่ยนจาก 38 เป็น 47. [Registration](../experiments/thai_pilot/__init__.py#L65) · [Origin](../experiments/thai_pilot/source_binding.py#L13) · [Graph overlay](../experiments/thai_pilot/knowledge_r15.py#L62)

Public Analyzer แยก Clause Cache ทุก invocation และใช้ Snapshot ที่ผู้เรียกส่งจริง. การ reuse exact lexical edges กับ cache เดิมข้าม Snapshot ที่ seam ของ Grammar ให้ stale result ในทั้งสองทิศ. การแยกผลสองแบบนี้สำคัญต่อการซ่อม. Q2 provenance ยังผ่าน 3/3 และ Frozen S2 ผ่าน 91/91. ผล SAP-K02 4 failing subtests ตรง baseline. [Q2 migration](thai-pilot-q2-fixture-provenance-migration.md) · [Regression](#13-regression-evidence)

## 2. Current Architecture

ตรวจ AGENTS, README, DESIGN และ History H-145 ถึง H-148 เทียบกับ Runtime และเทสต์ปัจจุบัน. Snapshot Trace Contract อยู่ใน P0 Contract Closure และอ้างสัญญาหก diagnostic paths. Exact Wire Contract อยู่ใน Independent Proof Contract. Frozen S2 Mapping และรายงาน Q2 อยู่ครบ. ข้อความ Q2 ที่เคยใช้ Entry สร้างมือใน Exact Wire/Preflight เป็นหลักฐานก่อน migration. H-148 และ Q2 replay ยืนยันสภาพหลัง migration. ข้อจำกัด Runtime เรื่อง snapshot binding ยังคงตรงกับทั้งสองช่วง. [AGENTS](../AGENTS.md) · [README](../README.md) · [History H-148](../DESIGN.md#h-148--featv01-contextual-conversation--task-022-fixture-provenance-migration) · [Snapshot Trace Contract](thai-pilot-r36-s2-p0-contract-closure.md#snapshot-trace-contract) · [Exact Wire](../docs/thai-pilot-independent-proof-contract.md#exact-wire-contract--final-adjudication) · [Frozen S2 Mapping](thai-pilot-independent-proof-frozen-mapping.md#oracle-separation--current-source-replay)

**Implemented and integrated · เส้นทางที่ตรวจใน Experimental Pilot**

```mermaid
flowchart LR
    K["Knowledge Compiler · Resource, Entry และ License"] --> L["Lexical Lattice · Entry และ TextView Evidence"]
    K --> G["Grammar · ใช้ Snapshot ตัดสิน sense/slot"]
    L --> G
    G --> O["Candidate Registry · Origin มี View และ Turn"]
    O --> I["B1 Intake · ตรวจ Path, Frame และ Relation"]
    I --> A["Arbitration · เลือก reading"]
    A --> P["Planner/B1 · ตรวจ selected owner และสร้าง Proof"]
    P --> R["Realizer · รับ Frame"]
    R --> S["Opt-in Session · Reply และ PublicationTicket"]
```

| ชั้น | Reference ที่ตรวจย้อนกลับได้ | จุดที่ข้อมูลหยุดส่งต่อ |
| --- | --- | --- |
| Compiler → Lattice | `KnowledgeBase.entries` เก็บ `Binding` และ `Lexeme.entry` ถือ exact Entry จาก trie สำหรับ direct match. `Evidence` มาจาก `TextView.span`. | `Lexeme` เก็บ surface, Entry, Evidence, transform และ inference. Snapshot instance อยู่ใน argument ของ Lattice. [Compiler](../experiments/thai_pilot/knowledge.py#L361) · [Lattice](../experiments/thai_pilot/lexicon.py#L72) |
| Grammar → Frame / Candidate | Frame ถือ Evidence และ assessment indices. Candidate ใช้ ordered lexical path. `_event` อ่าน complement ของ theme. `_unresolved_argument` ตรวจ `THEME_REQUIRED` หรือ complement แล้วคืน Reference พร้อม argument evidence. | Reference และ Frame ไม่มี license record ที่ใช้อนุมัติ. `concept_evidence` เก็บข้อมูลสนับสนุนบางกรณี ข้อมูลนี้ยังไม่ผูกกลับถึง effective snapshot. [Grammar verb](../experiments/thai_pilot/grammar.py#L218) · [Fragment](../experiments/thai_pilot/grammar.py#L1022) · [Frame และ Candidate](../experiments/thai_pilot/model.py#L79) |
| Registration → B1 → Arbitration | `CandidateOwner.from_reading` ผูก path กับ Candidate ใน origin เดิม. Intake ตรวจ structure และเรียก B1 ก่อน grouping. Selection ตรวจ exact Candidate ที่ลงทะเบียน. | Origin เริ่มด้วย `AnalysisOrigin(source, turn)` ใน `_analyze`. Registry บันทึก object ที่ Grammar ส่งให้ แต่ไม่มีข้อมูลจาก Lattice สำหรับตรวจผู้สร้าง path หรือ license ที่ให้สิทธิ์. [Origin construction](../experiments/thai_pilot/__init__.py#L489) · [Registry](../experiments/thai_pilot/source_binding.py#L19) · [Intake](../experiments/thai_pilot/assessment_binding.py#L244) |
| Planner → Realizer → Reply | Planner เรียก B1 อีกครั้งสำหรับ selected records. `Plan._assessments` เก็บ admissions, `Plan.basis` เก็บ symbolic paths. `assessment_clause` รับ exact Frame และอ่าน assessment fields. Session ส่ง text/strategy และ Reply เดิมตาม route. | Realizer ไม่ได้รับ Authority/registry. Interactive JSON ตัด `_sources` และ `_assessments`. Ticket ใช้ Turn/Reply digest และ receipt ยืนยันการส่งข้อความ. Pilot analysis ยังคงอยู่ที่ `Turn.analysis` แยกจาก Reply. [Planner](../experiments/thai_pilot/planner.py#L347) · [Realizer](../experiments/thai_pilot/realization.py#L18) · [JSON](../experiments/thai_pilot/interactive.py#L33) · [Session adapter](../experiments/thai_pilot/experimental_context.py#L138) · [Delivery](../thai_ai/conversation.py#L393) |

## 3. Snapshot Identity

| ตัวบ่งชี้ | ความหมายที่ตรวจได้ |
| --- | --- |
| Snapshot object identity | `KnowledgeBase` ใช้ `frozen=True`, `eq=False` และ object identity ใน process. `_build_snapshot` สร้าง instance ใหม่เมื่อ compile. Profile caches เช่น `foundation_knowledge()` คืน instance เดิมเมื่อเรียกซ้ำ. ยังไม่มี opaque authority token แยกจาก object instance. [KnowledgeBase](../experiments/thai_pilot/knowledge.py#L287) · [Profile lifecycle](../experiments/thai_pilot/knowledge_r17.py#L128) |
| Entry object identity | Compiler สร้าง Entry ต่อ Binding ของ Form. ค่าเท่ากันจาก recompile มี object ใหม่. Snapshot ที่ attach graph แบ่งใช้ Binding/Entry ชุดเดิมกับ instance ก่อน attach. Entry identity ใช้ยืนยันสมาชิกของ index บางชุดได้เมื่อถือ Snapshot จริง. การตรวจ effective license ต้องอ้าง Snapshot เพิ่ม. [Entry creation](../experiments/thai_pilot/knowledge.py#L361) · [Overlay](../experiments/thai_pilot/knowledge_r15.py#L62) |
| Semantic equality | `Entry` เป็น frozen dataclass ที่เทียบค่าทุก field โดยปริยาย. `_semantic_key` ใช้ Frame ที่เอา Evidence ออกและใช้ acts/unknown/relations/references ใน grouping. Candidate ที่มี Entry ค่าเท่ากันยังมีคนละเจ้าของและอาจใช้คนละสิทธิ์. [Entry](../experiments/thai_pilot/resources.py#L7) · [Semantic key](../experiments/thai_pilot/__init__.py#L41) |
| Resource version และ digest | `Resource.version`, `Source.version`, `Source.license`, `source_sha256` เป็น metadata ของแหล่ง. `KnowledgeBase.digest` hash จาก canonical JSONL ของ Resource bundle ตามลำดับ. Digest เดิมยังคงอยู่หลัง `attach_project_graph` ซึ่งอ่าน graph resource แยก. Resource digest จึงอธิบาย bundle ที่ compile. Effective semantic configuration ต้องรวม overlay. [Resource](../experiments/thai_pilot/knowledge.py#L117) · [Digest](../experiments/thai_pilot/knowledge.py#L488) |
| Evidence authority | สำหรับ direct grounding ต้องตรวจ Entry/Form ที่ออกจาก final snapshot, path/Analysis/Turn ที่ใช้จริง และ operand scope. สำหรับ complement ต้องตรวจ `Sense.arguments` หรือ declaration และ ancestry ที่สร้าง effective slot. `Entry.source_license` กล่าวถึงแหล่งข้อมูล ส่วน Complement License มาจาก semantic indexes. [Indexes](../experiments/thai_pilot/knowledge.py#L424) · [Inheritance](../experiments/thai_pilot/knowledge.py#L452) |

Probe ใน RAM ทดสอบ assignment ของ `KnowledgeBase.digest` และ `Entry.status` ได้ `FrozenInstanceError`. การเขียน nested complement index ได้ `TypeError`. การ recompile foundation resources ให้ object คนละตัวและ Entries คนละชุด โดยได้ digest เดียว `223b877970e46fd36ba1eeae69c16b4f3c963541472bef5a7d8c67cb3a59bbc4`. หลัง attach graph tuple `entries` เป็น object เดิมและ digest คงค่าเดิม. `WASH → ขัน` เพิ่มเข้ามา และ Public Analyzer ให้ `SUPPORTED` กับ `เขาพูดว่า "ผมล้างขัน"` บน overlay เทียบกับ `UNSUPPORTED` ก่อน attach. Snapshot เก่ายังใช้วิเคราะห์ใหม่ได้ตามข้อมูลของมัน. Cross-invocation reuse ของ proof ต้องผ่าน freshness และ owner checks แยกจาก lifecycle ของ Snapshot. CPython memory attacks และ mutation ระดับ `object.__setattr__` อยู่นอก evidence นี้.

## 4. Entry Provenance และ Controlled Experiments

รันผ่าน `python3 -B -` ด้วย audit hook ห้าม private paths, filesystem writes, subprocess และ network. Guard hits 0 ใน probes ที่จบ. ใช้ bundled Resources กับ test manifests เดิมที่ compile ใน RAM. แถว Native เรียก `analyze` จริงโดยไม่แทน Lattice หรือ Grammar. แถว Injected ใช้ `offer` เพื่อส่ง reading ที่ประกอบแล้วเข้า Registration/B1/Arbitration/Planner จริง. Wrapper Realizer เรียกฟังก์ชันจริงและบันทึกจำนวนครั้งกับ Frame identity. ไม่มีการเพิ่ม owner fields หรือสร้าง provenance สำหรับทำให้ probe ผ่าน. [Public/offer seam](../tests/test_thai_pilot_r36_s2_p0_nonfrozen_fixtures.py#L41) · [SAP RAM resources](../tests/thai_pilot_semantic_admission_audit.py#L27)

| แขนและ provenance | จุดฉีดหรือจุดตรวจ และ object contrast | Expected behavior ตามเกณฑ์ provenance | ผลจริง จุดที่ข้อมูลหยุด และขอบที่สรุปได้ |
| --- | --- | --- | --- |
| **A · Native** `เขาไม่ดี. ผมตึมปุ้มมา` บน SAP complement-only snapshot | ใช้ exact Entry จาก Compiler และ Lattice. ตรวจ semantic entries ที่มี sense ID 6 ตัว, 3 assessment slots, 1 period Relation และ exact endpoints. | source/slot ที่ถูกต้องตอบได้ และย้อน authority ของ claim ตาม route ได้ | `PARTIAL / ACCEPTED / ACKNOWLEDGE_SCOPED`, Realizer 1 ครั้งและได้ exact Frame. `is` ย้อนถึง snapshot ได้ด้วย probe ที่ถือ argument เดิม. Runtime Proof หยุดที่ owner/path. |
| **B · Injected** A + quality Entry จากการ recompile resource ชุดเดียวกัน | ต่าง Snapshot และ Entry instance แต่ Entry value และ digest เท่ากัน. เปลี่ยน quality Lexeme และคง exact Evidence, Frame, TextView. ส่งผ่าน real intake. เทียบลำดับ valid/foreign และ foreign/valid. | foreign Entry ตกก่อน grouping. valid owner อยู่ได้ทั้งสอง order | foreign เดี่ยวได้ `PARTIAL / ACCEPTED / ACKNOWLEDGE_SCOPED`, Realizer 1. เมื่อส่งทั้งคู่ B1 รับทั้งสอง. Registry เก็บ 2 registrations และเลือกตัวแรก. สลับ order แล้วเลือก foreign จริง. `_semantic_key` กับ Registry ไม่มี snapshot issuance check. |
| **B · Injected Relation** `เขาไม่ดีและผมดี` ใช้ LINK `s.096` จาก recompile | เปลี่ยนเฉพาะ Entry ของ Relation cue. คง cue Evidence และ Relation endpoints. Control ใช้ Relation object สำเนาเท่าค่า | ตรวจ ownership ของ Relation และ lexical authority ของ cue แยกกัน | สำเนา Relation ได้ `FOREIGN_RELATION`. Foreign LINK Entry ผ่าน B1 สอง proofs. ผล `SUPPORTED / ABSTAIN` และ Realizer 0 ตาม multi-frame gate. RelationProof คง exact cue แต่ไม่ตรวจผู้สร้าง Entry. |
| **C · Native + Injected** `เขาไม่ดี` คู่ `ผมตึมปุ้มมา` สลับตำแหน่ง | A มี complement, B ถอน complement อย่างเดียว. Predicate Entry เท่าค่ากันแต่คนละ instance/digest. Inject ทั้ง mixed head และ rebuild path ทั้งชุดบน B โดยคง role claim เก่า. | Native อ่านตามสิทธิ์ของ A/B. Intake ทวนสิทธิ์เมื่อได้รับ path หรือ claim เก่า | Native A ได้ `PARTIAL / ACKNOWLEDGE_SCOPED` ทั้งสองทิศและเรียก Realizer หนึ่งครั้งต่อทิศ. Native B ได้ `UNSUPPORTED`, Realizer 0. Injected 4/4 ได้ `ACCEPTED` และเรียก Realizer. `_unresolved_argument` ใช้ license ขณะ parse แต่ `UnresolvedReference` ยังไม่มีหลักฐานการอนุญาตที่ B1 ทวนได้. |
| **D · Injected** A + สำเนา `replace(quality.entry)` ที่ Compiler ไม่ได้ออก และแขนเปลี่ยน status เป็น `LEXICAL_ONLY` | คง Evidence และ Frame เดิม. ใช้สำเนา value/metadata เท่ากันในแขนแรก. แขนที่สองเปลี่ยนเฉพาะ status ใน Entry สำเนา | Entry ที่ compiler ไม่ได้ออกตก แม้ flags และ metadata ตรง | สำเนา GROUNDED ผ่าน B1 และถึง Realizer 1. สำเนา LEXICAL_ONLY ตก `INCONSISTENT_ASSESSMENT`, Realizer 0. B1 ตรวจ metadata, type และ matching slot ได้ แต่ไม่มี issuer check. |
| **E · Native** อ่าน Proof และ `resolve` จาก A | Evidence และ exact Entry ตรวจได้ใน RAM. ตรวจ fields จริงของ Proof/Origin และหก diagnostic paths ที่อยู่ใน Trace Contract | Proof ย้อนถึง owner และ Snapshot/license ที่อนุญาต | Owner/Frame/slots/Relation ย้อนกลับได้. หก snapshot/fragment paths ได้ `KeyError`. `Plan.basis == proof.paths` และ Realizer ยังถูกเรียก. การเปลี่ยน snapshot สำหรับ analysis ถัดไปไม่เปลี่ยน objects ใน proof เดิม. |
| **F · Native anchors + controlled handoff** A จากคนละ invocation/turn/session | ส่ง proposal ของ owner เก่าเทียบ current selection. ใช้ same-valued แต่คนละ Frame และ Origin. ทวน standalone, same-key, next attempt, reset และต่าง session | ปฏิเสธ replay และเก็บ Analysis Verdict/Partial Understanding | B1 ได้ `STALE_INVOCATION`, `STALE_ANALYSIS`, `STALE_TURN` สองกรณี และ `FOREIGN_SESSION`. Forced Planner คง `PARTIAL`, exact Frame และ unknown, ใช้ `ABSTAIN`, Realizer 0 ทั้ง 5. ทดสอบ exact context replay. การ re-register path อย่าง B/C เป็นอีกช่องทางที่ context check เดิมตรวจไม่ถึง. |
| **G · Native + direct Grammar** A/B และ pre/post graph | native allocation/observed hits, exact path warm, path ใหม่ที่ค่าเท่ากัน, reuse exact path เดิมข้าม policy ทั้ง AB/BA | same-owner cache hit คง Evidence. snapshot switch ไม่คืนผลที่ใช้ license ของอีกชุด | Native 4 invocations ได้ 4 caches และผล A/B ตาม license. Lexeme ใหม่ค่าเท่ากันให้ miss. บังคับ reuse cache+path เดิมข้าม snapshot แล้ว stale ทั้ง positive และ empty result. ลักษณะนี้เกิดที่ seam ของ `parse`. [รายละเอียด G](#7-cache-isolation) |
| **H · Native resource-only** `ฉันสุภาพ` และ SAP partial pair | `transfer_resources` สลับ GROUNDED/LEXICAL_ONLY. SAP B/A สลับ complement โดยตรึง Python และ TextView input. ทั้งสองคู่รัน AB และ BA | Resource เปลี่ยนความหมายที่ Grammar ใช้ได้และผ่าน selection เฉพาะแขนที่อนุญาต | quality GROUNDED ผ่าน `SUPPORTED / ACKNOWLEDGE_ENTITY`, Proof ถือ exact Entry. LEXICAL_ONLY อยู่ใน Lattice diagnostics และใช้เป็น lexical operand ใน graph ไม่ได้ จบ `UNSUPPORTED`, Realizer 0. Complement ให้ผลเหมือน C native. ผล Proof ยังขาด Snapshot binding ทุกแขนที่ตอบได้. [รายละเอียด H](#8-resource-only-transfer) |

ข้อยกเว้นทางชนิดหลักฐานที่ต้องคงไว้ในการออกแบบ ได้แก่ `UNKNOWN`, `SPACE`, `OPAQUE`, quote และ punctuation ซึ่ง Lattice สร้างจาก TextView. Expressive lexical transformation สร้าง Entry ที่เปลี่ยน register จาก base binding. Spelling edge อ้าง Entry จาก index ร่วมกับ Edit. WordNet graph inference สร้าง `GRAPH_INFERRED` Entry พร้อม NounProof. Registry กลางต้องตรวจที่มาตามชนิดและตามสิทธิ์ของ claim. การบังคับให้ทุก Entry มี `is` เท่ากับ compiler Binding ตรง ๆ จะตัด boundary, unknown และ derived readings ที่รองรับ. [Literal/expressive edges](../experiments/thai_pilot/lexicon.py#L57) · [Spelling](../experiments/thai_pilot/spelling.py#L259) · [Noun proof](../experiments/thai_pilot/noun_inference.py#L195)

## 5. Proof Ownership

| สิ่งที่ตรวจ | Runtime wire และข้อสรุป |
| --- | --- |
| Candidate, Analysis และ source | `AssessmentProof.owner → CandidateOwner.candidate, .origin` ย้อน exact record. `SourceSelection.owner_issue` ตรวจ `origin is`, `owner is`, `view is`. ไม่มี public Analysis ID ใน proof. Origin identity แยก invocation ได้เมื่อมี current selection. Standalone origin ถือ Turn เป็น `None`. [Source Selection](../experiments/thai_pilot/source_binding.py#L82) |
| Turn, Session และ generation | `origin.turn` เป็น `TurnKey` เมื่อเรียกผ่าน turn-aware route. คนละ session ให้ `FOREIGN_SESSION`. คนละ attempt หรือ generation ให้ `STALE_TURN`. Turn value เท่ากันกับ Analysis คนละตัวให้ `STALE_ANALYSIS`. [TurnKey](../thai_ai/conversation.py#L23) · [Owner guard](../experiments/thai_pilot/source_binding.py#L88) |
| Entry และ Evidence | `AssessmentProof.slots` ชี้ exact Lexeme. B1 ตรวจ ordered Evidence ของ Frame ด้วย `is` ตรง path, clause bounds, raw/NFC span value, surface, status และ sense alignment. Exact Entry ใน path อาจมาจาก compiler, snapshot อื่น หรือสำเนาที่ caller ส่งเข้ามา. [Slot resolver](../experiments/thai_pilot/assessment_binding.py#L57) · [Clause check](../experiments/thai_pilot/assessment_binding.py#L199) |
| Relation, Endpoint Acts และ Cue | `RelationProof(relation, source, target, cue)` อยู่ใต้ AssessmentProof. B1 ตรวจ exact Relation และ endpoint Acts ของ Candidate และตรงตำแหน่ง cue/evidence. RelationProof เดี่ยวไม่มี owner/snapshot fields. Probe B พบ lexical LINK ของอีก snapshot ผ่าน rule check. Period เป็น TextView-derived cue. [RelationProof](../experiments/thai_pilot/assessment_binding.py#L49) · [Relation check](../experiments/thai_pilot/assessment_binding.py#L320) |
| Knowledge Snapshot และ license | `owner`, `frame`, `clause`, `relation_bindings`, `slots` คือ fields ทั้งหมดของ `AssessmentProof`. ไม่มี `KnowledgeBase` และไม่มี witness ของวิธีที่ Fragment Role ถูกอนุญาต. Diagnostics ทั้งหกใน Trace Contract ยัง resolve ไม่ได้. Q2 ใช้ compiler และ lattice ที่เทสต์สังเกตได้โดยตรง. การเปิด Runtime gate ต้องมี trusted invocation handle. [Trace paths](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#knowledge-snapshot-binding) · [Q2 identity tests](../tests/test_thai_pilot_q2_provenance.py) |

## 6. Planner Validation และ Publication

Planner รับ `SourceSelection` และ rediscover proposals จาก selected owner และ projection. `_plan_supported_assessments` ตรวจว่ากรอบ typed ที่จำเป็นมาครบ. `_plan_independent_assessment` ตรวจ exact projection owner, unknown envelope และ B1 ของ peers. ผล Shared PARTIAL เดิมยังใช้ proof ของ owner ที่เลือกจริง และ multi-frame ที่ยังสื่อสารเป็น claim เดียวไม่ได้คง per-frame admissions พร้อม `ABSTAIN`. `_result` คืน Analysis Verdict ที่ได้รับจาก Arbitration แยกจาก `Plan.strategy`. Probe F ยืนยันกลไกนี้กับ provenance ชั้น invocation/turn. Probe B/C แสดงว่ากลไกเดียวกันยังปฏิเสธ snapshot mismatch/loss ไม่ได้เมื่อ registration รับ reading แล้ว. [Analysis result](../experiments/thai_pilot/__init__.py#L126) · [Supported/Partial Planner](../experiments/thai_pilot/planner.py#L359) · [Shared PARTIAL](../tests/test_thai_pilot_r36_s2_shared_partial_ownership.py) · [Multi-frame](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L253)

ทวน snapshot switch แยกด้วย `เขาไม่ดี` บน SAP A และ B ที่ TurnKey เท่ากัน. ทั้งคู่ได้ `SUPPORTED / ACKNOWLEDGE_SCOPED`, Frame ค่าเท่ากันแต่คนละ instance และ quality Entry จาก Compiler ของแต่ละชุด. ส่ง proposal ของ A ให้ `_plan_assessment` ใช้ selection ของ B ได้ `STALE_ANALYSIS / ABSTAIN`, Realizer 0 เพราะ Origin ต่างกัน. Entry ที่ Proof A ชี้อยู่ยังเป็น instance เดิมหลังวิเคราะห์ B. Runtime ไม่มีช่อง snapshot binding ให้แทนค่าโดยตรงใน Proof. การตรวจ mismatch ภายใน Origin ปัจจุบันจึงใช้การสลับ operand จริงที่ B และ replay ที่ C. Probe snapshot switch Exit 0.

เส้นทาง Session แบบ native ใช้ session A แบบต่อเนื่องสอง turn (`allowed` แล้ว `denied`) และ session B แบบ `allowed`. Ticket ของทั้งสามส่งข้อความครบและได้ `PUBLISHED` โดยแขน denied ส่งข้อความ fallback จาก Analysis `UNSUPPORTED`. สองแขน allowed คง B1 Proof ใน `Turn.analysis` และ TurnKey ตรง ticket session. `ticket.reply.analysis` เป็น contextual analysis จาก `thai_ai._linguistic_types` ทั้งสามแขน. ที่จุด `_checked_reply` รับ text/strategy และเก็บ contextual analysis จึงไม่มี Pilot Snapshot Authority ให้ ticket ตรวจซ้ำ. Delivery รับรองความครบของ sink write และ flush. [Adapter](../experiments/thai_pilot/experimental_context.py#L50) · [Ticket](../thai_ai/conversation.py#L73) · [Receipt](../thai_ai/conversation.py#L376)

## 7. Cache Isolation

- **Native hit** · `_analyze` สร้าง `ClauseCache` ครั้งละหนึ่งตัว และปิด argument `knowledge` ใน `parse_path`. ใช้ SAP pair รัน native `allowed → denied → denied → allowed` ได้ cache 4 instances, hits `5 / 5 / 5 / 5`, ผล `PARTIAL / UNSUPPORTED / UNSUPPORTED / PARTIAL`. Session เรียก `_analyze_request` ใหม่ต่อ turn. Cache เก็บ `(part, readings)` ให้ Lexeme identities ยังมีชีวิตตลอดการเรียก. [Analyzer-local cache](../experiments/thai_pilot/__init__.py#L489) · [Grammar memoization](../experiments/thai_pilot/grammar.py#L1269)
- **Direct Grammar cold/warm** · ใช้ `เขาพูดว่า "ผมตึมหนังสือมา"` กับ SAP A/B และ `เขาพูดว่า "ผมล้างขัน"` กับ post/pre graph. `lexical_paths` สร้าง path ที่ค่าเท่ากันแยกข้าม Snapshot. ทั้งสองชุดได้ fresh A 1 reading, warm A 1 reading และ Frame object เดิม, fresh B 0 เมื่อ rebuild lexical edges. ลำดับ A → A → B(rebuild path) ใช้ cache เดียวและ hits เพิ่ม `0,1,0`. [Existing native cache oracle](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L740)
- **Cross-snapshot reuse ที่ seam** · เรียก `local_parse` ด้วย exact path object(s) เดิมและ `ClauseCache` เดิม โดยเปลี่ยน `knowledge` เท่านั้น. A → B คืน cached reading ที่สิทธิ์ถูกถอน, B → A คืน cached empty reading. Hit เพิ่ม 1 ต่อ transfer. เกิดทั้งคู่ digest ต่าง (SAP) และคู่ digest เท่ากันที่ใช้ exact predicate Entry ร่วมกัน (graph). Key ปัจจุบันคือ `(tuple(map(id, part)), scope, cue, reattach, assessment)` ซึ่งไม่มี Snapshot หรือ effective policy. Public Analyzer ที่จัด lifecycle เองให้ผลถูกต้องทั้งคู่. [Clause key](../experiments/thai_pilot/grammar.py#L1272) · [Grammar probe helper](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L75)
- **Spelling Index** · `WeakKeyDictionary` ใช้ Snapshot identity. `index_for(bare) is index_for(bare)` ผ่าน. Pre/post graph ได้คนละ index แม้ digest เท่ากัน โดย boundary keys `110 / 137`. SAP licensed/denied คนละ index เช่นกัน. Index เก็บ lexical data/snapshot policy เพื่อเสนอ edit. Clause cache เก็บ reading ที่ผูก lexical Evidence. [Spelling index](../experiments/thai_pilot/spelling.py#L105)

## 8. Resource-only Transfer

GC-I03 ใช้ `transfer_resources()` เพื่อเปลี่ยน sense ของ «สุภาพ» ระหว่าง `LEXICAL_ONLY` กับ `GROUNDED`. `ฉันสุภาพ` คงข้อความและ Python เดิมทั้ง AB/BA. `LEXICAL_ONLY` อยู่ใน exported Lattice สำหรับตรวจ แต่ไม่มี lexical operand ที่ graph ส่งให้ Grammar. จบ `UNSUPPORTED` ทั้งสองรอบ. `GROUNDED` ผ่าน Lattice → typed Grammar → Registration/B1 → เลือก index `(0,)` → Planner → Realizer และได้ exact quality Entry ของ snapshot ใน Proof ทั้งสองรอบ. Frozen GC-I03 ยังทดสอบ construction ซ้อนและคำถาม. [Resource A/B oracle](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L811) · [Lattice lexical-only policy](../experiments/thai_pilot/lexicon.py#L97)

SAP role snapshots เปลี่ยนเฉพาะ complement row โดย predicate `ตึม` และ Entry fields เท่ากัน. Native A/B/BA แยก licensed Role ตาม resource ถูกต้อง. SAP-K01 ยืนยัน valency-only, complement-only, ทั้งคู่ และไม่มีทั้งคู่ รวม 8 arms สองลำดับ clause. เปิดใช้ Runtime เดิมสำหรับ resource transfer ได้ใน construction ที่พิสูจน์แล้ว. Provenance ของ license ที่จุด B1, Arbitration และ Planner ยังขาดตาม C และ E. [SAP-K01](../tests/thai_pilot_semantic_admission_audit.py#L177) · [SAP-K02](../tests/thai_pilot_semantic_admission_audit.py#L200)

## 9. Architectural Gap Register

`VERIFIED` หมายถึงมีหลักฐานตรงสำหรับข้อสังเกตในแถวนั้น รวมกรณีที่ยืนยันว่ามีช่องว่าง. ระดับ P ประเมินผลกระทบของการซ่อมหรือปล่อยช่องว่างใน Experimental Pilot.

| Priority / สถานะ | Root cause และผลกระทบ | พิสูจน์แล้ว / ขอบที่ยังต้องพิสูจน์ | กลไกกลาง / Acceptance / Regression risk |
| --- | --- | --- | --- |
| P0 · VERIFIED · Snapshot issuance | Origin ไม่มี binding จาก Lattice. B1 ให้ foreign/copied GROUNDED Entry ใช้ local semantic slot. | B/D ที่ intake และ Planner ยืนยันทั้ง positive false admission และ known-status control. Derived edges ต้องแยกตรวจ. | Compiler + Analysis registry ตรวจ issuer และ issuance ของ exact operand. Licensed positives, Q2 และ Frozen exact identity ต้องคงอยู่. |
| P0 · VERIFIED · Effective snapshot identity | Resource digest คงเดิมเมื่อ attach graph แม้สิทธิ์เปลี่ยน. Entry objects แบ่งใช้ข้าม snapshot. | 38→47 complements และ WASH native outcome. Graph sources/derived policies แบบอื่นยังไม่ครบ. | Effective snapshot finalization และ resource/overlay manifest. พิสูจน์ same-resources recompile และ same-digest graph contrast. เสี่ยงต่อ profile caching และ lineage ของ graph. |
| P0 · VERIFIED · Fragment role license | Grammar ส่ง Reference โดยไม่มีหลักฐานการตัดสินสิทธิ์. B1 ตรวจ shape/geometry. | C และ SAP-K02 ยืนยันทั้ง mixed และ denied replay. `MOVE`, nested nominal และ lexically repaired paths ยังต้องทวนทั่วกลไก. | แหล่ง License + construction/argument verifier. C both orders ต้องกัน role ที่ไม่ผ่านและคง local assessment ที่ไม่พึ่ง role. ทวน P0-F02 และ Frozen 14-method oracle. |
| P0 · VERIFIED · Arbitration | Grouping ใช้ semantic key และเก็บตัวแรกโดยยังขาด authority gate. | B ทั้งสอง order ยืนยัน wrong representative. ผลกว้างของ ownership filter ต่อ ambiguity ยังไม่พิสูจน์. | Eligibility ก่อน grouping + exact source selection. Foreign alternative ตกรอบและ ambiguity ของ licensed alternatives คงอยู่. เสี่ยงต่อ Shared PARTIAL และ equivalent owner retention. |
| P0 · PARTIALLY VERIFIED · Planner และ Publication | B1 ใช้ selected owner จริงและยังขาด snapshot check. Realizer และ ticket รับ semantic/text payload. | E/F trace และ native ticket 3 แขน. Final publish gate ที่ถือ proof ไม่มีใน Runtime ปัจจุบัน. | Pilot Planner ตรวจ dependencies ก่อน Realizer. Pilot Session ผูก decision กับ exact reply/turn ใน RAM. ต้องคง fallback, memory และ short-write/flush semantics. |
| P1 · VERIFIED · Clause cache lifecycle | Key ระบุ lexical edge identities และ clause flags. Snapshot isolation อาศัย lifecycle ใน `_analyze`. | Native แยก cache. G แสดง stale positive และ stale empty ที่ direct seam. Concurrent callers และเต็ม budget ยังไม่ได้ทดสอบ. | จำกัด reuse ต่อ invocation/knowledge policy ที่ตรวจได้ หรือปฏิเสธ reuse ที่ scope ต่าง. ทวน cold/warm identity, budget และ known spelling WeakKey cache. |
| P1 · PARTIALLY VERIFIED · Relation และ source provenance | Exact Relation/Endpoint/Cue ownership แยกจาก lexical grounding/canonical component proof. | B-LINK ผ่านด้วย foreign Entry แต่สำเนา Relation ถูกปฏิเสธ. RAW/NFC และ coverage failures อยู่ใน SAP baseline. | แยก lexical LINK authority จาก structural punctuation. ทวน relation oracles, RAW/NFC component mapping, whole-source coverage และ role-free endpoints. |
| P1 · VERIFIED · Invocation/Session isolation | Runtime มี exact origin check สำหรับ registered proof. Recapture ที่ seam ยังไม่มี Lattice anchor. | F 5 rejection reasons และ verdict retention. ยังไม่มี authority carrier สำหรับ transfer ระหว่าง adapter/routes. | ผูก semantic authority กับ origin เดิมและ TurnKey ปัจจุบัน. ทวน multi-frame, shared projections และ same-turn cross-analysis without retag. |
| P1 · PARTIALLY VERIFIED · Derived evidence | Lattice/recovery สามารถออก edge ที่ไม่ได้ใช้ direct Binding identity. | ตรวจ source ของ literal, expressive, spelling, graph. ยังไม่ได้ตั้ง contrast ใหม่ครบทุก adaptive route. | Tagged issuance ตามแหล่งกำเนิดพร้อม rules จำกัด scope. Positive derived and OOV paths ต้องยังทำงาน. เสี่ยงต่อ lattice budgets และ inference guards. |
| P2 · NOT TESTED · Resource retention/performance | การถือ Snapshot/issuance lineage ใน proof อาจเพิ่มอายุของ graph และ lexical path objects. | ยังไม่มี implementation หรือ profiling สำหรับแบบที่เสนอ. | วัด retention, lookup complexity และ repeated analysis หลังตัดสิน schema. รักษา benchmarks/capacity signals เดิม. |
| P2 · NOT VERIFIED · Public snapshot diagnostics | `Plan.basis` แสดง symbolic paths เดิมและ JSON ตัด owner/proof objects. | จุดที่ตัดออกตรวจจากซอร์สแล้ว. รูปแบบวินิจฉัยที่รักษา privacy และ Frozen wire ยังไม่ได้อนุมัติ. | ใช้ redacted diagnostic ในขอบสัญญาเดิม. ทวน owner-bound resolver ใน RAM และ no new persistence. |

## 10. Root Cause Mapping

1. **ช่องว่างเริ่มที่ handoff ของ trusted inputs** · `_analyze` รู้ทั้ง `knowledge`, `source` และ Lattice ทั้งชุด. สิ่งที่ `_registered_reading` รับมี `origin`, `candidate`, `path`, `rejections`. Origin ไม่มี Snapshot หรือหลักฐานว่า Lattice/derived edges ถูกออกใน invocation นี้. B/D จึงผ่านจาก record ownership ที่ถูกต้องแม้ Entry authority ผิด. [Analyzer](../experiments/thai_pilot/__init__.py#L489) · [Registration signature](../experiments/thai_pilot/__init__.py#L65)
2. **สิทธิ์ของ construction ไม่อยู่ใน claim ที่ส่งต่อ** · `_unresolved_argument` รับหรือปฏิเสธ role ด้วย knowledge แต่คืน geometry/Reference. P0 trace ต้องการ predicate, actual license, valency, complement rows และ argument reference. `_clause_relations` รับรองความสัมพันธ์ทางข้อความด้วย exact endpoint/evidence. C/E ระบุ boundary ระหว่างกลไกสองชุด. [Fragment builder](../experiments/thai_pilot/grammar.py#L1022) · [Trace specification](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#knowledge-snapshot-binding)
3. **Resource bundle identity ครอบไม่ถึง effective policy** · `_build_snapshot` hash เฉพาะ Resource. `attach_project_graph` ใช้ `replace` กับ instance โดยคง digest/Bindings. G overlay พิสูจน์ความหมายต่างกันทั้งที่สองตัวบ่งชี้เดิมเท่ากัน. [Digest](../experiments/thai_pilot/knowledge.py#L488) · [Overlay](../experiments/thai_pilot/knowledge_r15.py#L62)
4. **การตรวจซ้ำใช้ข้อมูลขาดชุดเดิม** · Planner ตรวจ selection/owners, B1 reason และ frame/relations ซ้ำ แต่ propagation chain ไม่มี Snapshot. Cache reuse ที่พ้น invocation อาศัย edges และ flags. Ticket ตรวจ delivery ของ Reply ที่สร้างแล้ว. การทวนในแต่ละชั้นต้องใช้หลักฐานที่ออก ณ แหล่งจริง. [Planner publication handoff](../experiments/thai_pilot/planner.py#L347) · [Cache](../experiments/thai_pilot/grammar.py#L1269) · [Delivery](../thai_ai/conversation.py#L393)

## 11. Proposed Architecture

**Proposed · สำหรับ Owner และ ChatGPT ทบทวนก่อนออกแบบ repair**

```mermaid
flowchart LR
    K["Compiler · ออก authority จาก final snapshot"] --> O["Invocation Registry · Snapshot, TextView และ Turn"]
    O --> G["Lattice และ Grammar · ลงทะเบียน edge และ license ที่ใช้"]
    G --> B["Admission · ตรวจ dependent claims จาก exact owner"]
    B --> A["Arbitration · เลือกหลังตรวจ authority"]
    A --> P["Planner · ทวน owner และ dependency ก่อน assert"]
    P --> R["Realizer · Frame ของ claim ที่ได้รับอนุญาต"]
    P --> T["Pilot Publication · ผูก approved reply กับ Turn"]
```

1. **Compiler ออก authority หลัง finalize effective snapshot** · ถือ object/token ใน RAM สำหรับ snapshot instance. เก็บ resource bundle digest เพื่อ diagnostics ตาม semantics เดิม และบันทึก identity/revision ของ overlays และ license policies แยก. ใช้ immutable indexes สำหรับ Binding, canonical Form และ explicit/derived license lineage. ส่ง handle หลัง `_build_snapshot` และ `attach_project_graph` เสร็จเพื่อให้ overlay ที่แบ่งใช้ Entries ยังระบุนโยบายได้. [Compiler source](../experiments/thai_pilot/knowledge.py#L488) · [Overlay source](../experiments/thai_pilot/knowledge_r15.py#L62)
2. **Invocation Registry ผูก Lattice issuance กับ AnalysisOrigin** · จับ snapshot, TextView และ Turn ครั้งเดียวที่ Analyzer. ตรวจ lexical operand จาก exact Binding และ edge ที่ Lattice ออกจริง. สำหรับ `SPACE`/`UNKNOWN`/punctuation ตรวจจาก TextView. สำหรับ transformation และ graph เก็บ derivation จาก base binding หรือ graph proof กับ source policy. Candidate registration รับเฉพาะหลักฐานที่ registry ออกและทวนกับ exact path/owner. ใช้ registry ของ invocation ควบคุมอายุข้อมูลและลดการเพิ่ม owner reference ซ้ำในทุก Entry. ทางเลือกผูก owner ไว้บน Entry โดยตรงบอก scope ของ shared Entry ใน graph overlay ไม่ได้ด้วยตัวเอง. [Lattice issuance](../experiments/thai_pilot/lexicon.py#L72) · [Existing registry](../experiments/thai_pilot/source_binding.py#L30)
3. **Proof อ้าง claim dependencies ที่ตรวจย้อนถึงแหล่งออกสิทธิ์** · Assessment slots อ้าง exact owned lexical operands. Fragment role อ้าง predicate, construction, argument slice และ record ที่ให้สิทธิ์จริง. Relation อ้าง endpoints และ cue ตามชนิด. ใช้ diagnostic paths ของ Snapshot Trace Contract ใน proof ที่มีบริบทจริง. Validate ก่อน grouping. ตัดเฉพาะ claim ที่ขาด authority. เก็บ local semantics ที่พิสูจน์ได้เองตามข้อเสนอ S/R/B และคง analysis verdict/unknown. ทวน Frozen outcomes ก่อนเปลี่ยน policy. [Trace paths](../docs/thai-pilot-r36-s2-p0-fragment-contract.md#knowledge-snapshot-binding) · [S/R/B dependencies](../docs/thai-pilot-independent-proof-contract.md#semantic-admission-and-publication-gate)
4. **Planner ทวน exact snapshot/owner/Turn และ dependency ของสิ่งที่จะกล่าว** · ใช้ invocation เดิมตรวจ selected owner แล้วทวน license, Relation และ independent boundary ตามที่ route ต้องใช้. งดเรียก assessment Realizer เมื่อสิทธิ์ของ claim ไม่ครบ. Realizer ยังเรียบเรียงจาก Frame เดิม. ที่ Pilot adapter ผูกผล admission กับ exact turn และ reply payload ก่อนส่ง ticket. Receipt ยังรับรองการส่ง. ประเมิน diagnostic/public wire และ compatibility ของ opt-in handoff ก่อนเปลี่ยน payload. [Planner gates](../experiments/thai_pilot/planner.py#L359) · [Adapter](../experiments/thai_pilot/experimental_context.py#L138)
5. **Cache แยกตาม authority และนโยบายที่ Grammar ใช้จริง** · รักษา per-invocation lifecycle. ใช้ scope guard หรือ bind cache กับ effective snapshot/parse policy เมื่อเปิด reuse. Exact lexical path identity และ scope/modal guards เดิมยังจำเป็น. ห้ามใช้ digest เดียวสำหรับ cache ที่อ่าน derived complements. Resource-only switch ทำให้ Invocation และ policy ใหม่ ของเก่ายัง resolve ได้กับ snapshot เดิมสำหรับ diagnostics. [Clause cache](../experiments/thai_pilot/grammar.py#L1269) · [Spelling identity cache](../experiments/thai_pilot/spelling.py#L105)

## 12. Test-first Acceptance Plan

| ชุดพิสูจน์รอบถัดไป | ผลรับตรวจที่ต้องตรึงก่อนแก้ Runtime |
| --- | --- |
| Issuance + effective identity | Same snapshot/exact edge ผ่าน. Foreign equal Entry, clone และ same digest with changed overlay ตกสำหรับ claim ที่ไม่มีสิทธิ์. Legitimate structural edges และ approved derivations ผ่านตาม scope. Q2 ยังถือ exact Entry, Frame และข้อความเดิม. |
| Role/license separation | SAP A/B และ valency/complement-only AB/BA คง native outcomes. Plain copied Role และ denied replay ไม่มีสิทธิ์แข่งขัน. Local Assessment คงได้เมื่อพิสูจน์อิสระ และ independent assertion ต้องมี Boundary Proof ครบ. อ้าง exact license ต้นทางผ่าน diagnostic resolver. |
| Replay + selection | Lattice path/Proof ของ Analysis หรือ Session เก่าตก แม้ values เท่ากันหรือ capture ใหม่. Valid/foreign ทั้งสอง order เลือก exact valid owner. Licensed alternatives และ Shared PARTIAL ยังให้ outcome ตาม Frozen. |
| Planner + publication | Snapshot mismatch, missing witness และ lexical cue ที่มาจากผิด owner งด assertion และ Realizer 0. Boundary หรือ Role fault คง local reasoning เท่าที่มีหลักฐาน. Multiple valid frames คง proofs และ `ABSTAIN`. Exact Reply receipt, short write, flush และ session isolation คงเดิม. |
| Cache + Transfer | Cold/warm same invocation ให้ exact Evidence. A/B และ B/A ด้วย exact/rebuilt paths ไม่ reuse policy ผิด. ทวน positive/empty cache entries, same digest graph overlay, capacity controls และ Resource-only status/license โดยไม่แก้ Python รายคำ. |
| Frozen oracle review | รัน 91 methods, 14 focused และ P0-F02 แยก. แยก assertion ที่ยืนยัน S, B, Role หรือ publication จริง. ถ้าผลที่ตรึงขัดกับ gate ที่ตรวจแหล่งได้ ให้ส่ง Owner ตัดสินก่อนเลือกแนวแก้. รักษา Expected Results และหลีกเลี่ยง fixture-specific exceptions. [Frozen mapping](thai-pilot-independent-proof-frozen-mapping.md#oracle-separation--current-source-replay) |

## 13. Regression Evidence

CPython 3.14.8, Unicode 16.0.0, macOS arm64. รัน `python3 -B -` ใช้ `unittest` และ `sys.setprofile` พร้อม audit hook. Runner ใช้ selection เดียวกับ Q2 migration. Frozen S2 ใช้ 9 โมดูล R36-S2 เดิม. Broad 427 methods คง exclusions เดิมและใช้ Q2 suite แยก. ตรวจ method IDs, failure counts, skips และ Frozen 14-method wire เทียบ baseline ได้ตรงกัน 45 บรรทัดหลักฐาน. Guard hits 0 ใน runner หลักและ runner focused. [Scope และ baseline](thai-pilot-q2-fixture-provenance-migration.md#regression)

| ชุดตรวจ | PASS | FAIL | SKIP | ERROR | Exit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Q2 Fixture Provenance | 3 | 0 | 0 | 0 | 0 |
| Frozen S2 | 91 | 0 | 0 | 0 | 0 |
| Frozen S2 · 14 methods | 14 | 0 | 0 | 0 | 0 |
| Frozen S1 | 38 | 1 | 3 | 0 | 1 |
| R35 | 10 | 0 | 0 | 0 | 0 |
| Snapshot focused | 1 | 7 | 0 | 0 | 1 |
| Cache Ownership | 4 | 0 | 0 | 0 | 0 |
| Shared PARTIAL | 9 | 0 | 0 | 0 | 0 |
| Multi-frame focused | 3 | 0 | 0 | 0 | 0 |
| Resource-only Transfer focused | 7 | 0 | 0 | 0 | 0 |
| Publication และ Session Isolation | 66 | 0 | 0 | 0 | 0 |
| Broad Regression | 416 | 8 | 3 | 0 | 1 |
| P0 Fragment Contract | 7 | 12 | 0 | 0 | 1 |
| P0 Contract Repair | 3 | 8 | 0 | 0 | 1 |
| P0 Contract Closure | 3 | 3 | 0 | 0 | 1 |
| P0 Non-Frozen | 4 | 7 | 0 | 0 | 1 |
| IPS ที่เลือก | 7 | 7 | 0 | 0 | 1 |
| PSR Native | 6 | 0 | 0 | 0 | 0 |
| SAP | 3 | 4 | 0 | 0 | 1 |

**BASELINE_RED** · Broad 8 methods คือ S1-A02 กับ FGI เดิม 7 methods. Snapshot focused 7 RED คือ P0-R02/R03/R05, NF-R06, IPS-K02/K03, SAP-K02. ในกลุ่มนี้มี 20 failing subtests และ R03 method-level 1. P0/IPS/SAP ยังคงผล baseline ตามกลุ่ม. **SKIP** · typed decoder S1 3 methods เดิม. **Unexpected Regression Failures/Errors** · 0. Frozen 91 มี 402 passing subtests. Frozen 14 มี 58 passing subtests และ positive B1 77 calls ที่ส่ง exact Frame ให้ Realizer 36 ครั้ง. Shared PARTIAL รวม 7 methods ใน dedicated module และ 2 methods จาก Evidence Repair/Partial Multiframe.

RAM probes A–H, cache/competition และ lexical Relation final runs จบ Exit 0 เพราะ assertions ใน probes ตรงกับ observations ที่ระบุ รวมผลที่ยืนยันช่องว่าง. Exploratory runs สองครั้งจบ Exit 1 จากสมมติฐานของ harness เรื่อง newline ใน sink และจากการเลือกประโยคที่ไม่ให้ two-proof anchor. แก้ probe ให้ตรวจ wire จริงของ `deliver_reply` และเลือก Frozen `TWO_ASSESSMENTS` ที่มีสอง proof. ผลสองครั้งแยกจาก Regression และไม่มีการแก้เทสต์เดิม. [Delivery wire](../thai_ai/conversation.py#L393) · [Two-assessment oracle](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L329)

## 14. Change Integrity

จับ inventory ก่อนรันชุดตรวจและเปรียบเทียบเมื่อจบโดยใช้ SHA-256, `lstat().st_mode` และ SHA-256 ของ symlink target จาก `readlink` หากพบ. ตรวจ 352 entries เดิมในขอบโครงการที่อนุญาต ครอบ Runtime, Production, Resources, Tests/Fixtures/Expected Results, CI และเอกสาร. 352 entries ตรงกัน ไม่มีรายการหายและไม่พบ symlink ใน inventory. ผลเพิ่มหนึ่งไฟล์คือรายงานนี้. ไม่มีการใช้ Git หรือเข้าถึง private paths. TASK-022 ยังคงรอ independent review ตาม Development Progress.

| ไฟล์ที่ผ่านการเทียบ | Mode ก่อนและหลัง | SHA-256 ก่อนและหลัง |
| --- | --- | --- |
| `experiments/thai_pilot/knowledge.py` | `100644` | `d38cec9c837f7c95c9711cefb13810243992d856e5e8d9451f0ce41090919e43` |
| `experiments/thai_pilot/assessment_binding.py` | `100644` | `74819065af12f5a211c55f598f8972cc6ab038013ad057a3ca119dc57fedd192` |
| `experiments/thai_pilot/concept_graph_r15.json` | `100644` | `95b1fcb9146fa9e1f1920d82e3e536f8ce46309129786801cf222b90ecfb3251` |
| `thai_ai/conversation.py` | `100644` | `1b711c3d69c4c0955df110db9581a28c76e5436dff69fff20a0afa0ab512a778` |
| `tests/test_thai_pilot_r36_s2_phase1.py` | `100644` | `35bff6359b179ac69ced9dd061299ddab96ca61d6a2ebd701d8d8139cdeb1962` |

Closing gate ผ่าน Exit 0. ตรวจ 12 Markdown files, 976 local links, 91 Frozen source anchors, 9 Mermaid flowcharts/127 edges แบบ static และ Bash syntax 3 blocks. ป้าย Current/Proposed และทิศลูกศรของสองแผนภาพในรายงานตรงกับเส้นทางที่อ้าง. README และ DESIGN ใน inventory คงเดิม.

## 15. NOT TESTED และ Remaining Risks

- Implementation ของ authority carrier/gate, concurrent reload และ lifecycle ของ snapshots ข้าม process, benchmark CPU/RAM, local supplement และ graph/recovery profiles ครบทุก construction. การ reuse cache ที่พบเป็น direct seam hazard.
- การเปลี่ยน proof-bearing reply/ticket, human/held-out, Native role-free positive และ full-source/RAW/NFC correctness ทั่วทุก Unicode components. P0/IPS/SAP baseline ยังเก็บช่องว่างของ coverage และ component mapping ตามเดิม.
- Full Suite ที่รวม Git-dependent Development Runner, external reference research รอบใหม่, clean clone, Linux/Windows/mobile, remote CI/Merge และ Mermaid แบบ render. ตรวจ Mermaid และ local links แบบ static เทียบกับซอร์ส. [Quality Gate](../AGENTS.md#source-integrity-ก่อน-commit-และ-push)

สำหรับ Independent Review ให้ตรวจข้อเสนอผูก authority หลัง graph overlay, การแยก role license ออกจาก Relation ownership และผลต่อ Frozen/P0 ก่อนกำหนดแผนซ่อม. รายงานนี้เป็นข้อเสนอจากหลักฐาน read-only. [Behavioral Contract เดิม](../docs/thai-pilot-independent-proof-contract.md)
