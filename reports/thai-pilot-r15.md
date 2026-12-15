# TASK-022-R15 · Semantic Knowledge Graph

## Fresh exploratory oracle

ตรึง Runtime และ resources fingerprint `d9bd8d32c3474fab42ee6d0003e608db7fd20c434198ec4d1224a9d94fcd1b2f` ก่อนเขียนและรันชุดนี้. ตัวอย่างสมมติสำหรับ Agent Exploratory.

| ID | ข้อความ | ความหมายหรือการงดสรุปที่คาด |
| --- | --- | --- |
| F01 | เมื่อวานแม่ดื่มน้ำขิง | DRINK/น้ำขิง/PAST และตอบรับเหตุการณ์ |
| F02 | เขาชอบกินโยเกิร์ตไหม | PREFER/EAT/โยเกิร์ต/CONFIRM และไม่ยืนยันรสนิยมของผู้อื่น |
| F03 | พี่ไม่ใช้โทรศัพท์ | USE/โทรศัพท์/NEGATIVE และตอบคงคำปฏิเสธ |
| F04 | คุณขึ้นรถรางได้ไหม | SKILL/BOARD/รถราง/CONFIRM และตอบตามขีดความสามารถโปรแกรม |
| F05 | เขาอยากไม่ไปสนามบิน | MOVE/สนามบิน/DESIRED โดยปฏิเสธการไป |
| F06 | พ่อดื่มชาเย็็นไหม | DRINK/ชาเย็น/CONFIRM เมื่อ grammar ยืนยันการลบ ็ เกิน โดยคง RAW |
| F07 | วันนี้ฉันดื่มโยเกิร์ต | งดอนุญาต DRINK เพียงเพราะเป็นอาหาร; ไม่ตัดสินว่าดื่มไม่ได้จริง |
| F08 | เขาพบตาที่ตลาด | คงความกำกวมของ «ตา» หาก construction พบ + ผู้เข้าร่วม + สถานที่ยังไม่รองรับ |
| F09 | เขาใช้ขา | รูปคำขาหลายความหมาย; งดเดาความเข้ากันได้เมื่อไม่มี grounded slot |
| F10 | ฉันไม่อยากได้จักรยาน | DESIRE/จักรยาน/NEGATIVE และตอบไม่อยากได้ |
| F11 | โทรศัพท์ ๒ เครื่อง | เก็บเลขและความกำกวม; งดตีความการครอบครองหรือข้อเท็จจริงจำนวน |
| F12 | คุณเป็นครูหรือเปล่า | ATTRIBUTE/ROLE/ครู/ADDRESSEE/CONFIRM และตอบบทบาทของระบบ |
| F13 | พรุ่งนี้เขาอยากไปพิพิธภัณฑ์หรือสนามบิน | คำถามหรือการเล่าที่มีตัวเลือก; งดเลือกปลายทางหากอ่านทางเลือกไม่ครบ |
| F14 | เขาอยากดื่มน้ำอัดลม | งดให้กรรมที่ grounded จาก external association เพียงอย่างเดียว |

## Post-refinement fresh oracle

ตรึง fingerprint `d4cd351d8824f6119b9336ba1a63842900821f03050da258fcc537c5ff3b56dc` หลังจำกัด role BOARD และแก้คำตอบสำหรับคำถามถึงระบบและบุคคลที่สาม. ใช้ F01–F14 เป็น replay และตรึง G ก่อนรัน.

| ID | ข้อความ | ความหมายหรือการงดสรุปที่คาด |
| --- | --- | --- |
| G01 | พรุ่งนี้คุณขึ้นรถรางได้ไหม | SKILL/BOARD/รถราง/FUTURE และตอบว่าระบบขึ้นจริงไม่ได้ |
| G02 | แม่ชอบใช้อุปกรณ์ไหม | PREFER/USE/อุปกรณ์/CONFIRM และงดเดาความชอบของแม่ |
| G03 | ผมไม่อยากไปสวนสาธารณะ | MOVE/สวนสาธารณะ/DESIRED/NEGATIVE โดยปฏิเสธความต้องการ |
| G04 | เขาขึ้นยานพาหนะไหม | งดอ่าน sense BOARD หากมีเพียงแนวคิดพาหนะทั่วไป |
| G05 | เขาล้างขันหรือถ้วย | คงทางเลือกและงดเลือกกรรมเมื่อ grammar ยังอ่านโครงสร้างไม่ครบ |
| G06 | เขายังใช้โทรศัพท์อยู่ | USE/โทรศัพท์/ONGOING |

