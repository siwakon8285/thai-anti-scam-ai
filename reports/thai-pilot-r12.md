# TASK-022-R12 · Scalable Thai Lexical Knowledge Base

## Fresh exploratory oracle

ตรึงหลัง Runtime + project resource SHA-256 `c9dc0111bd3cd9b4986d29672787889cc9938cac3d3816a020ddc0a1618d96ee`. ข้อความสมมติแยกการรู้จักรูปคำ การประกอบ และความเหมาะสมของคำตอบ

<!-- r12-fresh-start -->
| ID | ข้อความ | Lexical target | Semantic and response expectation |
| --- | --- | --- | --- |
| F01 | «เมื่อกี้พ่อกินมะละกอ» | มะละกอ | EAT/มะละกอ/PAST/THIRD_PARTY และรับเรื่องที่เล่า |
| F02 | «เขาล้างแก้วแล้ว» | ล้าง / แก้ว | WASH/แก้ว/COMPLETED/THIRD_PARTY และรับกิจกรรม |
| F03 | «คุณชอบนิยายไหม» | นิยาย | PREFER/นิยาย/ADDRESSEE/CONFIRM และไม่เดารสนิยม |
| F04 | «พี่ไปตลาด» | ตลาด | MOVE/DESTINATION/ตลาด/THIRD_PARTY |
| F05 | «วันนี้แม่งุนงงมาก» | งุนงง | FEEL/CONFUSION/PRESENT/THIRD_PARTY/HIGH และไม่โอนอารมณ์มาที่ผู้ใช้ |
| F06 | «ฉันโล่งใจและพี่กังวล» | โล่งใจ / กังวล | RELIEF/SPEAKER และ WORRY/THIRD_PARTY พร้อม COORDINATION |
| F07 | «เธออ่านนิยายอยู่» | นิยาย | กรรมรู้จัก แต่ actor ยังนอกขอบเขต ให้คงการงดสรุป |
| F08 | «ฉันมีกระเป๋าไหม» | กระเป๋า | POSSESS/กระเป๋า/SPEAKER/CONFIRM และไม่ยืนยันการถือครอง |
| F09 | «คืนนี้เขากินส้ม» | ส้ม / คืนนี้ | เวลา «คืนนี้» ยังไม่อยู่ในคลัง งดเปลี่ยนเวลาเป็นช่วงอื่น |
| F10 | «พ่อกิ๊นซุป» | ซุป | EAT/ซุป/THIRD_PARTY จากการลบวรรณยุกต์เกิน |
| F11 | «เขาชอบกิโลกรัม» | กิโลกรัม | รับรู้หน่วยโดยไม่ใช้เป็นกรรมของ PREFER |
| F12 | «พ่อกินเวลามาก» | กินเวลา | รับรู้รูปเชิงอุปมาและงดสรุป EAT |
| F13 | «พี่ดื่มนมและเขียนบทความ» | นม / เขียน | DRINK/นม/THIRD_PARTY + WRITE/บทความ พร้อม COORDINATION |
| F14 | «คุณมีสมุด ๒ เล่มไหม» | สมุด / เล่ม | จำนวนและหน่วยคงตามข้อความ งดสร้าง POSSESS เมื่อยังไม่รองรับจำนวน |
| F15 | «ฉันไปห้องสมุดจากตลาด» | ห้องสมุด / ตลาด | จุดต้นทางและปลายทางร่วมยังไม่อยู่ใน grammar งดสรุปจากคำเหล่านี้เพียงส่วนหนึ่ง |
| F16 | «คุณล้างจานเป็นไหม» | ล้าง / จาน | คำถาม SKILL/WASH/จาน/ADDRESSEE. ถ้ายังไม่มี skill mapping ให้งดสรุป |
<!-- r12-fresh-end -->

## Owner direction และ Architectural decision

Owner ต้องการคลังศัพท์ภาษาไทยขนาดใหญ่ที่แยกจากการวิเคราะห์และใช้ซ้ำได้. R11 แยกตารางใน `resources.py` แล้ว แต่ runtime ยังสร้าง trie, spelling index และ valency จาก globals ตายตัว. R12 ย้ายคำ, senses, variants, provenance, concept relations และฐานคู่กริยา–กรรม/สถานที่ไปยัง authoritative UTF-8 JSONL. Python กำหนด interface และข้อกำหนดของ construction. `knowledge.py` ตรวจ schema ก่อนสร้าง immutable snapshot โดย `analyze(..., knowledge=...)` และ CLI ใช้ snapshot เดียวกับ lexing, spelling, cross-boundary matching และ grammar.

