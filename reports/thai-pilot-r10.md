# TASK-022-R10 · Cross-boundary Spelling Robustness

## Fresh exploratory รอบแรก

ตรึงหลัง Pilot resource SHA-256 `d66bc113e52fb84b9667a725d2b0cc1a43768ce219c8c9c06085de0e566ee91e` ข้อความสมมติชุดนี้ใช้วินิจฉัยผลภายหลัง

<!-- r10-fresh-start -->
| ID | ข้อความ | Semantic expectation | Gold edit |
| --- | --- | --- | --- |
| F01 | «พรุ่งนี้คุณทำอะไรอได้คะ» | CAPABILITY/ADDRESSEE/FUTURE/QUESTIONED | อะไรอได้→อะไรได้ |
| F02 | «เมื่อเช้าเขากินนอาหารมา» | EAT/อาหาร/THIRD_PARTY/PAST/PRIOR | กินนอาหาร→กินอาหาร |
| F03 | «ฉันทอาหารแล้ว» | COOK/SPEAKER/COMPLETED | ทอาหาร→ทำอาหาร |
| F04 | «ฉันกิน้ำมา» | EAT/น้ำ/SPEAKER/PRIOR | กิน้ำ→กินน้ำ |
| F05 | «ฉันอ่าขน่าวแล้ว» | READ/ข่าว/SPEAKER/COMPLETED | อ่าขน่าว→อ่านข่าว |
| F06 | «วันนี้คุณท้ออมาก» | DISCOURAGEMENT/ADDRESSEE/PRESENT/HIGH พร้อมอ่านการลากเสียงเป็นไปได้ | คงรูป expressive |
| F07 | «เมื่อวานแม่ไม่เหนื่อยหรือป่าวนะ» | TIREDNESS/THIRD_PARTY/PAST/NEGATIVE/CONFIRM | คงรูป |
| F08 | «เขาอ่านหนั งสือไหม» | READ/หนังสือ/THIRD_PARTY/CONFIRM | หนั งสือ→หนังสือ |
| F09 | «เธออ่านข่าวรึป่าว» | คง referent ที่ยังไม่รู้จัก หรืองดสรุป | คงรูป |
| F10 | «คุณอ่านข่าวหรือหนังสือ» | งดสรุปเป็นข้อความบอกเล่าเมื่อยังไม่รองรับคำถามทางเลือก | คงรูป |
| F11 | «ผมชื่อทอาหาร» | คงชื่อ opaque และไม่สร้างกิจกรรม | คงรูป |
| F12 | «วันนี้คุณเดินทางจได้» | งดสร้างความสามารถจากคำไม่รู้จัก | คงรูป |
| F13 | «เมื่อวานฉันอ่านนข่าวและวันนี้เขากินนขนม» | READ/ข่าว/SPEAKER/PAST และ EAT/ขนม/THIRD_PARTY/PRESENT | อ่านนข่าว→อ่านข่าว และกินนขนม→กินขนม |
| F14 | «คุณไม่อ่านข่าวรึป่าว» | READ/ข่าว/ADDRESSEE/NEGATIVE/CONFIRM | คงรูป |
<!-- r10-fresh-end -->

## Fresh exploratory หลังตรึงรอบสุดท้าย

Pilot resource SHA-256 `245562ce3f1510da42199f4772929f5b39aa294c8c03690756cbeccb7e461e8a` ชุดแรกนำมารันซ้ำหลังแก้ guard ของ expressive forms ส่วนชุดนี้ตรึงก่อนรันรอบใหม่

