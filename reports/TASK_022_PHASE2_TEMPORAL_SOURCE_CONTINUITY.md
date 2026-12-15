# TASK-022 Phase 2 · Semantic Source Continuity & Temporal Understanding

**OPEN · ตรวจซ้ำกับผู้ตรวจอิสระแล้ว รอ Owner ตรวจรับ**

CPython 3.14.8 · macOS arm64 · Experimental Pilot

## 1. Root cause และขอบสัญญา

| เส้นทาง | จุดที่พบ | ผล Phase 2 |
| --- | --- | --- |
| Direct Planner · R19 และ R31 | Frozen tests ส่ง typed Frame ที่สร้างเองโดยไม่มี SourceSelection. R19 มี 2 subtests และ R31 มี 1 method ที่คาดให้เรียบเรียงจาก fixture ดังกล่าว | Runtime คืน `ABSTAIN`, rejection `REQUIRED_CHECK_DENIED` พร้อม admission reason `MISSING_SOURCE_SELECTION`. Companion tests เรียกซ้ำด้วย exact Frame/Act และ Selection จาก Analysis จริงแล้วได้คำตอบตรงกับ Public Analyzer. Copied Frame ได้ `UNAUTHORIZED_FRAME_PROJECTION`. Frozen assertions คงเดิม |
| Public Runtime · คำบอกเวลา | `grammar._front` คืน temporal concept ให้ `_event`; ID ของ lexical cue กระจายอยู่ใน Frame evidence เท่านั้น. `realization._time_label` อาศัยรายการคำและตัดคำจาก NFC. Controlled snapshot ที่เพิ่ม TIME sense เดียวให้ «วันก่อนโน้น» ได้ PAST แล้ว แต่คำตอบก่อนแก้เหลือ «ก่อนหน้านี้» | `_event` ส่ง typed attachment ที่ผูก cue กับเหตุการณ์. Realizer ใช้ label ของ cue ที่ผ่าน Admission และคงขอบเวลาของ Frame |
| Public Runtime · แง่ลักษณะ | `_event` จับ «แล้ว» เป็น ASPECT และให้ `Frame.aspect=COMPLETED`. Plain SHARE บางกรณีตกสู่ generic Planner branch. «ฉันอ่านหนังสือแล้ว» เคยได้ «เข้าใจครับ เรื่องอ่านหนังสือที่เล่า» | ใช้ report realizer เดิมใน plain direct asserted activity ที่มี COMPLETED จาก producer. ได้ «เข้าใจครับ ที่เล่าคือคุณอ่านหนังสือแล้ว». ผ่าน READ, DRINK และ WRITE โดยคงกรรมที่ละไว้ |
| Candidate recapture | Exact issued path เพียงอย่างเดียวยังใช้เพิ่ม FUTURE/COMPLETED ให้ untimed Frame รวมถึง ONGOING, PRIOR, CONTINUING หรือ NOT_YET หรือเสนอ Frame/Relation ที่ดัดแปลงได้ | Admission เปรียบเทียบ exact path และ Frame/Act/Relation ที่ Grammar ผลิต. แตกต่างได้ `TEMPORAL_CLAIM_EVIDENCE_MISMATCH`; claim ใหม่บน path ที่ไม่มี producer ได้ `TEMPORAL_CLAIM_EVIDENCE_MISSING`. Capture ส่งเหตุปฏิเสธเข้า diagnostics |

จุดตั้งต้นของ audit ใน checkout คือ [Phase 1 Producer-Backed Fixture Ingress](TASK_022_PHASE1_PRODUCER_BACKED_FIXTURE_INGRESS.md), ซึ่งบันทึกผล Cross-subsystem replay และ exact IDs, [Cross-Subsystem attribution](POST_REPAIR_REGRESSION_ATTRIBUTION_AND_COMPATIBILITY_AUDIT.md), [R19 contract](../docs/thai-pilot-r19-contract.md), [R31 contract](../docs/thai-pilot-r31-contract.md), [Assessment proof contract](../docs/thai-pilot-independent-proof-contract.md) และ [Snapshot authority](../docs/thai-pilot-snapshot-authority-contract.md). ค้น checkout แล้วไม่พบไฟล์แยกชื่อ **Cross-Subsystem Root Cause Audit**. รอบนี้จึงตรวจจากหลักฐานดังกล่าวและรัน producer trace ใหม่. ข้อกำหนดปัจจุบันของ Owner เป็นเกณฑ์สำหรับ Direct Planner เมื่อผลที่ Frozen เคยคาดต่างจาก Guard ปัจจุบัน.

## 2. Behavioral Contract และ Semantic Architecture Changes

- **Reference time** TIME ที่ Grammar ใช้หน้า predicate เช่น «เมื่อวาน» หรือ «พรุ่งนี้» ส่ง `REFERENCE_TIME` และ `PAST/FUTURE/PRESENT` พร้อม Evidence เดิม. ตำแหน่งที่ตรวจคือก่อนหรือหลังประธานใน clause front. ค่าเป็นเวลาอ้างอิงเชิงสัมพัทธ์.
- **Event aspect** marker ที่ Grammar บริโภคส่ง `EVENT_ASPECT` พร้อมความหมายรายเหตุการณ์ เช่น «กำลัง» เป็น ONGOING และ «แล้ว» ท้ายกิจกรรมเป็น COMPLETED ตามชื่อ projection เดิม. ทั้งสองชนิดอยู่ร่วมกันได้ใน `Frame.temporal` และสัมพันธ์กับเหตุการณ์ของ Frame นั้น. R19 phase เช่น START/STOP/FINISH คงอยู่ใน `EventComposition.operators`; MANNER, DEGREE, FREQUENCY และ DURATION คงอยู่ใน modifiers.
- **Temporal relation** «แล้ว» ในคู่ที่ Grammar อ่านเป็น LINK ให้ `Relation(TEMPORAL)` พร้อม exact cue และเลข Act ต้นทาง–ปลายทาง. Planner รายงานลำดับใน clause chain ตาม Relation ที่คัดเลือก. งดเติมเวลาให้อีก clause จาก cue ของ clause แรก.
- **Proof และ publication** Grammar บันทึก reading ของ temporal claim ใน Analysis/Snapshot เดิม. Registration ตรวจ lexical identity, coverage และ claim ก่อนให้ CandidateValidation. SourceSelection ส่ง exact admitted owner ให้ Planner. Event ใช้ ordinary PublicationGrant. เส้นทาง SUPPORTED ต้องมี admitted owner เดียวและ Frame/Act/Relation ครบตามลำดับของ owner. การส่งสอง owner จากผล AMBIGUOUS เข้าเส้นทาง SUPPORTED ถูกปฏิเสธ. Assessment ยังใช้ selected B1 AssessmentProof และ S/R/B/C gate. Report path ทั่วไปเก็บ `frames[i].temporal[j]` และ clause chain ที่ใช้ TEMPORAL เก็บ `relations[i].evidence` ใน `Plan.basis`. ขอบ index คือ projected Frames และ Relations ที่ส่งให้ Planner.
- **Scope** ถ้าสองทางอ่านออกได้และเลือกไม่ได้ ให้คงทั้งสอง Candidate และถามชี้แจง. หากงบหมดให้ ABSTAIN. Quote และ hypothetical คง acknowledgment ตาม scope. การรายงาน COMPLETED ไม่เพิ่มข้อเท็จจริงใน Memory.
- **Contract preservation** เส้นทางที่มี `AssessmentProof` ใช้กติกาเดิม. Probe P2-08 ส่ง Proof ของ assessment และ temporal Frame ของ event จาก owner เดียวกันถึงคำตอบ. Basis ของ mixed acknowledgment ใช้ชุดรายการเดิมของ Grant และ B1. Phase นี้ไม่ได้เปลี่ยน admission policy ของ Independent Frame Acknowledgment หรือ Role-free Paragraph.

