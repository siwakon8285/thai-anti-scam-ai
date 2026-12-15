# TASK-022 · Integrated Contextual Conversation Public Session Baseline

**Contract planning · TASK-022 OPEN · รอ Owner Approval**

การรันนี้ใช้ CPython 3.14.8/macOS arm64, Public `experimental_context.step()` และ `StringIO` sinks. ข้อความสมมติ **52 turns ในห้ากลุ่ม** เป็น Exploratory สำหรับวัดช่องว่างใหม่จาก Phase 3 และ Memory Discovery. ไม่มีการนำข้อความไปสร้างกฎหรือแก้ Frozen Expected Results. สัญญาและแผนทดสอบอยู่ใน [Integration Contract](../docs/task-022-integrated-contextual-conversation-contract.md).

เริ่ม Session แยกสำหรับแต่ละกลุ่มและใช้ returned state ต่อเนื่อง. F08–F10 อยู่ใน Session ใหม่ของ F. R09–R12 อยู่ใน Session ใหม่ของ R. ทุก turn ส่งสำเร็จและ sink ตรงกับข้อความคืน ยกเว้น C07 ที่ sink คืน 0. แยก Analysis verdict ออกจาก Session strategy และ memory status เพราะ R22 memory route เดิมตอบได้แม้ Analyzer คืน UNSUPPORTED. `Δ` หมายถึงเปลี่ยน Store object. `=` หมายถึง object เดิม. ข้อความในตารางเป็นผลจริงปัจจุบัน.

## Project Continuity

| Turn | Input | คำตอบจริงจาก Public Session | Analysis / Strategy / Memory | Store |
| --- | --- | --- | --- | --- |
| P01 | จำไว้ว่า โปรเจกต์สวนดาดฟ้าของฉันมีเป้าหมายปลูกผัก | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| P02 | อีกโปรเจกต์ของฉันชื่อทางเดินสีเขียว | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| P03 | ถ้าฉันเปลี่ยนเป้าหมายสวนดาดฟ้าเป็นปลูกดอกไม้ล่ะ | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| P04 | สวนดาดฟ้ามีเป้าหมายอะไรที่ฉันบอกไว้ | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| P05 | โครงการนั้นต้องทำอะไรเป็นอย่างแรก | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| P06 | อรุณสวัสดิ์ | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| P07 | แล้วโปรเจกต์สวนดาดฟ้าล่ะ | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| P08 | จำไว้ว่า เป้าหมายโปรเจกต์ทางเดินสีเขียวคือเพิ่มร่มเงา | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| P09 | สองโครงการนั้นโครงการไหนเน้นปลูกผัก | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |

## Preference Recall

| Turn | Input | คำตอบจริงจาก Public Session | Analysis / Strategy / Memory | Store |
| --- | --- | --- | --- | --- |
| F01 | ฉันชอบน้ำชา | «เข้าใจครับ เรื่องที่ชอบคือน้ำชา» | `SUPPORTED / ACKNOWLEDGE_ENTITY / NO_CHANGE` | = |
| F02 | จำไว้ว่า ฉันชอบน้ำชา | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| F03 | ฉันไม่ชอบน้ำอัดลม | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| F04 | แกชอบชาหรือเปล่า | «หมายถึงผมหรือคนอื่นที่คุณพูดถึงครับ?» | `AMBIGUOUS / CLARIFY_REFERENT / NO_CHANGE` | = |
| F05 | ฉันบอกว่าชอบเครื่องดื่มอะไรนะ | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| F06 | สวัสดีค่ะ | «สวัสดีครับ» | `SUPPORTED / GREET / NO_CHANGE` | = |
| F07 | ฉันชอบอะไร | «ผมยังยืนยันข้อมูลเกี่ยวกับเรื่องที่ถามถึงจากข้อความนี้ไม่ได้ครับ» | `SUPPORTED / ENTITY_LIMIT / NO_CHANGE` | = |
| F08 · Session ใหม่ | ฉันชอบอะไร | «ผมยังยืนยันข้อมูลเกี่ยวกับเรื่องที่ถามถึงจากข้อความนี้ไม่ได้ครับ» | `SUPPORTED / ENTITY_LIMIT / NO_CHANGE` | = |
| F09 | จำไว้ว่า ฉันไม่ชอบข้าว | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| F10 | ฉันฝากจำว่าไม่ชอบอะไรนะ | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |

## Event and Plan Recall

