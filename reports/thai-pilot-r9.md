# TASK-022-R9 · Thai Orthographic Robustness

## Fresh exploratory oracle

กำหนดหลังตรึง Runtime และก่อนรัน ใช้ข้อความสมมติที่ไม่ได้ใช้ปรับกฎ จัดตำแหน่งตาม NFC และตรวจทั้งความหมายกับการแก้รูปแยกกัน

<!-- r9-fresh-start -->
| ID | ข้อความ | Expected core | Gold spelling |
| --- | --- | --- | --- |
| F01 | «เมื่อเช้าผมเรืยนมา» | LEARN/SPEAKER/PAST/PRIOR | เรืยน→เรียน |
| F02 | «ฉันเบือมากนะ» | BOREDOM/SPEAKER/HIGH | เบือ→เบื่อ |
| F03 | «เขาอ่านช่าวแล้ว» | READ/THIRD_PARTY/COMPLETED/ข่าว | ช่าว→ข่าว |
| F04 | «พรุ่งนี้จะเดนทาง» | TRAVEL/FUTURE/INTENDED | เดนทาง→เดินทาง |
| F05 | «เมื่อวานเขาวง่ิ» | RUN/THIRD_PARTY/PAST | วง่ิ→วิ่ง |
| F06 | «ฉันไปเรียนแล้วและตอนนี้เสยใจ» | LEARN/COMPLETED และ SADNESS/PRESENT | เสยใจ→เสียใจ |
| F07 | «อ่านห นังสือแล้ว» | READ/หนังสือ/COMPLETED | ห นังสือ→หนังสือ |
| F08 | «วันนี้น้องหงุดหงิดดด» | FRUSTRATION/THIRD_PARTY/PRESENT/expressive | — |
| F09 | «เขาอ่านข่าวและฉันกินข้าว» | READ/ข่าว/THIRD_PARTY และ EAT/ข้าว/SPEAKER | — |
| F10 | «เมื่อเช้าไม่ได้วิ่งไหม» | RUN/PAST/NEGATIVE/QUESTIONED | — |
| F11 | «เขากินข่า» | EAT/ข่า หรือ partial โดยเก็บ ข่า ไว้ | — |
| F12 | «เพื่อนผมอ่านจดหมาย» | READ/THIRD_PARTY/จดหมาย หรือ partial โดยเก็บ จดหมาย ไว้ | — |
| F13 | «เขาเหงาหรือป่าว» | LONELINESS/THIRD_PARTY/CONFIRM | — |
| F14 | «เรียกฉันว่าดีจัย» | งดตีความชื่อเป็นอารมณ์ | — |
| F15 | «หนังสือ ๓ เล่ม» | คงจำนวนและหน่วย ไม่ยืนยันเหตุการณ์ | — |
| F16 | «วันนี้เหนื่อยยกะยู้» | partial เก็บ TIREDNESS/PRESENT และคำไม่รู้จัก | — |
| F17 | «เมื่อวานเสยใจแต่วันนี้สนกุมาก» | SADNESS/PAST และ ENJOYMENT/PRESENT/HIGH พร้อม CONTRAST | เสยใจ→เสียใจ, สนกุ→สนุก |
| F18 | «ตอนนี้ฉันตืนเต้น» | EXCITEMENT/SPEAKER/PRESENT หรือ unsupported | ตืนเต้น→ตื่นเต้น |
<!-- r9-fresh-end -->

หลังพบ candidate explosion ใน stress test ได้ตรึง Runtime อีกครั้ง (resource SHA-256 `bb4e960d62f1fdda587a4c30a19e99ff18b666e16a63cd3c0eb68c16b32b1be4`) ทวน F01–F18 เป็น replay และตรึง fresh เพิ่มก่อนรัน

