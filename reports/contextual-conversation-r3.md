# TASK-022-R3 · Preliminary Contextual Conversation Evaluation

**CPython 3.14.8 · macOS arm64 · Agent review**

รัน `prepare_turn → accept_turn → deliver_reply` ด้วย Runtime จริงและ sink ในหน่วยความจำที่บันทึกข้อความและคืนความยาวตามสัญญา เริ่มจาก state ว่างในทุก Session ใช้ receipt จากผลที่ sink รับจริงและเรียก Runtime ซ้ำสองรอบ ผลตรงกันทั้ง reply และ snapshot ทุก Turn เปิด Terminal ผ่าน PTY แยกต่างหากสำหรับตรวจ I/O ชุดสำรวจใช้ข้อมูลสมมติเดิมและ label เดิม ทุกคะแนนเป็นการตรวจอัตโนมัติหรือการทบทวนคำตอบโดย Agent ยังไม่มีผล Human Evaluation

| ผลจาก Conversational Session | TASK-020 | TASK-021 | R5 fresh |
| --- | --- | --- | --- |
| Turn / Session | 34 / 2 | 63 / 38 | 12 / 12 |
| Route · Contextual / Legacy / Name | 9 / 14 / 11 | 39 / 12 / 12 | 11 / 1 / 0 |
| การตีความ | Intent 10/10 | สารหลัก 51/63, Dialogue Acts 49/63 | รันข้อความครบ 12, กลยุทธ์ 8/9 ของกรณีที่มีเงื่อนไข context-free เหมือนเดิม |
| บริบทตามเป้าหมายเดิม | 5/9 | 14/18 | F07–F09 เริ่มว่าง จึงยังผูกสิ่งอ้างถึงไม่ได้ |
| สิ่งอ้างถึงข้าม Turn ที่ resolve ใน contextual route | 0 | 2 · B02 และ C03 | 0 |
| Name Memory | 13/13 | 63/63 | 12/12 คง state ชื่อว่าง |
| Response strategy | SOCIAL_ACK 5, CONTEXT_CLARIFY 4 บน contextual route | 50/63 ตามประเภทกลยุทธ์เดิม | แยกกรณี fixture ดูด้านล่าง |
| Response appropriateness | 24/34 | 48/63 | F01–F06, F10, F12 ถึงเป้าหมายตาม scope ที่ตรวจ F11 fallback |
| Generic Legacy fallback | 8/34 | 10/63 | 1/12 |
| คำตอบเดียวกันติดกันสูงสุดใน Session | 6 Turn | 3 Turn | 1 Turn |

