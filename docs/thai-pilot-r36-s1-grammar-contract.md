# TASK-022-R36-S1-CR1 — Final Behavioral Contract Review

**สถานะ `PENDING_OWNER_APPROVAL`** สัญญา Experimental Thai Pilot สำหรับตรวจรับก่อน Test-first อ้างอิง Candidate R35 `58cf97b7ed020d5b1ce97cb4dc7497b4a6d671a1` ตารางเป็นผลที่เสนอหลัง S1 ส่วน R35 ใช้ oracle เดิมทั้งชุด

## ขอบเขตและหลักฐานปัจจุบัน

S1 เพิ่ม quality predication และ qualified role complement เฉพาะประโยคบอกเล่า clause เดียวระดับบนสุด `DIRECT/ASSERTED` ที่มี grounded lexical path สมบูรณ์ Scope ของคำอ้าง อนุประโยค สมมติฐาน คำถามรวมถึง `ไหม`, spelling, licensing และงบค้นหาคงตาม baseline รูป «สูง», «คน» และ «คนดี» ยังเป็น lexical gaps ใน construction ที่ตรวจ

| Root cause จากซอร์ส | กลไก S1 | Expected behavior |
| --- | --- | --- |
| `_nominal()` รับ quality แบบ `NOUN QUALITY` เท่านั้น ส่วน cursor อ่าน `PERSON` และ `NEG` ได้แต่ไม่มี quality head ใน `ENTITY_SLOTS` | ประกอบ subject กับ grounded quality แล้วผูก `NEG` ที่ operand ตามตำแหน่งใน clause | G02–G05 คงผู้ถูกประเมินและ polarity โดย G01 คง Frame เดิม |
| Copula รับ `ROLE_NOUN` แต่ทาง modifier เดิมใช้ `NOUN` และ `NOMINAL_PROPERTY` | แยก role head กับ quality ที่ขยาย complement และให้ negation อยู่กับ operand ที่พบ | G07/G08 แยกบทบาท คุณสมบัติ และ polarity คนละระดับ |
| `core_readings()` มี short-circuit และ `_semantic_key()` ถอด evidence ก่อนเทียบ | ส่งทุก reading ที่มีสิทธิ์ในขอบ S1 ถึง Arbitration เทียบ typed semantics โดยไม่นับตำแหน่ง provenance เป็นความหมาย | A01–A03 คงคู่แข่งที่ต่างสาระและยังงดสรุปเมื่อค้นไม่ครบ |
| `_entity_reply()` ใช้ `object` สร้าง label และทางปฏิเสธใช้ข้อความทั่วไป | อ่านผู้ถูกประเมินและ effective polarity จาก projection เดียวของ Frame | P01 คงบุคคล คุณสมบัติ และการปฏิเสธในถ้อยคำตอบ |
| `interactive._json()` ส่ง `asdict(Analysis)` ส่วน evaluator อ่าน JSONL gold records คนละ schema | กำหนด diagnostic projection และ typed read-back สำหรับ Frame พร้อม Candidate เจ้าของ โดยรักษา protocols 2/3 | S01–S03 คง shape เดิมของ legacy และรักษาหลักฐานของ S1 เมื่ออ่านกลับ |
| `step()` แยกการตรวจคำสั่ง Memory และ `deliver_reply()` ยืนยัน receipt หลังเขียนครบและ flush | ส่ง Plan ที่ยอมรับแล้วตาม lifecycle เดิม และให้ Memory validator เดิมเป็นแหล่งสิทธิ์ | P02 แยก sink bytes ออกจาก publication และคง store |

