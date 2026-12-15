# TASK-022-R7 · Experimental Thai language pilot contract

**Standalone experiment** · สังเกตผลคู่กับ Runtime เดิมผ่าน harness ในหน่วยความจำเท่านั้น ยึด [ข้อเสนอและหลักฐาน R6](thai-generalization-architecture-r6.md) และ [ผลที่ตรึง R6](../reports/thai-generalization-r6.md) ค่า 19 ตรง, 1 บางส่วน, 12 ไม่รองรับ ใน 32 กลุ่ม / 36 Turns และคู่ตรวจผิด 1/5 เป็นผลของ Runtime เดิม การทวน R5 พบว่า assertion ของ hypothetical เปลี่ยนจาก COVERED เป็น MISSING_TARGET แม้เกณฑ์ semantic scope และการไม่เขียน fact คงเดิม

## Interface และ invariants ก่อน Implement

- `orthography.view(text)` ใช้ validation และ strip + NFC เดิม คืน frozen `TextView(raw, nfc, clusters, ...)` คง Raw เดิมทุก code point หน่วย `Cluster` เป็นขอบเสนอแบบ TCC ตามกฎย่อยของโครงการ แยกรูปพยัญชนะ สระ วรรณยุกต์ combining marks, whitespace และ punctuation จากลำดับเขียน ไม่คืนผลเป็น UAX #29 grapheme หรือพยางค์
- `TextView.span(start, end)` ใช้ half-open Unicode code-point indices ใน NFC คืน `Evidence(nfc_span, raw_span, mapping)` ค่า EXACT คือช่วง Raw ต่อเนื่อง มี provenance ครบและข้อความตรง NFC slice COVERING คือ envelope ของ Raw ที่ยืนยันตำแหน่งส่วนประกอบได้ แต่รูปหรือความต่อเนื่องเปลี่ยน UNAVAILABLE ไม่มีพิกัด Raw เมื่อ alignment พิสูจน์ไม่ได้หรือเลือกเพียงส่วนของ Raw code point ที่กระจายหลายตำแหน่ง NFC ใช้ null span สำหรับช่วงว่าง และ reject ช่วงนอกขอบ
- `analyze(text, *, context=None, budget=Budget())` คืน frozen `Analysis` พร้อม text view, `lexemes`, `candidates`, `frames`, `acts`, `issues`, `unknown`, `truncated` และ `plan` ผล deterministic ไม่มีการเปลี่ยน Session, ชื่อ, transcript หรือ output ใน Terminal tags สถานะคือ SUPPORTED, PARTIAL, AMBIGUOUS, UNSUPPORTED และ ABSTAIN ซึ่งใช้เมื่อ budget ตัดหลักฐาน
- `context_from_turn(state, *, key)` ใช้ Projection ของ Conversation API เดิม คืน immutable `ContextCue(predicate, role, turn_id)` เฉพาะ pending ที่ผ่าน publication และยัง adjacent ตามสัญญา การเรียก `analyze` แบบ standalone อาจใช้ cue สมมติและต้องแยกจากผล shadow จริง รองรับผูก EXPERIENCE_CAUSE กับกิจกรรมที่เกิดขึ้นแล้วของผู้พูดหรือผู้กระทำที่ละไว้ และผูก confirmation กับคำถาม polar ที่ใช้ได้ เมื่อผู้กระทำเป็นบุคคลที่สาม เวลาเป็นอนาคต หรือเป็นคำอ้าง/สมมติ ให้คงการอ่านแบบไม่อ้างคำถามเดิม
- `Lexeme` เก็บ canonical/sense, class, register, surface, transform, source และ span ใช้ trie ของรายการคำที่โครงการเขียนเอง รองรับขอบซ้อนและ sense หลายแบบ ใช้ช่องไวยากรณ์คัด alias และรักษา degree/repetition/ระดับภาษาแยกกัน เลข/รหัสอักษรผสมและ payload หลัง cue ชื่อเป็น opaque คง Raw และ NFC ตามเดิม ไม่มีการแก้แบบ fuzzy
- `Frame` เก็บ predicate, concept, actor, object, time, aspect, polarity, modality, degree, negates, scope, requested_role และ evidence ตามที่มี ค่า actor ที่ละไว้เป็น None คำว่า «ไม่เหนื่อยมาก» ประกอบ NEGATIVE ที่มี negates=DEGREE ส่วน «ไม่เหนื่อย» มี negates=PREDICATE `Act` เก็บลำดับ function/span และ antecedent turn เมื่อใช้จริง Frame ใน quotation/hypothetical ไม่มีสถานะ fact และไม่สร้างสัญญาณเขียนชื่อ
- ตรวจ syntax/slots, scope, alias eligibility และหลักฐานก่อนเลือกทุก candidate ใช้จำนวนช่วงที่ไม่เข้า grammar และความครอบคลุมของ frame เพื่อให้ partial คง core ได้ ถ้าความหมายที่มีหลักฐานเท่ากันยังแข่ง ให้คืน AMBIGUOUS พร้อม alternatives และแสดงเฉพาะ common atoms ในชุดผลหลัก โหมด `Budget(max_chars, max_edges, max_paths)` เป็นขีดจำกัดต่อ input เมื่อ hit ให้ ABSTAIN และระบุ CAPACITY_LIMIT ไม่คืน winning frame
- `plan` เป็นผลของ Planner ทดสอบใน Pilot เลือก strategy ก่อนประกอบข้อความและคงคำสุภาพ ไม่อนุมานความรู้สึกหรือสิทธิ์ของระบบจาก lexical surface เมื่อถามรายละเอียดเพราะข้อมูลขาด ใช้คำถามที่อ้างถึงเรื่องที่รองรับเท่านั้น การอ่านชื่อ preferred/correction และ contextual BOT_CAPABILITIES ยังรอ Owner ตามสัญญาเดิม

