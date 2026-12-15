# TASK-022-R17 · Owner failure analysis and semantic-to-response foundation

## Fresh exploratory oracle

ตรึง resource fingerprint `4b16bb2c2ee5fed82e0786aabb29ceac2c3d90d881122960214c366f77935218` ก่อนรันข้อความสมมติด้านล่าง.

| ID | ข้อความ | ความหมายและคุณภาพคำตอบที่คาด |
| --- | --- | --- |
| F01 | ดีค่ะ | Polite opening; ตอบทักโดยไม่ประเมินเรื่องที่ไม่มีข้อมูล |
| F02 | ดีไหม | ไม่อ่านเป็นคำทัก และงดเดาสิ่งที่ให้ประเมิน |
| F03 | วันนี้ฉันไม่ได้ไปทำงาน | WORK/SPEAKER/PRESENT/NEGATIVE/AWAY; คงทั้งเวลา ทิศ และขั้ว |
| F04 | เมื่อวานเขาไปสอบมา | EXAM/THIRD_PARTY/PAST/PRIOR; คง «ไปสอบมา» |
| F05 | เพราะเป็นวันทำงาน | WORKDAY/REASON_FRAGMENT และกล่าวรับเหตุผลที่ระบุ |
| F06 | เขาถามพ่อ | รายงานคำถามถึงบุคคลที่สาม; ไม่เชิญถามเสมือนพูดกับระบบ |
| F07 | พี่ไม่ได้หิวข้าว | HUNGER/THIRD_PARTY/NEGATIVE; คงขั้วและผู้ที่เล่า |
| F08 | ไม่รู้ว่าจะดื่มอะไรดี | KNOW/NEGATIVE ร่วมกับ DRINK/REQUEST_ADVICE และตัวอย่างเครื่องดื่ม |
| F09 | ช่วยแนะนำเรื่องอ่านหนังสือหน่อย | หัวข้อเกี่ยวกับการอ่าน; หากโครงสร้างยังไม่รองรับ ให้เลี่ยงคำแนะนำอาหารหรือเครื่องดื่ม |
| F10 | เพราะครูยังไม่มา | เหตุผลที่มีขั้วและ aspect; งดเดาความหมายหาก clause ยังไม่ครบ |
| F11 | ยังไม่ได้ไปอ่านหนังสือ | READ/NOT_YET/AWAY และตอบว่า «ยังไม่ได้ไปอ่านหนังสือ» |
| F12 | มะลิถามคุณ | รักษา actor ที่ยังไม่มีช่องอ่านชื่อในบริบทนี้ และไม่สมมติผู้พูด |
| F13 | วันนี้ไม่ได้ไปกินข้าวเพราะเป็นวันหยุด | EAT/NEGATIVE/AWAY และ HOLIDAY เชื่อม CAUSE; คำตอบควรรักษาทั้งสองส่วน |
| F14 | คุณไม่ได้ไปเรียน | LEARN/ADDRESSEE/NEGATIVE/AWAY; รับเป็นข้อความที่เล่าถึงระบบโดยไม่ยืนยันเหตุการณ์ |

## Post-refinement fresh oracle

ตรึง fingerprint `c088f4aa211a7ec103c14d0fa6a64325ca9fedf5537337f66983500b2b2523da` หลังเพิ่มการใช้ recipient label และ CAUSE ที่ grammar ยืนยันแล้ว. F เป็น replay; G เป็นข้อความใหม่หลังตรึง.

| ID | ข้อความ | ความหมายและคุณภาพคำตอบที่คาด |
| --- | --- | --- |
| G01 | วันนี้แม่ไม่ได้ไปทำงานเพราะเป็นวันหยุด | งดสรุป CAUSE หากยังแยก scope ปฏิเสธของกริยากับเหตุผลไม่ได้ |
| G02 | วันนี้เขาไปเรียนเพราะเป็นวันทำงาน | LEARN/AWAY และ WORKDAY เชื่อม CAUSE; คำตอบคงเหตุผล |
| G03 | พี่ถามแม่ครับ | ASK ถึง «แม่» และตอบรับสิ่งที่เล่า |
| G04 | วันนี้ผมยังไม่ได้ไปทำงาน | WORK/SPEAKER/PRESENT/NOT_YET/AWAY และคำตอบคง «ยังไม่ได้ไป» |
| G05 | เธอถามคุณถึงวันหยุด | งดเติม actor หรือหัวข้อจาก lemma ที่เพียงรู้จัก |
| G06 | ถามเขาเรื่องงาน | ถ้ายังอ่านหัวข้อหลังผู้รับไม่ได้ ให้ไม่เดาว่าถามโปรแกรม |

