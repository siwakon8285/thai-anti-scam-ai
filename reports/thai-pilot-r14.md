# TASK-022-R14 · Large-scale Thai Semantic Knowledge

## Fresh exploratory oracle

กำหนดก่อนรันหลังตรึง runtime และ resources fingerprint `0faa26fa1910ab20659f1b86e09a56d8e5e0625d080a59bac18bdc2a81c1a98a`. เป็นการสำรวจของ Agent จากข้อความสมมติและใช้ expected fields ด้านล่าง.

| ID | ข้อความ | Expected interpretation or restraint |
| --- | --- | --- |
| F01 | เมื่อวานพี่ไปสนามบิน | MOVE/สนามบิน/PAST และตอบรับปลายทาง |
| F02 | คุณดื่มน้ำผลไม้ไหม | DRINK/น้ำผลไม้/ADDRESSEE/CONFIRM และตอบตามความสามารถของโปรแกรม |
| F03 | ฉันไม่อยากได้ก๋วยเตี๋ยว | DESIRE/ก๋วยเตี๋ยว/NEGATIVE และไม่ยืนยันการได้มา |
| F04 | เขาชอบดื่มชาเย็น | PREFER/DRINK/ชาเย็น และใช้ IS_A สองขอบ |
| F05 | แม่ดื่มน้้ำผลไม้แล้ว | DRINK/น้ำผลไม้/COMPLETED และลบวรรณยุกต์ซ้ำในส่วนแรก โดยคง RAW |
| F06 | พ่อดื่มน้ำชาแล้ว | DRINK/น้ำชา/COMPLETED; คงอย่างน้อยสอง synset candidates หากไม่มี exact mapping |
| F07 | ฉันมีกล้องถ่ายรูปสองตัว | อาจรู้รูปหรือ synset; งดสรุป possession และจำนวน |
| F08 | เขาดื่มน้ำส้ม | งดเลือก synset จากคำหลายความหมายและไม่ยืนยันชนิดของสิ่งที่ดื่มด้วย external senses |
| F09 | กระผมชื่อสนามบิน ๖ | งดแสดงชื่อใน associations และงดตีความความหมายชื่อ |
| F10 | พี่อยากดื่มเครื่องดื่มร้อน | ความต้องการดื่มร้อน; ถ้า grammar ยังอ่านตัวขยายไม่ได้ ให้งดสรุปว่าเป็นเครื่องดื่มเย็น |
| F11 | ไม้ | คง synsets ที่แข่งขันกันและงดเลือก sense ที่ไม่มีหลักฐาน |
| F12 | โรงพยาบาลเป็นสถานที่รักษาคนป่วย | ข้อความนิยาม/คุณสมบัติหลายส่วน; งดสรุป frame แทนเมื่อ grammar ยังไม่รองรับ |

## Post-fix fresh oracle

หลังพบช่องว่างของ external compound diagnostics และเพิ่มตัวทดสอบแยก ตรึง fingerprint `19df033716065b086430c0661051c2bd9c92e1b70944d8472775a9242e39eeb0`. รัน F01–F12 เป็น replay และกำหนด G01–G04 ก่อนรัน.

| ID | ข้อความ | Expected interpretation or restraint |
| --- | --- | --- |
| G01 | พี่ไม่อยากได้ข้าว | DESIRE/WANT/ข้าว/NEGATIVE และคง sense ของข้าวที่ grammar เดิมรองรับ |
| G02 | เขาดื่มน้ำมะนาวแล้ว | คงหลักฐานรูปหรือ association หากพบ และงดให้ DRINK frame เต็มเมื่อกรรมยังไม่มี grounding |
| G03 | แม่อยากกินก๋วยเตี๋ยวหรือขนมปัง | งดเลือกอาหารหรือยืนยันว่ากินเมื่อ grammar ยังประกอบคำถามทางเลือกไม่ครบ |
| G04 | คุณอยากไปสนามบินไหม | คำถามเกี่ยวกับความต้องการเดินทาง; งดสรุปการเดินทางเมื่อยังประกอบ serial modality ไม่ได้ |

## Post-index fresh oracle

ตรึง fingerprint `37ff711776750c976259f6fc9e9a1de0ae921eaa6d4848b4c128d493df51af12` หลังปรับ representation ของ index. เทียบ F และ G กับผลก่อนหน้าแยกจากชุด H.