## Post-inspection fresh oracle

หลังปรับการเรียง Debug ให้แสดง selected และ competing associations ในช่วงเดียวกันก่อนรายการจากคำอื่น ตรึง fingerprint `884df1eb95227a830771fb77d3ce86661338d4f09ec63d29e4e31f65c6cb8166`.

| ID | ข้อความ | ความหมายและหลักฐานที่คาด |
| --- | --- | --- |
| H01 | พรุ่งนี้แม่อยากใช้โทรศัพท์ | USE/โทรศัพท์/FUTURE/DESIRED และ Debug แสดงนามที่เลือกคู่กับกริยาที่ยังเป็น association |
| H02 | ผมไม่อยากได้โทรศัพท์ | DESIRE/โทรศัพท์/NEGATIVE และ Debug เก็บทางเลือกกริยาพร้อมคำตอบที่สะท้อนการไม่อยากได้ |

## Research และขอบเขต graph

ตรวจ Princeton WordNet 3.0 ที่ archive ทางการด้วย HTTPS ใน RAM. ตรวจ offsets และ POS ของ Thai WordNet ตรง **73,350/73,350 raw IDs**. ความตรงของตัวชี้ยังต้องผ่าน sense, register และ usage review ก่อนใช้กับ argument structure ภาษาไทย. ข้อเสนอให้ Owner อนุมัติเฉพาะ `dict/data.noun` กับ `LICENSE` สำหรับ noun taxonomy และคง notices/disclaimer ตามสิทธิ์. ชุดงานนี้ใช้ project graph และ synthetic fixtures. [ข้อเสนอและ hashes](../docs/thai-pilot-r15-princeton-review.md)