## Source Integrity ของ Owner

**Owner Full Suite R16: FAILED.** Owner รายงาน `Ran 411 tests in 4.187s`, 9 failures และ 2 errors ทั้งหมดใน `tests/test_development_runner.py`. พบ inventory error, `KeyError: DEV-V01-001`, coverage `0/0`, official accuracy `None` และ reproducibility `not_verified`.

หลักฐาน inventory ที่ Owner ตรวจ: modified `thai_ai/linguistic_analyzer.py`, `thai_ai/resolver.py`, `thai_ai/session.py`; untracked `thai_ai/_conversation_context.py`, `thai_ai/_conversation_language.py`, `thai_ai/conversation.py`. รายการ untracked ใต้ runtime root สนับสนุนสาเหตุที่ไฟล์บนดิสก์และรายการ HEAD ต่างกัน. Modified files เป็นหลักฐานสำหรับ blob check ซึ่งมีลำดับถัดไป. [Owner Source Integrity Gate](../AGENTS.md#source-integrity-ก่อน-commit-และ-push)

1. Runner เริ่มจากผลว่าง แล้ว snapshot head, file inventory และ hashes. ตรวจ pinned hashes ก่อนตรวจรายการ runtime เทียบ HEAD. เมื่อรายการไม่ตรงจะ raise `Runtime source file list differs from HEAD` ก่อนเทียบ blob hashes รายไฟล์.
2. อ่าน dataset, map sample IDs, ตรวจ import provenance และรัน Engine สอง passes หลังผ่าน gate เท่านั้น. Suite fixture ช่วยแทนผลอ่าน blob บางกรณี แต่ path listing ยังอ่านจาก checkout จริงตามซอร์ส.
3. เมื่อหยุดก่อน map samples รายงานจึงมี samples ว่าง. Assertions ที่อ่าน `DEV-V01-001` โดยตรงจึงอาจเกิด KeyError; assertions ที่คาด coverage และ reproducibility จะล้มตาม. อ่าน source และทดสอบเฉพาะ pure evaluator ด้วย input ว่าง ได้ coverage 0/0, samples 0, not_verified. Official fields ถูก suppress เมื่อ integrity fail.
4. ยังไม่มีผล rerun จาก Owner. คง verifier, assertions, protected data และ Production sources. Owner ดำเนินการ Git และ candidate-worktree gate หลังทบทวนไฟล์สะสม. [Runner source](../scripts/development_runner.py#L83) · [Runner tests](../tests/test_development_runner.py#L16)

## Owner-derived audit

ทำซ้ำข้อความ 9 ข้อผ่าน R16 profile E และ R17. ทุกข้อ R16 ไม่ชน resource limits. Lexical candidates ในรายงานไม่เท่ากับ selected paths. [Behavioral oracle](../docs/thai-pilot-r17-contract.md)

| ข้อความ | R16 และต้นเหตุ | Selected meaning/strategy ใน R17 |
| --- | --- | --- |
| ดีครับ | QUALITY / ADVICE + PARTICLE; ไม่มี construction เปิดบทสนทนา | SOCIAL_OPEN ใน polite whole turn; ตอบทัก |
| สวสดี | INSERT ได้และ GREET | คง edit, RAW และ GREET |
| ทำไรได้ | DO_ACTIVITY, ability, actor null; clarification ใช้ความต่อเนื่องโดยนัย | คง actor unresolved; ให้ตัวอย่างคำถามเต็มที่ตอบได้ในเทิร์นเดียว |
| ถามคุณครับ | L1/WordNet verbs พบร่วมกับ PERSON แต่ขาด grounded speech act | ASK ถึง ADDRESSEE; ขอหัวข้อโดยไม่ผูกกับเทิร์นเดิม |
| ถามคุณ | เหตุเดียวกัน; ไม่มี particle ก็ไม่เกิด grammar | ASK ถึง ADDRESSEE |
| วันนี้ไม่ได้ไปเรียน | เฟรมถูก LEARN/PRESENT/NEGATIVE/AWAY; surface realization ตัดเวลาและ motion | «เข้าใจครับ วันนี้ไม่ได้ไปเรียน» |
| เพราะเป็นวันหยุด | LINK/CAUSE กับ COPULA มี; «วันหยุด» อยู่ใน L1 แต่ไม่มี calendar state หรือ standalone reason | HOLIDAY/REASON_FRAGMENT, acknowledge reported reason |
| ผมหิวข้าวมาก | «หิว» และ «หิวข้าว» มี surface evidence; Thai WordNet พบ association แต่ไม่มี grounded frame | FEEL/HUNGER/SPEAKER/HIGH; ไม่บันทึกข้าวเป็นกรรมที่ผู้พูดต้องการ |
| ไม่รู้จะกินอะไรดีช่วยแนะนำหน่อย | missing epistemic/guide constructions; มี tokens ของ question แต่ยัง compose ไม่ครบ | KNOW/NEGATIVE และ EAT/REQUEST_ADVICE เชื่อม TOPIC; เสนอตัวอย่างอาหารจาก reviewed answer knowledge |

L1/project exact recognition ของคำเป้าหมาย **8/9 → 8/9**; รวม accepted สวสดี repair **9/9 → 9/9**. Supported semantic และ pragmatic acts ตามเกณฑ์ **3/9 → 9/9**. คำตอบตรงเกณฑ์ standalone **1/9 → 9/9**. R16 clarification มีเหตุผล แต่ยังไม่ได้ให้รูปถามต่อที่ใช้ได้เมื่อเริ่ม turn ใหม่. Generic fallback **6/9 → 0/9**. Answer availability บนคำขอตัวอย่างอาหาร **0/1 → 1/1**; social acknowledgment และ clarification ไม่ต้องใช้ world knowledge. False semantic frame **0/9 → 0/9**; R16 มีหนึ่งคำตอบที่ตัดทิศทางจน meaning กว้างขึ้น.

## Grounding, NLG และ answer boundaries

- ใช้ project-authored speech act, epistemic, calendar และ appetite senses ร่วมกับ lexical lattice เดิม. คง Thai WordNet และ Princeton noun graph. Verb/adjective associations จาก OMW ใช้สำรวจทางอ่าน. การรับ lexical sense ใหม่ใช้หลักฐานภาษาไทยและบทบาทที่ตรวจ; ไม่มีการอนุมาน verb/adjective relations จาก noun pointers. Compound «หิวข้าว» เป็น conventional appetite variant; «วันหยุด» เป็น grounded calendar noun.
- Grammar ประกอบ reason fragment โดยคง scope และคำขอคำแนะนำผ่าน event grammar. Uncertainty เชื่อมกับหัวข้อผ่าน TOPIC; CAUSE ที่ผ่าน grammar ใช้รักษาทั้งเหตุและผลในคำตอบ. กรณีปฏิเสธที่ยังแยก causal scope ไม่ได้คง unsupported.
- Planner เลือก goal/strategy และ lookup answer records เฉพาะ role/scope ที่ตรง. แผนสามารถระบุ `SUPPORTED_EXAMPLES`, `UNAVAILABLE`, `NEEDS_TOPIC` หรือ `NEEDS_REFERENT`. Scoped examples ของ EAT/DRINK/DO เป็นตัวเลือกที่ตรวจโดยโครงการ. ถ้ารู้ว่าเป็นคำขอแนะนำแต่ไม่มีแหล่งตรง ตอบว่าขาดข้อมูลแทนการสร้างข้อเท็จจริง.
- Event content selection ใช้ actor, time, direction, modality, aspect และ polarity. Thai realization วางคำปฏิเสธตาม scope และใช้ time surface เมื่อมี span. Grammar ของ speech act แยก recipient role กับคำเรียกญาติที่มีหลักฐาน. กรอบที่มี direction และ CAUSE ใช้เส้นทาง realization ใหม่; คำตอบสนทนาเดิมที่เหมาะสมยังอยู่ใน Planner.
- Reiter/Dale แยก content selection, microplanning และ surface realization. งาน Thai pro-drop อธิบายว่า null subject มีความสัมพันธ์กับ discourse; Pilot จึงคง actor ที่ไม่ทราบไว้. อ่าน PyBot composition/lookup แบบ static ที่ revision เดิม ใช้แนวคิดเลือก goal ก่อนถ้อยคำและตรวจ current-turn evidence ก่อนใช้บริบท. [Microplanning](https://www.cambridge.org/core/books/abs/building-natural-language-generation-systems/microplanning/FEB90C3A816AD6A873A1BE85B69A9D0B) · [Thai pro-drop research](https://theses.ncl.ac.uk/jspui/handle/10443/1281) · [PyBot compose](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py)
- Standalone ทุกบรรทัดมีบริบทว่าง. สำหรับ experimental multi-turn ให้ reuse Context Adapter และ receipt ของ Publication Lifecycle แล้วระบุ recipient role ใน pending question ผ่าน contract amendment. ตอนนี้ proposal เท่านั้น. [Proposed integration and Answer schema](../docs/thai-pilot-r17-context-proposal.md)

## RED → GREEN และ Fresh

RED แรก 7 failures / 7 errors จากผลที่ยังไม่รองรับและ API Planner ยังขาด. เพิ่ม independent frames ครอบคลุม time, actor, modality, polarity, motion และกรณี answer มี/ไม่มี. RED รอบต่อมาตรวจพบ future negation ผิดรูปและ reason paraphrase เติม generic event; แก้ให้คง meaning. Frozen tests พบ DO advice ต้องคง SUGGEST และ capability clarification ที่ได้จาก spelling repair ต้องคงสัญญาเดิม; ย้าย DO examples เข้า answer resource และใช้ clarification แบบใหม่เฉพาะ effective direct reading. Fresh รอบแรกพบ recipient label หายและ positive CAUSE ตอบกว้าง; เพิ่ม targeted tests แล้วใช้หลักฐานเหล่านั้นใน realization.

Final F+G **12/20 full**, **5/20 appropriate abstentions** (F02/F10/F12/G01/G05), **3/20 unsupported goals** (F09/F13/G06), **0/20 false interpretation**. คำตอบตรง rubric **12/12** ในข้อที่ตีความครบ. ถ้อยคำรับเรื่องบางกรณียังฟังแข็งเมื่อผู้รับสารคือโปรแกรม. Replay ตัวอย่างจากรายงานเดิม **212/212** core, เปลี่ยนถ้อยคำ 7 ข้อที่เกี่ยวกับ advice, direction หรือ CAUSE. ผลเป็น Agent evaluation.

## Performance และ verification

`python3 -B -m scripts.experiments.pilot_response_benchmark r16` และ `r17` Exit 0, CPython 3.14.8/macOS arm64, 50 warm sweeps และ tracemalloc แยกช่วง. Cold single analysis **689.43 → 758.36 ms**, max RSS **99.45 → 99.55 MB**.

| Matched workload | p50 ms R16 → R17 | p95 ms R16 → R17 | Python allocation peak |
| --- | ---: | ---: | ---: |
| Owner 9 | 0.232 → 0.258 | 0.511 → 0.446 | 50,833 → 31,728 B |
| R16 16 | 0.374 → 0.398 | 0.642 → 0.691 | 99,561 → 99,514 B |

- Pilot R7–R17 **87/87** ใน 2.855 s รวม R17 4 methods. Filtered Regression without Git **403/403** ใน 4.514 s. ทั้งสองชุด Exit 0. Full Suite inventory **415** มี 12 methods รอ Owner. Owner Full Suite R16 ยัง **FAILED**.
- Mandatory Contextual Conversations, Publication และ Name Memory ผ่าน. Production import guard **29/29**, Live **4/4**, `pip check` Exit 0. Local determinism **36 concurrent analyses** ได้ผลเท่ากับ serial run. Graph guards และ R9–R16 spelling tests ผ่านใน Pilot suite.
- PTY Exit 0 ยืนยันบริบทว่าง, capability clarification, topic invitation, directional wording, answer availability/provenance, RAW/NFC และ JSON. Aggregate CLI protocols 2/3 ให้ `MATCH=1` จาก synthetic record โดยไม่คืนข้อความ. Protocol 3 ปฏิเสธ field `recipient_label` ใน expected frame ด้วย Exit 2. Resource SHA-256 `c088f4aa211a7ec103c14d0fa6a64325ca9fedf5537337f66983500b2b2523da`.
- Protected Datasets **6/6** ตรง pinned digests. ตรวจ SHA-256 เทียบก่อนเริ่ม 202 พาธ พบการเปลี่ยนเฉพาะ 9 ไฟล์ที่อยู่ในขอบเขต จึงยืนยัน frozen evidence ที่อยู่ใน inventory. Ajv 8.20.0 ตรวจ Feedback schemas **3/3** ด้วย 4 valid และ 9 invalid fixtures. Ajv รายงาน strictTypes warning เดิมที่ `revision` ใน v2.
- Documentation Consistency ตรวจเอกสาร 5 ไฟล์ คำสั่ง Python 4 ตัวอย่าง และ Bash syntax 7 ตัวอย่าง. Architecture Diagram Review เทียบ node, edge และป้ายสถานะกับ source. Mermaid 10.9.3 parse **7/7**.
- เพิ่ม Pilot Python 3 modules และ 2 resources, contract, context proposal, report, benchmark และ tests รวม 10 ไฟล์. Pilot สะสม **26 modules / 19 resource files**. README และ DESIGN H-105 อัปเดต. Linux, Windows, Clean Clone, Embedded, GitHub render, Remote CI และ Merge ยังไม่มีผลรอบนี้. [ไฟล์สะสมถึง R16](thai-pilot-r16.md#verification-และไฟล์สะสม)
