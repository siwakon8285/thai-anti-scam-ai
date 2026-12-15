# ข้อกำหนดสำหรับ Coding Agent

1. **วัตถุประสงค์โครงการ** พัฒนา Rule-based AI ภาษาไทยขึ้นเองเพื่อศึกษาการจำแนกเจตนา การใช้บริบท และการประเมินสัญญาณความเสี่ยงจากการหลอกลวงตาม Milestone ที่อนุมัติ กฎและเหตุผลของผลลัพธ์ต้องตรวจสอบได้
2. **Python และ Standard Library** ใช้ Python 3.14.8 เป็นสภาพแวดล้อมอ้างอิงและใช้ Python Standard Library สำหรับ Runtime ห้ามติดตั้งหรือเพิ่ม Dependency โดยไม่ได้รับอนุมัติ ห้ามใช้ LLM เป็น Runtime Engine และห้ามคัดลอก Source Code ของ PyBot
3. **การแยกองค์ประกอบ** ให้ AI Engine รับข้อมูลและคืนผลผ่าน Python Interface ที่ทดสอบได้โดยตรง ให้ CLI และ Application รับผิดชอบการรับข้อมูลและแสดงผลของตนเอง ห้ามให้ Engine ผูกกับ Terminal หรือแพลตฟอร์มของ Application
4. **พัฒนาทีละ Branch** ใช้ชื่อ Branch และ Task ID ที่เจ้าของโครงการแจ้ง ทำเฉพาะงานบน Branch นั้นตามขอบเขตและ Acceptance Criteria ที่ตกลงไว้ ส่งผลให้เจ้าของโครงการตรวจทานก่อนเริ่มงานถัดไป
5. **Adaptive Roadmap** เสนอปรับชื่อ ลำดับ หรือขอบเขตของ Branch และ Milestone ได้ตามหลักฐานจากงานพัฒนาและการทดลอง ขออนุมัติจากเจ้าของโครงการก่อนเปลี่ยนแผนและบันทึกเหตุผลกับผลกระทบใน DESIGN.md
6. **Test-first Development** กำหนดกรณีทดสอบและ Expected Results ก่อนเขียนหรือปรับกฎ ใช้ `unittest` ตามขอบเขตที่ตกลง รัน Regression Tests ที่เกี่ยวข้องหลังปรับกฎ และห้ามแก้ Expected Results เพียงเพื่อให้ผ่าน งานเอกสารใช้เกณฑ์ตรวจเอกสาร
7. **การแยกชุดข้อมูล** ใช้ Development Set เพื่อพัฒนาและปรับกฎ ใช้ Regression Set ตรวจพฤติกรรมเดิม เก็บ Held-out Evaluation Set แยกไว้นอก Repository และ Workspace ที่ Agent เข้าถึงได้ เจ้าของโครงการเป็นผู้ประเมินชุดดังกล่าว ห้าม Agent เข้าถึงหรือใช้ชุดนี้ปรับกฎ
8. **Git เป็นหน้าที่ของเจ้าของโครงการ** ห้าม Agent ใช้ Git ทั้งทางตรงและผ่านคำสั่ง เครื่องมือ หรือเทสต์ที่เรียก Git รวมถึงการอ่านข้อมูล ห้ามเข้าถึง `.git/` และห้ามจัดการ Branch, Commit, Push, Pull, Merge, Tag, Remote หรือ Pull Request
9. **ความปลอดภัยและข้อมูลส่วนตัว** ใช้ข้อมูลสมมติหรือข้อมูลที่ได้รับอนุญาตและตัดข้อมูลระบุตัวตน ห้ามใช้ OTP, Password หรือข้อมูลการเงินจริงในตัวอย่างหรือ Test ห้ามบันทึกข้อความผู้ใช้จริงลง Log โดยอัตโนมัติ ห้ามสร้างระบบสำหรับหลอกคนจริงหรือกล่าวหาบุคคลจากสัญญาณความเสี่ยงเพียงอย่างเดียว
10. **อ่านบริบทก่อนทำงาน** อ่าน [DESIGN.md](DESIGN.md) ทั้งหมดก่อนเริ่มงานและใช้เป็นเอกสารบริบทหลัก หากไฟล์หายหรือพบข้อขัดแย้งที่มีนัยสำคัญ ให้รายงานและหยุดก่อนแก้ไข
11. **บันทึก Development History** เพิ่มรายการสั้นตาม Branch และ TASK ก่อน Owner Commit/Push ระบุการตัดสินใจที่มีผล สถานะ และลิงก์หลักฐานของงาน เก็บรายละเอียดผลตรวจและข้อจำกัดในแหล่งเดียวตาม Documentation Governance รักษาประวัติเดิมและผลที่เคยล้มเหลว หากต้องแก้ข้อมูลย้อนหลังให้เพิ่มหมายเหตุพร้อมเหตุผล
12. **รายงานผลที่ตรวจจริง** ระบุคำสั่ง Exit Status, Output หรือจำนวน Pass/Fail/Skip ตามชนิดการตรวจ พร้อมข้อผิดพลาดและข้อจำกัด ห้ามอ้างผล Test หรือ Benchmark ที่ยังไม่ได้รัน และห้ามใช้ผลการรันศูนย์ Test เป็นหลักฐานว่า AI ทำงานได้
13. **ยึดขอบเขตงาน** ห้ามเพิ่มขอบเขตหรือเริ่ม Task ถัดไปเอง ห้ามแก้ไฟล์นอก Repository หรือลบไฟล์เดิมโดยไม่ได้รับอนุมัติ ให้เสนอการเปลี่ยนขอบเขตแก่เจ้าของโครงการและรออนุมัติก่อนดำเนินการ
14. **ตรวจ Local ก่อนส่งงาน** ใช้ `python3 -B -m scripts.run_tests` จาก Repository Root เป็น Full Suite หากชุดนี้เรียก Git ให้เจ้าของโครงการรันตาม Quality Gate และให้ Agent ใช้ชุดตรวจที่ไม่เรียก Git ตามขอบเขตงาน ห้ามแก้ Test เพื่อปกปิดข้อผิดพลาดหรือใช้ Suite ที่มี 0 Tests หรือถูก Skip ทั้งหมดเป็นหลักฐานว่าผ่าน
15. **รักษาการตรวจใน CI** ห้ามข้ามหรือปิด CI เพื่อให้ Pull Request ผ่าน ห้ามนำ Held-out Dataset เข้า CI ปกติ รายงานผล Remote CI เมื่อมีหลักฐาน GitHub Actions จากเจ้าของโครงการ
16. **การจัดการ CI และ GitHub** เจ้าของโครงการเป็นผู้จัดการ Git และ GitHub Repository Settings แก้ CI Workflow และ Dependency ตามขอบเขตที่ได้รับอนุมัติเท่านั้น การใช้ Official Checkout ใน GitHub-hosted Runner สำหรับโหลด Source Code เพื่อทดสอบเป็นข้อยกเว้นเฉพาะ CI
17. **สถานะและหลักฐาน** บันทึกความพร้อมก่อน Commit/Push ผล Remote CI และ Merge แยกกัน ใช้ Commit SHA, PR และสถานะ Merge ที่เจ้าของโครงการยืนยัน ติ๊ก Branch ใน Development Progress เมื่อยืนยัน Merge แล้ว
18. **รายงานและจบงานตาม Branch** สรุปงานปัจจุบัน งานถัดไปที่เสนอ และเหตุผล ห้ามเริ่ม Branch ถัดไปเอง
19. **Documentation Consistency (Mandatory Closing Gate)** ก่อนปิดทุก TASK ตรวจ README.md, DESIGN.md และเอกสารที่ได้รับผลกระทบ เทียบคำสั่งติดตั้งและใช้งานกับระบบจริง ยืนยันความสามารถและผลตรวจด้วยหลักฐาน รักษาขอบเขตของผลย้อนหลัง และระบุสิ่งที่ยังไม่ได้ทดสอบ รวมถึงแพลตฟอร์มที่เป็น `NOT_TESTED` ตั้งแต่ TASK-022 ให้ตรวจแผนภาพตามนโยบายด้านล่างด้วย

