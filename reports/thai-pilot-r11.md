# TASK-022-R11 · Thai lexical semantics and pragmatic understanding

## Fresh exploratory oracle

ตรึงหลัง Pilot resource SHA-256 `8353ba36fe10ebc689cc739466df0ad548b93e6c2c86d780d71568469fa51553` และก่อนรัน ข้อความสมมติเหล่านี้ใช้ตรวจความหมายและความเหมาะสมของคำตอบแยกกัน

<!-- r11-fresh-start -->
| ID | ข้อความ | Semantic expectation | Response expectation |
| --- | --- | --- | --- |
| F01 | «เพื่อนคุณชื่ออารัย» | IDENTITY/NAME/THIRD_PARTY/REQUEST_INFO | ระบุว่าไม่มีชื่อบุคคลนี้ |
| F02 | «ผมอ่านจดหมายอยู่» | READ/จดหมาย/SPEAKER/ONGOING | รับเรื่องจดหมาย คงการเล่าว่ายังอ่านอยู่ |
| F03 | «เมื่อเช้าฉันไม่ได้จดหมาย» | ACQUIRE/จดหมาย/SPEAKER/PAST/NEGATIVE | รับการปฏิเสธโดยไม่ยืนยันว่าได้รับ |
| F04 | «คุณขอชาไหม» | คำถามเรื่องการขอหรือเสนอชา งดสรุปได้เมื่อกรอบยังแยกไม่ได้ | งดอ้างว่าได้จัดชา |
| F05 | «วันนี้น้องไม่อยากเขียนจดหมาย» | WRITE/จดหมาย/THIRD_PARTY/PRESENT/DESIRED/negates MODAL | สะท้อนว่าไม่อยากเขียน |
| F06 | «วันนี้ยังสนุกมาก» | FEEL/ENJOYMENT/PRESENT/ONGOING/HIGH | รับระดับอารมณ์และไม่ประกาศว่าเพิ่งเริ่ม |
| F07 | «เขาไปที่สถานี» | MOVE/DESTINATION/สถานี/THIRD_PARTY | รับจุดหมายถ้าประกอบได้ |
| F08 | «คุณดื่มอะไรอยู่» | DRINK/ADDRESSEE/ONGOING/REQUEST_INFO | ตอบหรือบอกข้อจำกัดตรงเรื่องการดื่ม |
| F09 | «พรุ่งนี้คุณทำไรอได้» | CAPABILITY/ADDRESSEE/FUTURE และ boundary edit `อ` | บอกขอบเขตความสามารถโดยไม่รับรองอนาคต |
| F10 | «ฉันชอบดื่มชาและคุณชื่อไร» | PREFER/DRINK/ชา/SPEAKER + IDENTITY/ADDRESSEE/REQUEST_INFO | ตอบชื่อผู้รับสาร |
| F11 | «พักได้ไหมคะ» | คง feasibility และ permission ที่ยังแยกไม่ได้ | ถามเจาะว่าเป็นการขออนุญาตหรือถามว่าทำได้ |
| F12 | «เธอมีชามไหม» | OOV ผู้กระทำ/กรรม ไม่ตีความเป็น «ชา» | งดสรุปผู้ถือครองหรือสิ่งของ |
| F13 | «คุณอ่านบทความอะไร» | READ/ADDRESSEE ขอค่าบทความด้วย WH หลัง noun | ตอบหรือแจ้งข้อจำกัดของข้อมูลบทความ |
| F14 | «วันนี้เขาดื่มกาแแฟแล้ว» | DRINK/กาแฟ/THIRD_PARTY/PRESENT/COMPLETED และลบ แ เกิน | รับกิจกรรมพร้อมแยกจากความหมายอื่น |
| F15 | «คุณทำรัยอยู่» | DO_ACTIVITY/ADDRESSEE/ONGOING/REQUEST_INFO รูปคำถามภาษาพูด | ตอบว่ากำลังทำอะไร หรือชี้แจงคำแปรโดยไม่ตอบว่าให้ทำอะไร |
| F16 | «คุณมีชื่อว่าเมฆ» | งดตีความเป็น NameFact หรือเป็นชื่อที่ยืนยันแล้ว | ไม่อ้างว่าบันทึกชื่อ |
<!-- r11-fresh-end -->

