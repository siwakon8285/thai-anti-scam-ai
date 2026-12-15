# TASK-022 Graph Authority & Detached Selection Contract

**Experimental Pilot · Graph Authority, Admission และ Diagnostic Publication Gate ใช้งานในเส้นทางปัจจุบัน · รอ final replay บน CPython อ้างอิง**

สัญญานี้ต่อยอดการตรวจ NounProof ก่อนจัดกลุ่มที่ Registration โดยกำหนดว่าใครออก Graph authority ได้ และ Admission ใดให้สิทธิ์เลือกและเผยแพร่ Candidate. [NounProof Ownership Contract](thai-pilot-graph-proof-ownership-contract.md) · [หลักฐาน Test-first](../reports/GRAPH_AUTHORITY_DETACHED_SELECTION_TEST_FIRST.md)

Independent verification ยืนยันช่องโหว่ Diagnostic Publication ก่อนแก้. Runtime ปัจจุบันใช้ admitted owners เพื่อประกอบคำตอบ และตรวจ exact projection ก่อนส่ง Frame ให้ Realizer. [Diagnostic Publication RED](../reports/DIAGNOSTIC_ADMISSION_PUBLICATION_TEST_FIRST.md) · [Runtime Verification](../reports/DIAGNOSTIC_ADMISSION_PUBLICATION_RUNTIME_REPAIR.md)

## Immutable Graph Authority

1. Graph producer ออก authority เมื่อสร้าง hypothesis สมบูรณ์จาก lexical head ที่มีสิทธิ์ใน Analysis ปัจจุบัน และจาก Graph/Snapshot ที่ Analysis นั้นใช้จริง. การผูก authority ต้องย้อนถึง exact AnalysisOrigin, TextView, Turn (เมื่อมี), Snapshot authority, NounGraph, lexical head และ evidence ของ head, Lexeme, NounProof, operand evidence, anchor และ graph path ที่ใช้สร้างจริง.
2. Issuer ตรวจทั้งการเป็นเจ้าของของแต่ละองค์ประกอบและการอ้างถึงองค์ประกอบเหล่านั้นภายใน witness. witness ที่อ้างถึง object กันถูกต้องอาจยังยืมสิทธิ์จาก Analysis อื่นได้. การมี Graph instance เดียวกันหรือข้อความ ค่า และพิกัดเท่ากันจึงใช้เป็นหลักฐานเสริมในการตรวจโครงสร้างได้เท่านั้น.
3. การ issue ซ้ำด้วย exact witness เดิมใน Analysis เดิมได้ authority เดิมและเก็บ canonical witness เดิม. witness ที่คัดลอกมาแม้ค่าเท่ากันใช้แทน canonical witness ไม่ได้. ยอมรับได้ทั้งการปฏิเสธ replay ที่คัดลอก และการ resolve กลับไปยัง authority เดิมโดยไม่มีการเปลี่ยนเจ้าของหรือองค์ประกอบ.
4. ปฏิเสธ foreign proof, predicate, nested evidence และ witness ที่ผสมเจ้าของก่อนบันทึกใน registry, เลือก hypothesis ตาม key หรือใช้โควตา derived edges. ต้องรักษา valid hypothesis และ authority ของทั้งสอง Analysis ในทุกลำดับ. Counter และเพดาน search เดิมยังใช้กับงานที่เกิดขึ้นจริง.
5. Registration ตรวจ Graph authority กับ exact path และ Frame อีกครั้งก่อนการเก็บ Synset, รวม semantic equivalence, นับ alternatives หรือ Arbitration. Candidate, Reading และหลักฐานที่รับแล้วคง identity และความกำกวมเดิมเมื่อ valid alternatives ยังมีอยู่.

## Admission Receipt และ Selection Eligibility

| ขั้น | อำนาจที่ได้ | หลักฐานที่ต้องใช้ |
| --- | --- | --- |
| Lexical / Graph issuance | ใช้ exact path และ Graph proof ในการตรวจ reading | Source view, Analysis/Turn, Snapshot, Graph และ exact witnesses |
| Candidate Admission | ให้เลือก exact registered Candidate และ Frame projection ภายใต้ origin ของมัน | โครงสร้าง Candidate, lexical path และ nested Evidence ownership, source coverage, RAW/NFC และ semantic checks ที่ใช้กับ reading นั้น |
| Selection | ยืนยันรายการที่ Arbitration เลือกและ projection ที่ส่งต่อ | Admission ที่ตรวจได้ของ exact owner และ exact Candidate ทุกตัว, index และ Frame ที่สอดคล้องกัน, การค้นหาครบตามขอบเขตที่ต้องใช้ |
| Publication | ให้ Realizer ใช้ exact Frame ที่ได้รับอนุญาต | Planner ตรวจ Selection และ Admission กับ Analysis, Turn, TextView และ Snapshot ปัจจุบัน พร้อมเงื่อนไข S/R/B/C ตาม dependency ของ claim |