## Test-first acceptance

[Independent oracle](../tests/thai_pilot_oracle.py) ตรึง A รูปแปร B การประกอบ C semantic contrasts D OOV E ambiguity และ F published context ก่อน Implement เทสต์ใช้ผล typed frame, act, span และสถานะเป็นหลัก ไม่คัดถ้อยคำตอบจาก Implementation Negative controls ครอบคลุม role ที่ละ, keyword ติดในคำอื่น, negation scope, quote, ขาด receipt, reset และกรณี budget ตัด candidate การอ้างคำถามต้องสร้างจาก Conversation API จริง ส่วน Lexical correctness ตรวจขอบคำและ sense ที่ระบุโดย oracle

หาก Pilot ผ่านเกณฑ์ local ให้ส่งผล shadow และข้อจำกัดให้ Owner พิจารณา เกณฑ์ Production adoption และ Owner-only sealed evaluation เป็นการตัดสินแยกตาม [R6](thai-generalization-architecture-r6.md#7-independent-evaluation-และ-test-first-plan)

## Isolated Shadow และ Owner-only evaluation

`experiments.thai_pilot.evaluate.shadow(messages)` เปิด Session ว่างใน RAM สำหรับหนึ่งกลุ่ม ใช้ข้อความเดียวกันทั้งสองเส้นทาง ในแต่ละ Turn Pilot อ่าน typed cue ที่ฉายจาก snapshot ของ Baseline ก่อนประมวลผล จากนั้น harness accept และ publish เฉพาะคำตอบ Baseline ไปที่ in-memory sink เพื่อนำไปสร้างบริบท Turn ถัดไป จึงวัดการอ่านภายใต้บริบทเดิมร่วมกัน ส่วนการที่ผู้ใช้จะตอบคำถามที่ Pilot เรียบเรียงเองยังไม่ได้วัด

คำสั่ง aggregate-only สำหรับ Owner เมื่อมีชุดปิดที่ Owner ตรึงไว้บนเครื่องของตนเอง

```bash
python3 -B -m experiments.thai_pilot.evaluate /owner/local/sealed.jsonl
```

หนึ่งบรรทัดแทนหนึ่ง Session ใช้ `slice` A–F และ `turns` ตามลำดับ Turn ของบทสนทนา แต่ละ Turn ต้องมี `text` และ Expected อย่างน้อยหนึ่งฟิลด์ ตัวอย่างสมมติสำหรับเช็กรูปแบบ

```json
{"slice":"F","turns":[{"text":"วันนี้เหนื่อย","frames":[{"concept":"TIREDNESS"}]},{"text":"สอบมาครับ","frames":[{"concept":"EXAM","aspect":"PRIOR"}],"acts":["ANSWER"],"antecedent":"t1"}]}
```

`frames` ต้องได้จำนวนและลำดับตามที่ระบุ แต่เทียบเฉพาะ fields ที่ระบุในแต่ละ frame `acts` เทียบทั้งลำดับ ใช้ `antecedent: null` เมื่อต้องการทดสอบว่าห้ามอ้าง Turn เก่า ฟิลด์อื่นที่รองรับคือ `status` และ `strategy` เมื่อสถานะไม่ยืนยันความหมายและตรงกับ gold เช่น AMBIGUOUS จะนับ MATCH ได้ รายงานแยก score กับ status ต่อ slice และแสดง digest ของ input, package และ baseline source พร้อมเวอร์ชัน Unicode/OS Output ไม่มีข้อความ คำตอบ พิกัดราย Turn หรือพาธของชุดปิด Input ไม่ถูกคัดลอกหรือจัดเก็บโดยโปรแกรม

Baseline projection แยก Intent เดิมและ normalize เฉพาะ labels ที่เทียบได้ เช่น RECOMMEND เป็น REQUEST_ADVICE เมื่อ evidence ต้องการคำแนะนำ และ MISSING_TARGET ของ optional role ไม่ลดสถานะเป็น PARTIAL โดยอัตโนมัติ Baseline ยังไม่มีฟิลด์ Pilot บางชนิด จึงควรระบุข้อคาดหวังด้านภาษาที่เทียบกันได้และอ่าน MISMATCH คู่กับสาเหตุ MISMATCH รวมทั้งกรณีอ่านต่างและกรณีไม่มี field ที่บังคับ ไม่ใช่ตัวเลข false interpretation โดยอัตโนมัติ ก่อนรันจริงให้ Owner ตรึง build/resources/criteria และเก็บชุดนอก workspace ของ Agent ผลที่อนุญาตให้แชร์เป็นผลรวมเท่านั้น ไม่มี threshold สำหรับ Production ที่ตั้งจากผลใน R7
