# TASK-023B · Bilingual Strategy Controlled Evaluation

**2026-12-08 · NEEDS_REVISION · ส่ง Owner และ ChatGPT ตรวจรับผลประเมิน**

ผลสำหรับความเข้าใจธุรกรรมคือ **A `FAIL` · B `BLOCKED` · C `BLOCKED`** คง Thai-only เป็นฐานวิจัยและใช้เส้นทางภาษาไทยเดิมตามขอบเดิมได้ สำหรับธุรกรรม ตัววิเคราะห์ที่รันได้ยังส่ง semantic record ครบตามเกณฑ์ 0/15 คู่ ส่วนสองทางแปลไม่มีองค์ประกอบให้วัดจริง หลักฐานรอบนี้จึงยังใช้เลือกผู้ชนะด้านความถูกต้องหรือประสิทธิภาพระหว่างสามแนวทางไม่ได้

## 1. เส้นทางและแหล่งหลักฐาน

ใช้ Experimental Thai Pilot ซึ่งเป็น Thai Analyzer เดิมที่คืน Frames, Dialogue Acts, พิกัด RAW/NFC และ candidate ownership ทดสอบข้อความเดี่ยวผ่าน `analyze()` และกรณี P08–P10 ผ่าน opt-in `experimental_context.step()` เพื่อให้ใช้ Session และ publication lifecycle จริง ใช้ in-memory sink ที่คืนจำนวนอักขระ สำหรับ P10 ให้ `flush` เกิด `OSError` ตามเงื่อนไขที่ตรึงไว้ Production Terminal และ Legacy Intent มีทางเลือกและรูปผลลัพธ์ของตนเอง ผลในรายงานนี้จำกัดอยู่กับเส้นทางที่ทดสอบ. [สถาปัตยกรรมปัจจุบัน](../README.md#system-architecture) · [Public Analyzer](../experiments/thai_pilot/__init__.py#L301) · [Opt-in Session](../experiments/thai_pilot/experimental_context.py#L138)

ตรวจพาธใน Workspace ด้วย `find` ด้วยการตัด metadata, venv และ feedback จากการค้นพาธ Source พบเอกสารเดิม 4 ฉบับกับรายงาน TASK-023 และไม่มี PyBot snapshot, translation package manifest หรือ English Analyzer ในขอบที่สำรวจ (`Exit 0`) ค้นสัญญาณ entry point/import การแปลและ English NLP ใน `thai_ai/`, `experiments/`, `scripts/` และ dependency pins ด้วย `rg -n --no-ignore` ได้ `Exit 1` และไม่มี match ตรวจ `.venv` ด้วย `pip --no-cache-dir list --format=freeze` (`Exit 0`) พบ `pip==26.2.1`, `prompt_toolkit==3.0.53`, `wcwidth==0.9.5` ข้อสรุปครอบคลุม Workspace และ environment ของโครงการที่ได้รับอนุญาต

| Strategy | เส้นทางที่ตรวจ | สถานะ | ตัวขัดขวางหรือเกณฑ์ที่ตก |
| --- | --- | --- | --- |
| A · Thai-only | Thai → Existing Thai Pilot → native `Analysis` | **FAIL** | รันข้อความเป้าหมาย 15/15 และมี 13 กรณีที่จัดเงื่อนไขทดสอบครบ 2 กรณีติด prerequisite ด้าน Context ทุกข้อความได้ `UNSUPPORTED` ไม่มี typed transaction output |
| B · Thai-to-English | Thai → actual TH→EN → English Analyzer → shared representation | **BLOCKED** | ไม่มี TH→EN runtime และ English Analyzer ที่เรียกได้จริง ความถูกต้อง, หลักฐานและทรัพยากรยังไม่วัด |
| C · English-to-Thai | English → actual EN→TH → Existing Thai Pilot → shared representation | **BLOCKED** | ไม่มี EN→TH runtime ที่เรียกได้จริง ส่วนความพร้อมของ Thai Analyzer สำหรับโจทย์ธุรกรรมมีหลักฐานจาก A |

คู่ข้อความที่เขียนไว้ใน TASK-023 ทำหน้าที่เป็น input และ common oracle ของการทดสอบ ภาษาไทยใช้รัน A โดยตรง `ORACLE_ONLY` สำหรับตัวแปลไม่ได้เปิดเป็นการรันแยก เพราะจะใช้ข้อความไทยเดียวกับ A และไม่มี English Analyzer ให้รันด้าน B ตัวเลข Translation Accuracy ของ B/C จึงเป็น `N/A` และไม่มีผล LLM หรือ external translation.

## 2. Corpus และเกณฑ์ตรวจ

โหลด P01–P15 จากตาราง TASK-023 เดิม ตรวจ SHA-256 ของรายงานต้นทางก่อนอ่านและคงข้อความทั้งสองภาษากับ Expected Result เดิมทุกข้อ Machine checks ใน fixture ถอดเฉพาะข้อกำหนดที่ระบุในแถวและผลที่แถวนั้นสืบทอด เก็บคู่ต้นฉบับและความคาดหวังพร้อมกัน ใช้ฐานวัน `2026-06-15` ใน `Asia/Bangkok` ตามโจทย์เดิม ส่วน Runtime ปัจจุบันไม่มีจุดป้อน calendar anchor สำหรับโดเมนนี้ การให้คะแนนต้องเห็นวันที่ใน semantic output จึงจะนับว่าถูก เพิ่ม C01 สำหรับเวลาระดับชั่วโมงและนาที และ C02 สำหรับเจตนาที่ยังแยกไม่ได้จากวลีลำพัง สองกรณีนี้รายงานแยกจาก denominator 15 คู่. [Corpus เดิม](task-023-pybot-english-nlp-feasibility.md#7-experimental-design) · [Non-frozen fixture](../tests/task_023b_fixture.py)

การนับ `Semantic Exact Match` ต้องมี transaction record และตรวจครบผลคาดหวังของแถว รวมหลักฐานของ source และ owner `null` ที่กล่าวถึงใน oracle ต้องเป็นค่าใน record ที่ตรวจได้ การไม่ส่ง record เพียงพอให้จัดว่า field นั้นขาด `Evidence Preservation` ระดับธุรกรรมต้องชี้ record และ span ที่ยืนยันความหมาย คลังคำหรือช่วง opaque เก็บเป็นผลวิเคราะห์เชิงวินิจฉัยแยกกัน สำหรับ P08 และ P09 ตรวจข้อความเป้าหมายจริงแม้ prerequisite ที่กำหนดจะสร้างจาก Runtime เดิมไม่ได้ สองกรณีนี้ไม่มีผลเปรียบเทียบแบบครบเงื่อนไข. [ตัวประเมิน](../tests/task_023b_evaluation.py)

## 3. ผลราย Test ID

ทุกแถวของ A ให้ `UNSUPPORTED / UNKNOWN_OR_OPAQUE_SPAN` ไม่มี selected frame หรือ dialogue act และมี `UNSUPPORTED` เป็น response strategy ช่อง Lexemes คือจำนวนที่ตรวจว่าเป็น edge ที่ issuer ออกให้กับ TextView และ snapshot เดิมและทวน RAW/NFC span ได้

| ID | เป้าหมายเดิม | A · สถานะและหลักฐานที่พบ | Lexemes | B | C |
| --- | --- | --- | ---: | --- | --- |
| P01 | รายจ่าย อาหารกลางวัน 120.50 บาท เมื่อวาน | **FAIL** · `จ่ายค่า`, `120.50` และ `บาท` อยู่ในช่วงที่ยังอ่านไม่เป็นธุรกรรม | 22/22 | BLOCKED | BLOCKED |
| P02 | รายรับ เงินเดือน 120.50 บาท | **FAIL** · `รับเงินเดือน`, จำนวนและสกุลอยู่ในช่วงที่ยังอ่านไม่ได้ | 20/20 | BLOCKED | BLOCKED |
| P03 | ปฏิเสธเหตุการณ์จ่ายเงิน | **FAIL** · ไม่มี Frame ที่ผูกคำปฏิเสธกับ transaction และไม่มีข้อยืนยันว่าจ่ายเงิน | 26/26 | BLOCKED | BLOCKED |
| P04 | คำถามยืนยันการจ่าย | **FAIL** · ไม่ได้ `ASK_CONFIRM/READ` และไม่มีข้อยืนยันธุรกรรม | 25/25 | BLOCKED | BLOCKED |
| P05 | คำถามจำนวนเงิน | **FAIL** · ไม่มี intent `ASK_VALUE` หรือ requested field `amount` | 21/21 | BLOCKED | BLOCKED |
| P06 | A จ่ายให้ B | **FAIL** · A/B เป็นช่วงที่ยังอ่านไม่ได้ ไม่มี binding ผู้จ่าย/ผู้รับ | 21/21 | BLOCKED | BLOCKED |
| P07 | B จ่ายให้ A | **FAIL** · ตำแหน่งข้อความของ A/B สลับตาม input แต่ไม่มี semantic roles | 21/21 | BLOCKED | BLOCKED |
| P08 | แก้ E1 revision 1 จาก 120.50 เป็น 125.50 | **BLOCKED** · store เดิมไม่มี record type สำหรับ E1 ส่งข้อความแก้ไขเข้า Session จริงโดยมี store ว่าง ได้ `NO_CHANGE` และตัวเลขทั้งสองคงใน unknown spans | 24/24 | BLOCKED | BLOCKED |
| P09 | ถามต่อเรื่องเมื่อวานหลังเผยแพร่คำถามค่าอาหารวันนี้ | **BLOCKED** · opening reply `PUBLISHED` แต่ไม่มี pending question การเงิน ที่ข้อความเป้าหมาย `follow_up_origin=null` | 8/8 | BLOCKED | BLOCKED |
| P10 | ข้อความเดิมหลัง Reset หรือ failed flush | **FAIL** · Reset เพิ่ม generation เป็น 1 และ failed flush ได้ `PUBLICATION_UNCONFIRMED` ทั้งสองทางไม่มี `follow_up_origin` คง `เมื่อวาน` เป็น TIME cue และยังไม่มีคำถามชี้แจงเฉพาะเหตุ ส่วน P09 ยังสร้าง antecedent ไม่ได้ | 8/8 | BLOCKED | BLOCKED |
| P11 | `06/07/2026` สองทางอ่าน | **FAIL** · เก็บช่วง `06/07/2026` แต่ไม่มี date alternatives | 19/19 | BLOCKED | BLOCKED |
| P12 | “50” ขาดสกุล | **FAIL** · เก็บช่วง `50` และไม่เติมสกุลเงิน ยังขาด typed unresolved `MISSING_CURRENCY` | 16/16 | BLOCKED | BLOCKED |
| P13 | คำพูดอ้างถึง A | **FAIL** · ไม่มี frame `QUOTED` หรือ payer ที่ผูกกับ A งดยืนยันผลธุรกรรม | 21/21 | BLOCKED | BLOCKED |
| P14 | สมมติว่าจ่าย 50 บาท | **FAIL** · ไม่มี frame `HYPOTHETICAL` ที่รักษาผู้จ่าย จำนวน หรือหมวด งดยืนยันผลธุรกรรม | 15/15 | BLOCKED | BLOCKED |
| P15 | กริยา OOV | **FAIL** · พบช่วง `ซซซค่า` ใน diagnostics และไม่มี transaction/operation ที่เดาขึ้น แต่ไม่มี typed unresolved reason ของกริยา | 18/18 | BLOCKED | BLOCKED |

โครงสร้างที่อธิบายผลได้คือ lexical lattice แทนรูปตัวเลขและตัวอักษร Latin บางแบบเป็น `OPAQUE` ช่อง `quantity` ที่ Grammar ใช้รองรับการนับกับ classifier ส่วน `Frame` ไม่มี typed money, currency, transaction roles หรือ calendar anchor รายธุรกรรม Store เดิมมี key สำหรับ quantity และข้อมูลสนทนาบางชนิด และตัวตรวจ QuestionDescriptor มีรายการ predicate ตามชนิดคำถามที่กำหนดไว้ จึงขาดทั้ง record สำหรับ correction และ antecedent การเงินที่ตรวจสิทธิ์แล้ว. [Opaque token](../experiments/thai_pilot/lexicon.py#L55) · [Count slot](../experiments/thai_pilot/phrases.py#L161) · [Frame](../experiments/thai_pilot/model.py#L80) · [Store](../experiments/thai_pilot/structured_memory.py#L11) · [Question predicates](../thai_ai/conversation.py#L267)

## 4. Accuracy แยกตามชั้นและฟิลด์

| มาตรวัด | A · Thai-only | B/C |
| --- | --- | --- |
| Translation Accuracy / overhead | `N/A` เพราะเป็นทางตรง | `BLOCKED` · ไม่มีผลแปลจริง |
| Analyzer Accuracy | 0/13 ออกการตีความธุรกรรมพร้อมตรวจตามโจทย์ อีก 2 target รันได้แต่ context setup ติดข้อจำกัด | `BLOCKED` · ยังไม่มีอินพุตจากตัวแปลจริง |
| Shared Semantic Representation | ตรงครบ 0/13 ที่ทดสอบครบเงื่อนไข หรือส่งมอบตาม acceptance 0/15 เมื่อรวม 2 blocked | `BLOCKED` · ยังไม่มี output |
| End-to-End Accuracy | 0/13 ในขอบ Thai Input ถึง Semantic Representation หรือส่งมอบ 0/15 ไม่มี app-side stage ในการทดลอง | `BLOCKED` · ทั้ง 15 IDs ต่อเส้นทาง |
| Negation Preservation | 0/1 สำหรับ P03 cue/scope ที่ผูกกับ transaction ต้องเห็น Frame ที่เก็บค่าที่ถูกปฏิเสธ | `NOT_MEASURED` |
| Evidence Ownership / Source Provenance รายธุรกรรม | 0/13 ทั้งสองเกณฑ์ หรือ 0/15 เมื่อรวม blocked | `NOT_MEASURED` |
| Lexical evidence / no write | Lexeme 285/285 ตรวจ issuer และพิกัดได้ ไม่มี selected frame ทั้ง 15 target และไม่แก้ fact ใน 10 กรณีที่ตรวจ invariant รวม 2 Session targets | `NOT_MEASURED` |

ฟิลด์ที่มี denominator ใช้ข้อคาดหวังที่ตรึงใน fixture เท่านั้น ค่า `0` ด้านล่างหมายถึงไม่มีผลที่ตรง oracle ในช่องนั้น การงดตีความจึงแยกออกจากการคืนค่าผิด ไม่มีตัวหารสำหรับผลที่ขาด Context ทั้งหมดในบางช่อง เช่น `record_ref` และ `old_amount` ของ P08

| ฟิลด์ | A · ทดสอบตามเงื่อนไขได้ | A · นับทุก target ตาม oracle |
| --- | ---: | ---: |
| Intent | 0/5 | 0/7 |
| Operation | 0/6 | 0/8 |
| Transaction Type | 0/7 | 0/7 |
| **Amount** | **0/11** | **0/12** |
| Currency | 0/9 | 0/10 |
| Category | 0/11 | 0/12 |
| **Date / Time** | **0/7** | **0/8** |
| **Polarity** | **0/4** | **0/4** |
| **Semantic Roles** | **0/8** | **0/9** |
| Modality | 0/6 | 0/6 |
| Unresolved Information | 0/4 | 0/4 |
| Evidence Ownership | 0/13 | 0/15 |
| Source Provenance | 0/13 | 0/15 |

ผลระดับ cue ตามโจทย์เดิมคือ P10 คง `เมื่อวาน` เป็น TIME 1/1 และ P12 คงเลข `50` เป็น OPAQUE 1/1 คะแนนทั้งสองอยู่นอกตัวหารของ typed Date/Time และ Amount

## 5. Controlled Contrast Results

| คู่เทียบ | การเปลี่ยนที่ต้องจับ | ผลจริง A |
| --- | --- | --- |
| P01 → P03 | positive → negative ที่ transaction พร้อมยอดเดิม | **FAIL** · ทั้งคู่ไม่มี Frame P03 งดยืนยันผล |
| P01 → P04 → P05 | report, confirmation, requested amount | **FAIL** · ไม่มี Dialogue Act หรือ requested field ทั้งสาม |
| P06 ↔ P07 | สลับ payer/payee และคงยอด | **FAIL** · A/B ย้ายตำแหน่งใน RAW จริงแต่ยังอยู่ระดับ lexical |
| P09 ↔ P10 | ข้อความเดียวกันกับ antecedent ที่เผยแพร่, Reset และ failed flush | **BLOCKED** สำหรับ full contrast · P09 เปิด pending ไม่ได้ P10 ตรวจการเปลี่ยน generation และผล failed flush ได้ ไม่มีการผูก reference ทั้งสองทาง |
| P01 ↔ C01 | เพิ่มเวลา `12:30` และ timezone จาก evaluation context | **FAIL** · C01 คง `12:30` ที่ NFC `[13,18)` และไม่มี typed timestamp |
| P05 ↔ C02 | ฟิลด์คำถามจำนวนที่ชัดกับหัวข้อที่ยังไม่มี intent | **FAIL** · C02 เก็บส่วนที่อ่านได้ แต่ไม่มี typed `AMBIGUOUS_INTENT` หรือคำถามชี้แจงเฉพาะเจตนา |

C01/C02 ใช้เพิ่ม coverage นอกคู่หลัก B/C `BLOCKED` ทั้งคู่ แยกจากนี้ positive controls จากพฤติกรรมเดิมยืนยันว่า opt-in Session ผูก antecedent ของคำถามความสามารถเมื่อ `PUBLISHED` และระงับเมื่อ flush พลาด ตัวอย่าง assessment ที่มีคำปฏิเสธตรวจเจอ selected owner พร้อม lexical evidence ที่ย้อน RAW ได้ Controls เหล่านี้ตรวจว่าเครื่องมือเห็นหลักฐานเมื่อเส้นทางเดิมส่งออกจริง

## 6. Performance Results

**สภาพแวดล้อมที่วัด** MacBook Air `Mac16,12`, Apple M4 10 cores (4P/6E), RAM 16 GB, macOS `27.2.1` arm64, Python `3.14.8` และทรัพยากรจาก checkout เดียวกัน คำสั่ง `system_profiler SPHardwareDataType -detailLevel mini`, `sw_vers -productVersion`, `uname -sm`, `python3 -B --version` ยืนยันสภาพแวดล้อมในเครื่อง `sysctl` แบบรวมหลายค่าโดนจำกัด (`Exit 1`) จึงใช้ `system_profiler` (`Exit 0`) อ่าน hardware

รัน `python3 -B -m tests.task_023b_evaluation --benchmark` ได้ Exit `0` ใช้ `perf_counter_ns()` วัดเวลา และ process peak RSS จาก `resource.getrusage(RUSAGE_SELF).ru_maxrss` ซึ่งคืนหน่วย bytes บน Darwin รัน cold 7 fresh child processes กับ P01 วัด wall time จาก parent รวม interpreter, การอ่าน fixture, import, call แรกและการออกของ child ส่วนเวลาของ call แรกเริ่มหลังอ่าน fixture และรวม import กับ resource initialization Warm ใช้ process เดียว อุ่น 15 targets หนึ่งรอบแล้วหมุนลำดับ 20 รอบ วัด call โดยตัดขั้น scoring/report ออก เวลาของ standalone คือ API ที่รวม analyzer และ planner ตามโค้ดปัจจุบัน เวลา Session รวม setup, lifecycle และการส่งผลจำลอง P10 รวมทั้ง Reset และ failed flush

| เส้นทางที่วัด | จำนวน | Median (ms) | Min–Max (ms) | Peak RSS ที่สังเกต |
| --- | ---: | ---: | ---: | ---: |
| A · Cold process wall, P01 | 7 | 905.8517 | 903.3572–916.0918 | 105,725,952 B สูงสุดของ 7 child processes |
| A · Cold first Analyzer API call, P01 | 7 | 833.3834 | 830.7950–842.1800 | วัดรวมใน cold process ข้างต้น |
| A · Warm Analyzer API, standalone | 240 | 0.4476 | 0.2632–0.7925 | วัดรวมใน warm worker |
| A · Warm opt-in Session scenarios | 60 | 1.2261 | 0.9027–2.3918 | 106,151,936 B peak ของ worker ตลอดการวัด |
| B/C · Translation, Analyzer และ end-to-end | `BLOCKED` | `N/A` | `N/A` | `N/A` |

เวลา A วัดต้นทุนเส้นทางที่คืน `UNSUPPORTED` จากภาระงานนี้ ไม่ได้แยก Grammar อย่างเดียวจาก Planner และไม่ใช้ลบสองค่าเพื่อประมาณ translation overhead การเปิด process ใหม่ไม่ได้ล้าง OS file caches RSS รวม interpreter, fixtures และ resources ที่อยู่ใน process ไม่มีผลเปรียบเทียบประสิทธิภาพของสองทางแปลหรือการวัด Rust

## 7. Shared Contract, Rust และความเสี่ยง

- **Shared Semantic Contract** ใช้ intent/action, transaction type ตามมุมมองผู้ครองบัญชี, payer/payee แบบมีทิศ, จำนวนเงิน minor units กับ currency, date anchor/timezone, scoped polarity, modality, unresolved alternatives, evidence pointers และ operation ที่เป็นคำขอแยกจาก commit ที่ได้รับอนุญาต Corpus รอบนี้แสดงว่าความครบของ RAW/NFC และการมี lexical spans ประเมินแยกจาก semantic record ได้ ข้อกำหนดยังอยู่ในขั้น Proposed. [สัญญาเดิม](task-023-pybot-english-nlp-feasibility.md#6-proposed-shared-semantic-contract)
- **Rust feasibility** พิจารณา Language Adapter ที่รับ text + read-only context และคืน typed candidate/evidence ต่อภาษา โดยให้ semantic validation, ambiguity handling, state authority และ policy หลังการตีความอยู่ในขอบกลางเดียวกัน ใช้ Python เป็น reference ที่ตรวจ parity ของ typed values, checked minor units, date policy, ordered alternatives, source digest และพิกัด Unicode code points ครึ่งเปิด ทดสอบ conversion จาก Rust UTF-8 byte offsets และพิสูจน์ว่า serialized provenance ไม่ข้าม Session หรือออกสิทธิ์ publish/commit ได้เอง รอบนี้เป็น assessment จากขอบ API และเอกสาร Rust เดิม ไม่มี Rust build, codec, FFI หรือ parity result. [Cross-platform feasibility](../docs/cross-platform-feasibility.md#9-แผน-proof-of-concept-และ-benchmark) · [Snapshot authority](../docs/thai-pilot-snapshot-authority-contract.md#snapshot-authority)
- **Remaining risks** การแปลอาจเปลี่ยน scope, role และ currency/date ambiguity ก่อน Analyzer เห็นต้นฉบับ ยังไม่มีผล TH↔EN สำหรับสมมติฐานนี้ Corpus 15 คู่สมมติใช้ตรวจขอบโดเมนและไม่บอก generalization ภาษาไทย/อังกฤษ ข้อมูลนอกขอบนี้ต้องใช้ independent transfer และ held-out ที่ Owner ควบคุมแยก การอ้างอิงและ mutation กับ financial contexts ยังไม่มีผลพร้อมเงื่อนไขครบ Precision ภายใต้ load จริง, Linux, Windows, clean clone และ Human Evaluation ยัง `NOT_TESTED`
- **PyBot · `NEEDS_REVISION`** รอ snapshot ที่ Owner อนุญาตพร้อม revision และแหล่งที่มา เมื่อมีให้ตรวจเฉพาะ English Understanding, Grammar, Normalization และ Tests ตามขอบล่าสุด รอบนี้ยังไม่มี Source สำหรับยืนยัน License, Dependencies, Runtime Cost หรือความสามารถจริง จุดที่คุ้มตรวจจากงานอ้างอิงคือการแยก text views, clause cues และ answer shape ก่อนเลือกถ้อยคำ. [ข้อจำกัดของ TASK-023](task-023-pybot-english-nlp-feasibility.md#9-limitations-และ-unverified-claims)

## 8. Recommended Language Architecture

1. **Thai-only** ใช้ต่อเป็นฐานภาษาไทยและเป็น control ของการวิจัย ได้หลักฐานด้าน trace และต้นทุนของระบบเดิม ขอบธุรกรรมยังตกเกณฑ์ แม้ตอบได้เร็วเมื่ออุ่นแล้ว
2. **Translation bridge** ยังไม่ใช้เป็นทางหลักของ English input ทั้ง B/C ถูก block และยังไม่มีผลยืนยันการรักษาความหมาย การทดลองในอนาคตต้องวัด source→translated annotations, Analyzer บนข้อความแปล และ semantic end-to-end แยกกัน หาก polarity, amount, date, directed roles หรือ evidence ownership ไม่ผ่าน ให้ตัดทางนั้นออกก่อนพิจารณาความเร็ว
3. **English Analyzer ของโครงการ** ถ้า Owner ยืนยัน English input ให้พิจารณา direct rule-based Analyzer ขอบโดเมนเล็กเป็นทางศึกษาหลังตรวจรับ และใช้สัญญาความหมายเดียวกับไทย ความคุ้มค่ายังต้องเทียบกับทางแปลจริงที่มีสิทธิ์ใช้
4. **ระยะยาว** ตัวเลือกที่เหมาะนำไปตรวจต่อคือ Language Adapter แยกภาษาเหนือสัญญากลางที่ตรวจสอบได้ พร้อมการแยก State authority จาก language interpretation แนวนี้รักษาที่มาของข้อมูลได้ในเชิงออกแบบ การเลือกสถาปัตยกรรมสำหรับ Runtime ต้องรอผลเทียบด้วย oracle เดียวกันและหลักฐานด้านทรัพยากร

## 9. Verification และ Change Integrity

| คำสั่งที่รันจริง | Exit | ผล |
| --- | ---: | --- |
| `python3 -B -m tests.task_023b_evaluation --require-pass` | 1 | A ออกผล JSON ครบ 15/15 targets และ C01/C02, 0 semantic exact, 13 FAIL และ 2 BLOCKED ในคู่หลัก, contrasts เพิ่ม 2/2 FAIL |
| `python3 -B -m unittest -q tests.task_023b_evaluation tests.test_foundation tests.test_engine tests.test_linguistic_pipeline tests.test_thai_pilot_r22` | 0 | `Ran 33 tests in 0.789s`, `OK`, Pass 33, Fail 0, Error 0, Skip 0 สำหรับ evaluation controls และ suites เดิมในขอบที่ระบุ |
| `python3 -B -m tests.task_023b_evaluation --benchmark` | 0 | Cold 7, standalone warm 240, session warm 60 samples ตามตารางเวลา |
| `./.venv/bin/python -B -m pip --no-cache-dir check` | 0 | `No broken requirements found.` |
| `./.venv/bin/python -B -` ตรวจตัวอย่าง README และเรียก Pilot แบบ pipe | 0 | Python examples 3/3, Pilot standalone และ opt-in 2/2, `bash -n` 3/3 ใช้ venv เดิม |
| `python3 -B -` ตรวจเอกสารและ SHA-256 | 0 | UTF-8/fences 3 ไฟล์, ลิงก์ภายในและ anchors 453 จุด, Mermaid static 4 flowcharts / 82 edges, Python syntax ของ evaluation 2 ไฟล์, `Documentation issues: 0`, SHA-256 ไฟล์เดิม 378/378 ตรงกัน |

Full Suite `python3 -B -m scripts.run_tests` เป็น Owner Gate เพราะ discovery รวม `tests.test_development_runner` ซึ่งส่งคำสั่งบางส่วนไป `_git` ผลของ evaluation guard ใช้แยกความล้มเหลว semantic ออกจากการตรวจเครื่องมือ. [Runner](../scripts/run_tests.py#L20) · [เส้นทาง test ที่เรียก Git](../tests/test_development_runner.py#L27)

รอบแรกของ evaluation harness นับ P10 เป็น normalized date แม้ oracle เดิมกำหนดเพียงให้คง date cue และยังไม่นับ P11 ใน no-write controls ปรับการถอดเกณฑ์ให้ตรงตารางและ controls เดิม จากนั้นรันซ้ำ ผล semantic exact, สถานะรายกรณี และข้อจำกัดของ Runtime ตรงกับรอบแรก ตารางเวลามาจากการวัดซ้ำหลังแก้ตัวตรวจ

Architecture Diagram Review เทียบเส้นทาง Production accept → write/flush → published context และ Pilot TextView/Snapshot → Grammar → Arbitration / incomplete search → Planner กับซอร์ส การตรวจ Mermaid ใช้ไวยากรณ์และขอบของ flowchart แบบ static ส่วนการ render บน GitHub, fresh install และ Production interactive PTY ยัง `NOT_TESTED` ในรอบนี้

SHA-256 ของ manifest ที่เรียงพาธแล้วสร้างบรรทัด `digest` + ช่องว่างสองตัว + พาธ POSIX คั่นด้วย LF โดยไม่ใส่ LF ท้ายรายการ ใช้ `python3 -B -` เดินเฉพาะ workspace ข้าม `.git`, private metadata, venv, feedback, held-out, cache, symlinks และไฟล์ใหม่สามรายการ

| สิ่งที่ตรวจ | SHA-256 |
| --- | --- |
| 378 ไฟล์เดิม ก่อนและหลัง | `abfb50d8337202248100400af73a81b41cc703fe9e65e74abbe9bcefda6d3449` |
| รายงาน TASK-023 ต้นทาง | `1b713fef40021239f7d3db26529f3d106d7c0de004fef6ea173c60f427183337` |
| `tests/task_023b_fixture.py` | `4f6a88b5d73bd6ea3a818603c921b322fa660a0d39bc404860524783514aee34` |
| `tests/task_023b_evaluation.py` | `e8780d0ed2d4452ac7a1a5c4a15e3aeadcbf1c7a2cb7c52ec0aeb70203e1c620` |

## 10. Development History

TASK-023B · งานประเมินแบบ Non-frozen · Branch ยังไม่มีชื่อที่ Owner ยืนยัน ขอบอนุญาตรอบนี้เป็นการเพิ่ม fixture, evaluation และรายงาน จึงบันทึกสถานะรอบนี้ไว้ที่นี่ หลังส่งรายงานให้ Owner และ ChatGPT ตรวจรับ คงสถานะ `NEEDS_REVISION` สำหรับความพร้อมของโดเมนและการเปรียบเทียบครบสามแนวทาง Owner Commit/Push readiness, Remote CI และ Merge ยังไม่มีหลักฐาน