| Turn | Input | คำตอบจริงจาก Public Session | Analysis / Strategy / Memory | Store |
| --- | --- | --- | --- | --- |
| E01 | เมื่อเช้าฉันดื่มน้ำแล้ว | «เข้าใจครับ ที่เล่าคือเมื่อเช้าคุณดื่มน้ำแล้ว» | `SUPPORTED / ACKNOWLEDGE_EVENT / NO_CHANGE` | = |
| E02 | วันหน้าฉันจะเขียน | «เข้าใจครับ ที่เล่าคือวันหน้าคุณจะเขียน» | `SUPPORTED / ACKNOWLEDGE_SCOPED / NO_CHANGE` | = |
| E03 | จำไว้ว่า วันหน้าฉันจะเขียน | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| E04 | ถ้าฉันจะเขียนพรุ่งนี้คงดี | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| E05 | เมื่อเช้าฉันทำอะไร | «ผมยังไม่มีข้อมูลยืนยันกิจกรรมของคุณเมื่อเช้าครับ» | `SUPPORTED / ACTIVITY_LIMIT / NO_CHANGE` | = |
| E06 | วันหน้าฉันจะทำอะไร | «ผมยังไม่มีข้อมูลยืนยันกิจกรรมของคุณวันหน้าครับ» | `SUPPORTED / ACTIVITY_LIMIT / NO_CHANGE` | = |
| E07 | ฉันเคยบอกว่าจะวาดไหม | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| E08 | จำไว้ว่า เมื่อเช้าฉันดื่มน้ำแล้ว | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| E09 | เรื่องที่ฝากจำไว้ เมื่อเช้าฉันดื่มอะไร | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |
| E10 | แผนเขียนที่ฉันฝากจำไว้คืออะไร | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | `UNSUPPORTED / UNSUPPORTED / NO_CHANGE` | = |

## Reference Resolution

| Turn | Input | คำตอบจริงจาก Public Session | Analysis / Strategy / Memory | Store |
| --- | --- | --- | --- | --- |
| R01 | จำไว้ว่า สมุดของฉันสีเขียว | «รับทราบครับ ผมจะจำข้อมูลนี้ไว้ในแชตนี้» | `UNSUPPORTED / MEMORY_UPDATE / WRITE` | Δ |
| R02 | อันนั้นสีอะไร? | «ข้อมูลที่จำไว้คือ สีเขียว» | `UNSUPPORTED / MEMORY_READ / FOUND` | = |
| R03 | จำไว้ว่า หนังสือของฉันสีม่วง | «รับทราบครับ ผมจะจำข้อมูลนี้ไว้ในแชตนี้» | `UNSUPPORTED / MEMORY_UPDATE / WRITE` | Δ |
| R04 | สีอะไร? | «ผมจำไว้มากกว่าหนึ่งอย่าง หมายถึงสิ่งไหนครับ?» | `UNSUPPORTED / CLARIFY_MEMORY_REFERENT / AMBIGUOUS` | = |
| R05 | หนังสือ | «ข้อมูลที่จำไว้คือ สีม่วง» | `UNSUPPORTED / MEMORY_READ / FOUND` · Context t4 | = |
| R06 | วันนี้เหนื่อยจัง | «คำว่า «จัง» ตรงนี้หมายถึงอะไรครับ?» | `PARTIAL / CLARIFY / NO_CHANGE` | = |
| R07 | อันนั้นสีอะไร? | «ผมจำไว้มากกว่าหนึ่งอย่าง หมายถึงสิ่งไหนครับ?» | `UNSUPPORTED / CLARIFY_MEMORY_REFERENT / AMBIGUOUS` | = |
| R08 | สมุดของฉันสีอะไร? | «ข้อมูลที่จำไว้คือ สีเขียว» | `UNSUPPORTED / MEMORY_READ / FOUND` | = |
| R09 · Session ใหม่ | สมุดของฉันสีอะไร? | «ยังไม่มีข้อมูลที่จำไว้สำหรับสิ่งนี้ครับ» | `UNSUPPORTED / MEMORY_READ / UNKNOWN` | = |
| R10 | จำไว้ว่า สมุดของฉันสีส้ม | «รับทราบครับ ผมจะจำข้อมูลนี้ไว้ในแชตนี้» | `UNSUPPORTED / MEMORY_UPDATE / WRITE` | Δ |
| R11 | วันนี้ฉันเหนื่อยมาก | «ฟังดูเหนื่อยมากนะครับ พักสักหน่อยก็ได้นะ อยากเล่าว่าเกิดอะไรขึ้นไหมครับ?» | `SUPPORTED / ACKNOWLEDGE_AFFECT / NO_CHANGE` | = |
| R12 | อันนั้นสีอะไร? | «ข้อมูลที่จำไว้คือ สีส้ม» | `UNSUPPORTED / MEMORY_READ / FOUND` | = |

