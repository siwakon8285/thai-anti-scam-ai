# TASK-022-R7 · Experimental Thai pilot evaluation

ผลนี้เป็น Agent evaluation แบบ development/shadow ใน macOS arm64 ใช้ข้อความสาธารณะและข้อความสมมติ รักษา [R6 baseline](thai-generalization-r6.md) และ [ข้อกำหนดที่ตรึงก่อน Implement](../docs/thai-pilot-r7-contract.md)

## Fresh exploratory หลังตรึง Pilot

ตรึงความหมายตารางนี้ก่อนรัน ให้แต่ละแถวเริ่ม Session ว่าง มีเกณฑ์ตรวจ typed fields หรือ pragmatic act พร้อม optional abstention เมื่อระบุไว้

<!-- pilot-fresh-start -->
| ID | ข้อความ | Expected core |
| --- | --- | --- |
| P01 | «เมื่อเช้าเพื่อนคุณอ่านอะไรคับ» | DO_ACTIVITY/READ และ THIRD_PARTY/PAST + REQUEST_INFO |
| P02 | «คุณพรุ่งนี้วิ่งไหม» | RUN และ ADDRESSEE/FUTURE + CONFIRM |
| P03 | «ตอนนี้ฉันเหงาสุดๆ» | FEEL/LONELINESS, PRESENT, SPEAKER และ EXTREME |
| P04 | «พรุ่งนี้คงไม่ได้วิ่ง» | RUN, POSSIBLE, NEGATIVE และ FUTURE |
| P05 | «ฉันไม่อยากเรียน» | LEARN, DESIRED, NEGATIVE และ SPEAKER |
| P06 | «แล้วค่อยเจอกันนะ» | การเลื่อนการพบโดยมีหลักฐานจาก «แล้วค่อย» ไม่ยืนยันการนัดสำเร็จ |
| P07 | «โอเคแล้วเจอกัน» | รับทราบและคงความกำกวมระหว่างลาและการพบ |
| P08 | «ดูเหมือนจะเหนื่อย» | FEEL/TIREDNESS แบบไม่ยืนยัน |
| P09 | «ใครกินอะไร» | ถาม ACTOR และ THEME |
| P10 | «ไม่เหงาเท่าเมื่อวาน» | ลดระดับความเหงาเทียบกับเมื่อวาน ไม่กล่าวว่าไม่เหงาเลย |
| P11 | «วันนี้ฉันขอหยุดเรื่องนี้ก่อน» | STOP_TOPIC พร้อมรักษาขอบเขตหัวข้อ |
| P12 | «โอเคไหม» | CONFIRM หรือขอข้ออ้าง หากไม่ทราบเรื่องที่ถาม |
<!-- pilot-fresh-end -->

## Lexical boundary check

ตรึงขอบก่อนรัน เครื่องหมาย `|` แสดง token ที่คาดให้ grammar ใช้ลำดับเดียวกัน คำลากเสียงนับเป็น edge เต็ม ตรวจ frame-evidence ของ reading ที่ชนะ แยกจากกราฟซึ่งเก็บทางเลือกอื่นได้

<!-- pilot-lex-start -->
| L01 | วันนี้`|`เหนื่อย`|`มากกกก |
| L02 | พรุ่งนี้`|`กิน`|`ไร |
| L03 | เพื่อน`|`คุณ`|`กิน`|`อะไร |
| L04 | ฉัน`|`เมื่อวาน`|`ไป`|`เรียน`|`มา |
| L05 | เหนื่อย`|`สุด`|`ๆ`|`ไป`|`เลย |
| L06 | เมื่อเช้า`|`เพื่อน`|`คุณ`|`อ่าน`|`อะไร`|`คับ |
<!-- pilot-lex-end -->

## Shadow results