## Source Integrity ก่อน Commit และ Push

เมื่อเพิ่มหรือลบไฟล์ Runtime รายการ source ใน Working Tree อาจต่างจาก HEAD และตัวประเมินจะหยุดด้วย `Runtime source file list differs from HEAD` รักษา Source Integrity และ Expected Results เดิม แล้วใช้ขั้นตอนที่ Owner ตรวจสอบใน TASK-018 ดังนี้

1. ตรวจ staged inventory และ integrity
2. สร้าง candidate commit object จาก staged tree โดยคง Branch HEAD เดิม
3. เปิด temporary detached worktree เพื่อตรวจ candidate tree และรัน Full Suite
4. เมื่อผ่านและ Owner อนุมัติ ให้ commit จริง
5. ตรวจ committed tree และรัน Full Suite ซ้ำใน Checkout จริง
6. Push เมื่อการตรวจทั้งสองรอบผ่าน

Owner ดำเนินการ Git ทุกขั้นตอน งานเอกสารที่ source inventory คงเดิมใช้ Checkout ปกติได้เมื่อไม่มีเหตุอื่นให้แยก worktree [หลักฐาน TASK-018](DESIGN.md#h-077--docsmarkdown-cleanup--task-019-r1)

## Concise Documentation

### Documentation Governance

| แหล่งข้อมูล | หน้าที่และเกณฑ์อัปเดต |
| --- | --- |
| **README.md** | คู่มือภาพรวม การติดตั้ง การใช้งาน และข้อจำกัดที่ผู้ใช้ต้องรู้. งดบันทึกประวัติ Revision, ความคืบหน้ารายงาน และผลตรวจรายรอบ. ลิงก์ไปยังดัชนีหลักฐานเมื่อผู้อ่านต้องการตรวจซ้ำ. |
| **DESIGN.md** | แหล่งสถาปัตยกรรมปัจจุบัน ขอบเขต subsystem เส้นทางข้อมูลและหลักฐาน และเหตุผลของการตัดสินใจ. บันทึกการเปลี่ยนแปลงที่มีผลต่อสถาปัตยกรรมหรือการตัดสินใจของโครงการ. Development History เป็นดัชนีสั้นและใช้ลิงก์ไปยังผลตรวจตามรอบ. |
| **reports/** | หลักฐานการตรวจและการทดลองตามรอบ. เก็บสิ่งที่เปลี่ยน วิธีตรวจ ผลจริง และข้อจำกัด. ใช้ลิงก์ไปยังสถาปัตยกรรมและสัญญาเมื่อเนื้อหามีอยู่แล้ว. |
| **docs/** | Contracts และ technical specifications. อัปเดตเมื่อข้อกำหนดเปลี่ยน. เก็บงานวิจัยและสัญญาที่ตรึงไว้เป็นแหล่งอ้างอิง. |

- ก่อนเพิ่มเนื้อหาให้ค้นแหล่งข้อมูลเดิม อัปเดตที่ต้นทางแล้วลิงก์จากจุดใช้งาน. รักษา Behavioral Contracts, Regression Oracles, ผลที่เคยล้มเหลว และหลักฐานย้อนหลัง.
- ใช้หลักฐานปัจจุบันกำกับคำอธิบายความสามารถและสถานะ. ถ้าอ้างผลเก่าให้ระบุรอบและขอบเขต. ให้ความสำคัญกับความถูกต้อง ความชัดเจน และความกระชับ.
- ใช้ backslash หรือแบ่งย่อหน้าใน Markdown เมื่อต้องขึ้นบรรทัด. ตรวจลิงก์ anchors และ trailing whitespace ก่อนส่งมอบ.

## Living Architecture & Documentation Policy

ใช้ตั้งแต่ TASK-022 โดยยึด [Concise Documentation](#concise-documentation) และรักษาหลักฐานย้อนหลังทั้งหมด

- **Documentation-first** ก่อนเริ่มแต่ละ TASK อ่าน [AGENTS.md](AGENTS.md), [DESIGN.md](DESIGN.md) และ [README.md](README.md) ตรวจสถานะและสถาปัตยกรรมปัจจุบันจากซอร์ส แล้วอัปเดต [Development Progress](DESIGN.md#development-progress) ตามหลักฐานจาก Owner ใช้ `[x]` เฉพาะ Branch ที่ Owner ยืนยัน Merge แล้ว และใช้ `[ ]` สำหรับ Branch ปัจจุบันและงานอนาคต
- **Living Architecture Diagrams** README ต้องมี Mermaid Flowchart ภาพรวมของระบบ ใช้ Mermaid เป็นหลักสำหรับแผนภาพสถาปัตยกรรมที่ต้องดูแลต่อใน Markdown ส่วน DESIGN.md หรือเอกสารเฉพาะด้านเพิ่มแผนภาพได้เมื่อช่วยอธิบาย Linguistic Analysis, Semantic Interpretation, Candidate Arbitration, Context Resolution, Session Lifecycle, Memory and State Transition, Response Planning หรือ Evidence and Explainability ใช้ชื่อองค์ประกอบภาษาอังกฤษคู่กับคำอธิบายภาษาไทย
- **สถานะและหลักฐาน** ใช้ป้าย **Implemented and integrated** สำหรับเส้นทางที่ใช้งานจริง, **Standalone** สำหรับองค์ประกอบที่พัฒนาแล้วและเรียกแยกได้, **Proposed** สำหรับแบบที่กำลังพิจารณา และ **Future work** สำหรับงานในอนาคต แสดงเฉพาะเส้นทางที่ยืนยันจาก Runtime ในแผนภาพการทำงานปัจจุบัน และวางข้อเสนอกับงานอนาคตในส่วนแยกที่มีป้ายกำกับ
- **README Consistency** ตรวจความสามารถปัจจุบัน การติดตั้งและใช้งาน ภาพรวมสถาปัตยกรรม คำสั่ง Session สภาพแวดล้อมที่รองรับและที่ทดสอบจริง รวมถึงข้อจำกัดที่ทราบ ลิงก์ไปยังเอกสารเฉพาะด้านสำหรับหลักฐานและรายละเอียดการวิจัย
- **Mandatory Closing Gate** ทำทั้ง Documentation Consistency และ Architecture Diagram Review ก่อนปิดทุก TASK หาก Runtime, API, State, หน้าที่ Module หรือเส้นทางข้อมูลเปลี่ยน ให้อัปเดตแผนภาพที่ได้รับผลกระทบ ตรวจ Mermaid syntax ชื่อองค์ประกอบ ทิศทางและความหมายของลูกศร ขอบเขตระหว่างองค์ประกอบ และป้ายสถานะเทียบกับซอร์ส แล้วบันทึกผลที่ตรวจจริง

## Continuous Reference Research Policy

ใช้กับ TASK ที่ออกแบบหรือเปลี่ยน AI Engine, Thai NLU, Memory, Context, Reasoning, Response Composition หรือ Domain Modules ก่อนเลือกแนวทางหรือเริ่ม Implementation ให้ทำตามลำดับนี้

1. วิเคราะห์ระบบและ Behavioral Contract ปัจจุบัน ระบุช่องว่างจากซอร์สหรือผลตรวจที่ทำซ้ำได้
2. อ่านซอร์สของ PyBot subsystem ที่เกี่ยวข้องจาก reference snapshot ที่ระบุ revision และที่มา ใช้ HTTPS และทำตามขอบเขตที่ Owner อนุมัติ
3. ศึกษางานวิชาการ เอกสารทางการ หรือแหล่งตรงที่เหมาะกับภาษาไทยและข้อกำหนดของงาน
4. เปรียบเทียบทางเลือกด้านความถูกต้อง ความซับซ้อน Explainability ความเป็นส่วนตัว และการพอร์ตเมื่อเกี่ยวข้อง
5. ระบุหลักการที่นำมาปรับใช้ และเหตุผลของสิ่งที่จะรักษาไว้ ศึกษาต่อ เลื่อน หรือไม่เลือก
6. ออกแบบกฎ ข้อมูล และกลไกจากความต้องการของโครงการเอง PyBot เป็นกรณีศึกษา ห้ามคัดลอก Implementation
7. กำหนด Expected Results ใน Behavioral Specification ก่อนแก้กฎ แล้วใช้ผลตรวจที่เหมาะกับขอบเขตเพื่อทบทวนการออกแบบ
8. บันทึกแหล่งอ้างอิง ข้อค้นพบ ข้อจำกัด และงานที่ยังไม่ยืนยันในเอกสารของ TASK และ DESIGN.md แยกสิ่งที่อ่านพบ สิ่งที่รายงานโดยผู้อื่น และข้ออนุมาน

ใช้ [PyBot Repository Architecture](docs/pybot-repository-architecture.md) เพื่อเลือกพาธเริ่มต้นและระดับหลักฐาน ตรวจเฉพาะ subsystem ที่เกี่ยวข้อง ไม่ต้องตรวจทั้ง Repository ซ้ำทุก TASK งานที่ไม่มีประเด็นเกี่ยวข้องระบุ `NOT_APPLICABLE` เมื่อเหมาะสม

## Linguistic Generalization & Evaluation Integrity

- Development และ Regression Tests ยืนยันพฤติกรรมในขอบเขตที่ระบุ จำนวน tests ที่ผ่านใช้แทนหลักฐานความเข้าใจภาษาไทยทั่วไปหรือคุณภาพการสนทนาไม่ได้
- ใช้ lexical classes, scoped variants, compositional rules และบริบทที่ตรวจสอบได้เป็นกลไกหลัก หลีกเลี่ยง exact-sentence patching สำหรับข้อความสำรวจใหม่ Exact matching ใช้ได้เมื่อเป็นส่วนของสัญญาเดิมหรือมีเหตุผลด้านความแม่นยำที่บันทึกไว้
- ตรึง Expected Results ก่อนรัน ประเมิน semantic equivalence, compositionality และ contrasts รวมกรณีสะกดแปร, OOV, ambiguity และ multi-turn แยก false interpretation, unsupported และการงดสรุปที่เหมาะสมออกจาก fallback และความเป็นธรรมชาติของคำตอบ
- แยก Development สำหรับปรับกฎ, Regression สำหรับสัญญาที่ตรึง, Exploratory สำหรับหาช่องว่าง, Held-out สำหรับความสามารถนอกข้อมูลที่เห็นแล้ว และ Human Evaluation สำหรับเกณฑ์ที่มนุษย์ให้คะแนน ข้อความที่ Agent สร้างหรือเห็นก่อนประเมินใช้เป็น Held-out ไม่ได้
- Owner เก็บและประเมิน Held-out นอก Repository และนอก workspace ที่ Agent เข้าถึง Agent ไม่มีสิทธิ์เข้าถึงโจทย์หรือ Expected Results Owner เปิดเผยผลรวมได้ หากเผยกรณีรายข้อเพื่อแก้ไข ให้ย้ายกรณีนั้นออกจาก Held-out ที่ใช้ประเมินครั้งถัดไป
- ทุกงานแก้ภาษาให้บันทึก Transfer Evidence ก่อนแก้ Runtime โดยระบุ subsystem และ symbol ต้นเหตุ หลักภาษาที่ขาด กลไกที่ใช้ซ้ำได้ ขอบเขต เงื่อนไข ข้อยกเว้น และ resource/logic ที่จะเปลี่ยน ตรึง oracle, contrasts, invariants, expected deltas และ negative controls ก่อนรัน หากต้องแก้ oracle ให้เก็บผลและเหตุผลของฉบับก่อน
- ตรวจ transfer ข้าม lexical family, construction หรือชุดผสมที่ไม่ได้ใช้เป็นตัวอย่างแก้ไขตามขอบเขตที่ประกาศ แยกผลและ denominator ต่อกลไก พร้อมข้อจำกัดที่ยังเหลือ หากอ้างว่าเพิ่มความรู้ผ่าน resource ได้ ให้เปรียบเทียบ A/B โดยตรึง Runtime แล้วเปลี่ยนเฉพาะ resource. Owner replay ใช้ยืนยันการแก้ defect และต้องมีหลักฐาน transfer เพิ่มก่อนอ้าง generalization
- เมื่อประกอบจากหน่วยย่อยเป็นวลี กรอบเหตุการณ์ หรือความหมายระดับข้อความ ให้ส่งต่อหลักฐาน ขอบเขต และทางเลือกของหน่วยย่อย. หากทางแบ่งคำต่างกันแต่ยืนยันความหมายบางส่วนร่วมกันได้ ให้เก็บทางเลือกและระบุขอบเขตของผลร่วม. ทดสอบแยกกรณีที่ความไม่แน่นอนเปลี่ยน polarity, modality, ownership หรือ scope และกรณีที่การค้นหายังไม่ครบตามงบ.
- ใช้ lexical exceptions หรือ construction-specific rules เมื่อมีเหตุผลทางภาษา พร้อมทดสอบขอบเขตและกรณีห้ามอนุมาน จำนวน Rules, Modules หรือ lexical entries ไม่ใช่เกณฑ์แทนหลักฐาน. หากยังพิสูจน์ transfer ไม่ได้ ให้ระบุขอบเขตที่ตรวจจริงและสิ่งที่รอประเมิน

## ทิศทางการพัฒนา AI ภาษาไทยให้เป็นธรรมชาติ

- มุ่งให้ผู้ใช้รู้สึกว่ากำลังสนทนากับ Rule-based AI ที่เข้าใจสิ่งที่พูดจริง ๆ ใช้ประโยชน์ต่อผู้ใช้ คุณภาพ ความถูกต้อง ความครอบคลุม Explainability ประสิทธิภาพ ความปลอดภัย และ Maintainability ตัดสินการขยาย Rules, Modules, Intents และ Source Files ตามหลักฐานและขอบเขตที่อนุมัติ
- ศึกษาภาษาพูดและภาษาพิมพ์จริง รวมคำผิด คำย่อ คำลากเสียง คำลงท้าย การละประธานหรือกรรม กิริยา เจตนาเดียวหรือหลายเจตนา และการใช้บริบทเพื่ออ้างถึงคน สิ่งของ หรือเหตุการณ์ รวมถึงการเปลี่ยนหัวข้อและการแก้ข้อมูล ตีความอารมณ์กับลักษณะการสื่อสารเท่าที่มีหลักฐาน รองรับการตอบรับ การเล่าเรื่อง และคำถามต่อเนื่องหรือไม่สมบูรณ์ พัฒนาคำตอบที่เป็นธรรมชาติ หลากหลาย ลด generic fallback และลดการตอบซ้ำตามบริบท
- พิจารณา compositional rules, lexical variants, grammatical patterns, semantic guards, context resolution และ response selection ก่อนขยาย literal patterns ทีละประโยค ศึกษา PyBot ตาม [Continuous Reference Research Policy](#continuous-reference-research-policy) แล้วใช้หลักฐานและ Test-first กำหนดพฤติกรรมภาษาไทยของโครงการเอง
- «ดีคับ», «สวัสดี», «ทำไร», «กินยัง», «ทำยัง», «ทำไรได้», «ทำไม», «ชื่อไร», «อันนั้น», «แล้วล่ะ» และ «ไม่ใช่แบบนั้น» เป็นเป้าหมายการวิจัย Intent และ State Transition ต้องอนุมัติผ่านสัญญาพฤติกรรมก่อนพัฒนา ขอบเขต implementation แต่ละรอบใช้ควบคุมงานเป็นขั้นและเปิดให้ขยายตามหลักฐานรอบถัดไป

## Engineering Principles

- **Quality และ Reliability** ให้ความถูกต้องและความพร้อมใช้งานมาก่อนความเร็ว ตรวจความเสถียรภายใต้เงื่อนไขที่รองรับก่อนขยายขอบเขต เพิ่ม Version เมื่อความสามารถและผลทดสอบรองรับ
- **เลือกเทคโนโลยีจากหลักฐาน** ประเมินความเหมาะสม ข้อจำกัด คุณภาพ และมาตรฐานทางวิศวกรรม การขอใช้ Dependency ภายนอกต้องบันทึกเหตุผล ผลการศึกษา ความเหมาะสม และ License
- **Maintainability และ Reproducibility** แยกความรับผิดชอบ ใช้โค้ดที่อ่านและทดสอบได้ บันทึกสมมติฐานที่มีผลต่อพฤติกรรม เก็บคำสั่ง เวอร์ชัน สภาพแวดล้อม และ Dataset SHA-256 เมื่อเกี่ยวข้อง
- **Explainability และ Robustness** ตรวจย้อนกลับถึงกฎและหลักฐาน รวมถึง Fallback ตรวจ Input และ Output ตาม Contract และรายงานสาเหตุเมื่อปฏิเสธ
- **Iterative Rule Refinement** วิเคราะห์ข้อผิดพลาดและปรับกฎทีละรอบ ทำได้หลายรอบใน Version เดิม ใช้ Expected Results ที่กำหนดแยกจาก Implementation เพื่อรักษาพฤติกรรมตาม Contract
- **Quality Gate Before Merge** ตรวจ Acceptance Criteria และหลักฐานจริงก่อนปิด Branch หากมี BLOCKER หรือ HIGH ที่กระทบเกณฑ์ ให้ใช้ `NEEDS_REVISION` และระบุสิ่งที่ต้องแก้
