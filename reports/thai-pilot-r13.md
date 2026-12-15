# TASK-022-R13 · Large-scale Thai Vocabulary Integration

## Fresh exploratory oracle

กำหนดหลังตรึง Pilot Runtime และ resources digest `7fd66301fd48b38108df024f3535fddcf4425ed9e289659864876125c30d3ee9` ก่อนรันข้อความด้านล่าง. Agent review ของตัวอย่างสมมติ. วัดการปรากฏของรูปเป้าหมายแบบ exact, ความหมายที่สรุปได้ และการรับสารหรือระบุสิ่งที่ยังขาด.

| ID | ข้อความ | รูปเป้าหมาย | ความหมายหรือการงดสรุปที่คาด |
| --- | --- | --- | --- |
| F01 | พรุ่งนี้เขากินขนมปัง | ขนมปัง | EAT/ขนมปัง/FUTURE |
| F02 | แม่ไม่ดื่มน้ำชา | น้ำชา | DRINK/น้ำชา/NEGATIVE |
| F03 | คุณไปสวนสาธารณะไหม | สวนสาธารณะ | MOVE/DESTINATION/สวนสาธารณะ/ADDRESSEE/CONFIRM |
| F04 | เขาชอบน้ำชาไหม | น้ำชา | PREFER/น้ำชา/CONFIRM และไม่ยืนยันรสนิยม |
| F05 | พ่อกินน้ำชา | น้ำชา | งดสรุป EAT ถ้าไม่รองรับวลี «กิน» ในความหมายดื่ม |
| F06 | พี่ล้างนาฬิกา | นาฬิกา | รู้จักรูป L1 และงดเดากิจกรรมเต็ม แยกจาก partial ที่มีหลักฐาน |
| F07 | เขาวิ่งมาราธอนเมื่อวาน | มาราธอน | รู้จักรูป L1 และไม่เปลี่ยนกิจกรรมหรือเวลาเป็นอย่างอื่น |
| F08 | คุณมีกระติกน้ำไหม | กระติกน้ำ | รู้จักรูป L1 และไม่ยืนยัน possession |
| F09 | โคมไฟฟ | โคมไฟ เป็น hint | งดสรุปความหมายและรักษา RAW |
| F10 | หนูชื่อมะม่วง ๒ | มะม่วง อยู่ใน payload | ป้องกัน payload งดสรุปและงดแก้ |
| F11 | โรงพยาบาล | โรงพยาบาล | เห็นรูปสมบูรณ์และทางแบ่งอื่นได้โดยไม่มี frame |
| F12 | พี่ดื่มน้้ำชาแล้ว | น้ำชา เป็น spelling target | DRINK/น้ำชา/COMPLETED หาก spelling ยืนยันได้ มิฉะนั้นงดสรุป |

## Post-fix fresh oracle

ตรึงหลังแก้การป้องกัน payload ชื่อใน diagnostic pass. Runtime/resources digest `5351dc251f1cee1c7afb874e8fe5eb1c14e9e7cc9095d8b56d71c02a42a8a775`. ใช้ F01–F12 เป็น replay และคงผลรอบแรกในรายงาน.

| ID | ข้อความ | รูปเป้าหมาย | ความหมายหรือการงดสรุปที่คาด |
| --- | --- | --- | --- |
| G01 | หนู ชื่อโคมไฟ ๔ | โคมไฟ อยู่ใน payload | งดแสดง L1 และงดตีความชื่อ |
| G02 | แม่ดื่มน้ำชาหรือเปล่า | น้ำชา | DRINK/น้ำชา/CONFIRM หรือระบุข้อจำกัดตรงกับคำถาม |
| G03 | คุณซ่อมเครื่องซักผ้า | เครื่องซักผ้า | รู้รูป L1 และไม่เดาว่าเป็นล้างจาน |
| G04 | กางเกงงง | กางเกง ต้องลบสองอักษร | คง RAW และงดเลือกคำสะกดหรือความหมายเอง |

## Provenance และผลนำเข้า

