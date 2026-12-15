# TASK-022-R8 · Composition and interactive evaluation

## Fresh exploratory oracle

ตรึงตารางก่อนรัน รอบนี้ใช้ข้อความสาธารณะและข้อความสมมติ ตัวเลขเป็น Agent review

<!-- r8-fresh-start -->
| ID | ข้อความ | Expected core |
| --- | --- | --- |
| E01 | «เมื่อวานคัยอ่านอารายคับ» | READ, PAST, ACTOR/THEME, REQUEST_INFO |
| E02 | «ยังเบื่อออแต่สนุกดี» | คงสองอารมณ์และ contrast รวมสถานะต่อเนื่องของ «ยัง» |
| E03 | «ฉันเบื่อกว่าเมื่อวาน» | COMPARISON/GREATER_THAN อดีตเป็น reference |
| E04 | «หากอ่านหนังสือเสร็จจะวิ่ง» | CONDITION และ aspect/ผลสำเร็จของการอ่าน |
| E05 | «สนุกเพราะเดินเล่นมา» | CAUSE จาก WALK ไป FEEL และไม่เดาตัวผู้กระทำ |
| E06 | «พรุ่งนี้ค่อยเจอกันที่บ้าน» | MEET/FUTURE/บ้าน และ DEFERRED |
| E07 | «ฉันไม่อยากกินเพราะเบื่อ» | งดผูก CAUSE เมื่อขอบเขตคำปฏิเสธยังแยกไม่ได้ |
| E08 | «ผมอยากอ่านซั่บบรึ๊บ» | PARTIAL/READ/DESIRED และ OOV คงรูปเดิม |
| E09 | «วันนี้อ่านหนังสือและพรุ่งนี้คัยวิ่ง» | SHARE กับ REQUEST_INFO และเวลา/บทบาทแยกตาม clause |
| E10 | «รอฟังแล้วเดี๋ยวค่อยคุยกัน» | แยกการรอจากการคุยที่เลื่อนออกไป |
| E11 | «ฉันไม่ได้ท้อแค่เบื่อ» | CORRECTION ไม่ยืนยัน DISCOURAGEMENT |
| E12 | «ฉันเหนื่อยกว่าน้อง» | COMPARISON พร้อม reference เป็นบุคคลที่สาม |
<!-- r8-fresh-end -->

## Root causes จาก R7

ทำซ้ำทั้งหกด้วย `analyze` เดิมก่อนแก้ ตรวจ `unknown`, lexeme spans, traversal และข้อกำหนดใน grammar ทุกกรณีเดิมได้ UNSUPPORTED ไม่มีเครื่องหมาย CAPACITY_LIMIT ไม่มีหลักฐานว่าขอบ TCC หรือการจับพิกัด Raw เป็นสาเหตุ

| กรณี | หลักฐานต้นเหตุ | กลไกใหม่ |
| --- | --- | --- |
| P06 «แล้วค่อยเจอกันนะ» | พบ ASPECT «แล้ว» และ MEET แต่ «ค่อย» OOV และ ASPECT slot เดิมอยู่หลังกริยา | แยก linker กับ aspect และ DEFER cue นำหน้า MEET ให้ FUTURE/DEFERRED โดยไม่ยืนยันว่ามีนัดแล้ว |
| P07 «โอเคแล้วเจอกัน» | ทุกคำมีทางแบ่งที่รู้จัก ไม่มี unknown span แต่ `_social` ไม่มีตัวเชื่อมระหว่าง ACK กับ MEET/CLOSE | ประกอบ lexical sense ของ «แล้ว» เป็น TEMPORAL link และเก็บสอง pragmatic interpretations คง ACK ร่วม |
| P08 «ดูเหมือนจะเหนื่อย» | OOV เฉพาะ «ดูเหมือน» เดิมพบ modal «จะ» และ affect แต่ไม่มีกฎประกอบ evidential นำ modal | ประกอบ scope POSSIBLE และรักษาหลักฐานทั้งสอง cue |
| P09 «ใครกินอะไร» | actor «ใคร» OOV และ grammar เดิมมี WH slot หลัง verb เท่านั้น | WH_ACTOR กับ WH theme แยกช่องและไม่สร้าง actor ที่ resolve |
| P10 «ไม่เหงาเท่าเมื่อวาน» | NEG, FEEL, TIME มีแล้ว ขาด «เท่า» และ operand สำหรับการเปรียบเทียบ | COMPARISON/LESS_THAN กับ REFERENCE เวลา เก็บ NEG ที่ comparison |
| P11 «วันนี้ฉันขอหยุดเรื่องนี้ก่อน» | «ขอหยุด» และ «ก่อน» OOV พบ TOPIC แล้ว แต่ STOP เดิมไม่อนุญาต actor/time | ประกอบ time/actor, request cue, STOP, topic และ boundary cue โดยไม่อ้างว่า session ปิด |

