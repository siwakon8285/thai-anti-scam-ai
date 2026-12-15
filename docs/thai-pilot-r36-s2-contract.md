# TASK-022-R36-S2 — Behavioral Contract

**สถานะ `PENDING_OWNER_APPROVAL` · Experimental Thai Pilot · Proposed**

Owner ตรวจรับ Root Cause Audit แล้ว เอกสารนี้กำหนดพฤติกรรมสำหรับตรวจรับก่อน Test-first RED โดยยึดผล Audit และ oracle ที่ตรึงใน R36-S1/R35. [Root Cause Audit](../reports/thai-pilot-r36-s2-planner-audit.md) · [Final Test Matrix](thai-pilot-r36-s2-test-matrix.md) · [R36-S1 Contract](thai-pilot-r36-s1-grammar-contract.md)

## 1. ขอบเขตและ Source of Truth

- `Frame` เป็นแหล่งความหมายระดับ clause. `Candidate` เจ้าของให้ lexical path, `Act`, `Relation` และหลักฐานผูกขอบ clause. `Analysis` ให้สถานะการค้นและรายชื่อเจ้าของที่ Arbitration เลือกตามหลักฐาน. ลำดับ ความยาว หรือ span อย่างเดียวใช้ตัดสินการเลือก Candidate ไม่ได้. Planner ใช้ผลเดิมและไม่มีสิทธิ์สร้าง Candidate, เลือก winner ใหม่ หรือยืม evidence จากทางอ่านอื่น.
- เส้นทาง assessment ใหม่ของ S2 ใช้เฉพาะ `ATTRIBUTE/QUALITY` และ `ATTRIBUTE/ROLE` ที่ S1 รับเป็น top-level `DIRECT/ASSERTED/STATE`. Legacy positive noun quality, bare role, quote, hypothetical, questions, R35 partial และคำสั่ง Memory ยังคงสัญญาของ route เดิม. «ผมว่าเขาดี» คง `UNSUPPORTED/COMPLETE`. การมี grounded prefix หรือ particle ที่ออกเสียงคล้ายกันไม่เพิ่มสิทธิ์ให้ยืนยัน clause.
- เสนอ typed content และ source binding ภายในขอบ turn สำหรับ Plan ของ Pilot. ชื่อปลายทางในตารางเป็น **logical fields** สำหรับเขียน oracle. ใช้ชื่อและชนิด Python ได้ตามการออกแบบที่ Owner ตรวจรับ. `Plan.basis` คงชนิด tuple ของ symbolic paths ตาม frozen S1. Binding ของ assessment Plan ต้อง resolve paths เหล่านั้นถึง owner จริง และ diagnostic wire เดิมต้องยังอ่านได้ตาม contract. Frame ที่ไม่มี assessment คงรูปเดิม. [Frame และ Plan ปัจจุบัน](../experiments/thai_pilot/model.py#L53) · [S1 wire contract](thai-pilot-r36-s1-grammar-contract.md#serialization-compatibility-contract)

### Candidate Ownership

**Owner Identity** ประกอบจาก Turn Identity, Analysis Identity และ Candidate Identity. สามองค์ประกอบนี้เป็นข้อมูลชั่วคราวใน RAM และไม่มี persistence. นิยามต่อไปนี้กำหนดความสัมพันธ์และอายุการใช้งาน โดยเปิดให้เลือกตัวแทนในขั้นออกแบบ Implementation.

- **Turn Identity** ใน opt-in ระบุ session, generation และ turn attempt ต้นทางตามขอบ `TurnKey`. ค่า `turn_id` เท่ากันในสอง sessions ยังอ้างคนละ Turn. สำหรับ Standalone ให้ใช้ Invocation ต้นทางของ input และการแสดงผลครั้งเดียวกันเป็นขอบ Turn. Source binding และสิทธิ์แสดงผลหมดอายุเมื่อ Invocation สิ้นสุดทั้งเมื่อจบปกติหรือถูกยกเลิก แม้กลับมาวิเคราะห์ข้อความเดิมทุก code point. Legacy preview หรือตัวแสดง diagnostic ที่ไม่มี binding นี้ไม่ออก assessment Reply, Ticket หรือคำตอบ Standalone.
- **Analysis Identity** ระบุการวิเคราะห์ครั้งหนึ่งภายใน Turn หรือ Invocation. การวิเคราะห์สองครั้งถือเป็นคนละ Analysis แม้ข้อมูลและผลเท่ากัน. การสลับผู้สมัครของ Analysis เดียวกันเพื่อทดสอบ permutation รักษา Analysis Identity เดิม.
- **Candidate Identity** ต้องผูกเมื่อ Candidate ถูกเสนอให้ Analysis และ **ก่อนเข้า Arbitration** รวมก่อนการเปรียบเทียบหรือรวม equivalent readings ที่จุดตัดสิน. Candidate ต่างรายมี Identity ต่างกันแม้ span และ semantic key เท่ากัน. Identity ต้องคงเดิมเมื่อย้ายตำแหน่ง Candidate และไม่สร้างจาก selected index, ลำดับใน Candidate list, span หรือ semantic key. การรวม equivalent readings ทำได้ตามสัญญาเดิม โดยคงเจ้าของที่ Arbitration รับรองและ proof ของแต่ละทางตามขอบเดิม.
- **ผลเลือก** `selected_indices` ใช้ resolve ตำแหน่ง ณ ขอบ Arbitration. เมื่อสลับ tuple ให้ปรับตำแหน่งที่อ้างถึง Owner Identity เดิม. Planner รับ owner ที่ resolve แล้วโดยไม่เลือกใหม่. สำหรับหลาย alternatives ให้คง owner set, proof แยกตาม Candidate และผลเชิงความหมายเดิม.
- **Plan basis** คง `Plan.basis` แบบ tuple ของ symbolic paths ตาม compatibility เดิม และให้ Plan ที่ใช้ส่งคำตอบมี **typed source binding** ที่ใช้กับ paths เหล่านั้นเพื่อ resolve Owner Identity, Candidate และ `Frame`, `Act`, `Relation` รวม lexical evidence ที่ใช้. ตำแหน่งภายใน Frame evidence หรือ `Relation.source/target` ใช้ได้หลังยืนยัน owner และ clause/ขอบ relation ที่ถูกต้อง. ถ้าไม่มี relation ตาม construction ให้คง absence. ให้ปฏิเสธ same-span evidence จาก Candidate อื่นและ binding ข้าม Analysis, Turn, Session หรือ Invocation แม้ค่าที่แสดงเท่ากัน.
- **สถานะในซอร์ส** `Candidate` เป็น frozen dataclass ที่มี `frames/acts/relations/lexical_path` ส่วน `Analysis` มี `candidates/selected_indices` และ `Plan.basis` เป็น tuple ของ strings. โค้ดปัจจุบัน resolve selected tuple ใน `_result()` โดยยังไม่มีฟิลด์ Owner Identity ใน records เหล่านี้. ชื่อ `basis.owner` ในตารางหมายถึง logical binding ที่ต้องตรวจได้. ชนิดข้อมูล, carrier และวิธีอ้างในหน่วยความจำรอการออกแบบที่ Owner รับรอง โดยคง signatures และ diagnostic compatibility ที่ oracle เดิมกำหนด. [Candidate, Plan และ Analysis](../experiments/thai_pilot/model.py#L138) · [Arbitration projection](../experiments/thai_pilot/__init__.py#L88) · [TurnKey](../thai_ai/conversation.py#L23)

### Typed Source Binding และ Plan.basis

**Typed Source Binding** ผูก Turn หรือ Standalone Invocation ที่ยังมีผลเข้ากับ Analysis ต้นทาง, Owner Identity ที่ Arbitration อนุญาตสำหรับส่วนที่จะตอบ และ record ภายใน Candidate นั้น. การ resolve ต้องตรวจขอบและสิทธิ์ก่อน แล้วจึงเดิน symbolic path ถึงค่าที่ร้องขอและหลักฐานของค่านั้น. ค่า identity ที่ส่งมากับ Plan หรือตัวเลขตำแหน่งภายใน record ต้องตรวจการผูกกับ source ต้นทางก่อนใช้. การเทียบ span หรือค่าของ record ให้เท่ากันไม่เพียงพอสำหรับรับรองว่าเป็นของเจ้าของเดียวกัน.

| ส่วนที่ Plan อ้าง | สิ่งที่ Typed Source Binding ต้อง resolve |
| --- | --- |
| ผลเลือกของ Arbitration | ผูก Turn Identity, Analysis Identity และ Candidate Identity เป็น Owner Identity ของ Candidate จริงที่ผลเลือกอนุญาต. แปลง `selected_indices` เป็น owner ที่ขอบ Arbitration. เมื่อ reorder ให้เข้าถึงเจ้าของเดิมแม้ตำแหน่งเปลี่ยน. เปรียบเทียบสิทธิ์ต่อ proposition หรือ alternative ที่กำลังสื่อ |
| `frame.polarity`, `assessment.attachment`, `assessment.modifier_polarity` | Resolve Frame ภายใน owner และฟิลด์ที่เกี่ยวข้องจริง. Validate ตำแหน่ง attachment และ operand กับ Act/clause เดียวกันก่อนใช้. ค่า absent ตาม construction เช่น modifier ของ bare role ต้องคง absent |
| `owner.acts` และ Relation ที่ใช้กับ claim | Resolve Acts ที่รองรับ assertion source และ clause. Resolve Relation ใน Candidate เดียวกันพร้อมชนิด relation และ endpoints ที่ชี้ถึง Acts เจ้าของ. ตรวจขอบการอ้างระหว่าง clauses ตาม relation เดิม. Relation ไม่ต้องมีเมื่อ construction ไม่ใช้ |
| `assessment.evidence_refs.subject`, `assessment.evidence_refs.quality` และ ref ของ NEG/copula/role head ที่เกี่ยวข้อง | Resolve จาก ref ภายใน Frame ไปยัง Evidence แล้วตรวจ lexical edge ใน `Candidate.lexical_path` ของเจ้าของตาม slot. เทียบ token kind, licensed sense, role, ขอบ clause และ RAW/NFC mapping. การมี RAW เป็น `None` ใน mapping ที่ถูกต้องคงเดิมตาม §2 |

`Plan.basis` คง tuple และ symbolic paths ใน Frozen S1. Typed Source Binding กำหนด owner และจุดที่อ้างได้ของแต่ละ path โดยไม่เปลี่ยนชื่อ path เดิมหรือกำหนด Python class/API ใหม่. Paths ที่จำเป็นต้อง resolve ได้ชนิดและแหล่งที่ถูกต้อง. Path ที่ไม่มีหลักฐานหรือชนิดผิดใช้รับรอง claim นั้นไม่ได้. สำหรับ alternatives ให้เก็บ binding และ proof ของแต่ละ Candidate แยกกัน. หากตอบ shared proposition ตามสัญญาเดิม ให้ตรวจว่าทุกทางที่เกี่ยวข้องรองรับ proposition เดียวกันจาก proof ของตนเอง โดยไม่รวม edges จากหลายทางให้ดูเป็น proof ของ Candidate เดียว. การสลับ proof ข้าม owner, Analysis, Turn, Session หรือ Invocation ที่สิ้นสุดแล้วต้องถูกปฏิเสธ แม้ใช้ symbolic path และค่าที่เหมือนกัน. การผูกมีผลเฉพาะขอบ RAM ของงานนั้น. [Frozen S1 Planner oracle](thai-pilot-r36-s1-grammar-contract.md#arbitration-planner-publication-และ-memory) · [Frozen basis assertions](../tests/test_thai_pilot_r36_s1.py#L230)

**Proposed · ขอบความรับผิดชอบใน S2**

```mermaid
flowchart LR
    C["Candidate Identity · ผูกกับ Analysis และ Turn ก่อนเลือก"] --> A["Arbitration · เก็บ verdict และ Owner Identity ที่เลือก"]
    A --> B["B1 Semantic Validator · ตรวจ Plan กับ Frame และ source binding"]
    B -->|ACCEPTED| V["B2 Structure Validator · ตรวจ slots, relations และ NEG operand"]
    B -->|REJECTED และเสนอทางไม่ยืนยันได้| N["Nonassertive Plan · ใช้หลักฐานที่ยังเชื่อถือได้"]
    N -->|ตรวจเป็น Plan ใหม่| B
    V -->|โครงสร้างผ่าน| X["B3 Trusted Realizer · ประกอบ Surface Text"]
    X --> H["B4 Output Integrity Gate · ตรวจที่มาและ payload ก่อนส่ง"]
    H -->|ผ่าน gate และ Invocation ยัง active| S["Standalone Output · แสดงข้อความที่ผ่าน gate"]
    H -->|ผ่าน gate ใน opt-in| Y["Reply · ผูกกับ realization เดิม"]
    Y --> T["Publication Ticket · ผูก Reply กับ Turn"]
    T --> D["Delivery · ส่งข้อความเดิมและตรวจ receipt"]
```

แผนภาพแสดงเส้นทางที่ผ่านการตรวจของ Proposed S2. หาก B1 ปฏิเสธและไม่มี Nonassertive Plan ที่ตรวจแยกได้ ให้จบโดยไม่ส่งข้อความ. ความล้มเหลวที่ B2–B4 ระงับ payload นั้น. เส้นทางปัจจุบันและจุดที่สูญข้อมูลอยู่ใน Audit. [Runtime trace](../reports/thai-pilot-r36-s2-planner-audit.md#2-planner-data-flow)

## 2. Frame-to-Plan Field Mapping

ทุก field ที่มีผลต่อ proposition ต้องเชื่อมกลับไปยัง source ใน turn เดียวกัน. ส่วนที่ไม่เกี่ยวข้องให้เป็น `None` หรือไม่มีใน projection ตาม schema เดิม. การละใน **ถ้อยคำ** ทำได้เมื่อยังสื่อสารความหมายที่กำหนด เช่น ไม่พูด sense ID. การละใน **Plan** ใช้ได้เมื่อ field ไม่เกี่ยวข้องกับ construction หรือเมื่อแผนไม่ยืนยัน proposition ตามนโยบายด้านล่าง.

| Field | Source → Destination | ต้องรักษา / ละได้เมื่อ | วิธีตรวจ | หลักฐานไม่พอหรือขัดกัน |
| --- | --- | --- | --- | --- |
| Speaker / Attribution | Sender ของ turn + `Act=STATE` และ `Frame.scope/modality` → `assertion_source`. Legacy report ใช้ `REPORT.actor` และ relation สำหรับผู้ถูกอ้างว่าพูด | `SPEAKER` เป็นผู้ส่งใน direct State แม้ target เป็นคนอื่น. Quote รักษา reporter ในแหล่งหลักฐาน. Legacy scoped reply ละชื่อผู้กล่าวในถ้อยคำได้เมื่อยังรักษาขอบคำอ้าง | ตรวจ sender/Act และแยก speaker, holder, referent ต่อ clause. สลับ target แล้ว assertion source คงเดิม | ไม่มีสิทธิ์อนุมานผู้กล่าวของ embedded clause. Unsupported attribution ใช้ U เดิม |
| Actor | `Frame.actor` → `actor` หรือ `role_holder` ตาม predicate | คง holder ของ role และ actor ของ report. Person quality ใช้ `actor=None` ตาม S1. Legacy bare-role reply คงถ้อยคำเดิมได้เมื่อ actor ยังตรวจได้จาก source | เทียบ actor แยกจาก target และ turn speaker. สลับ holder ต้องไม่เปลี่ยน assertion source | Holder จำเป็นของ qualified role ที่ขาดให้ abstain |
| Assessment Target | `assessment.person` หรือ `Frame.object`. Qualified role ใช้คู่ `actor/object` → `target` พร้อมชนิด PERSON / NOUN / ROLE | Standalone quality ใช้ person หรือนามอย่างใดอย่างหนึ่ง. Role quality ประเมินบทบาทของ holder รายนั้น. Bare role ไม่มี quality target เพิ่ม | ตรวจ class และ referent/role binding โดยเทียบ edge ของ subject/role head. ห้ามแทนด้วยป้ายทั่วไปใน PQ/PR | Target หรือ role binding ขาดให้ abstain. สอง target ที่ผ่านมาต่างกันและค้นครบให้ clarify |
| Predicate | `Frame.predicate/concept` → `predicate/concept` | เก็บทั้งสองค่าใน content ที่ยืนยัน. ถ้อยคำไม่ต้องออกชื่อ enum. Plan แบบ fallback ไม่ยืนยัน predicate ที่ยังไม่ทราบ | เทียบ exact typed pair และ trace ว่าเลือกการประเมินหรือการเป็นในขอบเดิม | Unsupported predicate ใช้ route เดิม. Typed predicate/assessment ที่ขัดกันให้ abstain |
| Quality Sense | `assessment.quality_sense_id/quality_label` และ QUALITY edge → `quality.sense_id/label`. Legacy noun quality ใช้ QUALITY edge เจ้าของ | PQ/PR ต้องรักษา sense และสื่อคุณสมบัติจริง. Legacy positive noun สื่อการประเมินทางบวกตาม oracle เดิม พร้อมเก็บ `s.127` ที่ resolve ได้. Bare role ไม่มี quality | เทียบ kind, grounded sense ID, canonical label และ evidence ref. เปลี่ยน sense ใน typed contrast แล้วตรวจถ้อยคำเปลี่ยนตาม label | ห้ามยกระดับ lexical-only หรือ association เป็น quality. Sense/label ไม่ตรงให้ abstain |
| Role Complement | `Frame.actor/object`, copula และ role-head refs → `role.holder/label` พร้อม source refs | Qualified role คง proposition เรื่องการเป็นและคง modifier ของ role นั้น. Bare role คง legacy. ไม่มี role fields ใน standalone Q | ตรวจ PERSON→COPULA→ROLE_NOUN และ relation ของ quality กับ role. Compare bare/qualified โดยใช้ holder เดียวกัน | ถ้า copula/role head ที่จำเป็นขาดหรือ role ไม่ตรง object ให้ abstain |
| Clause Polarity | `Frame.polarity` → `clause_polarity` | Q ลบหรือ bare role ลบต้องคงค่าลบ. Qualified role ใน S1 มี clause บวก. ในแผนถามอาจกล่าวถึง polarity แบบทางเลือกได้ | เทียบค่ากับ Frame และ operand. ห้ามใช้ `modifier_polarity` แทน | ค่าไม่อยู่ใน schema หรือขัด scope ให้ abstain |
| Modifier Polarity | `assessment.modifier_polarity` → `quality.modifier_polarity` | มี `POSITIVE/NEGATIVE` เมื่อ attachment เป็น ROLE_COMPLEMENT. Standalone Q และ bare role ไม่มีค่าชนิดนี้ | ตรวจเฉพาะทางที่มี modifier. เปลี่ยนค่าจากบวกเป็นลบต้องเปลี่ยนคุณสมบัติในบทบาทเท่านั้น | ค่า absent ใน complement หรือมีค่าใน standalone Q ให้ abstain |
| Modifier Attachment | `assessment.attachment` + refs → `quality.attachment` | แยก `CLAUSE_PREDICATE` กับ `ROLE_COMPLEMENT`. Legacy positive noun คง schema เดิม แม้ sense ที่สื่อเป็น clause predicate | เทียบ typed binding กับ subject/copula/role-head refs และ clause identity. ตรวจ response ว่าขยายบทบาทจริง | Attachment ไม่ตรง predicate หรือย้ายข้าม constituent ให้ abstain |
| NEG Scope | `Frame.negates`, `Frame.polarity`, attachment, modifier polarity และ NEG edge → `negation.operand/source` | ระบุ operand เป็น standalone quality, copular role หรือ role quality. รูปบวกที่ไม่มี NEG ไม่มี ref. Bare role ไม่ต้องมี `assessment` | Resolve NEG token และตำแหน่งสัมพันธ์กับ copula/role/quality. เทียบคู่ «ผมไม่เป็นครู» กับ «ผมเป็นครูไม่ดี» | NEG ที่ขาด operand, ผิด clause หรือผิดชนิดให้ abstain. Construction นอก S1 ใช้ผลเดิม |
| RAW/NFC Evidence | `Frame.evidence`, `assessment.evidence_refs`, owning `lexical_path` และ `TextView.span()` → `basis.evidence` แบบอ้างอิง | คง half-open Unicode code-point spans และ `mapping`. `UNAVAILABLE` ใช้ RAW=None เมื่อ mapping นั้นถูกต้องและ NFC ยังยืนยัน binding ได้. ถ้อยคำไม่ต้องแสดงพิกัด | ตรวจค่า NFC/RAW/mapping กับ source view และ edge. Ref นับจาก Frame evidence ที่ตัด SPACE ไม่ใช่ index ใน raw path. ปฏิเสธ bool, index หลุด หรือ forged RAW | mapping ถูกต้องแต่ไม่มี RAW รองรับตาม schema. ถ้า NFC, edge หรือ owner ยืนยันไม่ได้ให้ abstain |
| Candidate Ownership | ผลเลือกของ Arbitration → Owner Identity ตาม §1 → `basis.owner` ที่ resolve ถึง Frame/Act/Relation/lexical evidence | Identity คงเดิมเมื่อเปลี่ยน Candidate order ภายใน Analysis เดียวกัน. แยก proof ต่อ owner สำหรับ alternatives และไม่มี selected assertion owner เมื่อ U หรือ incomplete | ตรวจ Turn และ Analysis ต้นทางก่อน resolve Candidate และส่วนภายใน. สลับลำดับแล้วเทียบ selected identities และ semantic result เดิม. Index, span หรือ semantic key อย่างเดียวใช้แทน identity ไม่ได้ | Owner ขาดหรือไม่ตรง, selection เก่า, proof จาก Candidate, Turn หรือ Session อื่น ให้ abstain แม้ค่าผิวตรงกัน |
| Clause Boundary | `Act.span`, relation endpoints และ evidence spans ของ Frame → `basis.clause` กับขอบ operator | Evidence ที่ใช้กับ PQ/PR อยู่ใน clause เจ้าของ. ข้อมูลจาก clause อื่นใช้ได้เฉพาะ relation ที่ legacy contract อนุญาต. ถ้อยคำตอบไม่ต้องแสดง offset | ตรวจ interval containment และ Act/Relation identity. ให้กรณี edge อยู่คนละ clause ล้มแม้ kind และ sense ตรง | Clause association หายหรือไม่ชัดให้ abstain สำหรับ typed assessment |
| Assertion / Quotation / Hypothetical Scope | `Frame.scope/modality` และ owner Act/Relation → `scope/modality` และรูป speech act ที่ตอบกลับ | PQ/PR รับรู้คำกล่าว DIRECT/ASSERTED. Scoped legacy acknowledgment ไม่ยก quoted/conditional content เป็น fact. Fallback และ clarify ไม่มี asserted value | ตรวจ bundled scope/Act พร้อม reporter และ relation. Mutate QUOTED/HYPOTHETICAL/QUESTIONED แล้วต้องออกจาก direct acknowledgment | ใช้ legacy scoped/unsupported route เมื่อ source valid ตามสัญญา. Typed scope ที่ขัดกับ Act ให้ abstain |

## 3. Semantic Consistency Validation

### Analysis Verdict และ Planner Validation

**Analysis Verdict** คือผลที่ upstream ให้ รวมสถานะและ search completeness ตามที่วิเคราะห์ได้ พร้อม selection และ diagnostics เดิม. Planner Validation เป็นผลตรวจกับ Plan ที่เสนอ ณ B1. การปฏิเสธ Plan ไม่เปลี่ยน `Analysis.status`, `sufficiency.search`, selection หรือ Frame ต้นทาง. ผลผ่าน B1 ยังต้องผ่าน B2 และ B4 จึงจะส่ง output ได้. ผลผิดที่ B2 หรือ B4 เป็นการระงับ payload ที่ขอบนั้น และไม่เขียนทับ Analysis Verdict.

`ACCEPTED` และ `REJECTED` ในตารางเป็น logical outcomes ของการตรวจ Plan. การรับ Turn เพื่อออก Ticket ยังเป็นผลของ Conversation lifecycle ตามเดิม. ชื่อ outcomes นี้ไม่กำหนดฟิลด์หรือ API ใหม่.

| Analysis Verdict | Planner Validation | ผลที่อนุญาต |
| --- | --- | --- |
| `SUPPORTED/COMPLETE` | `ACCEPTED` | สร้างคำตอบจากความหมายที่ B1 รับรอง เมื่อ structure และ output ผ่านการตรวจ |
| `SUPPORTED/COMPLETE` | `REJECTED` | คง `SUPPORTED/COMPLETE` ใน Analysis และระงับ assertion จาก Plan ที่ผิด. ส่งได้เฉพาะ Nonassertive Plan ใหม่ที่มีหลักฐานรองรับและผ่านการตรวจแยก |
| `PARTIAL/COMPLETE` | `ACCEPTED` เมื่อ Plan จำกัด assertion ไว้ที่ independent/shared proposition ที่มีหลักฐานพอและ Frozen Contract อนุญาต หรือใช้แผนถามชี้แจง/งด assertion ตามเกณฑ์เดิม. `REJECTED` สำหรับ Plan ที่จะยืนยัน proposition ซึ่งหลักฐานไม่พอหรือ binding ไม่ถูกต้อง | คง `PARTIAL/COMPLETE` แม้ตอบบางส่วนได้. ทุก proposition ที่ตอบต้องย้อนถึง Owner Identity และ proof ของแต่ละ Candidate ที่รองรับ. คง unknown fragments, unresolved alternatives และ proof แยกราย Candidate. ห้ามประกอบ proof ที่ไม่มีอยู่ใน Candidate ใด. หากความกำกวมกระทบส่วนที่จะตอบหรือไม่มี proposition อิสระที่ยืนยันได้ ให้ถามชี้แจงหรืองด assertion ตาม Frozen Contract เดิม. |
| `UNSUPPORTED/COMPLETE` | ตาม route เดิม | Fallback เดิมที่ไม่สร้าง claim จาก prefix, OOV หรือ unlicensed cue |
| `AMBIGUOUS/COMPLETE` | ตาม route เดิม | Clarification จากชุดทางเลือกที่ได้รับอนุญาต โดยไม่เลือกข้าง |
| `ABSTAIN/INCOMPLETE` | ตาม route เดิม | งดการยืนยันและคง diagnostics ตาม S1-A02. Local Candidate ไม่มี authority ของ selected owner |

สำหรับ `REJECTED` ให้แผน nonassertive อ้างเฉพาะข้อมูลที่เชื่อถือได้ เช่น ข้อเท็จจริงว่าการตรวจ binding ล้มเหลว. ตรวจ Plan ใหม่นี้ที่ B1 แยกจาก Plan ที่ถูกปฏิเสธ แล้วผ่าน B2–B4 ก่อนส่ง. กลยุทธ์ `ABSTAIN` ของคำตอบใช้ได้ตาม oracle เดิม โดยไม่เปลี่ยน Analysis ให้เป็น `ABSTAIN`. ถ้าสร้างหรือตรวจ Plan nonassertive ไม่ได้ ให้จบโดยไม่มีข้อความจาก route นี้. S2-P03 ตรวจสองผลแยกกัน. R35 `PARTIAL` คง Semantic Sufficiency และ independent focus ตาม oracle เดิม. ตรวจ owner ของส่วนที่จะตอบและเก็บส่วนที่ยังไม่เข้าใจหรือกำกวมตามหลักฐาน.

### B1 Semantic Validator

**ก่อนสร้างข้อความ** ให้ตรวจในลำดับต่อไปนี้

1. รับ verdict และ Owner Identity ที่ resolve จาก selection ของ Arbitration ตาม §1. ใช้ source `TextView` ภายใน Analysis และ Turn ต้นทาง. สำหรับ S2 single-clause assessment ให้ตรวจ public Frame เทียบกับ Frame เจ้าของจริง. R35 independent focus คง projection ที่ oracle อนุญาตและตรวจ proof ราย owner ตามสัญญา R35.
2. ตรวจค่าและความครบของ applicable fields ตาม §2. QUALITY และ `NEG` ต้องอยู่ใน grounded path ของ owner และตรง sense, kind, canonical label, evidence, scope และ operand. Subject/role และ Act ต้องตรง clause. ตำแหน่งเท่ากันข้าม paths หรือ candidates ไม่เพิ่มสิทธิ์ใช้ evidence.
3. ตรวจ content proposal เทียบ Frame ด้วย semantic values และ typed bindings. ทุก claim ที่จะสื่อจำเป็นต้องมีที่มาจาก Frame/owner. `Plan.basis` ต้อง resolve paths เช่น `owner.acts`, `frame.polarity`, `assessment.attachment`, `assessment.evidence_refs.subject`, `assessment.evidence_refs.quality` และ paths ของ negation/copula/role head ที่เกี่ยวข้อง. Role ใช้ `assessment.modifier_polarity` สำหรับ quality. ค่า basis ที่ไม่มี owner ไม่รับรองความหมาย.
4. แผน assertion ได้ผล `ACCEPTED` เมื่อ Plan ตรง Frame, binding ยัง active และ owner/role/scope ของ evidence ตรวจย้อนกลับได้. ถ้า owner, subject/target, sense, clause หรือ modifier polarity, NEG operand หรือ material evidence ที่จำเป็นขาดหรือขัด ให้ผล `REJECTED` สำหรับ Plan นั้น. แผน nonassertive ตรวจจากหลักฐานและขอบ Analysis/Turn ที่ใช้จริงโดยไม่บังคับฟิลด์ของ assertion ที่ไม่เกี่ยวข้อง. ส่งเฉพาะ Semantic Content ที่ผ่าน B1 เข้าสู่ B2 ตาม §4.

**ขอบ compatibility ของ typed entry point** Tests ใหม่สร้าง Frame และ owner/path ด้วย typed fixtures และใช้ source view จริงสำหรับการตรวจ RAW/NFC. S1-P01 เรียก `plan()` ด้วย neutral view และบางกรณีส่ง Frame โดยไม่มี Candidate. ให้รักษาผลข้อความและ strategy ของการเรียกแบบ preview ตาม oracle เดิม. Preview เป็นผลสำหรับการตรวจ typed call และใช้เป็นคำตอบของ Standalone หรือ opt-in route ได้ต่อเมื่อผูกกับ source จริงและผ่าน Semantic Gate. การเปลี่ยน display text ใน unit tests ของ Realizer เกิดหลัง source validation โดยคง source binding เดิม. [Frozen S1-P01 และ S1-P02](../tests/test_thai_pilot_r36_s1.py#L768)

### Partial Understanding และ Semantic Sufficiency

| กรณี | หลักฐานและขอบการตอบ |
| --- | --- |
| `PARTIAL/COMPLETE` และส่วนที่เป็นอิสระ | คง unknown spans, unresolved fragments และ owner bindings ที่ตรวจได้. ตอบได้เฉพาะ proposition ที่ได้รับอนุญาตตาม independent focus เดิมและมีหลักฐานครบโดยไม่พึ่งส่วนที่ไม่เข้าใจ. ตรวจการแยก clause, referent, predicate, polarity, attachment, modality และ scope เท่าที่จำเป็น. การตอบส่วนที่พอไม่ทำให้ Analysis กลายเป็น `SUPPORTED`. |
| Unknown มีผลต่อ proposition | ถ้า unknown อาจเป็น target, predicate, NEG operand, modifier หรือ cue ที่เปลี่ยน scope ของส่วนที่จะตอบ ให้คงความไม่แน่นอนและถามเฉพาะประเด็นที่หลักฐานรองรับหรืองด assertion. ห้ามตัดคำนั้นเพื่อประกอบ prefix ให้กลายเป็นข้อความยืนยัน. Unknown ที่อยู่นอก clause และพิสูจน์แล้วว่าอิสระยังเก็บแยกได้. |
| `AMBIGUOUS/COMPLETE` และ shared meaning | คง alternatives พร้อม proof ต่อ Candidate. สื่อ shared proposition ได้เมื่อ Frozen Contract ของกรณีนั้นอนุญาตและทุกทางที่เกี่ยวข้องยืนยันส่วนเดียวกันใน scope เดียวกัน. ถ้า ambiguity เปลี่ยน Target, Predicate, NEG หรือ Scope ที่จำเป็น ให้ถามกลับหรือไม่ยืนยัน claim ที่ต่างกัน. คง R35-F9 เป็น clarification ที่ไม่เลือกข้างและไม่เติมข้อสรุปจากการรวม proof. |
| Orthographic variation และ accepted repair | Recognition และ Normalization รักษาพิกัดตาม `TextView`. ความคล้ายของอักขระเสนอทางอ่านได้. Accept repair ตาม guard, licensed paths และหลักฐาน Grammar/Arbitration เดิมเท่านั้น รวมขอบ role, scope และความหมายหลัง repair. ถ้ายังมีคู่แข่งให้คงสถานะตาม oracle เดิม. Planner และ Realizer ไม่มีสิทธิ์ซ่อมคำเพื่อเพิ่มความหมาย. |
| `UNSUPPORTED/COMPLETE` | ค้นครบตามขอบแล้วและยังไม่มี interpretation ที่มีสิทธิ์ยืนยัน. คง fallback เดิมและหลักฐานระดับต้นทางที่พบ. การพบ lexical edge บางส่วนไม่ทำให้มี assertion. |
| `ABSTAIN/INCOMPLETE` | Required stage ค้นไม่ครบ. คง local evidence ที่พบและบันทึกจุดที่หยุดตาม S1-A02. Local Candidate กับ proof ที่พบมีไว้ตรวจ diagnostics โดยยังไม่มีสิทธิ์เป็น selected assertion owner. ห้ามใช้ appearance ของ partial prefix แทนการยืนยันที่ขาด. |

Semantic Sufficiency เป็นเงื่อนไขระดับ proposition และขอบของคำตอบ ไม่ใช่ใบอนุญาตให้เติมข้อเท็จจริงหรือขยายขอบ assessment grammar ของ S1. R35-A2/R35-A3b คง independent/shared focus ของ counted acquisition ตามเดิม และ R35-A3a คง abstention เมื่อ search ไม่ครบ. ข้อกำหนดนี้รักษา Frozen Results และไม่อ้างว่า upstream diagnostic retention ผ่านแล้ว. [R35 Frozen Contract](thai-pilot-r30-graph-contract.md) · [Independent focus](../experiments/thai_pilot/sufficiency.py#L86) · [Accepted spelling recovery](../experiments/thai_pilot/__init__.py#L144) · [หลักฐาน Audit](../reports/thai-pilot-r36-s2-planner-audit.md#4-root-causes-และ-semantic-information-loss-register)

## 4. Plan-to-Response Semantic Invariants

### Typed Realization

| ระดับ | สัญญา | จุดตรวจ |
| --- | --- | --- |
| **Semantic Content** | Plan ใช้ค่าที่ผ่าน Semantic Validation จาก Frame และ Owner Identity. เก็บ holder/target, predicate, role, quality sense, clause polarity, modifier polarity, attachment, NEG operand, scope และ evidence binding เฉพาะที่เกี่ยวข้อง | เทียบค่ากับ Frame และ resolve `Plan.basis` ถึง owner. ค่าที่ไม่เกี่ยวข้องยัง absent. Realizer อ่าน content และเลือกวิธีสื่อ โดยไม่มีสิทธิ์เติมหรือเปลี่ยน claim |
| **Realization Structure** | โครงสร้างประกอบได้จาก typed slots และความสัมพันธ์ เช่น copular predicate ที่มี holder และ role complement ซึ่งมี quality เป็น modifier ของ role นั้น. ให้ NEG ชี้ operand ที่กำหนดและ scope ครอบ node ที่ถูกต้อง. แต่ละส่วนที่สื่อ claim ย้อนถึง field/หลักฐานใน owner ได้. Construction ใช้ชนิดของ slot, attachment และ scope เป็นเงื่อนไข. เติมคำจาก sense/label ที่ผ่าน license แล้ว | ก่อน render ให้เทียบค่าของทุก slot **และความสัมพันธ์ระหว่าง slots** กับ Semantic Content. ตรวจ attachment, scope, NEG target, ขอบของ claim และความครบของ holder/target. การเลือก construction ต้องถ่ายทอดข้ามคำศัพท์และรูปประโยคที่มีโครงสร้างเดียวกัน. ห้าม dispatch ด้วยข้อความ input เต็มประโยค, template เฉพาะ input หรือเงื่อนไขเฉพาะ lemma เพื่อให้ test ผ่าน |
| **Surface Text** | ประกอบถ้อยคำจาก Realization Structure ที่ตรวจแล้ว. การเลือกคำเชื่อม คำอ้างถึง หรือ register ทำได้ภายใต้ meaning เดิม. ผูกข้อความจริง, strategy และ Turn กับ realization ที่สร้างข้อความนั้น | B4 ตรวจที่มาและ payload ก่อนส่ง `Reply` หรือ Standalone Output. ในชุดทดสอบให้ Semantic Oracle ที่เขียนแยกจาก formatter ตรวจความหมายที่ถ้อยคำสื่อ รวมถึง modifier/NEG/scope. การมีคำที่คาดไว้ครบไม่รับรองว่าปฏิเสธ operand หรือประเมิน target ที่ถูกต้อง |

### B2 Structure Validator

ตรวจ Realization Structure **ก่อน** ให้ B3 สร้างข้อความ. Typed slots ต้องตรงกับ Semantic Content ที่ B1 รับรองทั้ง participant และความสัมพันธ์ระหว่าง constituents เช่น holder ของ copular predicate, role complement ที่ผูกกับ holder, quality ที่ขยาย role และ NEG ที่ชี้ operand จริง. ตรวจ scope/modality และ evidence binding ภายใน construction เดียวกัน. โครงสร้างที่เติม claim, เปลี่ยน attachment หรือทำความสัมพันธ์หายต้องถูกระงับแม้ Plan ยังมีค่าครบ.

**Controlled example** «ผมเป็นครูไม่ดี» เก็บ holder=`SPEAKER`, predicate=`ATTRIBUTE/ROLE`, role=ครู, clause polarity=`POSITIVE`, quality=`ดี/s.127` ที่ผูก `ROLE_COMPLEMENT`, modifier polarity=`NEGATIVE` และ NEG operand คือ quality node ของ role complement. Realization Structure จึงต้องคง copular proposition บวกพร้อม quality ลบในบทบาทเดียวกัน. การเลื่อน NEG ไปที่ copular predicate ให้สื่อว่า «ไม่เป็นครู» ถือว่าผิด แม้ target, role และคำปฏิเสธปรากฏครบ. เทียบกับ bare-role negative ของ S2-T05 ซึ่ง NEG อยู่ที่การเป็นและไม่มี quality modifier.

### B3 Trusted Realizer

สร้าง Surface Text จากโครงสร้างที่ B2 รับรองเท่านั้น. เลือก construction ด้วยชนิดของ typed slots, relations, scope และข้อกำหนดไวยากรณ์ที่ใช้ร่วมกัน. เติม lexical content จาก sense/label ใน binding และประกอบ NEG ที่ operand ที่ตรวจแล้ว. การสลับ label ใน slot ที่มีชนิดและหน้าที่เดิมต้องใช้กลไกเดิมโดยไม่เพิ่ม Python formatter รายคำ. ห้ามใช้ source text หรือ test sentence เลือกข้อความตอบ และห้ามอ่าน Surface Text กลับเพื่อสร้างหรือแก้ความหมายของ Plan.

### B4 Output Integrity Gate

ตรวจว่า Surface Text ที่จะส่งเป็นผลที่ B3 สร้างจริงจาก Realization Structure ที่ B2 รับรอง และยังผูกกับ Turn/Invocation, Analysis, Owner Identity ที่เกี่ยวข้อง, strategy และ Semantic Content ชุดเดิม. การแก้ structure, binding, strategy, content หรือข้อความหลังขั้นที่รับรองทำให้ผลตรวจนั้นใช้ไม่ได้. ตรวจอีกครั้งที่ขอบส่งต่อ Reply/Ticket หรือ Standalone display ว่าใช้ payload เดียวกับที่ B4 อนุญาตและ source ยัง active. หาก payload ถูกแทนหลัง gate ให้ระงับก่อนส่ง. การสร้างผลใหม่ต้องผ่านขั้นตรวจที่เกี่ยวข้องจาก source เดิมที่ยัง active.

Digest และ byte equality ตรวจ integrity ของ payload ได้ แต่ไม่พิสูจน์ว่าคำตอบสื่อความหมายถูกต้อง. B1 และ B2 ตรวจความหมายเชิงโครงสร้าง ส่วน B4 ตรวจที่มาและความสมบูรณ์ของผลที่จะส่ง. สำหรับคุณภาพภาษาของ B3 ให้ใช้ **Semantic Oracle ที่เขียนแยกจาก Realizer** ตรวจว่า surface สื่อ participant, polarity, NEG operand, scope และ constituent relations จริง รวมกรณีที่ใช้คำชุดเดียวกันแต่ความหมายต่างกัน. Oracle นี้เป็นเกณฑ์ทดสอบและไม่กำหนดให้ Runtime มี NLP parser ตัวที่สอง.

| Construction | ข้อความต้องสื่อถึง | ข้อความที่ต้องตก oracle |
| --- | --- | --- |
| Person/Noun quality | ผู้ส่งกำลังกล่าวหรือประเมิน target ที่ระบุและ quality เดิมพร้อม polarity. เปลี่ยนมุมมองสรรพนามตามผู้ตอบ เช่น ผู้ส่งกล่าวถึงตัวเองหรือคู่สนทนา | หัวข้อกว้างที่ทำให้ target หาย, นำ `SPEAKER` ไปแทน `THIRD_PARTY`, ตัด quality หรือทำให้การรับรู้กลายเป็นคำตัดสินของระบบ |
| Qualified role | ผู้ส่งบอกว่า holder เป็น role และคุณสมบัติขยาย role ของ holder คนนั้น. เมื่อ modifier ลบ การเป็นยังเป็นบวก | ละ holder, role หรือ quality, ใช้ NEG ที่การเป็น, หรือใช้ quality เป็นการกล่าวถึงตัวบุคคลนอกบทบาท |
| Legacy bare role / positive noun | คงคำตอบและ strategy ตาม frozen oracle. Phenomenon ที่แสดงเพียงทิศประเมินหรือการปฏิเสธแบบ legacy คง source binding แบบที่ตรวจได้ | เติม modifier ให้ bare role, สร้าง assessment ให้ legacy wire หรือทำให้ noun sense เปลี่ยน |
| Quoted/Hypothetical/Questioned | ถ้าตอบถึงเนื้อหาต้องอยู่ในรายงานคำกล่าวหรือสมมติฐานเดิม. Scoped acknowledgment แบบเดิมละรายละเอียดในถ้อยคำได้เมื่อ Plan/Analysis ที่เกี่ยวข้องยังเก็บขอบเขต | ยืนยันคำอ้าง สมมติฐาน หรือคำถามเป็น fact ของโลกหรือเป็นคำตัดสินของผู้ตอบ |
| Clarify / Abstain / Unsupported | สื่อความไม่พร้อมยืนยันและถามเฉพาะค่าที่หลักฐานอนุญาต | เลือกข้างใน ambiguity, ยก local reading ที่ค้นไม่ครบเป็น assertion หรือใช้ข้อความที่ขึ้นต้นได้เพื่อบังคับให้ได้ Frame |

### Independent Semantic Oracle

ตรึง expected meaning ของแต่ละ ID และ arm จาก Test Fixture และ Contract ก่อนเห็นผลของ Realizer. Fixture กำหนดค่าที่ต้องมี ค่าที่ต้องไม่มี และความหมายที่ห้ามสื่อ เช่น ห้ามใช้ NEG ของ quality ไปปฏิเสธ copular role. ครอบคลุม Target/Participant, Predicate, Quality Sense, Clause Polarity, Modifier Polarity, Modifier Attachment, NEG Operand, Scope/Modality, relations ระหว่าง constituents และ Assertion Source เฉพาะค่าที่เกี่ยวข้อง. ใช้ expected record เดียวเป็นฐานของการเทียบแต่ละชั้น โดยเก็บผลของแต่ละชั้นแยกกัน.

| ชั้นของ oracle | วิธีประเมินอย่างอิสระ |
| --- | --- |
| **Semantic Content** | เทียบ field และ expected owner/refs ที่ระบุใน fixture กับค่าที่ B1 ใช้. ตรวจว่าข้อมูลแต่ละ proposition เป็นค่าจาก Frame ที่อนุญาต และ paths resolve ถึง proof จริง. ตรวจ scope และ assertion source พร้อม participant และ sense. ห้ามสร้าง expected values จาก projection ของ Planner ที่กำลังทดสอบ |
| **Realization Structure** | เปรียบเทียบชนิด, ค่า และ links ของ slots กับ constituent relations ใน fixture เช่น holder → copular role, role → quality modifier และ NEG → quality. เปรียบเทียบ scope/modality และแหล่งผู้กล่าวกับ expected proposition. โครงสร้างที่มี slot ครบแต่ผูก attachment หรือ NEG ผิดต้องตก structural check. ผล B2 ใน Runtime ใช้สังเกต boundary และไม่ใช่ oracle อิสระของ test |
| **Surface Text** | ประเมินว่าผู้รับสารตีความผู้กล่าว ผู้ถูกประเมิน predicate, quality และความสัมพันธ์ได้ตาม fixture. ตรวจความหมายและข้อห้าม เช่น สื่อว่าผู้ใช้บอกว่าตนเป็นครูและประเมินคุณภาพในบทบาททางลบ โดยไม่ปฏิเสธการเป็นครูหรือกล่าวแทนว่าเป็นความเห็นของระบบ. หากเช็ก sense ID โดยตรงจากถ้อยคำไม่ได้ ให้ตรวจความหมายที่สื่อในชั้น surface และตรวจ ID จาก typed evidence ในชั้น content |

การตรวจ surface อัตโนมัติใช้ได้เมื่อเกณฑ์ของ construction ที่ทดสอบเขียนอิสระจาก Production Realizer และตรวจความสัมพันธ์กับ scope ได้จริง. ห้ามใช้ actual text เป็น expected text, ใช้ renderer เดียวกันสร้าง golden sentence หรือให้ผ่านเพราะพบคำสำคัญครบ. Exact-sentence matching คงไว้เฉพาะ oracle เดิมที่ Frozen กำหนด. Exact equality ระหว่างคำตอบที่ B4 ตรวจแล้วกับ payload ตอนส่งเป็นหลักฐาน transport เท่านั้น.

**Human Evaluation Protocol** ใช้เมื่อเกณฑ์อัตโนมัติยังตัดสินความหมายของ Surface Text ไม่ได้.

1. **Initial Independent Evaluation** ให้ผู้ประเมินภาษาไทยสองคนอ่าน Surface Text และบริบทขั้นต่ำที่จำเป็นแยกกัน. รอบแรกไม่แสดง Expected Fixture, Semantic Slots, Realization Structure, formatter หรือผลของอีกคน. ให้แต่ละคนบันทึก proposition, referent, ผู้กล่าว, predicate/quality, polarity, NEG operand, scope, modality, constituent relations และ claim ที่เพิ่มหรือหาย. เก็บช่วงข้อความจริงที่รองรับการตีความแยกตาม Test ID และ arm.
2. **Disagreement Adjudication** เมื่อผู้ประเมินเห็นต่าง ให้ผู้ประเมินภาษาไทยคนที่สามที่เป็นอิสระจากรอบแรกพิจารณาข้อความจริง, บริบทขั้นต่ำ และผลประเมินที่ต่างกัน แล้วเทียบกับ Expected Fixture ที่ตรึงไว้. ตัดสินเป็นราย semantic field และบันทึกเหตุผลกับหลักฐานข้อความสำหรับแต่ละข้อที่ต่างกัน. จำนวนเสียงหรือคะแนนรวมเพียงอย่างเดียวใช้ตัดสินให้ผ่านไม่ได้.
3. **Acceptance** ให้ `PASS` เมื่อมีหลักฐานรองรับทุก semantic field ที่จำเป็น, ครบเงื่อนไข applicable checks และผล adjudication เมื่อจำเป็นไม่เหลือข้อขัดแย้ง. ใช้ `FAIL` เมื่อพบความหมายหรือ relation ผิดที่มีหลักฐานชัด. ใช้ `NOT_TESTED` เมื่อยังตัดสินความหมายไม่ได้หรือหลักฐาน adjudication ยังไม่พอ. ใช้ `BLOCKED_DEPENDENCY` เฉพาะเมื่อ prerequisite ที่จำเป็นขาดจริงตาม Acceptance Classification. ห้ามให้ `PASS` จาก Structural Validation, exact text equality หรือการพบคำสำคัญครบเพียงอย่างเดียว.

Oracle และ human protocol อยู่ในงานทดสอบ. ไม่มี NLP parser ตัวที่สองหรือ LLM เป็น Runtime engine และผลจาก LLM ไม่ใช้แทนหลักฐานการทดสอบ. [การใช้ oracle ใน Matrix](thai-pilot-r36-s2-test-matrix.md#semantic-oracle-และหลักฐานการผ่าน)

## 5. Publication Safety และ Memory

- สำหรับ assessment และ nonassertive response ในขอบ S2 ให้ opt-in Pilot สร้าง `Reply` จาก payload ที่ผ่าน B1–B4. `Reply`, accepted Ticket และ Publication ต้องอ้าง realization เดียวกัน. `Plan.text` ที่ผ่าน gate, `Reply.text`, ticket และ argument ของ sink ต้องเท่ากันทุก code point. ให้ระงับ draft ที่ถูกเปลี่ยนก่อน accept และระงับการเขียนถ้าข้อความที่ handoff ไป delivery ต่างจาก payload ที่ผ่าน gate.
- Standalone ใช้ B1–B4 ชุดเดียวกับ opt-in สำหรับ assessment output โดยผูกกับ Invocation ต้นทาง. การแสดงผ่าน display เป็นปลายทางของ Standalone. Route นี้ไม่สร้าง Publication Ticket, ไม่เรียก opt-in sink write/flush และไม่เขียน Memory. หลัง Invocation สิ้นสุด ให้ปฏิเสธ binding หรือผลตรวจที่นำมาจาก Invocation นั้น. S2-P10 ตรวจทั้ง output ที่ได้รับอนุญาตและการระงับ payload ที่ถูกแทนหรือหมดอายุ.
- Sink เขียนครบด้วยจำนวนแบบ `int` ที่ถูกต้อง, flush สำเร็จ และยืนยัน receipt ของ ticket เดียวกัน จึงเป็น `PUBLISHED`. Short write ไม่เรียก flush. Short write, flush exception หรือ finalize ล้มเหลวเป็น `PUBLICATION_UNCONFIRMED`. อาจมีข้อความบางส่วนหรือทั้งหมดออกไปที่ sink แล้ว. ไม่มี published context ใหม่จาก ticket นี้. Stale/cross-session ticket ต้องถูกปฏิเสธตาม lifecycle เดิม.
- Assessment, clarify และ fallback จากข้อความใน S2 ไม่มีสิทธิ์เขียน Structured Memory. ตรวจ `Turn.memory_proposal=None`, `memory_validation=NO_CHANGE`, `memory_status=NO_CHANGE` และ store object identity เดิม. Generated text หรือ strategy ที่หน้าตาเหมือน Memory command ไม่สร้าง admission. สิทธิ์เขียนเป็นผลของคำสั่งผู้ใช้ที่ validator เดิมอนุญาตและ commit ด้วย receipt ที่ยืนยันแล้วเท่านั้น. Positive control ใช้คำสั่งเดิมที่มีสิทธิ์จริงและตรวจทั้ง complete/short/flush.
- Failure หลัง accept ต้องคง Structured Memory เดิมแม้มี write proposal ที่อนุญาต. `NameFact` อยู่ใต้สัญญา Name route ซึ่งมี transition ที่ accept. Assessment ใน S2 ต้องคง NameFact. โดยไม่เปลี่ยน Production lifecycle ให้ตรวจ Session isolation, stale reply และ reset ตาม oracle เดิม. [Conversation publication](v0.1-context-adapter-r2-contract.md#2-publication-lifecycle-และ-recovery) · [Pilot adapter](../experiments/thai_pilot/experimental_context.py#L138) · [Structured Memory](../experiments/thai_pilot/structured_memory.py#L206)

## 6. Transfer Evidence และเหตุผลเลือกแนวทาง

| ต้นเหตุจาก Audit | กลไกที่เสนอและหลักฐานที่จะตรวจ |
| --- | --- |
| `planner._entity_reply()` ใช้ `object` และ clause polarity แบบเดิม ส่วน assessment.person, quality และ modifier scope ไม่ถูกเรียบเรียง | ใช้ projection จาก typed bindings ตาม participant, predicate และ constituent. ตรึง oracle บวก/ลบ, person/noun, role/quality, legacy controls และหลักฐานของ operator ก่อนแก้. Probe หลาย sense ใช้ fixture สังเคราะห์ข้าม Lexer/Grammar |
| `_result()` ส่ง Frame และ Candidate แต่ `Plan.basis` ใช้ป้ายชื่อทั่วไป. `step()` ส่งข้อความถึง ticket โดยไม่ตรวจ content กับ source | ผูก basis กับ owner ของ turn และใช้ typed rendering ที่ขอบ Plan/Reply. ตรวจ decoy, swapped order, stale owner, scope และข้อความผิดที่ฉีดในแต่ละ boundary. ขยายเฉพาะ assessment route เพื่อรักษา legacy และ Production |

การเติม formatter เดิมอย่างเดียวมีต้นทุนเริ่มต้นต่ำและยังพิสูจน์ owner และ handoff ไม่ได้. การ parse คำตอบซ้ำเพื่อเทียบกับ input เพิ่มความไม่แน่นอนของภาษาและผูก Planner กับ surface. ข้อเสนอใช้ representation ภายในขนาดเล็กและ immutable สำหรับ source binding กับ typed content ทำให้พอร์ตและตรวจ invariant ได้โดยอ้างหลักฐานเดิมใน RAM. การเพิ่ม schema ภายนอกหรือเก็บข้อความดิบซ้ำอยู่นอกขอบ.

**Resource-only Transfer · `NOT_TESTED`** E2E รอบนี้ใช้ grounded quality `ดี/s.127`. S2-T07 ใช้ `fixture.q2/สุภาพ` เป็น synthetic typed input จึงตรวจ Planner/Realizer หลังมี Frame และ licensed binding ใน fixture แล้ว. หลักฐานนี้ยังไม่ยืนยันว่าการเพิ่ม Knowledge Resource อย่างเดียวทำให้ระบบรู้จักรูปคำ, license sense, ประกอบ Frame, เลือก owner และส่งความหมายถึง Planner ได้ตลอด pipeline. การรับรองอยู่ใน Foundation Transfer แยก. เกณฑ์ที่เสนอให้ตรึง Runtime และงบ แล้วเทียบ A/B ที่เปลี่ยนเฉพาะ reviewed resource พร้อม contrast ข้าม lexical family และ negative control ของ unlicensed evidence. ตรวจรายชั้นตั้งแต่ Recognition ถึง Planner โดยรักษา source/owner และ scope. จนกว่าจะมีหลักฐานของ Gate นี้ สถานะ S2 หรือ TASK-022 ไม่รับรอง Resource-only Transfer.

- อ่าน public snapshot ของ PyBot อีกครั้งผ่าน HTTPS ที่ revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` เฉพาะ `runtime.turn/_copy`, `arbiter.choose` และ `compose.pick`. ซอร์สยืนยันว่า reply/ผล state ผูกกับ responder ที่ชนะ และ composer ใช้ wording pool. แนวทางของโครงการใช้การคงเจ้าของผลเลือก แต่รักษาความหมายด้วย Frame ตามสัญญาโครงการ. การแชร์ mutable state เมื่อ copy ไม่ได้และการใช้คำตอบเป็นตัวแทนความหมายไม่มีในข้อเสนอ S2. ไม่รัน PyBot. [Reference architecture](pybot-repository-architecture.md#4-การวิเคราะห์-subsystem-จาก-source) · [Runtime](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/runtime.py) · [Arbiter](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py) · [Composer](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/__init__.py)
- Iwasaki และ Ingkaphirom แยก participant reference และขอบคำอ้างในตัวอย่างการทำ gloss. Unicode UAX #15 ให้หลัก canonical equivalence และ NFC ส่วน RAW mapping เป็นสัญญาของโครงการ. PROV-DM ใช้แนวคิด derivation สำหรับการย้อนจากผลไปต้นทาง. การใช้ owner locator และการทดสอบ NEG ที่ operand เป็นข้อออกแบบของ S2 บนขอบ S1. [A Reference Grammar of Thai](https://assets.cambridge.org/97805216/50854/frontmatter/9780521650854_frontmatter.pdf#page=15) · [Unicode UAX #15](https://www.unicode.org/reports/tr15/#Norm_Forms) · [W3C PROV-DM](https://www.w3.org/TR/prov-dm/#section-derivation)

## 7. Acceptance Criteria

1. **S2 Acceptance** ต้องได้ `PASS` ทุกการตรวจที่ S2 เป็นเจ้าของใน [Final Test Matrix](thai-pilot-r36-s2-test-matrix.md) ครบทุกชั้นที่เกี่ยวข้องและทุกแขน รวม S2-owned checks บน regression rows. `FAIL`, `BLOCKED_DEPENDENCY` และ `NOT_TESTED` ของการตรวจที่จำเป็นต่อ S2 ขวางการรับรอง. `NOT_APPLICABLE` (`—`) ใช้กับชั้นที่อยู่นอกจุดเข้าทดสอบเท่านั้น. `BASELINE_RED_UNCHANGED` ใช้กับผล Frozen ที่เข้าเงื่อนไขใน Matrix และไม่ใช้แทน `PASS` ของ S2.
2. Matrix มี 91 IDs. รักษา Test IDs, Input และ Expected Structures เดิมทุกแถว รวม A–F ทั้ง 35 แถวและ unsupported ทั้ง 6 แถว. ตรวจ Owner Identity ก่อน Arbitration, การคง owner เมื่อ reorder และการ resolve `Plan.basis` ผ่าน Typed Source Binding. ตรวจ B1–B4 ด้วย expected records ที่ตรึงจาก fixture และ Contract. ต้องมีหลักฐานทั้ง Structural Validation และ Surface Semantic Evaluation ตามขอบของ ID. เมื่อยังตัดสิน surface ไม่ได้ ให้ใช้ Human Evaluation Protocol และงด `PASS` จนกว่าจะมีหลักฐานที่พอ. คง independent focus, alternatives, known/unknown boundaries และ search incompleteness ตาม Frozen Results เดิม.
3. **Standalone และ verdict separation** ให้ S2-P10 ผ่านทุก subcase รวมสอง positive structures และการระงับ NEG mutation, stale owner และ surface mutation. คง S2-P05 เดิมและ acceptance ของ opt-in lifecycle รวม store เมื่อ short write/flush failure. ใน S2-P03 ให้พิสูจน์ว่า `SUPPORTED/COMPLETE` คงเดิมเมื่อ Planner Validation เป็น `REJECTED` และออกได้เฉพาะ Nonassertive Plan ที่ตรวจแยก. ถ้าไม่มีแผนดังกล่าวต้องไม่มีข้อความ. [Coverage Mapping](thai-pilot-r36-s2-test-matrix.md#coverage-mapping)
4. **Frozen regression** รักษา Expected Results เดิมและรายงานผลของ Frozen S1 แยกจาก S2-owned acceptance โดยเฉพาะ S2-R07/S2-R08. แยกจำนวน Test IDs, methods, subtests และ skips. Baseline RED ที่ทำซ้ำได้ยังคงเป็น RED และต้องระบุ assertions ที่ตรงกันและหลักฐานว่าไม่มี regression ใหม่. หาก dependency ไม่ผ่าน ให้บันทึกผลกระทบต่อ positive path หรือ diagnostic ที่ยังรับรองไม่ได้. S2 รับรองได้เฉพาะการปฏิเสธ assertion ที่ขอบของตนเมื่อ binding ตรวจไม่ได้หรือ search ไม่ครบ. การป้องกันนั้นไม่ได้ยืนยันว่า upstream admission ถูกต้องหรือกู้คืน diagnostics ที่หายไปแล้ว. [Acceptance Classification และ dependency split](thai-pilot-r36-s2-test-matrix.md#acceptance-classification)
5. **TASK-022 completion** ต้องผ่าน foundation dependencies ที่จำเป็นตามเกณฑ์ปิดงานที่ Owner รับรอง รวม Foundation Transfer ก่อนอ้าง Resource-only Transfer. การรับรองเฉพาะ S2 ไม่ปิด TASK-022. ตรวจ source, README/DESIGN และ diagram ตาม closing gate ของ implementation และรอหลักฐาน Full Suite, Source Integrity, CI และ Merge จาก Owner. รอบนี้ส่งเอกสารที่สถานะ `PENDING_OWNER_APPROVAL`.

## 8. Recommended Test-first Implementation Order

1. Owner และ ChatGPT ตรวจรับ Owner Identity เชิงสัญญา, field mapping, B1–B4, ขอบ Standalone Invocation, การแยก Analysis Verdict/Planner Validation และ Test IDs. ตรึง fixture definitions และ rubric ก่อนรัน executable RED. ให้ทบทวน carrier ของ Owner Identity และ Realization Structure เมื่อออกแบบ implementation โดยไม่ผูกสัญญากับชื่อฟิลด์ใหม่. การปิด Foundation dependencies และ Resource-only Transfer ใช้เกณฑ์แยกที่ Owner กำหนด.
2. สร้าง Typed Planner tests และ binding negatives ก่อน เพื่อพิสูจน์การคง target, sense, polarity, operand และการแยก owner. ตรวจและรายงาน dependencies ของ S1 admission/diagnostics แยกตามขอบที่อนุมัติ.
3. ทำ projection และ semantic gate ที่ขอบ Pilot หลัง Owner อนุมัติ implementation. ใช้ผล controlled contrasts และ metamorphic tests ตรวจ Realizer และ scoped acknowledgment. จากนั้นรัน A–F เพื่อยืนยันว่าไม่ขยาย grammar/licensing.
4. ทดสอบ semantic handoff, injected mismatch, sink outcomes, isolation และ Memory permission ตามลำดับ. รัน frozen regressions และ closing gate หลังแก้. ให้ Memory Admission implementation อยู่คนละงานตามแผน Owner.

รอบนี้ส่ง Contract และ Final Test Matrix ให้ Owner กับ ChatGPT ตรวจรับก่อนเริ่ม Test-first RED.
