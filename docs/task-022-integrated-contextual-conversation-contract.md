# TASK-022 · Integrated Contextual Conversation Contract

**TASK-022 OPEN · Implemented and integrated ในขอบที่ระบุใน §9**

§§1–7 เก็บข้อเสนอและหลักฐานก่อน Implementation. §8 เก็บขอบและ oracle สำหรับรอบพัฒนา. §9 ระบุพฤติกรรมปัจจุบันของ Experimental Pilot Track B. แหล่งอ้างอิงคือ [Public Session baseline](../reports/TASK_022_INTEGRATED_CONTEXTUAL_CONVERSATION.md), [Phase 3](../reports/TASK_022_PHASE3_PARTIAL_UNDERSTANDING.md), [Session Memory Discovery และผล Independent Review ที่บันทึกไว้](../reports/TASK_022_SESSION_MEMORY_FOUNDATION_DISCOVERY.md#7-ผลตรวจและขอบ-discovery), [R22](thai-pilot-r22-contract.md) และ [Name Memory](v0.1-name-memory-contract.md).

## 1. Architecture Impact Matrix

| Subsystem | Input → Output และหน้าที่ | Evidence ownership / dependencies | Failure propagation และจุดแก้ |
| --- | --- | --- | --- |
| 1 · Thai Text Normalization | RAW → TextView/NFC และ RAW map | TextView ของ turn เดิม ผูก AnalysisOrigin และ TurnKey | Validation/หมดงบหยุดทางอ่าน ใช้ normalization เดิม. ข้อความภายใน «จำไว้ว่า» ใช้ slice บน View เดิม |
| 2 · Lexical Analysis | TextView + Knowledge Snapshot → issued lattice, senses, spans | Exact Lexeme กับ Snapshot/View. Graph เฉพาะที่ issuer อนุญาต | OOV/OPAQUE หรือ cutoff คงตามเดิม. ไม่มี memory hint ที่ออก sense/role แทน lexical evidence |
| 3 · Grammar and Clause Composition | Exact path + scope/cue → clauses, Acts และ Relations | Clause Evaluator และ path เดียวกัน. clause boundary ต้องมีหลักฐาน | เพิ่ม construction สำหรับ remember/correct/query ที่ผูก operator กับ operand. ClauseDiagnostic และ role-free fragment คงนโยบายเดิม |
| 4 · Semantic Frame Construction | Clause reading → Frame, reference roles, polarity, modality และ time | Frame และ evidence ที่ Grammar ออก ไม่สร้าง replacement Frame จาก Store | ช่องหายคง unresolved. negation/time ไม่ขยายขอบ. เพิ่ม schema ของ subject/operation และ typed query slots ให้ใช้ร่วมกับ Frame เดิม |
| 5 · Candidate Registration | Exact origin, path และ reading → admitted owner/selection inputs | CandidateOwner, Snapshot Authority, lexical identity | Full-source checks และ budget gates คงเดิม. ปฏิเสธ stale/detached/foreign ผ่านเส้นทางเดิม. Diagnostic owner ไม่เข้ากลุ่มที่เขียนหรือยืนยัน |
| 6 · Assessment and Evidence | Selected owner/projection → proof หรือ reason | B1, source coverage, role/boundary และ temporal lineage ตาม claim | คง S/R/B/C และ utterance grant. เพิ่ม dependency ของ storage intent ตามข้อ 3. ใช้หลักฐานเดิมประกอบ โดยสิทธิ์พูดอย่างเดียวไม่อนุญาตเขียน |
| 7 · Session Context | Accepted state + current TurnKey → checked topic, referents และ pending | Conversation lifecycle และ published antecedent ของ generation เดียว | Context หมดอายุหรือเปลี่ยน topic จะเสียสิทธิ์ใช้ pointer. ใช้ projection เดิมและส่ง binding evidence ให้ Pilot ใน turn นี้. ไม่ใช้ history ดิบ |
| 8 · Memory Admission | Storage intent + selected operands + Store → delta proposal หรือ rejection | Exact selected owner และ original TurnKey. schema registry, quantity/identity checks | ตรวจ semantics ก่อน preview. Invalid claim ให้เหตุผลและคง Store. ใช้ reducer เดียว. เก็บ legacy route ผ่าน adapter ที่อยู่หลังกฎเดียวกัน |
| 9 · Memory Retrieval | Bound typed query + active Store → facts/alternatives/unknown | Same instance/generation, active revisions และ source turns ของ facts | ไม่มี referent จะไม่เลือกด้วยจำนวน fact. ข้อมูลหมดอายุ/ถูกถอนถูกกัน. ย้ายผล retrieval ให้เป็น evidence สำหรับ Planner |
| 10 · Reference Resolution | Current mention, query slot, checked Context/Pending → typed binding set | Current source evidence และ prior antecedent หลักฐานคนละส่วน. ไม่สับเปลี่ยน owner | ประเมิน alternate bindings ก่อนอ่านค่า. ไม่มี antecedent หรือมีหลายทางให้ถาม. ไม่เปลี่ยน Production Resolver. reuse projection และ validators |
| 11 · Dialogue Planning | Semantic sufficiency + query/binding + proof/preview → Plan และ basis | exact selected owner หรือ fact revision และ source linkage ที่ตรวจแล้ว | รวม memory route เข้ากับ decision path ของ Pilot Planner. ถามเฉพาะ slot ที่ขาด. rejection ไม่เรียก assertion formatter |
| 12 · Response Realization | Plan ที่ได้รับอนุญาต → ถ้อยคำไทย | Grant/typed reply content จาก Planner. ไม่มี Store access | ใช้ actor/polarity/time และ perspective เดิม. เพิ่ม formatter ตาม speech act/typed value เท่าที่จำเป็น. ห้ามตีความ RAW หรือเลือก fact ใหม่ |
| 13 · Session Update | Accepted reply ticket, result จาก sink และ delta → immutable next state | exact proposal/base/ticket, TurnKey, generation และ caller sequencing | ใช้ prepare/accept/deliver เดิม. Generic writes หลัง matching receipt. NameFact ที่ accept คงเดิม. Reset ล้าง RAM และกัน receipt รุ่นเก่า |

จุดต้นทางสำคัญคือ [TextView](../experiments/thai_pilot/orthography.py#L108), [lattice](../experiments/thai_pilot/lexicon.py#L98), [Grammar sequence](../experiments/thai_pilot/grammar.py#L1331), [Candidate Admission](../experiments/thai_pilot/source_binding.py#L305), [AssessmentProof](../experiments/thai_pilot/assessment_binding.py#L546), [Pilot Session](../experiments/thai_pilot/experimental_context.py#L137), [Context projection](../thai_ai/conversation.py#L189), [Context reduction](../thai_ai/_conversation_context.py#L127), [Planner](../experiments/thai_pilot/planner.py#L682) และ [Delivery](../thai_ai/conversation.py#L393).

## 2. Current-to-Target Data Flow

**ปัจจุบัน** Track B ตรวจ Name precedence → Analyze/Plan จากข้อความปัจจุบัน → legacy R22 matcher อาจอ่านได้แม้ Analysis UNSUPPORTED → legacy memory formatter เลือกข้อความแทน Pilot Plan → delivery → commit หลัง receipt. Matcher ตรวจ grounded noun และหน่วยในรายการแยกกัน. การถามสีแบบละ noun ใช้ entity=None และอาจเลือก sole value. [Legacy matcher](../experiments/thai_pilot/memory_language.py#L22) · [Session route](../experiments/thai_pilot/experimental_context.py#L98)

**Proposed** ใน non-Name turn ให้ resolve semantic claim/query ครบก่อนทำ Plan. Proposal และ retrieval results เป็น typed input ของ Planner ภายใน turn เดิม. ใช้ publisher และ Store lifecycle เดิมโดยเพิ่ม preconditions ที่ขาด.

```mermaid
flowchart LR
    U["Thai input · RAW/NFC เดิม"] --> G["Grammar and Admission · exact reading และ owner"]
    G --> P["Semantic sufficiency · เลือก claim หรือ query"]
    X["Checked Session Context · topic และ antecedent"] --> B["Reference Resolution · ตรวจตัวอ้าง"]
    P --> B
    S["Session Store · active facts พร้อม provenance"] -->|ข้อมูลสำหรับตรวจ candidate ที่ผูกแล้ว| B
    P --> W["Memory Admission · ตรวจคำขอและ operand"]
    W --> D["Write proposal · exact base และ revision"]
    B --> Q["Retrieval · fact, alternatives หรือ unknown"]
    D --> L["Dialogue Planner · เลือกการตอบหรือถามกลับ"]
    Q --> L
    P --> L
    L --> R["Realizer · ถ้อยคำตามหลักฐานที่ Plan อนุญาต"]
    R --> T["Existing ticket and delivery · ส่งและตรวจ receipt"]
    T --> C["Commit · matching receipt ของ proposal"]
    D --> C
    C --> N["Next Session snapshot · Store รุ่นถัดไป"]
```

Outcome ด้าน semantic read, คำตอบที่ Realizer สร้าง และ receipt การส่งเป็นคนละหลักฐาน. Acknowledgment จาก Assistant ใช้แสดงผลของ proposal. ไม่มีเส้นทางกลับเข้า write admission. จุดที่ต้องทวนจาก PyBot คือ current clause ที่ระบุเรื่องใหม่สามารถยกเลิกการสืบ referent เก่า. ต้นแบบนี้ใช้ exact binding และ owner checks ของโครงการ. ใช้ผลศึกษา Dialogue State Tracking และ revisions จาก Discovery เดิมโดยไม่เพิ่มข้อมูลหรือ dependency. [PyBot reference resolver ที่ snapshot เดิม](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py#L391) · [Reference research เดิม](../reports/TASK_022_SESSION_MEMORY_FOUNDATION_DISCOVERY.md#5-proposed-generic-memory-architecture-และ-behavioral-contract)

## 3. Memory Admission Contract

1. **Authority** ระยะแรกต้องมี explicit user remember, correction หรือ retract operator ที่ Grammar ผูกกับ exact claim operands ใน clause เดียวกัน. Owner, View, Snapshot, source roles, scope และครบทุก dependency. ถ้า viable parses ต่างกันในความหมายที่ต้องเขียน ให้ถามก่อน. Question, quote, hypothesis, uncertainty, unknown ที่กระทบ operand, search cutoff, detached proof, AI-generated text และ role-free diagnostics คง Store เดิม. ที่มาเป็นสิ่งที่ผู้ใช้ยืนยันภายใน Session.
2. **Quantity** ประเมิน cardinal + classifier + noun ที่ Grammar ออก ด้วยกลไกเดียวกับ quantity composition และ revalidation ของ Candidate. ใช้ classifier classes, project concept paths หรือ graph witness ที่มี authority ตามสัญญาที่อนุญาต. ห้ามใช้ class label จาก memory hint หรือ concept hash เพียงอย่างเดียวเป็น license. Explicit unit ที่ใช้ไม่ได้ให้ INVALID_CLAIM พร้อมตำแหน่ง/เหตุสำหรับชี้แจงก่อน preview. Scope, polarity และ actor จาก claim ต้องตรงกับ write. [Quantity composition](../experiments/thai_pilot/phrases.py#L168) · [Quantity evidence revalidation](../experiments/thai_pilot/assessment_binding.py#L306)
3. **ผลและ atomicity** เส้นทางเดียวคืน ELIGIBLE+proposal, INVALID_CLAIM, UNRESOLVED, CONFLICT, NO_CHANGE, STALE หรือ CAPACITY_LIMIT. ELIGIBLE ยังเป็น preview. ตรวจ validity ก่อนตรวจว่าชน key ใด และตรวจเดิมซ้ำก่อน commit บน exact base. Invalid input ไม่จอง key, ไม่เพิ่ม revision/last-write และไม่สร้าง fact. Acknowledgment ของ invalid proposal อธิบายจุดผิดหรือถามหน่วย. ไม่ประกาศว่าเก็บแล้ว.
4. **Legacy invalid state** ในการเปิด integrated mode ให้ตรวจ legacy entries ที่พิสูจน์ canonical noun และหน่วยกับ Snapshot ได้. ถ้า incompatible หรือพิสูจน์ไม่ได้ ให้ exclude จาก active lookup และ conflict. เก็บ prior record/status ใน in-RAM audit ที่จำกัดและไม่เขียนทับค่าหรือหน่วยให้อัตโนมัติ. เมื่อผู้ใช้ยืนยันรายการที่ valid ใหม่จึงสร้าง active revision พร้อม provenance ปัจจุบัน. ห้ามใช้ invalid record เป็นหลักฐานยืนยันจำนวนเดิม. การแยก legacy compatibility และการ quarantine ต้องผ่าน Owner oracle ก่อนเปิดใช้งาน.

## 4. Reference Resolution Contract

Resolver รับ query role (referent/property/event), current utterance evidence, admissible candidates และ checked Working Context. Priority ของหลักฐานคือ explicit binding ปัจจุบันภายใน scope → บริบทที่ยัง fresh (รวม published pending ที่มี relation ตรง) → explicit re-entry ของ entity/เวลาเก่า. ใช้ Store เพื่อหา candidate ที่สอดคล้องกับ binding หรือ explicit remembered query. จำนวนที่พบและ recency จัดลำดับการถามได้ แต่ไม่อนุญาต binding เอง.

คำชี้เฉพาะต้องมี antecedent ที่เข้ากันกับ semantic role, topic/continuity, time และ Session. «อันนั้นสีอะไร» ถ้าไม่มี antecedent ให้ถาม «หมายถึงชิ้นไหนครับ?» แม้ stored color มีรายการเดียว. ถ้ามีสอง candidates ที่เข้ากันให้ถามเพื่อแยก หาก user ระบุ «สมุด» ใน turn ถัดไปของ pending ที่เผยแพร่จริงจึงตรวจใหม่. Pending ถือ query role, candidate IDs, anchor, generation และ published turn. ใช้ได้ใน eligible content turn ถัดไปและหยุดเมื่อ topic เปลี่ยน, reset, owner ไม่ตรง, slot ไม่ตรง หรือ delivery ไม่ยืนยัน. Pending Source กับ Fact Source เป็นคนละ turn.

แยก referent missing/ambiguous จาก referent resolved แต่ไม่มี fact. กรณีหลังตอบว่าไม่พบข้อมูลที่เคยจำ. ถ้าข้อความปัจจุบันระบุ claim ที่ขัดกับความจำ ให้ระบุความต่างจากที่บอกไว้เมื่อเกี่ยวกับคำถาม และไม่แก้ Store หากไม่มี explicit correction. Evicted/unresolved evidence ไม่ใช้เป็น antecedent. ไม่อนุมานตัวตนจากกลุ่มชนิดเดียวกัน.

## 5. Retrieval and Update Contract

| ข้อมูล | Schema กลางที่เสนอ |
| --- | --- |
| Record | Session scope + principal + record ID + subject/referent ID + predicate + typed operands + polarity/negation + modality/scope + optional time/aspect + resolution status |
| Identity | Scalar slot ใช้ entity/predicate. Set membership เพิ่ม member ID เพื่อให้ชอบชาและกาแฟอยู่ร่วมกันได้. Event/plan ใช้ occurrence ID ที่ resolve จากหลักฐาน. Same concept, predicate หรือวันเดียวกันอย่างเดียวไม่ merge. Actor เป็น semantic role แยกจากผู้อนุญาต use |
| Source and revision | เก็บ Source TurnKey, exact writer/issuer lineage, snapshot identifier, evidence references กับ minimal value spans, revision และ supersedes/tombstone. บันทึก status เช่น active, contested, superseded, retracted และ invalid-legacy |
| Time | Preserve original relative cue กับ source anchor. ไม่คำนวณ «พรุ่งนี้» ตาม query time. ถ้าถาม absolute date โดยไม่มี anchor ให้ถาม/คง unknown. INTENDED, occurred/COMPLETED และ hypothetical simulation มีคนละความหมาย |
| Generic operations | Validate → prepare → commit หรือ lookup/clarify. Schema policy ประกาศ cardinality, compatible operands และ dependencies. ไม่มี Python handler ต่อ domain. User open question เป็น typed OPEN item เมื่อมี operator ขอเก็บและ subject ที่ระบุ, คนละสถานะกับ Assistant pending และ asserted user fact |

แก้เฉพาะ active revision ที่ตรง owner, entity/member/occurrence และ prior revision ที่ resolve แล้ว. ค่าใหม่ที่ชนเดิมโดยไม่ขอแก้ให้ CONFLICT. Explicit negative แก้เฉพาะ proposition/member ที่ชี้ โดยผลอาจเป็น negative assertion หรือ retraction ตาม speech act ที่ผู้ใช้ระบุ. Retrieval ปกติใช้ active facts. previous values เข้าผลได้เฉพาะ explicit historical query ตามขอบที่อนุมัติ. Duplicate turn/proposal ไม่เขียนซ้ำ. Stale revision คง State. กรณี simulation อ่านและคำนวณจาก revision ที่เลือกได้แต่ไม่มี mutation.

ตัวอย่าง schema เดียวรองรับ NAME/ROLE, preference membership, project goal, task plan, event, count, decision และ open question โดยการเพิ่ม producer/descriptor ตาม contract แต่ละกลุ่ม. Name adapter เดิมยังเป็นผู้มีสิทธิ์เขียน name ในรอบนี้. เลือกเก็บ value/lineage เท่าที่จำเป็นโดยไม่เก็บ transcript. ค่าเสนอเริ่มจาก max active facts เดิม 128 และ ledger revision 256 ต่อ Session. เมื่อเต็มแจ้งว่าจำเพิ่มไม่ได้แทน silent eviction. กำหนด evidence cap และขอบล้างภายใน RAM ก่อน Implement. Reset ล้าง active, history, pending และ quarantine ของ generation นั้น.

## 6. Dialogue Integration Contract

Planner ใช้ current user meaning ก่อนเลือก act. Name route คง precedence. อ่าน memory เมื่อ query ขอ prior information ชัดเจน หรือมี anchored continuation ที่ขอ slot ของเรื่องเดิม. Explicit current assertion, role, modality และ turn evidence คงความหมายของตน. เมื่อมีทั้ง current และ remembered fact ที่เกี่ยวข้อง ให้เรียบเรียงด้วยถ้อยคำที่แยกแหล่ง เช่น «ก่อนหน้านี้คุณบอกว่า… ตอนนี้ให้แก้เป็น…ใช่ไหมครับ?» เฉพาะเมื่อคำถามต้องชี้ความขัดแย้ง. คำขอ correct ที่ครบไม่ต้องถามซ้ำ. Store ไม่สร้าง dialogue act หรือ string โดยตรง.

Plan.basis ต้องชี้ query/operand roles, binding source หรือเหตุที่ยังไม่ resolve, fact ID/revision/source turn, modality/time ที่ใช้ และ operation outcome. Realizer แสดงเฉพาะ Plan ที่ได้สิทธิ์. ถามทีละเรื่องที่เปลี่ยนสาระของคำตอบ เช่น ชิ้นไหน, แผนไหน, หรือช่วงเวลาไหน. ผู้ใช้ที่กลับมาโดยระบุชื่อโครงการเดิมอาจเปิด topic ใหม่จาก entity ที่ผูกแล้วโดยไม่คืน pending ที่หมดอายุ. Unsupported หรือ unknown ไม่ถูกทำเป็นคำแนะนำทั่วไปแทนการถามที่มีหลักฐาน.

Commit ต้องตรวจ exact Store object, same private instance authority ของ Track B, generation, proposal/ticket, dedup key และ receipt หลัง write/flush. Caller serialize state ตามสัญญาเดิม. การเพิ่ม authority ที่แยก instance ของ Session ที่ใช้ ID string ซ้ำเป็นข้อเสนอรออนุมัติ. Production Name API คงสัญญา trusted caller เดิม. Receipt เก่าหลัง reset ต้องคง Store ใหม่ที่ว่าง. NameFact/Dialogue อาจถูก accept ตามกติกาเดิมแม้ Generic Memory store คงเดิมจาก failed delivery.

## 7. Test-first Implementation Plan และ Regression Gates

1. **Owner gate** อนุมัติ explicit consent, disposition ของ legacy invalid entries, private session instance authority, retention/limits และ activation profile. ตรึง oracle จาก [Behavioral matrix และ baseline](../reports/TASK_022_INTEGRATED_CONTEXTUAL_CONVERSATION.md). Runtime change ต้องตามหลัง RED ที่ตรง root cause.
2. **Protection slice** Public RED สำหรับ invalid classifier → valid write, pre-existing invalid key ไม่ขวางค่าใหม่, sole stored color + demonstrative unbound, detached/ambiguous/no-write และ stale receipt. ใช้ quantity validator และ checked context เดิม. คง Name Memory และพฤติกรรม R22 ที่มีหลักฐานรองรับ.
3. **Generic claim/query slice** เพิ่มตัวแทน schema/registry และ reducer/resolve เดียว. ต่อ Public Session ผ่าน Planner/Realizer. Test role/preference, intended/completed และ quantity โดยใช้ grammar-produced objects และจริงทั้ง success/failed sinks.
4. **Transfer slice** เพิ่ม grammar ที่ยังขาดสำหรับ project/goal, decisions, open items และการกลับเข้าหัวข้อแบบ named. ตรวจ semantic equivalence และ contrasts บน lexical families ที่แยกจาก Dev. ห้ามใช้ exploratory cases นี้แก้ Frozen Expected Results. Owner จัด Held-out และ Human Evaluation แยก.
5. **Regression/integrity** Track D intro/conflict/correction/reset และ accept-time behavior. R21/R22 write/read/simulate/retrieval. Phase 2 temporal, Phase 3 partial, Assessment/Shared Ownership, HELP, Graph/Quantity, Thai Foundation และ Public Conversation. เทียบ exact method/subtest IDs ก่อน–หลังใน interpreter เดียว. รายงาน EXISTING_PASS, BASELINE_RED, RESOLVED_FAILURE, NEW_REGRESSION และ NOT_COMPARABLE แยก. Owner Full Suite ตาม Source Integrity gate. ไม่มี Git โดย Agent.
6. **Completion checks** Positive transcripts ระบุ memory operation, actual reply, result, source turn และ write delta. negative controls ตรวจ Store identity, no cross-session fact, no assertion formatter เมื่อ authorization ตก และไม่มี hard-coded sentence. วัด false write, false recall, clarification, correction lineage และ naturalness แยก denominator. Platform, CI, held-out และผลหลัง Implementation เป็น NOT_TESTED ในรอบสัญญา.

## 8. TASK-022 End-to-end implementation scope and test oracle

Owner อนุมัติให้พัฒนา Experimental Pilot ตาม Phase A–E. ตัวตรวจที่ตรึงก่อนแก้ Runtime คือ [Public Session oracle](../tests/test_task_022_session_memory.py). รักษา Frozen R22 และ Name Memory. คำสั่งจำเป็นตัวอนุญาตให้จัดเก็บคำกล่าวของผู้ใช้พร้อมที่มา. ค่าที่เก็บแสดงสิ่งที่ผู้ใช้บอกใน Session.

- Quantity · ต้นเหตุอยู่ที่ `memory_language.read` และ `_memory_response` ซึ่งตรวจ noun และ classifier แยกกัน. ใช้ class/license ของ `phrases.quantity_part` และหลักฐาน lexical ที่ครอบ operand จริง. ตรึง valid/invalid สำหรับสมุดและจักรยาน ขนมเป็น control ของหน่วยเปิด. Invalid claim ต้องคง active state และไม่จอง slot. Correction ที่อ้างค่าก่อนหน้าต้องตรงกับ active revision ของ referent ที่เพิ่งยืนยัน.
- Reference · ต้นเหตุอยู่ที่ `matching_facts` ยอมให้ entity ว่างและ Planner เดิมคืนค่าจากรายการเดียว. Demonstrative ต้องมี published retrieval ก่อนหน้า. คำถามละ noun ใช้หลักฐานหน่วยร่วมกับสิ่งที่เพิ่งพูดถึงใน discourse. การตอบชื่อหลังคำถามชี้แจงเป็น explicit binding. Topic shift ล้างสิทธิ์อ้างอิง ส่วน explicit entity read ใช้ active fact ข้ามหัวข้อได้.
- Generic · ใช้ exact admitted payload frame สำหรับ role, preference, completed event และ intended plan. Project goal, decision และ open question ใช้หัวข้อกับช่องค่าที่ผู้ใช้ระบุใน construction เฉพาะเท่าที่ตรวจได้. ใช้ reducer และ Planner เดียว. ตรึง negative controls ของ foreign actor, quotation, hypothetical, stale prior, failed sink และ session reset/new.
- การตรวจ Transfer แยก NUMERAL-CLASSIFIER ที่จำกัดชุดคำนาม, class-based vehicle และหน่วยเปิด. ตรวจ polarity, modality และ explicit reference แยกจากค่าที่ส่งออก. ไม่มี Resource A/B claim ในรอบนี้.

## 9. Implemented Session behavior

ส่วนนี้บันทึกขอบ Semantic Session Memory รอบ H-197. การขยาย Focus, project slots และ historical lookup ภายหลังอยู่ใน [Multi-topic Discourse and Reference Contract](task-022-multi-topic-contract.md).

`experimental_context.new_session()`, `step()`, `reset_session()` และ `close_session()` เป็น API ที่ใช้ได้โดยตรง. Caller ถือ immutable snapshot ที่คืนจาก `step()` และประมวลผลทีละ Turn. Instance authority ของ Store และ Conversation snapshot ที่ผูกอยู่ต้องตรงกัน แม้ Public Session ID ซ้ำ. Source เก็บ TurnKey, digest ของ Knowledge Snapshot, ชื่อ construction, RAW/NFC spans และ lexical/graph IDs เท่าที่ใช้ตรวจ. `Turn.memory_validation`, `context_origin`, `retrieved` และ `memory_plan.basis` แสดงหลักฐานคนละส่วน. Preview ของการเขียนมีผลเมื่อ accepted ticket ส่งครบและ flush ผ่าน.

| ประเด็น | ขอบที่ใช้งาน |
| --- | --- |
| Admission | รองรับจำนวนดิจิทัลและสีในกรอบครอบครองที่ระบุผู้พูด. จำนวนใช้ exact grounded noun, classifier และ license เดียวกับ Grammar. Role, preference, simple completed event และ simple intended plan ใช้ single admitted Frame ใน payload. Goal, decision และ open question ใช้ typed project slot พร้อมชื่อและค่าที่ผู้ใช้ระบุ. |
| Identity | ชื่อบุคคลใช้ NameFact เดิม. Quantity/สีใช้ grounded concept. Preference แยกสมาชิกตาม object. Project rows แยก exact project name และ slot. Event/Plan ใช้ occurrence ต่อ Source Turn. Scenario ที่มี exact query ตรงหลายรายการยังต้องถามชี้แจง. |
| Reference | Named query ค้นค่า active แม้เปลี่ยนหัวข้อ. คำชี้เฉพาะใช้ Focus ล่าสุดจาก published lookup หรือ named goal reentry. คำถามจำนวนละ noun ใช้ unit ร่วมกับ recent count mentions และ exact revision. Pending ของสีและจำนวนมีอายุหนึ่ง content turn ตาม shared publication lifecycle. การคำนวณสมมติสร้างหลักฐานถึงสิ่งที่ถามโดยเก็บค่าจำนวนเดิม. |
| Correction | แก้ตาม explicit noun/unit หรือ fresh quantity focus ที่ตรงทั้งจำนวนและ revision ก่อนหน้า. กรอบ project slot รองรับการระบุชื่อเดียวกันพร้อมคำสั่งแก้. Active lookup คืน revision ล่าสุด. ก่อนหน้าอยู่ใน `superseded` พร้อม Source Turn เดิม. `INVALID_CLAIM` อยู่ใน validation trace. Correction ที่ถูกปฏิเสธใช้ update status `NO_CHANGE` ตาม Frozen interface. |
| Lifetime and capacity | RAM เท่านั้น. ค่าเริ่มต้น 128 active records และ 128 superseded records. เมื่อ active เต็ม ปฏิเสธการเพิ่มรายการและยังแก้รายการเดิมได้. History เก็บช่วงล่าสุดและตัดรายการเก่าสุดเมื่อเกินเพดาน. เมื่อ audit เก่าหาย `prior_origin` ของ revision ที่ยังเก็บอยู่คงเป็นตัวชี้ประวัติ. ระบบไม่ใช้ history เป็นหลักฐานตอบ. Reset ล้าง state และเพิ่ม generation. Close ล้าง Store และปิดการรับ Turn. Caller รับผิดชอบอายุของ snapshot เก่าที่ตัวเองถือ. |
| Pending and historical limits | Invalid claim ขอให้ส่งลักษณนามใหม่ในคำสั่งเต็ม. Pending ใช้แก้ตัวอ้างของคำถาม. Open question เป็นรายการ `OPEN` ที่ผู้ใช้อนุญาตให้เก็บ. การนำเข้า snapshot รุ่นก่อน, การอ่าน history เป็นภาษาธรรมชาติ, การแปลงเวลาสัมพัทธ์เป็นวันที่ปฏิทิน และการอ้างอิงข้ามหลายหัวข้ออยู่นอกขอบที่ตรวจ. |

[Current Session diagram](../README.md#system-architecture) · [ผล Public Session และ Regression](../reports/TASK_022_END_TO_END_SESSION_MEMORY.md)