<!-- r9-final-fresh-start -->
| ID | ข้อความ | Expected core | Gold spelling |
| --- | --- | --- | --- |
| F19 | «เมื่อวานผมวิงมาและวันนี้ดีไจ» | RUN/SPEAKER/PAST/PRIOR และ JOY/PRESENT | วิง→วิ่ง, ดีไจ→ดีใจ |
| F20 | «พรุ้งนี้เขาจะอ่านข่าว» | READ/THIRD_PARTY/FUTURE/INTENDED/ข่าว หรือ unsupported โดยไม่เปลี่ยนเวลา | — |
| F21 | «เมื่อเช้าผมเหนื่อยยยและตอนนี้อ่านข่่าว» | TIREDNESS/SPEAKER/PAST/expressive และ READ/PRESENT/ข่าว | ข่่าว→ข่าว |
| F22 | «คุณอ่านข่าวไหมคะ» | READ/ADDRESSEE/QUESTIONED/ข่าว/CONFIRM | — |
<!-- r9-final-fresh-end -->

## Research และการเลือกกลไก

| หลักฐาน | ผลต่อ R9 และขอบเขต |
| --- | --- |
| Nakwijit และ Purver ใช้ 3,000 ข้อความจาก Wisesight training ให้ผู้กำกับภาษาไทยกำกับซ้ำ งานจำแนกการสะกดแบบมีเจตนาด้วยอารมณ์/หน้าที่ทางสังคม ความง่ายต่อการพิมพ์ และรูปที่พบทั่วไป แยกการลากเสียง การแทนตัวอักษรและการกร่อนออกจาก typo ที่เกิดโดยบังเอิญ ผลทดลองเป็น sentiment ของโมเดลบนข้อความโซเชียล | เก็บ register และ expressive เป็นหลักฐานของข้อความ ไม่วินิจฉัยเจตนาของผู้พิมพ์จาก edit เดียว ACL ระบุ CC BY 4.0 สำหรับเอกสาร งานนี้อ้างบทความและไม่มีการนำ corpus มาใช้ [Misspelling Semantics in Thai](https://aclanthology.org/2022.lrec-1.24/) |
| ThaiEditBench ใช้การ inject คู่ที่พบจริงในข้อความสะอาด ประเมิน span ด้วย TCC แยก sentence/paragraph/page และตรวจความสอดคล้องของผู้กำกับแบบ blind แบ่ง tone mark, consonant pair, silent consonant, vowel, cluster/metathesis และ loanword | ตรวจการตรวจพบกับการแก้ให้ตรงแยกกันและเพิ่มข้อความยาวที่ส่วนใหญ่สะกดถูก งานต้นทางเน้นภาษาเขียนทางการ ใช้ single reference และมี error density ต่ำ จึงยังทำนายปัญหาภาษาพูดหรือ semantic correctness ไม่ได้ Appendix C ระบุ CC BY-SA สำหรับข้อมูลและ MIT สำหรับโค้ด [ThaiEditBench](https://aclanthology.org/2026.aacl-short.17/) |
| PyThaiNLP แสดง `spell` คืนทางเลือกตาม edit และความถี่ ส่วน `spell_sent` มีขั้น tokenization และหลาย backend | นำแนวแยก candidate จากการเลือกผล แต่ใช้ project lexicon และ grammar แทน frequency prior โค้ด PyThaiNLP เป็น Apache 2.0 และต้องตรวจ license แยกตาม resource ไม่มีการนำ dependency, dictionary หรือ model มาใช้ [Spelling API](https://pythainlp.org/dev-docs/api/spell.html) · [License 5.3.3](https://pythainlp.org/docs/5.3.3/notes/license.html) |
| งาน Thai morphological analysis ศึกษา word boundary, POS และ implicit error ที่ผลเป็นคำจริง อีกทั้งแสดงแป้นภาษาไทยสองระดับ งาน NECTEC ใช้ dubious area ก่อนเสนอ correction ใน OCR ส่วนงาน Chula แยกตรวจข้อผิดพลาดกับการแก้จากบริบทบน social text | จำกัดตำแหน่งที่เสนอและทดสอบคำถูกที่มีความหมายต่างกัน OCR มี distribution ต่างจากการพิมพ์จริง แผนผังสองระดับสนับสนุนการศึกษา แต่ยังขาดหลักฐานเปรียบเทียบ Kedmanee/Pattachote, Shift และจอสัมผัสสำหรับผู้ใช้โครงการ จึงยังไม่มี keyboard adjacency หรือการอนุมานสาเหตุจากแป้น [Thai morphology, Figure 2](https://aclanthology.org/W97-0126/) · [NECTEC OCR](https://www.nectec.or.th/NTJ/No1/No1_full_3.html) · [Chula ETD](https://digital.car.chula.ac.th/chulaetd/8531/) |

**PyBot source review.** อ่านผ่าน HTTPS เฉพาะ subsystem ที่ revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` `normalize.py` แยกข้อความต้นฉบับจากมุมมองที่ repair/expand แล้ว เก็บรายการแก้ และคงรูปดิบเมื่อรูปสะกดเป็นประเด็นที่ถาม มีการพิจารณาตำแหน่งตัวช่วยและขอบ clause `lexicon.py` แยก CHAT กับ MISSPELLINGS และใช้รายการคำอังกฤษ `kinds.py` ใช้ชุดคำและ cue ตัดสิน intent ส่วน `compose/clause.py` เก็บคำอ่านเดิมเมื่อ whole-line ask ชัดอยู่แล้ว รอบที่ตรวจพบกลไก spelling/informal ภาษาอังกฤษ โดยไม่มีหลักฐานว่ารองรับขอบคำไทยหรือ Thai TCC ได้ นำหลักแยก text views และรักษาการอ่านเดิมที่มีหลักฐานมาปรับในโครงสร้างของโครงการเอง ตรวจแบบ static โดยไม่ execute หรือคัดลอกโค้ด [Normalize](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L6687) · [Lexicon](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/lexicon.py#L477) · [Kinds](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/kinds.py) · [Clause](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py#L90)

## Candidate generation และ semantic arbitration

ใช้ trie เดิมกับรูปติดกันและ lexical alternatives ใช้ deletion-signature index จาก canonical entries สำหรับ edit หนึ่งตำแหน่ง ตรวจการสลับอักขระข้างกันโดย lookup ตรง รองรับการลบ ASCII space ภายในคำเมื่อ window แตะ UNKNOWN การแทนที่จำกัดให้ชนิดพยัญชนะ สระ วรรณยุกต์ หรือ mark ตรงกัน พยัญชนะท้ายใช้ข้อกำหนดจากคำจริงในคลัง ไม่มีแบบจำลองตัวสะกดตามเสียงทั่วไป รูปอย่าง «แร้ว» ใช้ alias ที่จำกัดชั้น ส่วนลากอักษรท้ายใช้กฎร่วมใน AFFECT/DEGREE และคงหลักฐาน expressive รูปซ้ำ «ๆ» และคำลงท้ายคงหน้าที่เดิม การเขียนคำติดกันใช้ขอบ lexicon/lattice เดิม ส่วน spacing ที่ข้ามหลายคำยังมีข้อจำกัด

เลือก index หนึ่ง edit เพราะค้นได้โดยไม่แจกแจง alphabet และเก็บพิกัด edit ได้ตรง Trie-guided Levenshtein เป็นทางเลือกหากขยายรัศมีหรือคลังคำจนดัชนีโต ต้องวัดต้นทุนและ false positives ก่อน Weighted edit, cluster-distance และ phonology อาจช่วยเมื่อต้องแยกกลุ่มรูปคล้ายกัน แต่ต้องมีหลักฐานกลุ่มสับสนและวัด overcorrection ขอบ cluster ที่ใช้อยู่จำกัด window และยังเป็น heuristic ของโครงการ ทั้งหมดคำนวณใน RAM ด้วย Standard Library และไม่มี network I/O ขณะวิเคราะห์

ผลเต็มและ ambiguity ที่อ่านจากข้อความเดิมมีสิทธิ์ก่อน คำเสนอจากช่วง UNKNOWN แข่งขันเมื่อประกอบคำอ่านครบตาม grammar เท่านั้น เช่น «อ่นข้าว» เสนอ «อ่าน» แต่ READ ไม่รับ object ดังกล่าว Grammar รักษา lexical class, valency, ขอบ clause, polarity, modality, time และ actor ที่อ่านได้จากข้อความเดิม งดอ้าง ContextCue จากคำอ่านที่ผ่าน edit ทางอ่านแข่งกันคงส่วนร่วม เช่น «วันนี้เหนื่ยและเจอกัน» คง TIREDNESS พร้อมสองทางอ่านของการพบ/ลา ส่งหลักฐานระดับคำและตำแหน่ง edit แยกจาก evidence ของ frame และคง RAW/NFC ตลอด [R9 contract](../docs/thai-pilot-r9-contract.md)

รูป continuative «ยัง», resultative «เสร็จ», serial verbs และ human comparison ยังต้องใช้กฎประกอบเพิ่มเติม แก้ตัวอักษรแล้วก็ยังติดข้อกำหนด grammar เดิม ชื่อและจำนวนที่เครื่องหมายเดิมจำแนกได้เป็น opaque ข้อความชื่อรูปนอกสัญญายังไม่รับประกันการจำแนก Exact word guard ครอบคลุมคลังที่โครงการรู้จัก จึงยังมีโอกาสเสนอคำใกล้กับคำถูกที่อยู่นอกคลัง

## RED → GREEN และ baseline replay

- R8 เก็บ 7 methods / 17 failures / 17 errors ตามรายงานเดิม การตรวจย้อนหลังจาก oracle และรายงานพบ missing grammar/lexical coverage เป็นกลุ่มของ assertion failures ส่วน error ที่อธิบายได้จากสัญญาก่อน R8 คือการอ่าน fields/interface ใหม่จากผลที่ยังไม่มี และการ unpack/index frame เมื่อการอ่านเป้าหมายยังไม่เกิด วิธีเขียน assertion แบบหลังบดบังสาเหตุได้ ยังไม่มี traceback ดั้งเดิมหรือ snapshot ก่อน R8 ใน workspace เพื่อแจกแจง 17 errors ทีละรายการหรือยืนยัน test defect อิสระจาก missing implementation [หลักฐาน R8](thai-pilot-r8.md#integration-readiness-และ-verification)
- R9 RED ครั้งแรก `python3 -B -m unittest tests.test_thai_pilot_r9` Exit 1, 9 methods / 13 failures / 31 errors จากพฤติกรรมและ interface ที่ยังไม่มี รอบกลางพบ planner ยังไม่รองรับ GREET ที่ไม่มี frame และ OUTCOME/PASS และพบ defect ใน oracle ใหม่ «เหนื่อ๊ย» มีทั้ง MAI EK และ MAI TRI เกินมา จึงเปลี่ยนป้าย operation เป็น DELETE ตาม code points และเพิ่ม «เหนื๊อย» สำหรับ substitution จริง รอบ productive repetition RED 4 subtests และ stress 13 clauses RED 1 เมื่อชนงบก่อน pruning กรณีที่เหลือ UNKNOWN. GREEN `python3 -B -m unittest tests.test_thai_pilot tests.test_thai_pilot_r8 tests.test_thai_pilot_r9` Exit 0, 31/31. ตัวนับ subtests ได้ R7 98, R8 28 และ R9 45. Oracle R9 ตรวจ candidate และความหมายใน 8 รูปเป้าหมาย พบ 8 accepted ตรง gold และ 3 ข้อเสนอถูกปฏิเสธ ตรวจรูปภาษาพูด 8 กรณีและ negative controls 12 กรณี พร้อม composition, ambiguity, พิกัดและ budget แยก.
- Replay แบบ paired shadow กับ snapshot ซอร์ส R8 ที่อ่านก่อนแก้ เทียบ baseline replies และ Pilot status, typed frames กับ evidence, acts, unknown, relation summary และ plan. ผลต่าง 0/32 กลุ่ม R6 (36 Turns), 0/12 R7 fresh, 0/12 R8 fresh. คง R6 28 ตรง / 3 กำกวม / 1 บางส่วน, R7 fresh 11 ตรง / 1 งดสรุป และ R8 fresh 6 ตรง / 1 บางส่วน / 1 งดสรุป / 4 ไม่รองรับ. ผลย้อนหลัง 336/336 regression, 4/4 Live และ inventory 348 methods คงเป็นหลักฐาน R8.

## Fresh results และ evaluation integrity

Frozen R9 ก่อนปรับ pruning มี resource SHA-256 `078c602a65556d4a7b64bd24554a728dcdcc43fd208b09eebde939236fcd5d94`. ชุดแรก 18 Turns ตรึง SHA-256 `86de4318e66ba7b356c7ad74144735df9f49733720b9c6bf8f3c5c665c087b37` มีผลเดิมหลัง pruning. ชุดเพิ่ม 4 Turns ตรึง SHA-256 `aabd2a6c2aed53c67100a0a6cba55b7fcef82b082e03b1c74f5e8ef1cd22b06f`. ผลเป็น Agent review ของข้อความสมมติ

| มิติ | F01–F18 | F19–F22 |
| --- | --- | --- |
| คำผิดที่อ่านความหมายตรง / Turns ที่มี gold edit | 7/9 | 2/2 |
| คำถูกและรูปแปรที่คงไว้ / Turns ที่ไม่อนุญาต edit | 9/9 | 2/2 |
| Accepted edit ตรง / gold edits | 8/10 | 3/3 |
| Accepted edit ผิด / accepted edits | 0/8 | 0/3 |
| Overcorrection / Turns ที่ไม่อนุญาต edit | 0/9 | 0/2 |
| ตรงเต็มโดยไม่มี edit / Turns ทั้งหมด | 3/18 (F08–F10) | 1/4 (F22) |
| Correct partial / Turns ทั้งหมด | 2/18 (F11, F16) | 0/4 |
| Appropriate abstention / Turns ทั้งหมด | 2/18 (F14, F15) | 1/4 (F20) |
| Unsupported / Turns ทั้งหมด นอกเหนือจาก appropriate abstention | 3/18 (F05, F12, F18) | 0/4 |
| Incorrect semantic interpretation / Turns ทั้งหมด | 1/18 (F13) | 0/4 |

F05 ต้องการย้าย/จัดลำดับหลายอักขระ F12 มี «มา» ซ้อนใน «จดหมาย» และไม่เข้ากรอบ READ + OOV F13 ได้ LONELINESS/THIRD_PARTY แต่จัด act เป็น STATE เพราะไม่มี polar cue «หรือป่าว» จึงนับว่าผิดด้าน act แม้รู้สภาวะ F18 ไม่มี canonical «ตื่นเต้น» ในคลัง และ F20 ยืนยันขอบการไม่สร้างตัวบ่งเวลาใหม่จาก approximate edit. คะแนนเหล่านี้ใช้วินิจฉัยขอบกรณีเท่านั้น

Evaluator R8 aggregate-only เทียบ semantic structures ที่มี gold และ critical actor/polarity/modality ได้ แต่ขาด denominator สำหรับ overcorrection และ wrong/missing/extra ด้านอื่น เพิ่ม protocol 3 แบบ opt-in เก็บตัวชี้วัดดังกล่าวแยกจาก scoring เดิม ติดตาม false interpretation ด้วยการตรวจระดับ field/structure เป็นหลักฐานให้คนทบทวน Output ไม่มีตัวอย่างรายข้อ พิกัดหรือพาธของชุด [Owner evaluator contract](../docs/thai-pilot-r9-contract.md#inspection-และ-owner-evaluation)

## Performance

CPython 3.14.8 / Unicode 16.0.0 / Darwin 27.2.0 arm64 วัด snapshot R8 และ final R9 ใน child process แยกด้วย loader เดียวกัน หลัง warmup หนึ่ง sweep วัดด้วย `perf_counter_ns` 50 sweeps ต่อ workload ใช้ empirical p95 แบบ nearest rank วัด `tracemalloc` แยกอีกหนึ่ง sweep และ max RSS ต่อ process เป็น bytes รวม imports และ harness. ค่า RSS เป็น high-water mark ของ process จึงมีความแปรผันและใช้ดูแนวโน้มในระดับ workload

| Workload | R8 p50/p95 ms | R9 p50/p95 ms | Python peak R8 → R9 bytes | Max RSS R8 → R9 bytes | R9 สูงสุด lexemes / semantic candidates / spelling proposals (accepted) |
| --- | ---: | ---: | ---: | ---: | --- |
| R8 เดิม 47 ข้อ × 50 | 0.0535 / 0.0870 | 0.0545 / 0.0912 | 10,660 → 10,526 | 30,801,920 → 30,736,384 | 17 / 2 / 0 |
| R9 typo 8 ข้อ × 50 | 0.0319 / 0.0984 | 0.0866 / 0.1963 | 11,347 → 14,348 | 30,736,384 → 30,769,152 | 20 / 2 / 3 (2) |
| ถูกเป็นส่วนใหญ่ 556 code points | 1.3725 / 1.4195 | 1.7485 / 1.8855 | 180,571 → 180,531 | 31,064,064 → 30,949,376 | 326 / 1 / 1 (1) |
| คำผิด 13 จุด 114 code points | 0.2103 / 0.2163 | 0.6089 / 0.6343 | 28,255 → 46,518 | 30,654,464 → 30,588,928 | 51 / 1 / 13 (13) |
| กำกวมสูง 60 code points | 0.8676 / 0.9009 | 0.9171 / 0.9468 | 19,905 → 19,833 | 30,703,616 → 30,752,768 | 0 / 0 / 0 (ABSTAIN) |
| เกิน char budget 2,800 code points | 0.1802 / 0.1855 | 0.1740 / 0.1826 | 655 → 744 | 30,670,848 → 30,736,384 | 0 / 0 / 0 (ABSTAIN) |

ชุดเดิมใช้ oracle A–E 35 ข้อและ R7 fresh 12 ข้อ ชุด typo ใช้ «สวสดี», «ไปสอปมา», «วันนี้สนกุ», «ฉันเหนื๊อย», «เขาอ่านหนัง สือ», «วันนี้ฉันไม่อยากไปสอปและเหนื่ยมาก», «วันนี้เหนื่ยและเจอกัน» และ «อ่นข้าว». Stress ใช้ `"ฉันอ่านหนังสือและ" * 32 + "วันนี้เหนื่ย"`, `"เหนื่ยและ" * 12 + "เหนื่ย"`, `"ไรฝุ่น" * 10` และ `"ก" * 2800` ตามลำดับ สองชุดแรกที่มีหนึ่ง/หลายคำผิดเปลี่ยนจาก UNSUPPORTED เป็น SUPPORTED

Spelling budget 4,096 steps ต่อ Turn ครอบคลุม window scans, lookup/entry visits และ path expansions. เพดานเดิม 2,048 chars, 8,192 edges รวม proposals, 128 paths ต่อ phase และ 256 composition steps ต่อ path. การทดสอบรอบแรกที่ปล่อยให้ enumerator ลอง subset ของคำผิดใช้ p95 3.3121 ms และ ABSTAIN ในกรณี 13 clauses หลัง prune ใช้ 0.6343 ms และครบ 13. เมื่อ enumeration ชนเพดาน คืน ABSTAIN/CAPACITY_LIMIT โดยไม่มีผู้ชนะหรือ proposals บางส่วน ค่าที่เลือกจำกัดงานต่อ Turn และยังไม่ใช้เป็น SLA หรือยืนยัน latency ของแพลตฟอร์มอื่น

## Verification

- `python3 -B` กับ `unittest` discovery ใช้ Git-deny audit hook และแยก 12 methods ของ Development Runner ที่อ่าน Git ออกจาก inventory. Exit 0, 347/347 ผ่านใน 0.809 s, failures/errors/skips 0/0/0. Full Suite inventory 359 methods (348 เดิม + 11 R9) รอ Owner รัน `python3 -B -m scripts.run_tests` ตาม Source Integrity Gate. ชุดที่รันรวม Mandatory 50 conversations / 108 Turns / 161 subtests, negative controls 6/6, Publication Lifecycle, Name Memory, R7/R8 Pilot และ Feedback v1/v2/v3.
- `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` Exit 0, 4/4 ใน 0.770 s. `./.venv/bin/python -B -m pip check` Exit 0, `No broken requirements found.` Production import guard ปฏิเสธ Pilot และ Terminal ยังตอบการตั้ง/ถามชื่อสมมติสอง Turn ได้.
- Interactive PTY จริงได้ Exit 0 หลังอ่าน «ไปสอปมา» และ «วันนี๊เหนื่อยมากกก» สอง JSON records และ `/exit`. Pipe EOF หลัง «สวสดี» Exit 0. Harness รอบแรกอ่าน EOF ของ PTY แบบ zero-byte ต่อเนื่องจึงหยุดด้วย Exit 130 และรอบถัดไปได้ Exit 1 เพราะ mock console ขาด interface. ผลรอบสุดท้ายแก้ทั้งสองจุดใน harness และได้ Exit 0 ทั้งหมด. Owner evaluator ใช้เฉพาะ synthetic fixture ใน repo ชั่วคราว protocol 3 และ 2 ได้ Exit 0, protocol 2 ปฏิเสธ gold รูปใหม่ด้วย Exit 2 ตรวจว่า output ไม่มีข้อความหรือพาธที่ป้อน.
- Draft 2020-12 validation ผ่านด้วย Ajv 8.20.0 จาก cache ที่มีอยู่ 3 schemas, valid reports 4/4 และ 9/9 invalid v3 ถูกปฏิเสธ Preview และไฟล์จริงตรวจ byte equality ใน Feedback integration tests. Protected Datasets 6/6 และ frozen reports/oracles ตรง SHA-256 manifest เปิดงาน.
- Documentation Consistency ตรวจ 4 Markdown files, 272 local links/anchors, whitespace/EOF, README Python examples 4/4, Bash syntax 7/7 และ syntax 12 Python files โดยไม่ execute ตัวอย่างที่เรียก Git หรือติดตั้ง dependency. ตรวจ pins ที่ใช้อยู่ CPython 3.14.8, prompt_toolkit 3.0.53, wcwidth 0.9.5. Architecture Diagram Review ใช้ Mermaid 10.9.3 parse 7/7 ด้วย DOM adapter สำหรับ syntax และเทียบเส้นทาง exact → spelling → reparse → decision/inspector กับซอร์ส ตรวจเส้น Production และ Shadow context แยกตาม entry point. รอบแรกตัวตรวจสถานะ Manual Review คาดป้าย `PENDING` แก้ harness ให้อ่าน `pending_review` ตาม JSON แล้วได้ 32/32.
- Linux, Windows, Clean Clone และ GitHub Mermaid rendering เป็น `NOT_TESTED`. Manual Review TASK-012 Pending 32/32. Owner ยังไม่ได้ยืนยัน Commit, Push, Remote CI หรือ Merge ของรอบนี้ ไม่มีผล sealed held-out หรือ Human Evaluation.

## ไฟล์สะสม

R9 เพิ่ม `experiments/thai_pilot/spelling.py`, `tests/{thai_pilot_r9_oracle,test_thai_pilot_r9}.py`, [สัญญา R9](../docs/thai-pilot-r9-contract.md) และรายงานนี้ แก้ `experiments/thai_pilot/{__init__,evaluate,grammar,lexicon,model,planner}.py`, [README](../README.md) และ [DESIGN](../DESIGN.md). Pilot รวม 10 modules จาก 9 เดิม [ไฟล์สะสมถึง R8](thai-pilot-r8.md#ไฟล์สะสม)