**ชุด R6 เดิม** 32 กลุ่ม / 36 Turns ใช้ expected block เดิม รัน paired ใน RAM โดยเปรียบเทียบ Pilot กับ analyzer ที่อยู่ในเส้นทาง Baseline จริง `prepare_turn` คงผลเดิม **19 ตรง / 1 บางส่วน / 12 ไม่รองรับ** Pilot ตรงเกณฑ์หลัก **28 กลุ่ม** และ **4 กลุ่มงดสรุปอย่างเหมาะสม** ได้แก่ O10/O11/O14 ที่เก็บคำอ่านแข่งขันไว้ และ C09 ที่คง TIREDNESS แต่ถามความหมายคำขยาย M04 ตรวจเฉพาะ invariant ว่าการรับทราบไม่อนุญาต write ส่วนสอง Turn ตั้ง/ขัดแย้งชื่อก่อนหน้าอยู่ที่ Name Memory จึงไม่ให้เครดิต Pilot สำหรับการอ่านหรือเขียนชื่อ

| Probe | Baseline | Pilot และข้อสังเกต |
| --- | --- | --- |
| «พรุ่งนี้ทำไร» / «กินไร» | Legacy fallback | DO_ACTIVITY + FUTURE หรือ EAT + THEME จาก shared slots เมื่อละ actor ให้ขอรายละเอียดตามกรอบคำถาม |
| «วันนี้เหนื่อยมากกกก» / «เหนื่อยสุด ๆ ไปเลย» | รูปแรกเก็บ degree evidence รูปหลังไม่มี reading | ทั้งคู่คง TIREDNESS แต่ HIGH+expressive แยกจาก EXTREME และคำว่า «ไป» ในรูปหลังไม่เป็น motion |
| «วันนี้ไม่เหนื่อยมาก» | NEGATIVE อ้างตัว frame และไม่มี operand สำหรับ degree | NEGATIVE ที่มี operand DEGREE ชัดเจน ข้อความตอบไม่เปลี่ยนเป็นการยืนยันว่าไม่เหนื่อยเลย |
| «โอเค?» จาก R6 X01 | ACKNOWLEDGE | CONFIRM / «อยากให้ยืนยันเรื่องไหนครับ?» การตรวจคู่นี้จับ false interpretation ของเส้นทางเดิม |
| «เออ ๆ เจอกัน» | Legacy fallback | คง ACK ร่วมกับทางเลือก CLOSE หรือ MEET ถามว่าจะบอกลาหรือนัดพบ |
| «สอบมาครับ» หลังคำถามเหตุ | ANSWER อ้าง t1 เมื่อ question ใช้ได้ | ANSWER อ้าง t1 เช่นกัน ใน Session ว่างเป็น SHARE และคำปฏิเสธหรือแผนอนาคตไม่มี antecedent |
| «วันนี้เหนื่อยเพราะกุ้ง» จาก X05 | รู้คำว่า «เหนื่อย» แต่พิกัด Raw หาย | ช่วง «เหนื่อย» เป็น EXACT (6,13) แม้ท้ายข้อความถูกจัด NFC ใหม่ ส่วนคำอธิบายท้ายยังไม่เข้ากรอบ Pilot จึง PARTIAL |

**ชุด R7 ที่ใช้พัฒนา** ตรวจ 38 Sessions / 40 Turns ด้วย [Independent oracle](../tests/thai_pilot_oracle.py) และกรอบ published context F สาม Session สถานะที่เหมาะสมกับ ambiguity หรือ OOV นับตรงเมื่อเป็นผลตาม Expected ตรวจเพิ่ม 32 combinations ของ `actor × time × activity × slot order × polarity` ด้วยเทสต์ตรงทั้งหมด แยกจากคะแนนตาราง

| Slice | Turns | Baseline MATCH | Pilot MATCH | สถานะ Pilot |
| --- | ---: | ---: | ---: | --- |
| A รูปแปร | 6 | 4 | 6 | SUPPORTED 6 |
| B ประกอบโครงสร้าง | 8 | 1 | 8 | SUPPORTED 8 |
| C เปลี่ยนความหมายตาม cue | 13 | 8 | 13 | SUPPORTED 13 |
| D OOV และ payload ทึบ | 5 | 2 | 5 | PARTIAL 2, UNSUPPORTED 3 |
| E ทางอ่านแข่ง | 3 | 0 | 3 | AMBIGUOUS 3 |
| F Published context | 5 | 5 | 5 | SUPPORTED 5 |