<!-- r10-final-start -->
| ID | ข้อความ | Semantic expectation | Gold edit |
| --- | --- | --- | --- |
| F15 | «ถ้าเขาไม่กินนข้าวเขาจะพัก» | EAT/ข้าว/NEGATIVE และ REST/INTENDED ภายใต้ CONDITION | กินนข้าว→กินข้าว |
| F16 | «ฉันเบื่ออมมาก» | BOREDOM/SPEAKER/HIGH พร้อม expressive form | เบื่ออมมาก→เบื่ออมาก |
| F17 | «เมื่อเช้าแม่อ่านข่าวหรือไม่» | REQUEST_CONFIRM หรือ unsupported โดยไม่ยืนยันเป็น statement | คงรูป |
| F18 | «คุณกินำไหม» | งดสรุปถ้ากู้กรรม «น้ำ» ที่ขาดหลายอักขระไม่ได้ | คงรูปจนมีหลักฐาน |
| F19 | «เขาไม่ได้ทำไรอได้» | งดสรุปเมื่อ WH ในขอบปฏิเสธยังแยกไม่ได้ | คงรูปจนมีหลักฐาน |
<!-- r10-final-end -->

## Controlled reproduction และต้นเหตุ

คำสั่ง `python3 -B -m experiments.thai_pilot` ของ R9 รับห้าข้อความสมมติชุดเดียวกันจาก pipe และ PTY ได้ JSON ตรงกัน 5/5 ทั้งสองช่องทาง Exit 0. Direct API และการเรียก lexer/grammar ให้ผลดังนี้

| Input | RAW/NFC และขอบคำ | R9 grammar / spelling | R10 |
| --- | --- | --- | --- |
| «สวัสดี» | RAW = NFC | SUPPORTED · GREET · SOCIAL_GREETING | SUPPORTED · «สวัสดีครับ» |
| «ทำไรได้» | RAW = NFC · ทำ [0,2), ไร [2,4), ได้ [4,7) | ทาง WH + ABILITY ผ่าน, NOUN/MITE ไม่ผ่าน · DO_ACTIVITY, QUESTIONED, ability=True, actor=None | Frame เดิมและ Planner ขอให้ระบุว่าเป็นความสามารถของใคร |
| «ทำไรอได้» | RAW = NFC · ทำ [0,2), ไร [2,4), อ [4,5), ได้ [5,8) | ทั้งทาง WH และ NOUN ไม่ผ่าน grammar, ไม่มี spelling candidate, UNSUPPORTED | SUPPORTED · BOUNDARY DELETE `อ` U+0E2D [4,5), คง WH และ ABILITY |
| «คุณทำไรได้» | มี ADDRESSEE ที่อ่านได้ตรงตัว | CAPABILITY / REQUEST_INFO / QUESTIONED | คง frame และคำตอบด้านความสามารถ |
| «เขาเหงาหรือป่าว» | คง RAW/NFC ทั้งสองรุ่น | PARTIAL · STATE/ASSERTED, ท้ายอยู่ใน UNKNOWN | SUPPORTED · CONFIRM/QUESTIONED · THIRD_PARTY · CASUAL polar variant |

R9 `interactive.run` ส่งบรรทัดหลังตัด CR/LF เข้าสู่ `analyze` ส่วน normalization เก็บ RAW และสร้าง NFC โดยไม่เติม `อ`. R9 spelling window ครอบคลุม UNKNOWN/ADVICE กับช่องว่าง และต้องสอดคล้องกับ canonical word เดียว อักขระเดี่ยวระหว่าง WH กับ ABILITY จึงเข้าเงื่อนไขไม่ได้ Grammar ใช้ WH แล้วคาด cue ในช่องถัดไป และไม่ข้าม UNKNOWN ที่กั้นอยู่ การทดสอบควบคุมยืนยันเส้นทางเมื่อได้รับ RAW แต่ไม่มีหลักฐานที่มาของอักขระในการทดลองของ Owner

## Research และกลไก

