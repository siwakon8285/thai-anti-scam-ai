# TASK-022-R35 · Candidate-specific Graph Proof Arbitration

## ต้นเหตุและเส้นทางหลักฐานก่อนแก้

Owner อนุมัติ Final Behavioral Contract. `_graph_readings` ตัด graph candidate เมื่อพบ Unknown ที่ใดก็ได้ และ dedup counted proofs ตาม anchor. `_analyze` จัดลำดับตามความกว้าง Unknown ส่วน `independent_focus` เทียบ Frame รวมรายละเอียดของหลักฐาน. จึงต้องแก้ทั้งการรับ candidate การตัดสินคู่แข่ง และการฉาย proposition ร่วมในขอบ R35. [Final Behavioral Contract](../docs/thai-pilot-r30-graph-contract.md#behavioral-contract-ฉบับปรับตาม-owner) · [Audit R33](thai-foundation-deep-audit-r33.md#evidence-lineage)

```mermaid
flowchart LR
    K["Knowledge · project sense และกราฟคำนาม"] --> L["Lexical lattice · พิกัดและทางอ่าน"]
    L --> C["Composition · Grammar ผูก THEME กับ ACQUIRE"]
    C --> G["Graph admission เดิม · ตัดเมื่อมี Unknown"]
    L --> A["Arbitration เดิม · จัดอันดับทางที่เข้าได้"]
    G --> A
    A --> P["Planner · ใช้ focus ที่ยืนยันร่วมกัน"]
    P --> T["Publication · ส่งตามโหมดของ Pilot"]
```

PyBot `lookup.py` ที่ revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` แยกการดึง entries ตามรูปคำใน `_reaching` กับการตรวจ reading ใน `find` และ `_best`. อ่านผ่าน HTTPS ในหน่วยความจำที่บรรทัด 4649–4688, 5128–5146 และ 7179–7208. SHA-256 ตรงหลักฐาน R30. ใช้หลักการแยกการพบหลักฐานจากสิทธิ์ใช้ โดยคงกลไกของโครงการเอง. Singnoi รายงานว่าลักษณนามภาษาไทยทำงานทั้งด้านโครงสร้างและความหมาย. งาน Thai WordNet อธิบายการสร้างและผูก lexical entries กับ synsets. ข้ออนุมานของรอบนี้คือ proof ต้องตาม noun sense และ role ใน construction เดียวกัน. [PyBot snapshot](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py) · [Singnoi](https://digital.car.chula.ac.th/manusya/vol11/iss1/6/) · [Thai WordNet Construction](https://aclanthology.org/W09-3420/)

## Transfer Evidence ก่อนแก้ Runtime

- **กลไกและขอบ** ใช้ `_graph_readings`, `_analyze` และ `independent_focus` สำหรับ direct counted ACQUIRE/THEME ที่มีขอบจุดเดียวและ fragment อิสระ. ใช้ edge ที่ graph inference สร้างจริงและ role ที่ Grammar ผูกกับ noun head ของ candidate. คงหนึ่ง inferred edge ต่อ path, budget, exact lexical precedence และ behavior ของ predicate อื่น. การเพิ่มงบอย่างเดียวไม่แก้ admission. การอนุญาต graph partial ทั่วไปจะเปิด construction นอกขอบ. การผูก provenance ในหน่วยความจำใช้ข้อมูลที่มีอยู่และตรวจย้อนกลับจาก lexical path, clause และ proof ได้ จึงไม่ต้องเพิ่ม resource, storage หรือการส่งข้อมูล.
- **Oracle และ transfer ที่ตรึง** A2 รถยนต์/คัน เป็นกรณีต้นเหตุ. A3b แมว/ตัวที่มี «เมื่อวาน» และ F9 ลา/ลามา เป็น lexical family และ construction contrasts. D1–D3 เปลี่ยนรูปเลข ระยะเว้นวรรค และลำดับ clause. F3 ทดสอบ owner/path/clause/source และ semantic fields ที่ต่างกัน. F10 ตรึงผลที่ห้ามเกิดทั้งเก้า control. F7/F8 ใช้ A/B/A ตรึง Python และเปลี่ยนเฉพาะ resource snapshot ในหน่วยความจำ. A–E และ F1–F10 เป็น oracle ก่อนแก้ตามสัญญา. กรณีเหล่านี้เป็น controlled transfer และข้อจำกัด ยังไม่มีผลต่อภาษาไทยทั่วไปหรือ Held-out.

## กลไกที่ใช้

- Graph reparse ใช้ lattice และ Grammar เดิม. เฉพาะเส้นทาง partial ใหม่ต้องมีหนึ่ง inferred edge ที่เป็น noun head ของวลี THEME จริงและมี proof เดียวกับที่ inference สร้าง. ตรวจ predicate, role, scope, counted phrase, head/noun spans ทั้ง RAW/NFC และขอบของ clause อิสระ. Proof source และ taxonomy ได้จาก edge instance ที่ inference สร้างในรอบนั้น. Arbitration รับ graph candidate จาก instance ที่ผ่านการตรวจ จึงกันการแนบ proof ย้อนหลังกับ candidate อื่นแม้ใช้ span เดียวกัน.
- เส้นทาง partial เปรียบเทียบ candidate ที่ยืนยัน focus ได้โดยไม่จัดอันดับจากความกว้าง Unknown ใน fragment. เมื่อ proposition ตรงกัน Planner ใช้ focus ที่ยืนยันร่วมกันและรักษารายละเอียดเวลา. ผลรวมเก็บหลักฐานร่วมและเก็บ Frame กับ proof เต็มไว้ใน candidate เจ้าของ. เมื่อสาระขัดกัน `AMBIGUOUS/COMPLETE` คงคู่แข่งและงดการยืนยันเหตุการณ์. เมื่อ required search ไม่ครบ `ABSTAIN/INCOMPLETE` ไม่มี selected index, confirmed frame หรือ selected proof. คง precedence ของ complete readings, ขอบจุดเดียว, งบเดิม และหนึ่ง inferred edge ต่อ path.
- Standalone แสดง Plan ตามเดิม. Opt-in ส่ง Plan ของ R35 ผ่าน ticket, sink และ receipt เดิม. การเปลี่ยน proof eligibility ไม่เพิ่มสิทธิ์ Memory. [เส้นทางปัจจุบัน](../DESIGN.md#57-thai-pilot-report-integration--การส่งหลักฐานถึงคำตอบ)

## ผลตรวจ

| สถานะ | หลักฐาน |
| --- | --- |
| **FAILED · RED ก่อนแก้** | `./.venv/bin/python -B -m unittest -q tests.test_thai_pilot_r35` Exit 1, 10 methods, 16 failed assertions/subtests และ 3 errors จาก typed entry points ที่ยังไม่มี. Behavioral failures ได้แก่ F3a ไม่ได้ focus ร่วม, A2/D1–D3 และ A3b ได้ UNSUPPORTED, F9 ยืนยัน «ลา» ทางเดียว และ publication ส่งแผนเดิม. เก็บ expected results ไว้ตาม SHA-256 ของเทสต์ที่ตรึงก่อนแก้ Runtime. |
| **VERIFIED · Typed ก่อนเชื่อม API** | `./.venv/bin/python -B -m unittest -v tests.test_thai_pilot_r35.R35ProofArbitrationTests` Exit 0, 4/4 methods. ทดสอบ proof เจ้าของเดิม, สำเนาคนละ candidate, เส้นทาง noun sense อื่นที่ span ตรง, proof คนละ clause, predicate/role/scope/head/source/taxonomy ผิด และ required search ไม่ครบ. คู่ที่ต่าง actor, time, polarity, modality, quantity หรือ aspect คงคู่แข่งทั้งสองลำดับ. |
| **VERIFIED · F9/F10 และ Planner** | F9 ผ่าน `analyze` กับ isolated JSONL ตามสัญญา. Graph stage รับเพิ่ม 1 reading และผลคง 2 candidates เป็น `AMBIGUOUS/COMPLETE`. «ลา + มา» ได้ THEME «ลา» กับ `PRIOR`, «ลามา» ได้ synset `02437616-n` และ THEME คนละชนิด. Planner ใช้ `CLARIFY_PHRASE` โดยไม่ยืนยันการได้มาหรือจำนวน. ทดสอบเก้า F10 controls ครบในชุด typed และ API. A2/D1–D3 รักษา ACQUIRE รถยนต์ 2 คันและแยก Unknown. A3b เก็บแมวสอง synsets แยกกันและคำตอบคง «เมื่อวาน». |
| **VERIFIED · Resource-only และ Publication** | F7: A/B/A ให้ `UNSUPPORTED → PARTIAL → UNSUPPORTED` ทั้งสองลำดับ และ classifier/quote controls 4/4 ไม่ให้ DIRECT ACQUIRE. F8: A/B/A ของ A2 และ A3b คง proof alternatives และแผนตอบทั้งสองกรณี. A2 และ F9 ผ่าน opt-in 6/6 กรณีรวม write ครบ, short write และ flush fail. ข้อความตรงกับ Plan และ memory store identity คงอยู่. |
| **VERIFIED · GREEN และ Regression แบบไม่เรียก Git** | macOS 27.2.1 arm64, CPython 3.14.8. `./.venv/bin/python -B -m unittest -q tests.test_thai_pilot_r35` Exit 0, 10/10 methods. `./.venv/bin/python -B -` โหลด `tests/test_*.py` เว้น `test_development_runner.py` แล้วเรียก `unittest` แบบ guarded. รวม 544/544 methods (เดิม 534 และ R35 10) กับ 2,605 successful subtests. `tests.terminal_session_live` 4/4 methods และ 5 successful subtests ใน runner เดียวกัน. ทั้งสองชุดไม่มี failure/error/skip และ Exit 0. |
| **PARTIALLY VERIFIED · ขอบทั่วไปและงบ** | Transfer ที่ยืนยันจำกัดที่ lexical families, รูปเลข, spacing และ clause orders ใน matrix. A3a ที่ B ยัง `ABSTAIN/INCOMPLETE`. การค้น path ของข้อความและขั้นที่อาจเปลี่ยน focus ยังนับตาม budget เดิม. เส้นทาง partial ใหม่ไม่เปิดให้ predicate อื่นหรืออนุประโยคที่ยังพึ่งกัน. ยังไม่มีผล benchmark เวลาหรือหน่วยความจำ. |
| **NOT TESTED · Owner และการประเมินอิสระ** | Full Suite และ Development Runner 12 methods มีขั้น Git ของ Owner. ยังไม่มีผล Owner source gate, clean clone, Remote CI, Linux/Windows, Sealed Held-out, Private Feedback หรือ Human Evaluation. |

Probe แบบ in-memory ใช้ `./.venv/bin/python -B -` และสลับปิดเฉพาะการรับ graph partial แล้วเปิดคืนบน Python, resource และ budget เดิม. Exit 0. ผลเปิดซ้ำตรงกัน 4/4 ต่อ input ทั้งห้ากรณี. ตัวเลข visits มาจาก decision stage และแยกจาก diagnostic inspection.

| กรณี | Graph visits ปิด → เปิด | Admitted graph readings | Candidates รวม |
| --- | --- | --- | --- |
| A1 / B | 13 → 13 | 1 → 1 | 1 → 1 |
| A2 / B | 23 → 23 | 0 → 1 | 0 → 1 |
| A3a / B | 59 → 59 | 0 → 0, limit ทั้งคู่ | 0 → 0 |
| A3b / B512 | 59 → 59 | 0 → 2 | 0 → 2 |
| F9 / B512 | 24 → 24 | 0 → 1 | 1 → 2 |

Regression oracle A–E และ F9 snapshot ตรงกับก่อนแก้. SHA-256 เทสต์ที่ตรึงก่อนแก้ Runtime `8cc67ee95e2e06dbb64c6766fc681836199fc16cdb24d592d7d19269950e0b4b`. Production fingerprint คง `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`. Pilot fingerprint หลังแก้ `ddc1806a8a8f69c2600a4026d710412ee68ca387305cd5ca4d62e78e0bd6e6bb`. [Tests](../tests/test_thai_pilot_r35.py)

**Documentation Consistency / Architecture Diagram Review.** `./.venv/bin/python -B -` ตรวจ oracle A–E 24/24 แถว, local links 79/79, trailing whitespace, Mermaid static 5/5 และ Python examples กับ dependency pins ใน README อย่างละ 2/2. Exit 0. เทียบทิศทาง, scope และสถานะเส้นทางที่ใช้งานจริงกับ Runtime. ตรวจ `Turn.analysis` หลัง publication ของ A2 และ F9 ว่ายังมีเจ้าของ proof และ selected candidates ตาม Plan 2/2. คำสั่ง README ของ Pilot แบบ standalone และ opt-in ผ่าน 2/2, Exit 0. `./.venv/bin/python -B -m pip check` คืน Exit 0 และ `No broken requirements found.` Mermaid parser/render และ fresh installation ยัง NOT TESTED.

## Final Independent Verification

**สถานะส่ง Owner และ ChatGPT ตรวจ · Full Suite ยังไม่ผ่าน** การทวน API ยืนยันพฤติกรรม R35 ในขอบที่ตรวจ. Source Integrity ของ checkout ปัจจุบันหยุด Development Runner ก่อนเริ่ม Engine.

### VERIFIED

- **Repository** branch `feat/v0.1-contextual-conversation`. HEAD และ local upstream ref `origin/main` ตรงกันที่ `ec0c0cca6d2456b5f899c023fadfe1b1a5923f69` จาก PR #20. ก่อนตรวจมี staged 0, unstaged 10, untracked 184. Untracked กระจายใน `docs/` 36, `experiments/` 62, `reports/` 32, `scripts/` 12, `tests/` 38, `thai_ai/` 3 และรายงาน R27 ที่ root 1. `git diff --check`, `git diff --cached --check` และ `git apply --check --reverse` บน tracked patch เทียบ HEAD จบ Exit 0. ตรวจ untracked R35 ด้วย `git diff --no-index --check -- /dev/null <path>` ได้ Exit 1 จากความต่างของไฟล์และไม่มี whitespace diagnostics ทั้ง 5 ไฟล์ที่ตรวจ. ก่อนเพิ่มบันทึกนี้ status digest และ SHA-256 ของ tracked patch กับเนื้อหาทั้ง 194 dirty paths ตรงกับ snapshot ต้นรอบ.
- **F3/F9** trace ผ่าน `analyze` โดยครอบฟังก์ชันจริงเพื่อสังเกตผล. F9 รับ edge จาก snapshot และ WordNet จริง. Grounded «ลา» [26,28) กับ «มา» [28,30) ให้ `PRIOR`. Graph «ลามา» [26,30) ให้ synset `02437616-n` ที่ผูก head [23,26) เป็น `ACQUIRE/THEME/DIRECT`. Graph candidate และ edge instance เดิมผ่าน Grammar, proof admission, Arbitration และคงใน `Analysis`. ผล `AMBIGUOUS/COMPLETE`, 2 selected alternatives, ไม่มี confirmed frame และ Planner ใช้ `CLARIFY_PHRASE`. A3b คงแมวสอง synsets คนละ candidate โดยใช้ focus ร่วมและสื่อ «เมื่อวาน». Graph decision visits ของ F9/A3b คือ 24/59.
- **F10 และ Publication** ข้อความจริงตรวจ predicate, cross-clause, classifier, quotation, hypothetical, Unknown ใน argument/seam, dependency และ search miss. การฉีด fault ในหน่วยความจำระดับผล Grammar ผ่าน `analyze` แยกอีก 5 กรณี ตรวจการยืม proof ที่ span ตรงกันและความผิดของ role, scope, predicate, clause. ทุกกรณีปฏิเสธหลักฐานผิดและไม่มี selected proof หรือ confirmed frame. A2 ยังตอบจาก clause อิสระ. Opt-in A2/F9 ผ่าน 6/6 สำหรับ write ครบ, short write และ flush fail. Sink, receipt, Plan และ candidate proof ใน `Turn.analysis` ตรงตามผลที่คาด และ store identity คงเดิม. Probes ผ่าน `./.venv/bin/python -B -`, Exit 0.
- **A3a ตามสัญญา search budget** `Budget().max_paths=128` และไม่เปลี่ยนงบ. Lexical enumeration จบที่ 48 paths. Augmented graph enumerator ส่ง 126 paths ก่อน `CapacityLimit` เมื่อ frontier ที่เหลือรวมกับจำนวนที่ส่งจะเกินเพดาน. Graph decision stage มี 59 visits และ `limit=True`. ผล `ABSTAIN/INCOMPLETE`, `GRAPH_CAPACITY_LIMIT`, ไม่มี selected index, confirmed frame หรือ proof.
- **Production safety เทียบ baseline ก่อน R35** Production fingerprint `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26` ตรงรายงานก่อนและหลัง R35. Pilot fingerprint ตรง Implementation. ตรวจ 24 ไฟล์ Production และดักการ import `experiments` ใน process ของ Engine/Conversation/Terminal import. Name set/read และ publication ของ LEGACY ผ่าน 3/3 พร้อม guard ห้าม file write และ network. Diff ของ R35 และ API probes ยืนยันขอบ Memory เดิม. ไม่มี dependency manifest หรือ CI diff เทียบ HEAD และ `pip check` Exit 0. เส้นทาง R35 ที่ตรวจไม่มีการเขียนไฟล์หรือ network สำหรับ persistence/telemetry.

### PARTIALLY VERIFIED

- **แยก R35 จาก Baseline** ยืนยันขอบงานด้วย R35 contract/oracle hashes, fingerprint และ source review. HEAD ย้อนก่อน implementation ของ Pilot. Git จึงแสดง source และ resource ของ Pilot ทั้ง 62 ไฟล์เป็น untracked และใช้สร้าง diff รายรอบสำหรับไฟล์เหล่านี้ไม่ได้. จาก tracked 10 ไฟล์ `README.md` และ `DESIGN.md` มีทั้งบริบทเดิมและ R35 ส่วนอีก 8 ไฟล์อยู่นอก scope R35 ได้แก่ `AGENTS.md`, `run_chat.py`, `terminal_feedback.py`, `tests/test_run_chat.py`, `tests/test_terminal_session_integration.py`, `thai_ai/linguistic_analyzer.py`, `thai_ai/resolver.py` และ `thai_ai/session.py`. ยังมี untracked เดิมนอก scope รวม Production source สามไฟล์ของ contextual route. Production fingerprint ที่คงเดิมอ้าง baseline ก่อน R35 ใน working tree.

### FAILED

| การรัน | Methods | Passed | Failed | Errors | Skipped | Subtests ผ่าน / fail / error / skip | Exit |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| Full Suite รวม Development Runner 12 methods | 556 | 545 | 9 | 2 | 0 | 2,607 / 0 / 0 / 0 | 1 |
| เทียบ Regression ที่เว้น Development Runner | 544 | 544 | 0 | 0 | 0 | 2,605 / 0 / 0 / 0 | 0 |

`GIT_OPTIONAL_LOCKS=0 ./.venv/bin/python -B -m scripts.run_tests` บน CPython 3.14.8 / macOS arm64 ให้ Exit 1. นับ subtests ซ้ำด้วย entry point `scripts.run_tests.main()` และ `TestResult` ที่เพิ่มตัวนับในหน่วยความจำ. Guard อนุญาตเฉพาะคำสั่ง Git อ่าน inventory และ blobs ที่ Runner เรียก. ผล failures/errors ตรงกับการรันคำสั่งตรง และไม่มีการแก้ tests.

ข้อผิดพลาดทั้งหมดอยู่ใน `tests.test_development_runner` และเกิดจาก `Runtime source file list differs from HEAD`. `git ls-tree HEAD` และ Runtime inventory ให้ 19 เทียบกับ 22 ไฟล์. ส่วนที่เพิ่มคือ `thai_ai/_conversation_context.py`, `thai_ai/_conversation_language.py` และ `thai_ai/conversation.py`. Runner จึงคืน official gate `blocked / EVALUATION_INTEGRITY`, coverage 0/0, suppress คะแนน และไม่สร้างรายงานต่อ sample. สอง errors เป็น `KeyError: 'DEV-V01-001'`; assertions ที่เหลือพบ coverage/metrics ว่างหรือเหตุ integrity ก่อนถึงเงื่อนไขที่ test ต้องการ. Owner ใช้ staged candidate tree ที่ตรงกับ source inventory ตาม Source Integrity Gate แล้วรัน Full Suite ซ้ำก่อนตัดสินผล. การตรวจครั้งนี้ไม่พบ Runtime defect ของ R35 ใน probes ที่รัน. [Source Integrity checker](../scripts/development_runner.py#L83)

### NOT TESTED

ผล Full Suite บน candidate tree หรือ committed tree ที่ inventory ตรงกับ HEAD, Remote CI, clean clone, cross-platform, Sealed Held-out และ Human Evaluation ยังไม่มีผล. TASK-022 รอ Owner ตรวจรับ และไม่มีการแก้ Runtime หรือเริ่ม R36.

## Candidate Manifest Correction

ใช้ส่วนนี้แทนค่า SHA-256 สองแถวใน Exclusion Register และคำอธิบายยอด inventory ของ Candidate Source Manifest ที่ส่งในแชต. รายการ path และสถานะการเลือกเดิมใช้ต่อ.

| Path | สถานะ | SHA-256 จากไฟล์จริง |
| --- | --- | --- |
| `docs/thai-pilot-r26-contract.md` | EXCLUDED | `74ea70c0c257fd9c0f8566cbbfa1be1ee3e664b24e351ac52e2386ca4b3ce9bd` |
| `scripts/experiments/pilot_vocabulary_benchmark.py` | EXCLUDED | `6c167669c245e05c987c5dfe692faeaef9e000a4248bdfcff09f9333f2f88bf8` |

Base HEAD `ec0c0cca6d2456b5f899c023fadfe1b1a5923f69` มี **108 paths** จับคู่กับ Index ครบตาม path, mode และ blob ID. Candidate ใช้ **101 paths จาก HEAD + 7 tracked replacements + 105 untracked additions = 213 paths**. Group O มี 10 paths คือ 7 replacements และ 3 additions. Untracked additions ประกอบด้วย Pilot 59, Tests 38, Documents 2, Group O 3 และ fingerprint tools 3. ใน 101 paths ที่รับจาก HEAD มี 65 รายการที่จำเป็นต่อ Full Suite และอีก 36 รายการที่สืบทอดอยู่แล้ว รวมไฟล์ Live Terminal 2 รายการ. Working Tree มี 194 dirty paths แบ่งเป็น modified 10 และ untracked 184. เลือก Working Tree 112 versions และคง EXCLUDED 82 versions.

**Independent re-verification.** `./.venv/bin/python -B -` ตรวจ exact path sets, การจัดประเภทและ SHA-256 ของ Candidate 213/213 paths, EXCLUDED 82/82 และ Runtime inventory 22/22. Candidate ledger เรียงตาม repository-relative path โดยแต่ละบรรทัดเป็น `path SHA-256\n` ได้ SHA-256 `53a334e571d44193fd8f83c9aac56f847ab218ac88a263115efd31ef8a6d2d22`. AST import closure ตรวจ 134 modules และไม่พบ local dependency ในกลุ่ม EXCLUDED. Expected Results A–E 24/24 แถวตรงทุกไบต์ และ hash ของ R35 tests ตรงเดิม. Exit 0.

Probe แบบอ่านอย่างเดียวใช้ `-B` และ cache prefix ที่ไม่มีอยู่เพื่อตรวจ import origins จากซอร์ส 22/22. Discovery พบ 556 methods และ mapping development inputs ได้ 32/32 samples. Production routing 3/3 และ Pilot Publication/Memory 4/4 ผ่าน. Approved artifacts 6/6 และ provenance manifests 3/3 ตรง hash, revision และ license เดิม. Pilot และ Production fingerprints ตรงค่า Implementation ข้างต้น. Exit 0. ตรวจ probe และ discovery ใน checkout ปัจจุบัน. Candidate Worktree และ Full Suite ยังรอ Owner อนุมัติ.