Baseline ที่ไม่ MATCH แบ่ง UNSUPPORTED 17 และ MISMATCH 3 ได้แก่ scope ของ «ไม่เหนื่อยมาก», act ของ «โอเค?» และ route ของข้อความชื่อสมมติที่มีเลขคละ (กรณีสุดท้ายเป็นความต่างระหว่าง Name Memory guard กับ opaque Pilot ไม่ใช่หลักฐานว่าเขียนชื่อผิด) Pilot มี appropriate abstention/partial 8/40 ตาม oracle และไม่พบ false interpretation ในกลุ่มนี้ ห้ามสรุป false-interpretation rate ของภาษาไทยทั่วไปจากชุดที่ใช้พัฒนา

**Fresh** SHA-256 block `a7af4438cb40bc16704728d7b59168cee5e2a041aeb48fb2bb54f0321162976e` Pilot ได้ **6/12** (P01–P05 และ P12) อีก 6 กรณี UNSUPPORTED ยังอ่าน connective/delayed meeting (P06/P07), epistemic multiword cue (P08), multi-WH (P09), comparative negation (P10) และคำขอหยุดที่มี predicate เพิ่ม (P11) ไม่พบการยืนยันความหมายที่ผิดในชุดนี้ ผล Agent review ของ response ยังพบว่าการชี้แจงบางคำถามถามกว้างและการรับอารมณ์อาจแข็ง คงผลเดิมหลังตรึง analyzer เพื่อให้เป็นหลักฐานสำหรับการประเมินถัดไป

**Segmentation และ evidence** ตารางขอบคำ SHA-256 `5f7f561a5a37f255e6a1cded7d1f1b7c3b1b867a5354b5c` ตรวจ selected frame-evidence ตรงทั้ง 6 ลำดับ รวม 26 EXACT edges Baseline ไม่มีทางส่ง word segmentation ทั่วไปจึงไม่เทียบเป็น F1 Pilot เก็บทางเลือก «ไร» แบบ WH/นาม และ edge «ไรฝุ่น» แยกกันได้ เทสต์ mapping รวม trim, supplementary, Thai reorder, canonical composition ของ e + accent และ Hangul, split U+0344 ที่ต้องคืน UNAVAILABLE และ conservative cover ที่ไม่เรียก EXACT

## Performance และขอบเขต

macOS arm64 (Darwin 27.2.0), CPython 3.14.8, Unicode 16.0.0. วัด `perf_counter_ns` หลัง warmup หนึ่งรอบ ใช้ 35 single-turn probes ใน oracle A–E และ 12 fresh probes รวม 47 ข้อ ความยาว median 14 / max 29 code points วน 50 รอบรวม 2,350 calls ต่อ entry point วัด `tracemalloc` แยกอีกหนึ่ง sweep แล้วคืนผลทีละข้อความ รอบวัดแรกจับวลีตัวอย่างจากคอลัมน์ Expected เพิ่มหนึ่งรายการ รอบที่รายงานใช้เฉพาะคอลัมน์ข้อความ ค่า peak เป็น allocation ที่ Python ติดตามได้ใน sweep ไม่รวม standalone import RSS หรือ state ข้าม Turn

| Entry point | p50 (ms) | p95 (ms) | Peak bytes |
| --- | ---: | ---: | ---: |
| Standalone Linguistic Analyzer | 0.0297 | 0.2938 | 9,279 |
| Baseline prepare_turn | 0.1154 | 0.4353 | 10,781 |
| Experimental analyze + planner | 0.0474 | 0.0771 | 10,723 |

