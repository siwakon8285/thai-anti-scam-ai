# ข้อชี้แจงสำหรับ Test-first ของตัววิเคราะห์ภาษาไทย

**TASK-021-R3 · `research/thai-conversational-understanding`**

ข้อชี้แจงนี้ผูกสัญญา R2 กับ executable tests และเก็บ [ผลคาดหวัง 78 กรณี](thai-linguistic-analysis-test-spec.md) กับ [Baseline 63 Turn / 38 Sessions](../reports/thai-conversation-exploratory-r1.md) ตามเอกสารเดิม ชื่อ entry point และจุดดักด้านล่างเป็นข้อเสนอสำหรับ Test-first โดยไม่กำหนดการแบ่งไฟล์ภายในเพิ่ม [สัญญา R2](thai-linguistic-analysis-contract.md)

## อายุและขอบเขตบริบท

อายุหนึ่ง Turn ใช้กับ pending question, previous act, active topic และ active referents ในรุ่นนี้ ใช้แยกจากอายุของ established facts เช่น NameFact การใช้ fact สีใน fixture ผูกกับ referent และ topic ปัจจุบัน การหมดอายุของ referent ทำให้ผลขอระบุใหม่โดยคง fact ใน snapshot ความจำอารมณ์/เหตุการณ์ข้าม Turn อยู่ในงานต่อไป ข้อความที่ระบุหัวข้อใหม่ตัดการสืบทอดตาม scope และ snapshot ที่อ้าง origin คนละ Session/generation เป็น invalid context แม้ Turn ID ตรงกัน [อายุและ scope ใน R2](thai-linguistic-analysis-contract.md#6-context-แบบอ่านอย่างเดียว)

## จุดเชื่อมสำหรับเทสต์

- `thai_ai.linguistic_analyzer` เป็นทางเข้าของ `analyze` และ records/errors ตาม R2 ส่วน `thai_ai.response_planner` เป็นทางเข้าของ `plan_response` และ `Answer, ResponseVariant` Planner tests สร้าง Analysis โดยตรงจาก oracle
- ใช้ `Analysis(resource_id, input_kind, status, segments, candidates, selected, issues, context_stamp=None, write_authorized=False)` มี selected เป็น candidate IDs และ issues เป็น `Issue(reason, segment_id=None, evidence=())` Candidate มี `winner_id=None` เพิ่มจาก R2 และใช้ `disposition=None, reason=None` ก่อนตัดสิน `Interpretation(acts=(), frames=(), affects=(), topic=None)` ว่างได้ในบางมิติ ผู้กล่าวและค่าข้อความคงเป็นคนละข้อมูล
- Record constructors ใช้ชื่อฟิลด์ตาม R2 โดย optional fields ใช้ค่าเริ่มต้น `None` และชุดข้อมูลว่างใช้ tuple `()` เทสต์ตรวจข้อมูลซ้อนว่าคงสภาพได้
- ใช้ `Span(space, start, end)` และ `Evidence(kind, origin, span=None, raw_span=None, rule_id=None, form_id=None, transform_id=None, class_id=None)` NFC span อ้าง slice ของ matching text เหตุที่ใช้คำปฏิเสธ เวลา และ modality อาจอยู่ตาม evidence ของ frame `Frame.evidence` หรือ candidate/act ที่อ้าง frame นั้น Evidence แบบบริบทใช้ `Origin` ตามสัญญา และ span เป็น optional ให้ขอบ `Segment(kind="QUOTE")` รวมเครื่องหมายเปิด/ปิด ส่วนช่วงชื่อเป็นค่าด้านใน
- ใช้ `Argument(role, value, evidence=())` โดย value เป็น Binding หรือค่าผิว NAME ให้เก็บชื่อใน role VALUE และเจ้าของใน OWNER ปริมาณเป็นคู่ `(number, unit)` `Target(id, kind, origin, role=None, label=None, relation=None)` ให้ relation `("FRIEND_OF", "speaker")` เฉพาะเมื่อวลีระบุว่าเป็นเพื่อนของผู้พูด ช่วงที่เป็นคำอ้างให้ role ของบุคคลอิงผู้ที่เล่าใน Turn ปัจจุบันเมื่อชี้ว่าเป็นบุคคลที่สาม และเก็บ attribution แยก
- สร้าง fixtures ด้วย `ContextStamp, Origin, AnalysisContext` ตาม R2 และ `ContextTopic(id, origin)`, `ContextAct(function, target, origin, frame=None)`, `PendingQuestion(answer_shape, origin, target=None, choices=())`, `ContextFact(target_id, predicate, value, origin)` ใช้ Target สำหรับ referents และ pending targets `origin.source=PUBLISHED_ASSISTANT` ใช้กับคำถามค้างที่เผยแพร่แล้ว
- จุดดัก `_collect_candidates` ของทางเข้า analyzer คืน `(segments, candidates)` ก่อน guard เพื่อป้อนตัวเลือกสมมติเข้าทาง `analyze` ใน M66–M69 จึงตรวจได้ทั้ง guard, การเลือก และการห่อข้อผิดพลาด โดยไม่ผูกวิธี tokenize หรือวิธีจัดเก็บ resource
- จุดดักของ planner `_variants_for(plan)` ใช้ catalogue สมมติของ `ResponseVariant(id, strategy, required_content)` ตรวจความเหมาะสมด้วย strategy และ semantic content ก่อนใช้คำตอบล่าสุด `ResponsePlan` แสดง `variant_reason` และ `eligible_variant_ids` เพิ่มใน trace ของ R2 ใช้ `_select_variant(plan, variants, *, recent_variants=(), repeat_requested_id=None)` คืน plan พร้อมข้อมูล variant เพื่อทดสอบการขอทวนคำตอบด้วย ID ที่ caller ยืนยันแล้ว โดยไม่ต้องเพิ่ม REPEAT grammar ในรอบนี้ `allowed_content` เป็น tuple ของ semantic content และ `target` ใช้ Binding สำหรับกรณีตามเป้าหมาย `constraints` ระบุ `NO_FOLLOW_UP` เมื่อรับเรื่องหรือปฏิเสธจบ และ `NO_DIAGNOSIS` สำหรับการตอบรับอารมณ์โดยตรง

## การแปลงข้อความคาดหวังเป็น assertion

| กรณี | ข้อชี้แจง |
| --- | --- |
| M13–M16, M55, M76 | นับ acts ที่ระดับ Turn แยกจาก quoted/embedded acts ตามบรรพบุรุษของ segment การรายงานเป็น STATE ส่วนหน้าที่คำพูดภายในยังอาจเก็บไว้เป็นหลักฐาน |
| M17–M18, M20, M22 | ตรวจคนละ polarity และ mode ตาม frame ID โดย `NEGATIVE.negates` อ้าง frame ที่ถูกปฏิเสธ COMPLETED และ ASSERTED อยู่คนละช่องกับเวลา และการอ่าน mode ไม่ยืนยันความจริงภายนอก |
| M27, M33–M35 | Frame ของเงื่อนไขเปล่าเลือกได้แล้วจึงเป็น PARTIAL แม้ไม่มี STATE ระดับ Turn คำถามยืนยันที่ละ proposition ใช้ `CONFIRM_PROPOSITION` แบบ QUESTIONED พร้อม unresolved target และคำตอบ «ยัง» ใช้ predicate `ACTIVITY_STATUS` พร้อม aspect NOT_YET แม้ยังไม่รู้ event เป้าหมาย |
| M47, M48–M59 | M47 เก็บ candidates สองหน้าที่แบบ COMPETING การขอชี้แจงเป็นกลยุทธ์ตอบ M58 เก็บ qualifier INFERRED บน frame เหตุการณ์โดยไม่ตั้งชื่ออารมณ์ M53 ใช้ข้อความตอบรับตามข้อมูลที่ได้ ส่วนคุณภาพภาษาจริงยังต้องประเมินโดยมนุษย์ |
| M67–M68, M71–M72 | ตรวจ trace ภายใต้การสลับ input/candidates/catalog กรณี semantics เท่ากันรวม evidence แล้วเลือก ID ต่ำสุด กรณี owner ขัดกันคงผลแข่งขัน ถ้า variant ที่เหมาะเหลือตัวเดียวให้ซ้ำได้ |

เพิ่มกรณี R3 แยกจาก M01–M78 ได้แก่ origin ข้าม generation, ลำดับเปลี่ยนหัวข้อ/Reset, การแยก Session, เรียกซ้ำและคง NameFact, emoji ก่อนขอบ clause ที่ทำให้ offset ต่างจาก UTF-16, ความสำเร็จสมมติ, การถามต่อในปัญหาแนบไฟล์ที่ระบุได้, รูปที่วิเคราะห์ไม่ได้ และ input ผิดรูปของ Planner

แนวตรวจ candidate เดี่ยว, การอ้างย้อนถึง Turn, guard คนละเจ้าของ และการเลือกถ้อยคำหลังผ่านเงื่อนไขมาจากการเปรียบเทียบ PyBot ที่ตรึงไว้ใน R1/R2 [กลไกที่ตรวจแล้ว](pybot-conversational-mechanisms.md) · [จุดเปรียบเทียบ R2](thai-linguistic-analysis-contract.md#9-ขอบเขต-pybot-และจุดตรวจรับ)