ชั้น Lexicon เก็บ surface ใน edge, canonical/class/concept/register/provenance ใน entry, variant เป็น transform แยก และ compatibility ของ predicate อยู่ใน resource table ข้อจำกัด WH ใต้ negation บางรูปเป็น intentional guard ไม่ด่วนสรุป interrogative จาก lexical WH อย่างเดียว ภาษาไทยวาง WH ในช่องบทบาทได้และรูปดังกล่าวอาจเป็น indefinite ใต้ negation ใช้หลักนี้เพิ่ม ACTOR/THEME และคงกรณีกำกวมไว้ อ่าน clause-focus ของ PyBot จาก pinned revision เดิมประกอบการเลือกเป้าคำถามเมื่อมีการเล่าเรื่องร่วมด้วย โครงการเชื่อม acts ด้วยหลักฐาน cue แทนการเลือก clause หลัง comma อย่างเดียว [Thai WH ambiguity](https://academicworks.cuny.edu/gc_etds/6139/) · [PyBot clause focus](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py#L52)

PyThaiNLP 5.3.3 ระบุสิทธิ์ชุดข้อมูลแยกจากโค้ด จึงต้องตรวจ license ของ resource ที่เลือกและ pin รุ่น ส่วน LST20 เป็นข่าวและ NECTEC ระบุเงื่อนไขเชิงพาณิชย์เฉพาะ เหมาะใช้แนวแบ่ง POS/หน่วยคำเป็น reference ก่อน ไม่มีการนำ corpus/dictionary ภายนอกเข้ามา [PyThaiNLP license](https://pythainlp.org/docs/5.3.3/notes/license.html) · [NECTEC LST20](https://opend-portal.nectec.or.th/en/dataset/lst20-corpus)

## Compositional and shadow results

ใช้ `shadow` ส่งข้อความเดียวกันให้ Baseline prepare_turn และ Pilot ก่อนเผยแพร่เฉพาะคำตอบ Baseline ใน RAM สำหรับ context ของ Turn ถัดไป ชุดเก่าคง expected และ report เดิม

| ชุด | หลักฐานก่อน | R8 | การเปลี่ยนแปลง |
| --- | --- | --- | --- |
| R6 32 กลุ่ม / 36 Turns | Production 19 ตรง / 1 บางส่วน / 12 ไม่รองรับ, R7 28 ตรง / 4 appropriate partial หรือ abstention | 28 ตรง, 3 ambiguity และ 1 partial ตามเกณฑ์เดิม | คงเดิม 32 |
| R7 fresh 12 | R7 6 ตรง, 6 unsupported | 11 ตรง และ 1 appropriate abstention | ดีขึ้น 6, คง 6, ถดถอย 0 ตามเกณฑ์เดิม |
| R8 fresh 12 | Production ทั้ง 12 ได้ Legacy fallback | ตรงเต็ม 6, correct partial 1, correct abstention 1, ยังไม่รองรับ 4 | E07 การงด CAUSE ถูกต้องทั้งคู่ ข้ออื่นอ่านเพิ่มได้ 7 กลุ่มและยังขาดกลไก 4 |

R8 fresh SHA-256 `0e1d32bb5103f22af1ce7f6707981b4708567a49e71d2d9d33d7a92b95baa676` ตรง E01/E03/E05/E06/E09/E11, partial E08, abstention E07. E02 ยังขาด standalone continuative «ยัง», E04 ขาด resultative «เสร็จ» ในโครงสร้างนั้น, E10 ขาด serial sequence และ E12 ยังไม่รองรับ animate comparison basis ผล Agent review ไม่พบ false assertion ในชุด fresh นี้ ความเหมาะสมกับมนุษย์และการแยกความกำกวมทั่วไปยังไม่ได้วัด

ระหว่างพัฒนาพบสองความเสี่ยงที่เพิ่ม negative controls ก่อนแก้: partial reading แยก «กินน้ำใจ» เป็น «กินน้ำ» กับคำไม่รู้จัก และ causal reading เลือก scope เดียวให้ «ฉันไม่ได้อ่านเพราะเหนื่อย» กรณีแรกห้ามข้ามส่วนท้ายหลัง theme ที่อ่านได้ กรณีหลังงดสร้าง CAUSE เมื่อขอบเขตยังไม่แยก รักษา name/number opacity และ evidence R7 ที่ล็อกไว้

Baseline ไม่มี typed relation index หรือ lexeme lattice ทั่วไป จึงไม่เทียบ boundary F1 หรือให้ MISMATCH ด้าน relation เป็น false interpretation อัตโนมัติ ตรวจ semantic frame/act ที่เทียบได้, denominator ของ critical field และ output ที่มนุษย์ให้คะแนนแยกกัน

## Interactive และ Owner gate

เปิด `python3 -B -m experiments.thai_pilot` ทดสอบจริงผ่าน PTY ด้วย «ใครกินอะไร», «โอเคแล้วเจอกัน», «ไม่เหงาเท่าเมื่อวาน» และ `/exit` ได้ Exit 0 ตรวจ EOF ด้วย pipe ที่จบหลังหนึ่งบรรทัด CLI แสดง candidates และ evidence ให้ผู้ใช้ดู ข้อความแต่ละบรรทัด standalone จึงไม่รับบริบทข้ามบรรทัด และไม่มีการจัดเก็บ transcript/telemetry

Owner ใช้ `python3 -B -m experiments.thai_pilot.evaluate /owner/local/sealed.jsonl` บนเครื่องของตน ตาม [protocol และเกณฑ์ที่ตรึง](../docs/thai-pilot-r8-contract.md#เกณฑ์ก่อน-independent-evaluation) ทดสอบ schema ใหม่ด้วยไฟล์สมมติเท่านั้น Exit 0 และรูปแบบผิด Exit 2 ผลรวมแยก MATCH ตามสถานะและ critical-field correct/wrong/missing/total ไม่มี raw text หรือพาธของชุดข้อมูลใน stdout

## Performance

CPython 3.14.8, Unicode 16.0.0, macOS arm64 Darwin 27.2.0 ใช้ข้อความเดิม 47 ข้อจาก workload R7 หลัง warmup 50 sweeps / 2,350 calls ต่อ entry point จับเวลาต่อ call จาก `perf_counter_ns`; tracemalloc วัดแยกหนึ่ง sweep และ maximum RSS จาก child process แยกต่อ entry point บน macOS เป็น bytes รวม Python interpreter และ imports ของ harness

| เส้นทาง | p50 ms | p95 ms | Python allocation peak bytes | Process max RSS bytes |
| --- | ---: | ---: | ---: | ---: |
| Baseline prepare_turn | 0.1158 | 0.4323 | 10,781 | 31,522,816 |
| Pilot R8 | 0.0552 | 0.0905 | 10,566 | 31,490,048 |

R7 รายงาน Pilot p50/p95 0.0474/0.0771 ms บนชุดเดิม ผลรอบ R8 สูงขึ้นกับภาระงานนี้ Baseline รวม Session routing จึงเทียบต้นทุนแบบคนละ entry point ไม่ใช้แทนผลแยก component ข้อความ 554 code points ที่เชื่อม 56 clauses ใช้ 1.685 ms / peak 264,739 bytes ได้ 55 relations ข้อความ lexical ambiguity 60 code points ใช้ 0.867 ms ได้ ABSTAIN และข้อความ 2,800 code points ใช้ 0.222 ms ได้ ABSTAIN ทั้งสองกรณีไม่มี winning frame งบ composition steps จำกัดต่อ lattice path และงบ path จำกัดจำนวนทางอ่านต่อ Turn

## Integration readiness และ verification

Production Analyzer ยังคงเป็นผู้สร้าง typed Analysis และ Response Planner ยังรับ contract เดิม ทางเลือกหลัง independent gate คือเพิ่ม candidate provider ใน Analyzer เดิมโดยใช้ normalization/evidence และ ContextCue ผ่าน Context Adapter ร่วมกัน ประเมิน projection ของ Frame/Relation และ planner semantics ก่อนเปลี่ยน dispatch ของ slice ที่อนุมัติ Name Memory, legacy exact behaviors และ publication lifecycle ต้องคงเป็น authority ก่อนเปลี่ยน state Feedback v3 คง contract เดิม หากต้องส่ง relation fields ต้องเสนอ schema และ privacy review แยก Pending amendments ของชื่อเรียก การแก้ชื่อภาษาพูด และ contextual BOT_CAPABILITIES ยังคงรออนุมัติ

RED รอบแรก 7 methods / 17 failures / 17 errors เนื่องจากภาษาที่ยังขาดและ fields/interface ยังไม่มี รอบกลางจับ regression «กินน้ำใจ», response สำหรับ comparison ใน clause ผสม และ negated causal scope ก่อนแก้ GREEN รวม R8 8 methods / 28 subtests และ R7 12 methods / 98 subtests โดยคง assertions R7 เดิม

Regression ไม่เรียก Git 336/336 ใน 0.768s; Live 4/4 ใน 0.748s; `pip check` Exit 0. Mandatory 50 conversations / 108 Turns / 161 subtests และ negative controls 6/6. Production import guard ปฏิเสธ import Pilot แต่ Terminal ยังให้ผลสอง Turn ตามคาด Full Suite inventory 348 methods โดย 12 methods รอ Owner

Protected Datasets 6/6, Production source 24 ไฟล์, เทสต์เดิม 39 ไฟล์, เอกสารเดิม 35 ไฟล์และรายงานเดิม 13 ไฟล์ตรง manifest เปิดงาน ตรวจ Draft 2020-12 ด้วย Ajv 8.20.0 ได้ 3 schemas, valid payload 4/4 และ invalid v3 9/9 ถูกปฏิเสธ ตัวอย่างใช้ synthetic data และ Preview ตรง byte ของไฟล์ผล ตรวจ Markdown 4 ไฟล์ ลิงก์ 266 จุด ตัวอย่าง Python 4/4 และ Mermaid syntax 7/7

## ไฟล์สะสม

R8 แก้ `experiments/thai_pilot/{__init__,model,lexicon,grammar,planner,evaluate}.py` เพิ่ม `experiments/thai_pilot/{__main__,interactive}.py`, `tests/{thai_pilot_r8_oracle,test_thai_pilot_r8}.py`, [R8 contract](../docs/thai-pilot-r8-contract.md) และรายงานนี้ อัปเดต [README](../README.md) และ [DESIGN](../DESIGN.md) [รายการสะสมถึง R7](thai-pilot-r7.md#ไฟล์สะสม)
