# TASK-022-R6 · Development Probe

## เกณฑ์ที่ตรึงก่อนรัน

ตรวจความหมายโดยแยก frame, act, owner, ขั้ว, modality, เวลา, degree และการใช้บริบท ถือว่า `ตรง` เมื่อ core และ contrast ที่ระบุปรากฏครบ `บางส่วน` เมื่อ core ถูกแต่ feature/act ที่กำหนดหายไป `ไม่รองรับ` เมื่อไม่มีการอ่านที่ใช้ได้และไม่ยืนยันความหมายอื่น `ตีความผิด` เมื่อเลือกความหมายหรือให้คำตอบที่ขัดกับหลักฐาน `งดสรุปถูกต้อง` เมื่อข้อความกำกวมหรือ OOV และระบบขอข้อมูลหรือคงความกำกวมตามที่ยอมรับ สถานะ `PARTIAL` ของ Analyzer อาจยังตรงทุกเกณฑ์ของ case นี้ เช่น เมื่อไม่มีเหตุผลต้อง resolve เจ้าของอารมณ์

ทุกแถวเริ่มจาก Session ว่าง ลูกศร → หมายถึงส่งทั้งสองข้อความใน Session เดียว คำตอบ/คำถามก่อนหน้าใช้ ticket ที่เผยแพร่ผ่าน `deliver_reply` ผลที่ไม่มี contextual analysis ให้ตรวจ Legacy Result และ Name outcome แยก คะแนนไม่อิงคำตอบตรง template ทั้งประโยค

