# สัญญาที่เสนอสำหรับการวิเคราะห์ภาษาไทย

**TASK-021-R2 · `research/thai-conversational-understanding` · Proposed**

R2 กำหนดพฤติกรรมสำหรับ Test-first ภายใต้ Legacy Engine, Session API และ Name Memory ที่ใช้อยู่ เป้าหมายคือแยกการอ่านรูปคำ การตีความหลายหน้าที่ การอ้างบริบท และการเลือกคำตอบอย่างตรวจย้อนกลับได้ ใช้ [ข้อเสนอ R1](thai-conversation-architecture-proposal.md), [งานวิจัยภาษาไทย](thai-conversation-linguistics.md), [ผลสำรวจ 63 Turn](../reports/thai-conversation-exploratory-r1.md) และ [Expected Results ของ R2](thai-linguistic-analysis-test-spec.md)

## 1. สัญญา API และขอบเขต

```text
analyze(text: str, *, context: AnalysisContext | None = None) -> Analysis
plan_response(analysis: Analysis, *, available_answers: tuple[Answer, ...] = (),
              recent_variants: tuple[str, ...] = ()) -> ResponsePlan
```

ชื่อและ signature ข้างต้นเป็นข้อเสนอ interface ใช้ `AnalysisContext` กับ fixtures ก่อน และทดสอบการเลือกกลยุทธ์เป็น pure function แยกจาก analyzer ข้อมูลเข้า/ออกเป็น frozen records ที่สมาชิกซ้อนเป็น scalars, enums หรือ tuples ไม่มี mutable aliases และไม่เรียก I/O, เวลา, random, Engine หรือ Session ภายใน analyzer ผลซ้ำเมื่อ input, snapshot และ resource revision ตรงกัน ผลรวมมี `resource_id`, `input_kind`, `status`, `segments`, `candidates`, `selected`, `issues` และ `context_stamp?` ส่วน `selected` ชี้ ID ใน candidates และอาจชี้หลายรายการ

| เงื่อนไข | ผลที่กำหนด |
| --- | --- |
| Input type หรือ Unicode ผิด | ส่ง `TypeError` / `ValueError` จาก validator เดิมตามลำดับนี้ก่อนตรวจ context รายงานจุดผิดแรกเป็น raw code-point offset และชื่อเหตุเดิม |
| Context ผิดรูปหรือชี้ข้าม Session/generation | `InvalidAnalysisContextError(ValueError)` พร้อม `invalid_analysis_context` ไม่มี Analysis จัดการ context ที่หมดอายุตาม §6 |
| Input ผ่าน validation | `input_kind` ใช้ `EMPTY, FORMAT_ONLY, CONTENT` ตาม normalization เดิม สองชนิดแรกให้ `NO_ANALYSIS` และ tuples ว่าง ใช้เหตุผล `EMPTY_INPUT, FORMAT_ONLY` ตามลำดับ |
| ข้อความมีเนื้อหา | `COVERED` เมื่อวิเคราะห์หน้าที่ทั้งหมดในขอบเขตและทุก binding ที่จำเป็น resolve แล้ว `PARTIAL` เมื่อมีผลที่เลือกได้แต่ยังมีหน้าที่หลักบางส่วน ขอบเขต หรือ binding ที่ขาด/แข่งขัน `NO_ANALYSIS` เมื่อไม่มีผลที่เลือกได้ หากไม่มีกรอบให้ `UNSUPPORTED_FORM` และหากเหลือแต่กรอบแข่งขันให้เก็บเหตุและหลักฐานที่ใช้ถามกลับ |
| ล้มเหลวใน rule processing หรือตรวจผล | `AnalysisProcessingError(RuntimeError)` พร้อม `linguistic_analysis_failed` ไม่มีผลบางส่วน และไม่แสดง input, snapshot หรือ exception cause ที่อาจมีข้อมูลส่วนตัว |

`COVERED` อาจมี optional fields เป็น `None` เช่น เวลาที่ไม่มีคำบอกและไม่ได้เป็นเงื่อนไขของงาน ความครบของการวิเคราะห์กับความพร้อมตอบเป็นคนละมิติ เวลาไม่ทราบหรือความไม่แน่ชัดตามเนื้อหาของข้อความไม่ทำให้ผลเป็น `PARTIAL` โดยอัตโนมัติ การเรียก `plan_response` ใช้ Analysis ที่ตรวจแล้ว กรณีผิดรูปแจ้ง `ValueError("invalid_response_input")` และกรณี valid ที่ไม่มีคำตอบใช้กลยุทธ์ตาม §8

### การแบ่งหน้าที่และความเข้ากันได้

