# TASK-023C · Comparative Language Architecture Experiment

**2026-12-08 · ส่ง Owner และ ChatGPT ตรวจอิสระ**

Thai และ English Rule-based prototypes ตรงเกณฑ์ **15/15 คู่ต่อภาษา** และคู่เปรียบต่าง **9/9 ต่อภาษา** ในขอบธุรกรรมที่ทดสอบ ทั้งสองให้ความหมายโครงสร้างเดียวกันในคู่หลัก **15/15** โดยหลักฐานชี้กลับข้อความของแต่ละภาษา E3 Translation Bridge ยัง `BLOCKED` เพราะไม่มีตัวแปลในเครื่องที่ได้รับอนุญาต ผลรอบนี้สนับสนุนการศึกษาต่อด้วย Language Adapter สองภาษาเหนือสัญญากลาง ยังไม่มีหลักฐานเปรียบเทียบครบสำหรับเลือกผู้ชนะทั้งสามแนวทาง

## 1. Source Inspection และ Root Cause

ยืนยัน baseline ด้วย `python3 -B -m tests.task_023b_evaluation --require-pass` ได้ Exit `1` ตามผลเดิม `0/13` ที่จัดเงื่อนไขได้ครบ และ P08/P09 ติด prerequisite ด้าน record และ published question ข้อความเป้าหมายทั้ง 15 ได้ `UNSUPPORTED` รัน trace จำเพาะด้วย `python3 -B -` ได้ Exit `0` ตามตาราง `[start,end)` เป็น RAW code points. [Baseline TASK-023B](task-023b-bilingual-strategy-evaluation.md#3-ผลราย-test-id)

| Probe | Lexical Evidence จาก Thai Pilot | Grammar attempts → readings | Roles / Planner |
| --- | --- | ---: | --- |
| P01 · expense | `เมื่อวาน` เป็น `TIME` ที่ `[0,8)`, `120.50` เป็น `OPAQUE` ที่ `[31,37)` | 1 → 0 | ไม่มี Candidate หรือ Frame, `UNSUPPORTED` |
| P03 · negation | `ไม่` เป็น `NEG` ที่ `[11,14)`, `120.50` เป็น `OPAQUE` ที่ `[37,43)` | 3 → 0 | ไม่มี transaction scope ให้ผูก NEG, `UNSUPPORTED` |
| P06 · directed roles | `A` ที่ `[0,1)`, `B` ที่ `[14,15)` และ `50` ที่ `[16,18)` เป็น `OPAQUE` | 2 → 0 | ไม่มี payer/payee Frame, `UNSUPPORTED` |
| P11 · ambiguous date | `06/07/2026` เป็น `OPAQUE` ที่ `[31,41)` | 1 → 0 | ไม่มี date alternatives, `UNSUPPORTED` |

ขอบคำและพิกัดยังอยู่ `quantity_part()` สร้างช่องจำนวนสำหรับ cardinal และ classifier ส่วน `Frame` เดิมขาด money, directed transaction roles และ canonical date ของธุรกรรม `_analyze()` จึงไม่มี transaction candidate ให้ลงทะเบียนหรือเลือกในสี่ probes นี้ ทั้งสี่จบเส้นทางค้นโดยไม่หมดงบ และ Planner รับ `UNSUPPORTED` ต่อจาก Grammar ตัวอย่างเดิม «เขาไม่ดี. ผมเป็นครู» ได้ `SUPPORTED` และ 2 Frames โดย Planner ได้ `ABSTAIN` ตามขอบ multi-frame เดิม กลไกส่งมอบหลักฐานทำงานในกรอบที่รองรับ. [Opaque token](../experiments/thai_pilot/lexicon.py#L55) · [Count](../experiments/thai_pilot/phrases.py#L161) · [Frame](../experiments/thai_pilot/model.py#L80) · [Registration](../experiments/thai_pilot/__init__.py#L67) · [Fallback](../experiments/thai_pilot/__init__.py#L725) · [Planner](../experiments/thai_pilot/planner.py#L455)

ชั้น Session เดิมมี key สำหรับ fact แบบจำนวนหรือข้อมูลสนทนาบางชนิด และ question predicates ที่ตรวจตามรายการเดิม จึงตั้ง E1 record fixture และ antecedent การเงินใน Runtime นั้นไม่ได้ ต้นแบบทดลองใช้ snapshot, record และ receipt ของตนเองสำหรับเงื่อนไขสองกรณีนี้ ผลเปรียบก่อน–หลังที่จัดเงื่อนไขได้ทั้งสองฝั่งคือ **0/13 → 13/13** ส่วน **15/15** รวมการใช้ record และ published-question fixtures ใหม่ในต้นแบบ. [Store เดิม](../experiments/thai_pilot/structured_memory.py#L11) · [Question predicates เดิม](../thai_ai/conversation.py#L267)

### หลักอ้างอิงและ Transfer Evidence

ตรวจ Workspace และ package inventory ของ `.venv` แล้วไม่มี PyBot snapshot หรือ authorized translation engine การค้น entry points จากไฟล์ source ที่เกี่ยวข้องได้ `rg` Exit `1` โดยไม่มี match ส่วน `find` ได้ Exit `0` และพบเอกสารอ้างอิง PyBot รายการ pip ใน environment เดิมได้ `pip`, `prompt_toolkit` และ `wcwidth` ใช้รายงาน PyBot ที่ตรึง revision เป็นหลักฐานย้อนหลังสำหรับแนวคิด text views, clause cues และ answer shape งานนี้ยังไม่ยืนยันจาก PyBot Source โดยตรง นโยบาย RAW/NFC และการตรวจขอบคำภาษาไทยอิงข้อกำหนดเดิมและข้อมูล Unicode ที่โครงการใช้อ้างอิงไว้แล้ว. [PyBot source limitation](task-023-pybot-english-nlp-feasibility.md#9-limitations-และ-unverified-claims) · [งานวิจัยภาษาไทยและขอบคำ](../docs/thai-conversation-linguistics.md)

| กลไกที่ตรึงก่อนแก้ | หลักจากต้นเหตุและขอบใช้ | Transfer ที่ตรวจ |
| --- | --- | --- |
| Typed lexical slots + composition | Amount, currency, date และ category อ่านแยกโดยคง spans แล้วประกอบใน clause ที่มี predicate ที่รู้จัก เก็บจำนวนที่ไม่ระบุ currency เป็น cue | T01 สลับ lexical family, หมวดและรูปเลข, T02/C01 สลับตำแหน่ง/รูป date และเวลาระดับนาที, T05/T06 ข้อมูลขาดหรือ precision ไม่รองรับ |
| Directed role และ scope | role ของ PAY/RECEIVE กำหนดจากตำแหน่ง argument และ marker NEG ผูกกับ transaction หรือ amount ตามขอบที่พบ | P06/P07/T04 สลับ actor หรือ predicate โดยรักษาทิศ payment, P03/T03 แยก negation scope, T07 และ controls กันปลายทางที่หาย/ผิดตำแหน่ง |
| Context และ evidence | State เป็น immutable snapshot, ให้อำนาจการอ้างอิงเฉพาะ record หรือ question ที่ผูกกับ session/generation และหลักฐานที่ออกให้จริง | P08–P10, record หลายตัว/ประเภทไม่ตรง, stale/foreign snapshots, reset, failed flush, partial write, RAW/NFC และ forged span/meaning controls |

กรณี transfer ทั้งหมดเป็นข้อความสมมติที่ตรึงไว้ก่อนรันสำหรับกลไกที่ระบุ ใช้ตรวจการประกอบรูปใหม่ในขอบคำที่ประกาศ ยังไม่มี independent หรือ held-out evaluation และไม่มีข้ออ้าง transfer จากการเปลี่ยน resource อย่างเดียว

## 2. Experimental Prototypes

**Standalone · เส้นทางของต้นแบบ TASK-023C**

```mermaid
flowchart LR
    T["Thai Adapter · อ่านหน่วยคำไทย"] --> G["Clause Grammar · ประกอบบทบาทและขอบเขต"]
    E["English Adapter · อ่านหน่วยคำอังกฤษ"] --> G
    C["Context Snapshot · หลักฐานจาก record และ question"] --> G
    G --> V["Evidence Validation · ตรวจเจ้าของและพิกัด RAW/NFC"]
    V --> S["Semantic Result · คืนความหมายและข้อจำกัด"]
    S --> P["Planner · เลือกกลยุทธ์หรืองดสรุป"]
```

- **E1 · Thai Direct** ใช้ TextView และ RAW/NFC mapper เดิม แล้วให้ Thai lexical adapter ออก token classes ของธุรกรรมสำหรับ grammar ทดลอง ระบบเดิมยังใช้ lexical lattice, registers และ Planner เดิมตามขอบที่มีอยู่. [Thai adapter](../experiments/task_023c/thai_lexicon.py) · [Lexing](../experiments/task_023c/lexical.py#L38)
- **E2 · English Direct** ใช้ token boundaries ภาษาอังกฤษและ lexical classes สำหรับ PAY/RECEIVE, question shape, role markers, clause operators, amount และ time ทำงานร่วมกับ Clause Grammar กลางที่อ่าน subject, verb และ slots ตามขอบและตำแหน่งที่อนุญาต ใช้คำและวลีหน้าที่หลายรูปเพื่อประกอบผลลัพธ์ ไม่มีตารางจับประโยคจาก corpus ใน prototype. [English adapter](../experiments/task_023c/english_lexicon.py) · [Event composition](../experiments/task_023c/analyzer.py#L296)
- **Shared Contract** ค่ากลางครอบคลุม intent, operation, payer/payee/owner, amount เป็น minor units แบบสตริง (THB scale 2 โดยนโยบายทดลอง), date/time, polarity/scope, modality, unresolved values, record reference และแหล่งหลักฐาน Planner คืน strategy เช่น `READ_REQUEST`, `PREVIEW_UPDATE`, `CLARIFY` หรือ `ABSTAIN` ไม่มีสิทธิ์ทำรายการหรือยืนยันธุรกรรมแทนผู้พูด. [Meaning และ evidence verifier](../experiments/task_023c/contract.py) · [Planner](../experiments/task_023c/analyzer.py#L436)
- **Provenance** Result ถือความหมายและหลักฐานที่ผูกกับ invocation ของตน หลักฐานจากก่อนหน้าต้องเป็น object ที่ผ่านการอ้างถึงผ่าน snapshot เดียวกันและมี generation/turn ที่เหมาะสม สำหรับ P01 span ของ `120.50` ในไทยคือ `[31,37)` และในอังกฤษคือ `[17,23)` ทั้งสองให้ `12050 THB` Session fixture ออก publication context หลัง sink เขียนได้ครบและ flush สำเร็จ การส่งไม่สำเร็จให้ context ที่ไม่มี pending question. [Verifier](../experiments/task_023c/contract.py#L97) · [Publication](../experiments/task_023c/contract.py#L141)
- **E3 · Translation Bridge `BLOCKED`** ทั้ง Thai→English และ English→Thai ขาดตัวแปลที่ใช้งานได้และได้รับอนุญาต ไม่มีผล Translation Accuracy, source mapping, latency, peak RSS หรือขนาดโมเดลจาก E3 คู่ข้อความเดิมใช้เป็น semantic oracle ของตัววิเคราะห์ตรงตามภาษาของแต่ละคู่ PyBot คง `NEEDS_REVISION` สำหรับ audit จาก Source snapshot ที่ยังขาด. [หลักฐานรอบก่อน](task-023b-bilingual-strategy-evaluation.md#1-เส้นทางและแหล่งหลักฐาน)

## 3. Test-first RED/GREEN

โหลด corpus และการถอด oracle จาก fixture เดิมที่ตรึง SHA-256 ของรายงาน TASK-023 โดยตรง กรณีเปรียบต่างใช้ C01/C02 เดิมและ T01–T07 สำหรับ paraphrase, dates, negation, roles และ incomplete input ชุดนี้เรียกชัดเจนจาก command line และอยู่นอก discovery pattern ของ Regression Suite. [Frozen corpus source](task-023-pybot-english-nlp-feasibility.md#7-experimental-design) · [Oracle ที่ใช้ซ้ำ](../tests/task_023b_fixture.py) · [Experimental tests](../tests/task_023c_evaluation.py)

| รอบ | คำสั่ง / Exit | ผลจริง |
| --- | --- | --- |
| RED ก่อนเพิ่ม prototype | `python3 -B -m unittest -q tests.task_023c_evaluation` · 1 | 8 methods, 8 errors จาก `ModuleNotFoundError` สำหรับโมดูลทดลอง |
| รอบแรกที่มี prototype | คำสั่งเดิม · 1 | 8 methods, 4 failures ใน subtests ขอบ owner ของข้อความสมมติ P14 สองภาษา, วลีหัวข้อ C02 อังกฤษ และตำแหน่ง comma ก่อน amount negation T03 อังกฤษ |
| GREEN หลังแก้ parser | คำสั่งเดิม · 0 | 8 methods ผ่านตาม oracle เดิม |
| RED สำหรับ controls เพิ่ม | คำสั่งเดิม · 1 | 10 methods, 2 failures จาก payer/payee หลังตำแหน่งที่อนุญาตและรูปถามที่ขัดกัน |
| RED สำหรับประเภท record ใน correction | `python3 -B -m unittest -q tests.task_023c_evaluation.ComparativeTests.test_correction_uses_unique_matching_evidence_and_never_commits` · 1 | 1 method, 1 failure เพราะข้อขอแก้ expense เลือก income ที่ยอด/หมวด/วันตรงกัน |
| GREEN สุดท้าย | `python3 -B -m unittest -q tests.task_023c_evaluation` · 0 | `Ran 10 tests in 0.156s`, `OK`, Pass 10, Failure 0, Error 0, Skip 0 |
| ตรวจร่วมกับของเดิม | `python3 -B -m unittest -q tests.task_023c_evaluation tests.task_023b_evaluation tests.test_foundation tests.test_engine tests.test_linguistic_pipeline tests.test_thai_pilot_r22` · 0 | `Ran 43 tests in 0.780s`, `OK`, Pass 43, Failure 0, Error 0, Skip 0 |

แก้เฉพาะ grammar ทดลองเพื่อรักษาขอบเจ้าของและคำถาม, คัด record ตามประเภทที่ผู้ใช้ระบุ และทวน provenance guards ใช้ Expected Results เดิมตลอด Full Suite ของ Owner `python3 -B -m scripts.run_tests` รวมเทสต์ที่เรียก Git จึงใช้ชุดข้างต้นที่แยกออกมา Owner Full Suite และ Remote CI ยัง `NOT_TESTED`. [Test Runner](../scripts/run_tests.py#L20) · [Git dependency ใน Suite](../tests/test_development_runner.py#L27)

## 4. Semantic Accuracy Comparison

`python3 -B -m tests.task_023c_benchmark --semantics` ได้ Exit `0` นิยาม exact คือค่าทุกช่องที่ oracle เดิมกำหนดสำหรับกรณีนั้น สถานะที่ต้องการ และ ownership/provenance ผ่านพร้อมกัน การเทียบคู่ไทย–อังกฤษเพิ่มเติมใช้ canonical projection ทั้ง record ซึ่งรวมช่อง optional โดยไม่เทียบตำแหน่งตัวอักษรข้ามภาษา จำนวนหลักฐานแตกต่างได้ เช่น P15 มี 8 ชิ้นฝั่งไทยและ 6 ชิ้นฝั่งอังกฤษ สองฝั่งคง OOV และงดสรุปเหมือนกัน

| การตรวจ | E1 Thai | E2 English | E3 Bridge |
| --- | ---: | ---: | --- |
| Whole Semantic Contract ตาม oracle คู่หลัก | 15/15 | 15/15 | BLOCKED |
| Controlled contrasts C01/C02 และ T01–T07 | 9/9 | 9/9 | BLOCKED |
| Polarity | 4/4 | 4/4 | BLOCKED |
| Amount | 12/12 | 12/12 | BLOCKED |
| Currency | 10/10 | 10/10 | BLOCKED |
| Date / Time | 8/8 | 8/8 | BLOCKED |
| Semantic Roles | 9/9 | 9/9 | BLOCKED |
| Intent / Operation | 7/7 · 8/8 | 7/7 · 8/8 | BLOCKED |
| Transaction Type / Category | 7/7 · 12/12 | 7/7 · 12/12 | BLOCKED |
| Modality / Unresolved Information | 6/6 · 4/4 | 6/6 · 4/4 | BLOCKED |
| Reference / Record Ref / Requested Fields | 2/2 · 1/1 · 2/2 | 2/2 · 1/1 · 2/2 | BLOCKED |
| Date cue / number cue / old amount | 1/1 · 1/1 · 1/1 | 1/1 · 1/1 · 1/1 | BLOCKED |
| Evidence ownership และ source coverage ของ claims ที่ออก | 15/15 | 15/15 | BLOCKED |
| ไม่เปลี่ยน state ตาม oracle | 10/10 | 10/10 | BLOCKED |
| Negation errors ตามคู่ทดสอบขอบ P03/T03 | 0/2 | 0/2 | BLOCKED |
| Role reversal errors ตามคู่ P06/P07/T04 | 0/3 | 0/3 | BLOCKED |
| Correct abstention ตาม subset | 12/12 | 12/12 | BLOCKED |

| ID | ผลที่ตรวจตรงกันทั้ง E1/E2 | สถานะ / Planner |
| --- | --- | --- |
| P01 | EXPENSE · MEALS · 12050 THB · payer SPEAKER · 2026-06-14 | RESOLVED / REPORT |
| P02 | INCOME · SALARY · 12050 THB · payee SPEAKER · 2026-06-14 | RESOLVED / REPORT |
| P03 | NEGATIVE ที่ transaction · คงยอดที่ถูกปฏิเสธ | RESOLVED / NON_ASSERTION |
| P04 | `ASK_CONFIRM` และค่าที่ถูกถาม | RESOLVED / READ_REQUEST |
| P05 | `ASK_VALUE` · ขอ amount · ไม่มีค่าที่ผู้ใช้ยืนยัน | RESOLVED / READ_REQUEST |
| P06 | payer A → payee B · 5000 THB · owner ยังไม่ระบุ | RESOLVED / REPORT |
| P07 | payer B → payee A · 5000 THB · owner ยังไม่ระบุ | RESOLVED / REPORT |
| P08 | E1 revision 1 · 12050 → 12550 THB · preview | RESOLVED / PREVIEW_UPDATE |
| P09 | อ้าง question ที่ส่งสำเร็จ · คง MEALS/owner · เปลี่ยนวัน | RESOLVED / READ_REQUEST |
| P10 | คง cue เมื่อวาน · ไม่มี antecedent ให้สืบทอด | PARTIAL / CLARIFY |
| P11 | เก็บสองวันที่เป็นไปได้และคง 5000 THB | AMBIGUOUS / CLARIFY |
| P12 | คง `50` · ขอ currency เพิ่ม | PARTIAL / CLARIFY |
| P13 | QUOTED · payer A · คงยอดในคำพูดที่อ้าง | RESOLVED / NON_ASSERTION |
| P14 | HYPOTHETICAL · payer SPEAKER · คงยอดและหมวด | RESOLVED / NON_ASSERTION |
| P15 | OOV predicate · คง lexical diagnostics · งดเลือกธุรกรรม | UNSUPPORTED / ABSTAIN |

**Controlled contrasts ที่รันจริง** C01 คง `2026-06-14T12:30:00+07:00`, C02 คงวันและหมวดพร้อม `AMBIGUOUS_INTENT`, T01 คง exact minor units `12005` เมื่อเลขและ lexical family เปลี่ยน, T02 เปลี่ยน word order และใช้ชื่อเดือนแล้วได้วันเดิม, T03 ย้าย scope ไปยัง amount และไม่ยืนยันยอดที่ถูกปฏิเสธ, T04 กลับจาก PAY เป็น RECEIVE แล้วคงทิศ A → B, T05 คงเลขที่ขาดสกุล, T06 ไม่ปัดเศษทศนิยมสามตำแหน่ง และ T07 คง payer โดยไม่เดาผู้รับ ทุกกรณีตรง oracle ทั้งสองภาษา Structured reason ใช้สั่งถามหรือ abstain โดยยังไม่มีการประเมินถ้อยคำตอบโดยมนุษย์

## 5. Latency, Peak Memory และ Incremental Artifact Size

`python3 -B -m tests.task_023c_benchmark --measure` ได้ Exit `0` บน MacBook Air `Mac16,12` Apple M4, RAM 16 GB, macOS 27.2.1 arm64, Python 3.14.8 รัน E1/E2 ตามลำดับสลับกันใน 7 รอบ cold ใช้ child process ใหม่ทุก sample กับ P01 วัด wall time จาก parent และเวลา import + first API call ใน child หลังอ่าน fixture Warm ใช้ child แยกต่อภาษา อุ่น 15 IDs หนึ่งรอบและหมุนลำดับ 40 รอบ (**600 calls ต่อภาษา**) จัด context fixtures ก่อนจับเวลา ตัววัด `perf_counter_ns()` รวมการ tokenize, compose และตรวจ evidence ตอนออกผล โดยขั้น scoring และ setup อยู่นอก timed section P95 ใช้ nearest rank ดังนั้น cold ที่มี 7 รอบ P95 คือค่าสูงสุด RSS ใช้ `resource.getrusage()` หน่วย bytes บน macOS และรวม process ทั้งหมด

| Metric | E1 Thai | E2 English | E3 Bridge |
| --- | ---: | ---: | --- |
| Warm Analyzer median / P95 (ms) | **0.0681 / 0.0854** | **0.0760 / 0.0939** | BLOCKED |
| Cold process wall median / P95 (ms) | 195.8295 / 200.3101 | 198.4113 / 200.0766 | BLOCKED |
| Cold import + first call median / P95 (ms) | 131.3211 / 134.9701 | 133.6767 / 134.5699 | BLOCKED |
| Cold peak RSS สูงสุด (bytes) | 40,435,712 | 40,419,328 | BLOCKED |
| Warm worker peak RSS (bytes) | 40,091,648 | 40,435,712 | BLOCKED |
| Adapter-specific source (bytes) | 2,179 | 1,379 | BLOCKED |
| Incremental prototype source ถ้ารวมเพียงภาษานี้ (bytes) | 29,652 | 28,852 | BLOCKED |
| Translation Cost | N/A · ทางตรง | N/A · ทางตรง | BLOCKED · ไม่มี engine |

Common source 27,473 bytes และทั้งสองภาษารวมกัน 31,031 bytes นับไฟล์ Python ที่เพิ่มสำหรับ prototype แยกจาก tests, report, Python interpreter และ normalization/orthography เดิม ขนาดนี้เป็น source increment งานทดลอง ยังไม่มี packaged artifact, native binary หรือ embedded RSS ขนาด lexicon สองภาษานับเป็น UTF-8 bytes ความต่างระดับนี้กับ warm timing จากเครื่องเดียวใช้บอกผลใน protocol นี้เท่านั้น เวลา TASK-023B วัดเส้นทาง Pilot เดิมที่โหลด resources และคืน `UNSUPPORTED` จึงไม่จัดเป็นตัวเทียบประสิทธิภาพที่ทำงานและคืนผลแบบเดียวกัน

## 6. Limitations และ Recommended Next Steps

1. **Thai** ควรคง Runtime ปัจจุบันสำหรับกรอบที่รองรับ และใช้หลักฐาน E1 พิจารณาความพร้อมของ grammar ธุรกรรมในฐานะองค์ประกอบทดลอง ผล repair เกิดจาก bounded lexical slots และ clause evidence ที่ออกแบบใหม่ในพื้นที่ทดลอง การรองรับภาษาพูดทั่วไป, หลาย clause, สกุลอื่น, ปฏิทินอื่น, รูปจำนวนมีตัวคั่น, mixed-language และ grammar ที่อยู่นอก fail-closed constructions ยังรอตรวจ
2. **English** direct rule-based analyzer ผ่าน domain oracle เดียวกับไทยในรอบนี้ จึงเป็นทางเลือกที่มีหลักฐานให้ Owner ตรวจต่อ ควรใช้ independent reviews แยกความถูกต้องของ scope, directed roles และ unsupported utterances ก่อนพิจารณานำไปใช้กับข้อความจริง
3. **Translation** สองทิศทางและ source mapping ยัง `BLOCKED` ถ้าได้รับ engine ที่อนุญาตให้ประเมิน ให้ตรึง revision แล้ววัด input translation, evidence alignment และ Analyzer แยกช่วง ทดสอบทั้งความแม่นและความผิดที่อาจบิดคำปฏิเสธ ผู้จ่าย ผู้รับ จำนวนและวัน ก่อนพิจารณาความเร็ว
4. **ระยะยาว** แยก lexical/grammar adapters ตามภาษาและให้ shared semantics, evidence validation และสิทธิ์ State มี contract เดียวกัน การพอร์ต Rust ควรพิสูจน์ typed parity และ RAW/UTF-8 offset mapping ก่อนวัดทรัพยากร ผลปัจจุบันสนับสนุนความเป็นไปได้ในขอบทดลองทั้งสองภาษา การเลือก Runtime, การรวมเข้ากับแอป, Scam Detection และ Deployment ยังอยู่นอกช่วงตรวจรับนี้

Session tests ตรวจ foreign/stale snapshots, Reset, failed flush, short write และ record revisions แบบ deterministic ใน process เดียว ยังไม่มี concurrency test หรือ durable storage ข้อมูลการเงินทั้งหมดเป็นข้อมูลสมมติและขอบ write authority ของ prototype เป็น read-only หลักฐานสำหรับแต่ละ field ตรวจ issuer/RAW-NFC และตรวจความหมายกับ oracle ยังไม่มี human annotation ของ span ทุก field, Linux/Windows verification, Owner clean clone, GitHub Mermaid rendering หรือ held-out benchmark

## 7. Documentation Gate และ Change Integrity

เพิ่ม prototype 5 ไฟล์ใต้ `experiments/task_023c/`, evaluation/benchmark สองไฟล์ที่เรียกแยก และรายงานนี้ อัปเดต Development Progress/History ของ `DESIGN.md` สำหรับ TASK-023C ชื่อ Branch ยังไม่มีหลักฐานจาก Owner ผล Commit/Push, Remote CI และ Merge แยกสถานะไว้รอ Owner ยืนยัน

Manifest ของไฟล์เดิม 380 ไฟล์นอก `DESIGN.md` ตรึง SHA-256 `71dfec9a29555f8446462754f3c7130cfa3f478a264f4944d8f3990d12694d4a` วิธีตรวจเรียงพาธแล้วรวมบรรทัด `<digest>  <POSIX path>` คั่น LF โดยไม่เติม LF ท้ายสุด ใช้ inventory ที่ข้าม Git metadata, venv, cache, symlink, feedback และ held-out ประวัติเดิม H-001–H-160 มี SHA-256 `598c8e64257a1a14ee3bdc9464ef93c35ec1e8adea2191d023518cbff1edb652` Frozen corpus source และ oracle ของ TASK-023B มี SHA-256 เดิมทุกไบต์

`python3 -B -` ตรวจ UTF-8/fences ใน README, DESIGN และรายงาน 3 ไฟล์ ลิงก์ภายในและ anchors 463 จุด Python syntax ของไฟล์เพิ่ม 7 ไฟล์ Mermaid แบบ static 5 flowcharts / 88 edges และความครบ P01–P15 ได้ Exit `0` และ `Documentation issues: 0` เทียบทิศทางลูกศรและป้ายสถานะของ Production, Thai Pilot และ Standalone prototype กับจุดเรียกและขอบ State ในซอร์ส ตรวจตัวอย่าง README ด้วย `./.venv/bin/python -B -` ได้ Python examples 3/3, Pilot pipe CLI 2/2 และ `bash -n` 3/3, Exit `0` ส่วน `./.venv/bin/python -B -m pip --no-cache-dir check` ได้ `No broken requirements found.`, Exit `0` ใช้ environment เดิม Fresh install และ Production interactive PTY ยัง `NOT_TESTED` ในรอบนี้
