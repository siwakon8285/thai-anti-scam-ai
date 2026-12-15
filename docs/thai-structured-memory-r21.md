# TASK-022-R21 · Structured memory architecture

## Source audit

| Existing authority | Extensible behavior and boundary |
| --- | --- |
| [TASK-017 multi-turn design](v0.1-multi-turn-behavior-design.md) and [TASK-018 Name Memory](v0.1-name-memory-contract.md) | Separate name authorization, memory decision and reply. `SessionState` holds one `NameFact` plus `SessionVersion`. Provenance is turn, span and rule. Immutable `transition` validates before returning; reset advances generation and clears name. Reusing the authorized naming path for possessions, traits or counts would bypass its dedicated ownership and correction contract. |
| [TASK-020 Terminal Lifecycle](v0.1-session-terminal-integration.md) | Terminal owns prompts, reset and I/O. It handles complete validated transitions and feedback consent. Terminal history/feedback is a separate capability from semantic memory. |
| [TASK-022 Context Adapter](v0.1-context-adapter-r2-contract.md) | `ConversationState` composes Name state, bounded `DialogueSnapshot` and publication ticket. `accept_turn` validates base version and fresh TurnKey, then advances sequence, accepts name transition and reduces user context. `record_publication/deliver_reply` update assistant context from matching successful receipt. Failed output clears pending reply context under the contract. Name updates already accepted follow existing semantics. |
| [Context source](../thai_ai/_conversation_context.py#L95) | Recent mentions and `ContextFact` support contextual objects and color; exact label is reused only when unique in old and new context. Event/affect/choice projections are bounded and expire. This is dialogue evidence, with limits around persistent identity within a session, count/unit, temporal ownership and correction lineage. |

## Implemented standalone Python prototype

```mermaid
flowchart LR
    Fixture["Typed command fixture · คำสั่งจากผู้เรียกที่เชื่อถือได้"] --> Prepare["Prepare · ตรวจ TurnKey, ownership และ scope"]
    Store["Immutable store · ข้อเท็จจริงเฉพาะเจ้าของ"] --> Prepare
    Prepare --> Preview["Proposal and preview · ผูก snapshot และผลก่อนเขียน"]
    Preview --> Commit["Prototype commit · ตรวจ proposal และจำลองผลเผยแพร่"]
    Receipt["Synthetic receipt · ยืนยันผลทดสอบ"] --> Commit
    Commit --> Result["Outcome · snapshot ใหม่หรือ snapshot เดิม"]
    Store --> Resolve["Reference lookup · คืนทุก key ที่เข้ากัน"]
    Store --> Reset["Reset · ล้าง facts และเพิ่ม generation"]
```

[structured_memory.py](../experiments/thai_pilot/structured_memory.py) ใช้ `SessionVersion` และ `TurnKey` เดิมเป็นชนิดข้อมูล. `FactKey(owner, entity, predicate)` ระบุ stable entity ID จาก caller. ค่าจำนวนมี amount/unit โดย `None` คือ unknown และ 0 คือศูนย์. ค่ากลุ่มอื่นใช้ typed predicate กับ bounded label; เช่น relationship target อ้างด้วย label/ID ที่ caller กำหนด. `Fact` เก็บ turn, revision, optional temporal qualifier, epistemic status และ prior origin ของการแก้ล่าสุด. EVENT/PLAN อยู่คนละ key type กับ current attribute/quantity. เอกลักษณ์ชื่อบุคคลสงวนไว้กับ NameFact. Prototype เก็บค่าล่าสุดต่อ key; ผู้เรียกต้องแยก event IDs เพื่อเก็บหลายเหตุการณ์.

ตาราง preconditions ของ SET/READ/INCREASE/DECREASE/CORRECT/CONFIRM/RETRACT/SIMULATE/NO_CHANGE อยู่ใน [Safety contract](thai-pilot-r21-contract.md#b--standalone-typed-memory-prototype). ปฏิบัติการเลือกหน่วยตรงตัวและตรวจ prior fact revision ก่อนเปลี่ยน. ไม่มี unit conversion, implicit zero หรือ auto-correction. `resolve` รับ owner/predicate และ optional entity ID แล้วคืน candidates เรียงตาม ID; recency ไม่ตัดสิน. ตัวเรียกต้องเลือก referent ที่มีหลักฐานก่อนสร้าง Command. เก็บได้หลายชุดชนิดเดียวกันโดยใช้ entity ID ต่างกัน. ค่า confidence ไม่ได้ถูกสร้างจากการอ้างซ้ำ.

State/resource limits เป็น safety envelope ของ prototype. ค่า default 128 facts, เพดานตั้งค่าได้ 4,096, ไม่ evict fact เงียบเมื่อเต็ม. จำนวนเต็ม 0–1,000,000,000 หรือ unknown. ตรวจชนิดข้อมูล, unit, owner, snapshot, session, generation และ revision ก่อนเขียน. ภายใน session ที่ทดสอบเป็น single-writer snapshot model; ผู้เรียกเป็นผู้รักษา snapshot ปัจจุบัน. Proposal/receipt ผูก object identity. Synthetic receipt ใช้จำลอง write/flush outcome; ไม่มี text parser หรือ secret authentication ใน API นี้. Scope ของ command เป็นหลักฐานที่ trusted caller ต้องตรวจและส่งมาเอง.

## Proposed integration · requires Owner approval

ส่วนนี้เก็บข้อเสนอ R21 ย้อนหลัง. พฤติกรรมที่เปิดใช้ใน Experimental Pilot Track B อยู่ใน [TASK-022 Session contract](task-022-integrated-contextual-conversation-contract.md#9-implemented-session-behavior).

```mermaid
flowchart LR
    Turn["Experimental opt-in · เส้นทางทดลองในอนาคต"] -.-> Context["Checked context projection · บริบทที่มีที่มา"]
    Context --> Candidates["Entity candidates · เจ้าของ ชนิด และตัวอ้างอิง"]
    Candidates --> Policy["Authorization gate · claim, unit, scope และ revision"]
    Policy --> Proposal["Typed proposal · ตรวจอำนาจก่อน commit"]
    Publication["Existing acceptance and publication · ผล sink จริง"] --> Policy
    Proposal --> Next["Snapshot/clarification · ผลเปลี่ยนหรือขอข้อมูล"]
    Name["Existing NameFact authority · การอนุญาตจำชื่อเดิม"] --> Publication
```

อนาคตให้ Context Adapter รวม explicit mention, owner, predicate, entity identity และ checked pending context. ใช้ recency สำหรับจัดรายการที่จะเสนอ ข้อเท็จจริงคนละ owner และหลายชุดที่เข้ากันต้องเก็บเป็นหลาย candidates และขอ clarification. Argument ที่ละไว้ต่อได้เฉพาะจากหลักฐาน checked projection ที่มีกฎ freshness และ scope. เพื่อหลีกเลี่ยง lifecycle ซ้ำ ให้ใช้ sequence/generation และ receipt ที่ตรวจจาก Conversation; ทดสอบ failed write/flush, stale/duplicate, reset และ cross-session. ต้องตกลงจังหวะ commit ของ fact operations ใหม่โดยอิสระจาก NameFact การพร้อมเผยแพร่ reply ไม่สามารถอนุญาตให้เขียน assertion ที่ถูกปฏิเสธหรือสมมติ. ห้ามนำ «อยากกินอีกสองชิ้น» มาทำนายการหัก stock โดยไม่มีเหตุการณ์ที่ระบุ. Plain ACK ไม่อนุญาตให้ confirm จนกว่าจะมี pending key/value/revision ที่เผยแพร่และยัง fresh.

แผนภาพ Proposed ยังไม่ได้เชื่อมต่อกับ Pilot CLI, Production Terminal หรือ Session. ทดลองเฉพาะ typed reducer กับ synthetic receipts. การออกแบบ route จริงต้องผ่าน Owner gate พร้อม access policy, reference oracle และเงื่อนไข reset/isolation ก่อน.