Thai morphological analysis ระบุว่าการแบ่งคำและ POS แข่งกันเมื่อไม่มีตัวคั่น งาน NECTEC ลดบริเวณที่ค้นก่อนสร้าง candidate ใน Thai OCR โดยมี distribution ของ error ต่างจากการพิมพ์ R10 จึงใช้บริเวณที่ตัดกับ UNKNOWN และข้อจำกัดทางไวยากรณ์จากคลังของโครงการเอง การค้นทุก substring หรือยอมลบอักขระทั่วไปจะเพิ่มทางอ่านที่อาจทิ้งสารจริง [Thai morphological analysis](https://aclanthology.org/W97-0126/) · [Thai OCR correction](https://aclanthology.org/C98-2133/) · [ThaiEditBench](https://aclanthology.org/2026.aacl-short.17/)

PyBot revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` แก้ glued question openers, แยก run ที่ติดกัน และรวมรูปเว้นวรรคผิดเฉพาะที่รู้จัก ก่อนอ่าน clause focus. การอ่านซอร์สแบบ static พบกลไกภาษาอังกฤษที่ใช้คำถัดไปและคลังคำช่วยจำกัดทางเลือก R10 ใช้หลัก corroboration นี้กับ candidate paths บน NFC ของโครงการและไม่ import ทรัพยากรของ PyBot [Glued question opener](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L4684) · [Unspaced run](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L4802) · [Clause focus](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L6155)

- **อักษรเกิน** พิจารณาหนึ่ง Thai consonant ระหว่าง WH กับ ABILITY/ADVICE ที่ติดกัน โดย grammar ต้องรับบทบาท WH จริง ส่วนกริยากับกรรมที่รับได้หรือ affect กับ degree ใช้หลักอักขระซ้ำตรง seam สำหรับ affect ถ้าซ้ำท้ายคำที่ใช้เน้นเสียงได้ให้เก็บ expressive exact path ก่อน
- **อักษรตกและสลับ** จัดดัชนีคู่กริยา–กรรมจากตาราง valency เดิม รองรับหนึ่งอักขระตกที่ปลายกริยาหรือหัวกรรม และการสลับคู่ที่คร่อม seam เมื่อหน้าต่างแตะ UNKNOWN และไม่กลืน recognized entry อื่น การแบ่งคำใหม่เกิดพร้อมการสร้าง lexical pair บนช่วงจริง ส่วนการเว้นผิดภายในคำยังใช้ R9 การซ่อมหลายตำแหน่งรองรับในหลายขอบหรือหลายคำต่อ Turn
- **ความหมายและหลักฐาน** exact reading มีสิทธิ์ก่อน ผลผ่าน repair ต้องประกอบ grammar เต็ม ไม่มีสิทธิ์ผูก Turn เดิม. BOUNDARY proposal เก็บคู่คำที่รองรับ, source ของทั้งสอง entries, edit และ RAW/NFC evidence. เมื่อความหมายและข้อความที่ประกอบกลับตรงกัน ใช้ trace ที่สั้นที่สุดและหลักฐานใกล้ตำแหน่งที่สุดสำหรับ edit เดียวกัน เก็บตัวเลือกอื่นไว้. ถ้า grammar ให้หลายความหมายคงส่วนร่วมและถามชี้แจง
- **คำถาม** เพิ่ม aliases «หรือป่าว», «รึเปล่า», «รึป่าว» ใน POLAR ที่ใช้ท้าย clause และเก็บ «หรือ»/«รึ» เป็นสัญญาณทางเลือกที่ยังไม่ครบเพื่อป้องกันการทิ้งส่วนท้ายแล้วตีความเป็นข้อความบอก. งานวากยสัมพันธ์แยกคำถาม polar จากหน้าที่อื่นของคำเชื่อม แบบ formal «หรือไม่» และคำถามเลือก A/B ยังเป็นขอบที่งดสรุปในชุดนี้ [Thai yes–no questions](https://theses.newcastle.ac.uk/jspui/handle/10443/1700) · [Question particles](https://kar.kent.ac.uk/80123/)

## Test-first และผล Fresh

`python3 -B -m unittest tests.test_thai_pilot_r10` เริ่ม RED 6 methods, 19 failures, 5 errors, Exit 1. Oracle เริ่มต้นพิมพ์ span ของ «เขากินอะไรจได้» ผิดและใช้อักษรสลับในคำ «หนังสือ» แทนการสลับคร่อมคำ แก้ตาม Unicode code points เพื่อทดสอบชนิด edit ที่ระบุ. รอบกลางพบ trace ภายในคำสองจุดพันกันกับการสลับจุดเดียว และกรณี lost noun onset ที่ได้ความหมายจากสอง edits จึงเพิ่ม test ก่อนใช้ provenance arbitration สำหรับ reconstruction เดียวกัน. GREEN R7–R10 รวม 39/39 methods โดย R10 8 methods / 36 subtests ครอบคลุมเจ็ดกรณี boundary ที่พบข้อเสนอเป้าหมายทั้ง 7 และได้ typed meaning ตรงทั้ง 7. ในเจ็ดกรณีมี 7 accepted, 4 competing และ 3 rejected proposals.

F06 ใน fresh รอบแรกจับ overcorrection ได้ 1/7 ข้อที่ gold ให้คงรูป «ท้ออ» ถูกอ่านเป็นรูปไร้ expressive marker. เพิ่ม RED สอง subtests แล้วให้การซ้ำท้าย affect ก่อน degree มี exact expressive reading ให้ทดสอบการพิมพ์แทรกที่ต้น degree ด้วย «เหงามมาก» แทนตัวอย่าง exploratory เดิมที่สมเหตุสมผลว่าเป็นการลากเสียง. เมื่อรันซ้ำ F06 คง expressive และผลที่เหลือตรงตามเดิม

| มิติหลังแก้ | F01–F14 replay | F15–F19 fresh หลัง freeze |
| --- | ---: | ---: |
| ความหมายตรง / ข้อที่มี gold edit | 7/7 | 2/2 |
| Reconstruction ตรง / gold edits | 8/8 | 2/2 |
| ขอบ proposal และ canonical ตรง / gold edits | 7/8 | 2/2 |
| Overcorrection / ข้อที่ gold ให้คงรูป | 0/7 | 0/3 |
| ตรงเต็มโดยคงรูป / ข้อทั้งหมด | 3/14 | 0/5 |
| งดสรุปอย่างเหมาะสม / ข้อทั้งหมด | 4/14 | 3/5 |
| ตีความผิดที่ยืนยันในผลหลัก / ข้อทั้งหมด | 0/14 | 0/5 |

F04 ใช้หลักฐาน local `กิ → กิน` เพื่อสร้าง «กินน้ำ» จึงเท่ากันระดับข้อความ แต่ span ไม่ตรง gold แบบคู่คำ. F18 เก็บ CONFIRM เป็นส่วนร่วมและยังไม่ยืนยันกรรม ส่วน F19 ทิ้ง repair ของ WH เมื่อขัดกับ guard ของ negation. Expected blocks SHA-256 `724eda01e941f186489667b8a91b791f53d1c9715eeb3eec83293d5bdba533e6` และ `a1aade4390745e5ecb76a2f2dd1592bb476ab4fdc32d1df9e02aa9a25a53bd7a`. นี่เป็น exploratory review ของ Agent ไม่มี sealed held-out หรือ Human Evaluation

Shadow replay เทียบ R9 snapshot พบผลเท่าเดิมใน R6 32 กลุ่ม/36 Turns, R7 fresh 12 และ R8 fresh 12. R9 fresh 18+4 ข้อเปลี่ยนเฉพาะ F13 จาก STATE เป็น CONFIRM. เก็บรายงานและคะแนน R9 เดิมไว้เป็นหลักฐานของรุ่นนั้น

## Interactive Pilot

ตัวอย่างที่รันจริงผ่าน pipe โดยย่อ

```text
THAI-ANTI-SCAM-AI  |  EXPERIMENTAL thai-pilot.r10.1
แต่ละข้อความเริ่มด้วยบริบทว่าง · /help เพื่อดูคำสั่ง
คุณ: thai-anti-scam-ai: สวัสดีครับ
คุณ: [DEBUG: ON]
คุณ: [TRACE: ON]
คุณ: thai-anti-scam-ai: กำลังถามว่าผมทำอะไรได้ หรือถามถึงคนอื่นครับ?
[DEBUG] SUPPORTED · acts REQUEST_INFO · frames DO_ACTIVITY/DO/QUESTIONED
  spelling ACCEPTED=1, COMPETING=0, REJECTED=0 · issues — · plan CLARIFY_CAPABILITY
[TRACE RAW] 'ทำไรอได้'
U+0E17 U+0E33 U+0E44 U+0E23 U+0E2D U+0E44 U+0E14 U+0E49
```

เปิด `/json` เพื่อดู edit, evidence, frame และทางเลือกทั้งหมด. PTY ใช้ Prompt Toolkit pins เดิมและ DummyHistory. Banner host ใช้ helper เดียวกับ Production และแยกข้อความนำกับคำสั่งของแต่ละ client. ใช้งานผ่าน pipe หรือ Standard Library fallback ได้เมื่อ optional dependencies ไม่อยู่. `interactive.run` ของ R8/R9 ยังส่ง JSON ต่อบรรทัดสำหรับ Python callers

ทดสอบ .venv PTY หลังรอ prompt แต่ละครั้งได้ RAW ตรงเมื่อพิมพ์ไทย กด Backspace และเลื่อนเคอร์เซอร์เพื่อแทรก `อ`. Pipe กับ PTY JSON ของสองกรณี Owner ตรงกัน, `/exit`, Ctrl+D และ pipe EOF Exit 0, Ctrl+C Exit 130. Banner เต็มที่ 100 columns และย่อที่ 72 columns. PTY fallback แบบ `python -S` Exit 0. Harness รอบแรกอ่าน ANSI/CR ไม่ครบ และรอบ Backspace ส่งแป้นก่อน prompt ใหม่พร้อม จึงเห็นการลบ byte ใน line discipline; แก้โดยรอ prompt ใหม่แล้วตรวจ RAW ซ้ำ. การสังเกตนี้เกิดใน harness และไม่ระบุสาเหตุของ input ในการทดลองของ Owner

## Performance และงบ

CPython 3.14.8, Unicode 16.0.0, macOS arm64. วัด snapshot R9 และ R10 ใน child process แยก ใช้ loader เดียวกัน warmup หนึ่ง sweep, 50 sweeps, `perf_counter_ns`, nearest-rank p95, `tracemalloc` แยกหนึ่ง sweep และ max RSS เป็น bytes รวม interpreter กับ harness

| Workload | R9 p50/p95 ms | R10 p50/p95 ms | Allocation peak R9 → R10 bytes | Max RSS R9 → R10 bytes | R10 lexemes / readings / proposals สูงสุด |
| --- | ---: | ---: | ---: | ---: | --- |
| เดิม 47 ข้อ | 0.0545 / 0.0900 | 0.0563 / 0.0953 | 10,479 → 10,479 | 30,801,920 → 30,900,224 | 17 / 2 / 0 |
| R9 typo 8 ข้อ | 0.0861 / 0.1928 | 0.0947 / 0.2136 | 14,395 → 14,443 | 30,605,312 → 30,752,768 | 20 / 2 / 3 |
| Cross-boundary 8 ข้อ | 0.0470 / 0.2158 | 0.0979 / 0.5242 | 13,325 → 13,937 | 30,736,384 → 30,769,152 | 9 / 1 / 7 |
| ส่วนใหญ่สะกดถูก 556 chars | 1.7308 / 1.8071 | 1.7883 / 1.8364 | 180,531 → 180,531 | 30,982,144 → 31,014,912 | 326 / 1 / 1 |
| Spelling 13 จุด 114 chars | 0.6197 / 0.6487 | 0.6462 / 0.6671 | 46,565 → 46,566 | 30,621,696 → 30,703,616 | 51 / 1 / 13 |
| Boundary 20 จุด 277 chars | 0.5490 / 0.6346 | 1.0233 / 1.4631 | 78,027 → 97,888 | 31,047,680 → 31,064,064 | 159 / 1 / 20 |
| กำกวมสูง 60 chars | 0.9064 / 0.9301 | 0.9024 / 0.9218 | 19,833 → 19,833 | 30,752,768 → 30,785,536 | 0 / 0 / 0 |
| เกินงบ 2,800 chars | 0.1658 / 0.1797 | 0.1807 / 0.1869 | 744 → 744 | 30,572,544 → 30,752,768 | 0 / 0 / 0 |

Workload เดิมใช้ข้อความตาม [R9](thai-pilot-r9.md#performance). Cross-boundary 8 ข้อคือ «ทำไรได้», «ทำไรอได้», «ทำไรอดี», «กินนข้าว», «ทขนม», «กิน้าว», «อ่าหนนังสือ» และ «เขาเหงาหรือป่าว». ชุด 20 จุดใช้ `"ฉันกินนข้าวและ" * 19 + "ฉันกินนข้าว"` และ R10 ผ่านครบ 20 edits. Candidate window scan, lookup และ path expansions ใช้งบเดิม 4,096 spelling steps รวมเพดาน edges/paths/composition. กรณีงบ 1 step, ambiguity stress และ char limit คืน ABSTAIN โดยไม่มี winning frame หรือ accepted edit

## Verification

- `python3 -B` กับ filtered `unittest` discovery และ audit hook ที่ห้าม Git Exit 0, **355/355** ใน 0.937 s, failures/errors/skips 0/0/0. Full Suite inventory **367 methods** รวม 12 methods ที่ Owner ต้องรันด้วย `python3 -B -m scripts.run_tests` ตาม Source Integrity Gate. Mandatory 50 conversations / 108 Turns / 161 subtests และ negative controls 6/6 ผ่าน รวม Name Memory, Publication และ R7–R9 Pilot contracts
- `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` Exit 0, **4/4** ใน 0.800 s. ครั้งแรกการแยก banner ไปไฟล์ใหม่ทำให้ relocated startup ของ script/module หา module ไม่พบ จึงย้าย helper ไปอยู่ใน `run_chat.py` ซึ่งมีในชุด relocation เดิม. Production import guard ปฏิเสธ Pilot และยังตอบ Name Memory สอง Turn ได้. `pip check` Exit 0. Runtime ใช้ dependency pins เดิม
- Ajv 8.20.0 Draft 2020-12 **3/3** schemas, valid reports **4/4**, invalid v3 ถูกปฏิเสธ **9/9**. Aggregate-only evaluator protocol 2/3 ผ่าน synthetic CLI ด้วย Exit 0 และปฏิเสธ gold ที่ไม่เข้ารูป protocol 2 ด้วย Exit 2. Protected Datasets **6/6** และ frozen reports/oracles ตรง manifest
- R10 แก้ `experiments/thai_pilot/{__init__,lexicon,spelling,planner,interactive}.py` และ `run_chat.py` เฉพาะ shared banner เพิ่ม `tests/test_thai_pilot_r10.py`, สัญญาและรายงานนี้ อัปเดต README กับ DESIGN. [รายการสะสมถึง R9](thai-pilot-r9.md#ไฟล์สะสม)
- Documentation Consistency ตรวจ 4 Markdown files และ 274 local links/anchors, whitespace/EOF, README Python examples 4/4, Bash syntax 6/6, Python syntax 12 files และตรวจสถานะ Manual Review จาก JSON. เปรียบเทียบ manifest 131 ไฟล์เดิมนอกขอบเขตการแก้. ตัวตรวจ manifest รอบแรกใช้การแทนชื่อ R9/R10 กว้างเกินไป จึงสร้าง key ผิดใน harness และตรวจผ่านหลังดึง manifest เปิดงานอีกครั้ง.
- Architecture Diagram Review ใช้ Mermaid 10.9.3 parse 7/7 ด้วย DOM adapter สำหรับ plain labels. ตรวจจุดแยกคำสั่ง display จากการวิเคราะห์, context ที่มาจาก Shadow เท่านั้น และลูกศรจาก planner ไปคำตอบเริ่มต้นกับโหมด inspection เทียบซอร์ส.
- macOS arm64 เท่านั้นสำหรับรอบนี้ Linux, Windows, Clean Clone และ GitHub Mermaid rendering เป็น `NOT_TESTED`. TASK-022 ยัง unchecked, Manual Review TASK-012 Pending 32/32. ไม่มีผล Commit, Push, Remote CI หรือ Merge ของ R10
