# กลไกการเข้าใจบทสนทนาใน PyBot

TASK-021-R1 · วิเคราะห์ซอร์สตาม revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` · ข้อเสนอสำหรับ R2 รอ Owner Review

ตรวจเฉพาะเส้นทางจาก input จนถึง response ที่เกี่ยวกับการเข้าใจบทสนทนา การตอบทางสังคม และการตัดสินใจ ข้อความในคอลัมน์หลักฐานสรุปสิ่งที่อ่านจากซอร์ส ตัวอย่างไทยและความเสี่ยงเป็นข้ออนุมานสำหรับโครงการ ใช้ผลตรวจ Repository จาก TASK-017 และผลการประเมิน Thai AI จาก TASK-020 เป็นฐาน ทั้งสองระบบมีสัญญาและขอบเขตต่างกัน [TASK-017](pybot-repository-architecture.md#4-การวิเคราะห์-subsystem-จาก-source) · [TASK-020-R4](v0.1-session-terminal-integration.md#ผลที่พบผ่าน-terminal-จริง)

## เส้นทางข้อมูลและผลของลำดับ

1. CLI แบบเปิดแชตส่งข้อความที่พิมพ์เข้า `runtime.turn` และใช้ dict ประจำวงสนทนา `/reset` เปลี่ยน dict และคืน seed ถ้าตั้งไว้ แบบ one-shot เริ่ม dict ใหม่ ส่วน pipe ใช้ dict เดิมต่อสตรีม `answer` จัดคำตอบให้เป็นบรรทัดเดียวและมีคำตอบเริ่มต้นเมื่อเกิด exception Verbose เปิดเผยชื่อโมดูลกับเวลา [CLI][cli] · [Reset][reset]
2. Runtime ค้นโมดูลตอนโหลด เรียง priority มากไปน้อยแล้วตามชื่อ เรียก `observe` บน State จริงก่อนสร้างคำตอบ ตัวอ่าน `understand` ที่ priority 10000 สร้าง reading ร่วม เสริม referent หรือกิจกรรมเมื่อเข้าเงื่อนไขและหา Turn ก่อนหน้าที่ข้อความชี้ถึง จากนั้น `intent` ที่ 9500 คำนวณรูปคำตอบที่ต้องการ ตัวเขียน fact อ่าน reading หลังสองขั้นนั้น [Runtime][runtime] · [Understanding observer][understand-hook] · [Intent observer][shape-hook] · [Memory observer][memory-hooks]
3. แต่ละ `respond` รับสำเนา dict ซึ่งแชร์ `turns` ส่ง candidate เป็นข้อความพร้อม module และ priority ผู้ชนะกำหนดสำเนาที่นำกลับมาใช้ หลังเลือกแล้ว `after` ทำงานบน State ร่วมและ Runtime เพิ่มข้อความผู้ใช้ คำตอบ และโมดูลลง history กรณี copy ไม่สำเร็จจะส่ง State จริงให้ responder ส่วนการข้าม exception ใน observer หรือ responder อาจคงการเปลี่ยนแปลงบางส่วนไว้ เช่น ถ้า `understand` ล้มก่อนเขียน reading ขั้นถัดไปมีทางอ่าน reading จาก Turn เดิม ถ้ามี candidate เดียว Runtime ใช้ทันทีโดยไม่ผ่าน post-selection guards ส่วน Arbiter ที่ล้มเหลวหรือคืนผลไม่ถูกต้องอาจลงเอยด้วย candidate แรก [การคัดลอก เลือกผล และ commit][runtime]
4. การตัดสินเริ่มจาก priority กลุ่มที่กระทบสูงมี precedence จากนั้นใช้เกณฑ์อย่างคำถามต่อเนื่อง การอ่านค่าที่ผู้ใช้ถามคืน การตอบเหตุผล และความเฉพาะของหัวข้อ Candidate ที่ได้คะแนนเท่ากันคง priority เดิม กฎบางตัวถาม predicate ของโมดูลเพิ่มหรือวิเคราะห์สิ่งที่คำตอบกล่าว การเลือกรอบท้ายตรวจการอ้างประวัติที่ไม่มีและคำตอบซ้ำ [ลำดับผู้สมัคร][vote] · [ตัวตัดสินความเหมาะสม][scoring] · [การประกาศสิทธิ์ตอบ][claim] · [การตรวจคำตอบรอบท้าย][reply-guard]

สำหรับ Thai AI การตีความใช้หลักฐานของ Turn ปัจจุบันและ snapshot ที่ตรวจ version แล้ว แยก interpretation, response plan และ State proposal เพื่อให้ trace ได้ว่าเกณฑ์ใดเลือกหรือกันผล ใช้สัญญา immutable ของ Session และ commit guard ของ Terminal ต่อไป **KEEP_OWN_DESIGN** การเปลี่ยน facts แยกจากการจัดถ้อยคำและการเลือก candidate **REJECT** dynamic import เพื่อแก้ลำดับเฉพาะกรณี, การให้โมดูลเขียน State จริงขณะเสนอคำตอบ และการข้ามข้อผิดพลาดจนใช้หลักฐานเก่า [Session Contract](v0.1-name-memory-contract.md#atomic-transition-และ-lifecycle) · [Terminal Contract](v0.1-session-terminal-integration.md#สัญญา-caller-และการเผยแพร่ผล)

## การตีความและบริบท

| กลไก | สิ่งที่อ่านพบและเงื่อนไข | การตัดสินสำหรับภาษาไทย |
| --- | --- | --- |
| Normalization และ lexicon | `normalise` แยก `text`, `clean`, `words`, `plain`, `norm`, `clauses` และ `fixes` ใช้ตำแหน่งก่อน–หลังเลือกการแก้ตัวสะกด เช่น กันช่องชื่อบางกรอบจากการแก้คำภายหลัง prepass `_unaccent` ใช้ NFKD แล้วเอาอักขระที่มี combining class ออกทุก script `understand` ลองคำที่ออกเสียงใกล้กันเมื่อการอ่านแรกไม่พบทางไปต่อและจะเก็บทางเลือกเมื่อมีผลอ่าน คู่คำใน `fixes` ไม่มี raw offsets ประกอบ [มุมมองข้อความ][views] · [การตัดเครื่องหมาย][unaccent] · [การอ่านซ้ำแบบมีเงื่อนไข][interpret] | **ADAPT** ใช้ lexical hypotheses ตาม slot และเก็บช่วงดิบพร้อมเหตุผล ตัวแก้คำถามสะกดผิดต้องผ่านกรอบก่อน **REJECT** ลบ combining marks ซึ่งลบวรรณยุกต์ไทยได้ และนำ matching view มาเขียนชื่อ หลีกเลี่ยงขยาย «ไร» ทุกตำแหน่ง เช่น «ไรฝุ่น» |
| Token และ entity | เครื่องอ่านสิ่งอ้างถึงใช้คำเครือญาติแบบมี possessive, capitalized runs, คำชื่อสถานที่, เครื่องหมายคร่อมชื่อเรื่อง และเงื่อนไขเชิงตำแหน่ง ค่าที่คืนเป็น text/type/ตำแหน่ง token หรือค่าที่หาได้จาก matching view เงื่อนไขช่วยแยกชื่อสถานที่จากชื่อคนบางบริบท [การอ่านชื่อ คน สถานที่ และสิ่งของ][entities] | **INVESTIGATE** ใช้กรอบเช่น «เพื่อนผมชื่อ…», «ที่…», «อัน/เรื่อง…» เพื่อให้หลักฐานแก่ type และเจ้าของ ใช้ candidate หลายตัวเมื่อขอบคำยังไม่ชัด **REJECT** ตัดสินชื่อไทยจาก capital letter, word count หรือ token index ของข้อความที่ดัดแปลง |
| Clause, utterance kind และ intent | แบ่ง clause จากวรรคตอนและ discourse marker เมื่อรูปถัดไปตั้ง clause ได้ จากนั้นใช้รูปถาม คำลงท้ายยืนยัน และชนิดคำขอ แยกสถานการณ์ที่เล่ากับสิ่งที่ถาม การอ่านคำสุภาพตามด้วยเรื่องใหม่อาจเลือกเรื่องหลังมาแทน reading เดิม `classify` ใช้ kind และ intent หลักคู่กับ flags เช่น `asks_back` [ขอบ clause][syntax] · [การจำแนก][classifier] · [คำสุภาพกับประเด็นตาม][courtesy] · [ส่วนตั้งเรื่องและสิ่งที่ถาม][semantic] | **ADAPT** วิเคราะห์กรอบระดับ clause พร้อม scope ของการปฏิเสธ คำอ้าง เวลา และคำถาม **KEEP_OWN_DESIGN** เก็บหลาย act กับหลักฐานของแต่ละช่วงโดยคง Legacy Intent เดิม คู่ «กินยัง» / «กินแล้ว» ควรเปลี่ยน act และเวลาที่อ้าง ส่วน «ขอบคุณ แล้วเมื่อไหร่» ต้องเก็บทั้งคำขอบคุณและคำถาม |
| Intent inference และชนิดคำตอบ | `fit.wants` ให้ความสำคัญกับชนิดคำถามที่ระบุเอง ก่อนอ่านคำนิยามหรือสืบทอดจากคำถามก่อนหน้า `clause.shape` ใช้ clause ที่ถามปรับ shape เมื่อผลเดิมไม่ชัด และนำไปให้ `what_it_asks` ปรับเฉพาะบางกรอบ `intent_wants` ถูกเขียนทุก Turn รวมค่าไม่มี shape การเลือก view ก็มีผล เช่น การวิเคราะห์ตำแหน่งหัว/ท้ายอ่านบรรทัดครั้งเดียว [ชนิดที่ผู้ใช้ต้องการ][wants] · [Clause shape][clause] · [การเลือก view][shape] · [อายุของ shape][shape-hook] | **ADAPT** แยก ask target, answer shape และ dialogue act แสดงเหตุผลเมื่อสืบทอดหรือยกเลิก shape «แล้วทำไรได้» มีคำถามความสามารถของตัวเอง «แล้วอันนั้นล่ะ» ต้องหา referent กับคำถามก่อนหน้าที่ใช้ได้ **REJECT** ใช้ shape เดิมอนุมัติการแก้ fact |
| Topic และ reference | Reading แยก own topic จาก inherited topic และเก็บคำที่หนุนคะแนน เมื่อ Turn ล่าสุดยังไม่มีสิ่งที่อ้างได้อาจมองย้อนหลังเป็นช่วง หรือใช้ข้อความต้นทางของ topic ที่เคยบันทึก `_recent_topic` เลือกหลักฐานคะแนนสูงก่อน และกรณีคะแนนเท่ากันเลือกข้อความก่อนหน้าในกลุ่ม `resolve` ให้ค่าสิ่งอ้างแก่ pronoun ตามตำแหน่งและหยุดสืบทอดเมื่อประโยคตั้งหัวเรื่องเอง บางเส้นทางเติมกิจกรรมหรือ referent ใน reading โดยใช้เงื่อนไขว่าคำถามหลังเติมหา knowledge entry ได้ [หัวข้อและน้ำหนัก][topic-cues] · [การสืบทอด][own-context] · [ช่วงย้อนหลังและหัวข้อเดิม][topic-age] · [Pronoun guards][pronoun-guard] · [Reference resolution][references] · [การเติมสิ่งหรือกิจกรรม][filling] · [กิจกรรมที่อาศัย topic][advice-filling] | **ADAPT** ขอบเขตตาม topic และหลักฐาน ref จาก Turn ที่ commit แล้ว **INVESTIGATE** การละประธานหรือกรรมโดยใช้ชนิดของ slot และ pending question อายุสั้น «ยัง» ต้องผูกกับกิจกรรมที่ถามได้จริง เมื่อพูดถึงหลายสิ่งหรือ topic เปลี่ยนให้ถามกลับ **REJECT** ให้การหา entry เจอเป็นหลักฐานยืนยัน referent เพราะจะเอนเข้าหาสิ่งที่ระบบมีคำตอบ |
| Recall และ fact extraction | Explicit look-back cue ใช้คำเนื้อหาเทียบ History ทั้งชุดแล้วคืนข้อความที่เข้ากลุ่มได้ถึงสามรายการจึงมีต้นทุนตามขนาด history ตัวสกัดแยกข้อมูลผู้พูดกับบุคคลอื่น และ allow กรอบรายงานว่าตนเคยพูดบางรูปให้สกัดซ้ำ ข้อความหลาย clause มีเส้นทางรวม facts แต่ข้ามชื่อจาก clause ย่อย Memory observer คงข้อมูลก่อนรู้ผู้ชนะ และ `after` มีทางเก็บการแก้รายละเอียดของ topic ตามกฎร่วม [Recall][recap] · [ขอบ fact และคำอ้าง][facts] · [เส้นทางเขียน][memory-flow] · [การแก้ topic][memory-hooks] | **KEEP_OWN_DESIGN** คำอ้าง คำถาม สมมติฐาน และคำตอบรับลอย ๆ ไม่มีสิทธิ์เขียนชื่อ **ADAPT** เก็บชนิดเจ้าของ ผู้กล่าว เวลา และ Turn/span ของหลักฐานก่อนพิจารณาสิทธิ์เขียน **DEFER** การเพิ่ม facts นอกขอบเขต Name Memory และการค้น transcript |
| ข้อจำกัดด้าน State และ Privacy | `remember` จำกัดความยาวค่าบางชนิดแต่เก็บ log ที่มีข้อความต้นทางและ Turn `forget` ลบค่าปัจจุบันโดยคง log ในบางเส้นทาง และ Runtime เพิ่ม raw text กับคำตอบตลอด Session ในส่วนที่อ่าน มี cache ระดับ module ที่ผูก identity ของ dict กับข้อความล่าสุด จำกัดขนาดด้วยการล้างตามจำนวนรายการ การเปลี่ยน dict จาก CLI ไม่มีคำสั่งล้าง cache นั้น [การเก็บและถอน][memory-keeping] · [Runtime history][runtime] · [Cache][module-cache] · [Reset][reset] | **REJECT** transcript อัตโนมัติและ cache ที่มีข้อความส่วนตัวข้าม Session **KEEP_OWN_DESIGN** ใช้ State เฉพาะวัตถุประสงค์และแยกจาก Feedback เพิ่มได้เมื่อมี lifecycle กับเพดานข้อมูลที่วัดได้ |

## การตอบสนองทางสังคมและการเลือกถ้อยคำ

| กลไก | สิ่งที่อ่านพบและเงื่อนไข | การตัดสินสำหรับภาษาไทย |
| --- | --- | --- |
| อารมณ์ เจ้าของ และเหตุการณ์ | `emotion_of` แยกสำนวน คำปฏิเสธ คำบอกสภาพของสิ่งของ และรูปคำที่ใช้กับผู้พูดได้เท่านั้น `classify` ส่ง emotion, polarity และ state owner แยกกัน ตัวเลือก fallback ตรวจคำบอกเป้าหมาย «เกือบ» เวลา และผู้ที่ได้รับผลก่อนเลือกโทน ตัวอ่านข่าวสั้นกันคำถาม คำอ้าง และเงื่อนไขบางกรอบ และใช้คำถามต่อเมื่อความสำเร็จอยู่ในอดีต [Emotion][mood] · [Utterance reading][classifier] · [Fallback mood][fallback-mood] · [ข่าวสั้น][news] · [เวลาและคำยินดี][past-good-news] | **ADAPT** ตอบรับตามสิ่งที่ผู้ใช้บอกและแยกเจ้าของอารมณ์ «ดีใจที่สอบผ่าน» กับ «เพื่อนดีใจเพราะสอบผ่าน» ใช้คนละ referent «ถ้าสอบผ่านคงดีใจ» ยังไม่เกิดเหตุการณ์ แยกการสื่ออารมณ์ชัดเจนจากการอนุมาน **DEFER** sarcasm และอารมณ์โดยนัยจนมีกรณีโต้แย้งที่ดี |
| การตอบรับ ปฏิเสธ และอารมณ์ขัน | Reaction pool ตรวจว่าเป็นปฏิกิริยาล้วนและมี Turn ก่อนหน้า Agreement พิจารณาข่าวก่อนหน้าเพื่อตัดโทน `no_advice` เสนอท่าทีรับฟังเมื่อทั้งข้อความเข้ากรอบ และยกสิทธิ์ให้ข้อความที่มีคำถามของตัวเองหรือเงื่อนไขเฉพาะ ตัวเลือกมุกแยกคำขอเล่ามุกจากคำรายงานหรือการพูดว่าบางสิ่งเป็นเรื่องตลก [Reaction][agreement] · [เส้นทางตอบ][social-flow] · [ขอบเขตไม่ขอคำแนะนำ][no-advice] · [Humour][humour] | **ADAPT** ใช้ adjacency pair กับ act ก่อนหน้าและขอบเขต เช่น «ไม่เป็นไร» หลังคำขอโทษเทียบกับหลังข้อเสนอช่วย เมื่อมีทั้งปฏิเสธและขอเรื่องอื่น ให้รับรู้ทั้งสองส่วน **DEFER** การสร้างมุกหรือการตอบด้วยการประชด |
| Tone และการใช้ชื่อ | Chat เลือกกลุ่มถ้อยคำตามว่ากำลังเปิดแชตหรือคุยอยู่ โทนของเรื่องก่อนหน้า และเวลาของเหตุการณ์ ตัดคำที่อ้างว่าเคยช่วยเมื่อคำตอบก่อนหน้าเป็นเพียงคำถาม Knowledge responder อาจเพิ่มคำทักพร้อมชื่อที่เพิ่งอยู่ใน fact log หน้าคำตอบสาระหลัก เงื่อนไขเรื่องชื่ออาศัยข้อมูลที่บันทึกใน Turn นั้น รวมถึงการตรวจตัวอักษรและการปรับตัวพิมพ์ที่ใช้กับภาษาอังกฤษ [Tone และคำขอบคุณ][register] · [การใช้ fact ประจำ Turn][personal] · [เส้นทาง Knowledge][specialist] | **ADAPT** เลือก register คงความเป็นธรรมชาติและตอบสาระหลัก ใช้คำทักเป็นส่วนเสริม **KEEP_OWN_DESIGN** ใช้ชื่อ canonical เมื่อหน้าที่ของคำตอบต้องใช้และแหล่งที่มาผ่าน contract กำหนดกรณีใช้ชื่อให้ชัด คำตอบรับใช้ถ้อยคำที่ไม่อ้างว่าระบบมีชีวิต ความรู้สึก หรือประสบการณ์ส่วนตัว |
| Repetition | `compose.pick` กันคำถามสั้นที่อ้างเรื่องที่ไม่ปรากฏเมื่อมีตัวเลือกอื่น จากนั้นหลีกเลี่ยงคำตอบล่าสุดและชอบรูปที่ยังไม่ใช้ โดยเปรียบเทียบรูปที่แทนคำบอกบุคคลด้วยสัญลักษณ์ ตำแหน่งที่บันทึกเมื่อใช้แล้วคือครั้งแรกจาก `setdefault` การคัดเลือกหลังใช้ครบจึงจัดลำดับตามครั้งแรกที่เคยใช้ ส่วนตัวเลือก fallback ใช้ห้าคำตอบล่าสุดแล้วถอยมาหลีกเลี่ยงคำตอบล่าสุดเมื่อกลุ่มเล็ก ทั้งสองใช้ seed ตามลำดับ Turn และข้อความด้วยเงื่อนไขของแต่ละตัวเลือก ผู้ตัดสินรอบท้ายข้ามคำตอบซ้ำของคำถามอื่นเมื่อมี candidate ที่ให้สาระ และอนุญาตตอบซ้ำเมื่อผู้ใช้ถามเดิมหรือไม่มีตัวเลือกที่เหมาะกว่า [การทำให้รูปเทียบกันได้][variation] · [Pool selection][pick] · [หน้าต่าง fallback][fallback-pick] · [กฎก่อนส่งคำตอบ][reply-guard] · [ยกเว้นคำถามเดิม][repeat-exempt] | **ADAPT** คัด response strategy ด้วยความหมายก่อน แล้วใช้ประวัติ strategy/variant ID แบบจำกัดขนาดเพื่อลดการซ้ำ tie-break ทำซ้ำได้ตาม snapshot เดิม **REJECT** นับจำนวนคำหรือจำนวน variant เป็นคุณภาพ ภาษาไทยไม่แบ่งคำด้วยช่องว่างเหมือน heuristic นี้ ทดสอบกรณีกลุ่มทางเลือกหมดและคำขอให้พูดซ้ำอย่างตั้งใจ |
| Clarification และ fallback | กรอบหนึ่งถามกลับว่าเป็นใครเมื่อข้อความเปิดอ้างบุคคลไม่ระบุ อีกกรอบเสนอคำตอบตามชนิดที่ผู้ใช้ต้องการเมื่อ composer กับ fallback responder ต่างจะคืน placeholder ตรวจข้อความจากการลองเรียก responder บนสำเนา Composer อ่าน reading เดิมถ้ามี และใช้ลำดับ early return สำหรับชนิดต่าง ๆ ก่อนเลือกกลุ่มอารมณ์หรือคำตอบทั่วไป มี State ของ composer เองและบาง note ของ Chat เขียนหลังเลือก [ถามถึงบุคคล][follow-up] · [ถามเฉพาะข้อมูลที่ขาด][shape-reply] · [เส้นทาง fallback][fallback-greet] · [สถานะ composer][fallback-route] · [ท้ายสาย fallback][fallback-floor] · [State หลังตอบ][after] | **ADAPT** แยกหลักฐานไม่พอ คนหรือสิ่งที่อ้างไม่ชัด และคำถามที่เข้าใจแต่ยังตอบไม่ได้ อธิบายข้อจำกัดตามประเภทและถามเฉพาะจุดที่ต้องการข้อมูล **REJECT** เรียก responder อื่นเพื่อทายความหมายจากถ้อยคำสุดท้าย ให้ candidate ประกาศ reason และข้อกำหนดบริบทเป็นข้อมูลที่ตรวจได้ |

กรณีที่ควรนำไปกำหนด Expected Results ใน R2 คือ Turn เดียวกันหลังคำถาม yes/no กับหลังการเล่าเรื่อง, pronoun หลังเปลี่ยนหัวข้อหรือหลัง Reset, คำยินดีที่มีเหตุการณ์ในอดีตหรือในคำอ้าง, คำขอบคุณเมื่อระบบเพิ่งถามกลับ และการจงใจขอคำตอบเดิม หลังรู้ผลที่คาดให้ตรวจทั้ง interpretation, แหล่งที่มาของ context, การไม่มีสิทธิ์เขียน fact, reason ของ strategy และผลของการคัดถ้อยคำ แยกจากตัวเลขความหลากหลาย

## ที่มาซอร์สและวิธีตรวจซ้ำ

อ่าน bytes จาก `https://raw.githubusercontent.com/huggingface/pybot/<revision>/<path>` ผ่าน HTTPS ตรวจ SHA-256 ของ response body และ AST/บรรทัดจริงสำหรับไฟล์ Python ด้านล่าง เทียบ SHA-256 ทุกไฟล์ที่อ่านช่วงบรรทัดกับผล index การอ้างอิงใช้บรรทัดฐานหนึ่งของซอร์ส ไม่มี source snapshot ใน Repository โครงการ การประเมินครั้งนี้เป็น static analysis ของเส้นทางที่ระบุ ความแม่นยำ End-to-end, RAM, latency, ความเข้ากันข้ามระบบ และคุณภาพถ้อยคำของ PyBot ยัง `BEHAVIOR_NOT_TESTED` [Revision](https://github.com/huggingface/pybot/commit/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e) · [ข้อจำกัดหลักฐานเดิม](pybot-repository-architecture.md#11-ข้อจำกัดและวิธีตรวจซ้ำ)