## Fresh exploratory หลัง freeze รอบสุดท้าย

Pilot resource SHA-256 `28d06b32bb70041faa9c0a8adc1b3e90754249369d67890f7c468f04712f3ec2` ชุด F01–F16 นำมา replay ส่วน Expected ด้านล่างตรึงก่อนรันชุดใหม่

<!-- r11-final-start -->
| ID | ข้อความ | Semantic expectation | Response expectation |
| --- | --- | --- | --- |
| F17 | «พรุ่งนี้คุณเขียนอะไร» | WRITE/ADDRESSEE/FUTURE/REQUEST_INFO | กล่าวถึงเวลาที่ถามและขอบเขตข้อมูล งดถามว่าใคร |
| F18 | «น้องยังเขียนบทความอยู่» | WRITE/บทความ/THIRD_PARTY/ONGOING | รับว่าเหตุการณ์ยังดำเนินอยู่ |
| F19 | «พรุ่งนี้เขาได้กาแฟไหม» | ACQUIRE/กาแฟ/THIRD_PARTY/FUTURE/CONFIRM | ไม่ยืนยันว่าได้รับกาแฟ |
| F20 | «เขาบอกว่า“ฉันชอบข่าว”» | REPORT + PREFER/ข่าว ภายใต้ QUOTED ไม่มี actor ผูกกับผู้พูดปัจจุบัน | รับว่าเป็นคำอ้าง |
| F21 | «เธออ่านนิยายอยู่» | งดสรุปเมื่อผู้กระทำและกรรมอยู่นอกคลัง | ไม่ยืนยันผู้กระทำหรือเดาว่าเป็นหนังสือชนิดอื่น |
| F22 | «พรุ่งนี้ฉันเขียนจดหมายได้ไหม» | คง feasibility และ permission ที่ยังแยกไม่ได้ | ขอให้ผู้ใช้แยกว่าถามความเป็นไปได้หรือขออนุญาต |
| F23 | «เขาเดินเล่นแล้วน้องดื่มชาและคุณชื่ออะไร» | WALK + DRINK/ชา + IDENTITY/ADDRESSEE พร้อม TEMPORAL และ COORDINATION | ตอบชื่อในคำถามแยกจากกิจกรรมที่เล่า |
<!-- r11-final-end -->

## Owner reproduction และ Planner audit

| ข้อที่ตรวจใน R10 API | ต้นเหตุที่ยืนยันได้ | ผล R11 |
| --- | --- | --- |
| «สวสดี» | spelling INSERT มี grammar ของ GREET รองรับ | คง GREET และหลักฐาน edit |
| «คุณชื่ออะไร», «คุณชื่อไร» | «ชื่อ» เป็น UNKNOWN และ full clause ไม่มี identity grammar | «ชื่อ» + WH หลัง actor ที่ชัด สร้าง IDENTITY/NAME และตอบชื่อโปรแกรมแบบ read-only |
| «ทำอะไรได้» / «คุณทำอะไรได้» | ทั้งคู่ได้ ABILITY คำแรกละ actor ส่วนคำหลังมี ADDRESSEE จึงเป็น CAPABILITY | คงความแตกต่างและใช้ข้อความถามกลับเฉพาะเมื่อ actor ยังไม่ทราบ |
| «วันนี้เหนื่อยมาก» / «วันนี้เหนื่อยมากกก» | FEEL/TIREDNESS/HIGH ทั้งคู่ รูปหลังมี expressive evidence | คงระดับและ feature expressive โดยไม่เพิ่ม degree อัตโนมัติ |
| «คุณทำไร» | WH และ ADDRESSEE ถูกต้อง แต่ branch `REQUEST_INFO` ของ Planner ใช้ generic clarification | ANSWER_ACTIVITY ตอบว่ากำลังอ่านข้อความและตอบอยู่ |