Admission receipt เป็นชื่อเชิงสัญญาสำหรับผลตรวจที่ Registration ออกให้เมื่อผ่านครบ. receipt ต้องผูก Candidate, owner, Origin, TextView, Turn, Snapshot, lexical path และ Frame เดิมด้วย identity. การห่อ Candidate ใน `CandidateOwner`, การผ่าน `issue_candidate()` หรือการพบ owner ใน tuple เพียงอย่างเดียวยังให้สิทธิ์เลือกไม่ได้.

`AnalysisSources.capture()` reuses admission ที่ resolve ได้จาก owner เดิม หรือผ่าน validators เดียวกับ Registration เพื่อรับ Candidate ในขอบเขตของ Analysis นั้น. Candidate ที่ตกอาจมี diagnostic สำหรับตรวจย้อนหลัง โดยต้องอยู่นอก selectable sources และไม่รบกวนการ resolve projection ของ Candidate ที่ผ่าน. การส่ง `SourceSelection` โดยตรงต้องผ่านเงื่อนไขเดียวกันก่อนเผยแพร่.

`SourceSelection.admitted_owners(view)` คืนเฉพาะ owner ที่มี admission ปัจจุบัน. Typed Assessment ใช้ owner และ projection ที่เก็บไว้กับ B1 เพื่อตรวจ S/R/B/C และรายงานการปฏิเสธ. Planner ต้อง resolve admission ก่อนส่ง AssessmentProof ไป Realizer. Frozen coordinate/projection wire และ typed preview อยู่ในขอบการตรวจเดิม. [Runtime decisions และผลตรวจ](../reports/GRAPH_AUTHORITY_DETACHED_SELECTION_RUNTIME_REPAIR.md)

## Planner Publication Gate

- `_result()` ต้องส่ง selection และ Frame projection ที่ได้รับอนุญาตถึง Planner ให้สอดคล้องกัน. เมื่อมีเพียง Candidate ที่ตก admission ให้ปฏิเสธ assertion, `ABSTAIN` หรือ `UNSUPPORTED`, Selected Frames = 0 และ Realizer Calls = 0. รักษา diagnostic และหลักฐานท้องถิ่นที่ผ่านแล้วในขอบเขตของมัน.
- เมื่อ valid Candidate แข่งขันกับ Candidate ที่ตก ให้เลือก valid Candidate ได้ทั้ง A/B และ B/A. เมื่อ valid alternatives หลายทางมีหลักฐานจริง ให้คงความกำกวมตามเดิม. การค้นหาที่หยุดเพราะงบยังคง `ABSTAIN/INCOMPLETE` ภายใต้สัญญา Search Budget.
- ขอบเขตสัญญาคือ Graph-backed assertion และ detached selection ที่อ้างสิทธิ์จาก source. สัญญา S/R/B/C, typed preview ที่ไม่มี publication authority และ Frozen Expected Results ใช้ตามข้อตกลงเดิม. ผลของการบังคับใช้จริงต้องตรวจด้วย Regression ก่อนรวมงาน.

## Ownership Data Flow

```mermaid
flowchart LR
    L["Lexical Lattice: path ใน Analysis / Snapshot เดียวกัน"] --> G["Graph Producer: สร้าง exact witness"]
    G --> H["Graph Search: ตรวจ producer และเก็บ hypothesis ที่มีสิทธิ์"]
    H --> I["Issuer: คง canonical authority"]
    I --> R["Registration: ตรวจ Candidate, nested Evidence และ coverage"]
    R -->|ผ่าน| A["Admission: ผูก exact CandidateOwner และ Frame"]
    R -->|ตก| D["Diagnostics: เก็บสาเหตุการปฏิเสธ"]
    A --> S["Source Selection: ตรวจ exact owner และ projection"]
    C["Detached Capture: ทางเข้าจาก source เดิม"] --> R
    S --> P["Planner: ตรวจสิทธิ์เผยแพร่และ claim dependency"]
    P -->|อนุญาต| F["Realizer: รับ Frame ที่ผ่าน"]
    P -->|งดเผยแพร่| B["ABSTAIN หรือ UNSUPPORTED"]
```

## Test-first Acceptance

