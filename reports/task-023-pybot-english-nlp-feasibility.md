# TASK-023-PYBOT · PyBot English NLP Feasibility Audit

**2026-12-08 · NEEDS_REVISION · การตรวจ PyBot Source โดยตรงรอ snapshot ที่ Owner อนุญาต**

คง **A · Thai-only** เป็นฐานวิจัย ตัววิเคราะห์รับภาษาไทยโดยตรง มีเส้นทางให้ตรวจจากข้อความต้นฉบับถึงหลักฐาน และมีภาระการเชื่อมต่อน้อยที่สุดในสามทางเลือกภายใต้สภาพโครงการปัจจุบัน ให้ใช้ PyBot เป็นกรณีศึกษาด้านการจัดโครงสร้างข้อความ การถามชี้แจง และการคัดทางอ่าน ส่วน English Analyzer ที่เขียนเองเป็นตัวเลือกสำหรับงานวิจัยเมื่อมีความต้องการรับภาษาอังกฤษที่ยืนยันแล้ว การตัดสินด้านความแม่นยำและทรัพยากรยังเป็นสมมติฐาน เพราะยังไม่มีผลเทียบด้วยสัญญาเดียวกัน

## 1. PyBot Architecture Assessment

การสำรวจ Workspace พบเอกสาร PyBot สี่ฉบับและไม่มี snapshot ที่ใช้ตรวจในรอบนี้ เอกสาร TASK-017-R4 บันทึก public revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` และ SHA-256 ของ archive `dd64eb19e7e4c89fe11155aa9d71cfa6fd2633637433ade526eeac352035d287` โดย archive ของรอบเดิมเก็บนอก Repository ส่วนค่า `SOURCE_COMMIT` ที่ CLI เคยรายงานคือ `24cbc0439e07fd015c0747ab3be6e782a42b5c5b` ซึ่งยังยืนยันไม่ได้ว่าเป็น snapshot เดียวกัน ต้องใช้ไฟล์พร้อม revision และที่มาที่ Owner อนุญาตเพื่อยืนยันใหม่ ตำแหน่ง PyBot ด้านล่างมาจากการอ่าน Source ที่บันทึกไว้ใน TASK-017-R4 และ TASK-021-R1 ทั้งสิบส่วนมีสถานะ `DIRECT_SOURCE_NOT_VERIFIED` ใน TASK-023-PYBOT. [Source inventory และ provenance เดิม](../docs/pybot-repository-architecture.md#1-แหล่งที่มาและ-revision) · [Conversational trace เดิม](../docs/pybot-conversational-mechanisms.md)

รายงานเดิมไล่เส้นทาง `runtime.turn(text, memory)` จาก CLI ผ่าน `observe` ที่แก้ dict ร่วม ตามด้วย `respond` ที่เสนอคำตอบจากสำเนา State, `arbiter.choose`, การนำ State ของผู้ชนะกลับมาใช้, `after` และ append ประวัติ เมื่อสำเนาล้มเหลวมีทางใช้ dict เดิม และ `turns` อาจแชร์กัน เส้นทางนี้เชื่อมความเข้าใจภาษา การแก้ State และคำตอบเข้าด้วยกัน จุดเริ่มตรวจความเป็นไปได้ของ English Analyzer คือดูว่า `understand` และ `intent` แยกจาก dict, history, composition และ lexicon loaders ได้เพียงใด. [Trace และ dependency map เดิม](../docs/pybot-repository-architecture.md#4-การวิเคราะห์-subsystem-จาก-source)

## 2. English NLP Capability Assessment

พาธและตำแหน่งอ้างจาก audit เดิม กลไกและ Input → Output ในตารางเป็นสิ่งที่ audit นั้นรายงานจาก Source เครื่องหมาย `L` อ้างบรรทัดเริ่มหรือช่วงที่ใช้ไล่โค้ด หลักการในคอลัมน์ท้ายคือข้อประเมินสำหรับโครงการนี้

| ส่วน | ตำแหน่ง PyBot ที่รายงานเดิมระบุ | กลไกและ Input → Output ที่รายงาน | ข้อจำกัด · แนวคิดที่ประยุกต์ได้ · ส่วนที่ไม่เหมาะ |
| --- | --- | --- | --- |
| 1. Lexical analysis | `bot/understanding/lexicon.py` L477, `topics.py` L3503 | ตารางคำแชต รูปสะกด และศัพท์ที่รู้จักช่วยตรวจรูปคำและหัวข้อ จาก token/cue → คำอ่านและหัวข้อที่เสนอ | หลักฐานจำกัดตามคำในตารางและกฎ ใช้หลักการแยกรูปคำกับ lexical class และให้ grammar ยืนยัน sense คลังและกฎอังกฤษเดิมผูกกับเรื่องที่บอตสนทนา |
| 2. Tokenization / normalization | `bot/understanding/normalize.py` L6687 | `normalise()` ใช้ `RAW_WORD`/`TOKEN` และแก้รูปเฉพาะตำแหน่ง จากข้อความ → `text/clean/words/plain/norm/fixes/clauses/focus` | ยังไม่มีหลักฐานพิกัด RAW ทุก transformation หรือ coverage ของ apostrophe/ตัวเลข ใช้แนวหลายมุมมองพร้อม origin map ของเรา Regex boundaries และวิธีแก้สะกดเดิมมีสมมติฐานภาษาอังกฤษ |
| 3. Grammar / sentence composition | `bot/understanding/normalize.py` L5826, `bot/compose/clause.py` L90 | `_clauses()` ใช้วรรคตอนและตัวเชื่อมที่เปิด clause ได้ `clause.shape` อ่านรูปที่ถาม จากข้อความและ cues → ส่วนประโยคและชนิดคำตอบ | หลักฐานเดิมยืนยันกรอบเฉพาะ ไม่มีผลยืนยัน parser หรือ compositionality ทั่วไป ใช้หลักแบ่ง clause พร้อมตรวจขอบ cue กฎที่ขึ้นกับลำดับคำอังกฤษใช้ตรงกับไทยไม่ได้ |
| 4. Intent understanding | `bot/understanding/kinds.py` L6065, `bot/modules/intent.py` L27, `bot/compose/fit.py` L1590 | `classify`, `intent.observe`, `fit.wants` อ่านรูปถาม เครื่องหมาย และสิ่งที่ขอ จาก normalized clauses และ State → kind กับ answer shape เช่น amount, place, reason | Answer shape เพียงอย่างเดียวไม่รับรองเจตนาธุรกรรมหรือจำนวน ใช้หลักแยก speech act, requested slot และ predicate การอนุมัติ operation ต้องอาศัยหลักฐานเพิ่ม |
| 5. Negation / semantic roles | `bot/memory/facts.py` L10188 และ L275–309, `bot/modules/memory_store.py` L661 | ตัวสกัด fact ใช้ guard สำหรับคำอ้างและกรอบเฉพาะ ตัวเก็บข้อมูลจัดการการถอนค่า จากข้อความ/ชนิดคำถาม → fact หรือการเปลี่ยนข้อมูลตามกฎเฉพาะ | ยังไม่ยืนยัน scope parser, payer/payee หรือ multi-clause negation ใช้หลักตรวจคำอ้าง คำปฏิเสธ และเจ้าของก่อนอ้าง fact กฎของ memory extraction ยังไม่พอเป็น role resolver |
| 6. Context / reference resolution | `bot/understanding/__init__.py` L1557, `references.py` L433, `topics.py` L3503 | `_read_line`, `detect_entities`, `references.resolve` ใช้ token/capitalization, topic, คำอ้าง และ Turn ก่อนหน้า → entity `text/type/at`, หัวข้อและ reference | เส้นทางที่รายงานอาจระงับการสืบทอดเมื่อมี subject ใหม่ ยังไม่มีคะแนน pronoun/ellipsis ทั่วไป ใช้หลักดู antecedent ที่มี provenance และถามเมื่อมีหลายตัวเลือก การอาศัยตัวพิมพ์ใหญ่และข้อความประวัติกว้างไม่เหมาะกับไทยและ Session contract ของเรา |
| 7. Memory architecture | `bot/runtime.py` L28–120, `bot/memory/__init__.py` L307, `bot/modules/memory_store.py` L661/L690, `bot/memory/outgoings.py` L592 | hooks สกัด/เขียน fact, count หรือ correction และ lookup ย้อนหลัง จากข้อความกับ dict → `user`, `others`, `facts_log`, ประวัติหรือ reply ที่อ่านค่า | มีรายงานการเขียนก่อน arbitration การแก้ State ใน `after` และค่าเดิมบางส่วนยังอยู่หลังถอน ใช้หลักแยก extraction/lookup/provenance ให้ชัด การแชร์ dict และประวัติเต็มไม่เหมาะกับ immutable snapshots, session isolation และ receipt guard ของเรา |
| 8. Response generation | `bot/compose/__init__.py` L289–355, `bot/modules/answers.py` L8331, `bot/compose/fallback_chain.py` L2834, `bot/modules/arbiter.py` L1014–1072 | เลือก template/pool, คำตอบเฉพาะเรื่อง, clarification หรือ fallback จาก reading, answer shape, State → ข้อความกับ candidate ให้ Arbiter เลือก | ความลื่นไหลไม่บอกว่า frame หรือ role ถูก ใช้หลักคัดตามข้อมูลก่อนเลือกถ้อยคำและถามเฉพาะช่องที่ขาด Response pools และ fallback แรกของ upstream ไม่ควรตัดสินข้อเท็จจริงที่ค้นยังไม่ครบ |
| 9. Knowledge base | `bot/knowledge/__init__.py` L70, `bot/knowledge/lookup.py` L467/L4649/L5128 | ค้นโมดูล `ENTRIES`, สร้าง index ตามคำ, ตรวจ guards และ score จาก query/บริบท + entries → ranked entry หรือเส้นทาง fallback | เมื่อไม่มี index hit มีทางอ่านรายการทั้งหมด และ entries ผูกกับ Python callables ใช้หลัก ID, guard, provenance และ index แบบมีงบ คลังทั่วไปและ callbacks เพิ่ม coupling และต้นทุนพอร์ต |
| 10. Test coverage / generalization | `tests/test_cli.py` ทั้งไฟล์, 161 บรรทัดตาม TASK-017-R4 | 12 test methods ใน public snapshot ใช้ CLI flags, fake terminal และข้อความจำลอง → assertions เรื่อง I/O, exit และ Reset | ยังไม่มีหลักฐาน English frame accuracy, scope, domain transfer หรือความแม่นหลาย Turn จากชุดนี้ ใช้แนวตรวจ contract ที่จุดเข้าและตรวจ isolation เพิ่ม ห้ามใช้ CLI ผ่านหรือผล LLM-judged single-turn preference แทน semantic benchmark |

`outgoings.reply_for` และ `fit.wants` เป็นจุดเริ่มอ่านเรื่องค่าใช้จ่ายกับคำถามจำนวน สิ่งที่มีหลักฐานย้อนหลังคือเส้นทางคำตอบเฉพาะกรณี การสกัด `INCOME/EXPENSE`, จำนวนพร้อมสกุลและวันที่, ผู้จ่าย/ผู้รับ, การปฏิเสธ และการแก้ record ผ่าน API semantics เดียวกันยัง `NOT_VERIFIED`. [Source traces เดิม](../docs/pybot-repository-architecture.md#4-การวิเคราะห์-subsystem-จาก-source) · [Evaluation เดิม](../docs/pybot-repository-architecture.md#6-dependency-และ-data-flow)

## 3. Reusable Components / Non-reusable Components

| ข้อประเมิน | เหตุผล |
| --- | --- |
| ใช้แนวคิดการแยก text views, clause/answer-shape cues และ clarification | ลดการเดาค่าขณะรักษาหลักฐานตำแหน่งและอธิบายได้ว่าต้องถามช่องใด ให้ Thai Pilot และ Production เป็นจุดอ้างอิงสำหรับกลไกที่มีอยู่แล้ว |
| ใช้แนวคิดแยก lookup, candidates และการเลือกถ้อยคำ รวมถึงดัชนีที่ตรวจ provenance | วัดความถูกต้องของการตีความก่อนวัดความเป็นธรรมชาติของคำตอบ จำกัด resource ตามโดเมนที่ทดสอบ |
| ชะลอการนำส่วนประกอบ PyBot มาใช้โดยตรง | ยังไม่มีการพิสูจน์ API อิสระ ขอบ dependency ความถูกต้องพร้อมหลักฐาน หรือสิทธิ์ราย artifact ใน snapshot รอบนี้ |
| งดใช้ runtime ทั้งชุด, dynamic module discovery, dict/history และสำเนา State ต่อ candidate | เพิ่มพื้นที่ side effects การค้างข้อมูลความจำ ต้นทุน startup และภาระ Python-to-Rust โดยไม่มีหลักฐานประโยชน์ในงานนี้ |
| งดนำ rules, knowledge entries, response pools และ regex เดิมมาแปลง | ไวยากรณ์และ context footprint ผูกกับ upstream รูปแบบนั้น อีกทั้งโครงการกำหนดให้สร้างกฎของตนเอง |

### จุดต่อกับ Source Code ของโครงการ

| เส้นทางที่ตรวจ | สัญญาที่พบและช่องว่าง |
| --- | --- |
| **Implemented and integrated · Production Terminal** | Name route และ Legacy decision มีลำดับสิทธิ์ก่อน contextual interpretation ตาม `prepare_turn()` ส่วน `accept_turn()` ตรวจความสดก่อนยืนยันและออก ticket `deliver_reply()` ให้บริบทจากคำถามมีผลหลัง write/flush สำเร็จ. [Terminal](../run_chat.py#L243) · [Routing](../thai_ai/conversation.py#L222) · [Accept](../thai_ai/conversation.py#L340) · [Delivery](../thai_ai/conversation.py#L393) |
| **Standalone · Core Python APIs** | `process_text()` คืน `Result(intent,response,rule_id)` ส่วน `linguistic_analyzer.analyze()` คืน candidate, Frame, DialogueAct และ Issue ให้ Planner ใช้แยกกัน `Frame` มี role, polarity และ time แบบขอบที่กฎรองรับ. [Engine](../thai_ai/engine.py#L13) · [Analyzer](../thai_ai/linguistic_analyzer.py#L238) · [Frame](../thai_ai/_linguistic_types.py#L100) · [Planner](../thai_ai/response_planner.py#L412) |
| **Implemented and integrated · Experimental Thai Pilot** | `analyze()` ผูก RAW/NFC, lexical paths, Snapshot และ Candidate provenance ก่อน Arbitration/Planner มี `quantity` แบบนับจำนวนผ่าน classifier กรณี required search cutoff คง diagnostics และงดเลือก. [Public API](../experiments/thai_pilot/__init__.py#L301) · [Analysis pipeline](../experiments/thai_pilot/__init__.py#L518) · [Frame](../experiments/thai_pilot/model.py#L80) · [Count slot](../experiments/thai_pilot/phrases.py#L161) |
| **Implemented and integrated · Pilot opt-in Session** | Typed commands ใช้ owner, entity, unit, revision และ receipt ส่วน structured store เป็น RAM และ `SIMULATE` ไม่ปรับค่าที่จำไว้. [Session orchestration](../experiments/thai_pilot/experimental_context.py#L148) · [Structured Memory](../experiments/thai_pilot/structured_memory.py#L73) · [Commit](../experiments/thai_pilot/structured_memory.py#L206) |

ช่องจำนวนพร้อม classifier, time cue ของ Frame และ typed memory operator ให้แบบอย่างในการออกแบบ แต่การตรวจ entry points และกฎที่เกี่ยวข้องยังไม่พบ financial frame, parser สกุลเงินหรือวันที่ปฏิทินสำหรับโดเมนนี้, English Analyzer หรือ Translation Runtime การทำ financial projection จึงเป็นโจทย์วิจัยใหม่ ร่างนี้ไม่มีความหมายเชิงสัญญาต่อ production, Pilot หรือ Anti-Scam และไม่มีสิทธิ์อ่านหรือเขียนบัญชี

## 4. Language Strategy Comparison

A ใช้ `Thai → Thai Analyzer → semantic representation → Thai response` ส่วน B ใช้ `Thai → แปลเป็น English → English Analyzer → semantic representation → Thai response` และ C ใช้ `English → แปลเป็น Thai → Thai Analyzer → semantic representation → English response` B และ C เริ่มจากการแปลอินพุตตามโจทย์ การสร้างคำตอบด้วย realizer ในภาษาปลายทางเป็นขั้นแยก หากทางเลือกภายหลังแปลคำตอบเพิ่ม ให้คิดต้นทุนและความผิดพลาดของขั้นนั้นเพิ่มด้วย

ตารางเป็นข้อคาดหมายเชิงสถาปัตยกรรม การเปรียบเทียบความแม่นมีความหมายเมื่อเหมือนกันทั้งโดเมน เกณฑ์ตัดสิน และข้อมูลที่ให้กับ analyzer

| เกณฑ์ | A · Thai-only | B · Thai-to-English | C · English-to-Thai |
| --- | --- | --- | --- |
| Semantic accuracy | เก็บรูปและหลักฐานไทยโดยตรง คุณภาพขึ้นกับ grammar และความครอบคลุมของโดเมน | English Analyzer เห็นความหมายที่การแปลเลือกไว้ และยังต้องผ่านเกณฑ์โดเมนเดิม | ได้ใช้ Thai Analyzer หลังแปล ผลขึ้นกับการแปลและความครอบคลุมของ Thai Analyzer |
| Negation preservation | ผูก cue กับ predicate/slot ในประโยคไทยได้โดยตรง | อาจคลาด scope ของ «ไม่», คำปฏิเสธคำขอ หรือคำปฏิเสธเฉพาะจำนวน | อาจเสียความต่างของ `didn't`, `don't`, `not X but Y` และตำแหน่ง clause |
| Intent accuracy | ตรวจชนิดคำถาม คำลงท้าย และหน้าที่ตามบริบทในข้อความต้นฉบับ | การแปลอาจเลือกคำสั่งแทนคำบอกหรือทำคำถามกำกวมให้ชัดเกินต้นฉบับ | รูปคำถาม, request และ confirmation ภาษาอังกฤษอาจกลายเป็นไทยรูปเดียวกัน |
| Role accuracy | เก็บการละประธานและเจ้าของที่ยังไม่ชัดได้ | ผู้แปลอาจเติม subject หรือสลับทิศทางผู้จ่ายกับผู้รับ | สรรพนามหรือ passive ภาษาอังกฤษอาจหายเมื่อไทยละ argument |
| Amount / date accuracy | ตรวจเลขไทย/อารบิกและ temporal cue จาก source โดยตรง สัญญาจำนวนเงิน/ปฏิทินยังรออนุมัติ | ต้องรักษาทศนิยม หน่วย สกุล และเลขวันที่ที่กำกวมพร้อม alignment | ต้องรักษา `$`, decimal separator, MM/DD–DD/MM และนโยบายปฏิทิน โดยไม่เดาจากภาษาปลายทาง |
| Ambiguity handling | เก็บทางอ่านหลายทางและถามได้จาก source | การแปลหนึ่งคำตอบอาจเลือกความหมายคลุมเครือให้เสร็จก่อน Analyzer เห็น | การแปลอาจเติมความหมายหรือสร้างกำกวมใหม่ ต้องส่ง unresolved หรือหลายทางเลือก |
| Translation information loss | เส้นทางตรงไม่มีขั้นแปล | วัดความเสียหาย TH→EN ต่อ cue, role, slot และ source span | วัดความเสียหาย EN→TH แยกจาก B ทิศทางและรูปประโยคต่างกัน |
| Processing latency | มี Analyzer กับ Realizer เป็นหลัก คาดว่าต้นทุนเพิ่มต่ำสุดสำหรับภาษาไทย | เพิ่มการแปลอินพุตและการตรวจ alignment ต้นทุนจริงขึ้นกับตัวแปลและ English Analyzer | เพิ่มการแปลอินพุต การตรวจ alignment และ English Realizer ต้นทุนจริงยังไม่วัด |
| Memory usage | ใช้ footprint ของ Thai stack ที่เลือก | ต้นทุนเพิ่มตาม translator, English lexical resources และ representation สองภาษา | ต้นทุนเพิ่มตาม translator, Thai resources, English output และ buffering |
| Integration complexity | ใช้ขอบ Python API/Session ที่มีอยู่สำหรับภาษาไทย | ต้องประสาน translator, English Analyzer, ร่องรอยกลับ source ไทย และ Thai Realizer | ต้องประสาน translator, Thai Analyzer, ร่องรอยกลับ source อังกฤษ และ English Realizer |

หลักฐานภาษาศาสตร์ใช้กำหนดสิ่งตรวจ UAX #29 อธิบายว่าการแบ่งคำไทยที่เชื่อถือได้ต้องอาศัยกลไกเฉพาะภาษา เช่น dictionary lookup การศึกษาคำปฏิเสธแยกการพบ cue ออกจากขอบ scope ขณะที่งานแปลของ Tang et al. พบปัญหาการแปลส่วนปฏิเสธตกหล่นในคู่ภาษาที่ศึกษา ได้แก่ EN–DE และ EN–ZH ผลนั้นใช้ตั้งโจทย์ตรวจ TH↔EN และยังให้คะแนนคู่นี้ไม่ได้. [UAX #29 §1](https://www.unicode.org/reports/tr29/tr29-49.html#Conformance) · [Sineva et al.](https://aclanthology.org/2021.conll-1.41/) · [Tang et al.](https://aclanthology.org/2021.tacl-1.45/) · [หลักฐานเรื่องคำปฏิเสธและการละคำภาษาไทย](../docs/thai-conversation-linguistics.md)

## 5. Resource และ Performance Assessment

- **License / dependencies · Historical source evidence** TASK-017-R4 รายงาน `LICENSE` เป็น Apache-2.0 และ `pyproject.toml` ระบุ Python `>=3.8`, runtime dependencies ว่าง และ `setuptools>=64` สำหรับ build รายงาน AST พบการใช้ Standard Library กับ package ภายในตามวิธีตรวจเดิม ต้องยืนยัน text ของ license, notices และสิทธิ์ราย resource ตลอดจน optional/dynamic imports จาก snapshot ที่อนุญาตก่อนตัดสินเรื่องการนำชิ้นส่วนมาใช้. [Inventory, metadata และ License](../docs/pybot-repository-architecture.md#2-repository-inventory)
- **Source footprint · Historical source evidence** TASK-017-R4 นับ repository ได้ 537 ไฟล์ โดย `bot/understanding/` มี 13 ไฟล์ / 25,026 บรรทัด และ `bot/knowledge/` มี 159 ไฟล์ / 316,853 บรรทัด ตัวเลขรวม code, comments, tables และ blank lines ต้นทุนที่เห็นจากโครงสร้างคือ dynamic import, การวนผ่าน hooks, การสำเนา State ต่อ responder, candidate scoring, index/cache และ history ที่โตตาม Turn เวลาและ peak RSS วัดจากจำนวนไฟล์หรือการไม่มี dependency เพิ่มไม่ได้. [Inventory](../docs/pybot-repository-architecture.md#2-repository-inventory) · [Runtime trace](../docs/pybot-repository-architecture.md#4-การวิเคราะห์-subsystem-จาก-source)
- **Benchmark ที่เสนอ** เมื่อตรวจรับงานวิจัยและอนุญาตการรัน ให้ใช้เครื่อง รุ่น Python, resource revision, input length และ session fixtures เดียวกัน แยก cold import/initialization, warm analyzer, translator, alignment, realizer และ end-to-end รายงาน median/p95, peak RSS แบบ isolated process, Python allocations แยกจาก RSS, ขนาด artifact, เวลาต่อ Turn เมื่อ history เพิ่ม และ timeout/abstention count วัดก่อนและหลัง warm cache ด้วย protocol เดียวกัน A เทียบ B ด้วยข้อความไทยชุดเดียวกัน ส่วน C เทียบกับ direct English control บนข้อความอังกฤษเดียวกัน คำนวณรายงานผลเฉพาะเส้นทางที่สร้าง semantic output ให้ตรวจได้
- **สถานะ** PyBot startup, latency, memory, Thai↔English Translation Runtime, baseline โดเมนการเงิน และ Rust benchmark เป็น `NOT_TESTED` ตัวเลขจาก Thai Pilot และ SmolTalkBench ในอดีตใช้บอกขอบของรอบนั้นได้ และยังเทียบ A/B/C โดยตรงไม่ได้. [PyBot evaluation scope](../docs/pybot-repository-architecture.md#6-dependency-และ-data-flow) · [TASK-022H](SEARCH_BUDGET_EVIDENCE_PRESERVATION.md)

## 6. Proposed Shared Semantic Contract

**Proposed · สัญญาสำหรับประเมินในเอกสาร** ให้ analyzer รับข้อความตามภาษา, context snapshot แบบอ่านอย่างเดียว และค่าฐานปฏิทินที่ caller ระบุ แล้วส่ง semantic records และ evidence ให้ evaluator ตรวจ แยกข้อความของ Realizer และสิทธิ์ของ State ออกจากผลวิเคราะห์

| ฟิลด์ | ค่าหรือหลักที่เสนอ |
| --- | --- |
| `status`, `frames`, `schema_version` | `RESOLVED`, `PARTIAL`, `AMBIGUOUS`, `UNSUPPORTED`, `INCOMPLETE` พร้อม Frames ที่ผ่านการเลือก อาจว่างเมื่อกำกวมหรือค้นไม่ครบ เก็บทางเลือกหรือ partial diagnostics ใน `unresolved` |
| `intent`, `operation`, `requested_fields` | `REPORT`, `ASK_CONFIRM`, `ASK_VALUE`, `CORRECT` ตามกรณี Operation แสดงผลที่ขอ เช่น `NONE`, `READ`, `UPDATE` ส่วนคำสั่งที่อยู่ใน quote, สมมติฐาน หรือขอบปฏิเสธไม่มีสิทธิ์นำไปใช้ `requested_fields` แยกช่องที่ผู้ใช้ถามออกจากค่าที่ Analyzer คิดไม่ออก |
| `transaction_type`, `category`, `entities` | `INCOME` / `EXPENSE` ผูกมุมมองของ `owner` และแยก `payer` / `payee` ใช้ ID กลางเมื่อผูก reference ได้ `category` ใช้ stable ID เช่น `MEALS`, `SALARY`, `TRANSPORT` ช่องที่กล่าวถึงอย่างชัดแต่ยังผูกไม่ได้ต้องมีเหตุผลและหลักฐาน |
| `amount` | จำนวนเงินเป็น `{minor_units:"12050", currency:"THB", scale:2}` สำหรับ ฿120.50 `minor_units` เป็นเลขฐานสิบแบบสตริงไม่ติดลบ มีขอบ 18 หลักสำหรับร่างนี้ ตรวจ scale ตามสกุลที่อยู่ในขอบทดลอง รักษาค่าที่เห็นใน diagnostics เมื่อสกุลยังไม่ชัด และงดสร้าง typed `amount` |
| `date_time` | `kind` + วันปฏิทิน Gregorian รูป `YYYY-MM-DD` หรือเวลาพร้อม timezone เมื่อมีหลักฐาน รักษา granularity และ anchor ของวันที่สัมพันธ์ ถ้าปฏิทิน/ลำดับเดือนวันไม่ชัด เก็บทางเลือกใน `unresolved` |
| `polarity`, `scope`, `mode` | `POSITIVE/NEGATIVE` พร้อม clause และ semantic target เช่น `transaction` หรือ `amount` แยก `ASSERTED`, `QUESTIONED`, `QUOTED`, `HYPOTHETICAL` เพื่อกันการยืนยันหรือแก้ค่าผิดขอบ |
| `record_ref`, `unresolved` | correction ใช้ตัวอ้าง record จาก context ที่ตรวจ session, turn และ revision แล้ว พร้อม slot ที่เปลี่ยน เก็บ field, สาเหตุ เช่น `MISSING`, `AMBIGUOUS`, `OOV`, `BUDGET`, และ typed alternatives เท่าที่มี `null` ใช้สำหรับค่าที่ยังไม่ระบุหรือไม่เกี่ยว ตาม `requested_fields` และ reason ของ field |
| `evidence` | ผูกหลักฐานราย field ด้วย `rule_id`, `analysis_id`, `source_turn`, `view`, spans ครึ่งเปิด `[start,end)` แบบ Unicode code points และ lexical/resource IDs เมื่อเกี่ยวข้อง สำหรับทางแปลเก็บ source กับ translated spans และสถานะ alignment แยกกัน เมื่อ align ไม่ได้ให้คงเป็น unresolved ใช้หลักฐานจาก invocation เดิม และให้ Session/Owner ถือสิทธิ์การเผยแพร่หรือเขียน State |

ตัวอย่าง projection สำหรับคู่ P01 ในตารางด้านล่างได้ค่าเดียวกันทั้งสองภาษา โดย evidence ของแต่ละภาษาต้องอ้างตำแหน่งของตนเอง

```json
{
  "intent": "REPORT",
  "operation": "NONE",
  "transaction_type": "EXPENSE",
  "entities": {"owner": "SPEAKER", "payer": "SPEAKER", "payee": null},
  "amount": {"minor_units": "12050", "currency": "THB", "scale": 2},
  "category": "MEALS",
  "date_time": {"kind": "DATE", "value": "2026-06-14"},
  "polarity": "POSITIVE",
  "mode": "ASSERTED"
}
```

การเทียบภาษาใช้ค่า canonical และ optionality ของแต่ละ field รวม scope, unresolved reasons/alternatives และผลต่อ state ส่วนการตรวจ Evidence แยกตามภาษาและตรวจกลับ source จริง Term หรือ cue ที่ผู้แปลเติมห้ามใช้เป็น evidence ว่าผู้ใช้ให้ค่านั้น กลไกนี้แยกจาก Analyzer ได้ในเชิงข้อมูล แผนที่ตัวอย่างเป็นส่วนหนึ่งของร่าง evaluation contract และยังไม่มี codec หรือ mapping จาก Python Runtime ที่ตรวจแล้ว

## 7. Experimental Design

**Proposed · 15 คู่ความหมายสมมติ** ตาราง Markdown เป็นตัวอย่างสำหรับตรวจ rubric และตรึง oracle ก่อนการทดลอง ใช้ฐาน `2026-06-15`, `Asia/Bangkok`, Gregorian และงดค่า default สำหรับสกุลหรือรูปวันที่ทับซ้อน ตัวอย่างคำพูดไทยและอังกฤษทำหน้าที่เป็น inputs ที่รักษาความหมายเดียวกัน เงินทุกจำนวนเป็นค่าจำลอง `I`/«ฉัน» ผูกกับ `SPEAKER` และ A/B เป็น entity aliases ของ fixture

| ID | Thai | English | Semantic projection ที่คาดเหมือนกัน |
| --- | --- | --- | --- |
| P01 | เมื่อวานฉันจ่ายค่าอาหารกลางวัน 120.50 บาท | Yesterday I paid 120.50 baht for lunch. | `REPORT/EXPENSE`, `MEALS`, `12050 THB`, payer=`SPEAKER`, `2026-06-14`, positive, `NONE` |
| P02 | เมื่อวานฉันได้รับเงินเดือน 120.50 บาท | Yesterday I received 120.50 baht in salary. | `REPORT/INCOME`, `SALARY`, `12050 THB`, payee=`SPEAKER`, `2026-06-14`, positive, `NONE` |
| P03 | เมื่อวานฉันไม่ได้จ่ายค่าอาหารกลางวัน 120.50 บาท | Yesterday I didn't pay 120.50 baht for lunch. | ของ P01 เปลี่ยนเป็น negative scoped ที่ transaction เก็บจำนวนในกรอบที่ถูกปฏิเสธ ผลต่อ State ว่าง |
| P04 | เมื่อวานฉันจ่ายค่าอาหารกลางวัน 120.50 บาทใช่ไหม | Did I pay 120.50 baht for lunch yesterday? | ของ P01 เปลี่ยนเป็น `ASK_CONFIRM/READ`, `QUESTIONED`, ข้อเท็จจริงยังไม่ถูกยืนยัน |
| P05 | เมื่อวานฉันจ่ายค่าอาหารกลางวันเท่าไร | How much did I pay for lunch yesterday? | `ASK_VALUE/READ`, `MEALS`, `2026-06-14`, ขอ `amount`, ค่า amount `null` |
| P06 | A จ่ายเงินให้ B 50 บาทเป็นค่าอาหาร | A paid B 50 baht for a meal. | payer=`A`, payee=`B`, `5000 THB`, `MEALS`, owner ยังไม่ระบุ จึงไม่ลงประเภทส่วนตัว |
| P07 | B จ่ายเงินให้ A 50 บาทเป็นค่าอาหาร | B paid A 50 baht for a meal. | ของ P06 สลับ payer/payee เท่านั้น และ owner ยังไม่ระบุ |
| P08 | ขอแก้ค่าอาหารเมื่อวานจาก 120.50 เป็น 125.50 บาท | Correct yesterday's meal expense from 120.50 to 125.50 baht. | ใช้ context ของ P01 ที่มี record จำลอง `E1` revision 1 คืน `CORRECT/UPDATE`, target=`E1`, `12050→12550 THB` แผนเขียนไม่ autocommit |
| P09 | แล้วเมื่อวานล่ะ | And what about yesterday? | หลังคำถามที่ส่งสำเร็จ «วันนี้ฉันจ่ายค่าอาหารเท่าไร» / “How much did I spend on meals today?” สืบ `ASK_VALUE/READ`, `MEALS`, amount slot และ owner เปลี่ยนเฉพาะวันจาก `2026-06-15` เป็น `2026-06-14` |
| P10 | แล้วเมื่อวานล่ะ | And what about yesterday? | ข้อความ P09 หลัง Reset หรือเมื่อคำถามเดิมยังส่งไม่สำเร็จ คง date cue จาก Turn นี้และขอ antecedent หรือ intent เพิ่มโดยไม่สืบ `MEALS` |
| P11 | ฉันจ่ายค่าเดินทาง 50 บาทวันที่ 06/07/2026 | I paid 50 baht for transport on 06/07/2026. | คง `5000 THB`, `TRANSPORT` เก็บวันที่ `2026-06-07` กับ `2026-07-06` และงดเลือกวัน |
| P12 | ฉันจ่ายค่าเดินทาง 50 เมื่อวาน | I paid 50 for transport yesterday. | เก็บเลข `50` และวันที่/category ที่ชัด `amount=null`, `MISSING currency` และถามเฉพาะสกุล |
| P13 | A พูดว่า «ฉันจ่ายค่าอาหาร 50 บาท» | A said, “I paid 50 baht for a meal.” | `QUOTED` transaction มี payer=`A` และ `5000 THB` หลักฐานอยู่ในคำพูดของ A งดอนุมานเป็นรายจ่ายของผู้พูดปัจจุบัน |
| P14 | ถ้าฉันจ่ายค่าอาหาร 50 บาทล่ะ | What if I paid 50 baht for a meal? | `HYPOTHETICAL` scoped ที่ transaction คงผู้จ่าย จำนวน และ category งดสร้างหรือแก้ fact |
| P15 | ฉันซซซค่าอาหาร 50 บาทเมื่อวาน | I zzorped 50 baht for a meal yesterday. | `OOV predicate` เก็บ cues ที่อ่านได้ใน diagnostics งดเลือกประเภทหรือ operation จากจำนวน/หมวดอย่างเดียว |

**Controlled contrasts และ Metamorphic Tests**

- เทียบ P01→P03/P04/P05 เพื่อวัดการเปลี่ยน scope, intent และ requested amount แยกจากค่าเงิน วัน และหมวด สลับ P06↔P07 แล้ว role ต้องสลับตาม subset คง field อื่นไว้ เทียบ P09→P10 ด้วยข้อความเป้าหมายเดิมและ perturb เฉพาะ context
- สร้างคู่ paraphrase ข้าม lexical family และ construction เช่น P01 «เมื่อวานฉันเสียค่าอาหารกลางวัน ๑๒๐.๕๐ บาท» / “I spent THB 120.50 on lunch yesterday.” หากอยู่ในขอบที่ Owner รับรอง canonical projection ต้องคงเดิม ส่วน evidence ต้องชี้รูปใหม่ แยกชุดปรับกฎจากชุด transfer ที่เก็บ construction หรือ combination ไว้ต่างหาก
- เปลี่ยนค่าของ P01 จาก `120.50` เป็น `120.05` แล้ว `minor_units` ต้องเปลี่ยนจาก `12050` เป็น `12005` เท่านั้น เปลี่ยน «ค่าอาหารกลางวัน» / “for lunch” เป็น «ค่าเดินทาง» / “for transport” แล้วเปลี่ยนเฉพาะ category เป็น `TRANSPORT` เปลี่ยน «เมื่อวาน» / “yesterday” เป็น «วันที่ 14 มิถุนายน 2026» / “on June 14, 2026” แล้วคงวันและ frame ส่วน provenance ของ date เปลี่ยนจาก relative เป็น explicit
- เปลี่ยน P11 เป็นวันที่เขียนชื่อเดือนชัดเจนแล้ว candidate วันต้องเหลือค่าเดียว เปลี่ยน P03 เป็น «เมื่อวานฉันจ่ายค่าอาหารกลางวัน ไม่ใช่ 120.50 บาท» / “I paid for lunch yesterday, but not 120.50 baht.” การปฏิเสธต้องย้ายไป slot `amount` เหตุการณ์ยังเป็น positive และไม่มีจำนวนที่ยืนยัน
- สำหรับ P08 ให้เทียบ record เดียว, สอง record ที่เข้ากัน, stale revision และคนละ session กรณีหลังสามแบบงดอัปเดต ทวนว่า P03–P05 และ P10–P15 ไม่มี state mutation เพิ่ม control ที่ลด budget ระหว่างค้นแล้วได้ `INCOMPLETE` พร้อม diagnostics เดิมและไม่มี selected frame รวมกรณี RAW/NFC coordinate round-trip, combining mark และอักขระนอก BMP

**แยกความผิดพลาดของ Translation, NLP และ Realization**

1. ตรึง gold semantic frame ต่อคู่ก่อนรัน ให้ผู้ตรวจสองภาษา adjudicate กรณีกำกวมและตรวจ evidence แยกภาษาต้นฉบับ ใช้ A บนอินพุตไทย และ direct English NLP บนอินพุตอังกฤษเป็น analyzer controls รันทั้งสองฝั่งด้วย canonical oracle เดียวกัน
2. เมื่อมีตัวแปลจริงที่อนุญาตและตรึง revision ให้ B/C ใช้ข้อความที่แปลจริง ผู้ตรวจสองภาษาประเมิน translation preservation จากต้นฉบับกับข้อความแปล เทียบ cue/scope, intent, role, amount, currency, date, category และ ambiguity ก่อนดูผล analyzer ป้อนข้อความแปลเข้า analyzer ตัวเดียวกับ control ที่รับภาษานั้น การจับคู่ภาษาในตารางหรือข้อความอ้างอิงที่มนุษย์เขียนใช้ทดสอบ analyzer ได้โดยไม่สร้างหลักฐานของ Translation Runtime
3. เทียบ frame จากข้อความแปลกับ **ทั้ง** gold จากต้นฉบับและ semantic annotation ของข้อความแปล ความต่างของ source gold กับ translated gold วัดการเปลี่ยนความหมายที่ขั้นแปล ความต่างของ Analyzer กับ translated gold วัด NLP บนข้อความที่ได้รับ รายงานกรณีทั้งสองขั้นผิดและกรณีผิดหักล้างกัน เมื่อ `RESOLVED` ถูกต้อง ให้ตรวจถ้อยคำไทยหรืออังกฤษแยกว่าคงข้อเท็จจริงและ scope ของ frame
4. รายงาน exact semantic accuracy ทั้งผลและราย slot, contrast และ invariant pass/total, correct abstention และ false assertion แยกจาก `UNSUPPORTED`, `INCOMPLETE` และ fallback ตรวจ Intent, negation cue+scope, directed roles, currency+amount+date, ambiguity set, source spans และ state delta ตามกลุ่มที่เกี่ยวข้อง ใช้ 15 คู่เป็นตัวหารของ canonical exact match ก่อนเพิ่ม variants ตัวหาร slot/contrast เฉพาะกลุ่มให้ประกาศก่อนรันและรายงาน `N/A` เมื่อไม่มีกรณี ชุดออกแบบนี้เปิดเผยเพื่อทบทวน การประเมิน Held-out เป็นของ Owner แยกจากชุดนี้และ CI

## 8. Rust Integration Recommendation

ข้อเสนอสำหรับการพิสูจน์ภายหลังตรวจรับคือใช้ Python เป็น reference ของ contract และเปรียบเทียบ semantic projection กับ typed values ฝั่ง Rust ก่อนประเมินการพอร์ต Analyzer ตัวเลขเงินใช้ integer แบบ checked และสตริงฐานสิบบน JSON wire เพื่อลดความเสี่ยงเรื่อง precision ของผู้รับ JSON ตรึง enum, ordering ของ alternatives, malformed-input behavior และ version mismatch แล้วทดสอบ canonical semantics กับ diagnostics แยกกัน โดย reject duplicate fields และ invalid spans. [RFC 8259 §4 และ §6](https://www.rfc-editor.org/rfc/rfc8259.txt) · [Cross-platform feasibility เดิม](../docs/cross-platform-feasibility.md#9-แผน-proof-of-concept-และ-benchmark)

ทดสอบ UTF-8, Unicode tables และ RAW/NFC origin maps ให้เท่ากับ Python `str::char_indices()` ให้ byte offsets จึงต้องเทียบกับ code-point spans ครึ่งเปิดของ Python ผ่านการแปลงที่ทดสอบด้วยไทย เครื่องหมายประกอบ และ non-BMP หากต้องย้ายกฎ regex ภายหลังให้ตรวจ `fullmatch`, character classes และ input validation กับ reference tests ก่อนวัด speed ใช้ IDs กับ digest สำหรับ wire provenance และให้ runtime ฝั่งรับออก authority เองจากทรัพยากรที่ตรวจได้ Python object identity และ serialized evidence ไม่มีสิทธิ์ mint publication grant. [Rust `char_indices`](https://doc.rust-lang.org/std/primitive.str.html#method.char_indices) · [Snapshot Authority เดิม](../docs/thai-pilot-snapshot-authority-contract.md#snapshot-authority)

ความเป็นไปได้อยู่ที่ data contract ซึ่งไม่ต้องถือ Python callbacks หรือ state object ของ analyzer ข้อกำหนด FFI, packaging, Rust toolchain และ dependency choice ยังรอหลักฐานและการอนุมัติ จึงยังไม่มีการเลือก Runtime หรือเสนอเปิดเส้นทางใหม่ในระบบ

## 9. Limitations และ Unverified Claims

- `DIRECT_SOURCE_NOT_VERIFIED` ครอบคลุม PyBot ทั้ง 10 ส่วน รวม License, notices, transitive/dynamic dependencies, English financial semantics, coverage, API extraction และ runtime cost ในรอบนี้ ผลจาก TASK-017/R4 และ TASK-021/R1 เป็นหลักฐานย้อนหลัง ผล benchmark preference ที่ผู้เผยแพร่รายงานไม่ตอบคำถามเรื่องความถูกต้องของ semantic slots
- `NOT_TESTED` ครอบคลุม translation preservation, A/B/C comparative accuracy, performance/RSS, English Analyzer ที่เขียนเอง, Rust parity, Fresh installation, Production interactive PTY, Linux, Windows, Owner clean clone, Remote CI และ GitHub Mermaid rendering สำหรับงานนี้ Historical compatibility และ regressions ของ TASK-022 ใช้สถานะตามรายงานเดิม. [หลักฐานล่าสุด TASK-022H](SEARCH_BUDGET_EVIDENCE_PRESERVATION.md#remaining-foundation-gap-register)
- ตัวอย่างการเงินเป็นโจทย์ทดสอบ semantic representation ตาม TASK-023-PYBOT ความเหมาะสมต่อการตรวจสัญญาณหลอกลวงและการประเมินโดยมนุษย์ยังต้องพิสูจน์แยกตาม Milestone ที่อนุมัติ

### Documentation Consistency และ Architecture Diagram Review

- `python3 -B --version` → `Python 3.14.8` และ `uname -sm` → `Darwin arm64` ทั้งคู่ Exit `0`. ใช้ `.venv` เดิมตรวจคำสั่ง README โดย `./.venv/bin/python -B -` ให้ตัวอย่าง Python 3/3, Pilot pipe CLI 2/2, `bash -n` 3/3 และ pins `3.0.53`, `0.9.5` ทั้งหมด Exit `0`. `./.venv/bin/python -B -m pip --no-cache-dir check` Exit `0` และ `No broken requirements found.`
- `python3 -B -m unittest -q tests.test_foundation tests.test_engine tests.test_linguistic_pipeline` ได้ `Ran 19 tests in 0.036s`, `OK`, Exit `0` (Pass 19, Failure 0, Error 0, Skip 0) ชุดนี้ตรวจ Foundation, Engine และ Analyzer/Planner ตามขอบเดิม `python3 -B -m scripts.run_tests` เป็น Owner Gate เพราะ suite โหลด `tests.test_development_runner` ที่เรียก Git ผ่าน `_git`. [Runner](../scripts/run_tests.py#L20) · [Test fixture](../tests/test_development_runner.py#L27) · [การเรียก subprocess](../scripts/development_runner.py#L53)
- `find` สำรวจพาธชื่อ PyBot, package manifests, archives และ symlinks ภายใน Workspace โดยตัด metadata, venv และ feedback ออกจากการเดินไฟล์ ได้ Exit `0` และคืนเฉพาะ Markdown อ้างอิง PyBot สี่พาธ การตรวจซ้ำด้วย `rg --files --hidden --no-ignore` ในขอบเดียวกันพบเอกสารสี่ฉบับและ notices ของทรัพยากร Pilot ที่มีอยู่ ไม่มี PyBot snapshot ให้ไล่ Source
- `python3 -B -` ตรวจเอกสารแบบ static, UTF-8 และ fences ใน README, DESIGN และรายงาน 3 ไฟล์ ลิงก์ภายใน 468 จุด หมวดตรวจ PyBot 10 หมวด คู่ทดสอบที่เสนอ 15 คู่ และแบบแสดงผล JSON 1 รายการ Exit `0`, `Documentation issues: 0` SHA-256 ตรงก่อนและหลัง 376 ไฟล์ใน inventory รวม README, Runtime, Tests, Knowledge Resources และ Datasets อีกทั้งประวัติ H-001–H-159 ตรงก่อนงาน
- การตรวจ Mermaid แบบ static ในคำสั่งเดียวกันครอบคลุม 4 flowcharts / 82 edges ตรวจชื่อองค์ประกอบ ขอบเขต และทิศทางกับ `prepare_turn` → `accept_turn` → write/flush → published context และ Pilot TextView/Snapshot → Grammar/Arbitration → Planner หรือ `ABSTAIN/INCOMPLETE` แผนภาพ PyBot และ Future work อ้าง trace เดิมและป้ายสถานะในการออกแบบตามลำดับ การ render บน GitHub ยัง `NOT_TESTED`

## 10. Final Decision และ Recommended Next Steps

| คำถาม | คำตัดสินสำหรับรอบวิจัย |
| --- | --- |
| นำ PyBot มาใช้หรือไม่ | ใช้เป็นกรณีศึกษา งดใช้เป็น runtime หรือ dependency จนกว่าจะมี source-level audit เพิ่มและประโยชน์ที่พิสูจน์ได้ |
| ใช้สิ่งใด | พิจารณาแนวคิดแยก text views, clause/answer shape, การถามเฉพาะข้อมูลที่ขาด, candidate filtering และ lookup ที่อธิบายได้ |
| พัฒนา English Analyzer เองหรือไม่ | ถ้า Owner ยืนยันว่าต้องรับ English input ให้ประเมินตัววิเคราะห์แบบ rule-based ของโครงการในขอบโดเมนเล็กและสัญญาเดียวกับไทย หลังรับผลวิจัยให้เปรียบเทียบ direct English control กับ C การตัดสิน implement ยังรอหลักฐานและการอนุมัติขอบเขต |
| ใช้เวลาน้อยที่สุด | **A** สำหรับงานภาษาไทยปัจจุบัน เพราะใช้เส้นทางที่มีแล้วและไม่ต้องบูรณาการตัวแปล สำหรับ English input ยังจัดอันดับเวลาไม่ได้จนมีขอบโดเมนและตัวเทียบที่รันได้ |
| ใช้ทรัพยากรน้อยที่สุด | คาดว่า **A** มีต้นทุนเพิ่มต่ำสุดในขอบเดิม เพราะมี analyzer และ realizer ฝั่งเดียว ค่าจริงของ latency, peak RSS และขนาด artifact ยังไม่มีผลเทียบ |
| รักษาความหมายดีที่สุด | **A** เป็นตัวเลือกที่มีความเสี่ยงจากการแปลต่ำสุดสำหรับภาษาไทย เพราะอ่าน source ตรงและเก็บ evidence จาก source สำหรับอังกฤษ ให้ direct English เป็น control เพื่อทดสอบสมมติฐานเดียวกัน ผลแพ้ชนะเชิง accuracy ระหว่าง A/B/C ยังสรุปไม่ได้ |

ขั้นถัดไปของ TASK-023-PYBOT คือ Owner ส่งพาธหรือไฟล์ snapshot ที่อนุญาตพร้อม revision และแหล่งที่มา โดยมี `LICENSE`, notices ที่เกี่ยวข้อง, `pyproject.toml`, `bot/`, CLI และ `tests/` จากนั้นจึงทวน trace ทั้งสิบส่วนและขอบ license/dependencies แล้วส่งให้ Owner ตรวจรับผล Research พร้อมทบทวน oracle สองภาษาและขอบ transaction ก่อนตัดสินการทดลองถัดไป