Planner ใช้ predicate, concept และ object เพื่อระบุเรื่องที่รับหรือหัวข้อที่ระบบตอบไม่ได้ ใช้ actor/roles แยกคำถามถึงบอท ผู้พูด บุคคลอื่น และกรณีขอข้อมูลว่าใคร. ใช้ time/aspect แยกปัจจุบัน อนาคต กิจกรรมที่ยังดำเนินอยู่และที่ผ่านมา ใช้ polarity/modality/negation operand รักษาขอบความอยาก ข้อผูกพันและคำปฏิเสธ. Dialogue acts แยก advice, confirmation, permission, identity และ social functions. Relation ใช้สำหรับการเปรียบเทียบและอ่านข้อความประกอบ ส่วน register คงใน frame และหลักฐาน คำตอบใช้ระดับสุภาพเดียว. จุดตรวจ Planner ด้วย /debug แสดง field ที่มีผลต่อ branch ที่ระบุ basis

## Lexical audit และกลไก

| รายการจาก active catalog | R10 | R11 |
| --- | ---: | ---: |
| Entries | 129 | 158 |
| Unique surface forms | 127 | 150 |
| Lexical classes | 40 | 55 |
| Distinct concept labels | 92 | 119 |
| Explicit aliases | 11 | 11 |
| Surface ที่มีหลาย entries | 2 | 8 |
| รายการที่ซ้ำทั้ง surface/entry/variation | 0 | 0 |

R11 มี 20 NOUN, 16 VERB, 10 AFFECT, 8 PARTICLE และ 4 ROLE_NOUN. ที่มา R7/R8/R9/R10/R11 เท่ากับ 96/19/9/5/29 entries. คำหลายหน้าที่คือ «ไร» NOUN/WH, «ดี» ADVICE/QUALITY, «ได้» ABILITY/ACQUIRE, «อยาก» MODAL/DESIRE, «ไป» MOTION/MOVE, «มา» ASPECT/MOVE, «แล้ว» ASPECT/LINK และ «เป็น» COPULA/SKILL. «ยัง» เพิ่ม CONTINUATIVE แยกจากคำประสม NEG «ยังไม่/ยังไม่ได้». «ชื่อ», «ชอบ», «เอา» ครอบคลุม construction ที่ทดสอบไว้ ความหมายอื่นยังต้องมีหลักฐานเพิ่ม

Trie รักษาคำประสมอย่าง «ทำงาน», «ไรฝุ่น», «ทำอาหาร» ควบคู่กับการแบ่งคำย่อย. รูปกร่อน «ไร/หวัดดี» และภาษาพิมพ์ «คับ/แร้ว/รึป่าว» ใช้ lexical variants แยกจาก spacing, repetition และ approximate edits. «ไป» ใช้เป็น motion ก่อนกริยาและ MOVE เมื่อมีสถานที่ «มา» ใช้หลังเหตุการณ์หรือต้นทางเมื่อมี «จาก». คำรับรู้แต่ยังไม่มี grammar เช่น KNOWN_LITERAL «เหงื่อ» ใช้ป้องกันการเดาความหมาย. ดังนั้นจำนวนคำที่ lexer รู้จักมีขอบเขตกว้างกว่าพฤติกรรมที่ parser ยืนยันได้

ย้าย catalog และ valency ไป `resources.py` และแยก `Entry.arguments` สำหรับประเภทที่กำหนด role มี activity complement maps 5 กลุ่มและ entity slot classes 8 กลุ่ม. Lattice เก็บทางเลือกทั้งหมดและส่งให้ grammar ตรวจร่วมกับตำแหน่ง, ชนิด argument, polarity, scope และ actor. PREFER ที่รับกิจกรรมคง concept ของกิจกรรมภายใต้ modality PREFERRED. Feasibility กับ permission อาจผ่าน grammar พร้อมกัน Pilot คงสอง candidates และขอให้แยกความหมาย. ชื่อบุคคลในกรอบเดิมยัง opaque และ Pilot ไม่มี NameFact authority