| ID | ข้อความ | Expected interpretation or restraint |
| --- | --- | --- |
| H01 | พรุ่งนี้เขาไปสนามบินไหม | MOVE/สนามบิน/FUTURE/CONFIRM; คำตอบไม่ยืนยันแผนของบุคคลอื่น |
| H02 | เธออยากได้เครื่องดื่มเย็น | ถ้ายังไม่รองรับ «เธอ» ให้งดตั้ง actor จากการคาดเดา |
| H03 | คุณมีลูกกุญแจไหม | ตรวจ exact association ของคำประสมเมื่อมีในคลัง; งดระบุว่ามีของเมื่อ grammar ไม่รองรับ |

## แหล่งข้อมูล สิทธิ์ และ inventory

Owner อนุมัติ Thai WordNet แบบมีเงื่อนไข. ตรวจ artifact Thai OMW จาก repository release v2.0 revision `f75be19ec590da12a7a5665e361690b5badb7a25`. ไฟล์ที่เก็บเป็น raw `wns/tha/wn-data-tha.tab` ใน OMW 1.0 tab format. Reference IDs ใช้ Princeton WordNet **3.0** offsets และระบุ namespace `pwn:3.0:`. จำนวนและสิทธิ์ผูกกับไฟล์นี้. NICT อนุญาตใช้ คัดลอก แก้และแจกจ่ายโดยคง copyright notices, statements และ disclaimer กับทุกสำเนาตาม license. เก็บ original `LICENSE` และ `citation.bib` คู่กับต้นฉบับ และให้เครดิตตาม publisher. ระบุชื่อในฐานะแหล่งที่มา. Source SHA-256 `33445c39f9329130012e8013113023b42c630bbcbb61d49434d86bbdb2c710cf`; license SHA-256 `b3c0ce7a086f7b57ecba69751e8b00371de00c49eba8ca4676fcce43bf2af552`. [OMW v1 และ version linkage](https://omwn.org/omw1.html) · [Release v2.0](https://github.com/omwn/omw-data/releases/tag/v2.0) · [Manifest](../experiments/thai_pilot/third_party/thai_wordnet/manifest.json) · [License](../experiments/thai_pilot/third_party/thai_wordnet/LICENSE)

| Layer | จำนวนที่ตรวจ |
| --- | ---: |
| รูปคำ PyThaiNLP | 60,965 forms |
| Thai WordNet raw | 82,504 unique lemmas / 95,517 lemma rows / 73,350 synset IDs |
| Thai WordNet normalized | 82,499 unique lemmas / 95,512 lemma–synset associations / 73,346 synset IDs |
| POS suffixes ของ normalized associations | nouns 74,506, verbs 12,630, adjectives 5,861, adverbs 2,515 |
| Thai WordNet explicit relation edges และ definitions ใน artifact | 0 edges / 0 definitions |
| Thai WordNet implicit synset co-membership | 15,843 multi-member synsets, 31,591 unordered member-pair incidences |
| Project knowledge | 206 bindings / 196 forms / 195 senses / 185 grounded / 10 lexical-only |
| Reviewed mapping | 8 EXACT / 1 BROADER |
| Project relations | 12 explicit relations รวม 6 `IS_A` ใหม่ |

`python3 -B -m experiments.thai_pilot.wordnet_import` Exit 0. ตรวจขนาดและ hashes ทั้งสาม artifact, UTF-8 strict, header/lemma schema, POS suffix/offset, version, NFC และ duplicates. แยก 5 แถวที่มี private-use characters ออกจาก index และคงต้นฉบับ byte-exact. ไม่มี duplicates หลัง normalization. Digest ของ sorted normalized rows `04fd43159741bf8d1217cdbe29b4e17383ab9a33f4c49e7c271336c59d0adf43`. Importer อ่านไฟล์ local ที่ตรง manifest และแสดง aggregate. กราฟ Princeton, wordnets อื่น, LEXiTRON และแพ็กเกจ NLTK/wn/PyThaiNLP อยู่นอก resource bundle นี้.

## สถาปัตยกรรมและเหตุผล

- Thai WordNet แยก lemma และ synset offset ใน snapshot แบบอ่านอย่างเดียว. เก็บ string tables ร่วมกับ forward/reverse packed integer indexes. Exact lookup จับ NFC lemma และ `members` คืนคำร่วม synset. Multiword lemmas อยู่ใน snapshot. Pilot ตรวจช่วงจาก RAW/NFC lattice และลอง prefix ร่วมกับขอบคำข้างเคียงสำหรับคำประสม. ใช้งบกับ prefix probes, exact lookups และจำนวนผลลัพธ์. เมื่อเกินงบละผล lookup ทั้งชุดพร้อม `semantic_limited`. Grammar path exhaustion ยังคง ABSTAIN.
- แผนที่ sense ที่โครงการตรวจแล้วตรวจทั้ง lemma–synset pair, POS, project sense, mapping kind และความขัดแย้งก่อนเปิดใช้. `EXACT` จะแสดงว่าเลือก sense โครงการต่อเมื่อ lexical path ที่ชนะใช้ sense ID เดียวกัน. `BROADER` ใช้บอกแนวคิดกว้าง เช่น «เบียร์» เชื่อมได้กับ «เครื่องดื่ม» โดยคงกรอบ DRINK แบบ partial และงดกำหนดกรรม. `UNRESOLVED` เก็บทุกทางเลือกที่พบ เช่น นามและกริยาของ «โทรศัพท์». คำร่วม synset เป็น association; การเลือก synonym ทดแทนในประโยคต้องมีข้อมูล usage เพิ่ม.
- Project JSONL เก็บ NOUN concepts และ `IS_A` ที่ตรวจแล้ว. ตรวจ references และ cycles ก่อน compile compatibility. Ancestor API เดินทางเดียวเฉพาะ `IS_A`; เมื่อ traversal ใช้งบหมดจะคืนข้อผิดพลาดโดยไม่มีผลบางส่วน. ประมวลผล `RELATED` และ relation ชนิดอื่นเป็น direct lookup. Meronymy, antonymy และ hypernymy ของ WordNet ต้องมีแหล่ง edges ที่อนุมัติเพิ่ม. กราฟในรอบนี้ไม่อนุมานความจริงเกี่ยวกับผู้ใช้.
- Grammar ใช้ compatibility ที่มีอยู่. «ชาเย็น → เครื่องดื่มเย็น → เครื่องดื่ม» รับช่วง DRINK, «ก๋วยเตี๋ยว → อาหาร» รับช่วง EAT และ «พิพิธภัณฑ์ → สถานที่» ใช้ใน MOVE. คู่ explicit มีสิทธิ์ก่อน inheritance. `DO + อาหาร → COOK` เป็นการเปลี่ยน predicate เฉพาะคู่และไม่ inheritance. ผลเลือกยังเก็บ object เฉพาะตัวเดิม. ชั้น DESIRE ประกอบ `DESIRE + ACQUIRE + NP` โดยใช้ reading กริยา «ได้รับ» ของ «ได้» และเก็บ scope ของการปฏิเสธ.
- «พี่ดื่มน้้ำชาแล้ว» เดิมแบ่ง unknown «น้้ำ» ก่อน NOUN «ชา». Spelling สร้าง «น้ำ» และส่งสอง NOUNs เข้า grammar ซึ่งไม่มีช่องสำหรับกรรมสองคำติดกัน. R14 ลบวรรณยุกต์ซ้ำภายในส่วน unknown แล้วประกอบคำทางเลือกกับ suffix ที่สะกดเดิมเพื่อหา grounded compound «น้ำชา». ต้องมี complete grammar reading ก่อนรับ edit. พิกัด RAW/NFC [8,9) คงอยู่. เพิ่ม lexical-only MANNER «ช้า» และ «เร็ว» ให้รูปเดิมเป็นหลักฐานป้องกัน fuzzy repair ที่ขัดการอ่านจริง.
- งาน Thai WordNet ใช้ bilingual alignments, POS, การแปลและเครื่องมือทบทวนร่วมกัน. จึงต้องตรวจ sense และ usage รายคำก่อนใช้กับ argument structure. PyBot revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ใน subsystem lookup ใช้ lexical forms ร่วมกับ role และขอบเขตของข้อความก่อนเลือก entry. อ่าน source แบบ static แล้วใช้แนวเดียวกันในการบังคับให้คำที่พบและหลักฐานไวยากรณ์ผ่านคนละขั้น. [Thai WordNet Construction](https://aclanthology.org/W09-3420/) · [OMW methodology](https://aclanthology.org/P13-1133/) · [PyBot lookup](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L5131)

## A/B และผลสำรวจ

A ใช้ R13 snapshot/grammar/spelling ผ่าน `external_semantics=False`; B ใช้ R14 project grounding, grammar, spelling และ Thai WordNet diagnostics. ใช้ PyThaiNLP และ budget เดียวกัน. ผล frame ที่เพิ่มใน B มาจาก reviewed project senses, class inheritance, DESIRE construction และ spelling reparse. ความหมายจากภายนอกแสดงเป็นหลักฐานประกอบแยกต่างหาก. [Oracle ที่ตรึงก่อนแก้](../docs/thai-pilot-r14-contract.md#paired-development-oracle)

| Development endpoint | A | B |
| --- | ---: | ---: |
| Exact lexical target spans จาก 10 occurrences (project หรือ PyThaiNLP) | 10/10 | 10/10 |
| พบ WordNet associations ของ target เดิม | 0/10 | 10/10 |
| Exact association ยืนยัน sense โครงการที่ถูกเลือก | 0/7 | 7/7 |
| Complete semantic frame/act ที่ตรงโจทย์ | 2/16 | 10/16 |
| Partial status | 3/16 | 1/16 |
| Unsupported status | 11/16 | 5/16 |
| Response appropriateness ในข้อที่ได้ความหมายเต็ม | 2/2 | 10/10 |
| Accepted compound spelling recall | 0/1 | 1/1 |
| False interpretation / overcorrection | 0/16 · 0/15 | 0/16 · 0/15 |

Target ที่มี sense แข่งกัน «โทรศัพท์», «ตา», «เบียร์» คง associations โดยไม่มีการเลือกจากลำดับ **3/3**. «เขาทำก๋วยเตี๋ยว» เปลี่ยนจาก partial DO เป็น unsupported เมื่อรู้จักกรรมแต่ยังไม่มีคู่ compatibility. «เขากินชาเย็น» แสดงข้อจำกัดของ กิน ในความหมายดื่ม. Test-first เริ่ม RED ด้วย missing implementation. หลังเขียนรุ่นแรกพบ 3 failures ได้แก่ fixture co-members ตั้ง synset ที่มีสมาชิกเดียว, โครงสร้าง acquisition/desire ที่ยังขาด และ false correction «ช้าเย็น → ชาเย็น». แก้ fixture เป็น synset ที่ยืนยันแล้ว และเพิ่ม construction กับ lexical guards ตามลำดับ.

Fresh F08 พบว่าตัวตรวจใช้ช่วง «น้ำ» และ «ส้ม» แยกกันจนไม่แสดง synset ของ «น้ำส้ม». ตรึง negative test ก่อนเพิ่ม bounded prefix probes. Replay เก็บทั้งสอง synsets และคง UNSUPPORTED. หลัง re-freeze เพิ่ม G01–G04 และหลัง optimize index เพิ่ม H01–H03. ผลสุดท้าย F+G+H **8/19 full**, **0/19 partial**, **7/19 งดสรุปเหมาะสม** และ **4/19 construction ที่ยังไม่รองรับ**. กลุ่มงดสรุปและ construction ที่ขาดใช้สถานะ runtime UNSUPPORTED รวม 11/19. ไม่พบ false frame ใน **19** ข้อ. คำตอบตรงเป้าชัดเจน **5/8** ในข้อที่เข้าใจเต็ม. คำตอบสำหรับ F02 ยังเลี่ยงการตอบคำถามที่ถามถึงโปรแกรม ส่วน F03 และ G01 ตอบปฏิเสธกว้างกว่าความหมายเรื่องความต้องการ. F05 ซ่อม «น้้ำผลไม้» ด้วยกฎเดียวกับ «น้้ำชา». ทั้งสอง synsets ของ «น้ำชา» ยังคง UNRESOLVED ขณะ frame DRINK ใช้ project sense. สำนวนเชิงอุปมา ขอบเขต actor ตามการใช้ภาษาจริง และกริยาเรียงยังต้องประเมินเพิ่ม. ไม่มี sealed หรือ Human Evaluation ในรอบนี้.

## Performance และ memory

`python3 -B -m scripts.experiments.pilot_semantic_benchmark r13` และ `r14` Exit 0. CPython 3.14.8 / macOS arm64. ใช้ process แยกต่อ configuration, 1 warmup + 50 sweeps, nearest-rank p95 และ tracemalloc แยกช่วงวัด allocation.

| Workload | p50 ms A → B | p95 ms A → B | Analysis allocation peak A → B | Max candidates / proposals / associations A → B |
| --- | ---: | ---: | ---: | --- |
| R13 paired 12 ข้อ | 0.122 → 0.154 | 0.660 → 0.660 | 10,596 → 14,422 B | 2/3/0 → 2/3/18 |
| R14 paired 16 ข้อ | 0.106 → 0.137 | 0.220 → 0.211 | 10,556 → 15,645 B | 1/1/0 → 1/2/21 |

- WordNet artifact bundle 5,093,848 bytes. Packed integer arrays 1,387,484 bytes โดยวัดแยกจาก string tables. Startup project/vocabulary/WordNet/mapping ใน B **9.25 / 40.62 / 198.51 / 0.17 ms**. WordNet รวม validation และ build indexes. Cold exact 2.63 µs, warm exact 0.50 µs, warm co-members 0.74 µs, warm project ancestors 0.78 µs.
- Same-harness steady RSS **47.68 → 77.46 MB**, max RSS **48.04 → 77.84 MB**. ก่อนย้ายจาก dict/tuple adjacency ไป packed indices B วัด max RSS **110.41 MB**. Normalized digest คงเดิม. R13 historical 42.17 MB มาจากอีก harness. ไม่มีผล Embedded หรือแพลตฟอร์มอื่น.
- Stress 440 code points จากการซ้ำ phrase ให้ 80 associations และ 0 semantic candidates. `max_semantic_steps=1` คืน empty list และ `semantic_limited` สำหรับ «โทรศัพท์». `max_paths=2` ในข้อความกำกวมซ้ำและ `max_spelling_steps=1` ในข้อความที่ต้องซ่อมให้ ABSTAIN. Synthetic graph fixtures ตรวจ cycle, dangling edge, unsupported relation record, lookup limits และซ้ำหลัง NFC.

## Interactive Pilot

PTY Exit 0 ผ่าน prompt ไทย, /debug, /trace, /json และ /exit. «โทรศัพท์» แสดงทั้ง `pwn:3.0:00789448-v` และ `pwn:3.0:04401088-n` พร้อม ASSOCIATED_ONLY. «พี่ดื่มชาเย็นแล้ว» ได้คำตอบ `เข้าใจครับ เรื่องดื่มชาเย็นที่เล่า` และ Debug แสดง EXACT/SELECTED_PROJECT_SENSE กับสาย IS_A. «พี่ดื่มน้้ำชาแล้ว» ได้คำตอบ `เข้าใจครับ เรื่องดื่มน้ำชาที่เล่า` พร้อม accepted edit และ RAW/NFC เดิมใน inspection. โปรแกรมเริ่มด้วยบริบทว่างต่อข้อความ.

## Verification และไฟล์สะสม

- Filtered unittest พร้อม subprocess guard Exit 0 ผ่าน **388/388** ใน 2.424 s, failures/errors/skips 0/0/0. Pilot R7–R14 **72/72** รวม R14 9 methods. Replay 151 ข้อจากตารางรายงาน R6–R13 ให้ core/response parity **150/151**, ข้อเดียวที่เปลี่ยนคือ duplicate tone «พี่ดื่มน้้ำชาแล้ว» ตาม R14. ตรวจ opening SHA-256 manifest ตรง 157/167 ไฟล์ และต่างเฉพาะ 10 ไฟล์ที่อยู่ในขอบเขตแก้. Frozen reports/oracles อยู่ในกลุ่มที่ตรง.
- Live PTY `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` **4/4** Exit 0. `pip check` Exit 0. Mandatory 50 conversations / 108 turns, Publication Lifecycle และ Name Memory ผ่าน. Production import guard **29/29**. Aggregate CLI protocols 2/3 ใช้ schema เดิม ทดสอบ synthetic fixture ได้ MATCH และ resource fingerprint ตรง ส่ง input ผิด schema ได้ Exit 2.
- Full Suite inventory **400** methods (391 + 9). 12 Development Runner methods รอ Owner. Protected Datasets **6/6**. Ajv 8.20.0 Draft 2020-12 **3/3** schemas, valid fixtures 4/4 และ invalid v3 9/9 ถูกปฏิเสธ. Documentation Consistency ตรวจ 4 Markdown, 304 local links/anchors, 4 Python examples, 7 Bash snippets และ 20 Python files. ตรวจ Architecture Diagram เทียบ source flow และ parse Mermaid 10.9.3 grammar **7/7** ด้วย Node DOM adapter.
- เพิ่ม WordNet loader/importer และ semantic inspector, project supplement และ mapping manifest, Thai OMW bundle 4 artifacts, R14 contract/tests/benchmark/report รวม 13 ไฟล์. Pilot สะสม **18 Python modules และ 10 resource files**. แก้ 8 Pilot Python modules, README และ DESIGN. [ไฟล์สะสม R13](thai-pilot-r13.md#verification-และไฟล์สะสม)
- Owner ประเมินแบบ aggregate-only โดยใช้ final fingerprint ในหัวข้อ Post-index fresh oracle. Linux, Windows, Clean Clone, GitHub render, Embedded, remote CI และ merge ยังไม่มีหลักฐานรอบนี้.