Owner อนุมัติเฉพาะ `words_th.txt`. ตรวจจาก HTTPS ที่ revision `0172179933e854d47be62068131fc612ca4501ec` บันทึก URL, attribution, hashes และ counts ใน manifest. License table ของ revision เดียวกันจัดไฟล์ใต้ **CC0-1.0** ซึ่งอนุญาตการคัดลอก แก้ไข และแจกจ่ายตามขอบเขตของ dedication. License ของโค้ด upstream คือ Apache 2.0. เก็บไฟล์ต้นฉบับ byte-exact 1,520,294 bytes. SHA-256 ของไฟล์ `12bf4d04e8d59a8b235eb9e7ac59b18e5f4d56320f25e75e9c9f8f565543b481`. SHA-256 ของเอกสาร license `077daa12c58881b15a5656d8484a19a82909ec7ff223cdd3eb01b0c68103c906`. สองครั้งแรกของการตรวจอัตโนมัติใช้ substring ที่ชนชื่อไฟล์และตรวจชื่อย่อ CC0 ในตำแหน่งที่ใช้ชื่อเต็ม จึงหยุดก่อนเขียนไฟล์. รอบติดตั้งตรวจชื่อไฟล์เป็นคอลัมน์ตรงตัวและพบชื่อ license เต็มใต้ heading ที่ถูกต้อง. [Source](https://raw.githubusercontent.com/PyThaiNLP/pythainlp/0172179933e854d47be62068131fc612ca4501ec/pythainlp/corpus/words_th.txt) · [Corpus license](https://raw.githubusercontent.com/PyThaiNLP/pythainlp/0172179933e854d47be62068131fc612ca4501ec/pythainlp/corpus/corpus_license.md) · [CC0 deed](https://creativecommons.org/publicdomain/zero/1.0/) · [Manifest](../experiments/thai_pilot/third_party/manifest.json)

| Raw records | Blank | Rejected | NFC duplicates | Accepted | Overlap R12 / R13 | External-only relative to R13 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 62,109 | 0 | 1,143 | 1 | 60,965 | 167 / 170 | 60,795 |

`python3 -B -m experiments.thai_pilot.vocabulary_import` Exit 0 ตรวจ UTF-8 แบบ strict, ขนาดและ SHA-256 แล้ว NFC-normalize และตัด ASCII spaces ที่หัวท้าย. ดัชนีรับรูปไทยต่อเนื่องชนิด Unicode letter/mark ที่มี letter อย่างน้อยหนึ่งตัว. แถวที่มีช่องว่างภายใน ตัวเลขหรือ script อื่นจึงยังอยู่ในต้นฉบับแต่ไม่เข้าดัชนี. กลุ่มนี้มีข้อมูลที่อาจใช้ได้ในอนาคต. ตัดรูปซ้ำและเรียง Unicode แบบ deterministic. Digest ของรูป NFC เรียงแล้วคั่นด้วย LF `a4a4aebfdd07eac35988d7c9d479e0970c0f98eb1c244168707b12dec9ec87a3`. คำสั่งใช้ไฟล์ local ที่ตรง manifest และไม่ติดตั้ง PyThaiNLP.

## Index, segmentation และ spelling

- แยก JSONL โครงการที่เป็น authoritative ของ sense และ valency ออกจากไฟล์รูปคำภายนอก. Snapshot ของโครงการยังใช้ trie และ inverted indexes. คลังภายนอกใช้ immutable tuple เรียงแล้วกับ binary search และลดช่วง prefix ทีละ cluster จาก RAW/NFC view. สอง snapshot ใช้ซ้ำผ่าน cache และ lock. Generated index อยู่ใน RAM และสร้างซ้ำจาก source.
- ชั้นตรวจสอบแสดงช่วงคำที่แข่งขันกัน เช่น «โรง», «โรงพยาบาล», «พยาบาล» ผ่านพิกัดและ provenance. ช่วงเดียวกับ project sense ใช้หลักฐานโครงการ. ช่วงย่อยอาจเป็นผลชนกันทางรูปคำ รวมถึงช่วงข้ามขอบจริง จึงต้องอ่านเป็น candidate segmentation. ชั้นนี้ไม่ให้ POS หรือ sense แก่รายการ L1. ข้อความที่ semantic parser เข้าใจแล้วใช้การตัดสินเดิม.
- Spelling ใน grammar ยังใช้ R9/R10 รวม provenance ตามชนิด edit และขอบคำ. ชั้น L1 เพิ่มคำใกล้เคียงเฉพาะ standalone ที่ยัง unresolved ทั้งช่วงและไม่มี exact รูปเต็ม. ตรวจ insert/delete/substitute/transposition หนึ่งอักขระ หรือลบหนึ่ง orthographic cluster ด้วย binary membership probes. มีพิกัด edit จาก `TextView.span` และแยก raw mapping เป็น EXACT, COVERING หรือ UNAVAILABLE. «จักรยานต์» พบ `DELETE_CLUSTER` สำหรับ «ต์» [7,9). ไม่มีการประมาณกับคำทั้งคลัง และ hint ไม่เป็น spelling repair ที่ grammar อนุมัติ.
- งบ 4,096 steps สำหรับ diagnostic lookup และ one-edit enumeration. หยุดแล้วทิ้งรายการชั้นนี้ทั้งหมดเมื่อทำไม่ครบ โดยแสดง `vocabulary_limited`. Semantic path exhaustion ยังคง ABSTAIN. การคุ้มครองชื่ออาศัย opaque spans เดิมและตรวจคำนำ self-identification เพิ่มใน diagnostics. ตัวเลข รหัสและชื่อที่อยู่ใน spans เหล่านี้ไม่ถูกนำไปใช้เสนอคำ.
- ระดับความรู้เป็นหลักฐานคนละชนิด. L0 ไม่มีหลักฐาน, L1 มีรูป, L2 มี lexical classification, L3 มี sense ที่ grounded และ L4 คือการประกอบที่แสดงผลในข้อความที่ระบุ. คลังโครงการมี 196 bindings / 186 รูป / 185 senses, แยกเป็น 8 lexical-only senses และ 177 grounded senses. รวมทั้งสองคลัง 60,981 รูปไม่ซ้ำกัน. ตัวอย่าง L4 ในข้อทดสอบยืนยัน EAT/ขนมปัง, DRINK/น้ำชา และ MOVE/DESTINATION/สวนสาธารณะ. ผล L4 จึงรายงานเป็นกรณีใช้จริงเท่านั้น.

## Research และทางเลือกสำหรับ enrichment

PyThaiNLP NewMM ใช้ขอบ Thai Character Cluster ควบกับโครงสร้างทางเลือกและจำกัดขนาดกราฟ. R13 ใช้แนวคิดข้อจำกัดขอบและงบค้นหา แต่ใช้ตัวแบ่ง cluster ของโครงการซึ่งมี coverage ต่างจาก NewMM. งาน lexical-semantic segmentation ภาษาไทยอธิบายเหตุผลที่ต้องพิจารณาหลักฐานเหนือระดับรูปคำ. PyBot revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ใช้ word index จำกัดพื้นที่ค้นหาและใช้นโยบาย typo เฉพาะรูปที่ระบบยังไม่อ่าน โดยอาศัย family ที่ไม่กำกวมและ guard ของ entry. ข้อสังเกตนี้อิงการอ่าน source ภาษาอังกฤษแบบ static โดยไม่ execute หรือคัดลอก. [NewMM](https://pythainlp.org/docs/2.3/_modules/pythainlp/tokenize/newmm.html) · [Thai lexical-semantic segmentation](https://aclanthology.org/2005.mtsummit-posters.2/) · [PyBot lookup](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py)

| Proposed resource | สิทธิ์ที่ตรวจและแนวใช้ |
| --- | --- |
| `syllables_th.txt` | CC0-1.0 ที่ pinned revision. เสนอใช้เป็นสัญญาณขอบพยางค์หลังทดสอบต่อคำประสม |
| `etcc.txt` | CC0-1.0. มี enhanced cluster patterns เหมาะกับการตรวจขอบร่วมกับตัวแบ่ง cluster เดิม |
| `negations_th.txt` | CC0-1.0. ใช้ตั้งโจทย์ polarity และ scope ซึ่งต้องตรวจ grammar แยก |
| `tnc_freq.txt` | CC0-1.0. ใช้จัดตัวอย่างตามความถี่และตรวจ genre bias |
| `ttc_freq.txt` | CC0-1.0. ความถี่จากหนังสือเรียนมี domain ต่างจากบทสนทนา |
| LEXiTRON 2.0 | POS/definitions/examples ใช้เสนอ sense สำหรับ review. เงื่อนไขจาก license bundle รวม notices และ acknowledgement |
| NICT Thai WordNet | OMW v1 เชื่อม lemma กับ synset และเก็บ POS ตาม synset offset. License NICT 2011 มีเงื่อนไข notices และ disclaimer. ต้องทบทวน mapping กับ usage ภาษาไทย |

การอนุมัติ R13 ครอบคลุมเพียง word list เดียว. ทางเลือกสำหรับคลัง semantic คือเก็บ source/revision/record ID, POS, sense identity, relations, register และ provenance จากแหล่งที่ได้รับอนุมัติ จากนั้นตรวจ argument/grammar compatibility และอนุมัติ sense ทีละกลุ่มก่อนเผยแพร่ JSONL. สถิติและเงื่อนไขรายชุดของ LEXiTRON และ Thai WordNet อยู่ในผล R12. [Pinned corpus licenses](https://raw.githubusercontent.com/PyThaiNLP/pythainlp/0172179933e854d47be62068131fc612ca4501ec/pythainlp/corpus/corpus_license.md) · [LEXiTRON](https://opend-portal.nectec.or.th/en/prepare/lexitron-2-0) · [OMW v1](https://omwn.org/omw1.html) · [R12 direct artifact review](thai-pilot-r12.md#external-resources-และ-license-evidence)

## A/B และ Fresh results

A/B 12 ข้อใช้ R12 semantic snapshot เดียวกัน. เปิดเฉพาะ external diagnostics ใน B. ผล core ทั้ง object ตรง A/B **12/12** หลังตัด fields ของ L1 ออก. Reference spans «ล้าง», «จาน», «จักรยาน» (รูปเต็ม), «โทรศัพท์» และ «นาฬิกา» ปรากฏ **2/5 → 5/5** ในผล lexical. Exact span availability ใช้เป็นตัวชี้วัด segmentation candidates. Selected semantic paths คงเดิมทั้ง 12 ข้อ.

| Development metric | A | B |
| --- | ---: | ---: |
| Fully supported with correct intended meaning | 5/12 | 5/12 |
| Correct partial | 1/12 | 1/12 |
| Appropriate abstention via ambiguity | 1/12 | 1/12 |
| Unsupported | 5/12 | 5/12 |
| Accepted spelling recall on R9/R10 controls | 3/3 | 3/3 |
| Recognition-only spelling hint recall | 0/1 | 1/1 |
| Semantic overcorrection on no-edit controls | 0/9 | 0/9 |
| False semantic interpretation | 0/12 | 0/12 |
| Response appropriate on supported, partial or ambiguous cases | 7/7 | 7/7 |

ทุกข้อ paired ให้แผนตอบเดิม. คลังโครงการ R13 ที่เพิ่มต่างหากยืนยัน 3/3 กรอบ EAT, DRINK และ DESTINATION โดย matcher เดิม. Replay R6–R12 เฉพาะแถวข้อความที่อ่านได้จากตารางรายงาน ทำแยกเป็น R6 30/30 และ R7–R12 105/105 รูปไม่ซ้ำภายในกลุ่ม. R13 project supplement ให้ core เหมือน R12 บนข้อความเหล่านั้นเมื่อปิด L1 ทั้งสองด้าน. การตรวจนี้ครอบคลุมข้อความที่สกัดได้. Frozen tests และรายงานเดิมตรวจแยกด้วย suite และ SHA-256.

**Fresh รอบแรก F01–F12** พบ lexical targets แบบ exact 8/9. «กระติกน้ำ» ได้เพียงส่วน «กระติก» จากรายการภายนอก. F10 แสดง «มะม่วง» ในสิ่งที่ผู้ใช้ระบุเป็นชื่อ. เก็บผลเดิมไว้และตรึง negative tests สำหรับคำนำ self-identification เพิ่ม ได้ 2 failures ก่อนแก้. หลังแก้ replay F10 คง UNSUPPORTED โดยไม่มี L1 หรือ hint ใน payload. G01–G04 เป็นข้อความใหม่หลังตรึง runtime รอบสุดท้าย.

**Final replay F01–F12 + fresh G01–G04** Exact lexical targets **10/11**, เต็มทางความหมาย **5/16**, partial ถูกต้อง **1/16**, งดสรุปเหมาะสม **9/16**, unsupported เพราะ spelling ใน F12 ยังแก้ไม่สำเร็จ **1/16**, false semantic interpretation **0/16** และ accepted semantic overcorrection **0/14** (ไม่นับ F09/F12 ที่ตั้งให้มีคำผิด). ถามยืนยันหรือรับสารเหมาะสม **5/5** ในข้อที่ได้ความหมายเต็ม. F06 ระบุ WASH โดยไม่เดากรรม แต่ตอบถามว่าคำ «นาฬิกา» หมายถึงอะไร คำถามยังไม่เฉพาะเจาะจงแม้รู้รูปแล้ว. F12 เห็น edit สำหรับ «น้ำ» ที่ grammar ปฏิเสธ และยังหา grounded «น้ำชา» ใน span นี้ไม่สำเร็จ. ชุด Fresh เป็นหลักฐานสำรวจของ Agent. การประเมิน sealed และ Human Evaluation เป็นขั้นของ Owner.

## Performance และ memory

CPython 3.14.8 / macOS arm64. คำสั่ง `python3 -B -m scripts.experiments.pilot_vocabulary_benchmark` Exit 0. ใช้ 12 ข้อต่อ workload, warmup หนึ่งรอบ + 50 sweeps ต่อ configuration, empirical nearest-rank p95 และ `tracemalloc` ใน sweep แยก.

| Paired workload | p50 ms A → B | p95 ms A → B | Analysis allocation peak bytes A → B | Max semantic paths / spelling proposals A และ B | Max L1 spans / hints B |
| --- | ---: | ---: | ---: | ---: | ---: |
| R12 fixed workload | 0.084 → 0.107 | 1.092 → 1.082 | 23,940 → 24,512 | 2 / 1 | 5 / 0 |
| R13 paired workload | 0.105 → 0.122 | 0.176 → 0.672 | 15,106 → 15,486 | 2 / 3 | 6 / 1 |

Standalone typo enumeration เพิ่มต้นทุนช่วงท้ายของ R13 workload. First exact lookup 4.834 µs, warm exact 0.178 µs, warm prefix (สูงสุด 4) 0.376 µs. Load allocation peak 8,153,564 bytes ไม่รวม source bytes ที่อ่านก่อนเริ่ม trace. การวัด process แยกครั้งหนึ่งด้วย `ps` และ `getrusage` ได้ resident/high-water **31.06/31.06 MB** หลังโหลด project snapshot และ **42.17/42.17 MB** หลังโหลดและคืน source bytes ให้ allocator. อ่านไฟล์ 3.8 ms, validation รวม NFC/sort/digest 46.5 ms, wrapper index 4.7 ms และ project snapshot 11.2 ms. ตัวเลขช่วง process measurements มี overhead จาก `ps` และ file cache อาจอุ่นอยู่.

R12 historical 50,225 bindings ใช้ JSONL สังเคราะห์และ rich indexes ได้ p95 1.063 ms, peak RSS 245.45 MB. แยกวัดการจัดสรรด้วย reproduction 50,000 synthetic forms เพิ่มเหนือ R12 base (ไม่มี 32 collision bindings) ได้ RSS **30.65 → 57.43 → 144.33 → 203.59 → 223.33 MB** ตามลำดับ project base, materialized JSONL, StringIO + parsed records, rich trie/inverted indexes และ spelling index. หลังคืน StringIO/JSONL ยังวัดได้ 223.33 MB ใน process เดิม. ตัวเลขรวม allocator retention และ snapshot ที่ยัง live. การเก็บคำ L1 เป็น sorted tuple ใช้หน่วยเก็บรูปเดียวต่อคำโดยไม่มี typed objects หรือ rich indexes ประจำ sense. คลังจริงต่างขนาดและชนิดจาก synthetic benchmark จึงไม่ใช่การเปรียบเทียบแบบ matched data. ยังไม่ต้อง precompile หรือเพิ่ม dependency.

Stress 440 code points «ศึกษาธิการ» ซ้ำให้ 160 L1 spans และ 0 semantic candidates. «กางเกงง» ให้ 1 hint. «ไปสอปมาแร้ว» แบบติดกันให้ 2 core proposals แต่ยังไม่รองรับ. งบ diagnostic 1 step ยกเลิก L1 ทั้ง pass ของ «จักรยานต์». งบ semantic 2 paths บน «ไรฝุ่น» ซ้ำให้ ABSTAIN และไม่มี winning candidate. ค่าเริ่มต้นแสดงเพียงคำตอบ ส่วนข้อมูลตรวจสอบเปิดได้แยกใน Pilot.

## Interactive Pilot ที่ตรวจจริง

`python3 -B -m experiments.thai_pilot` ยังเป็น Experimental / Standalone. PTY ของ venv ตรวจ prompt, debug, exact L1, `DELETE_CLUSTER`, grounded source, trace, JSON และ exit status 0. ตัวอย่างจาก Planner และ Debug มีดังนี้

```text
คุณ: /debug
[DEBUG: ON]
คุณ: จักรยาน
thai-anti-scam-ai: ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?
[DEBUG] UNSUPPORTED · acts — · frames —
...
  รู้จักรูปคำ (ไฟล์ไม่มีข้อมูลความหมาย) ... 'จักรยาน' [0,7) L1 @ PYTHAINLP_WORDS_TH ...
คุณ: เขากินขนมปัง
thai-anti-scam-ai: เข้าใจครับ เรื่องกินขนมปังที่เล่า
[DEBUG] SUPPORTED · acts SHARE · frames EAT/EAT/ASSERTED
```

## Verification และไฟล์สะสม

- Test-first RED R13 เริ่มด้วย missing vocabulary module 1 error. รอบต่อมาพบ test assert ว่าไม่มี spelling proposals ทั้งที่ contract ห้ามเฉพาะ accepted edit และต้องรักษา rejected proposals R12. ปรับ assertion ให้ตรงสัญญาที่ตรึง พร้อมเก็บ RED สำหรับ self-name diagnostic. GREEN Pilot R7–R13 **63/63**. Filtered `unittest` แบบ audit guard Exit 0 **379/379** (1.619 s), failures/errors/skips 0/0/0. การรัน guard ครั้งแรกปิด subprocess ทุกตัวจึงทำให้ 9 subprocess assertions ใช้งานไม่ได้ รอบสุดท้ายอนุญาตเฉพาะ Python modules ของชุดทดสอบที่อ่านโค้ดแล้ว.
- Full Suite inventory **391 methods** (385 เดิม + 6). Development Runner 12 methods มี Git และรอ Owner ตาม Source Integrity. Mandatory Contextual Conversations 50 conversations / 108 Turns, Publication Lifecycle และ Name Memory ผ่าน. Production import guard + terminal/name/publication subset **29/29**. `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` Exit 0 **4/4** (0.780 s), `pip check` Exit 0.
- Protected Datasets **6/6**, frozen reports/oracles และ Production ตรง opening SHA-256 manifest. ตรง 144 จาก 152 ไฟล์ที่ตรวจตอนเริ่มงาน. ต่างเฉพาะ 8 ไฟล์ที่แก้ในขอบเขต. Ajv 8.20.0 Draft 2020-12 Exit 0 **3/3 schemas**, 4/4 valid fixture reports และ 9/9 rejected v3. ครั้งแรกต้องลงทะเบียนชื่อ schema ทั้งสามเพื่อให้ v3 resolve v2 ผ่าน. Aggregate-only CLI protocol 2/3 ใช้ schema เดิม, Exit 0 สำหรับ synthetic fixture พร้อม fingerprint ของ assets ใหม่ และ Exit 2 สำหรับข้อมูลผิด schema.
- เพิ่ม 8 ไฟล์ ได้แก่ `vocabulary.py`, `vocabulary_import.py`, `semantic_r13.jsonl`, `third_party/{manifest.json,words_th.txt}`, R13 contract, test และ benchmark. รายงานฉบับนี้เป็นไฟล์ใหม่ที่ 9. แก้ 6 Pilot modules และ README/DESIGN. Pilot สะสม **15 Python modules และ 4 resource files**. [ไฟล์สะสมถึง R12](thai-pilot-r12.md#verification-และไฟล์สะสม)
- Documentation Consistency ตรวจ 4 Markdown files, 295 local links/anchors, 4 Python examples, 7 Bash snippets และ 17 Python files ผ่าน Exit 0 รวม whitespace ของเอกสารที่แก้. Architecture Diagram Review เทียบ Production path, R12 grammar/inference, diagnostic dependencies และ CLI display กับซอร์ส. Mermaid 10.9.3 grammar **7/7**, Node DOM adapter สำหรับ parse เท่านั้น. GitHub rendering, Clean Clone, Linux, Windows และ Embedded เป็น `NOT_TESTED`. Full Suite, remote CI และ merge รอหลักฐานจาก Owner.