- **TASK-020** ให้เครดิต Intent จาก Legacy Intent หรือ GREET/CLOSE ที่มีหลักฐานใน Analyzer ตามฉลากเดิม บริบทตรง A06, A07, A12, A13, A17 คำตอบที่เหมาะสม A01–A18 และ B01, B11, B12, B13, B15, B16 เทียบเกณฑ์เดิม Memory 13/13 เท่าเดิมและ generic fallback 17→8 กลุ่ม B02–B10 ยังมีปัญหาการอ่านเรื่องเล่าขนมแบบตกทอดและอารมณ์ที่ละเจ้าของ B02 อ่านความดีใจและสอบผ่านได้แต่ยังเลือกถามเพราะกรอบผู้มีประสบการณ์ไม่ครบ [TASK-020 expected meanings](../docs/v0.1-session-terminal-integration.md#expected-meaning-ก่อนรัน)
- **TASK-021** บริบทให้เครดิต A04–A09, B02, B04, B05, C02, C03, C05, E01, E04 รวมการถามกลับตามโจทย์และ Name Memory แยกจาก strict bind ที่ resolve ข้าม Turn ใน B02/C03 การทบทวนสารหลักผ่าน S01–S20, S23, S26–S29, S32–S33, A01–A10, B01–B02, B04–B05, C01–C03, C05, D02, E01–E05 คำตอบเหมาะสมใช้ชุดเดียวกันยกเว้น S28, C03, D02 ซึ่งตอบประเด็นหลักได้บางส่วนหรือถามกลับยังไม่ตรงขั้นตอน กรณี C02 ใช้รายการโปสการ์ดที่อ่านข้อความได้จริงและคง AMBIGUOUS เจ้าของชื่อและ span/provenance ของสาม WRITE ตรงชุดเดิม [ล็อกความหมาย TASK-021](thai-conversation-exploratory-r1.md#ข้อคาดหวังที่กำหนดก่อนรัน)
- **เทียบกลยุทธ์และความถดถอย** สำหรับการให้คะแนนเท่านั้น แปลง route Name เช่น RECALL/CONFIRM เป็น DIRECT_ANSWER, CONFLICT เป็น CONTEXT_CLARIFY และ Legacy identity/capability เป็น DIRECT_ANSWER ใช้ชุด Dialogue Acts จาก Analyzer โดยตรงเมื่อมีผลวิเคราะห์ กรณี S28 รักษา exact Legacy identity แต่ไม่ตอบรับคำทักที่ R4 คาดจากผลหลาย act ส่วน A06 รักษา Name guard และขอกรอบแก้ชื่อ จึงต่างจาก SOCIAL_ACK ของ standalone รหัสกลยุทธ์ที่ยังต่างจาก oracle คือ A06, B03, C04, D01, D03–D05, S21–S22, S24–S25, S30–S31 ส่วน D02 ยังไม่ผูกงานแนบไฟล์ได้ จุดที่ดีขึ้นหรือถดถอยจึงขึ้นกับพฤติกรรมและเงื่อนไขที่วัด [R4 strategy oracle](thai-conversation-standalone-r4.md#เกณฑ์ก่อนรัน)
- **Standalone และ synthetic context** เรียก Analyzer–Planner ด้วย F01–F12 และ fixture ONE, EXPIRED, POLAR เฉพาะ F07–F09 ตามเงื่อนไข R5 ได้กลยุทธ์ตรง 11/12 ผล legacy Standalone R5 ของ 63 Turn ยังอ้างตามรายงานเดิม บริบทไม่มี snapshot 5/18 และ synthetic 4/4 ใช้เงื่อนไขต่างจาก Conversational Session คะแนน strict bind 2 และค่าบริบท 14/18 ของ R3 ใช้อ้างความสำเร็จในเส้นทางจริงตามตัวหารของแต่ละเกณฑ์ F11 ยังไม่มีกรอบรองรับการชวนคุยเรื่องมุกด้วยถ้อยคำที่ใช้ [ผลสำรวจ R5 และ fresh oracle](thai-conversation-refinement-r5.md)

## วิธีทำซ้ำ

อ่านตาราง TASK-020 ตาม A/B, บล็อกที่ตรึงของ TASK-021 ตาม S เดี่ยวและ A–E และ F เดี่ยวจากตาราง fresh จากนั้นส่งข้อความเรียงลำดับผ่าน API ด้านล่าง คำสั่งในรายงานต้นทางใช้ตรวจ SHA-256, labels และ synthetic fixtures เดิมได้ ตัวอย่างโค้ดแสดงเฉพาะ API สำหรับ replay ไม่ส่งผลคาดหวังเข้าระบบ

```python
from io import StringIO
from thai_ai.conversation import TurnKey, accept_turn, deliver_reply, new_conversation, prepare_turn

def replay(session_id, messages):
    state = new_conversation(session_id=session_id)
    for attempt, message in enumerate(messages, 1):
        key = TurnKey(session_id, state.version.generation, attempt)
        proposed = prepare_turn(message, state, key=key)
        accepted = accept_turn(state, proposed, key=key)
        sink = StringIO()
        result = deliver_reply(accepted.state, accepted.ticket, write=sink.write, flush=sink.flush)
        assert result.status == "PUBLISHED" and sink.getvalue() == accepted.ticket.reply.text
        state = result.state
        yield accepted.ticket.reply, state
```

บล็อก TASK-021 และ fresh ที่ใช้มี SHA-256 ตรงค่าที่ตรึงไว้ในรายงานต้นทาง ผลประเมินจาก `python3 -B -` Exit 0 ตรวจ NameFact, revision และ provenance ใน TASK-021 โดย map ID เดิมเป็นเลข attempt ภายใน Session ชุด Mandatory R2 เป็นคนละชุดกับ preliminary evaluation