รัน suite ที่ตรึง Expected Results ในรอบนี้ให้ทั้ง 14 methods ผ่าน โดยรักษา 3 positive controls, ทุกลำดับของ witness และ Candidate, และไม่มี Fixture Error/Test Error. ตรวจกับของเดิมว่าการค้นหาที่หมดงบยังเก็บเฉพาะหลักฐานที่ทำเสร็จแล้ว, ownership/session isolation ยังผ่าน, source-backed assertion ที่มีสิทธิ์ยังทำงาน และ Frozen/Broad ราย Test ID และ Subtest ID ไม่มีความล้มเหลวใหม่. [Expected/Actual และ baseline](../reports/GRAPH_AUTHORITY_DETACHED_SELECTION_TEST_FIRST.md#ผล-test-first)

## Proposed Diagnostic, Admission และ Publication Separation

ตารางนี้เป็น oracle ที่ตรึงก่อนแก้ Runtime. H-168 ใช้ exact admitted owners ในเส้นทางประกอบคำตอบ และอนุญาตให้ B1 ตรวจ rejected Assessment เพื่อบันทึก diagnostics. Event grant ตรวจ Frame, Act และ Relation จาก owner เดียวกัน. Preview ที่ไม่มี Analysis binding ยังคงเป็นเส้นทาง typed preview. TextView ที่มี live Analysis binding ต้องใช้ SourceSelection เมื่อส่ง Candidates หรือ Frames เข้า Planner. [ผลตรวจ Runtime](../reports/DIAGNOSTIC_ADMISSION_PUBLICATION_RUNTIME_REPAIR.md)

| ขั้น | หลักฐานและผลที่ใช้ต่อ |
| --- | --- |
| Diagnostic inspection | เก็บ owner, local proof, เหตุปฏิเสธ และ Analysis verdict ให้ B1 ตรวจย้อนหลัง. การจำแนกว่าเป็น typed Assessment ต้องเห็น payload Assessment ที่ถูกชนิด. `AssessedFrame` ที่มี `assessment=None` ไม่เข้าทางนี้. ตรวจ Graph provenance จาก exact Lexeme ใน path ร่วมกับ proof ที่อ้างไว้ แม้รายการ `graph_inferences` ว่าง. |
| Admission | ใช้ Registration validators และ receipt ของ exact CandidateOwner, Candidate, Analysis/Turn, TextView, Snapshot และ lexical path. Diagnostic record และ lexical issuance เพียงอย่างเดียวไม่มีสิทธิ์เลือก. |
| Publication | คำนวณ authoritative selection และ Frame projection จาก admitted owners แล้วให้ Planner ตรวจ receipt และ exact projection อีกครั้งก่อน Realizer ทุกเส้นทาง. Assessment ใช้ S/R/B/C ตาม dependency เพิ่มจาก receipt. เมื่อไม่มีสิทธิ์ให้ 0 Selected Frames และ 0 Realizer calls โดยเก็บ diagnostic ได้. |

การเพิ่ม diagnostic owner, ห่อ Frame หรือสลับลำดับ A/B ต้องให้ผลด้านสิทธิ์เท่าเดิม. Candidate ที่ถูกปฏิเสธต้องไม่มีผลต่อ projected owner, จำนวน alternatives ที่มีสิทธิ์ หรือความสามารถเผยแพร่ของ valid Candidate. คงคำอ่าน `PARTIAL` ที่ได้รับ Admission และความกำกวมจาก alternatives ที่มีหลักฐานครบ.

### Frozen diagnostic wire

Frozen Shared PARTIAL มีกรณีที่ `selected_indices` สื่อ index ที่ป้อนเพื่อวินิจฉัย แม้ admitted owners = 0 และ Planner งดเผยแพร่. การล้าง index ของทุก typed diagnostic replay จึงเปลี่ยน Frozen oracle. Oracle ใหม่ตรวจ authoritative selection ของ Candidate ใน Analysis/Snapshot จริงที่ Registration ปฏิเสธ. ก่อนใช้ gate ใหม่ต้องยืนยันการแยก diagnostic projection ออกจาก authoritative selection โดยรักษา Frozen wire และ Expected Results. หากขัดกันใน exact case ให้ Owner ตัดสินก่อนแก้ Runtime. [ผลเทียบ exact wire](../reports/DIAGNOSTIC_ADMISSION_PUBLICATION_TEST_FIRST.md#frozen-diagnostic-wire)

```mermaid
flowchart LR
    C["Candidate Registration"] -->|ปฏิเสธพร้อมเหตุผล| D["Diagnostics · B1 ตรวจหลักฐาน"]
    C -->|ผ่านครบ| A["Admission receipt · exact owner"]
    A --> S["Authoritative selection · indices และ Frames"]
    S --> P["Planner · ตรวจสิทธิ์เผยแพร่"]
    P -->|ผ่าน| R["Realizer · exact Frame"]
    P -->|ตก| X["ABSTAIN หรือ UNSUPPORTED"]
```