[Grammar](../experiments/thai_pilot/grammar.py#L450) · [Semantic key](../experiments/thai_pilot/__init__.py#L39) · [Planner](../experiments/thai_pilot/planner.py#L50) · [JSON exporter](../experiments/thai_pilot/interactive.py#L33) · [Evaluation protocols](../experiments/thai_pilot/evaluate.py#L34) · [Publication](../thai_ai/conversation.py#L393) · [Pilot session](../experiments/thai_pilot/experimental_context.py#L138) · [R35 oracle](thai-pilot-r30-graph-contract.md#behavioral-contract-ฉบับปรับตาม-owner)

## Frame schema และ source of truth

`Frame.assessment` เป็น extension แบบ immutable ค่าในตารางนี้เป็นข้อมูลที่เก็บจริง ส่วน projection ด้านล่างคำนวณจากข้อมูลชุดนี้เพียงชุดเดียว

| ข้อมูล | แหล่งอ้างอิงหลักและ invariant |
| --- | --- |
| Clause | `Frame.predicate`, `concept`, `scope`, `modality`, `polarity`, `negates` เป็นแหล่งอ้างอิงของ clause โดย assessment ใน S1 ต้องเป็น `ATTRIBUTE`, `DIRECT/ASSERTED` และอยู่กับ `Act=STATE` ของ clause ระดับบนสุด |
| Referent | `Frame.actor` เป็น role holder เมื่อ `concept=ROLE` และ `object` เป็น role label เมื่อ `concept=ROLE` หรือ noun target เมื่อ `concept=QUALITY` แบบคำนาม ข้อมูล `assessment.person` เป็นแหล่งเดียวของ standalone person target และเป็นหนึ่งใน `SPEAKER`, `ADDRESSEE`, `THIRD_PARTY` โดย `actor=object=None` กรณี assessment แบบอื่นใช้ `person=None` |
| Quality | `assessment.quality_sense_id` ระบุ grounded `QUALITY` edge ที่เลือก `quality_label` เป็น canonical label ที่ฉายจาก edge นั้นไว้ให้ Planner ใช้และต้องตรวจตรงกันตอนอ่านกลับ `assessment.attachment` เป็น `CLAUSE_PREDICATE` หรือ `ROLE_COMPLEMENT` |
| Negation | `assessment.modifier_polarity` เป็น `None` สำหรับ `CLAUSE_PREDICATE` และเป็น `POSITIVE` หรือ `NEGATIVE` สำหรับ `ROLE_COMPLEMENT` ใน S1 กรณีหลังมี clause `polarity=POSITIVE` และ `negates=None` เสมอ |
| Evidence | `Frame.evidence` เก็บ `Evidence(nfc_span, raw_span, mapping)` ตามลำดับ tokens ที่ Grammar ใช้ `assessment.evidence_refs` อ้าง zero-based index ในชุดนี้ด้วย keys `subject`, `quality`, `negation`, `copula`, `role_head` ใช้ `None` สำหรับบทบาทที่ไม่มี evidence ตาม construction |

ชื่อ field ที่เก็บและส่งออกคือ `assessment.modifier_polarity` ส่วน `assessment.polarity` อยู่นอก schema สำหรับ standalone `QUALITY` ให้ใช้ `Frame.polarity` เพียงแหล่งเดียว

**Derived projection สำหรับ Planner และ Arbitration**

- `assertion_source=SPEAKER` มาจากผู้ส่งข้อความของ turn ภายใต้ clause `DIRECT/STATE` ที่ผ่าน guard ใช้ clause เป็นหลักฐานของ attribution แยกจาก span ของสรรพนาม
- สำหรับ `CLAUSE_PREDICATE` ผู้ถูกประเมินมาจาก `assessment.person` หรือ `Frame.object` อย่างใดอย่างหนึ่ง และ quality polarity มาจาก `Frame.polarity/negates` สำหรับ `ROLE_COMPLEMENT` ผู้ถูกประเมินคือบทบาทใน `object` ของ role holder ใน `actor` ส่วน quality polarity มาจาก `modifier_polarity` ขอบของ `NEG` จึงอ่านได้จาก `attachment` และ evidence ref
- `assertion_source`, evaluated entity และ effective quality polarity เป็นค่าที่คำนวณได้ ไม่นำค่าเหล่านี้ไปบันทึกซ้ำใน assessment Frame ที่ไม่มี assessment คง schema และความหมายเดิม เช่น positive noun quality และ bare role clause การอ่าน legacy records ไม่เพิ่ม attribution หรือ qualifier ให้โดยอนุมาน

**Ownership และการตรวจความสอดคล้อง**

1. Grammar สร้าง Frame และ refs ใน reading เดียวกัน Candidate เจ้าของเก็บ lexical path และ Act ที่ครอบ clause Keys `subject` และ `quality` ต้องมี ref เสมอ `negation` มีค่าเฉพาะ quality ที่เป็นลบ ส่วน `copula` และ `role_head` มีค่าทั้งคู่เฉพาะ `ROLE_COMPLEMENT`
2. ทุก ref ที่มีค่าเป็นจำนวนเต็ม zero-based ในขอบ tuple โดย boolean ใช้เป็น index ไม่ได้ Ref ต้องอ้าง evidence ของ edge ที่ตรง sense, kind, canonical label และ span ใน path เดียวกันและอยู่ใน clause เดียวกัน ใช้ `TextView.span` ยืนยัน `mapping` และ RAW/NFC ช่วงครึ่งเปิดตาม code points เก็บ `COVERING` หรือ `UNAVAILABLE/raw_span=None` ตามหลักฐานจริงโดยคงความแตกต่างจาก `EXACT`
3. การตรวจ admission และการอ่านกลับปฏิเสธ tuple ของ fields ที่ขัดกับ projection หรืออ้างข้าม Candidate, Frame, clause หรือ operand การมี span เท่ากันอย่างเดียวไม่ให้สิทธิ์ย้าย evidence ผล public ใน S1 ต้องฉายจาก selected Candidate เจ้าของผ่านค่าที่ตรวจแล้ว ส่วน semantics ที่ใช้ตัดสินคู่แข่งเก็บ referent, sense, attachment และ polarity โดยแยกตำแหน่ง refs ออก

[Frame และ Candidate](../experiments/thai_pilot/model.py#L52) · [TextView และ Evidence](../experiments/thai_pilot/orthography.py#L35) · [Result projection](../experiments/thai_pilot/__init__.py#L88)

### ผู้กล่าวกับผู้ถูกประเมิน

| Input | ผู้กล่าวใน turn | ผู้ถูกประเมินและขอบ S1 |
| --- | --- | --- |
| ผมดี | `SPEAKER` | `PERSON/SPEAKER` จาก subject edge ทั้งสองบทบาทอ้างคนเดียวกันเพราะมีหลักฐานสองหน้าที่ |
| คุณดี | `SPEAKER` | `PERSON/ADDRESSEE` |
| เขาดี | `SPEAKER` | `PERSON/THIRD_PARTY` |
| ผมว่าเขาดี | `ผม/SPEAKER` เป็นผู้กล่าวชั้นนอกและเป็นผู้แสดงความเห็นตามรูปข้อความ | `เขา/THIRD_PARTY` เป็นผู้ถูกประเมินในส่วนหลัง `ว่า` ยังเป็น `CONTENT_LINK` และ baseline `UNSUPPORTED/COMPLETE` S1 คงผลนี้และไม่มี confirmed quality Frame |
| เขาพูดว่า“ผมดี” | ผู้ส่ง turn กับผู้ถูกอ้างว่าพูด `เขา` แยกบทบาทกัน | `ผม` อยู่ในขอบคำอ้าง S1 คง `UNSUPPORTED/COMPLETE` และไม่ผูก pronoun นี้กับผู้ส่ง turn |
| ผมไปตลาด. เขาดี | ผู้กล่าวมีหลักฐานแยกจาก actor ในแต่ละ clause | `เขา` อยู่ใน clause หลัง S1 คง baseline และห้ามใช้ actor ของ clause แรกเติมผลใน clause ถัดไป Positive quote/hypothetical controls คง Frame ตาม B03 |

### Negation scope และ Expected Frames

`P` = `POSITIVE`, `N` = `NEGATIVE`, `∅` = `None` แถว `Q`/`R` ใช้ `Act=STATE`, `DIRECT/ASSERTED`, `requested_role=None`, `requested_roles=()` สำหรับคุณสมบัติในตาราง sense ที่ต้องใช้คือ `ดี/s.127` รักษา `ADVICE/s.053` เป็น lexical alternative

| สัญกรณ์ | `predicate/concept` | `actor/object` | Clause `polarity/negates` | `assessment` |
| --- | --- | --- | --- | --- |
| `Q(noun,P)` | `ATTRIBUTE/QUALITY` | `∅/noun` | `P/∅` | `∅` ตาม baseline |
| `Q(noun,N)` | `ATTRIBUTE/QUALITY` | `∅/noun` | `N/PREDICATE` | `CLAUSE_PREDICATE`, `person=∅`, `modifier_polarity=∅` |
| `Q(person,P or N)` | `ATTRIBUTE/QUALITY` | `∅/∅` | `P/∅` หรือ `N/PREDICATE` | `CLAUSE_PREDICATE`, `person=person`, `modifier_polarity=∅` |
| `R(person,role,P or N)` | `ATTRIBUTE/ROLE` | `person/role` | `P/∅` หรือ `N/PREDICATE` | `∅` ตาม baseline |
| `R(person,role,P; QP or QN)` | `ATTRIBUTE/ROLE` | `person/role` | `P/∅` ทั้งคู่ | `ROLE_COMPLEMENT`, `person=∅`, `modifier_polarity=P` หรือ `N` |

| Contrast | Operand และหลักฐานที่ต้องตรวจ |
| --- | --- |
| ผมเป็นครูไม่ดี | `R(SPEAKER,ครู,P; QN)` หนึ่ง clause มี subject `ผม` [0,2), copula [2,6), role head [6,9), modifier `NEG` [9,12), quality [12,14) Index ของ refs ทั้งห้าคือ `0,1,2,3,4` ตามลำดับ role ที่ยืนยันตามคำกล่าวยังเป็นบวก |
| ผมไม่เป็นครู | `R(SPEAKER,ครู,N)` `NEG` [2,5) อยู่ก่อน copula [5,9) และกำกับ `ROLE` คง Frame และ Plan เดิม |
| หนังสือไม่ดี | `Q(หนังสือ,N)` subject [0,7), `NEG` [7,10), quality [10,12) ปฏิเสธคุณสมบัติของสิ่งที่ถูกประเมิน |
| ผมไม่ดี | `Q(SPEAKER,N)` subject [0,2), `NEG` [2,5), quality [5,7) ปฏิเสธคุณสมบัติของผู้ถูกประเมินโดยคง attribution |

พิกัด RAW/NFC ของสี่ input ตรงกัน Grounded `NEG` concept `NEGATIVE` ที่อยู่ใน slot ของ quality ต้องกำกับ quality edge ที่ตามมาใน constituent เดียว ก่อน copula ใช้กฎปฏิเสธบทบาทเดิม หลัง role head ใช้ complement scope เมื่อ quality edge ครบ ห้ามข้าม clause หรือย้าย `NEG` จาก operand เดิมเพื่อช่วยให้ parse ผ่าน รูปที่มี outer negation พร้อม modified role complement เช่น «ผมไม่เป็นครูดี» คง `UNSUPPORTED/COMPLETE` ใน S1

## Arbitration, Planner, Publication และ Memory

**Arbitration** ให้ทุก complete reading ที่ผ่าน licensing และ binding ในขอบ S1 เข้าพิจารณาภายในงบเดิม Semantic comparison รวม referent, predicate, role, quality sense, attachment, scope และ polarity แยกจาก evidence ของแต่ละเจ้าของ Reading ที่ต่างสาระใน focus เดียวให้ `AMBIGUOUS/COMPLETE`, เก็บคู่แข่ง และงด confirmed Frame ของ focus โดยผลคงเดิมเมื่อสลับลำดับผู้สมัคร กรณี required stage ค้นไม่ครบให้ `ABSTAIN/INCOMPLETE` และ selected indices ว่าง กรณี R35 partial/independent clause คง oracle เดิม

**Planner oracle** ใช้ projection ในสัญญาโดยตรง `Plan.basis` ต้องชี้แหล่งจริงของ subject, quality sense, attachment และ polarity รวม clause context ของ attribution

- `PQ` สำหรับ standalone quality ใหม่ ใช้ `ACKNOWLEDGE_ENTITY` เมื่อบวก และ `ACKNOWLEDGE_SCOPED` เมื่อลบ ข้อความคือ `เข้าใจครับ คุณกำลังประเมิน{target}ว่า«{quality}»` แสดง `ตัวเอง`, `ผม`, `คนที่พูดถึง` ตาม referent หรือใช้ canonical noun label สำหรับ `NOUN` เติม `ไม่` เฉพาะ polarity ลบ
- `PR` สำหรับ quality ภายในบทบาท ใช้ `ACKNOWLEDGE_ENTITY` และ `เข้าใจครับ คุณบอกว่า{holder}เป็น{role} และประเมินบทบาทนั้นว่า«{quality}»` แสดง holder `คุณ`, `ผม`, `คนที่พูดถึง` ตาม referent และใช้ polarity ของ modifier ในคุณสมบัติ
- `PA` สำหรับความกำกวมของ S1 ใช้ `CLARIFY_PHRASE` และ `ข้อความนี้อ่านได้หลายแบบครับ ช่วยขยายความส่วนที่กำลังประเมินได้ไหมครับ?` โดยไม่มีการยืนยัน focus ที่ขัดกัน คง Plan เดิมสำหรับ legacy ambiguity, unsupported และ abstention

**Publication และ Memory** ให้ opt-in sink ได้ข้อความเดียวกับ accepted Plan และให้ `Turn.analysis` เก็บ candidates, Frame และ evidence ของผลนั้น เขียนครบและ flush สำเร็จให้ `PUBLISHED` short write หรือ flush ล้มเหลวให้ `PUBLICATION_UNCONFIRMED` และไม่มี published context จาก ticket นั้น Sink อาจมีข้อความครบเมื่อ flush ล้มเหลว ผล S1 ทั้งหมดมี `memory_proposal=None`, `memory_validation=NO_CHANGE`, `memory_status=NO_CHANGE` และ store object เดิม การอ่านกลับหรือเผยแพร่ assessment ไม่มีสิทธิ์สร้างคำสั่ง Memory [Pilot step](../experiments/thai_pilot/experimental_context.py#L199) · [Memory commit](../experiments/thai_pilot/structured_memory.py#L206)

## Serialization compatibility contract

ตรวจเส้นทางจริงบน R35 แล้ว `interactive._json()` ใช้ `asdict` สำหรับ Analysis, Candidate และ Frame ลบ private mapping ของ view ออกจาก JSON และส่ง `view.raw/nfc/clusters` ส่วน `json.loads` ได้ dict และ list ของ evidence โดยยังไม่มี typed Frame decoder ที่เชื่อมกับ diagnostic projection ตัวอ่าน protocol 2/3 ตรวจ gold keys และสร้างผลประเมิน ไม่ใช่ตัวอ่าน Frame กลับ ตัวอย่าง legacy « หนังสือดี » ให้ noun evidence NFC [0,7), RAW [1,8) และ public Frame เท่ากับ Frame ของ selected Candidate หลังอ่านเป็น dict [JSON projection](../experiments/thai_pilot/interactive.py#L33) · [Evaluator projections](../experiments/thai_pilot/evaluate.py#L116)

| Gate | Acceptance criteria |
| --- | --- |
| Legacy | ส่งออก Frame ที่ไม่มี assessment ด้วย keys และค่าของ R35 โดยละ key `assessment` typed reader ในอนาคตอ่าน legacy record เป็น `assessment=None` และเก็บ fields, evidence, relations, candidates และ selected indices เดิม Protocols 2/3 คงชุด field ที่รับและ projection เดิม |
| S1 diagnostic wire | ใช้ `assessment` เพิ่มใน Frame ของเจ้าของและใน selected public projection ที่เกี่ยวข้อง encode เฉพาะ fields ที่เก็บจริงและ refs ตามตาราง Candidate ที่มี S1 assessment ต้องมี marker `S1_QUALITY_ASSESSMENT` ใน `Candidate.rules` หนึ่งครั้งและ assessment หนึ่งรายการใน clause เดียว Marker เป็นหลักฐาน schema ของ reading และไม่มีผลจัดอันดับ |
| Missing / null | ละ key `assessment` ได้เฉพาะ legacy ที่ไม่มี marker ของ S1 และอ่านเป็น `None` ใน Python ถ้า marker ระบุ S1 ต้องมี assessment object ที่ถูกต้องทั้งใน Frame เจ้าของและ public projection ที่เกี่ยวข้อง JSON `"assessment": null` ให้ `ValueError` ทั้งกรณีมีและไม่มี marker ค่า `null` ภายใน object ใช้ได้เฉพาะ optional fields ตามตาราง schema เช่น `modifier_polarity` ของ standalone quality |
| Typed round-trip | `encode → JSON parse → typed decode → encode` ให้ข้อมูล canonical เท่ากันทั้ง legacy และ S1 ตรวจในบริบทเดียวกับ `view.raw/nfc`, Candidate lexical path, Frame owner, Act, relations และ selected indices คืน spans เป็น tuples โดยคง `mapping`, ตำแหน่ง RAW/NFC, sense, attachment, NEG operand และ derived projection ตรวจทั้งระเบียนภายใน Candidate และ public projection ที่อ้างเจ้าของเดียวกัน |
| Reject invalid | หากมี `assessment` แต่ schema หรือ bindings ขัดกัน ให้ typed decoder ปฏิเสธด้วย `ValueError` โดยไม่ส่งผลไป Planner, Publication หรือ Memory ทดสอบ marker ที่ assessment หาย, field ที่คำนวณได้ถูกใส่ซ้ำ, polarity สลับ scope, ref หลุดขอบ/ข้าม clause, sense ไม่ตรง edge, RAW/NFC ถูกแก้, public Frame ไม่ตรง selected owner และ selected index เกินขอบ |
| Read-back boundary | เกณฑ์นี้ใช้กับ diagnostic payload และ typed validation สำหรับทดสอบ โดยยังไม่มี decoder หรือช่องทาง import เข้า Runtime ในรอบ CR1 ความครบถ้วนที่ตรวจได้อาศัย owner context และ marker ที่ยังอยู่ในระเบียน |

## Final Test Matrix

คง IDs เดิมทั้ง 26 แถว เพิ่ม B05 สำหรับ attribution และ S01–S03 สำหรับ serialization ทุกคู่เทียบใช้ resource และงบเดียวกัน ตารางใช้ `S/U/A` สำหรับ `SUPPORTED/UNSUPPORTED/AMBIGUOUS` ที่ `COMPLETE` และ `I` สำหรับ `ABSTAIN/INCOMPLETE` ในคอลัมน์ Arbitration `U` มี confirmed Frame ว่าง `—` หมายถึงชั้นนั้นอยู่นอก typed test ของแถวดังกล่าว

`Pub` ให้รัน opt-in เมื่อเป็นข้อความจริง ใช้ complete write/flush แล้วได้ `PUBLISHED` และ sink เท่ากับ Plan `M0` ตรวจ store เดิมและ `NO_CHANGE` ทุกช่อง Memory ตาม oracle `เดิม` ให้เทียบ frozen result ของชั้นนั้น รวมทั้งกรณีที่ oracle เดิมไม่ได้เรียกชั้นดังกล่าว `G` ในคอลัมน์ licensing หมายถึง grounded bindings ตาม kind ใน path ส่วน `NEG→Q` หมายถึงการผูก `NEG` กับ quality ที่มี evidence ตรวจสอบได้

| ID และ Input | Lexical Recognition | Semantic Licensing | Grammar Frame / relation | Arbitration | Planner | Publication | Memory |
| --- | --- | --- | --- | --- | --- | --- | --- |
| G01 `หนังสือดี` | `NOUN QUALITY/ADVICE` | G ที่ทาง `QUALITY` | `Q(หนังสือ,P)` | S | `ACKNOWLEDGE_ENTITY`, «เข้าใจครับ คุณประเมินหนังสือในทางบวก» | Pub | M0 |
| G02 `หนังสือไม่ดี` | `NOUN NEG QUALITY/ADVICE` | G, `NEG→Q` | `Q(หนังสือ,N)` | S | PQ, `หนังสือ/ไม่ดี` | Pub | M0 |
| G03 `ผมดี` / `ผมไม่ดี` | `PERSON [NEG] QUALITY/ADVICE` | G, subject `SPEAKER` | `Q(SPEAKER,P/N)` | S ทั้งคู่ | PQ, `ตัวเอง/ดี` หรือ `ไม่ดี` | Pub | M0 |
| G04 `คุณดี` / `คุณไม่ดี` | `PERSON [NEG] QUALITY/ADVICE` | G, subject `ADDRESSEE` | `Q(ADDRESSEE,P/N)` | S ทั้งคู่ | PQ, `ผม/ดี` หรือ `ไม่ดี` | Pub | M0 |
| G05 `เขาดี` / `เขาไม่ดี` | `PERSON [NEG] QUALITY/ADVICE` | G, subject `THIRD_PARTY` | `Q(THIRD_PARTY,P/N)` | S ทั้งคู่ | PQ, `คนที่พูดถึง/ดี` หรือ `ไม่ดี` | Pub | M0 |
| G06 `ผมเป็นครู` / `ผมเป็นนักเรียน` | `PERSON COPULA/SKILL ROLE_NOUN` | G ที่ `COPULA` และ role | `R(SPEAKER,ครู/นักเรียน,P)` | S ทั้งคู่ | `ACKNOWLEDGE_ENTITY` เดิม | Pub | M0 |
| G07 `ผมเป็นครูดี` | G06 + `QUALITY/ADVICE` | quality ผูก role complement | `R(SPEAKER,ครู,P; QP)` | S | PR, `คุณ/ครู/ดี` | Pub | M0 |
| G08 `ผมเป็นครูไม่ดี` / `ผมไม่เป็นครู` | `NEG` หลัง role / ก่อน copula | `NEG→Q` / `NEG→ROLE` | `R(SPEAKER,ครู,P; QN)` / `R(SPEAKER,ครู,N)` | S ทั้งคู่ | PR `คุณ/ครู/ไม่ดี` / `ACKNOWLEDGE_SCOPED` เดิม | Pub | M0 |
| G09 `ฉันดี` / `ผมเป็นนักศึกษาดี` / `ขนมดี` | สลับ PERSON, ROLE_NOUN, NOUN ทีละกรณี | G ใน slot เดิม | `Q(SPEAKER,P)` / `R(SPEAKER,นักศึกษา,P; QP)` / `Q(ขนม,P)` | S ทั้งสาม | PQ เดียวกับ G03-positive / PR `คุณ/นักศึกษา/ดี` / เดิม | Pub | M0 |
| L01 ตรวจ `ดี`, `เป็น`, `คับ` ใน snapshot | `ADVICE/QUALITY`, `COPULA/SKILL`, `PARTICLE/QUALITY` | คง `คับ/QUALITY` แบบ `LEXICAL_ONLY` | — | — | — | — | — |
| L02 `หนังสือคับ`, `ผมสูง`, `ผมเป็นคนดี`, `ผมเป็นซอกแซก` | `คับ` observation/particle ส่วนที่เหลือมี unresolved segment ตามเดิม | ไม่มี grounded quality/complement ที่ต้องใช้ คง associations เดิม | ไม่มี Frame | U ทุก input | `UNSUPPORTED` เดิม | Pub | M0 |
| L03 `หนังสือดั` | Unknown [7,9) | ไม่มี accepted repair | ไม่มี Frame | U | `UNSUPPORTED` เดิม | Pub | M0 |
| T01 `หนังสือ  ดี`, `ผม ไม่ดี`, `ผมเป็น ครูดี` | เห็น `SPACE` แยกและ span เลื่อน | licensed path หลังตัด spaces เท่า G01/G03-negative/G07 | Frame เท่าเคสคู่ นอกจาก evidence coordinates | S ทั้งสาม | เท่ากรณีคู่ | Pub | M0 |
| T02 `หนังสือดีจ้า`, `ผมดีครับ`, `ผมดีคับ`, `คุณไม่ดีนะ`, `หนังสือไม่ดีจ้า` | คง grounded `PARTICLE` และ register | quality sense เดิม `คับ` ใช้ทาง particle | `Q(หนังสือ,P)`, `Q(SPEAKER,P)`, `Q(SPEAKER,P)`, `Q(ADDRESSEE,N)`, `Q(หนังสือ,N)` ตามลำดับ | S ทั้งห้า | เดิม/PQ/PQ/PQ/PQ ตาม Frame | Pub | M0 |
| T03 `ดี`, `ไม่ดี`, `ไม่ดีครับ`, `ผม`, `ผมเป็น` | รู้จัก tokens รวม particle | ขาด subject, predicate หรือ complement ตามแต่ละรูป | ไม่มี `ATTRIBUTE` | U ทุก input | `UNSUPPORTED` เดิม | Pub | M0 |
| T04 `ดีจ้า` | `QUALITY/ADVICE PARTICLE` | quality มี sense แต่ไม่มี subject binding | ไม่มี assessment Frame คง fragment act | S | `CLARIFY_ASSESSMENT` เดิม | Pub | M0 |
| B01 `หนังสือดีไหม`, `คุณเขียนจดหมายเป็นไหม`, `คุณเป็นใคร` | คง `POLAR` หรือ `WH_ACTOR` | legacy paths และ `VALUE` slot | `ATTRIBUTE/QUALITY`, `SKILL/WRITE`, `IDENTITY` แบบ `QUESTIONED` ตามเดิม | S ทั้งสาม | เดิม | Pub | M0 |
| B02 `ผมดีไหม`, `หนังสือไม่ดีไหม`, `ผมเป็นครูดีไหม`, `ผมดี?` | คง `POLAR`/punctuation | ขอบรูปคำถามยังเดิม | ไม่มี Frame บอกเล่าจากการทิ้ง marker | U ทุก input | เดิม | Pub | M0 |
| B03 `เขาพูดว่า“หนังสือดี”`, `ถ้าหนังสือดี ผมจะดีใจมาก` | คง quote และ condition edges | legacy roles ตาม scope | `REPORT` + `ATTRIBUTE/QUALITY/QUOTED` หรือ `ATTRIBUTE/QUALITY` + `FEEL/JOY` แบบ `HYPOTHETICAL` คง relation เดิม | S ทั้งคู่ | `ACKNOWLEDGE_SCOPED` เดิม | Pub | M0 |
| B04 `เขาพูดว่า“ผมไม่ดี”`, `ถ้าหนังสือไม่ดี ผมจะดีใจมาก` | คง `NEG` และ boundary | การมี grounded edges ยังไม่ให้สิทธิ์ S1 ใน scope นี้ | ไม่มี direct quality Frame | U ทั้งคู่ | เดิม | Pub | M0 |
| B05 `ผมว่าเขาดี`, `ผมว่า`, `เขาพูดว่า“ผมดี”`, `ผมไปตลาด. เขาดี` | คง `CONTENT_LINK`, quote และจุดตาม input | ไม่เติมคนหรือย้าย actor ข้าม clause | ไม่มี S1 Frame, คง baseline | U ทั้งสี่ | เดิม | Pub | M0 |
| A01 Typed post-admission permutations | fixture มี distinct owned paths | ทั้งสอง readings ผ่านก่อนป้อน | คู่ `Q(SPEAKER,P/N)` และคู่ `R(SPEAKER,ครู,P; QN)` / `R(SPEAKER,ครู,N)` | A, ทั้งคู่ยังอยู่ สลับแล้วเทียบชุด semantic keys เท่าเดิม | PA ทั้งสองลำดับ | — | — |
| A02 A01 + required stage limit | ตาม fixture A01 | วัตถุที่พบคงเดิมและค้นยังไม่ครบ | คง local readings ใน fixture | I, selected ว่างและไม่มี confirmed Frame | `ABSTAIN` เดิม | — | — |
| A03 `อ่านข่าวได้ไหม` และ F9 | คง `ABILITY` path และ lexical/graph paths ของ F9 | คงทั้งสอง roles หรือ proofs ตาม oracle | `SKILL/READ` กับ `PERMISSION/READ` และ F9 เดิม | A ทั้งคู่ รักษา Candidate owners | `CLARIFY_PERMISSION` และ Plan F9 เดิม | Pub | M0 |
| P01 Typed Frames จาก G02–G05, G07/G08 | —, ใช้ Frame ที่ยืนยันแล้ว | —, คง typed evidence | Frame เดิม เปลี่ยน TextView โดยคงพิกัดเพื่อทดสอบ Planner | — | PQ/PR ตรงข้อความกำหนด และ bare role-negative ตามเดิม | — | — |
| P02 G03-negative, G08-modifier-negative และ fixture A01 ที่ขอบ Plan | ตาม G03/G08 หรือ typed fixture | ตามต้นทาง | Frame/evidence ตรงต้นทาง | S สำหรับ G03/G08, A สำหรับ A01 | PQ/PR/PA ตามลำดับ | ครบ/flush ผ่าน `PUBLISHED`; short/flush fail `PUBLICATION_UNCONFIRMED` | M0 ทุกแขน |
| R35 Frozen F3/F9/F10, A2/A3a/A3b, A–E, R11 และ Session/Publication/Memory | เดิม | เดิม | เดิม | เดิม รวม A3a `I` | เดิม | เดิม | เดิม |
| S01 Legacy projection และคืนค่า Frame ของ G01/G06/B03 | lexical paths เท่าเดิมหลัง decode | bindings เดิม | Frame/evidence/relations เท่า baseline และไม่มี assessment key ตอน encode | selected owners เท่าเดิม | typed replay ตรงเดิม | — | — |
| S02 Round-trip G02, G03-negative, G08 ทั้งสองรูป และ T01 | decode RAW/NFC/path ได้เดิม | sense และ owner เดิม | คง evidence refs, Act, attachment และ NEG operand | selected Candidate และ public projection ตรงเดิม | PQ/PR และ role-negative เดิม | — | — |
| S03 Invalid diagnostic records จาก S02 | ปฏิเสธ RAW/NFC หรือ edge refs ที่ผิด | ปฏิเสธ sense/owner ที่ไม่ตรง | ปฏิเสธ missing assessment, fields ซ้ำที่ขัดกัน หรือ scope/operand ผิด | ปฏิเสธ selected index หรือ public projection ที่ขัดกับ owner | ไม่เรียก | ไม่เรียก | ไม่เรียก |

### สถานะของหลักฐานจาก Consistency Audit

- ตารางมี 30 IDs จาก 26 เดิมและ B05/S01–S03 ผล replay ของ R35 มี 27 อินพุต ครอบคลุม 26 อินพุตใน 16 แถว และ negative control ของขอบ G08 อีกหนึ่งอินพุตคือ «ผมไม่เป็นครูดี» ใช้ผลนี้ยืนยัน baseline ของอินพุตที่รันเท่านั้น
- `PASS` และ `FAIL` เทียบกับ oracle ของรอบที่รัน `NOT_APPLICABLE` ใช้เมื่อชั้นนั้นอยู่นอกขอบของกรณี เช่น Publication ของ fixture ที่หยุดที่ decoder ส่วนชั้นที่ต้องตรวจแต่ยังไม่มีการรันใช้ `NOT_TESTED` ดังนั้น expected outcome `UNSUPPORTED` ของ negative control ที่ตรง baseline จัดเป็น `PASS`
- S01–S03 ยังเป็น `NOT_TESTED` สำหรับ typed decoder ทั้งสามแถว S01 มีหลักฐานเพียง legacy JSON-to-dict ส่วน S02 และ S03 ยังต้องตรวจ reconstruction และ rejection ตามลำดับ S1 Acceptance ที่ต้องใช้กลไกใหม่ทั้งหมดรอ Test-first หลัง Owner อนุมัติ

## Regression risks และ NOT TESTED

- ตรึงแยก `ADVICE`, `SKILL`, assessment และ role polarity รวมทั้ง case ที่ไม่มี grounded sense หรือไม่มีสิทธิ์ใช้ใน scope นั้น การปรับลำดับ Grammar ต้องคง R35 F3/F9/F10 และ A2/A3a/A3b พร้อม proof ของแต่ละทาง และคง Expected Results ของ A–E ทุกแถว
- ตรวจทั้ง typed equality และความเข้ากันได้ของ wire schema การ serialize public projection กับ Candidate แยกกันมีความเสี่ยงที่ evidence หรือ owner indices ไม่ตรงกัน การอ่าน legacy ต้องไม่สร้าง assessment เพิ่ม ส่วน evaluator 2/3 คงชุด fields เดิม การได้ receipt ยังไม่มีผลเปลี่ยนสิทธิ์ Memory
- **NOT TESTED** การรัน Test-first RED, Grammar/Arbitration ใหม่, typed decoder และ round-trip ใหม่, Planner/Publication ของ S1 และ Full Suite หลัง S1 ปัจจุบันมี baseline probe ของ JSON dict เท่านั้น `QUALITY` ที่ grounded ใน snapshot มีเพียง `ดี` จึงยังไม่มีหลักฐาน transfer ข้ามหลาย grounded quality senses รวมถึงไม่มีการประเมิน Sealed Held-out หรือ Private Feedback

Owner ตรวจรับ source of truth, ขอบ attribution/NEG, compatibility และ expected outcomes ก่อนอนุมัติ Test-first แยกต่างหาก