```text
5c8635547a8c8811cd5f0229e5e18234cbf355685d58fcd3f569bc742d9842e2  bot/compose/__init__.py
9ed8e382a16592a32a9151cbc35d0c7f75c72365973aad00c11c70a9488b6b85  bot/compose/clause.py
e69b1267296e6909d014369e514015617e011fff14ec70de82f5efc68dcd15fd  bot/compose/fallback_chain.py
5637ecad4592e063063a3dedc454bef2bdd74ebae06e0eb2275ac2b41a26a5ef  bot/compose/fit.py
b6ce82a9b29ef95084e7a0cd1e37c3ddb276408ce4f9ff61cf8e9c4b0400694d  bot/compose/what_it_asks.py
b17dcd4da4c6b005d16c5e40ff3c8e54b33986de86609a5bdab1186fad4dc8dc  bot/memory/__init__.py
ff62a1a3cd3cdd70f8e100021947b1b5ef0aa9ebf3d46931b1aea2376229deac  bot/memory/facts.py
735dd93c25806ba882d536b1221b411caf8e7b39096fd5311468518caa6c9b57  bot/memory/recall.py
b75e8bf248b2ea588dc7337469a2ad2c2ca8a173819a76e77e28fd8ecc011b2a  bot/memory/topics.py
5855df00a57eaac006e2b493371f45c6794e7870ee646077448fcafd43a074f6  bot/modules/a_question_about_somebody.py
5ff2e426774f2daeb862c40fda31ddbf61d9e21d57525eed485445e57faedb6c  bot/modules/answers.py
47dedb851fd091a90e249fbd82dc0f0bc84d1e14d312445b1fe46b9cc5805ef7  bot/modules/arbiter.py
d7c4029f125887f14e38967e69b7e399d50d3967f901e1a85c054b212bbf012b  bot/modules/chat.py
d2b1aab9cb9adf68a885e51db84a2b08203ddec6b84fd7a2cea957b73cefd171  bot/modules/greeting.py
31b80f00016b5f3be068c810a17c388db3936c69904f2d681d0a4fc3fd46d4bb  bot/modules/intent.py
981c66c436bc3c595abe232314a4b451698517f24f41f6ada2700bb52a595db4  bot/modules/memory_store.py
73b81aac3270601640e95a0ab8a2b92d3ff4f39cda04214d31916a1d31a69b5d  bot/modules/no_advice.py
c7421cf77defb5b2292feada11b1da0c93cced4a2ce9b983d92cff498abb0668  bot/modules/saving_followup.py
27fbdf04c579b094d99e664a151867d51f58af1c3d6d75ccb44a0653823907c2  bot/modules/the_shape_of_the_answer.py
59c9b443a0f06ccac9d262205ab80f64e105dd2fcb0779713ebcc7c0ebee2f50  bot/modules/understand.py
2b97af50f028856fdea64133c0c524cd6f10f0c875784ed9a331e3b8a1697b55  bot/runtime.py
7475074ff8330479a9afa68ec31af078e0900558f2fa7aa50a2f76010ae6c057  bot/understanding/__init__.py
019ba6d023245ced4488d6ed0c3129ba58fec22be9d454e9c6e3259591d080ba  bot/understanding/kinds.py
eb09c2364877c9c3efe26b07329a0d2a94f43f06adc704930e097622d6b51e22  bot/understanding/normalize.py
e27ecc89a75ab2fe57a58c479765701003e3d48d33e11e0a475229ed7b5402a9  bot/understanding/references.py
350be63124854339228b521c1aff7f4b1fd296bb9a89f09f98b1a05900a366b0  bot/understanding/topics.py
5915206eb7f0974c7d61157dab72d2376424e83d8216188ea171ed5771669dca  pybot.py
```