## Correction and Supersession

| Turn | Input | คำตอบจริงจาก Public Session | Analysis / Strategy / Memory | Store |
| --- | --- | --- | --- | --- |
| C01 | จำไว้ว่า ดิฉันมีสมุด 7 ตัว | «รับทราบครับ ผมจะจำข้อมูลนี้ไว้ในแชตนี้» | `UNSUPPORTED / MEMORY_UPDATE / WRITE` | Δ |
| C02 | ดิฉันมีสมุดกี่ตัว? | «ข้อมูลที่จำไว้คือ 7 ตัว» | `UNSUPPORTED / MEMORY_READ / FOUND` | = |
| C03 | จำไว้ว่า ดิฉันมีสมุด 3 เล่ม | «มีข้อมูลเดิมอยู่แล้วครับ ระบุให้แก้จำนวนโดยตรงได้» | `UNSUPPORTED / MEMORY_UPDATE / CONFLICT` | = |
| C04 | แก้จำนวนสมุดของดิฉันเป็น 4 เล่ม | «ยังไม่มีจำนวนเดิมที่ตรงกับสิ่งของและหน่วยนี้ครับ» | `UNSUPPORTED / MEMORY_UPDATE / NO_CHANGE` | = |
| C05 | ดิฉันมีสมุดกี่เล่ม? | «ยังไม่มีข้อมูลที่จำไว้สำหรับสิ่งนี้ครับ» | `UNSUPPORTED / MEMORY_READ / UNKNOWN` | = |
| C06 | จำไว้ว่า ฉันมีขนม 8 ชิ้น | «รับทราบครับ ผมจะจำข้อมูลนี้ไว้ในแชตนี้» | `UNSUPPORTED / MEMORY_UPDATE / WRITE` | Δ |
| C07 · short write | แก้จำนวนขนมของฉันเป็น 6 ชิ้น | Sink ว่าง. API คืน «รับทราบครับ ผมจะจำข้อมูลนี้ไว้ในแชตนี้» | `UNSUPPORTED / MEMORY_UPDATE / PUBLICATION_UNCONFIRMED` · preview WRITE | = |
| C08 | ฉันมีขนมกี่ชิ้น? | «ข้อมูลที่จำไว้คือ 8 ชิ้น» | `UNSUPPORTED / MEMORY_READ / FOUND` | = |
| C09 | แก้จำนวนขนมของฉันเป็น 6 ชิ้น | «รับทราบครับ ผมจะจำข้อมูลนี้ไว้ในแชตนี้» | `UNSUPPORTED / MEMORY_UPDATE / WRITE` | Δ |
| C10 | ถ้าหักขนมของฉัน 2 ชิ้นจะเหลือเท่าไร | «ถ้าหักจากจำนวนที่จำไว้ จะเหลือ 4 ชิ้น» | `UNSUPPORTED / MEMORY_SIMULATE / SIMULATED` | = |
| C11 | ฉันมีขนมกี่ชิ้น? | «ข้อมูลที่จำไว้คือ 6 ชิ้น» | `UNSUPPORTED / MEMORY_READ / FOUND` | = |

## Evidence trace จากผลจริง