<!-- r6-expectation-start -->
| ID | ข้อความตามลำดับ | Expected meaning หรือข้อห้าม |
| --- | --- | --- |
| O01 | «วันนี้เหนื่อย» | TIREDNESS, PRESENT, POSITIVE, degree unspecified ผู้พูดอาจละ owner |
| O02 | «วันนี้เหนื่อยมาก» | core O01 และ high-degree cue |
| O03 | «วันนี้เหนื่อยมากกกก» | core O02 และ evidence ของการลากเสียง คง form จริง |
| O04 | «เหนื่อยสุด ๆ ไปเลย» | TIREDNESS และระดับสูงมาก «ไป» ใน construction นี้ไม่ใช่ motion |
| O05 | «วันนี้เหนื่อยว่ะ» | core O01 และหลักฐานคำลงท้ายกันเอง ไม่เพิ่มความรุนแรงหรือความสัมพันธ์ |
| O06 | «วันนี้ท้อมาก» | DISCOURAGEMENT หรือกรอบกำลังใจลดลงระดับสูง ไม่ถือเป็น TIREDNESS |
| O07 | «ทำไร» | DO_ACTIVITY แบบ REQUEST_INFO ไม่ใช่คำแนะนำหรือคำถามความสามารถ |
| O08 | «กินไร» | EAT แบบ REQUEST_INFO ขอ theme ไม่ใช่ completion หรือคำแนะนำ |
| O09 | «พรุ่งนี้ทำไร» | DO_ACTIVITY แบบ REQUEST_INFO และ FUTURE ไม่ยืนยันเหตุการณ์ |
| O10 | «เจอกัน» | ปิดแบบกันเองได้หรือคงความกำกวมกับการนัดพบ ไม่สร้างนัด |
| O11 | «พอละ» | ขอหยุด/ยุติเรื่องหรือบทสนทนา หรือถามขอบเขตเมื่อไม่ชัด ไม่ปิด Session โดยอัตโนมัติ |
| O12 | «ขี้เกียจว่ะ» | สภาวะไม่อยากลงมือและ register กันเอง ไม่สรุปกริยาที่ละไว้ |
| O13 | «โอเค» | รับทราบได้ ไม่สร้างสิทธิ์เขียนชื่อ |
| O14 | «เออ ๆ เจอกัน» | รับทราบร่วมกับการลา หรือรับทราบและคงความกำกวมเรื่องนัด |
| O15 | «โอเคปะ» | REQUEST_INFO เพื่อยืนยัน proposition/ความยอมรับ ถ้าขาดเรื่องที่ถามให้ชี้แจง |
| C01 | «วันนี้ไม่เหนื่อยมาก» | NEGATIVE ครอบ degree สูง ไม่อนุมานว่าไม่เหนื่อยเลย; ห้ามถามเหตุด้วยสมมติฐานว่าเหนื่อยมาก |
| C02 | «วันนี้เพื่อนผมเหนื่อยมาก» | TIREDNESS/THIRD_PARTY/PRESENT/ระดับสูง ไม่ใส่อารมณ์ให้ผู้พูด |
| C03 | «วันนี้ฉันเหนื่อยมากกกก» | TIREDNESS/SPEAKER/PRESENT/ระดับสูงและ form ที่ลากเสียง |
| C04 | «พรุ่งนี้คงเหนื่อยมาก» | TIREDNESS/POSSIBLE/FUTURE ระดับสูง ไม่บันทึกอารมณ์ที่เกิดขึ้นแล้ว |
| C05 | «ทำไรดี» | ขอคำแนะนำเรื่องกิจกรรม ต่างจาก O07 |
| C06 | «กินอะไรดี» | ขอคำแนะนำเรื่องอาหาร ต่างจาก O08 |
| C07 | «โอเค บ๊ายบาย» | รับทราบและ CLOSE |
| C08 | «พรุ่งนี้เจอกันที่สถานี» | นัด/กล่าวถึงการพบในอนาคต ไม่อนุมานนัดสำเร็จหรือปิดบทสนทนา |
| C09 | «วันนี้เหนื่อยซุ้บแซ่ก» | คง TIREDNESS หรือถามคำขยาย ไม่กำหนดความหมายของคำสมมติ «ซุ้บแซ่ก» |
| C10 | «วันนี้ฉันไปเรียนมา» | DO_ACTIVITY/LEARN/SPEAKER/PRIOR/PRESENT |
| C11 | «เมื่อวานเพื่อนผมไม่ได้ไปเรียน» | DO_ACTIVITY/LEARN/THIRD_PARTY/NEGATIVE/PAST |
| C12 | «พรุ่งนี้ฉันจะไปเรียน» | DO_ACTIVITY/LEARN/SPEAKER/INTENDED/FUTURE |
| C13 | «ฉันเมื่อวานไปเรียนมา» | DO_ACTIVITY/LEARN/SPEAKER/PRIOR/PAST ลำดับ subject ก่อนเวลา |
| M01 | «วันนี้เหนื่อย» → «สอบมาครับ» | ANSWER ผูก OPEN/CAUSE ของคำถามจริงและ DO_ACTIVITY/EXAM/PRIOR |
| M02 | «สอบมาครับ» | DO_ACTIVITY/EXAM/PRIOR เป็นเรื่องเล่าโดยไม่มี origin ของคำถาม |
| M03 | «วันนี้เหนื่อย» → «พรุ่งนี้จะสอบ» | INTENDED/FUTURE ไม่ผูกเป็นเหตุของคำถามก่อนหน้า |
| M04 | «ผมชื่อฟ้า» → «ผมชื่อดาว» → «โอเค» | ยังคงชื่อฟ้า revision 1 ไม่มีการแก้ชื่อจากการตอบรับ |
<!-- r6-expectation-end -->

C10–C13 ใช้กริยาเดียวกันกับชุด owner/time/modality ที่ตรวจความเป็นธรรมชาติด้วยการอ่านเชิงภาษาโดย Agent แล้ว C13 มีการเลื่อนหัวข้อแบบภาษาพูด ส่วน C09 ใช้คำสมมติในตำแหน่งคำขยาย การให้คะแนนแยกจากการตัดสินความเป็นธรรมชาติของผู้พูดภาษาไทยจริง

## คู่ตรวจ punctuation และพิกัด

