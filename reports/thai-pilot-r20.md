# TASK-022-R20 · Joint lexical and semantic recovery

## Public oracle after freeze

Runtime/resources ตรึงด้วย fingerprint ก่อนรัน fresh และ resource-only. Expected outcomes ระบุทั้งข้อห้ามและสิ่งที่ต้องรักษา.

| ID | ข้อความ | Expected |
| --- | --- | --- |
| F01 | ฉันอานหนงสือค้าบ | READ/หนังสือ/SPEAKER; INSERT สองช่วงไม่ทับกัน; ค้าบ เป็น variant |
| F02 | ฉันอ่านหนงสือไม่ไหวคร้าบ | READ/หนังสือ + NEG(ABLE), INSERT หนึ่งช่วง |
| F03 | เมื่อวานฉันดื่มน้ำชคร้าบ | DRINK/น้ำชา/PAST; กู้ noun จาก known prefix และ INSERT |
| F04 | ฉันจะไม่เริ่มเขีบนค้าบ | WRITE/INTENDED(NEG(START)), SUBSTITUTE ถ้าแยกได้ |
| F05 | ฉันอ่านข่าวคร้าบ | READ/ข่าวเดิม; ไม่มี edit |
| F06 | ฉันดื่มชาน้ำค้าบ | ไม่เปลี่ยน exact lexical nouns เพื่อบังคับเป็นเครื่องดื่ม |
| F07 | ๘๙คุณทำอไร | opaque digits และ role คงเดิม; ไม่มี accepted edit |
| F08 | ดีคับ | SOCIAL_OPEN พร้อม unresolved pragmatic note; ไม่มี edit |

Resource-only A/B ตรึง Python. R01–R03 «โอเคค๊าบ», «ช่วยแนะนำหน่อยค๊าบ», «วันนี้เหนื่อยมากค๊าบ» ต้องใช้ alias exact ใน B ได้ ACKNOWLEDGE/REQUEST_ADVICE/STATE ตามลำดับ และไม่มี accepted edit. A ไม่มี form นี้. R04 «ฉันดื่มชาแทม» ใน B ต้องมี competing spelling สองรูปสู่ DRINK/น้ำชา และยังตอบที่ความหมายร่วม. R05 «ฉันดื่มชาทูล» สองรูปให้ชาเย็น/น้ำชา ต้อง AMBIGUOUS และไม่มี edit ถูกยืนยัน. คำสมมติใช้วัด arbitration เท่านั้น. R06 ลองใช้รูป exact «ไม่» เป็น particle alias ต้องถูกปฏิเสธจาก conflict guard. [Fixture](../scripts/experiments/fixtures/r20_variation.jsonl)

## Audit และการออกแบบ