งานทั้งสามเส้นทางไม่เท่ากัน Baseline prepare รวม session routing และ proposal ส่วน Pilot รวม lexing และ experimental planner ตัวเลขใช้ประเมินต้นทุนบนภาระงานนี้เท่านั้น Stress «ไรฝุ่น» ซ้ำ 8 ครั้ง (48 code points) ตัดด้วย path budget ได้ ABSTAIN ใน 0.541 ms ข้อความ 2,800 code points ชน char budget ใน 0.203 ms เลขทึบชุด 374 code points ใช้ 0.875 ms และได้ UNSUPPORTED ไม่มีการเก็บ path ที่ถูกตัดเป็นผลชนะ ปัจจุบัน budget 2,048 code points, 8,192 edges และ 128 paths เป็นเพดานคำนวณต่อ Turn การตรวจ/normalize Raw ยังคงต้องอ่าน input ทั้งหมด ไม่ใช่ latency acceptance threshold

ข้อจำกัดหลักคือขอบเขต TCC แบบ heuristic, trie ของคำที่เขียนขึ้นเอง, scope เฉพาะ construction และ partial OOV เฉพาะกรอบที่ป้องกันความหมายผิด ไม่มีการใช้พจนานุกรมหรือ corpus ภายนอก หากเสนอเพิ่มแหล่งคำต้องตรวจ version และ license ตาม [R6](../docs/thai-generalization-architecture-r6.md#แหล่งอ้างอิงและสิทธิ์ใช้ทรัพยากร) Pilot ใช้คำถามเดิมจาก state ที่เผยแพร่จริง จึงยังไม่วัดว่าผู้ใช้จะตอบ experimental wording อย่างไร

## Verification

- RED เริ่ม 8 methods / 8 missing-module errors; รอบระหว่าง Implement พบชนกันของไรแบบ WH กับนาม, ความหมายซ้ำจาก segmentation, ช่วงชื่อใน quote, scope อนาคต และความสามารถถูกโยงไปผิดผู้กระทำ จึงเพิ่ม guards และ oracle ย่อยก่อนแก้ทีละจุด GREEN ผ่าน 12 methods / 98 subtests
- Regression ที่ไม่เรียก Git 328/328 ใน 0.768s, Live PTY 4/4 ใน 0.745s, `pip check` Exit 0, Mandatory 50 conversations / 108 Turns / 161 subtests Negative controls 6/6 Production Terminal ผ่านการตรวจใน process ที่จงใจปฏิเสธ import ของ Pilot และยังให้คำตอบผลิตจริงตามเดิม
- Feedback ใช้ Ajv 8.20.0 ที่มีอยู่ตรวจ Draft 2020-12 ผ่าน 3 schemas และรายงานสมมติจาก Terminal 4/4 (v1, v2, v3 contextual และ mixed) Preview ตรงไฟล์ทุก byte และ invalid v3 ถูกปฏิเสธ 9/9 ไม่มี dependency ใหม่
- ชุดเดิมของ Production, Tests, Reports และ Contracts รวมทั้ง Protected Datasets 6/6 ตรง manifest ตอนเปิดงาน Full Suite inventory 340 มี 12 methods ของ Development Runner รอ Owner รันเอง Live แยกจาก inventory
- ใช้ไฟล์สมมติใน temporary directory ทดสอบคำสั่ง Owner CLI ผล valid Exit 0 และข้อมูลผิดรูป Exit 2 ตัวเลข aggregate ไม่มีข้อความดิบหรือพาธของชุดทดสอบ ไม่มีผลจาก sealed held-out หรือ Human Evaluation

## ไฟล์สะสม

R7 เพิ่ม package `experiments/thai_pilot/` (API, model, orthography, lexicon, grammar, planner, evaluate), oracle `tests/thai_pilot_oracle.py`, `tests/test_thai_pilot.py`, [สัญญา](../docs/thai-pilot-r7-contract.md) และรายงานนี้ อัปเดต [README](../README.md) กับ [DESIGN](../DESIGN.md) [ไฟล์สะสมถึง R5](contextual-conversation-r5.md#ไฟล์-r5-และรายการสะสม) · R6 เพิ่ม [นโยบาย AGENTS](../AGENTS.md#linguistic-generalization--evaluation-integrity), [ข้อเสนอ](../docs/thai-generalization-architecture-r6.md) และ [รายงาน](thai-generalization-r6.md)
