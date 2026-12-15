# TASK-022 · Session Memory Foundation Discovery

**DISCOVERY · TASK-022 OPEN · ข้อเสนอรออนุมัติก่อน Implementation**

CPython 3.14.8 · macOS arm64 · ข้อความสมมติ · ผลจริงจาก Public API ใน RAM. ทวน [README](../README.md#session-and-memory), [DESIGN](../DESIGN.md#57-thai-pilot-report-integration--การส่งหลักฐานถึงคำตอบ), [AGENTS](../AGENTS.md), [Name Memory](../docs/v0.1-name-memory-contract.md), [Context Adapter](../docs/v0.1-context-adapter-r2-contract.md), [Structured Memory R21](../docs/thai-structured-memory-r21.md) และ [R22 integration](../docs/thai-pilot-r22-contract.md#authorized-experimental-route).

## 1. Existing Memory Capability Matrix

| ข้อมูล | Public Runtime ที่ตรวจได้ | Retrieval |
| --- | --- | --- |
| บุคคลและบทบาท | Track D เก็บและแก้ชื่อเรียกตนเองได้ ชื่อเพื่อนตอบรับแบบ KEEP. Pilot อ่าน «ผมเป็นครู» เป็น ROLE | ชื่อผู้ใช้คืนจาก NameFact. อาชีพและชื่อเพื่อนไม่ถูกเก็บ |
| ความชอบและข้อกำหนด | อ่าน «ผมชอบกาแฟ» และ «ผมไม่ชอบกาแฟ» ได้. ข้อกำหนด «ผมต้องการให้ตอบสั้น» ยัง UNSUPPORTED | «ผมชอบอะไร» ได้ ENTITY_LIMIT; ไม่มี preference หรือ response constraint ใน store |
| โครงการและเป้าหมาย | ชื่อโครงการและเป้าหมายลดขยะที่ลองยัง UNSUPPORTED | ถามชื่อและเป้าหมายซ้ำไม่ได้ข้อมูล |
| งานและแผน | ตีความ «พรุ่งนี้ผมจะอ่านหนังสือ» เป็น INTENDED/FUTURE. ข้อความเปลี่ยนแผนที่ลองยัง UNSUPPORTED | ถามกิจกรรมพรุ่งนี้ได้ ACTIVITY_LIMIT |
| เหตุการณ์และเวลา | อ่าน «เมื่อวานผมอ่านหนังสือแล้ว» เป็น PAST/COMPLETED | ตอบรับจาก turn ปัจจุบัน ถามกิจกรรมเมื่อวานภายหลังได้ ACTIVITY_LIMIT |
| ข้อมูลที่เคยกล่าวถึง | Pilot จำปริมาณและสีผ่านคำสั่ง R22. Track C ใช้สีในบริบท turn ก่อนหน้า | Quantity/Attribute อ่านสลับเรื่องได้; context สีมีอายุสั้น |
| การตัดสินใจ | «ผมตัดสินใจใช้รถไฟ» ยัง UNSUPPORTED | ไม่มี decision record |
| คำถามค้าง | Assistant pending question ที่ส่งสำเร็จใช้ชี้แจง referent ได้ | ตอบ pending ด้วยคำนามที่ grounded ใน turn ถัดไปได้; ยังไม่พบการเก็บรายการคำถามค้างของผู้ใช้ |
| การเปลี่ยนข้อมูล | ชื่อและจำนวนรองรับ explicit correction ตามกรอบและชนิดเดิม; SET ทับค่าที่ต่างได้ CONFLICT | อ่านค่าล่าสุด; จำนวนมี prior origin. การแก้แผน/ความชอบ/สีใน public ingress ยังไม่มีหลักฐานรองรับ |

### Working Context, Conversation History และ Memory

- **Working Context** อยู่ใน ConversationState.dialogue. Production accept เรียก reduce_user เพื่อเก็บ bounded referents, topic, events/affects และ context facts ตาม scope ที่รองรับ. project_context เปิด pending ที่สดสำหรับ turn ถัดไปจากคำถามที่เผยแพร่สำเร็จ. Pilot ใช้ pending ที่ตรวจแล้วสำหรับ capability, cause และ memory referent บางแบบ. บัญชี recent variants เก็บ IDs ของรูปคำตอบที่เพิ่งใช้.
- **Conversation History** ของ Terminal ใช้กับ UI และ Feedback. Track D harness เก็บแถวผลใน RAM เพื่อประเมิน. Session APIs ที่ตรวจไม่ใช้ transcript archive เพื่อ recall.
- **Name Memory** คือ NameFact พร้อม canonical value และ source turn/span/rule. thai_ai.session.transition คืน immutable proposed state; caller ใช้ next_state ต่อ. Track D เรียก API นี้ตรงและไม่มี delivery step. ใน Conversation เส้นทาง NAME มี precedence และติดตั้ง NameFact ตอน accept.
- **Structured Session Memory** คือ Pilot Session.memory แยกจาก DialogueSnapshot. Fact มี key/value, TurnKey, revision และ prior_origin. R22 ภาษาไทยรับจำนวนและสีที่กำหนด. Commit หลังการส่งข้อความครบและ flush ผ่าน.

[Track D](../scripts/experiments/owner_human_evaluation_r2.py#L182) · [Conversation accept/delivery](../thai_ai/conversation.py#L340) · [Context reduction](../thai_ai/_conversation_context.py#L130) · [Pilot Session](../experiments/thai_pilot/experimental_context.py#L137)

## 2. Actual Public Session Behavior และ Multi-turn Retrieval

คำตอบในส่วนนี้เป็นผลจริง. ก่อน/หลังหมายถึงก่อนและหลัง user turn เปลี่ยน state. ยังไม่มี Runtime หลัง Implementation.

### General claims และการกลับไปถามเรื่องเดิม

| User turn ต่อเนื่อง | คำตอบจริง | State/evidence |
| --- | --- | --- |
| โครงการของผมชื่อดาวเหนือ → โครงการของผมชื่ออะไร | ทั้งคู่ «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | UNSUPPORTED, store เดิม |
| ผมมีเป้าหมายลดขยะ → เป้าหมายของผมคืออะไร | ทั้งคู่ «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | UNSUPPORTED, store เดิม |
| ผมชอบกาแฟ → ผมชอบอะไร | «เข้าใจครับ เรื่องที่ชอบคือกาแฟ» → «ผมยังยืนยันข้อมูลเกี่ยวกับเรื่องที่ถามถึงจากข้อความนี้ไม่ได้ครับ» | PREFER ใน turn แรก; ไม่มี prior fact ใน turn ถาม |
| พรุ่งนี้ผมจะอ่านหนังสือ → พรุ่งนี้ผมจะทำอะไร | «เข้าใจครับ ที่เล่าคือพรุ่งนี้คุณจะอ่านหนังสือ» → «ผมยังไม่มีข้อมูลยืนยันกิจกรรมของคุณพรุ่งนี้ครับ» | FUTURE/INTENDED ไม่มี write |
| เมื่อวานผมอ่านหนังสือแล้ว → เมื่อวานผมทำอะไร | «เข้าใจครับ ที่เล่าคือเมื่อวานคุณอ่านหนังสือแล้ว» → «ผมยังไม่มีข้อมูลยืนยันกิจกรรมของคุณเมื่อวานครับ» | PAST/COMPLETED ไม่มี write |
| ผมเป็นครู → ผมทำอาชีพอะไร | «เข้าใจครับ บทบาทที่บอกคือครู» → «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | ROLE รับรู้เฉพาะ turn แรก |
| ผมตัดสินใจใช้รถไฟ → ผมตัดสินใจว่าอะไร | ทั้งคู่ «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | ไม่มี decision record |
| ผมต้องการให้ตอบสั้น → ผมเคยขอให้ตอบแบบไหน | ทั้งคู่ «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | ไม่มี constraint record |
| กลับมาถาม «โครงการของผมชื่ออะไร» และ «ผมชอบอะไร» หลังสลับหลายเรื่อง | ได้ UNSUPPORTED และ ENTITY_LIMIT เดิม | Store ยังว่าง |
| ผมจะเปลี่ยนแผนเป็นเขียนหนังสือ → แผนใหม่ของผมคืออะไร | ทั้งคู่ «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | ไม่มี plan record ที่จะแก้ |
| ผมยังสงสัยว่าต้องทำอะไรต่อ → ผมถามอะไรค้างไว้ | ทั้งคู่ «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | ไม่มี user open-question record |

### Structured Memory และ Name Memory ที่ตรวจว่าใช้ fact จริง

| Turn ใน Pilot Session เดียว | คำตอบจริงและผล |
| --- | --- |
| t1 «จำไว้ว่า ผมมีหนังสือ 2 เล่ม» / t2 «จำไว้ว่า หนังสือของผมสีแดง» | «รับทราบครับ ผมจะจำข้อมูลนี้ไว้ในแชตนี้» ทั้งคู่; WRITE/PUBLISHED, revisions 1 และ 2 |
| t3 «ผมมีหนังสือกี่เล่ม» / t4 «หนังสือของผมสีอะไร» | «ข้อมูลที่จำไว้คือ 2 เล่ม» / «ข้อมูลที่จำไว้คือ สีแดง»; FOUND และ store object เดิม |
| t5 «จำไว้ว่า ผมมีหนังสือ 5 เล่ม» | «มีข้อมูลเดิมอยู่แล้วครับ ระบุให้แก้จำนวนโดยตรงได้»; CONFLICT |
| t6 «แก้จำนวนหนังสือของผมเป็น 4 เล่ม» / t7 ถามจำนวนอีกครั้ง | ตอบรับ WRITE แล้วคืน «ข้อมูลที่จำไว้คือ 4 เล่ม»; fact origin t6, prior_origin t1, revision 3 |
| t8 «ถ้าหักหนังสือของผม 1 เล่มจะเหลือเท่าไหร่» / t9 ถามจำนวนเดิม | «ถ้าหักจากจำนวนที่จำไว้ จะเหลือ 3 เล่ม» / «ข้อมูลที่จำไว้คือ 4 เล่ม»; SIMULATED แล้ว FOUND โดย store เดิม |
| t10 จำขนม 3 ชิ้น / t11 ถามขนม / t12 กลับมาถามสีหนังสือ | WRITE / «ข้อมูลที่จำไว้คือ 3 ชิ้น» / «ข้อมูลที่จำไว้คือ สีแดง» |
| t13 «หนังสือเล่มนี้สีอะไร» | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» ยังไม่รองรับรูปอ้างนี้ |
| Session ว่าง «ผมมีหนังสือกี่เล่ม» | «ยังไม่มีข้อมูลที่จำไว้สำหรับสิ่งนี้ครับ»; MEMORY_READ/UNKNOWN |

เมื่อมีหนังสือ 2 เล่มกับสมุด 3 เล่ม คำถาม «มีกี่เล่ม» ให้ AMBIGUOUS และถาม «ผมจำไว้มากกว่าหนึ่งอย่าง หมายถึงสิ่งไหนครับ?» ตอบ «สมุด» turn ถัดไปได้ «ข้อมูลที่จำไว้คือ 3 เล่ม». context_origin เป็น t3 ของคำถามชี้แจง ส่วน source fact ของสมุดคือต้นทาง t2. แทรก «วันนี้เหนื่อยมาก» ก่อนตอบ «สมุด» แล้ว pending เดิมไม่มีผล.

Pilot อีก Session ตอบ «วันนี้เหนื่อยมาก» ด้วยคำถามให้เล่าสาเหตุ จากนั้น «สอบมาครับ» ได้ «อ๋อ สอบมานี่เองครับ» พร้อม CONTEXT_RESOLUTION จาก t1 โดย store ว่างทั้งคู่. Track C «มีโปสการ์ดรูปป่าสีแดง» → «อันนั้นสีอะไร» ได้ «ตามที่คุณบอก เป็นสีแดงครับ» จาก context fact t1; หลัง «เปลี่ยนเรื่อง» คำถามเดิมได้ «หมายถึงชิ้นไหนครับ?».

**ข้อผิดพลาดการอ้างถึงที่ตรวจอิสระและรันซ้ำ** ใน Pilot จำสีหนังสือเป็นสีแดง แล้วรับ «มีโปสการ์ดรูปป่าสีเขียว» และ «เปลี่ยนเรื่อง» ซึ่ง Pilot ตอบ UNSUPPORTED ทั้งคู่. เมื่อถาม «อันนั้นสีอะไร» กลับได้ «ข้อมูลที่จำไว้คือ สีแดง» แบบ MEMORY_READ/FOUND และ context_origin ว่าง. Matcher ตั้ง entity=None แล้วรับ sole stored color. Probe นี้ยืนยันการคืนค่าจาก Store จริงและยังไม่มีหลักฐานว่าผู้ใช้ชี้ถึงหนังสือ. ใน Track C กรณี demonstrative ที่ไม่มี antecedent จะถาม «หมายถึงชิ้นไหนครับ?».

Track D ผ่าน Evaluation harness จริงได้ SET «ยินดีที่ได้รู้จักครับ คุณเมฆ» → CONFLICT เมื่อบอก «ผมชื่อฟ้า» → CORRECTED จาก «เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อฟ้า» → RECALL «คุณบอกให้ผมเรียกคุณว่า ฟ้า ครับ». «ใช่» ได้ «ขอรายละเอียดอีกนิดครับ คุณหมายถึงเรื่องไหน» และ KEEP. «เพื่อนผมชื่อฝน» ตอบรับชื่อเพื่อนแบบ THIRD_PARTY_ACKNOWLEDGED และ KEEP. รูปสั้น «จริง ๆ ผมชื่อฟ้า» ใน direct probe ได้ DELEGATED โดยชื่อเดิมยังอยู่.

## 3. Memory Admission Trace และ Root Cause

1. Pilot วิเคราะห์ input ก่อน แล้ว memory_language.read ใช้ bounded full-match บน TextView. เมื่อ Analyzer ไม่ ABSTAIN เส้นทางนี้อาจใช้ได้แม้ Analyzer ให้ UNSUPPORTED. t1 ที่จำหนังสือมี Reading SET/QUANTITY กับ RAW/NFC span [0,27). prepare ให้ WRITE preview. หลัง PUBLISHED จึง commit บน exact base store โดยใช้ TurnKey เดิม. Fact เก็บ origin/revision; whole-input Evidence อยู่ใน Reading ที่คืนกับ Turn และ Fact ยังไม่มี operand witness หรือ Snapshot lineage.
2. «ผมมีหนังสือ 2 เล่ม» ใช้ ACKNOWLEDGE_QUANTITY แต่ store ว่าง. «ผมไม่ชอบกาแฟ» มี NEGATIVE; «ผมชอบกาแฟไหม» มี QUESTIONED; «แกชอบกาแฟ» AMBIGUOUS; «เขาพูดว่า“ผมมีหนังสือ 2 เล่ม”» ได้ ACKNOWLEDGE_SCOPED. ทั้งหมด NO_CHANGE. คำสั่งที่เติม negation, hypothetical, uncertainty, question, third-party owner หรือ OOV noun ใน probes ไม่ออก memory reading. READ ยัง UNKNOWN หลัง AI เพิ่งตอบรับจำนวน 2 เล่ม.
3. **ช่องว่างตรวจหน่วย** บน store ว่าง «จำไว้ว่า ผมมีหนังสือ 2 ตัว» ได้ WRITE และ «ผมมีหนังสือกี่ตัว» ได้ «ข้อมูลที่จำไว้คือ 2 ตัว». ถาม «ผมมีหนังสือกี่เล่ม» ได้ UNKNOWN. Matcher ตรวจ noun concept กับ unit identifier แยกกันโดยไม่ใช้ classifier compatibility ของ Grammar. การตรวจอิสระยืนยันผลต่อเนื่องว่า «แก้จำนวนหนังสือของผมเป็น 4 เล่ม» ให้ NO_CHANGE และ «จำไว้ว่า ผมมีหนังสือ 4 เล่ม» ชนเป็น CONFLICT ขณะที่ค่าในหน่วย «ตัว» ยัง FOUND. รอบแรกจึงต้องทดสอบว่าหน่วยผิดไม่สร้าง fact หรือครอบ key จนหน่วยที่ถูกเขียนไม่ได้.
4. **ช่องว่าง identity และ semantics** R22 ใช้ concept hash เป็น entity ซึ่งไม่แยกทุก instance ของหนังสือหรือเหตุการณ์. RELATION/PREFERENCE/EVENT/PLAN มีใน typed reducer สำหรับ trusted caller แต่ไม่มี public Thai matcher ในขอบที่ตรวจ. Role, preference, plan และ event Frames ใช้ตอบ turn ปัจจุบันแล้วหมดทางเข้าสู่ store. Retrieval เป็น exact owner/predicate/entity/unit กับ pending บางแบบ จึงไม่มี semantic query สำหรับข้อมูลใหม่เหล่านี้. [R22 matcher](../experiments/thai_pilot/memory_language.py#L22) · [Typed reducer](../experiments/thai_pilot/structured_memory.py#L155)

## 4. Session Isolation

| Probe | ผลจริง |
| --- | --- |
| บอกชื่อ → sink เขียนไม่ครบ → ถามชื่อ | Turn แรก PUBLICATION_UNCONFIRMED แต่ NameFact ถูกติดตั้งตอน accept. Turn ถัดไปยังอ่าน «เมฆ» ได้ตามสัญญาเดิม |
| ขอจำจำนวน → short write หรือ flush failure → ถามจำนวน | Preview WRITE แต่ commit เป็น PUBLICATION_UNCONFIRMED ทั้งสองแบบ. Store เดิมและ READ UNKNOWN |
| Reset หลังมีทั้งชื่อและจำนวน | generation เพิ่ม; ชื่อและจำนวนอ่านไม่พบ |
| เปิด Session ใหม่ | ชื่อและจำนวนอ่านไม่พบ. สร้าง snapshot ใหม่ด้วย ID string เดิมใน probe แยกก็ได้ store ว่าง; production caller contract กำหนด ID ไม่ใช้ซ้ำ |
| ประกอบ State กับ Store ของ Session ID อื่น | ValueError memory_session_mismatch |
| ใช้ generation เก่าหลัง reset | ValueError stale_turn |

API ใช้ caller-held immutable snapshots และตรวจ ownership metadata. การตรวจอิสระประกอบ State สองชุดที่จงใจใช้ ID/generation เท่ากัน แล้วนำ Store จาก A ไปใส่ B ผ่าน dataclass replacement. B เดิมอ่าน UNKNOWN แต่ B ที่ประกอบผิดอ่านจำนวนของ A ได้ FOUND. ผลนี้จำกัดการรับประกันไว้ที่ trusted caller ซึ่งจัด ID ไม่ซ้ำและใช้ snapshot ตามลำดับ. หากต้องรองรับ caller ที่ประกอบ State เองเกินขอบนี้ ต้องกำหนด instance authority แยกให้ Owner พิจารณา. Race ระหว่างหลาย writer ยังไม่ได้ประเมิน.

## 5. Proposed Generic Memory Architecture และ Behavioral Contract

ให้ **claim, admission, revision, query และ reply** ใช้กลไกกลางเดียวกันใน RAM. Grammar ประกอบ semantic claim จาก producer-owned records. Admission ตรวจคำขอเก็บและหลักฐานราย operand. Reducer ใช้ operation และ cardinality ที่เป็นข้อมูลใน schema. Resolver คืน typed result ให้ Planner พร้อม source evidence. Name adapter คง precedence และ commit timing เดิม; Quantity/Color ใช้ compatibility adapter จน Owner ตรวจผลเทียบครบ.

**Proposed · Generic Semantic Session Memory**

```mermaid
flowchart LR
    U["User Turn · ข้อความผู้ใช้"] --> G["Selected semantic claim · ความหมายที่ตรวจได้"]
    G --> A["Memory admission · ตรวจคำขอเก็บและหลักฐาน"]
    G --> Q["Semantic query · ระบุเรื่องที่ถาม"]
    A --> P["Write proposal · ผูก exact Store object และ revision"]
    P --> T["Reply ticket · คำตอบสำหรับ proposal เดิม"]
    T --> R["Publication receipt · ผลส่งข้อความจริง"]
    P --> C["Commit · ตรวจ matching publication receipt"]
    R --> C
    C --> M["Session store · ข้อมูลล่าสุดและที่มา"]
    M --> L["Retrieval · เลือกข้อเท็จจริงหรือเก็บทางเลือก"]
    Q --> L
    L --> F["Planner · เรียบเรียงหรือถามชี้แจง"]
```

| ข้อมูลใน schema | เหตุผล |
| --- | --- |
| Session/generation, principal, entity ID | แยกผู้ที่อนุญาตให้ใช้ข้อมูลออกจาก Actor ใน claim. ใช้ ID ที่มี binding ชัดสำหรับ instance, project และ occurrence; concept hash ใช้เฉพาะ aggregate ที่ประกาศไว้ |
| Actor, predicate, typed object/arguments | รองรับ current attribute, set membership และเหตุการณ์ผ่าน reducer เดียว. Cardinality ระบุได้ว่า preference หลายสิ่งอยู่ร่วมกันได้ |
| Polarity, modality, scope, time/aspect | คง negation operand และแยกแผน INTENDED จากเหตุการณ์ที่เกิดแล้ว. Relative time ผูก source turn; แปลงเป็นวันที่เมื่อมี anchor ที่ตรวจได้ |
| Source TurnKey, user origin, Snapshot, typed evidence | ยืนยัน provenance ของ actor/predicate/operands และ RAW/NFC spans. เก็บ claim กับหลักฐานขั้นต่ำที่อนุญาตภายในเพดาน RAM |
| Resolution, revision และ supersession | ใช้ grounded/unresolved/contested/superseded/retracted ตามสถานะ. เก็บ prior revision เพื่อแก้ค่าที่ระบุจริง. ไม่มีคะแนน confidence ที่ไม่มี oracle |
| Retrieval relevance | คำนวณตาม query จาก owner, entity, predicate, modality, time และ active revision. ใช้ recency ช่วยจัดรายการให้ถามชี้แจง. Open item ของผู้ใช้เป็นคนละชนิดกับ factual claim และ Assistant pending |

**กติกาเสนอ**

1. ระยะแรกเก็บเมื่อผู้ใช้ขอจำตรงและมี claim ที่ resolve แล้ว. Ordinary assertion ใช้ได้เฉพาะ Working Context projection ตามกติกาเดิม. Storage authorization ต้องมาจาก Producer ใน turn เดียวกัน ครอบทั้ง operator ขอจำและ operand ที่ระบุ และสอดคล้องกันใน viable parses. Generic admission ตรวจ owner, valid unit และ exact source proof. PublicationGrant สำหรับถ้อยคำ, ClauseDiagnostic และ PARTIAL ที่ยังไม่ปิด operand ไม่ให้สิทธิ์เขียนด้วยตนเอง. การอนุญาต implicit retention และ third-party claims ต้องผ่านมติ Owner.
2. คำถาม, quote, hypothetical, uncertainty และ ambiguity ไม่มีสิทธิ์เป็น asserted fact. Explicit plan เก็บเป็น INTENDED. Negative claim หรือการถอนข้อมูลต้องชี้ proposition ที่ได้รับผลและมีอำนาจแก้. การไม่พบข้อมูลไม่กลายเป็น negative fact.
3. Assistant acknowledgement หรือคำตอบของ AI ไม่ยืนยันข้อเท็จจริง. หากอนุมัติ confirmation ในอนาคต ต้องชี้ prior user-backed claim, value และ revision ผ่าน pending ที่เผยแพร่สำเร็จและใช้ได้ครั้งเดียว. Bare ACK คง read-only.
4. Generic Memory commit จาก matching receipt หลัง delivery. ตรวจ exact base Store object และ revision, proposal/ticket เดียวกัน, TurnKey และ generation ภายใต้ caller ที่ serialize state. Short write, flush error, stale turn/receipt และ foreign owner คง Generic Memory store ปัจจุบัน. Reset ล้าง store และเพิ่ม generation; receipt ก่อน reset ต้องไม่เปลี่ยน store ว่างของ generation ใหม่. NameFact และ Dialogue ยังเปลี่ยนตอน accept ได้ตามสัญญาปัจจุบัน.
5. Retrieval คืน candidate set เมื่อข้อมูลยังแข่งขันกัน ถามก่อนเลือก. ถ้าไม่พบให้แจ้งว่าไม่มีข้อมูลที่จำไว้. Planner ใช้ selected record และ source turn สำหรับถ้อยคำ เช่น «ตามที่คุณบอกไว้». แยก read, inferred result, user-provided current answer และ simulated result.

กติกา precedence ที่เสนอให้ตรึงคือ Name route เดิมมาก่อน. Query ที่ระบุว่าถามข้อมูลที่จำไว้จึงเข้า memory read โดยตรวจตัวอ้าง. สำหรับคำชี้ «อันนั้น» ให้ใช้ binding จากข้อความปัจจุบันหรือ Working Context ที่ยัง fresh ก่อนเปิด retrieval. เมื่อ binding หายหรือกำกวม ให้ถามว่าหมายถึงสิ่งใดแม้ Store มี fact ที่ชนิดตรงเพียงรายการเดียว. คำตอบจาก Legacy fallback ไม่เพิ่มสิทธิ์ค้นหรือเขียน.

สำหรับข้อมูลหลายค่า ให้ key ของสมาชิกผูก value identity เช่น ชอบกาแฟกับชอบชาอยู่ร่วมกันได้ และลบล้างเฉพาะสมาชิกที่ผู้ใช้แก้. เหตุการณ์ที่กริยาและวันเดียวกันยังอาจเป็นคนละ occurrence. เก็บ resolved ID และ source reference ก่อนตัดสินว่าเป็น correction หรือข้อมูลเพิ่ม. Admission ตรวจ proof ของ semantic claim โดยตรง ส่วนสิทธิ์ของคำตอบและ matching receipt ตรวจตามวงจรเผยแพร่. Fact ที่ผ่านหมายถึงข้อมูลที่ผู้ใช้ยืนยันตามสัญญาและคงคำอ้างถึงแหล่งเดิม.

PyBot pinned observer ตรวจข้อความปฏิเสธก่อนบันทึกสถานที่ ส่วนบทสำรวจ Dialogue State Tracking อธิบายการสะสมสถานะเพื่อใช้ในบทสนทนา. โครงการเสนอ typed state ที่ผูกหลักฐานผู้ใช้กับ record และยืมแนวคิด W3C ที่แยก revision จาก quotation. การหาคำตอบจาก transcript โดยตรงมี provenance และ authority ที่ควบคุมยากกว่าใน scope นี้. [PyBot memory observer](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/memory_store.py#L733) · [Dialogue State Tracking survey](https://aclanthology.org/2022.sigdial-1.33/) · [W3C PROV-DM](https://www.w3.org/TR/prov-dm/#term-revision)

### Dry-run ของ Schema และตัวอย่างเป้าหมาย

ผ่าน stdin ฉาย exact Frame/Grant จาก Public Pilot เป็น records รูปเดียวกันสำหรับ ROLE, PREFERENCE, FUTURE/INTENDED และ PAST/COMPLETED สี่ประเภท. Dry-run ใช้ authorization flag สมมติของข้อเสนอ; Public Runtime ทั้งเจ็ด turn ตามชุดทดลองไม่เขียน store. ใช้ reducer เดียวทวน deny/conflict/correct ของ preference, keep สอง READ claims เมื่อเวลาไม่ระบุ, เจาะเวลาพบ plan และ event ต่างกัน, และอ่านไม่พบข้าม session/gen. Actor ambiguity และ quote ไม่ได้ record. Exit 0. Probe ใช้หนึ่ง record ต่อขอบเวลาตัวอย่าง; การจัด occurrence ID, entity และ temporal normalization จริงยังรอ Test-first. โครงการและการตัดสินใจไม่มี producer ในกรณีที่ตรวจ จึงไม่ถูกนับเป็น transfer ผ่าน.

| ตัวอย่างคำตอบเป้าหมายหลังพัฒนา | Acceptance evidence ที่ต้องมี |
| --- | --- |
| ขอจำว่าชอบกาแฟ สลับไปคุยเรื่องแผน แล้วถามว่าชอบอะไร → «ตามที่คุณบอกไว้ คุณชอบกาแฟครับ» | Recall ชี้ prior user turn จริง และคงค่าหลังสลับหัวข้อ |
| ขอจำแผนอ่านหนังสือพรุ่งนี้ แล้วถามแผนเดิม → «คุณบอกไว้ว่าพรุ่งนี้ตั้งใจจะอ่านหนังสือครับ» | INTENDED ยังเป็น plan และแยกจาก occurred READ เมื่อวาน |
| ขอจำสองโครงการแล้วถาม «โครงการนั้น» | ถามเลือกโครงการก่อน. เมื่อ resolve ได้ คืนเฉพาะเป้าหมายที่มี evidence และ binding; ต้องมี project Producer ก่อน |

## 6. Test Matrix และ Implementation Roadmap

| Test family | Oracle ที่เสนอตรึงก่อน Runtime |
| --- | --- |
| Admission | Explicit, direct, grounded request ↔ plain assertion, quote, modal, question, uncertainty, ambiguity, AI ACK, PARTIAL, diagnostic-only, budget cutoff, remember cue ผิด clause และ stale proof. ตรวจ source และ write count. Wrong-unit book ต้องไม่สร้าง fact เพื่อให้การขอจำด้วยหน่วยถูกใน turn ถัดไปทำงานได้ |
| Relevance / turn continuity | สลับหัวข้อ, ไม่เคยบอก, หลาย instance หรือหลาย event ที่ตรง key; sole stored color กับ demonstrative ที่ไม่มี antecedent ต้องถามก่อน. ตรวจ fact ID และ prior user turn |
| Scope / time | Past completed ↔ future intended, polarity ของ claim ↔ negated modality, cue ที่ไม่มี temporal anchor. ไม่มี implicit time/role substitution |
| Update | Conflict ↔ explicit correction ที่ prior revision ตรง ↔ stale/duplicate; retract เฉพาะเป้าหมายและ inactive fact ไม่เข้าคำตอบปัจจุบัน |
| Session / publication | Matching receipt ↔ short/flush failure ↔ stale receipt, reset, foreign store, wrong generation และ pending hint ข้าม topic. Assert Generic Memory Store equality สำหรับ no-write และ store ว่างหลัง reset |
| Regression / evaluation | Track D Name contract, R21/R22 quantity/color/simulation, Production working context, Phase 2 temporal และ Phase 3 diagnostic proof. แยก Dev, Regression, Exploratory และ Owner-held-out. ประเมิน recall, attribution, ambiguity, false write และความเป็นธรรมชาติแยกกัน |

1. **Owner approval** ตรึง scope ของ explicit consent, third-party claims, retention และสัญญา update/pending. ตั้ง RED สำหรับ wrong unit, identity collision และการตอบยืนยันที่ไม่มี user evidence.
2. **Test-first foundation** พัฒนา generic admission/reducer/resolver กับ immutable state และ receipt เดิม. ทวน Name/Quantity/Context ก่อนเปิด text ingress.
3. **Runtime integration** ผูก producer จริงของ role, preference, plan และ event เข้ากลไกเดียวกัน. ตรวจ transfer ข้าม construction และ bare unknown controls ก่อนเปิดเป็น capability.
4. **รอบขยายตามหลักฐาน** Project/goal, decision และ user open item ต้องมี Behavioral Contract และ Producer ที่ยังขาด. ใช้ store/query เดิมและรอ Owner ประเมิน Held-out ก่อนขยาย scope.

## 7. ผลตรวจและขอบ Discovery

- Public probes, Track C/D replay และ schema dry-run ใช้ python3 -B ผ่าน stdin ใน RAM · Exit 0. การลองรูปโปสการ์ดทั่วไปแรกยังไม่เข้า Grammar; ผลที่ยืนยัน working context ใช้รูป «มีโปสการ์ดรูปป่าสีแดง» ที่ Producer รองรับ.
- Guarded unittest รัน test_structured_memory_r21, test_thai_pilot_r22, test_thai_pilot_r31 และ test_session_name · **47 methods, 1 failure, 0 errors, 0 skips · Exit 1**. Failure คือ tests.test_thai_pilot_r31.FoundationR31Tests.test_planner_alone_uses_typed_frame ซึ่งเป็น Frozen Direct Planner red เดิมที่ขาด SourceSelection.
- Memory-focused replay ของ R21, R22 และ Name Memory โดยแยก R31 ออก · **39 methods ผ่าน, 0 failures, 0 errors, 0 skips · Exit 0**. ผลรวม 47 methods ข้างต้นยังคงเป็นหลักฐานของ baseline red.
- ทวน README, DESIGN และแผนภาพปัจจุบันกับเส้นทางที่ตรวจ. Generic Architecture เป็น **Proposed**. Full Suite, CI, Held-out, Human Evaluation, Linux/Windows และ Runtime หลัง Implementation ยัง NOT_TESTED.
- Fresh GPT reviewer ทวนสอง commit points, wrong classifier, working-context expiry และ pending origin ใน Public Runtime. เพิ่ม controls เรื่อง demonstrative ที่ไม่มี antecedent และ trust boundary ของ caller ที่ใช้ Session ID ซ้ำตามผลตรวจอิสระ. รอ Owner ตรวจรับก่อน Test-first.
- แก้เฉพาะรายงานและดัชนีใน DESIGN. Runtime, Tests, Resources และ Frozen Expected Results คงเดิม. ไม่มี Git, Persistence หรือ Dependency เพิ่ม.
