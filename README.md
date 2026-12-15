![Thai Rule-based Anti-Scam AI — Research Project](docs/assets/ban.png)

# Thai Rule-based Anti-Scam AI

[สถาปัตยกรรม](#system-architecture) · [ติดตั้ง](#installation) · [ใช้งาน](#usage) · [ข้อจำกัด](#current-limitations)

## Project Overview

โครงการวิจัย AI ภาษาไทยแบบใช้กฎสำหรับจำแนกเจตนาและสนทนาต้นแบบ ระบบใช้กฎภาษา คลังคำ และหลักฐานจากข้อความเพื่อเลือกทางตีความและสร้างคำตอบในเครื่อง โดยไม่ใช้ LLM ขณะประมวลผล เป้าหมายระยะยาวคือการประเมินความเสี่ยงจากการหลอกลวง ส่วนระบบปัจจุบันยังไม่มีตัวตรวจจับการหลอกลวง

## System Architecture

```mermaid
flowchart LR
    subgraph Production ["Implemented and integrated · Production Terminal"]
        T["Terminal Chat · รับข้อความ"] --> C["Conversation API · ตรวจ Turn และจัดเส้นทาง"]
        C --> N["Name Memory · ตรวจกรอบบอกหรือถามชื่อ"]
        N -->|ส่งต่อ| L["Legacy Engine · จำแนกเจตนา"]
        L -->|ใช้บริบทเมื่อเข้าเกณฑ์| A["Contextual Analyzer and Planner · ตีความและวางแผน"]
        N -->|Name route| P["Turn proposal · เตรียมผลตอบ"]
        L -->|Legacy route| P
        A --> P
        P --> X["Accept and deliver · รับ Turn แล้วส่งข้อความ"]
        X -->|ยืนยัน receipt หลังเขียนครบและ flush| Q["Published context · เก็บคำถามที่เผยแพร่แล้ว"]
    end
    subgraph Pilot ["Implemented and integrated · Experimental Thai Pilot"]
        I["Thai input · TextView และ RAW/NFC origins"] --> NLU["Analysis origin · ผูก Snapshot และ Turn"]
        KG["Knowledge compiler · รวม Graph และออก Snapshot Authority"] --> NLU
        NLU --> K["Lexical lattice · ทางแบ่ง, sense และหลักฐานที่ออกจริง"]
        K --> G["Grammar · ใช้ Clause Evaluator ร่วมและตรวจสิทธิ์จาก parent"]
        G --> B1A["Clause endpoints · รวมคำลงท้ายที่มีหลักฐานไว้ในช่วง clause ของตน"]
        KG -->|IS_A ของ class ที่ลักษณนามอนุญาต| G
        G -->|lexical edges และ clause policy ตรงกัน| CC["Clause cache · ภายใน Analysis"]
        CC -->|ผลที่ยังผูกกับหลักฐานชุดเดิม| G
        G --> O["Candidate registration · ลงทะเบียนเจ้าของก่อนเลือก"]
        G --> TT["Temporal attachment · ผูกเวลาอ้างอิงและแง่ลักษณะกับ Frame"]
        TT -->|หลักฐานใน reading เดิม| O
        G --> H["Help composition · ประกอบผู้ช่วย ผู้รับ และขอบเขตของเจตนา"]
        H --> O
        G --> EV["Situated event · ผูกกิจกรรมกับสถานที่ จุดหมาย และผู้ร่วมกิจกรรมใน Track B"]
        EV -->|แนบหลักฐานของหัวคำและตัวเชื่อม| O
        B1A -->|คู่ assessment ที่เชื่อมด้วย grounded LINK แบบ opt-in| O
        O --> E["Candidate admission · ตรวจ Role, Graph proof และ Coverage ก่อนให้สิทธิ์เลือก"]
        K -->|หมดงบที่จำเป็น| Limit["Incomplete search · เก็บหลักฐานและงดเลือก Frame"]
        G -->|หมดงบที่จำเป็น| Limit
        E --> B["Candidate Arbitration · จัดกลุ่มทางอ่านที่ตรวจแล้ว"]
        K -->|เส้นทางกู้การอ่านที่รองรับ| GI["Graph inference · ผูก witness กับ Analysis และ Snapshot ที่สร้าง"]
        GI -->|ค้นครบ| G
        GI -->|หมดงบที่จำเป็น| Limit
        K -->|Track B ยังไม่มีทางอ่านและพบช่วงไม่รู้จัก| LE["Lexical Evidence · เก็บขอบคำจาก Word List และ WordNet"]
        LE -->|ทางเลือกขอบคำสำหรับตรวจวลีและส่งผลอ่านเข้า Candidate Admission| G
        LE -->|ตรวจ sense และบทบาท THEME ของความชอบ| GI
        B --> Q1["Selection validation · ตรวจดัชนีและสิทธิ์ราย Candidate ใน Analysis ปัจจุบัน"]
        K -->|ค้นครบโดยไม่มีทางอ่าน| U["Lexical coverage · ตรวจเส้นทางและเก็บช่วง OOV"]
        U -->|UNSUPPORTED| R
        U -->|ค้นครบและมีจุดคั่นตามเงื่อนไข| CD["Clause diagnostics · อ่านแต่ละฝั่งจาก lexical path เดิม"]
        CD --> AD["Analysis diagnostics · แสดง Frame และพิกัดจาก Grammar"]
        Q1 -->|direct assessment| V["Assessment admission · ทวน Frame, Relation และ Coverage ของเจ้าของที่เลือก"]
        Q1 -->|partial assessment| J["Independent focus · ย้อนทะเบียนเพื่อยืนยัน cue, unknown และ endpoints"]
        J --> V
        V --> P0["Publication gate · ตรวจ S/R/B/C และ selected Frame"]
        P0 -->|ขอบจุดหรือ grounded LINK ในโหมด opt-in| MF["Clause acknowledgment · ตรวจ cue และ Grant ราย Frame"]
        Q1 -->|common Frame ในทางอ่านที่แข่งขันและมี cue เดียวกัน| MF
        P0 --> R["Planner and realization · เรียบเรียงจาก exact Frame หรืองดสรุป"]
        Q1 -->|Event และกรอบทั่วไป| EP["Frame publication grant · ตรวจ exact Frame, Act และ Relation จาก owner ที่ผ่าน Admission"]
        Q1 -->|Track B Resource Partial ที่ผ่าน Admission| SP["Semantic authorization · ตรวจ Claims, คู่แข่ง และขอบเขตการค้น"]
        SP -->|รับรู้เฉพาะส่วนที่ยืนยันได้| EP
        SP -->|ถามเฉพาะช่วงที่ยืนยันได้หรืองดสรุป| R
        EP --> R
        EP -->|กรอบเหตุการณ์ที่ผ่านการตรวจใน Track B| ED["Everyday dialogue planning · เลือกการตอบจาก Act และความหมาย"]
        ED --> ER["Thai realization · สร้างข้อความจากกลยุทธ์และ Frame"]
        ER --> M
        EP -->|Grant ของ clause ที่เลือก| MF
        MF --> R
        Limit -->|ABSTAIN| R
        R --> S["Standalone · แสดงคำตอบ"]
        K --> SM["Memory constructions · ผูกคำสั่งจำ แก้ และถามกับหลักฐานใน Turn"]
        Q1 -->|ผลอ่าน clause ที่ผ่านสิทธิ์| SM
        SM --> MA["Memory Admission · ตรวจผู้พูด ขอบความหมาย และลักษณนาม"]
        SM --> PA["Project Intent Authorization · ตรวจกรอบความต้องการและตัวอ้าง"]
        CX -->|Focus จาก Turn ก่อนที่เผยแพร่แล้ว| PA
        PA --> PB["Project binding · ผูก Reading กับ Focus และบันทึก antecedent"]
        PB --> MA
        PA -->|หลักฐานไม่พอ ใช้แผน Pilot| M
        SM --> MR["Reference and Retrieval · ผูกคำถามกับตัวอ้างและ revision ปัจจุบัน"]
        CX["Published Discourse Context · Focus และลำดับหัวข้อจาก Turn ที่ส่งแล้ว"] --> MR
        F["Semantic Session Memory · ข้อมูลและที่มาใน RAM"] --> MR
        F -->|ตรวจค่าก่อนหน้าและ revision| MA
        F -->|ยืนยัน topic membership และ active revision| CX
        R --> M["Session Dialogue Planner · เลือกแผน Pilot หรือผลจาก Memory"]
        R -->|Track B ผลอ่านยังไม่ครบ| RC["Resource completion · วิเคราะห์ซ้ำด้วย reviewed senses และทวนความหมายเดิม"]
        RC -->|สร้าง lattice ใหม่ที่ผูกกับ Turn เดิม| NLU
        RC -->|เลือกผลที่มีหลักฐานเพียงพอ| M
        MA -->|ผลตรวจหรือข้อเสนอเขียน| M
        MR -->|ค่าที่มีหลักฐาน หรือถามชี้แจง| M
        D -->|คำถามหรือกรอบรับสิ่งของที่ส่งแล้ว| ST["Adjacent evidence · คำถามและตัวอ้างสำหรับ Turn ถัดไป"]
        ST -->|เลือกจากตัวเลือกเดิมหรือผูกคำบรรยาย| M
        M --> D["Shared delivery API · ส่งผ่าน ticket"]
        D -->|receipt ยืนยันและมีข้อเสนอเขียน| F
        D -->|receipt ยืนยัน| CX
    end
```

Production Terminal ใช้ `thai_ai/` ส่วน Pilot ใช้ `experiments/thai_pilot/` และเลือกใช้ API Session เดิมเฉพาะในโหมด opt-in. Python เรียก Engine, Analyzer, Planner หรือ Session API ได้โดยตรง. [รายละเอียด subsystem และเส้นทางข้อมูล](DESIGN.md#5-สถาปัตยกรรม-ai-ของเรา)

## Thai Language Understanding

Pilot จัดรูปข้อความเป็น NFC พร้อมรักษาพิกัด RAW จากนั้นสร้าง **lexical lattice** ที่เก็บทางแบ่งคำและความหมายที่แข่งขันกัน. Grammar ประกอบคำเป็นวลี อนุประโยค และ **Semantic Frames** ที่เก็บบทบาท เวลา จำนวน การปฏิเสธ และ modality เท่าที่มีหลักฐาน. คำลงท้ายและคำเรียกช่วยระบุบทบาทการสื่อสารในตำแหน่งที่รองรับ.

Pilot ใช้ Clause Evaluator เดียวกันสำหรับ assessment เดี่ยวและคู่อนุประโยคบอกเล่า. ใน `เขาไม่ดี. ผมเป็นครู` คำปฏิเสธอยู่กับคุณสมบัติของบุคคลแรก และอนุประโยคที่สองบอกบทบาทของผู้พูด. Clause cache ใช้ผลซ้ำภายใน Analysis เดียวเมื่อ Snapshot, lexical edges, scope และสิทธิ์ของ parent ตรงกัน. [เส้นทางหลักฐานและการใช้ cache](DESIGN.md#57-thai-pilot-report-integration--การส่งหลักฐานถึงคำตอบ)

ใน Experimental Python API ใช้ `analyze("เขาไม่ดี แต่ผมกินข้าว", compose_connectives=True)` เพื่อให้ Pilot ตอบตามลำดับคู่อนุประโยคบอกเล่าที่ตรวจหลักฐานได้ครบ. `และ` ให้ความสัมพันธ์ COORDINATION และ `แต่` ให้ CONTRAST. ถ้าอีกอนุประโยคมีหลายทางอ่าน Pilot ตอบเฉพาะ Frame ที่มีหลักฐานร่วมกันและถามชี้แจง. `แล้ว` ใช้การอ่าน TEMPORAL เดิมเฉพาะคู่เหตุการณ์ที่รองรับ ส่วนท้ายข้อความอาจเป็น ASPECT. [สัญญาและขอบเขต](docs/task-022-clause-connectives-contract.md)

สำหรับกิจกรรมและความรู้สึกที่ Grammar รองรับ `analyze()` เก็บคำบอกเวลาอ้างอิงและแง่ลักษณะของเหตุการณ์ไว้ใน `Frame.temporal` พร้อมพิกัดหลักฐานต้นฉบับ. ตัวอย่าง `เมื่อวานเขาอ่านหนังสือแล้ว` คงทั้ง «เมื่อวาน» และความหมายว่าอ่านแล้วในคำตอบ. เมื่อ «แล้ว» เชื่อมสองเหตุการณ์ ระบบเก็บคำเชื่อมใน Relation แยกจากเวลาอ้างอิงราย Frame. [หลักฐานและขอบเขต](reports/TASK_022_PHASE2_TEMPORAL_SOURCE_CONTINUITY.md)

คู่ assessment กับ Event ที่มีคำเชื่อมรองรับคำลงท้ายที่คลังคำรับรอง เช่น `ครับ`, `ค่ะ`, `นะ` และรูป `คับ`. ตัวอย่าง `ผมไม่ได้อ่านคับแต่เขาดีค่ะ` คงคำปฏิเสธไว้ที่การอ่านและคงกรรมที่ผู้ใช้ละไว้. คำถามและคำลงท้ายซ้อนอยู่นอกขอบการยืนยันสองข้อความของเส้นทางนี้. [สัญญา R1](docs/task-022-natural-thai-r1-contract.md)

Pilot profile ปัจจุบันแยกการปฏิเสธประเภทใน `เขาไม่ใช่ครู` จากกรอบบทบาทใน `เขาไม่เป็นครู`. `ใช่ครับ` และ `ไม่ใช่ครับ` ให้ความหมายตอบรับหรือปฏิเสธโดยยังไม่ผูกกับข้อเสนอจาก turn ก่อน. คำถามอย่าง `คุณใช่ครูไหม` คงสถานะคำถาม. [ขอบ construction และ scope](docs/task-022-copula-contract.md)

ใน Pilot แบบ compositional «คุณช่วยผมหน่อยได้ไหม» ให้คำขอและถามต่อว่าต้องการให้ช่วยเรื่องอะไร ส่วน «ผมช่วยคุณได้ไหม» ให้ข้อเสนอและตอบรับรู้ข้อเสนอ. เมื่อข้อความละผู้รับ เช่น «คุณช่วยได้ไหม» ระบบคงคำถามความสามารถและเว้นช่องผู้รับ. กรณี «ช่วยผมหน่อย» ยังอยู่นอกขอบเขตการประกอบเมื่อไม่มีประธาน. [สัญญาบทบาทและเจตนา](docs/task-022-help-request-composition-contract.md)

ถ้าจุดหมายยังไม่ชัด ระบบอาจเก็บความรู้สึกที่จับได้โดยยังไม่ผูกผู้รู้สึก. ข้อความ `ผมไปร้านกาแฟมาเหนื่อยมาก. คุณทำอะไรได้` ได้คำตอบเรื่องความสามารถจากอนุประโยคอิสระ ขณะที่ผลรวมยังเป็น `PARTIAL`. เมื่อทางอ่านต่างกันในสาระสำคัญ ระบบเก็บทางเลือกไว้และอาจถามชี้แจง.

## Knowledge Utilization

**Project Lexicon** เก็บรูปคำ ชนิดคำ sense และที่มา. **Concept Graph** ให้หลักฐานความสัมพันธ์และความเข้ากันได้ของช่องวลี. Pilot แยกการรู้จักรูปคำจากความหมายที่ Grammar ใช้ได้. Thai WordNet ให้ lemma และ synset ส่วนกราฟคำนาม Princeton ช่วยยืนยันทางอ่านที่ตรงกับบทบาทและ anchor ที่ตรวจแล้ว. Candidate Registration ตรวจ Graph proof ย้อนถึง Lexeme, Evidence และเจ้าของใน Analysis เดิมก่อนรวมทางอ่าน.

ใน Track B เมื่อตีความยังไม่ได้และพบช่วงไม่รู้จัก ระบบส่งขอบคำจาก Word List และ WordNet เข้า Grammar เป็นทางเลือก. ตัวอย่าง «ผมชอบหมา» ใช้ WordNet และ noun graph ยืนยันบทบาท THEME ของความชอบ. คำอย่าง «ห้าง» เก็บขอบคำเต็มได้แม้ประโยคที่ใช้คำนั้นยังขาดหลักฐานสำหรับตอบ. [สัญญา Milestone 1](docs/task-022-lexical-evidence-milestone1.md)

ทรัพยากรเก็บข้อมูล ส่วน Grammar และตัวเลือกทางอ่านกำหนดว่าจะใช้หลักฐานนั้นในโครงสร้างใด. ช่องจำนวนต้องมีลักษณนามที่เข้ากัน เช่น «ขวด» กับเครื่องดื่ม และรูปคำที่พบในพจนานุกรมเพียงอย่างเดียวยังให้หลักฐานไม่พอสำหรับการยืนยันความหมาย. Pilot ใช้ proof ของกรรมในกรอบการได้สิ่งของพร้อมจำนวนได้ แม้อีกอนุประโยคที่คั่นด้วยจุดยังเข้าใจไม่ครบ เมื่อหลักฐานยืนยันว่าอนุประโยคทั้งสองเป็นอิสระ. [Knowledge Flow และ Evidence Propagation](DESIGN.md#57-thai-pilot-report-integration--การส่งหลักฐานถึงคำตอบ)

Pilot มี resource เสริมแบบ opt-in สำหรับ «รถยนต์» และ «แมว». Grounded noun ใช้ในกรอบจำแนกประเภท ส่วนความสัมพันธ์ `IS_A` ให้หลักฐานเพิ่มเติมเมื่อตรวจลักษณนามในกรอบจำนวน. [วิธีโหลดและขอบเขต](reports/TASK_022_NOUN_ROLE_DECOUPLING.md#public-runtime-replay)

เมื่อหน่วยนับประกาศ class ที่รองรับ Pilot ตรวจเส้นทาง `IS_A` จาก Project Concept Graph ของ Analysis ได้ เช่น «จักรยาน» กับ «คัน» ในกรอบการครอบครองและการได้มา. [สัญญาและขอบเขต](docs/task-022-concept-classifier-contract.md)

## Reasoning and Response

**Candidate Resolution** ตรวจความเข้ากันได้ของทางอ่านและคงความกำกวมเมื่อหลักฐานไม่พอ. **Semantic Sufficiency** ตรวจว่ากรอบที่เข้าใจได้มีข้อมูลพอให้ตอบหรือควรถามเพิ่ม. Planner ตรวจสิทธิ์ของ Frame จาก owner ที่ผ่าน Admission ก่อนส่งให้ Realizer เรียบเรียง. หากหมดงบในขั้นที่จำเป็น Pilot คงหลักฐานที่ตรวจได้ใน diagnostics รวมถึง Lexeme จาก Graph inference ที่พิสูจน์เสร็จและอยู่ในงบ แล้วงดสรุปด้วย `ABSTAIN/INCOMPLETE`.

สำหรับ assessment ใน Pilot ระบบตรวจ lexical lineage, การจำแนกข้อความทั้ง TextView และ RAW/NFC ราย component ก่อนรวมทางอ่าน. บัญชี Coverage แยกช่องว่างที่เป็น layout จากเนื้อหาที่ยังตีความไม่ได้ และทวนกับเจ้าของที่เลือกก่อนเผยแพร่. เมื่อได้ `PARTIAL` ระบบตอบเฉพาะอนุประโยคอิสระที่มี Snapshot, semantic proof, source coverage และ boundary ที่ตรวจได้. Role ของ fragment ต้องมี license และ argument evidence ของตนเอง. ถ้าคำตอบหลายกรอบยังประกอบอย่างปลอดภัยไม่ได้ ระบบงดสรุปและเก็บหลักฐานรายกรอบพร้อมผลวิเคราะห์เดิม. [ขอบเขตและหลักฐาน Source Coverage](DESIGN.md#57-thai-pilot-report-integration--การส่งหลักฐานถึงคำตอบ)

ใน Session คำตอบผ่าน `prepare_turn`, `accept_turn` และ `deliver_reply`. บริบทจากคำถามของผู้ช่วยมีผลต่อ turn ถัดไปเมื่อส่งคำตอบครบและ flush สำเร็จ. [Publication lifecycle](DESIGN.md#55-terminal-chat-และ-feedback)

## Session and Memory

Session แต่ละครั้งเก็บ state แยกกันใน RAM. Production เก็บชื่อเรียกตามกรอบบอก ยืนยัน และแก้ชื่อที่รองรับ. การเขียน NameFact มีผลเมื่อ accept turn. บริบทของคำถามเผยแพร่ใช้วงจร receipt ตามข้างต้น.

Pilot opt-in ใช้ Semantic Session Memory สำหรับจำนวน สี บทบาท ความชอบ เหตุการณ์ แผน และช่องข้อมูลโครงการตามกรอบที่รองรับ. คำสั่งจำจะบันทึกเมื่อผลตรวจความหมายและการส่งคำตอบผ่านทั้งสองขั้น. ระบบตรวจตัวอ้างก่อนคืนค่าและถามกลับเมื่อหลักฐานไม่พอ. การแก้จำนวนผูกค่าล่าสุดกับ Turn ที่แก้ โดยเก็บค่าก่อนหน้าในประวัติที่มีขอบเขต. การจำลองจำนวนใช้ข้อมูลที่จำไว้โดยไม่เปลี่ยนค่า. [Name Memory](docs/v0.1-name-memory-contract.md) · [Experimental Memory contract](docs/task-022-integrated-contextual-conversation-contract.md#9-implemented-session-behavior)

เมื่อเปิดเรื่องโครงการ ระบบเชื่อมข้อความต่อเนื่องที่ละชื่อไว้กับหัวข้อนั้นตามกรอบภาษา. หลังคุยเรื่องอื่น ใช้ «กลับมาเรื่อง…» หรือระบุชื่อในคำถามเพื่อเปิดเรื่องเดิม. ถ้ามีหลายโครงการที่อาจหมายถึง ระบบถามชื่อก่อนเรียกข้อมูล. [Discourse และ Reference Contract](docs/task-022-multi-topic-contract.md)

<a id="getting-started"></a>

## Installation

### ติดตั้ง Python

ใช้ **CPython 3.14.8** ซึ่งเป็นรุ่นอ้างอิงที่ตรวจ. เปิด Shell ที่รากโครงการซึ่งมี `run_chat.py` และ `requirements-chat.txt`. ผลตรวจการติดตั้งและการใช้งานที่บันทึกไว้ครอบคลุม macOS arm64. Linux, Windows และ Owner clean clone ยัง `NOT_TESTED` ในหลักฐานปัจจุบัน. [ดาวน์โหลด CPython 3.14.8](https://www.python.org/downloads/release/python-3148/)

Core Python API และ Pilot แบบ pipe ใช้ Standard Library. Production Terminal Chat ต้องใช้ `prompt_toolkit==3.0.53` และ `wcwidth==0.9.5` ตามไฟล์ pins. [requirements-chat.txt](requirements-chat.txt)

**macOS / Linux**

```bash
python3.14 --version
python3.14 -B -m venv .venv
./.venv/bin/python -B -m pip install -r requirements-chat.txt
./.venv/bin/python -B -m pip check
```

**Windows PowerShell**

```powershell
py -3.14 --version
py -3.14 -B -m venv .venv
.\.venv\Scripts\python.exe -B -m pip install -r requirements-chat.txt
.\.venv\Scripts\python.exe -B -m pip check
```

ตรวจให้คำสั่งแรกแสดง `Python 3.14.8` ก่อนสร้าง venv. หากมี venv ของโครงการแล้ว ให้ใช้ interpreter เดิมที่ตรวจเวอร์ชันและ dependencies เรียบร้อย.

## Usage

ตัวอย่างใช้ path ของ macOS/Linux. บน Windows ให้แทน `./.venv/bin/python` ด้วย `.\.venv\Scripts\python.exe` ในคำสั่งที่ใช้ interpreter จาก venv.

### Terminal Chat

```bash
./.venv/bin/python -B run_chat.py
```

ที่พรอมต์ `คุณ:` พิมพ์ «ผมชื่อเมฆครับ» แล้วถาม «ผมชื่ออะไรนะ». ใช้ `/reset` แล้วถามซ้ำเพื่อดูผลเมื่อ Session ไม่มีชื่อที่จำไว้.

### คำสั่ง CLI

| คำสั่ง | Production | Experimental Pilot |
| --- | --- | --- |
| `/help`, `/exit` | ดูคำสั่งและออก | ดูคำสั่งและออก |
| `/debug`, `/trace` | ดูการตัดสินใจและข้อมูล Unicode | ดูทางอ่าน หลักฐาน และ RAW/NFC |
| `/reset` | ล้างชื่อ บริบท และประวัติใน RAM | ล้าง state ในโหมด opt-in |
| `/report` | ตรวจและส่งออก Feedback โดยสมัครใจ | — |
| `/json` | — | ดูผลวิเคราะห์และข้อมูล publication แบบมีโครงสร้าง |

### ส่ง Feedback โดยสมัครใจ

ใช้ `/report` เลือกคู่สนทนา ให้คะแนน และตรวจ JSON Preview ก่อนยืนยัน `y`. ใช้ `n` หรือ `/cancel` เพื่อยกเลิกตามพรอมต์. ไฟล์ใน `feedback/` มีข้อความจริงของคู่ที่เลือก จึงควรตรวจข้อมูลระบุตัวตนก่อนแชร์. [สัญญา Feedback](DESIGN.md#55-terminal-chat-และ-feedback)

### Experimental Thai Pilot

```bash
./.venv/bin/python -B -m experiments.thai_pilot
./.venv/bin/python -B -m experiments.thai_pilot --multi-turn
```

- **Standalone** ลอง «ผมไปร้านกาแฟมาเหนื่อยมาก. คุณทำอะไรได้» และใช้ `/debug` ดูส่วนที่ยังไม่สมบูรณ์. แต่ละข้อความเริ่มจากบริบทว่าง.
- **Opt-in multi-turn** ลอง «จำไว้ว่า ผมมีขนม 5 ชิ้น» → «ถ้าหักขนมของผม 3 ชิ้น จะเหลือเท่าไหร่» → «ผมเหลือขนมเท่าไหร่». ระบบจำลองได้ 2 ชิ้น และคำถามหลังสุดยังอ่านค่าที่จำไว้ 5 ชิ้น.
- **บทสนทนาทั่วไปใน multi-turn** ลองเล่าแผนที่ระบุกิจกรรม สถานที่ และผู้ร่วมกิจกรรม แล้วลองเปลี่ยนเป็นรูปคำถามหรือคำปฏิเสธ. ใช้ Owner Runner Track B เพื่อดู Frame และเหตุผลของคำตอบแต่ละ Turn.
- **อ้างถึงสิ่งที่จำไว้** ลอง «จำไว้ว่า สมุดของฉันสีเขียว» → «อันนั้นสีอะไร» → «สมุด». ระบบถามก่อนว่าหมายถึงอะไร แล้วตอบสีเมื่อระบุสิ่งของ.
- **กลับมาคุยเรื่องโครงการ** ลอง «ฉันกำลังทำโครงการแผนที่ชุมชน» → «ใช้กระดาษ» → «วันนี้ฉันเหนื่อยมาก» → «กลับมาเรื่องแผนที่ชุมชน» → «มันใช้อะไร». ระบบย้อนกลับมาอ่าน «วิธีทำที่บอกไว้คือกระดาษครับ».

### เรียก Engine จาก Python

```python
from thai_ai.engine import process_text

print(process_text("สวัสดีครับ").response)
```

### เรียก Experimental Pilot จาก Python

```python
from experiments.thai_pilot import analyze

result = analyze("เขาไม่ดี. ผมเป็นครู")
print(result.status, result.relations[0].kind, result.plan.strategy)
# SUPPORTED COORDINATION ACKNOWLEDGE_INDEPENDENT

linked = analyze("เขาไม่ดี แต่ผมกินข้าว", compose_connectives=True)
print(linked.relations[0].kind, linked.plan.text)
```

Pilot profile ปัจจุบันรับรู้การประเมินและบทบาทครูแยกประโยคตามลำดับ input เมื่อทั้งสอง Frame มี Grant. กรณี `เขาไม่ดี. ผมไปร้านกาแฟมา` ยังคง `PARTIAL` และรับรู้เฉพาะ assessment ที่ผ่านการตรวจ. เมื่อทางอ่านแข่งขันกัน Pilot รับรู้ได้เฉพาะ Frame ที่ทุกทางอ่านตรงกันทั้งความหมายและหลักฐาน แล้วถามชี้แจงอีกส่วน. การใช้ snapshot อื่นผ่าน Python เปิด behavior นี้ด้วย `acknowledge_independent=True`. [ขอบ construction และ policy](docs/task-022-independent-frame-acknowledgment.md)

### Name Memory ผ่าน Session API

```python
from thai_ai.session import new_session, transition

state = new_session(session_id="demo")
first = transition("ผมชื่อเมฆครับ", state, session_id="demo", turn_id="t1")
recall = transition("ผมชื่ออะไรนะ", first.next_state, session_id="demo", turn_id="t2")
print(recall.result.response)
```

<a id="testing-and-evaluation"></a>
<a id="evaluation-architecture"></a>

### Owner Human Evaluation R2

จากรากโครงการ ใช้ CPython 3.14.8 แล้วเลือก Track ที่ต้องการ

```bash
python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 A
python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 B
python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 C
python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 D
```

- **A** วิเคราะห์ Pilot ทีละข้อความจากบริบทว่าง เพิ่ม `--compose-connectives` เพื่อทดลอง policy opt-in
- **B** ทดลอง Pilot หลาย Turn และ Structured Memory
- **C** ทดลอง Production Conversation และบริบทจากคำตอบที่ส่งสำเร็จ
- **D** ทดลอง Production Name Memory

พิมพ์ข้อความไทยได้โดยตรง โปรแกรมแสดง `repr()` และตารางต่อกรณี ใช้ `:summary`, `:reset`, `:new`, `:help` และ `:quit`. Track B/C ใช้ `:fail-next` เพื่อให้การส่ง Turn ถัดไปผ่าน sink ใน RAM ไม่ครบ แล้วสังเกตผลใน Turn ต่อไป. ข้อความและตารางอยู่ใน RAM ของโปรแกรมตลอดการทดลอง. [คู่มืออ่านผลและแนวทาง Owner](reports/OWNER_HUMAN_EVALUATION_R2_HARNESS.md)

Track B แสดง Search Domain และ Semantic Authorization ใน `PLAN_TRACE` เมื่อใช้ Resource Overlay. ถ้าหลักฐานพอเฉพาะเจตนาของกิจกรรม ระบบอาจตอบรับส่วนนั้นโดยคงผล `PARTIAL` และเว้นบทบาทที่ยังไม่ทราบ. คำถามชี้แจงทั่วไปยังไม่รับประกันการเชื่อมคำตอบใน Turn ถัดไป. [ขอบเขตและวิธีตรวจ R2-B Stage 2](reports/TASK_022_R2B_STAGE2_SEMANTIC_TRANSFER.md)

สำหรับการประเมินหลายหัวข้อ ใช้ Track B แล้วสลับระหว่างโครงการสองเรื่องกับหัวข้อส่วนตัวตามลำดับที่เลือกเอง. ช่อง `CONTEXT` แสดง Turn ของตัวอ้าง ส่วน `MEMORY` แสดง slot, Source Turn และ revision ของค่าที่อ่าน. [แนวตรวจ Owner](reports/TASK_022_MULTI_TOPIC_CONTEXTUAL_CONVERSATION.md#owner-interactive-evaluation)

Track B รับข้อความภาษาไทยใหม่ได้ทีละ Turn. ดูคู่สนทนาใน `RESPONSE` และ `DELIVERED`. ใน `LEXICAL` ค่า `resource_boundaries` เก็บขอบคำและที่มา ส่วน `role_proofs` แสดง sense ที่ได้สิทธิ์ใช้ในกรอบ. ใช้ `:summary` เพื่อทวนผลใน RAM. [แนวตรวจ Lexical Evidence](reports/TASK_022_M1_LEXICAL_EVIDENCE.md#owner-interactive-evaluation)

Track B ใช้ reviewed senses เพื่ออ่านวลีที่เดิมได้ความหมายบางส่วน และนำคำตอบชี้แจงที่ตรงกับตัวเลือกกลับไปใช้ใน Turn ถัดไป. ดูข้อความก่อนและหลัง Normalize ใน `INPUT_TRACE` และตรวจคำถาม ตัวอ้าง กฎ และพิกัดใน `DIALOGUE_LINK`. [Semantic Sufficiency และ Clarification Resolution](docs/task-022-m2-semantic-continuity.md)

Track B ประกอบกิจกรรม จุดหมาย สถานที่ และผู้ร่วมกิจกรรมในรูปที่มีหลักฐานรองรับ และเลือกการอวยพร การตอบรับ การชวนคุย หรือคำถามชี้แจงตามความหมาย. ดูบทบาทใน `FRAMES` และ `ROLES` กับเหตุผลของการเลือกกลยุทธ์ใน `PLAN_TRACE`. [สัญญาเหตุการณ์และบทสนทนา](docs/task-022-m3-everyday-conversation.md)

Track B ตรวจกรอบความต้องการและตัวอ้างก่อนผูกเข้ากับโครงการ. ดู `MEMORY.reading`, `MEMORY.write_proposal` และ `MEMORY.status` เพื่อแยกการตีความ การเตรียมเขียน และผลหลังส่งคำตอบ. [สัญญา Project Memory Authorization](docs/task-022-r2b-project-memory-authorization.md)

### ตรวจการทำงาน

คำสั่ง Full Suite จาก checkout ที่ Owner ตรวจ Source Integrity แล้วคือ `./.venv/bin/python -B -m scripts.run_tests`. ใช้ `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` แยกสำหรับ Terminal Chat. [Quality Gate และหลักฐานประเมิน](DESIGN.md#65-แผนที่เอกสาร)

## Current Limitations

Track B รองรับสถานที่และคำเรียกผู้ร่วมกิจกรรมที่มีหลักฐานในคลังและอยู่ในกรอบที่กำหนด. การเชื่อมกิจกรรมทั่วไปข้าม Turn ด้วยคำอ้างยังรองรับเฉพาะเส้นทางเดิมที่มีสัญญา. ผลประเมินความเป็นธรรมชาติจาก Owner และผู้ตรวจอิสระยังรอผล. [ขอบเขตและหลักฐาน](reports/TASK_022_M3_EVERYDAY_CONVERSATION.md)

Semantic Session Memory ใช้กรอบภาษาแบบจำกัด. ตัวอ้างของคำชี้เฉพาะต้องมี Focus จาก Turn ที่เกี่ยวข้องและส่งสำเร็จแล้ว. การกลับหัวข้อแบบไม่ระบุชื่อใช้ได้กับโครงการที่มีหลักฐานทางเดียว. การอ่านค่าก่อนแก้อาศัย revision ก่อนหน้าที่ยังเก็บอยู่ใน RAM. ระบบแจ้งเมื่อความจำเต็ม และ `/reset` ล้างความจำของ Session ปัจจุบัน. [หลักฐานและสิ่งที่ยังรอประเมิน](reports/TASK_022_MULTI_TOPIC_CONTEXTUAL_CONVERSATION.md)

Production รองรับเจตนาพื้นฐานและการใช้บริบทตามกรอบคำถามที่กำหนด. Pilot รักษาผู้ถูกประเมิน คุณสมบัติ และขอบคำปฏิเสธใน clause ที่รองรับ. Independent assessment ใช้ได้กับคู่อนุประโยคคั่นด้วยจุดที่มี argument fragment ตามเงื่อนไขของ Grammar. `analyze("เขาไม่ดี. ซซซ")` และลำดับกลับกันคืน `UNSUPPORTED` พร้อมพิกัด OOV และผลอ่าน assessment ใน `Analysis.clause_diagnostics` สำหรับตรวจสอบ. เมื่อความกำกวมใน `แกอ่านฬฬฬ` อยู่ที่ผู้ถูกกล่าวถึง Pilot ถามว่าหมายถึงผมหรือคนอื่น. [ขอบ Pilot และผลตรวจ Phase 3](reports/TASK_022_PHASE3_PARTIAL_UNDERSTANDING.md)

`/debug` และ `/json` แสดงพิกัด RAW/NFC ช่วงที่ยังตีความไม่ครบ และเหตุผลของแผนตอบในขอบที่รองรับ. Diagnostic codec สำหรับ typed wire ยังรอพัฒนา. การใช้ proof ข้าม Analysis หรือ Session ต้องวิเคราะห์และผูกเจ้าของใหม่. การใช้ผลกราฟกับข้อความที่เข้าใจบางส่วนและการรองรับหน่วยวัดทั่วไปยังจำกัด. คุณภาพภาษาจากผู้ประเมินอิสระยังไม่มีหลักฐานครบ. [ผลตรวจและข้อจำกัดของ assessment gate](reports/CENTRAL_FOUNDATION_RUNTIME_REPAIR.md#8-foundation-gap-register-และ-not-tested) · [ช่องว่างภาษาไทย](reports/thai-pilot-r29.md#foundation-gap-register)

โหมดคำเชื่อมเปิดผ่าน Python API. `เขาไม่ดี แต่ซซซ` ยังคืน `UNSUPPORTED` พร้อมพิกัด OOV. คู่ assessment ที่เชื่อมด้วย `แล้ว` ยังอยู่นอกขอบที่รองรับ. [ขอบเขตการประเมิน](reports/TASK_022_GENERALIZED_CLAUSE_COMPOSITION.md)

กรอบ `ใช่` ต้องมี nominal complement ที่ grounded เมื่อใช้จำแนกประเภท. `นี่ไม่ใช่รถยนต์`, `ไม่ใช่แค่` ที่ใช้กำกับ focus และ negation ซ้อนใน clause อ้างคำพูดยังอยู่นอกขอบที่รองรับ. [ผลตรวจและข้อจำกัด](reports/TASK_022_COMPOSITIONAL_COPULA_GENERALIZATION.md)

## Attribution

- Terminal Chat ใช้ Prompt Toolkit (BSD 3-Clause) และ wcwidth (MIT). [Prompt Toolkit](https://pypi.org/project/prompt_toolkit/) · [wcwidth](https://pypi.org/project/wcwidth/)
- Banner ใน Terminal ใช้ FIGlet `slant.flf` ของ Glenn Chappell โดย Paul Burton. [Slant font](https://www.figlet.org/fonts/slant.flf) · [FIGlet license](https://raw.githubusercontent.com/cmatsuoka/figlet/master/LICENSE)
- Pilot ใช้ Thai WordNet © 2011 NICT จาก OMW และ Princeton WordNet 3.0. [Thai WordNet notices](experiments/thai_pilot/third_party/thai_wordnet/LICENSE) · [Princeton WordNet license](experiments/thai_pilot/third_party/princeton_wordnet/LICENSE)
