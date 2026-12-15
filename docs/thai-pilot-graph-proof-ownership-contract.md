# TASK-022 · NounProof Ownership Contract

**Owner approved · Implemented and integrated ใน Experimental Thai Pilot · รอตรวจรับผลอิสระ**

สัญญานี้ใช้กับ `NounProof` ที่มีผลต่อความหมาย การรวมทางอ่านหรือการสื่อสาร. Compiler กำหนด Knowledge Snapshot ที่ใช้กับ lexical binding และ semantic policy. Graph inference ใช้ Princeton noun graph ที่ตรวจ artifact แล้วและออก graph hypothesis ใน Analysis ปัจจุบัน. Graph identity และ Snapshot Authority เป็นคนละขอบเขต. Analysis สองครั้งอาจใช้ noun graph object เดียวกัน จึงต้องตรวจ Analysis, TextView, Snapshot และ Turn จากบริบทที่ออกหลักฐานด้วย. [Snapshot Authority](thai-pilot-snapshot-authority-contract.md) · [Graph source](../experiments/thai_pilot/noun_graph.py#L278) · [Test-first evidence](../reports/GRAPH_PROOF_OWNERSHIP_TEST_FIRST.md)

## NounProof Ownership

| จุดตัดสิน | ข้อกำหนด |
| --- | --- |
| Graph proof issuance | Graph producer/issuer ต้องให้ย้อนถึง exact `NounProof`, inferred Lexeme, licensed predicate/head, nested Evidence และ graph witness ที่ใช้ตัดสินใน Analysis นั้น. Authority ต้องผูก effective Snapshot และ graph policy ที่ใช้จริง. Resource digest, graph fingerprint, surface, synset label และ coordinate equality ใช้เพื่ออธิบายหรือค้นข้อมูลได้. การรับสิทธิ์ต้องตรวจ lineage จาก issuer. |
| Nested Evidence | ใน direct Graph reading, `proof.evidence` ต้องย้อนถึง operand Evidence object ของ exact owned Lexeme ใน TextView ต้นทาง. ตรวจ head, anchor/role, source slice และ taxonomy path กับหลักฐานที่ producer ออกใน scope เดียวกัน. `head_span` และพิกัดที่ตรงกันอย่างเดียวไม่ยืนยัน head ownership. การมี `proof is edge.inference` ยังต้องตรวจ nested lineage. |
| Candidate Registration | Candidate ส่งเฉพาะ graph claims ที่ขึ้นกับ path และ Analysis ที่ถือจริง. ตรวจ proof ก่อนให้เข้าชุด validated readings และก่อนใช้ synset/anchor ใน semantic grouping. Proof ที่ถูกปฏิเสธไม่มีสิทธิ์เปลี่ยน ranking, ambiguity, selection, Planner หรือ publication. Payload หรือ diagnostic ที่ประกอบด้วยค่าเท่ากันไม่มีสิทธิ์ออก authority ให้ตัวเอง. |
| Valid alternatives | เมื่อทั้งสอง licensed readings ยังมีอยู่ ต้องเก็บ exact owners และคง `AMBIGUOUS` ตามหลักฐานจริงในทั้งสองลำดับ. การเพิ่ม foreign reading ไม่มีผลต่อ semantic output ของชุด valid. เมื่อทุก Graph claim ที่เสนอถูกปฏิเสธ ต้องงด graph assertion และเหลือเฉพาะข้อมูลที่ตรวจแล้ว. การ reject ไม่สร้าง reading ที่ไม่ได้ผ่าน validation. |
| Counted aggregation | กรณีเดิมรวมหลาย Graph proofs ที่เห็นตรงกันเรื่อง counted proposition ได้. แต่ละ proof ต้อง resolve ถึง original admitted owner และ exact Lexeme ใน invocation เดียวกัน. การ aggregate ไม่ย้าย ownership มาที่ representative path. คง typed quantity, authorized alternatives และ Frozen outcomes ที่มีหลักฐาน. |
| Cutoff และ handoff | Graph Lexemes ที่พิสูจน์และออกในงบ รวม registered owners และ validated readings เดิมต้องคงใน diagnostics. Graph claim ที่ไม่ผ่าน ownership ไม่มีสิทธิ์เป็น validated reading. Required cutoff คง `ABSTAIN/INCOMPLETE`, ไม่มี selected Frame และ Realizer 0 calls. การเปลี่ยน proof ของ candidate อื่นห้ามทำให้หลักฐานของ owner ที่ถูกต้องหาย. |
| Cache, Snapshot และ Session | Cache hit ให้ reuse ได้ภายใต้ graph/policy/Analysis bucket ที่รับรอง. Graph traversal memo และ Clause Cache ต้องไม่สร้าง shared ownership ระหว่าง Snapshots หรือ Sessions. Planner ใช้เฉพาะผลที่ admission ตรวจแล้วสำหรับ current selection. Session receipt ยืนยัน delivery ของ Reply ที่สร้างแล้ว. |

## Proposed Data Flow

แผนภาพเก็บข้อเสนอที่ใช้กำหนด Test-first ก่อนแก้ Runtime. ผลตรวจเส้นทางที่ใช้งานจริงและการรักษา Graph Budget อยู่ในรายงานแยก. [Runtime repair](../reports/GRAPH_PROOF_OWNERSHIP_RUNTIME_REPAIR.md)

```mermaid
flowchart LR
    S["Analysis · TextView, Turn และ Snapshot Authority"] --> I["Graph inference · graph policy และ predicate ที่ให้สิทธิ์"]
    I --> E["Issued Lexeme · exact nested Evidence และ NounProof"]
    E --> V["Candidate Registration · ตรวจ graph claim กับเจ้าของและ dependency"]
    V -->|ผ่าน| A["Arbitration · ใช้เฉพาะ validated graph claims"]
    V -->|ปฏิเสธ claim| D["Diagnostics · คง issued evidence ของ owner ที่ถูกต้อง"]
    E -->|required cutoff| D
    A --> P["Planner · คง licensed ambiguity และทวน selected owner"]
    P -->|อนุญาต assertion| R["Realizer · exact selected evidence"]
    D -->|required search ยังไม่ครบ| U["Incomplete result · ABSTAIN"]
```

การเพิ่ม proof identity check ที่ขอบ Candidate เพียงอย่างเดียวจะปล่อย nested Evidence ที่ผิดผ่านได้. การตรวจแบบบังคับให้ทุก proof ของ aggregate เป็นสมาชิก path ของ representative จะทิ้ง counted alternatives ที่ผ่าน admission แล้ว. กลไกที่เสนอใช้ source owner ต่อ proof และทวน input claims ก่อนสร้าง grouping key. ควรรักษา public Graph Budget Evidence Preservation และตรวจ Normative/Frozen oracles เดิมในขั้น repair. [Independent audit](../reports/INDEPENDENT_GRAPH_SEARCH_BUDGET_AUDIT.md) · [Graph Budget Preservation](../reports/SEARCH_BUDGET_GRAPH_EVIDENCE_RETENTION.md)