| Storage | ข้อพิจารณา |
| --- | --- |
| JSONL | อ่านทีละ record, มี schema/version, แสดง diff ตามหน่วยความรู้ และพก metadata/sense ได้. Startup ต้อง parse UTF-8 และสร้าง index |
| JSON object | เหมาะกับไฟล์เล็กและ nested fields แต่ต้องจัดการทั้ง object เมื่อเปลี่ยนแถวหรือ stream |
| TSV | ขนาดค่อนข้างเล็กและเครื่องมือทั่วไปเปิดได้ แต่ relations, args และ provenance หลายชั้นต้อง split tables หรือกำหนด escaping |
| SQLite | On-disk lookup และ indexed joins เหมาะเมื่อ RSS เป็นข้อจำกัด แต่ review/diff และการแจกจ่าย generated file แยกจาก source ต้องจัดการ. ยังไม่วัด backend นี้ |
| Precompiled resource | ลด startup และอาจเหมาะกับ Embedded เมื่อวัด memory layout แล้ว ต้อง pin schema และสร้างซ้ำจาก source. R12 ใช้ indexes ใน RAM |

Snapshot ใช้ exact/inverted maps, sorted prefix lookup และ trie สำหรับตำแหน่งใน lattice. Spelling index สร้างจาก GROUNDED forms เท่านั้น และ boundary index เดินเฉพาะคู่ใน valency. Lookup, edge evidence และ generated indexes ใช้ immutable values. Default snapshot โหลดครั้งเดียวด้วย lock และ spelling cache มีอายุตาม snapshot. Normalization, row order และ indexes ทำซ้ำได้. Per-turn budgets ใช้กับ exact edges, lexical-only observations, candidate paths และ spelling เมื่อเกินงบคืน ABSTAIN.