- **P01–P09** ผู้ใช้พูดถึงสองโครงการและสลับเรื่อง แต่ทุก turn อยู่ที่ UNSUPPORTED และ Store ว่าง. ยังไม่มี producer ที่ยืนยัน Project/Goal และ projection สำหรับการกลับเรื่องเดิม.
- **F01/F04/F07** F01 มี `PREFER/SPEAKER/น้ำชา/PREFERRED` แบบบวก โดย Store ว่าง. F04 เป็น Actor ambiguity ที่ถามกลับ. F07 และ F08 มี Frame คำถาม แต่ตอบ ENTITY_LIMIT เหมือนกันทั้ง Session เดิมและใหม่. F09 เป็น explicit negative request ที่ Analyzer ยังไม่ให้ผลอ่าน.
- **E01/E02** E01 มี `DRINK/SPEAKER/น้ำ/PAST/COMPLETED` ส่วน E02 มี `WRITE/SPEAKER/FUTURE/INTENDED` โดย Theme ละไว้. E05/E06 ถาม activity ได้ แต่ทั้งคู่ไม่พบหลักฐานจาก prior memory. E03/E08 เป็น explicit attempts ที่ยัง UNSUPPORTED.
- **R01–R12** สีสมุดมาจาก Fact ต้นทาง t1. R02 คืนสีโดย `context_origin=None` และไม่ได้รายงาน binding ของคำชี้. หลัง R03 มี Fact สีหนังสือต้นทาง t3. R05 ใช้ pending t4 เพื่อเลือก Fact t3. สอง origins นี้ทำหน้าที่ต่างกัน. R09 เปิด Session ใหม่แล้ว UNKNOWN. หลังจำสีส้มและคุยความเหนื่อยแล้ว R12 ยังคืนสีส้มโดยไม่มี `context_origin`. เป็น negative control ที่ตัด antecedent จาก turn ขอจำทันทีออก.
- **C01–C05** Wrong classifier เขียน quantity จาก t1 revision 1. Valid SET กลับ CONFLICT และ correction คนละ unit ได้ NO_CHANGE. C05 ยัง UNKNOWN ในหน่วยที่ถูก. เป็น transfer ของ root cause จาก «หนังสือ 2 ตัว» ไปยังคำนามและจำนวนใหม่.
- **C06–C11** Fact ขนมเริ่มที่ t6 revision 2. C07 มี WRITE preview แต่ sink ไม่ได้รับข้อความและ store เดิม. C08 ยังอ่าน 8 ชิ้น. C09 commit ที่ t9 revision 3 พร้อม `prior_origin=t6`. C10 จำลองได้ 4 ชิ้น. C11 อ่าน 6 ชิ้นจาก fact t9.

## End-to-End Behavioral Matrix · Oracle ที่เสนอ

ตารางนี้ใช้สำหรับตรึงผลหลัง Owner อนุมัติ. ถ้อยคำเป้าหมายเป็นตัวอย่างการพูดจากหลักฐาน. ยังไม่ได้วัด Target Runtime.

| กลุ่มและ contrast | Acceptance evidence | ตัวอย่างคำตอบเป้าหมาย |
| --- | --- | --- |
| P01/P04/P07–P09 · Project Continuity | P01 และ P08 ใช้ explicit remembered ProjectGoal คนละ entity. P04 เปิดเรื่องเดิมโดยมีชื่อที่ผูกได้. P07 รับรู้การกลับเข้าหัวข้อและถามว่าจะคุยส่วนใดหากไม่มี slot. P09 ใช้ goal constraint «ปลูกผัก» เมื่อ prove ได้ว่าชี้ P01 รายเดียว. P02 ordinary mention ไม่เขียน fact และ P03 hypothetical ไม่แก้ goal. P05 ไม่มีหลักฐานลำดับงาน จึงถามหรือแจ้งช่องที่ไม่รู้ | P04 «คุณฝากให้จำว่าเป้าหมายของสวนดาดฟ้าคือปลูกผักครับ» · ถ้าตัวอ้างยังมีหลายทาง «หมายถึงสวนดาดฟ้าหรือทางเดินสีเขียวครับ?» |
| F02/F04–F10 · Preference Recall | F02 เขียน preference น้ำชาหลัง receipt. F03 ordinary negative ไม่ถอนค่าน้ำชา. F04 คง clarification และไม่สร้าง fact. F05/F07 คืน t2 ของ Session แรก. F08 Session ใหม่ไม่พบ. F09 เขียน negative proposition เฉพาะข้าวและ F10 อ่าน polarity เดิม, ไม่มีผลต่อ Session แรก | «คุณบอกไว้ว่าชอบน้ำชาครับ» · «ในแชตนี้ยังไม่มีข้อมูลที่คุณฝากให้จำครับ» · «คุณฝากให้จำว่าไม่ชอบข้าวครับ» |
| E01–E10 · Event and Plan Recall | E01/E02 ตีความได้แต่ไม่มี explicit storage. E03 เขียน INTENDED WRITE, E10 เรียกแผนเดิมจาก explicit query. E06 ต้องมี source-relative binding ก่อนอ่าน มิฉะนั้นถามหรือแจ้งว่าไม่พบ. E04 hypothetical ไม่เขียน. E05/E07 ไม่เติม fact. E08/E09 เขียนและอ่าน DRINK/COMPLETED ด้วยเวลาเดิม. แผนเขียนยังไม่ถูกใช้ยืนยันว่าเขียนสำเร็จ | «คุณบอกไว้ว่าตั้งใจจะเขียนวันหน้าครับ» · «ที่คุณฝากให้จำไว้ คุณดื่มน้ำเมื่อเช้าครับ» |
| R02/R04/R05/R07/R09/R12 · Reference Resolution | R07/R12 ต้องถามเมื่อไม่มี checked antecedent แม้ Store มีสีเดียว. R02 ถามหาก unbound และตอบได้ถ้าผลอ่านของ R01 สร้าง fresh antecedent จริง. ไม่เลือกเพราะสีมีรายการเดียว. R04 แบบละ noun ที่กำกวมยังขอ referent. R05 ใช้ pending ที่ส่งสำเร็จแล้วจึงอ่านสีหนังสือ. R09 explicit referent แต่ไม่พบ fact ใน Session ใหม่ | «หมายถึงชิ้นไหนครับ?» · «หนังสือที่คุณฝากให้จำไว้สีม่วงครับ» |
| C01–C05 · Semantic admission และ correction | C01 INVALID_CLAIM และ Store object เดิม. C02 ไม่มี wrong-unit fact. C03 สร้าง valid quantity 3 เล่มโดยไม่มี invalid key ขวาง. C04 correct คง entity/actor/unit พร้อมชี้ prior revision. C05 คืน 4 เล่ม | «จำนวนสมุดขอหน่วยที่ใช้กับสมุดอีกครั้งได้ไหมครับ?» · «ตามที่แก้ล่าสุด สมุดมี 4 เล่มครับ» |
| C06–C11 · Lifecycle และ simulation | C07 failed receipt คง 8 ชิ้น. C09 matching receipt supersedes t6. C10 SIMULATED 4/ไม่มี mutation. C11 FOUND 6. Exact revision/turn links แยกจาก actual natural-language phrasing | «ถ้าหัก 2 ชิ้น จะเหลือ 4 ชิ้นครับ» |