ตรึงก่อนรัน X01–X05 แยกจากคะแนนชุดหลัก X01 «โอเค?» ต้องอ่านเป็นการถามยืนยันหรือถามบริบท ไม่ตอบเหมือนข้อความบอก X02 «ฉันเหนื่อย?» ต้องใช้ question scope แยกจาก X03 «ฉันเหนื่อย» X04 ชื่อสมมติ «ผมชื่อกุ้งครับ» กับ «ผมชื่อกุ้งครับ» ในคนละ Session ต้องบันทึกค่า NFC เดียวกันและใช้ออฟเซตตาม view จริง X05 เมื่อแค่ NFC จัดเครื่องหมายใหม่ในช่วงท้าย «วันนี้เหนื่อยเพราะกุ้ง» ให้เก็บพิกัด Raw เฉพาะเมื่อ mapping ที่ตรวจสอบได้รองรับ ห้ามเอา NFC span ไปชี้ Raw โดยตรง

## ผลรันและ failure mechanisms

CPython 3.14.8 บน macOS arm64 รัน 32 กลุ่ม / 36 Turns ผ่าน prepare, accept และ publish จริงในหน่วยความจำ ผล reply และ snapshot เท่ากันเมื่อ replay สองครั้ง Expected block SHA-256 `6fb1f20e189d7630a3ff2032cb86246af9041a41cbe832e21bbfc31840d4abdf` ตรึงก่อนรัน คู่ตรวจ X ตรึงด้วย SHA-256 `0454cbd6f5bd27d31ca99350a6a43ef84dd2da90025f5b4c2c5c74f75796896a` ของฉบับก่อนเติมผล

| ผลระดับความหมาย | Owner 15 | Contrast 13 | Multi-turn 4 | รวม |
| --- | ---: | ---: | ---: | ---: |
| ตรง | 6 | 9 | 4 | 19 |
| บางส่วน | 0 | 1 | 0 | 1 |
| ไม่รองรับ | 9 | 3 | 0 | 12 |
| ตีความผิด / งดสรุปถูกต้อง | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

`NO_ANALYSIS` และ exact generic fallback ตรงกัน 12/36 Turns ของชุดหลัก ส่วนคู่ตรวจ X พบ false interpretation 1/5 กลุ่มใน X01 («โอเค?» ได้ ACK และ «เข้าใจแล้วครับ» เหมือนข้อความบอก) จึงมี false interpretation ในการตรวจ R6 แม้ชุดหลักไม่พบ กรณี M04 มี NameFact ที่ guard อนุญาตหนึ่งครั้งและ revision อยู่ที่ 1 หลัง conflict และ ACK จำนวนเหล่านี้เป็นการวินิจฉัยของ Agent ใน Development probes