[cli]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/pybot.py#L59-L93
[reset]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/pybot.py#L113-L159
[runtime]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/runtime.py#L28-L116
[understand-hook]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/understand.py#L5-L28
[shape-hook]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/intent.py#L24-L43
[syntax]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L5826-L5850
[unaccent]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L6180-L6190
[views]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L6687-L6919
[classifier]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/kinds.py#L6065-L6294
[clause]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py#L52-L111
[wants]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/fit.py#L1513-L1622
[shape]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/what_it_asks.py#L57-L102
[interpret]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/__init__.py#L1557-L1673
[courtesy]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/__init__.py#L1891-L1911
[own-context]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/__init__.py#L1913-L2048
[semantic]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/__init__.py#L2271-L2375
[topic-age]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/__init__.py#L436-L537
[entities]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/topics.py#L3503-L3660
[topic-cues]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/topics.py#L3459-L3508
[references]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py#L433-L486
[pronoun-guard]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py#L170-L246
[filling]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/topics.py#L6959-L7020
[advice-filling]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/topics.py#L3389-L3418
[recap]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/recall.py#L670-L725
[memory-hooks]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/memory_store.py#L661-L703
[memory-flow]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/memory_store.py#L837-L992
[facts]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/facts.py#L10142-L10248
[memory-keeping]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/__init__.py#L509-L597
[module-cache]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/saving_followup.py#L91-L111
[vote]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py#L1014-L1120
[scoring]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py#L1534-L1630
[claim]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py#L2947-L3017
[reply-guard]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py#L204-L335
[repeat-exempt]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py#L5079-L5104
[mood]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/kinds.py#L2128-L2201
[agreement]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/chat.py#L666-L802
[social-flow]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/chat.py#L16177-L16198
[news]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/chat.py#L11685-L11917
[register]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/chat.py#L5517-L5595
[past-good-news]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/chat.py#L11194-L11239
[humour]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/chat.py#L13274-L13316
[after]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/chat.py#L6358-L6384
[no-advice]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/no_advice.py#L34-L65
[personal]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/__init__.py#L359-L424
[specialist]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/answers.py#L8486-L8511
[variation]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/__init__.py#L202-L204
[pick]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/__init__.py#L289-L355
[follow-up]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/a_question_about_somebody.py#L82-L126
[shape-reply]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/the_shape_of_the_answer.py#L52-L130
[fallback-greet]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/greeting.py#L235-L255
[fallback-pick]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/fallback_chain.py#L2133-L2158
[fallback-mood]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/fallback_chain.py#L1948-L2060
[fallback-route]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/fallback_chain.py#L2834-L3007
[fallback-floor]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/fallback_chain.py#L4830-L4891