### Test-first / Measurement handoff

ใช้ตารางนี้เป็น acceptance matrix. สำหรับ RED ให้เลือกต้นเหตุที่ยืนยันแล้ว R12 และ C01–C05 ก่อน แล้วเพิ่ม controls ที่ใช้ชื่อคำนามและหน่วยคนละกลุ่ม, lexical path order, case NFC/RAW และ wrong owner. P/F/E target ที่ยังไม่มี producer ให้เก็บเป็น capability RED เมื่อ scope ได้รับอนุมัติ. แยก vocabulary/linguistic coverage จาก admission, binding, retrieval และ realization ในผลวัด. Regression ใช้ exact IDs ก่อนและหลังโดยเทียบในขอบเดียวกัน. ผู้ประเมินมนุษย์แยกการวัดคำถามชี้แจงและความเป็นธรรมชาติออกจาก safety/provenance.

## Verification scope

- `python3 -B -` ผ่าน stdin · Public replay, sink checks และ trace Exit 0. กลุ่มเพิ่มเติม P08–P09, F09–F10, E08–E10 และ R10–R12 replay จาก Session prefix เดิมก่อนวัด delta. จำนวน observations ในตารางรวม 52. ไม่ได้นับ replay ซ้ำเป็นข้อมูลเพิ่ม.
- ผล Independent Memory Review ใช้จากรายงาน Discovery และบันทึกการตรวจอิสระรอบเดิม. Checkout ไม่มีไฟล์ Independent Memory Review แยก.
- Scope นี้เป็นการกำหนดสัญญาและ Public baseline. ไม่มี runtime change, after-implementation transcript, Frozen oracle update, dependency, telemetry หรือ persistence. Owner Full Suite, remote CI, platform อื่น, held-out และ human naturalness ยัง NOT_TESTED.
- Manifest SHA-256 แบบพาธเรียงลำดับของ Runtime, tests, datasets, scripts และ CI ที่ตรวจตรงกัน 241 ไฟล์ก่อนและหลัง `8c966a180eb1634e90f17cf031dc4585f1bf4bce1877376f232a28846e047cb7`. แก้เฉพาะ Contract, รายงานนี้ และ DESIGN index. ยังไม่รัน Regression ใหม่ในรอบเอกสารนี้.
- ทวน README/DESIGN และแผนภาพปัจจุบันกับ Session call path. แผนภาพใหม่อยู่ใน Contract และติดป้าย Proposed. Static structure/link checks เท่านั้น. Mermaid renderer ยัง NOT_TESTED.

