# TASK-022-R36-S2 — Planner Semantic Preservation Audit & Test-first Contract

**Audit complete · Proposed Contract · รอ Owner และ ChatGPT ตรวจรับ**

Phase 1 ให้ Frame ครบใน 13 แถว assessment ของโจทย์ที่ผ่าน Grammar (12 ข้อความไม่ซ้ำ) และ Planner ได้ Frame เดิมครบทั้ง 13 แถว คำตอบยังละผู้ถูกประเมินหรือคุณสมบัติและขอบการปฏิเสธบางส่วนทุกแถวในกลุ่มนี้ ส่วน Publication ส่งข้อความจาก Plan ตรงตามที่ได้รับ

## 1. Candidate Identity และ Source Provenance

| รายการ | ขอบของหลักฐานรอบนี้ |
| --- | --- |
| Checkout | `/Users/siwakornbundi/Project/thai-anti-scam-ai` บน Darwin arm64, CPython 3.14.8, UCD 16.0.0 ใช้ชื่อ Branch `feat/v0.1-contextual-conversation` จากบันทึกโครงการ |
| Pilot / Production | `resource_fingerprints()` ให้ Pilot `b6f51bb441b236a1aba8133cdbdf63bfc29d9e8b7cb6b9e7f316e17ece2e76bd` และ Production `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26` ตรงหลักฐาน Phase 1 |
| Module origins | ตรวจ `__file__` ของ Pilot package, Grammar, model, Planner, Realizer, Lexicon, Session adapter และ Conversation API อยู่ใน checkout ข้างต้น Grammar SHA-256 `7f85d127bfbad84a67c8036675ab2a7915fc966ea7fdc5940100c97a3ddeeb6b` และ Planner `079bae5312f0c25ac5016219ba62dbe045c258ada7e9d52856ba444f7e45c0c3` |
| Configuration | `foundation_knowledge().digest` = `223b877970e46fd36ba1eeae69c16b4f3c963541472bef5a7d8c67cb3a59bbc4` ใช้ `analyze(text, knowledge=kb, graph_profile="E", conversation_foundation=True)` กับงบปริยาย ตรง content route ของ opt-in CLI |
| หลักฐานย้อนหลัง | R35 candidate `58cf97b7ed020d5b1ce97cb4dc7497b4a6d671a1` เป็น reference ในรายงาน Phase 1 ตัวตนรอบนี้ยืนยันด้วยไฟล์ที่ import และ fingerprints โดยไม่อ่าน Git ส่วน banner `thai-pilot.r32.1` มีค่าเดียวกันใน R35 และ Phase 1 [Phase 1](thai-pilot-r36-s1-test-first.md#8-phase-1--grammar-composition) · [Manual audit](thai-pilot-r36-manual-validation-audit.md) |
| Reading identity | `Analysis.selected_indices` ชี้ตำแหน่งภายใน `Analysis.candidates` ของการวิเคราะห์ครั้งนั้น Candidate เจ้าของเก็บ `frames/acts/relations`, marker `S1_QUALITY_ASSESSMENT` และ `lexical_path` ทั้งเส้น Index อาจเลื่อนเมื่อสลับ Candidate ให้เทียบเจ้าของที่ resolve แล้วด้วย binding และ path |

ตัวอย่าง trace ที่ตรวจผ่าน `analyze → plan` จริง ทั้งสองกรณีมี owner ที่ index 0, `Act("STATE", …)` และ `QUALITY/ดี/s.127` จาก path ของ owner เดียวกัน พิกัดเป็น code points แบบครึ่งเปิดและทุกช่วงด้านล่างมี `mapping=EXACT`.

| Input | Frame และ refs ตามลำดับที่ Grammar ใช้ | Plan และข้อความที่ sink ได้ |
| --- | --- | --- |
| ผมไม่ดี | `ATTRIBUTE/QUALITY`, `assessment.person=SPEAKER`, `CLAUSE_PREDICATE` กับ `NEGATIVE/PREDICATE` ที่ clause ใช้ `subject=0 [0,2)`, `negation=1 [2,5)`, `quality=2 [5,7)` | `ACKNOWLEDGE_SCOPED`, basis `("predicate", "polarity", "object", "aspect")` ได้ «เข้าใจครับ ข้อความนี้ปฏิเสธเรื่องเรื่องที่ถามถึง» |
| ผมเป็นครูไม่ดี | `ATTRIBUTE/ROLE`, `actor=SPEAKER`, `object=ครู`, clause `POSITIVE`, `negates=None` พร้อม `ROLE_COMPLEMENT`, modifier `NEGATIVE` ใช้ refs `subject=0 [0,2)`, `copula=1 [2,6)`, `role_head=2 [6,9)`, `negation=3 [9,12)`, `quality=4 [12,14)` | `ACKNOWLEDGE_ENTITY`, basis `("predicate", "concept", "object", "polarity", "modality")` ได้ «เข้าใจครับ บทบาทที่บอกคือครู» |

JSON-to-dict จาก diagnostic writer ในสองกรณีนี้และ « ผม ดีอะ » มี public Frame ตรงกับ Frame ของ owner ทั้งสามกรณี `plan.basis` ใน JSON เท่ากับ tuple ที่ Planner คืน ส่วน `publication.text` ตรงกับข้อความที่ส่งจริง [Analysis projection](../experiments/thai_pilot/__init__.py#L88) · [Diagnostic writer](../experiments/thai_pilot/interactive.py#L33)

## 2. Planner Data Flow

**Standalone และ Implemented and integrated ใน Experimental Pilot opt-in** แสดง content route ที่ตรวจ ลำดับกล่อง Plan คือการประกอบถ้อยคำภายใน Planner ก่อนคืน `Plan`.

```mermaid
flowchart TD
    G["Grammar · สร้าง Frame, Act และ evidence refs"] --> C["Candidate Admission · ผูก lexical path เจ้าของ"]
    C --> A["Arbitration · ตัดสินสถานะและเลือกทางอ่าน"]
    A --> I["Planner Input · ส่ง status, Frames, Acts, Relations และ Candidates"]
    I --> P["Planner · เลือกสาระจาก Frame และ Act"]
    P --> R["Entity Realization · เรียบเรียงจากฟิลด์เดิมใน planner.py"]
    R --> L["Plan · strategy, text และ basis"]
    L --> S["Standalone · แสดง Plan.text"]
    L --> M["Opt-in Session Adapter · เลือกผลที่จะส่งสำหรับ Turn"]
    M --> T["Accept Turn · ออก ticket จาก Reply"]
    T --> D["Deliver Reply · เขียน ticket.reply.text และ flush"]
    D -->|ยืนยัน receipt หลังเขียนครบและ flush| Y["Published Response · เผยแพร่สำเร็จ"]
    D -->|write, flush หรือ finalize ล้มเหลว| U["Unconfirmed Response · ไม่มี published context ใหม่"]
```

`_result()` ส่ง selected owners เมื่อเปิด refined Planning หรือผลเป็น `PARTIAL` ส่วน configurations อื่นอาจส่ง candidates ทั้งหมด แม้ `frames` ที่ส่งเป็น projection จาก Arbitration แล้ว พฤติกรรมหลังเป็นข้อจำกัดเรื่องรูป input ของ Planner และสองเส้นทางใช้ `plan()` เดียวกัน กรณี `PARTIAL` อาจใช้ `independent_focus` ตามกฎเดิม ส่วน `assess()` ประกอบรายงาน sufficiency หลังได้ Plan [Planner input](../experiments/thai_pilot/__init__.py#L88) · [Planner routes](../experiments/thai_pilot/planner.py#L341) · [Session adapter](../experiments/thai_pilot/experimental_context.py#L138) · [Sink](../thai_ai/conversation.py#L393)

## 3. Frame-to-Plan Field Mapping

| ข้อมูล | แหล่งที่ Planner รับ | การใช้และการเก็บปัจจุบัน |
| --- | --- | --- |
| ผู้กล่าว / Actor | ผู้ส่ง turn อนุมานเป็น `SPEAKER` สำหรับ top-level `DIRECT/ASSERTED` กับ `STATE` ของ owner ส่วน `Frame.actor` คือ role holder หรือ actor ของ predicate นั้น เช่น `REPORT` | ข้อความบวกของ quality ใช้ «คุณประเมิน» แต่ basis ไม่อ้าง Act. Role acknowledgment ละ holder ทั้งแบบ bare และ qualified. Positive legacy quote เก็บ reporter ใน Frame และตอบรับ scope รวม |
| Assessment Target | `assessment.person` สำหรับ person quality, `Frame.object` สำหรับ noun quality, `Frame.actor + object` สำหรับบทบาทของบุคคล | `_entity_reply()` ใช้ `object` ผ่าน `nominal_label()` Person quality ได้ข้อความหัวข้อทั่วไป ส่วน qualified role เหลือ role label |
| Predicate / Quality Sense | `Frame.predicate/concept`, `assessment.quality_sense_id/quality_label` ที่ผูกกับ evidence ของ owner. Positive noun legacy ไม่มี assessment และอ่าน sense ได้จาก path | `predicate/concept` dispatch ผ่าน lookup เดิม ไม่มี typed quality ใน Plan. Legacy positive noun สื่อการประเมินทางบวกตาม oracle เดิม |
| Clause Polarity | `Frame.polarity/negates` | Generic negative branch รักษาทิศบวก/ลบระดับ clause ในการเลือก strategy แต่คำว่า «ปฏิเสธเรื่อง…» ขาด operand คุณสมบัติหรือสถานะการเป็นในตัวอย่างที่ตรวจ |
| Modifier Polarity / Attachment | `assessment.modifier_polarity` แยกจาก clause polarity, `attachment` จำแนก `CLAUSE_PREDICATE` กับ `ROLE_COMPLEMENT` | ไม่มีการอ่านสองฟิลด์นี้ใน `_entity_reply()`. บทบาท bare กับ qualified ได้ Plan เท่ากันเมื่อฟิลด์ที่ทางเดิมอ่านตรงกัน |
| NEG Scope | `negates=PREDICATE` และ clause evidence สำหรับ clause negative. `assessment.evidence_refs.negation` ผูกกับ quality เมื่อ attachment เป็น complement. Bare role NEG อยู่ก่อน copula | Plan มีชื่อ `polarity` ซึ่งหมายถึง clause ในทางนี้ แต่ไม่ระบุ operand, `negates` หรือ ref. Modifier NEG ถูกละ |
| RAW/NFC, particle และ spacing | `TextView`, `Frame.evidence` และ `Candidate.lexical_path`. Refs นับบน evidence tuple ของ Frame. Path เก็บ `SPACE` แต่ Grammar ตัดออกก่อนประกอบ. Particle อยู่ใน path/evidence และให้ `Frame.register` | `Plan.basis` ไม่มีพิกัดหรือการอ้างที่ resolve ได้เอง. `Analysis` และ JSON เก็บพิกัดเดิม. การคง particle ในหลักฐานต่างจากการใช้ register หรือคัดคำลงท้ายในข้อความตอบ |
| Candidate Ownership | Owner และ public projection อยู่ใน `Analysis` ส่วน `_result()` ส่ง `offered` และ projected clauses ให้ Planner | ใน flow ที่ตรวจ `_entity_reply()` รับเฉพาะ Frame กับ function/refined และไม่มี owner handle. `Plan.basis` เป็น `tuple[str, ...]` ของชื่อทั่วไป และ ticket ผูก Reply ที่จะส่ง |
| Assertion / Quotation / Hypothetical | `Frame.scope/modality`, owning `Act` และ `Relation` | Planner มี guard สำหรับ `REPORT/QUOTED/HYPOTHETICAL` ก่อน entity path. B03 คงการรับฟังแบบมีขอบและไม่ยกเนื้อหาขึ้นเป็นข้อเท็จจริง. Attribution unsupported เข้า fallback |

[Typed fields](../experiments/thai_pilot/model.py#L53) · [Assessment construction](../experiments/thai_pilot/grammar.py#L451) · [Entity realization](../experiments/thai_pilot/planner.py#L50) · [Nominal label](../experiments/thai_pilot/realization.py#L125)

## 4. Root Causes และ Semantic Information Loss Register

| ID / สถานะ | จุดที่เกิดและผลที่ตรวจซ้ำได้ |
| --- | --- |
| L1 · **CONFIRMED ROOT CAUSE** | Target และ quality sense หายที่ `planner._entity_reply()` หลัง Frame เข้าถึง Planner. Person เปลี่ยน `SPEAKER → ADDRESSEE → THIRD_PARTY` ใน typed probe แล้วได้ Plan เหมือนกันทั้งหมด เปลี่ยน quality ID/label แบบสังเคราะห์ก็ได้ Plan เดิม. ทาง noun negative คง noun แต่สูญ explicit quality และ operand [Planner](../experiments/thai_pilot/planner.py#L50) |
| L2 · **CONFIRMED ROOT CAUSE** | Qualified role ใช้ทาง `ATTRIBUTE/ROLE` เดิมซึ่งอ่าน clause polarity และ role label จึงพับ bare, modifier บวก และ modifier ลบเข้าด้วยกัน. ไม่พบการกลับ polarity ในตัวอย่างนี้ การสูญ modifier ทำให้ผู้ใช้แยกว่ากำลังกล่าวถึงบทบาทนั้นในแง่ใดไม่ได้ [Entity lookup และ negation](../experiments/thai_pilot/planner.py#L38) |
| L3 · **CONFIRMED ROOT CAUSE** | ชื่อทั่วไปใน `Plan.basis` ขาด selected owner และทางไปยัง subject/quality/NEG/Act. Evidence ยังอยู่ใน Analysis แต่ Plan ไม่มี binding ไปยังค่าเหล่านั้น. Frozen test ล้มที่ assertion ของ basis แม้มี Frame ถูกต้อง [Basis oracle](../tests/test_thai_pilot_r36_s1.py#L231) |
| L4 · **CONFIRMED ROOT CAUSE** | `AMBIGUOUS` ไม่มี branch สำหรับคู่แข่งที่ต่างกันที่ quality target หรือ scope ของ polarity. คู่ S1 สองแบบใน typed probe ทั้งสองลำดับไปถึง generic close/stop question. ไม่พบการเลือกยืนยัน Candidate ใดในคู่นี้ [Ambiguity branch](../experiments/thai_pilot/planner.py#L400) |
| L5 · **CONTRIBUTING FACTOR** | `Plan` รวม strategy, ชื่อ basis และข้อความที่ประกอบเสร็จแล้ว. `deliver_reply()` ยืนยันการส่งข้อความตาม ticket. Fault injection เปลี่ยน Plan.text เป็นบวกบน Frame ลบแล้ว adapter ออก ticket และ sink ได้ข้อความบวกเป็น `PUBLISHED`. เป็น control ของขอบการตรวจความหมาย และต่างจากผล Runtime ปกติในตาราง [Reply ticket](../thai_ai/conversation.py#L322) |
| L6 · **CONTRIBUTING FACTOR** | S1 upstream guard ยังรับ quality evidence ที่ test สลับมาจาก Candidate อื่น และ required-stage limit บางทางยังล้าง local diagnostic readings. Frozen S1 ยืนยัน RED แยกสองจุด. ผลธรรมชาติ 33 แถวไม่พบการยืมหลักฐาน สัญญา Planner จึงต้องพึ่งการรับรอง owner ที่ตรวจได้และรักษาผล `ABSTAIN` [Admission](../experiments/thai_pilot/__init__.py#L440) · [Frozen controls](../tests/test_thai_pilot_r36_s1.py#L662) |
| L7 · **HYPOTHESIS** | Manual run เดิมอาจมีความต่างของ option หรือ checkout ในกรณีที่เคยได้ศูนย์ readings. หลักฐานปัจจุบันอธิบายอาการตอบไม่ครบเมื่อมี Frame ได้ ส่วนตัวตนและ code points ของ manual run เดิมยังไม่มีหลักฐานใหม่ [Manual audit](thai-pilot-r36-manual-validation-audit.md#4-unconfirmed-hypotheses) |
| L8 · **NOT VERIFIED** | ความเหมาะสมของ register ที่ Realizer จะเลือกหรือการลดความเป็นธรรมชาติเมื่อเปลี่ยนถ้อยคำต้องใช้ independent human review. Particle labels และ semantic bindings ที่อ่านได้มีหลักฐานเชิงโครงสร้างเท่านั้น |

## 5. End-to-End Transfer Test Matrix

`S` = `SUPPORTED/COMPLETE` และ `U` = `UNSUPPORTED/COMPLETE` และ `+` และ `−` คือ polarity. `Q` คือ `ATTRIBUTE/QUALITY` และ `R` คือ `ATTRIBUTE/ROLE`. `E` คือ `ACKNOWLEDGE_ENTITY` และ `K` คือ `ACKNOWLEDGE_SCOPED`. ตัวอย่างข้อความตอบจริงอยู่ใน §1 และตารางนี้ใช้ความหมายเป็น Expected Result. ทุกแถวส่งผ่าน sink แบบ write ครบและ flush สำเร็จ ได้ `PUBLISHED` และ `NO_CHANGE` ของ Structured Memory รวม fallback. ผล S ที่ไม่ตรงเกณฑ์ข้อเสนอระบุสาระที่ขาดในคอลัมน์ปัจจุบัน

| ID · Input | Frame/Arbitration ที่พบ | Plan/Response ปัจจุบัน | Expected semantic invariant |
| --- | --- | --- | --- |
| A1 ผมดี | S · Q(SPEAKER,+) | E · กล่าวถึงเรื่องทั่วไป | ผู้ส่งกำลังประเมินตัวเองด้วย quality + |
| A2 ฉันดี | S · Q(SPEAKER,+) | E · เหมือน A1 | คงความหมาย A1 เมื่อเปลี่ยนรูปอ้างตัวเอง |
| A3 คุณดี | S · Q(ADDRESSEE,+) | E · เหมือน A1 | ผู้ส่งประเมินคู่สนทนา |
| A4 เขาดี | S · Q(THIRD_PARTY,+) | E · เหมือน A1 | ผู้ส่งประเมินบุคคลที่กล่าวถึง |
| A5 ผมไม่ดี | S · Q(SPEAKER,−), NEG→quality | K · ปฏิเสธเรื่องทั่วไป | คงผู้ถูกประเมินและ quality ลบ |
| A6 เขาไม่ดีนะ | S · Q(THIRD_PARTY,−), NEG→quality | K · เหมือน A5 | NEG ใช้กับ quality ของบุคคลที่กล่าวถึงและมี particle ในหลักฐาน |
| A7 หนังสือดี | S · legacy Q(หนังสือ,+) | E · หนังสือ/ประเมินทางบวก | คงผลและ wire เดิมของ legacy positive noun |
| A8 หนังสือไม่ดี | S · Q(หนังสือ,−), NEG→quality | K · หนังสือ/ปฏิเสธเรื่อง | คง noun target และ quality ลบ |
| B1 ผมเป็นครู | S · legacy R(SPEAKER,ครู,+) | E · บทบาทครู | คง legacy bare role และ holder ใน Frame |
| B2 ผมเป็นครูดี | S · R(SPEAKER,ครู,+, modifier +) | E · เหมือน B1 | คง holder, role และ quality ที่ขยายบทบาท |
| B3 ผมเป็นครูไม่ดี | S · R(SPEAKER,ครู,+, modifier −) | E · เหมือน B1 | คงการเป็นครู และปฏิเสธเฉพาะ quality ของบทบาท |
| B4 ผมไม่เป็นครู | S · legacy R(SPEAKER,ครู,−), NEG→copular predicate | K · ปฏิเสธเรื่องครู | คง legacy response และ NEG ที่การเป็นครู ไม่มี modifier |
| B5 ผมเป็นนักเรียน | S · legacy R(SPEAKER,นักเรียน,+) | E · บทบาทนักเรียน | คง role noun ที่ต่างกันและ holder เดิม |
| C1 ผมดีอะ | S · Q(SPEAKER,+), CASUAL | E · เหมือน A1 | คง A1 พร้อม particle `s.085` และหลักฐาน |
| C2 ผมเป็นครูดีครับ | S · R(SPEAKER,ครู,+, modifier +), POLITE | E · เหมือน B2 | คง B2 พร้อม particle `s.081` |
| C3 ผมเป็นครูไม่ดีจ้า | S · R(SPEAKER,ครู,+, modifier −), FAMILIAR | E · เหมือน B3 | คง B3 พร้อม particle `r28.familiar.sense` |
| C4 หนังสือดีจ้า | S · legacy Q(หนังสือ,+), FAMILIAR | E · เหมือน A7 | คง A7 พร้อม particle `r28.familiar.sense` |
| D1 ผมว่าเขาดี | U · `CONTENT_LINK` [2,5), 2 EXACT attempts, 0 readings, unknown ว่าง | `UNSUPPORTED` · หยุดที่ composition ก่อนมี confirmed Frame | คง U ของ S1 attribution. ไม่มีการเติมผู้ประเมินหรือคุณสมบัติจากข้อความดิบ |
| D2 เขาพูดว่า "หนังสือดี" | S · REPORT(THIRD_PARTY) + Q(หนังสือ,+)/QUOTED, ELABORATION | K · รับฟังคำอ้าง | คง reporter และขอบคำอ้างใน owner และคง legacy scoped acknowledgment |
| D3 ถ้าหนังสือดี ผมจะดีใจมาก | S · Q(หนังสือ,+)/HYPOTHETICAL และ FEEL(JOY)/HYPOTHETICAL/INTENDED, CONDITION | K · รับฟังสมมติฐาน | คง conditional relation และไม่ยืนยันว่าเหตุการณ์เกิดแล้ว |
| D4 ผมไม่เป็นครู | S · เท่ากับ B4 | K · เท่ากับ B4 | NEG อยู่ที่การเป็น ไม่เกิด complementary quality |
| D5 ผมเป็นครูไม่ดี | S · เท่ากับ B3 | E · เท่ากับ B3 | NEG อยู่ที่ quality ใน complement, clause ยังบวก |

| เสริม · 11 แถวที่รัน | ผลจริงและ expected delta |
| --- | --- |
| ` ผม ดีอะ `, `หนังสือ  ดีจ้า`, `ผมเป็น ครูไม่ดี` | 3/3 คง Frame semantics และ strategy ของ C1/C4/B3 ตามลำดับ พิกัดเลื่อนตามผิวข้อความ. แถวแรก quality มี NFC [3,5), RAW [4,6) และ particle NFC [5,7), RAW [6,8). Expected Plan semantics เท่ากรณีคู่หลังแก้ |
| `ขนมไม่ดี`, `ผมเป็นนักศึกษาดี` | 2/2 สลับ noun และ role noun สำเร็จใน Frame. Planner ยังคง label ของคำนามและละ quality เหมือน A8/B2. Expected เปลี่ยนเฉพาะ referent/role และ evidence ที่เกี่ยวข้อง |
| `ผมเปนครู`, `ผมสูง` | 2/2 U โดย span [2,5) ยังไม่ licensed เป็น copula/quality ที่ใช้ใน construction. หยุดก่อนมี Frame |
| `ผมดีปะ`, `ผมไม่เป็นครูดี`, `เขาพูดว่า "ผมดี"`, `ถ้าหนังสือไม่ดี ผมจะดีใจมาก` | 4/4 U โดย lexical path มีแต่ EXACT readings 0 ใน construction นอกขอบ S1. คงคำถาม, NEG และขอบฝัง หลีกเลี่ยงการนับเป็น Planner error |

**Denominator** 22 แถวตามโจทย์มี 20 ข้อความไม่ซ้ำ. รวมเสริมเป็น 33 แถว (31 ข้อความไม่ซ้ำ) มี 26 S และ 7 U. ใน 26 S มี 17 แถว typed assessment ที่ข้อมูลหายต่อที่ Planner, 7 legacy direct และ 2 legacy scoped. ทั้ง 33 แถวมี Plan/Turn/sink parity และ Memory identity เดิม จำนวนนี้วัดการส่งผ่านและการจำแนกชั้นที่พบปัญหา

## 6. Typed Planner Test Matrix

ใช้ตัวสร้าง `Frame/AssessedFrame`, `QualityAssessment`, `AssessmentEvidenceRefs`, `Act` และ `Candidate` ในหน่วยความจำ ป้อน Planner ตรง. ใน acceptance fixture ให้ประกอบ owner/path พร้อม `Evidence` ที่สอดคล้องกับ `TextView` เองโดยไม่เรียก Lexicon/Grammar. เมื่อตรวจ Realizer ลำพัง ใช้ message ที่ผ่าน validation แล้วและเปลี่ยนข้อความที่ชั้นแสดงผลมองเห็น เพื่อจับการ parse surface ซ้ำ. การเปลี่ยน TextView ก่อน validation ต้องสร้างหลักฐานที่ตรงกัน หรือคาดการปฏิเสธ. Synthetic sense ใช้ตรวจการถ่ายทอดชนิดข้อมูลใน Planner เท่านั้น

| ID | Contrast / input shape | Oracle สำหรับ Test-first | หลักฐานปัจจุบัน |
| --- | --- | --- | --- |
| TP1 | `Q(SPEAKER,+) → Q(ADDRESSEE,+) → Q(THIRD_PARTY,+)` โดย speaker คงเดิม | เปลี่ยนเฉพาะผู้ถูกประเมินตาม person และแสดงมุมมองผู้ตอบถูกต้อง. `SPEAKER` ที่ส่งข้อความกับ `THIRD_PARTY` เป็นคนละบทบาท | 3 แบบได้ Plan เหมือนกัน |
| TP2 | Q คนบวก/ลบ และ Q noun ลบ พร้อมเปลี่ยน target noun และ synthetic quality ID/label | เปลี่ยน operand ตาม target/sense และสื่อ polarity เดียวกับ clause. NEG มี ref ตรง binding. Neutralized view ที่ Realizer ให้ความหมายเดิม | รัน Q คนบวก/ลบ, noun ลบ และ synthetic label แล้วพบว่าละ quality และ/หรือผู้ถูกประเมิน ลอง neutral text สองชุดกับ typed probes ทั้ง 13 cases |
| TP3 | R ที่ holder/role คงเดิม, modifier บวกเทียบลบ แล้วสลับ holder หรือ role | ระบุว่า holder เป็น role เดิมทั้งคู่. Modifier NEG อยู่ที่ quality ของบทบาท. เมื่อสลับ holder/role ให้เปลี่ยนเฉพาะ binding นั้น | 4 typed variants เปลี่ยนเฉพาะ role label ที่ทางเดิมอ่าน |
| TP4 | ย้าย NEG จาก modifier หลัง role ไป clause ก่อน copula โดยเปลี่ยนจาก qualified เป็น bare ตาม scope เดิม | (R+, Q-) และ (R-, ไม่มี Q) ได้คนละ proposition. ข้อแรกห้ามสื่อว่าไม่ได้มีบทบาท ข้อหลังไม่มี modifier และใช้ legacy oracle | 2 แขนให้ E กับ K ต่างกัน แต่แขนแรกละ modifier. E2E แขน bare มี Frame/NEG เดิม |
| TP5 | `QUOTED`, `HYPOTHETICAL`, `QUESTIONED`, scope/Act ขัดกัน และ unsupported attribution | Scoped or clarification route เมื่อมีสิทธิ์ตาม oracle. Invalid binding หยุดก่อน assert. ห้ามย้าย reporter/actor หรือยืนยัน proposition จากคำอ้างหรือสมมติฐาน | Typed quote/hypothetical 2 controls เข้า K ส่วน invalid combinations รอ acceptance |
| TP6 | คู่แข่ง Q+/Q− และ R+/modifier− เทียบ R− โดยสลับลำดับทั้งคู่ เพิ่ม unselected decoy และจำกัดงบค้นหา | Ambiguity ถามประเด็นที่ต่างกันและอ้างแต่ทางอ่านที่เลือกมาให้ชี้แจง. ไม่มี confirmed conflicting claim. Permutation ให้ meaning/strategy เท่าเดิม และ owner locator resolve ถูก. Required limit ให้ ABSTAIN พร้อม diagnostic ตาม S1 A02 | 2 conflicts × 2 orders ได้ close/stop clarification เหมือนกัน. Frozen A02 retention ยัง RED ส่วน decoy รอ acceptance |
| TP7 | Same-span wrong owner/sense, ref เป็น bool, หลุดขอบหรือข้าม clause รวมทั้ง `EXACT/COVERING/UNAVAILABLE` | ตรวจ ref, kind, sense, evidence และ owner ที่ขอบรับข้อมูล. Positive case คง mapping/RAW ตามจริง. Invalid ต้อง reject หรือ fail closed ตาม boundary และไม่มี assertion/Memory event | Frozen same-span control RED. `TextView.span()` ให้ COVERING เมื่อ `e\u0301 → é` และ UNAVAILABLE เมื่อเลือกส่วนแรกของ NFC ที่มาจาก `U+0344`. ยังไม่ได้ทดสอบ non-EXACT ถึง Planner |
| TP8 | เพิ่ม final particle, เปลี่ยน spacing และแทรก unlicensed token | Binding ที่มีหลักฐานคงสาระเมื่อ syntactic slots เดิม. พิกัดและ register สะท้อน source. Unlicensed/OOV ดักที่ชั้นที่พบและไม่มี asserted claim | E2E C/เสริมมีหลักฐาน ส่วน typed composition และ OOV contrast ที่ owner-validated boundary ยังรอ acceptance |

Oracle ใหม่ตรวจทั้งค่าที่ตัดสินใน typed plan และความหมายที่ผู้อ่านได้รับจากข้อความ เช่น มี target, role และ quality ที่ถูก scope ในประโยคเดียวกัน ไม่ใช้การค้นคำ «ไม่» เดี่ยว ๆ เป็นหลักฐาน polarity และไม่ใช้ผลของ Realizer สร้าง expected value ของตัวเอง. ให้เทียบถ้อยคำด้วยชุดเงื่อนไขเชิงความหมายและ negative assertions ที่ตรึงไว้ก่อนรัน. Exact equality ระหว่าง Plan/Reply/sink เป็นการตรวจการส่งมอบข้อความที่สร้างใน turn เดียวกัน.

## 7. Publication และ Memory Safety

- **Transport** `step()` ใช้ `initial.plan` สำหรับ assessment content ใน matrix. `_checked_reply()` สร้าง Reply ที่ใช้กับ ticket และบันทึก response provenance `("PILOT_PLAN",)` บน Turn. `deliver_reply()` ตรวจจำนวนตัวอักษรที่ write และผล flush. `PUBLICATION_UNCONFIRMED` อาจมีอักขระบางส่วนออกไปแล้วและไม่ได้สร้าง published context ใหม่. Core มี NameFact transition ที่ accept ตาม contract เดิม ส่วน Structured Memory ใช้ receipt หลังส่ง [Adapter](../experiments/thai_pilot/experimental_context.py#L138) · [Publication](../thai_ai/conversation.py#L340)
- **Safety probe** 6 ข้อความ × 3 sink modes บน store ที่มี fact เดิม ผ่านทั้ง 18 แขน. ใช้ «ผมไม่ดี», «ผมเป็นครูไม่ดี», «ผมว่าเขาดี», positive quote, positive hypothetical และ «ผมไม่เป็นครู». ทุกแขนมี `Turn.memory_proposal=None`, validation/status `NO_CHANGE`, store object และ NameFact เดิม. Sink ได้ข้อความจาก ticket ครั้งเดียว และ short write ไม่เรียก flush. Session อื่นยังมี store ว่างและอ่านได้ `UNKNOWN`.
- **Positive control** คำสั่งจำหนังสือใหม่บน store ที่มีขนม ให้ validation `WRITE` ทั้ง 3 แขน. Full write + flush ได้ `PUBLISHED/WRITE` และ store ใหม่. Short write และ flush fail ได้ `PUBLICATION_UNCONFIRMED` และ store object เดิมทั้งคู่. `Turn.memory_proposal` คือผลอ่านคำสั่ง ส่วน write proposal ภายในเกิดเมื่อ preview ให้ `WRITE`. `memory.commit()` ตรวจ exact base, proposal และ receipt [Structured Memory commit](../experiments/thai_pilot/structured_memory.py#L206)
- **Negative control** ฉีด Plan ด้วยถ้อยคำและ strategy แบบ Memory write แต่คง input «ผมไม่ดี» และ Frame เดิม. `python3 -B -` ผ่าน stdin คืน Exit **0**. ทั้ง full/short/flush ได้ `NO_CHANGE`, ไม่มี memory proposal และคง store object เดิม 3/3. Full write ยังเผยแพร่ข้อความที่ฉีดได้ตามข้อ L5.
- **Semantic consistency** การส่งตรงกับ ticket ตรวจได้ 33/33 แบบสำเร็จ แต่ข้อ L5 แสดงว่า text ที่สร้างผิดความหมายอาจส่งสำเร็จ. เกณฑ์เสนอให้ Pilot ตรวจความสอดคล้องของ semantic content กับ owner และ binding ของ Realizer ก่อนสร้าง assessment Reply. ทดสอบ text-only corruption ที่จุด handoff และไม่ให้ valid ticket ทำให้ payload ที่ขัด Plan ผ่าน. สำหรับ route ที่สร้าง Reply ใหม่จาก Memory/context ให้คงขอบและ provenance เดิมโดยใช้ผลที่ route นั้นอนุญาต [Reply proposal](../experiments/thai_pilot/experimental_context.py#L50)

## 8. Regression Risks และผลตรวจ

| Gate | สิ่งที่ตรึงสำหรับ Implementation |
| --- | --- |
| R35 F3/F9/F10 | F3 คง selected owners และ independent focus ตามหลักฐานที่เห็นร่วมกัน, F9 คง lexical/graph conflicts และแผนชี้แจงเดิม, F10 ห้ามยืม proof ข้าม reading/role/clause และห้ามขยาย scope [R35 report](thai-pilot-r35.md#ผลตรวจ) |
| R35 A2/A3a/A3b | A2 คง PARTIAL และ counted ACQUIRE รถยนต์, A3a คง `ABSTAIN/INCOMPLETE` ในงบเดิม, A3b คงแมวสอง synsets กับ focus และเวลาเดิม. การเพิ่ม owner linkage ของ S1 ต้องไม่เปลี่ยน partial/common projections เหล่านี้ |
| R36-S1 | Grammar, homographs, legacy wire, NEG สอง scope, question, quote, hypothetical และ unsupported attribution คง oracle เดิม. Frozen A01/P01/P02 และ Exploratory basis เป็น Planner targets. Same-span admission และ A02 retention เป็น upstream RED ที่ต้องรายงานแยก. S01–S03 typed decoder รอขอบอนุมัติของ S1 [Frozen suite](../tests/test_thai_pilot_r36_s1.py) |
| Lifecycle และ isolation | Short write/flush failure, stale ticket, reset, Session isolation, Name transition และ Production import isolation คงเดิม. แยก Explicit Memory write control จาก assertion turns |

| คำสั่งจาก root และขอบ | ผลจริง |
| --- | --- |
| `python3 -B - regression` ผ่าน stdin ใช้ `unittest` โหลด `tests/test_*.py` ยกเว้น `test_development_runner` และแยก `test_thai_pilot_r36_s1` ไปรันถัดไป. Guard ดัก `development_runner._git`, process ที่ไม่ใช่ Python และการเชื่อม network | Exit **0** · **553/553 methods**, **2,637/2,637 subtests**, fail/error/skip 0. รวม R35 F3/F9/F10, A2/A3a/A3b, 9 Phase 1 methods และ regression ด้าน Publication, Session และ Production |
| `python3 -B - frozen` ใช้ guard เดียวกัน โหลดเฉพาะ `tests.test_thai_pilot_r36_s1` | Exit **1** · 33 methods, ผ่าน 21, RED 9, error 0, skip 3 สำหรับ decoder. Subtests ผ่าน 133, fail 44. `unittest` รายงาน failures=47 จาก 44 subtest + 3 method assertions. 7 methods อยู่ที่ Planner หรือ integration ถึง Planner และ 2 อยู่ที่ admission/retention. ผลรวมตรง Phase 1 เดิม |
| `python3 -B -m unittest -q tests.test_thai_pilot_r36_s1.ExploratoryThaiInputs.test_exploratory_layers_and_scope_boundary` | Exit **1** · 1 method, 5 failing subtests ที่ owner basis หลังผ่าน lexical/grammar checks |
| `python3 -B -` ผ่าน stdin · sweep §5, typed §6 และ Session probes §7 | Exit **0** สำหรับการเก็บผลและ invariants ของแต่ละ probe. Sweeps ครบ 33 rows, typed 13 กรณีและ 2 คู่สลับลำดับ และ lifecycle 18 + 3 sink arms พร้อม isolation และ fault injection. ระหว่างตั้ง probe แก้ชื่อ accessors เป็น `selected_indices`, `name_state.name_fact` และ status `WRITE` หลังรอบร่าง Exit 1 จากชื่อ/ค่าคาดใน harness. รอบสำเร็จใช้ซอร์สเดิม |
| `python3 -B -m experiments.thai_pilot` และ `--multi-turn` ผ่าน pipe เทียบ ordered reply กับ explicit API. `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` และ Production import probe | CLI Exit **0** ทั้งคู่ · 8/8 ต่อ mode, stderr ว่าง. Live Production **4/4**, Exit **0**. Import `run_chat`, `thai_ai.conversation`, `thai_ai.session` ไม่โหลด Pilot, Exit **0** |
| README examples, `python3.14 -B -m venv --help`, `./.venv/bin/python -B -m pip check` | Exit **0**. Engine/Name API 2/2. Pilot opt-in README ตัวอย่างจำ/จำลอง/อ่านคืน 3/3 ได้ 5 → 2 → 5. venv เดิมมี pins 3.0.53/0.9.5 และ `No broken requirements found.` |

ทำซ้ำ trace แถว B3 จาก root ได้โดยรัน `python3 -B -` กับโค้ดด้านล่าง แล้วเปลี่ยน `text` ตาม matrix. สำหรับ short write ให้ sink คืนค่าน้อยกว่า `len(text)` ของ reply สำหรับ flush failure ให้ flush โยน `OSError`. ตรวจ identity ของ store และแยก `memory_validation` จาก `memory_status`.

```python
from io import StringIO
from unittest.mock import patch
import experiments.thai_pilot as pilot
from experiments.thai_pilot.experimental_context import new_session, step
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge

text = "ผมเป็นครูไม่ดี"
knowledge = foundation_knowledge()
with patch.object(pilot, "plan", wraps=pilot.plan) as observed:
    result = pilot.analyze(
        text, knowledge=knowledge, graph_profile="E", conversation_foundation=True,
    )
    print("planner input", observed.call_args.args[1:5])
for index in result.selected_indices:
    owner = result.candidates[index]
    print(index, owner.rules, owner.frames, owner.acts)
    print([(edge.entry.kind, edge.entry.sense_id, edge.evidence) for edge in owner.lexical_path])
state, sink = new_session("s2-trace"), StringIO()
turn = step(state, text, write=sink.write, flush=sink.flush, knowledge=knowledge)
print(result.plan, turn.publication, turn.response_provenance, turn.memory_status)
assert sink.getvalue() == turn.text == result.plan.text
assert turn.state.memory is state.memory
```

## 9. Proposed Behavioral Contract

1. **Owner-bound input.** ใช้ `Frame` เป็นความหมายระดับ clause และใช้ Act/Relation/path จาก Candidate ที่ Arbitration ยืนยัน เป็นหลักฐาน attribution, scope และ clause identity. Planner รับสถานะและผลเลือกเดิมโดยไม่ rerank, rerun Grammar หรือยืม proof จาก alternate path. Owner locator ต้อง resolve ไปยัง Analysis/turn, Candidate, Frame และ relevant Act/Relation ที่ถูกต้อง. ใช้ index ภายใน Analysis ได้เมื่อทดสอบการอ้างตัวตนหลัง permutation.
2. **Typed projection.** แยก assertion source, assessment target, role holder, role label, quality ID/label, clause polarity, modifier polarity, attachment และ NEG operand. `DIRECT/ASSERTED/STATE` ใช้ผู้ส่ง turn เป็น assertion source. Person referent อ่านจาก assessment ส่วน role holder อ่านจาก `Frame.actor`. Quality polarity สำหรับ `CLAUSE_PREDICATE` มาจาก clause ส่วน `ROLE_COMPLEMENT` ใช้ modifier polarity. ถ้าฟิลด์หรือ evidence ขัดกัน ให้ boundary ปฏิเสธการยืนยันคลอสและไม่ emit an assessment assertion.
3. **Traceable Plan.** เสนอคง `Plan.basis` เป็น tuple ของ symbolic field paths ที่ frozen oracle อ่านได้ เช่น `owner.acts`, `frame.polarity`, `assessment.attachment` และ `assessment.evidence_refs.subject/quality` โดยระบุ suffix เต็มเป็นราย ref. เพิ่มการผูกกับ owner และ typed content ที่ inspect ได้ข้าง Plan ใน scope ของ turn โดย representation/field name รอ Owner. แต่ละ field path ต้อง resolve ถึงค่าและหลักฐานจริง รวม copula/role head สำหรับ complement, NEG ref เฉพาะ operand ที่ถูกปฏิเสธ, `scope/modality` และ RAW/NFC mapping. เก็บ refs แบบเดิมและหลีกเลี่ยงการบันทึกข้อความดิบซ้ำ.
4. **Realization.** สร้างถ้อยคำไทยจาก typed projection เดียวกับที่ใช้ตรวจ basis. คำตอบรับรู้ว่าเป็นคำกล่าวของผู้ส่ง และระบุผู้ถูกประเมินกับคุณสมบัติที่ถูก scope ใน PQ/PR. คงบวกที่ role แม้ modifier ลบ. Particle และ spacing เปลี่ยน register/evidence ได้ แต่ไม่เปลี่ยน proposition. Unresolved target, conflicting polarity/scope หรือ incomplete search ใช้ clarification/fallback/abstention ตามสถานะที่ยืนยัน. Assessment ambiguity ถามที่ target, attachment หรือ polarity ที่แข่งขันกันตามหลักฐานของ selected alternatives.
5. **Legacy compatibility.** คง Frame, diagnostic wire และ Plan ตาม oracle ของ legacy positive noun, bare role, scoped quote/hypothetical, unsupported attribution และ R35. สำหรับ bare role ต้องตรวจ holder และ NEG ใน Frame/owner และคงคำตอบเดิม โดยเฉพาะ «ผมไม่เป็นครู» ที่ใช้การรับรู้การปฏิเสธแบบ legacy. การขยายการระบุ holder ให้ชัดใน legacy reply ต้องมีการทบทวน contract แยก. Frozen S1 expectations คงเดิม รวม text checks ที่มีอยู่ ขณะที่ S2 เพิ่ม semantic checks และ invariants โดยไม่ตั้งประโยคตอบตายตัวใหม่.
6. **Publication and Memory.** ผูกข้อความที่ตรวจแล้วกับ final Pilot Reply ก่อน accept และตรวจ Plan/Reply/ticket/sink parity ใน assessment route. Source, scope และความหมายขัดกันให้หยุดการเผยแพร่ assessment โดยไม่มี published context หรือ Structured Memory write จาก payload นั้น. คง shared delivery contract และ Name route เดิม. คำตอบไม่มีสิทธิ์ให้กำเนิด Memory command. Failure หลัง accept คง structured store เดิมแม้มีคำสั่งเขียนที่ผ่าน validation ตามสัญญาเดิม.

### Transfer evidence และการเลือกแนวทาง

กลไกที่เสนอแก้ `_entity_reply()` และขอบ `_result() → plan()` ด้วย typed bindings ที่ใช้ซ้ำตาม person, noun, role, quality และ polarity. หลักภาษาที่ขาดคือการแยกผู้พูดจากบุคคลที่ถูกอ้างถึง และการให้ NEG ใช้กับองค์ประกอบที่ถูกขยายตามตำแหน่งในโครงสร้าง. TP1–TP8 และ A–D ตรึง expected deltas และ negative controls ก่อนแก้ Runtime. ใช้การเปลี่ยน role และ noun ที่มีอยู่ รวมข้อมูลสังเคราะห์สำหรับสลับ quality sense. เมื่อทดสอบข้ามครอบครัวที่เลือกใช้พัฒนาจริง ให้ประกาศตัวอย่างที่ใช้แก้และชุด contrast ที่กันไว้ก่อนลงมือ. รอบนี้ไม่มีข้อเสนอแก้ lexical resources และไม่อ้าง resource-only transfer.

| แนวทาง | ผลต่อความถูกต้อง ความซับซ้อน และการตรวจย้อนกลับ |
| --- | --- |
| เติมการจัดรูป `assessment` ใน formatter เดิมอย่างเดียว | แก้ถ้อยคำได้โดยแตะน้อย แต่ input เดิมยังขาด contract ที่ resolve owner ต่อ clause และการตรวจ scope/polarity ที่ขอบ Publication |
| **เสนอ** ใช้ immutable typed projection ที่ผูก owner แล้วส่งให้ Realizer ภายใน Pilot | ตรวจ meaning ก่อนเรียบเรียงและ trace ต่อได้โดยเก็บ refs ใน turn เดิม. ต้องทำ compatibility กับ symbolic basis และ legacy callers. ชนิดข้อมูลเล็กและแยกจาก I/O ช่วยกำหนด oracle สำหรับการพอร์ต |
| ส่งทั้ง Candidate/ข้อความให้ Realizer ตัดสิน หรือเลือกคำตอบจากข้อความเอง | เพิ่มภาระตรวจ ranking และ duplicate interpretation ทำให้ view ที่ normalize แล้วอาจทับ source/attribution. เพิ่มการส่งข้อความดิบและความเสี่ยง regression ของ R35 จึงไม่เลือก |

- **PyBot · อ่านซอร์สจาก public snapshot โดยตรง** ใช้ HTTPS ที่ revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` อ่าน `runtime.turn/_copy`, `arbiter.choose` และ `compose.pick` แบบ static. ในซอร์ส PyBot responder เสนอข้อความและ state copy, Arbiter เลือก index และ runtime ใช้ state ของผู้ชนะ. `compose.pick` เลือกถ้อยคำจากตัวเลือกและประวัติ ส่วน `_copy` มี fallback แชร์ state. ประยุกต์หลักการผูกผลตอบกับเจ้าของที่เลือกและแยก realization ออกจากการตัดสิน โดยคง typed evidence และ receipt gate ของโครงการ. ไม่ใช้การคัดลอก shared-state fallback, history pools หรือ response arbitration ของ PyBot. ผล Runtime/Benchmark ของ PyBot อยู่นอกการตรวจนี้ [Repository Architecture](../docs/pybot-repository-architecture.md#4-การวิเคราะห์-subsystem-จาก-source) · [Runtime](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/runtime.py) · [Arbiter](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py) · [Composer](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/__init__.py)
- **แหล่งภาษาและมาตรฐาน** Iwasaki และ Ingkaphirom แยก speaker/addressee/third person ใน gloss และแสดงขอบระหว่าง `ว่า` กับ complement. สิ่งที่นำมาปรับใช้คือ การแยกบุคคลที่อ้างถึงจากผู้กล่าว. Unicode UAX #15 ให้หลัก canonical equivalence ของ NFC ส่วนการจับคู่ RAW spans เป็นนโยบายของโครงการ. W3C PROV-DM ใช้แนวคิด derivation เพื่ออธิบายว่าผลลัพธ์มาจากแหล่งใด. ข้อเสนอ owner locator เป็นข้ออนุมานเชิงออกแบบของรอบนี้ โดยไม่เพิ่ม PROV implementation [A Reference Grammar of Thai, front matter §2](https://assets.cambridge.org/97805216/50854/frontmatter/9780521650854_frontmatter.pdf#page=15) · [UAX #15](https://www.unicode.org/reports/tr15/#Norm_Forms) · [W3C PROV-DM §2.1.2](https://www.w3.org/TR/prov-dm/#section-derivation)

## 10. Acceptance Criteria

- Owner และ ChatGPT ตรวจรับขอบ PQ/PR/PA, policy สำหรับ invalid owner ที่ typed boundary และรูป provenance ที่คง basis/diagnostic compatibility. แยกการอนุมัติ upstream admission/retention ก่อนขยายงาน.
- TP1–TP8 ผ่านทุกแขนที่ประกาศ รวมสองลำดับต่อ conflict, wrong-owner/decoy, clause-vs-modifier NEG และ covering/unavailable evidence. Assertion ตรวจทั้ง typed values และถ้อยคำที่ผู้ใช้ได้รับ พร้อมตัวควบคุมที่ทำให้ test ล้มเมื่อเปลี่ยน binding จริง.
- A–D ครบ 22 แถวและเสริม 11 แถว. สำหรับ 17 แถว S1 typed assessment ต้องมี semantic delta ตามตาราง และ explicit owner basis ที่ resolve ได้. Controls ที่ U ต้องคงชั้นที่หยุด และ legacy ต้องตรง oracle รวม quoted/hypothetical โดยไม่มี claim เกินขอบ.
- Publication probes 18 + 3 แขนผ่านตาม lifecycle เดิม. เพิ่ม control สำหรับข้อความตอบที่มีรูป Memory command โดยให้ไม่มีสิทธิ์เขียนในทุก sink mode. Fault injection ของ semantic mismatch ต้องหยุดก่อนส่ง payload ที่ขัด Plan. กรณี valid response เทียบ emitted text กับ validated Plan/Reply และตรึง Structured Memory identity, NameFact กับ isolation.
- รัน R35 และ regression ที่เกี่ยวข้องพร้อม Frozen S1 เดิม. ให้ Planner-related RED เปลี่ยนเป็นผ่านเมื่อสัญญาที่อนุมัติถูก implement จริง และรายงาน upstream RED/decoder skips ตามจริง. Owner ใช้ Full Suite/Source Integrity gate ตามสภาพ checkout ก่อนยืนยันความพร้อมของ Branch.

## 11. NOT TESTED และ Closing Gate

- **NOT TESTED** Full Suite ที่เรียก Development Runner 12 methods, Source Integrity เทียบ staged/HEAD, Remote CI, Owner clean clone, Linux และ Windows. Production live tests ใน venv เดิมผ่านตาม §8. Pilot PTY ของ checkout นี้ยังไม่ได้ replay ในรอบ S2 และผล PTY ใน manual audit เป็นหลักฐานย้อนหลัง. คำสั่งค้นหา Mermaid หนึ่งครั้งกรองพาธ `.git/` หลังเริ่ม traversal จึงอาจไล่ชื่อรายการชั้นแรกของไดเรกทอรีนั้น. คำสั่งไม่แสดงผลจากพาธนั้น ไม่มีการอ่านเนื้อหาไฟล์หรือเรียก Git.
- **NOT TESTED** S2 executable acceptance สำหรับ typed owner-bound Plan, semantic mismatch gate ที่เสนอ, S1 typed diagnostic decoder/round-trip, transfer ของ non-EXACT spans ผ่าน Planner, หลาย grounded quality senses ใน E2E, human naturalness และ Held-out. ไม่เปิดใช้ External Dataset, Private Feedback หรือ dependency ใหม่.
- **Documentation Consistency / Architecture Diagram Review** เทียบ README และ DESIGN กับ source และคำสั่งที่รันจริง. `python3 -B -` ผ่าน stdin คืน Exit **0** ตรวจ local links/anchors **369/369**, Mermaid รูปแบบ flowchart แบบ static **5/5**, fences, trailing whitespace, A–D **22/22** และ typed matrix **8/8**. ทวนทิศทางจาก arbitration ถึง realization, การแยก standalone/session, ตำแหน่ง receipt และแพลตฟอร์มตาม README. การ render ด้วย Mermaid engine และ GitHub rendering ยัง `NOT_TESTED`.
- **Source inventory** SHA-256 ตรงเดิม **298/300** ไฟล์ที่อ่านจากพาธในขอบตรวจ รวม Runtime, Tests, Fixtures, resources, dependency pins และรายงานเดิม. แก้ README เพื่อระบุข้อจำกัดและ receipt กับ DESIGN เพื่อเชื่อมผล Audit. ยืนยันข้อความเดิมใน DESIGN นอกจุดแทรกและการอัปเดตลิงก์ตรง SHA-256. ไฟล์ใหม่หนึ่งไฟล์คือรายงานฉบับนี้.

## 12. Recommended Test-first Implementation Order

1. ตรึงสัญญาและ proof representation กับ Owner ก่อนแตะ Runtime แล้วเขียน typed owner/Frame tests และ RED สำหรับ target, sense, scope, basis และ invalid bindings. แยก probes ของ upstream admission และ A02 retention ออกจาก Planner gate.
2. ทำ projection เฉพาะโครงสร้าง assessment ที่รับรองแล้ว และทดสอบ mapping กับ synthetic Frames ที่ข้าม Grammar. จากนั้นพัฒนา realization และ clarification จาก typed values โดยรักษา legacy branches.
3. รัน A–D และ 11 contrasts แบบแยกชั้นพร้อมเทียบ selected owner และผลที่เห็นใน opt-in sink. เพิ่ม negative controls ที่ Plan/Reply boundary และรัน full/short/flush กับ seeded store และคำสั่งเขียนที่มีสิทธิ์เดิม.
4. ตรวจ frozen regression, wire, Publication และ Production isolation. บันทึก RED ที่ยังอยู่นอก S2 และส่ง Owner ตรวจ Final Gate. ส่งต่อ Memory Admission เป็นงานแยกหลัง Owner อนุมัติ.

งานรอบนี้จบที่รายงาน Audit และ Proposed Contract เพื่อส่ง Owner กับ ChatGPT ตรวจรับ.
