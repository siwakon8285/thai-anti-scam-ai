# TASK-022 · Proof Separation & Contract Reconciliation

**CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION · Experimental Thai Pilot**

S/R/B แยก proof ที่ยืนยันความหมายของ assessment, สิทธิ์ของ role ใน fragment และสิทธิ์เผยแพร่ assessment แบบอิสระ. ซอร์สและ replay รอบนี้ยืนยันว่า Runtime รวม semantic admission กับ boundary ใน B1 และใช้ UnresolvedReference เป็นเงื่อนไขของ independent focus. Native role-free ingress ยังไม่มี positive witness. Licensed PARTIAL ยังใช้ได้ทั้งสองทิศและถ่ายโอนคำใหม่ผ่าน Grammar เดิม. Frozen S2 ผ่าน 91 methods บน Runtime ปัจจุบัน. Frozen/P0-F02 ยังมี exact admission conflict. [Behavioral Contract](../docs/thai-pilot-independent-proof-contract.md) · [Native/Test-first Matrix](../docs/thai-pilot-independent-proof-test-matrix.md#native-role-free-fragment-test-matrix) · [Frozen Matrix 91 methods](thai-pilot-independent-proof-frozen-mapping.md#oracle-separation--current-source-replay)

## Current Proof Dependency and Data Flow

**Implemented and integrated · ขอบ Experimental Pilot ที่ audit**

```mermaid
flowchart LR
    I["Raw input · ข้อความต้นฉบับ"] --> T["TextView · ตัดขอบและจัด NFC พร้อม origins"]
    K["KnowledgeBase · Entry และ licenses"] --> L["Lexical lattice · paths และ SPACE"]
    T --> L
    L --> G["Grammar · typed Frame, Reference และ Relation"]
    G --> O["Registration · exact path และ CandidateOwner"]
    O --> F["B1 preflight · assessment และ boundary ใน gate เดียว"]
    F -->|ผ่าน| A["Arbitration · grouping, unknown rank และ selection"]
    A --> P["Planner · ตรวจ B1 ซ้ำตาม projection"]
    P -->|assertion| R["Realizer · รับ Frame"]
    P -->|งด assertion| U["Nonassertive Plan · งดหรือถาม"]
    R --> M["Reply · ถ่ายทอดข้อความและ strategy"]
    U --> M
    M --> Q["Publication · ticket, write, flush และ receipt"]
```

| จุด | สร้างและตรวจอะไร | จุดที่ evidence หายหรือ capability ยังขาด |
| --- | --- | --- |
| TextView → Lattice | normalize_text ตรวจ RAW ก่อน strip+NFC. view สร้าง per-NFC-component origins และ shared groups. build_lattice สร้าง Lexeme กับ aggregate Evidence. paths เดินต่อกันจาก 0 ถึงปลาย NFC. | Edge Evidence เก็บ spans และ mapping class. Lattice รู้ protected Latin/decimal, SPACE และ punctuation. Admission ยังไม่ได้ทวน component witness ตลอด path. [Normalization](../thai_ai/normalization.py#L23) · [TextView](../experiments/thai_pilot/orthography.py#L54) · [Lattice](../experiments/thai_pilot/lexicon.py#L72) |
| Grammar และ Cache | _assessment_reading สร้าง grounded slot indices. _unresolved_argument อ่าน predicate, complement/valency หรือ origin cue แล้วตัด argument slice ก่อน aspect. _argument_fragment ส่งออก Act, Reference และ unknown envelope. _sequence ผูก dot และ licensed endpoint. | Reference เก็บ label และ argument evidence โดยไม่มี predicate-license proof ที่ handoff. parse ตัด SPACE ก่อน clause composition. ไม่มี native opaque endpoint. Cache scope เดิมผูก ordered edge identity และ parent policy ใน Analysis. [Grammar](../experiments/thai_pilot/grammar.py#L454) · [Argument slot](../experiments/thai_pilot/grammar.py#L1022) · [Boundary](../experiments/thai_pilot/grammar.py#L1131) · [Parse ingress](../experiments/thai_pilot/grammar.py#L1224) |
| Registration และ B1 | Analyzer ส่ง snapshot เข้า lattice/parse แต่ AnalysisOrigin มี view/turn. from_reading เก็บ exact path. _assessment_clause ตรวจ local contiguous path, Evidence identity, grounding, polarity และ scope. _clause_relations ตรวจ owned cue/Acts, contains และ overlap แล้ว B1 คืน AssessmentProof. | Shape guard ตรวจ bounds; independent_reading ต้องมี Reference. B1 preflight ทิ้ง local semantic slots เมื่อ relation gate ตก. Owner ไม่มี snapshot handle และไม่มี R proof ที่ทวน authority. [Analyzer](../experiments/thai_pilot/__init__.py#L501) · [Registry](../experiments/thai_pilot/source_binding.py#L13) · [Shape guard](../experiments/thai_pilot/model.py#L157) · [B1](../experiments/thai_pilot/assessment_binding.py#L382) · [Independent focus](../experiments/thai_pilot/sufficiency.py#L21) |
| Arbitration และ Selection | _semantic_key รวม references; _shared_partial อ่าน Role และ phrase properties. Rank รวมความยาว unknown. Registry เก็บ equivalent owners และ selected owner ตาม identity. | Relabel THEME → ORIGIN เปลี่ยน verdict ทั้ง AB/BA ใน IPS-A01. Unknown ที่สั้นเทียมผ่าน ranking/handoff. Recovery อ่าน reference bounds และ recognized properties ก่อนมี R proof. [Keys](../experiments/thai_pilot/__init__.py#L41) · [Recovery](../experiments/thai_pilot/__init__.py#L589) · [Rank](../experiments/thai_pilot/__init__.py#L675) |
| Planner → Realizer | Planner ระบุ projection owner และตรวจ B1 ซ้ำ. assessment_clause รับ Frame และเรียบเรียง attribution/polarity. Multi-frame ที่ตรวจเก็บ admissions และ ABSTAIN. | เมื่อ B1 ปฏิเสธไม่มี S trace แยก. Source-less preview ของ Frozen S1 เรียก formatter body เดียวกับ assertion และต้องแยกจาก publish route ตามบทบาท interface. [Planner](../experiments/thai_pilot/planner.py#L343) · [Preview branch](../experiments/thai_pilot/planner.py#L435) · [Realizer](../experiments/thai_pilot/realization.py#L18) |
| Reply → Publication | step เลือก Plan แล้ว _checked_reply ส่งข้อความและ strategy. Ticket ผูก reply digest. deliver_reply ตรวจ write count และ flush. Memory write มี gate และ receipt ของตน. | Reply/ticket ไม่มี S/R/B binding. PUBLISHED ใช้กับ fallback ได้ จึงไม่ใช่ข้อพิสูจน์ assessment authority. [Reply handoff](../experiments/thai_pilot/experimental_context.py#L50) · [Session step](../experiments/thai_pilot/experimental_context.py#L138) · [Digest](../thai_ai/conversation.py#L322) · [Delivery](../thai_ai/conversation.py#L393) |

## Exact Contract Conflict and Owner Decision

**Witness ที่รันใหม่.** คำสั่ง `python3 -B -` ใช้ Frozen partial_reading และ registry สร้าง exact owned proposal แล้วเรียก _assessment_clause, B1 และ Planner จริง. Exit 0. Source «เขาไม่ดี.ซซซ» มี coordinate [9,12) ของ bare OOV และ Reference label THEME โดยไม่มี fragment predicate. Intact ได้ clause slots subject/negation/quality, B1 ACCEPTED, ACKNOWLEDGE_SCOPED, Realizer 1. ถอดเฉพาะ offered Relation ได้ clause slots ชุดเดิม, B1 MISSING_RELATION, ABSTAIN, Realizer 0. Native public pipeline ของ source เดียวกันเป็น UNSUPPORTED, unknown ((9,12),) และ selected ว่าง. Probe synthetic capture ไม่ยืนยัน snapshot authority. [Frozen fixture](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L20) · [Frozen B1 oracle](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L29) · [P0-F02](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L30)

| Oracle | พยานและผลตัดสิน |
| --- | --- |
| Coordinate | P0-F01 รักษา RAW/NFC รวม [9,12). Geometry ใช้ยืนยันตำแหน่ง |
| Assessment Semantic | Frozen 14 แขนบวกต้องได้ B1 proof ของ assessment และ/หรือ Realizer จาก Frame เดิม. S ที่มีหลักฐานครบคงอยู่ได้แม้ R ตก. Synthetic capture ไม่มี trusted snapshot และบาง direct controls เช่น fixture.q2 ยังสร้าง sense เอง |
| Fragment Role Authority | Bare THEME/ORIGIN ไม่มี grounded fragment predicate หรือ argument licensing. Frozen 14 ไม่ได้กำหนด R proof. P0-F02 ใช้การขาด R ไปปฏิเสธ combined B1, Planner และ intake ซึ่งขัดกับ Frozen ที่ seam เดียวกัน |
| Independent Boundary | Frozen รักษา cue/Relation/endpoint identity ของ typed fixture. Native GC-G01 ตรึง bare OOV คั่นด้วยจุดทั้งสองทิศให้เป็น UNSUPPORTED. การอนุญาต role-free จากจุดเดี่ยวหรือรูปแบบย่อหน้ายัง OWNER_DECISION_REQUIRED |
| Publication | Trace ใหม่ของ 14 methods มี B1 positive bare calls 77 ครั้ง, assessment Realizer 36 ครั้งใน 12 methods และ receipt 0. P0-F02 ตรึง forced handoff ให้ Realizer 0. GC-J03 ยืนยัน delivery นอกกลุ่มนี้ด้วย licensed native input |

**Exact wire เพิ่มเติม.** S2-N06 แขน unknown ทับ assessment ตรึง CLARIFY และไม่มี admissions. นโยบายงด assertion สอดคล้อง แต่ถ้าบังคับ Plan.strategy เป็น ABSTAIN ทุก boundary/source fault จะขัดผลโดยตรง. Frozen S1 ยังตรึงข้อความ source-less typed preview. หากแยก preview formatter ต้องคงผล preview และปิดสิทธิ์ส่งเข้า public assertion/delivery. ทั้งสองเรื่องติด Owner decision ที่ exact API/wire. [Frozen S2-N06](../tests/test_thai_pilot_r36_s2_phase1.py#L547) · [S1 preview](../tests/test_thai_pilot_r36_s1.py#L784) · [Session receipt](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L890)

| ทางเลือกให้ Owner ตัดสิน | ผลกระทบ |
| --- | --- |
| **รับ S/R/B และอนุมัติงาน reconciliation แยก** | กำหนด P0 role oracle ให้ตรวจ R denial และ S+B publication คนละหน้าที่. รักษา strict owner/snapshot/coverage. Positive fixtures ต้องได้ trusted ingress และ native role-free ต้องมี independent structural witness. ต้องได้รับอนุมัติก่อนแก้ fixture หรือ exact legacy wire |
| ตรึง Frozen และ P0-F02 เป็น executable gates พร้อมกัน | ผลตรงข้ามสำหรับ B1/Planner เดียวกันคงอยู่. การรับ native role-free ยังรอข้อยุติ |
| เลือก fail-closed ต่อ provenance/boundary ที่ยังไม่พิสูจน์ | รักษา strict evidence ของ P0. Frozen synthetic positive assertions จะขัดเมื่อเปิด gate; ต้องรับผลกระทบและตัดสินวิธีทดสอบจาก provenance จริงก่อนเปลี่ยนระบบ |

เสนอทางเลือกแรกเพราะแยกสิทธิ์ของ assessment โดยคงมาตรฐาน evidence ของ P0. ระหว่างรอผลให้ถือ disputed cases เป็น OWNER_DECISION_REQUIRED และหยุดก่อน Runtime.

## Native Evidence and Resource-only Transfer

ใช้ `python3 -B -m unittest -q tests.thai_pilot_proof_reconciliation_audit` Exit 0. Guarded replay นับ **6/6 methods, 38/38 subtests**. PSR-N01/N02 ไม่เรียก Realizer ทั้ง 18 arms ที่มี layout/abbreviation/number/punctuation. PSR-N03 licensed positives ผ่าน 8 arms ทั้งสอง clause orders, canonical reorder และ whitespace พร้อมหนึ่ง Realizer ต่อ arm จาก exact owner. PSR-N04 คง bare-dot negatives สองทิศ. PSR-N05 ใช้ THEME/ORIGIN ที่มี license จริงใน RAM และกลับ resource row order ทั้งสองแขนยัง AMBIGUOUS, Realizer 0. [Native tests](../tests/thai_pilot_proof_reconciliation_audit.py)

PSR-K01 ใช้ snapshot A เดิมเทียบ B ที่ compile สอง MOVE surface «ขึม» และ «ฉูง» พร้อม DESTINATION/ORIGIN. Runtime และ options เหมือนกัน. A งด assertion ของคู่นี้ 4/4 arms. B ประกอบ licensed endpoint และตอบทั้งสองทิศ 4/4 arms พร้อม 1 Realizer ต่อ arm. ตรวจ exact lexical head ใน selected owner เทียบ Entry ที่ B ออกให้. ผลอยู่ในสอง MOVE constructions. Proof-grade snapshot binding ที่ handoff ยังขาด. Frozen LINK/QUALITY และ native predicate license controls ผ่านในขอบที่ทดสอบ. [PSR-K01](../tests/thai_pilot_proof_reconciliation_audit.py#L125) · [LINK](../tests/test_thai_pilot_r36_s2_milestone2.py#L24) · [QUALITY](../tests/test_thai_pilot_r36_s2_milestone3.py#L74)

Exploratory `python3 -B -` Exit 0 เก็บ observed values จาก native pipeline. E01 dot+space/LF/CRLF/blank line ทั้งสองทิศเป็น UNSUPPORTED/COMPLETE, zero candidates และ zero Realizer ทุกแขน 10/10. อีก 2 alternate-focus cases ให้ verdict ตรงกัน. E02 ทั้ง 8 arms เก็บ OOV islands และ coordinates โดยไม่มี independent assertion. E04 ทั้ง bare/known licensed fragment, สอง clause orders และ full/short sink รวม 8 arms. Full sink ของ bare OOV ได้ PUBLISHED สำหรับ fallback โดย Realizer 0. Licensed positive ได้ PARTIAL/ACKNOWLEDGE_SCOPED และ Realizer 1 ทั้ง full/short. Short จบ PUBLICATION_UNCONFIRMED. Memory เป็น original snapshot ทุกแขน. Probe สอง Sessions เพิ่มเติมยืนยัน proof owner ผูก TurnKey ของ Session ตน.

## Source Coverage and RAW/NFC Provenance

| ชั้นตรวจ | หลักฐานปัจจุบัน | เงื่อนไขที่ยังต้องยืนยัน |
| --- | --- | --- |
| Whole TextView | PSR-N03 ตรวจ RAW/NFC, fragment extent และ unknown ไม่ทับ cue. E02 «เขาไม่ดี. ซซซ<TAB>ฬฬฬ» เก็บ NFC islands [10,13)/[14,17) กับ TAB [13,14). Latin abbreviation และ decimals เป็น OPAQUE. จุดใน «ม.ค.» ยัง export เป็น PUNCTUATION โดยไม่มี independent assertion | classify ทุก edge และ RAW trim. ตรวจ full path continuity กับ role/opaque endpoint. คง layout ภายใน envelope. ใช้ coverage ที่พิสูจน์แล้วในการ rank |
| Origins ราย component | TextView เก็บ canonical origins. «ปุ้ม» ใน public probe เป็น COVERING. IPS-U02 ผ่าน reordered components, closed shared group และ natural UNAVAILABLE. IPS-U01 กับ IPS-P01 ปฏิเสธ wrong RAW cue และ copied Relation | เทียบ origin sets จาก original view ทุก component. แยก unavailable จริงจาก forgery. Preserve valid non-one-to-one mappings |
| Known gaps | IPS-C01 shortening/gap และ IPS-C02 lexical tail นอก Acts ยังถึง Realizer. IPS-U03 transposition/omission ที่คง bounding span ยังถึง Realizer | Validate partition และ component mapping ก่อน Arbitration แล้วตรวจ selected proof ซ้ำใน Planner |

Wrong boundary, lost content และ forged origins ทดสอบที่ controlled admission หลังได้ native anchor. Public caller ส่งข้อความและไม่มีช่องให้ป้อน mutated spans. ผลนี้วัด guard gap ที่ seam. [Coverage contract](../docs/thai-pilot-independent-proof-contract.md#source-coverage-contract) · [Controlled tests](../tests/test_thai_pilot_independent_proof.py#L236)

## RED/GREEN และ Regression

CPython 3.14.8 / Unicode 16.0.0 / Darwin arm64. ใช้ `python3 -B -` กับ unittest และ audit hook ปิด subprocess/network/writes/private paths. Guard hits 0. Frozen เลือกเก้า executable modules ตาม matrix และ instrument ครบ 91. Broad ใช้ tests/test_thai_pilot*.py โดยแยก IPS/P0 และเพิ่ม Session/Publication ตาม selection เดิม. ตัดสี่ methods ที่ต้องใช้ subprocess หรือ temporary file I/O. [ตัวเลือกและ exclusions](thai-pilot-independent-proof-reconciliation.md#12-regression)

| ชุด | Methods PASS / RED / skip | Subtests PASS / RED | Exit |
| --- | ---: | ---: | ---: |
| Frozen S2, 91 | 91 / 0 / 0 | 402 / 0 | 0 |
| Frozen S1/Phase 1, 42 | 38 / 1 / 3 | 209 / 0 | 1 |
| R35, 10 | 10 / 0 / 0 | 45 / 0 | 0 |
| Selected Session/Publication, 66 | 66 / 0 / 0 | 483 / 0 | 0 |
| Terminal session live | 4 / 0 / 0 | — | 0 |
| Broad, 427 | 416 / 8 / 3 | 1813 / 26 | 1 |
| P0 Contract, 19 | 7 / 12 / 0 | 42 / 78 | 1 |
| P0 Repair, 11 | 3 / 8 / 0 | 37 / 41 | 1 |
| P0 Closure, 6 | 3 / 3 / 0 | 20 / 18 | 1 |
| P0 Non-Frozen, 11 | 4 / 7 / 0 | 68 / 91 | 1 |
| IPS controls ที่เลือก, 14 | 7 / 7 / 0 | 22 / 13 | 1 |
| PSR Native controls, 6 | 6 / 0 / 0 | 38 / 0 | 0 |

- **BASELINE_RED** · Broad มี S1-A02 method failure และ FGI 7 methods / 26 failing subtests ตามเดิม. Typed-decoder skips สามรายการคงเดิม. ทุกชุด errors 0. ไม่พบ failure ใหม่ใน selected Regression.
- **P0** · Contract RED เดิมนับแยก. Repair มี R03 ระดับ method เพิ่มจาก 41 failed subtests. P0-F02 คง 6 failures ที่ B1, handoff และ intake เป็น conflict replay.
- **Delta** · IPS-B01 RED ระดับ method. A01 (2), C01 (4), C02 (1), K02 (2), K03 (2), U03 (2) RED ระดับ subtests. IPS-F01/S01/A03/K01 และ future bare-dot acceptance ติด policy/fixture assumptions ตาม matrix. คงผลและ Expectations ของรอบก่อน. GREEN ของ Runtime ใหม่เป็น NOT_TESTED.

## Root Cause and Regression Risk Register

| ประเด็น | สถานะ | ความเสี่ยงและพฤติกรรมที่ต้องรักษา |
| --- | --- | --- |
| S/B coupling | NOT VERIFIED · B1 probe และ IPS-B01 | Retain semantic proof เมื่อ boundary ตกและปิด assessment Realizer |
| Role licensing / nested nominal ownership | NOT VERIFIED · IPS-A01, FGI-L01/L02/O01 และ P0-A08/A09 | Role label หรือ nested evidence อาจแทน predicate/argument license. รักษา licensed ambiguity และ exact ownership |
| Coverage / RAW/NFC | NOT VERIFIED · IPS-C01/C02/U03; U01/U02 positive guards ผ่าน | Unknown เทียมอาจชนะ rank; wrong origins ผ่านเมื่อ hull เท่า. รักษา canonical/shared groups ที่ verify ได้ |
| Snapshot provenance | NOT VERIFIED · IPS-K02/K03, P0-R03; PSR-K01 native ผ่าน | Same-value Entry หรือ digest ไม่ให้ handle authority. Re-derive complement/valency ใน invocation เดิม |
| Independent boundary / native role-free | PARTIALLY VERIFIED · native licensed controls ผ่าน, bare E01/E02 ไม่ถึง admission | แยก punctuation/decimal/abbreviation/layout cues จาก structural proof |
| Arbitration / Shared PARTIAL | PARTIALLY VERIFIED · IPS-A02, PSR-N05 และ Frozen shared controls ผ่าน. A01/coverage RED | การตัด unauthorized label อาจเปลี่ยน selected shape. คง licensed competition และ explicit owner |
| Cache / Nested Grammar / legacy scope | PARTIALLY VERIFIED · Frozen GCX/M2/GC ผ่าน, FGI-A01 RED | รักษา ordered lexical evidence, parent/scope policy, legacy endpoint guards. Snapshot-aware recovery/graph ยังรอ |
| Multi-frame | VERIFIED ในขอบเดิม · Frozen และ IPS-N01 | คง per-frame proofs และ abstain หากประกอบ assertion ไม่ได้ |
| Resource-only Transfer | PARTIALLY VERIFIED · PSR-K01, Frozen LINK/QUALITY และ IPS-K04 | Native grammar รับ resource ใหม่. ยังต้องพิสูจน์ snapshot/Role trace ใน Planner |
| Session / Publication / Realizer | PARTIALLY VERIFIED · Frozen receipt, E04 และ selected sessions | Reply digest รับรอง delivery identity, proof lineage ยังขาด. Preserve receipt/turn isolation และ memory permissions |

## NOT TESTED และ Change Integrity

ยังไม่ทดสอบ Runtime ใหม่, native role-free positive admission, snapshot-bound proof ผ่าน Planner/Reply/ticket, proof composition เมื่อ shared RAW group พาดข้าม scope, snapshot-aware repair/graph cache, independent human evaluation, sealed held-out, performance, Linux, Windows, mobile, Owner clean clone, Mermaid rendering, Owner Full Suite, remote CI และ Merge. Full Suite discovery รวม Development Runner ที่เรียก Git จึงใช้ guarded selection. [Full suite](../scripts/run_tests.py) · [Development Runner](../scripts/development_runner.py)

- **Source integrity** · ตรวจ path, mode และ SHA-256 ของ inventory เดิม 344 entries. ตรง 339 entries รวม Runtime, Knowledge Resources, Frozen fixtures, existing executable tests, dependency pins และ CI. เปลี่ยน README, DESIGN, Contract, Test Matrix และ Frozen mapping. เพิ่มรายงานนี้กับ non-Frozen native audit module ที่เรียกโดยระบุชื่อ. ไม่มี entry หาย. Existing Expectations อยู่ในชุดเดิมและรายงานประวัติ. TASK-022 ยัง unchecked. [Development Progress](../DESIGN.md#development-progress)
- **Documentation Consistency** · ตรวจ 7 Markdown files, 743 local links/anchors, fences/whitespace, 91 source anchors จาก overlay และ 6 test method names ใหม่. `bash -n` ผ่าน README shell blocks 3 รายการ. README Python examples 3 รายการและ boundary examples 4 รายการผ่าน. `python3.14 --version` คืน 3.14.8. `PIP_DISABLE_PIP_VERSION_CHECK=1 .venv/bin/python -B -m pip check` คืน `No broken requirements found`. `.venv/bin/python -B -m unittest -q tests.terminal_session_live` ผ่าน 4/4. Exit 0 ทุกคำสั่งในขอบนี้; ใช้ venv เดิม.
- **Architecture Diagram Review** · Static syntax, node declarations, edge labels, direction และ subgroup balance ผ่าน 6 Mermaid flowcharts / 99 edges. เทียบ README Production lifecycle และ Pilot registration/arbitration/Planner กับ Runtime. แผนภาพในสัญญาใช้ป้าย Proposed. แผนภาพในรายงานเดินตาม source audit ปัจจุบัน. ตรวจแบบ static; rendered view ยัง NOT_TESTED.