R9/R10 word edits และ cross-boundary edits ใช้ evidence และงบชุดเดิม. Index ใหม่มี 44 exact targets, 219 deletion signatures และ 55 boundary keys. คำใหม่เข้าสู่ fuzzy lookup ตาม lexical class ที่อนุญาตและ grammar ต้องยืนยันคำอ่านเต็ม ส่วน identity marker, role labels, modal, actor และ operators อยู่นอก fuzzy targets. Interactive `/json` เพิ่ม `Candidate.lexical_path` (หนึ่ง witness ต่อความหมาย), `Analysis.selected_indices` และ `Plan.basis`; /debug สรุปทางอ่านและกฎที่ผ่าน. Aggregate-only protocols 2/3 และ Frame fields สำหรับการเทียบ gold คงรูปเดิม [R11 contract](../docs/thai-pilot-r11-contract.md)

## Reference research และข้อเสนอทรัพยากร

Thai PUD แสดง «มา», «เป็น», «ได้» ทั้ง AUX และ VERB ส่วนงานว่าด้วย potential constructions แยก feasibility, skill และ permission. งาน motion พบการใช้ทิศทางและกริยาเป็นองค์ประกอบหลายส่วน และงาน topic-prominence ช่วยอธิบายการละ actor. R11 ใช้หลักฐานเหล่านี้ตั้งการทดสอบ slot และ contrast ของโครงการเอง โดยยังคง subject ที่ละไว้เป็น None เมื่อไม่มีหลักฐานพอ [UD Thai PUD](https://universaldependencies.org/treebanks/th_pud/) · [Potential constructions, Chula Language Institute](https://www.culi.chula.ac.th/Images/asset/pasaa_paritat_journal/file-11-109-wedkm6881146.pdf) · [Thai motion constructions](https://www.benjamins.com/catalog/hcp.69.04tak) · [Topic prominence](https://journals.sagepub.com/doi/10.1177/0539018410389107)

อ่าน PyBot เฉพาะ lexicon, `classify`, question shaping และ clause focus ทาง HTTPS ที่ revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e`. พบการแยกกลุ่มคำและ short forms, การตัดสิน speech function จากสัญญาณรวม และการเลือก answer shape จาก clause ที่ถามเมื่อหลักฐานเหมาะสม. R11 ใช้หลักแยก sense, clause และ response strategy ผ่าน typed frames ภาษาไทย ทบทวนแบบ static โดยไม่ execute หรือคัดลอก PyBot [Lexicon](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/lexicon.py#L477) · [Classifier](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/kinds.py#L6065) · [Answer shape](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/fit.py#L1590) · [Clause](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py#L68)

| แหล่งและเวอร์ชันที่ตรวจ | Annotation, คุณภาพ และการใช้ที่เสนอ |
| --- | --- |
| PyThaiNLP docs 5.4.0 | มี headword set จาก ORST, Wiktionary senses และ synonym/POS. Apache 2.0 ครอบคลุมโค้ด ส่วน CC0 ใช้กับข้อมูลที่โครงการสร้างเองและ third-party มี license แยก. เสนอให้ตรวจพจนานุกรมต้นทางและ pin รายไฟล์ก่อนใช้เป็น lexical recognition hints. ขนาด asset จริงยังไม่วัด [Corpus API](https://pythainlp.org/docs/5.4.0/api/corpus.html) · [License](https://pythainlp.org/docs/5.4.0/notes/license.html) |
| UD Thai PUD, รายการใน UD 2.19 | CC BY-SA 3.0, 1,000 ประโยค / 22,330 tokens จากข่าวและวิกิแปล. POS และ dependency แปลงจากการกำกับเดิม, lemmas อัตโนมัติ. เหมาะตรวจ construction offline มากกว่าสำนวนแชต แยกเงื่อนไข share-alike ก่อนแจกจ่าย derived asset [UD Thai PUD](https://universaldependencies.org/treebanks/th_pud/) |
| NECTEC LST20 | 3,745 news documents / 3.164M words มี POS, NE, clause/sentence boundaries. มีข้อกำหนดการใช้และห้ามดัดแปลง/เผยแพร่ต่อหากไม่ได้รับอนุญาต เงื่อนไขเชิงพาณิชย์แยก. ใช้อ้าง methodology และขอสิทธิ์ก่อนใช้งานนอกข้อกำหนด [LST20 terms](https://opend-portal.nectec.or.th/en/dataset/lst20-corpus) |
| NICT Thai WordNet ผ่าน OMW v1 | 82,504 words / 95,517 senses ตามผู้เผยแพร่ เชื่อม synsets กับ Princeton WordNet จึงใช้หา sense candidates แต่ไม่รับรอง usage ภาษาไทยหรือ argument compatibility. License อนุญาตคัดลอก ดัดแปลง แจกจ่ายเมื่อคง notices และข้อความกำกับ. ขนาดและคุณภาพเฉพาะโดเมนยังต้องสุ่มตรวจ [OMW v1](https://omwn.org/omw1.html) · [Thai WordNet license](https://github.com/omwn/omw-data/blob/main/wns/tha/LICENSE) |
| Wisesight Sentiment v1.1 | CC0-1.0, 26,737 ข้อความ ส่วนใหญ่โซเชียลและภาษาสนทนา ป้าย sentiment/question ใช้สำรวจ register ได้ แต่ไม่มี valency หรือ sense gold ครบ. คำแปรที่พบต้องทบทวนและคัดข้อมูลระบุตัวตนก่อนใช้ [Release v1.1](https://github.com/PyThaiNLP/wisesight-sentiment/releases/tag/v1.1) · [Corpus description](https://github.com/PyThaiNLP/wisesight-sentiment) |

**Proposed สำหรับ Owner** ให้เริ่มจากขั้น offline ที่ pin release, URL, license, digest และ attribution ของ source รายไฟล์. เลือก subset ตามช่องว่างและตรวจ POS/sense/argument กับผู้พูดภาษาไทยก่อนแปลงเป็น TSV/JSON ขนาดเล็ก. เก็บ recognition-only entries แยกจาก senses ที่ grammar อนุญาต จากนั้นวัด payload bytes, cold load, peak memory, path counts และ overcorrection เทียบ project-only catalog. แนวทางนี้ทำให้ Standard Library โหลดได้ข้ามแพลตฟอร์มและเปิดทางวัด asset สำหรับ Embedded ในอนาคต รอบนี้ใช้เฉพาะทรัพยากรที่โครงการเขียนและยังไม่มีผลบน Embedded

## ผล Test-first และ Fresh

- R11 RED `python3 -B -m unittest tests.test_thai_pilot_r11` เริ่ม 7 methods, 35 failures, 9 errors จาก features และ trace fields ที่ยังไม่มี. เพิ่ม RED เฉพาะกรณี mixed CONFIRM, negative aspect, modal response และการใช้ ongoing/action labels ใน Planner. GREEN Pilot R7–R11 **49/49** โดย R11 **10 methods / 55 subtests** แยก lexical alternatives, segmentation, grammar, interpretation, response และ guards.
- Replay แบบ shadow เทียบ snapshot R10 รักษา semantic projection ของ R6 32 กลุ่ม/36 Turns, R7 fresh 12, R10 14+5 และ R9 รอบเพิ่มเติม 4. ความหมายเปลี่ยน R8 E02 «ยังเบื่อออแต่สนุกดี» จาก unsupported เป็น ONGOING + CONTRAST และ R9 F12 «เพื่อนผมอ่านจดหมาย» จาก unsupported เป็น READ/THIRD_PARTY/จดหมาย. ถ้อยคำหรือกลยุทธ์ในบาง cases เปลี่ยนตาม Planner audit รายงานและ oracles เดิมยังคงผลของแต่ละรุ่น

| มิติ Agent review | F01–F16 replay หลังปรับ Planner | F17–F23 fresh สุดท้าย |
| --- | ---: | ---: |
| Semantic expectation ตรงเต็ม | 9/16 | 5/7 |
| Appropriate abstention / ambiguity | 4/16 | 2/7 |
| Unsupported ที่ยังไม่ถึงเป้าความหมาย | 3/16 | 0/7 |
| Incorrect interpretation ที่ยืนยัน | 0/16 | 0/7 |
| คำตอบตรง expectation | 13/16 | 6/7 |
| Accepted spelling edit ตรง / cases ที่คาด edit | 2/2 | ไม่มี gold edit |
| Overcorrection / cases ที่คาดคงรูป | 0/14 | 0/7 |

F02 และ F08 รอบแรก frame ตรงแต่คำตอบละ ongoing และให้ข้อจำกัดกว้างเกินประเด็น จึงเพิ่ม regression และบันทึกผล response รอบแรก 11/16. F20 รอบสุดท้ายยังได้คำตอบกว้างว่าเล่าหรือยกสถานการณ์ แม้ frame QUOTED ถูก จึงนับเป็น response partial. F07 ขาด «ที่» ในช่อง destination, F13 ขาด WH หลัง noun, F15 ยังไม่มีรูป «รัย». ขอบการตีความยังวิจัยต่อใน serial verbs, comparison ระหว่างบุคคล, คำถามเลือกทั่วไป และหลาย edits ซ้อนกันในช่วงเดียว. Expected SHA-256 `67620a09f1c44af6ead13dc0786ad35d628f2ea938a2168c4cc1bf91df701bca` และ `a20422897e913dc70bedf9f9d8a936cc3cd466dc338df4fe44918295335cdecf`. ชุดนี้เป็น Agent evaluation ของข้อความสมมติ ไม่มี sealed held-out หรือ Human Evaluation

## Interactive, performance และ verification

ตัวอย่างย่อจาก `printf '/debug\nคุณชื่อไร\nคุณทำไร\n/exit\n' | python3 -B -m experiments.thai_pilot`

```text
คุณ: thai-anti-scam-ai: ผมชื่อ thai-anti-scam-ai ครับ
[DEBUG] SUPPORTED · acts REQUEST_INFO · frames IDENTITY/NAME/QUESTIONED
  lexical options 'คุณ'(PERSON/ADDRESSEE), 'ชื่อ'(NAME_QUERY/NAME), 'ไร'(NOUN/MITE|WH/THEME)
  selected #0 'คุณ'→PERSON/ADDRESSEE, 'ชื่อ'→NAME_QUERY/NAME, 'ไร'→WH/THEME · rules ENTITY_NAME_QUERY
  planner basis actor, predicate, requested_role
คุณ: thai-anti-scam-ai: ตอนนี้ผมกำลังอ่านข้อความและตอบคุณอยู่ครับ
```

CPython 3.14.8, Unicode 16.0.0, macOS arm64. ใช้ R10 snapshot, loader เดียวกันใน child processes แยก, warmup หนึ่ง sweep และ 50 sweeps ต่อ workload. ใช้ `perf_counter_ns`, nearest-rank p95, `tracemalloc` หนึ่ง sweep และ max RSS เป็น bytes รวม interpreter และ harness

| Workload | R10 p50/p95 ms | R11 p50/p95 ms | Allocation peak R10 → R11 bytes | Max RSS R10 → R11 bytes | R11 edges / readings / proposals สูงสุด |
| --- | ---: | ---: | ---: | ---: | --- |
| เดิม 47 ข้อ | 0.0560 / 0.0952 | 0.0654 / 0.1069 | 10,573 → 10,607 | 30,818,304 → 30,867,456 | 17 / 2 / 0 |
| R9 typo 8 ข้อ | 0.0945 / 0.2102 | 0.1296 / 0.5451 | 14,443 → 15,506 | 30,736,384 → 31,064,064 | 23 / 2 / 3 |
| R10 boundaries 8 ข้อ | 0.0755 / 0.2424 | 0.1040 / 0.2587 | 13,937 → 14,002 | 30,769,152 → 31,096,832 | 9 / 1 / 7 |
| R11 lexical 10 ข้อ | 0.0583 / 0.0906 | 0.0628 / 0.0865 | 6,875 → 7,042 | 30,834,688 → 31,047,680 | 10 / 2 / 0 |
| ส่วนใหญ่สะกดถูก 556 chars | 1.8078 / 1.8487 | 1.9124 / 1.9592 | 180,531 → 182,147 | 31,227,904 → 31,490,048 | 326 / 1 / 1 |
| Boundary 20 จุด 277 chars | 0.9803 / 1.0111 | 1.0287 / 1.0803 | 97,935 → 98,664 | 30,834,688 → 31,195,136 | 159 / 1 / 20 |
| คำหลายหน้าที่ 13 clauses, 231 chars | 10.3722 / 10.5959 | 12.3389 / 19.3707 | 64,341 → 65,430 | 30,720,000 → 31,047,680 | 0 / 0 / 0 |

ชุดเดิมและ typo ใช้ [workload R9](thai-pilot-r9.md#performance) และ [R10](thai-pilot-r10.md#performance-และงบ). ชุด lexical ใช้ «คุณชื่อไร», «ฉันเป็นครู», «คุณมีหนังสือไหม», «ฉันได้จดหมาย», «เขาชอบอ่านข่าว», «ฉันอยากดื่มกาแฟ», «อ่านข่าวได้ไหม», «ขออ่านข่าวได้ไหม», «คุณทำไร», «วันนี้ยังเบื่อ». Stress ใช้ `"ฉันอ่านข่าวแล้วและ" * 12 + "ฉันอ่านข่าวแล้ว"` ซึ่งชน lexical path budget ทั้งคู่. R11 ยังรักษา 13 word edits และ 20 boundary edits ใน stress คนละชุด. ค่า typo p95 และ ambiguity stress สูงขึ้นในรอบนี้ ส่วน budget char/paths/edges/spelling/composition ใช้ค่าเดิมและตัดด้วย ABSTAIN โดยไม่มีผู้ชนะ. ตัวเลขเป็นผล workload ในเครื่องนี้

- `python3 -B` กับ filtered `unittest` discovery และ Git-deny audit hook Exit 0, **365/365** ใน 1.005 s, failures/errors/skips 0/0/0. Full Suite inventory **377** (367 เดิม + 10) มี 12 methods ของ Development Runner ที่ Owner ต้องรันเองตาม Source Integrity. Mandatory **50 conversations / 108 Turns / 161 subtests**, negative controls 6/6, Publication Lifecycle และ Name Memory ผ่าน
- `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` Exit 0, **4/4** ใน 0.813 s และ `pip check` Exit 0. PTY ของ Pilot ผ่าน Thai editing, Ctrl+D, Ctrl+C, /exit, pipe EOF และ stdlib fallback. Inspector byte-identical ที่ PYTHONHASHSEED 0, 1, 42. Production import guard ปฏิเสธ Pilot และทดสอบตั้ง/ถามชื่อสอง Turn ผ่าน
- Ajv 8.20.0 Draft 2020-12 ผ่าน **3/3** schemas, 4/4 valid synthetic reports, 9/9 invalid v3 ถูกปฏิเสธ. Aggregate-only evaluator protocol 2/3 ผ่าน CLI fixture ด้วย Exit 0 และ protocol 2 ปฏิเสธ gold แบบใหม่ Exit 2. Protected Datasets **6/6** และ frozen reports/oracles ตรง opening manifest
- เพิ่ม `experiments/thai_pilot/resources.py`, `tests/test_thai_pilot_r11.py`, สัญญาและรายงานนี้. แก้ `experiments/thai_pilot/{__init__,lexicon,spelling,grammar,model,planner,interactive}.py`, README และ DESIGN. Pilot รวม 11 modules. [ไฟล์สะสมถึง R10](thai-pilot-r10.md#verification)
- Documentation Consistency ตรวจ 4 Markdown files, 282 local links/anchors, trailing whitespace/EOF, README Python 4/4, Bash syntax 6/6 และ Python syntax 13 files. Manifest ตรง 133 ไฟล์เดิมนอกขอบแก้. Architecture Diagram Review ใช้ Mermaid 10.9.3 parse 7/7 ด้วย DOM adapter และเทียบ lexical resources → lattice/grammar/repair, candidate selection, Planner และ optional debug กับซอร์ส.
- macOS arm64 เป็นแพลตฟอร์มที่ตรวจ Linux, Windows, Clean Clone และ GitHub Mermaid rendering เป็น `NOT_TESTED`. TASK-022 unchecked, Manual Review TASK-012 Pending 32/32. Owner Full Suite, Commit/Push, Remote CI และ Merge รอหลักฐานตาม gate