อ่าน static source PyBot revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ที่ knowledge lookup และทางเลือกจากบริบท. โค้ดจำกัดกรณีที่ยอมให้ความรู้หรือบริบทเปลี่ยน reading ที่พบจากข้อความตรง. R15 ใช้หลักให้ grounded grammar และ argument evidence ตัดสินก่อนนำ association มาอธิบาย. ไม่มีการ execute หรือคัดลอก source reference. [PyBot lookup](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L4692) · [Thai WordNet Construction](https://aclanthology.org/W09-3420/)

- PyThaiNLP มี **60,965 forms**. Thai WordNet มี **82,499 forms / 95,512 pairs / 73,346 synsets**. Project snapshot มี **226 bindings / 211 forms / 215 senses**, เป็น grounded **202** และ lexical-only **13**. Concept graph มี **166 nodes / 21 typed edges**, รวม 9 edges ใหม่จาก R15.
- แนวคิดที่มีหลักฐานโครงการใช้ stable sense และ lexical IDs จาก JSONL. Typed graph version `r15.1` กำหนดทิศ, provenance และ role policies. Query บน incoming edge คงทิศของ record เดิม. `IS_A` เดินซ้ำได้ และ `INSTANCE_OF` ใช้เป็นขอบแรกเมื่อ caller เลือก. SYNONYM, ANTONYM, MERONYM, ENTAILS, RELATED, BROADER และ CONTRAST ให้ direct lookup. รอบนี้ edge ประเภท instance, antonym, meronym และ entailment ทดสอบด้วย synthetic data เท่านั้น. ตรวจ dangling endpoints, duplicates และ hierarchy cycles ก่อน publish.
- Compiler ใช้ grounded noun sense, predicate, POS และ slot ที่ระบุ. `น้ำขิง → น้ำสมุนไพร → เครื่องดื่ม` ให้ DRINK, `โยเกิร์ต → อาหาร` ให้ EAT, และ `โทรศัพท์ → อุปกรณ์` ให้ USE. BOARD จำกัดที่พาหนะโดยสาร. `จักรยาน` จึงเป็นกรรมของ POSSESS ได้จาก grammar และต้องมีอีก construction หากจะอ่าน «ขึ้นจักรยาน» ในความหมายขึ้นขี่. USE/BOARD ต้องมีกรรมหรือช่องถามกรรม. คู่ R14 ที่ระบุไว้ตรงตัวมีสิทธิ์ก่อน. คู่ที่ต้องใช้การเปรียบเปรยหรือหลายกริยายังอาจต้องงดสรุป.
- R15 เพิ่ม reviewed EXACT association สำหรับ sense นามของ «โทรศัพท์». ใน «ฉันใช้โทรศัพท์» role ของ USE เลือกนาม และ association กริยายังคงแข่งขันใน Debug. «ตา» และ «ขา» เก็บ grounded senses ที่ต่างกัน; «ขัน» เก็บนามภาชนะและ lexical readings ของกริยา. «เขามีตาไหม» คืน AMBIGUOUS และถามว่าหมายถึงอวัยวะหรือญาติ. «กิน», «ได้», «เป็น» ยังใช้ grammatical and scope evidence เดิม.
- Spelling เพิ่มการคง prefix NOUN ที่สะกดได้อยู่แล้ว แล้วลบ Thai combining mark ซ้ำเฉพาะใน unknown suffix ของ grounded compound. «ชาเย็็น» จึงซ่อมเป็น «ชาเย็น» เมื่อ DRINK ผ่าน grammar. คำผิด «น้้ำชา» และ edit คร่อมขอบ R9–R14 ใช้กลไกเดิม. Diagnostic layer ยังคงแสดง PyThaiNLP evidence และ hint เดิมของ «จักรยาน»/«จักรยานต์» แม้ «จักรยาน» ได้ project sense ใน R15.
- Planner แยกคำถามถึงความสามารถของโปรแกรมออกจากการยืนยันเรื่องของผู้อื่น. คำปฏิเสธความต้องการยังระบุสิ่งที่ไม่อยากได้. Modal MOVE เก็บ scope เช่น «ไม่อยากไป» และ «อยากไม่ไป»; เมื่อเป็นคำถามเก็บ embedded modality แยก. ไม่มี routine ที่ใช้ lexical relation เพื่อยืนยันข้อเท็จจริงของคนที่ผู้ใช้พูดถึง.

## Ablation และ Fresh

Profile A ใช้ R14, B เพิ่ม project lexical data, C เพิ่ม graph บน B, D เพิ่ม grammar/spelling บน B, E รวม C+D กับ Planner ใหม่. Vocabulary, Thai WordNet, budgets และข้อความคงเดียวกัน. C เทียบ B จึงวัดผล graph หลังมี grounded senses และ D เทียบ B วัด grammar/spelling ร่วมกัน. องค์ประกอบสองชนิดใน D ใช้ผลรายกรณีเพื่อแยกสอง modal MOVE กับหนึ่ง spelling repair. ใช้ E พร้อม `response_refinements=False` เพื่อเปรียบเทียบ Planner บน frame เดียวกัน. [Ablation oracle](../docs/thai-pilot-r15-contract.md#ablation-oracle)

| Development endpoint | A | B | C | D | E |
| --- | ---: | ---: | ---: | ---: | ---: |
| รู้รูปคำเป้าหมายใน 6 กรณีแรก (project หรือ L1) | 5/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| มี project lexical classification ของรูปเป้าหมายเดียวกัน | 0/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| ความหมายเต็มตรง oracle | 3/16 | 4/16 | 9/16 | 7/16 | 12/16 |
| Correct partial | 2/16 | 0/16 | 0/16 | 0/16 | 0/16 |
| Ambiguous | 0/16 | 1/16 | 1/16 | 1/16 | 1/16 |
| Unsupported status | 11/16 | 11/16 | 6/16 | 8/16 | 3/16 |
| Accepted spelling recall (เก่า 1, ใหม่ 1) | 1/2 | 1/2 | 1/2 | 2/2 | 2/2 |
| False interpretation / overcorrection | 0/16 · 0/14 | 0/16 · 0/14 | 0/16 · 0/14 | 0/16 · 0/14 | 0/16 · 0/14 |

E เลือก noun sense ที่ตรวจแล้วได้ **1/1** กรณีที่มี explicit synset mapping target ใน paired oracle. อ่านทางเลือกของ «ตา» โดยถามชี้แจง **1/1**. C/E ให้ relation proof ถูกใน **5/5** กรณี graph-dependent. E งดสรุปหรือถามชี้แจงตามเกณฑ์ **4/4** negative controls. คำตอบใน E parse เดียวกันที่ผ่าน rubric ตรงเป้าเพิ่มจาก **8/12 → 12/12** เมื่อเปิด Planner ใหม่. ข้อปรับปรุงมาจากสองคำถาม/ข้อความเดิม และสอง modal MOVE ที่เดิมตอบเพียงเรื่องสถานที่. การเปลี่ยนผิวคำตอบบางรายการคง strategy เดิม.

Test-first RED เริ่ม missing graph module. ถัดมาพบ R13 frozen test ต้องเห็น L1 กับ hint ของ «จักรยาน» แม้ resource ใหม่ให้ project sense จึงคง independent observations และรันเทสต์เดิมโดยไม่แก้ oracle. Depth guard มี RED ก่อนเพิ่ม `max_depth`. Fresh รอบแรก F02/F04 ได้ frame ตรงแต่คำตอบยังอ้อม. เพิ่ม regression controls แล้วใช้ role และแหล่งความรู้ของโปรแกรมตอบตรงขึ้น. Negative control «เขาขึ้นจักรยาน» พบ class licensing กว้างเกิน reading โดยสาร จึงจำกัด BOARD ไปยังคลาสย่อยพาหนะโดยสาร. PTY รอบแรกพบ competing verb ของ «โทรศัพท์» หลุดจาก Debug preview แม้ JSON มีครบ. ตรึง test และจัดลำดับทางเลือกใน span เดียวกับ sense ที่เลือกก่อนคำอื่น.

Final F+G+H วัด **14/22 full**, **5/22 appropriate abstention**, **3/22 unsupported constructions**, false frame **0/22**. คำตอบผ่านเกณฑ์ที่ตั้งไว้ **14/14** ในข้อที่ตีความครบ. กลุ่ม unsupported construction คือ F08/F13/G05 ที่มีกรรมและสถานที่หรือทางเลือกซึ่ง grammar ยังประกอบไม่ครบ. กลุ่มงดสรุปมีกรณีคำหลายความหมาย จำนวนนับ และ selectional evidence ไม่พอ. Replay ข้อความที่สกัดจากรายงาน R6–R14 **170** รูปไม่ซ้ำ. Core ตรง **169/170** โดย «คุณอยากไปสนามบินไหม» เพิ่ม modal MOVE ตาม oracle. คำตอบเปลี่ยนเพิ่ม 4 ข้อที่ core ตรง ทั้งหมดเป็นกรณีคำถามเรื่องความชอบ/ความสามารถหรือปฏิเสธความต้องการ. ผลชุดนี้มาจาก Agent. Owner-held and Human Evaluation รอ Owner.

## Performance

`python3 -B -m scripts.experiments.pilot_graph_benchmark A` และ `E` Exit 0. วัด CPython 3.14.8 / macOS arm64 ใน process แยก ใช้ 50 sweeps ต่อ workload หลัง warmup. ชุด R14 ใช้ 16 ข้อเดิมและชุด R15 ใช้ paired 16 ข้อ.

| Workload | p50 ms A → E | p95 ms A → E | Python analysis peak A → E | Max candidates / spelling / associations A → E |
| --- | ---: | ---: | ---: | --- |
| R14 | 0.135 → 0.142 | 0.205 → 0.216 | 15,773 → 15,820 B | 1/2/21 → 1/2/21 |
| R15 | 0.164 → 0.137 | 0.218 → 0.217 | 17,044 → 17,099 B | 1/3/20 → 2/2/19 |

B lexical build ใน process E **3.48 ms**, R15 graph/slot compilation **0.20 ms**, graph asset **1,975 bytes**, warm lookup สาย `น้ำขิง` ลึกสองขอบ **0.63 µs**. External loading **237.54 → 244.09 ms** รวมทั้งสองคลังและ mapping. Steady RSS **77.04 → 77.09 MB**, max RSS **77.37 → 77.41 MB** ในการวัดคู่เดียวกัน. R14 packed indexes ยังคงใช้รูปแบบเดิม. Graph ขนาดนี้ไม่บ่งชี้ต้นทุนของการ import Princeton WordNet เต็ม.

Synthetic graph แยก 97 nodes / 96 edges ใช้ depth 96 เมื่ออนุญาตงบ 128. ค่าเริ่มต้น 64 depths และ 4,096 probes คืน `GraphLimit` ทั้งคำขอเมื่อเกินงบ. ขอบ 64 จำกัดขนาด proofs ที่ materialize ภายใต้งบ probe โดยยังปรับได้ผ่าน API. Compiler ใช้ path ที่ตรวจครบก่อน publish และ turn ที่ `max_spelling_steps=1` คืน ABSTAIN. Harness เก่าของ R13/R14 ระบุ profile เดิมชัดเจนเพื่อ replay ได้บน Runtime ปัจจุบัน.

## Owner evaluation และ Interactive Pilot

```bash
python3 -B -m experiments.thai_pilot
python3 -B -m experiments.thai_pilot.evaluate /path/to/owner.jsonl --protocol 3
```

Owner รันคำสั่งที่สองในพื้นที่ของตนและเก็บ JSON aggregate. Runtime/resources fingerprint `884df1eb95227a830771fb77d3ce86661338d4f09ec63d29e4e31f65c6cb8166` รวม source, assets และ graph/mapping policies. Indices สร้างจาก resources แบบ deterministic. Protocol 3 ตรวจ semantic fields, critical drift, accepted spelling และ overcorrection ตาม schema เดิม. `strategy` วัดได้เมื่อมี expected value. Coverage ของ lexical spans, exact association, used graph edges, embedded modality และคุณภาพถ้อยคำยังต้องใช้ rubric แยกหรือ protocol รุ่นใหม่ที่ Owner อนุมัติ. [Evaluator protocol](../docs/thai-pilot-r9-contract.md#inspection-และ-owner-evaluation)

PTY Exit 0 ตรวจ `/help`, `/debug`, `/trace`, `/json`, และ `/exit`. «ฉันใช้โทรศัพท์» แสดง `04401088-n` ที่เลือก, `00789448-v` ที่ยังแข่งขัน และ `โทรศัพท์ IS_A อุปกรณ์ @ R15_PROJECT_GRAPH`. «เขามีตาไหม» ตอบชี้แจงความหมายอวัยวะหรือญาติ และ «พี่ดื่มชาเย็็นแล้ว» คง RAW พร้อม accepted edit. Pilot เริ่มทุกบรรทัดด้วยบริบทว่าง.

## Verification และไฟล์สะสม

- Pilot R7–R15 **77/77** รวม R15 **5 methods**. Filtered unittest พร้อม guard Exit 0 **393/393** ใน 2.420 s, failures/errors/skips 0/0/0. Mandatory 50 conversations / 108 turns, Publication Lifecycle และ Name Memory ผ่าน. Production import guard **29/29**. Live PTY **4/4** และ `pip check` Exit 0.
- Full Suite inventory **405 methods** (400 + 5). มี 12 methods ของ Development Runner รอ Owner ตาม Source Integrity Gate. Protected Datasets **6/6**, frozen reports/contracts/oracles และ Production ตรง opening SHA-256. ตรง 166 จาก 180 ไฟล์ที่ตรวจตอนเริ่มงาน. Feedback Ajv 8.20.0 Draft 2020-12 **3/3** schemas, valid fixtures 4/4, invalid v3 ปฏิเสธ 9/9. Aggregate-only protocol 2/3 ผ่าน synthetic CLI fixtures และ invalid records คืน Exit 2.
- เพิ่ม Python graph/knowledge modules 2 ไฟล์, R15 resource files 3 ไฟล์, harness, tests, contracts/review และรายงาน รวม 10 ไฟล์. Pilot สะสม **20 Python modules และ 13 resource files**. [ไฟล์สะสม R14](thai-pilot-r14.md#verification-และไฟล์สะสม)
- Documentation Consistency ตรวจ Markdown 5 ไฟล์, local links/anchors 311 จุด, Python examples 4/4, Bash syntax 7/7 และ Python syntax 22 ไฟล์. Architecture Diagram Review เทียบ README กับ parser, graph/lexical guards, Planner และ Inspector. Mermaid 10.9.3 grammar 7/7 ด้วย Node DOM adapter. Linux, Windows, Clean Clone, Embedded, GitHub rendering, Remote CI และ Merge เป็น `NOT_TESTED`.
