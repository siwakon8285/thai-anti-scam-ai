# TASK-022 · Snapshot Authority Contract Review

**`SNAPSHOT_AUTHORITY_CONTRACT_READY_FOR_OWNER_REVIEW` · Proposed**

Contract ระบุ effective snapshot และ issuer ที่ต้องใช้ตั้งแต่ Analysis ถึง Realizer. Matrix ตรึง expected behavior 16 cases ครอบคลุม 15 หัวข้อที่กำหนดและแยก post-compile integrity เป็น case เพิ่ม. รอบนี้ตรวจซอร์ส, รัน baseline เดิม และอ่าน reference source. การเปิด gate และผล compatibility หลังใช้สัญญายังรอ Owner กับ ChatGPT. [Contract และ Mermaid](../docs/thai-pilot-snapshot-authority-contract.md) · [Test-first Matrix](../docs/thai-pilot-snapshot-authority-test-matrix.md)

## Current Contract and Root Cause

ตรวจ AGENTS, README, DESIGN และ Development History ถึง H-148 กับ P0 Trace, Independent Proof Contract, Q2 migration และ architecture audit. H-147 ถ่ายทอดสภาพ Q2 ก่อน migration. Checkout ปัจจุบันใช้ path ที่ compile แล้วตาม H-148. [History H-148](../DESIGN.md#h-148--featv01-contextual-conversation--task-022-fixture-provenance-migration) · [Architecture audit](thai-pilot-snapshot-provenance-architecture-audit.md)

| ชั้น | สิ่งที่ Runtime ทำอยู่ | ต้นเหตุและผลกระทบ |
| --- | --- | --- |
| Compiler และ overlay | `_build_snapshot` สร้าง Binding/indexes แล้ว hash Resource JSONL. `attach_project_graph` คืน KnowledgeBase ใหม่ที่เพิ่ม effective complements, places และ class paths. | Graph policy เปลี่ยนได้โดย resource digest และ exact Entry objects คงเดิม. Issuer ของ final snapshot ต้องแยกจากทั้งสองค่านี้. [Compiler](../experiments/thai_pilot/knowledge.py#L488) · [Graph overlay](../experiments/thai_pilot/knowledge_r15.py#L62) |
| Lattice, Grammar และ registration | Lattice อ่าน exact compiler Entry สำหรับ direct match และสร้าง structural/derived edges ตาม route. Grammar ใช้ `knowledge` ตรวจ valency/complements. `_analyze` ส่ง `AnalysisOrigin(view, turn)` กับ path เข้า registry. | Snapshot argument และหลักฐานว่า Analysis ออก edge/permission ถูกทิ้งระหว่าง Grammar กับ registration. B1 ยังตรวจ lexical path, owner และ Relation ได้ แต่ exact path ที่ถูกเสนอไม่ได้พิสูจน์ issuer. Prior audit พบ equal foreign/copy ผ่าน intake จนถึง Realizer. [Lattice](../experiments/thai_pilot/lexicon.py#L72) · [Role grammar](../experiments/thai_pilot/grammar.py#L1022) · [Registration](../experiments/thai_pilot/__init__.py#L65) |
| B1, Planner และ Realizer | Exact registered owner, view/turn, Frame, slots และ Relation ตรวจได้. `AssessmentProof` มี owner, frame, clause, relation_bindings และ slots. Planner ทวน B1 แล้วส่ง exact Frame ถึง `assessment_clause`. | ผลการทวนยังขาด snapshot/issuance/complement evidence. การเปลี่ยน signature ให้ Realizer ถือ proof อย่างเดียวไม่แก้การตัดสินที่ใช้ข้อมูลขาด. Gate ที่ Planner ต้อง resolve authority จาก current selection ก่อนส่ง exact Frame. [Owner checks](../experiments/thai_pilot/source_binding.py#L82) · [B1](../experiments/thai_pilot/assessment_binding.py#L382) · [Handoff](../experiments/thai_pilot/planner.py#L347) |
| Clause Cache | Public Analyzer จัด cache ต่อ invocation. `parse().simple()` key ใช้ ordered edge identity, scope, cue, reattach และ assessment. Cache ถือ exact edges ใน value. | Direct seam รับ cache จากผู้เรียก และ key ไม่รู้ snapshot/analysis policy. หลักฐานเดิมพบได้ทั้ง stale positive และ stale empty เมื่อนำ cache/path เดิมไป reuse ข้าม permission. Native Analyzer แยก instances ได้ตาม lifecycle เดิม. [Cache key](../experiments/thai_pilot/grammar.py#L1269) · [Cache contrasts](thai-pilot-snapshot-provenance-architecture-audit.md#7-cache-isolation) |

## Read-only Evidence และ Regression

CPython 3.14.8 / macOS arm64. ใช้ `python3 -B -` กับ `unittest.defaultTestLoader.loadTestsFromNames` และ guard สำหรับ private paths, file writes, subprocess และ network. รัน Frozen S2 เก้า modules และ `tests.test_thai_pilot_q2_provenance` แยก denominator. Probe overlay/recompile ใช้ source และ resources เดิมใน RAM.

| ชุดที่รันรอบนี้ | ผล | Exit |
| --- | --- | ---: |
| Frozen S2 | 91/91 methods, 402/402 subtests ผ่าน. Failure, error และ skip 0. | 0 |
| Q2 Fixture Provenance | 3/3 methods, 10/10 subtests ผ่าน. Failure, error และ skip 0. Negative อยู่ที่ fixture ingress. | 0 |
| Overlay, recompile และ immutability probe | Bare/post-graph คนละ instance แต่ `entries is` และ digest เท่ากัน. `WASH → ขัน` มีเฉพาะ graph. Native input เดิมจาก architecture audit ให้ `UNSUPPORTED → SUPPORTED → SUPPORTED → UNSUPPORTED` เมื่อรัน AB/BA. Recompile จาก foundation bundle เดิมให้ digest/Entry value เท่ากันแต่ snapshot และ Entry คนละ instance. การ assign field และเขียน nested complement mapping ได้ `FrozenInstanceError` และ `TypeError` ตามลำดับ. | 0 |

เมื่อใช้ `sum(len(rows) for rows in snapshot.complements.values())` โดยนับเฉพาะ effective complement map ของ checkout นี้ ได้ 37 → 46. Architecture audit เดิมรายงาน 38 → 47. ผลรอบนี้ระบุวิธีนับและใช้ exact `WASH` membership กับ native verdict เป็น oracle ของ contrast. เก็บตัวเลขย้อนหลังตามแหล่งเดิม.

Broad, P0/R03 และ SAP-K02 ใช้หลักฐานย้อนหลังในรอบนี้. SAP-K02 4 failing subtests ยังเป็น historical findings. FGI, Frozen S1-A02 และ decoder skips แยกตาม baseline เดิม. ไม่มีการรัน Full Suite ที่เรียก Git หรือเริ่ม Test-first RED ชุด SA. [ผลย้อนหลังและ exclusions](thai-pilot-snapshot-provenance-architecture-audit.md#13-regression-evidence) · [FGI และ skips](thai-pilot-r36-s2-p0-frozen-compatibility-audit.md#regression-baseline)

## Transfer Evidence และทางเลือก

- PyBot public snapshot `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ใช้ registry object identity ตรวจ reuse ของ lookup index ใน `_word_index`. แนวคิดที่นำมาพิจารณาคือ lifetime และ identity ของข้อมูลที่ cache ครอบ. Pilot cache ถือ clause reading ที่มี source spans, scope และ license-dependent decisions จึงต้องตรึง Analysis และ final snapshot เพิ่ม. [Pinned PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L4262) · [Reference research scope](../docs/pybot-repository-architecture.md)
- Python Standard Library ให้ frozen records และ mapping proxies. Compiler ต้อง freeze owned backing data ด้วยเพื่อคง authority หลัง compile. การตรึง scope นี้ช่วยรักษา existing immutable graph และ in-RAM explainability ตามข้อกำหนด. [MappingProxyType](https://docs.python.org/3.14/library/types.html#types.MappingProxyType) · [Frozen instances](https://docs.python.org/3.14/library/dataclasses.html#frozen-instances)
- Digest-only หรือ Entry-only checks มีต้นทุนต่ำแต่ผ่าน same-bundle overlay และ cross-Analysis replay ได้. Reparse ใหม่ทุกชั้นบอกรายละเอียด Grammar ได้แต่เสีย existing proof identity และเพิ่มงานซ้ำ. ข้อเสนอใช้ exact finalized snapshot และ issuance/permission checks ที่จุด intake กับ Planner และคง Frame เดิมถึง Realizer. ผลด้าน latency, RAM และ contention รอทดสอบหลังอนุมัติ.
- Resource-only transfer ให้ใช้ bundled graph overlay, SAP valency/complement 2×2 และ quality status contrast. ทั้งสามแยก semantic policy จาก exact words. หลักฐานรอบนี้ยืนยัน native graph contrast. B1/snapshot handoff และ cache regression ของกลไกที่เสนอยัง `NOT_TESTED`. [Resource-only evidence เดิม](thai-pilot-snapshot-provenance-architecture-audit.md#8-resource-only-transfer)

## Frozen Compatibility และ Remaining Risks

- **Q2 · VERIFIED เฉพาะ migrated evidence.** Current fixture ใช้ compiler-issued exact Entries และ Lattice จริง และรักษา Frozen exact Frame handoff. Negative test สลับ lattice แล้วถูกปฏิเสธ **ก่อน** `planner_input`. Helper ยังคงสร้าง `AnalysisOrigin(view, turn)` จึงยังยืนยัน Snapshot Authority ใน actual Runtime B1 ไม่ได้. Trusted setup ที่ใช้ compiler และ issuer context จริงต้องผ่านการตรวจรับก่อนเปิด strict admission. [Q2 Fixture](../tests/test_thai_pilot_r36_s2_phase1.py#L294) · [Current planner_input](../tests/test_thai_pilot_r36_s2_phase1.py#L129) · [Q2 provenance controls](../tests/test_thai_pilot_q2_provenance.py)
- **Frozen 14 และ P0-F02 · CONTRACT_CONFLICT รอคำตัดสิน.** ค่า Fragment Role ไม่ใช่ operand ของ assessment. Frozen ยังตรึง assertion/proof จาก original capture ในขณะที่ P0-F02 ปฏิเสธ exact input นั้น. เพิ่ม snapshot gate ยังมีข้อจำกัดเรื่อง trusted provenance, role-free native boundary และ strategy `CLARIFY` เทียบกับ `ABSTAIN` เมื่อ B ตก. ห้ามถือ 91/91 ปัจจุบันเป็น compatibility ของ gate ที่เสนอ. [Original adjudication](thai-pilot-r36-s2-p0-semantic-admission-adjudication.md#p0-compatibility-and-contract-conflict) · [Frozen exact wire mapping](thai-pilot-independent-proof-frozen-mapping.md#oracle-separation--current-source-replay)
- **Regression risks.** การตรวจ direct Entry แบบเดียวกับทุก edge อาจตัด valid spelling, graph-derived nouns หรือ structural boundaries. การตีความ invalid R เป็น invalid S เสมอทำ Independent Focus หาย. Cache guard ที่ใช้กว้างเกินทำ native hits/ownership หาย. Matrix ใช้ paired controls และตรวจทั้ง eligibility ก่อน rank กับ admission ก่อน Realizer. Performance, concurrency, cross-platform, Human Evaluation และ strict-gate compatibility เป็น `NOT_TESTED`.

## Change Integrity และ Closing Gate

รอบนี้เพิ่ม Contract, Matrix และรายงาน พร้อมลิงก์ Proposed ใน DESIGN และดัชนี H-149. TASK-022 คง unchecked. Proposal diagram แยกจาก README และ current architecture ใน DESIGN.

- **Integrity** · `python3 -B -` เทียบ path, SHA-256, file mode และ symlink target จาก 352 รายการก่อนงาน โดยตรงกัน 351 รายการและเพิ่มเฉพาะเอกสารสามฉบับ. ย้อนเฉพาะ Proposed paragraph, progress link และ H-149 แล้วได้ SHA-256 ของ DESIGN ก่อนงานตรงกัน. Frozen S2 13 ไฟล์ก่อน/หลังตรงที่ manifest `ebb067a71bcda8c8c4bbbb81e1d44e23839333fedc24e216d2287c3ad191780d`. Runtime 60 ไฟล์ตรงที่ `1339d363e0d7844ae5ef02b817b427790aa8a92a720993db90481c28ab46048a` และ Knowledge Resources/metadata 28 ไฟล์ตรงที่ `d8e30791d3826b0f91dfb688fa5beeffa53368de81f4380009d8f0b8249e6c37`. สแกนจากพาธที่อนุญาต. Exit `0`.
- **Documentation Consistency** · Static check ผ่าน 10 เอกสาร, 592 local links/anchors, fences, trailing whitespace และ matrix IDs 16 rows. `bash -n` ผ่าน 3 README blocks. README Python examples 3 รายการและ native PARTIAL สองลำดับ clause ผ่าน. ตรวจ Mermaid แบบ static 9 flowcharts, 130 edges รวม proposal ใหม่ และทวนชื่อ node, ขอบเขต และทิศทางเทียบกับ source หรือ Contract ตามป้ายสถานะ. ทั้งสอง checks Exit `0`. Mermaid rendered view และแพลตฟอร์มอื่นเป็น `NOT_TESTED`.

