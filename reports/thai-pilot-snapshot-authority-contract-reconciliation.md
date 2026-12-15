# TASK-022 · Snapshot Authority Contract Reconciliation

**`SNAPSHOT_AUTHORITY_CONTRACT_RECONCILIATION_READY_FOR_INDEPENDENT_REVIEW` · `CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION`**

เอกสารเสนอเส้นทางเดียวจาก finalized Knowledge Graph ถึง Realizer โดยแยก Resource Digest, canonical Graph Fingerprint และ Snapshot Identity. Proof แยก S, R, B และ C ตาม dependency. Independent assertion ต้องผ่าน S+B+C และใช้ R เฉพาะ claim ที่อ้าง Fragment Role. Exact Frozen/P0-F02 conflict ยังอยู่ที่ operation และ payload เดียวกัน จึงยังไม่ผ่าน gate ก่อน Runtime Implementation. [Revised Contract และ Mermaid](../docs/thai-pilot-snapshot-authority-contract.md) · [Exact Wire](../docs/thai-pilot-independent-proof-contract.md#exact-wire-contract--final-adjudication) · [Final Matrix](../docs/thai-pilot-snapshot-authority-test-matrix.md)

## Source of Truth และขอบตรวจ

อ่าน AGENTS, README, DESIGN ถึง H-149, Independent Proof/P0 contract, Snapshot Authority contract/matrix เดิม 16 cases และรายงาน Q2 migration. ไม่พบ `PROJECT_CONTEXT.md` ในพาธที่อนุญาต. ใช้ DESIGN และเอกสารจริงที่ลิงก์จากประวัติ. เทียบ Frozen S2 13 ไฟล์ โดยอ่าน docs 4 ฉบับและตรวจ AST/compatibility rows ของ executable methods 91 รายการใน 9 modules. ตรวจ Current Compiler, Lattice/Grammar, registration, selection, B1/Planner และ Realizer ก่อนแก้เอกสาร. [History H-149](../DESIGN.md#h-149--featv01-contextual-conversation--task-022-snapshot-authority--candidate-provenance-contract) · [Frozen 91-method Mapping และ Exact Replay](thai-pilot-independent-proof-frozen-mapping.md)

## Exact Wire และผลตรวจ

ใช้ CPython 3.14.8, Unicode 16.0.0 บน macOS arm64. รัน `python3 -B -` กับ guarded `unittest`, `sys.setprofile` และ RAM probes. Guard ปิด subprocess, network, writes และ private paths ใน test/probe process. Trace อ่าน exact object bindings ที่ Runtime คืนจริง.

| หลักฐาน | ผลที่ตรวจได้ | Exit |
| --- | --- | ---: |
| Frozen S2 | 91/91 methods และ 402/402 subtests. ในกลุ่ม 14 methods พบ B1 `ACCEPTED` 77 ครั้งและ Realizer 36 ครั้ง. คง proof owner, Frame, cue, Relation/endpoints ตาม mapping. | 0 |
| Same-object Exact Wire | จับ intact Frozen direct proposal แล้วเรียก B1 กับ exact view/selection/owner/Frame/Relation เดิม. ได้ `ACCEPTED` พร้อม proof. Existing P0 negative helper ปฏิเสธ payload เดียวกัน. Forced exact handoff ให้ `PARTIAL/ACKNOWLEDGE_SCOPED`, owned basis และ Realizer 1 ตาม Frozen. | 0 |
| P0-F01–F03 | 2/3 methods, 11 passing subtests และ 6 Behavioral RED จาก F02. Direct B1 กับ THEME/ORIGIN 2, forced handoff 2 และ intake AB/BA 2. Expected ของ F02 คือ no proof; forced `PARTIAL/ABSTAIN` กับ basis ว่าง/0; และ intake ไม่มี candidate. ไม่มี test/fixture error ในรอบที่จบ. | 1 |
| Q2 Provenance | 3/3 methods และ 10/10 subtests. Exact compiler Entries ทั้งห้าตำแหน่ง, owning path, proof/Frame, modifier NEG และ exact Realizer input ยืนยันได้. Foreign-snapshot negative ตกใน fixture ก่อน Planner. Origin ที่ actual B1 ยังไม่มี snapshot. | 0 |
| RAW/NFC | Leading whitespace รักษา RAW offset. Thai canonical reorder เปลี่ยน origins เป็น `((0,), (2,), (1,))` และ whole span `COVERING`. U+0344 เกิด shared RAW group ที่ whole span `COVERING` และ split `UNAVAILABLE`. Transpose RAW components ของ «ซซซ» ซ้ำและ quality «ดี» โดยคง union/bounding span เดิมทำให้ B1 ปัจจุบันยัง `ACCEPTED`. | 0 |
| Native resource-only | Bare/overlay ใช้ digest และ exact Entry table เดิม. เพิ่ม WASH → ขัน เฉพาะ overlay และ native AB/BA ให้ `UNSUPPORTED, SUPPORTED, SUPPORTED, UNSUPPORTED`. SAP-K01 valency/complement 2×2 ผ่าน 1 method / 8 subtests. เปลี่ยน resource กับ effective graph ใน Runtime เดิม. | 0 |

Probe harness รอบแรกเรียก assertion mixin โดยไม่มี unittest base และ resource runner อ้างชื่อ class ผิด. แก้เฉพาะ inline probes แล้วรันครบตามตาราง. ไม่ใช้ tooling errors แทนผล Regression. Broad, P0/SAP อื่น, S1-A02 และ decoder skips ใช้หลักฐานย้อนหลัง พร้อม denominator ของรอบนั้น. [Regression Evidence เดิม](thai-pilot-snapshot-provenance-architecture-audit.md#13-regression-evidence)

## Root Cause Mapping

| Root cause | ตำแหน่งและผล | Contract / Oracle |
| --- | --- | --- |
| Resource digest ครอบ source bundle แต่ไม่ครอบ overlay | `_build_snapshot` hash Resource. `attach_project_graph` คืน graph/complements ใหม่โดยแชร์ Entry และ digest. | Manifest canonical ที่รวม effective data, ordered precedence และ policies. Handle แยกจาก fingerprint. SA-04, SA-16, SA-17. [Compiler](../experiments/thai_pilot/knowledge.py#L488) · [Overlay](../experiments/thai_pilot/knowledge_r15.py#L62) |
| Origin ไม่ถือ provenance ของ snapshot/edge | `_analyze` รู้ KnowledgeBase แต่สร้าง `AnalysisOrigin(view, turn)`. Registration ตรวจ owned path/Relation โดยยังตรวจ issuer ของ snapshot ไม่ได้. | Trusted issuance และ exact origin/Graph Fingerprint. SA-01–SA-08, SA-15. [Origin construction](../experiments/thai_pilot/__init__.py#L489) · [Candidate registry](../experiments/thai_pilot/source_binding.py#L19) |
| B1 รวม local S กับ boundary shape และส่ง RelationProof | `independent_reading` ตรวจการมี Reference ส่วน `admit_assessment` ตรวจ slot/Relation. ไม่มี effective license proof ของ role, C ledger หรือ independent verdict ของ S. | แยก S/R/B/C และ gating ก่อน rank/Realizer. SA-08–SA-10, SA-14, SA-20. [Independent reading](../experiments/thai_pilot/sufficiency.py#L21) · [B1](../experiments/thai_pilot/assessment_binding.py#L382) |
| RAW/NFC check เชื่อ aggregate Evidence ที่ derive จาก view เดิม | Valid shape, bounds และ span equality ยังเหมือนเดิมเมื่อสลับ internal origins ใน TextView. Coverage ของ Candidate ยังต้องตรวจ leafs ทั้ง input. | Trusted component recomputation เทียบ actual RAW, ordered occurrence tags และ full coverage. SA-18/19. [Source mapping](../experiments/thai_pilot/orthography.py#L101) · [Clause validation](../experiments/thai_pilot/assessment_binding.py#L199) |
| Semantic grouping เห็น Role ก่อนมี R proof | Reference อยู่ใน semantic key และ shared arbitration ตรวจ Role label. Prior tests/probes เห็น declared role เปลี่ยน candidate grouping ได้. | ใช้ validated claims/coverage. คง valid candidate, licensed ambiguity, explicit projection และ proof per owner. SA-08/09/20. [Semantic keys](../experiments/thai_pilot/__init__.py#L41) |
| Clause cache seam ขาด snapshot/scope guard | Native cache ใหม่ทุก Analysis. Exact reused path ที่ถูกส่งข้าม snapshot ที่ seam อาจ reuse stale positive หรือ empty arm ตามผลก่อนหน้า. | Scope ต้องรวม analysis/session, graph authority, issued path และ parent policy. คง native hit. SA-11/12. [Cache key](../experiments/thai_pilot/grammar.py#L1269) · [Prior cache controls](thai-pilot-snapshot-provenance-architecture-audit.md#7-cache-isolation) |

## Generalization และ Regression Risk Register

| ความเสี่ยง | สิ่งที่ต้องคงและหลักฐานก่อนเปิด Gate |
| --- | --- |
| Permission leakage หรือ over-rejection | Compiler route ต้องรองรับ exact Entry ที่ใช้ร่วมกันอย่างถูกต้อง โดย reissue edge และตรวจ effective permission ต่อ Analysis. SA-04/13/17 แยก digest, fingerprint, issuer และ valency/complement. Native WASH และ SAP เป็นหลักฐาน transfer เฉพาะ constructions ที่ตรวจแล้ว. |
| Partial Understanding หายหรือ OOV ถูกตัด | จัด UNKNOWN เป็น content และบังคับ C ครบทั้ง TextView. Candidate ที่ครบยังแข่งได้สอง orders. Grounded clause ที่ใช้ B/C จริงยังตอบได้แม้ R ตก. SA-08/09/18/20. |
| Unicode normalization ทำ evidence false positive หรือ false negative | คง component tags, canonical ordering, shared group และ natural UNAVAILABLE. ใช้ positive Thai reorder และ negative equal-union mutation. SA-19. |
| Proof ownership หรือ Frozen strategy เปลี่ยน | Exact Q2, multi-frame, legacy guards, A/B กับ B/A และ S2-N06 overlap ต้องตรวจผลจริงแยก. SA-09/10/14/15. Native role-free boundary conditions ยังต้องพิจารณา. |
| Cache หรือ session กลบ provenance | Scope ผูก snapshot/analysis/parent policy และ current turn. Rebind semantic structure ถ้ามีกลไก future reuse. SA-06/07/11/12. |
| ค่าใช้จ่าย compiler/selection และความปลอดภัยของ publication | Canonical fingerprint ออกหลัง finalize, verify exact context ก่อน rank และ Planner. Proof ที่เก็บเพื่อวินิจฉัยใช้แทน permission ไม่ได้. เวลา, RAM และ concurrency ยังไม่วัด. |

ศึกษาจาก PyBot `_word_index` ที่ revision `7d63c7f` เพื่อเทียบ object lifetime กับ lookup reuse. Pilot ต้องตรวจ license/owner เพิ่มเพราะ cache เก็บ clause readings ที่ถือ evidence. UAX #15 ใช้เป็นฐานของ canonical normalize ส่วน tagged RAW provenance และ C เป็นกติกาของโครงการ. Python Standard Library รองรับ deterministic JSON bytes เมื่อกำหนด projection และ ordering ชัดเจน. ข้อเสนอนี้ใช้ schema, lexical classes และ construction policies สำหรับเพิ่มความรู้โดยไม่แก้ Python รายคำ. [Pinned PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L4262) · [UAX #15](https://www.unicode.org/reports/tr15/tr15-58.html#Norm_Forms) · [Python JSON](https://docs.python.org/3.14/library/json.html#json.dumps)

## Owner Decision Register

| เรื่องที่รอตรวจรับ | ข้อผูกพันก่อนเริ่ม Runtime |
| --- | --- |
| **Frozen intact vs P0-F02 · CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION** | ตัดสินการแยก coordinate/diagnostic, lawful assessment publication และ strict Role denial ให้ executable oracles สอดคล้องภายใต้ขอบที่ Owner อนุมัติ. ขณะที่ exact oracles เดิมตรงข้ามกัน ต้องรักษาทั้งสองและไม่เปิด strict gate. การแยก S/R/B/C อธิบาย dependency แต่ไม่ได้เปลี่ยน verdict ของ wire เดิม. |
| **Frozen S2-N06 overlap** | Frozen ต้อง `CLARIFY*` และไม่มี admissions. Proposed forced B/C failure ใช้ `ABSTAIN`. ตัดสินว่ากรณีนี้เป็น safe clarification route ที่พิสูจน์ได้จริง หรือเป็น exact forced handoff fault ที่ต้องใช้ oracle แยก. ยืนยันตาม ingress/operation และห้ามใช้ Test ID เลือกทาง. |
| **Q2 / trusted typed ingress** | H-148 ยืนยัน compiler-issued Entries แล้ว. อนุมัติ ingress ที่พา exact compiler/analysis witness ผ่าน common authority verifier โดยคง five Entry identity, Frame, proof และ Frozen reply. Snapshotless replay ยังใช้ได้เพื่อวินิจฉัย temporary baseline ตาม scope เดิม. |
| **Native role-free B, complete C และ fingerprints** | ตรวจรับ production-independent Pilot grammar conditions สำหรับ opaque endpoint, field inclusion/precedence ของ canonical manifest และ source/control coverage. คง licensed fragment behavior และ role-free ที่มีหลักฐานครบ. ก่อนผ่าน SA-17–SA-20 ยังไม่อ้าง native หรือ strict compatibility. |

## NOT TESTED

Runtime ที่ใช้ canonical Graph Fingerprint และ strict issuer/fingerprint admission, native role-free publication ตาม Proposed contract, C/RAW validator ใหม่, cross-snapshot cache guard หลังแก้, post-change Frozen compatibility และ SA-01–SA-20 ยัง NOT_TESTED. Broad/Owner Full Suite, Remote CI, Linux/Windows, performance/concurrency, held-out และ surface human evaluation อยู่นอกผลของรอบนี้.

## Change Integrity และ Closing Gate

- **Integrity ·** เทียบ manifest 355 รายการก่อนงานกับ 356 รายการหลังงาน. ตรงกัน 349 รายการ. เปลี่ยน Markdown เดิม 6 ไฟล์ เพิ่มรายงานนี้ 1 ไฟล์. ไม่มีไฟล์เดิมหาย. SHA-256 รายไฟล์, mode และ symlink target ของทุกกลุ่มด้านล่างตรงกันก่อน/หลัง. ไม่พบ symlink ใน inventory ที่ตรวจ. ทุกไฟล์ในกลุ่ม protected ใช้ mode `0644`. เข้าถึงเฉพาะพาธที่อนุญาต.
- **Oracle integrity ·** เทียบ SA-01–SA-16 จากตารางเดิมตรงทุกไบต์. เพิ่มรายละเอียดต่อชั้นและ SA-17–SA-20. Executable tests และ fixtures อยู่ในกลุ่ม protected.
- **Documentation gate ·** Static check ผ่าน 12 เอกสาร, 917 local links/anchors, Markdown fences และ trailing whitespace. ทวน Mermaid แบบ static 9 flowcharts, 133 edges, หน้าที่ของ node และทิศทางของลูกศรตาม Runtime หรือ Proposed contract ที่ระบุ. `bash -n` ผ่าน 3 blocks. README Python examples 3 และ native PARTIAL สอง clause orders ผ่าน. Exit `0`. Mermaid rendered view ยัง NOT_TESTED.

| กลุ่ม | ไฟล์ | SHA-256 ของ manifest ก่อนและหลัง |
| --- | ---: | --- |
| Frozen S2 docs และ tests | 13 | `ebb067a71bcda8c8c4bbbb81e1d44e23839333fedc24e216d2287c3ad191780d` |
| Runtime | 60 | `1339d363e0d7844ae5ef02b817b427790aa8a92a720993db90481c28ab46048a` |
| Production | 24 | `8197ce94941d87561bacaa3792d8f3a705b6ff8837acecae5c7c965910d77a0a` |
| Knowledge Resources และ metadata | 28 | `d8e30791d3826b0f91dfb688fa5beeffa53368de81f4380009d8f0b8249e6c37` |
| Test inventory | 90 | `fe52c9d81800c5dfd6a2bd9556fccaa31a3060c8fe9256efef5cb93c6788ac90` |

TASK-022 คง unchecked. Runtime Implementation รอ Owner และ ChatGPT ตรวจรับ Contract และตัดสิน exact oracle conflict.