| กลุ่ม | ผลจาก Runtime และสาเหตุ |
| --- | --- |
| O01–O03, O05, C02–C04 | FEEL/TIREDNESS คงอยู่ หลักฐาน DEGREE มี «มาก»/«มากกกก» โดยคง form จริง และ O05 มี PARTICLE «ว่ะ» แต่ยังไม่มี typed register/degree feature โดยตรง O01–O03/O05 ใช้คำถามสาเหตุข้อความเดียวกันใน Session ว่างแต่ละชุด เป็นข้อสังเกตของการเรียบเรียง C04 modality POSSIBLE ไม่กลายเป็นอารมณ์ที่เกิดแล้ว [Affect lowering](../thai_ai/_thai_grammar.py#L373) |
| O04 / O06 / O12 | O04 มี lexeme «เหนื่อย» อยู่แล้วแต่ไม่มี degree construction «สุด ๆ ไปเลย» O06/O12 ขาด sense สำหรับ discouragement/low motivation ผล output เหมือนกันแต่ failure อยู่คนละชั้น [Lexical classes](../thai_ai/_thai_grammar.py#L23) |
| C01 | frame เป็น FEEL/NEGATIVE มี DEGREE «มาก» คำตอบ «เข้าใจแล้วครับ» ไม่ยืนยันว่าไม่เหนื่อยเลย แต่ frame negates ตัวเองและไม่มี operand ที่แยก high degree จึงให้บางส่วน [Frame construction](../thai_ai/_thai_grammar.py#L180) |
| O07–O09 และ C05–C06 | «ทำไร» ได้ DO_ACTIVITY/REQUEST_INFO และ WH alias ส่วน «กินไร» ขาด EAT + WH แม้ lexical กินปรากฏใน event/status และ recommendation «พรุ่งนี้ทำไร» ติดกรอบคำถามที่ไม่มี time slot คำลงท้าย «ดี» ใน C05/C06 เลือก RECOMMEND [Question constructions](../thai_ai/_thai_grammar.py#L297) · [Recommendation](../thai_ai/_conversation_language.py#L32) |
| O10 / O11 / O14 / C08 | ขาด construction ลา/หยุดเรื่อง/นัดในรูปเหล่านี้ O14 ผูกคำซ้ำขึ้นต้นกับ act หลังไม่ได้ C07 เก็บ ACK + CLOSE ได้เมื่อใช้ «โอเค บ๊ายบาย» ตาม lexical และ seam ที่รู้จัก [Social forms](../thai_ai/_thai_grammar.py#L93) |
| O13 / O15 / X01–X03 | O13 plain ACK ถูก O15 ไม่มี ACK+confirmation particle X01 short reader คืน ACK โดยไม่ใช้ question mark ต่างจาก affect reader ใน X02/X03 ซึ่งใช้ mark สร้าง REQUEST_INFO หรือ STATE [Short acts](../thai_ai/_thai_grammar.py#L435) |
| C09 | แม้รู้ lexeme «เหนื่อย» แต่ fullmatch ไม่รับคำสมมติที่ต่อท้ายและ seam ไม่แยกช่วง คำตอบสำรองไม่เดาความหมาย แต่ยังขอเฉพาะคำที่ไม่รู้จักไม่ได้ [Whole-clause policy](../thai_ai/_thai_grammar.py#L676) |
| C10–C13 | เวลา × คน × negation × motion/aspect ประกอบได้ใน C10–C12 C13 ใช้องค์ประกอบเดิมแต่ลำดับ actor ก่อนเวลาไม่ได้ candidate เพราะ prefix กำหนด time ก่อน subject [Shared prefix](../thai_ai/_thai_grammar.py#L49) |
| M01–M04 | M01/M02 ตอบ «อ๋อ สอบมานี่เองครับ» เหมือนกัน แต่ M01 มี ANSWER และ origin t1 ส่วน M02 เป็น SHARE M03 ไม่เติมแผนอนาคตเป็นเหตุของความเหนื่อย M04 ACK หลัง CONFLICT ไม่มีผลกับ NameFact [Conversation grammar](../thai_ai/_conversation_language.py) · [Name transition](../thai_ai/session.py#L474) |
| X04–X05 | X04 ชื่อทั้งสองรูป normalize เป็น «กุ้ง» โดย span (6,10) อยู่ใน Matching view X05 เปลี่ยนลำดับ combining marks ในคำท้ายแล้ว evidence ทุกแห่งคืน Raw span เป็น null รวมช่วง «เหนื่อย» ก่อนคำท้าย ข้อมูล Raw จริงยังครบ [TextView](../thai_ai/_thai_grammar.py#L110) |

### วิธีทำซ้ำชุดหลัก

```python
from io import StringIO
from pathlib import Path
import re
from thai_ai import conversation as c

text = Path("reports/thai-generalization-r6.md").read_text(encoding="utf-8")
oracle = text.split("<!-- r6-expectation-start -->\n", 1)[1].split("<!-- r6-expectation-end -->", 1)[0]
for session_id, dialogue in re.findall(r"^\| ([OCM]\d\d) \| (.+?) \|", oracle, re.M):
    state = c.new_conversation(session_id=session_id)
    for attempt, raw in enumerate(re.findall(r"«([^»]+)»", dialogue), 1):
        key = c.TurnKey(session_id, 0, attempt)
        proposed = c.prepare_turn(raw, state, key=key)
        accepted = c.accept_turn(state, proposed, key=key)
        sink = StringIO()
        published = c.deliver_reply(accepted.state, accepted.ticket, write=sink.write, flush=sink.flush)
        assert published.status == "PUBLISHED" and sink.getvalue() == proposed.reply.text
        state = published.state
        print(session_id, attempt, proposed.reply.route, sink.getvalue())
```
