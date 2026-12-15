# DESIGN — Thai Rule-based Anti-Scam AI

> สถาปัตยกรรม แผนพัฒนา และหลักฐานการทดลองของโครงการ `thai-anti-scam-ai` อัปเดตสถานะ 8 ธันวาคม 2569 (2026-12-08)

## Development Progress

ติ๊กเมื่อ Owner ยืนยัน Merge ส่วน Branch ที่อยู่ระหว่างตรวจหรือยังไม่มีหลักฐาน Merge ให้คงช่องว่างไว้ หลักฐานเริ่มโครงการบน `main` อยู่ใน [H-004](#h-004--main--repository-initialization) และ [H-007](#h-007--choreproject-foundation--ปิด-task-002)

- [x] TASK-002 — `chore/project-foundation` — โครงสร้างโครงการ [H-007](#h-007--choreproject-foundation--ปิด-task-002)
- [x] TASK-003 — `ci/github-actions` — Local Runner และ CI [H-010](#h-010--cigithub-actions--ปิด-task-003-และ-task-003-r1)
- [x] TASK-004 — `test/v0.1-baseline` — ชุดพัฒนาและ Baseline [H-020](#h-020--testv01-baseline--ปิด-task-004-และ-readme-refinement)
- [x] TASK-005 — `design/v0.1-behavioral-contract` — สัญญาพฤติกรรมและ Regression V0.1 [H-030](#h-030--designv01-behavioral-contract--ปิด-task-005)
- [x] TASK-006 — `feat/v0.1-runtime-foundation` — Validation, NFC และ Result [H-033](#h-033--featv01-runtime-foundation--ปิด-task-006-และ-task-006-r1)
- [x] TASK-007 — `feat/v0.1-rule-matching-guards` — Matcher, Guards และ Candidates [H-035](#h-035--featv01-rule-matching-guards--ปิด-task-007)
- [ ] TASK-008 — `design/v0.1-candidate-resolver` — ออกแบบ Resolver · รอหลักฐาน Merge [H-037](#h-037--designv01-candidate-resolver--task-008-r1)
- [ ] TASK-009 — `feat/v0.1-candidate-resolver` — พัฒนา Resolver · รอหลักฐาน Merge [H-038](#h-038--featv01-candidate-resolver--task-009)
- [ ] TASK-010 — `feat/v0.1-response-selection` — เลือก Response Template · รอหลักฐาน Merge [H-039](#h-039--featv01-response-selection--task-010)
- [ ] TASK-011 — `feat/v0.1-engine-integration` — ประกอบ Stateless Engine · รอหลักฐาน Merge [H-040](#h-040--featv01-engine-integration--task-011)
- [ ] TASK-012 — `eval/v0.1-development-evaluation` — ประเมิน Development Set · รอหลักฐาน Merge [H-045](#h-045--evalv01-development-evaluation--task-012-r2)
- [x] TASK-013 — `feat/v0.1-conversational-coverage` — เพิ่มความครอบคลุมบทสนทนา [H-051](#h-051--featv01-thai-language-analysis--task-014-r1)
- [x] TASK-014 — `feat/v0.1-thai-language-analysis` — วิเคราะห์และเพิ่มกรอบภาษาไทย [H-055](#h-055--featv01-thai-conversation-quality--task-015-r1)
- [x] TASK-015 — `feat/v0.1-thai-conversation-quality` — ปรับการตีความและถ้อยคำตอบ [H-059](#h-059--featv01-interactive-terminal-chat--task-016-r1)
- [x] TASK-016 — `feat/v0.1-interactive-terminal-chat` — Terminal Chat และ Feedback [H-065](#h-065--researchpybot-capability-gap--task-017-r1)
- [x] TASK-017 — `research/pybot-capability-gap` — ศึกษาช่องว่าง PyBot และออกแบบ Session [H-070](#h-070--featv01-session-memory--task-018-r1)
- [x] TASK-018 — `feat/v0.1-session-memory` — Name Memory ผ่าน Session API [Owner Gate, CI และ Merge](#task-018--หลักฐานจาก-owner)
- [x] TASK-019 — `docs/markdown-cleanup` — จัดระเบียบ Markdown และคู่มือติดตั้ง Python [Owner Gate, CI และ Merge](#task-019--หลักฐานจาก-owner)
- [ ] TASK-020 — `feat/v0.1-session-terminal-integration` — เชื่อม Session กับ Terminal Chat · Owner ยืนยัน Commit แล้ว · รอผล Final Gate และหลักฐาน Merge [ผล R4](#h-082--featv01-session-terminal-integration--task-020-r4)
- [x] TASK-021 — `research/thai-conversational-understanding` — วิจัยภาษาไทยและการเข้าใจบทสนทนา · Owner ยืนยัน Merge เขียว [หลักฐาน](#h-089--featv01-contextual-conversation--task-022-r1) · [ผล R1](#h-083--researchthai-conversational-understanding--task-021-r1) · [สัญญา R2](#h-084--researchthai-conversational-understanding--task-021-r2) · [Test-first R3](#h-085--researchthai-conversational-understanding--task-021-r3) · [ผล R4](#h-086--researchthai-conversational-understanding--task-021-r4) · [ผล R5](#h-087--researchthai-conversational-understanding--task-021-r5)
- [ ] TASK-022 — `feat/v0.1-contextual-conversation` — Context Adapter และ Conversational Integration [Development History](#h-089--featv01-contextual-conversation--task-022-r1) · [Planner Audit R36-S2](#h-126--featv01-contextual-conversation--task-022-r36-s2) · [R36-S2 Milestone 3](#h-136--featv01-contextual-conversation--task-022-r36-s2-milestone-3) · [P0 Compatibility Audit](#h-141--featv01-contextual-conversation--task-022-p0-frozen-compatibility-audit) · [P0 Admission Adjudication](#h-142--featv01-contextual-conversation--task-022-p0-semantic-admission-adjudication) · [Independent Proof Separation](#h-143--featv01-contextual-conversation--task-022-independent-proof-separation) · [Contract Reconciliation](#h-144--featv01-contextual-conversation--task-022-proof-separation--contract-reconciliation) · [Final Adjudication](#h-145--featv01-contextual-conversation--task-022-final-proof-separation--frozen-compatibility-adjudication) · [Semantic Admission](#h-146--featv01-contextual-conversation--task-022-semantic-admission--publication-gate-reconciliation) · [Foundation Repair Preflight](#h-147--featv01-contextual-conversation--task-022-final-foundation-integrity-repair--verification) · [Snapshot Authority Contract](#h-149--featv01-contextual-conversation--task-022-snapshot-authority--candidate-provenance-contract) · [Snapshot Authority Reconciliation](#h-150--featv01-contextual-conversation--task-022-snapshot-authority-contract-reconciliation) · [Frozen S2 Adjudication TASK-022A](#h-151--featv01-contextual-conversation--task-022a-frozen-s2-compatibility-adjudication) · [Historical Isolation TASK-022B](#h-152--featv01-contextual-conversation--task-022b-historical-baseline-isolation-and-exact-wire-closure) · [Normative Test-first TASK-022C](#h-153--featv01-contextual-conversation--task-022c-normative-exact-wire-test-first-red) · [Root Cause Consolidation TASK-022D](#h-154--featv01-contextual-conversation--task-022d-normative-red-root-cause-consolidation) · [Foundation Runtime Repair TASK-022E](#h-155--featv01-contextual-conversation--task-022e-central-foundation-runtime-repair) · [Neutral Source Coverage TASK-022G](#h-157--featv01-contextual-conversation--task-022g-neutral-source-coverage-repair) · [Authoritative Search Budget Replay TASK-022H-R1](#h-158--featv01-contextual-conversation--task-022h-r1-authoritative-search-budget-replay) · [Search Budget Evidence Preservation TASK-022H](#h-159--featv01-contextual-conversation--task-022h-search-budget-evidence-preservation) · [Event Evidence and Candidate Isolation Test-first](#h-169--featv01-contextual-conversation--task-022-event-evidence-lineage-and-candidate-isolation-test-first) · [Event Publication Foundation Repair](#h-170--featv01-contextual-conversation--task-022-event-publication-foundation-repair) · [Independent Findings Test-first](#h-171--featv01-contextual-conversation--task-022-independent-findings-test-first-consolidation) · [Foundation Repair Consolidation](#h-172--featv01-contextual-conversation--task-022-foundation-repair-consolidation) · [Everyday Conversation](#h-202--featv01-contextual-conversation--task-022-milestone-3-everyday-conversation) · [Project Memory Authorization](#h-203--featv01-contextual-conversation--task-022-r2-b-stage-1-project-memory-authorization)

- [ ] TASK-023-PYBOT — PyBot English NLP Feasibility Audit · รอ Source snapshot ที่ Owner อนุญาต [H-160](#h-160--task-023-pybot-pybot-english-nlp-feasibility-audit)
- [ ] TASK-023C — Comparative Language Architecture Experiment · ต้นแบบแยกสำหรับตรวจอิสระ · Translation Bridge รอ engine ที่อนุญาต [H-161](#h-161--task-023c-comparative-language-architecture-experiment)

**สถานะระบบ** Terminal Chat ใช้ Conversational Session พร้อม Name Memory, Legacy Engine และ contextual analysis ตามเส้นทางที่รองรับ Manual Review ของ TASK-012 ยัง Pending 32/32 รายการ [สถาปัตยกรรมปัจจุบัน](#5-สถาปัตยกรรม-ai-ของเรา) · [รายงาน TASK-012](reports/v0.1-development-evaluation.md)

**TASK-022 OPEN** Phase 3 Partial Understanding & Natural Clarification ผ่านการตรวจ Local ในขอบ Phase 3 และรอ Owner Verification กับ Independent Review. [H-194](#h-194--featv01-contextual-conversation--task-022-phase-3)

**Semantic Session Memory · Implemented and integrated** Experimental Pilot ใช้หลักฐานร่วมกับ Grammar, Session และ Dialogue Planner เพื่อจำ เรียกคืน และแก้ข้อมูลใน RAM. TASK-022 คง OPEN รอ Owner Verification และ Independent Review. [H-197](#h-197--featv01-contextual-conversation--task-022-end-to-end-session-memory)

**Multi-topic Discourse · Implemented and integrated** Pilot Track B ใช้ Focus ที่ผูก revision และลำดับหัวข้อจาก Turn ที่เผยแพร่แล้ว. Resolver ตรวจเอกลักษณ์โครงการก่อนประกอบหลาย Turn และแยกข้อคิดเห็น ความต้องการ แผน และเหตุการณ์. [H-198](#h-198--featv01-contextual-conversation--task-022-multi-topic-contextual-conversation)

**Lexical Evidence Preservation · Implemented and integrated** Pilot Track B ส่งขอบคำ exact จาก Word List และ WordNet ในรอบกู้ทางอ่านที่ไม่มี Candidate เดิม. เฉพาะ Graph witness ที่มีสิทธิ์ในกรอบความชอบจึงสร้างผลอ่านเชิงความหมายในเส้นทางใหม่. [H-200](#h-200--featv01-contextual-conversation--task-022-milestone-1-lexical-evidence)

**Semantic Sufficiency and Dialogue Continuity · Implemented and integrated** Pilot Track B ใช้ reviewed overlay กับผลอ่านเดิมที่ยังไม่ครบ และรักษาความหมายที่ยืนยันแล้วผ่าน Candidate Admission. Adapter ใช้หลักฐานจากคำถามหรือเหตุการณ์รับสิ่งของที่เผยแพร่แล้วกับคำตอบ Turn ถัดไป. [สัญญา](docs/task-022-m2-semantic-continuity.md)

**อ่านสถาปัตยกรรมปัจจุบัน** เริ่มจาก [ขอบเขตและสถาปัตยกรรม](#5-สถาปัตยกรรม-ai-ของเรา) และ [แผนที่เอกสาร](#65-แผนที่เอกสาร). หลักฐานการตรวจและสถานะของแต่ละรอบอยู่ใน [Development History](#11-development-history-บันทึกเพิ่มตามงานจริง).

## 1. วัตถุประสงค์และขอบเขต

พัฒนา Rule-based AI ภาษาไทยด้วย Python ขึ้นเอง เพื่อจำแนกเจตนา ทำความเข้าใจบริบท ตรวจจับสัญญาณความเสี่ยงจากการหลอกลวง อธิบายเหตุผล และแนะนำวิธีป้องกัน โดยไม่ใช้ LLM เป็นแกนประมวลผลขณะทำงาน ใช้ Codex เป็นเครื่องมือช่วยพัฒนาเท่านั้น

โครงการมีสองส่วน: (1) AI Engine เป็นผลงานหลัก (2) Application ที่นำ AI ไปใช้งานจริงเมื่อผ่านเกณฑ์ที่ตกลงกับอาจารย์แล้ว รูปแบบผลิตภัณฑ์ยังไม่กำหนด

คำถามวิจัยเบื้องต้น: การปรับปรุงกฎและการประมวลผลภาษาไทยแบบวนซ้ำเพิ่มความถูกต้องในการจำแนกเจตนาและความเสี่ยงได้เพียงใด ภายใต้ข้อจำกัดด้านทรัพยากรและความสามารถในการอธิบายผล

| ประเด็น | สถานะ |
| --- | --- |
| แนวคิดพัฒนา AI เองเพื่อป้องกันการหลอกลวง | ได้รับความเห็นชอบจากอาจารย์ 27 พ.ย. 2569 |
| Python, Rule-based, Terminal, Automated Test, Codex, ศึกษา PyBot | แนวทางโครงการตาม PROJECT_CONTEXT.md |
| Git โดยเจ้าของโครงการเท่านั้น และพัฒนาทีละ Branch | ข้อตกลงการทำงานกับเจ้าของโครงการ |
| DESIGN.md ภาษาไทย ยกเว้นศัพท์เทคนิค และบันทึก History ตาม Branch | ข้อตกลงการทำงานกับเจ้าของโครงการ |
| โครงสร้าง Branch, สถาปัตยกรรมย่อย, Acceptance Criteria ในเอกสารนี้ | ข้อเสนอเพื่อทบทวน ไม่ใช่สิ่งที่อาจารย์อนุมัติทั้งหมด |
| ชื่อทางการของงานวิจัย ประเภทภัย เกณฑ์เชิงตัวเลข ผลิตภัณฑ์ NLP/OCR/Speech-to-Text | ยังไม่ตัดสินใจ |

ไม่เริ่ม Frontend, Backend API, Database, Docker, Cloud LLM, Deployment หรือ ML Framework ในต้นแบบแรก เริ่มจาก Python Standard Library และเพิ่ม Dependency เฉพาะเมื่อมีหลักฐานว่าจำเป็นและได้รับอนุมัติ ไม่สร้างฟังก์ชันหลอกลวงคนจริง

## 2. หลักฐานและเอกสารต้นทาง

- `PROJECT_CONTEXT.md` ฉบับ 27 พ.ย. 2569: บริบทโครงการหลัก ขอบเขตและ Roadmap เดิม (ควรเก็บสำเนาใน Repository เมื่อเริ่มงาน หากเจ้าของโครงการอนุญาต)
- ผล Terminal ที่เจ้าของโครงการส่งในบทสนทนา: Environment Inspection สองชุด วันที่ 27 พ.ย. 2569
- `TASK 001 — รายงานสถาปัตยกรรม Hugging Face PyBot`: รายงานที่ Codex ส่งกลับในไฟล์ข้อความแนบ วันที่ 27 พ.ย. 2569; เสนอให้เก็บรายงานฉบับเต็มไว้ใน `docs/research/pybot-study.md` พร้อมแหล่งอ้างอิงเมื่อสร้าง Repository โดยไม่เก็บข้อมูลส่วนตัว
- ข้อตกลงการทำงานล่าสุดในบทสนทนา: ผู้ใช้จัดการ Git เอง ChatGPT เขียน Prompt และ Codex ดำเนินงานตามขอบเขต

ข้อมูลเกี่ยวกับ PyBot ในเอกสารนี้สรุปจากรายงาน Codex ไม่ใช่การตรวจสอบซอร์สทุกบรรทัดซ้ำโดย ChatGPT ไม่ได้รัน PyBot ในการศึกษา TASK-001 และไม่มีการรับรองตัวเลข Benchmark ของ PyBot หรือของ AI เรา

## 3. ผลการตรวจสอบสภาพแวดล้อม (Phase 1)

| รายการ | ผลที่รายงานจาก Terminal |
| --- | --- |
| macOS | 27.2.1 (26B131) |
| สถาปัตยกรรม / CPU | arm64 / Apple M4 |
| RAM | 16 GiB |
| Python | 3.14.8 (`/opt/homebrew/bin/python3`) |
| Pip | 26.2.1 |
| Git | 2.54.0 (Apple Git-157) |
| Codex CLI | 0.172.0 |
| Authentication | Logged in using ChatGPT |
| Workspace | `~/Project` มีอยู่แล้ว |
| Standard Library | Import `sys`, `re`, `json`, `unittest`, `venv`, `unicodedata` สำเร็จ |
| Pseudo Terminal | ผ่านการทดสอบด้วย `zsh -f` |
| พื้นที่จัดเก็บ | ว่าง 7.7 GiB, Capacity 97% ตาม `df -h` ณ เวลาตรวจ |

ข้อจำกัด: พื้นที่เหลือน้อย แต่ต้นแบบ Standard Library ขนาดเล็กเริ่มได้ ควรตรวจพื้นที่ก่อนสร้างไฟล์จำนวนมาก คำเตือนเดิมของ Zsh/Spaceship มีแนวโน้มเกี่ยวข้องกับการตั้งค่า Shell แต่ยังไม่ทราบสาเหตุแน่ชัด ไม่ต้องลบไฟล์หรือแก้ Shell ตอนนี้ ผล Import ไม่ใช่การยืนยันว่าโปรแกรมทุกส่วนทำงานแล้ว

## 4. กรณีศึกษา PyBot (Phase 2 / TASK-001)

Repository: https://github.com/huggingface/pybot\
Revision ที่ Codex รายงานว่าตรวจ: `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e`\
Source revision ที่ CLI ระบุ: `24cbc0439e07fd015c0747ab3be6e782a42b5c5b` (Codex รายงานว่าไม่พบใน API ของ Repository สาธารณะ)

### 4.1 ข้อค้นพบจากรายงาน

- Runtime ใช้ Python Standard Library; `pyproject.toml` ประกาศ Python >= 3.8 และไม่มี Runtime Dependencies; build dependency เป็นอีกเรื่องหนึ่ง
- รายงานนับไฟล์ทั้งหมด 537 ไฟล์ โดยมี Python 528 ไฟล์ใต้ `bot/` และ 636,551 บรรทัดรวมบรรทัดว่างและ Comment
- Runtime ค้นและจัดลำดับโมดูลด้วย Priority เรียก `observe` เพื่ออัปเดต State, เรียก `respond` เพื่อเสนอ Candidate, ใช้ Arbiter เลือกคำตอบและ State ของผู้ชนะ แล้วเรียก `after` และบันทึก Turn; การทำสำเนา State มีข้อยกเว้นตามรายงาน
- Understanding ใช้ Normalization, Keyword, Regex, Intent และ Context; Memory สกัด Fact และบันทึกการเปลี่ยนค่า; Knowledge ใช้ Entry, Guard, Index และการจัดอันดับ; Response ใช้ Template, Pool, ฟังก์ชันและ Fallback
- ไม่พบ LLM inference ในเส้นทางตอบที่รายงานตรวจ; ขั้นพัฒนาใช้ Coding Agent และผลประเมินที่ผู้เผยแพร่รายงานใช้ LLM Judge ซึ่งต่างจาก Runtime
- ชุดทดสอบสาธารณะที่ตรวจพบมี `tests/test_cli.py` จำนวน 12 Test Methods ไม่พบ Benchmark Harness และชุดข้อมูลพัฒนาภายในใน Snapshot ที่ตรวจ
- SmolTalkBench มี 1,000 English Single-turn Prompts; README รายงาน Win Rate จาก 0% เป็น 26% แต่ไม่สามารถยืนยันซ้ำหรือใช้แทน Intent Accuracy ภาษาไทย, Context Accuracy หรือ Scam Detection Accuracy ได้
- License ที่รายงานพบคือ Apache 2.0 หากนำโค้ดมาแจกจ่ายต้องปฏิบัติตามเงื่อนไข License และ Attribution ที่เกี่ยวข้อง โครงการเราตั้งใจเขียน Implementation ใหม่ ไม่คัดลอกกฎหรือคลังคำตอบของ PyBot และจะพิจารณา License ของโครงการเองแยกต่างหาก

### 4.2 เส้นทางการทำงานโดยสรุป

```mermaid
flowchart TD
    A[CLI รับข้อความ] --> B[Observe บน State ร่วม]
    B --> C[Respond เสนอ Candidates]
    C --> D[Arbiter เลือกคำตอบ]
    D --> E[After และบันทึก Turn]
    E --> F[CLI แสดงผล]
```

### 4.3 กรณีศึกษาเรื่องรูปประโยค

| ข้อความสมมติ | ผลจาก Static Analysis ของ Codex |
| --- | --- |
| `My name is Poopa` | กฎแนะนำตัวมีส่วน `is` ที่ตรง Pattern สกัดชื่อและบันทึก Fact ได้ตามเส้นทางที่ศึกษา |
| `my name poopa` | ขาดส่วนที่ Regex ต้องการ จึงไม่สร้าง Fact ชื่อใหม่ผ่านเส้นทางแนะนำตัวที่ตรวจใน Session ใหม่ |

Regex หลักใช้ `re.I` จึงไม่ใช่เพราะตัวพิมพ์ใหญ่/เล็กเพียงอย่างเดียว หากใช้ Session เดียวกัน อาจมีชื่อเดิมค้างอยู่ ผลข้างต้นไม่ใช่ผลรันใหม่ ไม่ทราบข้อความตอบสุดท้ายหรือโมดูลผู้ชนะจริง

บทเรียน: ต้องทดสอบประโยคที่มีเจตนาเดียวกันแต่รูปต่างกัน ภาษาไทยไม่เว้นช่องว่างทุกคำ มีการละประธาน คำลงท้าย ภาษาพูด คำย่อและคำปฏิเสธ จึงไม่ควรแปลกฎอังกฤษตรง ๆ

### 4.4 แนวทางถ่ายทอดความรู้

| นำมาประยุกต์ | ยังไม่ใช้ในต้นแบบแรก |
| --- | --- |
| แยก Normalization, Matching, State Update, Response | ระบบค้นหาโมดูลแบบ Dynamic จำนวนมาก |
| กฎมี Rule ID และลำดับที่ตรวจสอบได้ | Deepcopy State ให้ทุก Candidate |
| เก็บข้อความต้นฉบับและรูปที่ปรับแล้วแยกกัน | คลังความรู้ทั่วไปและกฎภาษาอังกฤษของ PyBot |
| ทดสอบ Intent, Fallback และ Context ตามเวอร์ชัน | ใช้ LLM Judge เป็น Metric หลัก |
| เพิ่ม Knowledge Entry และ Index เมื่อจำเป็น | สร้างระบบขนาดใหญ่ก่อนพิสูจน์ Baseline |

Codex เสนอ Memory ใน V0.1; เอกสารนี้เสนอคง Roadmap เดิม โดยเพิ่ม Memory ใน V0.5 เพื่อแยกผลของแต่ละความสามารถชัดเจน ต้องทบทวนก่อนเริ่ม Implementation

### 4.5 แหล่งอ้างอิงสำหรับตรวจซ้ำ

ลิงก์ต่อไปนี้มาจากรายงาน Codex ที่แนบ ไม่ได้ยืนยันใหม่ทุกลิงก์ในขั้นจัดทำเอกสารนี้:

- [README](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/README.md) และ [LICENSE](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/LICENSE)
- [Commit](https://github.com/huggingface/pybot/commit/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e), [Tree](https://api.github.com/repos/huggingface/pybot/git/trees/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e?recursive=1), [pyproject.toml](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/pyproject.toml)
- [Runtime — Turn](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/runtime.py#L82-L120)
- [Name Patterns](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/facts.py#L275-L309), [Memory Store](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/memory_store.py#L875-L891)
- [Arbiter](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py#L1014-L1072), [Knowledge Lookup](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L4649-L4694)
- [CLI Tests](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/tests/test_cli.py), [SmolTalkBench](https://huggingface.co/datasets/HuggingFaceSwarms/SmolTalkBench/raw/e4bc258ec8b9380f5fa79725285a13ffa2c07670/README.md), [Unicode UAX #29](https://www.unicode.org/reports/tr29/tr29-49.html#Conformance)

ยังไม่ยืนยันเวลาในการตอบ RAM ความเข้ากันได้ขณะรันบนเครื่องโครงการ หรือ Benchmark ซ้ำของ PyBot ตามรายงาน TASK-001 ไม่มีการติดตั้ง แก้ไฟล์ Clone รันโค้ดที่ดาวน์โหลด หรือใช้ Git; เป็นการรายงานของ Codex ไม่ใช่ Audit ระบบไฟล์อิสระ

เอกสารต่อยอดจาก TASK-004-R4 รวบรวม Static Source Trace ที่ตรวจซ้ำจาก Public Snapshot ตาราง Mapping เหตุผลที่เลือกและไม่เลือกแนวทาง รวมถึงคำถามสำหรับนำเสนอ [PyBot Reference Mapping และเหตุผลด้านสถาปัตยกรรม](docs/pybot-reference-and-design-rationale.md)

## 5. สถาปัตยกรรม AI ของเรา

### 5.1 Prototype V0.1

| เส้นทาง | องค์ประกอบและขอบเขต |
| --- | --- |
| **Implemented and integrated · Production** | `run_chat.py` รับอินพุตและส่งผลผ่าน `thai_ai.conversation`. API ใช้ Name Memory, Legacy Engine หรือ Context Adapter กับ Linguistic Analyzer/Response Planner ตามหลักฐานและลำดับสิทธิ์. |
| **Standalone · Core Python APIs** | `process_text()` ให้ Intent เดียวและผลตอบ. `decide()` ให้เหตุผลการเลือก. Analyzer/Planner และ Name Memory Session มีจุดเรียกแยกสำหรับผู้เรียกที่ถือ state เอง. |
| **Experimental · Thai Pilot** | `experiments/thai_pilot` คืน analysis และ plan ผ่าน `analyze()`. CLI ค่าเริ่มต้นเรียกแบบ Standalone. `--multi-turn` ใช้ publication lifecycle ของ Conversation API และถือ structured store แยก. |

[แผนภาพภาพรวมและคำสั่งใช้งาน](README.md#system-architecture) · [Engine contract](#54-engine-integration-contract-v01) · [Pilot evidence flow](#57-thai-pilot-report-integration--การส่งหลักฐานถึงคำตอบ)

### 5.2 เป้าหมายสถาปัตยกรรมระยะยาว

**Future work · เป้าหมายสถาปัตยกรรมระยะยาว**

```mermaid
flowchart TD
    A["Thai Input · ข้อความภาษาไทย"] --> B["Normalization · เตรียมข้อความ"]
    B --> C["Intent and Context · เจตนาและบริบท"]
    D["Session State · สถานะการสนทนา"] <--> C
    C --> E["Rule Engine · ประมวลผลตามกฎ"]
    F["Knowledge Base · ฐานความรู้พร้อมแหล่งอ้างอิง"] --> E
    E --> G["Risk Assessment · ประเมินความเสี่ยง"]
    G --> H["Explanation and Advice · อธิบายและให้คำแนะนำ"]
    H --> I["CLI or Application · ช่องทางใช้งาน"]
    J["Independent Tests · ชุดทดสอบอิสระ"] --> E
    J --> K["Benchmark Report · รายงานผลประเมิน"]
```

Risk Result ควรมีระดับความเสี่ยง ประเภทที่เกี่ยวข้อง Rule ID หลักฐาน และคำแนะนำ ไม่แสดงคะแนนเป็นความน่าจะเป็นว่าบุคคลเป็นมิจฉาชีพเมื่อยังไม่ผ่าน Calibration; การไม่พบสัญญาณไม่ได้แปลว่าปลอดภัย ไม่พบข้อมูลเพียงพอให้ Abstain หรือถามเพิ่ม

#### ทิศทาง Cross-platform ที่เจ้าของโครงการอนุมัติ

- เป้าหมายระยะยาวคือรองรับ Android, iOS, Desktop และ Web โดยพิจารณา On-device Processing ตามข้อจำกัดของแต่ละแพลตฟอร์ม ใช้ Python เป็น Reference Implementation สำหรับศึกษาและพัฒนาพฤติกรรม AI ในระยะนี้ ภาษาสำหรับ Production ยังรอผลศึกษา
- ศึกษา Python, Rust, C++, Kotlin/Java และทางเลือกอื่นตามความเหมาะสม ใช้ผลทดลองเทียบความถูกต้องของภาษาไทย เวลา/ภาระ CPU หน่วยความจำ ขนาด Library ความปลอดภัย การเชื่อมต่อแพลตฟอร์ม และต้นทุนบำรุงรักษา Mobile Native Library และ Rust เป็นข้อเสนอของอาจารย์วันที่ 30 พฤศจิกายน 2569 การเลือกภาษายังรอหลักฐานจากการทดลอง
- ใช้ Behavioral Specification, Regression Tests และ Python Reference ตรวจความเทียบเท่าของ Engine หากเปลี่ยนภาษา โดยเทียบเวอร์ชันและนโยบาย Unicode, พฤติกรรม Regex แบบเต็มช่วง และการแปลง Evidence Span ให้ตรงพิกัด Unicode code points แบบครึ่งเปิดใน Matching Text
- TASK-016 ส่งมอบ Terminal Chat กับ Feedback Export และศึกษาการแชร์ Core ข้ามแพลตฟอร์มบนเอกสารและ Python Reference การทดลอง PoC, Benchmark และการเลือกภาษาสำหรับ Production ยังอยู่ในอนาคต เริ่มพิจารณา Scam Detection เมื่อพื้นฐานภาษาไทยและบทสนทนาผ่านเกณฑ์ที่ตกลงกับเจ้าของโครงการ [Feasibility Research](docs/cross-platform-feasibility.md) · [เกณฑ์ความพร้อมบทสนทนา](docs/v0.1-thai-conversation-quality.md#conversation-readiness-ก่อนพิจารณา-scam-detection)

### 5.3 โครงสร้าง Repository

| พาธ | หน้าที่ |
| --- | --- |
| [thai_ai/](thai_ai/) | Core, กฎภาษาไทย และ Python Session API |
| [run_chat.py](run_chat.py) · [terminal_feedback.py](terminal_feedback.py) | Terminal Chat และ Feedback Export |
| [tests/](tests/) · [scripts/](scripts/) | Regression, Test Runner, Evaluator และเครื่องมือทดลอง |
| [datasets/](datasets/) · [reports/](reports/) | Development/Regression Sets และผลการทดลองตามรอบ |
| [docs/](docs/) | สัญญาพฤติกรรม งานวิจัย และข้อมูลอ้างอิง |

### 5.4 Engine Integration Contract V0.1

TASK-011 ประกอบ `thai_ai.engine.process_text(text, *, rules=...)` ให้คืน frozen `thai_ai.result.Result` ผู้เรียกใช้ชุดกฎเริ่มต้น หรือส่ง tuple ของ `Rule` ผ่าน keyword `rules` ชุดใน TASK-011 มีแปดกฎ ส่วน `matching._DEFAULT_RULES` ปัจจุบันมีสิบกฎและไม่มี explicit UNKNOWN `EMPTY_INPUT` มาจาก Input Routing [Engine entry point](thai_ai/engine.py) · [Default Rules](thai_ai/matching.py)

| ขั้น | ข้อมูลเข้า → ออก | สัญญาข้อผิดพลาด |
| --- | --- | --- |
| Registry | tuple ของ Rule → `RuleRegistry` ที่ตรวจแล้วหนึ่ง instance ต่อการเรียก | `RuntimeError` จาก Configuration เกิดก่อนอ่าน Input |
| Validation และ Normalization | Raw built-in str → `_NormalizedText` พร้อม Raw, Matching Text และ kind เรียก `normalize_text` ครั้งเดียว ซึ่งตรวจ Raw ก่อน `strip() + NFC` | ส่งต่อ `TypeError` หรือ `ValueError` พร้อมเหตุและ raw code-point offset ตาม Policy |
| Routing และ Collection | `empty`/ `format_only` → Decision Record ของ Input path โดยตรง ส่วน `content` → Exact/Regex fullmatch, Guards, Candidate และ Role Evidence จาก Matching Text พร้อม registry เดิม | ส่งต่อข้อผิดพลาดของ Matcher หรือ Guard และข้ามทั้งคู่ใน early paths |
| Resolver | Candidate, Role Evidence, ความยาว Matching Text และ registry เดิม → frozen Decision Record | ส่งต่อข้อผิดพลาดของ Configuration, Candidate, Evidence หรือ Resolver |
| Response และ Result | Decision Record และ registry instance เดิม → Template ตาม R6 และ Response Amendments → `Result(intent, response, rule_id)` | ส่งต่อข้อผิดพลาดของ Decision, Registry, Template หรือการสร้าง Result โดยรักษา Exception เดิม |

Engine แชร์เส้นทางตั้งแต่ Normalization ถึง Decision กับ `decide()` เพื่อรักษา Routing และนโยบายเดิม พิกัดหลักฐานอยู่ใน Matching Text ส่วน JSON เป็นหน้าที่ของผู้เรียกและใช้ `null` สำหรับ `rule_id=None`

กรณี ZWSP เดี่ยวในฐาน R6 อยู่ใน path `format_only` คืน `UNKNOWN` และใช้ Template `unknown_format_only` ส่วน `no_match` ใช้เมื่อการจับคู่และ Guards ไม่ได้ Candidate ที่ผ่านเงื่อนไข ข้อความสรุปที่เรียก format-only ว่า fallback แบบ no-match อยู่ใน Regression Specification ฐาน R6 ที่ตัวประเมินตรวจ SHA-256 ปัจจุบันให้อ่านคู่กับกรณี R6 ที่อนุมัติและ amendments [R6 Approved Outcomes](docs/v0.1-regression-spec.md#approved-outcomes-และ-open-decisions) · [TASK-013](datasets/regression/v0.1-task-013-amendment.json) · [TASK-014](datasets/regression/v0.1-task-014-amendment.json) · [TASK-015](datasets/regression/v0.1-task-015-amendment.json) · [TASK-015-R3 Responses](datasets/regression/v0.1-task-015-response-amendment.json)

### 5.5 Terminal Chat และ Feedback

`prepare_turn()` สร้างข้อเสนอจาก immutable snapshot. `accept_turn()` ตรวจ TurnKey, generation และ version ก่อนยืนยัน Name transition และออก ticket. `deliver_reply()` ตรวจ write count และ flush ก่อนสร้าง published context. การส่งที่ไม่ยืนยันไม่ทำให้คำถามจาก ticket นั้นเป็น antecedent. Terminal เก็บคู่ที่ผ่านเงื่อนไขในประวัติ RAM สำหรับการเรียกดูหรือส่งออก.

Opt-in Pilot ให้ Name route มาก่อน. Memory constructions ตรวจหลักฐานจาก Turn ปัจจุบันกับ Snapshot และ license จาก Grammar. Discourse context ผูก entity และ revision กับ Turn ที่เผยแพร่สำเร็จ. Planner ใช้ผล Admission หรือ Retrieval เพื่อเลือกการตอบและถามชี้แจง. Reducer ผูก write proposal กับ exact Store และยืนยันหลัง receipt. `SIMULATE` ใช้ค่าเดิมคำนวณชั่วคราว พร้อมเป็นตัวอ้างของสิ่งของใน Turn ถัดไป. [สัญญา publication](docs/v0.1-context-adapter-r2-contract.md#2-publication-lifecycle-และ-recovery) · [สัญญา Pilot Memory](docs/task-022-integrated-contextual-conversation-contract.md#9-implemented-session-behavior) · [แผนภาพปัจจุบัน](README.md#system-architecture)

Multi-topic ใช้ Focus และ ticket เดิม พร้อมดัชนีเฉพาะการเปิดหัวข้อโครงการที่เผยแพร่แล้ว. ดัชนีถือ entity, label และ Source. Slot values ทั้งหมดอยู่ใน Semantic Store เดียว. Explicit reentry ผูก topic ที่พักไว้ได้ ส่วนการใช้คำอ้างใน Turn ถัดไปต้องตรวจ compatibility กับ active revision. ข้อความต่อเนื่องที่ผ่าน admission ใช้ `DISCOURSE` และบันทึก antecedent ใน Source. คำถามเชิงประวัติใช้ immediate predecessor ที่ยังเก็บอยู่. [Discourse และ Reference Contract](docs/task-022-multi-topic-contract.md)

รายงาน Legacy-only ใช้ v1 รายงานที่มี Name Memory ใช้ v2 และเมื่อมี contextual reply ใช้ v3 ทุกแบบคำนวณ `engine.source_sha256` ตอนสร้าง Preview โดยเรียงไฟล์ `.py` ใน Core ตามพาธเทียบกับ `thai_ai/` แล้วป้อนพาธ POSIX แบบ UTF-8, NUL และ SHA-256 แบบไบต์ของแต่ละไฟล์เข้า digest ค่า `engine.commit` เป็น `null` Hash อ้าง source บนดิสก์ ณ เวลานั้น การยืนยัน loaded runtime และ revision มีขั้นตรวจแยกใน Development Runner [v1](docs/feedback-schema-v1.json) · [v2](docs/feedback-schema-v2.json) · [v3](docs/feedback-schema-v3.json) · [Source fingerprint](terminal_feedback.py)

### 5.6 Name Memory ผ่าน Python Session API

`thai_ai.session` เก็บชื่อเรียกหนึ่งค่าต่อ Session ผ่าน immutable snapshot ใน RAM `new_session()`, `transition()` และ `reset_session()` แยกจาก Engine แบบข้อความเดี่ยว Caller ถือ State และตรวจ Session ID, generation และ revision ก่อน commit หรือเผยแพร่ผล API รองรับการบอกชื่อ เรียกคืน ยืนยัน และแก้ไขตามกรอบที่ระบุ รวมการถามกลับเมื่อหลักฐานไม่พอ การถอนเฉพาะชื่ออยู่ในงานอนาคต ส่วนบริบททั่วไปอยู่ใน API `thai_ai.conversation` [Name Memory Contract](docs/v0.1-name-memory-contract.md) · [Amendment R5.1](docs/v0.1-name-memory-contract.md#amendment-r51) · [ตัวอย่าง API](README.md#name-memory-ผ่าน-session-api)

### 5.7 Thai Pilot report integration · การส่งหลักฐานถึงคำตอบ

**Experimental · Standalone และ opt-in multi-turn** เส้นทาง Production อยู่ใน [README](README.md#system-architecture) ส่วนทิศทางพัฒนาระยะยาวอยู่ใน [5.2](#52-เป้าหมายสถาปัตยกรรมระยะยาว).

```mermaid
flowchart LR
    Text["Text view · RAW/NFC และพิกัด"] --> Origin["Analysis origin · ผูก TextView, Turn และ exact Snapshot"]
    Resources["Resource snapshot · JSONL, valency และ Project Concept Graph"] --> Origin
    Origin --> Lattice["Lexical lattice · ทางแบ่งและ sense"]
    Resources -->|lexical licenses และ class paths ที่ตรวจแล้ว| Grammar["Shared Clause Evaluator · ประกอบ typed roles"]
    Lattice --> Parent["Construction dispatch · ตรวจขอบและสิทธิ์ของ clause"]
    Parent --> Grammar
    Grammar -->|lexical edge identity, scope, cue และสิทธิ์ประเมิน| ClauseCache["Clause cache · ถือ lexical edges ภายใน Analysis"]
    ClauseCache -->|reuse reading พร้อมหลักฐานเดิม| Grammar
    Lattice --> Proof["Noun proof · ใช้ exact lemma และ role anchor"]
    Index["Thai OMW and Princeton index · lemma และ taxonomy"] --> Proof
    Lattice -->|Track B ไม่มี candidate และมีช่วง OOV| Boundary["Resource boundaries · Word List และ WordNet พร้อมพิกัด"]
    Boundary -->|ทวนทางแบ่ง| Grammar
    Boundary -->|อนุญาตเมื่อผ่านทั้ง sense และ THEME license| Proof
    Index --> Inspect["Diagnostics · รูปคำ association และหลักฐาน"]
    Proof -->|ตรวจ Grammar ซ้ำเมื่อยังไม่มีผลครบ| Graph["Graph reparse · inferred edge และนโยบาย clause ของ Analysis เดิม"]
    Graph -->|ผลครบตามสัญญาเดิม| Intake["Candidate registration · ผูกเจ้าของกับ Analysis และ Turn ก่อนเลือก"]
    Graph -->|counted ACQUIRE/THEME และ clause อิสระ| Binding["Proof validation · ตรวจเจ้าของและขอบของหลักฐาน"]
    Grammar --> Composition["Clause and Relation Composition · ตรวจ endpoint และแยก cue จากเนื้อหา"]
    Grammar --> Help["Help composition · ผูกผู้ช่วย ผู้รับ ขอบปฏิเสธ และ Speech Act"]
    Help --> Frame
    Grammar --> Situated["Event roles · ผูกหัวคำและตัวเชื่อมกับจุดหมาย สถานที่ หรือผู้ร่วมกิจกรรม"]
    Situated --> Frame
    Frame -->|situated event หรือ decline ใน Track B| Claims
    Frame -->|Grammar reading ที่มี HELP_BENEFACTIVE| Claims["Construction Evidence · ผูก exact reading กับ lexical path และ Analysis เดิม"]
    Grammar --> Temporal["Temporal attachment · ผูกคำบอกเวลาอ้างอิงและแง่ลักษณะกับ Frame"]
    Temporal --> Frame
    Frame -->|reading ที่มี temporal attachment หรือ TEMPORAL link| Claims
    Grammar --> LinkedTail["Asserted LINK endpoints · คงคำลงท้ายและวรรคตอนตามหลักฐานราย Act"]
    LinkedTail -->|assessment pair แบบ opt-in| Composition
    Composition --> Frame["Frame, Act and Relation · เก็บความหมาย unknown และหลักฐาน"]
    Frame --> Intake
    Binding --> Intake
    Origin --> Intake
    Intake --> Evidence["Candidate validation · ตรวจเจ้าของ, Event, classifier evidence และ Coverage"]
    Claims -->|ตรวจ claim และ identity ก่อนให้สิทธิ์| Evidence
    Text -.-> Evidence
    Evidence -->|ผ่านและบันทึก Admission ราย owner| Arbiter["Arbitration · จัดกลุ่มตามความหมายและเก็บหลักฐานรายเจ้าของ"]
    Lattice -->|หมดงบที่จำเป็น| Cutoff["Incomplete Search · คง Lexemes และหลักฐานจาก owner เดิม"]
    Grammar -->|หมดงบที่จำเป็น| Cutoff
    Evidence -.-> Cutoff
    Arbiter --> Selection["Selection validation · ตรวจดัชนีและสิทธิ์ราย Candidate ใน Analysis ปัจจุบัน"]
    Lattice -->|ค้นครบโดยไม่มีทางอ่าน| Coverage["Lexical coverage · ตรวจ adjacency และเก็บช่วง OOV"]
    Coverage -->|UNSUPPORTED| Plan
    Coverage -->|ค้นครบและมีจุดคั่นตามเงื่อนไข| ClauseDiagnostics["Clause diagnostics · ใช้ Clause Evaluator บน exact path เดิม"]
    ClauseDiagnostics --> Inspect
    Selection --> Focus["Independent focus · ยืนยัน clause และ boundary รายเจ้าของ"]
    Selection -->|direct assessment ทุก Frame ในขอบที่เลือก| Validation["Assessment admission · ทวน owner, Frame, Acts, Relation และ Coverage"]
    Focus -->|projection owner และ proof ของทางอ่านร่วม| Validation
    Text -.-> Validation
    Validation -->|typed proof หรือเหตุปฏิเสธ| Plan["Planner and Realizer · เรียบเรียงหรือเลือกงดสรุป"]
    Cutoff -->|ABSTAIN และ selection ว่าง| Plan
    Cutoff --> Inspect
    Selection -->|Event ที่เลือก| EventGrant["Frame publication grant · ตรวจ Admission และ exact Frame, Act, Relation"]
    Focus -->|Event ในกรอบอิสระ| EventGrant
    EventGrant -->|exact Frame และ Act จาก owner เดิม| Plan
    EventGrant -->|exact Frame และ Act ของเหตุการณ์ใน Track B| EverydayPlan["Everyday strategy · เลือกการตอบตาม modality, polarity และ Act"]
    EverydayPlan --> EverydayText["Thai realization · เรียบเรียงบทบาทที่เลือก"]
    EverydayText --> Adapter
    Selection -->|คู่ clause หรือ common Frame จากทุกทางอ่าน| Ack["Clause acknowledgment · ตรวจขอบจุดหรือ exact LINK ในโหมด opt-in"]
    Validation -->|selected AssessmentProof| Ack
    Ack -->|Grant ราย Frame และ relation เมื่อยืนยันทั้งคู่| Plan
    Arbiter --> Inspect
    Plan --> Inspect
    Plan -->|Track B อ่านได้บางส่วนหรือยังอ่านไม่ได้| Completion["Resource completion · ตรวจ reviewed form และรักษาความหมายเดิม"]
    Completion -->|เริ่ม Analysis ใหม่ด้วย overlay และ Turn เดิม| Origin
    Completion -->|complete owner ผ่านตรวจ| Adapter["Pilot Session Adapter · ผูก Dialogue plan กับหลักฐานสอง Turn"]
    Plan --> Adapter
    Adapter -->|current desire และ Focus จาก Turn ก่อน| ProjectAuth["Project Intent Authorization · ตรวจบทบาทของโครงการและพิกัดหลักฐาน"]
    ProjectAuth -->|ผลอ่านที่ผ่านหรือใช้แผน Pilot| Adapter
    Adapter --> Delivery["Shared publication · ตรวจ receipt ว่าส่งสำเร็จ"]
    Delivery -->|มี question หรือ acquisition ที่ผ่านสิทธิ์| Prior["Adjacent published evidence · เก็บ Analysis เดิมใน RAM หนึ่ง Turn"]
    Prior -->|ตรวจเจ้าของ question หรือ referent| Adapter
```

| หน้าที่ | Module และหลักฐานที่ส่งต่อ |
| --- | --- |
| **Text and recovery · รูปข้อความและการซ่อม** | `orthography` สร้าง TextView และ RAW/NFC spans. `lexicon` เก็บ alternate edges ส่วน `spelling` เสนอ edit ภายใต้งบและต้องผ่านหลักฐาน Grammar ก่อนยืนยัน. |
| **Knowledge · แหล่งความรู้** | `knowledge` ตรวจ schema, source, sense และ relation ก่อนสร้าง read-only snapshot. `vocabulary` ตรวจรูปคำ ส่วน `semantics` ส่ง association ให้ตรวจ. `noun_inference` ส่ง proof ให้ grammar reparse ตาม role และ anchor. |
| **Meaning · การประกอบความหมาย** | `grammar` และ `phrases` ผูกกรอบกับ argument, scope, เวลา, quantity และ boundary. Shared evaluator ใช้ grounded slots ของ S1 สำหรับ standalone quality, qualified role และอนุประโยคย่อยที่ parent ให้สิทธิ์. Frame เก็บ clause polarity ส่วน assessment เก็บ attachment, modifier polarity และ evidence refs. Candidate เก็บ Frame, Act, Relation, lexical path, references และ provenance ที่ใช้ตรวจ. |
| **Clause cache · การใช้ผลอนุประโยคซ้ำ** | `parse().simple()` ใช้ผลที่ถือ Evidence ซ้ำเมื่อลำดับ identity ของ lexical edges, scope, cue, reattach mode และสิทธิ์สร้าง assessment ตรงกัน. Entry ถือ edges ไว้ตลอดอายุ key. `analyze()` สร้าง cache ใหม่ในแต่ละ Analysis และจับกับ Knowledge snapshot ของรอบนั้น. |
| **Selection and response · การเลือกทางอ่านและคำตอบ** | `analyze()` ตรวจเจ้าของ proof และเก็บทางอ่านของ graph-backed partial ในขอบ counted `ACQUIRE/THEME/DIRECT` ที่มีจุดและ clause อิสระ. `sufficiency.independent_focus` ให้ `planner` ใช้ proposition ที่ยืนยันร่วมกัน ส่วนหลักฐานเฉพาะทางอยู่ใน candidate เดิม. เมื่อมี conflict หลังค้นครบ ผลเป็น `AMBIGUOUS` และ Planner ถามชี้แจง. |

การยืนยันความหมายอาศัย **grounded sense และ role evidence** ร่วมกัน. Lexical-only มีไว้ตรวจและไม่บัง proof ที่มีหลักฐาน. Search limit ของขั้นที่จำเป็นให้ `ABSTAIN/INCOMPLETE`. การใช้ผลกราฟแบบ partial ยังจำกัดที่โครงสร้างข้างต้น. การผูกอนุประโยคแบบอื่นและ general reference resolution ยังมีข้อจำกัด. [หลักฐาน R35](reports/thai-pilot-r35.md) · [ทะเบียนข้อจำกัด](reports/thai-pilot-r29.md#foundation-gap-register)

**Implemented and integrated · R36-S2 Phase 1 ใน Experimental Pilot** ผูก Candidate กับ Analysis และ `TurnKey` หรือ standalone invocation ใน RAM. ตรวจโครงสร้าง RAW/NFC, endpoints และข้อมูลซ้อนก่อนเลือก focus หรือรวมความหมาย. กลุ่มความหมายเดียวเก็บทะเบียนรายเจ้าของ และเลือกจากดัชนีที่ตรวจชนิด ขอบ และความซ้ำแล้ว. B1 ตรวจ assessment ก่อน Arbitration และตรวจซ้ำใน Planner. Grammar และ Admission ใช้กติกา clause roles ร่วมกันสำหรับ CAUSE/CORRECTION. สำหรับ `PARTIAL` นั้น B1 ย้อนทะเบียนเพื่อระบุ boundary ที่ใช้เลือก focus และตรวจ Relation, endpoint Acts, lexical cue และส่วนที่ยังไม่รู้ตามขอบของเจ้าของ. Direct assessment เทียบทุก Frame กับขอบในทะเบียน โดยการเลือกกรอบเดียวอย่างเจาะจงต้องผูกกับ Frame ของเจ้าของที่ขั้น Source Selection. แผน assertion ใช้ symbolic paths ใน `Plan.basis` ส่วนแผนที่งดสรุปหลายกรอบเก็บ paths ใน proof ราย Frame พร้อม Analysis Verdict เดิม. [ผลตรวจและข้อจำกัด](reports/thai-pilot-r36-s2-phase1-partial-multiframe.md)

ใน shared `PARTIAL` Arbitration ส่งเจ้าของที่ผูกกับ Projection ตั้งแต่สร้างผล. Source Selection ตรวจสิทธิ์ของเจ้าของนั้นกับ selected set. B1 ใช้ projected records ของเจ้าของเดิมและตรวจหลักฐานของทางอ่านร่วมแยกกัน. การสลับลำดับหลังตรึง Projection จึงคงเจ้าของของ `Plan.basis`. [Projection Ownership Repair](reports/thai-pilot-r36-s2-shared-partial-ownership.md)

**Implemented and integrated · R36-S2 Milestone 2 ใน Experimental Pilot** `_sequence()` ให้สิทธิ์สร้าง assessment เมื่อพบคู่ clause ที่คั่นด้วยจุดหรือ grounded `LINK/COORDINATION`. คู่สมบูรณ์ต้องมี `DIRECT/ASSERTED` หนึ่ง Frame และ `STATE` หนึ่ง Act ต่อ clause. ทั้งคู่สมบูรณ์และคู่ที่มี independent fragment ใช้ Candidate registration และ B1 ก่อน Arbitration. Planner ใช้ proof ของ focus เดียวที่ผ่านการตรวจ และงดสรุป complete multi-frame assessment พร้อมเก็บ proofs. [Behavioral Contract](docs/thai-pilot-r36-s2-grammar-composition-contract.md) · [ผลตรวจ Milestone 2](reports/thai-pilot-r36-s2-milestone-2-grammar-composition.md)

**Implemented and integrated · R36-S2 Milestone 3 ใน Experimental Pilot** Clausal path ประกอบ typed assessment กับ `PARTIAL_ARGUMENT` ได้ทั้งสองฝั่งของจุด. Parent ประกอบ unknown จาก lexical content ซึ่งแยกจาก boundary cue ตั้งแต่ก่อนลงทะเบียน Candidate. Act span ยังคงรวม punctuation tail ตามตำแหน่งเดิม. B1 ตรวจ cue, endpoints, unknown และ unresolved reference ตามเจ้าของเดียวกันก่อน Arbitration และตรวจซ้ำใน Planner. `TextView.span()` คืน RAW mapping ของ unknown ใน Analysis ที่ยังเป็น `PARTIAL`. [หลักฐานและข้อจำกัด Milestone 3](reports/thai-pilot-r36-s2-milestone-3-partial-boundary-integrity.md)

**Proposed · P0 Fragment Authority และ Source Coverage** กำหนดให้ตรวจสิทธิ์ของ fragment role จาก predicate, construction และ lexical evidence ของ Candidate และตรวจเนื้อหาต้นฉบับก่อนให้สิทธิ์แข่งขัน. เสนอใช้หลักฐานจาก owner เดียวกันทวนที่ B1 และ Planner โดยรักษา independent focus และ Analysis Verdict. [Contract](docs/thai-pilot-r36-s2-p0-fragment-contract.md) · [Test-first Matrix](docs/thai-pilot-r36-s2-p0-fragment-test-matrix.md)

**Proposed · P0 Contract Repair** แยก predicate authority จาก argument evidence และผูก valency กับ snapshot ของ Candidate. ตรวจ Source Coverage ทั้ง TextView และเชื่อม RAW/NFC ราย component ก่อนจัดอันดับ. Semantic Oracle ตรวจข้อยืนยันที่ส่งถึง Realizer และแยกการประเมิน surface โดยคน. [สัญญาและ Transfer Evidence](docs/thai-pilot-r36-s2-p0-fragment-contract.md#predicate-authority-และ-argument-evidence) · [หลักฐานและ Frozen Fixture Proposal](reports/thai-pilot-r36-s2-p0-contract-repair.md)

**Proposed · P0 Contract Closure** แยก Frozen Coordinate Oracle จาก licensed Ownership Oracle และกำหนด diagnostic paths ของ snapshot, predicate license, valency และ argument ภายใต้ selected owner. Companion tests ตรึง Expected RED สำหรับ trace และ authority ที่ขาด. การย้าย Frozen Fixtures รอตรวจรับ. [Trace Contract](docs/thai-pilot-r36-s2-p0-fragment-contract.md#knowledge-snapshot-binding) · [Closure evidence](reports/thai-pilot-r36-s2-p0-contract-closure.md)

**Proposed · P0 Non-Frozen Authority Fixtures** คง Frozen S2 ทั้งชุด. เทสต์ใหม่ใช้ Candidate ที่ parse จาก bundled resources สำหรับ Predicate Authority, Argument Evidence และ Snapshot Binding แล้วแยก controlled registration/handoff กับ coordinate fixture. ใช้ READ complement A/B ใน RAM ทวนข้อกำหนดเดียวกันโดยคง Runtime เดิม. [Test contract](docs/thai-pilot-r36-s2-p0-fragment-contract.md#non-frozen-authority-fixtures) · [ผลตรวจ](reports/thai-pilot-r36-s2-p0-nonfrozen-fixtures.md)

**Proposed · P0 Gate Compatibility** การแยก Coordinate และ legacy route ช่วยรักษาพิกัดกับ diagnostic envelope. Frozen typed partial positives ที่ขาด predicate ยังมี oracle ให้ B1 รับ จึงต้องให้ Owner ตัดสิน compatibility contract ก่อนเปิด Gate ที่ intake และ Planner. [Compatibility Audit](reports/thai-pilot-r36-s2-p0-frozen-compatibility-audit.md) · [Call-site Matrix](reports/thai-pilot-r36-s2-p0-frozen-compatibility-matrix.md)

**Proposed · TASK-022 Independent Proof Separation** แยก assessment semantics (S), fragment Role (R), independent boundary (B) และ whole-source coverage (C). Planner ใช้ S+B+C ของ selected owner เดียวกัน และเพิ่ม R เมื่อ claim พึ่ง licensed slot. เก็บ local S ที่หลักฐานครบแม้ assertion ตก. Native role-free, exact Frozen/P0-F02 admission และ trusted snapshot ingress ยังรอ Owner ตัดสิน. [Contract และ dependency diagram](docs/thai-pilot-independent-proof-contract.md#semantic-admission-and-publication-gate) · [Controlled evidence](reports/thai-pilot-semantic-admission-gate-reconciliation.md)

**Proposed · TASK-022 Snapshot Authority** แยก Resource Digest, canonical Graph Fingerprint และ Snapshot Identity หลังรวม overlays. Trusted AnalysisOrigin ผูก Candidate ownership และ component provenance ก่อน Arbitration. Planner ใช้ S+B+C สำหรับ independent assertion และเพิ่ม R ตาม dependency. Clause Cache คง reuse ใน Analysis/snapshot/policy เดิม. P0-F02 เป็น Normative Safety Contract และ Frozen S2 ใช้เป็น Historical Baseline ตาม Owner decision. ชุด TASK-022C บันทึกช่องว่างของ wire ปัจจุบัน. [ผล Test-first RED](reports/NORMATIVE_EXACT_WIRE_TEST_FIRST_RED.md) [Contract และ Mermaid](docs/thai-pilot-snapshot-authority-contract.md) · [Final Matrix](docs/thai-pilot-snapshot-authority-test-matrix.md)

**Proposed · TASK-022D Foundation Repair** ให้ finalized Snapshot/Analysis ออก authority ก่อน lattice แล้วตรวจ Evidence lineage, RAW/NFC ราย component และ C ทั้ง TextView ก่อน Arbitration. B1 แยก S/R/B และ claim dependencies. Planner ใช้ selected proof เพื่อออก publication grant. Clause Cache ต้องคุม scope ตั้งแต่ lookup. ข้อเสนออิง RED ที่รันซ้ำและ probes แบบเปลี่ยนทีละเงื่อนไข. [Dependency graph และ repair order](reports/NORMATIVE_RED_ROOT_CAUSE_CONSOLIDATION.md#6-proposed-central-repair-architecture)

**Implemented and integrated · TASK-022E Experimental Pilot** Compiler ออก Snapshot Authority เมื่อรวม policy, valency, complements และ graph. Analysis ผูก exact lexical lineage และ Turn. Candidate registration ตรวจ Role, whole-source coverage และ RAW/NFC ราย component ก่อน Arbitration. Planner รับ typed S/R/B/C แล้วออก grant สำหรับ exact Frame หรือ ABSTAIN โดยคง local proof. Clause Cache แยก Snapshot/Analysis scope. Normative 39 RED เป็น PASS แต่ Frozen S2 มี incompatibilities นอกกลุ่มที่ Owner รับรอง. สถานะ Foundation Repair ยัง NEEDS_REVISION. [กลไกและผลตรวจ](reports/CENTRAL_FOUNDATION_RUNTIME_REPAIR.md)

**Implemented and integrated · TASK-022G Experimental Pilot** Coverage ledger ตรวจ TextView และ RAW origins ก่อนลงบัญชี lexical evidence, unknown, cue, whitespace และ punctuation. ช่องว่างแนวนอนที่คั่นหลักฐานและอยู่นอก source component ที่อ้างถึงเติมเป็น layout ได้แม้ไม่มี SPACE edge. Cue, unknown content และ lexical tail ต้องมีหลักฐานตามตำแหน่งจริง. B1 ทวน ledger จากเจ้าของเดิมก่อนให้สิทธิ์ Planner โดยคง verdict และ local S เมื่อ assertion ตก. [Source Coverage Contract](docs/thai-pilot-independent-proof-contract.md#source-coverage-contract) · [ผลตรวจ TASK-022G](reports/NEUTRAL_SOURCE_COVERAGE_REPAIR.md)

**Implemented and integrated · TASK-022H Experimental Pilot** เมื่อ required budget หมด `_analyze()` ส่ง Lexemes ที่ issuer รับรอง, registered Candidates, preflight proofs และ validated readings ของ invocation เดิมให้ Analysis diagnostics. `AnalysisSources` จดจำว่า search ยังไม่ครบและกัน diagnostic owners จาก Selection และ B1. Planner ใช้ `ABSTAIN/INCOMPLETE` โดยปราศจาก selected Frame และ publication grant. [S1-A02 Contract](docs/thai-pilot-r36-s1-grammar-contract.md#arbitration-planner-publication-และ-memory) · [ผลตรวจและเส้นทางข้อมูล](reports/SEARCH_BUDGET_EVIDENCE_PRESERVATION.md)

**Implemented and integrated · Graph inference cutoff** `infer_edges()` ส่ง graph hypotheses ที่ตรวจ `NounProof` เสร็จทีละรายการ. `_graph_readings()` จำกัดจำนวน unique edges และส่งต่อ exact Lexemes ภายในงบให้ issuer เดิม แม้ Graph traversal ยังไม่ครบ. Graph Grammar เริ่มตรวจ Candidate เมื่อการสะสมผ่านขอบนี้. ผลที่หมดงบคงเป็นหลักฐานใน diagnostics ตาม TASK-022H. [RED/GREEN และ data flow](reports/SEARCH_BUDGET_GRAPH_EVIDENCE_RETENTION.md)

**Implemented and integrated · Graph Proof Ownership** Graph producer ออก witness ที่ผูก `NounProof`, nested Evidence, predicate และ Lexeme กับ noun graph และ Snapshot ของ Analysis. Registration ตรวจ exact graph claims และ Frame ที่ใช้หลักฐานก่อน Arbitration. Counted Alternatives เก็บ original owners ในทะเบียนและเผยรายการ proofs ของกลุ่มผ่าน `Analysis.graph_inferences`. Required cutoff คงเฉพาะ issued Lexemes และ validated owners ตามเดิม. [Contract](docs/thai-pilot-graph-proof-ownership-contract.md) · [Runtime verification](reports/GRAPH_PROOF_OWNERSHIP_RUNTIME_REPAIR.md)

**Implemented and integrated · Graph Authority & Detached Selection** Graph producer ผูก exact witness กับ Analysis, TextView และ Snapshot. Collector ตรวจสิทธิ์ก่อนใช้ key และ Issuer คง canonical witness. Registration และ detached capture ใช้ Candidate Admission ร่วมกัน. Independent verification พบว่า Planner ยังข้าม Event publication guard ได้เมื่อ payload ถูกจัดเป็น Assessment diagnostic โดยไม่มี Admission. [Authority และ Publication Contract](docs/thai-pilot-graph-authority-detached-selection-contract.md) · [Runtime verification รอบก่อน](reports/GRAPH_AUTHORITY_DETACHED_SELECTION_RUNTIME_REPAIR.md) · [Diagnostic Publication RED](reports/DIAGNOSTIC_ADMISSION_PUBLICATION_TEST_FIRST.md)

**Implemented and integrated · Diagnostic, Admission and Publication** Planner ใช้ admitted owners ในการประกอบคำตอบและใช้ diagnostic owners เพื่อตรวจเหตุปฏิเสธ. Event publication ตรวจ exact Frame, Act และ Relation กับ owner เดียวกันก่อนออก grant. Assessment คง proof และ S/R/B/C gate เดิม. Source view ที่ผูก Analysis แล้วต้องมี SourceSelection สำหรับการวางแผนจาก Frame. Session capability reply ใช้ formatter ตรงหลังตรวจบริบทคำถามที่เผยแพร่แล้ว. [Runtime, RED/GREEN และข้อจำกัด](reports/DIAGNOSTIC_ADMISSION_PUBLICATION_RUNTIME_REPAIR.md)

**Implemented and integrated · Event Publication Foundation Repair** Event Admission ตรวจ identity ของ Frame Evidence, Operator และ Modifier กับ lexical path ที่ออกให้ Analysis ต้นทาง. Publication ตรวจ SourceSelection และ exact projection ก่อนสร้าง Grant. Typed Assessment และ bare role preview คงสัญญา Frozen. `_result()` กรอง structural rejection ราย Candidate โดยเก็บ zero-based indices ของ Candidate ที่เหลืออ้างถึง tuple เดิม. [ผลตรวจและข้อจำกัด](reports/TASK_022_EVENT_PUBLICATION_FOUNDATION_REPAIR.md)

**Implemented and integrated · Semantic Source Continuity & Temporal Understanding** Event Grammar ส่ง `REFERENCE_TIME` และ `EVENT_ASPECT` ใน Frame พร้อม Evidence เดิมจาก lexical edge. การเชื่อมตามลำดับเกิดจาก `Relation("TEMPORAL", …)` พร้อม Act endpoints. Candidate Admission ตรวจ exact path และ reading ที่ Grammar บันทึกไว้สำหรับ Analysis เดียวกัน. Planner ใช้ Frame จาก Publication Grant และระบุพาธของหลักฐานเวลาสำหรับรายงานที่ใช้ข้อมูลนั้นใน `Plan.basis`. Assessment ใช้ B1 แยกตาม Frame. กติกาของ Independent Frame Acknowledgment และ Role-free Paragraph รอ Owner. [Contract, traces และผล Regression](reports/TASK_022_PHASE2_TEMPORAL_SOURCE_CONTINUITY.md)

**Implemented and integrated · Partial Understanding & Natural Clarification** เมื่อค้นครบแล้วได้ `UNSUPPORTED` ในรูปจุดคั่นที่กำหนด Analyzer ตรวจ endpoint ทั้งสองด้านด้วย Clause Evaluator บน lexical path เดิมและคืน `Analysis.clause_diagnostics`. ข้อมูลนี้เก็บ Frame, Act และพิกัดเดิมเพื่อให้ตรวจสอบได้ การยืนยันเนื้อหายังผ่าน Candidate Admission, SourceSelection และ Grant ตามเดิม. Planner เปรียบเทียบ Frame, Act และ unknown ที่มีพิกัดร่วมกันของ admitted owner ทุกทางก่อนถามว่าหมายถึงผู้ใด. Role-free Publication คงรอ Owner ตัดสิน. [สัญญาและหลักฐานจาก Session](reports/TASK_022_PHASE3_PARTIAL_UNDERSTANDING.md)

**Implemented and integrated · Help Request Composition** Shared Clause Evaluator ประกอบ direct HELP clause จาก grounded verb ที่มี beneficiary license และบทบาทที่ระบุในข้อความ. Frame เก็บ Actor, Recipient, polarity และ modality ส่วน Act เก็บแรงสื่อสารที่เลือกจากบทบาทและ cue. Planner เรียบเรียงจาก exact Frame และ Act ของเจ้าของที่ผ่าน Admission. [Behavioral Contract](docs/task-022-help-request-composition-contract.md) · [ผลตรวจ](reports/TASK_022_HELP_REQUEST_COMPOSITION.md)

**Implemented and integrated · HELP_BENEFACTIVE Claim-to-Evidence Admission** Grammar เก็บผล reading ที่มี HELP_BENEFACTIVE กับ exact non-space lexical path ภายใน Analysis ที่ผูก Snapshot เดิม. Admission ตรวจ semantic claims และ identity จาก reading ที่ Grammar ออกให้ก่อนให้สิทธิ์ Candidate. Path ที่มีค่าเท่ากันต้องผ่านการตรวจเดียวกัน ส่วนสิทธิ์ใช้ได้จาก exact edges และ records ที่ออกจริง. [สัญญา Claim-to-Evidence](docs/task-022-help-request-composition-contract.md#claim-to-evidence-admission) · [ผลตรวจ](reports/TASK_022_HELP_CLAIM_ADMISSION.md)

**Implemented and integrated · Foundation Repair Consolidation** Event Admission ทวน lexical license ของ verb, theme, operators และ modifiers จาก exact clause evidence. CONFIRM/PURPOSE ใช้ Frame จาก Grant และปรับเฉพาะค่าจัดรูปข้อความ. `_result()` คง indices ของ owner ที่ผ่านเมื่อ projection ปน Frame ที่ถูกปฏิเสธ และใช้กรอบเดี่ยวต่อได้เมื่อ Acts และขอบไม่เปลี่ยน. Graph reparse รับนโยบาย clause และ cache ของ Analysis เดิม. คู่ typed Assessment กับ counted Graph-backed `ACQUIRE` ผ่าน Admission ได้ในขอบ coordination ที่ตรวจ แต่ Planner คงงดเผยแพร่ composition หลาย Frame. [Root cause, Regression และข้อจำกัด](reports/TASK_022_FOUNDATION_REPAIR_CONSOLIDATION.md)

**Implemented and integrated via opt-in · Noun Role Knowledge** Compiler แยก lexical category, grounded concept และ class relation. Classification ใช้ grounded nominal complement. Counted `ACQUIRE/POSSESS` กำหนด THEME จาก construction และตรวจ classifier ด้วย `IS_A` หรือ WordNet witness ตาม precedence ของ R30. `noun_roles.jsonl` ใช้ class relations เดิมและโหลดผ่าน Public Knowledge API. [สัญญาและขอบเขต](docs/task-022-noun-role-contract.md) · [หลักฐาน Runtime](reports/TASK_022_NOUN_ROLE_DECOUPLING.md)

**Implemented and integrated · Project Graph Classifier Resolution** Quantity composition ใช้ Project Concept Graph ของ Snapshot เมื่อ unit มี class license และเส้นทาง resource เดิมยังไม่ให้ผล. ใช้เฉพาะ `IS_A` และเก็บ exact edge. Candidate validation ทวน class path และจำนวนจาก lexical operands ก่อน Admission. [Integration contract](docs/task-022-concept-classifier-contract.md)

**Implemented and integrated · Quantity Evidence Integrity** Admission กำหนดให้ Frame ที่มีจำนวนต้องมี QUANTITY part ที่ nominal head พร้อม exact numeral/classifier operands ใน Frame เดียวกัน. ตรวจ cardinal run เต็มช่วงและ canonical class path จาก Snapshot. `Candidate.concept_evidence` ส่งข้อมูลสำหรับ diagnostics. Publication ออก Grant ให้ exact Frame ของ admitted owner. [Quantity integrity contract](docs/task-022-quantity-frame-integrity-contract.md)

**Implemented and integrated · Independent Frame Acknowledgment** Pilot profile ปัจจุบันรับรู้คู่ direct asserted clauses เมื่อ period และ Frame ทั้งคู่ตรวจจาก admitted owner ได้. Assessment ใช้ selected B1 proof และ Frame ทั่วไปใช้ admitted owner. ในผล AMBIGUOUS ให้ Grant เฉพาะ common Frame ที่ exact evidence ตรงกันทุกทางอ่าน แล้วถามชี้แจงอีกส่วน. รักษา Relation และ Analysis Verdict เดิม. [Behavioral contract](docs/task-022-independent-frame-acknowledgment.md)

**Implemented and integrated · Generalized Clause Composition แบบ opt-in** `analyze(..., compose_connectives=True)` ส่ง policy เดียวกันให้ Clause Evaluator, spelling reparse, Graph reparse และ Planner. คู่ direct asserted clauses ที่มี exact grounded LINK ชนิด COORDINATION หรือ CONTRAST ใช้ registration, Candidate Admission และ B1 เดิมก่อนตรวจ cue กับ endpoints และสร้าง Grant ราย Frame. `linked_clauses` เรียบเรียงตาม relation และ source order เมื่อทั้งคู่มีสิทธิ์เผยแพร่. เมื่อกำกวม Planner ใช้ common Frame และถามชี้แจงโดยละคำเชื่อม. Profile เดิมใช้ค่าเริ่มต้น `False`. TEMPORAL สำหรับคู่เหตุการณ์ใช้เส้นทางเดิม. [Contract](docs/task-022-clause-connectives-contract.md) · [ผลตรวจ](reports/TASK_022_GENERALIZED_CLAUSE_COMPOSITION.md)

**Implemented and integrated · Natural Thai R1** การประกอบคู่ assessment ผ่าน grounded LINK ตรวจขอบบอกเล่าของทั้งสอง clause ก่อนสร้าง Relation. เมื่อ Event ถือ exact evidence ของคำลงท้ายหรือวรรคตอนที่ Grammar รับแล้ว ขอบ Act ครอบคลุมหลักฐานนั้นด้วย. Candidate Registration, B1 และ Planner ตรวจขอบเดิมและใช้ Frame เดิม. คำลงท้ายที่สื่อคำถาม เช่น `คะ` หยุดเส้นทางการยืนยันสองข้อความ. [สัญญา](docs/task-022-natural-thai-r1-contract.md) · [ผลตรวจ](reports/TASK_022_NATURAL_THAI_R1.md)

**Proposed · R36-S2 ทั้งสัญญา** Output Integrity Gate และการตรวจ payload เมื่อส่ง Reply/Ticket หรือแสดง Standalone อยู่ในขอบตรวจรับแยก. Phase 1 คง typed preview ตาม Frozen S1 และใช้ receipt gate กับสิทธิ์ Structured Memory เดิม. [Behavioral Contract](docs/thai-pilot-r36-s2-contract.md) · [Final Test Matrix](docs/thai-pilot-r36-s2-test-matrix.md)

## 6. หน้าที่และ Workflow

| ผู้รับผิดชอบ | หน้าที่ |
| --- | --- |
| เจ้าของโครงการ | อนุมัติ Scope ตรวจงาน จัดการ Git และยืนยันหลักฐาน CI กับ Merge |
| ChatGPT | ช่วยวางแผน ออกแบบเกณฑ์ทดสอบ และทบทวนผล |
| Codex | พัฒนาและตรวจตาม Scope พร้อมบันทึกหลักฐานและข้อจำกัด |

### 6.1 Git Branch Strategy ที่เสนอ

ทำทีละ Branch จาก `main` ล่าสุดที่ผ่านการตรวจ Owner จัดการ Commit และ Push ระหว่างงานตามความเหมาะสม Merge หลังผ่านเกณฑ์และบันทึก History แล้ว พิจารณา Tag เมื่อผลตรวจรองรับ Milestone การแก้ประวัติต้องได้รับอนุมัติ [Adaptive Roadmap](#7-roadmap-ตาม-branch-adaptive-roadmap)

### 6.2 Definition of Done ของทุก Branch

ตรวจ Scope, Acceptance Criteria, ผล Regression หรือผลตรวจเอกสาร และบันทึก DESIGN.md ก่อน Owner ดำเนินการ Commit และ Push ตาม D-012 ข้อกำหนดการทำงานอยู่ใน [AGENTS.md](AGENTS.md)

### 6.3 Continuous Integration (เพิ่มใน TASK-003)

`.github/workflows/ci.yml` กำหนด Workflow `CI` ให้รันเมื่อ Push ทุก Branch หรือเปิดและอัปเดต Pull Request ที่มีเป้าหมายเป็น `main` และรองรับ `workflow_dispatch` เมื่อไฟล์ Workflow อยู่บน Default Branch งาน `Python Tests` ใช้ GitHub-hosted Runner `ubuntu-latest` โดยจำกัดเวลา 10 นาที [GitHub Actions Workflow Syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

ลำดับงานคือ Checkout Source → ตั้งค่า Python 3.14.8 → แสดงเวอร์ชัน → Compile ไฟล์ `.py` ใน `thai_ai/`, `tests/` และ `scripts/` ในหน่วยความจำ → รัน Local Test Runner ด้วย `python3 -B -m scripts.run_tests` หากขั้นใดล้มเหลว งาน CI จะล้มเหลว ใช้ Official Actions ที่ล็อก Full-length Commit SHA ได้แก่ `actions/checkout` v7.0.1 (`3d3c42e5aac5ba805825da76410c181273ba90b1`) และ `actions/setup-python` v7.1.0 (`6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`) [Checkout Release](https://github.com/actions/checkout/releases/tag/v7.0.1) [Setup Python Release](https://github.com/actions/setup-python/releases/tag/v7.1.0)

กำหนด `GITHUB_TOKEN` เป็น `contents: read` และ `persist-credentials: false` สำหรับ Checkout ขั้นตอนนี้เป็นข้อยกเว้นที่เจ้าของโครงการอนุญาตเฉพาะการโหลด Source Code ภายใน GitHub-hosted Runner Workflow ไม่มีการติดตั้ง Python Package เพิ่มเติม ไม่ส่ง Secrets ให้ขั้นตอนทดสอบ และไม่ใช้ Held-out Dataset [GitHub Actions Secure Use](https://docs.github.com/en/actions/reference/security/secure-use)

Test Runner ใช้ `unittest` ค้นหา `test_*.py` ใน `tests/` แล้วแสดงผลราย Test คืน Exit Code `1` เมื่อพบ Failure, Error, Unexpected Success, 0 Tests หรือไม่มี Test ที่จบโดยไม่ถูก Skip เพื่อป้องกันสถานะผ่านที่เกิดจากการไม่ได้ทดสอบอะไร คืน `0` เมื่อ Suite สำเร็จตาม `unittest` และมีอย่างน้อยหนึ่ง Test จบโดยไม่ถูก Skip รวมถึง Expected Failure ที่ถูกเรียกจริง Foundation Smoke Tests ตรวจ Package Import และเอกสาร ผล CI จึงใช้ตรวจความพร้อมของโค้ดตามชุดทดสอบที่รัน ส่วน AI Benchmark ต้องมี Engine, Dataset และเกณฑ์ประเมินที่กำหนดไว้

Test Runner Regression Tests ตรวจการคืน Exit Code ในกรณีผ่าน ล้มเหลว เกิด Error ชุดว่าง Skip ทั้งหมด และมีทั้งผ่านกับ Skip จึงครอบคลุมกรณีที่ Smoke Tests เพียงชุดเดียวไม่สามารถยืนยันได้

Local Verification ยืนยันว่าโค้ดและชุดทดสอบทำงานในเครื่อง และตรวจไวยากรณ์กับค่ากำหนดของ Workflow ได้ก่อน Commit ส่วน Remote Verification ต้องใช้หลักฐานจาก GitHub Actions เพื่อยืนยันการเรียก Workflow ตามเหตุการณ์ การตั้งค่า Runner และ Python ตลอดจนผลของ Job จริง

#### 6.3.1 ผลตรวจ Local แยกตามรอบ

| รายการ | TASK-003 (H-008 และรายงาน TASK-003) | TASK-003-R1 (H-009) |
| --- | --- | --- |
| Local Test Suite | 9 Tests · Pass 9 · Failure 0 · Error 0 · Skip 0 · Exit 0 | 9 Tests · Pass 9 · Failure 0 · Error 0 · Skip 0 · Exit 0 |
| Foundation Smoke Tests | ผ่าน 3/3 | ผ่าน 3/3 |
| Test Runner Regression Tests | ผ่าน 6/6 | ผ่าน 6/6 |
| Python Syntax | ผ่าน 6 ไฟล์ · Exit 0 | ผ่าน 6 ไฟล์ · Exit 0 |
| Workflow YAML Syntax | ผ่าน · Exit 0 | ผ่าน · Exit 0 |
| Workflow Configuration | ผ่าน · Exit 0 | ผ่าน · Exit 0 |

จำนวน Smoke Tests และ Regression Tests ยืนยันจาก Test Methods ใน `tests/test_foundation.py` และ `tests/test_run_tests.py` ตามลำดับ การตรวจเอกสารสามไฟล์ใช้ Subtests ภายใน Smoke Test หนึ่งรายการ

| Suite จำลอง | Exit Code ใน TASK-003 | Exit Code ที่รันซ้ำใน TASK-003-R1 |
| --- | ---: | ---: |
| All Passed | 0 | 0 |
| Failure | 1 | 1 |
| Error | 1 | 1 |
| Empty Suite | 1 | 1 |
| All-skipped Suite | 1 | 1 |
| Passed and Skipped | 0 | 0 |

#### 6.3.2 ข้อพิจารณาสำหรับ CI ในอนาคต

- เมื่อมี AI Behavior Tests ให้กำหนดวิธีตรวจว่าชุดทดสอบที่จำเป็นได้รันจริง เพราะ Runner ปัจจุบันอนุญาตให้บาง Test ถูก Skip หาก Suite ที่เหลือผ่าน
- พิจารณา Branch Protection หลังมีหลักฐานว่า Remote CI ทำงานสำเร็จจริง
- ใช้ CI Passing Rate ติดตามงาน CI และวัด AI Accuracy ด้วย Benchmark และชุดข้อมูลที่กำหนด
- เก็บ Held-out Evaluation Dataset แยกจาก CI ปกติ
- พิจารณาลด Workflow ที่รันซ้ำจาก Push และ Pull Request หากเกิดความซ้ำซ้อนที่มีผลต่อโครงการ

รายการข้างต้นเป็นข้อพิจารณาสำหรับงานในอนาคต การตรวจรอบนี้แก้เฉพาะเอกสาร

### ทิศทางการพัฒนา AI ภาษาไทยให้เป็นธรรมชาติ

เป้าหมายคือให้ผู้ใช้รู้สึกว่ากำลังสนทนากับ Rule-based AI ที่เข้าใจสิ่งที่พูดจริง ๆ ให้เข้าใจภาษาพูดและภาษาพิมพ์ คำผิด คำย่อ คำลากเสียง กิริยา เจตนา การละประธานหรือกรรม และการอ้างถึงบุคคล สิ่งของ หรือเหตุการณ์จากบริบทก่อนหน้า ตีความอารมณ์และลักษณะการสื่อสารตามหลักฐาน รองรับการตอบรับ การเล่าเรื่อง และคำถามต่อเนื่อง แล้วเลือกคำตอบที่เป็นธรรมชาติ หลากหลาย ลด generic fallback และลดการตอบซ้ำ

ขยายขนาดและโครงสร้างตามคุณภาพ ความครอบคลุม ความถูกต้อง Explainability ประสิทธิภาพ ความปลอดภัย และ Maintainability ใช้ผลวิจัยเปรียบเทียบ PyBot อย่างต่อเนื่องประกอบการเลือกแนวทาง แล้วตรวจด้วยสัญญาพฤติกรรมภาษาไทยและ Test-first [แนวทาง Natural Thai AI](AGENTS.md#ทิศทางการพัฒนา-ai-ภาษาไทยให้เป็นธรรมชาติ) · [นโยบายวิจัยอ้างอิง](AGENTS.md#continuous-reference-research-policy)

### 6.4 Engineering Principles และ Quality Gate

ก่อน Commit และ Push ตรวจ Acceptance Criteria และระดับข้อค้นพบ ใช้ `NEEDS_REVISION` เมื่อมี BLOCKER หรือ HIGH ที่กระทบเกณฑ์ และใช้ `READY_FOR_COMMIT` เมื่อผ่านเกณฑ์สำหรับขั้นนั้น บันทึก Remote CI และ Merge เมื่อ Owner ยืนยันแยกจากผลในเครื่อง [Engineering Principles](AGENTS.md#engineering-principles)

TASK-018 พบ `Runtime source file list differs from HEAD` เมื่อรายการไฟล์ Runtime ใน Working Tree ต่างจาก HEAD Owner ตรวจ staged tree ผ่าน candidate commit ใน temporary detached worktree แล้วตรวจ committed tree และ Full Suite ซ้ำใน Checkout จริงก่อน Push วิธีนี้คงการตรวจ Source Integrity และ Expected Results เดิม งานเอกสารที่รายการ source คงเดิมใช้ Checkout ปกติได้ [ขั้นตอนของ Owner](AGENTS.md#source-integrity-ก่อน-commit-และ-push) · [ผลที่บันทึก](#task-018--หลักฐานจาก-owner)

### 6.5 แผนที่เอกสาร

| เรื่อง | แหล่งอ้างอิง |
| --- | --- |
| ทดลองใช้และพัฒนา | [README](README.md) · [AGENTS](AGENTS.md) · [Development History](#11-development-history-บันทึกเพิ่มตามงานจริง) |
| สัญญา Engine และ Regression | [Behavioral Specification](docs/v0.1-behavior.md) · [Regression Specification R6](docs/v0.1-regression-spec.md) · [Behavioral Contract Analysis](docs/v0.1-behavioral-contract-analysis.md) · [Rule Architecture](docs/v0.1-rule-architecture.md) · [Candidate Resolver Design](docs/v0.1-candidate-resolver-analysis.md) |
| ภาษาไทยและคุณภาพบทสนทนา | [Text Processing Experiments](docs/v0.1-thai-text-processing.md) · [Thai Language Analysis](docs/v0.1-thai-language-analysis.md) · [Conversation Quality](docs/v0.1-thai-conversation-quality.md) |
| Session และ Name Memory | [Multi-turn Design](docs/v0.1-multi-turn-behavior-design.md) · [Name Memory Research](docs/v0.1-name-memory-research.md) · [Contract R2.1 และ Amendment R5.1](docs/v0.1-name-memory-contract.md) · [ร่าง R2 ที่เก็บเดิม](docs/v0.1-name-memory-contract-r2-draft.md) · [Name Memory Evaluation](docs/v0.1-name-memory-evaluation.md) · [Terminal Integration Contract ที่เสนอ](docs/v0.1-session-terminal-integration.md) |
| PyBot และการพอร์ต | [PyBot Reference Mapping](docs/pybot-reference-and-design-rationale.md) · [Capability Gap Analysis](docs/pybot-capability-gap-analysis.md) · [Repository Architecture](docs/pybot-repository-architecture.md) · [Cross-platform Feasibility](docs/cross-platform-feasibility.md) |
| หลักฐานประเมิน | [Development Evaluation Plan](docs/v0.1-development-evaluation-plan.md) · [Engine Integration Report](reports/engine-integration-v0.1.md) · [TASK-012 Development Evaluation](reports/v0.1-development-evaluation.md) |
| Audit และข้อจำกัดของ Experimental Pilot | [Evidence lineage และ Root Cause Register](reports/thai-foundation-deep-audit-r33.md) · [Foundation Gap Register](reports/thai-pilot-r29.md#foundation-gap-register) |
| วิจัยความเข้าใจบทสนทนา TASK-021 | [หลักฐานภาษาไทย](docs/thai-conversation-linguistics.md) · [กลไก PyBot](docs/pybot-conversational-mechanisms.md) · [ผลสำรวจ Runtime](reports/thai-conversation-exploratory-r1.md) · [ข้อเสนอและแผน Test-first](docs/thai-conversation-architecture-proposal.md) |
| สัญญาตัววิเคราะห์ภาษาไทย TASK-021 | [ข้อกำหนด](docs/thai-linguistic-analysis-contract.md) · [ผลคาดหวังก่อน Implement](docs/thai-linguistic-analysis-test-spec.md) · [ข้อชี้แจงสำหรับ executable tests](docs/thai-linguistic-analysis-test-first.md) |
| ผลทดลองตัววิเคราะห์แบบ standalone | [Analyzer–Planner R4](reports/thai-conversation-standalone-r4.md) |
| Context Adapter และ Conversational Integration TASK-022 | [งานวิจัย R1](docs/v0.1-context-adapter-research.md) · [สัญญา R2](docs/v0.1-context-adapter-r2-contract.md) · [Expected Results และ Evaluation](docs/v0.1-context-adapter-test-spec.md) |

## 7. Roadmap ตาม Branch (Adaptive Roadmap)

[Development Progress](#development-progress) เก็บ Branch ที่เริ่มจริง ส่วนข้อเสนอด้านล่างรอ Owner กำหนดขอบเขต ชื่อ และลำดับตามผลวิจัยและทรัพยากร ตัวอย่างการปรับแผนที่เกิดขึ้นแล้วคือแทรก CI ก่อน Baseline (D-011) ตรึงสัญญาพฤติกรรมก่อนเริ่ม Runtime (D-032/D-041) และนำ Name Memory ขั้นแรกเข้ามาใน V0.1 หลังศึกษาช่องว่างจาก PyBot จากเดิมที่ D-007 เสนอไว้ใน V0.5 [แผนเดิมและเหตุผล](#10-decision-log) · [หลักฐาน TASK-017](#h-070--featv01-session-memory--task-018-r1)

### ข้อเสนองานที่ยังไม่เริ่ม

เมื่อพัฒนาความสามารถใหม่ ให้ตรวจว่าผู้ใช้ที่ Clone Repository ใหม่ตั้งค่าและใช้งานได้ตาม README บนสภาพแวดล้อมที่ตั้งใจรองรับ ใช้หลักฐานการทดสอบจริงระบุสถานะของแต่ละแพลตฟอร์ม

- [ ] **พฤติกรรม Context-aware Conversation และ Response Diversity** ใช้ผลวิจัย TASK-021 ออกแบบคำถามที่ละคำ การตอบรับและปฏิเสธตามบริบท และเกณฑ์วัด Decision Evidence กับการตอบซ้ำ ขอบเขต Implementation รอ Owner อนุมัติ [ข้อเสนอและแผน Test-first](docs/thai-conversation-architecture-proposal.md)
- [ ] **ประเมิน Session Memory ใน Terminal Chat และตรวจ Clean Clone** ตรวจการสนทนาหลาย Turn, Reset, isolation และ Feedback บน macOS, Linux และ Windows ตามหลักฐานจริง [Acceptance Plan](docs/v0.1-session-terminal-integration.md#test-first-และเกณฑ์-clean-clone)
- [ ] **การประเมินบทสนทนาและการพอร์ต** ดำเนิน Manual Review ของ TASK-012 และกำหนดเกณฑ์หลาย Turn ก่อนขยายพฤติกรรม ส่วน Native PoC และ Benchmark รอขอบเขตที่อนุมัติ [Evaluation Plan](docs/v0.1-development-evaluation-plan.md) · [Cross-platform Feasibility](docs/cross-platform-feasibility.md)
- [ ] **Scam Detection และแอปพลิเคชัน** พิจารณาเมื่อพื้นฐานบทสนทนา ภาษาไทย การอธิบายผล และเกณฑ์ทดสอบพร้อมตามที่ Owner อนุมัติ [Conversation Readiness](docs/v0.1-thai-conversation-quality.md#conversation-readiness-ก่อนพิจารณา-scam-detection)

ศึกษาคำอ้างถึงและคณิตศาสตร์เชิงบริบทตามกรณีที่จำเป็น โดยตรวจตัวอ้างอิง เจตนา จำนวน หน่วย ขอบเขต และความกำกวมก่อนใช้ตัวดำเนินการที่อนุญาต ห้ามใช้ `eval()` กับข้อความผู้ใช้ [ข้อจำกัดและข้อเสนอจาก TASK-017](docs/pybot-capability-gap-analysis.md#7-mathematical-reasoning-analysis) · [เกณฑ์พฤติกรรมหลาย Turn](docs/v0.1-multi-turn-behavior-design.md)

### ชื่อ Milestone ที่เคยเสนอ

ชื่อต่อไปนี้เก็บเพื่ออ้างแผนเดิม การอนุมัติและหลักฐานของแต่ละ Branch จริงอยู่ใน Development Progress ข้อเสนอ `feat/v0.1-basic-chatbot` และ Tag `v0.1.0` เป็นส่วนของแผนต้นแบบก่อนแยกงานเป็น TASK-006 เป็นต้นมา

| ชื่อ Branch ที่เสนอ | Tag ที่เสนอ | ขอบเขตและเกณฑ์เดิม |
| --- | --- | --- |
| `feat/v0.2-intent-variants` | `v0.2.0` | รูปคำหลายแบบต่อ Intent ตรวจ Priority, False Matches และ Regression พร้อมรายงาน Intent Accuracy และ Error Analysis |
| `feat/v0.3-informal-thai` | `v0.3.0` | ภาษาพูด คำย่อ คำลงท้าย คำผิด และ Unicode ที่เลือก รักษาข้อความต้นฉบับและทดสอบรูปที่รองรับ |
| `feat/v0.4-negation-ambiguity` | `v0.4.0` | ทดสอบคู่ยืนยัน ปฏิเสธ และคำอ้าง จัดลำดับกฎและถามเพิ่มเมื่อกำกวม |
| `feat/v0.5-session-memory` | `v0.5.0` | Multi-turn Tests ของ Intent, Slot, State, Reset และ Session Isolation เก็บข้อมูลใน RAM ตามสัญญา |
| `feat/v0.6-multi-intent` | `v0.6.0` | ตรวจทั้งกรณีที่แยกเจตนาได้และกรณีที่ต้องคงข้อความร่วมกัน รักษาบริบทและคำปฏิเสธ |
| `feat/v0.7-knowledge-base` | `v0.7.0` | ตกลง Taxonomy กับอาจารย์ เก็บแหล่งที่มา วันที่ตรวจ ID สัญญาณและข้อจำกัด ทดสอบ Retrieval และ Fallback เพิ่ม Index เมื่อมีผลวัดรองรับ |
| `feat/v0.8-scam-risk-detection` | `v0.8.0` | ตรึง Label ก่อนเขียนกฎ แยก Signal Extraction จาก Risk Assessment ตรวจข้อความปกติ เสี่ยง กำกวม ปฏิเสธ และข้อมูลไม่พอ รายงาน Precision, Recall, F1, FPR/FNR และ Abstention |
| `feat/v0.9-explanation-advice` | `v0.9.0` | เชื่อมกฎที่ทำงานจริงกับคำอธิบายและคำแนะนำจากแหล่งทางการ ทดสอบ Risk, Reason และ Advice รวมกรณีหลักฐานไม่พอ |
| `eval/v1.0-release-readiness` | `v1.0.0` | ตกลงเกณฑ์ ตรึง Engine และ Dataset ให้ Owner ประเมิน Held-out และรายงาน Metrics, เวลา, RAM และข้อจำกัด หากไม่ผ่านให้กลับไปพัฒนาด้วย Development Data และกำหนดชุดประเมินอิสระใหม่ |
| Application ยังไม่เลือก Branch | | หารือ Text Detection, OCR, Speech-to-Text หรือ AI Assistant หลัง Engine ผ่านเกณฑ์ ศึกษาสิทธิ์ของ OS โดยเฉพาะเสียงระหว่างโทร ความเป็นส่วนตัวและการทดลองกับมนุษย์ |

แหล่งตั้งต้นสำหรับฐานความรู้ที่ต้องตรวจใหม่ก่อนใช้ [ธปท.](https://www.bot.or.th/) · [ETDA](https://www.etda.or.th/) · [ศูนย์ต่อต้านข่าวปลอม](https://www.antifakenewscenter.com/) · [NIST Phish Scale](https://csrc.nist.gov/pubs/tn/2276/final)

## 8. Dataset, Benchmark และการทดลอง

### Owner Human Evaluation R2 Harness

**Standalone · Owner tooling** ใช้ Public API ของแต่ละ Track และเก็บเฉพาะตารางผลใน RAM. Track B เรียก adapter ตัวเดียวกับ Pilot CLI หลาย Turn. Track C ใช้ sink และ receipt จริงเพื่อวัดสถานะ publication. Track D ใช้ Name Memory โดยตรง. Track B/C รองรับการทดสอบ sink ส่งไม่ครบ. Harness แสดงข้อมูลที่ API คืนมาและแยกสิทธิ์ของแผนตอบจากการส่งคำตอบจริง. [วิธีใช้และหลักฐาน](reports/OWNER_HUMAN_EVALUATION_R2_HARNESS.md)

```mermaid
flowchart LR
    Input["Terminal · ข้อความจาก Owner"] --> Harness["R2 Harness · เลือก Track และ session"]
    Harness --> A["A: Pilot Analyzer · บริบทว่าง"]
    Harness --> B["B: Pilot step · Session และ Structured Memory"]
    Harness --> C["C: Conversation · prepare, accept, deliver"]
    Harness --> D["D: Name Memory · session.transition"]
    B --> Sink["RAM sink · ผลการส่ง"]
    C --> Sink
    A --> Table["Result table · ตารางจากผล Runtime ใน RAM"]
    D --> Table
    Sink --> Table
    B --> Table
    C --> Table
```

### เกณฑ์ร่วมของชุดประเมิน

- Development Set ใช้พัฒนากฎ; Regression Set ตรวจความสามารถเดิม; Held-out Evaluation Set ห้าม Codex อ่านขณะพัฒนาและห้ามใช้ปรับกฎ เก็บแยกจาก Repository/Workspace ที่ Agent เข้าถึงได้
- ลดข้อมูลรั่วระหว่างชุดด้วยการจัดกลุ่มประโยคที่มาจากต้นฉบับเดียวกัน ตรวจข้อความซ้ำ และบันทึก Dataset Version, Label Schema และจำนวนตัวอย่าง
- กำหนด Test ID, Input สมมติ, Expected Intent/Slot/State/Label, Expected Behavior, Actual Result, Pass/Fail และ Rule ID ตามความเหมาะสม
- ใช้ `unittest`, JSON/JSONL และรายงาน Markdown/JSON/CSV ตามความจำเป็น ใช้ `time.perf_counter()` สำหรับเวลา (ข้อเสนอ) และกำหนดวิธีวัด RAM ก่อนอ้างผล
- ควบคุม Environment, เวอร์ชัน Python/กฎ/Dataset, Warm-up, จำนวนรอบ และวิธีจับเวลาให้เทียบกันได้ รายงานทั้งเวลาเริ่มต้นและเวลาต่อข้อความเมื่อเหมาะสม
- Metric และเกณฑ์ต้องแยกตามขอบเขตเวอร์ชัน: Intent Accuracy = จำนวน Intent ถูก / จำนวนตัวอย่างทั้งหมด; Context/Negation Accuracy วัดในชุดเฉพาะ; Precision = TP/(TP+FP), Recall = TP/(TP+FN), F1 = 2PR/(P+R), FPR = FP/(FP+TN), FNR = FN/(FN+TP); รายงานกรณีตัวหารเป็นศูนย์ตามวิธีที่ระบุและนับ Abstention แยกอย่างโปร่งใส
- เกณฑ์เชิงตัวเลขสำหรับงานวิจัยต้องตกลงตามขอบเขตการประเมิน ตัวเลขของ PyBot ใช้ประกอบกรณีศึกษา ส่วน Baseline ของโครงการมาจากการทดลองในข้อ 8.1
- คะแนนจาก Development Set ใช้ปรับและเปรียบเทียบกฎระหว่างพัฒนา การรายงานความแม่นยำสุดท้ายต้องใช้ Independent Evaluation ด้วยชุดที่ไม่ถูกใช้ปรับกฎและเก็บนอก Public Repository กับ CI ปกติ

### 8.1 Reference Baseline V0.1

[Development Dataset v0.1](datasets/development/v0.1.json) มีข้อความสมมติ 32 ตัวอย่าง แบ่งแปด Intent ประเภทละสี่ตัวอย่าง ตัวจำแนกอ้างอิง Always-UNKNOWN คืน `UNKNOWN` เสมอ รวมถึงข้อความว่าง เก็บ Predictor ใน `scripts/evaluate_baseline.py` แยกจาก `thai_ai/` ตัว Evaluator รับ Predictor ที่รับข้อความแล้วคืน Intent จึงใช้สูตรเดิมกับ Predictor อื่นได้

รัน `python3 -B -m scripts.evaluate_baseline` เพื่อดูผล หรือใช้ `--output reports/baseline-v0.1.json` เพื่อบันทึก JSON ที่ตรงกับผลใน Terminal รายงานระบุ Dataset Version, SHA-256, Python, Platform และ Confusion Matrix โดยแถวคือ Expected Intent และคอลัมน์คือ Predicted Intent ผลที่รันจริงอยู่ใน H-011 และ [รายงาน Baseline](reports/baseline-v0.1.json)

### 8.2 Quality Review ของ Baseline (TASK-004-R1)

- **Dataset** ตรวจความหมาย Label และ Expected Behavior ครบ 32 ตัวอย่าง มี 8 Intent ประเภทละ 4 รายการ ไม่มี ID หรือ Input ซ้ำตรงตัว `DEV-V01-029` ถึง `032` เป็นสตริงว่าง ช่องว่าง แท็บ และ whitespace ผสมที่ตั้งใจเก็บแยกกัน `DEV-V01-004` เป็นคำทักทายที่มีลักษณะเป็นคำบอกการกระทำได้ `DEV-V01-007` อาจสื่อถึงชนิดหรือหน้าที่ของบอต และ `DEV-V01-021` อาจฟังเหมือนขอความช่วยเหลือเร่งด่วน Label เดิมสมเหตุสมผลในบทสนทนาที่ไม่มีบริบทเพิ่มเติม สำหรับ `DEV-V01-006` ควรระบุว่าคำตอบต้องระบุชื่อบอตหรือชื่อโครงการหรือไม่ กลุ่ม `009` กับ `012`, `013` กับ `015` และ `019` กับ `020` มีความหมายใกล้กัน จึงมีข้อจำกัดเมื่อต้องวัดความหลากหลาย
- **Evaluator** `validate_dataset()` ตรวจข้อมูลก่อนเริ่มทำนาย `evaluate()` รับ Predictor แยกจากการอ่านไฟล์ และคำนวณจาก Confusion Matrix แถว Expected และคอลัมน์ Predicted ไม่มีการฝังคะแนน 12.5% Class ที่ไม่มีตัวอย่างได้ Support 0, Correct 0 และ Accuracy `null` ส่วน `build_report()` คำนวณ Hash จากไบต์เดียวกับที่นำไปอ่าน
- **Test Quality** สูตรและ Matrix ใน `tests/test_baseline.py` เทียบกับจำนวนและเซลล์ที่ระบุไว้ล่วงหน้า `tests/test_dataset.py` ตรวจ Schema ขั้นพื้นฐานและคำบ่งชี้ใน Expected Behavior ส่วน Foundation Tests และ Runner Tests ตรวจการโหลดไฟล์และสถานะของ Suite ตามลำดับ การตรวจคำบ่งชี้ไม่ได้ยืนยันความถูกต้องเชิงความหมาย การตรวจในหน่วยความจำรอบนี้เพิ่ม Invalid JSON, Predictor Exception, All Correct, All Incorrect และการเทียบรายงานเต็มโดยไม่เพิ่มไฟล์ทดสอบ

| Severity | ประเภทและหลักฐาน | ผลกระทบและแนวทางที่เสนอ |
| --- | --- | --- |
| HIGH | ยืนยันแล้วใน `build_report()` และ `main()` ของ `scripts/evaluate_baseline.py` ที่บรรทัด 97–101 และ 125–138 การจำลอง Input จากหน่วยความจำที่มี `NaN` ในฟิลด์เพิ่มเติมยังคืน Exit 0 และออกรายงาน อีกกรณีที่มี `expected_intent` ซ้ำ โดยค่าแรกผิดและค่าท้ายถูก ก็คืน Exit 0 และออกรายงาน [RFC 8259 ข้อ 4 และ 6](https://www.rfc-editor.org/rfc/rfc8259) | กระทบเกณฑ์ Validation เพราะคำสั่งอาจรายงานผลสำเร็จจาก JSON ที่ผิดมาตรฐานหรือ Label ที่ถูกทับก่อนตรวจ เสนอให้ TASK-004-R2 ปฏิเสธค่าตัวเลขนอกมาตรฐานและชื่อสมาชิกซ้ำก่อน Schema Validation พร้อมเพิ่ม Regression Tests ยืนยัน Exit 1 และไม่มีรายงานสำหรับข้อมูลผิด |
| MEDIUM | ช่องว่างด้านการทดสอบใน `tests/test_baseline.py` มี Mixed และ Zero Support อยู่แล้ว แต่กรณี JSON ผิด, Predictor Exception, All Correct, All Incorrect และการเทียบรายงานเต็มยังไม่อยู่ใน Suite ถาวร | ผลตรวจเพิ่มในรอบนี้ทำซ้ำได้ในหน่วยความจำ แต่ CI ยังไม่คุ้มครองกรณีเหล่านี้ เสนอให้เพิ่ม Regression ตามความเสี่ยง โดยให้ความสำคัญกับ Validation |
| MEDIUM | ข้อเสนอเชิงออกแบบใน `docs/v0.1-behavior.md` ส่วน Proposed Contract ยังต้องระบุวิธีตรวจความหมายคำตอบ ขอบเขต whitespace และเงื่อนไข `rule_id` ใน Fallback ให้ชัด | เสนอให้ยืนยันก่อน TASK-005 ว่า Input เดิมใน Engine และ Rule Version เดียวกันให้ผลเดิม ระบุเงื่อนไขที่ต้องมี `rule_id` และกรณีที่ใช้ `null` ตรวจผลตอบจากองค์ประกอบที่ต้องมีและสิ่งที่ห้ามอ้าง ตัวอย่างเช่น `EMPTY_INPUT` ต้องขอให้ป้อนข้อความ และ `UNKNOWN` ต้องแจ้งขอบเขตหรือชวนระบุคำขอใหม่โดยไม่ตอบข้อเท็จจริงนอกขอบเขต |
| LOW | ข้อจำกัดด้านความหลากหลายและความกำกวมของตัวอย่างตามรายการ Dataset ข้างต้น | เก็บชุดและ Hash ปัจจุบันเป็นหลักฐานเดิม พิจารณาเพิ่มคู่ตัวอย่างข้าม Intent และรูปประโยคที่ต่างกันในรอบที่เจ้าของโครงการอนุมัติ |

ข้อเสนอ `TypeError` สำหรับ Non-string เหมาะกับ Python Contract เพราะทำให้ผู้เรียกแยกข้อผิดพลาดชนิดข้อมูลจาก `EMPTY_INPUT` และ `UNKNOWN` ได้ ให้ยืนยันก่อน Implementation เมื่อกำหนด Behavioral Regression Tests ให้ตรวจชนิดและค่าของ `intent` ตรวจข้อความตอบที่ไม่ว่างและองค์ประกอบตาม Intent ตรวจ `rule_id` ตามเงื่อนไขของกฎ และตรวจ Input ซ้ำภายใต้การตั้งค่าเดียวกัน โดยยอมรับถ้อยคำภาษาไทยได้หลายแบบ

### 8.3 Strict JSON Parsing สำหรับ Evaluator (TASK-004-R2)

`parse_dataset_json()` ใช้ `parse_constant` ปฏิเสธ `NaN`, `Infinity` และ `-Infinity` และใช้ `object_pairs_hook` ตรวจชื่อสมาชิกซ้ำในทุก Object ก่อนแปลงเป็น Dictionary รวมถึงชื่อที่ตรงกันหลังถอด JSON escape เช่น `id` กับ `\u0069d` การปฏิเสธชื่อซ้ำเป็นนโยบายของโครงการเพื่อป้องกันค่าที่ถูกทับก่อนตรวจ Schema

นโยบายของ Evaluator ใช้ `parse_float` ตรวจว่าค่าที่อ่านได้เป็น `float` แบบ finite ตัวเลขเช่น `1e400` มีรูปแบบ JSON Number ที่ถูกต้อง แต่เกินช่วง finite ของ `float` จึงถูกปฏิเสธพร้อมข้อความระบุสาเหตุ ตัวเลข finite ที่อยู่ในช่วง เช่น `1e308` ยังอ่านได้

หากอ่าน JSON ไม่สำเร็จ CLI ใช้ Error Handler เดิมเพื่อแจ้งสาเหตุใน stderr และคืน Exit `1` ก่อนคำนวณ Metrics หรือเปิดไฟล์รายงาน Regression Tests ครอบคลุมตัวอ่าน JSON และการรัน CLI จริงทั้งกรณีที่ไฟล์รายงานยังไม่มีและมีอยู่แล้ว

## 9. ความปลอดภัยและความเป็นส่วนตัว

เน้นป้องกันภัย ไม่สร้างบทพูดหรือระบบสำหรับหลอกคนจริง ไม่ใช้ข้อมูล OTP, Password หรือข้อมูลการเงินจริง ใช้ข้อมูลสมมติหรือได้รับอนุญาตและตัดข้อมูลระบุตัวตน ไม่แชร์ผลวิเคราะห์กับบุคคลอื่นโดยอัตโนมัติ ไม่ระบุว่าบุคคลเป็นมิจฉาชีพจากสัญญาณเพียงอย่างเดียว เก็บข้อมูลเท่าที่จำเป็นและกำหนดวิธีลบ ตรวจข้อกำหนดของมหาวิทยาลัยและการขอความยินยอมก่อนวิจัยกับมนุษย์ การอนุมัติแนวคิดไม่ใช่การอนุมัติจริยธรรมการวิจัยหรือการรับรองความปลอดภัย

## 10. Decision Log

| ID | วันที่ | การตัดสินใจ / ข้อเสนอ | สถานะและเหตุผล |
| --- | --- | --- | --- |
| D-001 | 2026-11-27 | AI Engine เป็นผลงานหลัก | แนวคิดได้รับความเห็นชอบจากอาจารย์; Application เลือกภายหลัง |
| D-002 | 2026-11-27 | Python Rule-based, Standard Library ก่อน | แนวทางเดิม; ลดความซับซ้อนและทดสอบได้ |
| D-003 | 2026-11-27 | เจ้าของโครงการควบคุม Git ทั้งหมด | ตกลงแล้ว; Codex ห้ามรัน Git |
| D-004 | 2026-11-27 | ศึกษา PyBot แบบ Read-only | Codex ส่งรายงานแล้ว; ไม่ใช้ซอร์สทั้งโปรเจกต์เป็นผลงาน |
| D-005 | 2026-11-27 | DESIGN.md ภาษาไทยและ History ต่อ Branch | ตกลงแล้วตามคำขอล่าสุด |
| D-006 | 2026-11-27 | `main` + Branch ทีละงาน, ชื่อและ Tag ตาม Milestone | ข้อเสนอ; ทบทวนก่อนเริ่ม Git |
| D-007 | 2026-11-27 | คง Session Memory ไว้ V0.5 | ข้อเสนอของ ChatGPT; แตกต่างจากคำแนะนำ V0.1 ของ Codex เพื่อวัดผลแยกทีละความสามารถ |
| D-008 | 2026-11-27 | Test-first และแยก Held-out นอก Workspace | หลักแยกชุดข้อมูลตามแผนเดิม; วิธีจัดเก็บเป็นข้อเสนอเชิงปฏิบัติ |
| D-009 | 2026-11-27 | Adaptive Roadmap | เจ้าของโครงการยืนยันว่าเพิ่ม แทรก แยก รวม เปลี่ยนชื่อ หรือปรับลำดับ Branch และ Milestone ได้ตามผลการทดลอง โดยบันทึกเหตุผลและรักษาประวัติเดิม |
| D-010 | 2026-11-27 | Repository `thai-anti-scam-ai` | เจ้าของโครงการเลือกชื่อและส่งภาพ VS Code/Terminal ที่แสดง `main` และ README.md |
| D-011 | 2026-11-27 | เพิ่ม GitHub Actions CI ก่อน Baseline V0.1 | เจ้าของโครงการเสนอใน TASK-003 ให้แทรก `ci/github-actions` ตาม Adaptive Roadmap เพื่อให้ตรวจ Syntax และรันชุดทดสอบซ้ำได้บน Push และ PR ก่อนเริ่ม AI Engine โดยใช้ Test Runner เดียวกับ Local |
| D-012 | 2026-11-27 | บังคับอัปเดต DESIGN.md ก่อน Commit และ Push ในทุก Branch | เจ้าของโครงการกำหนดใน TASK-003-R1 เพื่อบันทึกเหตุผล แผน และผลทดสอบก่อนส่งงาน พร้อมแยกความพร้อมในเครื่องออกจากผล Remote CI และหลักฐานการ Merge |
| D-013 | 2026-11-27 | กำหนด Intent Taxonomy V0.1 แปดประเภท | ใช้ชุด Intent ที่เจ้าของโครงการกำหนดใน TASK-004 แทนข้อเสนอเบื้องต้นในข้อ 5.1 โดยแยก HELP ออกจาก BOT_CAPABILITIES และแยก EMPTY_INPUT ออกจาก UNKNOWN เพื่อกำหนดพฤติกรรมที่ทดสอบได้ก่อนเขียนกฎ |
| D-014 | 2026-11-27 | เสนอ Input/Output Contract สำหรับ V0.1 | รับ Python `str` และคืน `intent`, `response` ภาษาไทย และ `rule_id` หรือ `null` ตามกรณี วิธีจัดการ Non-string ที่เสนอคือ `TypeError` รอยืนยันก่อน Implementation |
| D-015 | 2026-11-27 | เริ่มด้วย Development Dataset ขนาดเล็ก | ใช้ข้อความสมมติภาษาไทย 32 ตัวอย่าง แบ่งแต่ละ Intent เท่ากันเพื่อทบทวน Label, Expected Behavior และกรณีขอบเขตได้ง่าย |
| D-016 | 2026-11-27 | ใช้ Always-UNKNOWN และแยก Predictor ออกจาก AI Runtime | ใช้ตัวจำแนกค่าคงที่ใน Evaluation Script เป็นจุดเทียบก่อนเขียนกฎ และเปิดให้ใช้สูตร Evaluator เดิมกับ Predictor อื่นได้ |
| D-017 | 2026-11-27 | ใช้ Development Accuracy สำหรับเทียบระหว่างพัฒนา | รายงานความแม่นยำสุดท้ายของงานวิจัยด้วย Independent Evaluation ที่ไม่ถูกใช้ปรับกฎ |
| D-018 | 2026-11-27 | เก็บ Held-out Dataset นอก Public Repository | เก็บแยกจาก Workspace ที่ Agent เข้าถึงได้และ CI ปกติ เจ้าของโครงการเป็นผู้ควบคุมการประเมินอิสระ |
| D-019 | 2026-11-27 | ให้คุณภาพและความเสถียรมาก่อนความเร็ว | เจ้าของโครงการกำหนดให้ยึดความถูกต้อง ความน่าเชื่อถือ และมาตรฐานการใช้งานจริงเป็นเกณฑ์พัฒนา |
| D-020 | 2026-11-27 | เลือกเทคโนโลยีตามหลักฐานและความเหมาะสม | ประเมินข้อจำกัด คุณภาพ และความเหมาะสมก่อนเลือก เครื่องมือภายนอกต้องมีผลการศึกษา เหตุผล License และการอนุมัติ |
| D-021 | 2026-11-27 | ใช้ Quality Gate ก่อนปิด Branch | จัดระดับข้อค้นพบ ตรวจหลักฐานและ Acceptance Criteria ก่อน Commit/Push และแยกการยืนยัน Remote CI กับ Merge |
| D-022 | 2026-11-27 | ปรับกฎหลายรอบใน Version เดิมได้ | ทำซ้ำตามผลทดสอบและการวิเคราะห์ข้อผิดพลาด แทรกงานหรือ Branch ตาม Adaptive Roadmap เมื่อได้รับอนุมัติ เพิ่ม Version เมื่อความสามารถและผลทดสอบรองรับ |
| D-023 | 2026-11-27 | ใช้ Strict JSON Parsing สำหรับ Dataset ของ Evaluator | ปฏิเสธค่าพิเศษนอกมาตรฐาน ตัวเลขที่แปลงเป็น float อนันต์ และชื่อสมาชิกซ้ำทุกระดับก่อน Schema Validation ใช้ Regression Tests ตรวจการ Parse และสถานะ CLI โดยรักษา Metrics, Hash และรายงาน Baseline เดิมสำหรับ Dataset ที่ถูกต้อง |
| D-024 | 2026-11-27 | ใช้ README.md เป็น Project Homepage พร้อมแผนภาพ Mermaid | อ้างความสามารถและผลตรวจจากโค้ด การตั้งค่า รายงาน หรือหลักฐานที่ยืนยันแล้ว แยก Current Implementation ออกจาก Planned Capabilities และใช้ Mermaid แบบ inline ที่แก้ไขได้เพื่อให้ GitHub อ่านแผนภาพจาก Markdown ได้ Badge ระบุสถานะของ `main` เท่านั้น |
| D-025 | 2026-11-27 | ใช้ PyBot เป็น Architecture Reference และปรับใช้เฉพาะหลักการที่เหมาะสม | อ้าง Public Snapshot แบบเจาะจง แยกสิ่งที่อ่านพบออกจากการตัดสินใจของโครงการ เลือก Separation of Responsibilities และการทดสอบย้อนกลับตามขอบเขต งานนี้ไม่นำ Source Code, Rules หรือ Response Pools ของ PyBot มาใช้ |
| D-026 | 2026-11-27 | แยก Current Implementation ออกจาก Proposed Architecture และออกแบบโดยคำนึงถึงภาษาไทย | ระบุสิ่งที่ยังไม่มี Runtime อย่างชัดเจน และทดลอง Normalization กับภาษาไทยโดยรักษา Raw Text, คำปฏิเสธ และขอบเขตของหลักฐานก่อนเลือกวิธี |
| D-027 | 2026-11-27 | แยกการประเมิน Anti-Scam ออกจากการประเมินบทสนทนา | วัด Risk ตาม Label ภาษาไทยด้วย Precision, Recall และ Error Rates เมื่อมีระบบให้ประเมิน SmolTalkBench Win Rate และ Always-UNKNOWN Development Baseline วัดคนละขอบเขตกับผล Anti-Scam |
| D-028 | 2026-11-27 | ใช้ README เป็น Product-focused Project Homepage | หลังเจ้าของโครงการตรวจหน้า GitHub จริง ให้เน้นความสามารถ สถาปัตยกรรม วิธีใช้งาน และผลประเมินสำหรับผู้อ่านภายนอก รายละเอียดการทำงานภายในและประวัติอยู่ใน DESIGN.md และ AGENTS.md |
| D-029 | 2026-11-27 | ใช้ Project Banner แบบ SVG ต้นฉบับสำหรับ Visual Identity | ให้หน้าหลักสื่อถึงงานวิจัยภาษาไทยแบบใช้กฎด้วยตัวอักษรไทยและโล่เชิงสัญลักษณ์ บนพื้น Navy–Teal ใช้ SVG เพื่อรักษาความคมชัดและแก้ไข Source ได้ แยกภาพประจำโครงการจากแผนภาพ Runtime ใช้สถานะ Research in Progress โดยไม่กล่าวอ้างผลหรือความพร้อมใช้งาน และไม่ใช้ Assets ของ PyBot |
| D-030 | 2026-11-27 | ใช้ ban.png เป็น Banner บน README | เจ้าของโครงการเลือกภาพนี้สำหรับหน้าหลัก เก็บ SVG ต้นฉบับไว้ตามเดิม และกำกับภาพว่าแสดงแนวคิดงานวิจัยที่ยังไม่ได้ Implement |
| D-031 | 2026-11-27 | ยืนยัน ban.png เป็น Banner ที่ใช้งานจริงก่อนส่งงาน | ทำตามการเลือกของเจ้าของโครงการใน D-030 และแก้ Directory Tree ให้ตรงกับไฟล์จริงที่พบในรอบ R6-FINAL ประวัติการสร้าง SVG ยังคงอยู่ใน D-029 และ H-017 |
| D-032 | 2026-11-27 | แทรก TASK-005 Analysis Phase ก่อน AI Prototype V0.1 | เจ้าของโครงการกำหนด Branch และขอบเขตเพื่อทบทวน Contract กับ Regression ก่อนเริ่ม Runtime ผลกระทบคือ Prototype ยังอยู่ในแผนและรอการอนุมัติหลังทบทวน |
| D-033 | 2026-11-27 | เสนอนโยบาย Input, Selection, Output และ Regression ที่ตรวจย้อนกลับได้ | Proposed · คง Taxonomy ตาม D-013 และบันทึก Q-00 ถึง Q-14 หลักฐาน String Operations ยังไม่พอเลือก Normalization หรือเพดานความยาว รายละเอียดรอทดลองและทบทวน |
| D-034 | 2026-11-27 | ใช้มาตรฐาน Concise Documentation | เจ้าของโครงการกำหนดให้ลดเนื้อหาซ้ำและเก็บหลักฐานที่ใช้ตรวจซ้ำได้ ความละเอียดของการศึกษาและทดสอบขึ้นกับงาน [AGENTS.md](AGENTS.md#concise-documentation) |
| D-035 | 2026-11-27 | เสนอ Raw เป็นตัวควบคุมและ strip + NFC สำหรับทดสอบ Matching View หลังตรวจ Input | Proposed · รักษาความต่าง 8/8 และรวมคู่เทียบเท่า 3/8 ในชุดสมมติ ส่วน compatibility folding และเพดานความยาวต้องศึกษาต่อ |
| D-036 | 2026-11-27 | เสนอ Input Policy, ลำดับเลือกกฎ และ Response Contract V0.1 | Proposed · ตรวจอักขระก่อน blank ใช้ allowlist TAB/LF/CR จัดกฎภายใน Intent ตาม Priority → Specificity → rule_id และแยก ambiguity จาก Internal Error |
| D-037 | 2026-11-27 | ใช้ Contract ที่เจ้าของโครงการเลือกเป็นฐาน Regression Specification ของ R3 | ใช้ในชุดอ้างอิงรอบนี้ · Pending ไม่มีผลคาดหวังบังคับ ส่วนการอนุมัติ Runtime และ Template รอการตรวจทาน |
| D-038 | 2026-11-28 | เสนอแก้การตรวจ oracle ขัดกันข้ามหมวดก่อนตรึง Regression | Proposed · กำหนดความเท่ากันตามจุดเรียกและ Configuration เดียวกัน รอเจ้าของทบทวนโดยคง Expected Outcome เดิม |
| D-039 | 2026-11-28 | ใช้จุดเรียกและ Raw Typed Fixture ตรวจความขัดแย้ง และตรวจผลคาดหวังเทียบ Contract | Implemented เฉพาะ validator · ตรวจผู้ชนะและ path จาก Fixture โดยคงผลคาดหวังเดิม ส่วน Pending, S15, Template และ Result Contract รอ Owner Approval |
| D-040 | 2026-11-28 | เจ้าของอนุมัติผล Intent สี่กรณี, ZWSP เดี่ยว S15, Template และ Result Contract V0.1 | อนุมัติใน R6 · คง Raw ตาม Input Policy เดิม ใช้ frozen dataclass พร้อม Runtime Validation และอนุมัติขอบเขตการทดลองชั่วคราว 32,768 raw code points กับ 2 วินาทีต่อ child process |
| D-041 | 2026-11-28 | เจ้าของโครงการกำหนด TASK-006 บน `feat/v0.1-runtime-foundation` | ใช้ Behavioral Contract R6 ทำสามส่วนพื้นฐานและพิสูจน์แต่ละส่วนก่อนเริ่มกฎ, Resolver, Response Selection หรือ CLI |
| D-042 | 2026-11-28 | เจ้าของโครงการกำหนด TASK-007 บน `feat/v0.1-rule-matching-guards` | จับคู่และรวบรวมหลักฐานจากวลีที่อนุมัติ เก็บทุก Candidate ที่ผ่าน Guard พร้อมช่วงใน Matching Text การตัดสินผู้ชนะและการเลือกคำตอบรอขั้นถัดไป |
| D-043 | 2026-11-28 | เจ้าของโครงการกำหนด TASK-008 บน `design/v0.1-candidate-resolver` | เพิ่มงานวิเคราะห์ก่อนเขียน Resolver โดยใช้ Contract และ Expected Outcomes ที่ตรึงใน R6 |
| D-044 | 2026-11-28 | เสนอ Resolver แบบ pure function รับ Candidate ที่ผ่าน Guard พร้อมหลักฐานบทบาท และคืน Decision ภายในแยกจากการเลือกคำตอบ | Proposed · หลักฐานบทบาทยังไม่อยู่ใน Collection และ span ปัจจุบันอ้าง Matching Text รอเจ้าของโครงการอนุมัติ interface, reason codes และขอบเขตงานถัดไป |
| D-045 | 2026-11-28 | อนุมัติ Role Evidence และ frozen Decision Record (TASK-008-R1 D1–D2) | Owner Review ของ TASK-008 อนุมัติให้ใช้หลักฐานจากกฎและบริบทที่ตรวจย้อนกลับได้ ใช้ผู้ชนะเฉพาะ RESOLVED รวม explicit UNKNOWN และแยก Record จาก Response Text |
| D-046 | 2026-11-28 | อนุมัติ Rule Registry และ Input Routing ก่อน Resolver (TASK-008-R1 D3–D4) | ตรวจ Candidate เทียบ Registry และรายงาน metadata mismatch เป็น Configuration Error ส่งเฉพาะ content เข้า Resolver หลังแยก empty กับ format_only หลักการนี้ใช้แทนส่วนที่เกี่ยวข้องในข้อเสนอ D-044 |
| D-047 | 2026-11-28 | เจ้าของโครงการกำหนด TASK-009 บน `feat/v0.1-candidate-resolver` | ใช้ D1–D4 ทำ Registry, Role Evidence, Resolver และ Input Routing แบบ Test-first ให้ `decide` คืน Decision Record เพื่อทดสอบก่อนเชื่อม Response Selection |
| D-048 | 2026-11-28 | ใช้ Template R6 แบบคงที่ใน Response Selection (TASK-010) | ใช้แค็ตตาล็อกใน Runtime และเทียบถ้อยคำทุกเส้นทางกับ Regression JSON ผ่านเทสต์ เลือกด้วย Intent และ path จาก Decision ที่ผ่านการตรวจ ทวน Rule Registry แล้วคืน Result เดิม |
| D-049 | 2026-11-28 | ใช้ `thai_ai.engine.process_text()` เป็น Public API ของ Engine V0.1 (TASK-011) | Engine เป็นเจ้าของ Registry snapshot ต่อการเรียก ส่ง instance เดียวกันผ่านการตัดสินและเลือกคำตอบ ใช้ชุดกฎเริ่มต้นของ TASK-007 และรักษา interface ของ Component |
| D-050 | 2026-11-30 | เพิ่มวลีตรงสำหรับ BOT_CAPABILITIES และ HELP และใช้ข้อความ BOT_IDENTITY ตาม TASK-013 | เพิ่มกฎเฉพาะวลีเพื่อให้ Rule ID ตรวจย้อนกลับได้ แยกข้อความและผลคาดหวังของงานนี้ไว้ใน [R6 Amendment](datasets/regression/v0.1-task-013-amendment.json) |
| D-051 | 2026-11-30 | ใช้ Python Reference Implementation ระหว่างพัฒนาและกำหนด Cross-platform เป็นเป้าหมายระยะยาว | เจ้าของโครงการอนุมัติทิศทางตาม §5.2 และกำหนด TASK-016 สำหรับ Terminal Chat, Test Distribution และศึกษา Mobile Deployment เบื้องต้น ภาษาสำหรับ Production รอหลักฐานเปรียบเทียบ |

## 11. Development History (บันทึกเพิ่มตามงานจริง)

ไม่เขียนประวัติให้เหมือนงานสำเร็จล่วงหน้า ไม่ลบผลที่เคยล้มเหลว ให้เพิ่มรายการแก้ไขพร้อมเหตุผล และแยกผลจากรายงาน Codex ออกจากผลที่เจ้าของโครงการยืนยันใน Terminal/Git

### H-001 — PRE-REPO / Environment Inspection

- วันที่: 2026-11-27 | สถานะ: เสร็จสำหรับขอบเขตตรวจเบื้องต้น
- งาน: ตรวจ System, Python, Pip, Git, Codex, Workspace, Storage, Authentication, Standard Library และ PTY
- เหตุผล: ยืนยันความพร้อมก่อนสร้างโครงการ ไม่แก้เครื่องโดยไม่จำเป็น
- ผลจริง: ตามข้อ 3; Python และ Git เรียกใช้ได้, Authentication/Import/PTY ผ่าน
- ข้อจำกัด: Storage 7.7 GiB; สาเหตุของ Shell Warning ยังไม่ยืนยัน; ไม่มี AI Test
- หลักฐาน: ผล Terminal สองชุดจากเจ้าของโครงการ
- Branch / Commit / Push: N/A (ก่อนสร้าง Repository)
- งานถัดไป: ศึกษา PyBot (ดำเนินการแล้วใน H-002)

### H-002 — PRE-REPO / TASK-001 PyBot Study

- วันที่: 2026-11-27 | สถานะ: ได้รับรายงานและสรุปแล้ว; การตรวจ Source ซ้ำอิสระยังไม่ครบ
- งาน: Codex ศึกษา README, License, Source, Runtime, Memory, Arbiter, Tests และ Benchmark แบบ Read-only
- เหตุผล: เรียนรู้หลักการออกแบบโดยไม่ Clone หรือใช้โค้ดทั้งโครงการ
- ผล: พบแนวคิดแยกโมดูล กฎและ Priority; Static Trace กรณีรูปประโยคแนะนำตัว; ข้อค้นพบและแหล่งอ้างอิงตามข้อ 4
- ข้อจำกัด: ไม่มี Runtime Test ใหม่ ไม่มีการวัด Benchmark ซ้ำ; Source Revision ภายในที่ระบุใน CLI ไม่พบตามรายงาน
- หลักฐาน: รายงาน TASK-001 ฉบับเต็มที่เจ้าของโครงการส่ง
- Branch / Commit / Push: N/A (ก่อนสร้าง Repository)
- งานถัดไป: ออกแบบ V0.1, Branch Strategy และ DESIGN.md

### H-003 — PRE-REPO / Design and Branch Planning

- วันที่: 2026-11-27 | สถานะ: จัดทำร่าง DESIGN.md แล้ว รอเจ้าของโครงการทบทวน
- งาน: รวมบริบทเดิม ผล Environment และรายงาน PyBot; เสนอ Scope V0.1, Branch Roadmap, Acceptance Criteria, Git Workflow และ History
- เหตุผล: ควบคุมขอบเขตและวัดพัฒนาการทีละ Branch พร้อมหลักฐานสำหรับรายงานจบ
- ผล: เอกสาร DESIGN.md ฉบับ 0.1; ยังไม่มีโค้ดหรือ Repository ใหม่
- ข้อจำกัด: ชื่อ Repository, รายละเอียด Acceptance Criteria, เกณฑ์เชิงตัวเลขและ Branch Strategy ยังต้องยืนยัน; ไม่มี Test หรือ Benchmark ใหม่
- Branch / Commit / Push: N/A (ก่อนสร้าง Repository)
- งานถัดไป: ทบทวนแผน จากนั้นเจ้าของโครงการเริ่ม Git บน `main` ด้วยคำสั่งเฉพาะสถานะจริง แล้วเริ่ม `chore/project-foundation`

### H-004 — `main` / Repository Initialization

- วันที่: 2026-11-27 | สถานะ: IN_PROGRESS
- งาน: เจ้าของโครงการสร้าง Repository ชื่อ `thai-anti-scam-ai` และเปิดใน VS Code; ภาพ Terminal แสดง `~/Project/thai-anti-scam-ai` บน `main`
- ผลที่เห็น: README.md มีหัวข้อ `# thai-anti-scam-ai`; ยังไม่เห็น DESIGN.md ใน Explorer ขณะถ่ายภาพ
- เหตุผล: ตั้งต้นประวัติโครงการก่อนเริ่มพัฒนา
- ข้อตกลง: Roadmap ยืดหยุ่นตาม D-009; ปรับ DESIGN.md ฉบับ 0.2 ให้ตรงชื่อและสถานะจริง
- หลักฐาน: ภาพ VS Code และ Terminal ที่เจ้าของโครงการส่ง
- ข้อจำกัด: ยังไม่ได้ตรวจ `git status`, Initial Commit SHA, Remote, Upstream, Visibility หรือผล Push; ไม่มี AI Test
- Git: `main` ตามภาพ; Commit/Push/Merge/Tag ยังไม่ยืนยัน
- งานถัดไป: เจ้าของโครงการนำ DESIGN.md เข้า Repository ตรวจสถานะ Git และบันทึกเอกสารตั้งต้น จากนั้นสร้าง `chore/project-foundation` เพื่อให้ Codex ทำ TASK-002

### H-005 — `chore/project-foundation` / TASK-002

- วันที่: 2026-11-27 | สถานะ: IN_PROGRESS (รอเจ้าของโครงการตรวจทาน)
- Branch มาจากข้อมูลที่เจ้าของโครงการแจ้ง ส่วนสถานะ `main` ใน H-004 และข้อ 13 เป็นข้อมูล ณ ช่วง Repository Initialization
- งาน: วางโครงสร้างเอกสารและ Package ขั้นต่ำสำหรับการพัฒนา Rule-based AI ภาษาไทยตามเกณฑ์ของ TASK-002
- ไฟล์ที่สร้าง: `AGENTS.md`, `.gitignore`, `thai_ai/__init__.py`, `tests/__init__.py`
- ไฟล์ที่แก้ไข: `README.md`, `DESIGN.md`
- ผลตรวจสภาพแวดล้อม: `python3 -B --version` ได้ `Python 3.14.8` และ `uname -sm` ได้ `Darwin arm64` ทั้งสองคำสั่งมี Exit Status 0
- ผลตรวจ Import: `python3 -B -S -c 'from pathlib import Path; import thai_ai; import tests; assert Path(thai_ai.__file__).resolve() == Path("thai_ai/__init__.py").resolve(); assert Path(tests.__file__).resolve() == Path("tests/__init__.py").resolve(); print("Package import: OK")'` มี Exit Status 0 และแสดง `Package import: OK`
- ผลตรวจโครงสร้างก่อนเพิ่มรายการนี้: สคริปต์ Python Standard Library ผ่านด้วย Exit Status 0 ตรวจว่าเอกสารอ่านได้เป็น UTF-8 ลิงก์จาก README ชี้ไปที่ DESIGN.md ไฟล์ Package ทั้งสองมีเฉพาะ Docstring ไม่มี Runtime Import และ SHA-256 ของ DESIGN.md ตรงกับต้นฉบับ ณ เวลาที่ตรวจ
- ผลตรวจหลังเพิ่มรายการ: สคริปต์ Python Standard Library มี Exit Status 0 และแสดง `TASK-002 history entry: OK` กับ `Original DESIGN.md bytes: preserved` โดยคำนวณ SHA-256 หลังตัดรายการ H-005 ออกจากข้อมูลในหน่วยความจำ
- กรณีศึกษา PyBot: ใช้สรุปในข้อ 4 ไฟล์ต้นทางของรายงาน TASK-001 ฉบับเต็มยังไม่ได้ถูกนำเข้า Repository และไม่มีการตรวจ Source Code ของ PyBot เพิ่มเติมในงานนี้
- ข้อจำกัด: ยังไม่มี AI Engine, CLI, Scam Detection, Intent Rules, Response Rules, Session Memory, Evaluation Dataset หรือ Functional Tests จึงไม่มีผลทดสอบพฤติกรรม AI หรือ Benchmark ไม่ได้เข้าถึง Held-out Dataset ไม่ได้ติดตั้ง Dependency หรือสร้าง Virtual Environment และไม่ได้ดำเนินการ Git
- งานถัดไป: ให้เจ้าของโครงการตรวจทานรายการไฟล์และผลตรวจ TASK-002 ก่อนพิจารณางานถัดไปตาม Roadmap

### H-006 — `chore/project-foundation` / TASK-002-R1

- วันที่: 2026-11-27 | สถานะ: `READY_FOR_COMMIT`
- ผลการ Review: เจ้าของโครงการยืนยันว่าได้ตรวจทานไฟล์ก่อน Commit แล้ว และ Project Foundation ผ่าน Acceptance Criteria ด้านโครงสร้างและเอกสารของ TASK-002
- ผลตรวจ Package ตามรายงาน TASK-002: Import `thai_ai` และ `tests` จากไฟล์ใน Repository สำเร็จบน Python 3.14.8 / Darwin arm64 ด้วย Exit Status `0` และ Output `Package import: OK` คำสั่งที่รันจริงอยู่ใน H-005
- ผลตรวจโครงสร้างตามรายงาน TASK-002: สคริปต์ Python Standard Library จบด้วย Exit Status `0` ตรวจว่ารายการไฟล์ตรงตามขอบเขต เอกสารอ่านได้เป็น UTF-8 ลิงก์ใน README ชี้ไปที่ DESIGN.md และไฟล์ Package ทั้งสองมีเฉพาะ Docstring โดยไม่มี Runtime Import การตรวจ SHA-256 ยืนยันว่าเนื้อหาเดิมของ DESIGN.md ตรงกับต้นฉบับของ TASK-002 หลังแยก H-005 ออกในหน่วยความจำ
- ข้อจำกัด: Functional Tests, AI Algorithm และ Benchmark ยังไม่ได้สร้าง ผล Import ครอบคลุมเฉพาะการโหลด Package
- ไฟล์ที่แก้ไขใน TASK-002-R1: `DESIGN.md`
- สถานะ Git: เจ้าของโครงการยังไม่ได้ Commit, Push หรือ Merge สำหรับ Project Foundation
- งานถัดไปที่เสนอ: `test/v0.1-baseline` เพื่อกำหนดพฤติกรรมที่คาดหวังและชุดทดสอบ AI V0.1 ก่อนเขียนกฎ
- Adaptive Roadmap: ชื่อ ลำดับ และขอบเขตของ Branch และ Milestone ในอนาคตยังปรับได้ตามผลการทดลอง เมื่อเจ้าของโครงการอนุมัติและบันทึกเหตุผลไว้

### H-007 — `chore/project-foundation` / ปิด TASK-002

- วันที่บันทึก: 2026-11-27 | สถานะ: `MERGED`
- หลักฐานจากเจ้าของโครงการใน TASK-003: Initial Commit `36281b8`, Initial Design Commit `7139bbc`, Project Foundation Commit `8022db1` และ Merge Commit `8bda4e8` โดย Pull Request #1 ถูก Merge เข้า `main` แล้ว
- เจ้าของโครงการยืนยันว่า `main` ตรงกับ `origin/main` และ Working Tree ไม่มีการเปลี่ยนแปลงค้างก่อนสร้าง Branch ใหม่ ใช้หลักฐานจากเจ้าของโครงการโดยตรง

### H-008 — `ci/github-actions` / TASK-003 CI Setup

- วันที่: 2026-11-27 | Local Verification: ผ่าน | Remote CI: `PENDING_REMOTE_VERIFICATION`
- งาน: เพิ่ม CI ตามข้อเสนอของเจ้าของโครงการก่อน Baseline V0.1 ตาม D-011 และข้อ 6.3
- ไฟล์ที่สร้าง: `.github/workflows/ci.yml`, `scripts/__init__.py`, `scripts/run_tests.py`, `tests/test_foundation.py`, `tests/test_run_tests.py`
- ไฟล์ที่แก้ไข: `AGENTS.md`, `README.md`, `DESIGN.md`
- Local Tests: `python3 -B -m scripts.run_tests` บน Python 3.14.8 / Darwin arm64 ได้ Exit Status `0` และ `OK` รวม 9 Tests (Pass 9, Fail 0, Error 0, Skip 0) แบ่งเป็น Foundation Smoke Tests 3 และ Test Runner Regression Tests 6
- Syntax: รันขั้นตอน `Check Python syntax` ด้วย Python Standard Library ในเครื่อง Compile สำเร็จ 6 ไฟล์ (Exit Status `0`) ตรวจไวยากรณ์ YAML ของ Workflow ด้วย Ruby Psych ได้ `Workflow YAML syntax: OK` (Exit Status `0`) ไม่เกิด Bytecode Cache ในสามไดเรกทอรีที่ตรวจ
- การตรวจ Exit Code ด้วย Suite จำลองและ `unittest.mock`: ผ่านทั้งหมดและชุดที่มีทั้งผ่านกับ Skip คืน `0` กรณี Failure, Error, 0 Tests และ Skip ทั้งหมดคืน `1` ตามที่กำหนด
- ข้อจำกัด: ยังไม่มีหลักฐานการรันบน GitHub-hosted Runner และยังไม่ได้สร้าง AI Algorithm, AI Behavior Tests หรือ Benchmark ไม่ได้ติดตั้ง Dependency และไม่ได้เข้าถึง Held-out Evaluation
- งานถัดไปที่เสนอ: หลังเจ้าของโครงการยืนยันผล Remote CI ให้พิจารณา TASK-004 บน `test/v0.1-baseline` เพื่อกำหนดพฤติกรรมที่คาดหวังและชุดทดสอบ AI V0.1 ก่อนเขียนกฎ

### H-009 — `ci/github-actions` / TASK-003-R1

- วันที่: 2026-11-27 | สถานะก่อน Commit: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- เป้าหมายและเหตุผล: ตรวจ Local Verification ครั้งสุดท้ายก่อนเจ้าของโครงการดำเนินการ Git และบันทึกข้อกำหนดการอัปเดต DESIGN.md สำหรับทุก Branch ตาม D-012
- ผล Review จาก ChatGPT ที่เจ้าของโครงการแจ้ง: รายงาน TASK-003 และ Configuration ของ `ci.yml` ผ่านตามขอบเขตที่กำหนด การ Review ดังกล่าวยังไม่ครอบคลุมการตรวจ Source Code ทุกไฟล์โดยอิสระ
- ผลตรวจ Local ของ Codex: รัน `python3 -B -m scripts.run_tests` จาก Repository Root บน Python 3.14.8 / Darwin arm64 ได้ `Ran 9 tests`, `OK` และ Exit Status `0` (Pass 9, Failure 0, Error 0, Skip 0) ตรวจ Python Syntax ผ่าน 6 ไฟล์ และตรวจ Workflow YAML Syntax กับ Configuration ด้วย Ruby Psych ผ่าน ทั้งสามการตรวจได้ Exit Status `0` ผล Suite จำลองทั้งหกกรณีตรงกับ TASK-003 ตามตารางข้อ 6.3.1
- ไฟล์ที่แก้ไข: `DESIGN.md` และ `AGENTS.md`
- หลักฐาน Git สำหรับ Branch นี้: Commit, Push, PR และ Merge ยังไม่ได้รับการยืนยันจากเจ้าของโครงการ
- งานถัดไป: เจ้าของโครงการ Commit และ Push แล้วตรวจผล GitHub Actions เพื่อยืนยันการทำงานบน Runner จริง จากนั้นพิจารณา TASK-004 Test Design & Baseline บน `test/v0.1-baseline` เพื่อกำหนดพฤติกรรมและชุดทดสอบก่อนเขียนกฎ

### H-010 — `ci/github-actions` / ปิด TASK-003 และ TASK-003-R1

- วันที่บันทึก: 2026-11-27 | สถานะ: `MERGED`
- เจ้าของโครงการยืนยันว่า PR #2 ของ `ci/github-actions` Merge เข้า `main` ด้วย Merge Commit `30e52b1`
- Remote CI ผ่านตามคำยืนยันของเจ้าของโครงการและภาพหน้า GitHub ที่แสดง Merge Commit พร้อมเครื่องหมายตรวจสอบสีเขียว รายละเอียด Workflow Run ID, Remote Test Log, Remote Test Count, ระยะเวลารัน และ Full Commit SHA ยังไม่มีหลักฐานยืนยัน
- ผล Local รอบสุดท้ายก่อนปิด Branch อยู่ใน H-009 และข้อ 6.3.1

### H-011 — `test/v0.1-baseline` / TASK-004

- วันที่: 2026-11-27 | สถานะ: `IN_PROGRESS` · รอเจ้าของโครงการ Review
- เป้าหมายและเหตุผล: กำหนดพฤติกรรม V0.1 ล่วงหน้าและวัด Reference Baseline บน Dataset ที่มี Version และ SHA-256 เพื่อให้ตรวจและเปรียบเทียบผลการพัฒนาในภายหลัง
- ไฟล์ที่สร้าง: `docs/v0.1-behavior.md`, `datasets/development/v0.1.json`, `scripts/evaluate_baseline.py`, `tests/test_dataset.py`, `tests/test_baseline.py` และ `reports/baseline-v0.1.json`
- ไฟล์ที่แก้ไข: `README.md` และ `DESIGN.md`
- สภาพแวดล้อม: Python 3.14.8 / Darwin arm64
- ผลก่อนและหลัง: `python3 -B -m scripts.run_tests` ก่อนแก้ไขได้ 9 Tests (Pass 9, Failure 0, Error 0, Skip 0) และหลังแก้ไขได้ 22 Tests (Pass 22, Failure 0, Error 0, Skip 0) ทั้งสองรอบ Exit Status `0` ตรวจ Syntax ตาม CI ด้วย `compile()` ผ่าน 9 ไฟล์ (Exit Status `0`)
- ผล Baseline: `python3 -B -m scripts.evaluate_baseline` และ `python3 -B -m scripts.evaluate_baseline --output reports/baseline-v0.1.json` ได้ Exit Status `0` ทำนายถูก 4 ผิด 28 จาก 32 ตัวอย่าง (Intent Accuracy 12.5%) แถว `UNKNOWN` ถูก 4/4 ส่วนอีกเจ็ด Intent ถูก 0/4 ทุกรายการถูกทำนายว่า `UNKNOWN`
- Dataset Version `v0.1` · SHA-256 `dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed`
- การทำซ้ำ: รันคำสั่งประเมินซ้ำแล้ว Output ตรงกับไฟล์รายงานทุกไบต์ รวมถึง Metrics และ Confusion Matrix
- ปัญหาและข้อจำกัด: ไม่พบข้อผิดพลาดในชุดทดสอบและคำสั่งประเมินที่รัน ผลมาจากข้อความสมมติที่ใช้พัฒนาและวัดเฉพาะ Intent ของตัวจำแนกอ้างอิง ยังไม่มี AI Engine, Behavioral Regression Tests, ผลประเมินแบบอิสระ หรือหลักฐาน Remote CI สำหรับ TASK-004
- งานถัดไปที่เสนอ: หลัง Review ให้พิจารณา TASK-005 AI Prototype V0.1 เพื่อยืนยันวิธีจัดการ Non-string และนำ Test Specification ไปสร้าง Behavioral Regression Tests ก่อนเขียนกฎ

### H-012 — `test/v0.1-baseline` / TASK-004-R1

- วันที่: 2026-11-27 | Final Quality Gate: `NEEDS_REVISION` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- เป้าหมาย: ตรวจคุณภาพข้อกำหนด Dataset เครื่องมือประเมิน และ Assertions ก่อนเจ้าของโครงการ Commit หรือ Push พร้อมบันทึก Engineering Principles ตาม D-019 ถึง D-022
- Dataset Audit: ตรวจครบ 32/32 รายการ เจตนาและพฤติกรรมที่คาดหวังสอดคล้องกับ V0.1 ในบริบทที่กำหนด ไม่มี ID หรือ Input ซ้ำตรงตัว ระบุกรณีกำกวมและความหลากหลายที่จำกัดไว้ในข้อ 8.2 พร้อมเหตุผลที่คง EMPTY_INPUT ทั้งสี่รูปแบบ
- Source และ Test Review: ตรวจการแยก Predictor จาก Evaluator สูตรและแนวแกน Confusion Matrix การคำนวณ Hash และ Assertions ที่กำหนดค่าคาดหวังล่วงหน้า กรณีในหน่วยความจำยืนยันการปฏิเสธ Schema ผิด การส่งต่อ Predictor Exception และผล All Correct, All Incorrect, Mixed และ Zero Support พบ HIGH ด้านการอ่าน JSON ตามข้อ 8.2
- ผลจริงรอบ R1: `python3 -B -m scripts.run_tests` บน Python 3.14.8 / Darwin arm64 จบด้วย Exit Status `0` พบและรัน 22 Tests (Pass 22, Failure 0, Error 0, Skip 0) ตรวจ Syntax ด้วยวิธี CI ผ่าน 9 ไฟล์ (Exit Status `0`) การตรวจจำลองผ่าน stdin จบด้วย Exit Status `0` และยืนยันว่า CLI คืน Exit `1` เมื่อ JSON ผิดไวยากรณ์ทั่วไป แต่คืน `0` สำหรับสองกรณี HIGH
- Baseline รอบ R1: `python3 -B -m scripts.evaluate_baseline` จบด้วย Exit Status `0` ได้ 32 ตัวอย่าง ถูก 4 ผิด 28 และ Intent Accuracy 12.5% ตรวจแยกจากโค้ด Evaluator แล้วว่าทุกแถวมี 4 รายการที่คอลัมน์ `UNKNOWN` เซลล์อื่นเป็น 0 รันซ้ำและเทียบผลตรงกับรายงานเดิมทุกไบต์ โดยใช้รายงานแบบอ่านอย่างเดียว
- Dataset Version `v0.1` · SHA-256 `dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed` ตรงกับรายงานเดิมและผล TASK-004 ใน H-011
- ข้อจำกัด: ผลยืนยันเฉพาะชุดพัฒนาและ Predictor อ้างอิง ยังไม่มีผลพฤติกรรม AI หรือการประเมินอิสระ Commit, Push, PR และ Merge ของ Branch นี้ยังไม่มีหลักฐานยืนยัน
- ไฟล์ที่แก้ไข: `DESIGN.md` และ `AGENTS.md`
- งานถัดไปที่เสนอ: TASK-004-R2 เพื่อแก้ JSON ingestion และเพิ่ม Regression Tests ตามข้อ 8.2 ก่อนผ่าน Quality Gate แล้วจึงพิจารณา TASK-005 ตามการอนุมัติของเจ้าของโครงการ

### H-013 — `test/v0.1-baseline` / TASK-004-R2

- วันที่: 2026-11-27 | Local Quality Gate: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- ข้อค้นพบจาก R1 และ Root Cause: `json.loads()` ใช้ค่าปริยายที่ยอมรับ non-standard constants และเก็บเฉพาะค่าท้ายสุดของชื่อสมาชิกซ้ำ ข้อมูลจึงผ่านถึง Schema Validation ได้ ก่อนแก้ไขยืนยันผ่าน CLI จริงด้วย Dataset จำลองว่า `NaN` และ `expected_intent` ซ้ำต่างคืน Exit `0` และสร้างรายงาน
- วิธีแก้: ใช้นโยบาย D-023 และ Decoder Hooks ตามข้อ 8.3 ก่อนเรียก Evaluator เมื่อข้อมูลผิด CLI แจ้งสาเหตุและจบก่อนเขียนรายงาน
- ไฟล์ที่เปลี่ยน: แก้ `scripts/evaluate_baseline.py` และ `DESIGN.md` เพิ่ม `tests/test_baseline_json.py` จำนวน 8 Tests แบ่งเป็น Parsing 5 และ CLI Integration 3
- ผล Test-first: `python3 -B -m unittest -v tests.test_baseline_json.BaselineCliTests` ก่อนแก้โค้ดรัน 3 Tests และมี 4 subtest failures (Exit `1`) เพราะกรณี `NaN` และคีย์ซ้ำยังคืน Exit `0` ทั้งเมื่อมีและยังไม่มีรายงาน
- ผล Local: `python3 -B -m scripts.run_tests` ก่อนเพิ่ม Tests ผ่าน 22/22 หลังแก้ผ่าน 30/30 (Pass 30, Failure 0, Error 0, Skip 0, Exit `0`) ตรวจ Syntax ตาม CI ผ่าน 10 ไฟล์ (Exit `0`) บน Python 3.14.8 / Darwin arm64
- Baseline ก่อนและหลัง: Always-UNKNOWN คงที่ 32 ตัวอย่าง ถูก 4 ผิด 28 และ Accuracy 12.5% โดย `UNKNOWN` ถูก 4/4 และอีกเจ็ด Intent ถูก 0/4 Confusion Matrix เหมือนเดิม
- การทำซ้ำ: `python3 -B -m scripts.evaluate_baseline` ได้ Exit `0` การเปรียบเทียบสองรอบด้วยและไม่มี `--output` ไปยังไดเรกทอรีชั่วคราวใน Repository ได้ Exit `0` ทั้งสองรอบ stdout และไฟล์ชั่วคราวตรงกับรายงานที่เก็บไว้ทุกไบต์
- Dataset `v0.1` · SHA-256 `dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed`
- ข้อจำกัด: ขอบเขตตัวเลขตามข้อ 8.3 ใช้เฉพาะตัวอ่าน JSON ของ Evaluator ผล Baseline เป็นผลบน Development Dataset และยังไม่มีหลักฐาน Remote CI, Commit, Push, PR หรือ Merge สำหรับ Branch นี้
- งานถัดไปที่เสนอ: TASK-004-R3 README & Visual Documentation เพื่ออธิบายสถานะปัจจุบันและแผน AI ด้วยเอกสารและภาพที่แก้ไขได้ ก่อนพิจารณางาน Prototype ตาม Adaptive Roadmap

### H-014 — `test/v0.1-baseline` / TASK-004-R3

- วันที่: 2026-11-27 | Final Review: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- เป้าหมาย: ทำให้ README เป็นหน้าหลักสำหรับผู้เยี่ยมชม Repository และใช้หลักฐานแยกสิ่งที่ทำงานอยู่จากแผน AI ตาม D-024
- ส่วนที่จัดทำ: Project Header และสารบัญ, Project Overview, Current Capabilities, Architecture, Development Workflow, Getting Started, Testing and Evaluation, Repository Structure, Documentation Index และ Adaptive Roadmap
- แผนภาพ Mermaid inline 4 รายการ: Current Evaluation Architecture, Planned AI Architecture, Development and CI Workflow และ Iterative Rule Refinement ใช้เส้นประกับแผนภาพ AI ที่ยังไม่ได้ Implement และแสดงป้ายผู้รับผิดชอบเพื่อแยก GitHub Actions ออกจาก Code Review และ Merge ของทีม
- หลักฐาน GitHub แบบอ่านอย่างเดียว: ตรวจชื่อ Public Repository, Clone URL, Default Branch `main` และ Workflow `CI` ที่ `.github/workflows/ci.yml` ยืนยันว่า Badge ที่ระบุ `branch=main` และลิงก์ไปหน้า Workflow ตอบ HTTP 200 ใช้ URL จริงใน Getting Started และระบุว่า Evaluator ใช้ได้ใน Checkout ที่มีไฟล์ดังกล่าว สถานะของ Badge ใช้เฉพาะ `main`
- ผลตรวจเอกสาร: ใช้ Python Standard Library ตรวจลิงก์ภายใน 31 จุด รวม Relative Links และ Anchors ตรวจ Directory Tree ตรงกับไฟล์โครงการจริง 18 ไฟล์ ตรวจ Markdown fences 7 คู่ และตรวจ Mermaid ทั้ง 4 แผนภาพแบบ Static โดยเทียบ Flowchart Syntax และเส้นทางกับ Source Code และข้อกำหนด
- ผลตรวจคำสั่ง: `python3 -B --version` ได้ Python 3.14.8, Local Test Runner ผ่าน 30/30 (Pass 30, Failure 0, Error 0, Skip 0, Exit `0`) และ Python Syntax ผ่าน 10 ไฟล์ตามวิธี CI (Exit `0`)
- Baseline: ยืนยันผลจาก H-013 โดยรัน `python3 -B -m scripts.evaluate_baseline` และรันแบบระบุ `--output` ไปยังไฟล์ชั่วคราว ทั้งสองได้ Exit `0` และตรงกับรายงานเดิมทุกไบต์ (Always-UNKNOWN ถูก 4/32, Accuracy 12.5% บน Development Dataset) Dataset และรายงานที่บันทึกไว้มี SHA-256 ตรงกับก่อนเริ่มงาน
- ไฟล์ที่แก้ไข: `README.md` และ `DESIGN.md` ใช้แผนภาพ inline จึงไม่ต้องสร้าง Assets
- ข้อจำกัด: เครื่องนี้ไม่มี Mermaid Renderer หรือ Markdown Linter การตรวจแผนภาพรอบนี้เป็น Static Verification ส่วนการแสดงผลจริงบน GitHub และ Remote CI ของ Branch นี้ยังรอตรวจหลังเจ้าของโครงการ Push คำสั่ง Clone ใน README ตรวจสอบจาก URL และข้อมูล GitHub โดยไม่ได้รันคำสั่ง Git
- งานถัดไปที่เสนอ: เจ้าของโครงการตรวจทาน README ก่อน Commit และ Push จากนั้นตรวจการแสดงผลแผนภาพกับ Remote CI ก่อนพิจารณา TASK-005 เมื่ออนุมัติ

### H-015 — `test/v0.1-baseline` / TASK-004-R4

- วันที่: 2026-11-27 | Local Quality Gate: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- เป้าหมาย: อธิบาย PyBot เป็นกรณีศึกษาทางสถาปัตยกรรม เก็บเหตุผลที่เลือกหรือไม่เลือกแนวทาง และเตรียมเอกสารสำหรับการนำเสนอโครงการ
- ฐานวิจัย: ใช้สรุป TASK-001 ในข้อ 4 ร่วมกับ Static Source Analysis ผ่าน HTTPS จาก Public Snapshot `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ไฟล์รายงาน TASK-001 ฉบับเต็มยังไม่พบใน Repository นี้ และ `SOURCE_COMMIT` ที่ CLI ระบุยังยืนยันไม่ได้จาก Public API
- ผลศึกษา: บันทึกโครงสร้างและ Runtime Lifecycle, Priority และ Arbiter, Understanding, Session Memory, Knowledge, Composition และ Fallback แยก 12 Methods ใน `tests/test_cli.py` ที่นับจาก Snapshot ออกจากรายงาน Agent Swarm และ SmolTalkBench ของผู้เผยแพร่
- ผล Mapping: ครอบคลุม 18 แนวคิด ระบุสถานะการส่งมอบและ Test ที่ใช้ยืนยัน เลือกหลักการแยกความรับผิดชอบและปรับแนวคิดเรื่องการตีความ ลำดับกฎ และ Fallback ให้เหมาะกับภาษาไทย ตัดการคัดลอก Source Code, Dynamic Discovery จำนวนมาก และ Silent Exception Skipping ออกจากขอบเขตต้นแบบ
- ผลส่งมอบ: แยก Evaluation Tooling ที่รันได้จริงจากข้อเสนอ Conversational และ Anti-Scam Architecture ระบุกรณีตัวอย่างภาษาไทย แผนประเมินแยกโดเมน และ Academic Q&A ภาษาไทย 16 ข้อ
- ไฟล์ที่เปลี่ยน: เพิ่ม `docs/pybot-reference-and-design-rationale.md` และแก้ `README.md` กับ `DESIGN.md`
- Verification: ตรวจ UTF-8, โครงสร้าง Markdown, Relative Links, ชื่อสถานะ และเลข Revision ผ่าน ตรวจเส้นทาง Reference ใน Source Tree และอ่านไฟล์อ้างอิง 21 ไฟล์ตาม Snapshot รวม Line Anchors 5 ช่วง Local Tests ผ่าน 30/30 และตรวจ Python Syntax ผ่าน 10 ไฟล์ Dataset, Report, Source Code, Tests และ CI Workflow ตรงกับก่อนเริ่มงาน
- ข้อจำกัด: ไม่ได้รัน PyBot หรือทำซ้ำ Benchmark ของผู้เผยแพร่ ข้อเสนอ AI Architecture ยังต้องตกลงและทดสอบในงานต่อไป และยังไม่มีหลักฐาน Remote CI ของ Branch นี้
- งานถัดไปที่เสนอ: ให้เจ้าของโครงการตรวจทานเอกสารและยืนยัน Remote CI ตามขั้นตอน ก่อนพิจารณา TASK-005 เพื่อกำหนดขอบเขต Prototype V0.1 จาก Behavior Contract และกรณี Regression ที่ตกลงกัน

### H-016 — `test/v0.1-baseline` / TASK-004-R5

- วันที่: 2026-11-27 | สถานะก่อน Commit และ Push: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- ปัญหาและเหตุผล: เจ้าของโครงการตรวจหน้า GitHub แล้วพบว่ารายละเอียดหน้าที่ทีมและลำดับงาน Git เบียดเนื้อหาเกี่ยวกับผลงาน จึงปรับ README ให้ผู้อ่านภายนอกเข้าใจสิ่งที่รันได้ วิธีลองใช้ และข้อจำกัดได้เร็วขึ้นตาม D-028
- เนื้อหาที่นำออกจาก README: แผนภาพและคำอธิบาย Development Workflow การแบ่งหน้าที่ทีม ขั้นตอน Commit, Push, Pull Request และ Merge รวมถึงหมายเลข TASK และสถานะชั่วคราว ลดแผนภาพ Iterative Rule Refinement ออกจากหน้าหลัก ส่วนหลักการและประวัติเดิมยังอยู่ใน DESIGN.md และ AGENTS.md
- เนื้อหาที่รักษา: ภาพรวม แนวทางใช้งานและทดสอบ ผล Always-UNKNOWN 12.5% บน Development Dataset, Badge ที่ระบุ `main`, ลิงก์ PyBot Reference Study และแผนเพิ่มความสามารถ เพิ่มข้อจำกัดและจริยธรรมให้เห็นชัดขึ้น
- แผนภาพ: คง Current Evaluation Architecture และ Planned AI Architecture เป็น Mermaid แนวนอนสองภาพ ลดข้อความและจำนวน Node โดยใช้เส้นทึบกับการประเมินที่รันได้ และเส้นประพร้อมป้ายสถานะกับสถาปัตยกรรม AI ในแผน
- ผลตรวจ: ตรวจ README แบบ Static ผ่าน 10 หัวข้อ ลิงก์ภายใน 18 จุด รายการใน Directory Tree 11 จุด และ Mermaid 2 ภาพ ยืนยัน Clone URL, ไฟล์ Test Runner และ Evaluator บน Default Branch รวมถึง URL ของ Badge `main` ผ่าน HTTPS แบบอ่านอย่างเดียว
- ผล Local: `python3 -B -m scripts.run_tests` ได้ 30 Tests (Pass 30, Failure 0, Error 0, Skip 0, Exit `0`) `python3 -B -m scripts.evaluate_baseline` ได้ Exit `0` และตรงกับรายงานเดิมทุกไบต์ Dataset v0.1 และรายงาน Baseline ที่เก็บไว้มี SHA-256 ตรงกับก่อนเริ่มงาน
- ไฟล์ที่แก้ไข: `README.md` และ `DESIGN.md` เท่านั้น ไม่เพิ่ม Asset
- ข้อจำกัดและงานถัดไป: ตรวจ Mermaid แบบ Static เนื่องจากไม่มี Renderer ในเครื่อง รอเจ้าของโครงการตรวจการแสดงผลหน้า README และ Remote CI บน GitHub ก่อนพิจารณาต้นแบบ V0.1

### H-017 — `test/v0.1-baseline` / TASK-004-R6

- วันที่: 2026-11-27 | Local Quality Gate: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- เป้าหมาย: สร้างเอกลักษณ์ภาพสำหรับ README ให้สื่อถึงการวิจัยเกี่ยวกับภาษาไทย กฎ และหลักฐาน ตาม D-029
- งานที่ทำ: เพิ่ม `docs/assets/project-banner.svg` ขนาด ViewBox 1600 × 500 เป็น Static SVG ที่แก้ไข Source ได้ ใช้ตัวอักษร “ก” และโล่เป็นเครื่องหมายประจำภาพ เพิ่มภาพและ Alternative Text ก่อน H1 ใน README ตลอดจนเพิ่มไฟล์ Banner ใน Directory Tree โดยรักษาเนื้อหา Product-focused จาก R5
- ผลตรวจภาพ: Render ด้วย `sips` ที่ 1600 × 500 พิกเซล และตรวจฉบับย่อกว้าง 420 พิกเซลบนพื้นสว่างและมืด ข้อความทั้งสามและกราฟิกปรากฏครบในกรอบ ลบไฟล์ Preview ชั่วคราวหลังตรวจ
- ผลตรวจเอกสาร: ตรวจ XML, ViewBox, ข้อความ, Static Elements และการอ้างอิงใน SVG ยืนยันว่าไม่มี Script, Animation หรือทรัพยากรภายนอก ตรวจตำแหน่ง Banner, Alternative Text, H1, CI Badge และลิงก์ภายใน README ครบ 19 จุด
- ผล Local: `python3 -B -m scripts.run_tests` ได้ 30 Tests (Pass 30, Failure 0, Error 0, Skip 0, Exit `0`) ตรวจ SHA-256 ยืนยันว่า Dataset และ Baseline Report ตรงกับก่อนเริ่มงาน ผล `python3 -B -m scripts.evaluate_baseline` ตรงกับรายงานเดิมทุกไบต์ (Exit `0`)
- ไฟล์ที่เปลี่ยน: เพิ่ม `docs/assets/project-banner.svg` และแก้ `README.md` กับ `DESIGN.md`
- ข้อจำกัดและงานถัดไป: การตรวจภาพเป็นผล Render ในเครื่อง เจ้าของโครงการยังต้องตรวจการแสดง Banner และ Remote CI บน GitHub หลัง Push ก่อนพิจารณา TASK-005

### H-018 — `test/v0.1-baseline` / TASK-004-R6 ติดตามการเลือก Banner

- วันที่: 2026-11-27 | Local Quality Gate: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- เปลี่ยน Banner ใน README ให้ใช้ `docs/assets/ban.png` ที่เจ้าของโครงการเลือกตาม D-030 เพิ่มคำกำกับสถานะ AI และอัปเดตรายการไฟล์ใน Directory Tree เก็บรูป PNG และ SVG เดิมไว้
- ตรวจไฟล์ PNG ขนาด 2244 × 701 พิกเซลและ Relative Link ใน README รัน `python3 -B -m scripts.run_tests` ผ่าน 30/30 (Exit `0`) การแสดงผลบน GitHub รอตรวจหลัง Push

### H-019 — `test/v0.1-baseline` / TASK-004-R6-FINAL

- วันที่: 2026-11-27 | Local Quality Gate: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- Banner ปัจจุบันคือ `docs/assets/ban.png` ขนาด 2244 × 701 พิกเซล และ 1,730,078 ไบต์ ตรวจ PNG signature, CRC ครบ 4 chunks และถอดข้อมูลภาพได้ครบ 701 แถว
- README อ้าง PNG ในบรรทัดแรก มี Alternative Text และคำกำกับว่าเป็นแนวคิดงานวิจัย โดย AI Engine และ Scam Detection ยังไม่ได้ Implement ตรวจ Relative Links ครบ 19 จุดและ Directory Tree ตรงกับไฟล์ที่แสดง
- `docs/assets/project-banner.svg` ไม่พบตั้งแต่เริ่มตรวจรอบนี้ จึงนำเฉพาะรายการ SVG ที่ค้างใน Directory Tree ของ README ออก งานนี้ไม่ได้ลบหรือกู้คืนไฟล์ SVG และคงบันทึก D-029, H-017 และ H-018 ไว้ตามเดิม
- `python3 -B -m scripts.run_tests` ได้ Pass 30/30, Failure 0, Error 0, Skip 0 (Exit `0`) และ `python3 -B -m scripts.evaluate_baseline` ได้ 4/32 หรือ 12.5% (Exit `0`) โดย Output ตรงกับรายงานเดิมทุกไบต์ ตรวจ SHA-256 ยืนยันว่า Dataset และ Baseline Report ตรงกับค่าที่บันทึกไว้ก่อนเริ่มงาน
- แก้เฉพาะ `README.md` และ `DESIGN.md` การแสดง Banner บน GitHub และ Remote CI ยังรอตรวจหลังเจ้าของโครงการ Push

### H-020 — `test/v0.1-baseline` / ปิด TASK-004 และ README Refinement

- วันที่บันทึก: 2026-11-27 · สถานะ Merge: `MERGED` ตามหลักฐานที่เจ้าของโครงการระบุใน TASK-005 ทาง PR #4 เข้า `main` ด้วย Merge Commit แบบย่อ `164e9a3`
- Remote CI ผ่านตามคำยืนยันของเจ้าของโครงการ ผู้ใช้ระบุว่าภาพหน้า GitHub แสดงเครื่องหมายตรวจสอบสีเขียวบน Merge Commit ยังไม่มี Full SHA, SHA ของ Merge อื่นสำหรับ Baseline, Run ID, จำนวน Remote Tests หรือ Duration
- เจ้าของโครงการยืนยันว่า Banner แสดงบนหน้า README จริงและเป็นผู้นำ SVG เดิมออก ในเครื่องตรวจ `docs/assets/ban.png` ได้ 2244 × 701 พิกเซล และ 1,730,078 ไบต์ ประวัติการใช้ SVG อยู่ใน D-029, H-017 ถึง H-019 โดยผลการแสดง Mermaid บน GitHub ยังไม่มีหลักฐานเฉพาะ
- Local Results ก่อนปิด Branch ตาม H-019 แยกจากผล Remote ข้อความสถานะเก่าในประวัติสะท้อนข้อมูล ณ เวลาที่บันทึก

### H-021 — `design/v0.1-behavioral-contract` / TASK-005 Analysis Phase

- วันที่: 2026-11-27 · สถานะงาน Local: `ANALYSIS_COMPLETE_PENDING_REVIEW` ก่อนเจ้าของโครงการพิจารณา Commit/Push · Remote CI และ Merge ของ TASK-005 ยังรอหลักฐานจากเจ้าของโครงการ
- งาน: สรุป Current Implementation กับ Contract เดิม วิเคราะห์ 8 Intent และ Traceability 32 กรณี ยืนยันจากเอกสารได้ 28 กรณี คง Label เดิมและส่งเรื่อง 004, 006, 007, 021 ให้ทบทวน ออกแบบ Regression/Test-first, Decision Matrix และแผนทดลอง TASK-005-R1
- ผลทดลองจริง: `python3 -B -` ผ่าน stdin (คำสั่งเต็มในเอกสารวิเคราะห์) Exit `0` บน Python 3.14.8 / Darwin arm64 / UCD 16.0.0 พบ whitespace ของ Python 29 code points, BOM และ zero-width ที่ตรวจยังอยู่หลัง strip, surrogate ทดลอง encode แบบ UTF-8 ไม่ได้ และ NFKC เปลี่ยนรูปสระอำในตัวอย่างที่ NFC คงไว้
- ก่อนและหลังแก้เอกสาร: `python3 -B -m scripts.run_tests` ได้ 30 Tests, Pass 30, Failure 0, Error 0, Skip 0, Exit `0` และ `python3 -B -m scripts.evaluate_baseline` ได้ 32 ตัวอย่าง ถูก 4 ผิด 28 (12.5%), Exit `0` โดย stdout ตรงรายงานเดิมทุกไบต์
- Dataset SHA-256 `dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed` และ Baseline Report SHA-256 `c1219b9eab5e806e181e0d02c6525349e8da9f9aee9fdad77636246d7a79e38e`
- ตรวจ Syntax ตามวิธี CI ด้วย `python3 -B -` และ `compile()` ในหน่วยความจำครบ 10 ไฟล์ (Exit `0`) ตรวจ UTF-8 และโครงสร้าง Markdown แบบ Static 6 ไฟล์ ตรวจ Traceability จาก JSON 32/32, coverage map 15 Requirements, Decision Matrix 15 คำถาม และ Directory Tree ใน README 14 เส้นทาง (Exit `0`) ประวัติเดิม D-001 ถึง D-031 และ H-001 ถึง H-019 ตรงตาม SHA-256 ของช่วงข้อความก่อนแก้ และไฟล์อื่นนอกชุดส่งมอบ 17 ไฟล์มี SHA-256 เดิม
- ตรวจ Relative Links 55 รายการ พบ Anchor เดิมใน PyBot Reference ชี้ `../README.md#architecture` ซึ่งไม่มีแล้วหลังเปลี่ยนชื่อหัวข้อใน README คงรายการเดิมตามขอบเขตที่ให้เพิ่มเฉพาะ Mapping ของ TASK-005 ลิงก์ Relative ที่เพิ่มในรอบนี้ชี้ไปยังปลายทางจริง
- ไฟล์ที่เปลี่ยน: เพิ่ม `docs/v0.1-behavioral-contract-analysis.md` และแก้ `DESIGN.md`, `README.md`, `docs/pybot-reference-and-design-rationale.md`
- ข้อจำกัด: Local Tests ครอบคลุม Tooling ยังไม่มี Behavioral Test หรือ Benchmark ของ Engine ผลเปรียบเทียบ Normalization, การเลือก Intent, เพดานความยาว และ Result Object ยังรอหลักฐานหรือการตัดสินใจ
- งานถัดไปที่เสนอ: เจ้าของโครงการทบทวน Contract และแผน TASK-005-R1 เพื่อกำหนด oracle กับกรณีเสี่ยงก่อนทดลองเปรียบเทียบวิธี

### H-022 — `design/v0.1-behavioral-contract` / TASK-005 Documentation Refinement

- เพิ่มมาตรฐาน Concise Documentation ใน `AGENTS.md` และแก้ลิงก์ Evaluation Architecture ใน PyBot Reference ตามข้อค้นพบ H-021
- ตรวจ Relative Links 56 จุดใน Markdown 6 ไฟล์ผ่าน และ `python3 -B -m scripts.run_tests` ได้ 30/30, Failure 0, Error 0, Skip 0 ทั้งคู่ Exit `0`
- การปรับเนื้อหา PyBot Reference รอไฟล์ฉบับปรับปรุงจากเจ้าของโครงการ เพื่อนำมาเทียบกับข้อค้นพบ TASK-005 และหลักฐานอ้างอิง

### H-023 — `design/v0.1-behavioral-contract` / TASK-005 Documentation Refinement ส่งตรวจ

- ใช้ PyBot Reference ฉบับย่อของเจ้าของโครงการเป็นฐาน แทรกข้อค้นพบ TASK-005 ในตารางเดิมและลิงก์รายละเอียดการทดลอง คง Source References, License, ข้อจำกัด และสถานะ Implemented/Proposed
- ตรวจ Relative Links ผ่าน 44/44 ใน Markdown 6 ไฟล์ ป้าย Source References ของ PyBot ครบ 33 รายการ และ `python3 -B -m scripts.run_tests` ผ่าน 30/30, Failure 0, Error 0, Skip 0 ทั้งหมด Exit `0`
- สถานะส่งตรวจในเครื่อง เจ้าของโครงการทบทวนเอกสารและข้อเสนอ TASK-005 ก่อนพิจารณาแผนทดลอง

### H-024 — `design/v0.1-behavioral-contract` / TASK-005-R1

- สถานะในเครื่อง `RESEARCH_COMPLETE_PENDING_REVIEW` ตรวจ Unicode และ Matching View บนข้อความสมมติ ใช้ข้อมูลเพื่อทบทวน Input Contract คง Dataset และ Label เดิมทั้งสี่รายการที่ส่งให้ทบทวน
- `python3 -B -m scripts.experiments.text_processing` รันเต็มสองชุด Exit `0` ทั้งคู่ EXP-001 ตรง 64/64 และ EXP-002 ตรง 24/24 พบ Python whitespace 29 เทียบกับ White_Space 25 ตัว ผล EXP-001–003 ตรงกันทั้งสองชุด และตรวจซ้ำด้วย `--behavior-only` Exit `0` ตรงกับรายงาน
- EXP-003 ให้ strip + NFC รวมได้ 3/8 คู่และ collision 0/8 ส่วน strip + NFKC รวมได้ 5/8 และ collision 1/8 EXP-004 วัด 340 จุดต่อชุด เวลา median ต่างกันมัธยฐาน 2.73% และมากสุด 35.94% ค่า peak traced allocations ตรงกัน 340/340 จุด ผลเป็นต้นทุนของ Text Processing ยังไม่กำหนดเพดาน Engine
- ก่อนและหลังงาน `python3 -B -m scripts.run_tests` ผ่าน 30/30, Failure 0, Error 0, Skip 0 และ `python3 -B -m scripts.evaluate_baseline` ได้ 4/32 (12.5%) ตรง Baseline Report ทุกไบต์ ทั้งคู่ Exit `0` Hash Dataset และ Baseline Report ตรง H-021 ตรวจ Syntax ตาม CI ผ่าน 11 ไฟล์ Exit `0`
- ส่งมอบสคริปต์ รายงาน JSON และบทสรุป อัปเดต Decision Matrix และ Documentation Index เจ้าของโครงการทบทวน whitespace/controls, format characters และตัวเลือก Normalization ก่อนอนุมัติงานถัดไป Remote CI และ Merge ยังรอหลักฐาน [สคริปต์](scripts/experiments/text_processing.py) · [รายงาน JSON](reports/text-processing-v0.1.json) · [บทสรุป](docs/v0.1-thai-text-processing.md)

### H-025 — `design/v0.1-behavioral-contract` / TASK-005-R2

- สถานะในเครื่อง `DESIGN_COMPLETE_PENDING_REVIEW` จัดทำ Input Policy, Rule Contract, Decision Table, Response Rubric และ 26 Scenario ที่อ้าง Requirement เดิม เพื่อเตรียม Regression ใน R3 คง Raw และ Label ของ 004, 006, 007, 021 [Rule Architecture V0.1](docs/v0.1-rule-architecture.md)
- ก่อนและหลัง `python3 -B -m scripts.run_tests` ผ่าน 30/30, Failure 0, Error 0, Skip 0 และ `python3 -B -m scripts.evaluate_baseline` ได้ 4/32 (12.5%) ตรงรายงานเดิมทุกไบต์ ทั้งคู่ Exit `0` SHA-256 ของ Dataset, Baseline Report และผล R1 ตรงกับก่อนเริ่มงาน
- `python3 -B -m scripts.experiments.text_processing --behavior-only` Exit `0` และ EXP-001–003 ตรงรายงาน R1 ตรวจ allowlist กับหลักฐาน EXP-002 ได้ whitespace ที่รับ 22 code points และครอบคลุม EMPTY_INPUT เดิม 4/4 ตรวจ Syntax 11 ไฟล์และ Relative Links ผ่าน การตรวจเอกสารรอบแรก Exit `1` เพราะตัวกรองนับหัวตารางในจำนวน Scenario หลังระบุรูป S01–S26 ตรวจซ้ำได้ Exit `0`
- งานรอบนี้ใช้ Decision Table และการตรวจเอกสาร ยังไม่มีผลจาก Intent Resolver จริง เจ้าของโครงการทบทวน allowlist, Bidi_Control, การเลือกข้าม Intent และ Rubric ก่อนตรึง expected outcomes ใน R3 เพดานความยาวและต้นทุน Regex รอการวัดเมื่อมีกฎจริง Remote CI และ Merge รอหลักฐาน

### H-026 — `design/v0.1-behavioral-contract` / TASK-005-R3

- สถานะในเครื่อง `REGRESSION_SPEC_COMPLETE_PENDING_REVIEW` สร้าง 147 Cases แบ่งเป็น Mandatory 141 และ Pending 6 เชื่อมครบ 15 Requirements และ 26 Scenario ของ R2 คง Raw Input กับ Label เดิมครบ 32 ตัวอย่าง วางชุดอ้างอิงก่อนเริ่ม Runtime [Regression Specification V0.1](docs/v0.1-regression-spec.md)
- เพิ่ม Test Methods ตรวจ Specification 15 วิธี และ helper ใต้ `tests/` ที่ใช้ Strict JSON Parser เดิม ตรวจ Schema, Fixtures, Coverage และผลขัดแย้ง การทดสอบ negative case ของตำแหน่งอักขระคืน Exit `1` ครั้งแรกเพราะ validator ยอมรับตำแหน่งตัวที่สอง หลังแก้ validator ชุด Specification ผ่าน 15/15 Exit `0` โดยคงผลคาดหวังเดิม
- `python3 -B -m scripts.run_tests` ก่อนงานผ่าน 30/30 และหลังงาน 45/45, Failure 0, Error 0, Skip 0, Exit `0` `python3 -B -m scripts.evaluate_baseline` ก่อนและหลังได้ 4/32 (12.5%) ตรงรายงานเดิมทุกไบต์ Exit `0` Dataset, Baseline Report และรายงาน R1 มี SHA-256 เดิม ตรวจ Syntax ตาม CI ผ่าน 13 ไฟล์
- Behavioral Tests และการตรวจความหมายของ Template โดยผู้ทบทวนยังรอดำเนินการ เจ้าของโครงการทบทวน Pending Cases, Template และเกณฑ์ทรัพยากรก่อนอนุมัติ Implementation และการเก็บ Behavioral RED แยกจาก Specification Validation Remote CI และ Merge ยังรอหลักฐาน

### H-027 — `design/v0.1-behavioral-contract` / TASK-005-R4

- วันที่ 2026-11-28 · ตรวจครบ 147 กรณี (141 Mandatory, 6 Pending), 15/15 Requirements, 26/26 Scenario IDs และถ้อยคำจริง 11 Template records สำหรับ 8 Intent S15 ยังขาด ZWSP เดี่ยว แม้มีกรณีผสม อ้างอิง Development Dataset เดิมครบ 32 ตัวอย่าง
- สถานะ `NEEDS_REVISION` เพราะ synthetic probe ระดับ HIGH ยืนยันว่า validator ยอมรับ Result กับ ValueError สำหรับ Input เดียวกันเมื่อแยกหมวด จาก 12 probes ปฏิเสธ 9 และยอมรับ 3 รวมผู้ชนะ Priority ต่ำกว่าและ path format-only ที่ระบุผิดด้วย คง Source Code และ Expected Outcome เดิม [ผลตรวจและแนวทางแก้](docs/v0.1-regression-spec.md#final-quality-review)
- `python3 -B -m scripts.run_tests` ผ่าน 45/45, Failure 0, Error 0, Skip 0, Exit `0` `python3 -B -m scripts.evaluate_baseline` ได้ 4/32 (12.5%) และ stdout ตรงรายงานเดิมทุกไบต์ Exit `0` Syntax ตาม CI ผ่าน 13 ไฟล์ และ Dataset ทั้งสองชุด, Baseline Report, รายงาน R1 มี SHA-256 เดิม
- เพิ่มแผน Test-first ตาม Dependency และข้อเสนอแยก process สำหรับทดลอง Regex เจ้าของโครงการทบทวนการแก้ HIGH, Pending และ Template ก่อนพิจารณา Implementation เพดานและงบใช้งานจริงรอผล Engine ส่วน Remote CI และ Merge ยังรอหลักฐาน

### H-028 — `design/v0.1-behavioral-contract` / TASK-005-R5

- สถานะ `REVIEW_COMPLETE_PENDING_OWNER_APPROVAL` แก้ HIGH เรื่อง category แยกคีย์ของจุดเรียกเดียวกัน และ MEDIUM เรื่องผลผู้ชนะกับ format-only ที่ขัด Contract ตรวจ ZWSP เดี่ยวด้วย synthetic fixture ในหน่วยความจำ การเพิ่ม S15 ลง Dataset ยังรออนุมัติ [Regression Specification](docs/v0.1-regression-spec.md)
- ก่อนแก้ 12 probes จาก R4 ปฏิเสธ 9 และยอมรับ 3 หลังแก้ปฏิเสธ 12/12 `python3 -B -m unittest -v tests.test_regression_spec` ได้ RED 23 methods, 10 failures รวม subtests, 1 error, Exit `1` หลังแก้ผ่าน 23/23 Exit `0` ครอบคลุม fixture ที่ถูกต้อง การสลับ Candidate, tie, guard และกรณีผลเดียวกันแต่ตรวจ follow-up เพิ่ม
- `python3 -B -m scripts.run_tests` ก่อนแก้ผ่าน 45/45 หลังแก้ผ่าน 53/53, Failure 0, Error 0, Skip 0 ทั้งคู่ Exit `0` `python3 -B -m scripts.evaluate_baseline` ได้ 4/32 (12.5%) และ stdout ตรงรายงานเดิมทุกไบต์ Exit `0` SHA-256 ของ Dataset ทั้งสองชุด, Baseline Report และรายงาน R1 คงเดิม มี 147 Cases (141 Mandatory, 6 Pending), Requirements 15/15 และ Scenario IDs 26/26
- ทบทวนถ้อยคำจริง 11 records ของ 8 Intent คง Template และ Expected Outcome เดิม เสนอขอบเขตทดลอง 32,768 raw code points กับ 2 วินาทีต่อ child process ตรวจกลไกหยุดด้วย dummy worker ได้ timeout ที่ตั้ง 0.25 วินาทีและ reap สำเร็จ (child `-9`, parent Exit `0`, เวลา 0.253 วินาที) ส่วนเพดานและงบใช้งานจริงรอผล Engine
- แก้ `tests/regression_spec_validation.py`, `tests/test_regression_spec.py`, Regression Specification, Decision Matrix และ DESIGN.md งานถัดไปคือ Owner Review สำหรับ Pending Cases, S15, Template และ Result Contract ก่อนตรึงผลคาดหวังสำหรับ Behavioral Tests · Remote CI `PENDING_REMOTE_VERIFICATION`

### H-029 — `design/v0.1-behavioral-contract` / TASK-005-R6

- สถานะในเครื่อง `READY_FOR_COMMIT` ตามผลอนุมัติ D-040 ตรึงสามกรณีเป็น UNKNOWN/no_match/None, คำขอเริ่มต้นร่วมกับคำขอบคุณเป็น HELP พร้อมอ้างกฎผู้ชนะ และเพิ่ม `INT-ZWSP-ONLY` สำหรับ S15 เป็น UNKNOWN/format_only/None รักษา ID เดิมและเปลี่ยนถ้อยคำเฉพาะ BOT_CAPABILITIES กับ UNKNOWN แบบ ambiguity
- Regression Specification `v0.1` มี 148 Cases (146 Mandatory, 2 Pending), Requirements 15/15, Scenarios 26/26 และ SHA-256 `5d300acdadcb48d3bce4ea98bf9564a6e5346b81b45864a3c6b843199cc9b948` คง Pending สำหรับ Production Input Limit และ Regex Budget [Regression Specification](docs/v0.1-regression-spec.md)
- ก่อนปรับ Local Tests ผ่าน 53/53 หลังอัปเดต Dataset รอบแรก Specification Tests 23 methods ได้ 1 failure และ 1 error (Exit `1`) จาก fixture ZWSP สังเคราะห์ที่กลายเป็นกรณีซ้ำ และตัวตรวจ Pending ที่อ้าง BOM ซึ่งอนุมัติแล้ว หลังปรับให้ตรวจ S15 จริงและใช้กรณีที่ยัง Pending ชุด Specification ผ่าน 24/24 และ Local Tests ผ่าน 54/54, Failure 0, Error 0, Skip 0, Exit `0`
- Negative probes จาก R4 ถูกปฏิเสธ 12/12 และ R5 เพิ่มเติม 8/8 Syntax ตาม CI ผ่าน 13 ไฟล์ และตรวจ UTF-8 กับ Relative Links 85 รายการผ่าน Baseline 4/32 (12.5%) ตรงรายงานเดิมทุกไบต์ Exit `0` SHA-256 ของ Development Dataset, Baseline Report และ R1 Report คงเดิม Validator ตรวจ Specification ส่วน Behavioral Tests รอ TASK-006
- Remote CI `PENDING_REMOTE_VERIFICATION` งานถัดไปคือเจ้าของโครงการตรวจทานการปิด Design Branch และสั่งเริ่ม TASK-006 เพื่อบันทึก Behavioral RED จากชุดที่อนุมัติก่อนเขียน Engine

### H-030 — `design/v0.1-behavioral-contract` / ปิด TASK-005

- เจ้าของโครงการยืนยัน PR #5 Merge เข้า `main` ด้วย Merge Commit แบบย่อ `a8eb239` และแจ้งว่าภาพ GitHub แสดงเครื่องหมายตรวจสอบสีเขียว หลักฐาน Remote อยู่ที่ระดับเครื่องหมายสถานะ Full SHA, Workflow Run ID และจำนวน Remote Tests ยังไม่มีหลักฐาน ผล Local ก่อนปิด Branch อยู่ใน H-029

### H-031 — `feat/v0.1-runtime-foundation` / TASK-006

- สถานะในเครื่อง `IMPLEMENTATION_COMPLETE_PENDING_REVIEW` บน CPython 3.14.8 / macOS 27.2.1 / Apple M4 arm64 · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐานจากเจ้าของโครงการ
- `validate_input(text)` ตรวจ built-in str และสแกน Raw ซ้ายไปขวา Error ระบุเหตุผลและ offset แบบเริ่มที่ 0 โดยไม่สะท้อนข้อความเต็ม `normalize_text(text)` เรียก Validation ก่อนคืน `raw_text`, `matching_text` และ `kind` (`empty`, `format_only`, `content`) ค่า Raw อยู่ในหน่วยความจำของผู้เรียกและซ่อนจาก repr อัตโนมัติ ใช้ UCD 16.0.0 สำหรับ Bidi_Control และ Variation_Selector ตามข้อมูลเดิม การแยก Raw/Matching และขั้นประมวลผลนำหลักการจากการศึกษา PyBot มาปรับใช้
- `Result(intent, response, rule_id)` เป็น frozen dataclass ที่ตรวจ built-in str, Taxonomy, response หลัง trim, Unicode scalar values และรูปแบบ ASCII `[a-z0-9][a-z0-9.-]*` คืน `RuntimeError` เมื่อผลผิด Contract ค่า `None` เป็นข้อบังคับสำหรับ EMPTY_INPUT เป็นตัวเลือกสำหรับ UNKNOWN และ Intent อื่นต้องมีรหัส Adapter ใช้ `dataclasses.asdict()` กับ `json.dumps()` เพื่อคงทั้งสามฟิลด์และ JSON null การยืนยันกฎที่ชนะ เส้นทาง UNKNOWN และ Rubric ต้องมี Engine/Resolver/Response Selection

| รอบ | คำสั่งเฉพาะส่วน `python3 -B -m unittest -v <module>` | RED (Exit 1, Error 0, Skip 0) | GREEN (Exit 0) | Local Suite หลังรอบ (Exit 0) |
| --- | --- | --- | --- | --- |
| Validation | `tests.test_validation` | 3 methods, 39 subtest failures เพราะไม่ปฏิเสธ Input ผิด Contract | 3/3 | 57/57 |
| Normalization | `tests.test_normalization` | 6 methods, 51 failures รวม subtests เพราะคงข้อความดิบและจำแนกทุกข้อความเป็น content | 6/6 | 63/63 |
| Result | `tests.test_result` | 5 methods, 39 failures รวม subtests เพราะรับผลผิด Contract และแก้ field ได้ | 5/5 | 68/68 |

| สถานะ Regression v0.1 | จำนวน | Case IDs และสิ่งที่ตรวจ |
| --- | ---: | --- |
| Executed and Passed · ครบ | 56 | `IN-01`–`IN-35`, `IN-SUBCLASS-PRECEDENCE` ตรวจ type/reason/offset ตามที่ระบุ (BC-IN-01–03, BC-ERR-01) · `NORM-01`–`NORM-17` ตรวจค่า Raw และ idempotence (BC-IN-02–03) · `WIRE-EMPTY`, `WIRE-UNKNOWN-NO-MATCH`, `WIRE-UNKNOWN-EXPLICIT` ตรวจ field และ JSON round-trip (BC-OUT-01) |
| Executed and Passed · บางส่วน | 19 | `DEV-029`–`DEV-032`, `INT-06`, `INT-07`, `INT-09`–`INT-11`, `INT-CR-ONLY`, `INT-ZWSP-ONLY` ตรวจเส้นทาง empty/format-only · `DEV-001` และ `INT-08` ตรวจ Matching Text เท่ากัน · `INT-12`, `INT-13`, `OPEN-BOM-PREFIX`, `OPEN-ZWSP-IN-WORD`, `OPEN-COMBINING-ONLY` ตรวจเส้นทาง content และคงข้อความ (BC-IN-02–03) · `ERR-OUTPUT` ตรวจ RuntimeError จาก Result โดยตรง (BC-OUT-01, BC-ERR-01) ทุกกรณียังรอผลระดับ Engine |
| Executed and Failed · Final | 0 | ผล RED ของแต่ละรอบอยู่ในตารางด้านบน |
| Not Yet Applicable — awaiting component | 71 | Intent 39 (`DEV-002`–`DEV-028`, `INT-01`–`INT-05`, `INT-14`–`INT-19`, `OPEN-MIXED-REQUEST`) รอ Matching/Guards/Response · Resolver 18 (`RES-01`–`RES-13`, `ERR-MATCHING`, `ERR-GUARD`, `ERR-SELECTION`, `ERR-RESPONSE`, `ERR-CONFIG`) รอ Resolver และ Engine Integration · Response Review 14 (`REVIEW-*`, `REJECT-*`) รอตรวจการเลือกและความหมายของคำตอบจาก Engine |
| Pending Decision | 2 | `OPEN-LENGTH-LIMIT`, `OPEN-REGEX-BUDGET` |

- `python3 -B -m scripts.run_tests` ก่อนงาน 54/54 หลังงาน 68/68 (Specification Tests 24/24, ใหม่ 14 methods, Failure 0, Error 0, Skip 0, Exit `0`) Baseline ก่อนและหลัง `python3 -B -m scripts.evaluate_baseline` Exit `0`, Always-UNKNOWN 4/32 (12.5%), stdout ตรงรายงานเดิมทุกไบต์ SHA-256 ของ Regression Spec ตรง H-029, Development และ Baseline Report ตรง H-021, R1 Report ตรงก่อนเริ่มงาน (`372f52e8753342e3fdb6a9d880ac4a8f1d184aa84cab5e40d0af02cc68ba39cd`) และ `python3 -B -m scripts.experiments.text_processing --behavior-only` Exit `0` โดย EXP-001–003 และ hash ของ script/fixture ตรงรายงาน ตรวจ Python Syntax ตาม CI ผ่าน 20 ไฟล์
- ทดลองด้วย `python3 -B -` และ `subprocess.run(timeout=2)` ขนาด 128, 512, 2,048, 8,192 และ 32,768 raw code points แยก child จับเวลาด้วย `perf_counter` และวัด peak ด้วย `tracemalloc` หลังสร้าง Input ใช้ข้อความไทยซ้ำ, format-only (ZWSP/space/U+180F/U+FE0F), `Cafe\u0301` ซ้ำ และ U+0315 ครึ่งหนึ่งตามด้วย U+0300 ครึ่งหนึ่ง ตรวจ Raw, ประเภท, ส่วนท้ายหรือผลจัดลำดับตรงที่คาด Child ผ่าน 40/40, Exit `0` ที่ 32,768 ตัว วัดได้ 2.041–4.187 ms และ peak 535–196,706 bytes ตามรูปข้อความ เป็นผลตัวอย่างราย child ไม่ครอบคลุมทุก Unicode input และไม่ใช่ process RAM Validation และการจำแนกรูปข้อความสแกนตามความยาว ใช้หน่วยความจำเสริมนอกเหนือจากข้อความคงที่ ส่วนการตัดขอบและ NFC อาจจัดสรรข้อความใหม่ เพดาน Input และ Regex Budget สำหรับ Production ยัง Pending
- ตรวจเอกสารแบบ Static ด้วย `python3 -B -` Exit `0` ผ่าน UTF-8, Markdown fences และ Relative Links 86 จุดใน 9 ไฟล์ รันตัวอย่าง Python จาก README ผ่าน และ SHA-256 ของช่วง D-001–D-040 กับ H-001–H-029 ตรงก่อนแก้ สคริปต์ชั่วคราวสำหรับแสดง Case IDs และสรุปตัวเลข Baseline เคยได้ `KeyError` จากชื่อฟิลด์ที่ใช้ในสคริปต์ ตรวจซ้ำด้วยชื่อใน Schema แล้วผ่านโดยใช้ไฟล์เดิม
- เพิ่ม `thai_ai/{validation,normalization,result}.py`, `tests/runtime_fixtures.py`, `tests/test_{validation,normalization,result}.py` อัปเดต README, PyBot Reference และ DESIGN.md งานถัดไปให้เจ้าของโครงการตรวจ TASK-006 แล้วพิจารณา Rule Matching และ Context Guards แบบ Test-first เพื่อสร้าง Candidate ที่ตรวจย้อนกลับได้ก่อนเริ่ม Resolver

### H-032 — `feat/v0.1-runtime-foundation` / TASK-006-R1

- Local Quality Gate `READY_FOR_COMMIT` · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐานจากเจ้าของโครงการ
- **MEDIUM · แก้แล้ว** เทสต์เดิมใช้ substring ตรวจเหตุผล จึงยอมรับข้อความที่ระบุเหตุผลหลักผิดแต่มีคำที่ถูกต้องอยู่ภายใน อีกจุดคือกรณีตรวจ Validation ก่อนประมวลผลไม่มี prefix ที่ NFC ทำให้ตำแหน่งเปลี่ยน เพิ่ม assertion ให้เหตุผลตรงที่ต้นข้อความใน `tests/test_validation.py` และตรวจ offset 6 ของ surrogate หลัง `Cafe\u0301` ซึ่งมี Bidi_Control ตามหลังใน `tests/test_normalization.py`
- ทดสอบจำลองด้วย `python3 -B -` และ `unittest.mock.patch` บน 14 methods ชุดเดิมผ่านทั้งตัวจำลอง NFC ก่อน Validation และตัวจำลองที่รายงานเหตุผล Bidi ผิด หลังแก้เทสต์ ทั้งสองได้ RED ตามลำดับ 1 failure และ 13 subtest failures (Exit `1`, Error 0, Skip 0) ตัวจำลองรับ str subclass และข้าม Result Validation ถูกจับได้ตั้งแต่ชุดเดิม `python3 -B -m unittest -v tests.test_validation tests.test_normalization tests.test_result` ได้ GREEN 14/14 (Exit `0`) กับ Runtime จริง โค้ด Runtime ตรง Contract ในขอบเขตที่ตรวจ จึงแก้เฉพาะสองไฟล์ทดสอบและ DESIGN.md
- Probes ผ่านด้วย `python3 -B -` ใน child `-B -S` ที่ deadline 2 วินาที (Exit `0`) ตรวจ Cc ครบ 65 ตัว (รับ 3), Bidi_Control 12 ตัว, surrogate 2,048 ตัว, ลำดับข้อผิดพลาด 6 คู่ และ RTL ปกติ ตรวจ UCD 16.0.0 สำหรับ Cf ที่อนุญาต 158 ตัวกับ Variation_Selector 260 ตัว และข้อความ 32,768 code points ทั้งกรณีคงข้อความครบและกรณีปฏิเสธอักขระผิดตัวสุดท้าย Result ผ่าน 9 โครงสร้างและ JSON round-trips ปฏิเสธ 8 โครงสร้างผิดและการแก้หรือลบฟิลด์ปกติ 6 ครั้ง
- ตรวจ Type Hints, Public Interfaces และทิศทาง dependency แล้ว Runtime ใช้ Standard Library และ Validation ภายในแพ็กเกจ มีค่าคงที่แบบ immutable และไม่พบ I/O หรือการทำงานภายนอกระหว่าง import ชุด Behavioral Tests อ่าน Expected Outcomes โดยตรงจาก JSON ผ่านตัวอ่าน strict และสร้าง typed fixtures ตามชนิดจริง ไม่เรียก Regression Validator เป็น oracle
- ยืนยัน Case IDs จาก subtests ที่ผ่าน **56 ครบ** (Validation 36 ตรวจ type/reason/offset ตามที่ระบุ, Normalization 17 ตรวจ matching/raw/idempotence, Wire 3 ตรวจทุกฟิลด์และ round-trip), **19 บางส่วน** (Input path หรือ Matching Text 18 และ `ERR-OUTPUT` 1), **71 รอ Component** (Intent 39, Resolver/Engine 18, Response Review 14) และ **2 Pending** ตรงตาราง H-031
- `python3 -B -m scripts.run_tests` ก่อนและหลังผ่าน 68/68 (Exit `0`, Failure 0, Error 0, Skip 0) ตรวจ Syntax ตาม CI ผ่าน 20 ไฟล์และ Relative Links 86 จุด `python3 -B -m scripts.evaluate_baseline` Exit `0`, Always-UNKNOWN 4/32 (12.5%) และ stdout ตรงรายงานทุกไบต์ SHA-256 ของ Regression Spec, Development Dataset, Baseline Report และ R1 Report ตรง H-029/H-031 ผล EXP-001–003 และ hash ของ script/fixture ตรงรายงานเมื่อรัน `--behavior-only` (Exit `0`)
- Result ตรวจโครงสร้างและรูปแบบรหัสได้ การยืนยันผู้ชนะ เส้นทาง UNKNOWN และความหมายของคำตอบยังต้องตรวจร่วมกับ Engine ส่วน `OPEN-LENGTH-LIMIT` และ `OPEN-REGEX-BUDGET` ยัง Pending งานถัดไปให้เจ้าของโครงการตรวจและดำเนินการ Commit/Push เพื่อเก็บหลักฐาน Remote CI แล้วจึงพิจารณา Rule Matching และ Context Guards เพื่อรองรับ Candidate ที่ตรวจย้อนกลับได้

### H-033 — `feat/v0.1-runtime-foundation` / ปิด TASK-006 และ TASK-006-R1

- เจ้าของโครงการยืนยันว่า TASK-006 และ TASK-006-R1 ผ่าน Local Review และ Merge เข้า `main` แล้ว ผล Local อยู่ใน H-031 และ H-032 ยังไม่มีเลข PR, Merge SHA หรือหลักฐาน Remote CI เพิ่มเติม

### H-034 — `feat/v0.1-rule-matching-guards` / TASK-007

- สถานะ `READY_FOR_COMMIT` · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอเจ้าของโครงการยืนยัน
- `thai_ai.matching.Rule` เป็น frozen dataclass รองรับวลีคงที่ ให้ Priority เป็น int และ Specificity 0–2 กฎเริ่มต้นใช้ Priority 0 และแยกคำถามที่อ้างบอตหรือระบบชัดที่ Specificity 2 ใช้ตัวตรวจ Taxonomy และรูปแบบ Rule ID เดียวกับ Result ห้ามลงทะเบียน EMPTY_INPUT และตรวจ Rule ID ซ้ำก่อนตรวจ Input
- Matching ใช้ Exact สำหรับวลีที่เป็นทั้งประโยคหรือทั้งช่วง และ Regex แบบ `fullmatch` กับรูปประโยคคงที่ที่ระบุขอบเขตคำอ้าง คำปฏิเสธ ผู้รับคนอื่น และคำขอเฉพาะด้าน หากเป็นข้อความสองช่วงที่คั่นด้วย ASCII space จะพิจารณาเมื่อทั้งคู่มีหลักฐานตามกฎหรือรูปบริบท Guard ตัดเฉพาะหลักฐานที่ถูกปฏิเสธ อ้าง หรือส่งถึงเป้าหมายอื่น รวมคำขอเฉพาะที่ตัด HELP ตาม S11 กรณี S12 รองรับ Rule UNKNOWN ที่ลงทะเบียนแบบระบุคำขอเต็ม ตัวเลือกนี้อยู่ใน configuration ทดสอบ กฎเริ่มต้นใช้ configuration แบบไม่มี explicit UNKNOWN ตาม R6
- `thai_ai.candidates.collect_candidates(text, *, rules=...)` คืน `CandidateCollection` ที่ถือ Raw/Matching Text และประเภท Input ในหน่วยความจำ ข้าม Matcher สำหรับ empty/format-only แต่ละ `Candidate` มี Rule ID, Intent, Priority, Specificity และช่วง code points แบบครึ่งเปิดใน Matching Text รวมช่วงที่ผ่านของกฎเดียวกัน เก็บลำดับ Rule ID เพื่อผลซ้ำ Candidate ในข้อความหลายเจตนายังอยู่ครบ ลำดับนี้ไม่มีความหมายด้านความสำคัญ วิธีแยกขั้นอาศัยแนวคิดจาก PyBot Reference
- **Test-first** `python3 -B -m unittest -v tests.test_candidate_collection` หลังสร้าง interface ขั้นต่ำได้ RED 8 methods รวม 68 failures และ 2 errors (Exit `1`) จากพฤติกรรมที่ยังไม่มี เช่น ผลว่างแทน Candidate และการตรวจ Input ก่อน duplicate configuration หลัง Implement ผ่าน 8/8 (Exit `0`) เพิ่มกรณี S12 พบว่า Matcher ตัด exact UNKNOWN ไปพร้อมหลักฐาน HELP ได้ RED 1 failure (Exit `1`) หลังแก้ให้ exact UNKNOWN ใช้หลักฐานจากคำขอทั้งช่วงได้ GREEN 9/9 (Exit `0`)

| สถานะสำหรับ TASK-007 | จำนวน | Case IDs และขอบเขต |
| --- | ---: | --- |
| Fully Verified | 1 | `ERR-CONFIG` ตรวจ duplicate ID และ Error precedence |
| Partially Verified · Matching และ Guards | 57 | `DEV-001`–`DEV-032`, `INT-01`–`INT-19`, `INT-CR-ONLY`, `INT-ZWSP-ONLY`, `OPEN-BOM-PREFIX`, `OPEN-ZWSP-IN-WORD`, `OPEN-COMBINING-ONLY`, `OPEN-MIXED-REQUEST` ตรวจ Candidate ที่มีหรือไม่มี รักษาหลักฐานหลายเจตนา กรองบริบทและข้าม Matcher ใน early paths ตรวจ Candidate หลังข้อความลาและเทียบ Candidate เมื่อมี padding ผลและ response ระดับ Engine ยังรอ |
| Partially Verified · Collection และ faults | 15 | `RES-01`–`RES-13` ตรวจ metadata และทุก Candidate ที่ผ่าน boolean guards ที่ fixture ให้ รวม permutation ที่ระบุ ส่วน intro precedence และ winner ยังรอ Resolver · `ERR-MATCHING`, `ERR-GUARD` ตรวจส่งข้อผิดพลาดตัวเดิมต่อที่จุดรวบรวมผล |
| Awaiting · ยังไม่รันเป็น Behavioral Cases | 16 | `ERR-SELECTION`, `ERR-RESPONSE` และ 14 กรณี `REVIEW-*` / `REJECT-*` |
| Pending Decision | 2 | `OPEN-LENGTH-LIMIT`, `OPEN-REGEX-BUDGET` |

- ตรวจ Case IDs ที่ผ่านจาก subtests ได้ 73 รายการตรง mapping ผลสะสมจาก 146 Mandatory Cases เป็น **57 ครบ, 73 บางส่วน, 16 รอ** โดยรวม `ERR-OUTPUT` ที่ตรวจบางส่วนใน TASK-006 Expected Outcomes มาจากชุดเดิมและ R2/R6 ส่วน Resolver fixtures ตรวจการรวบรวมผู้ผ่านโดยรักษาค่าจาก fixture
- Regex ทั้งหมดเป็นรูปคงที่ ไม่มี nested quantifiers ทดสอบด้วย `python3 -B -` และ `subprocess.run(timeout=2)` ใช้ข้อความทักซ้ำแล้วลงท้ายผิด ข้อความอ้างที่ไม่มีตัวปิด คำขอสูตรที่มี LF กลางข้อความ และคำทักนำที่ส่วนท้ายไม่ตรง ที่ขนาด 128, 512, 2,048, 8,192 และ 32,768 raw code points แยกการวัดเวลาออกจาก peak traced memory ผ่าน 40/40 child processes (Exit `0`) ที่ขนาดสูงสุดใช้ 2.005–2.436 ms และ 1,534–67,512 bytes ตามรูปข้อความ ขอบเขตนี้เป็นการทดลอง เพดานใช้งานจริงและ Regex Budget ยัง Pending
- `python3 -B -m scripts.run_tests` ก่อนงาน 68/68 หลังงาน 77/77 (Exit `0`, Failure 0, Error 0, Skip 0) ตรวจ Syntax ตาม CI ผ่าน 25 ไฟล์ และ Relative Links 86 จุด (Exit `0`) `python3 -B -m scripts.evaluate_baseline` Exit `0` ผล Always-UNKNOWN 4/32 (12.5%) ตรงรายงานทุกไบต์ SHA-256 ของ Regression Spec, Development Dataset, Baseline Report และ R1 Report ตรง H-029/H-031 ผลนี้ยังไม่มีการวัดความแม่นยำของ Runtime
- เพิ่ม `thai_ai/{matching,guards,candidates,_rule_metadata}.py` และ `tests/test_candidate_collection.py` แก้ `thai_ai/result.py` ให้ใช้ตัวตรวจ metadata เดียวกัน และอัปเดต README กับ DESIGN.md งานถัดไปที่เสนอคือ Candidate Resolver หลังเจ้าของโครงการทบทวน Branch เพื่อทดสอบ precedence และ ambiguity ด้วย Candidate ที่ตรวจย้อนกลับได้ การเทียบ span กลับ Raw และการรองรับรูปประโยคอื่นต้องมีข้อกำหนดหรือกรณีทดสอบเพิ่มเติม

### H-035 — `feat/v0.1-rule-matching-guards` / ปิด TASK-007

- ผล Local ก่อน Commit อยู่ใน H-034 ผล GitHub Actions ผ่านและ Pull Request Merge สำเร็จตามคำยืนยันของเจ้าของโครงการ แยกเก็บสองสถานะนี้จาก Local Verification รายละเอียด PR Number, Commit SHA และ Workflow Run ID ยังไม่มีหลักฐาน

### H-036 — `design/v0.1-candidate-resolver` / TASK-008

- วันที่ 2026-11-28 · `ANALYSIS_COMPLETE_PENDING_OWNER_REVIEW` · Remote CI และ Merge ของ TASK-008 ยังรอหลักฐานจากเจ้าของโครงการ
- Implemented มี Validation, Normalization, Result และ Candidate Collection ข้อเสนอ Resolver แยก same-intent ranking จาก cross-intent precedence ตาม R6 และคืน Decision State ให้ Response Selection การส่งหลักฐานบทบาท ผู้ชนะ และ reason codes รออนุมัติ พิกัดหลักฐานอยู่ใน Matching Text
- Traceability ครบ 148 Case IDs มี 146 Mandatory และ 2 Pending สถานะสะสมจาก Runtime ที่มีอยู่คือ 57 ครบระดับ Component, 73 บางส่วน, 16 รอ Component/Review ชุด Resolver fixtures 13 กรณียังตรวจเฉพาะ Collection และรอการตัดสินจริง
- Local Verification บน Python 3.14.8 / Darwin arm64 ทั้งหมด Exit `0` โดย `python3 -B -m scripts.run_tests` ก่อนและหลังผ่าน 77/77 (Failure 0, Error 0, Skip 0) และ `python3 -B -` นับ Case IDs จาก subtests ของ Component 23 methods ได้ 57 ครบและ 73 บางส่วนตรง Matrix ตรวจ Syntax 25 ไฟล์ UTF-8 และ Markdown fences 10 ไฟล์ Relative Links/Anchors 109 จุด และเทียบ Matrix ครบ 148 แถวกับ Regression JSON ประวัติ D-001–D-042 และ H-001–H-034 ตรงต้นฉบับ
- `python3 -B -m scripts.evaluate_baseline` Exit `0` ได้ Always-UNKNOWN 4/32 (12.5%) และ stdout ตรงรายงานเดิมทุกไบต์ SHA-256 ของ Development Dataset, Regression JSON, Baseline Report และ R1 Report ตรง H-021/H-029/H-031 ผล Local ยังไม่มีการตัดสินจาก Resolver หรือการประเมิน AI Engine
- ไฟล์ที่เปลี่ยนคือ [Candidate Resolver Analysis](docs/v0.1-candidate-resolver-analysis.md), DESIGN.md และ Documentation Index กับ Repository Structure ใน README.md งานถัดไปให้เจ้าของโครงการทบทวนสัญญา evidence/decision และอนุมัติขอบเขต Implementation เพื่อกำหนด RED จาก fixture เดิมก่อนเริ่ม Runtime

### H-037 — `design/v0.1-candidate-resolver` / TASK-008-R1

- วันที่ 2026-11-28 · `DESIGN_REVISION_COMPLETE_PENDING_OWNER_REVIEW` · Remote CI และ Merge ของ Design Branch ยังรอหลักฐาน
- เจ้าของโครงการทบทวน TASK-008 และอนุมัติ D1–D4 ตาม D-045/D-046 ปรับสเปกเดิมให้ระบุ Role Evidence, Decision State และ Reason Code, การตรวจ Registry/Candidate และ Input Routing ก่อน Resolver
- Candidate Collection ปัจจุบันใช้ tuple ของ Rule และรวมหลาย span ต่อกฎ การสร้าง Registry snapshot, การส่งหลักฐานบทบาท และการประกอบ Engine ยังเป็น Dependency Matrix คง 148 Case IDs และแยกจุดตรวจ Resolver 13, Collection 63, Engine 99, Response 85, Foundation 57 และ Pending 2 จำนวนจุดตรวจซ้อนกันได้
- Local Verification บน Python 3.14.8 / Darwin arm64 · `python3 -B -m scripts.run_tests` Exit `0` ผ่าน 77/77, Failure 0, Error 0, Skip 0 · `python3 -B -m scripts.evaluate_baseline` Exit `0` ได้ Always-UNKNOWN 4/32 (12.5%) และ stdout ตรงรายงานเดิมทุกไบต์
- ตรวจด้วย `python3 -B -` Exit `0` ยืนยัน Syntax 25 ไฟล์, Markdown UTF-8 และ fences 10 ไฟล์, Relative Links/Anchors 108 จุด, Matrix ตรง JSON 148/148 และ SHA-256 ของไฟล์สำคัญตรงกับค่าที่บันทึกไว้ ประวัติ D-001–D-044 และ H-001–H-036 ตรงต้นฉบับ ตรวจ Mermaid แบบ Static ผ่าน 2 แผนภาพ รอบแรก Exit `1` เพราะสคริปต์คาดจำนวนเส้นของ Decision Flowchart ต่ำไปหนึ่งเส้น หลังแก้ตัวนับและตรวจเส้นทางซ้ำได้ Exit `0` ผลตรวจนี้ยังไม่มีผลจาก Resolver Runtime หรือการ render บน GitHub
- แก้ [Candidate Resolver Design Specification](docs/v0.1-candidate-resolver-analysis.md) และ DESIGN.md งานถัดไปคือเจ้าของโครงการทบทวนรายละเอียดสเปกกับขอบเขต Implementation เพื่อเริ่ม Test-first จาก 13 Resolver fixtures คู่ precedence รูปใหม่, Raw Span Mapping และ Production Limits ยังรอข้อกำหนดหรือหลักฐาน

### H-038 — `feat/v0.1-candidate-resolver` / TASK-009

- วันที่ 2026-11-28 · Local Quality Gate `READY_FOR_COMMIT` · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐานจากเจ้าของโครงการ สเปก D1–D4 อยู่ใน Working Tree ตาม D-045/D-046 คำสั่ง TASK-009 อนุมัติให้เริ่ม Implementation ส่วนสถานะ Remote ของ Design Branch ยังไม่มีข้อมูลเพิ่ม
- `RuleRegistry` มี tuple ของ Rule และ index แบบอ่านอย่างเดียว ตรวจ Configuration ก่อน Raw Input และใช้ snapshot เดียวกันสำหรับ Matching กับ Resolver ตรวจ Candidate ทุกตัวก่อนจัดอันดับ Rule ID ที่ไม่พบหรือ metadata ที่มีรูปถูกต้องแต่ไม่ตรง Registry ส่ง `RuntimeError` พร้อมรหัส Configuration ส่วน Candidate/Span ผิดรูปและ Candidate record ซ้ำมีรหัสของตนเอง Collector รวมหลาย Span ไว้ในหนึ่ง Candidate ต่อกฎ
- `decide()` normalize ครั้งเดียวแล้วคืน EMPTY หรือ FORMAT_ONLY ก่อนเรียก Matcher/Resolver สำหรับ content ใช้หลักฐาน C08 จากคู่ช่วงตรงที่ผ่าน Guard และ R6 จากคู่ข้อความที่อนุมัติ เลือกใน Intent เดียวตาม Priority → Specificity → ASCII rule_id กรณีที่ไม่มีหลักฐานพอข้าม Intent คืน AMBIGUOUS frozen Decision Record เก็บหลักฐาน พิกัด Matching Text กฎผู้ชนะและเหตุผล รวม explicit UNKNOWN ผู้เรียกยังใช้ `collect_candidates()` และ `Result` ตาม interface เดิม
- **Test-first** `python3 -B -m unittest tests.test_resolver` ครั้งแรก Exit `1` เพราะยังไม่มี module เมื่อเพิ่มเฉพาะ API และ stub ให้เทสต์เรียก Runtime ได้จริง แยกรันชื่อ class ต่อท้าย module พบ Resolution 4 methods (16 errors), Integrity 6 (24 failures, 1 error) และ Routing Integration 6 (1 failure, 76 errors) ทุกคำสั่ง Exit `1` สาเหตุหลักคือการจัดอันดับและ Routing ยังโยน `NotImplementedError` ส่วน Registry stub ยังไม่ปฏิเสธ Configuration ผิด หลัง Implement ได้ GREEN 4/4, 6/6, 6/6 (Exit `0`) เพิ่ม integration checks สองรายการสำหรับ snapshot เดียวกันและ Guard ที่ตัด Role Evidence
- **Regression** `python3 -B -m scripts.run_tests` ก่อนงานผ่าน 77/77 หลังงาน 95/95 โดย Failure 0, Error 0, Skip 0 และ Exit `0` เทสต์ใหม่ 18 methods แบ่งเป็น Component 10 และ Integration 8 ตรวจ ID จาก subtests ที่ผ่านด้วย `python3 -B -` (Exit `0`) ได้ `RES-01`–`RES-13` ครบตาม outcome ระดับ Resolver และ 57 Text Case IDs ครบระดับ Decision ได้แก่ `DEV-001`–`DEV-032`, `INT-01`–`INT-19`, `INT-CR-ONLY`, `INT-ZWSP-ONLY`, `OPEN-BOM-PREFIX`, `OPEN-ZWSP-IN-WORD`, `OPEN-COMBINING-ONLY`, `OPEN-MIXED-REQUEST` และ `ERR-CONFIG` อีกหนึ่ง ID ที่ตรวจ Configuration precedence รวม 71 ID ไม่ซ้ำ
- สถานะทั้ง Specification ยังเป็น 57 ครบที่ขอบเขต Component, 73 บางส่วน, 16 รอ และ 2 Pending ใน 73 บางส่วนมี 70 กรณีที่ตรวจถึง Decision แล้ว รวม 13 Resolver fixtures และ 57 Text Cases ส่วนผล Response Template, การส่งต่อข้อผิดพลาดผ่าน Engine, Manual Review และ Mapping กลับ Raw Text ยังรอส่วนงานที่เกี่ยวข้อง
- `python3 -B -m unittest -v tests.test_candidate_collection tests.test_regression_spec` ผ่าน 33/33 (Exit `0`) `python3 -B -m scripts.evaluate_baseline` Exit `0` ได้ Always-UNKNOWN 4/32 (12.5%) stdout ตรงรายงานทุกไบต์ SHA-256 ของ Development Dataset, Regression JSON, Baseline Report และรายงาน R1 ตรง H-021/H-029/H-031 ผล Baseline เป็นของตัวจำแนกอ้างอิง
- ตรวจด้วย `python3 -B -` Exit `0` ผ่าน Python Syntax ตาม CI 29 ไฟล์ ตัวอย่าง README 3 รายการ UTF-8 และ Markdown fences 10 ไฟล์ และ Relative Links/Anchors 108 จุด ตรวจ Matrix เทียบ JSON 148/148 แถวและยืนยันประวัติเดิม D-001–D-046 และ H-001–H-037 ตรงต้นฉบับ
- เพิ่ม `thai_ai/{_evidence,registry,resolver}.py` กับ `tests/test_resolver.py` แก้ `thai_ai/{_rule_metadata,matching,candidates}.py`, README.md และ DESIGN.md งานถัดไปให้เจ้าของโครงการตรวจ TASK-009 และพิจารณา Response Selection เพื่อพิสูจน์ Template, Rule ID และ fault propagation ที่จุดคืน public Result

### H-039 — `feat/v0.1-response-selection` / TASK-010

- วันที่ 2026-11-28 · Local Quality Gate `READY_FOR_COMMIT` · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐานจากเจ้าของโครงการ คำสั่ง TASK-010 อ้างถึง TASK-009 ที่ Merge เข้า `main` แต่หลักฐานที่มีใน Repository ยังสิ้นสุดที่สถานะ H-038 และยังไม่มี PR, SHA หรือ Remote CI เพิ่มเติม การตรวจครั้งนี้ใช้ Resolver ที่อยู่ใน Working Tree
- เพิ่ม `thai_ai/response.py` และ `tests/test_response.py` อัปเดต README และ DESIGN.md `select_response()` ใช้การตรวจ invariant ของ Decision Record เดิมและทวน Candidate เทียบ Rule Registry เลือก Template R6 แบบอ่านอย่างเดียวครบ 11 เส้นทาง และสร้าง public `Result` เดิม หาก Template หายหรือ Configuration ผิดให้ส่ง Exception กฎกำหนดเองใช้ Registry จากชุดกฎเดียวกับที่สร้าง Decision
- **Test-first** `python3 -B -m unittest tests.test_response` บน API stub คืน Exit `1` (12 methods, 8 failures, 107 errors) เพราะ Template Registry และการเลือกคำตอบยังคืน `NotImplementedError` หลัง Implement เป็น GREEN 12/12 (Exit `0`) ชุดรวม `python3 -B -m scripts.run_tests` ก่อนงาน 95/95 หลังงาน 107/107 ทั้งสองรอบ Exit `0`, Failure 0, Error 0, Skip 0
- **ชุดเฉพาะส่วน** `python3 -B -m unittest` แยก Template Tests 4/4, Response Integrity ร่วมกับ Result Contract 10/10, Resolver Integration ร่วมกับ Resolver เดิม 21/21 และ Regression Specification 24/24 ทุกคำสั่ง Exit `0`
- **Regression IDs** ตัวสังเกต `python3 -B -` Exit `0` นับเทสต์ใหม่ 12 methods และ top-level unittest assertions 330 ครั้ง ตรวจ 89 Case IDs ไม่ซ้ำ ได้แก่ 57 text fixtures และ `RES-01`–`RES-13` ที่ประกอบถึง public Result, `WIRE-EMPTY`, `WIRE-UNKNOWN-NO-MATCH`, `WIRE-UNKNOWN-EXPLICIT`, 14 `REVIEW-*` / `REJECT-*` และ `ERR-RESPONSE` / `ERR-OUTPUT` ที่ขอบเขต Response Selection ตรวจ Rubric จากความหมายของข้อความจริงและกรณีปฏิเสธประกอบกับการเทียบข้อความที่อนุมัติ
- **Verification** ตรวจ Syntax ตาม CI 31 ไฟล์และรัน `python3 -B -m scripts.evaluate_baseline` Exit `0` ได้ Always-UNKNOWN 4/32 (12.5%) ตรงรายงานทุกไบต์ SHA-256 ของ Development Dataset, Regression JSON, Baseline Report และรายงาน R1 ตรงกับ H-038
- ตรวจเอกสารด้วย `python3 -B -` ได้ Exit `0` ครอบคลุม UTF-8 และ Markdown fences 10 ไฟล์, Relative Links/Anchors 108 จุด, ตัวอย่าง Python ใน README 4 รายการ, Matrix 148/148 แถว และประวัติเดิม D-001–D-047 กับ H-001–H-038 รอบแรกได้ Exit `1` เพราะคำสั่งตรวจ README มี string literal ไม่สมบูรณ์ แก้คำสั่งและรันตรวจใหม่แล้วผ่าน
- งานถัดไปให้เจ้าของโครงการตรวจ TASK-010 และพิจารณา Engine Integration เพื่อทดสอบการส่งต่อ stage faults และผล public Result ผ่านจุดเข้าเดียว `ERR-SELECTION` และการทดสอบ faults ผ่าน Engine ยังรอ ส่วน `OPEN-LENGTH-LIMIT` กับ `OPEN-REGEX-BUDGET` ยัง Pending

### H-040 — `feat/v0.1-engine-integration` / TASK-011

- วันที่ 2026-11-28 · Local Quality Gate `READY_FOR_COMMIT` · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐานจากเจ้าของโครงการ
- บันทึก Integration Contract ใน §5.4 ก่อนเขียน Runtime `process_text()` สร้าง registry ก่อน validation แล้วแชร์เส้นทางเดิมกับ `decide()` จนได้ Decision Record ส่ง registry instance เดิมเข้า `select_response()` ซึ่งสร้าง `Result` ทดสอบยืนยันการ normalize ครั้งเดียว พิกัด Matching Text, early routing bypass, ผลซ้ำและลำดับกฎ รวม explicit UNKNOWN ใน configuration ที่ระบุ
- **Test-first** `python3 -B -m unittest tests.test_engine` บน API stub ได้ Exit `1` (12 methods, 13 failures, 109 errors) เพราะ Pipeline ยังโยน `NotImplementedError` หลังเชื่อม Component ได้ GREEN 12/12 (Exit `0`) `python3 -B -m scripts.run_tests` ก่อนงาน 107/107 หลังงาน 119/119 ทั้งสอง Exit `0`, Failure 0, Error 0, Skip 0 ชุด Engine รวม Regression Specification ผ่าน 36/36 (Exit `0`)
- **Regression** จับ Case IDs จาก subtests ด้วย `python3 -B -` (Exit `0`) พบ Engine API 102 IDs ได้แก่ 93 end-to-end (57 text และ 36 Input errors), 3 JSON wire, 1 Configuration จริง และ 5 injected faults ส่วน 44 IDs ตรวจที่ระดับ Component และ 2 คง Pending รวม 148 แถว ครบ Requirements 15 และ Scenarios 26 Exception เดิมและ cause ผ่าน Engine ตาม fault fixtures [Coverage Matrix](reports/engine-integration-v0.1.md#case-matrix)
- **Performance** บน Python 3.14.8 / Darwin arm64 การทดลองแยก child ผ่าน 14/14 (Exit `0`) ที่ deadline 2 วินาที Engine median 30.12 µs สำหรับข้อความสั้น, 2.07 ms สำหรับข้อความยาว 32,768 code points และ 2.24 ms สำหรับ Regex near-match ขนาดเดียวกัน Peak traced Python allocations ของรูปที่ทดสอบ 2,952–5,566 bytes ตัวเลขขึ้นกับ input และสภาพแวดล้อม Production Input Limit กับ Regex Budget ยัง Pending [รายละเอียดการทดลอง](reports/engine-integration-v0.1.md#performance--ปริมาณงานทดลอง)
- **Verification** ผ่าน Syntax ตาม CI 33 ไฟล์ (Exit `0`) `python3 -B -m scripts.evaluate_baseline` Exit `0` ให้ Always-UNKNOWN 4/32 (12.5%) ตรงรายงานทุกไบต์ SHA-256 ของ Development Dataset, Regression JSON และ Baseline Report ตรง H-039 ตรวจเอกสาร UTF-8 11 ไฟล์ ลิงก์และ Anchor 112 จุด ตัวอย่าง Python ใน README 4 รายการ เมทริกซ์ 148 แถว และประวัติเดิม D-001–D-048/H-001–H-039 ด้วย `python3 -B -` Exit `0`
- เพิ่ม `thai_ai/engine.py`, `tests/test_engine.py` และ `reports/engine-integration-v0.1.md` แก้ `thai_ai/resolver.py`, README และ DESIGN.md งานถัดไปให้เจ้าของโครงการ Review ก่อนพิจารณา Development Evaluation เพื่อวัดผลบนชุดพัฒนาด้วย Evaluator เดิม

### H-041 — `eval/v0.1-development-evaluation` / TASK-012

- วันที่ 2026-11-29 · `ANALYSIS_PENDING_OWNER_REVIEW` · Local Verification ผ่านตามรายการด้านล่าง · Remote CI และ Merge รอหลักฐานจากเจ้าของโครงการ
- เพิ่ม [Development Evaluation Plan](docs/v0.1-development-evaluation-plan.md) และอัปเดต Roadmap กับสถานะงานใน DESIGN.md กำหนดการตรวจ Intent, Response และ Runtime ผ่าน Public API แยก Template ที่อนุมัติออกจากการทบทวนความหมายโดยคน และเสนอรูปแบบรายงานราย Sample ID
- บน CPython 3.14.8 / Darwin arm64 / Unicode 16.0.0 รัน `python3 -B -m scripts.run_tests` ได้ `Ran 119 tests` และ `OK` (Exit `0`, Pass 119, Failure 0, Error 0, Skip 0)
- ตรวจด้วย `python3 -B -` (Exit `0`) เชื่อม Development/Regression ได้ 32/32 รายการ โดย Raw Input และ Intent ตรงกัน ส่วน path/Template/`rule_id` สอดคล้องกับ Regression พบ 11 Template records และ Case ID ในรายงาน TASK-011 ตรง Regression JSON 148/148 ตรวจ Baseline โดยเรียก `python3 -B -m scripts.evaluate_baseline` สองรอบ (Exit `0` ทั้งคู่) ได้ 4/32 หรือ 12.5% และ stdout ตรงรายงานเดิมทุกไบต์
- ตรวจด้วย `python3 -B -` (Exit `0`) ครบ 9 หัวข้อของแผน, UTF-8 และ Markdown fences 12 ไฟล์, Relative Links/Anchors 151 จุด (ในแผน 37 จุด) และ SHA-256 ก่อน/หลังตรงกันสำหรับไฟล์เดิม 52 ไฟล์นอกเหนือจาก DESIGN.md รวม Runtime, Dataset ทั้งสองชุด, Regression Specification และ Baseline Report ประวัติเดิมใน DESIGN.md ตรวจย้อนกลับได้ตรงกับไบต์ก่อนแก้
- ผลชุดทดสอบเดิมและ Baseline replay ใช้ยืนยันหลักฐานสำหรับแผน รอบนี้ยังไม่มีคะแนน Development Evaluation ของ Engine หรือผลทบทวนความหมาย ข้อมูล 32 ตัวอย่างวัดบทสนทนาและมีความทับซ้อนกับตัวอย่างที่ใช้กำหนดกฎ
- งานถัดไปให้เจ้าของโครงการทบทวนการให้คะแนนเมื่อผลไม่ครบ วิธีเก็บหลักฐานเส้นทางและกฎผู้ชนะ ขอบเขตการทบทวนโดยคน และรูปแบบรายงาน เพื่อกำหนดเกณฑ์ของรอบ Implementation ก่อนเริ่มงาน

### H-042 — `eval/v0.1-development-evaluation` / TASK-012-R1-B

- `BLOCKED` · รอ Owner Approval สำหรับจุดเรียกและสัญญาข้อมูลเข้า/ออกของ Development Evaluator ที่ Known-answer และ Evidence Gate Tests จะเรียก แผน R3 ระบุ Fixture, Expected Outcomes และโครงสร้างรายงาน ส่วน `scripts.evaluate_baseline.evaluate()` รับผลทำนายเป็น Label เดียว [Evaluation Plan และ Test Design](docs/v0.1-development-evaluation-plan.md#known-answer-test-design)
- ชุดเดิมผ่าน 119/119 และ Syntax ตาม CI ผ่าน 33 ไฟล์ ทั้งสอง Exit `0` โดย Failure, Error และ Skip เป็น 0 รอบนี้จึงมีเฉพาะผลตรวจชุดเดิม ส่วน Tests ใหม่และ RED/GREEN รอสัญญา interface
- เพิ่มเฉพาะบันทึกนี้ใน DESIGN.md งานถัดไปให้เจ้าของโครงการอนุมัติจุดเรียกสำหรับ Metrics และ Evidence Gate พร้อมรูปแบบข้อมูล Fixture ก่อนเขียน Known-answer Tests

### H-043 — `eval/v0.1-development-evaluation` / TASK-012-R1-B Public Interface

- `PUBLIC_INTERFACE_DEFINED_PENDING_OWNER_APPROVAL` · เพิ่มข้อเสนอ Pure Function ใน [Evaluation Plan](docs/v0.1-development-evaluation-plan.md#public-interface-สำหรับ-known-answer-tests) กำหนด Outcome ตาม Sample ID และแยก Core, Runner และ Report Layer ให้ Runner รวม Source Integrity เข้ากับ Official Gate
- ตรวจความครอบคลุมของ Fixtures 6/6 และ Inventory A–E ชุดเดิมผ่าน 119/119 (Exit `0`, Failure 0, Error 0, Skip 0) รออนุมัติ module path, สัญญา Mapping/Outcome และขอบเขต Official Gate ก่อนเขียน Known-answer Tests และเก็บ RED

### H-044 — `eval/v0.1-development-evaluation` / TASK-012-R1-B Known-answer Tests

- `KNOWN_ANSWER_TESTS_COMPLETE_PENDING_REVIEW` · เจ้าของโครงการอนุมัติ Pure Core และ Outcome ตาม Sample ID โดยให้ Runner ตัดสิน Official Gate ขั้นสุดท้าย บันทึกสัญญาข้อมูลเข้าและผล Core ใน [Evaluation Plan](docs/v0.1-development-evaluation-plan.md#public-interface-สำหรับ-known-answer-tests)
- เพิ่ม `tests/test_development_evaluation.py` ครอบคลุม Fixtures ทั้ง 6, Metrics, Evidence Comparison และเหตุผลการระงับคะแนน ชุดใหม่ 21 methods ได้ Fixture checks ผ่าน 2 และ RED 19 เพราะยังไม่มี `scripts.evaluate_development` (Exit `1`, Error 0, Skip 0) ชุดรวมได้ Pass 121, Failure 19 ตาม RED เดียวกัน ส่วนชุดเดิมแยกผ่าน 119/119 (Exit `0`) และ Syntax ผ่าน 34 ไฟล์ (Exit `0`)
- งานถัดไปให้เจ้าของโครงการ Review Tests และ RED ก่อนอนุมัติ Implementation ส่วนการตรวจ Source Integrity ที่ Official Gate และการ render รายงานทั้งสองรูปแบบรอจุดเรียกของ Runner และ Report Layer

### H-045 — `eval/v0.1-development-evaluation` / TASK-012-R2

- `EVALUATOR_IMPLEMENTATION_COMPLETE_PENDING_REVIEW` · ส่ง Pure Core, Runner ที่ตรวจ Runtime source และ SHA-256, และ Report Layer ที่ใช้ record เดียวกัน เพิ่ม Runner/Report Tests โดยคง Known-answer Tests และ Expected Outcomes เดิม [Evaluation Plan](docs/v0.1-development-evaluation-plan.md)
- Test-first ได้ RED 19 failures จาก Core ที่ยังไม่มีและ 8 errors จาก Runner ที่ยังไม่มี (Exit `1`) ข้อทดสอบแหล่ง import ที่ชี้ไปยัง Runtime ไฟล์อื่นใน HEAD พบข้อผิดพลาดเพิ่ม 1 กรณีและผ่านหลังตรวจจับคู่ชื่อโมดูลกับ path ชุดรวมผ่าน 151/151 ได้แก่ชุดเดิม 119, Known-answer 21 และ Runner/Report 11 โดย Failure 0, Error 0, Skip 0 (Exit `0`) และ Syntax ตาม CI ผ่าน 38 ไฟล์ (Exit `0`)
- รัน Development Evaluator ได้ Exit `0` และรายงานสองรูปแบบตรงกันเมื่อ render Markdown จาก JSON รันซ้ำได้ผลทุกไบต์เมื่อ Working Tree Status คงที่ ครอบคลุม 32/32 Sample IDs ผล Intent ตรง 32/32, การตรวจ Contract อัตโนมัติผ่าน 32/32 และ Manual Review รอผู้ทบทวนทั้ง 32 รายการ Baseline เดิมรันซ้ำได้เท่าเดิม [Markdown](reports/v0.1-development-evaluation.md) · [JSON](reports/v0.1-development-evaluation.json)
- งานถัดไปให้เจ้าของโครงการทบทวนผลบน Development Set และประเมินความหมายของคำตอบ การอนุมัติผลแบบอิสระใช้ขั้นตอนและชุดข้อมูลแยกต่างหาก Remote CI และ Merge รอหลักฐาน

### H-046 — `feat/v0.1-conversational-coverage` / TASK-013

- `READY_FOR_OWNER_REVIEW` · เพิ่ม `capabilities.short-question` สำหรับ “ช่วยอะไรได้บ้าง” และ `help.short-request` สำหรับ “ช่วยหน่อยครับ” ทั้งสองใช้ Priority 0 และ Specificity 1 กับ Matcher เดิม การปฏิเสธ คำพูดอ้างถึงและข้อความเกี่ยวกับคนอื่นที่ทดสอบยังได้ UNKNOWN หากพบสองเจตนาร่วมกัน Resolver ใช้ผล ambiguity ตามนโยบายเดิม
- ข้อความ BOT_IDENTITY ที่อนุมัติอยู่ใน [R6 Amendment](datasets/regression/v0.1-task-013-amendment.json) Runtime ใช้ถ้อยคำตรงกับ Amendment เทสต์ทบทวนข้อความ R6 ในฐานะหลักฐานเดิม ส่วน Regression ที่เรียก Runtime ปัจจุบันและ Development Evaluator ใช้ Template ที่มีผลจาก Amendment
- Test-first ได้ 11 methods, 16 failures รวม subtests, Error 0, Skip 0 (Exit `1`) ก่อนแก้ Runtime คำขอสั้นทั้งสองเป็น UNKNOWN และ BOT_IDENTITY คืนข้อความ R6 หลังแก้ชุดใหม่ผ่าน 11/11 ชุด Regression ที่เกี่ยวข้องผ่าน 86/86 ชุดรวมจาก 151/151 เป็น 162/162 ทั้งหมด Exit `0`, Failure 0, Error 0, Skip 0
- เทียบผล `process_text()` กับรายงาน TASK-012 บนชุดพัฒนา พบ 28/32 ตรงทั้งสามฟิลด์ และ 4/32 เปลี่ยนเฉพาะข้อความ BOT_IDENTITY Baseline replay ตรงรายงานเดิมทุกไบต์ (Exit `0`) Runner Tests ใช้ fixture ของ Runtime blobs เพื่อทดสอบขั้นตอนที่ต้องมี HEAD ตรงกับ source ส่วนการตรวจจาก Git จริงยังระงับ Official Evaluation เมื่อ Runtime ที่แก้ยังต่างจาก HEAD
- Quality Gate ผ่าน Syntax ตาม CI 39 ไฟล์, Markdown UTF-8 13 ไฟล์, Relative Links/Anchors 169 จุด และ `git diff --check` (Exit `0`) ค่า SHA-256 ของไฟล์คุ้มครอง 19 ไฟล์ตรงกับก่อนเริ่ม รวม Development Dataset, R6, Baseline และรายงาน TASK-012
- งานถัดไปให้เจ้าของโครงการตรวจคำตอบและ Rules ใหม่ก่อนดำเนินการ Git ผล Remote CI และ Merge รอหลักฐาน

### H-047 — `feat/v0.1-conversational-coverage` / TASK-013-R1

- `READY_FOR_COMMIT` · พบ False Positive 2 กรณีเมื่อ `help.short-request` เป็นวลีนำของประโยคที่ลงท้ายด้วยการปฏิเสธหรือคำขอเฉพาะที่ Guard รองรับ เพิ่ม Regression 1 method ได้ RED 2 subtest failures (Exit `1`) แล้วแก้ Candidate Collection ให้ตัดเฉพาะวลีนำนี้ก่อนส่งเข้า Resolver ได้ GREEN 12/12 (Exit `0`) ตรวจข้อความเชิงลบ 17/17 และผล Candidate/Resolver 9 กรณีในลำดับกฎปกติและย้อนกลับ (Exit `0`)
- เทียบ Development Set พบ Intent และ Rule ID ตรงรายงาน TASK-012 32/32 โดย 28 ผลตรงทั้งสามฟิลด์และ 4 ผลเปลี่ยนเฉพาะข้อความ BOT_IDENTITY ตาม Amendment ทดลองคืนข้อความผิดเหมือนกันทั้งสองรอบ 2 กรณี Evaluator ยังให้ Template check เป็น Fail เทียบกับ Amendment ที่อ่านแยกจาก Runtime รายงาน TASK-012 คงเป็นหลักฐานเดิมและ Manual Review รอผู้ทบทวน 32/32
- Local Suite ผ่าน 163/163 (Exit `0`, Failure 0, Error 0, Skip 0) รันผ่าน Test Runner เดิมโดยใช้ fixture ในหน่วยความจำแทนข้อมูล Git ของ Runner Tests ตรวจ Syntax 39 ไฟล์, UTF-8 ของ Markdown 13 ไฟล์, Relative Links/Anchors 168 จุด และ SHA-256 ของไฟล์คุ้มครอง 8/8 ตรงเดิม (Exit `0`) งานถัดไปให้เจ้าของโครงการตรวจและจัดการ Commit พร้อมติดตาม Manual Review ของ TASK-012

### H-048 — `feat/v0.1-conversational-coverage` / TASK-013-R2

- `READY_FOR_COMMIT` · ใช้ข้อความ BOT_IDENTITY ที่อนุมัติเพื่อสื่อวัตถุประสงค์ของต้นแบบ อัปเดต [R6 Amendment](datasets/regression/v0.1-task-013-amendment.json) และ SHA-256 ที่ Evaluator ใช้ตรวจ การทดสอบเดิมอ่าน Expected Response จาก Amendment
- RED ก่อนแก้ Runtime พบข้อความเดิม 1 failure (Exit `1`) หลังแก้ Local Suite ผ่าน 163/163 (Exit `0`, Failure 0, Error 0, Skip 0) โดยใช้ fixture ในหน่วยความจำแทนข้อมูล Git เทียบ Development Set แล้ว Intent และ Rule ID ตรงเดิม 32/32 และ 4 ผลเปลี่ยนเฉพาะข้อความ BOT_IDENTITY รายงาน TASK-012 คงไว้เป็นหลักฐานเดิม งานถัดไปรอเจ้าของโครงการจัดการ Selective Staging และ Commit

### H-049 — `feat/v0.1-conversational-coverage` / TASK-013-R3

- `REPRODUCTION_PENDING` · Engine ให้ผลตรงกันสำหรับข้อความตัวอย่างสามวลี 720 ครั้งใน process เดียว (เรียงกลุ่มและสลับลำดับ) และ 180 ครั้งใน 3 process ใหม่ที่ใช้ hash seed ต่างกัน `run_chat.py` ให้ Intent, Rule ID และข้อความตรงกัน 90/90 ครั้งทั้ง pipe และ PTY เมื่อเก็บ trace ในหน่วยความจำ CLI รับ Raw Input ตรงกับที่ส่งและให้ผลเท่ากับ Engine ทั้ง 26/26 กรณีต่อช่องทาง รวมการปฏิเสธ Input (Exit `0`)
- CLI และ Tests ผูกกับ `process_text()` จาก Checkout เดียวกัน CLI ใช้ `strip().lower()` สำหรับคำสั่งและส่งข้อความต้นฉบับเข้า Engine การเรียกแต่ละครั้งสร้าง Registry ใหม่และข้อมูล Default Rules ตรงกันก่อนและหลังทดลอง ตัวอย่างสมมติ `'สวัส\u200bดีครับ'` คง U+200B ใน Matching Text ทำให้ Candidate ว่างและคืน UNKNOWN แบบ no-match ส่วน NBSP ที่ขอบถูกตัดและ U+200E ได้ ValueError ตามนโยบายเดิม ผลนี้ยังระบุสาเหตุของเหตุการณ์ที่ Owner พบไม่ได้
- Local Suite ผ่าน 163/163 (Exit `0`, Failure 0, Error 0, Skip 0) ใช้ fixture ในหน่วยความจำแทนการอ่าน Git ของ Runner Tests งานถัดไปเก็บคู่ตัวอย่างที่ตรงและที่ได้ UNKNOWN จาก session จริง โดยบันทึก `repr(raw)`, code points, Matching Text, Candidate/decision, วิธีป้อนข้อความ และ Python/Module Paths ก่อนพิจารณาแก้พฤติกรรม

### H-050 — `feat/v0.1-conversational-coverage` / TASK-013-R4

- `READY_FOR_COMMIT` · เจ้าของโครงการรายงานว่าช่องว่างธรรมดาที่ขอบข้อความไม่มีผลต่อ Intent ในกรณีที่ทดลอง พบ Prompt แสดงผลผิดปกติหลังพิมพ์และลบภาษาไทย การใช้ `readline` และ ASCII Prompt ยังเกิดอาการเดิม การแยก Prompt คนละบรรทัดป้องกันอาการได้ แต่เจ้าของโครงการต้องการคงรูปแบบบรรทัดเดียว
- เจ้าของโครงการทดลอง `prompt_toolkit` ใน Virtual Environment ภายนอก Repository และได้รูปแบบที่ต้องการ การทดลองล่าสุดได้ Raw Input และคำตอบ GREETING ถูกต้อง 5/5 ปิดการตรวจสอบรอบนี้โดยคงข้อสรุปว่าต้นเหตุของ UNKNOWN ก่อนหน้ายังไม่ยืนยัน
- แยก Terminal Chat Utility เป็นงานต่างหาก โดยให้ Runtime ใช้เฉพาะ Standard Library ส่วน Manual Review ของ TASK-012 ยัง Pending

### H-051 — `feat/v0.1-thai-language-analysis` / TASK-014-R1

- วันที่ 2026-11-30 · สถานะ `THAI_LANGUAGE_ANALYSIS_COMPLETE_PENDING_OWNER_REVIEW` · ไฟล์ที่เปลี่ยนคือ DESIGN.md และ [Thai Language Analysis & Behavioral Design](docs/v0.1-thai-language-analysis.md)
- กำหนดผลคาดหวังจากความหมายก่อนเรียก Engine ด้วย `python3 -B -` บน Python 3.14.8 / Darwin arm64 / UCD 16.0.0 (Exit `0`) ทั้ง 7 ข้อความจากเจ้าของโครงการได้ `UNKNOWN / no_match` ในชุดสำรวจ 59 รายการตรงกับ Intent ที่เสนอ 38 และต่าง 21 (BOT_IDENTITY 12, BOT_CAPABILITIES 7, HELP 2) รันซ้ำจากตารางในเอกสารได้ผลและ SHA-256 ของ Input ตรงเดิม ตัวเลขใช้วิเคราะห์ช่องว่างของรูปภาษา
- เสนอใช้กลุ่มแกนวลีร่วมกับ Pattern ทั้งช่วงแบบจำกัด คงหลักฐานสำหรับ Guard และ Resolver เดิม โดยเฉพาะการถอนคำขอหรือระบุงานเฉพาะหลังวลีเปิด HELP และ C08 สำหรับคำทักนำคำถาม เสนอคง `UNKNOWN` สำหรับ “ทำอะไรบ้าง” กับ “ดีครับ” เมื่อใช้เป็นข้อความเดี่ยว รอเจ้าของโครงการยืนยัน ข้อเสนอถ้อยคำตอบแยกจากการจำแนก Intent
- Local Test Runner `scripts.run_tests` เรียกจาก Repository Root ด้วย `python3 -B -` และ `runpy.run_module` โดยใช้ fixture ในหน่วยความจำแทนข้อมูล Git ใน Development Runner Tests ได้ `Ran 163 tests`, `OK`, Exit `0` (Pass 163, Failure 0, Error 0, Skip 0) ผลนี้ครอบคลุมชุดทดสอบในเครื่องภายใต้ fixture
- เจ้าของโครงการยืนยันว่า TASK-013 Merge แล้ว ส่วน TASK-014-R1 รอ Owner Review ก่อน Commit/Push และรอหลักฐาน Remote CI กับ Merge แยกกัน Manual Review ของ TASK-012 ยัง Pending และ Terminal Chat Utility เป็นงานแยก
- งานถัดไปที่เสนอคือให้เจ้าของโครงการทบทวนป้ายกำกวม ขอบเขต Pattern และถ้อยคำตัวอย่าง เพื่ออนุมัติ Acceptance Cases แบบ Test-first สำหรับรอบ Implementation โดยคง Roadmap เดิมจนกว่าจะตกลงขอบเขต

### H-052 — `feat/v0.1-thai-language-analysis` / TASK-014-R2

- วันที่ 2026-11-30 · `BEHAVIORAL_DESIGN_READY_FOR_APPROVAL` · เพิ่มส่วน Behavioral Design Review ใน [เอกสารวิเคราะห์เดิม](docs/v0.1-thai-language-analysis.md#task-014-r2-behavioral-design-review) และอัปเดต DESIGN.md
- เจ้าของโครงการยืนยันผลคาดหวังของ 7 ข้อความ รวม `UNKNOWN` สำหรับ “ทำอะไรบ้าง” และ “ดีครับ” ใช้หลักฐาน H-051 กำหนด Pattern และผล Test-first สำหรับ 11 กรณีเป้าหมาย พร้อมคู่ลบและพฤติกรรมเดิม เสนอให้ใช้ Rule ID เดิมกับรูปใหม่ คง C08, R6 และ Template BOT_IDENTITY ตาม TASK-013
- ตรวจเอกสารและขอบเขตด้วย `python3 -B -` (Exit `0`) โดยเทียบ 11 แถวกับ R1 และ Template ปัจจุบัน 11 เส้นทาง แจงรูปจาก Pattern ได้ 111 วลี มี 5 วลีตรงกฎเดิมด้วย Rule ID เดิม และกรณีลบ 16 รายการอยู่นอกชุดวลีโดยตรง SHA-256 ของส่วน R1 และไฟล์คุ้มครอง 59 ไฟล์ตรงเดิม การตรวจนี้เป็น Static Review ตามขอบเขต R2
- ขั้นถัดไปเสนอให้เจ้าของโครงการอนุมัติ Pattern, Acceptance Cases และแนวทางทบทวนถ้อยคำก่อนเริ่ม Implementation · Commit/Push รอ Owner Review · Remote CI และ Merge รอหลักฐานแยกกัน

### H-053 — `feat/v0.1-thai-language-analysis` / TASK-014-R3

- วันที่ 2026-11-30 · `THAI_LANGUAGE_IMPLEMENTATION_READY_FOR_REVIEW` · ปรับ `thai_ai/matching.py` ให้ประกอบวลีตามขอบเขต R2 แล้วจับเต็มช่วงด้วย Matcher เดิม เพิ่ม 0 กฎ ปรับชุดวลีของ 4 กฎเดิม รวม 106 รูปใหม่ โดยคง Rule ID, Priority, Specificity, Guards และ Resolver
- เพิ่ม `datasets/regression/v0.1-task-014-amendment.json` และ `tests/test_thai_language_patterns.py` ตรึง 48 กรณีก่อนแก้ Runtime ปรับ assertion ใน `tests/test_conversational_coverage.py` ให้ตรวจว่าวลีเดิมอยู่ในกลุ่มที่ขยาย ส่วนผลคาดหวังระดับพฤติกรรมคงเดิม อัปเดต DESIGN.md และ [ผล Implementation และตารางก่อน–หลัง](docs/v0.1-thai-language-analysis.md#task-014-r3-thai-language-pattern-implementation)
- `python3 -B -m unittest -v tests.test_thai_language_patterns` ได้ RED 36 subtest failures รวมครบ 11 เป้าหมาย (5 methods, Error 0, Skip 0, Exit `1`) และ GREEN 5/5 methods, Acceptance Cases 48/48 (Failure 0, Error 0, Skip 0, Exit `0`) ตรวจขอบเขตด้วย `python3 -B -` ผ่าน 111/111 รูป และ `no_match` 23/23 รวม 16 คู่ลบของ R2 (Exit `0`)
- สำรวจด้วย `python3 -B -` บน Python 3.14.8 / Darwin arm64 / UCD 16.0.0 (Exit `0` ก่อนและหลัง) Intent ตรงผลที่เสนอ 38/59 → 49/59 ดีขึ้นเฉพาะ 11 กรณีที่อนุมัติ คงเดิม 48 ถดถอย 0 Development Set ผ่านเกณฑ์เดิม 32/32 และผลตรงก่อนแก้ครบ รอบแรกของสคริปต์เก็บผล Development ได้ Exit `1` จากการอ้าง `EvaluationSample.text` แก้เป็น `raw_text` และรันซ้ำผ่านก่อนแก้ Matcher
- Local Test Runner ผ่าน 168/168 (Exit `0`, Failure 0, Error 0, Skip 0) เรียก `scripts.run_tests` ผ่าน `runpy` พร้อม checkout fixture ในหน่วยความจำแทนการเรียก Git ตรวจ Syntax ตาม CI ผ่าน 40 ไฟล์ (Exit `0`) ผลชุดสำรวจและ Development เป็นการตรวจในเครื่อง Manual Review ของ TASK-012 ยัง Pending
- ตรวจเอกสารด้วย `python3 -B -` (Exit `0`) เทียบตาราง 59 แถวกับผลรันและ SHA-256 ของไฟล์คุ้มครอง 57 ไฟล์ รวมหลักฐานที่ตรึงก่อน RED ตัวตรวจสองครั้งแรกอ่าน newline ท้ายประวัติและแถวหัวข้อ Local ผิด แก้เงื่อนไขในคำสั่งแล้วตรวจซ้ำผ่านโดยใช้ข้อมูลเดิม
- ขั้นถัดไปให้เจ้าของโครงการตรวจ Diff และผล Acceptance ก่อน Commit/Push เพื่อยืนยันการขยาย Pattern ตามที่อนุมัติ · Remote CI และ Merge ยังรอหลักฐานแยกกัน

### H-054 — `feat/v0.1-thai-language-analysis` / TASK-014-R4

- วันที่ 2026-11-30 · `READY_FOR_COMMIT` · ตรวจขอบเขตและภาษาไทยครบ 106 รูปใหม่ (17/82/5/2 รูปใน `identity.direct`, `capabilities.direct`, `capabilities.short-question`, `help.short-request` ตามลำดับ) รูปทั้งหมดเกิดจากแกน ผู้ถูกถาม คำท้าย และเครื่องหมายที่ R2 กำหนด `ไร` ใช้เฉพาะในแกนถามความสามารถ ส่วนรูปละผู้ถูกถามตีความตามบริบทแชตตรง
- `python3 -B -` (Exit `0`) ตรวจชุดวลีจาก R2 ผ่าน 111/111 รวม Rule ID, Priority, Specificity และ span ตรวจรูปใหม่ในคำอ้างและเมื่อมีข้อความต่อท้าย 212/212 ได้ `UNKNOWN / no_match` ตามขอบเขตตัวอย่างทั้งสองแบบ ตรวจข้อความเว้นวรรค 5/5 ตรง R2 โดย C08 เก็บคำทักช่วง `[0, 10)` แล้วเลือกคำถาม “ชื่ออะไรครับ” หรือ “คุณ ชื่ออะไร?” ส่วน “ชื่ออะไรครับ ทำไรได้” มีสอง Candidate จึงได้ `ambiguity` รูป “คุณ ชื่ออะไร? ทำไรได้” ได้ `no_match` ตามข้อจำกัดการแบ่งที่ ASCII space แรก
- `python3 -B -m unittest -v tests.test_conversational_coverage tests.test_thai_language_patterns` ผ่าน 17/17 (Exit `0`, Failure 0, Error 0, Skip 0) ตัวตรวจในหน่วยความจำ (Exit `0`) ยืนยันว่า assertion ของ TASK-013 ยังจับการถอดวลีเดิม การเปลี่ยน Priority และ Candidate ที่เข้ามาแข่งได้ ตรวจ SHA-256 ด้วย `python3 -B -` (Exit `0`) ยืนยัน Amendment และ Tests ตรงกับก่อน RED รวมไฟล์คุ้มครอง 57 ไฟล์ตรงค่าก่อน R3 ผลคาดหวังใน Amendment อ้าง R2 และ Template ที่อนุมัติ
- อ่านชุดสำรวจเดิมผ่าน `python3 -B -` (Exit `0`) พบ Intent ตรงผลเสนอ 49/59 ส่วน L12, L20, L21, L24, L35, L36, L37, L52, L53 และ L58 ได้ `UNKNOWN / no_match` จากกรอบคำถามทางอ้อม รูปสะกดและลากเสียง คำท้าย หรือช่องว่างนอกขอบเขต [ผลสำรวจรายข้อความ](docs/v0.1-thai-language-analysis.md#เปรียบเทียบผลสำรวจ-59-รายการ)
- รอบ R4 แก้เฉพาะ DESIGN.md และใช้ผล Full Suite 168/168 จาก H-053 ประกอบการตรวจ ขั้นถัดไปให้เจ้าของโครงการตรวจและจัดการ Selective Staging/Commit ของ 6 ไฟล์ใน TASK-014 · Remote CI และ Merge รอหลักฐาน

### H-055 — `feat/v0.1-thai-conversation-quality` / TASK-015-R1

- วันที่ 2026-11-30 · `THAI_CONVERSATION_DESIGN_READY_FOR_REVIEW` · เจ้าของโครงการยืนยันว่า TASK-014 Merge และ Remote CI ผ่าน โดยแจ้ง Commit ก่อน Merge `90fd6f2b66c214575b16c93c6b47c865815683d2` ผลเดิม Full Suite 168/168 และชุดสำรวจ 49/59 ดู H-053/H-054
- สร้าง [Thai Semantic Analysis & Conversation Quality](docs/v0.1-thai-conversation-quality.md) และอัปเดต DESIGN.md กำหนด Proposed Semantic Intent ก่อนเรียก Engine ด้วย `python3 -B -` (Exit `0`, Python 3.14.8 / Darwin arm64 / UCD 16.0.0) ผลตรง 26/36 ข้อความ ตรวจ Template จริงครบ 11/11 เส้นทาง รวม explicit UNKNOWN ผ่านกฎตัวอย่างในหน่วยความจำ
- เสนอ Matching เต็มช่วงสำหรับคำขอชื่อที่ระบุเจ้าของข้อมูล คำถามชื่อทางอ้อม และคำถามข้อจำกัดที่ระบุผู้ถูกถาม รวม Positive 5 ข้อความใน 3 กรอบ การแยกวลีแบบจำกัดให้พิจารณาต่างรอบเพราะกระทบ path เดิม ส่วนคำตอบ `no_match` เสนอให้ชวนคุยต่อโดยอิงข้อมูลเท่าที่ผลตัดสินระบุได้ คงข้อความ BOT_IDENTITY ตาม TASK-013
- เสนอให้ประเมิน Matching กับ Response แยกกันและใช้เกณฑ์ความพร้อมจากคู่ลบ ความสม่ำเสมอ การตรวจถ้อยคำโดยคน และข้อมูลที่เจ้าของโครงการประเมินแยกจากงานพัฒนากฎ Manual Review ของ TASK-012 ยัง Pending และ Terminal Chat Utility เป็นงานแยก
- งานถัดไปให้เจ้าของโครงการทบทวนขอบเขต กรณีคาดหวัง และถ้อยคำก่อนเริ่ม Test-first · TASK-015-R1 รอ Owner Review ก่อน Commit/Push ส่วน Remote CI และ Merge ของงานนี้รอหลักฐานแยกกัน

### H-056 — `feat/v0.1-thai-conversation-quality` / TASK-015-R2

- วันที่ 2026-11-30 · `THAI_SEMANTIC_IMPLEMENTATION_READY_FOR_REVIEW` · เพิ่มสี่วลีที่อนุมัติ (L12, L35, L36, L20) ใน `thai_ai/matching.py` ผ่านกฎเดิม `identity.bot-reference`, `identity.direct` และ `capabilities.direct` ใช้แกนชื่อร่วมกันและจำกัดกรอบกับคำท้ายเป็นคู่ที่อนุมัติ คงกฎทั้งหมด 10 กฎและ Guard เดิม
- เพิ่ม `datasets/regression/v0.1-task-015-amendment.json` กับ `tests/test_thai_semantic_patterns.py` และอัปเดต DESIGN.md กับ [เอกสารวิเคราะห์และผลก่อน–หลัง](docs/v0.1-thai-conversation-quality.md#task-015-r2-thai-semantic-pattern-implementation) C06 “คุณทำอะไรไม่ได้บ้างคะ” ยังอยู่นอกขอบเขต R2 คง `UNKNOWN / no_match` ส่วน L37 ใช้ป้าย `BOT_IDENTITY` ในชุด TASK-014 และ `UNKNOWN` ในชุด TASK-015 ตามหลักฐานคนละรอบ
- `python3 -B -m unittest -v tests.test_thai_semantic_patterns` ได้ RED 16 subtest failures ใน 5 methods (Exit `1`) และ GREEN 5/5 methods ครบ 47 กรณี (Exit `0`, Failure 0, Error 0, Skip 0) ใช้ Expected Outcome เดิม ตรวจ Registry, Evidence Span, คำอ้าง, C08, R6 และ path ของคู่หลายเจตนา
- `python3 -B -` ก่อนและหลัง (Exit `0` ทั้งสองรอบ) สำรวจ TASK-015 ตรง 26/36 → 30/36 (ดีขึ้น 4 คงเดิม 32 ถดถอย 0) และ TASK-014 ตรง 49/59 → 53/59 (ดีขึ้น 4 คงเดิม 55 ถดถอย 0) Development Set ผ่านและคงเดิม 32/32 ผลเปลี่ยนเฉพาะสี่วลีที่อนุมัติ
- Full Suite 173/173 (Exit `0`, Failure 0, Error 0, Skip 0) เรียก `scripts.run_tests` ผ่าน `runpy` พร้อม checkout fixture ในหน่วยความจำสำหรับ Development Runner Tests ตรวจ Syntax ตาม CI ผ่าน 41 ไฟล์ (Exit `0`) ตรวจ SHA-256 ของไฟล์คุ้มครอง 61 ไฟล์และหลักฐานก่อน RED ตรงเดิม (Exit `0`)
- Manual Review ของ TASK-012 ยัง Pending การเปลี่ยน Response และการแบ่งวลีรอทบทวนแยก ขั้นถัดไปให้เจ้าของโครงการตรวจ Diff และผล Acceptance ก่อน Commit/Push · Remote CI และ Merge รอหลักฐานแยกกัน

### H-057 — `feat/v0.1-thai-conversation-quality` / TASK-015-R3

- วันที่ 2026-11-30 · `NATURAL_RESPONSE_IMPLEMENTATION_READY_FOR_REVIEW` · ปรับข้อความใน `thai_ai/response.py` สำหรับ HELP, BOT_CAPABILITIES, `UNKNOWN/no_match` และ `UNKNOWN/ambiguity` ตามถ้อยคำที่เจ้าของโครงการให้ คงอีก 7 เส้นทางและผลตัดสินเดิม รวม BOT_IDENTITY ของ TASK-013 [ตารางคำตอบก่อน–หลัง](docs/v0.1-thai-conversation-quality.md#task-015-r3-natural-response-refinement)
- ตรึง [TASK-015-R3 Response Amendment](datasets/regression/v0.1-task-015-response-amendment.json) ก่อนแก้ Runtime ปรับ Evaluator และ Test oracle ให้อ่าน R6 → TASK-013 → TASK-015-R3 ตาม Template ID ตรึง SHA-256 ของ Amendment ใน Manifest และคงหลักฐาน R6, Amendments เดิม และรายงาน TASK-012
- RED ได้ 7 subtest failures จาก 2 methods ที่ตรวจแค็ตตาล็อกและลำดับ Amendment และ 4 failures จาก 1 method ที่จำลองข้อความผิดตรงกัน (Exit `1` ทั้งสองคำสั่ง) GREEN ผ่าน 2/2 และ 1/1 (Exit `0`) โดยใช้ Expected Responses เดิม กรณีจำลองตรวจพบ `TEMPLATE_MISMATCH` ครบ 12/12 แม้ Primary กับ Evidence ตรงกัน
- `python3 -B -` (Exit `0` ก่อนและหลัง) ตรวจครบ 11 เส้นทาง เปลี่ยนเฉพาะ 4 ที่อนุมัติ Development Set เปลี่ยน Response 12/32 และ Contract Check ผ่าน 32/32 ในการรันสองรอบด้วย checkout fixture ชุดสำรวจ TASK-014 คง 53/59 และ TASK-015 คง 30/36 เปลี่ยนเฉพาะ Response 43/59 และ 31/36 ตามลำดับ ผลตัดสินและ Evidence Span คงเดิมครบทั้งสามชุด
- Full Suite 174/174 (Exit `0`, Failure 0, Error 0, Skip 0) เรียก `scripts.run_tests` ผ่าน `runpy` พร้อม checkout fixture ในหน่วยความจำสำหรับ Development Runner Tests ตรวจ Syntax 41 ไฟล์ และ SHA-256 ของไฟล์คุ้มครอง 55 ไฟล์กับหลักฐานก่อน RED 8 ไฟล์ตรงเดิม (Exit `0` ทั้งสองการตรวจ) Manual Review ของ TASK-012 ยัง Pending เจ้าของโครงการตรวจถ้อยคำก่อนพิจารณา Commit/Push · Remote CI และ Merge รอหลักฐานแยกกัน

### H-058 — `feat/v0.1-thai-conversation-quality` / TASK-015-R4

- วันที่ 2026-11-30 · `READY_FOR_COMMIT` · เจ้าของโครงการทดลองคำตอบใหม่ใน 4 เส้นทางและรายงานว่าตรงตามถ้อยคำที่กำหนด หลักฐานนี้ใช้ยืนยันการทดลองเฉพาะเส้นทาง ส่วน Human Evaluation ทั้งระบบและ Manual Review ของ TASK-012 ยัง Pending
- เรียก Engine โดยตรงด้วย `python3 -B -` (Exit `0`) ตรงสเปก 11/11 ข้อความ “ชื่ออะร” ได้ `UNKNOWN/no_match` และต่างจาก “ชื่ออะไร” ที่ U+0E44 ส่วน “ทำไรได้” เดี่ยวได้ `BOT_CAPABILITIES/matched` และยังมี Candidate เดิมเมื่ออยู่ในข้อความสองเจตนาที่ได้ `UNKNOWN/ambiguity` ข้อมูล code points จาก Terminal ยังไม่มี [ตารางผลเรียกตรงและ Backlog ภาษาไทย](docs/v0.1-thai-conversation-quality.md#task-015-r4-owner-conversation-review)
- เทสต์เจาะจง Response และ Evaluator ผ่าน 3/3 (Exit `0`, Failure 0, Error 0, Skip 0) ใช้ checkout fixture ในหน่วยความจำ ตรวจ 11 เส้นทาง ลำดับ Amendment และการจับ `TEMPLATE_MISMATCH` ผล Full Suite ใช้ 174/174 จาก H-057 รอบนี้แก้สองไฟล์ Markdown และตรวจด้วย Python ว่าส่วนที่เพิ่มไม่มี trailing whitespace ช่องว่างท้ายบรรทัด 3 จุดในเนื้อหาเดิมใช้ Markdown hard break
- บันทึกทิศทาง Cross-platform และ Python Reference ตาม D-051 เจ้าของโครงการตรวจและจัดการ Selective Staging ของ 14 ไฟล์ใน TASK-015 ก่อน Commit/Push · Remote CI และ Merge รอหลักฐาน · งานถัดไปที่วางไว้คือ TASK-016 ตามขอบเขตใน §5.2

### H-059 — `feat/v0.1-interactive-terminal-chat` / TASK-016-R1

- วันที่ 2026-11-30 · `TERMINAL_CHAT_DISTRIBUTION_READY_FOR_OWNER_REVIEW` · Local Gate `READY_FOR_COMMIT` · Commit/Push รอ Owner Review · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐาน
- **หลักฐานก่อนเริ่มจาก Owner** TASK-015 Merge แล้วและ Remote CI ผ่าน Owner สร้าง Branch จาก Merge Commit `9914525` การรัน baseline ครั้งแรกมี 8 failures และ 2 errors พร้อม `Cached bytecode prevents source verification: thai_ai` หลังย้าย `__pycache__` ไปเก็บนอก Repository ชุดเดิมผ่าน 174/174 ใน 1.044 วินาทีโดย Source Code และ Tests เดิม งานรอบนี้ใช้ baseline ที่ Owner ให้และคงการตรวจ Source Integrity เดิม
- ใช้ `PromptSession` หนึ่ง instance ต่อการสนทนาเพื่อคงพรอมต์ไทยบรรทัดเดียวและแก้ไขข้อความในเทอร์มินัล ส่ง `str` ที่พรอมต์คืนให้ `process_text()` โดยตรง `/reset` วาดหน้าจอใหม่ `/trace` แสดง `ascii()` ของ Raw Input, code points, จำนวนและพาธตามคำสั่ง ใช้ `InMemoryHistory` สำหรับประวัติระหว่างรัน
- **การติดตั้งจริง** บน macOS 27.2.1 arm64 / CPython 3.14.8 สร้าง `.venv` ใหม่ด้วย `python3 -B -m venv .venv` และติดตั้งด้วย `.venv/bin/python3 -B -m pip install --no-compile -r requirements-chat.txt` จาก PyPI สำเร็จ (Exit `0`) `pip 26.2.1` รายงาน `pip check` เป็น `No broken requirements found.` (Exit `0`) เลือก `prompt_toolkit 3.0.53` (BSD-3-Clause) ซึ่งประกาศ Python 3.14 และระบุ `wcwidth>=0.1.4` เป็น Runtime Dependency เดียว `wcwidth 0.9.5` (MIT) ไม่มี Dependency ต่อ Pin ทั้งสองเวอร์ชัน ไฟล์ wheel อาจต่างตามแพลตฟอร์มและ requirements ใช้ version pins โดยไม่มี artifact hashes [prompt_toolkit](https://pypi.org/project/prompt-toolkit/3.0.53/) · [Release Notes](https://github.com/prompt-toolkit/python-prompt-toolkit/releases/tag/3.0.53) · [wcwidth](https://pypi.org/project/wcwidth/0.9.5/)
- **Unit tests** `python3 -B -m unittest -v tests.test_run_chat` บนโค้ดเดิมได้ RED 5 methods (1 failure, 5 errors รวม subtests, Exit `1`) จากจุดเรียก CLI loop ที่ยังไม่มีและการแจ้ง Dependency ที่ยังขาด ก่อน Implement ตรวจ Expected Rule ID ให้ตรงกฎ `greeting.direct` จาก Runtime เดิม หลัง Implement ผ่าน 5/5 (Exit `0`) ใช้พรอมต์จำลองและ Engine จริงเพื่อตรวจ Raw, คำสั่ง, Validation และผลแสดงผล
- **รันโปรแกรมจริง** `python3 -B run_chat.py` ผ่าน macOS PTY สาม session (Exit `0` ทั้งสาม) ตรวจสี Banner/พรอมต์ การพิมพ์และลบข้อความไทยกลางบรรทัด การวางข้อความมี NBSP, Raw แบบ escaped, Input Error, ข้อความว่าง, `/help`, `/debug`, `/trace`, `/reset`, `/exit`, `Ctrl+C`, `Ctrl+D` และตรวจรายการไฟล์ใน Checkout คงเดิมหลังสนทนา ครั้งแรกตัวตรวจสีเจอ `NO_COLOR=1` ครั้งที่สองตัวอ่าน PTY พบพรอมต์จากการวาดซ้ำก่อนผลคำสั่ง ทั้งสอง Exit `1` แก้สภาพแวดล้อมและตัวอ่านทดสอบแล้วผ่าน โปรแกรมจริงใน Python ที่ไม่มี `prompt_toolkit` คืน Exit `1` พร้อมคำสั่งติดตั้ง และใน Virtual Environment เมื่อไม่มีเทอร์มินัลโต้ตอบคืน Exit `1` พร้อมคำแนะนำ
- **Quality Gate** `python3 -B -m scripts.run_tests` ผ่าน 179/179 ทั้งใน Python ที่ไม่มี `prompt_toolkit` และใน `.venv` โดยใช้ checkout fixture สำหรับข้อมูล Git ของ Development Runner Tests รอบตรวจซ้ำเจอ cache ใน `thai_ai/` อีกครั้งและได้ 8 failures, 2 errors (Exit `1`) พร้อมข้อความ Source Integrity เดิม ยังไม่ทราบว่า process ใดสร้าง cache รันด้วย `PYTHONPYCACHEPREFIX` หรือ `-X pycache_prefix` ชี้พาธว่างแล้วผ่าน 179/179 ทั้งสองสภาพแวดล้อม (Exit `0`, Failure 0, Error 0, Skip 0) โดยเก็บ cache ที่พบไว้
- **ตรวจไฟล์** Python syntax ผ่าน 43 ไฟล์ ตรวจ UTF-8 และ trailing whitespace ของส่วนที่แก้ผ่าน SHA-256 ของไฟล์คุ้มครอง 66 ไฟล์และ H-001 ถึง H-058 ตรงเดิม ตรวจ `.gitignore` พบกฎสำหรับ `.venv/`, Python cache และไฟล์ local secrets อยู่แล้ว
- **ไฟล์** แก้ `run_chat.py`, `README.md`, `AGENTS.md`, `DESIGN.md` เพิ่ม `requirements-chat.txt`, `tests/test_run_chat.py`
- **ข้อจำกัดและงานถัดไป** Linux และ Windows PowerShell `NOT_TESTED` ผล macOS เป็น PTY และยังขึ้นกับการแสดงผลของแอปเทอร์มินัล Manual Review ของ TASK-012 ยัง Pending ให้ Owner ตรวจงาน R1 แล้วเสนอทดสอบการติดตั้งและการแก้ข้อความไทยบน Linux กับ Windows ใน R2 เพื่อเก็บหลักฐานก่อนตัดสินใจเรื่อง CLI CI

### H-060 — `feat/v0.1-interactive-terminal-chat` / TASK-016-R2

- วันที่ 2026-11-30 · `FEEDBACK_COLLECTION_READY_FOR_OWNER_REVIEW` · Local Gate ผ่านในสำเนา source ที่ไม่มี cache · Commit/Push รอ Owner Review · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐาน
- ปรับ ASCII Art และหัวโปรแกรม `THAI-ANTI-SCAM-AI` รักษาสีและพรอมต์บรรทัดเดียว ใช้ completion ใกล้เคอร์เซอร์สำหรับคำสั่ง `/` และเพิ่มคำแนะนำ Activate `.venv` ตามที่ Owner พบว่า Python ภายนอกไม่มี `prompt_toolkit`
- `/report` เลือกได้จาก 10 คู่ล่าสุดที่ข้อความและคำตอบอยู่ในขอบเขต 2,048 และ 4,096 code points ตามลำดับ ใช้ชุดเดียวกับปุ่มลูกศรขึ้น เลือกหมวดและระบุเจตนาหรือความคิดเห็นได้ต่อคู่ ผู้ทดลองตรวจ JSON แล้วตอบ `yes` เพื่อสร้างไฟล์ใหม่แบบ exclusive ใน `feedback/` การยกเลิกและออกจากแชตจะไม่สร้างรายงาน
- Schema v1 บันทึก Raw Input เดิมและ Intent, Response, Rule ID จาก Engine รายงานระบุ Engine V0.1, SHA-256 จาก source บนดิสก์ขณะสร้างตัวอย่าง และ `commit: null` สำหรับ Commit ที่ไม่ทราบ ทีมวิจัยเก็บรายงานดิบภายนอก Repository และทบทวนก่อนใช้ปรับกฎ ผลสมัครใจใช้ศึกษาเคสและไม่นับเป็น Accuracy หรือ Held-out [Feedback JSON Schema v1](docs/feedback-schema-v1.json) · [คู่มือส่ง Feedback](README.md#ส่ง-feedback-โดยสมัครใจ)
- `python3 -B -m unittest -v tests.test_run_chat` บน CLI เดิมได้ RED 12 methods (2 failures, 7 errors, Exit `1`) จาก Banner/คำแนะนำเดิมและจุดเรียกที่ยังไม่มี หลัง Implement และเพิ่มการตรวจลบไฟล์บางส่วนเมื่อเขียนพลาดได้ 13/13 (Exit `0`) พรอมต์จำลองและ Engine จริงตรวจการเลือกคู่, Unicode, Consent, การยกเลิก, ชื่อไฟล์ใหม่, I/O Error และการออกตามปกติ
- **macOS 27.2.1 arm64 / CPython 3.14.8** ใช้ `.venv` เดิม (`prompt_toolkit 3.0.53`, `wcwidth 0.9.5`, `pip check` Exit `0`) ทั้ง `python3 -B run_chat.py` และ `python3 -B -m run_chat` ผ่าน PTY (Exit `0`) ตรวจเมนู `/` และ Tab, การแก้ไขและวางภาษาไทย, การเรียกข้อความด้วยปุ่มขึ้น, การยกเลิกก่อนบันทึก และไฟล์จากสองคู่ที่เลือก ครั้งแรก PTY ไม่แสดงเมนูเมื่อไม่มี CPR และไม่จองพื้นที่ (Exit `1`) หลังจองพื้นที่เฉพาะตอนเติมคำสั่งตรวจซ้ำผ่าน Python ภายนอก `.venv` คืน Exit `1` พร้อมคำสั่ง Activate และติดตั้ง
- **Quality Gate** `python3 -B -m scripts.run_tests` พร้อม checkout fixture ใน Checkout เดิมเจอ `Cached bytecode prevents source verification: thai_ai` (187 tests, 8 failures, 2 errors, Exit `1`) ทดสอบซ้ำในสำเนาที่ตรวจ SHA-256 ตรงกัน 74 ไฟล์และไม่มี bytecode ได้ 187/187 ทั้ง Python ที่ไม่มี `prompt_toolkit` และใน `.venv` (Exit `0`, Failure 0, Error 0, Skip 0) เก็บ cache 13 ไฟล์เดิมไว้โดยค่า SHA-256 ตรงเดิมและใช้ Cache Path ค่าเริ่มต้นทุกครั้ง
- **ไฟล์** แก้ `.gitignore`, `README.md`, `DESIGN.md`, `run_chat.py`, `tests/test_run_chat.py` เพิ่ม `terminal_feedback.py` และ `docs/feedback-schema-v1.json`
- **ข้อจำกัดและงานถัดไป** ระบบให้ผู้ทดลองคัดข้อมูลระบุตัวตนเอง Linux และ Windows PowerShell `NOT_TESTED` ผล macOS มาจาก PTY Manual Review ของ TASK-012 ยัง Pending ให้ Owner ตรวจตัวอย่างส่งออกและจัดเก็บ cache นอก Checkout ด้วยตนเองก่อนตรวจ Gate ใน Checkout เดิม เสนอทดสอบ Terminal บน Linux และ Windows ก่อนพิจารณา CLI CI

### H-061 — `feat/v0.1-interactive-terminal-chat` / TASK-016-R2.1

- วันที่ 2026-11-30 · `TERMINAL_UX_REFINEMENT_READY_FOR_OWNER_REVIEW` · Full Suite Gate `NEEDS_REVISION` · Remote CI และ Merge รอหลักฐาน
- **Owner Review** Owner ทดลองบน macOS และยืนยันว่าสนทนาและส่งออกได้ตามต้องการ รายงาน `report-q1sxybq9.json` มี 4 turns พร้อม Actual Intent, Actual Response, Rule ID, Feedback Category, Source SHA-256 และ Consent ตามที่ Owner แจ้ง Owner ขอเปลี่ยน Banner และย่อขั้นตอนยืนยัน
- สร้าง ASCII Art แบบเส้น 4 บรรทัดสำหรับ `THAI-ANTI-SCAM-AI` โดยคงสี Cyan และ V0.1 หลัง Preview ตอบ `y/Y` เพื่อบันทึก หรือ `n/N` เพื่อยกเลิก ค่าเปล่าหรือค่าอื่นจะถามใหม่ เอกสารระบุการใช้ `/cancel`, `Ctrl+C` และ `Ctrl+D` ตามเดิม
- **ผลทดสอบ** ก่อนแก้ 3 tests เจาะจงได้ 2 failures (Exit `1`) จาก Banner และ Consent เดิม หลังแก้ `python3 -B -m unittest -v tests.test_run_chat` ผ่าน 16/16 และ `python3 -B -m unittest tests.test_engine tests.test_run_chat` ผ่าน 28/28 (Exit `0` ทั้งคู่) บน macOS 27.2.1 arm64 / Python 3.14.8 การทดสอบ PTY เจาะจงผ่าน (Exit `0`) หลังแก้ตัวอ่านที่จับข้อความข้าม ANSI ไม่ได้ในครั้งแรก ตรวจสี Banner, Preview, การถามซ้ำ, ยกเลิกด้วย `N`, ยืนยันด้วย `Y` และกลับไปสนทนา
- **Full Suite** `python3 -B -m scripts.run_tests` พร้อม checkout fixture ได้ `Ran 185 tests`, `FAILED (failures=7, errors=37)`, Exit `1` ใน Checkout เดิมและสำเนา source ที่ตรวจ SHA-256 ตรงกัน 72 ไฟล์ทั้งสองสภาพแวดล้อม พบ `FileNotFoundError` สำหรับ `datasets/development/v0.1.json` ซึ่งหายก่อนเริ่มแก้ สำเนาทดสอบไม่มี bytecode และ cache เดิม 13 ไฟล์มี SHA-256 ตรงเดิม
- แก้ `run_chat.py`, `terminal_feedback.py`, `tests/test_run_chat.py`, `README.md`, `DESIGN.md` ตรวจ Markdown trailing whitespace ในส่วนที่แก้แล้ว งานถัดไปให้ Owner ตรวจ Banner และ Consent พร้อมคืน Development Set เดิมเพื่อรัน Full Suite ก่อน Commit/Push ผล Linux และ Windows `NOT_TESTED` ในรอบนี้ และ Manual Review ของ TASK-012 ยัง Pending

### H-062 — `feat/v0.1-interactive-terminal-chat` / TASK-016-R2.2

- วันที่ 2026-11-30 · `FIGLET_SLANT_BANNER_READY_FOR_OWNER_REVIEW` · Full Suite ใน Checkout เดิม `NEEDS_REVISION` · Remote CI และ Merge รอหลักฐาน
- **Owner Review** Owner ไม่อนุมัติ Banner R2.1 เพราะเป็นเส้นบางและทรงตรง จึงใช้ `THAI-ANTI-SCAM-AI` จาก `slant.flf` ตามสเปก เพื่อให้ตัวอักษรเอียงและมีโครงชัด เก็บ ASCII ที่สร้างได้เป็น raw string แสดงภาพเต็มสีขาว 5 บรรทัดที่ความกว้างตั้งแต่ 100 คอลัมน์ ที่แคบกว่าแสดงชื่อและเวอร์ชันบรรทัดเดิมพร้อมเมนู
- **ที่มาและสิทธิ์** Slant โดย Glenn Chappell (1993) ใช้ไฟล์ทางการ SHA-256 `0a1f6ebfa9b0a1658107765d5273f537e2a626c79a6fb431e1ca1e5330a74f2a` ส่วนหัวระบุการปรับ metadata โดย Paul Burton (1996) และอนุญาตให้แก้ฟอนต์หากระบุผู้แก้ใน comment ใช้ Python Standard Library สำหรับสร้างผลด้วยกฎ horizontal smushing ของฟอนต์ ตรวจด้วยสองวิธีคำนวณระยะซ้อนและเทียบตัวอย่าง `ABCDEFG` ทางการ หลังแก้ตัวอ่านที่เลือก HTML block ผิด ตัดช่องว่างท้ายบรรทัดและแถวว่างของผลลัพธ์ เก็บเฉพาะภาพที่สร้างได้และ attribution ตัวโปรแกรม FIGlet ต้นทางใช้ BSD 3-Clause [ตัวอย่าง Slant](https://www.figlet.org/cgi-bin/fontdb_example.cgi?font=slant.flf) · [ไฟล์ฟอนต์และเงื่อนไข](https://www.figlet.org/fonts/slant.flf) · [FIGlet License](https://raw.githubusercontent.com/cmatsuoka/figlet/master/LICENSE)
- **Development Dataset Integrity** หลัง Owner คืนไฟล์ที่หายใน H-061 ตรวจ `datasets/development/v0.1.json` ด้วย `python3 -B -` ได้ SHA-256 `dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed` และ 32 ตัวอย่าง ตรงค่าที่กำหนด (Exit `0`)
- **ผลทดสอบ** Banner tests ก่อนแก้ได้ 2 errors เพราะยังไม่มีพารามิเตอร์ความกว้าง (Exit `1`) หลังแก้ `python3 -B -m unittest -v tests.test_run_chat` ผ่าน 17/17 รวม Consent (Exit `0`) บน macOS 27.2.1 arm64 / Python 3.14.8 PTY ที่ 100 คอลัมน์แสดงภาพครบ ที่ 99 และ 80 คอลัมน์แสดงชื่อและเวอร์ชัน (Exit `0` ทั้งสาม) ตัวตรวจ PTY ครั้งแรกคาด ANSI `37` แต่ `ansiwhite` ส่ง `97` จึงแก้ตัวตรวจแล้วรันซ้ำ
- **Full Suite** `python3 -B -m scripts.run_tests` พร้อม checkout fixture ได้ 191 tests, 8 failures, 2 errors (Exit `1`) ใน Checkout เดิม โดย Source Integrity พบ `Cached bytecode prevents source verification: thai_ai` สำเนาที่ไม่มี cache ตรวจ SHA-256 ตรงกัน 73 ไฟล์ ผ่าน 191/191 ทั้ง Python ภายนอก `.venv` และใน `.venv` (Exit `0`, Failure 0, Error 0, Skip 0) ใช้ Cache Path ค่าเริ่มต้นและตรวจ SHA-256 ของ cache เดิม 13 ไฟล์ตรงเดิม
- แก้ `run_chat.py`, `tests/test_run_chat.py` และ `DESIGN.md` ตรวจ Markdown trailing whitespace ในส่วนที่แก้ผ่าน งานถัดไปให้ Owner ตรวจรูปทรง Banner และจัดเก็บ cache เดิมก่อนรัน Full Suite ใน Checkout จริงเพื่อปิด Quality Gate

### H-063 — `feat/v0.1-interactive-terminal-chat` / TASK-016-R3

- วันที่ 2026-11-30 · `CROSS_PLATFORM_FEASIBILITY_RESEARCH_READY_FOR_REVIEW` · Remote CI และ Merge รอหลักฐานจาก Owner
- **Owner Quality Gate** Owner ยืนยันว่า Terminal Chat กับ Feedback ใช้ได้ตามขอบเขตทดลองและอนุมัติ Banner FIGlet Slant สีขาว Development Dataset ตรง SHA-256 เดิม Full Suite ใน Checkout จริงผ่าน 191/191 ใน 1.051 วินาทีหลังย้าย bytecode cache ออกนอก Repository และ Owner ระบุ Base HEAD เป็น Merge Commit `9914525` ผลนี้ปิดปัญหา cache ในการรันที่รายงานต่อจาก H-062
- **ผลศึกษา** ตรวจเส้นทางจริงจาก Rule Registry ถึง Result/Evidence แยก Core ออกจาก CLI, Feedback และ Evaluator เปรียบเทียบ Python Embedded, Rust, C++, Kotlin/JVM หรือ Java และ Kotlin Multiplatform บนหกแพลตฟอร์ม จุดที่ต้องพิสูจน์คือ Unicode เวอร์ชันและการตรวจ Raw, regex fullmatch และพิกัดหลักฐานหลัง NFC, packaging ตาม ABI และสิทธิ์รับข้อมูลของแอป [Feasibility Research และแผน PoC](docs/cross-platform-feasibility.md)
- **หลักฐานในเครื่อง** `python3 -B -` บน CPython 3.14.8 / macOS 27.2.1 arm64 ยืนยัน UCD 16.0.0, Regression ตัวอย่าง 24/24 และ Development Set 32 ตัวอย่างพร้อม SHA-256 เดิม (Exit `0`) ตรวจเอกสารและ SHA-256 ของไฟล์เดิมในขอบเขตแล้ว Runtime และ Tests ตรงเดิม จึงใช้ข้อยกเว้นงานเอกสารของ TASK-016-R3 สำหรับ Full Suite ผลนี้เป็น Feasibility Research โดยผลทดสอบ Native และ Benchmark ยังรอ PoC
- **ไฟล์** เพิ่ม `docs/cross-platform-feasibility.md` และอัปเดต `DESIGN.md` ขั้นถัดไปให้ Owner ทบทวนแล้วอนุมัติขอบเขต PoC และอุปกรณ์ ใช้ความเทียบเท่าด้านพฤติกรรมเป็น Mandatory Gate ก่อนเปรียบเทียบประสิทธิภาพ ภาษาสำหรับ Production, Production Input Length, Regex Budget และ Manual Review ของ TASK-012 ยัง Pending

### H-064 — `feat/v0.1-interactive-terminal-chat` / TASK-016-R4

- วันที่ 2026-11-30 · `READY_FOR_OWNER_FINAL_GATE` · Owner จะรัน Final Quality Gate ใน Checkout จริงก่อน Commit · Remote CI และ Merge รอหลักฐาน
- **หลักฐานที่ใช้อ้างอิง** Owner ระบุ Base HEAD `9914525` อนุมัติ Banner FIGlet Slant สีขาว และทดลอง Terminal Chat กับ Feedback Export บน macOS ผล Full Suite จาก Checkout จริง **191/191 ใน 1.051 วินาที** ตาม H-063 และ R3 ตรวจ Regression ตัวอย่างผ่าน 24/24 R4 ใช้ผล Full Suite ของ Owner ตามข้อยกเว้นงานเอกสาร
- **Documentation Consistency** ตรวจ Markdown 16 ไฟล์ เทียบ README กับ Engine, CLI, Schema v1, dependency pins และหลักฐานประเมิน คงรายงาน TASK-012 ที่มีผล Intent และ Contract อัตโนมัติ 32/32 โดย Manual Review Pending 32/32 คง Regression Specification ฐาน R6 ตาม SHA-256 ของตัวประเมิน และชี้แจง path `format_only` ในเอกสารปัจจุบัน เพิ่ม Closing Gate ใน AGENTS.md และบันทึก Roadmap หลัง TASK-016 เป็นข้อเสนอ
- **Markdown Integrity** พบ U+27E7 ทั้ง 216 ตำแหน่งในไฟล์ต้นฉบับ `docs/cross-platform-feasibility.md` แก้เฉพาะตัวปิด inline code และเปลี่ยนช่องว่างท้ายบรรทัดเดิมสองบรรทัดใน §4 เป็น backslash ตรวจ UTF-8, fences, inline code, tables, Mermaid แบบ static, relative links/anchors และ trailing whitespace ผ่านด้วย `python3 -B -` (Exit `0`)
- **ตรวจคู่มือและ Runtime** เปิด `python3 -B run_chat.py` และ `python3 -B -m run_chat` จาก `.venv` บน macOS 27.2.1 arm64 / CPython 3.14.8 ผ่าน PTY 2/2 รวม `/help` และ `/exit` (Exit `0`) รันตัวอย่าง Engine ใน README และตรวจ `bash -n` กับ 3 บล็อกผ่าน ส่วน PowerShell ตรวจเฉพาะข้อความคำสั่ง ระบบ Python ที่ขาด `prompt_toolkit` ให้ข้อความตามคู่มือ (Exit `1` ตามคาด) ตรวจ `pip check` ผ่าน (Exit `0`) ตัวตรวจ metadata ผ่านด้วย pins 3.0.53 กับ 0.9.5 หลังแก้ข้อคาดหมายเดิมให้ตรงกับ constraint `wcwidth>=0.1.4` การทดสอบ `tests.test_foundation.FoundationTests.test_project_documents_are_readable_as_utf8` ผ่าน 1/1 (Exit `0`)
- **Integrity** เทียบ SHA-256 ก่อนและหลังด้วย `python3 -B -` (Exit `0`) Runtime 15 ไฟล์ Tests 22 ไฟล์ เครื่องมือ 7 ไฟล์ Datasets 6 ไฟล์ Reports 5 ไฟล์ และ Feedback Schema ตรงเดิม ประวัติ H-001–H-063 ตรงเดิม Development Set มี 32 ID ไม่ซ้ำ SHA-256 `dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed`
- **ไฟล์ R4** `README.md`, `DESIGN.md`, `AGENTS.md`, `docs/cross-platform-feasibility.md`, `docs/v0.1-behavior.md`, `docs/v0.1-candidate-resolver-analysis.md`, `docs/v0.1-development-evaluation-plan.md` และ `docs/v0.1-thai-language-analysis.md`
- **Selective Staging R1–R4 จาก H-059–H-064** รวม 14 ไฟล์ ได้แก่ไฟล์ R4 ทั้ง 8 ไฟล์ รวมกับ `.gitignore`, `requirements-chat.txt`, `run_chat.py`, `terminal_feedback.py`, `docs/feedback-schema-v1.json` และ `tests/test_run_chat.py`
- **งานถัดไป** หลัง Owner Final Gate เสนอ PyBot Capability Gap Analysis เพื่อกำหนดขอบเขต Thai NLU และ in-memory Session ตามหลักฐาน Windows และ Linux Terminal Chat ยัง `NOT_TESTED` Native PoC, Benchmark และภาษาสำหรับ Production ยังรอการตัดสินใจและการทดลอง

### H-065 — `research/pybot-capability-gap` / TASK-017-R1

- 2026-12-01 · `PYBOT_CAPABILITY_GAP_RESEARCH_READY_FOR_REVIEW` · ขอบเขตเอกสารและ Static Analysis
- Owner ยืนยัน TASK-016 ผ่าน Remote CI และ Merge แล้วที่ commit `74d0a516e163f46a5df110a7ee41d8a4a7f44703` พร้อม Full Suite ก่อน Merge **191/191 ใน 1.095 วินาที** หลักฐานนี้แยกจากผลที่บันทึกใน H-063–H-064 ส่วน TASK-017-R1 รอ Owner Review และหลักฐาน CI / Merge ของงานนี้
- ตรวจ public source ของ PyBot ที่ `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ตาม TASK-001 พบการจำ fact และ count การอ่าน context และคำนวณจากข้อมูลเดิมเฉพาะรูปแบบ ข้อสังเกตเรื่องขนมของ Owner ยังไม่ยืนยันด้วยซอร์สหรือผลรัน เสนอให้ตกลง Thai NLU, Entity/reference และ multi-turn behavior ก่อนทดลอง Session API แบบ in-memory และคณิตศาสตร์แบบจำกัด Python ยังเป็น Reference Implementation
- ไฟล์ส่งตรวจ `docs/pybot-capability-gap-analysis.md`, `README.md` และ `DESIGN.md` คู่มือยังระบุ Linux และ Windows Terminal Chat เป็น `NOT_TESTED` และคง TASK-012 Manual Review ที่ Pending 32/32 รายการ
- `python3 -B -m unittest -q tests.test_dataset tests.test_regression_spec` ผ่าน **29/29** ใน 0.296 วินาที, Failure 0, Error 0, Skip 0, Exit `0` ใช้ Baseline ของ Owner ตามข้อยกเว้น TASK-017-R1 สำหรับ Full Suite
- ตรวจ SHA-256 ก่อนและหลังด้วยสคริปต์ Python 3.14.8 ที่รันด้วย `-B` (Exit `0`) สร้าง manifest ต่อกลุ่มด้วยบรรทัด `SHA-256 ของไฟล์ + ช่องว่างสองตัว + พาธ POSIX จาก Root + LF` เรียงตามพาธแล้ว hash UTF-8 ทั้งชุด
  - Runtime และเครื่องมือ 23 ไฟล์ใน `thai_ai/`, `scripts/`, `run_chat.py`, `terminal_feedback.py` และ `requirements-chat.txt` ตรงเดิมที่ `48a849bde50331a117cd2a7a3c6fe5623888b4db6cbeabbf81a984f531a10997`
  - Tests 22 ไฟล์ตรงเดิมที่ `9195eede5e94f76cc6ead6603daa2f90125e028a28052dd53cdf25bcbab4c9a2` ทั้งสองกลุ่มนับเฉพาะ source/config และข้าม bytecode cache
  - Datasets 6 ไฟล์ตรงเดิมที่ `d95eba6852d4008dca2d5f696a54b2bab4fa9d43aeea662a064add0051dfe0ec` อ่าน JSON แบบ strict ผ่าน 6/6 และ hash ของ inputs ที่ Official Evaluator ตรึงไว้ผ่าน 6/6
- ตรวจเอกสารแบบ static (Exit `0`) UTF-8 และ fences 17 ไฟล์ ลิงก์ relative รวม anchors 321 รายการ และไฟล์หรือช่วงบรรทัดอ้างอิงซอร์ส PyBot ใน archive 40 รายการ H-001–H-064 ตรง byte-for-byte ตรวจคู่มือเทียบ CLI และ pins ตรวจ `bash -n` ผ่าน 3/3 และรันตัวอย่าง Python ใน README ผ่านทั้งสอง assertions (Exit `0`)
- งานถัดไปที่เสนอคือ Owner Review กรณีศึกษาไทยและกติกาอัปเดต State ใน [รายงาน](docs/pybot-capability-gap-analysis.md) เพื่อกำหนดขอบเขตและ Expected Results ก่อนเริ่มงานถัดไป

### H-066 — `research/pybot-capability-gap` / TASK-017-R2

- 2026-12-01 · `MULTI_TURN_BEHAVIOR_DESIGN_READY_FOR_OWNER_REVIEW` · งานวิจัยและออกแบบพฤติกรรม
- ใช้ข้อค้นพบแบบ static จาก R1 ประกอบการออกแบบกรณี A–K ตามภาษาไทยและข้อจำกัดด้าน State กรณีขนมของ PyBot ยังเป็น Owner Observation ข้อเสนอขั้นต่ำคือจำชื่อผู้ใช้หนึ่งค่าต่อ Session ใน RAM ผ่าน API แยก ส่วนการคำนวณที่ยังไม่ยืนยันเหตุการณ์เสนอให้คง State และส่งทางเลือกคำตอบให้ Owner ตัดสิน [Thai Multi-turn Behavioral Design](docs/v0.1-multi-turn-behavior-design.md)
- ไฟล์ส่งตรวจ `docs/v0.1-multi-turn-behavior-design.md`, `DESIGN.md` และ `README.md` Manual Review TASK-012 ยัง Pending 32/32 ส่วน Linux และ Windows Terminal Chat ยัง `NOT_TESTED`
- ใช้ Full Suite 191/191 จาก Owner Gate ของ TASK-016 ตามข้อยกเว้น TASK-017-R2 ผล Targeted Tests 29/29 เป็นของ R1 ตาม H-065 รอบ R2 ใช้ `python3 -B -` (Exit `0`) ตรวจ SHA-256 แบบ manifest ตาม H-065 ตรงเดิมทั้ง Runtime/เครื่องมือ 23 ไฟล์ Tests 22 ไฟล์ และ Datasets 6 ไฟล์ อ่าน JSON แบบ strict ผ่าน 6/6 และ H-001–H-065 คงเดิมทุกไบต์
- Documentation Consistency ตรวจ UTF-8 และ fences 18 ไฟล์ ลิงก์ relative และ anchors 333 รายการ พร้อมตาราง State A–K ตรวจคำสั่ง Bash ใน README ด้วย `bash -n` ผ่าน 3/3 และรันตัวอย่าง Python ผ่านทั้งสอง assertions (Exit `0`)
- งานถัดไปที่เสนอให้ Owner อนุมัติกรณี Mandatory สัญญา State/API และกติกาเมื่อชื่อใหม่ขัดกับค่าเดิมก่อนเริ่ม Implementation สถานะ Remote CI และ Merge รอหลักฐานจาก Owner

### H-067 — `research/pybot-capability-gap` / TASK-017-R3

- 2026-12-01 · `SESSION_BEHAVIOR_CONTRACT_READY_FOR_FINAL_REVIEW` · เอกสารและการออกแบบพฤติกรรม
- Reviewer เห็นชอบ Stateless Transition API แยกจาก `process_text()` และรายงานว่าไม่พบ U+27E7 ในเอกสาร R1/R2 ใช้ MT-A/B/C/I/J/K เป็นฐาน Mandatory สำหรับชื่อหนึ่งค่าต่อ Session กำหนดการคงชื่อเมื่อ conflict การอ้างแหล่งที่มาของ fact และการตรวจ generation ก่อน commit หลัง Reset [Session Behavioral Contract](docs/v0.1-multi-turn-behavior-design.md#task-017-r3--session-behavioral-contract)
- MT-D ถึง MT-H อยู่ในขั้นสำรวจ MT-E2 ให้ตอบแบบมีเงื่อนไขเมื่อข้อมูลครบและคงยอด ส่วนที่ข้อมูลขาดให้ถามเพิ่ม บันทึกเหตุผลที่ต่างจากข้อเสนอ R1 กรณี B โดยคงรายงาน R1 และค่า Expected Behavior ในบันทึก R2 เดิม
- ไฟล์ส่งตรวจ `docs/v0.1-multi-turn-behavior-design.md`, `DESIGN.md` และ `README.md` Manual Review TASK-012 ยัง Pending 32/32 ส่วน Linux และ Windows Terminal Chat ยัง `NOT_TESTED`
- `python3 -B -m unittest -q tests.test_validation tests.test_normalization tests.test_result tests.test_engine tests.test_dataset tests.test_regression_spec` ผ่าน 55/55 ใน 0.316 วินาที Failure 0, Error 0, Skip 0, Exit `0` Full Suite อ้างอิง Owner Gate ของ TASK-016 ที่ผ่าน 191/191 ใน 1.095 วินาที รอบนี้เว้นคำสั่ง Full Suite เพราะ `tests.test_development_runner` ส่งบางคำสั่งต่อไปยัง Git จริง
- Final Audit ด้วย `python3 -B -` (Exit `0`) ค่า SHA-256 แบบ manifest ตาม H-065 ตรงก่อนและหลังสำหรับ Runtime/เครื่องมือ 23 ไฟล์ Tests 22 ไฟล์ และ Datasets 6 ไฟล์ อ่าน Dataset JSON แบบ strict ผ่าน 6/6 รักษา H-001–H-066, R1, เนื้อหาเดิม R2 และ Behavioral/Regression Specification ตาม hash ก่อนงาน
- ตรวจ Markdown 18 ไฟล์และลิงก์ภายในพร้อม anchors 344 รายการ ตรวจตาราง R3 และตัวอย่าง Unicode span/เพดานชื่อ ไม่พบ U+27E7 หรือ trailing whitespace ในไฟล์ที่แก้ ตรวจ pins, `bash -n` ผ่าน 3/3 และตัวอย่าง Python ใน README ผ่านทั้งสอง assertions รอบแรกสคริปต์ audit ตัดย่อหน้าเกริ่น R2 ออกจากการเทียบ hash จึงได้ Exit `1` แก้ตำแหน่งแบ่งแล้วตรวจซ้ำผ่านโดยไม่แก้ข้อความ R2
- งานถัดไปที่เสนอให้ Owner ตรวจกรอบภาษาและกรณีทดสอบ อนุมัติรายละเอียด API/error และถ้อยคำตอบก่อนเริ่ม Name Memory กำหนด Reset ในระดับ API ก่อน ส่วนการเชื่อม CLI รอขอบเขตแยก Remote CI และ Merge ของ Branch นี้รอหลักฐานจาก Owner

### H-068 — `research/pybot-capability-gap` / TASK-017-R4

- 2026-12-01 · `PYBOT_REPOSITORY_ARCHITECTURE_AUDIT_READY_FOR_REVIEW` · Research and documentation only
- GitHub REST API ระบุ `main` ที่ `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ตรง R1 ค่า SHA-256 ของ archive ตรงเดิม ตรวจ tree/blob 537/537, AST Python 530/530 และอ่าน implementation เฉพาะเส้นทางใน 49 ไฟล์ พบการถามกลับและบอกแหล่งข้อมูลตามขอบเขต การถอนชื่อที่มี State ค้าง และ knowledge cards ตามช่องทาง/ช่วงเหตุการณ์ การทดสอบและ benchmark ของ PyBot เป็นหลักฐานจากซอร์สและรายงาน upstream รอบนี้ไม่ได้รัน [รายงาน R4](docs/pybot-repository-architecture.md)
- เพิ่ม Continuous Reference Research Policy ใน `AGENTS.md` ให้ตรวจเฉพาะ subsystem ที่เกี่ยวข้อง ใช้แหล่งวิชาการประกอบและตรวจด้วย Behavioral Specification ของโครงการ
- ไฟล์ R4 คือ `docs/pybot-repository-architecture.md`, `AGENTS.md`, `DESIGN.md` และ `README.md` รายการสะสม R1–R4 รวม 6 ไฟล์ โดยเพิ่ม `docs/pybot-capability-gap-analysis.md` กับ `docs/v0.1-multi-turn-behavior-design.md` จากรอบก่อน Manual Review TASK-012 ยัง Pending 32/32 และ Linux/Windows Terminal Chat ยัง `NOT_TESTED`
- `python3 -B -m unittest -q tests.test_dataset tests.test_regression_spec` ผ่าน 29/29 ใน 0.305 วินาที, Failure 0, Error 0, Skip 0, Exit `0` ใช้ Baseline Full Suite จาก TASK-016 Owner Gate ตามข้อยกเว้น R4
- Final Audit ด้วย `python3 -B -` (Exit `0`) ค่า SHA-256 แบบ manifest ตาม H-065 ตรงก่อนและหลังสำหรับ Runtime/เครื่องมือ 23 ไฟล์ Tests 22 ไฟล์ และ Datasets 6 ไฟล์ อ่าน JSON แบบ strict ผ่าน 6/6 Development Set มี 32 ID ไม่ซ้ำและแบ่ง 8 Intent ประเภทละ 4 ผล hash ของ R1–R3, V0.1 specifications และประวัติ H-001–H-067 ตรงเดิม
- ตรวจ Markdown 19 ไฟล์ ลิงก์ภายในและ anchors 375 รายการ และเป้าหมายพาธ/บรรทัดของซอร์ส pinned 63 รายการ ตรวจรายชื่อโมดูล 109/109 และ coverage paths 49 รายการ ตรวจ `bash -n` ผ่าน 3/3 กับตัวอย่าง Python ใน README ผ่านทั้งสอง assertions (Exit `0`)
- งานถัดไปให้ Owner ตรวจ audit และ Final Review ของ Name Memory ใน R3 ก่อนเปิด Implementation แนวทดลองเพิ่มเติมยังเป็นข้อเสนอ Remote CI และ Merge ของ Branch รอหลักฐานจาก Owner

### H-069 — `research/pybot-capability-gap` / TASK-017-R5

- 2026-12-01 · `ADAPTIVE_BANNER_READY_FOR_OWNER_FINAL_GATE` · Owner อนุมัติรูปทรงเดิมและอนุญาตให้ปรับสีใน CLI เป็นข้อยกเว้นของ TASK-017
- `run_chat.banner()` ส่ง FIGlet Slant ด้วย style ว่าง และส่งชื่อกับเวอร์ชันด้วย style `bold` ผ่าน `print_formatted_text` ของ prompt_toolkit 3.0.53 ทั้งแบบเต็มและแบบย่อจึงใช้ default foreground ของ Theme การ reset attributes ของ renderer จำกัดสไตล์ไว้ที่การพิมพ์แต่ละครั้ง ASCII Art ตรงเดิมทุกไบต์รวม newline ที่ขอบ รูปแบบแสดงผลและเกณฑ์ 100 คอลัมน์คงเดิม
- Test-first ก่อนแก้ CLI ใช้ `python3 -B -m unittest -v` กับ Banner tests สอง methods ได้ 3 failures รวม subtests ที่ความกว้าง 99 และ 80 เพราะ style เดิมเป็น `ansiwhite` (Exit `1`) หลังแก้ `python3 -B -m unittest -v tests.test_run_chat` ผ่าน **17/17** ใน 0.029 วินาที, Failure 0, Error 0, Skip 0, Exit `0` รวม `/reset`, Consent `y/n` และ Feedback Export ด้วยข้อมูลสมมติ
- `.venv/bin/python -B -` เปิด `run_chat.py` และ `-m run_chat` ผ่าน PTY บน macOS 27.2.1 arm64 / CPython 3.14.8 ตรวจ 100, 99 และ 80 คอลัมน์พร้อม `/reset` และ `/exit` ผ่าน 3/3 subprocess Exit `0` ตรวจ default foreground และไม่มีสีพื้นหลังที่กำหนดสำหรับ Banner ชื่อและเวอร์ชันยังหนา พรอมต์สีเขียว ป้ายคำตอบสีฟ้า และข้อความคำตอบเป็นสีเริ่มต้น ไม่มี OSC background query ผลนี้ตรวจ ANSI ยังไม่ใช่การยืนยันสีที่มองเห็นบน Dark/Light/Custom Theme Linux และ Windows Terminal Chat ยัง `NOT_TESTED`
- เปลี่ยน `run_chat.py`, `tests/test_run_chat.py`, `README.md` และ `DESIGN.md` ใน R5 ไฟล์สะสม R1–R5 รวม **8 ไฟล์** โดยอีกสี่ไฟล์คือ `AGENTS.md`, `docs/pybot-capability-gap-analysis.md`, `docs/v0.1-multi-turn-behavior-design.md` และ `docs/pybot-repository-architecture.md`
- Documentation Consistency ด้วย `python3 -B -` (Exit `0`) ตรวจ UTF-8, Markdown fences, trailing whitespace และลิงก์ภายในพร้อม anchors 376 รายการใน Markdown 19 ไฟล์ เทียบคู่มือกับ CLI และ dependency pins ตรวจ `bash -n` ผ่าน 3/3 ตัวอย่าง Python ผ่านทั้งสอง assertions และ `.venv/bin/python -B -m pip check` ผ่าน (Exit `0`) Manual Review TASK-012 ยัง Pending 32/32 ส่วน Cross-platform ยังคงอยู่ในขั้น Feasibility
- SHA-256 ก่อนและหลังตรงสำหรับ Core, เครื่องมือ, Feedback และ pins 22 ไฟล์, Tests นอก `test_run_chat.py` 21 ไฟล์ และ Datasets 6 ไฟล์ ข้อมูล JSON อ่านแบบ strict ผ่าน 6/6 Development Set ยังมี 32 ID ไม่ซ้ำ Hash ของ Feedback Schema, Regression/Behavioral Specification, R1–R4, AGENTS.md และ H-001–H-068 ตรงเดิม
- งานถัดไปให้ Owner ตรวจสีบน Terminal จริงและรัน `python3 -B -m scripts.run_tests` ใน Checkout ก่อน Commit เพราะ Full Suite เรียก Git ทางอ้อม Remote CI และ Merge รอหลักฐานจาก Owner ส่วน Name Memory ยังรออนุมัติกรอบภาษา API, Error Contract และถ้อยคำตอบ

### H-070 — `feat/v0.1-session-memory` / TASK-018-R1

- 2026-12-01 · `THAI_NAME_MEMORY_RESEARCH_READY_FOR_OWNER_REVIEW` · Research and documentation only
- Owner ยืนยัน TASK-017 ผ่าน CI และ Merge ที่ commit `58ae217a73744e529d2c96ba5aea5510bced2fba` พร้อม Full Suite ก่อน Merge **191/191 ใน 2.449 วินาที** ใช้เป็น Baseline ของงานเอกสารรอบนี้ Full Suite เรียก Git ทางอ้อมจึงไม่รันซ้ำตามขอบเขตที่ Owner กำหนด
- ตรวจ Name Memory จาก snapshot PyBot `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ที่ SHA-256 ตรงหลักฐานเดิม PyBot เขียนชื่อก่อน arbitration การรับชื่อสั้นพึ่งตัวบอก pending กับถ้อยคำจากรอบก่อน และการถอนชื่อคงข้อมูลในหลักฐานและประวัติ รอบนี้ศึกษาแบบ static [Thai Name Memory Research](docs/v0.1-name-memory-research.md)
- เสนอให้ใช้ full-span สำหรับกรอบภาษาไทย ตรวจชื่อหลัง NFC และคง State เมื่อค่าขัดแย้งจนกว่าจะได้รับประโยคแก้ไขเต็ม รักษา Stateless Transition API แยกจาก `process_text()` และขอบเขต RAM-only รายละเอียดกรอบภาษา ชุดอักษร คำลงท้าย การถอนชื่อ API, errors, evidence และถ้อยคำเป็นข้อเสนอสำหรับ R2
- `python3 -B -m unittest -q tests.test_dataset tests.test_regression_spec` ผ่าน **29/29** ใน 0.297 วินาที, Failure 0, Error 0, Skip 0, Exit `0` ตรวจ SHA-256 ก่อนและหลังของ Runtime/เครื่องมือ 23 ไฟล์ Tests 22 ไฟล์ และ Development/Regression Datasets 6 ไฟล์ตรงเดิม Development Set คง 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4
- Closing Gate ด้วย `python3 -B -` (Exit `0`) ตรวจ Markdown 20 ไฟล์ ลิงก์ภายใน 400 จุด และช่วงซอร์ส PyBot 42 ช่วงใน 17 ไฟล์ที่ digest ตรง manifest ตัวอย่าง Bash ใน README ผ่านการตรวจ syntax 3/3 และตัวอย่าง Python ผ่านทั้งสอง assertions Manual Review TASK-012 ยัง Pending 32/32, Linux และ Windows Terminal Chat ยัง `NOT_TESTED` ส่วน Cross-platform อยู่ในขั้น Feasibility
- ไฟล์ที่เปลี่ยนคือ `docs/v0.1-name-memory-research.md`, `DESIGN.md` และ `README.md` งานถัดไปให้ Owner ตรวจ Decision Table ใน R2 ก่อนเปิด Implementation ส่วน CI/Merge ของ TASK-018 ยังไม่มีหลักฐาน

### H-071 — `feat/v0.1-session-memory` / TASK-018-R2

- 2026-12-01 · `NAME_MEMORY_CONTRACT_READY_FOR_OWNER_APPROVAL` · Documentation and contract design only
- ใช้หลักฐาน PyBot static จาก H-070 และตรวจจุดที่เกี่ยวกับการอ่านชื่อ provenance การถามกลับ การถอน และ lifecycle เสนอกรอบภาษา รูปชื่อ การคุ้มกันการเขียน และ exact Thai templates ที่รักษา Mandatory MT-A/B/C/I/J/K จาก TASK-017
- [Name Memory Contract](docs/v0.1-name-memory-contract.md) เสนอ `thai_ai.session` รวม `new_session`, `transition` และ `reset_session` พร้อม immutable State/Result/Evidence, validation errors, atomic commit และการกันผลอ่าน/เขียนที่ stale. `process_text()`, `Result` และ 8 Intent เดิมตามสัญญา
- `python3 -B -m unittest -q tests.test_dataset tests.test_regression_spec` ผ่าน **29/29** ใน 0.297 วินาที Failure 0, Error 0, Skip 0, Exit `0` ใช้ Full Suite **191/191** ของ TASK-017 จาก Owner เป็น Baseline ไม่รันชุดที่เรียก Git ทางอ้อม
- Closing Gate ตรวจ SHA-256 ของ Runtime/เครื่องมือ 23 ไฟล์, Tests 22 ไฟล์, Datasets 6 ไฟล์ก่อนและหลังตรงเดิม ตรวจ Development Set 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4 ตรวจ Markdown 21 ไฟล์ ลิงก์ภายใน 412 จุด และพาธ/ช่วง PyBot 12 ช่วงใน 9 ไฟล์ด้วย `python3 -B -` (Exit `0`) ตรวจตัวอย่าง Bash ใน README ผ่าน syntax 3/3 และตัวอย่าง Python ผ่านทั้งสอง assertions. Manual Review TASK-012 ยัง Pending 32/32
- เปลี่ยน `docs/v0.1-name-memory-contract.md`, `DESIGN.md` และ `README.md` รายละเอียดกรอบภาษา ชื่อคร่อม/อักษร Latin, API/errors/evidence, ถ้อยคำ และชุด Expected Results รอ Owner อนุมัติก่อนเริ่ม Test-first ใน R3; CLI และ Feedback History คงพฤติกรรมเดิม ยังไม่มีหลักฐาน CI/Merge ของ TASK-018

### H-072 — `feat/v0.1-session-memory` / TASK-018-R2.1

- 2026-12-01 · `NAME_MEMORY_CONTRACT_REFINED_READY_FOR_TEST_FIRST` · Reviewer เห็นชอบ Stateless Transition API และ Immutable State และรายงานว่าตรวจช่วงหลักฐาน 11 รายการในงานก่อนหน้าตรงสัญญา
- [ร่าง R2.1](docs/v0.1-name-memory-contract.md) กำหนดขอบเขตชื่อคร่อมและ guard คำท้ายแบบจำกัด เปลี่ยน X11/N03b รูปไม่คร่อมเป็น CLARIFY พร้อมคู่รูปคร่อมและ exact Thai templates. C1 คง State แต่ใช้ DELEGATED แทนการตอบรับชื่อเพื่อนเฉพาะ ตรวจ V0.1 ได้ UNKNOWN/no_match และแยกผลสังเกตจาก regression oracle. เก็บ [ร่าง R2 เดิม](docs/v0.1-name-memory-contract-r2-draft.md) ตรงทุกไบต์
- คง `thai_ai.session`, signatures, typed records และ error/evidence ของ R2. Caller ดูแล authorization, ordering, commit และการเผยแพร่คำตอบ API ไม่มี deduplication หรือหลักประกัน exactly-once; R3 ใช้ Caller Test Harness ตรวจ stale โดยไม่สร้าง production Session Manager
- `python3 -B -m unittest -q tests.test_dataset tests.test_regression_spec` ผ่าน **29/29** ใน 0.147 วินาที Failure 0, Error 0, Skip 0, Exit `0`. ใช้ Full Suite 191/191 จาก TASK-017 เป็น Baseline เพราะชุดเต็มเรียก Git ทางอ้อม
- ตรวจ Unicode code-point spans ด้วย `python3 -B -` (Exit `0`) ผ่าน **52 รายการใน R2.1** และ 35 ในร่าง R2 ยืนยันขอบ 63/64/65 และไม่พบ U+27E7. Closing Gate ตรวจ Markdown 22 ไฟล์ ลิงก์ภายใน 428 จุด และ trailing whitespace ในไฟล์ที่ส่งมอบด้วย `python3 -B -` (Exit `0`). SHA-256 ก่อนและหลังของ Runtime/เครื่องมือ 23 ไฟล์ Tests 22 ไฟล์ Datasets 6 ไฟล์ตรงเดิม Development Set 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4. Manual Review TASK-012 ยัง Pending 32/32
- เปลี่ยนเอกสารสัญญาปัจจุบัน เพิ่มสำเนาร่าง R2 และอัปเดต README กับ DESIGN. งานถัดไป Owner อนุมัติผลต่าง X11/N03b, แนว C1, templates และ Expected Results ก่อน R3; Session Memory ยัง Proposed

### H-073 — `feat/v0.1-session-memory` / TASK-018-R3

- 2026-12-01 · `SESSION_STATE_FOUNDATION_READY_FOR_NAME_MEMORY_IMPLEMENTATION` · Owner อนุมัติ R2.1 เป็น oracle ของ R3. เพิ่มนโยบาย Natural Thai AI ใน AGENTS.md และ DESIGN.md เพื่อขยายความครอบคลุมตามหลักฐาน ขอบเขตภาษาในรอบแรกเป็น implementation boundary
- **Test-first RED** ก่อนเพิ่ม Runtime ใช้ `python3 -B -m unittest -q tests.test_session_foundation` และคำสั่งเดียวกันสำหรับ `tests.test_session_name` ได้ 15 และ 11 tests ตามลำดับ Failure 15 และ 11, Error 0, Skip 0, Exit `1` ทั้งคู่ ชุดทดสอบโหลดได้และรายงานว่าขาด public module `thai_ai.session`
- **Foundation GREEN** `thai_ai.session` เพิ่ม immutable nested records, enums/errors, built-in type checks, metadata, canonical name/provenance และ Raw Input validation. `new_session()` และ `reset_session()` คืน snapshot ใหม่. `transition()` ตรวจ request ตามลำดับแล้วแจ้งงาน R4 ด้วย `NotImplementedError` สำหรับ input ที่ valid. Caller Test Harness ใช้ผลจำลองตามสัญญาเพื่อแยก ordering, commit, isolation, reset/close และการไม่เผยแพร่ผล stale. Foundation **15/15** ใน 0.004 วินาที (Exit `0`, Failure 0, Error 0, Skip 0)
- **Name Behavior RED** 11 methods ยังรอ R4 รอบแรกหลังเพิ่ม Foundation พบ 175 failures ที่ขาด Name Transition ระหว่างเพิ่ม X01 แบบไม่ลงท้ายพบ 1 fixture error และ 169 failures จากการขาด implementation แก้เฉพาะฟิลด์ว่างใน test tuple คงผลคาดหวังตาม R2.1 รอบตรวจสุดท้าย `python3 -B -m unittest -q tests.test_session_name` ได้ 11 methods และ 177 failures รวม subtests จาก Name Transition ที่ยังไม่ implement, Error 0, Skip 0, Exit `1`
- **Regression** `python3 -B -m unittest -q` กับโมดูลเดิม 18 โมดูล ยกเว้น `tests.test_development_runner` ผ่าน **179/179** ใน 0.464 วินาที (Exit `0`, Failure 0, Error 0, Skip 0). Full Suite **191/191** จาก TASK-017 เป็น baseline ชุดเต็มปัจจุบันยังมี Name Behavior RED และชุด runner เรียก Git ทางอ้อม รอ R4 และ Owner gate ก่อน Commit
- ใช้ผลอ่าน PyBot จาก TASK-017 และ TASK-018-R1/R2 สำหรับ provenance และการแยก read/write, extraction, transition และ response. Name inspection ใน R3 ตรวจค่าของ fact ใน snapshot แยกจากภาษา เช่นค่าหลายช่วงใน State ผ่าน validation หลังเขียนจากรูปคร่อมได้ คงสัญญาเดิมและไม่เพิ่มตัวจำแนกใน R3
- **Closing Gate** `python3 -B -` (Exit `0`) ตรวจ syntax 3/3, public signatures 3/3, exact templates ใน test fixtures 13/13, Markdown 22 ไฟล์ และลิงก์/anchors 432 จุด ไม่มี trailing whitespace ในไฟล์ที่แก้ ตรวจ SHA-256 ของ Runtime และ Tests เดิม กับ Datasets 6 ไฟล์ตรง baseline และ Development Set ยังมี 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4. Manual Review TASK-012 ยัง Pending 32/32
- ไฟล์ `thai_ai/session.py`, `tests/test_session_foundation.py`, `tests/test_session_name.py`, `AGENTS.md`, `README.md` และ `DESIGN.md`. งานถัดไป R4 เพิ่ม name recognition/transition, exact responses และ output validation ตาม R2.1

### H-074 — `feat/v0.1-session-memory` / TASK-018-R4

- 2026-12-01 · `NAME_MEMORY_IMPLEMENTATION_READY_FOR_EVALUATION` · เพิ่ม Name Memory ตาม [R2.1](docs/v0.1-name-memory-contract.md) แยกการอ่านกรอบภาษา/ชื่อ การตัดสิน fact และการสร้างคำตอบ คง `process_text()`, `Result` และ 8 Intent เดิม
- ทวนหลักฐาน PyBot จาก R1/R2 เพื่อใช้หลักแยก extraction/storage/retrieval/response ในระบบของเรา ตัวอ่านภาษาไม่แตะ State. ผลลัพธ์ตรวจช่วง Matching Text และ provenance ก่อนส่ง Caller ผู้ใช้ชื่อหลายช่วงต้องคร่อมค่าในกรอบเขียนเพื่อแยกชื่อจากข้อความต่อท้าย
- **RED → GREEN** Name Behavior จาก 11 methods, 177 failures รวม subtests (Exit `1`; H-073 และ baseline R4) เป็น **11/11 เดิมผ่าน และเพิ่ม Caller integration 4/4**. Foundation **15/15**, รวม `python3 -B -m unittest -q tests.test_session_foundation tests.test_session_name` **30/30** ใน 0.010 วินาที · Regression เดิม 18 โมดูล **179/179** ใน 0.462 วินาที ทั้งสอง Exit `0`, Failure 0, Error 0, Skip 0. ผลรวมเป็นชุดไม่เรียก Git ส่วน Full Suite ใน Checkout รอ Owner
- **Closing Gate** `python3 -B -` (Exit `0`) ตรวจ span จาก NFC แยกจาก Runtime 52 รายการและตรวจผล Runtime ตรงกัน 104 ครั้งบน State ว่างและ State มีชื่อ รวมขอบ 63/64/65. Python syntax 47/47, Markdown 22 ไฟล์, ลิงก์/anchors 454 จุด และตัวอย่าง Python ใน README ผ่านทั้งสองชุด SHA-256 ของ Datasets คุ้มครอง 6/6 ตรงเดิม Development Set มี 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4. Oracle เดิมและเนื้อหา Name Behavior tests จาก R3 คงเดิม
- เพิ่ม [Development Progress](#development-progress) ตามหลักฐาน Owner และปรับ [Concise Documentation](AGENTS.md#concise-documentation) ให้ลิงก์ถึงข้อมูลเดิมและรักษารายละเอียดจำเป็น ขอบเขต Name Memory รุ่นแรกยังจำกัดกรอบชื่อ ภาษาไทย–Latin และคำกำกวมที่ระบุในสัญญา
- อัปเดต `thai_ai/session.py`, `tests/test_session_name.py`, `AGENTS.md`, `DESIGN.md`, `README.md` และ `docs/v0.1-behavior.md` เฉพาะคำอธิบายขอบเขต API. Manual Review TASK-012 ยัง Pending 32/32. งานถัดไปให้ Owner ตรวจผล Full Suite และประเมิน Name Memory ผ่าน API ก่อนตัดสินใจเรื่อง CLI; Merge ยังรอยืนยัน

### H-075 — `feat/v0.1-session-memory` / TASK-018-R5

- 2026-12-01 · `NAME_MEMORY_EVALUATION_READY_FOR_OWNER_FINAL_GATE` · [ผลประเมิน](docs/v0.1-name-memory-evaluation.md) 32 ข้อความ × 2 State พบ 6 ผลเสนอเขียนชื่อผิดเมื่อ State ว่าง และ 6 ผลตีความชื่อผิดแต่คง State เมื่อมีชื่อเดิม ส่วนบทสนทนา 15 Turn ตรวจ State ตรงคาดทุกช่วงและ Caller ทิ้งผลอ่าน/เขียนที่ค้างตอน Reset. ผลประเมินความเป็นธรรมชาติยังรอ Owner
- แก้ record ที่ขาด slot ให้ `transition()` และ `reset_session()` ส่ง `InvalidSessionStateError` ตาม R2.1. RED 1 method / 8 subtest errors (Exit `1`) → GREEN 1 method / 8 subtests (Exit `0`) คง Oracle เดิมและไม่เปลี่ยนกติกาคำลงท้ายหรือกรอบภาษา
- `python3 -B -` กับ unittest ผ่าน **210 methods / 1,375 subtests** ได้แก่ Foundation 12/81, Name 11/176, Caller 8/0, Legacy 179/1,118 (methods/subtests) ทุกกลุ่ม Exit `0`, Failure 0, Error 0, Skip 0. Owner Full Suite คาด **222 methods** รวม Development Runner 12 methods ที่นับด้วย discovery และยังไม่ได้รัน
- Closing Gate ด้วย `python3 -B -` (Exit `0`) ตรวจ Python syntax 47/47, Markdown 23 ไฟล์ ลิงก์ภายใน 461 จุด และตัวอย่าง Python ใน README ทั้งสองชุด SHA-256 ของ Datasets คุ้มครอง 6/6 ตรงเดิม Development Set คง 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4 และตรวจ evidence span ตรงการนับ NFC อิสระ 104 ครั้งบนสอง State รวมขอบ 63/64/65
- ไฟล์ R5 คือ `thai_ai/session.py`, `tests/test_session_foundation.py`, `docs/v0.1-name-memory-evaluation.md`, `README.md` และ `DESIGN.md`. Manual Review TASK-012 ยัง Pending 32/32. งานถัดไปให้ Owner รัน Full Suite และพิจารณากรอบขีดขอบชื่อ/clarification ก่อนขยายเส้นทางเขียน

### H-076 — `feat/v0.1-session-memory` / TASK-018-R5.1

- 2026-12-01 · `NAME_MEMORY_REFINED_READY_FOR_OWNER_FINAL_GATE` · [Amendment R5.1](docs/v0.1-name-memory-contract.md#amendment-r51) บันทึกก่อนเทสต์และ Runtime. แยกคำท้ายและขอบอนุประโยคที่กำกวม คงชื่อภายใน quote ตามขอบผู้ใช้ เพิ่มถามกลับสำหรับ «ใช่» และตอบรับชื่อเพื่อนแบบ read-only รวมหลักฐาน Rule ID และ span
- เทสต์ Name ก่อน Runtime RED 22 methods / 43 failures รวม subtests (Exit `1`). ผลสุดท้ายไม่เรียก Git **217 methods / 1,433 subtests** ได้แก่ Foundation 12/81, Name 18/234, Caller 8/0 และ Legacy 179/1,118. ทุกกลุ่ม Exit `0`, Failure 0, Error 0, Skip 0. Full Suite Owner คาด **229 methods** รวม Development Runner 12 methods ที่นับด้วย discovery เท่านั้น
- [ตรวจซ้ำ R5](docs/v0.1-name-memory-evaluation.md#การตรวจซ้ำ-task-018-r51) 32 ข้อความ × 2 State พบผลเสนอเขียนชื่อผิด **6 → 0**. หกกรณีเดิมขอขีดขอบชื่อและคง State ทั้งสองแบบ ยังมีชื่อที่ไม่ถูกเสนอ 6 กรณีตาม Expected Meaning เดิม บทสนทนา 15 Turn ตรง State ทุก Turn และการตอบชื่อเพื่อนอ้างเฉพาะข้อความปัจจุบัน
- ทวน PyBot แบบ static เฉพาะ reading, normalization guards, short answers และ reply selection ใช้เป็นเหตุผลแยกความหมายออกจากสิทธิ์เขียน ส่วน context แบบระบุชนิดและการเลือก template แบบ deterministic เป็นแนวทางอนาคต. Manual Review TASK-012 Pending 32/32
- Closing Gate `python3 -B -` (Exit `0`) ตรวจ syntax 47/47, Markdown 23 ไฟล์และลิงก์ภายใน 467 จุด. SHA-256 ของ Datasets คุ้มครอง 6/6 ตรงเดิม Development Set มี 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4. เนื้อหา R2.1 ก่อน amendment และผล R5 ก่อนตรวจซ้ำตรงทุกไบต์
- แก้ `thai_ai/session.py`, `tests/test_session_name.py`, `docs/v0.1-name-memory-contract.md`, `docs/v0.1-name-memory-evaluation.md`, `README.md` และ `DESIGN.md`. งานถัดไป Owner รัน Full Suite ใน Checkout และทบทวนขอบเขต Context-aware Conversation ก่อนเริ่มงานถัดไป

### H-077 — `docs/markdown-cleanup` / TASK-019-R1

- 2026-12-01 · `DOCUMENTATION_CLEANUP_READY_FOR_OWNER_REVIEW`
- **จัดระเบียบเอกสาร** ปรับจาก DESIGN.md ฉบับ 0.2 โดยรวมรายการ Branch และสถานะไว้ต้นเอกสาร ใช้ชื่อจริงตามหลักฐาน Owner แยกข้อเสนอ Roadmap และเก็บผลเดิมใน History ย้ายรายละเอียดที่ซ้ำไปยังเอกสารต้นทาง และระบุรอบอ้างอิงของงานวิจัยและสัญญา
- **ชุดส่งตรวจ 8 ไฟล์** ได้แก่ `AGENTS.md`, `DESIGN.md`, `README.md`, `docs/cross-platform-feasibility.md`, `docs/pybot-capability-gap-analysis.md`, `docs/pybot-reference-and-design-rationale.md`, `docs/v0.1-development-evaluation-plan.md` และ `docs/v0.1-name-memory-contract.md`
- **ตรวจเอกสาร** `python3 -B -` Exit `0` ตรวจ Markdown แบบ static 23 ไฟล์ จำนวนบรรทัด 6,689 → 6,357 ตรวจลิงก์ภายในและ anchors 506 จุด, UTF-8, fences, inline code, ตาราง และ trailing whitespace พบ U+200D ที่ใช้ประกอบ emoji ในหลักฐานการทดลอง 3 ตำแหน่ง ตรวจตัวอย่าง Python ใน README ผ่าน 2/2 และ `bash -n` ผ่าน 3/3 ส่วน PowerShell ตรวจจากเอกสารและ source
- **ตรวจความครบถ้วน** SHA-256 ของไฟล์นอก Markdown 65 ไฟล์และ Markdown ที่คงเดิม 15 ไฟล์ตรงก่อนแก้ รวมร่าง Name Memory R2, Regression Specification ที่ตรึง SHA-256, Markdown ที่เทสต์อ่าน และรายงานทั้งสองฉบับ ประวัติ D-001–D-051 และ H-001–H-076 ตรงทุกไบต์ สัญญา R2.1 และ Amendment R5.1 ตรงเดิมเมื่อแยกหมายเหตุสถานะใหม่ออก Datasets 6/6 ตรงเดิมและผ่าน strict JSON ตัวประเมินมี pinned inputs ตรง 6/6 รอบแรกตัวนับรวมไฟล์ metadata ของ macOS กับ Dataset จึงได้ Exit `1` รอบถัดไปนับเฉพาะ JSON แล้วผ่าน
- **Targeted tests** `python3 -B -m unittest -q tests.test_foundation tests.test_dataset tests.test_regression_spec tests.test_session_foundation tests.test_session_name` ได้ `Ran 70 tests`, `OK` ใน 0.162 วินาที Exit `0` (Pass 70, Failure 0, Error 0, Skip 0)
- **ขอบเขตการตรวจ** การค้นหารายชื่อรอบแรกใช้ค่าเริ่มต้นของ `rg` ซึ่งอาจโหลดกฎ ignore ของ Git การสำรวจ SHA-256 และการตรวจส่งมอบตัด `.git/` ออกจากการเดินไฟล์และไม่มีการรันคำสั่ง Git การลอง parse ด้วย Ruby RDoc ใช้เวลานานและหยุดด้วย Exit `143` ผลตรวจเอกสารอ้างอิงตัวตรวจ static การตรวจลิงก์อยู่ใน Repository และการ render บน GitHub ยังไม่ได้ยืนยัน
- **สถานะและงานถัดไป** TASK-019 รอ Owner Review และ Full Suite 229 tests ใน Checkout จริงก่อน Commit รวมถึงหลักฐาน Remote CI และ Merge หลังจากนั้น Manual Review ของ TASK-012 ยัง Pending 32/32 และ Terminal Chat บน Linux/Windows ยัง `NOT_TESTED` ข้อเสนองานถัดไปอยู่ใน §7

#### TASK-018 — หลักฐานจาก Owner

- **ก่อน Commit** การรันครั้งแรกพบ `Runtime source file list differs from HEAD` และได้ **9 failures / 2 errors** Owner ตรวจ staged inventory และ integrity สร้าง candidate commit object โดยคง Branch HEAD แล้วเปิด temporary detached worktree เพื่อตรวจ tree และรัน Full Suite ผ่าน **229/229 ใน 1.411 วินาที**
- **ก่อน Push** หลังอนุมัติและ Commit จริง Owner ตรวจ committed tree ใน Checkout จริงและรัน Full Suite ผ่าน **229/229 ใน 1.067 วินาที** ตาม [Source Integrity Gate](AGENTS.md#source-integrity-ก่อน-commit-และ-push)
- **Remote CI และ Merge** Owner ยืนยันว่าผ่านทั้งคู่ และระบุ TASK-018 commit `888dcd0ab944f1c60f72a2b0fe25a6931f8de28e` ข้อมูลนี้ใช้ปิดสถานะรอหลักฐานใน H-076

### H-078 — `docs/markdown-cleanup` / TASK-019-R2

- 2026-12-01 · `DOCUMENTATION_AND_INSTALLATION_GUIDE_READY_FOR_OWNER_FINAL_GATE`
- แก้ `README.md` และ `DESIGN.md` เพิ่มทางติดตั้ง Python บน macOS, Windows และ Linux แยก CPython 3.14.8 ซึ่งเป็นรุ่นอ้างอิงออกจาก patch ที่ package manager จัดให้ และใช้ interpreter จาก `.venv` สำหรับ dependency และ Terminal Chat ตรวจวิธีติดตั้งจากแหล่งทางการในคู่มือ [ติดตั้ง Python](README.md#ติดตั้ง-python)
- Owner รายงานว่าใช้งานได้บนอีกเครื่องหนึ่ง รายละเอียด OS, เวอร์ชัน Python และสภาพแวดล้อมยังรอข้อมูล Terminal Chat บน Linux และ Windows จึงยัง `NOT_TESTED` ส่วน Manual Review ของ TASK-012 ยัง Pending 32/32
- **ผลตรวจ** `python3.14 -B -` Exit `0` ตรวจ Markdown 23 ไฟล์ ลิงก์ภายในและ anchors 509 จุด ตัวอย่าง Python 2/2 และ `bash -n` 5/5 ตรวจคำสั่ง PowerShell จากเอกสารทางการและข้อความใน README บน macOS arm64 ใช้ Python 3.14.8 ตรวจ `venv --help`, `pip check` ใน `.venv` และเปิดแชตผ่าน PTY ด้วย `./.venv/bin/python -B run_chat.py` กับ `./.venv/bin/python -B -m run_chat` ทั้งหมด Exit `0` ใช้ environment เดิมสำหรับการตรวจครั้งนี้
- **Targeted tests** `python3.14 -B -m unittest -q tests.test_foundation tests.test_dataset tests.test_regression_spec tests.test_session_foundation tests.test_session_name` ได้ `Ran 70 tests` และ `OK` ใน 0.169 วินาที Exit `0` (Pass 70, Failure 0, Error 0, Skip 0)
- **Integrity** SHA-256 ของไฟล์นอก Markdown 65 ไฟล์และ Markdown ที่ไม่ได้แก้ 21 ไฟล์ตรงเดิม รวมร่าง Name Memory R2 และ Regression Specification R6 ประวัติถึง H-077 ตรงทุกไบต์ สำรวจไฟล์โดยตัด `.git/` และไม่ใช้ Git ignore configuration ชุด Selective Staging สะสมยังเป็น 8 พาธใน H-077
- **งานถัดไป** Owner ตรวจคู่มือและรัน `python3 -B -m scripts.run_tests` ใน Checkout จริงก่อน Commit เพื่อยืนยันชุดเต็ม 229 tests Remote CI และ Merge ของ TASK-019 รอหลักฐาน จากนั้นจึงพิจารณาเกณฑ์ Clean Clone สำหรับ Session Memory ใน Terminal Chat ตาม §7

### H-079 — `feat/v0.1-session-terminal-integration` / TASK-020-R1

- 2026-12-01 · `SESSION_TERMINAL_INTEGRATION_CONTRACT_READY_FOR_OWNER_REVIEW`
- ตรวจ CLI, Session, Legacy Engine, เทสต์และ Feedback แล้วเสนอ Terminal เป็น Caller ของ `transition()` พร้อม version guard ก่อน commit และแสดงผล เสนอ Reset ล้างความจำกับ history ที่เรียกคืนได้โดยคง Debug/Trace และใช้ Feedback v1 สำหรับผล Legacy ล้วน กับ v2 สำหรับรายงานที่มีผล Session [Integration Contract](docs/v0.1-session-terminal-integration.md)
- อ่าน PyBot แบบ static 4 ไฟล์จาก revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ทาง HTTPS พร้อม SHA-256 รายไฟล์ ใช้แนวคิดให้ Caller ถือ lifecycle และแยกการตรวจ Reset ที่ State กับ Terminal การเลือกคำตอบเลี่ยงซ้ำเป็นงานศึกษาภายหลัง
- `python3 -B -m unittest -q tests.test_foundation tests.test_dataset tests.test_regression_spec tests.test_engine tests.test_session_foundation tests.test_session_name tests.test_run_chat` ได้ `Ran 99 tests` และ `OK` ใน 0.184 วินาที Exit `0` (Pass 99, Failure 0, Error 0, Skip 0) `python3 -B -` ตรวจผ่าน Session API ด้วยข้อความสมมติ 16 Turn และ recall หลัง Reset อีก 1 Turn ได้ Exit `0` พบข้อความสั้นและข้อความอ้างบริบท 5 กรณีใช้ fallback เดียวกันและคง State
- **Closing Gate** `python3 -B -` Exit `0` ตรวจ Markdown แบบ static 24 ไฟล์ ลิงก์ภายในและ anchors 537 จุด ตัวอย่าง Python ใน README 2/2 และ `bash -n` 5/5 ตรวจ SHA-256 ของไฟล์นอก Markdown 65 ไฟล์และเอกสารเดิมที่ไม่ได้แก้ 21 ไฟล์ตรงก่อนงาน รวม Legacy Contract, Name Memory Contract, frozen documents และทั้ง 6 Datasets ประวัติถึง H-078 ตรงทุกไบต์ สำรวจโดยตัด `.git/` และไม่ใช้ Git ignore configuration
- แก้ `README.md`, `DESIGN.md` และเพิ่ม `docs/v0.1-session-terminal-integration.md` Terminal Chat ปัจจุบันยังใช้ Legacy Engine Linux และ Windows ยัง `NOT_TESTED` สำหรับ Terminal ผล Clean Clone และการเชื่อม Session ยังเป็นแผนทดสอบ Manual Review TASK-012 ยัง Pending 32/32
- **งานถัดไป** Owner พิจารณาข้อเสนอ Reset, Debug และ Feedback versioning พร้อม expected results ก่อนอนุมัติ Test-first ผล Full Suite และ Remote CI ของ TASK-020 ยังรอหลักฐาน

#### TASK-019 — หลักฐานจาก Owner

- Owner รายงาน Full Suite **229/229 ใน 1.091 วินาที** และยืนยันว่า Remote CI ผ่านและ Merge แล้ว พร้อมระบุ commit `eb0b1f59490add3f52b4d757142542538799dc70`

### H-080 — `feat/v0.1-session-terminal-integration` / TASK-020-R2

- 2026-12-01 · `SESSION_TERMINAL_TEST_FIRST_READY_FOR_IMPLEMENTATION` · Owner เห็นชอบ Session lifecycle, Reset, Debug, Trace และ Feedback versioning ของ R1
- เพิ่มเทสต์ตาม Mandatory M01–M12 แยก `tests/test_terminal_session_integration.py` (Standard Library) และ `tests/terminal_session_live.py` (PromptSession และ History จริงผ่าน pinned dependencies) ทดสอบ output failure แยกจากการปฏิเสธก่อน commit ตัวอย่าง JSON และเงื่อนไข v1/v2 อยู่ใน [Contract clarification](docs/v0.1-session-terminal-integration.md#ข้อชี้แจงสำหรับ-test-first-r2)
- **Existing Regression** `python3 -B -m unittest -q` กับ 20 โมดูลเดิมยกเว้น `tests.test_development_runner` ได้ `Ran 217 tests` ใน 0.510 วินาทีและ `OK` (Exit `0`, Pass 217, Failure 0, Error 0, Skip 0) เว้นโมดูลดังกล่าวเพราะมีจุดเรียก Git
- **RED** รัน `python3 -B - tests.test_terminal_session_integration` ด้วยตัวนับ `unittest` ผ่าน stdin ได้ 22 methods ใน 0.030 วินาที (Pass 2, Fail 20, assertion failures รวม subtests 39, Error 0, Skip 0) ส่วน `./.venv/bin/python -B - tests.terminal_session_live` ได้ 4 methods ใน 0.629 วินาที (Pass 1, Fail 3, assertion failures รวม subtests 6, Error 0, Skip 0) ทั้งสอง Exit `1` รวม 31 subtests (Pass 2, Fail 29, Error 0) จุด RED คือ CLI ยังใช้ Legacy, history ก่อน Reset ยังถูกโหลด และยังไม่มี Feedback ผล Session เก็บ v1 shape และ consent เดิมผ่านในเทสต์ Compatibility
- รอบร่างใช้ `-m unittest -q` กับสองโมดูลเดียวกันและได้ RED 38 assertions จาก 20 methods กับ RED 5 assertions จาก 4 methods ตามลำดับ (Exit `1` ทั้งคู่, Error 0) รอบสุดท้ายเพิ่มกรณีผลจาก Session ที่ปิดแล้ว, EOF ของ input stream และตรวจ Feedback เมื่อเขียนไม่ครบ พร้อมใช้ DummyOutput สำหรับการเทียบข้อความในชุด live
- **สภาพแวดล้อม** macOS arm64 ใช้ CPython 3.14.8, prompt_toolkit 3.0.53 และ wcwidth 0.9.5 ใน venv เดิม `./.venv/bin/python -B -m pip check` Exit `0` และ `No broken requirements found.` การทดลองสำเนา Runtime เปิดทั้งสอง entry points ได้ แต่ผล Name Memory ยัง RED ผล Clean Clone พร้อมติดตั้งใหม่และ Linux/Windows ยัง `NOT_TESTED`
- **Closing Gate** `python3 -B -` Exit `0` ตรวจ Markdown 24 ไฟล์ ลิงก์และ anchors 539 จุด ตัวอย่าง Python ใน README 2/2, `bash -n` 5/5, syntax ไฟล์เทสต์ใหม่ 2/2 และ JSON v2 อ่านได้ SHA-256 ของไฟล์นอก Markdown เดิม 65 ไฟล์ตรงก่อนงาน รวม Runtime, Tests เดิม, schema v1, Datasets 6 ไฟล์, CI และ dependencies รักษาเนื้อหา R1 และ History ถึง H-079 ทุกไบต์ รวม Legacy/Name Memory Contracts และ frozen documents สำรวจโดยตัด `.git/` และไม่อาศัย Git ignore configuration
- **ไฟล์สะสม R1–R2** `README.md`, `DESIGN.md`, `docs/v0.1-session-terminal-integration.md`, `tests/test_terminal_session_integration.py` และ `tests/terminal_session_live.py` คู่มือยังระบุ Terminal Chat ใช้ Legacy Engine และ Manual Review TASK-012 Pending 32/32
- **งานถัดไป** R3 Implement ให้ Mandatory Tests ผ่านและทวนลำดับ commit ก่อน I/O ใน source จากนั้นตรวจคู่มือและ Owner Clean Clone ส่วน Full Suite, Remote CI และ Merge ของ TASK-020 ยังรอหลักฐาน

### H-081 — `feat/v0.1-session-terminal-integration` / TASK-020-R3

- 2026-12-01 · `SESSION_TERMINAL_INTEGRATION_READY_FOR_EVALUATION`
- เชื่อม Terminal เป็น Caller ของ `transition()` ตาม R1 ยืนยัน Session ID, generation, revision และ Turn ID ก่อนรับ `next_state` จากนั้นจึงแสดงผลและเก็บคู่ที่แสดงสำเร็จ ใช้หลักฐาน PyBot R1 เรื่อง Caller lifecycle โดยคง Name Memory และ Legacy Engine เดิม
- `/reset` ใช้ `reset_session()` ล้าง deque และ reset PromptSession buffer ก่อนวาดหน้าจอ คง Debug/Trace และไฟล์ที่ยืนยันแล้ว Debug แยก Intent ออกจาก Session Status และ Feedback เลือก [v1](docs/feedback-schema-v1.json) หรือ [v2](docs/feedback-schema-v2.json) จากผลที่เลือก ลายนิ้วมือ Core ยังอ้างไฟล์บนดิสก์ ณ เวลา Preview
- **RED → GREEN** `python3 -B - tests.test_terminal_session_integration` และ `./.venv/bin/python -B - tests.terminal_session_live` ใช้ตัวนับ `unittest` ผ่าน stdin จาก RED 23 methods และ 45 assertion failures เป็น Pass 22/22 ใน 0.040 วินาที และ Pass 4/4 ใน 0.704 วินาที รวม 31/31 subtests, Failure 0, Error 0, Skip 0, Exit 0 ทั้งสองชุด `python3 -B -m unittest -q` กับ 20 โมดูลเดิมชุดเดียวกับ R2 ผ่าน 217/217 ใน 0.552 วินาที Exit 0 ตรวจผล proposals ผิดรูปเพิ่ม 4/4 ผ่าน `python3 -B -` Exit 0 ยืนยันว่าไม่ commit/แสดงผลหรือ retry
- **Regression ที่จุดเรียกเดิม** `python3 -B -m unittest -q tests.test_run_chat` รอบแรกหลังเชื่อม Exit `1` พบ 11 failures และ 1 error เพราะ spy เดิมดักการเรียก `engine.process_text()` โดยตรง ย้าย spy ไปที่ `transition()` คง assertions และผลคาดหวังของ R2 ทั้งหมด
- **ติดตั้งและ PTY** macOS arm64 ใช้สำเนา source ที่มีช่องว่างในพาธกับ venv ใหม่ CPython 3.14.8 ติดตั้ง `prompt_toolkit 3.0.53` และ `wcwidth 0.9.5` ตาม pins และ `pip check` ผ่าน Exit `0` กรณีเปิดก่อนติดตั้ง Exit `1` พร้อมวิธีติดตั้ง PTY 110 และ 80 คอลัมน์ผ่านทั้ง script จาก cwd อื่นและ module รวม Unicode, Backspace, เคอร์เซอร์, Reset, ลูกศรขึ้น, Debug/Trace, `/exit` และ Ctrl+D. การตรวจ Clean Clone โดย Owner รวม Linux/Windows ยัง `NOT_TESTED`
- **Closing Gate** `python3 -B -` Exit `0` ยืนยัน SHA-256 ของไฟล์นอก Markdown ที่คุ้มครอง 64 ไฟล์ รวม Datasets 6/6, Core, schema v1 และเทสต์ R2 ประวัติถึง H-080 และเนื้อหา Contract R1/R2 ตรงเดิม ตรวจ Markdown 24 ไฟล์ ลิงก์ภายใน 547 จุด ตัวอย่าง Python ใน README 2/2, `bash -n` 5/5, Python syntax ของไฟล์ที่แก้ 3/3, ขอบเขต enum ของ schema v2 และลำดับ commit ก่อน I/O ของ Caller สำรวจโดยตัด `.git/` และไม่อาศัย Git ignore configuration
- **ไฟล์สะสม R1–R3** `README.md`, `DESIGN.md`, `docs/v0.1-session-terminal-integration.md`, `docs/feedback-schema-v2.json`, `run_chat.py`, `terminal_feedback.py`, `tests/test_run_chat.py`, `tests/test_terminal_session_integration.py` และ `tests/terminal_session_live.py`
- **งานถัดไป** Owner รัน Test Runner 251 methods และ live suite 4 methods ใน venv ตาม README รวม 255 methods แล้วประเมินการใช้งานจาก Clean Clone ผล Full Suite, Remote CI และ Merge ของ TASK-020 ยังรอหลักฐาน Manual Review TASK-012 Pending 32/32

### H-082 — `feat/v0.1-session-terminal-integration` / TASK-020-R4

- 2026-12-01 · `SESSION_TERMINAL_INTEGRATION_READY_FOR_OWNER_FINAL_GATE`
- เทียบ Caller กับสัญญาและเทสต์ M01–M12 ผ่านการตรวจ raw input, transition หนึ่งครั้ง, version/Turn ID, stale results, failures ก่อน commit, output failure หลัง commit และ Session isolation เทียบ Legacy Result ครบสามฟิลด์และ State ที่คงเดิมจาก Development Set เดิม 32 ตัวอย่างในสอง Session snapshots ด้วย `python3 -B -` ได้ 64/64, Exit 0 คืนเฉพาะส่วน spy ของ `tests/test_run_chat.py` ในหน่วยความจำแล้วได้ SHA-256 ตรงไฟล์ก่อน R3 จึงยืนยันว่า assertions เดิมครบ
- **ผลจริงบน macOS arm64, CPython 3.14.8** `python3 -B -m unittest -q` กับ 20 โมดูลเดิมผ่าน 217/217 ใน 0.500 วินาที `python3 -B -m unittest -q tests.test_terminal_session_integration` ผ่าน 22/22 ใน 0.024 วินาที และ `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` ผ่าน 4/4 ใน 0.658 วินาที ทั้งสามชุด Exit 0, Failure 0, Error 0, Skip 0 ชุด Live เรียก PromptSession, History, คีย์จริง, pipe EOF และ entry points ในพาธย้ายจริง `./.venv/bin/python -B -m pip check` ผ่าน Exit 0 และเวอร์ชัน dependency ตรง pins ทั้งสองรายการ หลักฐานการติดตั้งบน venv ใหม่อยู่ที่ H-081
- **PTY และ Privacy** สองโปรแกรมแยก Session, Reset ซ้ำได้ generation 2, ลูกศรขึ้นและ `/report` เข้า Turn เก่าไม่ได้, flags คงเดิม และไฟล์ที่อนุมัติสามไฟล์มี SHA-256 เดิม ตรวจ v1/v2 ทั้งสามชนิดผ่านพร้อม Preview ตรงไฟล์, ปฏิเสธ/ยกเลิกแล้วไม่เขียน การทดลอง PTY เสริมครั้งแรก Exit 1 เพราะส่ง Ctrl+C ก่อนพรอมต์รับอินพุต รอบรอพรอมต์แล้วส่งผ่าน Exit 0 ไม่พบข้อบกพร่องตามสัญญาที่ต้องแก้ Runtime
- **บทสนทนา 34 Turn** เทียบความหมายที่เขียนไว้ก่อนรัน Intent 6/10, Context 3/9, Memory 13/13 และ fallback เดิม 17/34 มี 10 ครั้งติดกัน ตัวอย่างคำถามอ้างเรื่องเดิม การเล่าเรื่อง และอารมณ์ยังได้ fallback ใช้ PyBot R1 ประกอบข้อเสนอเพื่อศึกษาคำถามละประธาน การตอบรับหรือปฏิเสธตามบริบท และวัดการตอบซ้ำก่อนเพิ่มกฎ [วิธีและผล R4](docs/v0.1-session-terminal-integration.md#การประเมิน-terminal-r4)
- **Closing Gate** R4 แก้ `README.md`, `DESIGN.md` และเอกสาร Terminal ฉบับเดิม ตรวจด้วย `python3 -B -` Exit 0 ไฟล์นอก Markdown SHA-256 ตรงเดิม 68/68 รวม dataset JSON 6/6 ฉบับร่าง Name Memory ที่ตรึงไว้และประวัติถึง H-081 ตรงทุกไบต์ ตรวจ Python syntax 49/49, Markdown 24 ไฟล์และลิงก์ภายใน 557 จุด, ตัวอย่าง Python 2/2, `bash -n` 6/6 และอ่านตัวอย่าง PowerShell ผล schema v1/v2 จาก PTY ผ่าน 3/3 และกรณีปฏิเสธ schema 4/4 ใช้ข้อมูลสมมติในโฟลเดอร์ชั่วคราวเท่านั้น
- **งานถัดไป** Owner รัน Test Runner 251 methods และ live suite 4 methods รวม 255 methods ตาม [ขั้นตอน Clean Clone](docs/v0.1-session-terminal-integration.md#owner-final-gate-จาก-clean-clone) Clean Clone, Linux และ Windows ยัง `NOT_TESTED` ผล Full Suite, Remote CI และ Merge ของ TASK-020 ยังรอหลักฐาน Manual Review TASK-012 Pending 32/32

### H-083 — `research/thai-conversational-understanding` / TASK-021-R1

- 2026-12-01 · `DEEP_THAI_CONVERSATIONAL_RESEARCH_READY_FOR_OWNER_REVIEW`
- ศึกษาขอบเขตคำ การละคำ แง่กริยา หน้าที่สนทนา การอ้างถึง และผู้ถืออารมณ์จากงานภาษาไทยกับแหล่งปฐมภูมิ เปรียบเทียบ PyBot ที่ revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` เลือกแนวหลักฐานเรื่องขอบเขต การพึ่ง Turn ก่อนหน้า และการกรองทางตอบก่อนลดความซ้ำ คงโมเดล commit และการแยก Session ของโครงการ [ภาษาไทย](docs/thai-conversation-linguistics.md) · [PyBot](docs/pybot-conversational-mechanisms.md)
- เขียนผลคาดหวังก่อนรันและตรึง SHA-256 ชุดสมมติ 63 Turn ใน 38 Session ผ่าน Python Session API สองรอบได้ผลซ้ำ Exit 0 การตีความตรง 14/63 บริบทตรง 7/18 โดยกรณีอ้างเรื่องทั่วไปตรง 0/10 ความจำชื่อตรง 63/63 และพบ generic fallback 49/63 ซ้ำติดกันสูงสุด 5 Turn ชุดนี้กับ TASK-020-R4 ใช้ข้อความและความยาว Session ต่างกัน [วิธีและผลจริง](reports/thai-conversation-exploratory-r1.md)
- เสนอ clause frames แบบจำกัดกับ lexical alternatives, Dialogue Acts หลายรายการ, context ที่มี Turn provenance และ Response Planner แบบทำซ้ำได้ เริ่มจากการวิเคราะห์แบบอ่านอย่างเดียวและตรึงคู่เทียบก่อนเสนอขยายสัญญา ผู้ทดลองมนุษย์ยังไม่ได้เริ่ม และ Manual Review TASK-012 ยัง Pending 32/32 [ข้อเสนอและ Test-first](docs/thai-conversation-architecture-proposal.md)
- **ผลตรวจ macOS arm64, Python 3.14.8** `python3 -B -m unittest -q` กับ 20 โมดูลเดิมผ่าน 217/217 ใน 0.510 วินาที `python3 -B -m unittest -q tests.test_terminal_session_integration` ผ่าน 22/22 ใน 0.026 วินาที `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` ผ่าน 4/4 ใน 0.685 วินาที ทุกชุด Exit 0, Failure 0, Error 0, Skip 0 Full Suite ที่ Owner รันคาด 251 methods และ Live แยกอีก 4 methods
- **Closing Gate** `python3 -B -` Exit 0 ยืนยัน SHA-256 ไฟล์นอก Markdown 68/68 รวม dataset JSON 6/6 ร่าง Name Memory ที่ตรึงไว้และประวัติ H-001–H-082 ตรงทุกไบต์ Python syntax 49/49 ตัวอย่าง README 2/2 และ `bash -n` 7/7 ตรวจ Markdown 28 ไฟล์กับลิงก์ภายใน 595 จุด แก้ `README.md` และ `DESIGN.md` เพิ่มเอกสารวิจัยภาษาไทย กลไก PyBot ข้อเสนอ Architecture และรายงาน Baseline ตาม [แผนที่เอกสาร](#65-แผนที่เอกสาร)
- **สถานะและงานถัดไป** Owner ยืนยัน Commit ของ TASK-020 แล้ว ส่วน SHA, Final Gate, CI และ Merge รอหลักฐาน Clean Clone และ Linux/Windows ยังไม่มีผลยืนยันครบถ้วน Owner ทบทวนขอบเขตและผลคาดหวังของ R2 ก่อนอนุมัติการเปลี่ยนพฤติกรรม

### H-084 — `research/thai-conversational-understanding` / TASK-021-R2

- 2026-12-01 · `THAI_LINGUISTIC_ANALYSIS_CONTRACT_READY_FOR_TEST_FIRST`
- เสนอ analyzer แบบอ่านอย่างเดียวด้วย lexical classes, clause grammar, typed frames และหลาย Dialogue Acts แยกจาก Legacy Intent กำหนด raw/NFC spans, การตรวจ candidate ทุกตัว, สิทธิ์อ่าน context และสาเหตุของกรณี unresolved/ambiguous แยก planner กับการเลือก variant เพื่อวัดความเหมาะสมและการซ้ำแยกกัน [สัญญา R2](docs/thai-linguistic-analysis-contract.md)
- อ่าน PyBot ผ่าน HTTPS ครั้งนี้ 6 ไฟล์ที่ revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` SHA-256 ตรงหลักฐาน R1 ใช้ typed answer shape, reference guard และการกรองถ้อยคำก่อนลดความซ้ำ โดยคง immutable state และการตรวจสิทธิ์และ version ของโครงการ [จุดเปรียบเทียบ](docs/thai-linguistic-analysis-contract.md#9-ขอบเขต-pybot-และจุดตรวจรับ)
- บันทึกผลคาดหวัง **78 กรณี Mandatory** และลำดับหลาย Turn แยก exploratory, regression และ human evaluation ใช้ synthetic context และมีกรณีตรวจการห้ามเขียน NameFact โดยไม่ได้รับอนุญาต Human evaluation ยังเป็นแผน [Test-first R2](docs/thai-linguistic-analysis-test-spec.md)
- **ตรวจจริงบน Python 3.14.8 / macOS arm64** `python3 -B -m unittest -q` กับ 20 โมดูลเดิมผ่าน **217/217** ใน 0.511 วินาที `python3 -B -m unittest -q tests.test_terminal_session_integration` ผ่าน **22/22** ใน 0.027 วินาที และ `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` ผ่าน **4/4** ใน 0.641 วินาที ทั้งหมด Exit 0, Failure 0, Error 0, Skip 0. Full Suite ที่ Owner รันคาด 251 methods และ Live แยก 4 methods
- **Closing Gate** `python3 -B -` Exit 0 ตรวจ SHA-256 ตรงเดิม 68/68 ไฟล์นอก Markdown รวม datasets 6/6 ร่างที่ตรึงและประวัติถึง H-083 ตรงทุกไบต์ ตรวจ Markdown 30 ไฟล์กับลิงก์ภายใน 619 จุด, Python syntax 49/49, ตัวอย่าง README 2/2, `bash -n` 7/7 และทวนช่วงหลักฐานกับ Unicode validation จาก primitives เดิม ตรวจ SHA-256 ของ Expected Results R1 และรันซ้ำ 63 Turn ใน 38 Sessions ได้ Name Memory 63/63, fallback 49/63 และติดกันสูงสุด 5 Turn ตัวตรวจเอกสารรอบแรก Exit 1 เพราะอ่านแถวสามคอลัมน์เป็นคู่ จัดรูปในตัวตรวจแล้วรันผ่าน
- **ไฟล์รอบนี้** `README.md`, `DESIGN.md`, `docs/thai-linguistic-analysis-contract.md`, `docs/thai-linguistic-analysis-test-spec.md`
- **สถานะและงานถัดไป** Owner ตรวจรับอายุ context, ขอบเขตการฉาย raw spans, หน้าต่าง variant และ assertions ก่อน Test-first ยังไม่มีหลักฐาน Merge ของ TASK-020, TASK-021 และแผนต่อไปคง unchecked Manual Review TASK-012 Pending 32/32

### H-085 — `research/thai-conversational-understanding` / TASK-021-R3

- 2026-12-01 · `THAI_LINGUISTIC_ANALYSIS_TEST_FIRST_READY_FOR_IMPLEMENTATION`
- Owner รับสถาปัตยกรรม R2 และกำหนดอายุบริบทหนึ่ง Turn กับหน้าต่างเลือก variant สามคำตอบสำหรับรุ่นนี้ บันทึกชื่อ interface, รูป fixtures, guard seam และความต่างระหว่าง quoted act กับหน้าที่ระดับ Turn ก่อนใช้กับ assertions อายุบริบทแยกจากอายุ NameFact [ข้อชี้แจง R3](docs/thai-linguistic-analysis-test-first.md)
- แยก Analyzer จาก Planner ด้วย oracle อิสระ ครบ 78 กรณี Mandatory และเพิ่ม 9 กรณี cross-generation, lifecycle, isolation, replay/ชื่อ, supplementary offset, hypothetical achievement, relevant follow-up, unsupported form และ input Planner ผิดรูป ใช้ PyBot R1/R2 ตามหลักฐานเดิมเพื่อออกแบบเทสต์ guard และ context
- **RED บน Python 3.14.8 / macOS arm64** `python3 -B -m unittest -q tests.test_linguistic_analyzer tests.test_linguistic_response_planner` Exit 1 ตรวจนับด้วย `python3 -B -` ได้ 23 methods จากทั้งชุด, ผ่าน 1 method ตรวจ oracle, แดง 22 methods, เริ่ม 121 subtests และถึงรหัส M01–M78 ครบ ได้ missing implementation 126 รายการ แบ่งจาก Analyzer 84 และ Planner 42 มี assertion failures อื่น 0, unexpected errors 0, skip 0, expectedFailure 0
- **ตรวจว่า assertion จับข้อผิดพลาดได้** `python3 -B -` Exit 0 ป้อนผลจำลองผิด 7 แบบแยกจาก RED ปกติ ได้ expected assertion failures 10 รายการ ครอบคลุม predicate, negation scope, raw projection, ambiguous referent, candidate เดี่ยวข้าม guard, strategy และ variant ที่เนื้อหาไม่ตรง ตัวตรวจสร้าง immutable context fixtures 13 รูปและ planner fixtures 33 รูปในหน่วยความจำ
- **Regression เดิม** `python3 -B -m unittest -q` กับ 20 โมดูลเดิมผ่าน 217/217 ใน 0.517 วินาที `python3 -B -m unittest -q tests.test_terminal_session_integration` ผ่าน 22/22 ใน 0.038 วินาที และ `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` ผ่าน 4/4 ใน 0.670 วินาที ทุกชุด Exit 0 Full Suite เมื่อรวมเทสต์ใหม่คาด 274 methods และ Live แยก 4 methods
- **Closing Gate** `python3 -B -` Exit 0 ตรวจ SHA-256 ของไฟล์นอก Markdown เดิม 68/68 รวม datasets 6/6 สัญญาและ Expected Results R2, frozen documents และประวัติถึง H-084 ตรงทุกไบต์ รัน Baseline R1 ซ้ำ 63 Turn ใน 38 Sessions ได้ Name Memory 63/63, fallback 49/63 และติดกันสูงสุด 5 Turn ตรวจ Markdown 31 ไฟล์กับลิงก์ภายใน 628 จุด, Python syntax 52/52, ตัวอย่าง Python ใน README 2/2 และ `bash -n` 7/7
- **ไฟล์ R3 และงานถัดไป** เพิ่ม `tests/linguistic_oracle.py`, `tests/test_linguistic_analyzer.py`, `tests/test_linguistic_response_planner.py`, `docs/thai-linguistic-analysis-test-first.md` และอัปเดต `README.md`, `DESIGN.md` R4 เริ่ม implementation แยกจาก Legacy/Session/Terminal แล้วทวน GREEN และ regression เดิม TASK-020 ยังรอหลักฐาน Merge ส่วน Manual Review TASK-012 Pending 32/32

### H-086 — `research/thai-conversational-understanding` / TASK-021-R4

- 2026-12-02 · `THAI_LINGUISTIC_ANALYZER_AND_RESPONSE_PLANNER_READY_FOR_EVALUATION`
- เพิ่มตัววิเคราะห์ standalone ที่ประกอบ lexical slots และ clause grammar เป็นหลาย Dialogue Acts กับ semantic frames ตรวจ scope และสิทธิ์อ่านทุก candidate ก่อน arbitration และคืน evidence spans แบบ RAW/NFC ใช้ immutable snapshots ของ caller สำหรับ topic, referent และ pending question Planner เลือก strategy จาก Analysis ก่อนเลือก variant ด้วยหน้าต่างสามคำตอบ หลักจาก PyBot R1/R2 ที่นำมาประยุกต์คือแยกการตัดสินหลาย candidate, evidence ของ Turn ก่อนหน้า และคัดถ้อยคำหลัง semantic filtering [สัญญา R2](docs/thai-linguistic-analysis-contract.md)
- **RED → GREEN** `python3 -B -m unittest -q tests.test_linguistic_analyzer tests.test_linguistic_response_planner tests.test_linguistic_pipeline` จาก R3 ที่มี missing implementation 126 รายการเป็น **27/27 methods, 134/134 subtests** บน macOS arm64 / Python 3.14.8 Analyzer 17/80, Planner 6/41, การทำงานร่วมกัน 4/13 (methods/subtests) ครบ R2 78 กรณีและ R3 เพิ่ม 9 กรณี Runtime รอบต้นพบ 3 assertion failures ด้านคำขอซ้อนและคำเชื่อม และ 5 test errors จากการรับ tuple 4 ค่าเมื่อ helper คืน 5 ค่า แก้เฉพาะการรับค่าของเทสต์เดิมโดยคง assertions และ oracle Pipeline เพิ่มเทสต์พบ 3 failures ด้าน conditional affect, affect เชิงปฏิเสธที่ลงท้ายด้วย «แล้ว» และคำถามชื่อที่มี `?` แก้แล้วผ่านชุดเดิม ทวน negative controls 7 แบบได้ 10 assertion failures ที่คาดและ 0 errors
- **ผลทดลองจริง** `python3 -B -` Exit 0 ส่ง Analysis จริงเข้า Planner 63 Turn / 38 Sessions สองรอบได้ผลเท่ากัน การตีความหลัก 32/63, Dialogue Act 32/63, เจ้าของชื่อ 8/9, กลยุทธ์ 26/63 และถ้อยคำเหมาะสม 17/63 การขอรายละเอียดที่ตรงโจทย์ 4/18 เมื่อไม่ส่ง context, fallback 29/63 และซ้ำยาวสุด 3 Turn รอบ context สมมติผ่าน 4/4 การสร้าง context จากบทสนทนาจริงยังต้องประเมินหลังมี adapter และผลนี้ไม่เปลี่ยนค่าที่วัดได้ของ Terminal [เกณฑ์ วิธีทำซ้ำ และข้อจำกัด](reports/thai-conversation-standalone-r4.md)
- **Regression** Existing Regression 217/217, Terminal Integration 22/22 และ Live 4/4, Exit 0 ทุกชุด รัน Baseline R1 บน Production Session API ได้ Name Memory 63/63 และ fallback 49/63 ตามหลักฐานเดิม Linux/Windows และ Owner Full Suite ยัง `NOT_TESTED` Manual Review TASK-012 Pending 32/32
- **Closing Gate** `python3 -B -` Exit 0 ตรวจ syntax 58 ไฟล์ ตัวอย่าง Python ใน README 3/3 ลิงก์ภายในเอกสารที่แก้ 215 จุด SHA-256 ของ datasets ที่อนุมัติ 6/6 ตรงค่าก่อนงาน ตรึง Behavioral Specification R2 และตรวจ oracle R3 ชุดเดิม SHA-256 จาก checkpoint หลังกลับมาทำงานต่อยืนยันว่า Legacy, Session, Terminal และไฟล์เทสต์เดิมนอกการแก้ helper คงเดิมถึง closing gate
- **Owner Final Gate** นับ Full Suite 278 methods และ Live แยกอีก 4 methods เพิ่ม 4 methods ของ pipeline จาก R3 ต้องใช้ candidate worktree เพราะเพิ่ม `.py` ใต้ `thai_ai/` และรันซ้ำที่ Checkout หลัง commit ตามนโยบาย Owner [ขั้นตอน Source Integrity](AGENTS.md#source-integrity-ก่อน-commit-และ-push)
- **ไฟล์ R4** เพิ่ม `thai_ai/_linguistic_types.py`, `thai_ai/_linguistic_context.py`, `thai_ai/_thai_grammar.py`, `thai_ai/linguistic_analyzer.py`, `thai_ai/response_planner.py`, `tests/test_linguistic_pipeline.py` และรายงาน R4 แก้การรับผลของ helper ใน `tests/test_linguistic_analyzer.py` และอัปเดต README กับ DESIGN

### H-087 — `research/thai-conversational-understanding` / TASK-021-R5

- 2026-12-02 · `THAI_LINGUISTIC_ANALYZER_REFINED_READY_FOR_OWNER_REVIEW`
- แก้ A09 ด้วย grammar สำนวนแก้ชื่อแบบเดียวกับ name slots เดิม ปรับขอบเขตสมมติ เพิ่ม lexical variants ที่จำกัดตำแหน่ง คำถามชี้แจงและการตอบจากอารมณ์หรือเหตุการณ์ที่มีหลักฐาน Planner ยังคัดความหมายก่อนใช้ variant IDs ที่ caller ส่งมา Legacy, Production Session และ Terminal ใช้เส้นทางเดิม [ข้อกำหนดเพิ่ม](docs/thai-linguistic-analysis-r5-amendment.md)
- **ผลจริง 63 Turn / 38 Sessions** การตีความสารหลัก 32→48, Dialogue Acts 32→48, เจ้าของชื่อ 8→9 จาก 9, กลยุทธ์ 26→43, คำตอบเหมาะสม 17→41 และ fallback 29→13 ข้อความซ้ำยาวสุด 3 Turn เท่าเดิม Context แบบไม่ส่ง snapshot 4→5 จาก 18 และ fixtures 4/4 ชุด Production Name Memory 63/63 ตัวอย่างที่ดีขึ้น 24, คงเดิม 39, ถดถอย 0 ตามเกณฑ์ที่รายงาน [วิธีตรวจและต้นเหตุราย Turn](reports/thai-conversation-refinement-r5.md)
- **ผลตรวจ macOS arm64 / Python 3.14.8** `python3 -B -m unittest -q` กับชุด R2/R3/R4/R5 ได้ 37/37 methods และ 194/194 subtests ครบ 78 + 9 กรณีเดิม เพิ่ม R5 10 methods / 60 subtests รวมกรณีประกอบใหม่ในเทสต์ 9/9 ชุดสำรวจแยกหลังตรึง Runtime ได้ 11/12 Negative controls 7 แบบจับความผิดได้ 10 assertions ตามคาด Existing Regression 217/217, Terminal Integration 22/22, Live 4/4 ทุกชุด Exit 0, Failure 0, Error 0, Skip 0 ยืนยัน SHA-256 ของ datasets 6/6 รวมทั้ง oracle, Legacy, Session, Terminal และ frozen docs ผ่าน [ผลและคำสั่ง](reports/thai-conversation-refinement-r5.md#การตรวจและขอบเขต)
- **ไฟล์ R5** `thai_ai/_thai_grammar.py`, `thai_ai/linguistic_analyzer.py`, `thai_ai/response_planner.py`, `tests/test_linguistic_refinement.py`, `docs/thai-linguistic-analysis-r5-amendment.md`, `reports/thai-conversation-refinement-r5.md`, `README.md` และ `DESIGN.md`
- **Owner Gate และงานถัดไป** `python3 -B -m scripts.run_tests` ค้นพบ 288 methods และ Live แยก 4 ใช้ candidate worktree ก่อน Commit และรันซ้ำใน Checkout ก่อน Push ตามนโยบายเดิม ข้อเสนอ Context Adapter ให้สร้าง snapshot จากผล Turn จริงและคำตอบที่เผยแพร่ รอ Owner ตรวจรับ Human Evaluation, Linux, Windows และผล Owner Gate ยัง `NOT_TESTED` ส่วน TASK-020 รอหลักฐาน Merge และ Manual Review TASK-012 Pending 32/32 [Context Adapter](reports/thai-conversation-refinement-r5.md#ข้อเสนอ-context-adapter) · [Source Integrity](AGENTS.md#source-integrity-ก่อน-commit-และ-push)

### H-088 — Living Architecture & Documentation Policy ก่อน TASK-022

- Owner กำหนดให้ตรวจบริบทจาก AGENTS.md, DESIGN.md และ README.md ก่อนเริ่มงาน และเพิ่ม Architecture Diagram Review เป็น Mandatory Closing Gate คู่กับ Documentation Consistency ตั้งแต่ TASK-022 [นโยบาย](AGENTS.md#living-architecture--documentation-policy)
- ใช้ README เป็นแหล่งแผนภาพภาพรวมของระบบ แยกเส้นทาง Terminal ที่เชื่อมใช้งานจริงจาก Standalone Python API ส่วนแผนภาพระยะยาวของ DESIGN ใช้ป้าย Future work การปรับเอกสารครั้งนี้เกิดก่อนเริ่ม TASK-022 และไม่มีหลักฐาน Merge เพิ่ม [แผนภาพระบบ](README.md#system-architecture)
- ตรวจ Mermaid แบบ static เทียบซอร์สและไวยากรณ์ ตรวจ Markdown และตัวอย่าง Python ใน README ผ่าน บน macOS / Python 3.14.8 ชุด Terminal Integration และ Linguistic Pipeline ผ่าน 26/26, Live ผ่าน 4/4 และ `pip check` ผ่าน ทุกคำสั่ง Exit 0 การแสดงผล Mermaid บน GitHub ยังไม่ได้ทดสอบ

### H-089 — `feat/v0.1-contextual-conversation` / TASK-022-R1

- 2026-12-02 · `CONTEXT_ADAPTER_AND_CONVERSATIONAL_INTEGRATION_CONTRACT_READY_FOR_OWNER_REVIEW` · Research และ Contract Design รอ Owner พิจารณาก่อนเริ่ม Test-first Implementation สถานะก่อน Commit/Push, Remote CI และ Merge ของ TASK-022 ยังรอ Owner
- **หลักฐาน Owner ของ TASK-021** Owner ยืนยัน Merge เขียวและระบุ TASK-021 commit `8a7bfd44404a4b000c4b3912343488e6e88607af` พร้อม Actual Checkout Full Suite 288/288 ใน 1.193 วินาที และ Live 4/4 ใน 0.627 วินาที รวม 292 methods ใช้ commit ตามที่ระบุ ไม่มีข้อมูล Merge SHA, PR หรือรายละเอียด Workflow run สำหรับบันทึกเพิ่ม TASK-021 ติ๊กแล้ว TASK-020 ยังรอหลักฐานของ Branch นั้น TASK-022 และงานอนาคตยัง unchecked
- **งานวิจัย** ตรวจ Core, CLI, v1/v2 และ tests พบ revision ของชื่อไม่พอแยก read/KEEP proposals และ Planner เดิมไม่มี receipt หรือ question descriptor อ่าน PyBot จาก pinned revision แบบ static และใช้หลักฐานภาษาไทยเรื่อง referent, การละคำ และ dependency ระหว่าง acts เสนอ typed context ที่สืบที่มาได้ อายุ Analyzer หนึ่ง Turn, pure Session orchestration, Name write authorization และ publication หลัง write/flush [งานวิจัยและแผนภาพ Proposed](docs/v0.1-context-adapter-research.md)
- **Contract และไฟล์** เสนอ Expected Results D01–D19 และ L01–L12 รวมกลไกสร้างบริบทจากคำตอบจริงและ fault injection แยก tracks, compatibility/amendments และแผน Feedback v3 รออนุมัติ อัปเดต `README.md` และ `DESIGN.md` เพิ่ม `docs/v0.1-context-adapter-research.md` และ `docs/v0.1-context-adapter-test-spec.md` [Behavioral Specification](docs/v0.1-context-adapter-test-spec.md)
- **Local verification** macOS arm64 / CPython 3.14.8 ใช้ `python3 -B -` กับ `unittest` โหลด 25 โมดูลจาก `tests/test_*.py` ยกเว้น `test_development_runner.py` ได้ **276/276** ใน 0.612 วินาที `PYTHONDONTWRITEBYTECODE=1 ./.venv/bin/python -B -m unittest -q tests.terminal_session_live` ได้ **4/4** ใน 0.664 วินาที Failure, Error และ Skip เท่ากับ 0 ทั้งสองชุด Exit 0 `./.venv/bin/python -B -m pip check` ได้ `No broken requirements found.` (Exit 0) และ metadata ตรง pins 2/2 ใช้ Owner Full Suite ของ TASK-021 เป็น baseline เพราะ `python3 -B -m scripts.run_tests` รวม Development Runner ที่เรียก Git
- **Closing Gate** `python3 -B -` Exit 0 ตรวจ Python syntax 59 ไฟล์, Markdown 4 ไฟล์, ลิงก์ภายในและ anchors รวม 263 จุด, ตัวอย่าง Python ใน README 3/3, `bash -n` 5/5, และ SHA-256 ตรง baseline 105 ไฟล์ รวม Runtime, tests, datasets 6/6, Regression Oracles, schemas, frozen docs และประวัติ H-001–H-088 ตรวจ Markdown ซ้ำผ่านหลังแก้ตัวตรวจที่อ่านตำแหน่ง Manual Review ผิด (รอบแรก Exit 1, `KeyError`)
- **Architecture Diagram Review** ตรวจชื่อองค์ประกอบ ขอบเขต และทิศทางลูกศรเทียบซอร์สสำหรับ Current Architecture และเทียบข้อเสนอสำหรับ Proposed ใช้ `node --input-type=module` ผ่าน stdin กับ Mermaid 10.9.3 grammar ได้ 4/4 (Exit 0) โดยใช้ DOM adapter ขั้นต่ำและ bypass label sanitization สำหรับข้อความป้ายธรรมดา รอบแรก parse ใน Node ขาด DOM และ headless Chrome timeout (Exit 1) หลักฐานหลังแก้ครอบคลุม syntax และการอ่านแผนภาพจาก Markdown การ render บน GitHub ยัง `NOT_TESTED` การอ่าน PyBot รอบแรกใช้ช่วงบรรทัดเกินไฟล์จนได้ Exit 1 ตรวจซ้ำแบบ HTTPS และเทียบ manifest ผ่าน 13/13 พร้อม `pending.py` แยกอีกหนึ่งไฟล์ (Exit 0)
- **ข้อจำกัดและงานถัดไป** ไม่มีผล Integration ของสัญญาใหม่หรือ Human Evaluation Manual Review TASK-012 Pending 32/32 การทดสอบ Clean Clone, Linux และ Windows Terminal ในรอบนี้เป็น `NOT_TESTED` ให้ Owner ตัดสิน route และ schema choice, อายุและขนาด context รวมทั้ง question catalog/receipt semantics ก่อนตรึง executable oracle

### H-090 — `feat/v0.1-contextual-conversation` / TASK-022-R2

- 2026-12-02 · `CONTEXTUAL_CONVERSATION_TEST_FIRST_READY_FOR_IMPLEMENTATION` · Owner เห็นชอบ structured context ใน RAM, API ควบคู่ และการใช้เป็นเส้นทางหลักเมื่อ Implementation, Feedback v3 และ Quality Gate ผ่าน TASK-021 checked, TASK-020 คงตามหลักฐานเดิม, TASK-022 unchecked ความพร้อม Commit/Push, CI และ Merge ของ TASK-022 ยังรอ Owner
- **สัญญา R2** ตรึง `TurnKey`, conversational sequence, receipt ที่ผูกกับ ticket และผล accepted, การยกเลิก pending หลัง output failure, อายุหนึ่ง Turn, question catalog, arbitration และ Feedback v3 พร้อม JSON ตัวอย่างและ compatibility v1/v2 ตรวจ PyBot แบบอ่านผ่าน HTTPS จาก pinned revision สองไฟล์และ SHA-256 ตรง manifest R1 [สัญญาและแผนภาพ Proposed](docs/v0.1-context-adapter-r2-contract.md) · [Feedback v3](docs/feedback-schema-v3.json)
- **RED** `python3 -B -m unittest -q tests.test_contextual_conversation` Exit 1 รอบแรก 16 methods และ missing implementation 93 subtests จาก 155 รอบสุดท้ายหลังเพิ่ม processing fault/call-count ได้ **18 methods** ผ่าน 3 แดง 15 `python3 -B -` นับ **161 subtests** เป็น missing implementation **99** และผ่าน **62** ไม่มี unexpected failure, error, skip หรือ expectedFailure ทดสอบ oracle ที่ตรึง **50 บทสนทนา / 108 Turn** ครอบคลุมรหัส D01–D19 โดย E2E หยุดก่อนเรียก Turn เนื่องจาก API ยังไม่เกิด ส่วน negative controls 6/6 จับผลผิดและ synthetic standalone 6/6 ผ่าน [สเปกและคำสั่ง](docs/v0.1-context-adapter-test-spec.md#task-022-r2--executable-contract)
- **Regression** CPython 3.14.8 / macOS arm64 รัน `python3 -B -` ใช้ unittest โหลด 25 โมดูลเดิมจาก `tests/test_*.py` ยกเว้น Development Runner ที่เรียก Git และแยก suite RED ออก ผ่าน **276/276** ใน 0.608 วินาที Live `PYTHONDONTWRITEBYTECODE=1 ./.venv/bin/python -B -m unittest -q tests.terminal_session_live` ผ่าน **4/4** ใน 0.659 วินาที ทั้งสอง Exit 0, Failure/Error/Skip 0, `./.venv/bin/python -B -m pip check` Exit 0 ยังใช้ Full Suite 288/288 ของ Owner เป็น baseline TASK-021
- **ไฟล์รอบนี้** อัปเดต `README.md`, `DESIGN.md`, `docs/v0.1-context-adapter-test-spec.md` เพิ่ม `docs/v0.1-context-adapter-r2-contract.md`, `docs/feedback-schema-v3.json`, `tests/conversation_contract_oracle.py` และ `tests/test_contextual_conversation.py` ไฟล์สะสม R1–R2 รวม 8 ไฟล์ โดยเพิ่ม `docs/v0.1-context-adapter-research.md` จาก R1
- **Closing Gate** `python3 -B -` Exit 0 ตรวจ Markdown 5 ไฟล์และลิงก์ภายใน 276 จุด, Python syntax 61 ไฟล์, README Python 3/3 และ `bash -n` 5/5, SHA-256 ตรง 106 ไฟล์ซึ่งรวม datasets 6/6, Runtime, tests เดิม, schemas v1/v2 และ frozen docs ประวัติ H-001–H-089 และข้อความ R1 ใน Behavioral Specification ตรงทุกไบต์ ตรวจ Feedback JSON examples ในขอบเขต keys, reference และ spans แบบ static ผลนี้ยังไม่ใช่ Draft 2020-12 validator suite หรือผลของ exporter v3
- **Architecture Diagram Review** เทียบ Current Architecture และเส้นทาง Proposed กับซอร์สและสัญญาตามลำดับ `node --input-type=module` ใช้ Mermaid 10.9.3 grammar ตรวจ 5/5 แผนภาพ (Exit 0) ใช้ DOM adapter ขั้นต่ำและข้าม label sanitization เฉพาะป้ายข้อความธรรมดา
- **ข้อจำกัดและงานถัดไป** Implement ตามสัญญาแล้วเก็บ GREEN, ตรวจ output จริงและ Live ของเส้นทางใหม่ รวม consented export v3 ก่อนเปิดเป็นค่าเริ่มต้น ผล Integration และ Human Evaluation ยังไม่มี Clean Clone, Linux, Windows Terminal และ GitHub Mermaid rendering ยัง `NOT_TESTED` Manual Review TASK-012 Pending 32/32

### H-091 — `feat/v0.1-contextual-conversation` / TASK-022-R3

- 2026-12-02 · `CONTEXTUAL_CONVERSATION_INTEGRATION_READY_FOR_EVALUATION` · Terminal ใช้ Conversational Session เป็นเส้นทางหลักหลัง Mandatory Integration และ Feedback tests ผ่านในเครื่อง TASK-022 ยัง unchecked ผล Candidate Worktree, committed tree, Remote CI และ Merge รอ Owner
- **Runtime** เพิ่ม Turn sequence, immutable Dialogue Context และ publication ticket ที่ตรวจ Session/generation/sequence/Turn/digest ก่อน finalize Name Memory ยังอนุญาตการเขียนชื่อ ช่องทางเผยแพร่เปิด pending และเพิ่ม variant history หลัง write/flush เท่านั้น ทดสอบคืนสภาพเมื่อ partial write, flush failure และ finalization failure แล้ว เพิ่ม evidence สำหรับ Debug และ Feedback v3 ที่เก็บเฉพาะข้อมูลของ Turn ที่เลือก [สัญญาและ Amendment R3](docs/v0.1-context-adapter-r2-contract.md)
- **RED → GREEN** `python3 -B -m unittest -q tests.test_contextual_conversation` เริ่มที่ 18 methods, missing implementation 99, Exit 1 ระหว่างเชื่อมพบการอ่านชื่อ field ของ Legacy Decision และชนิด Segment ผิด รวมถึง pattern ของ v3 ปฏิเสธ Rule ID `act.short_answer` ที่อยู่ในตัวอย่าง R2 แก้ seam และบันทึก amendment ให้เฉพาะ contextual IDs รองรับ underscore โดยรักษา schemas v1/v2, Expected Results และ assertions เดิม รอบสุดท้าย `python3 -B -` นับ R2 ผ่าน **18/18 methods, 161/161 subtests**, E2E **50/50 Sessions และ 108/108 Turns**, negative controls **6/6** เทสต์เสริม publication และ Feedback **6/6 methods** ผ่าน Exit 0
- **Regression และ Terminal** `python3 -B -` โหลด unittest 27 โมดูลจาก `tests/test_*.py` ยกเว้น Development Runner ที่เรียก Git ผ่าน **300/300** ใน 0.724 วินาที Live `PYTHONDONTWRITEBYTECODE=1 ./.venv/bin/python -B -m unittest -q tests.terminal_session_live` ผ่าน **4/4** ใน 0.758 วินาที ทั้งสอง Exit 0, Failure/Error/Skip 0 `./.venv/bin/python -B -m pip check` ผ่าน ติดตั้ง pins เดิมใน venv ใหม่บน relocated source และทดสอบ PTY จริงทั้ง script และ module ได้ Exit 0 ทั้งคู่ รวมคำตอบ «ยังเลย» ก่อนและหลัง Reset
- **ผลสำรวจ** TASK-020 34 Turns, TASK-021 63 Turns / 38 Sessions และ R5 fresh 12 cases ใช้ผลจาก Runtime จริงทั้งสองรอบ ได้ Name Memory 13/13 และ 63/63 ตามลำดับ ศึกษาการอ้างถึงโปสการ์ด การตอบสั้น และขอบเขตหัวข้อพร้อมเหตุของกรณีที่คะแนนลด ไม่ใช้ Human Evaluation [ผลประเมิน R3](reports/contextual-conversation-r3.md)
- **Compatibility** `process_text()`, Session API เดิม, Oracle R2 และ tests ของ Standalone ใช้สัญญาเดิม Harness ที่ตรวจการเรียก Legacy Session ใน `tests/test_run_chat.py` และ `tests/test_terminal_session_integration.py` เลือก `contextual=False` ที่จุดเข้าเท่านั้น เกณฑ์และ assertions คงเดิม เทสต์ใหม่ตรวจ default route แยก Feedback v3 ตรวจ Preview ตรงไฟล์ contextual-only และ mixed, การยกเลิก, พิกัดและฟิลด์ที่ปฏิเสธใน temp dir โดยยังไม่พบ Draft 2020-12 validator ที่ได้รับอนุญาต เสนอให้ Owner ตรวจ schema กับ local registry ของ v2/v3 ใน Quality Gate
- **Full Suite inventory** คาด **312 methods** จาก 300 methods ที่รันและ Development Runner 12 methods ที่นับจากซอร์ส Live แยก 4 methods เนื่องจากเพิ่ม runtime source 3 ไฟล์ ใช้ Owner Candidate Worktree แล้วตรวจ committed tree ซ้ำตาม Source Integrity Gate Git และ Owner gate ยังรอหลักฐาน
- **Closing Gate** `python3 -B -` Exit 0 ตรวจ Python syntax 65 ไฟล์, Markdown 4 ไฟล์และลิงก์ภายใน 245 จุด, ตัวอย่าง README Python 3/3 และ `bash -n` 5/5 ตรวจ trailing whitespace/EOF และ SHA-256 ของ dataset manifest 6/6, Official Evaluator pins 6/6 และ expectation blocks 2/2 ตรงค่าที่ตรึงไว้ ตัวตรวจรอบแรกอ้าง snapshot ของ tool session ก่อนข้อความ «proceed» ไม่ได้ จึงตรวจเทียบค่าที่ตรึงใน Repository โดยตรง `node --input-type=module` ตรวจ Mermaid 10.9.3 syntax 5/5 (Exit 0) ด้วย DOM adapter สำหรับป้ายข้อความธรรมดา และตรวจทิศทางลูกศร Current Architecture เทียบกับ code path จริง
- **ข้อจำกัดและงานถัดไป** Manual Review TASK-012 Pending 32/32, Clean Clone โดย Owner, Linux, Windows และ GitHub Mermaid rendering ยัง `NOT_TESTED` ขั้นถัดไปให้ Owner ประเมินความเข้าใจภาษาไทยและความเป็นธรรมชาติ ตรวจ Full Suite ทั้งสอง tree และรวบรวมข้อสังเกตจากผู้ทดลองสมัครใจ

### H-092 — `feat/v0.1-contextual-conversation` / TASK-022-R4

- 2026-12-02 · `CONTEXTUAL_CONVERSATION_REFINED_READY_FOR_OWNER_REVIEW` · TASK-022 unchecked, TASK-021 checked ตาม Owner, TASK-020 คงสถานะเดิม Manual Review TASK-012 Pending 32/32 พัก `thai-ai-autotes` ตาม Owner
- **Runtime** เพิ่มกรอบขั้นตอนแนบ/ส่งและ typed question theme ใช้ receipt จริงก่อนแก้คำตอบสั้น คง digest ของคำถามเดิม รับคำประเมินมุกโดยคง ownership ที่ข้อความรองรับ และใช้ recurrence เมื่อพบหลักฐาน ปรับ recovery เมื่อ sink ปิดหรือเข้ารหัสคำตอบไม่ได้ คง NameFact และ sequence ตาม lifecycle เดิม [Expected Results และข้อผิดพลาดรายกรณี](reports/contextual-conversation-r4.md)
- **ผลสำรวจจริง** TASK-020 บริบท 5/9 คงเดิม TASK-021 สารหลัก 51→53/63, Context 14→15/18, appropriateness 48→51/63, fallback 10→8/63 R5 เดิม 9/9 context-free เทียบได้ ส่วน fresh R4 ได้ 9/12 กลุ่ม (25 Turns) ทั้งหมดเป็น Agent review คง exact Legacy C08 และเก็บงานค้างเรื่องคำถามหลาย act การต่อคำขอหลังเลือก referent และภาษาที่หลุด grammar ให้ Owner พิจารณา [Before/After](reports/contextual-conversation-r4.md#before-และ-after-ภายใต้เงื่อนไข-r3)
- **Local verification** CPython 3.14.8 / macOS arm64, regression ที่ไม่เรียก Git 310/310 ใน 0.721s, Mandatory 18 methods / 161 subtests และ 50 conversations / 108 Turns, negative controls 6/6, ชุด R4 10 methods / 33 subtests, Live PTY 4/4 ใน 0.746s, `pip check` Exit 0 Ajv 8.20.0 ตรวจ Draft 2020-12 3 schema, valid 4/4, invalid v3 ถูกปฏิเสธ 16/16 ตรวจ hash datasets 6/6 และเอกสาร/Independent Oracles 6/6 [Verification](reports/contextual-conversation-r4.md#verification-และ-human-evaluation)
- **ไฟล์ R4** `thai_ai/{conversation,_conversation_context,_conversation_language}.py`, `terminal_feedback.py`, `tests/test_conversation_quality.py`, `README.md`, `DESIGN.md`, `reports/contextual-conversation-r4.md` เอกสาร R1–R3 คงเดิม
- **Documentation Consistency และ Architecture Diagram Review** ตรวจเส้นทาง accept → sink → receipt หรือ unconfirmed ตรงกับซอร์สทั้งการเปลี่ยน State และวงจร Feedback ตรวจ Markdown 3 ไฟล์ ลิงก์ภายใน 263 จุด ตัวอย่าง Python README 3/3 และ whitespace/EOF ของไฟล์ R4 ใช้ `node` กับ Mermaid grammar 10.9.3 ตรวจ syntax 5/5 ด้วย DOM adapter สำหรับป้ายข้อความธรรมดา ผลตรวจ local Exit 0
- **Owner Final Gate** Full Suite inventory 322 methods (12 methods รอ Owner) ตรวจ Candidate Worktree และ Checkout จริงตาม Source Integrity ยังไม่มีหลักฐาน Remote CI หรือ Merge ของ TASK-022 Linux, Windows, Clean Clone และ GitHub Mermaid rendering เป็น `NOT_TESTED`

### H-093 — `feat/v0.1-contextual-conversation` / TASK-022-R5

- 2026-12-02 · `OWNER_CONVERSATION_FAILURES_ANALYZED_AND_REFINEMENT_READY_FOR_REVIEW` · Owner ยังไม่อนุมัติปิด TASK-022 และคง unchecked, TASK-021 checked ตามหลักฐานเดิม Manual Review TASK-012 Pending 32/32
- **Owner evidence** 39 Turns, generic fallback 25, longest fallback 11 ใน Session เดียว เป็น exploratory observation งาน R5 ใช้เฉพาะ 33 กรณีที่อนุญาต แยกจากผลเดิม
- **Runtime** ใช้ activity slots สำหรับ motion/time/aspect/polarity/modality, อ่านจำนวนกับลักษณนามใน Turn ปัจจุบัน และแยกขอความช่วยเหลือจากคำแนะนำเฉพาะเรื่อง ใช้ OPEN/CAUSE เดิมกับคำบอกกิจกรรมและเพิ่ม NAME_OWNER ใน catalog OPEN/DETAIL เพื่อกลับไปตอบชื่อโดยอ่าน Name Memory เดิมตามหลักฐาน คง authorization, receipt, อายุกลไกบริบท และ Legacy API [งานวิจัยและ R5 contract scope](reports/contextual-conversation-r5.md)
- **ผล Agent review** Owner-derived fallback 26→3/33, กรอบสารหลัก 5→30/30 ตาม oracle ที่แยก 3 รูปรออนุมัติ R4 replay 134 Turns คงคะแนนเดิม Fresh 9/12 กลุ่มหรือ 22 Turns ทั้งชุด ช่องว่างหลักคือ segment/grammar ของกิจกรรมที่หลากหลาย คำขอพร้อมส่วนเติมเต็ม รูปจำนวน และการตั้งชื่อที่อยากให้เรียก
- **Verification** CPython 3.14.8 / macOS arm64 regression ที่ไม่เรียก Git 316/316 ใน 0.721s, Live 4/4 ใน 0.743s, Mandatory 18 methods / 161 subtests และ 50 conversations / 108 Turns, negative controls 6/6, R5 เพิ่ม 6 methods / 53 subtests, Draft 2020-12 schema 3/3, valid payload 4/4, invalid v3 ปฏิเสธ 16/16, protected 6/6 และ frozen 6/6 [ผลตรวจและไฟล์](reports/contextual-conversation-r5.md#verification)
- **Documentation Consistency และ Architecture Diagram Review** เทียบ Clause Grammar, pending/name recall แบบอ่านอย่างเดียว, publication และ Feedback กับซอร์ส ตรวจ Markdown 3 ไฟล์ ลิงก์ภายใน 255 จุด ตัวอย่าง Python README 3/3, syntax 5 ไฟล์ Python และ whitespace/EOF ของส่วนแก้ Mermaid 10.9.3 parse ผ่าน 5/5 ใช้ DOM adapter ขั้นต่ำสำหรับป้ายข้อความธรรมดา Exit 0
- **Owner Final Gate** Full Suite inventory 328 methods มี 12 methods รอ Owner รัน Candidate Worktree และ Checkout จริง Human Evaluation ที่มี rubric, Linux, Windows, Clean Clone, Remote CI และ GitHub Mermaid rendering ยังไม่มีหลักฐานเพิ่ม

### H-094 — `feat/v0.1-contextual-conversation` / TASK-022-R6

- 2026-12-02 · `THAI_LINGUISTIC_FOUNDATION_AND_GENERALIZATION_ARCHITECTURE_READY_FOR_REVIEW` · Owner ยังไม่พอใจความครอบคลุมและความเป็นธรรมชาติ ให้ศึกษาจากระดับรูปเขียนถึงบริบทและประเมินความหมายเมื่อเปลี่ยนรูปภาษา TASK-022 unchecked, TASK-021 checked ตามเดิม Manual Review TASK-012 Pending 32/32
- **นโยบายและทิศทาง** เพิ่ม [Linguistic Generalization & Evaluation Integrity](AGENTS.md#linguistic-generalization--evaluation-integrity) เสนอ Pilot แบบ shadow ที่คง Raw/NFC, เปิด lexical alternatives ตาม construction และวัด invariance, contrasts, OOV และ multi-turn ก่อนเสนอเปลี่ยนเส้นทาง production แยก Owner-only held-out และ Human Evaluation ออกจากชุดที่ Agent ปรับปรุง [สถาปัตยกรรมและแผนทดสอบ](docs/thai-generalization-architecture-r6.md)
- **หลักฐานปัจจุบัน** พบ compositional slots ที่ใช้งานจริงใน event, possession และ contextual answers ขณะที่ WH time slot, degree/negation scope, การอ่านบางส่วนเมื่อมี OOV และ question mark ใน short act ยังไม่ครอบคลุม Probe 32 กลุ่ม / 36 Turns ตรง 19, บางส่วน 1, ไม่รองรับ 12 คู่ตรวจเพิ่มพบ «โอเค?» ตีความเป็น ACK ไม่ใช้คะแนนเหล่านี้แทนคุณภาพการสนทนาทั่วไป [ผลและ Expected Results](reports/thai-generalization-r6.md)
- **ทวน R5 assertion** ข้อคาดหวังหลักว่า hypothetical ยังไม่เป็น fact และต้องรู้จักสอง frame คงเดิม เกณฑ์สถานะทางเทคนิคเปลี่ยนจริงจาก COVERED ไปตรวจ `MISSING_TARGET` เนื่องจากประธานที่ละไว้ คง assertions ของ frame mode ทั้งสองและ state ว่าง [oracle ที่ทวน](tests/test_owner_conversation.py#L130)
- **Local verification** CPython 3.14.8 / Unicode 16.0.0 / macOS arm64 Regression ที่ไม่เรียก Git 316/316 (0.751s), Live 4/4 (0.751s), Mandatory 18 methods / 161 subtests และ 50 conversations / 108 Turns Full inventory 328 มี 12 methods ของ Development Runner รอ Owner ชุดข้อมูล 6/6 และ manifest ของ Runtime, Tests, Reports และ Contracts เดิมตรงค่าเปิดงาน
- **Documentation Consistency และ Architecture Diagram Review** ตรวจ Markdown 5 ไฟล์ ลิงก์ภายใน 291 จุด Python examples 4/4 และ expectation locks 2/2 รวม trailing whitespace/EOF ตรวจ Mermaid 10.9.3 syntax 6/6 ด้วย DOM adapter สำหรับป้ายข้อความธรรมดา เทียบ Current Architecture กับ Runtime จริง และ Proposed กับขอบ shadow pilot รอบแรกตัวอย่าง replay อ่านตารางผลซ้ำจนได้ 39 แถว แก้ให้ parser อ่านเฉพาะ expectation lock และรันได้ 36 Turns ตรงเกณฑ์
- **Owner review** รออนุมัติขอบ Pilot, เกณฑ์ safety/latency, แผน sealed evaluation และสัญญา preferred address, colloquial correction, contextual BOT_CAPABILITIES ไม่มีผล Human Evaluation, held-out, Candidate Worktree, CI หรือ Merge เพิ่ม Linux, Windows, Clean Clone และ GitHub Mermaid rendering เป็น `NOT_TESTED`

### H-095 — `feat/v0.1-contextual-conversation` / TASK-022-R7

- 2026-12-02 · `COMPOSITIONAL_THAI_LANGUAGE_PILOT_READY_FOR_EVALUATION` · Experimental standalone เท่านั้น TASK-022 unchecked, TASK-021 checked ตามเดิม Manual Review TASK-012 Pending 32/32
- **Test-first และสถาปัตยกรรม** ตรึง API และ oracle ก่อน RED 8 methods / 8 missing-module errors จากนั้นใช้ TCC heuristic, local canonical alignment, trie/lattice, slot grammar, scope guards และ planner ตามผล R6 GREEN 12 methods / 98 subtests วงจร Name Memory/receipt ของ Production คงเดิมและผ่านการตรวจด้วย import guard [Pilot Contract](docs/thai-pilot-r7-contract.md)
- **Shadow** ชุด R6 เดิม 32 กลุ่ม / 36 Turns และผล 19/1/12 คงตามรายงานเดิม Pilot ตรง 28 กลุ่มและงดสรุปอย่างเหมาะสม 4 กลุ่ม Fresh 6/12 และ unsupported 6 ทำซ้ำ X01 จาก ACK เป็น CONFIRM และคืนพิกัด RAW ก่อนช่วง NFC reorder ได้ ค่า p50/p95 ของ Pilot 0.0474/0.0771 ms และ allocation peak 10,723 bytes ในภาระงาน 47 ข้อ ตัวเลขไม่ใช้รับรองความครอบคลุมหรือความเป็นธรรมชาติทั่วไป [ผลและข้อจำกัด](reports/thai-pilot-r7.md)
- **Baseline และสัญญาค้าง** R5 assertion ของ hypothetical เปลี่ยน COVERED → MISSING_TARGET ตาม H-094 คงการตรวจสอง scoped frames และการไม่สร้าง fact ยังรอ Owner เรื่อง preferred form of address, colloquial correction และ contextual BOT_CAPABILITIES ไม่มี threshold สำหรับ Production ที่กำหนดจากคะแนน R7
- **Verification** CPython 3.14.8 / macOS arm64 Regression ไม่เรียก Git 328/328 (0.768s), Live 4/4 (0.745s), Mandatory 50 conversations / 108 Turns / 161 subtests, negative controls 6/6, dataset 6/6 และ hashes เดิมของ Production, Tests, Reports และ Contracts ตรงครบ Full Suite inventory 340 methods มี 12 methods รอ Owner [ผลตรวจ](reports/thai-pilot-r7.md#verification)
- **Documentation Consistency และ Architecture Diagram Review** ตรวจ Markdown 4 ไฟล์ ลิงก์ภายใน 270 จุด ตัวอย่าง 5 ตัวอย่าง syntax 9 ไฟล์ Python และ expectation locks 2/2 ตรวจ whitespace/EOF และ Mermaid syntax 7/7 ด้วย Mermaid 10.9.3 และ DOM adapter ขั้นต่ำ เทียบ flow Production และ Pilot กับซอร์สจริง ตรวจ Feedback Draft 2020-12 3 schemas, valid 4/4, rejected v3 9/9
- **Owner gate** Owner ใช้ aggregate-only CLI บนชุด sealed ที่เก็บภายนอก workspace ของ Agent ได้ในอนาคต ใช้ Candidate Worktree และ Checkout จริงสำหรับ Full Suite ตาม Source Integrity Gate ไม่มีผล Human Evaluation, sealed held-out, Linux, Windows, Clean Clone, GitHub Mermaid rendering หรือ Remote CI ใหม่

### H-096 — `feat/v0.1-contextual-conversation` / TASK-022-R8

- 2026-12-02 · `COMPOSITIONAL_THAI_PILOT_EXPANDED_READY_FOR_INDEPENDENT_EVALUATION` · Pilot เป็น Experimental/Standalone, TASK-022 unchecked, TASK-021 checked, Manual Review TASK-012 Pending 32/32
- **Test-first และการเปลี่ยนแปลง** ตรึง oracle ก่อน RED 7 methods / 17 failures / 17 errors เพิ่ม multi-WH, scope/negation, lexical variants, partial spans และ relations ที่อ้าง acts/evidence มี interactive CLI แยกจาก Production GREEN รวม R8 8 methods / 28 subtests คง R7 12 methods / 98 subtests [Contract และ Owner gate](docs/thai-pilot-r8-contract.md)
- **ผล Shadow และ performance** R6 28 ตรง / 4 appropriate abstention หรือ partial คงเดิม R7 fresh เดิม R8 อ่านตรง 11/12 และคงความกำกวมอย่างเหมาะสม 1/12 เพิ่มจาก 6/12 เดิม Fresh R8 6 ตรง, 1 partial, 1 abstention, 4 unsupported. Pilot p50/p95 0.0552/0.0905 ms บน 47 ข้อ และวัด Python allocation กับ process RSS แยกกัน [ผลจริง](reports/thai-pilot-r8.md)
- **Verification** Regression ที่ไม่เรียก Git 336/336 ใน 0.768s และ Live 4/4 ใน 0.748s Mandatory 50 conversations / 108 Turns / 161 subtests และ negative controls 6/6 Full Suite inventory 348 มี 12 methods รอ Owner ปฏิเสธ import Pilot ใน Production smoke แล้วได้ผลเดิม เปิด Experimental CLI ผ่าน PTY จริงและตรวจ EOF/aggregate-only บนข้อมูลสมมติ
- **Documentation และ architecture gate** ตรวจ Markdown 4 ไฟล์ ลิงก์ 266 จุด ตัวอย่าง Python 4 ตัวอย่าง syntax 11 ไฟล์ และ Mermaid 10.9.3 parse 7/7 ด้วย DOM adapter ขั้นต่ำ เทียบเส้นทาง Production/Pilot ตามซอร์ส ตรวจ hashes Production และเอกสาร/เทสต์เดิม รวม Protected Datasets 6/6 และ Draft 2020-12 ผ่าน Feedback 3 schemas, valid reports 4/4 และ rejected mutations 9/9
- **Owner gate** เสนอ candidate provider ผ่าน Analyzer/Context Adapter เดิมหลัง independent evaluation รอ Owner ยืนยันเกณฑ์ ขอบเขต rollout และ pending amendments ไม่มี sealed held-out, Human Evaluation, Remote CI, Linux, Windows, Clean Clone หรือ GitHub Mermaid rendering ใหม่

### H-097 — `feat/v0.1-contextual-conversation` / TASK-022-R9

- 2026-12-02 · `THAI_ORTHOGRAPHIC_ROBUSTNESS_PILOT_READY_FOR_OWNER_EVALUATION` · Experimental/Standalone, TASK-022 unchecked และ Manual Review TASK-012 Pending 32/32.
- **Research และ Runtime** ศึกษา PyBot แบบ static จาก revision เดิมและงานวิจัยไทย เพิ่ม spelling candidates จาก project lexicon สำหรับหนึ่ง edit ต่อคำ เก็บ RAW/NFC และ evidence รายตำแหน่ง ใช้ grammar ตรวจ scope, valency และคำอ่านแข่งขัน รักษาสิทธิ์ของคำอ่านเดิม ขยาย expressive repetition และเพิ่ม aggregate-only evaluator protocol 3 แบบเลือกใช้ [สัญญาและ Owner protocol](docs/thai-pilot-r9-contract.md) · [งานวิจัยและวิธีเลือกกลไก](reports/thai-pilot-r9.md#research-และการเลือกกลไก)
- **Test-first และผลจริง** R9 RED 9 methods / 13 failures / 31 errors พบป้ายวรรณยุกต์ผิดชนิดใน oracle ใหม่ แก้ตาม NFC และเพิ่ม substitution contrast. GREEN Pilot R7–R9 31/31. Shadow เทียบ R8 คง R6 28/3/1, R7 fresh 11/1 และ R8 fresh 6/1/1/4. Fresh สองรอบอ่านคำผิดตรง 7/9 และ 2/2, overcorrection 0/9 และ 0/2, พบ wrong speech act 1/18 ในรอบแรก [ผลและข้อจำกัด](reports/thai-pilot-r9.md#fresh-results-และ-evaluation-integrity)
- **Engineering** บน 47 ข้อเดิม p50/p95 0.0545/0.0912 ms เทียบ R8 แบบ paired 0.0535/0.0870 ms. จำกัดงบ spelling และตัดการขยายเส้นทางที่ไม่มีทางครบ กรณี 13 edits ที่เคย ABSTAIN ผ่านครบหลังแก้. Pilot CLI แสดงผลและเหตุผลต่อบรรทัดโดยเริ่ม context ว่าง [Performance](reports/thai-pilot-r9.md#performance)
- **Local verification** CPython 3.14.8 / macOS arm64, regression ไม่เรียก Git 347/347 (0.809 s), Live 4/4 (0.770 s), PTY/EOF, Production import guard และ evaluator synthetic CLI ผ่าน. Feedback 3 schemas, valid 4/4 และ invalid v3 ปฏิเสธ 9/9. Protected Datasets 6/6 และ frozen evidence ตรง manifest. Full Suite inventory 359 methods มี 12 ที่ Owner ต้องรันเอง [Verification และไฟล์สะสม](reports/thai-pilot-r9.md#verification)
- **Documentation Consistency และ Architecture Diagram Review** ตรวจ Markdown 4 ไฟล์, 272 local links/anchors, Python examples 4/4, Bash syntax 7/7, Python syntax 12 ไฟล์ และ Mermaid 10.9.3 syntax 7/7. เทียบเส้นทาง Production, Shadow context และ Pilot spelling/reparse กับซอร์ส.
- **Owner gate** ให้ Owner ทดลองข้อความของตนและวัด semantic correctness กับ overcorrection ด้วย sealed protocol ก่อนพิจารณา integration โดยเฉพาะคลาส OOV ที่คล้ายคำจริงและคำถามภาษาพูดที่อ่านเป็น statement. Pending preferred address, colloquial name correction และ contextual BOT_CAPABILITIES คงตามสัญญา. Git และ Owner Full Suite รอหลักฐาน Commit/Push; Remote CI และ Merge รอหลักฐานแยกกัน. Linux, Windows, Clean Clone และ GitHub Mermaid rendering เป็น `NOT_TESTED`.

### H-098 — `feat/v0.1-contextual-conversation` / TASK-022-R10

- 2026-12-02 · `THAI_PILOT_CROSS_BOUNDARY_ROBUSTNESS_READY_FOR_OWNER_TESTING` · Experimental/Standalone, TASK-022 unchecked และ Manual Review TASK-012 Pending 32/32.
- **Owner observation และ Runtime** ทำซ้ำ R9 ผ่าน API, pipe และ PTY พบ `อ` U+0E2D ที่ [4,5) กั้น WH กับ ABILITY และอยู่นอก window แบบคำเดียว สาเหตุที่ RAW ของ Owner มีอักขระนี้ยังไม่ยืนยัน. เพิ่ม boundary edits ที่อิงกลุ่มคำและ grammar, รักษา actor ที่ละไว้ และอ่าน «หรือป่าว» เป็น CONFIRM [สัญญา](docs/thai-pilot-r10-contract.md) · [Controlled reproduction](reports/thai-pilot-r10.md#controlled-reproduction-และต้นเหตุ)
- **UI** ค่าเริ่มต้นใช้คำตอบ Planner และพรอมต์ `คุณ:` พร้อม /help /debug /trace /json /exit. ใช้ banner header ร่วมกับ Production และทดสอบการพิมพ์ไทย Backspace cursor movement Ctrl+C Ctrl+D และ EOF ทาง PTY [Interactive Pilot](reports/thai-pilot-r10.md#interactive-pilot)
- **Test-first และ Exploratory** R10 RED 19 failures / 5 errors จาก 6 methods, GREEN Pilot 39/39 รวม R10 8 methods / 36 subtests. R6–R8 replay ตรง R9 snapshot และ R9 fresh เปลี่ยนเฉพาะ F13 จาก STATE เป็น CONFIRM. รอบแรกพบ overcorrection ของ expressive form 1/7 และแก้ด้วย exact expressive path. Replay 14 ข้อและ fresh อีก 5 ข้อหลัง freeze อ่านความหมายตรง 9/9 ข้อที่มี edit และคงรูป 10/10 ที่มี negative gold [ผลและข้อจำกัด](reports/thai-pilot-r10.md#test-first-และผล-fresh)
- **Performance และ verification** 47 ข้อเดิม p50/p95 R9 0.0545/0.0900 ms → R10 0.0563/0.0953 ms. Regression ไม่เรียก Git 355/355, Live 4/4, protected datasets 6/6 และ frozen reports/oracles ตรง manifest. Feedback schemas 3/3, valid 4/4, invalid v3 ปฏิเสธ 9/9. Full Suite inventory 367 methods มี 12 ที่ใช้ Git. Relocated startup รอบแรกไม่พบ module banner ที่แยกใหม่ แก้โดยเก็บ helper ใน `run_chat.py` แล้ว Live ผ่าน [Performance](reports/thai-pilot-r10.md#performance-และงบ) · [Verification และไฟล์สะสม](reports/thai-pilot-r10.md#verification)
- **Documentation Consistency และ Architecture Diagram Review** 4 Markdown files, 274 local links/anchors, README Python 4/4, Bash syntax 6/6, Python syntax 12 files และ Mermaid 10.9.3 syntax 7/7 ผ่าน. ตรวจ edge ของ UI command, exact/repair, Planner และ Shadow context เทียบซอร์ส.
- **Owner gate** Owner ทดลอง Pilot และตรวจขอบคำกับคำถามที่พบจริงได้โดยใช้โหมด trace หรือ JSON. Production ยังใช้ Name Memory และ publication authority ตามสัญญาเดิม. รอ Owner Full Suite, Commit/Push, Remote CI และ Merge ตาม gate แยกกัน. Linux, Windows, Clean Clone และ GitHub Mermaid rendering เป็น `NOT_TESTED`.

### H-099 — `feat/v0.1-contextual-conversation` / TASK-022-R11

- 2026-12-02 · `THAI_LEXICAL_AND_SEMANTIC_FOUNDATION_REFINED_READY_FOR_OWNER_TESTING` · Pilot Experimental/Standalone, TASK-022 unchecked และ Manual Review TASK-012 Pending 32/32.
- **Runtime และ Owner cases** คลัง 129 → 158 entries, 127 → 150 forms และ 2 → 8 forms หลาย sense. แยก lexicon/valency และเพิ่มกรอบ identity แบบ read-only, attributes, possession, acquisition, desire/preference, motion, permission/skill และ requests. Planner ตอบ «คุณชื่อไร» และ «คุณทำไร» โดยใช้ ADDRESSEE พร้อมแสดง lexical witness และ planner basis ใน /debug. คงคำอ่านและ evidence ของ R9/R10 และ Name Memory authority เดิม [สัญญา](docs/thai-pilot-r11-contract.md) · [Lexical audit](reports/thai-pilot-r11.md#lexical-audit-และกลไก)
- **Research** ใช้ Thai PUD, งาน potential/motion และ PyBot ที่ revision เดิมศึกษาวิธีแยก sense และ answer shape. ศึกษา license และคุณภาพของฐาน headwords, treebanks, WordNet และ social text เสนอ offline review และ subset ที่มี provenance ให้ Owner พิจารณาก่อน import [ข้อเสนอทรัพยากร](reports/thai-pilot-r11.md#reference-research-และข้อเสนอทรัพยากร)
- **Test-first และ Fresh** RED 35 failures / 9 errors, GREEN Pilot 49/49. Shadow R6/R7/R10 คง projection ด้านความหมาย. R8 E02 ได้ continuative และ R9 F12 รับกรรมจดหมาย. Agent review ชุด 16 + 7 ข้อตรงเต็ม 9/16 + 5/7, เหมาะสมที่จะงดสรุป 4/16 + 2/7 และตอบตรง 13/16 + 6/7. ยังขาด WH หลัง noun คำกร่อนบางรูป และการระบุคำอ้างในคำตอบให้ตรง frame [ผล Fresh](reports/thai-pilot-r11.md#ผล-test-first-และ-fresh)
- **Performance และ verification** workload เดิม 47 ข้อ p50/p95 0.0560/0.0952 → 0.0654/0.1069 ms. Typo และ ambiguity stress มีต้นทุนเพิ่มในรอบนี้และยังจำกัดด้วย budget. Regression ไม่เรียก Git 365/365, Live 4/4, Protected Datasets 6/6, Feedback schemas 3/3, evaluator protocols 2/3 ผ่าน fixture และ Production import guard ผ่าน. Full Suite inventory 377 methods มี 12 ที่ใช้ Git [ผลตรวจและไฟล์](reports/thai-pilot-r11.md#interactive-performance-และ-verification)
- **Documentation Consistency และ Architecture Diagram Review** ตรวจ 4 Markdown files, 282 local links/anchors, README Python 4/4, Bash syntax 6/6, Python syntax 13 files และ Mermaid 10.9.3 syntax 7/7. เทียบลูกศร lexical resources, exact/repaired paths, contextual input และ Planner/Inspector กับ Runtime.
- **Owner gate** ให้ทดลองสำนวนที่คิดเองด้วย /debug และใช้ sealed protocol เดิมวัด sense และ pragmatic response ก่อนตัดสิน external subset หรือเปลี่ยนเส้นทาง. รอ Owner Full Suite และหลักฐาน Commit/Push, CI, Merge แยกกัน. Linux, Windows, Clean Clone และ GitHub Mermaid rendering เป็น `NOT_TESTED`.

### H-100 — `feat/v0.1-contextual-conversation` / TASK-022-R12

- 2026-12-03 · `THAI_LEXICAL_KNOWLEDGE_BASE_READY_FOR_RESOURCE_EXPANSION` · Pilot Experimental/Standalone, TASK-022 unchecked, TASK-012 Manual Review Pending 32/32. Owner กำหนดทิศทางคลังคำขนาดใหญ่ แยกจากการประมวลผลและใช้ซ้ำได้.
- **Architecture และ coverage** authoritative JSONL แยก source, lexeme, sense, form, relation และ valency. Immutable snapshot ใช้ร่วมกับ lexer, spelling และ grammar. คลัง 193 bindings / 183 surfaces / 182 senses มี 8 lexical-only senses. Loader ตรวจ schema, NFC, duplicates, rights attestation และ references. Owner เพิ่มไฟล์เสริมแบบ local ด้วย `--lexicon` และทดสอบผ่าน /debug หรือ /json [สัญญาและตัวอย่าง](docs/thai-pilot-r12-contract.md).
- **Research** ตรวจ NECTEC LEXiTRON 2.0 CSV และ license ใน ZIP, Thai WordNet/OMW v1 และ PyThaiNLP ราย artifact. อ่าน PyBot lexicon, index และ lookup ใน revision เดิม. เสนอ CC0 `words_th.txt` เป็น candidate lexical-only รอ Owner อนุมัติ license/provenance และขอบนำเข้า [ผลเทียบสิทธิ์](reports/thai-pilot-r12.md#external-resources-และ-license-evidence).
- **Test-first และ Fresh** R12 RED 2 failures / 9 errors รอบแรก, GREEN Pilot R7–R12 57/57 รวม R12 8 methods / 26 subtests. Replay รักษาคะแนน R11 และ F21 มี lexical evidence ของ «นิยาย» เพิ่ม. Fresh 16 ข้อรู้รูปครบ 15, semantic ตรงเต็ม 9, งดสรุปเหมาะ 6, ไม่มี skill mapping 1. ป้องกัน false partial EAT ของ «กินเวลา» [Lexical coverage และ Fresh](reports/thai-pilot-r12.md#inventory-validation-และ-semantic-coverage).
- **Scalability และ local gate** Synthetic สูงสุด 50,225 bindings ให้ p50/p95 0.0823/1.0630 ms บนชุดคงที่, max RSS 245,448,704 bytes รวม harness. Protected Datasets 6/6, Feedback schemas 3/3, regression ไม่เรียก Git 373/373, Live 4/4 และ Production import guard ผ่าน. Full Suite inventory 385 methods มี 12 ที่ใช้ Git [Scalability](reports/thai-pilot-r12.md#scalability-และ-performance) · [Verification และไฟล์](reports/thai-pilot-r12.md#verification-และไฟล์สะสม).
- **Documentation Consistency และ Architecture Diagram Review** ตรวจ Markdown 4 files, links/anchors 286, README Python 4/4, Bash syntax 8/8, Python syntax 15 files และ Mermaid 10.9.3 syntax 7/7. รันตัวอย่าง supplement ผ่าน importer และ Pilot ได้ 3/3 พร้อมหลักฐาน. ตรวจ flow JSONL → shared snapshot → lexer/spelling/grammar เทียบซอร์ส.
- **Owner gate** รออนุมัติแหล่งข้อมูลราย artifact และแผนคัด sense ก่อนนำเข้า. Owner Full Suite, Commit/Push, CI และ Merge ยังรอหลักฐานแยกกัน. Linux, Windows, Clean Clone, Embedded และ GitHub Mermaid rendering เป็น `NOT_TESTED`.

### แบบบันทึกผล Branch (คัดลอกเมื่อเริ่มงาน ไม่ใช่ผลจริง)

```markdown
### H-XXX — `<branch>` / <task-id>

- วันที่และสถานะ
- เป้าหมาย ขอบเขต เกณฑ์ ไฟล์ และเหตุผล
- คำสั่ง สภาพแวดล้อม ผลจริง และหลักฐาน
- ข้อผิดพลาด การแก้ไข และข้อจำกัด
- ความพร้อมก่อน Commit/Push, Remote CI และ Merge ตามหลักฐาน Owner
- งานถัดไปและเหตุผล
```

### H-101 — `feat/v0.1-contextual-conversation` / TASK-022-R13

- 2026-12-03 · `LARGE_SCALE_THAI_VOCABULARY_INTEGRATED_READY_FOR_OWNER_EVALUATION` · Pilot Experimental / Standalone, TASK-022 unchecked, TASK-012 Manual Review Pending 32/32.
- **Owner approval และ resources** นำเข้าเฉพาะ PyThaiNLP `words_th.txt` ที่ pinned revision และ CC0-1.0 ตาม license รายไฟล์. รับ 60,965 จาก 62,109 records หลังตรวจ SHA-256, UTF-8, NFC และขอบเขตรูปไทย. เก็บต้นฉบับและ manifest เพื่อสร้าง index ซ้ำ. เพิ่มสาม project-owned grounded senses แยกจากคลังรูปคำ. [Manifest](experiments/thai_pilot/third_party/manifest.json) · [สัญญา R13](docs/thai-pilot-r13-contract.md)
- **Runtime** แยก sorted read-only recognition index จาก semantic snapshot, trie, spelling และ grammar. L1 มาพร้อมพิกัด RAW/NFC และที่มาใน Inspector. Diagnostic hint ไม่เข้าการตัดสิน frame. เมื่อ enumeration เกินงบ Inspector งดแสดง L1 pass, semantic budget exhaustion ยังคง ABSTAIN. Production Terminal ใช้เส้นทาง Session เดิม.
- **Evaluation** A/B core ตรง 12/12, lexical target spans 2/5 → 5/5. Fresh รอบแรกพบการแสดงรูปชื่อใน Debug จึงเพิ่ม guard และ re-freeze. Replay/Fresh รอบท้าย semantic เต็ม 5/16, partial 1/16, abstention 9/16 และ unsupported 1/16. R12 workload p95 1.092 → 1.082 ms, R13 0.176 → 0.672 ms. Actual process max RSS 42.17 MB หลังโหลดคลังจริง. R12 synthetic rich snapshot ใช้คนละ workload และข้อมูล. [ผล A/B และข้อจำกัด](reports/thai-pilot-r13.md#ab-และ-fresh-results) · [Timing และ RSS](reports/thai-pilot-r13.md#performance-และ-memory)
- **Local gates** Pilot 63/63, regression ที่ไม่เรียก Git 379/379, Live 4/4, Protected Datasets 6/6, Feedback schemas 3/3, และ Production import guard ผ่าน. Documentation Consistency ตรวจคำสั่ง, local links และ anchor. Architecture Diagram Review เทียบเส้นทางจริงและ parse Mermaid 10.9.3 ได้ 7/7. Full Suite inventory 391 methods มี 12 รอ Owner.
- **Owner gate** ให้ประเมิน semantic correctness และ overcorrection ด้วย aggregate-only protocol เดิมก่อนขยายแหล่ง semantic และพิจารณา integration. Full Suite, Commit/Push, CI และ Merge ต้องมีหลักฐานแยกกัน. Linux, Windows, Clean Clone, Embedded และ GitHub rendering เป็น `NOT_TESTED`. [Verification และไฟล์สะสม](reports/thai-pilot-r13.md#verification-และไฟล์สะสม)

### H-102 — `feat/v0.1-contextual-conversation` / TASK-022-R14

- 2026-12-03 · `THAI_SEMANTIC_KNOWLEDGE_BASE_READY_FOR_OWNER_EVALUATION` · TASK-022 unchecked และ TASK-012 Manual Review Pending 32/32. Pilot Experimental / Standalone. Production Terminal ใช้เส้นทาง Session เดิม.
- **Resources** Thai WordNet จาก OMW release v2.0 ใช้ PWN 3.0 offsets. หลังตรวจ hash, NICT license, UTF-8, NFC และ quarantine มี 82,499 lemmas / 95,512 associations / 73,346 synsets / 0 explicit graph edges. เก็บต้นฉบับและ notices. PyThaiNLP 60,965 forms และผล R13 คงตามที่ตรึง. [Manifest](experiments/thai_pilot/third_party/thai_wordnet/manifest.json)
- **Architecture** ใช้ read-only packed forward/reverse indices สำหรับ associations และแสดง provenance, exact/broader mapping กับทางเลือกที่ unresolved. คลังโครงการ 185 grounded senses. Grammar ใช้ reviewed IS_A เพื่อรับช่วง compatibility, เก็บ concept path และคืน ABSTAIN เมื่อ semantic candidates เกินงบ. Spelling ซ่อม duplicate marks ตรงส่วน unknown ของ grounded compound เมื่อ grammar รองรับ. [สัญญา R14](docs/thai-pilot-r14-contract.md)
- **Evidence** Paired exact lexical targets 10/10 ทั้ง A/B, WORDNET association 0/10 → 10/10 และ complete semantic frames 2/16 → 10/16. Final exploratory 8/19 full, 7/19 appropriate abstention และ 4/19 construction gaps. RSS max 77.84 MB หลังลดจาก 110.41 MB ใน R14 prototype. [ผลและข้อจำกัด](reports/thai-pilot-r14.md#ab-และผลสำรวจ) · [Benchmark](reports/thai-pilot-r14.md#performance-และ-memory)
- **Quality gates** Pilot 72/72, Regression 388/388, Live 4/4, Protected Datasets 6/6, Feedback schemas 3/3, Mermaid 7/7 และ Documentation Consistency ผ่าน. Full Suite inventory 400 methods มี 12 รอ Owner. Owner ใช้ aggregate-only protocol 2/3 ตามเดิม. Clean Clone, Linux, Windows, Embedded, GitHub render, Remote CI และ Merge ยังไม่มีผลรอบนี้. [Verification](reports/thai-pilot-r14.md#verification-และไฟล์สะสม)

### H-103 — `feat/v0.1-contextual-conversation` / TASK-022-R15

- 2026-12-03 · `THAI_SEMANTIC_GRAPH_AND_CONCEPT_GENERALIZATION_READY_FOR_REVIEW` · TASK-022 unchecked, TASK-012 Manual Review Pending 32/32, Pilot Experimental / Standalone. Production Terminal ใช้เส้นทาง Session เดิม.
- **Research และทรัพยากร** ตรวจ Princeton WordNet 3.0 archive พร้อม SHA-256 และ license ทางการใน RAM. Thai WordNet raw IDs ตรง offset/POS 73,350/73,350. เสนอ `data.noun` และ `LICENSE` รอ Owner; กราฟที่ใช้อยู่เป็น project-owned เท่านั้น. [ข้อเสนอและสิทธิ์](docs/thai-pilot-r15-princeton-review.md)
- **Architecture** Shared snapshot ตรวจ directed typed edges, references, cycles และ slot policies. สืบทอดเฉพาะ reviewed roles เช่น DRINK กับเครื่องดื่มและ USE กับอุปกรณ์. คลังมี 215 senses (202 grounded) และ 21 project relations. Debug แสดง selected/competing synsets พร้อม path ที่ใช้จริง. Grammar เก็บ scope ของ modal MOVE; spelling ซ่อม duplicate mark โดยคง prefix; Planner ใช้ข้อมูลบทบาทระบบกับคำถาม. [สัญญา R15](docs/thai-pilot-r15-contract.md)
- **Evidence** A/B/C/D/E ได้ความหมายเต็ม 3/4/9/7/12 จาก 16 ข้อ. Fresh สุดท้าย 14/22 full, 5/22 appropriate abstentions และ 3/22 unsupported constructions. Planner บน E parse เดียวกัน 8/12 → 12/12 บน paired cases. RSS peak 77.37 → 77.41 MB และ p95 บน workload R14 0.205 → 0.216 ms. [ผลและข้อจำกัด](reports/thai-pilot-r15.md#ablation-และ-fresh) · [Performance](reports/thai-pilot-r15.md#performance)
- **Quality gates** Pilot 77/77, regression 393/393, Live 4/4, Protected Datasets 6/6, Feedback schemas 3/3, Mermaid 7/7 และ Documentation Consistency ผ่าน. Full Suite inventory 405 methods มี 12 รอ Owner. Aggregate-only protocol 2/3 พร้อม final fingerprint ในรายงาน. Linux, Windows, Clean Clone, GitHub rendering, Embedded, Remote CI และ Merge ยังไม่มีผลรอบนี้. [Verification](reports/thai-pilot-r15.md#verification-และไฟล์สะสม)

### H-104 — `feat/v0.1-contextual-conversation` / TASK-022-R16

- 2026-12-03 · `THAI_WORDNET_SEMANTIC_GRAPH_INTEGRATED_READY_FOR_INDEPENDENT_EVALUATION` · TASK-022 unchecked, TASK-012 Manual Review Pending 32/32 และ Pilot Experimental / Standalone. Production Terminal ใช้เส้นทาง Session เดิม.
- **Resources** Owner อนุมัติ `data.noun` และ `LICENSE` ของ Princeton WordNet 3.0. ตรวจ archive และทั้งสองไฟล์ตรง SHA-256 ใน R15. กราฟ 82,115 nodes / 213,228 typed pointers. Thai noun alignment 57,043/57,043; 16,303 filtered IDs นอก POS คำนาม. [Manifest](experiments/thai_pilot/third_party/princeton_wordnet/manifest.json) · [License](experiments/thai_pilot/third_party/princeton_wordnet/LICENSE)
- **Architecture** Packed index เก็บ raw semantic pointers โดยแยกจาก project graph. Reviewed role anchors ใช้คัด exact noun senses เพื่อเสนอ grammar reparse. เดิน taxonomy แบบมีงบและเก็บทางเลือกที่แข่งขันกัน. R16 ยังรักษา 202 project-grounded senses. เพิ่มคำถามสองกรรมผ่าน event grammar เดิม. [สัญญา R16](docs/thai-pilot-r16-contract.md)
- **Evidence** A/B/C/D/E ตีความครบ 0/0/6/8/8 จากชุดช่องว่าง R15 จำนวน 16 ข้อ. Fresh 8/20 full, 8/20 appropriate abstention, 4/20 unsupported. RSS peak 78.14 → 103.30 MB และ p95 workload เดิม R15 0.225 → 0.421 ms. [ผลจริงและข้อจำกัด](reports/thai-pilot-r16.md)
- **Gates** Pilot 83/83, regression 399/399, Live 4/4, Protected Datasets 6/6, Feedback schemas 3/3 และ Documentation/Architecture review ผ่าน. Full Suite inventory 411 methods มี 12 รอ Owner. ให้ Owner ทดลองและประเมินด้วย aggregate-only protocol 3 ก่อนพิจารณาขยายหรือเชื่อมต่อ Production. Linux, Windows, Clean Clone, Embedded, GitHub rendering, Remote CI และ Merge เป็น `NOT_TESTED`. [Owner evaluation receipt](reports/thai-pilot-r16-manifest.json)

### H-105 — `feat/v0.1-contextual-conversation` / TASK-022-R17

- 2026-12-03 · `THAI_SEMANTIC_TO_RESPONSE_FOUNDATION_REFINED_READY_FOR_OWNER_REVIEW` · TASK-022 unchecked, TASK-012 Manual Review Pending 32/32. Pilot Experimental / Standalone และ Production Session ใช้เส้นทางเดิม.
- **Owner Full Suite R16: FAILED** 411 methods / 4.187 s / 9 failures / 2 errors ใน Development Runner. Owner พบ modified Runtime 3 ไฟล์และ untracked 3 ไฟล์ใต้ `thai_ai/`. หลักฐานสนับสนุน inventory mismatch ที่ตัวตรวจรายงานก่อนทดสอบ blob, imports และ Engine samples. READ-only diagnosis และคง Source Integrity Gate. [หลักฐานและลำดับตรวจ](reports/thai-pilot-r17.md#source-integrity-ของ-owner)
- **Semantic-to-response** เพิ่ม grounded speech act, calendar reason และ appetite compounds; grammar ประกอบ uncertainty กับ advice request. Planner ใช้ curated answer records ตาม goal และ role พร้อมแยกการเรียบเรียงเวลา ผู้ที่กล่าวถึง ทิศ และขั้ว. Standalone clarification ให้ตัวอย่างคำถามเต็ม. [สัญญา R17](docs/thai-pilot-r17-contract.md) · [ข้อเสนอ reuse Context/Publication](docs/thai-pilot-r17-context-proposal.md)
- **Evidence** Owner-derived SUPPORTED 3/9 → 9/9; คำตอบตามเกณฑ์ 1/9 → 9/9. Fresh 12/20 full, 5/20 appropriate abstention, 3/20 unsupported goals. Frozen replay core 212/212. p95 matched R16 workload 0.642 → 0.691 ms. [ผลและข้อจำกัด](reports/thai-pilot-r17.md)
- **Local gates** Pilot 87/87, Regression 403/403, Live 4/4, Protected Datasets 6/6, Feedback schemas 3/3. Documentation Consistency ผ่าน และ Architecture Diagram Review เทียบ source พร้อม Mermaid parse 7/7. Full Suite inventory 415 methods มี 12 รอ Owner. ผล Full Suite ล่าสุดที่ Owner รายงานยังเป็น FAILED ของ R16. การตรวจ Source Integrity และ Full Suite ใน candidate worktree ของ R17 รอ Owner. Linux, Windows, Embedded, Clean Clone, GitHub rendering, Remote CI และ Merge ยังไม่มีหลักฐานรอบนี้.

### H-106 — `feat/v0.1-contextual-conversation` / TASK-022-R18

- 2026-12-03 · `THAI_LANGUAGE_SYSTEMATIC_ARCHITECTURE_AND_GENERALIZATION_PLAN_READY_FOR_OWNER_REVIEW`. Owner ต้องการพัฒนาหลักภาษาให้ใช้ร่วมกันข้ามคำและ construction. TASK-022 unchecked, TASK-012 Manual Review Pending 32/32. Scope รอบนี้เป็น audit/research/planning; Pilot Experimental / Standalone และ Production Runtime คงเดิม.
- **Architecture audit** มี transfer ใน lexical slots, bounded spelling reparse, noun graph และ NLG บางกลยุทธ์. จุดจำกัดคือ modifier attachment, scope และ clause composition ที่กระจายไปตาม construction; lexical recognition ไม่ license semantics เอง. Public probes 12 คู่พบ «วิ่งช้า» มี MANNER edge แต่ได้ partial, «หยุดวิ่ง» ยังไม่มี terminative reading และ directional NLG จาก independent frames ผ่าน 4/4 ตามเกณฑ์ที่ตรึง. [ผล audit และ R6–R17](reports/thai-pilot-r18.md) · [Implemented และ Proposed architecture](docs/thai-language-architecture-r18.md)
- **Owner decision** ขออนุมัติแนวทางและลำดับ workstreams ก่อน implementation. เสนอวัด transfer แบบ family/construction/combination splits, ตรึง oracles และเพิ่ม Transfer evidence record. Reuse Session/Context Adapter/Publication ผ่าน route แบบ opt-in เมื่อมีสัญญาที่อนุมัติ. [Evaluation, plan และ policy proposal](docs/thai-generalization-evaluation-r18.md)
- **Local gates** Pilot 87/87, Regression without Git 403/403, Live 4/4, Protected artifacts 6/6 และ Feedback schemas 3/3. Documentation Consistency และ Architecture Diagram Review ผ่าน พร้อม Mermaid parse 9/9. Full Suite inventory 415 methods มี 12 รอ Owner. Owner Full Suite R16 ยัง FAILED 9 failures / 2 errors และ Source Integrity Gate คงเดิม. Linux, Windows, Clean Clone, GitHub rendering, Remote CI, Merge และการประเมินอิสระยังไม่มีผลรอบนี้.

### H-107 — `feat/v0.1-contextual-conversation` / TASK-022-R19

- 2026-12-03 · `THAI_COMPOSITIONAL_LANGUAGE_FOUNDATION_READY_FOR_GENERALIZATION_REVIEW`. TASK-022 unchecked และ TASK-012 Manual Review Pending 32/32. Pilot ยัง Experimental / Standalone; Production Runtime และ Name Memory authorization คงเดิม.
- **R18 implementation slice** คง lexical snapshot + bounded lattice แล้วเพิ่ม grounded adjuncts และ `EventComposition` ที่แยก modifiers กับ ordered operators. กรอบเดิมใช้เป็น compatibility projection. Grammar ใช้ activity และ argument slots ร่วมกัน. Planner ใช้ event content กับ Thai realization โดยรักษาขอบเขต operator และไม่ยืนยัน quoted/hypothetical propositions. [สัญญา R19](docs/thai-pilot-r19-contract.md)
- **Transfer evidence** อัปเดต AGENTS.md ตาม Owner direction. Resource-only A/B ใช้ Runtime เดียวเพิ่มคำใหม่แล้วได้ semantic+response transfer 4/4, ambiguity retained 1/1, L1-only unsupported 1/1 และ validator rejections 2/2. Fresh public ได้ full 8/12, appropriate abstention 2/12, unsupported gaps 2/12 และไม่พบ false interpretation ในชุดนี้. Scope/phase แยกตรงตาม independently defined cases. [รายงานและข้อจำกัด](reports/thai-pilot-r19.md)
- **Local gates** Pilot 96/96, Regression without Git 412/412, Live 4/4, Protected artifacts 6/6, Feedback schemas 3/3 และ Mermaid 9/9. Documentation Consistency และ Architecture Diagram Review ผ่าน. Full Suite inventory 424 methods มี 12 รอ Owner. Owner Full Suite ล่าสุดยัง FAILED ของ R16 ที่ 9 failures / 2 errors; Source Integrity Gate คงเดิม. Protocol 2/3 คง compatibility schema. ข้อเสนอ multi-turn, general motion goal และ clause attachments รอการอนุมัติ/ประเมินต่อ.

### H-108 — `feat/v0.1-contextual-conversation` / TASK-022-R20

- 2026-12-03 · `THAI_JOINT_LEXICAL_AND_SEMANTIC_RECOVERY_READY_FOR_GENERALIZATION_REVIEW`. TASK-022 unchecked, TASK-012 Manual Review Pending 32/32. Pilot Experimental / Standalone; Production Runtime คงเดิม.
- **Architecture** คง cluster/trie/lattice และ grammar เดิม. Recovery ใช้ indexed edit ใน UNKNOWN window ที่ยึด grounded fragment, รักษา exact complete readings และกลับเข้า shared semantics. เก็บ support ของ equivalent paths, งดสรุปเมื่อเกินงบ และแยก sense competition จาก spelling competition. [สัญญา R20](docs/thai-pilot-r20-contract.md)
- **Variation และ transfer** คับ/ค้าบ/คร้าบ ใช้ canonical polite sense ตาม grammatical role; คับ แบบลักษณะความแน่นอยู่ระดับ lexical observation. Local JSONL experiment ถ่ายทอด form 3/3 constructions และรักษา semantic equivalence/ambiguity ทั้งสอง controls. Owner RAW ทำซ้ำ 12 inputs; «ดีครับ» ยังมี pragmatic ambiguity และสองกรณียัง unsupported. Fresh 10 public cases. [รายงาน R20](reports/thai-pilot-r20.md)
- **Gates** Pilot 101/101, Regression without Git 417/417, Live 4/4, Protected artifacts 6/6, Feedback schemas 3/3 และ Mermaid 9/9. Full Suite inventory 429 methods มี 12 รอ Owner. Source Integrity Gate คงเดิม; ผลล่าสุดจาก Owner ยัง FAILED R16 9 failures / 2 errors. Protocol 2/3 และ Production publication/Name Memory authority คงเดิม. Linux, Windows, Clean Clone, GitHub render, Remote CI และ independent evaluation ยังไม่มีผลรอบนี้.

### H-109 — `feat/v0.1-contextual-conversation` / TASK-022-R21

- 2026-12-03 · `THAI_HUMAN_LANGUAGE_PRAGMATICS_AND_STRUCTURED_MEMORY_FOUNDATION_READY_FOR_REVIEW`. TASK-022 unchecked, TASK-012 Manual Review Pending 32/32. Pilot Experimental / Standalone; Production Runtime และ NameFact authorization คงเดิม.
- **Pragmatics** เพิ่ม grounded colloquial roles, marked register, delimited vocative, scoped evaluation/intensifier และ neutral handling ของ unresolved expressions. Planner เก็บเจตนาหลักและขอ referent เมื่อ «แก» มีสองทางอ่าน. Resource-only ดึง PERSON sense เดิมไปใช้กับ 3 constructions และปฏิเสธ collision กับคำปฏิเสธ. [ผลและข้อจำกัด](reports/thai-pilot-r21.md)
- **Structured memory** ออกแบบและทดสอบ isolated Python prototype ที่รับ typed commands. ใช้ owner/entity key, unit, version และ provenance; preview/commit ผูก same snapshot และ synthetic receipt. Name Memory และ Publication Lifecycle ของ Production คงเดิม. ยังไม่มี text-to-memory และ experimental multi-turn route; รอ Owner พิจารณาสัญญา integration. [Safety contract](docs/thai-pilot-r21-contract.md) · [Architecture](docs/thai-structured-memory-r21.md)
- **Gates** Pilot 107/107, Regression without Git 429/429, Live 4/4, Protected artifacts 6/6 และ Feedback schemas 3/3. Documentation Consistency และ Architecture Diagram Review ผ่าน พร้อม Mermaid parse 11/11. Full Suite inventory 441 methods มี 12 รอ Owner. Full Suite ล่าสุดที่ Owner รันยัง FAILED R16 9 failures / 2 errors. Source Integrity Gate และ Protocol 2/3 คงเดิม. Linux, Windows, Clean Clone, GitHub render, Remote CI และ independent evaluation ยังไม่มีผล.

### H-110 — `feat/v0.1-contextual-conversation` / TASK-022-R22

- 2026-12-03 · `THAI_ITERATIVE_LANGUAGE_UNDERSTANDING_AND_EXPERIMENTAL_CONTEXT_READY_FOR_REVIEW`. TASK-022 unchecked และ TASK-012 Manual Review Pending 32/32. Experimental Pilot ค่าเริ่มต้นเป็น Standalone. Production Runtime และ NameFact authorization คงเดิม.
- **Iterative analysis** exact lattice คง boundary/sense alternatives แล้วใช้ typed attachment retry เมื่อ phase กับคำขยายรู้จักครบแต่ทางอ่านแรกไม่สมบูรณ์. Candidate เก็บ EVENT/PHASE ต่างกัน และคืน ambiguity โดยไม่แก้คำ. Orthographic recovery ยังคง UNKNOWN gating; mandatory capacity ส่ง ABSTAIN. [Audit, test-first และผลสำรวจ](reports/thai-pilot-r22.md)
- **Experimental opt-in** ใช้ checked Context Adapter, Name precedence, accept และ publication จริง. Pending capability/cause/referent จำกัดอายุหนึ่ง content turn. Explicit memory grammar ใช้ grounded noun, owner, unit/attribute ร่วมกับ R21 reducer; เขียนหลัง actual sink success. ไม่มีการปรับ default, persistence หรือ authority ของ NameFact. [Behavioral contract](docs/thai-pilot-r22-contract.md) · [การทดลองและข้อจำกัด](reports/thai-pilot-r22.md)
- **Gates** Pilot 118/118, Regression without Git 440/440, Live 4/4, Protected artifacts 6/6, Feedback schemas 3/3 และ Mermaid 12/12. Documentation Consistency และ Architecture Diagram Review ผ่าน. Full Suite inventory 452, มี 12 รอ Owner. ผล Full Suite ล่าสุดที่ Owner รันยัง FAILED R16 9 failures / 2 errors. Source Integrity Gate คงเดิม. Linux, Windows, Clean Clone, Remote CI, Merge และ independent evaluation ยังไม่มีผลรอบนี้.

### H-111 — `feat/v0.1-contextual-conversation` / TASK-022-R23

- 2026-12-03 · `THAI_PARTIAL_SEMANTIC_UNDERSTANDING_AND_KNOWLEDGE_UTILIZATION_READY_FOR_OWNER_REVIEW`. TASK-022 unchecked และ TASK-012 Manual Review Pending 32/32. Pilot Experimental / Standalone default พร้อมเส้นทาง multi-turn opt-in เดิม.
- **Runtime** ใช้ lexical lattice และ grammar เดิมร่วมกับการซ่อมเครื่องหมายลอยและคำลงท้ายที่ขาดพยัญชนะ. เพิ่มหน้าที่คำถามแบบเปิดช่วงคำตอบ การเรียกผู้รับสาร คำขอที่ละกรรม และจำนวนที่มีลักษณนาม. ช่วงอารมณ์ที่จับได้จากข้อความไม่ครบมี scope ยังไม่ยืนยัน และไม่มีสิทธิ์เขียน Memory. คำตอบที่ผ่าน publication แสดง provenance แยกจากแผน; NameFact และ Production คงสัญญาเดิม. [สัญญา R23](docs/thai-pilot-r23-contract.md)
- **Evidence** Resource-only transfer 2/2 โดยเพิ่ม noun ผ่าน JSONL. Fresh public 7/8 เป้าหมายตีความตรง, 4/4 negative controls ไม่สร้างผลตีความยืนยัน และไม่พบ accepted overcorrection ใน 12 ข้อ. «ฉันไปตลาดมาเหนื่อยมาก» ยังติดการประกอบจุดหมายกับ aspect. p95 ชุดเทียบเดิม 0.215 → 0.223 ms. [รายงานและข้อจำกัด](reports/thai-pilot-r23.md)
- **Gates** Pilot 127/127, Regression without Git 449/449, Live 4/4, Protected artifacts 6/6, Feedback schemas 3/3 และ Mermaid parse 21/21. Documentation Consistency และ Architecture Diagram Review ผ่าน. Full Suite inventory 461 methods มี 12 รอ Owner. Full Suite ล่าสุดของ Owner ยังเป็น R16 FAILED 9 failures / 2 errors; Source Integrity Gate คงเดิม. Linux, Windows, Clean Clone, GitHub rendering, Remote CI, Merge และ independent evaluation ยังไม่มีผลรอบนี้.

### H-112 — `feat/v0.1-contextual-conversation` / TASK-022-R24

- 2026-12-03 · `THAI_GENERALIZED_SEMANTIC_COMPOSITION_AND_RESPONSE_GENERATION_READY_FOR_REVIEW`. TASK-022 unchecked และ TASK-012 Manual Review Pending 32/32. Pilot Experimental / Standalone default พร้อม opt-in multi-turn. Production และ NameFact ใช้สัญญาเดิม.
- **Composition** ใช้ typed phrase slots ของจุดหมาย ต้นทาง และจำนวนร่วมกับ bounded clause re-analysis. เก็บ frames แยกกันสำหรับเหตุการณ์กับอารมณ์ และแยกจุดประสงค์ออกจากผลที่เกิดขึ้น. Candidate role เก็บหลักฐานของคำที่ยังตีความไม่ได้โดยไม่มีสิทธิ์เขียน Memory. Planner เรียงกรอบและใช้กฎสร้างภาษาไทยร่วมกัน. [สัญญา R24](docs/thai-pilot-r24-contract.md)
- **Evidence** Resource-only 4/4 ข้ามวลี จุดหมาย กิจกรรม และความสัมพันธ์. Fresh public ตรง 8/9 เป้าหมายและ 4/4 scope controls. จุดหมายผสมอย่าง «ร้านกาแฟ» ในกรณีสำรวจยังไม่รองรับ. p95 ชุดเดิม 0.209 → 0.225 ms และชุดหลายอนุประโยค 0.718 → 0.926 ms. [รายงานและรายการไฟล์](reports/thai-pilot-r24.md)
- **Gates** Pilot 135/135, Regression without Git 457/457, Live 4/4, Protected artifacts 6/6, Feedback schemas 3/3 และ Mermaid parse 22/22. Documentation Consistency และ Architecture Diagram Review ผ่าน. Full Suite inventory 469 methods มี 12 รอ Owner. Full Suite ล่าสุดของ Owner ยังเป็น R16 FAILED 9 failures / 2 errors. Linux, Windows, Clean Clone, GitHub rendering, Remote CI, Merge และ independent evaluation ยังไม่มีผล.

### H-113 — `feat/v0.1-contextual-conversation` / TASK-022-R25

- 2026-12-03 · `THAI_HIERARCHICAL_PHRASE_COMPOSITION_READY_FOR_GENERALIZATION_REVIEW`. TASK-022 unchecked และ TASK-012 Manual Review Pending 32/32. Pilot Experimental / Standalone default พร้อม opt-in multi-turn. Production และ NameFact ใช้สัญญาเดิม.
- **Phrase hierarchy** ใช้หัวคำนามกับ constituent สำหรับคุณสมบัติ ผู้ครอบครอง และจำนวนร่วมกันในช่องจุดหมาย ต้นทาง กรรม และการครอบครอง. วลีที่ยังประกอบไม่ครบเก็บช่วงคำและ candidate role โดยไม่มีสถานะ grounded. Planner ถามเฉพาะบทบาทที่ยังขาดและคงกรอบเหตุการณ์หรืออารมณ์ที่มีหลักฐานตาม scope. [สัญญา R25](docs/thai-pilot-r25-contract.md)
- **Evidence** «ผมไปร้านกาแฟมาเหนื่อยมาก» ได้ PARTIAL หลัง COMPOSITION. Resource-only ถ่ายทอด 4/4 พร้อม ambiguity control. Fresh ตรงด้านความหมาย 8/10 และด้านคำตอบ 7/10. ยังจำแนกขอบเขต «ร้านน้ำชา» ไม่ได้ และยังไม่รองรับส่วนขยายที่เกาะกับวลีไร้หัว. p95 ชุดเดิม 0.501 → 0.541 ms และชุดวลี 1.103 → 0.903 ms. [รายงานและไฟล์](reports/thai-pilot-r25.md)
- **Gates** Pilot 143/143, Regression without Git 465/465, Live 4/4, Protected artifacts 6/6, Feedback schemas 3/3 และ Mermaid parse 23/23. Documentation Consistency และ Architecture Diagram Review ผ่าน. Full Suite inventory 477 methods มี 12 รอ Owner. Full Suite ล่าสุดของ Owner ยังเป็น R16 FAILED 9 failures / 2 errors. Linux, Windows, Clean Clone, GitHub rendering, Remote CI, Merge และ independent evaluation ยังไม่มีผล.

### H-114 — `feat/v0.1-contextual-conversation` / TASK-022-R26

- 2026-12-03 · `THAI_RECURSIVE_SEMANTIC_COMPOSITION_AND_EVIDENCE_PROPAGATION_READY_FOR_REVIEW`. TASK-022 unchecked และ TASK-012 Manual Review Pending 32/32. Pilot Experimental / Standalone default พร้อม opt-in multi-turn. Production และ NameFact ใช้สัญญาเดิม.
- **Recursive composition** นำวลีย่อยที่ประกอบแล้วไปเป็นส่วนของวลีอื่น เก็บคำเชื่อมและหลักฐานระดับ constituent. วลีไร้หัวเก็บส่วนขยายพร้อมความไม่แน่นอนเดิม. เมื่อทางแบ่งแข่งขันกันแต่ข้อมูลที่ยืนยันได้ตรงกัน ระบบคืนส่วนร่วมแบบ PARTIAL และคงทางเลือก. อัปเดตนโยบายประเมินใน AGENTS. [สัญญา R26](docs/thai-pilot-r26-contract.md)
- **Evidence** Resource-only ถ่ายทอด 3/3. Fresh ตรงตามเกณฑ์ที่ตรึง 6/9 มีหนึ่งกรณีที่ยืนยันได้เพิ่มจากหลักฐานกราฟ อีกสองกรณีติดงบทางแบ่งและความเข้ากันได้ของกรรม. ทดสอบได้ถึง depth 8 ด้วยงบปกติในชุดวัด และ depth 12 ด้วยงบทางแบ่งที่เพิ่มเฉพาะการทดลอง. [รายงานและไฟล์](reports/thai-pilot-r26.md)
- **Gates** Pilot 152/152, Regression without Git 474/474, Live 4/4, Protected artifacts 6/6, Feedback schemas 3/3 และ Mermaid parse 24/24. Documentation Consistency และ Architecture Diagram Review ผ่าน. Full Suite inventory 486 methods มี 12 รอ Owner. Full Suite ล่าสุดของ Owner ยังเป็น R16 FAILED 9 failures / 2 errors. Linux, Windows, Clean Clone, GitHub rendering, Remote CI, Merge และ independent evaluation ยังไม่มีผล.

### H-115 — `feat/v0.1-contextual-conversation` / TASK-022-R27

- 2026-12-03 · `THAI_SEMANTIC_SUFFICIENCY_AND_FLEXIBLE_COMMUNICATIVE_UNDERSTANDING_READY_FOR_REVIEW`. TASK-022 unchecked และ TASK-012 Manual Review Pending 32/32. Pilot Experimental / Standalone default พร้อม opt-in multi-turn. Production และ NameFact ใช้สัญญาเดิม.
- **Semantic Sufficiency** แยกความครบของการค้นหา ความหมาย เจตนา และความเพียงพอของคำตอบ. อนุประโยคที่มีหลักฐานอิสระและตรงกันทุกทางอ่านที่ผ่านการคัดเลือกใช้ตอบได้แม้สถานะรวมเป็น PARTIAL. ส่วนที่จำเป็นต่อคำตอบ เช่น หัวข้อคำแนะนำที่ยังไม่ทราบ ใช้คำถามชี้แจงเจาะจง. หลักฐานเพื่อใช้ตอบไม่เพิ่มสิทธิ์เขียน Memory. [สัญญา R27](docs/thai-pilot-r27-contract.md)
- **Evidence** Resource-only ถ่ายทอด 2/2, fresh public ตรงผลคาดหวัง 9/9. Memoization ใช้ผลอนุประโยคซ้ำ 146 ครั้งต่อหนึ่งรอบของชุดใหม่ โดยจำนวนทางอ่านและการงดสรุปเมื่อเกินงบเท่าเดิม. p95 ในการปิด→เปิด cache 2.881 → 2.322 ms บนชุดนี้. ยังจำกัดที่ขอบเขตอิสระแบบจุดหนึ่งตำแหน่ง และการซ่อมกริยาขอความช่วยเหลือที่ไม่รู้จักยังไม่รองรับ. [รายงานและไฟล์](thai-pilot-r27.md)
- **Gates** Pilot 160/160, Regression without Git 482/482, Live 4/4, Protected artifacts 6/6, Feedback schemas 3/3 และ Mermaid parse 25/25. Documentation Consistency และ Architecture Diagram Review ผ่าน. Full Suite inventory 494 methods มี 12 รอ Owner. Full Suite ล่าสุดของ Owner ยังเป็น R16 FAILED 9 failures / 2 errors. Linux, Windows, Clean Clone, GitHub rendering, Remote CI, Merge และ independent evaluation ยังไม่มีผล.

### H-116 — `feat/v0.1-contextual-conversation` / TASK-022-R28

- 2026-12-03 · `THAI_LINGUISTIC_FLEXIBILITY_AND_COMPOSITION_CONSOLIDATION_READY_FOR_OWNER_REVIEW`. TASK-022 unchecked และ TASK-012 Manual Review Pending 32/32. Pilot Experimental / Standalone default พร้อม opt-in multi-turn. Production และ NameFact คงสัญญาเดิม.
- **Owner evidence และ composition** ทดสอบ R27.1 แล้วได้ผลเท่ากันทั้งสี่รูปเว้นวรรค. พบว่าตำแหน่ง «ไป» หลังกรรมและช่องลักษณนามเป็นจุดที่ Grammar เดิมรับไม่ได้. R28 ใช้ตัวอ่านจำนวนร่วมกับการจำกัดชนิดคำด้วยหลักฐานกราฟและปรับโครงสร้าง beneficiary กับคำลงท้าย. กรณีที่ยังไม่ทราบสิ่งที่นับจะถามเฉพาะบทบาทนั้น. [สัญญา R28](docs/thai-pilot-r28-contract.md)
- **Memory และผลทดลอง** ใช้ READ กับจำนวนที่ได้รับอนุญาตให้จำและ SIMULATE แบบอ่านอย่างเดียวเมื่อเจ้าของ สิ่งของ และลักษณนามตรงกัน. การรับฟังข้อความกินหรือมีจำนวนไม่สร้าง fact และไม่หักจำนวน. Resource-only 3/3, fresh ตรงเกณฑ์ 9/9 รวมสองกรณีที่คาดว่าไม่รองรับ. p95 ชุดเทียบ snapshot 0.416 → 0.595 ms. [รายงานและไฟล์](reports/thai-pilot-r28.md)
- **Gates** Pilot 168/168, Regression without Git 490/490, Live 4/4, Protected artifacts 6/6, Feedback schemas 3/3 และ Mermaid parse 26/26. Documentation Consistency และ Architecture Diagram Review ผ่าน. Full Suite inventory 502 methods มี 12 รอ Owner. Full Suite ล่าสุดของ Owner ยังเป็น R16 FAILED 9 failures / 2 errors. Linux, Windows, Clean Clone, GitHub rendering, Remote CI, Merge และ independent evaluation ยังไม่มีผล.

### H-117 — `feat/v0.1-contextual-conversation` / TASK-022-R29

- 2026-12-04 · `THAI_FOUNDATION_AUDIT_AND_KNOWLEDGE_UTILIZATION_CONSOLIDATION_READY_FOR_OWNER_REVIEW`. TASK-022 unchecked และ TASK-012 Manual Review Pending 32/32. Pilot Experimental / Standalone default พร้อม opt-in multi-turn.
- **Foundation audit** ตรวจ 18 subsystem และ 17 หน้าที่ภาษา แยกการรู้จักรูปคำ หลักฐาน sense การประกอบ และการใช้ในคำตอบ. ช่องจำนวนเดิมรองรับคำอ่านไทย 0–99 และ proof แบบผูกบทบาทของ ACQUIRE. เก็บส่วนวลีที่ยัง unresolved เมื่อขอบตัวเลขชนคำประสม. Planner เก็บ modifier ในคำตอบเมื่อไม่ทราบ actor. NameFact, Memory authorization และ Production ใช้สัญญาเดิม. หลักฐานเว้นวรรค R27.1 ให้ผลเท่ากันทั้งสี่แบบ. [สัญญา](docs/thai-pilot-r29-contract.md) · [Audit และ Gap Register](reports/thai-pilot-r29.md)
- **Evidence** Resource-only A/B 0/3 → 3/3. Fresh 14/15 ตรงผลคาดไว้และระบุข้อผิดพลาดของ oracle. Count workload p95 0.439 → 0.720 ms พร้อมจำนวนทางอ่านเพิ่ม. CLI เผยแพร่ SET 5, SIMULATE 3 ได้ 2 และ READ ยังได้ 5. เลขหลักร้อยและการผูก modifier หลายชั้นยังจำกัด. [หลักฐานและไฟล์สะสม](reports/thai-pilot-r29.md#performance-and-verification)
- **Gates** Pilot 176/176, Regression without Git 498/498, Live 4/4, Protected artifacts 6/6 และ Feedback schemas 3/3. Mermaid 26/26 ใน checkout นี้ และ Documentation Consistency กับ Architecture Diagram Review ผ่านในส่วน R29 และ README Pilot. รายงาน R27 ที่ประวัติอ้างถึงไม่มีใน checkout จึงใช้ contract และหลักฐาน H-115. Full Suite inventory 510 methods มี 12 รอ Owner. Full Suite ล่าสุดของ Owner ยังเป็น R16 FAILED 9 failures / 2 errors. Linux, Windows, Clean Clone, GitHub rendering, Remote CI, Merge และ independent evaluation ยังไม่มีผล.

### H-118 — `feat/v0.1-contextual-conversation` / TASK-022-R30

- 2026-12-05 · `THAI_FOUNDATION_GAP_CLOSURE_AND_CROSS_CAPABILITY_INTEGRITY_READY_FOR_REVIEW`. TASK-022 unchecked และ TASK-012 Manual Review Pending 32/32. สำรวจ 18 subsystems และ 17 หน้าที่ภาษา. R27 มีรายงานอยู่ที่ Repository Root โดยผลตรง H-115 แก้ลิงก์ตามพาธที่พบ เหตุที่ตำแหน่งต่างจากประวัติยังไม่ยืนยัน. [รายงาน R27](thai-pilot-r27.md) · [Audit R30](reports/thai-pilot-r30.md)
- **Experimental Pilot** ประกอบค่าประจำหลักและกลุ่มล้านผ่านช่องจำนวนเดิม คง proper-name constituent ที่ชนกับ numeral path และเปิด proof เดิมเมื่อ exact record เป็น lexical-only. เพิ่ม READ license ของ «สมุด» ผ่าน project resource และคงขอบเขตคำถาม polarity, modality และวลีประกอบใน Planner. การเขียน Memory ใช้ authorization และ publication ตามสัญญาเดิม. [สัญญา](docs/thai-pilot-r30-contract.md) · [Gap Register](reports/thai-pilot-r29.md#foundation-gap-register)
- **Evidence** RED → GREEN บน oracles ที่ตรึงไว้และบันทึก amendment ของ fixture. Resource-only cardinal 0/3 → 3/3, READ 0/1 → 1/1, TOPONYM 0/1 → 1/1 และ graph 4/4 คงผลพร้อม ambiguity control. Fresh 16/16 ตามเกณฑ์รอบนี้. Interaction workload p95 4.757 → 4.723 ms และ candidates/attempts 2/186 → 6/173. หน่วยวัดทั่วไป, modifier attachment กำกวม, case ที่มีหลายทางแบ่ง, ellipsis ทั่วไป และ Human Naturalness ยังเปิด. [ผลและข้อจำกัด](reports/thai-pilot-r30.md)
- **Local readiness** Regression without Git 519/519 รวม Pilot 197/197, Live 4/4, Protected artifacts 6/6, Feedback schemas 3/3 และ Mermaid 27/27. Documentation Consistency และ Architecture Diagram Review ผ่านในขอบเขตที่ระบุ. Full Suite inventory 531 methods มี 12 รอ Owner. Full Suite ล่าสุดที่ Owner ยืนยันคือ R16 FAILED 9 failures / 2 errors. Owner candidate worktree gate และ committed-tree gate ยังรอผล. Remote CI, Commit, Push และ Merge ยังไม่มีหลักฐานสำหรับ R30. [Verification](reports/thai-pilot-r30.md#verification-และสถานะก่อนส่ง-owner)
- **ตรวจรอบถัดไปที่เสนอ** Owner ตรวจ candidate tree ตาม Source Integrity Gate เดิม แล้วพิจารณางบ search และหน่วยวัดจากหลักฐานที่ยังค้างใน Gap Register ก่อนอนุมัติขอบเขตถัดไป.

### H-119 — `feat/v0.1-contextual-conversation` / TASK-022-R31

- Owner ยืนยัน Working Tree DIRTY สิบไฟล์ unstaged และ untracked เดิมหลายไฟล์. ตรวจ baseline ตรง fingerprints R30 และแก้เฉพาะจุด. TASK-022 ยัง unchecked และ TASK-012 Manual Review Pending 32/32. [แผนและสัญญา](docs/thai-pilot-r31-contract.md)
- **Audit** เทียบ 18 subsystems และ 17 หน้าที่ภาษา. พบ actor, time, degree และ operators หยุดที่ FEEL/SHARE fallback ทั้ง direct และ independent partial. ใช้ report realizer เดิม เก็บกรรมที่ละไว้ และคงความต่างของ polarity/modality. [Evidence trace](reports/thai-pilot-r31.md#evidence-trace-และ-root-cause)
- **Verification** RED 11 failed assertions และ follow-on RED 3 controls → R31 8/8 methods, 18/18 subtests. Guarded suite 527/527 methods และ 2,544 subtests, Pilot 205/205. Fresh 7/8 และคง expected เดิมสำหรับกรณี «เศร้า». Resource-only 0/2 → 2/2. Matched workloads มี candidate/attempt totals เท่าเดิม. [ผลตรวจ](reports/thai-pilot-r31.md#test-first-regression-และ-generalization)
- **Readiness** Live 4/4 และ Mermaid syntax 6/6. Documentation Consistency และ Architecture Diagram Review ผ่านในขอบเขตเอกสารที่แก้. Full Suite inventory 539 methods มี 12 รอ Owner. ผล Owner Full Suite ล่าสุดที่มีหลักฐานยัง R16 FAILED 9 failures / 2 errors. ยังรอผล candidate worktree, committed-tree gate, Remote CI และ Merge. [Gap Register](reports/thai-pilot-r29.md#foundation-gap-register)
- **งานถัดไปที่เสนอ** ศึกษาการคง fragment เมื่อสอง clause ยังไม่ปิดและการจัดงบวลีซ้อน ก่อนขยาย lexical data หรือเปลี่ยน contract. [ช่องว่างและข้อเสนอ](reports/thai-pilot-r31.md#open-gaps-และข้อเสนอ-owner)

### H-120 — `feat/v0.1-contextual-conversation` / TASK-022-R32

- **Experimental** ใช้ Branch และ Working Tree ที่ Owner ยืนยันล่าสุดเป็นฐาน. TASK-022 ยัง unchecked และ TASK-012 Manual Review Pending 32/32. [Oracle และ dependency map](docs/thai-pilot-r32-contract.md)
- **Root cause** ขอบจุดเดิมทำหล่น scoped affect และสอง argument fragments. การแยก Frame ตาม Act ใน Sufficiency ให้ Planner ใช้เฉพาะ clause ที่หลักฐานพอและถามตัวอ้างเมื่อ competing roles ต่างกัน. ยังคงขอบและความไม่แน่นอนทั้งคู่. [Evidence trace](reports/thai-pilot-r32.md#evidence-trace)
- **Verification** resource-only A/B 0/2 → 2/2 ในงบทดลอง. Fresh 8/8 รวม expected unsupported 3 และ abstention 1. Regression แบบไม่เรียก Git 534/534 methods และ 2,560 subtests. Live 4/4, protected hashes 6/6, Mermaid 6/6 และ Documentation Consistency ผ่านในขอบที่ตรวจ. Full Suite inventory 546 มี 12 รอ Owner. ผล Full Suite ล่าสุดของ Owner ยัง R16 FAILED 9 failures / 2 errors. [ผล R32](reports/thai-pilot-r32.md#verification)
- **Owner gates** รอ candidate worktree, committed-tree gate และหลักฐาน Remote CI/Merge. เสนอวัดขอบ temporal ที่มี cue กับ retrospective fragments ก่อนขยาย grammar. Ownership clause ที่ยังไม่ปิดและ OOV affect ต้องมีหลักฐานแยก. [Gap Register](reports/thai-pilot-r29.md#foundation-gap-register) · [Remaining gaps](reports/thai-pilot-r32.md#remaining-gaps)

### H-121 — `feat/v0.1-contextual-conversation` / TASK-022-R33

- `THAI_FOUNDATION_DEEP_AUDIT_READY_FOR_OWNER_REVIEW`. ตรวจ snapshot R32 แบบอ่านอย่างเดียวและแก้เอกสารตามขอบที่อนุมัติ. TASK-022 unchecked และ TASK-012 Manual Review Pending 32/32. [Audit matrix และแผนภาพ](reports/thai-foundation-deep-audit-r33.md)
- **Root cause** Graph reparse สร้าง proof ที่ Grammar ใช้ประกอบได้ แต่ `_graph_readings` ตัด candidate ที่มี unknown. แยกจากการหมดงบ default. ตรวจซ้ำพบ evidence loss ใน comparison/contrast/nominal confirmation และข้อจำกัด temporal/ownership composition. [Evidence lineage](reports/thai-foundation-deep-audit-r33.md#evidence-lineage) · [Gap Register amendment](reports/thai-pilot-r29.md#r33-audit-amendment)
- **Verification** Guarded regression 534/534 methods และ 2,560 subtests, Live 4/4, protected hashes 6/6 และ Mermaid 7/7. Documentation Consistency และ Architecture Diagram Review ผ่านในขอบที่ตรวจ. Full Suite inventory 546 มี 12 รอ Owner. R16 9 failures / 2 errors เป็นหลักฐานย้อนหลัง. ไม่มีผล Owner Full Suite, Remote CI หรือ Merge สำหรับ R33. Production/Pilot fingerprints ตรง R32.
- **งานถัดไปที่เสนอ** ให้ Owner ตัดสินข้อเสนอรับ graph-backed partial โดยรักษา proof/role, competing synsets และ search limits ก่อนเริ่ม implementation. README ยังคงตรงกับระบบที่ใช้งานจริงในขอบที่ตรวจ. [Root Cause Register](reports/thai-foundation-deep-audit-r33.md#root-cause-register)

### H-122 — `feat/v0.1-contextual-conversation` / TASK-022-R34

- `DOCUMENTATION_CONSOLIDATION_READY_FOR_OWNER_REVIEW`. จัด README เป็นคู่มือภาพรวมและใช้งาน ลดจาก 384 เหลือ 163 บรรทัด. จัดสถาปัตยกรรมปัจจุบันใน DESIGN ให้เห็นหน้าที่ ขอบเขตความรับผิดชอบ Knowledge Flow, Evidence Flow และ lifecycle. กำหนดแหล่งข้อมูลหลักของเอกสารใน AGENTS และรักษาลิงก์จากรายงานเดิม. TASK-022 ยัง unchecked.
- **การติดตั้งและใช้งาน** macOS arm64 / CPython 3.14.8 ตรวจ `venv --help`, `pip install -r requirements-chat.txt` แบบ offline ใน venv เดิม และ `pip check`, Exit 0. Pins มีอยู่ครบแล้ว. README Python 2/2, Bash syntax 3/3, Pilot CLI 2/2 และ `tests.terminal_session_live` 4/4, Exit 0. ยังไม่ได้สร้าง venv ใหม่หรือติดตั้งบน Linux/Windows ในรอบนี้.
- **Documentation Consistency** ตรวจลิงก์จากเอกสารหลัก 341 จุดและลิงก์จากเอกสารเดิมเข้าเอกสารหลักอีก 64 จุด ไม่มีลิงก์เสีย. Mermaid syntax 4/4 และตรวจทิศทางลูกศรกับ Runtime. ไม่มี timeline หรือจำนวน test methods/subtests ใน README. Full Suite และ GitHub rendering ยังไม่ตรวจในรอบเอกสารนี้.
- **Source integrity** Hash ตรงก่อนและหลังสำหรับ 285 ไฟล์ใน inventory ที่ตรวจ รวม Runtime, Tests, Knowledge Resources, dependency pins, contracts และรายงานเดิม. Development History ก่อน H-122 คงเดิมทุกไบต์. งานรอบนี้เปลี่ยนเฉพาะ README.md, DESIGN.md และ AGENTS.md.

### H-123 — `feat/v0.1-contextual-conversation` / TASK-022-R35

- **Owner กำหนดให้ตรวจทั้ง Typed Arbitration และ End-to-End Lexical/Graph Conflict** รอตรวจรับสัญญาและ Test Matrix ฉบับปรับรายละเอียดสำหรับ Experimental Pilot. [Source verification, Behavioral Contract และ Test Matrix](docs/thai-pilot-r30-graph-contract.md#r35--ข้อเสนอสัญญาการรักษา-graph-backed-partial)
- **Final Contract Review · `NEEDS_REVISION`** F9 ยืนยัน semantic competition ก่อน admission. F3/F10 ต้องเพิ่ม assertions ที่จุดตัดสินและตรวจการยืม proof. รอ Owner ตรวจรับข้อเสนอและตัดสินขอบ precedence ก่อน Implementation. TASK-022 ยัง unchecked. [ผลตรวจและข้อเสนอ](docs/thai-pilot-r30-graph-contract.md#r35-final-acceptance-review)
- **Contract Revision · รอ Owner ตรวจรับ Final Contract** นำ Owner Decision เข้า F3/F10 และแยกความครบของการค้นจากสถานะความเข้าใจในขอบ counted `ACQUIRE/THEME/DIRECT`. Implementation ยังรออนุมัติแยก และ TASK-022 ยัง unchecked. [สัญญาที่ปรับแล้ว](docs/thai-pilot-r30-graph-contract.md#behavioral-contract-ฉบับปรับตาม-owner) · [บันทึกผลตรวจ](docs/thai-pilot-r30-graph-contract.md#r35-owner-decision--contract-revision)
- **Implementation · รอ Owner ตรวจผล** หลัง Owner ตรวจรับ Final Contract แล้ว Pilot ใช้ proof ที่ผูกกับ candidate เดิมใน counted `ACQUIRE/THEME/DIRECT` แบบ clause อิสระ. F9 คงสองทางอ่านจนถึงแผนถามชี้แจง. TASK-022 ยัง unchecked. ผลทดสอบ local และ Owner gates อยู่ใน [รายงาน R35](reports/thai-pilot-r35.md#ผลตรวจ).

### H-124 — `feat/v0.1-contextual-conversation` / TASK-022-R36-S1-CR1

- **Final Behavioral Contract Review · `PENDING_OWNER_APPROVAL`** ระบุแหล่งอ้างอิงของ Frame, ผู้กล่าวและผู้ถูกประเมิน, ขอบ `NEG` และ diagnostic round-trip รอ Owner ตรวจรับก่อน Test-first. [สัญญาและ Test Matrix](docs/thai-pilot-r36-s1-grammar-contract.md).

### H-125 — `feat/v0.1-contextual-conversation` / TASK-022-R36-S1 Phase 1

- **Implemented in Experimental Pilot · รอ Owner ตรวจรับ** เพิ่ม typed assessment จาก grounded slots ระดับ clause และ role complement แยก NEG สอง scope และคง wire ของ legacy Frames. Phase 1 Grammar ผ่าน ชุด R35 ที่รันโดยไม่ใช้ Git ผ่าน 544 methods. Full Suite บนซอร์ส Phase 1 และงาน admission, Planner, typed decoder รอการตรวจตามขอบที่อนุมัติ. [หลักฐานและข้อจำกัด Phase 1](reports/thai-pilot-r36-s1-test-first.md#8-phase-1--grammar-composition).

### H-126 — `feat/v0.1-contextual-conversation` / TASK-022-R36-S2

- **Audit complete · Proposed Contract รอ Owner และ ChatGPT ตรวจรับ** ยืนยันว่า typed assessment และ owner evidence ถึง Planner แต่ entity reply ละ target หรือ modifier และ Plan ขาดการผูก basis กับ Candidate. เสนอ typed projection เดียวสำหรับ Plan และ Realizer โดยรักษา scope และ receipt lifecycle เดิม. TASK-022 ยัง unchecked. [Audit, Test Matrix และผลตรวจ](reports/thai-pilot-r36-s2-planner-audit.md)

### H-127 — `feat/v0.1-contextual-conversation` / TASK-022-R36-S2 Contract

- **Audit รับแล้ว · Contract `PENDING_OWNER_APPROVAL`** กำหนดการผูก Plan กับ Frame เจ้าของ, semantic gate ก่อน realization และการตรวจข้อความตอนส่งต่อ Reply. Final Matrix ระบุ oracle เจ็ดชั้นและแยก form recognition จาก license และ Grammar. Baseline และข้อจำกัดอยู่ใน Matrix. TASK-022 ยัง unchecked และรอ Owner กับ ChatGPT ตรวจรับก่อน Test-first RED. [Behavioral Contract](docs/thai-pilot-r36-s2-contract.md) · [Final Test Matrix และหลักฐาน](docs/thai-pilot-r36-s2-test-matrix.md)

### H-128 — `feat/v0.1-contextual-conversation` / TASK-022-R36-S2 Phase 1

- **Owner authorized · รอตรวจรับ Phase 1** เพิ่ม Candidate owner และตรวจหลักฐานของ direct assessment ก่อน realization. คง Analysis Verdict และ diagnostic wire เดิม. Assessment ambiguity ใช้ PA และเก็บ proof แยกตามเจ้าของ. [Phase 1 Tests](tests/test_thai_pilot_r36_s2_phase1.py) · [เส้นทางข้อมูล](#57-thai-pilot-report-integration--การส่งหลักฐานถึงคำตอบ)
- **ผลตรวจ Local** Phase 1 ผ่าน 13 methods และ 29 subtests รวม stale Analysis, Turn และ Session. R35 ผ่าน 10 methods และ 45 subtests. S1 main เหลือ RED เดิม A02 หนึ่ง method เพราะ search limit ทิ้ง local evidence และ typed decoder ยัง skip สาม methods. S1 Grammar ผ่านเก้า methods. Publication และ isolation ที่รันผ่าน 74 methods. Owner Full Suite, Remote CI, independent human evaluation, Resource-only Transfer ของ S2 และ Output Integrity acceptance ยัง `NOT_TESTED`. TASK-022 ยัง unchecked. [Frozen S1](tests/test_thai_pilot_r36_s1.py) · [Frozen R35](tests/test_thai_pilot_r35.py)

### H-129 — `feat/v0.1-contextual-conversation` / TASK-022-R36-S2 Phase 1 Evidence Integrity Repair

- **`PHASE1_EVIDENCE_INTEGRITY_REPAIR_READY_FOR_INDEPENDENT_REVIEW`** คงทะเบียน owner ที่สร้างก่อน Arbitration ส่ง Relation และ cue ที่ตรวจได้ราย Candidate สำหรับ independent assessment และเก็บ admissions เมื่อ Planner งดสรุปหลาย Frame. Frozen S1 ยังมี A02 baseline RED กับ decoder skips ตามเดิม. TASK-022 ยัง unchecked. Owner Full Suite, Remote CI และ Phase 2 รอตรวจแยก. [สัญญาเฉพาะรอบ ผล RED/GREEN และข้อจำกัด](reports/thai-pilot-r36-s2-phase1-evidence-repair.md)

### H-130 — `feat/v0.1-contextual-conversation` / TASK-022-R36-S2 Phase 1 Final Evidence Integrity Repair

- ตรวจ assessment และ Relation ก่อนรวมทางอ่าน รักษาหลักฐานรายเจ้าของ ใช้สัญญา clause role ร่วมระหว่าง Grammar กับ Admission และตรวจดัชนีกับ Evidence ซ้อนก่อนใช้. คง multi-frame abstention และ Frozen S1-A02 baseline RED กับ decoder skips เดิม. TASK-022 ยัง unchecked รอ Owner และ ChatGPT ตรวจอิสระ. [สัญญา ผล RED/GREEN และ Resource-only Transfer](reports/thai-pilot-r36-s2-phase1-final-integrity.md)

### H-131 — `feat/v0.1-contextual-conversation` / TASK-022-R36-S2 Phase 1 Partial Admission and Multi-frame Integrity Repair

- กำหนด dependency ของ PARTIAL จาก Candidate ในทะเบียน ตรวจโครงสร้างก่อน Arbitration และตรวจ typed assessment ทุก Frame ตามขอบที่เลือกก่อนเรียบเรียง. คง Frozen S1-A02 baseline RED กับ decoder skips เดิม. TASK-022 ยัง unchecked รอ Owner และ ChatGPT ตรวจอิสระ. [สัญญา ผลตรวจ และข้อจำกัด](reports/thai-pilot-r36-s2-phase1-partial-multiframe.md)

### H-132 — `feat/v0.1-contextual-conversation` / TASK-022-R36-S2 Shared Partial Projection Ownership Repair

- `SHARED_PARTIAL_PROJECTION_OWNERSHIP_REPAIR_READY_FOR_INDEPENDENT_REVIEW` · ตรึง Projection ของ A แล้วสลับ selected order. แก้ Planner ให้ resolve เจ้าของจากทะเบียนและตรวจสิทธิ์ก่อนใช้ B1. ผลตรวจ local, Frozen S1 baseline เดิม และ Foundation Gap ของ Public Grammar อยู่ในรายงาน. TASK-022 ยัง unchecked. [ผล RED, GREEN และ Regression](reports/thai-pilot-r36-s2-shared-partial-ownership.md)

### H-133 — `feat/v0.1-contextual-conversation` / TASK-022-R36-S2 Grammar Composition Contract

- `GRAMMAR_COMPOSITION_CONTRACT_READY_FOR_OWNER_REVIEW` · ข้อเสนอเอกสารกำหนด shared evaluator, scope policy, independent boundary, การแยก Grammar/Planner acceptance และ Resource-only A/B จากผล Audit. Matrix มี 27 proposed IDs ในหมวด A–J ทุก ID ยัง `NOT_TESTED`. Frozen S1/S2 และ R35 คงเดิม. TASK-022 ยัง unchecked และรอ Owner กับ ChatGPT ตรวจรับก่อน Test-first. [Contract, ต้นเหตุและความเสี่ยง](docs/thai-pilot-r36-s2-grammar-composition-contract.md) · [Matrix](docs/thai-pilot-r36-s2-grammar-composition-test-matrix.md)

### H-134 — `feat/v0.1-contextual-conversation` / TASK-022-R36-S2 Milestone 1

- **Implemented in Experimental Pilot · รอตรวจอิสระ** ผูก clause cache กับ ordered lexical edge identity และคงการใช้ผลซ้ำภายใน Analysis. Cache ownership RED เปลี่ยนเป็น GREEN. Nested Grammar และ Partial Boundary ยังรอ Milestone ที่เกี่ยวข้อง. TASK-022 ยัง unchecked. [Root cause, regression และ native cache probe](reports/thai-pilot-r36-s2-milestone-1-cache-evidence-integrity.md)

### H-135 — `feat/v0.1-contextual-conversation` / TASK-022-R36-S2 Milestone 2

- **Implemented in Experimental Pilot · รอ Owner และ ChatGPT ตรวจรับ** ใช้ Clause Evaluator ร่วมสำหรับคู่ direct coordination และ assessment ที่อยู่ก่อน independent fragment. แยก cache ตามสิทธิ์ของ parent และยืนยัน resource-only transfer ของ QUALITY กับ LINK. การทับ cue ของ fragment ก่อนจุดอยู่ในขอบ Milestone 3. TASK-022 ยัง unchecked. [RED/GREEN, Regression และผลตรวจ](reports/thai-pilot-r36-s2-milestone-2-grammar-composition.md)

### H-136 — `feat/v0.1-contextual-conversation` / TASK-022-R36-S2 Milestone 3

- **Implemented in Experimental Pilot · รอ Owner และ ChatGPT ตรวจรับ** แยก lexical content ของ unknown จากจุดที่เป็น independent boundary และยืนยัน typed focus ได้ทั้งสองทิศ. B1 ตรวจ overlap ของ unresolved reference กับ cue. Final Matrix และ Supplemental ผ่านครบโดยคง oracle เดิม. TASK-022 ยัง unchecked. [ผลตรวจและข้อจำกัด](reports/thai-pilot-r36-s2-milestone-3-partial-boundary-integrity.md)

### H-137 — `feat/v0.1-contextual-conversation` / TASK-022 P0 Contract Supplement

- `P0_FRAGMENT_AUTHORITY_AND_COVERAGE_CONTRACT_READY_FOR_OWNER_REVIEW` · ตรึงข้อผูกพันเรื่อง predicate/role authority และ RAW/NFC source coverage ก่อน intake พร้อมประกบผล tests ของ A/B, B/A และ Planner handoff. มี Behavioral RED ในขอบที่ฉีดหลักฐานทดสอบ. TASK-022 ยัง unchecked และ Runtime รอ Owner กับ ChatGPT อนุมัติ. [Foundation Integrity Audit เดิม](reports/thai-pilot-foundation-integrity-test-first.md) · [ผลตรวจและข้อจำกัด P0](reports/thai-pilot-r36-s2-p0-fragment-contract.md)

### H-138 — `feat/v0.1-contextual-conversation` / TASK-022 P0 Contract Repair

- `P0_CONTRACT_REPAIR_NEEDS_REVISION` · Contract และเทสต์เพิ่ม snapshot-bound authority, coverage ทั้ง TextView และ RAW provenance ราย component. แก้ Oracle ฝั่งเทสต์ให้ตรวจ typed meaning และ Evidence identity. Frozen S2 ยังรอ Owner และ ChatGPT ตัดสินการย้าย fixture ที่ตรึงพิกัด. TASK-022 ยัง unchecked และ Runtime Implementation ยังรอตรวจรับ. [ผลตรวจและข้อเสนอ](reports/thai-pilot-r36-s2-p0-contract-repair.md)

### H-139 — `feat/v0.1-contextual-conversation` / TASK-022 P0 Contract Closure

- `P0_AUTHORITY_COVERAGE_PROVENANCE_CLOSURE_READY_FOR_OWNER_REVIEW` · แยก coordinate `[9,12)` จาก licensed THEME/ORIGIN ownership และตรวจ AB/BA ด้วย companion tests. R03 เปลี่ยนจาก blocked เป็น Expected RED โดยคง denominator. Frozen Fixtures และ Runtime ยังรอ Owner กับ ChatGPT ตรวจรับ. TASK-022 ยัง unchecked. [ผลตรวจและ Proposed Split Diff](reports/thai-pilot-r36-s2-p0-contract-closure.md)

### H-140 — `feat/v0.1-contextual-conversation` / TASK-022 P0 Non-Frozen Fixtures

- `P0_NONFROZEN_AUTHORITY_FIXTURES_READY_FOR_OWNER_REVIEW` · แยก fixture ที่มี authority จาก Knowledge Resources จริงออกจาก coordinate `[9,12)` ใน non-Frozen module. คง Frozen S2 และชุด P0 ก่อนหน้าทุกไบต์. R03 คง Expected RED. TASK-022 ยัง unchecked และ Runtime Implementation รอการตรวจรับ. [Integrity และผล Test-first](reports/thai-pilot-r36-s2-p0-nonfrozen-fixtures.md)

### H-141 — `feat/v0.1-contextual-conversation` / TASK-022 P0 Frozen Compatibility Audit

- `P0_FROZEN_COMPATIBILITY_NEEDS_REVISION` · `NEEDS_OWNER_DECISION`. ตรวจ Frozen S2 13 ไฟล์และพบ 14 methods ที่คาด successful B1 จาก typed fragment ไม่มี predicate. Regression baseline และ Frozen Expected Results คงเดิม. TASK-022 ยัง unchecked และ Runtime Implementation รอ compatibility contract. [Audit](reports/thai-pilot-r36-s2-p0-frozen-compatibility-audit.md) · [Matrix 91 methods](reports/thai-pilot-r36-s2-p0-frozen-compatibility-matrix.md)

### H-142 — `feat/v0.1-contextual-conversation` / TASK-022 P0 Semantic Admission Adjudication

- `P0_STRUCTURAL_SEMANTIC_ADMISSION_NEEDS_OWNER_DECISION` · trace Frozen 14 methods ยืนยันว่า B1 คืน assessment proof ที่ Planner ใช้สร้าง assertion จริง. Frozen และ P0-F02 กำหนดสิทธิ์ต่างกันสำหรับ Candidate เดียวกัน. รอ Owner ตัดสิน semantic admission oracle ก่อน Runtime Implementation. TASK-022 ยัง unchecked. [Trace, Contract Conflict และ focused regression](reports/thai-pilot-r36-s2-p0-semantic-admission-adjudication.md)

### H-143 — `feat/v0.1-contextual-conversation` / TASK-022 Independent Proof Separation

- `NEEDS_REVISION · CONTRACT_CONFLICT` · เสนอ S/B/R แยกกันและตรึง native role-free boundary controls. Frozen S2 ผ่านบน Runtime เดิมแต่ strict snapshot/endpoint admission ยังขัดกับ frozen fixtures และ P0-F02. TASK-022 ยัง unchecked. รอ Owner และ ChatGPT ตรวจสัญญากับ Test-first Delta ก่อน Runtime Implementation. [ผลตรวจและข้อจำกัด](reports/thai-pilot-independent-proof-reconciliation.md) · [Frozen 91-method mapping](reports/thai-pilot-independent-proof-frozen-mapping.md)

### H-144 — `feat/v0.1-contextual-conversation` / TASK-022 Proof Separation & Contract Reconciliation

- `CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION` · ตรวจซอร์สและ Frozen S2 ครบ 91 methods. ยืนยัน B1/Planner conflict กับ P0-F02 และข้อจำกัดของ native bare-OOV/paragraph route. Native licensed controls และ resource-only transfer ใช้เป็น positive evidence ตามขอบที่ตรวจ. TASK-022 ยัง unchecked. รอ Owner และ ChatGPT ตรวจอิสระก่อน Runtime. [ข้อขัดแย้ง, ผลตรวจ และ Owner options](reports/thai-pilot-proof-contract-reconciliation.md) · [Frozen oracles และ trace](reports/thai-pilot-independent-proof-frozen-mapping.md#oracle-separation--current-source-replay)

### H-145 — `feat/v0.1-contextual-conversation` / TASK-022 Final Proof Separation & Frozen Compatibility Adjudication

- `CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION` · ทวน Frozen S2 91 methods และจับ exact B1 payload ใน 14 positive methods. Trace ยืนยัน assessment/Relation wire ที่ส่ง exact Frame ถึง Realizer และช่องว่าง Role/Snapshot/S retention. Native role-free ยัง `NOT_VERIFIED`. TASK-022 ยัง unchecked. รอ Owner และ ChatGPT ตรวจอิสระก่อน Runtime. [Final adjudication](reports/thai-pilot-final-proof-adjudication.md) · [Frozen matrix](reports/thai-pilot-independent-proof-frozen-mapping.md#oracle-separation--current-source-replay)

### H-146 — `feat/v0.1-contextual-conversation` / TASK-022 Semantic Admission & Publication Gate Reconciliation

- `CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION` · กำหนด dependency ของ clause-local S และข้อสรุปที่ต้องใช้ licensed R. Moved cue ถูกกันแต่ selected projection ที่เสีย coverage/subject RAW origins ยังถึง Realizer. Native resource-only 2×2 ผ่านใน Grammar ขณะที่ cross-snapshot intake ยัง RED. Frozen S2 และ P0 conflict ตรงหลักฐานเดิม. TASK-022 ยัง unchecked และรอ Owner กับ ChatGPT ตรวจรับก่อน Runtime. [รายงานและ Owner decision](reports/thai-pilot-semantic-admission-gate-reconciliation.md)

### H-147 — `feat/v0.1-contextual-conversation` / TASK-022 Final Foundation Integrity Repair & Verification

- `CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION` · Owner อนุมัติ Runtime Repair ภายใต้เงื่อนไข Frozen และ Evidence Integrity. ทวน 91 methods และ exact wire ของ 14 positives แล้วพบ Q2 เป็น strict S provenance conflict แยกจาก Fragment Role. Frozen ต้องใช้ exact fixture Entry และตอบทั้งที่ snapshot ไม่ได้ออก Entry นั้น. หยุดก่อนแก้ Runtime. TASK-022 ยัง unchecked. [Focused witness, RED และ Owner decision](reports/thai-pilot-final-foundation-integrity-repair.md)

### H-148 — `feat/v0.1-contextual-conversation` / TASK-022 Fixture Provenance Migration

- `FIXTURE_PROVENANCE_MIGRATION_READY_FOR_INDEPENDENT_REVIEW` · ย้าย Q2 fixture setup ไปใช้ Entry จาก Snapshot Compiler ใน RAM. Frozen S2 ผ่าน 91/91 และคง exact Frame ถึง Realizer. เทสต์ใหม่พิสูจน์ ownership ของ Fixture ผ่าน object identity. Runtime `AnalysisOrigin` ยังมีเพียง TextView และ Turn. TASK-022 คง `[ ]` ระหว่างรอ Owner และ ChatGPT ตรวจอิสระ. [ผลตรวจและข้อจำกัด](reports/thai-pilot-q2-fixture-provenance-migration.md)

### H-149 — `feat/v0.1-contextual-conversation` / TASK-022 Snapshot Authority & Candidate Provenance Contract

- `SNAPSHOT_AUTHORITY_CONTRACT_READY_FOR_OWNER_REVIEW` · ตรึง effective snapshot identity, Candidate authority, Planner proof และ cross-snapshot cache scope. Matrix 16 cases พร้อม expected behavior. Frozen และ Q2 ผ่านบน Runtime ปัจจุบัน. Strict compatibility รอการตัดสิน trusted ingress และ Frozen/P0-F02. TASK-022 ยัง unchecked. [หลักฐานและข้อจำกัด](reports/thai-pilot-snapshot-authority-contract-review.md)

### H-150 — `feat/v0.1-contextual-conversation` / TASK-022 Snapshot Authority Contract Reconciliation

- `SNAPSHOT_AUTHORITY_CONTRACT_RECONCILIATION_READY_FOR_INDEPENDENT_REVIEW` · ตรึง canonical graph manifest, trusted ingress และ S/R/B/C publication gate. ทวน Frozen 13 ไฟล์และ 91 methods. Exact Frozen/P0-F02 conflict คง `CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION` และ Q2 ยังต้อง trusted analysis binding. ขยาย Matrix จาก 16 เป็น 20 cases โดยคง oracles เดิม. TASK-022 ยัง unchecked. [รายงานและ Owner Decision Register](reports/thai-pilot-snapshot-authority-contract-reconciliation.md)

### H-151 — `feat/v0.1-contextual-conversation` / TASK-022A Frozen S2 Compatibility Adjudication

- `FROZEN_S2_COMPATIBILITY_PROPOSAL_READY_FOR_INDEPENDENT_REVIEW` · P0-F02 เป็น Normative Safety Contract. Frozen S2 13 ไฟล์และ 91 oracles คงเดิม. ยืนยัน `CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION` จาก exact B1 payload เดียวกัน. เสนอเก็บ Frozen เป็น historical reference lane และให้ Owner ตรวจรับการแยกจาก normative acceptance. TASK-022 ยัง unchecked. [ข้อเสนอและหลักฐาน](reports/thai-pilot-022a-frozen-s2-compatibility-adjudication.md) · [Mapping 91 methods](reports/thai-pilot-022a-frozen-s2-compatibility-mapping.md)

### H-152 — `feat/v0.1-contextual-conversation` / TASK-022B Historical Baseline Isolation and Exact Wire Closure

- `HISTORICAL_BASELINE_NOT_REPRODUCIBLE` · รับมติแยก Frozen Historical Baseline จาก P0-F02 Normative Safety. Current checkout replay ผ่าน 91/91 ทั้งสอง fresh processes แต่ยังไม่มี Owner-designated isolated reference artifact. ส่ง Typed S/R/B/C and Snapshot Exact Wire, 18-case matrix และ exact conflict evidence ให้ตรวจอิสระ. TASK-022 ยัง unchecked. [Audit และ Exact Wire Proposal](reports/HISTORICAL_BASELINE_ISOLATION_AND_EXACT_WIRE_CLOSURE.md)


### H-153 — `feat/v0.1-contextual-conversation` / TASK-022C Normative Exact Wire Test-first RED

- แยกชุด P0-F02 Normative Exact Wire 18 methods จาก Frozen S2. ผลบน checkout ปัจจุบันคือ Behavioral PASS 58, RED 39 และ BLOCKED_DEPENDENCY 9 จาก 106 subtests. Frozen S2 ผ่าน 91 methods ใน CURRENT_CHECKOUT_REPLAY. Historical Reference คง HISTORICAL_BASELINE_NOT_REPRODUCIBLE. TASK-022 ยัง unchecked และรอ Owner กับ ChatGPT ตรวจอิสระก่อน Runtime Implementation. [หลักฐานและข้อจำกัด](reports/NORMATIVE_EXACT_WIRE_TEST_FIRST_RED.md)


### H-154 — `feat/v0.1-contextual-conversation` / TASK-022D Normative RED Root Cause Consolidation

- Guarded replay ยืนยัน 39 Behavioral RED, 58 PASS และ 9 BLOCKED_DEPENDENCY. แยกต้นเหตุหลัก 8 กลุ่มและเสนอ 5 กลไกกลาง โดยให้ trusted issuance และ evidence validation มาก่อน claim selection กับ publication. Frozen S2 แยกเป็น CURRENT_CHECKOUT_REPLAY และ Historical Reference ยัง HISTORICAL_BASELINE_NOT_REPRODUCIBLE. TASK-022 ยัง unchecked. รอ Owner และ ChatGPT ตรวจอิสระก่อน Runtime Implementation. [Root Cause Audit และ Regression](reports/NORMATIVE_RED_ROOT_CAUSE_CONSOLIDATION.md)


### H-155 — `feat/v0.1-contextual-conversation` / TASK-022E Central Foundation Runtime Repair

- `FOUNDATION_RUNTIME_REPAIR_NEEDS_REVISION` · Implemented trusted Snapshot/ownership, role/complement validation, RAW/NFC และ whole-source coverage, scoped cache และ exact publication grant ใน Experimental Pilot. Normative 97 PASS / 0 RED / 9 BLOCKED. Frozen S2 CURRENT_CHECKOUT_REPLAY ผ่าน 43/91. พบ 14 incompatibilities เดิมและ 34 methods ที่ต้อง adjudicate เพิ่ม. Historical Reference ยัง HISTORICAL_BASELINE_NOT_REPRODUCIBLE. TASK-022 ยัง unchecked. [Integrated repair, regressions และ Owner gate](reports/CENTRAL_FOUNDATION_RUNTIME_REPAIR.md)


### H-156 — `feat/v0.1-contextual-conversation` / TASK-022F Post-Repair Regression Attribution & Compatibility Audit

- Read-only audit ยืนยัน Frozen S2 43/91, Broad 379/460 และ Normative 97 PASS / 9 BLOCKED. จำแนก non-PASS ครบ 81 methods รวม Frozen S2 48 methods. พิสูจน์ detached SPACE coverage regression 4 methods และแยก exact F02 จากบล็อกเกอร์ที่ Owner ยังไม่ตัดสิน. Native role-free publication ยัง NOT_VERIFIED. TASK-022 คง unchecked รอ Owner และ ChatGPT ตรวจอิสระ. [Audit และ Failure Mapping](reports/POST_REPAIR_REGRESSION_ATTRIBUTION_AND_COMPATIBILITY_AUDIT.md)

### H-157 — `feat/v0.1-contextual-conversation` / TASK-022G Neutral Source Coverage Repair

- `NEUTRAL_SOURCE_COVERAGE_REPAIR_READY_FOR_INDEPENDENT_REVIEW` · Experimental Pilot ลงบัญชีช่องว่างแนวนอนจาก TextView โดยตรวจ operands, cues และ RAW/NFC origins ก่อนให้สิทธิ์. 4 Frozen methods ที่ตกเพราะ SPACE กลับมาผ่านครบ. Broad 383/460 และ Normative 97 PASS / 9 BLOCKED. TASK-022 ยัง unchecked. Commit, Remote CI และ Merge รอหลักฐาน Owner. [RED/GREEN, Gap Register และ integrity](reports/NEUTRAL_SOURCE_COVERAGE_REPAIR.md)

### H-158 — `feat/v0.1-contextual-conversation` / TASK-022H-R1 Authoritative Search Budget Replay

- `SEARCH_BUDGET_AUTHORITATIVE_REPLAY_READY_FOR_INDEPENDENT_REVIEW` · Non-Frozen replay ยืนยัน exact lexical issuance และ registered owner แล้วพิสูจน์ RED ที่การคืนผลเมื่อหมดงบ. Planner คง ABSTAIN/INCOMPLETE และ Realizer 0. Frozen S1-A02 คง fixture error เดิม ส่วน Broad 383/460 ตรงกับ baseline. TASK-022 ยัง unchecked. [Replay, RED และ Change Integrity](reports/SEARCH_BUDGET_AUTHORITATIVE_REPLAY.md)

### H-159 — `feat/v0.1-contextual-conversation` / TASK-022H Search Budget Evidence Preservation

- `SEARCH_BUDGET_EVIDENCE_PRESERVATION_READY_FOR_INDEPENDENT_REVIEW` · Experimental Pilot เก็บหลักฐานกับ exact owners เมื่อ required search หมดงบ และคง ABSTAIN/INCOMPLETE โดยไม่มี selection. R1 ทั้ง 9 RED เป็น GREEN และ Broad 383/460 ตรง baseline. Frozen S1-A02 คง fixture error ตาม provenance เดิม. TASK-022 ยัง unchecked. [Runtime evidence, Regression และ Gap Register](reports/SEARCH_BUDGET_EVIDENCE_PRESERVATION.md)

### H-160 — TASK-023-PYBOT PyBot English NLP Feasibility Audit

- 2026-12-08 · `NEEDS_REVISION` · ส่งรายงานวิจัยเบื้องต้นและรอ Source snapshot ที่ Owner อนุญาต เสนอใช้ Thai-only เป็นฐานเปรียบเทียบ พร้อมร่างสัญญาความหมายและชุดทดสอบไทย–อังกฤษสำหรับตรวจรับ ขอบงานคือเอกสารและการตรวจแบบอ่านอย่างเดียว. [รายงาน ข้อจำกัด และผลตรวจ](reports/task-023-pybot-english-nlp-feasibility.md)
- ชื่อ Branch ของ TASK-023-PYBOT ยังไม่มีข้อมูลจาก Owner ความพร้อมก่อน Commit/Push, Remote CI และ Merge ของงานนี้ยังรอหลักฐาน Owner งานถัดไปคือทวน Source โดยตรงเมื่อได้รับ snapshot.

### H-161 — TASK-023C Comparative Language Architecture Experiment

- 2026-12-08 · `EXPERIMENT_READY_FOR_INDEPENDENT_REVIEW` · Thai/English adapters ทดลองใช้ clause grammar และสัญญาความหมายร่วมกัน คู่หลักตรง oracle 15/15 ต่อภาษา Translation Bridge `BLOCKED` เพราะไม่มี engine ที่ได้รับอนุญาต. [ผลทดลอง เหตุผล และข้อจำกัด](reports/task-023c-comparative-language-architecture.md)
- Branch, ความพร้อมก่อน Commit/Push, Remote CI และ Merge รอหลักฐานจาก Owner งานหยุดที่ตรวจรับผลทดลองและข้อจำกัดของตัวเทียบ.

### H-162 — `feat/v0.1-contextual-conversation` / TASK-022H Graph Evidence Retention

- Experimental Pilot เก็บ exact graph Lexemes ที่พิสูจน์แล้วและอยู่ในงบเมื่อ Graph search หยุดกลางทาง. Non-Frozen RED เดิมของรอบนี้ 4 subtests เปลี่ยนเป็น GREEN โดยคง `ABSTAIN/INCOMPLETE` และ Broad Regression เท่ากับ baseline. TASK-022 คง `[ ]` ระหว่างรอ Owner ตรวจรับ. [Root cause, Regression และ Change Integrity](reports/SEARCH_BUDGET_GRAPH_EVIDENCE_RETENTION.md)

### H-163 — `feat/v0.1-contextual-conversation` / TASK-022 Graph Proof Ownership Test-first

- `TEST_FIRST_RED_READY_FOR_INDEPENDENT_REVIEW` · ยืนยัน foreign `NounProof` และ nested Evidence ผ่าน Candidate Registration ได้ แม้ lexical path มาจาก Analysis ปัจจุบัน. เทสต์ Non-Frozen ได้ 3 PASS / 6 Behavioral RED methods และ Broad Regression ตรง baseline. Runtime Repair รอ Owner และ ChatGPT ตรวจรับ. TASK-022 คง `[ ]`. [RED และ Regression](reports/GRAPH_PROOF_OWNERSHIP_TEST_FIRST.md) · [Proposed NounProof Ownership Contract](docs/thai-pilot-graph-proof-ownership-contract.md)

### H-164 — `feat/v0.1-contextual-conversation` / TASK-022 Graph Proof Ownership Runtime Repair

- `GRAPH_PROOF_OWNERSHIP_REPAIR_READY_FOR_INDEPENDENT_REVIEW` · Owner อนุมัติ Runtime Repair. Experimental Pilot ตรวจ exact graph witness และ nested Evidence ก่อนใช้ Graph claim จัดกลุ่ม. Counted merge คง original owners. Ownership suite ผ่าน 9/9, Graph Budget ผ่าน 3/3 และ Broad Regression ตรง baseline. TASK-022 คง `[ ]` ระหว่างรอ Owner และ ChatGPT ตรวจอิสระ. [Runtime repair, RED/GREEN และ Integrity](reports/GRAPH_PROOF_OWNERSHIP_RUNTIME_REPAIR.md)

### H-165 — `feat/v0.1-contextual-conversation` / TASK-022 Graph Authority and Detached Selection Test-first

- `TEST_FIRST_RED_READY_FOR_INDEPENDENT_REVIEW` · Graph issuer รับ witness ที่ผสมเจ้าของและเขียน authority ทับได้. Detached capture ส่ง Candidate ที่ตก Registration ไปถึง Planner และ Realizer. Non-Frozen ได้ 3 PASS / 11 Behavioral RED methods และ Regression ตรง baseline ราย Test ID/Subtest ID. Runtime Repair รอ Owner และ ChatGPT ตรวจรับ. TASK-022 คง `[ ]`. [Test-first, Regression และ Change Integrity](reports/GRAPH_AUTHORITY_DETACHED_SELECTION_TEST_FIRST.md) · [Proposed Authority และ Admission Contract](docs/thai-pilot-graph-authority-detached-selection-contract.md)

### H-166 — `feat/v0.1-contextual-conversation` / TASK-022 Graph Authority and Detached Selection Runtime Repair

- `GRAPH_AUTHORITY_DETACHED_SELECTION_REPAIR_READY_FOR_INDEPENDENT_REVIEW` · Experimental Pilot รักษา Graph authority ตาม exact producer witness และตรวจ Candidate Admission ซ้ำก่อนเลือกและเผยแพร่. Non-Frozen ผ่าน 14/14 methods และ Regression ตรง baseline ราย Test ID/Subtest ID. Human Evaluation เป็น `NOT_TESTED`. TASK-022 คง `[ ]` ระหว่างรอ Owner และ ChatGPT ตรวจรับ. [Runtime, Regression และ Integrity](reports/GRAPH_AUTHORITY_DETACHED_SELECTION_RUNTIME_REPAIR.md) · [Human Evaluation Contract](docs/thai-pilot-human-evaluation-contract.md)

### H-167 — `feat/v0.1-contextual-conversation` / TASK-022 Diagnostic Admission Publication Test-first

- `DIAGNOSTIC_ADMISSION_PUBLICATION_RED_READY_FOR_INDEPENDENT_REVIEW` · ยืนยัน diagnostic owner ทำให้ rejected Event ไปถึง Realizer และ rejected Assessment รบกวนการเผยแพร่ของ valid Candidate. Non-Frozen ได้ 6 PASS / 5 Behavioral RED methods และ Regression ตรง baseline. Runtime Repair รอ Owner และ ChatGPT ตรวจรับ. TASK-022 คง `[ ]`. [ผล RED และ Frozen diagnostic wire](reports/DIAGNOSTIC_ADMISSION_PUBLICATION_TEST_FIRST.md) · [Proposed Contract](docs/thai-pilot-graph-authority-detached-selection-contract.md#proposed-diagnostic-admission-และ-publication-separation)

### H-168 — `feat/v0.1-contextual-conversation` / TASK-022 Diagnostic Admission Publication Runtime Repair

- `DIAGNOSTIC_ADMISSION_PUBLICATION_REPAIR_PENDING_REFERENCE_REPLAY` · Owner รับ Fixture Migration แล้ว. Experimental Pilot แยก diagnostics จาก Candidate Admission และตรวจ exact source projection ก่อน Event realization. ผลชุดล่าสุดผ่าน 14/14 methods และ Frozen focused 3/3 บน CPython 3.12.13 พร้อม deferred annotations ใน RAM. การตรวจโค้ดชุดสุดท้ายบน CPython 3.14.8 รอ interpreter อ้างอิง. TASK-022 คง `[ ]`. [Runtime และผลตรวจ](reports/DIAGNOSTIC_ADMISSION_PUBLICATION_RUNTIME_REPAIR.md)

### H-169 — `feat/v0.1-contextual-conversation` / TASK-022 Event Evidence Lineage and Candidate Isolation Test-first

- `TEST_FIRST_RED_READY_FOR_INDEPENDENT_REVIEW` · Non-Frozen tests ยืนยัน foreign Event evidence, unbound Event Preview และ candidate isolation ใน `_result()`. Native Graph-backed Assessment เป็น `NOT_TESTED`. ขอบ Frozen Preview ที่ตรวจรองรับการแยก typed Assessment preview จาก Event publication. TASK-022 คง `[ ]` รอ Owner และ ChatGPT ตรวจอิสระก่อนพิจารณา Runtime Repair. [Root cause, RED matrix และ Regression Mapping](reports/TASK_022_EVENT_EVIDENCE_LINEAGE_AND_CANDIDATE_ISOLATION.md)

### H-170 — `feat/v0.1-contextual-conversation` / TASK-022 Event Publication Foundation Repair

- `EVENT_PUBLICATION_REPAIR_READY_FOR_INDEPENDENT_REVIEW` · Experimental Pilot ตรวจ Event Evidence กับ exact lexical path และ Analysis ต้นทาง, แยก Preview จาก Publication และเก็บ indices ของ Candidate ที่ผ่านเมื่อ peer ตก structure. RED เดิม 12/12 เป็น GREEN. Regression 95/96 ตรง baseline. CPython 3.14.8 และ Owner Full Suite ยัง `NOT_TESTED`. TASK-022 คง `[ ]` ระหว่างรอ Owner และ ChatGPT ตรวจรับ. [ผลตรวจราย ID และ Change Integrity](reports/TASK_022_EVENT_PUBLICATION_FOUNDATION_REPAIR.md)

### H-171 — `feat/v0.1-contextual-conversation` / TASK-022 Independent Findings Test-first Consolidation

- `NEEDS_REVISION` · Non-Frozen oracles ยืนยันช่องว่างหลัง Grant ใน CONFIRM/PURPOSE, การล้าง selection เมื่อ projection ปน rejected Frame, phase ที่ขัดกับ lexical evidence และ object ที่เพิ่มในข้อความตอบ. Native Graph-backed Assessment คง `BLOCKED`. Regression 95/96 ตรง baseline ราย ID. TASK-022 คง `[ ]` ระหว่างรอ Owner และ ChatGPT ตรวจรับ Contract. [ผล RED และ Change Integrity](reports/TASK_022_INDEPENDENT_FINDINGS_TEST_FIRST_RED.md) · [Proposed Test Contract](docs/task-022-independent-findings-test-contract.md)

### H-172 — `feat/v0.1-contextual-conversation` / TASK-022 Foundation Repair Consolidation

- `FOUNDATION_REPAIR_CONSOLIDATION_READY_FOR_INDEPENDENT_REVIEW` · Non-Frozen 12 RED เป็น GREEN และ native Graph-backed Assessment ผ่านสองลำดับ. Focused Regression 95/96 คงเดิม, Broad 442/529 จาก 441/529, `NEW_REGRESSION=0` ในชุดที่ตรวจ. TASK-022 คง `[ ]` ระหว่างรอ Owner และ ChatGPT ตรวจรับ. [หลักฐานและ Change Integrity](reports/TASK_022_FOUNDATION_REPAIR_CONSOLIDATION.md)

### H-173 — `feat/v0.1-contextual-conversation` / TASK-022 Final Independent Verification

- `NEEDS_REVISION` · Regression ตรง H-172 ราย ID. Native Graph-backed Assessment ผ่าน แต่ controlled complete Graph Admission ยังรับ ACQUIRE ที่เปลี่ยน object หรือ quantity ให้ขัดกับหลักฐาน. TASK-022 คง `[ ]` รอ Owner และ ChatGPT ตรวจรับผลและ Proposed Test-first. [Final Verification Report](reports/TASK_022_FINAL_INDEPENDENT_VERIFICATION.md)

### H-174 — `feat/v0.1-contextual-conversation` / TASK-022 Graph Semantic Consistency Repair

- `READY_FOR_INDEPENDENT_REVIEW` · Graph witness สำหรับ counted Frame ตรวจ exact THEME, object และจำนวนจาก lexical operands ก่อน Admission. Non-Frozen RED ทั้ง 16 แขนเป็น GREEN. TASK-022 คง `[ ]`. [ผลตรวจและข้อจำกัด](reports/TASK_022_GRAPH_SEMANTIC_CONSISTENCY_REPAIR.md)

### H-175 — `feat/v0.1-contextual-conversation` / TASK-022 Final Evidence Completion

- ตรวจ exact lexical path ของ counted operands และบันทึก manifest สำหรับ Owner. Negative probes ของ copied cardinal/classifier ถูกปฏิเสธทั้งสองลำดับ. TASK-022 คง `[ ]` รอ independent review และ Owner Full Suite. [Final Evidence Completion](reports/TASK_022_FINAL_EVIDENCE_COMPLETION.md)

### H-176 — `feat/v0.1-contextual-conversation` / TASK-022 Consolidated Snapshot Authority & Graph Structure Repair

- Experimental Pilot คัดทะเบียนต่าง Analysis ออกจาก Selection ราย Candidate และตรวจ lexical adjacency ก่อนเก็บ OOV. การตรวจ CPython 3.14.8 ยืนยันว่า positive controls ที่อาศัย owner ต้นทางผ่าน และ Fixture เดิมที่สร้าง origin ใหม่ยังตกตามขอบเขต authority. TASK-022 คง `[ ]` รอ Owner และ ChatGPT ตรวจรับ รวมถึง Owner Full Suite, Remote CI และ Merge. [Root cause, RED/GREEN และ Change Integrity](reports/TASK_022_SNAPSHOT_GRAPH_STRUCTURE_REPAIR.md)

### H-177 — `feat/v0.1-contextual-conversation` / TASK-022 Final Independent Evidence Reconciliation

- `OPEN / NEEDS INDEPENDENT REVIEW` · เทียบ Broad ราย Test ID และ Subtest ID บน CPython 3.14.8 ได้ `NEW_REGRESSION=0` ในขอบที่ตรวจ. A/B และ B/A คง exact owner, Frame และหลักฐานต้นทาง ส่วน B1 สร้าง AssessmentProof แยกต่อการประเมิน. Runtime, Tests และ Expected Results คงเดิม. รอ Owner และ ChatGPT ตรวจรับความหมายของ Proof identity และ Owner Clean-Checkout Verification. [ข้อสรุปและหลักฐาน](reports/TASK_022_FINAL_INDEPENDENT_EVIDENCE_RECONCILIATION.md)

### H-178 — `feat/v0.1-contextual-conversation` / TASK-022 Final Publication Path Adjudication

- `OPEN / OUTSIDE_TRUSTED_CONTRACT` สำหรับ copied AssessmentProof ที่ส่งตรงเข้า private Publication helper. เส้นทาง SUPPORTED และ PARTIAL จาก Public Analyzer ส่ง exact selected B1 admission ถึง Publication. Grant สำหรับ Frame ทั่วไปใช้ Candidate Admission และปฏิเสธ assessment projection. Runtime, Tests และ Expected Results คงเดิม. รอ Owner และ ChatGPT ตรวจรับ. [Call graph และผลพิสูจน์](reports/TASK_022_FINAL_PUBLICATION_PATH_ADJUDICATION.md)

### H-179 — `feat/v0.1-contextual-conversation` / TASK-022 Final Verification

- `READY_FOR_OWNER_VERIFICATION` · CPython 3.14.8 จาก Python Framework รัน Focused 65 methods ได้ผลตรงกับฐานราย ID รวม 9 `BLOCKED_DEPENDENCY`. ตรวจ exact selected B1 proof handoff และ Change Integrity โดยคง Runtime, Tests และ Expected Results. TASK-022 คง `[ ]` และรอ Owner Full Suite, ChatGPT review และหลักฐาน Merge. [Final Verification, Skip Adjudication และ Owner command](reports/TASK_022_FINAL_VERIFICATION.md)

### H-180 — `feat/v0.1-contextual-conversation` / TASK-022 Snapshot Binding and Lexical Lattice Fixture Consolidation

- `OPEN / NEEDS OWNER VERIFICATION` · ซ่อม Fixture ให้เก็บทะเบียนจาก Analysis จริงและใช้ lexical lattice จาก Producer จริง. Local replay บน CPython 3.14.8 ลด Snapshot fixture errors 29 → 0 และ adjacency errors 27 → 0. ได้ 27 methods กลับมาผ่าน และ 23 legacy records เปลี่ยนจาก error เป็น assertion failure ที่ยังเป็น BASELINE_RED. Runtime และ Expected Results คงเดิม. TASK-022 คง `[ ]` รอ Owner Full Suite IDs และ ChatGPT ตรวจรับ. [Root cause, regression IDs และ Change Integrity](reports/TASK_022_SNAPSHOT_LATTICE_ROOT_CAUSE_CONSOLIDATION.md)

### H-181 — `feat/v0.1-contextual-conversation` / TASK-022 Compositional Identity, Copula and Negation

- `OPEN / NEEDS INDEPENDENT REVIEW` · เพิ่ม grounded copula overlay ใน Pilot profile ปัจจุบันและคง pinned foundation snapshot. Grammar ประกอบ classification, identification และ polarity response พร้อมรักษา scope, exact evidence และ Publication Grant. Focused 100 methods ได้ Exit 0 พร้อม 9 dependency skips. Broad ราย ID เทียบ H-180 ได้ `NEW_REGRESSION=0`. TASK-022 คง `[ ]` รอ Owner และ ChatGPT ตรวจรับ. [Contract](docs/task-022-copula-contract.md) · [Resource A/B, Runtime และผลตรวจ](reports/TASK_022_COMPOSITIONAL_COPULA_GENERALIZATION.md)

### H-182 — `feat/v0.1-contextual-conversation` / TASK-022 Knowledge Type and Semantic Role Decoupling

- `OPEN / NEEDS INDEPENDENT REVIEW` · Resource แบบ opt-in ใช้ grounded nouns ร่วมกับ `IS_A` เพื่อให้ classification และ counted THEME ใช้ความรู้ร่วมกัน. คง Frozen grounded precedence และ WordNet proof สำหรับคำนามนอก overlay. Focused 54 methods ได้ Exit 0. Broad เทียบ H-181 ราย ID ได้ `NEW_REGRESSION=0`. TASK-022 คง `[ ]`. [ข้อวินิจฉัย A/B, RED/GREEN และ Change Integrity](reports/TASK_022_NOUN_ROLE_DECOUPLING.md)

### H-183 — `feat/v0.1-contextual-conversation` / TASK-022 Cross-Construction Knowledge Generalization

- `OPEN / NEEDS INDEPENDENT REVIEW` · A/B/A ยืนยันการนำ resource เดิมไปใช้กับ polarity, counted predicates และอนุประโยคอิสระ พร้อมตรวจคำนามนอก overlay และ WordNet THEME. ทดลอง resource ในหน่วยความจำกับกลุ่มเครื่องดื่มและบันทึกผลที่ต่างจาก oracle แรก. Broad ราย ID ตรง H-182. TASK-022 คง `[ ]`. [ขอบ transfer และหลักฐานตรวจซ้ำ](reports/TASK_022_CROSS_CONSTRUCTION_GENERALIZATION.md)

### H-184 — `feat/v0.1-contextual-conversation` / TASK-022 Generalized Classifier Compatibility and Transfer

- `OPEN / NEEDS INDEPENDENT REVIEW` · A/B/A ยืนยัน class license จาก resource ผ่าน counted construction เดิมและคง WordNet THEME สำหรับคำนามนอก overlay. ตรวจพบช่องว่างระหว่าง Project Concept Graph กับดัชนี classifier ในกรณีจักรยาน และข้อจำกัดของ supplement สำหรับ «เครื่อง». Focused 60 methods ตรง baseline ราย ID. Runtime และ Expected Results คงเดิม. [Schema audit, oracle reconciliation และหลักฐาน](reports/TASK_022_CLASSIFIER_COMPATIBILITY.md)

### H-185 — `feat/v0.1-contextual-conversation` / TASK-022 Unified Concept-to-Classifier Resolution

- `OPEN / NEEDS INDEPENDENT REVIEW` · Quantity composition ใช้ project `IS_A` ภายใต้ classifier class license เดิม. Admission ตรวจ exact GraphEdge จาก Snapshot พร้อมจำนวนและ lexical operands. Transfer ผ่านจักรยาน รถราง และน้ำขิง พร้อมคง WordNet THEME และ duplicate validation. [Root cause, architecture decision, regression และ integrity](reports/TASK_022_CONCEPT_CLASSIFIER_RESOLUTION.md)

### H-186 — `feat/v0.1-contextual-conversation` / TASK-022 Quantity Frame and Evidence Integrity

- `OPEN / NEEDS INDEPENDENT REVIEW` · ปิดกรณีลบ nominal structure หรือใช้ numeral เพียงบางส่วนแล้วเสนอจำนวนใหม่. คง Graph และ WordNet evidence เดิม และแยก diagnostic projection จาก Admission authority. Focused 12 methods ผ่าน. Targeted 145 methods มี 6 baseline failures เดิมและ `NEW_REGRESSION=0`. [Root cause, RED/GREEN และ Change Integrity](reports/TASK_022_QUANTITY_FRAME_INTEGRITY_CLOSURE.md)

### H-187 — `feat/v0.1-contextual-conversation` / TASK-022 Evidence-grounded Multi-frame Conversation

- `OPEN / NEEDS INDEPENDENT REVIEW` · Pilot ปัจจุบันรับรู้ A2/G6 แยกตาม Grant ราย Frame และถามชี้แจงเมื่ออีก clause ยังมีหลายทางอ่าน. Grammar, Admission, WordNet witness, Quantity authority และ frozen profile policy คงเดิม. Focused 18 methods ผ่าน และ Targeted เทียบราย ID ได้ `NEW_REGRESSION=0`. [Root cause, public results และ regression](reports/TASK_022_INDEPENDENT_ACKNOWLEDGMENT.md)

### H-188 — `feat/v0.1-contextual-conversation` / TASK-022 Generalized Clause Composition

- `OPEN / NEEDS INDEPENDENT REVIEW` · เพิ่มคำตอบคู่ assessment กับ direct statement ผ่าน grounded COORDINATION และ CONTRAST แบบ opt-in. คง exact B1 proof และ Grant ราย Frame. Targeted replay ตรง H-187 ครบ 877 records. [Resource-only A/B, transfer และ Change Integrity](reports/TASK_022_GENERALIZED_CLAUSE_COMPOSITION.md)

### H-189 — `feat/v0.1-contextual-conversation` / TASK-022 Natural Thai Generalization R1

- `OPEN / NEEDS INDEPENDENT REVIEW` · ผูกคำลงท้ายและวรรคตอนของคู่ assessment กับ Act ที่มีหลักฐานจาก clause ต้นทาง. Transfer ผ่าน counted Project Graph และ Event ที่ละกรรม. Targeted replay ตรง H-188 ครบ 900 records. [ผลตรวจและแนวทาง Owner Evaluation](reports/TASK_022_NATURAL_THAI_R1.md)

### H-190 — `feat/v0.1-contextual-conversation` / OWNER_HUMAN_EVALUATION_R2_HARNESS

- `EVALUATION_HARNESS_READY_FOR_OWNER_REVIEW` · เพิ่มเครื่องมือ RAM แยกสี่ Track และหลักฐาน publication จาก sink จริง. Focused และ regression ที่เกี่ยวข้องผ่าน 64 methods. Human Evaluation ยังรอ Owner. [วิธีใช้และหลักฐาน](reports/OWNER_HUMAN_EVALUATION_R2_HARNESS.md)

### H-191 — `feat/v0.1-contextual-conversation` / Generalized Help Request Composition R1

- `GENERALIZED_HELP_REQUEST_COMPOSITION_READY_FOR_INDEPENDENT_REVIEW` · TASK-022 `OPEN`. Owner R2 พบ HELP evidence ครบแต่ไม่มี Candidate ในสามกรณี. รอบนี้ใช้ beneficiary license และหลักฐานใน clause เดียวกันเพื่อแยกคำขอ ข้อเสนอ คำถามความสามารถ และเหตุการณ์ตาม scope. เลือกนโยบายจากงานศึกษาวัจนกรรมอ้อมและการแยกการอ่านจากการวางแผนใน PyBot ที่ revision อ้างอิง. รอ Owner ประเมินการตีความและความเป็นธรรมชาติ. [สัญญาและที่มา](docs/task-022-help-request-composition-contract.md) · [ผลตรวจและข้อจำกัด](reports/TASK_022_HELP_REQUEST_COMPOSITION.md)

### H-192 — `feat/v0.1-contextual-conversation` / HELP_BENEFACTIVE Claim-to-Evidence Admission Repair

- TASK-022 `OPEN` · Independent Frame Role Audit พบว่า recapture Candidate ด้วย path ที่ออกจริงแต่เปลี่ยน Recipient หรือ negation target ยังได้รับ Grant. Grammar จึงส่งหลักฐานการสร้าง reading ให้ Admission ตรวจโดยผูกกับ Analysis, Snapshot และ exact edges. คงสัญญาภาษาเดิมและรอ Owner Review. [สัญญา](docs/task-022-help-request-composition-contract.md#claim-to-evidence-admission) · [ผล RED/GREEN และข้อจำกัด](reports/TASK_022_HELP_CLAIM_ADMISSION.md)

### H-193 — `feat/v0.1-contextual-conversation` / TASK-022 Phase 2

- TASK-022 `OPEN` · Experimental Pilot เก็บเวลาอ้างอิง แง่ลักษณะ และลำดับเหตุการณ์ด้วย exact producer evidence จาก Grammar ถึง Candidate Admission และ Planner. ยืนยัน `COMPLETED` ผ่าน Public Session และตรวจซ้ำผลแก้สี่ข้อจาก Independent Review. รอ Owner Full Suite และ Owner ตรวจรับ. [ผลตรวจและ Change Integrity](reports/TASK_022_PHASE2_TEMPORAL_SOURCE_CONTINUITY.md)

### H-194 — `feat/v0.1-contextual-conversation` / TASK-022 Phase 3

- TASK-022 `OPEN` · เก็บผลอ่าน clause ทั้งสองทิศใน diagnostics ของ `UNSUPPORTED` และแก้คำถามกรณี Actor กำกวมจาก admitted owners. คงสิทธิ์ของ licensed PARTIAL และรอมติ Owner เรื่อง role-free assertion. รอ Owner Full Suite และ Independent Review. [RED/GREEN, actual responses และ Change Integrity](reports/TASK_022_PHASE3_PARTIAL_UNDERSTANDING.md)

### H-195 — `feat/v0.1-contextual-conversation` / TASK-022 Session Memory Foundation Discovery

- TASK-022 `OPEN` · ตรวจ NameFact, Working Context และ Structured Memory ผ่าน Public Session. พบช่องว่างด้าน typed claim, entity identity และ classifier compatibility. เสนอ admission, revision และ retrieval กลางสำหรับ RAM ภายใน Session โดยคงจังหวะ commit ของ NameFact เดิม. Runtime คงเดิมและรอ Owner อนุมัติสัญญา. [Discovery, replay และ roadmap](reports/TASK_022_SESSION_MEMORY_FOUNDATION_DISCOVERY.md)

### H-196 — `feat/v0.1-contextual-conversation` / TASK-022 Integrated Contextual Conversation

- TASK-022 `OPEN` · เสนอ Integration Contract ที่ใช้ exact semantic proof ก่อน Memory Admission, checked referent ก่อน retrieval และ typed result เข้า Planner. Public baseline 52 turns ยืนยันขอบ classifier และ demonstrative ที่ยังขาด guard. คง Runtime และ Frozen Results และรอ Owner อนุมัติ Test-first. [สัญญาและ architecture](docs/task-022-integrated-contextual-conversation-contract.md) · [ผลตอบจริงทุก turn](reports/TASK_022_INTEGRATED_CONTEXTUAL_CONVERSATION.md)

### H-197 — `feat/v0.1-contextual-conversation` / TASK-022 End-to-end Session Memory

- TASK-022 `OPEN` · เชื่อมการตรวจลักษณนามและการผูกตัวอ้างก่อนอ่านเข้ากับ Pilot Session และ Dialogue Planner. เก็บ revision และหลักฐานใน RAM แบบมีเพดาน. Public replay แสดง invalid admission, การแก้จำนวนและการกลับหัวข้อที่ระบุได้. รอ Owner Verification, Independent Review และ Owner Full Suite. [ผลบทสนทนา Regression และ SHA-256](reports/TASK_022_END_TO_END_SESSION_MEMORY.md)

### H-198 — `feat/v0.1-contextual-conversation` / TASK-022 Multi-topic Contextual Conversation

- TASK-022 `OPEN` · Pilot Track B เชื่อมหัวข้อกับ typed slots ข้าม Turn ด้วย published Focus และ source binding. การเปิดเรื่องเดิมแบบกำกวมใช้คำถามชี้แจง ส่วน correction และ historical lookup รักษา revision lineage. รอ Owner Verification, Independent Review และ Owner Full Suite. [Runtime diff, Public replay, Regression และ Integrity](reports/TASK_022_MULTI_TOPIC_CONTEXTUAL_CONVERSATION.md)

### H-199 — `feat/v0.1-contextual-conversation` / TASK-022 Track B Failure Audit

- TASK-022 `OPEN` · Read-only audit เทียบ Public Session 46 Turn กับ exact lexical paths และ evidence trace. ยืนยันช่องว่าง lexical handoff, construction และ cross-turn projection แยกจากสัญญาแก้ชื่อ. Non-Git Regression ตรง H-198 ราย ID. ผลและลำดับเสนอรอ Owner และ Independent Reviewer. [Audit, trace และขอบการตรวจ](reports/TASK_022_TRACK_B_FAILURE_AUDIT.md)

### H-200 — `feat/v0.1-contextual-conversation` / TASK-022 Milestone 1 Lexical Evidence

- TASK-022 `OPEN` · Experimental Track B ส่งขอบคำ exact จากทรัพยากรเดิมให้ Grammar และใช้ owned ANIMAL witness สำหรับ preference THEME. ความหมายที่ผ่าน witness แสดงใน actual response. ขอบคำที่มีหลักฐานระดับ recognition มี diagnostics แยก. รอ Owner Verification, Human Evaluation และ Independent Review. [Runtime diff, before/after และ Regression](reports/TASK_022_M1_LEXICAL_EVIDENCE.md)

### H-201 — `feat/v0.1-contextual-conversation` / TASK-022 Milestone 2 Semantic Sufficiency and Dialogue Continuity

- TASK-022 `OPEN` · Track B ตรวจการรักษาความหมายจาก partial reading และใช้เฉพาะคำถามหรือตัวอ้างที่ส่งสำเร็จพร้อม provenance ของ Turn. ใช้ Runner เดิมเพื่อทดสอบข้อความใหม่. การประเมินโดย Owner และ Independent Review ยังรอผล. [สัญญา](docs/task-022-m2-semantic-continuity.md) · [Public runtime, regression และ integrity](reports/TASK_022_M2_SEMANTIC_CONTINUITY.md)

### H-202 — `feat/v0.1-contextual-conversation` / TASK-022 Milestone 3 Everyday Conversation

- **Implemented and integrated · Experimental Track B · TASK-022 OPEN** ใช้ shared evaluator ประกอบกิจกรรมและบทบาทตาม lexical licenses. Candidate Admission ผูกหลักฐานกับทางอ่านเดิม. Planner เลือกกลยุทธ์ตาม Act และ Frame ก่อน Realizer สร้างคำตอบ. รอ Owner Human Evaluation และ Independent Review. [สัญญาและ Impact Matrix](docs/task-022-m3-everyday-conversation.md) · [ผลตรวจและข้อจำกัด](reports/TASK_022_M3_EVERYDAY_CONVERSATION.md)

### H-203 — `feat/v0.1-contextual-conversation` / TASK-022 R2-B Stage 1 Project Memory Authorization

- **Implemented and integrated · Experimental Track B · TASK-022 OPEN** การเก็บ Project `INTENT` ต้องมี construction ที่ระบุบทบาทของโครงการจากข้อความปัจจุบันและ Focus ที่เผยแพร่จาก Turn ก่อน. Runner แสดง Reading, Write Proposal และผลหลังส่งแยกกัน. รอ Owner Human Evaluation และ Independent Review. [สัญญา](docs/task-022-r2b-project-memory-authorization.md) · [ผลตรวจ](reports/TASK_022_R2B_STAGE1_PROJECT_MEMORY_AUTHORIZATION.md)

### H-204 — `feat/v0.1-contextual-conversation` / TASK-022 R2-B Stage 2 Resource-to-Semantics Transfer

- **Implemented and integrated · Experimental Track B · TASK-022 OPEN** Resource Overlay ส่งผล Grammar พร้อม Path ต้นทางเข้า Candidate Admission เดิม. ผล Partial ใช้ Semantic Authorization แยกจาก Publication Grant และ Delivery Receipt. Search Domain เก็บเพดานที่ชนและทางที่ตรวจแล้ว. เส้นทางตอบรับจำกัดที่กรอบการเคลื่อนไหวซึ่ง Strategy เดิมใช้ได้และหลักฐานครบสำหรับ Claims ที่ตอบ. รอ Owner Human Evaluation และ Independent Review. [Contract, ก่อนและหลัง, Regression และ Integrity](reports/TASK_022_R2B_STAGE2_SEMANTIC_TRANSFER.md)

### H-205 — `feat/v0.1-contextual-conversation` / TASK-022 WP1-B QA-01

- **Standalone · TASK-022 OPEN · PENDING DOT REVIEW** Live `submit` แยก `BUSY`, `LIFECYCLE_FENCE` และ `FAULT` ข้อมูลที่ส่งกลับแยกจากแถวใน RAM ผู้ที่ได้สิทธิ์คืนสิทธิ์ครั้งเดียวโดยไม่เปิดให้เริ่มซ้ำ คง Legacy และปิด Publication Sink [ผลตรวจรายเมธอดและ SHA-256](reports/TASK_022_WP1B_QA01.json)