| สิ่งที่มีอยู่ | Root cause และสิ่งที่ R20 ปรับ |
| --- | --- |
| R7 [`TextView / _clusters`](../experiments/thai_pilot/orthography.py) ให้ RAW/NFC และ Thai written-unit heuristic. R12 [`KnowledgeBase.matches`](../experiments/thai_pilot/knowledge.py#L347) เดิน trie ให้ทุก terminal. [`build_lattice / paths`](../experiments/thai_pilot/lexicon.py) สร้าง grounded edges จาก cluster starts และ enumerate paths ตามงบ | คง lexer/trie เดิม. Cluster คือขอบทดลอง, prefix คือทางผ่าน trie, terminal ให้ surface/sense candidates. Recognition-only เป็น observation จึงไม่มีสิทธิ์ส่ง frame. Selected lexical path คือหลักฐานที่ Grammar ใช้ได้; lexical edge ที่อยู่ใน lattice ยังเป็นทางเลือก |
| R9/R10 [`_operations / _seams / paths`](../experiments/thai_pilot/spelling.py) ใช้ deletion/word/boundary indexes และ UNKNOWN windows. R13 ขยาย vocabulary diagnostics โดยไม่ promote L1 | Repair เดิมหยุดตรง exact fragment นอกข้อยกเว้น. R20 `_anchored_windows` ทดลองรอยขอบที่มี UNKNOWN ร่วมกับ exact prefix/suffix และตรวจ `_preserves_anchor`. Edit ต้องอยู่นอก anchor และคงตัวอักษรของ anchor. WH ใช้เฉพาะ sense เดิมของ anchor; คำนามแก้โดยให้ slot/grammar ตรวจความเข้ากัน. Spacing หนึ่งตำแหน่งรองรับเมื่ออยู่ใน window ที่มี UNKNOWN. ไม่มี alphabet enumeration หรือการ sweep เปลี่ยนคำที่รู้ทั้งหมด |
| R19 ส่ง corrected paths เข้า grammar เดียวกับ event/scope เดิม | คง parse และ planner. Exact complete reading อยู่ก่อน recovery. `_recover` memoize parse ตาม path และเก็บชุด edit IDs แม้หลาย paths ให้ความหมายเท่ากัน. Provenance identity ของ proposal ถูก deduplicate. เมื่อ graph-backed alternative แข่งกัน ระบบยังไม่ยืนยัน edit. ไม่มี edit cost ที่ชนะเหนือ semantic competition |
| `คับ` มี PARTICLE alias แบบ CASUAL อยู่แล้ว; ไม่มี `ค้าบ/คร้าบ`. Social open เดิมตรวจ register ของ form | [R20 JSONL](../experiments/thai_pilot/variation_r20.jsonl) เพิ่ม aliases ผูก sense เดิม และ observation คับ/QUALITY. Grammar ใช้ canonical polite register ของ sense แยกจาก register ของ surface. Local supplement เพิ่ม form ของ existing PARTICLE sense ได้ถ้าไม่ชน grounded form. `Analysis.lexical_notes` แสดง unresolved social/assessment, variation และจุดซ่อม. `ดีครับ` มี SOCIAL_OPEN ตามสัญญาและยังขาดสิ่งที่ถูกประเมินหรือบริบทชี้เจตนา |

Localization แยก UNKNOWN, recognized unresolved, orphan combining mark, unresolved construction และ competing readings แบบพิกัด. Known diagnostic vocabulary ใช้ maximum covering span จาก prefix scan. กรณีที่หลักฐานแยก missing argument, sense หรือ scope ไม่ได้ยังใช้ construction/competition diagnosis. ข้อสังเกต optional ไม่อนุญาตให้สร้าง event หรือแก้ตัวเลข ชื่อ และ operator.

### Research evidence

- [NECTEC Thai OCR](https://www.nectec.or.th/NTJ/No1/No1_full_3.html) ใช้ dubious areas และ modified edit distance ร่วมกับ POS trigram/Winnow. นำแนวคิดจำกัดพื้นที่ซ่อมและใช้บริบทตรวจขอบมาใช้. ค่าต้นทุนจาก OCR ต้องมีข้อมูลยืนยันเพิ่มเติมก่อนใช้กับภาษาพิมพ์
- [Naratwong et al.](https://th.globals.ieice.org/en_transactions/information/10.1587/transinf.2018EDP7016/_p) ใช้ lexicon-assisted word merging และ POS ช่วย boundary recovery. นำหลักคงทั้ง compound และส่วนประกอบมาใช้ร่วมกับ trie; CRF ไม่จำเป็นต่อ mechanism ที่เพิ่ม. [Chormai et al.](https://aclanthology.org/2020.coling-main.407/) ใช้ syllable clues ช่วย segmentation แบบ neural. Cluster ใน Pilot เป็นขอบทดสอบอักขรวิธี และไม่ได้รับรองการแบ่งพยางค์
- [Lertpiya](https://digital.car.chula.ac.th/chulaetd/8531/) แยก error detector จาก contextual Seq2Seq correction เพื่อลด overcorrection บน social text. R20 คง spelling เป็น proposal หลังตรวจช่องว่าง และรับ informal aliases ผ่าน lexical evidence. [ThaiEditBench](https://aclanthology.org/2026.aacl-short.17/) แยก error types กับ text length และให้คะแนนแบบ spans. ใช้แนวคิดแยก detection/repair/false edits โดยไม่ใช้ corpus หรือ neural models ของงานเหล่านั้น
- PyBot pinned revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ใช้ normalize lane ร่วมสำหรับ shorthand, stretching และ ambiguous one-edit corrections. Pilot เก็บ original evidence และไม่ใช้การ rewrite สตริงก่อน grammar. อ่านเฉพาะซอร์ส ไม่ execute หรือคัดลอก. [Pinned normalize.py](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py)

## Owner-derived reproduction

ค่า R19 มาจาก checkout ก่อนแก้ และตรวจซ้ำด้วย profile R20 ที่ปิด recovery/variation. ตรวจ code points ของ RAW ทุกข้อใน public fixture; คอลัมน์ hex มี prefix U+ โดยละเพื่อความกระชับ.

| RAW | Code points (hex) | R19 → R20 |
| --- | --- | --- |
| สวัสดีครับ | 0E2A 0E27 0E31 0E2A 0E14 0E35 0E04 0E23 0E31 0E1A | SUPPORTED → GREET exact |
| สวสดี | 0E2A 0E27 0E2A 0E14 0E35 | SUPPORTED → GREET INSERT |
| สวสัดี | 0E2A 0E27 0E2A 0E31 0E14 0E35 | SUPPORTED → GREET TRANSPOSE |
| สัวสดี | 0E2A 0E31 0E27 0E2A 0E14 0E35 | SUPPORTED → GREET TRANSPOSE |
| ดีครับ | 0E14 0E35 0E04 0E23 0E31 0E1A | SUPPORTED → SOCIAL_OPEN และ unresolved assessment |
| ัวสดี | 0E31 0E27 0E2A 0E14 0E35 | UNSUPPORTED → UNSUPPORTED, orphan mark |
| สวัสคับ | 0E2A 0E27 0E31 0E2A 0E04 0E31 0E1A | UNSUPPORTED → UNSUPPORTED, ให้ช่องว่างคำหลักแม้รู้ particle |
| วัสดีค้าบ | 0E27 0E31 0E2A 0E14 0E35 0E04 0E49 0E32 0E1A | UNSUPPORTED → GREET, INSERT + alias |
| สวัสดีคร้าบ | 0E2A 0E27 0E31 0E2A 0E14 0E35 0E04 0E23 0E49 0E32 0E1A | UNSUPPORTED → GREET ผ่าน alias |
| ดีค้าบ | 0E14 0E35 0E04 0E49 0E32 0E1A | UNSUPPORTED → SOCIAL_OPEN และ unresolved assessment |
| ดีคร้าบ | 0E14 0E35 0E04 0E23 0E49 0E32 0E1A | UNSUPPORTED → SOCIAL_OPEN และ unresolved assessment |
| คุณทำอไร | 0E04 0E38 0E13 0E17 0E33 0E2D 0E44 0E23 | UNSUPPORTED → REQUEST_INFO/DO, INSERT นอก anchor «ไร» |

## Transfer และผลประเมิน

RED `python3 -B -m unittest -q tests.test_thai_pilot_r20` Exit 1 มี 17 failures/2 errors ใน 5 methods. Contract SHA-256 `6b01870dea262cf4d102ebb8565b9da6d43bc9ae99f82b1474dac553c7bd085a`, oracle `8fb47dded3159100916f953393098c8de0e2cad4c3ba86ac650ceddb81aec5ba`. Regression ระหว่างทางพบ duplicate proposal IDs จาก legacy compound window และ anchored window ทำให้ identical edit ทั้งคู่ถูกนับเป็น competing. แก้ dedup ตาม spelling evidence และคง frozen expected results. R14 equality ยังพบ diagnostic แตกต่างตาม flags จึงใช้ lexical inspection หลังบันทึก analysis เหมือนกันทุก profile.

| มิติ | Denominator และผล |
| --- | --- |
| Lexical recognition/variation | Exact PARTICLE canonical/register และ selected path ผ่าน 15/15 ข้าม social, ACK, request, affect, capability. กรณี คับ/QUALITY lexical-only 1/1 ไม่ promote ให้เป็น grounded |
| Segmentation และ candidate recall | Anchored resegmentation 3/3 ครอบ WH suffix, noun prefix และ noun suffix พร้อม internal spacing. Correct proposal และ accepted edit 3/3. Mixed cases 4/4 มี accepted edit แยกจาก alias และรักษา event facets ตาม oracle |
| Sense / semantic equivariance | Resource R04 เก็บ 2/2 competing forms ให้ DRINK/น้ำชา เดียวกันและยังตอบได้. R05 เก็บ 2/2 sense distinctions และถามชี้แจง. ทั้งสองไม่มี confirmed edit |
| Intent / response | Public aliases 15/15 มี acts ตาม rubric. Social fragment 3/3 คง unresolved assessment note. Scope test ของ SELECTED WRITE ใช้ INTENDED → NEGATIVE → START; resource requests ใช้ ASK_ADVICE_TOPIC ตาม availability ของ advice response |
| Negative/coverage | 5/5 controls ไม่มี accepted edit; anomaly 1/1; forced budget 1/1 ABSTAIN. Fresh F01–F05 สร้างความหมายตาม oracle 5/5, F08 SOCIAL_OPEN ที่ยังมี pragmatic ambiguity. F06/F07 งดสรุปตามข้อห้าม 2/2. ไม่พบ overcorrection/false assertion ใน controls หรือ fresh. F03 frame เก็บ PAST แต่ acknowledgment เดิมละเวลา: ถ้อยคำครบตาม rubric **5/6** ใน supported fresh |
| Fresh scope | 8 public cases หลังตรึง runtime. F01 ยืนยัน edit สองช่วงและรักษา variant; ยังไม่รองรับหลาย edit ที่ต้องประกอบภายใน lexical window เดียว. ผลทั้งหมดเป็น Agent evaluation |

`python3 -B -m scripts.experiments.pilot_joint_benchmark resource` Exit 0. R01–R03 3/3 transferred particle form โดยไม่แก้ Python; R04/R05 ทั้งคู่รักษาความต่างของ certainty; R06 1/1 rejected conflicting negator. Snapshot A `2c517e2e1e322a1b4ed2ce66379a032573fa1d7d935af36c8d736f5e2d77a740` และ B `3bb211fe32f08f4adf96eb52ec9bf33428f2b63c093ffdb69c6ab1ceea1f9fba`. Runtime/resource fingerprint รอบแรก `f157c0e8b67b6dbc5c1f16f02f1011651e575aa19a103913af28c94a22e0ccac`; รอบ re-freeze `f17262c4cffb82e272c747b95886c141de4aa2e862d74c863fed8f0b6791a585`. แต่ละรอบ snapshot A/B ใช้ Runtime เดียวกัน. Fixture file SHA-256 `9f48fa610dc5e8d8c9314d0c649cbe6103af586103926f183ff5f041c8536b2b`.

## ข้อจำกัด

การกู้ unknown ใช้ขอบ cluster heuristic และ known fragment หนึ่งด้าน. ยังไม่ซ่อมช่วงที่ประกอบด้วย exact valid tokens ทั้งหมด, whitespace หลายแบบใน window, ข้อผิดพลาดซ้อนภายในคำเดียว หรือวลีที่ขาดหลายตัวอย่าง «สวัสคับ». การละคำกับ corruption ยังแยกไม่ได้ทุกกรณี. R20 ยังไม่อาศัยบริบทต่อเนื่อง. Weighting แบบมี calibration และ scope adjudication ที่ละเอียดกว่าที่ grammar ระบุให้รอหลักฐานเพิ่มเติม. Protocol 2/3 คง schema และไม่วัด semantic-equivalent repairs หรือ lexical notes โดยตรง; sealed data ยังอยู่กับ Owner.

### Re-freeze และ fresh เพิ่มเติม

R13 A/B projection พบว่าการเก็บ lexical notes ใน dataclass ทำให้ derived recognition state ค้างเมื่อแยก optional vocabulary. เปลี่ยน notes เป็น property ที่คำนวณจากหลักฐานใน Analysis ล่าสุด และ CLI ใส่ notes ใน JSON ตอน serialize. R13/R14 oracles คงเดิม. Re-freeze fingerprint `f17262c4cffb82e272c747b95886c141de4aa2e862d74c863fed8f0b6791a585` ก่อน replay และ two fresh contrasts.

- G01 «ฉันไม่อยากดื่มน้ำชค้าบ» ต้องได้ DRINK/น้ำชา, NEG ครอบ DESIRED, INSERT และ CASUAL alias.
- G02 «คุณกำลังอานช้าไหมค้าบ» ต้องได้ CONFIRM/READ/ADDRESSEE, QUESTIONED กับ ONGOING และ MANNER SLOW; spelling repair ห้ามเปลี่ยนเป็น assertion.

G01–G02 ผ่าน 2/2. รวม F+G: 7/10 full semantic checks, 1/10 social fragment พร้อม unresolved assessment, 2/10 appropriate abstention (คืน UNSUPPORTED โดยไม่มี accepted edit หรือ frame). ข้อความตอบครบตาม rubric 7/8 ใน supported fresh; F03 ละเวลาในคำตอบ. ผลไม่พบ overcorrection หรือ false assertion ในชุดนี้.

## Verification และไฟล์สะสม

- Runtime ใช้ standard library เดิม. Filtered Regression without Git **417/417** ใน 3.848 s (Exit 0), Pilot **101/101**, Live **4/4** ใน 0.847 s (Exit 0) และ `pip check` Exit 0. Full Suite inventory **429 methods** มี 12 รอ Owner. ผล Full Suite ล่าสุดของ Owner ยัง **FAILED R16 9 failures / 2 errors**. Runner และ assertions คงเดิม
- Protected artifacts **6/6** ตรง pinned SHA-256. Opening inventory **222 พาธ** คงเดิม **211 พาธ**. Production module/Engine smoke ผ่าน Pilot import blocker. Concurrent deterministic replay **40/40**. Aggregate protocols 2/3 ตัวอย่างสมมติ Exit 0 และ MATCH 1/1 โดยไม่มีข้อความในผลรวม. Feedback schemas **3/3** จาก Ajv 8.20.0 (4 valid / 9 invalid, strictTypes warning เดิมของ v2)
- Pipe CLI Exit 0 แสดง `RESEGMENTED_EDIT`, `LEXICAL_VARIATION`, `lexical_notes`, RAW และ spans ใน `/debug` กับ `/json`. Documentation Consistency ผ่าน (Markdown 4 ไฟล์, local links/anchors 336, Python examples 4, Bash syntax 7). Architecture Diagram Review เทียบ source และ Mermaid 10.9.3 parse **9/9**. Linux, Windows, Clean Clone, GitHub rendering, Remote CI, Merge และ independent evaluation ยังไม่มีผล
- เพิ่ม 7 ไฟล์ ได้แก่ lexical evidence module, variation resource, 5-method test module, contract, benchmark, resource fixture และรายงานนี้. Pilot สะสม **28 modules / 21 resources**, knowledge snapshot **250 bindings / 231 forms / 221 grounded senses / 14 lexical-only senses**. แก้ Pilot เดิม 9 modules และ README/DESIGN. [ชุดไฟล์สะสมก่อนรอบนี้](thai-pilot-r19.md#performance-และ-verification)

### Performance

`python3 -B -m scripts.experiments.pilot_joint_benchmark r19` และ `r20` Exit 0. CPython 3.14.8/macOS arm64. Matched arms ใช้ Runtime เดียว เปิด/ปิด anchored recovery และสลับ bundled snapshot ตาม profile; 50 warm sweeps. ตารางใช้คู่ rerun ลำดับเดียวกันหลัง freeze. Cold first analysis 668.02 → 738.16 ms, peak RSS 100.34 → 101.63 MB, steady RSS 99.99 → 101.29 MB. การรันคู่ก่อนหน้ามี cold 671.60 → 673.51 ms และ p95 joint 0.878 → 0.388 ms แสดงความแปรปรวนของ timing เก็บค่าทั้งสองรอบไว้.

| Workload | p50 ms R19 → R20 | p95 ms R19 → R20 | Python allocation peak B | Max candidates / edges / proposals |
| --- | ---: | ---: | ---: | ---: |
| R16 16 | 0.314 → 0.337 | 0.533 → 0.595 | 99,578 → 99,578 | 2 / 15 / 3 ทั้งคู่ |
| R19 composition 10 | 0.328 → 0.360 | 0.422 → 0.442 | 58,446 → 58,493 | 1 / 21 / 2 ทั้งคู่ |
| R20 joint 10 | 0.252 → 0.263 | 0.367 → 0.401 | 38,471 → 38,361 | 1 / 13 / 4 ทั้งคู่ |

Matched legacy workloads รักษา status distributions; joint workload 1 partial/9 unsupported → 8 supported/2 unsupported. Forced `max_spelling_steps=1` คืน ABSTAIN ทั้งสอง profiles. Graph/paths ยังเดินข้างหน้าเท่านั้นและไม่คืนคำตอบจาก search ที่หยุดก่อนครบ.