เลือก **typed frames ขั้นต่ำ + รายการ dialogue acts** เทียบกับ Intent เดียวซึ่งทำข้อมูล Acknowledgement กับ Request ในข้อความเดียวหาย และ full parse tree ซึ่งเพิ่มภาระขอบคำและการจัดการความกำกวมก่อนเห็นประโยชน์ กรอบที่เสนอแยกผู้ทำ เวลา คำปฏิเสธและแหล่งคำพูดได้ในคู่เทียบที่ระบุ พร้อมบอกส่วนที่ยังไม่ทราบ รองรับการเพิ่ม grammar families เมื่อได้ผลทดสอบ โดยแยกความรับผิดชอบเป็น validation/view, lexical lookup กับ clause grammar, candidate guards และ resolution, response planning และ surface selection จำนวนโมดูลเป็นผลจากการใช้งานจริง [ทางเลือก R1](thai-conversation-architecture-proposal.md#ทางเลือกทางสถาปัตยกรรม)

การตรวจรอบถัดไปเริ่มจาก API อ่านอย่างเดียวข้างเส้นทางเดิม การเชื่อมในอนาคตใช้ adapter สร้าง context ว่างใน generation ปัจจุบัน และคง NameFact กับ revision เดิม ใช้ context index แยกจาก NameFact revision การเปลี่ยน public API, generation, การบันทึก feedback หรือการเลือกเส้นทาง Terminal ต้องมี amendment ก่อน ผู้เรียกจะตรวจ version/Turn ID ก่อน commit ตามสัญญาเดิม และใช้เฉพาะคำถามหรือ variant ที่แสดงสำเร็จในการสร้าง context ของ Turn ถัดไป [Session contract](v0.1-name-memory-contract.md#atomic-transition-และ-lifecycle) · [Terminal contract](v0.1-session-terminal-integration.md#สัญญา-caller-และการเผยแพร่ผล)

## 2. Representation

ชุดค่าต่อไปนี้ปิดสำหรับ R2 เว้นแต่ระบุว่าเป็นรหัสจาก resource ค่าว่างของฟิลด์ optional ใช้ `None` หมายถึงไม่มีข้อวิเคราะห์สำหรับฟิลด์นั้น ส่วนผลที่ตั้งใจหาคำตอบแต่ยังหาไม่ได้ให้แทนด้วย Binding และเหตุ การอ่านที่กำกวมใช้ทางเลือกแยกกัน ไม่รวมค่าของผู้พูดคนละคนเข้าด้วยกัน

| Record | ฟิลด์และชุดค่าหลัก |
| --- | --- |
| `Segment` | `id`, `span` บน NFC, `kind` เป็น `ROOT, COORDINATE, EMBEDDED, QUOTE, CONDITION, CONSEQUENT`, `parent_id?` และ `attribution?` อ้างผู้ส่งคำพูดตามหลักฐาน อนุประโยคฝังอาจซ้อนในช่วงแม่ พี่น้องห้ามซ้อนใน segmentation เดียวกัน |
| `DialogueAct` | `function`, `segment_id`, `frame_id?`, `target?` เป็น Binding, `goal` และ `evidence` ค่า function คือ `GREET, REQUEST_INFO, REQUEST_ACTION, STATE, ANSWER, AFFIRM, DENY, ACKNOWLEDGE, CLARIFY, CORRECT, APOLOGIZE, THANK, SHARE, SWITCH_TOPIC, CLOSE` |
| `goal` ของ Act | `CONTACT` สำหรับ GREET/CLOSE, `GET_INFO` สำหรับ REQUEST_INFO, `GET_ACTION` สำหรับ REQUEST_ACTION, `INFORM` สำหรับ STATE/ANSWER/AFFIRM/DENY, `SOCIAL` สำหรับ ACKNOWLEDGE/APOLOGIZE/THANK/SHARE, `REPAIR` สำหรับ CLARIFY/CORRECT, `MANAGE_TOPIC` สำหรับ SWITCH_TOPIC ส่วน `topic?` เป็น Binding ของเรื่องที่คุยและไม่ใช้แทน goal หรือ Legacy Intent |
| `Frame` | `id, segment_id, predicate, arguments, polarity?, mode, aspect?, time?, source, negates?, requested_role?` ใช้ predicate ID จาก resource เช่น `DO_ACTIVITY, CAPABILITY, EAT, NAME, SEND, ATTACH, STORE, COLOR, DELETE, REQUEST, REPORT, WIN, LOSE, PASS_EXAM, MISS, FEEL` เพิ่มได้เมื่ออนุมัติ grammar family |
| `Argument` | role ∈ `ACTOR, EXPERIENCER, THEME, OWNER, RECIPIENT, CONTENT, VALUE, QUANTITY, LOCATION` และ Binding หรือค่าผิวจาก NFC พร้อม evidence `requested_role` ระบุช่องที่ถาม เช่น `THEME` ใน «ทำไร» ช่องค่าคำถามที่ผู้ใช้ขอให้ตอบไม่ใช่ missing context ปริมาณเก็บ number+unit เท่าที่ระบุได้ |
| `polarity, negates` | `POSITIVE` เมื่อกรอบแสดงรูปบวกครบ, `NEGATIVE` เมื่อมีปฏิเสธใน scope หรือ `None` เมื่อหลักฐานไม่พอ `NEGATIVE` ต้องชี้ frame ID ที่ถูกปฏิเสธและมี cue span คำปฏิเสธของแม่ไม่กระจายไปลูกโดยปริยาย และ POSITIVE ในคำถามหรือกรอบฝังไม่ยืนยันข้อเท็จจริง |
| `mode, aspect, time, source` | mode ∈ `ASSERTED, QUESTIONED, REQUESTED, DESIRED, INTENDED, HYPOTHETICAL, POSSIBLE` เป็นท่าทีต่อข้อความ ไม่รับรองข้อเท็จจริง aspect ∈ `COMPLETED, ONGOING, NOT_YET` time ∈ `PAST, PRESENT, FUTURE` พร้อมช่วงของคำบอกเวลา หรือ `None` เมื่อไม่ระบุ ใช้ `DIRECT, REPORTED, QUOTED` สำหรับ source คำอ้างใช้ segment attribution หรือคง unresolved |
| `Binding` | `status, targets, reason, evidence` ใช้ `RESOLVED` เมื่อมี target ที่เลือกได้หนึ่งตัวพร้อมเหตุ `EXPLICIT_TARGET, GRAMMATICAL_ROLE` หรือ `CONTEXT_MATCH` ใช้ `AMBIGUOUS/MULTIPLE_TARGETS` เมื่อมี target ที่ผ่านข้อกำหนดอย่างน้อยสองตัวและไม่มีหลักฐานแยก ใช้ `UNRESOLVED` เมื่อยังผูกไม่ได้และ targets ว่าง แยก `MISSING_TARGET, INCOMPATIBLE_TARGET, CONTEXT_EXPIRED, TOPIC_CHANGED, EXPLICIT_SUBJECT` ตามปัญหา |
| `Target` | ประเภท `PERSON, OBJECT, EVENT, PROPOSITION, TOPIC, ACT` มี ID กับ origin บทบาทบุคคล ∈ `SPEAKER, ADDRESSEE, THIRD_PARTY` อิงผู้พูดของ segment ชื่อที่เป็น theme คนละข้อมูลกับเจ้าของชื่อ ตัวอ้างแบบละคำบันทึก `ELLIPSIS` พร้อมหลักฐานกรอบใกล้เคียงหรือ Turn ผู้ตั้งกรอบ โดยไม่มี zero-width span |
| `Affect` | `kind?` ∈ `JOY, SADNESS, DISAPPOINTMENT, BOREDOM, TIREDNESS, CONFUSION, FRUSTRATION`, `basis` ∈ `EXPLICIT, INFERRED`, `frame_id, experiencer, evidence` ใช้ polarity, source, modality และเวลาใน frame เดียวกัน Mixed expressions ใช้หลาย records |

`Analysis.issues` ใช้ `EMPTY_INPUT, FORMAT_ONLY, UNSUPPORTED_FORM, UNCOVERED_SEGMENT, MISSING_TARGET, MULTIPLE_TARGETS, CONTEXT_EXPIRED, TOPIC_CHANGED, INCOMPATIBLE_TARGET, EXPLICIT_SUBJECT, AMBIGUOUS_PARSE, OUT_OF_SCOPE` พร้อม segment หรือ evidence เมื่อมี Lexical ID, rule ID และ topic/entity ID มีความหมายอยู่ใน resource revision หรือ context ของคำขอนั้น การใช้แนวคิด functional segments กับ dependences อิงงาน ISO เพื่อออกแบบ และยังไม่มีการประเมิน conformance [R1 เรื่อง Dialogue Acts](thai-conversation-linguistics.md#ไวยากรณ์-ความหมาย-และหน้าที่การสื่อสาร)

## 3. Evidence กับมุมมองอักขระ

1. **Raw input** คือ built-in `str` ตามที่รับจริง **Validated input** คือสตริงเดียวกันหลังผ่าน `validate_input()` ไม่มีการแทนหรือทิ้งอักขระก่อนตรวจ
2. **NFC matching text** ใช้ `NFC(raw.strip())` และ routing เดิม ช่วงหลักฐานใหม่เป็น `[start,end)` แบบ Unicode code points โดยกำกับ `RAW` หรือ `NFC` ทุกครั้ง ทุกช่วงต้องอยู่ภายในความยาวของ view และมีความยาวมากกว่าศูนย์
3. **Lexical alternatives** ใช้ label กับ NFC span เดิม เช่น `WH_THING` จาก «อารัย» พร้อม `form_id` และ `transform_id?` การรู้ว่ารูปคำมี canonical label ไม่สร้างสตริงอีกมุมมองหรือ offset ใหม่ ค่าของ payload ใช้ slice ของ NFC ตามสัญญาเดิม เก็บช่วงมีขอบชัดเพื่ออธิบาย variant และไม่ยุบเสียงทั้งข้อความ
4. **Raw projection รุ่นแรก** หาก `NFC(trimmed) == trimmed` ให้บวกจำนวน code points ที่ถูก trim ซ้ายและตรวจ slice เท่ากันก่อนให้ `raw_span` หาก normalization เปลี่ยนทั้งลำดับหรือความยาว ให้ `raw_span=None` สำหรับหลักฐานที่มาจาก NFC แม้บางช่วงอาจเท่ากัน Evidence ที่เกิดโดยตรงจาก raw validation ยังใช้พิกัด RAW การเพิ่ม mapping แบบกลุ่มที่พิสูจน์ normalization boundary ได้ต้องอนุมัติคู่เทียบแยก

`Evidence(kind, origin, span?, raw_span?, rule_id?, form_id?, transform_id?)` ใช้ kind ∈ `LEXEME, BOUNDARY, SCOPE, EXPLICIT_ROLE, ELLIPSIS, BINDING, CONTEXT_ORIGIN` หลักฐานข้อความปัจจุบันใช้ `origin=CURRENT` และอ้าง span หรือเหตุที่ไม่มีตำแหน่ง Context evidence ใช้ origin ของ Turn เดิมตาม §6 และ span ของ Turn นั้นเมื่อมี ห้ามนำไป slice Turn ปัจจุบัน ช่วงจาก context ต้องผ่านการตรวจกับความยาว view ต้นทางที่ fixture ระบุ จุดที่ไม่มีข้อมูลตรวจให้เก็บเพียง origin Result เก็บ offsets และ IDs เป็นหลัก ข้อมูลที่ต้องใช้สร้างคำตอบส่งผ่านค่าที่อนุญาตต่อคำขอและซ่อนจาก repr เริ่มต้น

เมื่อการแก้คำผิด การลากเสียง หรือหลายการแบ่งคำทำให้ต่าง semantic scope ให้คง competing candidates หรือถามกลับ คำใน quote, ชื่อ และ ID ผู้ใช้ใช้ขอบเขตตาม context ของ lexical slot ไม่ผ่าน typo repair, script folding หรือ repeated-character repair เพื่อสร้าง NameFact [Validator](../thai_ai/validation.py) · [Normalization](../thai_ai/normalization.py) · [Unicode 16.0 UAX #15 §1.4](https://www.unicode.org/reports/tr15/tr15-56.html#Concatenation)

## 4. Lexical classes และไวยากรณ์

Resource ระบุ `class_id, form_id, surface, slots, variant_kind` และ `boundary_policy` ใช้ variant_kind `EXACT, COLLOQUIAL, TYPO, ELONGATED` แต่ละ form ผ่าน boundary policy ของ class/slot ที่ระบุใน resource ก่อนจับคู่ หน่วยที่ตรงได้หลาย class คงเป็น hypotheses จนผ่านกรอบ ไม่มีการตัดคำด้วย ASCII space หรือเลือก longest match ทั้งข้อความอย่างเดียว ช่องว่างอย่างเดียวใช้ประกอบการแบ่งเมื่อสองฝั่งตั้ง clause ได้ เครื่องหมายจบประโยค `!` หรือ `?` นอก quote เป็นหลักฐานเพิ่มสำหรับแบ่งส่วนที่อีกฝั่งยังอยู่นอกกรอบ เมื่อฝั่งถัดไปตั้ง clause ได้และไม่มีเงื่อนไข, attribution หรือ slot ที่ค้างข้ามเครื่องหมาย คง evidence ของการแบ่งและรายงานส่วนที่วิเคราะห์ไม่ได้

| Class และตัวอย่าง | ช่องที่ใช้ร่วมกันและข้อกำกับ |
| --- | --- |
| Participant และ relation · ผม, ฉัน, คุณ, เขา, เพื่อน | ผู้พูด/ผู้ฟังอิง segment attribution `เพื่อนผม` ให้บุคคลที่สามที่สัมพันธ์กับผู้พูด `ผม` ในคำอ้างอิงผู้พูดในคำอ้าง |
| Question word · อะไร, ไร, อารัย, ใคร | ใช้หลัง predicate หรือในช่องคำถามที่มีหลักฐาน `ไร` ใน «ไรฝุ่น» ไม่เป็น WH ที่ผูกกับกิจกรรม |
| Predicate · ทำ, กิน, แนบ, ส่ง, ชื่อ, ลบ | ระบุ frame/roles ที่ใช้ร่วมกับคำถาม คำช่วย หรือขอบคำอ้าง ตาม family ของ predicate |
| Negation, Aspect, Modal · ไม่, ไม่ได้, ยัง, แล้ว, ได้, อยาก, จะ, คง | `ได้` หลังช่องกรรมของ «ทำ…ได้» เป็น capability ส่วน `ยังไม่ได้` หน้ากริยาเป็นสถานะยังไม่เกิด ใช้ตำแหน่งและขอบระบุ negation scope |
| Particles และรูปภาษา · ครับ, ค่ะ, คับ, ใช่ไหม, ป่าว, ดีคับ, หวัดดี, ลากเสียง | คำท้ายต้องอยู่ในช่องที่รองรับ `คับ` ใน «เสื้อคับ» ไม่ใช่คำลงท้ายของคำทัก รูปลากเสียงให้เป็น variant ในช่องที่อนุมัติ เช่นท้ายคำทักและคำแสดงอารมณ์ |
| Connective และ Attributor · แต่, ถ้า, ว่า, ขอบคำพูด | คงสองกรอบเมื่อแต่ละฝั่งตั้ง clause ได้ `ถ้า` กำกับเงื่อนไขและผล `ว่า` กับ reporting predicate เปิด attribution quote กินขอบถึงตัวปิดที่เข้าคู่ |
| เวลา · เมื่อวาน, ตอนนี้, พรุ่งนี้ | กำกับ frame ที่คำปรากฏ ไม่อ่านเวลาจากเครื่องและไม่ข้ามคำเชื่อมไปผูกอีกกรอบโดยปริยาย |
| Affect และ social cues · เศร้า, ดีใจ, เสียใจ, เหนื่อย, ขอบคุณ, ขอโทษ, ใช่, ไม่ใช่ | คำบอกอารมณ์ต้องผ่าน owner, polarity และ modality `ใช่ไหม` เปิดคำถามยืนยัน ส่วน `ใช่` หรือ `ไม่ใช่` ลำพังต้องหา proposition |

Grammar families ใช้ slot restrictions, clause type และ guard ร่วมกัน ชุดแรกกำหนด ID สำหรับ trace ดังนี้

- `greet.form`, `social.ack` และ `topic.switch` อ่าน functional segment ที่มีขอบชัดจาก cue และชนิดคำตาม resource รูปย่อ «ดี» ต้องประกอบกับคำลงท้ายที่อนุญาตในกรอบทัก ส่วน `จ้าา` เป็น variant ในช่องท้าย ไม่ใช้กฎลบตัวซ้ำกับทุก lexeme
- `ask.activity`, `ask.capability`, `ask.confirm` อ่านคำถามจากแกนและตำแหน่ง modal รูป `VERB + WH` กับ `VERB + WH + ได้` ส่งคนละ frame และ `X + ใช่ไหม` ทำให้ X อยู่ใน QUESTIONED scope คำถามกิจกรรม/ความสามารถและ `EAT + ยัง` ใน root ที่ถามคู่สนทนาโดยตรงและไม่มีเจ้าของอื่น ให้ ADDRESSEE จากกรอบคำถามพร้อม ELLIPSIS evidence กฎนี้ใช้เฉพาะกรอบที่ระบุและไม่ยกไปให้คำบอก «กินแล้ว»
- `event.aspect`, `event.scoped` และ `name.statement` ประกอบ owner/role กับคำช่วยและเวลา `NEG + request + complement` ปฏิเสธการขอ ส่วน `request + NEG + complement` กำหนด action เชิงลบที่ถูกขอ สรรพนามบุรุษหนึ่งใน quote ที่มีผู้กล่าวชัดอ้างผู้กล่าวใน quote ส่วน indirect report ที่ยังขาดหลักฐานว่าใช้มุมของใครคง owner unresolved
- `act.short_answer`, `ref.followup`, `affect.state` และ `social.share` เก็บ scope และ cue ปัจจุบันเพื่ออ่านคำตอบสั้น ตัวอ้าง เหตุการณ์ที่เล่า และคำแสดงอารมณ์

เมื่อไม่มีขอบที่พิสูจน์ได้ระหว่างสองหน่วย ให้เก็บ candidate ของ parse แต่ละทางที่ valid ตามช่วง ไม่แยกภายใน quoted payload แม้มีจุลภาคหรือ marker ในหลักฐานนั้น Quote ที่เปิดแล้วปิดไม่ครบให้ส่วนที่ต้องพึ่ง quote scope เป็น `AMBIGUOUS_PARSE` และกันการอ่านข้ามขอบตรงนั้น การเลือกจากหลาย clause อาศัยหน้าที่และ scope ไม่บีบให้เหลือ Intent เดียว

## 5. Candidates และการตัดสิน

Candidate มี `id, rule_id, scope, interpretation, evidence, preconditions, context_requirements, ambiguity, access, disposition, reason` โดย scope อ้าง segment IDs, interpretation รวม Acts, Frames, Bindings, Affect และ topic เมื่อเกี่ยวข้อง requirement ระบุชนิด target, role, freshness หรือคำตอบที่รออยู่ `ambiguity` อ้างกลุ่มแข่งขันเมื่อมี ID ของ candidate ต้องมาจาก rule, ช่วงและข้อมูลการอ่านที่คงที่ตาม resource revision `access` ใช้ `READ_CONTEXT` เมื่อมีการใช้ prior Act, target หรือ fact ที่ผ่าน guard ใช้ `NONE` ในกรณีอ่านจาก Turn ปัจจุบัน หรือใช้เพียง metadata เพื่อรายงานว่าบริบทใช้ไม่ได้ ทุก Analysis มี `write_authorized=False` และไม่มี state delta

1. สร้าง candidate จาก lexemes และกรอบที่รับหน่วยได้ ตรวจ spans, ownership, scope ของ quote/negation, preconditions ท้องถิ่น, origin/gen และสิทธิ์อ่านก่อนให้เข้าคัดเลือก แม้มี candidate เดียว กรอบที่ฝ่าข้อกำหนดใช้ `REJECTED` กับเหตุ `SCOPE_BLOCKED, OUT_OF_SCOPE, INVALID_OWNER, UNLICENSED_VARIANT` ตามจุดที่ผิด การไม่มีบริบทอาจคง Act และ binding ที่ unresolved ได้ ถ้า Act เองมีหลักฐานใน Turn
2. คง acts ที่เข้ากันได้จากต่างช่วง หรือหน้าที่คนละระดับในช่วงเดียวเมื่อ schema ระบุได้ เช่น ข้อมูลเหตุการณ์กับแรงสื่อสารทางสังคม ส่วน candidates ที่เสนอคนละหน้าที่ให้ช่วงเดียวหรือ actor/polarity/target ที่ขัดกันเป็นกลุ่มแข่งขัน กรอบคำถามที่มี marker ครบ เช่น `VERB + WH + ได้` ครองช่วงของกิจกรรมทั่วไปซึ่งไม่อธิบาย `ได้`
3. ภายในกลุ่ม ใช้หลักฐานชัดใน Turn ก่อนการอ้างที่ผูกได้ และการอ้างที่ผูกได้ก่อนกรอบที่ยังไม่ผูก ให้กรอบที่เฉพาะกว่าชนะเมื่อเป็น specialization ที่ resource ประกาศและอธิบาย marker เพิ่มได้ ตรวจผลตามลำดับนี้โดยไม่ใช้ค่าความน่าจะเป็น ห้ามใช้จำนวนคำ ความยาว raw หรือ ID ตัดสินความหมายต่างกัน ถ้าหลักฐานยังแยกไม่ได้ให้ `COMPETING` และ `AMBIGUOUS_PARSE` หรือ `MULTIPLE_TARGETS` ตามชนิด
4. เมื่อความหมาย, scope, target และสิทธิ์เท่ากัน รวม evidence และเลือก ID ต่ำสุดเป็นตัวแทน กำกับผล `SELECTED/MATCHED`, `REJECTED` พร้อม guard reason, `SUPERSEDED` พร้อม `EVIDENCE_PRECEDENCE` หรือ `MORE_SPECIFIC`, `COMPETING` พร้อม `AMBIGUOUS_PARSE` หรือ `MULTIPLE_TARGETS`, หรือ `EQUIVALENT/SAME_READING` เก็บ ID ผู้ชนะเมื่อมี เรียงผลตามตำแหน่งเริ่ม NFC, ตำแหน่งจบ, rule ID และ semantic key แบบคงที่ก่อนคืนผล

การอ่าน «ผมชื่อเมฆ» ทำให้มี frame NAME และ owner ที่อ้างได้เท่านั้น เส้นทางเดิมเป็นผู้ตัดสินสิทธิ์เขียนด้วยกรอบที่อนุมัติและ commit check ของ Caller รูปที่จับได้ผ่าน lexical alternative, คำปฏิเสธ, คำถาม, ชื่อเพื่อน, การสมมติหรืออ้างผู้อื่นไม่มีการอนุญาตเขียนจาก analyzer โดยเฉพาะ `ใช่` คง read-only แม้ผูกกับคำถามเรื่องชื่อ

## 6. Context แบบอ่านอย่างเดียว

เลือก **structured snapshot** จากผู้เรียกแทน bounded recent-turn text สำหรับ R2 เพราะ type/role, provenance และอายุของเป้าหมายตรวจได้โดยไม่ต้องอ่าน transcript ซ้ำ Bounded history มีประโยชน์ต่อการประเมินภายหลังหรือเป็นแหล่งสร้าง snapshot ที่แยกหน้าที่ ไม่ส่ง raw history หรือผล Feedback เข้า API นี้

`AnalysisContext(stamp, previous_act?, topic?, pending_question?, referents, facts)` มี `stamp=(session_id,generation,index,turn_id)` ของคำขอ และ origin ของแต่ละรายการ `(session_id,generation,index,turn_id,source,topic_id?)` ทุก origin ต้องอยู่ session/generation เดียวกันและ index น้อยกว่าคำขอ ชนิด source คือ `USER` หรือ `PUBLISHED_ASSISTANT` ID เป็น ASCII `[A-Za-z0-9_-]{1,64}` และ generation/index เป็น nonnegative built-in int ไม่รับ bool หรือ ID ของ Turn ปัจจุบันเป็น origin ถ้าข้อมูล index เดียวกันมีหลายรายการจาก Turn เดียวกันให้ใช้ turn_id เดียวกัน

`previous_act` เก็บ act, frame/predicate ที่รองรับและ origin `topic` เก็บ ID กับ origin `PendingQuestion` มาจากคำตอบที่เผยแพร่ มี answer_shape `YES_NO, ACTIVITY_STATUS, CHOICE, OPEN` กับ target proposition/event หรือชุดตัวเลือกตามชนิด `Referent` มี `id, kind, role?, label?, origin` โดย label ใช้สำหรับคำถามกลับในหัวข้อที่ผู้เรียกอนุญาต `Fact` มี `target_id, predicate, value, origin` และต้องชี้ referent ที่มีอยู่ เช่น COLOR ของ Object ที่อ้างตรงกัน ตรวจชนิด record ความไม่ซ้ำและความสัมพันธ์ของ ID ก่อนอ่านข้อมูล Context ของ R2 ใช้ fixtures และไม่มีโปรไฟล์อารมณ์

| ขั้น | ผลที่กำหนด |
| --- | --- |
| ขอบเขตที่ใช้งานได้ | อายุเริ่มต้นของ previous act, topic, pending question และ referents คือ `current.index - origin.index == 1` index จำลอง Turn สนทนาที่รับได้ `CONTENT` หนึ่งครั้งต่อข้อความ ระบบเมื่อเชื่อมจริงจะไม่นับคำสั่ง, empty/format-only, validation/processing failure เป็น Turn คำถาม pending ต้องเป็นของผู้ช่วยที่เผยแพร่แล้ว |
| อายุของ facts | ใช้ fact ใน fixture เฉพาะเมื่อ target ID และ topic scope ตรง referent ที่ยังใช้งานได้ และเป็น proposition ที่ caller ให้สิทธิ์อ่าน เช่นข้อมูลสี NameFact เดิมใช้ผ่าน Session API เดิม อายุของ referent ไม่เท่ากับอายุข้อมูลที่บันทึกแล้ว |
| เปลี่ยนเรื่องหรือมี subject ใหม่ | `SWITCH_TOPIC` ที่ปรากฏชัดปิดการสืบทอด topic เดิมทุก segment หลัง marker ถ้าข้อความมี subject ใหม่ ให้หยุดการสืบทอดเฉพาะ slot/segment ที่ระบุใหม่ ช่องอื่นยังต้องผ่านชนิดและอายุ การตอบ pending แล้วเสร็จมีผลต่อการหมดอายุใน caller ในอนาคต |
| คัด antecedent | ใช้ target ที่ระบุใน Turn ก่อน ตรวจชนิด, role, topic และ scope กับ context ที่ใช้งานได้ แล้วให้ผล resolve เมื่อเหลือหนึ่ง ถ้ามีสองค่าที่เข้าได้เท่ากันคืน AMBIGUOUS และ target IDs ทั้งสอง รายการใน fixture สลับได้โดยผลไม่เปลี่ยน |
| ไม่มีเป้าหมายที่ใช้ได้ | คืน UNRESOLVED และเหตุ `MISSING_TARGET, INCOMPATIBLE_TARGET, CONTEXT_EXPIRED, TOPIC_CHANGED` ตามต้นเหตุที่ตรวจพบ ใช้ `TOPIC_CHANGED` ก่อน `CONTEXT_EXPIRED` เมื่อพบทั้งสอง และค่าเหล่านี้ก่อนปัญหาชนิดเมื่อตัวอ้างเก่าถูกตัดไป คำยืนยันลอยใช้ได้เฉพาะ pending `YES_NO` ส่วน «ยัง» ใช้ `ACTIVITY_STATUS` ที่มี event เป้าหมาย |

### ตัวอย่างผลต่างในข้อความเดียวกัน

| ข้อความ | Context ที่เพียงพอ | เมื่อขาดหรือแข่งขัน |
| --- | --- | --- |
| «ใช่» | `AFFIRM` ผูก proposition ของ `YES_NO` และ READ_CONTEXT | `AFFIRM/UNRESOLVED` เมื่อว่างหรือเป็น `CHOICE` ขอชี้แจงและงดเขียน |
| «ยัง» | `ANSWER`, event จากคำถามสถานะ, aspect `NOT_YET`, polarity `NEGATIVE` | คง Act กับค่า `NOT_YET` แต่ target unresolved และขอระบุกิจกรรม |
| «อันนั้นสีอะไร» | `REQUEST_INFO`, frame COLOR ผูก Object หนึ่งตัว และใช้ fact สีถ้าผู้เรียกให้ | สอง Object ให้ AMBIGUOUS และถามว่าชิ้นใด ถ้าเปลี่ยนเรื่องให้ UNRESOLVED โดยไม่อ่านสีเดิม |
| «แล้วคุณล่ะ» | `REQUEST_INFO` แบบ ELLIPSIS รับ predicate/topic จาก act ที่มีชนิดรองรับและสลับ subject เป็นผู้ฟัง | ถ้าหัวข้อไม่บอกว่าถามคุณสมบัติใด ให้ UNRESOLVED และถามเรื่องที่หมายถึง |

## 7. Social และ emotional interpretation

การเล่าเหตุการณ์ใช้ SHARE เมื่อมีหลักฐานของการแบ่งปัน เช่น ประสบการณ์ของผู้พูดพร้อมผลหรือการประเมินของผู้พูด การกล่าวข้อเท็จจริงธรรมดาใช้ STATE ตามกรอบ อนุญาตให้ bare affect clause ที่ตามเหตุการณ์ทันทีใช้อ้างผู้พูดของเหตุการณ์ใน Turn เดียวกันเมื่อมี actor เดียวที่ระบุชัดและไม่มี quote, condition หรือ subject change เช่น «ผมสอบผ่านแล้ว ดีใจจัง» เก็บ ELLIPSIS evidence ทั้งสองช่วง

แยก APOLOGIZE, THANK และ ACKNOWLEDGE ออกจากการยืนยัน proposition เช่น «ไม่เป็นไร» หลังคำขอโทษเป็น ACKNOWLEDGE และหลังข้อเสนอช่วยเป็น DENY ที่ปฏิเสธข้อเสนอ ทั้งสองเก็บ target ของ act เมื่อมี หากไม่มี act ก่อนหน้าที่เข้ากรอบให้คงสอง candidates โดยไม่เลือกหน้าที่เดียว คำถามที่แฝงหน้าที่ทางสังคมคง REQUEST_INFO และเพิ่มหน้าที่ได้เมื่อ clause หรือ cue สนับสนุน

`EXPLICIT` ต้องมีคำบอกอารมณ์ใน scope ที่ชี้ได้ ระบุ experiencer เป็น Binding จากประธาน, attribution หรือบริบทที่อนุญาต «เศร้า» เดี่ยวมี owner unresolved ส่วน «เพื่อนเศร้า» มี third party «ไม่เศร้า» ให้ negative ใน frame FEEL และ «ถ้าแพ้คงเศร้า» ให้ hypothetical consequence พร้อม marker ของความเป็นไปได้ ไม่ถือว่าเกิดอารมณ์แล้ว เวลาอดีต ปัจจุบันและอนาคตใช้คำบอกแยกจาก aspect และคำอ้างเก็บ source รายการหลายอารมณ์ใช้ scope แยกกัน

`INFERRED` ใช้เป็น qualifier ที่ยังไม่ระบุ kind เมื่อ cues หลายส่วนชี้ท่าทีแต่ขัดกัน เช่น คำชม + เหตุไม่พึงประสงค์ + emoji ในประโยคเดียว ไม่ตั้ง owner หรือสถานะจิตใจจาก keyword, emoji, เสียงลาก หรือคำประชดเดี่ยว ๆ อาจตอบรับเหตุการณ์ที่ระบุหรือถามแบบเป็นกลาง กรณีอ้างอารมณ์ของผู้อื่นและการแสดงอารมณ์ในอดีตใช้การตอบรับตามผู้พูดและเวลาที่ตรวจได้ [งานวิจัยและคู่เทียบ R1](thai-conversation-linguistics.md#การรับเรื่องเล่า-อารมณ์-และน้ำเสียง)

## 8. สัญญากลยุทธ์ตอบ

`ResponsePlan(strategy, target?, allowed_content, constraints, reason, secondary_acts, variant_id?)` ใช้ Analysis กับ `Answer(predicate, target_id?, requested_role?, content, evidence?)` ซึ่งเป็นความสามารถหรือ fact ที่ caller อนุญาต โดยต้องตรงหัวข้อ ช่องที่ถาม และ target ห้ามเดาข้อมูลโลกจากการรู้ intent เลือก `primary` ตามงานหลักที่ระบุชัดตามลำดับ คำขอเปลี่ยนเรื่องที่มีคำถามใหม่ → คำถาม/คำขอใน clause หลัก → การแก้หรือคำตอบของ pending → social response ใช้เฉพาะ act ของผู้พูดระดับบนหรือ consequent ที่เป็นคำถาม/คำขอจริง ส่วน quoted/embedded facts อาจเป็นเนื้อหาที่กล่าวถึง หากคำถามที่ใช้ร่วมกันไม่ได้มี priority เท่ากันให้ขอผู้ใช้เลือก เก็บ GREET/THANK/APOLOGIZE ที่เข้ากันเป็น secondary acts โดยไม่บังคับทวนทุกส่วน

| Strategy | Preconditions และ constraints |
| --- | --- |
| `DIRECT_ANSWER` | เข้าใจคำถามและมีคำตอบที่อนุญาต ให้เนื้อหาที่ตรงกับ target กรณี AFFIRM/ANSWER ที่ผูกได้อนุญาต `SOCIAL_ACK` เพื่อรับผล ไม่ต้องถามคำถามเดิมซ้ำ |
| `SOCIAL_ACK` | คำทัก คำลา คำขอบคุณ คำขอโทษ การปฏิเสธข้อเสนอ เหตุการณ์ที่เล่า หรืออารมณ์กล่าวถึงบุคคลอื่น ตอบรับเฉพาะส่วนที่สื่อ ห้ามอ้างว่าช่วยสำเร็จถ้าหลักฐานมีเพียงคำถาม |
| `CONGRATULATE` | มีหลักฐานความสำเร็จของผู้พูดแบบ asserted/direct และเกิดแล้ว คำสมมติและคำอ้างไม่ผ่านเงื่อนไข |
| `EMPATHETIC_ACK` | มี explicit affect เชิงลบของผู้พูดใน asserted, direct, positive polarity และไม่มีคำบอกว่าเกิดในอดีตหรืออนาคต ตอบตามที่ผู้ใช้ระบุโดยไม่วินิจฉัยหรืออ้างว่ารู้สภาพจิตใจ |
| `RELEVANT_FOLLOW_UP` | มีเหตุการณ์หรือปัญหาชัดและมีช่องที่คำถามหนึ่งข้อช่วยต่อบทสนทนาตามเป้าหมาย ใช้ถามเมื่อผู้ใช้เปิดประเด็นให้ช่วยหรือระบุความสับสนต่อขั้นตอน คำลา การปฏิเสธ และคำขอที่ตอบครบไม่เพิ่มคำถามโดยปริยาย |
| `CONTEXT_CLARIFY` / `REFERENCE_CLARIFY` | ขาด proposition, activity หรือหน้าที่หลักที่ชี้ได้ให้ถามเฉพาะช่องนั้น กรณี referent ขาดหรือชนกันให้ถามชนิดหรือสองตัวเลือกที่อนุญาต งดทวนค่าชื่อหรือ fact เก่าที่หมด context |
| `CAPABILITY_LIMIT` | เข้าใจคำขอและ target แต่ขอบเขตที่อนุญาตไม่มีคำตอบ แจ้งข้อจำกัดตามประเภทที่ถามและชวนทางเลือกที่ทำได้เมื่อมี |
| `UNRESOLVED_FALLBACK` | ไม่พบกรอบที่ใช้ได้หรือมีเพียง input ว่าง/format-only ใช้ reason เช่น `UNSUPPORTED_FORM` หรือ input-kind reason เพื่อให้คำตอบเหมาะกับกรณี |

ลำดับกลยุทธ์สำหรับคำถามคือ ขอ resolve เฉพาะจุดก่อน → ตอบตรงเมื่อมีคำตอบ → แจ้งข้อจำกัด สำหรับ social statement ให้ congrats หรือ empathy เมื่อผ่าน guards จากนั้น follow-up เมื่อมีเหตุให้ถาม มิฉะนั้นรับเรื่องตามหลักฐาน เมื่อมีผลแข่งขันที่แยกได้ด้วยคำถามหนึ่งข้อ ให้ CONTEXT_CLARIFY หรือ REFERENCE_CLARIFY แม้ไม่มี candidate ที่เลือกได้ `reason` ใช้ชื่อ issue สำหรับคำถามชี้แจง/fallback หรือ `SUPPORTED_ANSWER, VALID_SOCIAL_ACT, GROUNDED_ACHIEVEMENT, GROUNDED_AFFECT, RELEVANT_OPEN_SLOT, MISSING_CAPABILITY` ตามหลักฐานที่เลือกกลยุทธ์ การขาดคำตอบเป็นสถานะของ planner

Surface ใช้กลุ่ม variant ภายใต้ strategy, semantic constraints และระดับภาษาที่เข้ากัน ก่อนทดสอบซ้ำให้ตรึง catalog ID และ recent variant IDs เรียงเก่าไปใหม่จาก fixtures เมื่อมีหลาย variant ที่เทียบเท่ากัน เลี่ยงตัวล่าสุดก่อน เลือกตัวที่ไม่ปรากฏใน **สูงสุดสามคำตอบที่เผยแพร่ล่าสุด** ถ้าใช้ครบแล้วเลือกตัวที่ปรากฏล่าสุดนานที่สุด และใช้ ID น้อยสุดตามลำดับ lexicographic เมื่อยังเสมอ คำขอให้ตอบเดิมที่ชี้คำตอบได้และกลุ่มที่เหลือเพียงตัวเดียวใช้ตัวซ้ำได้ Trace เก็บ strategy, variant, เหตุ `FIRST_ELIGIBLE, AVOID_RECENT, LEAST_RECENT, EXACT_REPEAT_REQUEST` และ IDs ของตัวเลือกที่ผ่านเงื่อนไข หากไม่มี variant ที่ผ่าน ให้คง plan โดย `variant_id=None` เพื่อให้ caller จัดการการแสดงผล ข้อเสนอนี้กำหนดบน fixtures โดย production ยังไม่เพิ่มประวัติการตอบ

## 9. ขอบเขต PyBot และจุดตรวจรับ

ตรวจซ้ำซอร์สผ่าน HTTPS เฉพาะหกไฟล์ที่ pin `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ค่า SHA-256 ตรงรายการ R1 ทั้งหก อ่านเป็นข้อมูลโดยไม่ Execute ใช้การตัดสินต่อไปนี้ [Source inventory](pybot-conversational-mechanisms.md#ที่มาซอร์สและวิธีตรวจซ้ำ)

| ขอบเขตที่ตรวจ | การตัดสินของ R2 |
| --- | --- |
| `understand()` ลอง reading อื่นเมื่อไม่พบทางไปต่อ และ observer ของ intent คงชนิดคำถามไว้ใช้ Turn ถัดไป | **ADAPT** เก็บ lexical alternatives และ answer shape แบบ typed ใช้ guards จากกรอบภาษาไทยและส่งหลักฐานกลับไปยังรูปข้อความต้นทาง [Understanding](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/__init__.py#L1657-L1673) · [Intent observer](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/intent.py#L27-L43) |
| Resolver หยุด inherit เมื่อข้อความตั้ง subject เอง | **ADAPT** ตรวจ role, topic และ origin ก่อนอ่าน entity และเก็บผลได้หลายทางเมื่อกำกวม [Reference resolution](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py#L433-L486) |
| Observer ใช้ mutable State และตัวเลือกเดี่ยวข้าม arbiter ซึ่งมี post-selection checks | **KEEP_OWN_DESIGN** ใช้ immutable input, คืน trace และตรวจ guards ก่อนเลือกทุกทาง **REJECT** mutation และการใช้ candidate แรกเมื่อการตรวจพัง [Runtime](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/runtime.py#L56-L104) · [Arbiter](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py#L204-L226) |
| Composer กรองบางปัญหาบริบทและหลีกเลี่ยงรูปเดิมก่อนเลือกด้วย seed ส่วน arbiter คงคำตอบเดิมไว้เมื่อทางใหม่เป็นเพียงคำรับทั่วไป | **ADAPT** ให้ความเหมาะสมมาก่อนความหลากหลายและใช้ IDs ในหน้าต่างจำกัด **REJECT** seed จากข้อความและใช้จำนวนคำเป็นตัวแทนคำตอบที่มีสาระ [Composition](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/__init__.py#L310-L355) · [Repetition guard](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py#L305-L335) |

Owner ตรวจรับก่อน R3 เรื่องความหมายของผลและระดับที่บังคับใน Test-first, context อายุหนึ่ง Turn และการตัดบริบทเมื่อเปลี่ยนหัวข้อ, raw projection แบบ conservative, และหน้าต่าง variant สามคำตอบ เกณฑ์ context จำกัดการอ่านเรื่องค้างก่อนมีผลวัด ส่วนหน้าต่าง variant ใช้ทดลองลดการซ้ำระยะสั้นและเก็บเฉพาะ ID ทั้งสองปรับผ่าน amendment ตามหลักฐาน งานที่ยังสำรวจ ได้แก่ irony, ภาษาถิ่น, Romanized Thai, quote ซ้อน, การแก้ segmentation กำกวม และการประเมินมนุษย์ เกณฑ์ประสิทธิภาพกับหน่วยความจำต้องวัดเมื่อมี implementation [Test-first specification](thai-linguistic-analysis-test-spec.md)