PyBot revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` แยกกลุ่มคำใน lexicon, ใช้ `_word_index` ลด knowledge entries ที่นำมาพิจารณาและรักษา registry order. `find` พิจารณาคำอ่านเดิมก่อนใช้ context. อ่านซอร์สแบบ static และประยุกต์หลักแยก source/index และตรวจ Tie order. PyBot entries ใน subsystem นี้เป็นข้อเท็จจริงหรือคำแนะนำภาษาอังกฤษ. [Lexicon](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/lexicon.py#L1969) · [Index](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L4649) · [Lookup](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L5128) · [Thai lexical constraints](https://www.virach.com/_files/ugd/cdb1d4_d505bb1d17e9437085b188e587d42c57.pdf)

## External resources และ License evidence

ดู publisher metadata และอ่านไฟล์เผยแพร่ทาง HTTPS ใน RAM เพื่อรายงานขนาดและสถิติ. Pilot, importer และ Repository ใช้เฉพาะข้อมูลของโครงการและ synthetic fixtures

| Resource | ขนาดและ annotation ที่ตรวจ | สิทธิ์และข้อเสนอ |
| --- | --- | --- |
| **NECTEC LEXiTRON 2.0** ฉบับ official license bundle | ZIP 5,555,525 bytes. `telex.csv` 14,559,364 bytes, 40,854 rows, 33,059 unique nonempty trimmed Thai headwords, 25 raw POS field values รวมค่าหลายแท็ก. `etlex.csv` 9,599,157 bytes, 83,232 rows, 54,486 unique English headwords, 34 raw POS values. แถวมีคำแปล นิยามไทย คำสัมพันธ์และตัวอย่าง ช่องว่างและ headword ซ้ำต้องตรวจ. Catalog รายงาน 53,000/83,000 รายการ นับต่างจาก CSV ที่ตรวจ. แถวคำแปลไม่มี sense IDs ที่พร้อมใช้ | Catalog ขึ้น License not specified แต่ ZIP มี license อังกฤษและไทย. ข้อความใน ZIP อนุญาต redistribution/use แบบ source และ binary ทั้งที่แก้หรือคงเดิมภายใต้ notices, เงื่อนไข, disclaimer และ acknowledgement สำหรับผลิตภัณฑ์. ชื่อและการรับรองต้องเป็นไปตามข้อกำหนด NECTEC. เสนอใช้ subset หลังยืนยัน bundle, attribution และ informal coverage รายหมวด [Catalog](https://opend-portal.nectec.or.th/en/prepare/lexitron-2-0) · [License bundle](https://opend-portal.nectec.or.th/en/dataset/lexitron-2-0/resource/55683ab0-4f68-495a-b1bd-0783fafa9cbc) |
| **NICT Thai WordNet / OMW v1** | `wn-data-tha.tab` 5,089,930 bytes, 95,517 lemma–sense rows, 82,504 unique words, 73,350 synsets. POS ตาม offset n/a/v/r เท่ากับ 74,511/5,861/12,630/2,515 rows. ฉบับนี้มี lemma rows เท่านั้น การใช้ relations ต้องพิจารณาชุด synset ต้นทาง. งาน Thai WordNet ใช้ cross-lingual mapping และการทบทวนความหมาย จึงต้องตรวจ usage และ informal Thai เพิ่ม | NICT 2011 อนุญาตใช้ แก้ คัดลอก และแจกจ่ายเมื่อติด notices/statements/disclaimer ในทุกสำเนาและรักษาข้อจำกัดชื่อ. เสนอใช้ synset เป็น candidate สำหรับ human review ก่อน map concept และ argument [OMW v1](https://omwn.org/omw1.html) · [NICT license](https://github.com/omwn/omw-data/blob/main/wns/tha/LICENSE) · [Thai WordNet Construction](https://aclanthology.org/W09-3420/) |
| **PyThaiNLP corpus snapshot 0172179** | `words_th.txt` 1,520,294 bytes, 62,109 nonempty lines / 62,108 unique raw strings. `orst_words_th.txt` 864,206 bytes, 38,160 unique lines. ทั้งคู่เป็น headword lists ไม่มี POS, senses, definitions, semantic relations หรือ register. API มี Thai WSD และ synonym/POS แยก ยังไม่ตรวจ coverage ราย sense ของไฟล์เหล่านั้น | Apache 2.0 สำหรับโค้ด. Corpus license ระบุ CC0 สำหรับ `words_th.txt`, ส่วนสิทธิ์ของ `orst_words_th.txt` ยังไม่ยืนยันจากรายการ CC0 ที่ตรวจ. เสนอ `words_th.txt` เป็น recognition-only candidate แรกหลัง Owner อนุมัติ แล้ววัด false blocking และ informal coverage. ORST และ WSD รอยืนยันสิทธิ์/ที่มาของ artifact [Corpus API](https://pythainlp.org/dev-docs/api/corpus.html) · [Dataset licenses](https://github.com/PyThaiNLP/pythainlp/blob/dev/pythainlp/corpus/corpus_license.md) · [Code and project license policy](https://pythainlp.org/docs/5.4.0/notes/license.html) |

หลักฐานตรวจซ้ำ SHA-256 ของ NECTEC ZIP `604fa2d1cccacfca01f919764ed5a99c78730afe55ddcd1863b42a8d56194840`, LICENSE.txt ภายใน `ad4492b38d5a82e0e57793be2ada45ed6f129f0ca04a97019f408f76545528f8`, OMW Thai tab `33445c39f9329130012e8013113023b42c630bbcbb61d49434d86bbdb2c710cf` และ PyThaiNLP `words_th.txt` `12bf4d04e8d59a8b235eb9e7ac59b18e5f4d56320f25e75e9c9f8f565543b481`. ขนาดในตารางเป็น bytes ของ artifact. Memory ของฐานจริงหลัง parse ยังไม่วัดเพราะยังไม่ import

**Proposed สำหรับ Owner** เลือก snapshot ของ CC0 words สำหรับ lexical-only และ subset LEXiTRON หรือ NICT สำหรับทดสอบ sense mapping หลังตรวจสิทธิ์. เก็บ release/URL/SHA/license/review reference แล้ว map offline เป็น JSONL. ลงทะเบียน definitions/relations เมื่อมีหลักฐาน และเพิ่ม grammar compatibility เฉพาะที่ตรวจโดยมนุษย์. ทดสอบ coverage, false positives และขนาดหลังสร้าง index ก่อนขยาย.

## Inventory, validation และ semantic coverage

| ฐาน | Form/sense bindings | Unique surfaces | Lexemes (canonical + class) | Senses | Surface ที่มีหลาย readings |
| --- | ---: | ---: | ---: | ---: | ---: |
| R11 ที่ตรึง | 158 | 150 | — | — | 8 |
| Bundled R12 | 193 | 183 | 180 | 182 | 10 |

R12 มี 185 grounded bindings / 174 grounded senses, 8 lexical-only senses/bindings, 58 lexical classes, 138 grounded concept labels, 30 compatibility pairs, 6 concept relations และ 4 places. ผูก «กิน» กับ EAT และ sense เชิงอุปมาที่อยู่ระดับ lexical-only. «กินเวลา» เป็นรูป lexicalized ที่กัน partial analysis จากการยืนยัน EAT โดยไม่มีกรรม. «เอา» เก็บ reading ของตัวเลือกและรูปการหยิบแบบ lexical-only. ได้/มา/ไป/เป็น/ดี/ไร/แล้ว คงหลาย readings, «ชื่อ» ใช้กรอบคำถามเดิม, «ยัง» แยก continuative จาก compound negation. กิจกรรม อารมณ์ สิ่งของ สถานที่ เวลาและญาติขยายด้วยกฎเดิมและคู่ compatibility ใหม่. «เล่ม», «ขวด», «กิโลกรัม», «ช่วย» และ «ไม่เอา» คือรูปที่รู้จัก โดย grammar ยังไม่ได้รองรับ construction ที่ใช้รูปเหล่านี้.

Pipeline ให้ reviewer ตรวจสิทธิ์และแปลง source ไป schema ที่ pin ไว้. `read_resource` อ่าน/normalize และตรวจ record. `build_knowledge` ตรวจ references, IDs, duplicate หลัง NFC, canonical forms, conflicts, grounding และ valency ก่อนคืน snapshot. Source metadata เป็น attestation ของคน. Sense mapping และ semantic enrichment มาจากข้อมูลที่ตรวจแล้ว. `knowledge_import --emit` ส่ง normalized JSONL ทาง stdout; ค่าเริ่มต้นแสดง counts/digest. Pilot `--lexicon` โหลด supplement แบบ local ครั้งเดียวและคืน Exit 2 เมื่อไม่ผ่าน validation. `/debug` แสดง sense/source และ grammar rules, `/json` แสดง provenance เต็ม. Protocol 2/3 ของ Owner คง schema และเพิ่ม bundled JSONL ใน resource digest [Schema และตัวอย่าง](../docs/thai-pilot-r12-contract.md#resource-schema-และตัวอย่างไฟล์เสริม)

- **Test-first** `python3 -B -m unittest tests.test_thai_pilot_r12` เริ่ม 6 methods, 2 failures / 9 errors, Exit 1. เพิ่ม RED สำหรับ CLI และ «เขากินเวลา» ซึ่งเคยได้ partial EAT. Oracle ที่ร่างแรกใช้จุด insertion หลัง ม แทนก่อน ม และให้ prefix completion อยู่ก่อนรูปสั้นที่ตรง ปรับตาม Unicode และสัญญาการเรียง. สุดท้าย Pilot R7–R12 **57/57** โดย R12 8 methods / 26 subtests. Test supplement ใช้ «แตงโม» กับ EAT, PREFER, POSSESS และ word edit พร้อม negative controls, NFC/COVERING, budget และ reuse ข้าม 4 threads.
- **Replay R11** เทียบ frozen R11 snapshot กับ R12 บน R6–R11 blocks. R6–R10 projections ตรงกัน. R11 F21 รู้จัก «นิยาย» เพิ่มและ unknown span สั้นลง ส่วน status, frames, acts และคำตอบยัง UNSUPPORTED ตามเดิม. ผล R11 semantic 14/23, appropriate abstention 6/23, unsupported 3/23 และ response 19/23 คงตามเกณฑ์ที่ตรึง.
- **Fresh R12** Lexical targets ตรงครบ 15/16; F09 รู้ «ส้ม» แต่ «คืนนี้» ยัง OOV. Semantic core ตรงเต็ม 9/16, งดสรุปเหมาะสม 6/16, unsupported ตามเป้าหมาย skill mapping «ล้าง…เป็นไหม» 1/16. คำตอบรับสารหรือระบุข้อจำกัดตรงตามเกณฑ์ใน 9/9 ข้อที่วิเคราะห์เต็ม. Accepted spelling ตรง 1/1 และ overcorrection 0/15 ในข้อที่ไม่ได้ขอ edit. ไม่พบ false assertion ใน 16 cases. Oracle SHA-256 `715659aceef4d369420a5b093902e4e0329eae0885d3e742aad582b7dc72b8ff`. ผลเป็น Agent review ของข้อมูลสมมติ ไม่มี sealed held-out หรือ Human Evaluation.

## Scalability และ performance

CPython 3.14.8 / Unicode 16.0.0 / macOS arm64 ใช้ child process แยกต่อขนาด. กรณี native วัด JSONL ที่ bundle จริง ส่วน 1k/10k/50k ใช้ JSONL in-memory สร้างคำสมมติ `ฃฃ` ตามด้วย product 4 ตำแหน่งจากอักษร `กขคฆงจฉชซฌญฎฏฐฑฒณดตถ` ตามลำดับ สลับ grounded noun และ lexical-only. เพิ่ม 32 lexical-only senses ของ «ฅฅฅ» เพื่อทดสอบ edge budget. ขนาด synthetic จึงเป็นจำนวนคำใหม่ + 32 bindings รวมฐาน 193. ไม่มีเพดานคำศัพท์ตามระดับที่เลือกมาวัด.

| Snapshot bindings | Input bytes | Parse / indexes / spelling build ms | First exact / warm exact / warm prefix µs | Analysis p50 / p95 ms | Python analysis peak / Process max RSS bytes |
| ---: | ---: | --- | --- | --- | --- |
| 193 | 59,346 | 2.794 / 1.832 / 0.152 | 0.625 / 0.065 / 0.296 | 0.0800 / 1.0210 | 20,999 / 32,292,864 |
| 1,225 | 275,809 | 12.851 / 11.556 / 0.858 | 0.458 / 0.073 / 0.628 | 0.0821 / 1.0565 | 20,952 / 36,356,096 |
| 10,225 | 2,737,309 | 126.728 / 96.411 / 7.911 | 2.000 / 0.074 / 0.684 | 0.0889 / 1.0663 | 21,046 / 74,039,296 |
| 50,225 | 13,837,309 | 642.686 / 670.189 / 134.075 | 3.292 / 0.077 / 0.705 | 0.0823 / 1.0630 | 20,952 / 245,448,704 |

Input bytes สำหรับ 3 แถวหลังเป็นไฟล์เสริม. First exact เป็น lookup แรกบน compiled snapshot โดย warm exact และ prefix (สูงสุด 4 results) เป็นค่าเฉลี่ย 5,000 calls. Analysis ใช้ `perf_counter_ns`, 1 warmup + 50 sweeps, empirical nearest-rank p95 และ `tracemalloc` แยกหนึ่ง sweep. RSS เป็น high-water รวม interpreter, generated input, compilation และ snapshot จึงใช้วัดขนาดงานในเครื่องนี้. Matched workload 12 ข้อ ได้แก่ «คุณชื่อไร», «เขากินกล้วย», «พ่อไปห้องสมุด», «ทำไรอได้», «สวสดี», «อ่านข่าวได้ไหม», «ฉันอ่านนิยายแล้ว», «วันนี้กังวลมาก», «เขาล้างจาน», «เขากินกลวย», «กินปากกา» และ `"ไรฝุ่น" * 10`.

ทุกขนาดให้สถานะเหมือนกันบน workload คงที่ สูงสุด 11 lexical edges / 2 semantic candidates / 1 spelling proposal. Stress «ไรฝุ่น» ใช้ `max_paths=4` และ «ฅฅฅ» ใช้ `max_edges=4` ได้ ABSTAIN. Synthetic exact «คุณมีฃฃกกกกไหม» ได้ 1 reading และ 0 spelling proposals. Dense typo «คุณมีฃฃกกกฮไหม» ให้ AMBIGUOUS, 10 readings และ 41/59/64 proposals เมื่อขยาย 1k/10k/50k. Spelling deletion keys เพิ่ม 317 → 1,342 → 9,567 → 30,567. ไม่มี winning frame เมื่อ enumeration เกินงบ. ตัวเลขนี้ใช้วัดโครงสร้างและการจำกัดงาน โดยคุณภาพภาษาไทยวัดแยกใน Fresh.

Workload 47 ข้อตาม R11 เทียบ warm analysis ของ R11 snapshot กับ R12 ที่ 50 sweeps ได้ p50/p95 **0.0664/0.1085 → 0.0737/0.1202 ms**. Python allocation peak **10,607 → 11,591 bytes** และ max RSS **30,916,608 → 31,801,344 bytes**. ที่ 50k ต้นทุนอยู่ที่ parse/index และ resident process memory มากกว่าการ lookup คำสั้นในชุดคงที่. ขนาด file และ indexes ของแหล่งจริง ต้นทุนใน Embedded และรูปข้อมูลที่คล้ายกันหนาแน่นยังต้องวัดก่อนเลือก rollout.

## Verification และไฟล์สะสม

- `python3 -B` กับ filtered `unittest` discovery และ audit hook ที่ห้าม Git Exit 0, **373/373** ใน 1.685 s, failures/errors/skips 0/0/0. Full Suite inventory **385** (377 เดิม + 8) มี 12 methods ของ Development Runner ที่ Owner ต้องรันตาม Source Integrity. Mandatory **50 conversations / 108 Turns / 161 subtests**, negative controls 6/6, Publication Lifecycle และ Name Memory ผ่าน.
- `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` Exit 0, **4/4** ใน 0.882 s และ `pip check` Exit 0. Pilot PTY ผ่าน exact RAW, ไทย/Backspace/cursor, Ctrl+D, Ctrl+C, pipe EOF และ stdlib fallback. Production import guard ปฏิเสธ Pilot และทดสอบตั้ง/ถามชื่อสอง Turn ผ่าน.
- Ajv 8.20.0 Draft 2020-12 **3/3** schemas, 4/4 valid synthetic reports, 9/9 invalid v3 ถูกปฏิเสธ. Owner aggregate-only protocol 2/3 ผ่าน fixtures และ Exit 2 เมื่อใช้ข้อมูลผิด schema. Protected Datasets **6/6** และ frozen reports/oracles ตรง opening manifest.
- เพิ่ม `experiments/thai_pilot/{knowledge,knowledge_import}.py`, `project_lexicon.jsonl`, `tests/test_thai_pilot_r12.py`, สัญญาและรายงานนี้. แก้ `experiments/thai_pilot/{__init__,resources,lexicon,spelling,grammar,planner,interactive,evaluate}.py`, README และ DESIGN. Pilot รวม 13 modules กับ authoritative JSONL asset หนึ่งไฟล์ [ไฟล์สะสมถึง R11](thai-pilot-r11.md#interactive-performance-และ-verification).
- Documentation Consistency ตรวจ 4 Markdown files, 286 local links/anchors, trailing whitespace/EOF, README Python 4/4, Bash syntax 8/8 และ Python syntax 15 files. Opening manifest ตรง 136 ไฟล์เดิมนอกขอบแก้. ตัวอย่าง JSONL ในสัญญาผ่าน validation และวิเคราะห์ 3/3 ข้อผ่าน CLI พร้อม provenance และ edit evidence. Architecture Diagram Review ใช้ Mermaid 10.9.3 parse 7/7 ด้วย DOM adapter และเทียบ JSONL → validation/index → lattice, repair, grammar และ inspector ตามซอร์ส.
- macOS arm64 เป็นแพลตฟอร์มที่ตรวจ Linux, Windows, Clean Clone, Embedded และ GitHub Mermaid rendering เป็น `NOT_TESTED`. TASK-022 unchecked, Manual Review TASK-012 Pending 32/32. Owner Full Suite, Commit/Push, Remote CI และ Merge รอหลักฐาน.