### Reference research และการตัดสินใจ

อ่าน `respond`, `_the_composer_would_hedge` และ `_the_floor_would_say_a_placeholder` ของ PyBot ที่ revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ผ่าน HTTPS. ซอร์สมี fallback ที่อาศัยผลการอ่านก่อนตอบและถามทางตอบเดิมก่อนแทนข้อความทั่วไป. นำหลักการให้คำตอบตามการตีความที่ตรวจแล้วมาประยุกต์กับ typed Thai Frames. ไม่มีการรันหรือคัดลอก PyBot. [PyBot pinned source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/the_shape_of_the_answer.py)

Meepoe อธิบายบทบาทของคำบอกเวลาในการตั้ง temporal frame และบทบาทของลำดับอนุประโยคในบทสนทนา. Gsell แยก domain ของ temporal modals จาก postverbal aspect ในภาษาไทย. ข้ออนุมานของโครงการคือให้ lexical class และตำแหน่งใน Grammar แยก reference time, event aspect และ inter-event order แล้วส่งตามเส้นทางเดิม. Phase นี้ใช้ชื่อ COMPLETED ตาม contract เดิมสำหรับรูปที่ทดสอบ คำนี้ไม่ได้รับรองว่ากิจกรรมทุกชนิดเสร็จสมบูรณ์ในโลกจริง. [Meepoe 2003](https://sealang.net/sala/archives/pdf8/meepoe2003establishing.pdf) · [Gsell 2016, abstract](https://www.benjamins.com/catalog/slcs.172.04gse)

การเพิ่มคำบน allowlist มีค่าแก้ไขต่ำแต่คงการอ่านข้อความซ้ำใน Realizer และยังตรวจที่มาของ claim ไม่ได้. การทำ calendar reasoning เพิ่มต้นทุนและเพิ่มสมมติฐานเรื่องวันอ้างอิง. การส่ง typed cue ผ่าน Frame ใช้ grammar, coverage และ grant เดิม อธิบายย้อนหลังได้โดยไม่เก็บข้อมูลผู้ใช้เพิ่มและไม่ต้องพึ่ง dependency.

## 3. Test-first, Positive / Negative Controls และ Public Runtime

| ชุด | ผล |
| --- | --- |
| RED รอบแรก | `python3 -B -m unittest tests.test_thai_pilot_temporal_source` · Exit 1, 8 methods, 13 failure records, 0 errors หลังแก้ test harness. RED ตรวจพบ typed evidence ที่ขาด, COMPLETED ที่หลุด, trace path ที่หาย และ resource cue ที่กลายเป็นข้อความ generic. สองความผิดพลาดของ harness ก่อนตรึง RED คืออ่านชื่อ internal attribute ผิด และใช้ API local supplement เพิ่ม closed-class TIME ซึ่งถูก policy ปฏิเสธ. A/B/A จึงใช้ in-memory project snapshot compiler แบบเดียวกับ bundled resources |
| RED เพิ่มเติม · unmarked time / detached capture | Exact issued READ ที่ไม่ระบุเวลา ยอมรับ future/completed ที่ fixture เปลี่ยนก่อนแก้ · 2 failures. Capture ไม่เก็บเหตุปฏิเสธ temporal claim ก่อนแก้ · 4 failures. ทั้งคู่ Exit 1 และตรึง expected ก่อนแก้ Runtime รอบนั้น |
| Independent review RED | 2 methods · 9 failures ก่อนแก้ unmarked aspect และ reordered/incomplete projection; 2 methods · 3 failures ก่อนแก้ competing-selection uplift และ causal aspect basis. ทั้งสองรอบ Exit 1. |
| GREEN | `python3 -B -m unittest tests.test_thai_pilot_temporal_source` · Exit 0, **13 PASS methods / 28 PASS subtests**. Public trace 38 กรณี Exit 0 และตรวจ identity ทุก owner ที่รับได้ |
| Transfer | TIME ใช้กับ FEEL, READ และ motion/phase activity; ก่อนและหลังประธาน. COMPLETED ใช้กับ READ, DRINK และ WRITE; มีทั้งคำบอกเวลาอ้างอิงร่วมกับ aspect และ aspect เดี่ยว. «แล้ว» สองหน้าที่เทียบจากคนละ lexical sense. MANNER กับ DURATION/FREQUENCY คงคนละชนิด. In-memory A/B/A คง Runtime และ compiler แล้วเพิ่ม TIME sense เดียวใน snapshot B |
| Controls | Detached/Copied Frame, copied cue, เปลี่ยน PAST เป็น FUTURE, สลับ cue ข้าม time/aspect, ลบทั้ง claim, copied relation, unmarked time/aspect, swapped or truncated sequence, conflicting selection, quote, budget cutoff, EVENT/PHASE ambiguity, ไม่เติมกรรม/เวลา และไม่เขียน Memory จาก ordinary report |
| Public Session | `step(new_session(...), "เขาดื่มน้ำแล้ว", ...)` · `PUBLISHED`; sink รับ «เข้าใจครับ ที่เล่าคือคนที่พูดถึงดื่มน้ำแล้ว» ตรงกับ Plan. Memory object เดิมและไม่มี proposal |

ตาม trace appendix ด้านล่าง ทุก owner ที่ผ่านถูกจับจาก SourceSelection ที่ Analyzer ส่งเข้า Planner จริง. ตรวจ `is` ของ Frame/Act/Relation กับ Grammar output, exact issued Lexemes, Coverage view, registered CandidateValidation กับ owner และ PublicationGrant กับ selected projection. Formatter spy ตรวจ Frame ที่เข้าเส้นทางรายงานที่ hook ครอบคลุม. สำหรับ ambiguity แสดง owner สองทางโดยไม่มี Grant; scoped acknowledgment อาจมี Grant จาก Frame admission แต่ตอบเพียงระดับ scope. ผล B1 แสดงเฉพาะกรณีที่มี assessment.

### Independent review และ follow-up

Fresh reviewer ตรวจรายงานกับ exact owner probes พบสามปัญหาด้าน authority และหนึ่งปัญหา trace. ก่อนแก้ การ recapture READ ที่ไม่ระบุ aspect รับค่า ONGOING, PRIOR, CONTINUING หรือ NOT_YET และสลับ Acts จากคู่ TEMPORAL ได้คำตอบกลับลำดับ. เมื่อขอ SUPPORTED จากสอง owner ของ AMBIGUOUS จะเผยแพร่ทางอ่านใดทางหนึ่งได้. CAUSE report กล่าว «อ่านหนังสือแล้ว» แต่ basis มีเฉพาะ reference time. Companion tests ตรึงผลแดงและผ่านหลังขยาย temporal claim check, ตรวจ projection แบบครบตามลำดับ และประกาศ aspect ใน causal report. P2-12 เก็บ proof paths ของ causal report จริง. ผู้ตรวจอิสระรันซ้ำแล้วทั้งสี่ reproductions ผ่านในขอบเดิม. Focused Exit 0 และ R19/R31 Exit 1 ด้วย Frozen failures เดิม 3 records.

## 4. Regression Results

รันก่อนและหลังด้วย CPython 3.14.8 จาก Repository Root โดยโหลด `tests/test_*.py` ด้วย `unittest` และ `TestResult` แบบบันทึก `(method|subtest, id, status)` ผ่าน `python3 -B`. ตัด `test_development_runner` เพราะเรียก Git ตาม source integrity และตัด companion tests ใหม่ออกจากการเทียบ. Guarded runner ปฏิเสธ subprocess; ทั้งสองรอบ Exit 1 โดยมี **891 PASS, 19 FAIL, 6 harness ERROR, 3 SKIP methods** และ **4,181 PASS, 41 FAIL, 6 harness ERROR, 9 SKIP subtests**. เมื่อจับคู่ lexicographic exact IDs ได้ 5,156 records ตรงกันและ byte-identical ทั้งสองรอบ. SHA-256 ของ JSON streams คือ `4f8dd5df4862343e59c6922a55c50b816f0597b542e61f9d9ed754823e19455b`. นับ harness ERROR เป็น **NOT_COMPARABLE** เพราะ child process ยังไม่รันใน guarded baseline; รัน 6 methods นี้แยกหลังแก้ ผล Exit 0, 6 methods และ 6 subtests ผ่าน. ผลแยกนี้ไม่เข้าตัวนับ NEW_REGRESSION.

| Scope | Methods PASS / FAIL / SKIP | Subtests PASS / FAIL / SKIP | NEW_REGRESSION |
| --- | ---: | ---: | ---: |
| R19 | 8 / 1 / 0 | 26 / 2 / 0 | 0 |
| R31 | 7 / 1 / 0 | 18 / 0 / 0 | 0 |
| R36 S1 | 37 / 2 / 3 | 202 / 7 / 0 | 0 |
| R36 S2 รวม Shared Partial | 127 / 13 / 0 | 768 / 26 / 0 | 0 |
| Shared Partial Ownership | 9 / 0 / 0 | 16 / 0 / 0 | 0 |
| HELP Admission และ Composition | 12 / 0 / 0 | 46 / 0 / 0 | 0 |
| Quantity / Project Graph | 67 / 0 / 0 | 142 / 0 / 0 | 0 |
| Thai Foundation | 31 / 1 / 0 | 171 / 4 / 9 | 0 |
| Public Conversation | 68 / 0 / 0 | 353 / 0 / 0 | 0 |
| Regression ทั้งหมดที่เทียบได้ | 891 / 19 / 3 | 4181 / 41 / 9 | 0 |

Source Integrity Suite, held-out และ Human Evaluation อยู่นอก result set นี้. Exact FAIL/SKIP และ excluded subprocess IDs อยู่ใน Appendix B. S1/S2 **Ambiguous Reading** และ **Three-frame Composition** ที่ต้องใช้ producer ซึ่งยังไม่มีตาม [Phase 1 audit](TASK_022_PHASE1_PRODUCER_BACKED_FIXTURE_INGRESS.md#ข้อจำกัด) คง **BLOCKED**. R19/R31 Direct Planner และความต่างของ frozen policy เปรียบเทียบกับ exact baseline เดิมได้.

## 5. Changed Files และ SHA-256

| ไฟล์ | SHA-256 หลังแก้ |
| --- | --- |
| [DESIGN.md](../DESIGN.md) | `174ff7e27f01215eeb47bca32dd75525201116ff11849263a704379059fcfcf0` |
| [README.md](../README.md) | `7e13c4b4c02c39bc6b7f7075fdabeb20e3796df1212b51f8540aa718235b4f44` |
| [experiments/thai_pilot/assessment_binding.py](../experiments/thai_pilot/assessment_binding.py) | `d4dddc3cab9b8c842c363244110abcf2875e3dd5b35f42d4f51d718e941de708` |
| [experiments/thai_pilot/evaluate.py](../experiments/thai_pilot/evaluate.py) | `04a77259f6d667cfaa754f0e718f4141bcc85c0fe8bf770c35abe4708a3c7e31` |
| [experiments/thai_pilot/features.py](../experiments/thai_pilot/features.py) | `f13737911200d47bcdd69a220e0555d58381f890507c2aba32dd32efed134d63` |
| [experiments/thai_pilot/grammar.py](../experiments/thai_pilot/grammar.py) | `6fec2acf5e44bbfe6e0bab391b80598cecaa613d5588771a6d4f0c4282f4a20f` |
| [experiments/thai_pilot/model.py](../experiments/thai_pilot/model.py) | `25daa8999a7cbd5134c2cb391dbbf5f7896369540802c7b00b00e87f5561bd79` |
| [experiments/thai_pilot/planner.py](../experiments/thai_pilot/planner.py) | `b65aea6857722556e9d84a6dba0256470ea951cbfcde97c849c0622230cfb5c6` |
| [experiments/thai_pilot/realization.py](../experiments/thai_pilot/realization.py) | `adc380e12c67fd2c49e025c832ba0d701439ce9b08f6e7408265d61143fad4ea` |
| [experiments/thai_pilot/source_binding.py](../experiments/thai_pilot/source_binding.py) | `3c436c632d579098952ea94f730113ba7857c25971de6eaa8109d8ac3a6a4edd` |
| [tests/test_thai_pilot_temporal_source.py](../tests/test_thai_pilot_temporal_source.py) | `6585af664d9a8e13a4cc816ebe59f5761d0089414627e3efc75531d3728ca238` |

ไฟล์รายงานนี้เพิ่มเป็นดัชนีหลักฐานของ Phase 2. Runtime inventory คงชุดเดิม. Frozen Expected Results, resource บนดิสก์ และ dependency pins คงเดิม.

## 6. Documentation Consistency และข้อจำกัด

- README และ DESIGN ชี้ไปยังรายงานนี้. ทวน entry points และทิศทาง Mermaid สำหรับ Grammar → Temporal Attachment → Frame/registration → Admission → Selection → exact Frame Grant → Planner/Realizer. ตรวจโครงสร้าง Flowchart, ชื่อ node, ลูกศร และ label ที่แก้ด้วยการเทียบ source และ static checks. Mermaid renderer และ GitHub visual rendering เป็น **NOT_TESTED** รอบนี้.
- `python3.14 --version` คืน `Python 3.14.8`. Python API examples ของ README ผ่าน รวม default period, opt-in CONTRAST และ Production engine greeting. สั่ง Pilot CLI ผ่าน `python3.14 -B -m experiments.thai_pilot` และ `--multi-turn` ด้วย piped input แล้วได้ output ตาม trace ทั้งคู่ Exit 0. `python3.14 -B -m pip check` Exit 0. `./.venv/bin/python` ใน checkout นี้เป็น symlink chain ไป interpreter Homebrew ที่ไม่มีอยู่ จึงใช้ interpreter 3.14.8 ที่มีอยู่. การติดตั้งใหม่และ Production Terminal แบบ TTY เป็น **NOT_TESTED**.
- การวิเคราะห์ tail-position reference time เช่น «เขาอ่านหนังสือเมื่อวาน» ยัง `UNSUPPORTED`. ไม่มีการเพิ่ม absolute date, timezone, การคำนวณช่วงปฏิทิน, ข้อกำหนด temporal scope ข้าม turn หรือการตีความ temporal cues นอก Event Grammar ที่ตรวจ. Legacy predicate routes บางเส้นทางยังใช้ time projection เดิม. Scope acknowledgment และคำถามทั่วไปบางแบบยังย่อเนื้อหาเวลา. รูป marker ซ้อนอย่าง «กำลังอ่านหนังสือแล้ว» ใช้การอ่าน ONGOING เดิมและไม่ถ่ายทอด suffix เป็น transition แยก. สถานะ aspect `NOT_YET` จาก compound NEG ยังใช้ polarity/aspect เดิม. `QUANTIFIED_PROGRESS` อยู่ใน legacy quantified composition. Negative probe ของผู้ตรวจอิสระพบว่า private recapture ของ READ ที่ใส่ค่านี้ผ่าน Admission และได้ generic acknowledgment โดยไม่มีข้อความยืนยัน aspect หรือ symbolic path เพิ่ม. พฤติกรรมที่ตรวจนี้อยู่นอก typed temporal gate รอบนี้. การอ่าน ASPECT/phase/frequency ขึ้นกับ construction และงบ.
- Owner Full Suite `python3 -B -m scripts.run_tests` ยังรอ Owner เนื่องจาก Development Runner เรียก Git. Clean checkout, Remote CI, Merge, Linux, Windows, Held-out และ Human Evaluation เป็น **NOT_TESTED**. TASK-022 ยัง OPEN. ขั้นถัดไปที่เสนอคือให้ Owner ตรวจผลอิสระและรัน Source Integrity / Full Suite ก่อนพิจารณา scope ถัดไป.

## Appendix A · Producer-backed temporal transfer

Frame tuple ในแต่ละแถวเรียง predicate / concept / actor / time / aspect / scope / modality / polarity. เลข owner เริ่มใหม่ราย Analysis. พิกัดเป็น half-open และข้อมูลทั้งหมดเป็น synthetic หรือ Frozen regression inputs. R19 ที่อยู่ใน appendix เน้นเวลา แง่ลักษณะ phase และ modifier. R31 ที่อยู่ใน appendix เน้น timed state/activity, absent TIME, scope และ partial focus. คำถามและ controls อื่นของทั้งสองรอบอยู่ในการรัน Regression.

#### R19-01 · ฉันกำลังวิ่งช้า

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/RUN/SPEAKER/∅/ONGOING/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `EVENT_ASPECT=ONGOING` `กำลัง/PROGRESSIVE:ONGOING` `s.063` NFC`(3, 8)`/RAW`(3, 8)` · `MANNER=SLOW@EVENT` `ช้า/MANNER:SLOW` `r19.slow.sense` NFC`(12, 15)`/RAW`(12, 15)` · `ASPECT=ONGOING` `กำลัง/PROGRESSIVE:ONGOING` `s.063` NFC`(3, 8)`/RAW`(3, 8)`
- `Plan.basis` `actor`, `time`, `object`, `direction`, `event`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคุณกำลังวิ่งช้า»

#### R19-02 · ฉันกำลังอ่านหนังสือเร็ว

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/READ/SPEAKER/∅/ONGOING/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `EVENT_ASPECT=ONGOING` `กำลัง/PROGRESSIVE:ONGOING` `s.063` NFC`(3, 8)`/RAW`(3, 8)` · `MANNER=FAST@EVENT` `เร็ว/MANNER:FAST` `r19.fast.sense` NFC`(19, 23)`/RAW`(19, 23)` · `ASPECT=ONGOING` `กำลัง/PROGRESSIVE:ONGOING` `s.063` NFC`(3, 8)`/RAW`(3, 8)`
- `Plan.basis` `actor`, `time`, `object`, `direction`, `event`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคุณกำลังอ่านหนังสือเร็ว»

#### R19-03 · ฉันกำลังทำงานช้า

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/WORK/SPEAKER/∅/ONGOING/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `EVENT_ASPECT=ONGOING` `กำลัง/PROGRESSIVE:ONGOING` `s.063` NFC`(3, 8)`/RAW`(3, 8)` · `MANNER=SLOW@EVENT` `ช้า/MANNER:SLOW` `r19.slow.sense` NFC`(13, 16)`/RAW`(13, 16)` · `ASPECT=ONGOING` `กำลัง/PROGRESSIVE:ONGOING` `s.063` NFC`(3, 8)`/RAW`(3, 8)`
- `Plan.basis` `actor`, `time`, `object`, `direction`, `event`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคุณกำลังทำงานช้า»

#### R19-04 · ฉันอ่านหนังสือเร็วมากทุกวัน

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/READ/SPEAKER/∅/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `MANNER=FAST@EVENT` `เร็ว/MANNER:FAST` `r19.fast.sense` NFC`(14, 18)`/RAW`(14, 18)` · `DEGREE=HIGH@EVENT` `มาก/DEGREE:HIGH` `s.069` NFC`(18, 21)`/RAW`(18, 21)` · `FREQUENCY=DAILY@EVENT` `ทุกวัน/FREQUENCY:DAILY` `r19.daily.sense` NFC`(21, 27)`/RAW`(21, 27)`
- `Plan.basis` `actor`, `time`, `object`, `direction`, `event`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคุณอ่านหนังสือเร็วมากทุกวัน»

#### R19-05 · ฉันทำงานช้าสองชั่วโมง

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/WORK/SPEAKER/∅/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `MANNER=SLOW@EVENT` `ช้า/MANNER:SLOW` `r19.slow.sense` NFC`(8, 11)`/RAW`(8, 11)` · `DURATION=TWO_HOURS@EVENT` `สองชั่วโมง/DURATION:TWO_HOURS` `r19.twohours.sense` NFC`(11, 21)`/RAW`(11, 21)`
- `Plan.basis` `actor`, `time`, `object`, `direction`, `event`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคุณทำงานช้าสองชั่วโมง»

#### R19-06 · เมื่อวานฉันไปวิ่งช้า

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/RUN/SPEAKER/PAST/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=PAST` `เมื่อวาน/TIME:PAST` `s.003` NFC`(0, 8)`/RAW`(0, 8)` · `MANNER=SLOW@EVENT` `ช้า/MANNER:SLOW` `r19.slow.sense` NFC`(17, 20)`/RAW`(17, 20)`
- `Plan.basis` `actor`, `time`, `object`, `direction`, `event`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือเมื่อวานคุณไปวิ่งช้า»

#### R19-07 · ฉันเริ่มทำงาน

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/WORK/SPEAKER/∅/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `PHASE=START` `เริ่ม/PHASE_PREFIX:START` `r19.start.sense` NFC`(3, 8)`/RAW`(3, 8)`
- `Plan.basis` `actor`, `time`, `object`, `direction`, `event`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคุณเริ่มทำงาน»

#### R19-08 · ฉันหยุดกินข้าว

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `EAT/EAT/SPEAKER/∅/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `PHASE=STOP` `หยุด/STOP:STOP` `s.106` NFC`(3, 7)`/RAW`(3, 7)`
- `Plan.basis` `actor`, `time`, `object`, `direction`, `event`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคุณหยุดกินข้าว»

#### R19-09 · ฉันอ่านหนังสือเสร็จ

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/READ/SPEAKER/∅/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `PHASE=FINISH` `เสร็จ/PHASE_SUFFIX:FINISH` `r19.finish.sense` NFC`(14, 19)`/RAW`(14, 19)`
- `Plan.basis` `actor`, `time`, `object`, `direction`, `event`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคุณอ่านหนังสือเสร็จ»

#### R19-10 · ฉันกำลังเริ่มเขียน

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/WRITE/SPEAKER/∅/ONGOING/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `EVENT_ASPECT=ONGOING` `กำลัง/PROGRESSIVE:ONGOING` `s.063` NFC`(3, 8)`/RAW`(3, 8)` · `ASPECT=ONGOING` `กำลัง/PROGRESSIVE:ONGOING` `s.063` NFC`(3, 8)`/RAW`(3, 8)` · `PHASE=START` `เริ่ม/PHASE_PREFIX:START` `r19.start.sense` NFC`(8, 13)`/RAW`(8, 13)`
- `Plan.basis` `actor`, `time`, `object`, `direction`, `event`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคุณกำลังเริ่มเขียน»

#### R19-11 · เขาพูดคุยบ่อย

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/CONVERSE/THIRD_PARTY/∅/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `FREQUENCY=OFTEN@EVENT` `บ่อย/FREQUENCY:OFTEN` `r19.often.sense` NFC`(9, 13)`/RAW`(9, 13)`
- `Plan.basis` `actor`, `time`, `object`, `direction`, `event`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคนที่พูดถึงพูดคุยบ่อย»

#### R19-12 · เขาเริ่มเขียนแล้วฉันหยุดอ่าน

- `SUPPORTED/ACKNOWLEDGE_COMPOSITE` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY / ACTIVITY` · CandidateValidation receipt · Grants 2.
  - Frame 0 `DO_ACTIVITY/WRITE/THIRD_PARTY/∅/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `PHASE=START` `เริ่ม/PHASE_PREFIX:START` `r19.start.sense` NFC`(3, 8)`/RAW`(3, 8)`
  - Frame 1 `DO_ACTIVITY/READ/SPEAKER/∅/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `PHASE=STOP` `หยุด/STOP:STOP` `s.106` NFC`(20, 24)`/RAW`(20, 24)`
  - Relation `TEMPORAL 0→1` · `แล้ว/LINK:TEMPORAL` `s.098` NFC`(13, 17)`/RAW`(13, 17)`.
- `Plan.basis` `actor`, `time`, `aspect`, `polarity`, `modality`, `degree`, `quantity`, `relations`, `relations[0].evidence`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคนที่พูดถึงเริ่มเขียน แล้วคุณหยุดอ่าน»

#### R19-13 · ฉันหยุดวิ่งสองชั่วโมง

- `AMBIGUOUS/CLARIFY_EVENT` · stage `ATTACHMENT` · selected indices `(0, 1)` · admitted owners 2.
- Owner 0 · Grammar `ACTIVITY / PHASE_ATTACHMENT` · CandidateValidation receipt · Grants 0.
  - Frame 0 `DO_ACTIVITY/RUN/SPEAKER/∅/∅/DIRECT/ASSERTED/POSITIVE` · `DURATION=TWO_HOURS@EVENT` `สองชั่วโมง/DURATION:TWO_HOURS` `r19.twohours.sense` NFC`(11, 21)`/RAW`(11, 21)` · `PHASE=STOP` `หยุด/STOP:STOP` `s.106` NFC`(3, 7)`/RAW`(3, 7)`
- Owner 1 · Grammar `ACTIVITY / PHASE_ATTACHMENT` · CandidateValidation receipt · Grants 0.
  - Frame 0 `DO_ACTIVITY/RUN/SPEAKER/∅/∅/DIRECT/ASSERTED/POSITIVE` · `DURATION=TWO_HOURS@PHASE` `สองชั่วโมง/DURATION:TWO_HOURS` `r19.twohours.sense` NFC`(11, 21)`/RAW`(11, 21)` · `PHASE=STOP` `หยุด/STOP:STOP` `s.106` NFC`(3, 7)`/RAW`(3, 7)`
- `Plan.basis` `competing event readings`.
- คำตอบ «ข้อความนี้อ่านเป็นกิจกรรมได้หลายแบบครับ ช่วยขยายความอีกนิดได้ไหมครับ?»

#### R19-14 · ฉันเริ่มอ่านช้า

- `AMBIGUOUS/CLARIFY_EVENT` · stage `ATTACHMENT` · selected indices `(0, 1)` · admitted owners 2.
- Owner 0 · Grammar `ACTIVITY / PHASE_ATTACHMENT` · CandidateValidation receipt · Grants 0.
  - Frame 0 `DO_ACTIVITY/READ/SPEAKER/∅/∅/DIRECT/ASSERTED/POSITIVE` · `MANNER=SLOW@EVENT` `ช้า/MANNER:SLOW` `r19.slow.sense` NFC`(12, 15)`/RAW`(12, 15)` · `PHASE=START` `เริ่ม/PHASE_PREFIX:START` `r19.start.sense` NFC`(3, 8)`/RAW`(3, 8)`
- Owner 1 · Grammar `ACTIVITY / PHASE_ATTACHMENT` · CandidateValidation receipt · Grants 0.
  - Frame 0 `DO_ACTIVITY/READ/SPEAKER/∅/∅/DIRECT/ASSERTED/POSITIVE` · `MANNER=SLOW@PHASE` `ช้า/MANNER:SLOW` `r19.slow.sense` NFC`(12, 15)`/RAW`(12, 15)` · `PHASE=START` `เริ่ม/PHASE_PREFIX:START` `r19.start.sense` NFC`(3, 8)`/RAW`(3, 8)`
- `Plan.basis` `competing event readings`.
- คำตอบ «ข้อความนี้อ่านเป็นกิจกรรมได้หลายแบบครับ ช่วยขยายความอีกนิดได้ไหมครับ?»

#### R31-01 · เมื่อวานเขาเหนื่อยมาก

- `SUPPORTED/ACKNOWLEDGE_STATE` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `AFFECT` · CandidateValidation receipt · Grants 1.
  - Frame 0 `FEEL/TIREDNESS/THIRD_PARTY/PAST/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=PAST` `เมื่อวาน/TIME:PAST` `s.003` NFC`(0, 8)`/RAW`(0, 8)`
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือเมื่อวานคนที่พูดถึงเหนื่อยมาก»

#### R31-02 · เมื่อวานคุณเหนื่อยมาก

- `SUPPORTED/ACKNOWLEDGE_STATE` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `AFFECT` · CandidateValidation receipt · Grants 1.
  - Frame 0 `FEEL/TIREDNESS/ADDRESSEE/PAST/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=PAST` `เมื่อวาน/TIME:PAST` `s.003` NFC`(0, 8)`/RAW`(0, 8)`
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือเมื่อวานผมเหนื่อยมาก»

#### R31-03 · เมื่อเช้าเขาไม่กังวลมาก

- `SUPPORTED/ACKNOWLEDGE_SCOPED` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `AFFECT` · CandidateValidation receipt · Grants 1.
  - Frame 0 `FEEL/WORRY/THIRD_PARTY/PAST/∅/DIRECT/ASSERTED/NEGATIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=PAST` `เมื่อเช้า/TIME:PAST` `s.004` NFC`(0, 9)`/RAW`(0, 9)`
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือเมื่อเช้าคนที่พูดถึงไม่กังวลมาก»

#### R31-04 · เขาคงเหนื่อยมาก

- `SUPPORTED/ACKNOWLEDGE_SCOPED` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `AFFECT` · CandidateValidation receipt · Grants 1.
  - Frame 0 `FEEL/TIREDNESS/THIRD_PARTY/∅/∅/DIRECT/POSSIBLE/POSITIVE` · exact Frame ถึง Report formatter · ไม่มี typed temporal cue ใน Frame.
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคนที่พูดถึงอาจเหนื่อยมาก»

#### R31-05 · เมื่อวานเขาดื่มน้ำ

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/DRINK/THIRD_PARTY/PAST/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=PAST` `เมื่อวาน/TIME:PAST` `s.003` NFC`(0, 8)`/RAW`(0, 8)`
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือเมื่อวานคนที่พูดถึงดื่มน้ำ»

#### R31-06 · เมื่อเช้าเขาอ่านหนังสือ

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/READ/THIRD_PARTY/PAST/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=PAST` `เมื่อเช้า/TIME:PAST` `s.004` NFC`(0, 9)`/RAW`(0, 9)`
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือเมื่อเช้าคนที่พูดถึงอ่านหนังสือ»

#### R31-07 · เมื่อวานผมอ่าน

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/READ/SPEAKER/PAST/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=PAST` `เมื่อวาน/TIME:PAST` `s.003` NFC`(0, 8)`/RAW`(0, 8)`
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือเมื่อวานคุณอ่าน»

#### R31-08 · พรุ่งนี้เขาจะไม่เหนื่อย

- `SUPPORTED/ACKNOWLEDGE_SCOPED` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `AFFECT` · CandidateValidation receipt · Grants 1.
  - Frame 0 `FEEL/TIREDNESS/THIRD_PARTY/FUTURE/∅/DIRECT/INTENDED/NEGATIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=FUTURE` `พรุ่งนี้/TIME:FUTURE` `s.005` NFC`(0, 8)`/RAW`(0, 8)`
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือพรุ่งนี้คนที่พูดถึงจะไม่เหนื่อย»

#### R31-09 · ผมไปร้านกาแฟมา. เมื่อวานเขาเหนื่อยมาก

- `PARTIAL/ACKNOWLEDGE_STATE` · stage `GRAPH` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `UNRESOLVED_NOMINAL_ARGUMENT / AFFECT` · CandidateValidation receipt · Grants 1.
  - Frame 0 `FEEL/TIREDNESS/THIRD_PARTY/PAST/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=PAST` `เมื่อวาน/TIME:PAST` `s.003` NFC`(16, 24)`/RAW`(16, 24)`
  - Relation `DISCOURSE_BOUNDARY 0→1` · `./PUNCTUATION:.` `∅` NFC`(14, 15)`/RAW`(14, 15)`.
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`, `frames[0].temporal[0]`, `independent clause`.
- คำตอบ «เข้าใจครับ ที่เล่าคือเมื่อวานคนที่พูดถึงเหนื่อยมาก»

#### R31-10 · วันนี้เหนื่อยมาก

- `SUPPORTED/ACKNOWLEDGE_AFFECT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `AFFECT` · CandidateValidation receipt · Grants 1.
  - Frame 0 `FEEL/TIREDNESS/∅/PRESENT/∅/DIRECT/ASSERTED/POSITIVE` · `REFERENCE_TIME=PRESENT` `วันนี้/TIME:PRESENT` `s.001` NFC`(0, 6)`/RAW`(0, 6)`
- `Plan.basis` `actor`, `concept`, `degree`, `polarity`, `modality`, `time`, `frames[0].temporal[0]`.
- คำตอบ «ฟังดูเหนื่อยมากนะครับ พักสักหน่อยก็ได้นะ»

#### R31-11 · เขาพูดว่า“เมื่อวานเขาเหนื่อยมาก”

- `SUPPORTED/ACKNOWLEDGE_SCOPED` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `REPORT / AFFECT` · CandidateValidation receipt · Grants 2.
  - Frame 0 `REPORT/SAY/THIRD_PARTY/∅/∅/DIRECT/ASSERTED/POSITIVE` · ไม่มี typed temporal cue ใน Frame.
  - Frame 1 `FEEL/TIREDNESS/THIRD_PARTY/PAST/∅/QUOTED/ASSERTED/POSITIVE` · `REFERENCE_TIME=PAST` `เมื่อวาน/TIME:PAST` `s.003` NFC`(10, 18)`/RAW`(10, 18)`
  - Relation `ELABORATION 0→1` · `พูดว่า/REPORT:SAY` `s.092` NFC`(3, 9)`/RAW`(3, 9)`.
- `Plan.basis` ว่าง.
- คำตอบ «เข้าใจครับ ข้อความนี้เล่าหรือยกสถานการณ์มาให้คุยกัน»

#### R31-12 · ถ้าพรุ่งนี้ต้องสอบคงเหนื่อยมาก

- `SUPPORTED/ACKNOWLEDGE_SCOPED` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY / AFFECT` · CandidateValidation receipt · Grants 2.
  - Frame 0 `DO_ACTIVITY/EXAM/∅/FUTURE/∅/HYPOTHETICAL/OBLIGATED/POSITIVE` · `REFERENCE_TIME=FUTURE` `พรุ่งนี้/TIME:FUTURE` `s.005` NFC`(3, 11)`/RAW`(3, 11)`
  - Frame 1 `FEEL/TIREDNESS/∅/∅/∅/HYPOTHETICAL/POSSIBLE/POSITIVE` · ไม่มี typed temporal cue ใน Frame.
  - Relation `CONDITION 0→1` · `ถ้า/CONDITION:HYPOTHETICAL` `s.090` NFC`(0, 3)`/RAW`(0, 3)`.
- `Plan.basis` ว่าง.
- คำตอบ «เข้าใจครับ ข้อความนี้เล่าหรือยกสถานการณ์มาให้คุยกัน»

#### P2-01 · พรุ่งนี้ฉันเริ่มเขียน

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/WRITE/SPEAKER/FUTURE/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=FUTURE` `พรุ่งนี้/TIME:FUTURE` `s.005` NFC`(0, 8)`/RAW`(0, 8)` · `PHASE=START` `เริ่ม/PHASE_PREFIX:START` `r19.start.sense` NFC`(11, 16)`/RAW`(11, 16)`
- `Plan.basis` `actor`, `time`, `object`, `direction`, `event`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือพรุ่งนี้คุณจะเริ่มเขียน»

#### P2-02 · เมื่อวานเขาอ่านหนังสือแล้ว

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/READ/THIRD_PARTY/PAST/COMPLETED/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=PAST` `เมื่อวาน/TIME:PAST` `s.003` NFC`(0, 8)`/RAW`(0, 8)` · `EVENT_ASPECT=COMPLETED` `แล้ว/ASPECT:COMPLETED` `s.066` NFC`(22, 26)`/RAW`(22, 26)`
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`, `frames[0].temporal[0]`, `frames[0].temporal[1]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือเมื่อวานคนที่พูดถึงอ่านหนังสือแล้ว»

#### P2-03 · ฉันอ่านหนังสือแล้ว

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/READ/SPEAKER/∅/COMPLETED/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `EVENT_ASPECT=COMPLETED` `แล้ว/ASPECT:COMPLETED` `s.066` NFC`(14, 18)`/RAW`(14, 18)`
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคุณอ่านหนังสือแล้ว»

#### P2-04 · เขาดื่มน้ำแล้ว

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/DRINK/THIRD_PARTY/∅/COMPLETED/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `EVENT_ASPECT=COMPLETED` `แล้ว/ASPECT:COMPLETED` `s.066` NFC`(10, 14)`/RAW`(10, 14)`
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคนที่พูดถึงดื่มน้ำแล้ว» · `PUBLISHED` และตรงกับ sink

#### P2-05 · ฉันเขียนแล้ว

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/WRITE/SPEAKER/∅/COMPLETED/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `EVENT_ASPECT=COMPLETED` `แล้ว/ASPECT:COMPLETED` `s.066` NFC`(8, 12)`/RAW`(8, 12)`
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือคุณเขียนแล้ว»

#### P2-06 · เมื่อวานเขาเริ่มเขียนแล้วพรุ่งนี้ฉันหยุดอ่าน

- `SUPPORTED/ACKNOWLEDGE_COMPOSITE` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY / ACTIVITY` · CandidateValidation receipt · Grants 2.
  - Frame 0 `DO_ACTIVITY/WRITE/THIRD_PARTY/PAST/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=PAST` `เมื่อวาน/TIME:PAST` `s.003` NFC`(0, 8)`/RAW`(0, 8)` · `PHASE=START` `เริ่ม/PHASE_PREFIX:START` `r19.start.sense` NFC`(11, 16)`/RAW`(11, 16)`
  - Frame 1 `DO_ACTIVITY/READ/SPEAKER/FUTURE/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=FUTURE` `พรุ่งนี้/TIME:FUTURE` `s.005` NFC`(25, 33)`/RAW`(25, 33)` · `PHASE=STOP` `หยุด/STOP:STOP` `s.106` NFC`(36, 40)`/RAW`(36, 40)`
  - Relation `TEMPORAL 0→1` · `แล้ว/LINK:TEMPORAL` `s.098` NFC`(21, 25)`/RAW`(21, 25)`.
- `Plan.basis` `actor`, `time`, `aspect`, `polarity`, `modality`, `degree`, `quantity`, `relations`, `relations[0].evidence`, `frames[0].temporal[0]`, `frames[1].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือเมื่อวานคนที่พูดถึงเริ่มเขียน แล้วพรุ่งนี้คุณจะหยุดอ่าน»

#### P2-07 · เมื่อวานฉันเริ่มอ่านช้า

- `AMBIGUOUS/CLARIFY_EVENT` · stage `ATTACHMENT` · selected indices `(0, 1)` · admitted owners 2.
- Owner 0 · Grammar `ACTIVITY / PHASE_ATTACHMENT` · CandidateValidation receipt · Grants 0.
  - Frame 0 `DO_ACTIVITY/READ/SPEAKER/PAST/∅/DIRECT/ASSERTED/POSITIVE` · `REFERENCE_TIME=PAST` `เมื่อวาน/TIME:PAST` `s.003` NFC`(0, 8)`/RAW`(0, 8)` · `MANNER=SLOW@EVENT` `ช้า/MANNER:SLOW` `r19.slow.sense` NFC`(20, 23)`/RAW`(20, 23)` · `PHASE=START` `เริ่ม/PHASE_PREFIX:START` `r19.start.sense` NFC`(11, 16)`/RAW`(11, 16)`
- Owner 1 · Grammar `ACTIVITY / PHASE_ATTACHMENT` · CandidateValidation receipt · Grants 0.
  - Frame 0 `DO_ACTIVITY/READ/SPEAKER/PAST/∅/DIRECT/ASSERTED/POSITIVE` · `REFERENCE_TIME=PAST` `เมื่อวาน/TIME:PAST` `s.003` NFC`(0, 8)`/RAW`(0, 8)` · `MANNER=SLOW@PHASE` `ช้า/MANNER:SLOW` `r19.slow.sense` NFC`(20, 23)`/RAW`(20, 23)` · `PHASE=START` `เริ่ม/PHASE_PREFIX:START` `r19.start.sense` NFC`(11, 16)`/RAW`(11, 16)`
- `Plan.basis` `competing event readings`.
- คำตอบ «ข้อความนี้อ่านเป็นกิจกรรมได้หลายแบบครับ ช่วยขยายความอีกนิดได้ไหมครับ?»

#### P2-08 · เขาดีแต่เมื่อวานฉันอ่านหนังสือแล้ว

- `SUPPORTED/ACKNOWLEDGE_INDEPENDENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `S1_QUALITY_ASSESSMENT / ACTIVITY` · CandidateValidation receipt · Grants 2.
  - Frame 0 `ATTRIBUTE/QUALITY/∅/∅/∅/DIRECT/ASSERTED/POSITIVE` · ไม่มี typed temporal cue ใน Frame.
  - Frame 1 `DO_ACTIVITY/READ/SPEAKER/PAST/COMPLETED/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=PAST` `เมื่อวาน/TIME:PAST` `s.003` NFC`(8, 16)`/RAW`(8, 16)` · `EVENT_ASPECT=COMPLETED` `แล้ว/ASPECT:COMPLETED` `s.066` NFC`(30, 34)`/RAW`(30, 34)`
  - Relation `CONTRAST 0→1` · `แต่/LINK:CONTRAST` `s.095` NFC`(5, 8)`/RAW`(5, 8)`.
  - Selected AssessmentProof และ Grant ใช้ owner/Frame เดียวกัน · B1 `ACCEPTED` · paths `owner.acts`, `assessment.attachment`, `frame.polarity`, `assessment.evidence_refs.subject`, `assessment.evidence_refs.quality`, `owner.relations`.
- `Plan.basis` `owner.acts`, `assessment.attachment`, `frame.polarity`, `assessment.evidence_refs.subject`, `assessment.evidence_refs.quality`, `owner.relations`, `candidate admission`, `exact frame projection`.
- คำตอบ «เข้าใจครับ คุณกำลังประเมินคนที่พูดถึงว่า«ดี» แต่ที่บอกคือเมื่อวานคุณอ่านหนังสือแล้ว»

#### P2-09 · เมื่อวานเขาอ่านหนังสือ

- `ABSTAIN/ABSTAIN` · stage `EXACT` · selected indices `()` · admitted owners 0.
- `Plan.basis` ว่าง.
- คำตอบ «ข้อความนี้มีทางอ่านมากเกินกว่าจะสรุปได้ ลองแบ่งเป็นช่วงสั้น ๆ ได้ไหมครับ?»

#### P2-10 · เขาอ่านหนังสือเมื่อวาน

- `UNSUPPORTED/UNSUPPORTED` · stage `GRAPH` · selected indices `()` · admitted owners 0.
- `Plan.basis` ว่าง.
- คำตอบ «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?»

#### P2-11 · เขาเมื่อเช้าอ่านหนังสือ

- `SUPPORTED/ACKNOWLEDGE_EVENT` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY` · CandidateValidation receipt · Grants 1.
  - Frame 0 `DO_ACTIVITY/READ/THIRD_PARTY/PAST/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=PAST` `เมื่อเช้า/TIME:PAST` `s.004` NFC`(3, 12)`/RAW`(3, 12)`
- `Plan.basis` `actor`, `time`, `concept`, `object`, `degree`, `polarity`, `modality`, `aspect`, `frames[0].temporal[0]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือเมื่อเช้าคนที่พูดถึงอ่านหนังสือ»

#### P2-12 · เมื่อวานเขาอ่านหนังสือแล้วเพราะเขาเหนื่อย

- `SUPPORTED/ACKNOWLEDGE_CAUSE` · stage `EXACT` · selected indices `(0,)` · admitted owners 1.
- Owner 0 · Grammar `ACTIVITY / AFFECT` · CandidateValidation receipt · Grants 2.
  - Frame 0 `DO_ACTIVITY/READ/THIRD_PARTY/PAST/COMPLETED/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · `REFERENCE_TIME=PAST` `เมื่อวาน/TIME:PAST` `s.003` NFC`(0, 8)`/RAW`(0, 8)` · `EVENT_ASPECT=COMPLETED` `แล้ว/ASPECT:COMPLETED` `s.066` NFC`(22, 26)`/RAW`(22, 26)`
  - Frame 1 `FEEL/TIREDNESS/THIRD_PARTY/∅/∅/DIRECT/ASSERTED/POSITIVE` · exact Frame ถึง Report formatter · ไม่มี typed temporal cue ใน Frame.
  - Relation `CAUSE 1→0` · `เพราะ/LINK:CAUSE` `s.097` NFC`(26, 31)`/RAW`(26, 31)`.
- `Plan.basis` `relations`, `scope`, `actor`, `time`, `aspect`, `polarity`, `direction`, `frames[0].temporal[0]`, `frames[0].temporal[1]`.
- คำตอบ «เข้าใจครับ ที่เล่าคือเมื่อวานคนที่พูดถึงอ่านหนังสือแล้ว เพราะคนที่พูดถึงเหนื่อย»

## Appendix B · Exact Regression IDs ที่ไม่ PASS ใน guarded replay

### Exact IDs · method

- `tests.test_baseline_json.BaselineCliTests.test_invalid_input_does_not_create_report` · `HARNESS_NOT_TESTED`
- `tests.test_baseline_json.BaselineCliTests.test_invalid_input_preserves_existing_report` · `HARNESS_NOT_TESTED`
- `tests.test_baseline_json.BaselineCliTests.test_valid_input_writes_report_matching_stdout` · `HARNESS_NOT_TESTED`
- `tests.test_owner_human_evaluation_r2.OwnerHarnessTests.test_entry_point_and_all_tracks_without_persistent_output` · `HARNESS_NOT_TESTED`
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination` · `FAIL`
- `tests.test_thai_pilot_independent_proof.IndependentProofTests.test_ips_f01_native_role_free_paragraphs_are_independent` · `FAIL`
- `tests.test_thai_pilot_r10.R10Tests.test_cli_default_and_toggles` · `HARNESS_NOT_TESTED`
- `tests.test_thai_pilot_r12.R12Tests.test_cli_import_and_local_supplement` · `HARNESS_NOT_TESTED`
- `tests.test_thai_pilot_r19.CompositionalEventTests.test_independent_planner_representation` · `FAIL`
- `tests.test_thai_pilot_r31.FoundationR31Tests.test_planner_alone_uses_typed_frame` · `FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders` · `FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries` · `FAIL`
- `tests.test_thai_pilot_r36_s1.SerializationMatrix.test_s01_legacy_json_to_typed_frame` · `SKIP`
- `tests.test_thai_pilot_r36_s1.SerializationMatrix.test_s02_typed_assessment_preserves_scope_and_optional_nulls` · `SKIP`
- `tests.test_thai_pilot_r36_s1.SerializationMatrix.test_s03_invalid_schema_scope_and_evidence_ownership_are_rejected` · `SKIP`
- `tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_g01_public_nested_assessment_keeps_scope_under_real_path_reordering` · `FAIL`
- `tests.test_thai_pilot_r36_s2_evidence_repair.EvidenceRepairTests.test_multi_frame_abstention_keeps_admissions_and_analysis_verdict` · `FAIL`
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous` · `FAIL`
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_multi_frame_regression_keeps_per_frame_proof_and_abstains` · `FAIL`
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_visible_endpoint_acts_do_not_replace_required_relation_proof` · `FAIL`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_b01_boundary_and_grounded_link` · `FAIL`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h02_equal_meanings_and_distinct_polarities` · `FAIL`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_i02_search_budget_and_path_permutation` · `FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened` · `FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_shared_independent_focus_keeps_each_owner_and_unknown_fragment` · `FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies` · `FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_accepts_same_clause_control` · `FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_partial_evidence_stays_inside_its_clause` · `FAIL`

### Exact IDs · subtest

- `tests.test_baseline_json.BaselineCliTests.test_invalid_input_does_not_create_report (case='duplicate')` · `HARNESS_NOT_TESTED`
- `tests.test_baseline_json.BaselineCliTests.test_invalid_input_does_not_create_report (case='nan')` · `HARNESS_NOT_TESTED`
- `tests.test_baseline_json.BaselineCliTests.test_invalid_input_does_not_create_report (case='syntax')` · `HARNESS_NOT_TESTED`
- `tests.test_baseline_json.BaselineCliTests.test_invalid_input_preserves_existing_report (case='duplicate')` · `HARNESS_NOT_TESTED`
- `tests.test_baseline_json.BaselineCliTests.test_invalid_input_preserves_existing_report (case='nan')` · `HARNESS_NOT_TESTED`
- `tests.test_baseline_json.BaselineCliTests.test_invalid_input_preserves_existing_report (case='syntax')` · `HARNESS_NOT_TESTED`
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='modality', invalid_first=False)` · `FAIL`
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='modality', invalid_first=True)` · `FAIL`
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='scope', invalid_first=False)` · `FAIL`
- `tests.test_thai_pilot_foundation_integrity.FoundationIntegrityTests.test_fgi_a01_ineligible_legacy_endpoint_cannot_compete_in_typed_coordination (text='คุณไม่ดีนะ. ฉันเป็นนักศึกษา', field='scope', invalid_first=True)` · `FAIL`
- `tests.test_thai_pilot_independent_proof.IndependentProofTests.test_ips_f01_native_role_free_paragraphs_are_independent (text='ฬฬฬ.\r\n\r\nฉันไม่ดี')` · `FAIL`
- `tests.test_thai_pilot_independent_proof.IndependentProofTests.test_ips_f01_native_role_free_paragraphs_are_independent (text='เขาไม่ดี.\n\nซซซ')` · `FAIL`
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b01_historical_reference_isolation (arm='authenticated historical execution')` · `SKIP`
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='accepted without witness')` · `SKIP`
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='duplicate key')` · `SKIP`
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='exported authority')` · `SKIP`
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='invalid UTF-8')` · `SKIP`
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='proposed codec round trip')` · `SKIP`
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='unknown schema')` · `SKIP`
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b02_diagnostic_round_trip_does_not_rehydrate_authority (provenance='SYNTHETIC_TYPED_FIXTURE', arm='unknown state')` · `SKIP`
- `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests.test_b18_frozen_coordinate_witness_and_normative_f02_denial (arm='historical reference lane')` · `SKIP`
- `tests.test_thai_pilot_r19.CompositionalEventTests.test_independent_planner_representation (changes={'actor': 'THIRD_PARTY', 'time': 'FUTURE'})` · `FAIL`
- `tests.test_thai_pilot_r19.CompositionalEventTests.test_independent_planner_representation (changes={})` · `FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders (id='A01', role=False, reverse=False)` · `FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders (id='A01', role=False, reverse=True)` · `FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders (id='A01', role=True, reverse=False)` · `FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_a01_s1_conflicts_survive_both_candidate_orders (id='A01', role=True, reverse=True)` · `FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries (id='P02', case='A01', sink='complete')` · `FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries (id='P02', case='A01', sink='flush_error')` · `FAIL`
- `tests.test_thai_pilot_r36_s1.ArbitrationAndPublication.test_p02_ambiguous_plan_keeps_publication_and_memory_boundaries (id='P02', case='A01', sink='short')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_g01_public_nested_assessment_keeps_scope_under_real_path_reordering (cue='.', route='public')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_cache_nested.CacheNestedGrammarTests.test_gcx_g01_public_nested_assessment_keeps_scope_under_real_path_reordering (cue='.', route='reversed lattice traversal')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous (reversed=False, distinct=True)` · `FAIL`
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_equivalent_registered_owners_keep_own_evidence_and_distinct_claims_stay_ambiguous (reversed=True, distinct=True)` · `FAIL`
- `tests.test_thai_pilot_r36_s2_final_integrity.FinalEvidenceIntegrityTests.test_visible_endpoint_acts_do_not_replace_required_relation_proof (fault='complete')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_b01_boundary_and_grounded_link (route='public', text='เขาไม่ดี. ผมเป็นครู')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h02_equal_meanings_and_distinct_polarities (readings='opposite', first='NEGATIVE')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_h02_equal_meanings_and_distinct_polarities (readings='opposite', first='POSITIVE')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_i02_search_budget_and_path_permutation (first='NEG', max_paths=2)` · `FAIL`
- `tests.test_thai_pilot_r36_s2_grammar_composition.GrammarCompositionTests.test_gc_i02_search_budget_and_path_permutation (first='QUALITY', max_paths=2)` · `FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='all')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='foreign equal-value frame')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='one removed')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='one untyped')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.MultiFrameIntegrityTests.test_multiple_frames_require_each_typed_owner_record_even_if_projection_is_shortened (size=3, fault='reordered')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_shared_independent_focus_keeps_each_owner_and_unknown_fragment (reversed=False)` · `FAIL`
- `tests.test_thai_pilot_r36_s2_partial_multiframe.PartialAdmissionTests.test_shared_independent_focus_keeps_each_owner_and_unknown_fragment (reversed=True)` · `FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='clause-quality', reverse=False, check='PA')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='clause-quality', reverse=False, check='alternatives')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='clause-quality', reverse=True, check='PA')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='clause-quality', reverse=True, check='alternatives')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='role-quality vs role-predicate', reverse=False, check='PA')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='role-quality vs role-predicate', reverse=False, check='alternatives')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='role-quality vs role-predicate', reverse=True, check='PA')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_m07_keeps_two_owned_readings_and_clarifies (construction='role-quality vs role-predicate', reverse=True, check='alternatives')` · `FAIL`
- `tests.test_thai_pilot_r36_s2_phase1.CandidateOwnershipTests.test_s2_n06_partial_evidence_stays_inside_its_clause (unknown_scope='independent fragment')` · `FAIL`
