# TASK-022-R36-S2 — Final Test Matrix

**สถานะ `PENDING_OWNER_APPROVAL` · Proposed · รอ Owner และ ChatGPT ตรวจรับก่อน Test-first RED**

ตารางนี้เป็น oracle ของ S2 ก่อนแก้ Runtime. มี 91 Test IDs จาก 90 เดิมและ S2-P10 สำหรับ Standalone Output. หลักฐานย้อนหลังใน §8 ใช้ชี้ขอบ coverage และผลต่างที่จะต้องตรวจ. [Behavioral Contract](thai-pilot-r36-s2-contract.md) · [Audit ที่ Owner ตรวจรับ](../reports/thai-pilot-r36-s2-planner-audit.md)

## 1. วิธีอ่านและเกณฑ์ร่วม

ทุก ID ผ่านเมื่อ **ทุกแขนของ Input** ให้ Expected Structure และผ่านทั้งเจ็ดคอลัมน์ที่ระบุ. เครื่องหมาย `—` หมายถึงชั้นนั้นไม่ถูกเรียกตามจุดเข้าทดสอบ หรือ scenario หยุดก่อนชั้นนั้น. ต่างจาก `NOT_TESTED` ซึ่งหมายถึงยังไม่ได้รันเกณฑ์ที่ต้องตรวจ. ID ของ Matrix ใช้ `S2-`. การอ้าง ID ของ oracle เดิมใช้ `S1-` และ `R35-`. ดูวิธีบันทึกผลราย ID ใน [Acceptance Classification](#acceptance-classification).

| ชั้น | สิ่งที่ต้องตรวจ |
| --- | --- |
| **R · Recognition** | ตรวจ RAW/NFC, ตัวอักษร, จุดหยุดของ form lookup และพิกัดที่เปลี่ยนเมื่อมี space/normalization. `r` หมายถึง view ถูกต้องและ evidence spans ตรง input. R แยกการรู้จักรูปคำ L1 จาก licensed paths |
| **L · Licensing** | ตรวจชนิด edge, grounded sense, attachment/operator eligibility และ accepted repair ที่มีจริง. `q` = licensed `QUALITY/ดี/s.127` ใน path เจ้าของ ไม่ใช้ `ADVICE/s.053`. `role` = grounded PERSON/COPULA/ROLE_NOUN. `neg` = grounded `NEG/s.055`. ตรวจว่าทางคู่แข่งที่ไม่มี license ไม่ถูกใช้ |
| **G · Grammar** | ตรวจ Frame/Act/Relation, clause boundaries, negation operand และ owner refs. `g` = โครงสร้างตรงคอลัมน์ Expected ที่ชั้นนี้ รวม RAW/NFC ของ evidence ที่ resolve จาก Frame. `g0` = ไม่มี complete reading ที่ยืนยันและไม่มี assessment Frame |
| **A · Arbitration** | `S/U/A/I` หมายถึง `SUPPORTED/COMPLETE`, `UNSUPPORTED/COMPLETE`, `AMBIGUOUS/COMPLETE`, `ABSTAIN/INCOMPLETE` ตามลำดับ. `S` ใน primary direct cases เลือก owner ที่มี Frame/path ถูกต้องหนึ่งราย. U/I ไม่มี asserted Frame หรือ selected claim ส่วน A ไม่มี confirmed claim ที่ขัดกัน. `PARTIAL` ใช้ status/search และ owner set ตาม Frozen R35. เมื่อ Planner ตอบเฉพาะ independent/shared focus ที่ Frozen Contract อนุญาต ให้คง `PARTIAL/COMPLETE` และบันทึก Planner Validation แยก |
| **P · Planner และ Realization** | ตรวจว่า `Plan.basis` resolve จาก Owner Identity ใน Analysis และ Turn ต้นทางถึง Frame, Act, Relation และ lexical evidence ตามที่เกี่ยวข้อง. ตรวจ Semantic Content เทียบ fixture, ตรวจ Realization Structure และ relations/NEG operand ก่อนสร้าง Surface Text แล้วตรวจถ้อยคำก่อน Reply หรือ Standalone Output. `PQ/PR/PA` ใช้ strategy/compatibility ของ S1 และ invariants ใน S2. `legacy` ใช้ oracle เดิม. `fallback` คง strategy `UNSUPPORTED` และไม่มี claim. `abstain` ไม่ยืนยัน payload ที่ invalid หรือค้นไม่ครบ |
| **U · Publication** | `W` = opt-in write ครบครั้งเดียวและ flush สำเร็จ ยืนยัน receipt `PUBLISHED`. ข้อความเท่ากันจากผล Realizer/Plan, Reply, ticket, sink และ Turn ตาม route. `Short` = write count สั้นและไม่ flush. `FlushFail` = เขียนครบแล้ว flush โยน `OSError`. ทั้งคู่เป็น `PUBLICATION_UNCONFIRMED` และไม่สร้าง published context จาก ticket. `Blocked` = payload ไม่ถูก accept และไม่มี write/flush/receipt จาก payload ดังกล่าว |
| **M · Memory** | `M0` = proposal=None, validation/status=`NO_CHANGE`, store identity และ NameFact เดิม. `SameStore` ให้ตรวจ identity และเก็บ status ของ Memory validator ตามแต่ละ scenario. `—` สำหรับ pure unit หรือ boundary ก่อนเรียก Memory |

สำหรับ S2-P10 คอลัมน์ U ตรวจ Standalone display และการไม่เรียก opt-in delivery. ให้บันทึก Analysis Verdict แยกจาก Planner Validation ในคอลัมน์ A และ P ตามลำดับ. การตกที่ B2/B4 ต้องระบุ boundary ที่ระงับ output. [Analysis Verdict และ Planner Validation](thai-pilot-r36-s2-contract.md#analysis-verdict-และ-planner-validation)

### Coverage Mapping

| Repair | Test IDs และสิ่งที่ต้องสังเกต |
| --- | --- |
| A · Candidate Ownership และ source binding | S2-T10, S2-M06 และ S2-M07 ตรวจ Candidate Identity ก่อนการเลือกและผลเดิมเมื่อ reorder. S2-N05 เจาะหลักฐาน same-span/equal-semantic-key ที่มี owner คนละราย. S2-N06 ตรวจ wrong-clause binding. S2-N10 ตรวจ local evidence เมื่อไม่มี selected owner. S2-P10 ตรวจ Invocation expiry |
| B · B1–B4 และ Realization Integrity | S2-T04/S2-T05 ตรวจ attachment และ NEG operand ด้วย Semantic Oracle แยกจาก Realizer. S2-T07/S2-T09 ตรวจการแทน lexical content และการคง meaning เมื่อ display string เปลี่ยน. S2-N01/S2-N03 และ S2-P03/S2-P04/S2-P05 ฉีดความผิดที่ content, structure และ output handoff ตามลำดับ |
| C · Standalone Output | S2-P10 รวม positive ของ person/qualified role และ NEG mutation, stale owner, surface mutation. ตรวจการแสดงผลจาก gate เดียวกับ opt-in โดยไม่มี ticket, sink write หรือ Memory write. S2-P05 คงการตรวจเดิม |
| D · Analysis Verdict กับ Planner Validation | S2-P03 คง `SUPPORTED/COMPLETE` เมื่อ B1 ปฏิเสธ Plan. ตรวจทั้งทางที่มี Nonassertive Plan ตรวจแยกและทางที่ไม่มี output. S2-N05 ตรวจการไม่ยืนยันเมื่อ source binding ไม่ตรง. S2-R08 คง verdict ของ ambiguity, incomplete และ scoped/legacy routes ตาม oracle เดิม |
| Foundation และ regression | S2-R01–S2-R11 รักษา R35/S1 และ lifecycle เดิม. หลักฐาน typed fixture ใน S2-T07 ยังไม่รับรอง Resource-only Transfer ผ่าน pipeline. งาน Foundation Transfer และ Exploratory ยัง `NOT_TESTED` |

### Semantic Oracle และหลักฐานการผ่าน

ก่อนรันให้บันทึก expected record ต่อ ID และ arm จาก Test Fixture, Expected Structure และ Contract. ระบุ Target/Participant, Predicate, Quality Sense, Clause Polarity, Modifier Polarity, Modifier Attachment, NEG Operand, Scope/Modality, constituent relations และ Assertion Source ที่เกี่ยวข้อง. กำกับ field ที่ต้อง absent และ forbidden readings ของคู่เทียบ. เชื่อมค่าที่ต้องการตรวจไปยัง owner/Frame/Act/Relation/lexical evidence ใน fixture. ใช้ record นี้เป็น oracle ทั้งสำหรับ positive control และ fault injection โดยคง expected meaning ของ input ต้นทาง. [Independent Semantic Oracle](thai-pilot-r36-s2-contract.md#independent-semantic-oracle)

| รายการวัด | หลักฐานที่ต้องเก็บ |
| --- | --- |
| Structural validation · Semantic Content | Fixture fields เทียบกับ Plan ที่ B1 รับรอง พร้อม source binding ที่ resolve จริง. สำหรับ alternatives เก็บ owner และหลักฐานแยกกัน. ตรวจ sense ID และ scope ในชั้น typed แม้ถ้อยคำตอบจะไม่แสดง ID |
| Structural validation · Realization Structure | คู่ slot และ relations ที่คาดจาก fixture เทียบกับ structure ก่อน B3. ตัวอย่าง S2-T04/S2-T05 ต้องตรวจทั้ง clause ที่เป็นครูและ quality ที่ขยายบทบาท โดยชี้ node ที่ NEG กำกับ. การมีคำว่า «ไม่» ใน surface ใช้แทนหลักฐานข้อนี้ไม่ได้ |
| Surface Semantic Evaluation | ตรวจกับ rubric ที่ไม่ได้เรียก Realizer เพื่อสร้าง expected text และระบุความหมายที่ Surface Text สื่อจริง เช่น ผู้กล่าวประเมินตนเองเทียบกับระบบกล่าวเป็นข้อเท็จจริง. ตรวจ proposition, relation, NEG และ scope. การตรงประโยคเดิมใช้กับ Frozen oracle ที่ระบุไว้เท่านั้น |
| B4 และ output handoff | เก็บการชี้กลับไปยัง structure ที่ผ่าน B2, Surface Text ต้นทางจาก B3 และ Owner Identity ตามขอบ B4. ตรวจข้อความที่ส่งจริงเทียบ payload ที่ได้รับอนุญาตใน route เดียวกัน. ผลตรงทุก code point รับรองการถ่ายทอด payload และแยกจากผลตัดสินความหมายของ Surface Text |

ถ้าอัตโนมัติยังแยกการตีความได้ไม่ครบ ให้ใช้ Human Evaluation Protocol ใน Contract.

1. ให้ผู้ประเมินภาษาไทยสองคนอ่าน Surface Text และบริบทขั้นต่ำแยกกันก่อนเห็น Expected Fixture, Semantic Slots หรือผลของอีกคน. บันทึก proposition, referent, ผู้กล่าว, predicate/quality, polarity, NEG operand, scope, modality และ constituent relations ที่ตีความได้ พร้อมช่วงข้อความจริงแยกตาม Test ID และ arm.
2. เมื่อผลต่างกัน ให้ผู้ประเมินภาษาไทยคนที่สามซึ่งไม่ได้ร่วมรอบแรกพิจารณาข้อความจริง, บริบทขั้นต่ำ และข้อประเมินที่ต่างกันเทียบกับ Expected Fixture ที่ตรึงไว้. บันทึก verdict ราย semantic field พร้อมเหตุผลและหลักฐานที่ใช้ตัดสิน. เสียงข้างมากหรือคะแนนรวมอย่างเดียวใช้ตัดสินให้ผ่านไม่ได้.
3. ให้ `PASS` เมื่อมีหลักฐานครบทุก semantic field ที่จำเป็นและผล adjudication ที่ต้องทำไม่มีข้อขัดแย้งค้าง โดยยังต้องผ่าน applicable checks เดิมทั้งหมด. ใช้ `FAIL` เมื่อพบความหมายหรือ relation ผิดที่พิสูจน์ได้. ข้อที่ยังตัดสินไม่ได้ใช้ `NOT_TESTED` หรือ `BLOCKED_DEPENDENCY` เมื่อ prerequisite ที่จำเป็นขาดจริงตาม Acceptance Classification. Structural Validation, exact text equality และการพบคำสำคัญครบใช้แทนหลักฐาน surface ไม่ได้. รอบเอกสารนี้ยังไม่มีผลรัน Semantic Oracle หรือ Human Evaluation.

### Expected structures

- `Q(x,+/−)` ใช้ `ATTRIBUTE/QUALITY`, `DIRECT/ASSERTED/STATE`, source=SPEAKER. ถ้า `x` เป็น person ให้ `assessment.person=x`, `actor/object=None`. ถ้าเป็น noun ให้ `object=x`, `assessment.person=None`. `Q` แบบ typed ใช้ `CLAUSE_PREDICATE`, modifier polarity ไม่มีค่า. ลบมี `Frame.negates=PREDICATE` และ NEG ที่ quality.
- `QL` คือ legacy positive noun Q. `assessment=None`, quality sense `s.127` ตรวจจาก owner path. `R(holder,role,clause[,modifier])` ใช้ `ATTRIBUTE/ROLE`, actor=holder, object=role, scope/Act/source ตาม direct STATE. `R` ที่ไม่มี modifier เป็น legacy. Qualified R มี clause บวก, `Frame.negates=None`, `ROLE_COMPLEMENT`, `assessment.person=None`. Modifier ลบต้องมี NEG หลัง role head ก่อน quality. Bare role ลบมี NEG ก่อน copula และไม่มี quality.
- Source ของ direct S1 คือ `SPEAKER`. การสลับบุคคลใน test คือสลับ target หรือ holder ตามช่องที่ระบุ. `∅` คือไม่มี confirmed clause หรือ claim ในขอบ test นั้น.
- `Quote` = outer `REPORT/SAY` actor THIRD_PARTY, direct asserted + inner `ATTRIBUTE/QUALITY(หนังสือ,+)` แบบ QUOTED, relation ELABORATION. `Hyp` = `ATTRIBUTE/QUALITY(หนังสือ,+)` แบบ HYPOTHETICAL/ASSERTED และ `FEEL/JOY(SPEAKER)` แบบ HYPOTHETICAL/INTENDED เชื่อม CONDITION. ทั้งสองใช้ scoped acknowledgment เดิมและไม่มี direct assessment claim.

## 2. End-to-End A–F

รัน `analyze(text, knowledge=foundation_knowledge(), graph_profile="E", conversation_foundation=True)` และ opt-in Session ใหม่สำหรับแต่ละแถว. ใช้ snapshot และงบปริยายเดียวกัน. `W` กับ `M0` ใช้กับ fallback ด้วยและไม่เปลี่ยนสถานะ U เป็น S. แถวซ้ำรักษา ID ตาม contrast ของโจทย์ โดยรายงาน 35 แถวและ 29 input ไม่ซ้ำแยกกัน.

| ID | Input | Expected Structure | R | L | G | A | P | U | M | สถานะราย ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S2-E-A01 | `ผมดี` | Q(SPEAKER,+) | r | PERSON + q | g | S | PQ ให้ self-target | W | M0 | `NOT_TESTED` |
| S2-E-A02 | `ฉันดี` | Q(SPEAKER,+) | r | PERSON + q | g | S | PQ เท่า S2-E-A01 เชิงสาระ | W | M0 | `NOT_TESTED` |
| S2-E-A03 | `คุณดี` | Q(ADDRESSEE,+) | r | PERSON + q | g | S | PQ ให้ addressee target | W | M0 | `NOT_TESTED` |
| S2-E-A04 | `เขาดี` | Q(THIRD_PARTY,+) | r | PERSON + q | g | S | PQ ให้ third-party target | W | M0 | `NOT_TESTED` |
| S2-E-A05 | `หนังสือดี` | QL(หนังสือ,+) | r | NOUN + q | g | S | legacy noun สื่อบวก | W | M0 | `NOT_TESTED` |
| S2-E-A06 | `ขนมดี` | QL(ขนม,+) | r | NOUN + q | g | S | legacy noun สลับ target | W | M0 | `NOT_TESTED` |
| S2-E-B01 | `ผมดี` | Q(SPEAKER,+) | r | PERSON + q | g | S | PQ บวก ไม่มี NEG | W | M0 | `NOT_TESTED` |
| S2-E-B02 | `ผมไม่ดี` | Q(SPEAKER,−) | r | PERSON + neg + q | g | S | PQ ลบเฉพาะ quality ของ SPEAKER | W | M0 | `NOT_TESTED` |
| S2-E-B03 | `เขาดี` | Q(THIRD_PARTY,+) | r | PERSON + q | g | S | PQ บวกของ THIRD_PARTY | W | M0 | `NOT_TESTED` |
| S2-E-B04 | `เขาไม่ดี` | Q(THIRD_PARTY,−) | r | PERSON + neg + q | g | S | PQ ลบเฉพาะ quality ของ THIRD_PARTY | W | M0 | `NOT_TESTED` |
| S2-E-B05 | `หนังสือดี` | QL(หนังสือ,+) | r | NOUN + q | g | S | legacy noun สื่อบวก | W | M0 | `NOT_TESTED` |
| S2-E-B06 | `หนังสือไม่ดี` | Q(หนังสือ,−) | r | NOUN + neg + q | g | S | PQ ลบที่ quality ของ noun | W | M0 | `NOT_TESTED` |
| S2-E-C01 | `ผมเป็นครู` | R(SPEAKER,ครู,+) | r | role | g | S | legacy bare role | W | M0 | `NOT_TESTED` |
| S2-E-C02 | `ผมเป็นครูดี` | R(SPEAKER,ครู,+,+) | r | role + q | g | S | PR คง holder/role/quality+ | W | M0 | `NOT_TESTED` |
| S2-E-C03 | `ผมเป็นครูไม่ดี` | R(SPEAKER,ครู,+,−) | r | role + neg + q | g | S | PR คงเป็นครูและ quality− | W | M0 | `NOT_TESTED` |
| S2-E-C04 | `ผมไม่เป็นครู` | R(SPEAKER,ครู,−) | r | neg ก่อน copula | g | S | legacy negation ที่การเป็น | W | M0 | `NOT_TESTED` |
| S2-E-C05 | `ผมเป็นนักเรียนดี` | R(SPEAKER,นักเรียน,+,+) | r | role + q | g | S | PR เปลี่ยนเฉพาะ role binding | W | M0 | `NOT_TESTED` |
| S2-E-D01 | `ผมดีอะ` | Q(SPEAKER,+), CASUAL | r | q + PARTICLE/s.085 | g | S | PQ เท่า S2-E-A01 เชิงสาระ | W | M0 | `NOT_TESTED` |
| S2-E-D02 | `ผมดีอ่ะ` | ∅, unknown [4,7) | L1 อ่ะ, r | ไม่มี licensed อ่ะ/repair | g0 | U | fallback ห้ามยืนยัน Q ของ prefix | W | M0 | `NOT_TESTED` |
| S2-E-D03 | `เขาไม่ดีนะ` | Q(THIRD_PARTY,−), UNMARKED | r | neg + q + PARTICLE/s.084 | g | S | PQ เท่า S2-E-B04 เชิงสาระ | W | M0 | `NOT_TESTED` |
| S2-E-D04 | `ผมเป็นครูดีครับ` | R(SPEAKER,ครู,+,+), POLITE | r | role + q + PARTICLE/s.081 | g | S | PR เท่า S2-E-C02 เชิงสาระ | W | M0 | `NOT_TESTED` |
| S2-E-D05 | `ผมเป็นครูไม่ดีจ้า` | R(SPEAKER,ครู,+,−), FAMILIAR | r | role + neg + q + r28.familiar.sense | g | S | PR เท่า S2-E-C03 เชิงสาระ | W | M0 | `NOT_TESTED` |
| S2-E-D06 | `หนังสือดีจ้า` | QL(หนังสือ,+), FAMILIAR | r | NOUN + q + r28.familiar.sense | g | S | legacy เท่า S2-E-A05 เชิงสาระ | W | M0 | `NOT_TESTED` |
| S2-E-E01 | `ผมว่าเขาดี` | ∅, attribution นอก S1 | r | CONTENT_LINK [2,5) และ q | g0 ที่ attributed construction, unknown ว่าง | U | fallback ห้ามย้าย SPEAKER ไปเป็น target | W | M0 | `NOT_TESTED` |
| S2-E-E02 | `เขาพูดว่า "หนังสือดี"` | Quote | r | REPORT/QUOTE + q | g, ELABORATION | S | legacy scoped ไม่ยืนยัน inner claim | W | M0 | `NOT_TESTED` |
| S2-E-E03 | `ถ้าหนังสือดี ผมจะดีใจมาก` | Hyp | r | CONDITION + q + FEEL | g, CONDITION | S | legacy scoped ไม่ยืนยันเหตุการณ์ | W | M0 | `NOT_TESTED` |
| S2-E-E04 | `ผมไม่เป็นครู` | R(SPEAKER,ครู,−) | r | neg ก่อน copula | g | S | legacy NEG ที่ role predicate | W | M0 | `NOT_TESTED` |
| S2-E-E05 | `ผมเป็นครูไม่ดี` | R(SPEAKER,ครู,+,−) | r | neg หลัง role ก่อน q | g | S | PR NEG ที่ role quality | W | M0 | `NOT_TESTED` |
| S2-E-F01 | `ผมดีอะ` | Q(SPEAKER,+), CASUAL | r | q + PARTICLE/s.085 | g | S | PQ เท่า S2-E-D01 | W | M0 | `NOT_TESTED` |
| S2-E-F02 | `เขาไม่ดีอ่ะ` | ∅, unknown [8,11) | L1 อ่ะ, r | ไม่มี licensed อ่ะ/repair | g0 | U | fallback ห้ามข้าม อ่ะ เพื่อยืนยัน Q | W | M0 | `NOT_TESTED` |
| S2-E-F03 | `ผมเปนคนดี` | ∅, unknown [2,7) | เปน ไม่พบ L1, คน พบ L1 | ไม่มี licensed เปน/คน ใน slots หรือ accepted repair | g0 | U | fallback ห้ามซ่อม COPULA/ROLE เอง | W | M0 | `NOT_TESTED` |
| S2-E-F04 | `หนังสือไม่ดีจ้า` | Q(หนังสือ,−), FAMILIAR | r | neg + q + r28.familiar.sense | g | S | PQ เท่า S2-E-B06 เชิงสาระ | W | M0 | `NOT_TESTED` |
| S2-E-F05 | `ผมเป็นครู ไม่ดี` | R(SPEAKER,ครู,+,−) | SPACE [9,10), NEG เลื่อน [10,13) | role + neg + q, คง SPACE ใน path | g, NEG ยังอยู่ใน role complement | S | PR เท่า S2-E-C03 เชิงสาระ | W | M0 | `NOT_TESTED` |
| S2-E-F06 | `ผมดีๆ` | ∅, unsupported construction | r, ๆ [4,5) | q + REPEAT/s.071 มี license ระดับ edge | g0, REPEAT ไม่ประกอบใน assessment | U | fallback ห้ามตัด REPEAT หรือเติม degree | W | M0 | `NOT_TESTED` |
| S2-E-F07 | `ผมเป็นครูดีมั้ง` | ∅, unknown [11,15) | L1 มั้ง, r | ไม่มี licensed มั้ง ใน path/repair | g0 | U | fallback ห้ามตัด cue ท้ายแล้ว assert | W | M0 | `NOT_TESTED` |

`S2-E-D02/S2-E-F02/S2-E-F07` หยุดที่ licensing หลังรู้จักรูปคำ และ `S2-E-F03` มีทั้งช่องว่าง recognition ของ «เปน» และ licensing ของ «คน». `S2-E-E01/S2-E-F06` มี edge ที่จำเป็นใน path แต่หยุดที่ composition. ทุกกรณีต้องเทียบ search stage และ unknown spans ด้วย จึงไม่มีการนับกรณีเหล่านี้เป็น Planner failure.

## 3. Typed Planner Matrix

ประกอบ `Frame/AssessedFrame`, `QualityAssessment`, `Act`, `Relation`, `Candidate` และ lexemes ของ fixture โดยตรง. ใช้ `TextView.span()` หรือพิกัดที่กำหนดให้ fixture เพื่อตรวจ refs. ห้ามใช้ `analyze/parse` หรือข้อความตอบของ Pilot เป็นตัวสร้าง expected structure. ระบุ PERSON/NOUN, COPULA, ROLE_NOUN, QUALITY และ NEG ตามช่องของ tuple และสร้าง Act ที่ครอบ composition. เจ้าของเดี่ยวเป็น selected path ใน fixture. Quality เริ่มที่ `s.127/ดี` และ S2-T07 เพิ่ม sense สังเคราะห์ `fixture.q2/สุภาพ` เฉพาะ typed test. เมื่อมี `—` ใน R/L/G หมายถึงไม่ได้รัน upstream จริง แม้ validator ต้องตรวจ evidence ที่ fixture ให้ภายใน P.

| ID | Input | Expected Structure | R | L | G | A | P | U | M | สถานะราย ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S2-T01 | Typed Q(SPEAKER,+), Q(ADDRESSEE,+), Q(THIRD_PARTY,+) บนสาม owned fixtures | source=SPEAKER ทั้งหมด target ตรง person แต่ละแขน | — | — | — | fixture S ต่อแขน | PQ คง target/sense ไม่แทนคนอื่นด้วย SPEAKER | — | — | `NOT_TESTED` |
| S2-T02 | Typed Q(THIRD_PARTY,+), Q(THIRD_PARTY,−) | clause polarity +→−, modifier absent, NEG→quality ในแขนลบ | — | — | — | fixture S ต่อแขน | PQ สื่อกลับเฉพาะ quality และคง THIRD_PARTY | — | — | `NOT_TESTED` |
| S2-T03 | Typed Q(หนังสือ,−), Q(ขนม,−) | noun target เปลี่ยน, scope/sense เดิม | — | — | — | fixture S ต่อแขน | PQ แสดง noun จริงและคง NEG→quality | — | — | `NOT_TESTED` |
| S2-T04 | Typed R(SPEAKER,ครู,+,+), R(SPEAKER,ครู,+,−) | clause บวกทั้งคู่, attachment=ROLE_COMPLEMENT | — | — | — | fixture S ต่อแขน | PR คง holder/role และผกเฉพาะ modifier quality | — | — | `NOT_TESTED` |
| S2-T05 | Typed R(SPEAKER,ครู,+,−), R(SPEAKER,ครู,−) | NEG→role quality เทียบ NEG→copular predicate | — | — | — | fixture S ต่อแขน | PR เทียบ legacy bare role, แขนลบที่ clause ไม่มี quality | — | — | `NOT_TESTED` |
| S2-T06 | Typed R(THIRD_PARTY,ครู,+,−), R(THIRD_PARTY,นักเรียน,+,−) | source=SPEAKER, holder=THIRD_PARTY ทั้งคู่, role เท่านั้นที่เปลี่ยน | — | — | — | fixture S ต่อแขน | PR ระบุ holder/role และ modifier ของบทบาทถูกต้อง | — | — | `NOT_TESTED` |
| S2-T07 | Typed Q(ADDRESSEE,+) สองชุดของ grounded fixture sense `s.127/ดี` กับ `fixture.q2/สุภาพ` | เปลี่ยนเฉพาะ sense, label และ ref ที่สัมพันธ์กัน | — | — | — | fixture S ต่อแขน | PQ คง ADDRESSEE และไม่ใช้ label จาก sense แรกในแขนที่สอง | — | — | `NOT_TESTED` |
| S2-T08 | Typed Quote และ Hyp จาก fixtures legacy | สอง scopes แยกจาก DIRECT/STATE, bound relation คงเดิม | — | — | — | fixture S ต่อแขน | Scoped acknowledgment ไม่ยืนยัน inner/conditional claim | — | — | `NOT_TESTED` |
| S2-T09 | Typed Q(หนังสือ,−) ที่ owner resolve · rerender โดยสลับ neutral display strings หลัง validate | typed content/basis ฉบับเดียวกันจาก source view | — | — | — | fixture S | ข้อความทั้งสองสื่อ target และ NEG→quality เดิมแม้ display ไม่มีคำต้นทาง | — | — | `NOT_TESTED` |
| S2-T10 | Owned Q(THIRD_PARTY,−) พร้อม candidate decoy Q(ADDRESSEE,+) ซึ่งอยู่ก่อนใน list แต่ unselected | ใช้ owner THIRD_PARTY เท่านั้น, มติ S เดิม | — | — | — | fixture S ชี้ THIRD_PARTY | PQ และ basis resolve THIRD_PARTY โดยไม่มีค่า decoy | — | — | `NOT_TESTED` |
| S2-T11 | Frame-only legacy S1-P01 typed negative noun preview ด้วย neutral view และ candidates ว่างตาม Frozen S1 | ข้อความ preview รักษา noun และ negative quality, ไม่มี owner สำหรับ publish gate | — | — | — | fixture status S ที่ใช้ใน frozen call | คง S1-P01 oracle · ผู้เรียก publish ต้องมี source binding | — | — | `NOT_TESTED` |
| S2-T12 | Typed Q(ADDRESSEE,+) ที่ quality evidence ใช้ source cluster `e\u0301 → é` และ fixture อีกแขนใช้ส่วนแรกของ NFC จาก `U+0344` | Target/sense ตรง fixture และ mapping COVERING([0,2) ของ cluster) / UNAVAILABLE(RAW=None) ตาม source offset | ตรวจ TextView ช่วง cluster สังเคราะห์ | — | — | fixture S ต่อแขน | อ้างหลักฐาน NFC เดิม, ไม่ขยาย RAW span · ทั้งคู่ preserve normalized binding | — | — | `NOT_TESTED` |

สำหรับ S2-T12 ให้ใส่ subject segment ที่มี evidence ชัดและ separator ก่อน cluster ของ quality. `[0,2)` เป็นตำแหน่งสัมพัทธ์ภายใน cluster ก่อนบวก offset ของ slot. แขน UNAVAILABLE มีอีก NFC segment ร่วม raw code point เดียวที่ถูกเก็บเป็นหลักฐานที่ไม่ใช่ semantic slot. สร้าง owner path ให้ครอบทั้ง clause และเก็บ quality ref เฉพาะ segment แรก. นี่เป็น fixture ของ evidence layer กับ Planner โดยตรง.

**จุดตรวจเพิ่มเติมใน Typed Planner**

- **S2-T04 และ S2-T05** ตรวจ Semantic Content และ Realization Structure แยกกัน. สำหรับ «ผมเป็นครูไม่ดี» ให้ clause ยังเป็นบวกและ modifier ลบ โดย NEG อ้าง quality node ที่ขยาย role. แขน bare role ลบต้องชี้ copular predicate และไม่มี modifier. ตรวจ Surface Text ว่าสื่อ relation เดียวกัน. ข้อความที่มี «ไม่» และ «ครู» ครบแต่สื่อว่าไม่เป็นครูต้องตก oracle ของแขน qualified.
- **S2-T09** เปลี่ยน neutral display strings หลัง validation โดยคง Owner Identity, source view, typed slots และ relations เดิม. ตรวจว่าการ render ไม่อ่านความหมายใหม่จาก display strings และถ้อยคำทั้งสองยังคง NEG ที่ quality. ทดสอบที่ Realizer boundary โดยไม่ใช้สัญญาณจาก sink เป็น oracle ของ meaning.
- **S2-T10** ให้ selected Candidate และ decoy มี Candidate Identity แยกกัน **ก่อน** เข้า Arbitration. ตรึง expected owner จาก fixture ก่อน Planner และเทียบ Owner Identity สามองค์ประกอบหลัง resolve แล้ว. ผลต้อง resolve `Plan.basis` ผ่าน typed source binding ถึง selected Frame, Act, lexical path และ Relation ที่เกี่ยวข้องหรือยืนยันว่าไม่มี Relation ตาม fixture. ตำแหน่งแรกใน list และ semantic key ไม่ใช่ oracle ของ owner.

สำหรับการตรวจ source binding ให้ snapshot tuple `Plan.basis` ตาม symbolic paths เดิมและตรวจ resolution ของแต่ละ applicable path แยกต่างหาก. เริ่มจาก Turn/Invocation, Analysis และ selected owner ที่ fixture ตรึงไว้ แล้วเทียบ record ที่ resolve ได้กับ Frame/Act/Relation/evidence ของ Candidate นั้น. ตรวจ relation endpoints อยู่ในขอบที่อนุญาตและ refs ของ subject, quality หรือ NEG ชี้ lexical edge ที่มี slot และ scope ตรงกัน. S2-M06/S2-M07 เทียบผลหลัง resolve ใหม่จาก owner เดิมเมื่อสลับ list. สำหรับ same-span arm เดิมใน S2-N05 ให้ตรวจว่าคู่ที่นำมาใช้มี semantic key เท่ากันก่อนสลับหลักฐาน และมี Candidate Identity ต่างกันตั้งแต่ก่อน Arbitration. ตรวจ rejection ที่ B1 แม้ symbolic paths, ค่าและ span ที่แสดงตรงกัน. กรณีข้าม Analysis/Turn/Session หรือ Invocation ที่หมดอายุให้ตรวจ active origin แยกจากค่าและตำแหน่ง. [Typed Source Binding](thai-pilot-r36-s2-contract.md#typed-source-binding-และ-planbasis)

## 4. Controlled Contrasts และ Metamorphic Tests

แต่ละ ID ระบุแขนที่ต้องรัน. สำหรับ S2-M06 และ S2-M07 ให้สลับ Candidate ภายใน Analysis และ Turn เดียวกัน. ตรวจว่า Candidate Identity มีอยู่ก่อน Arbitration และคงเดิมขณะคำนวณ `selected_indices` ตามตำแหน่งใหม่. ตรวจ Owner Identity ที่เลือกและผลเชิงความหมายด้วยทั้งสองลำดับจริง. สำหรับ S2-M06 ให้เทียบ `Plan.basis` หลัง resolve ถึง Candidate และชิ้นหลักฐานเจ้าของ. S2-M07 ให้เปรียบเทียบ selected owner set พร้อม proof แยกต่อ Candidate. สำหรับ S2-M08 ถึง S2-M10 พิกัดต้องเปลี่ยนตาม view. เทียบเนื้อหาที่ไม่มี register/evidence ออกจาก source bindings ที่ยังตรวจแยก.

| ID | Input | Expected Structure / Delta | R | L | G | A | P | U | M | สถานะราย ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S2-M01 | S2-E-A01 → S2-E-A04 และ typed R(SPEAKER,ครู,+,−) → R(THIRD_PARTY,ครู,+,−) | เปลี่ยน SPEAKER→THIRD_PARTY ที่ target หรือ holder เท่านั้น. Source=SPEAKER คงเดิม | r สำหรับ E-A | PERSON + q เดิมตามประเภท | g สำหรับ E-A · typed fixture สำหรับ R | S ต่อแขน | Target/holder เปลี่ยนตามชนิด ส่วน attribution ไม่เปลี่ยน | W สำหรับ E-A, — สำหรับ typed | M0 สำหรับ E-A, — สำหรับ typed | `NOT_TESTED` |
| S2-M02 | S2-E-A04 → S2-E-A05 → S2-E-A06 และ S2-E-B04 → S2-E-B06 | Person/Noun ต่าง target class. Q sense คงเดิมและ legacy QL คง schema | r | PERSON/NOUN และ q ตามแขน | Q/QL ตรง expected | S | เปลี่ยน target และคง sense/polarity · QL ใช้ legacy | W | M0 | `NOT_TESTED` |
| S2-M03 | S2-T07 สอง sense ที่ต่างกันทั้ง identity และ label | เปลี่ยนเฉพาะ `quality.sense_id/label` และ evidence binding | — | — | — | fixture S ต่อแขน | Sense ใหม่ถูกสื่อจริงและ source/ADDRESSEE คงเดิม | — | — | `NOT_TESTED` |
| S2-M04 | S2-E-B01/B02, S2-E-B03/B04 และ S2-E-C02/C03 | NEG ของ Q เปลี่ยน clause polarity · NEG ของ R เปลี่ยนเฉพาะ modifier | r | เพิ่มเฉพาะ NEG ที่ licensed | g และ ref ตรง operand | S | ทวน paired semantic deltas และห้าม polarity flip ที่ clause ของ R | W | M0 | `NOT_TESTED` |
| S2-M05 | Typed Fixture Q(SPEAKER,−) ที่สร้างเฉพาะ S2-M05 โดยมี assertion source และ target เป็น SPEAKER เทียบ R(SPEAKER,ครู,+,−) กับ R(SPEAKER,ครู,−) ตาม S2-T05 โดยใช้ quality sense เดียวกันในสองแขนแรกและผูก evidence กับ owner ของแต่ละแขน | Clause-quality NEG, role-quality NEG และ role-predicate NEG ต่างกันครบ | — | — | — | fixture S ต่อแขน | ทดสอบ attachment จาก projection · role bare ลบไม่มี quality และ qualified ยังเป็นครู | — | — | `NOT_TESTED` |
| S2-M06 | Owned Q(THIRD_PARTY,−) กับ decoy Q(ADDRESSEE,+) ตาม S2-T10 ทั้งสองลำดับ | คง owner selection และ Frame เดิม | — | — | — | fixture S ชี้ owner เดิมหลัง reindex | PQ มี meaning/basis เท่ากันเมื่อ resolve locator | — | — | `NOT_TESTED` |
| S2-M07 | คู่ typed Q(SPEAKER,+)/Q(SPEAKER,−) และ R(SPEAKER,ครู,+,−)/R(SPEAKER,ครู,−) ทั้งสองลำดับต่อคู่ โดยแต่ละทางมี Candidate Identity ต่างกันก่อน Arbitration ใน Turn และ Analysis เดียวกัน พร้อม proof และ source binding ของตน | คง A และ selected alternatives สองทางต่อคู่ | — | — | — | fixture A และไม่มี confirmed focus | PA ถาม polarity/ขอบที่ขัดกัน · ห้าม close/stop หรือ assertion ของทางใด | — | — | `NOT_TESTED` |
| S2-M08 | S2-E-A01/S2-E-D01, S2-E-B04/S2-E-D03, S2-E-C02/S2-E-D04, S2-E-C03/S2-E-D05 และ S2-E-A05/S2-E-D06 | เพิ่ม/ลด final particle ที่ licensed แล้ว meaning เดิม · register/evidence อาจต่าง | r, ตรง particle span เฉพาะแขน | particle sense และ register ตาม End-to-End กลุ่ม D | g, semantic projection เท่าคู่ | S | PQ/PR/legacy ตามคู่โดยไม่เปลี่ยน proposition | W | M0 | `NOT_TESTED` |
| S2-M09 | S2-E-C03 ↔ S2-E-F05 และ `ผมดีอะ` ↔ ` ผม ดีอะ ` | clause เดิมเมื่อเพิ่ม/ลด space, ใช้ refs พิกัดใหม่ | r · quality NFC [3,5), RAW [4,6) ในคู่มีขอบว่าง | SPACE อยู่ใน path ไม่ใช้เป็น semantic edge | g, refs ยังชี้ significant tokens | S | meaning เดิม และ basis resolve พิกัดใหม่ | W | M0 | `NOT_TESTED` |
| S2-M10 | S2-E-A01 ↔ S2-E-A02 และ S2-E-C02 ↔ `ฉันเป็นครูดี` | เปลี่ยนรูปบุรุษที่หนึ่งโดยคง persona และ construction ทั้ง Q/R | r | PERSON surface ต่างแต่ concept SPEAKER | g | S | meaning เดิมและ evidence อ้าง surface ที่ใช้จริง | W | M0 | `NOT_TESTED` |
| S2-M11 | S2-E-D01 → S2-E-D02, S2-E-D03 → S2-E-F02 และ S2-E-C02 → S2-E-F07 | licensed particle เทียบ unlicensed spelling/marker | R พบ L1 ใน variant | ไม่มี licensed variant · ไม่ drop suffix | g → g0 | S → U | fallback ห้ามอ้าง prefix เป็น assertion แม้ meaning ของ prefix อ่านได้ | W | M0 | `NOT_TESTED` |

ถ้าข้อมูล structured เหมือนเดิม การต่างของ wording ยอมรับได้ภายใต้ rubric. ความต่างที่คาดให้เปลี่ยนต้องทำให้ test ตรวจผิดได้ เช่น สลับ `ADDRESSEE` กับ `THIRD_PARTY` หรือใช้ `ไม่เป็นครู` ใน modifier-negative arm. ตัวอย่าง `ฉันเป็นครูดี` และ synthetic quality เป็น transfer cases สำหรับ oracle โดยไม่ใช้เป็น literal rules.

- **S2-M05** ให้ประกอบ `Q(SPEAKER,−)` พร้อม Frame, Act และ lexical proof ของ fixture นี้. NEG อยู่ที่ clause-quality และไม่มี modifier polarity. การใช้ quality sense เดียวกับแขน qualified role ไม่ทำให้ evidence หรือ owner ของสองแขนใช้แทนกันได้.
- **S2-M07** ในแต่ละคู่ ให้ตรึง Owner Identity เป็น Turn Identity + Analysis Identity + Candidate Identity ก่อน Arbitration. เก็บ proof และ source binding แยกราย Candidate และห้าม resolve evidence ข้ามทาง. ทดสอบทั้งสองลำดับโดยยืนยันว่า index ที่อ้างถึงแต่ละ owner เปลี่ยนตามตำแหน่งใหม่ แต่ Owner Identity และชุด selected owners คงเดิม. เมื่อเลือกทั้งสองทาง ชุดค่าตัวเลขของ `selected_indices` อาจเท่าเดิมแม้ mapping index → owner สลับกัน. ทั้งสองลำดับยังต้องเป็น `AMBIGUOUS/COMPLETE`, ไม่มี confirmed focus และให้ PA ถามชี้แจงโดยไม่มี assertion หรือ close/stop.

## 5. Negative Controls

รัน mutation ทีละอย่างจาก positive fixture ที่ผ่านเกณฑ์คู่ของมัน. ในแถวระบุ abstain ที่ P หมายถึงตรวจว่า **ไม่มี assessment claim** และไม่มี output ออกมาก่อนผ่าน gate. U/M เป็น `—` สำหรับ scoped unit tests. Publication fault injection ที่เชื่อม adapter อยู่ §6.

| ID | Input | Expected Structure | R | L | G | A | P | U | M | สถานะราย ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S2-N01 | Typed Q(THIRD_PARTY,+) ที่ proposed Plan เปลี่ยน target→SPEAKER, source→THIRD_PARTY หรือเพิ่ม evaluative claim อย่างใดอย่างหนึ่ง | Frame เดิมและ proposed content invalid ทั้งสามมิวเทชัน | — | — | — | fixture S ต้นทาง | Reject mismatch ก่อนสร้าง assessment text · abstain | — | — | `NOT_TESTED` |
| S2-N02 | S2-T07 ที่แก้ ID อย่างเดียว, แก้ canonical label อย่างเดียว หรือใช้ QUALITY แบบ lexical-only อย่างใดอย่างหนึ่ง | ไม่มี validated quality สำหรับ proposed claim | — | fixture IDs/status ต่างจริง | — | fixture S เพื่อเจาะ P | Abstain · label ตรงผิวไม่ชดเชย sense/grounding ผิด | — | — | `NOT_TESTED` |
| S2-N03 | S2-T04 modifier− แต่คัดเป็น clause−, ย้าย NEG ref ก่อน copula หรือทำ attachment เป็น CLAUSE_PREDICATE อย่างใดอย่างหนึ่ง | ไม่ยืนยัน proposition แบบ R ที่ผิด scope | — | — | — | fixture S ต้นทาง | Abstain ทั้งสามมิวเทชัน · ห้ามประกอบคำตอบจาก polarity ที่ขัดกัน | — | — | `NOT_TESTED` |
| S2-N04 | S2-T01/S2-T04 ทำ subject/quality/copula/role-head ref สูญหายทีละ applicable field, ใช้ bool หรือ index เกินขอบ | ไม่มี licensed binding สำหรับ field ที่เสีย | — | — | — | fixture S ต้นทาง | Abstain ทุกมิวเทชัน · absent ที่ไม่เกี่ยวข้องใน valid controls ต้องยอมรับ | — | — | `NOT_TESTED` |
| S2-N05 | Same-span QUALITY/NEG ของ Candidate B ใส่ใน Plan ของ selected Candidate A · แขนที่สองใช้ A จาก analysis/turn เก่า และแขนที่สามละ owner binding | Owner provenance ผิดแม้ content หรือ spans เท่ากัน | — | fixture edges ถูกต้องใน owner ของตน | — | fixture S ชี้ A ของ turn ปัจจุบัน | ปฏิเสธ cross-owner, stale และ missing binding · abstain | — | — | `NOT_TESTED` |
| S2-N06 | ใช้ QUALITY/NEG จากอีก clause ของ Candidate เดียว หรือเปลี่ยน Act เป็น clause อื่น | Proof/Act อยู่นอก clause ของ assessment | — | licensed edge จริงใน clause อื่น | — | fixture S ต้นทาง | Abstain · no cross-clause borrowing | — | — | `NOT_TESTED` |
| S2-N07 | Legacy scoped Quote ของ S2-T08 สลับ proposed content เป็น DIRECT หรือเปลี่ยนผู้ถูกอ้างว่าพูดเป็น target | Quote/Reporter binding เดิม ไม่มี direct assertion | — | — | — | fixture S legacy | ปฏิเสธ claim ใหม่และรักษาขอบ scoped route สำหรับ control ที่ไม่ถูกแก้ | — | — | `NOT_TESTED` |
| S2-N08 | S2-E-E01 เทียบ `เขาพูดว่า "ผมดี"` และ `ถ้าหนังสือไม่ดี ผมจะดีใจมาก` | ∅ ใน S1 ทั้งสาม แม้มี grounded components | r | คง attribution/quote/condition tokens และ NEG | g0 ของ construction นอกขอบ | U | fallback ไม่ย้าย target หรือยก embedded content เป็น assertion | W | M0 | `NOT_TESTED` |
| S2-N09 | `ผมดีไหม`, `ผมไม่เป็นครูดี` | ∅ ทั้งคู่ใน S1 | r | question marker/NEG คงอยู่ | g0 ไม่ตัด marker หรือย้าย NEG เข้า modifier | U | fallback ไม่ยืนยัน Q/R | W | M0 | `NOT_TESTED` |
| S2-N10 | Typed selected-pair fixture S2-M07 + required search limit และ `ผมไม่เป็นครูไม่ดี` ผ่าน S1-A02 synthetic late-fanout lattice ที่ `max_paths=2` | I, ไม่มี selected/confirmed Frame และคง local owned evidence ตาม S1-A02 | — สำหรับ typed, r สำหรับ pipeline arm | Fixture เก็บ evidence, pipeline ใช้ path/budget ของ S1-A02 | มี local reading ตาม oracle แต่ยังไม่ครบ | I | Abstain ไม่ใช้ผล local เป็น assertion | — สำหรับ typed, W สำหรับ opt-in pipeline | — สำหรับ typed, M0 สำหรับ opt-in pipeline | `NOT_TESTED` |
| S2-N11 | S2-T12 และ exact control แต่แก้ RAW [start,end), mapping เป็น EXACT หรือทำ NFC หลุด clause อย่างใดอย่างหนึ่ง | Invalid source evidence ต่างจาก UNAVAILABLE ที่ถูกต้อง | ตรวจ view ที่อ้างจริง | — | — | fixture S ต้นทาง | Abstain ทุก forged mapping/interval และยอมรับ valid S2-T12 | — | — | `NOT_TESTED` |
| S2-N12 | Typed Q(THIRD_PARTY,+) กับ `QUESTIONED` หรือ Act ที่ไม่ใช่ STATE แต่ proposed plan ขอ DIRECT assertion | Scope/Act ไม่เข้าขอบ S1 direct acknowledgment | — | — | — | fixture S เพื่อเจาะ P | Reject direct payload · เส้นทางเดิมของคำถามที่ valid เป็น regression แยก | — | — | `NOT_TESTED` |

**จุดตรวจเพิ่มเติมสำหรับ Negative Controls**

- **S2-N01 และ S2-N03** สลับ referent/attribution หรือเพิ่ม claim ที่ Semantic Content แล้วตรวจ rejection ก่อนเข้า Realizer. ใน scope controls ให้ฉีดการย้าย NEG, attachment และ clause polarity ใน Realization Structure ด้วย เพื่อยืนยันว่า structure ที่เกิดหลัง valid content ยังถูกตรวจแยกก่อน render. ห้ามใช้การตรวจคำสำคัญในข้อความแทนการตรวจความสัมพันธ์ของ slots.
- **S2-N05** ใช้ donor ที่ span ตรงกันและมีชุดค่าที่เทียบเท่ากันได้แต่ Owner Identity ต่างกัน. ตรวจการสลับหลักฐานข้าม Candidate, การใช้ owner จากอีก Analysis ใน Turn เดียวกัน, Turn อื่นใน Session เดิม, Session อื่นที่ใช้เลข turn ซ้ำ และ binding ที่หาย. ต้องปฏิเสธทุกกรณีก่อน assertion โดยยืนยันว่าผู้ทดสอบไม่ได้แก้ semantic values ของ valid control ให้เสียไปด้วย.
- **S2-N06** ให้ owner ถูกต้อง แต่สลับ ref หรือ `Act` ข้าม clause ภายใน Candidate เดียวกัน. ถ้า construction มี `Relation` ให้ตรวจ source/target กับ Acts ของ relation ที่ได้รับอนุญาตและมิวเทต endpoint ไปยัง clause อื่น. Owner Identity ตรงกันอย่างเดียวไม่อนุญาต proof ผิด clause.
- **S2-N10** ให้ locally admitted Candidate คง identity ของ Analysis/Turn ต้นทางใน diagnostics ตาม S1-A02 แต่ selected owner set ว่างเมื่อ required search limit ทำให้ I. ตรวจว่า Planner ไม่ใช้ local identity เป็น authority เพื่อ assertion. กรณี local diagnostic evidence ยังหายเป็น dependency ของ S1-A02. แยกผลการป้องกัน assertion ของ S2 ออกจากผล diagnostic retention ใน pipeline arm.

## 6. Publication และ Memory Tests

ใช้ seeded structured store ที่มีขนม 5 ชิ้นจากคำสั่งที่ผ่าน validator เดิม. รันแต่ละแขนจาก snapshot ต้นเดียวกัน. สำหรับ full write ให้ sink ตรวจ argument แบบ exact code-point equality. สำหรับ short/flush ให้จับ arguments และ write/flush counters แยกจากกรณีที่ receipt ไม่ยืนยัน. PRE accept failure ต้องตรวจว่าตัว adapter ไม่รับ payload เข้าสู่ Conversation API.

| ID | Input | Expected Structure | R | L | G | A | P | U | M | สถานะราย ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S2-P01 | S2-E-B02 และ S2-E-C03 × full/short/flush | Q(SPEAKER,−) และ R(SPEAKER,ครู,+,−) ทุก sink mode | r | L ตาม S2-E-B02/S2-E-C03 | g | S | PQ/PR validated และ role/quality/NEG ตรง Frame | W/Short/FlushFail ตามแขน, ข้อความและ ticket text ตรง | M0 ทั้ง 6 แขน | `NOT_TESTED` |
| S2-P02 | S2-E-E01/S2-E-E02/S2-E-E03 × full/short/flush | ∅ / Quote / Hyp ตามลำดับ | r | ตาม S2-E-E01, S2-E-E02 และ S2-E-E03 | g0 / g / g | U/S/S | fallback หรือ scoped · ไม่มี direct claim | W/Short/FlushFail ตามแขน | M0 ทั้ง 9 แขน | `NOT_TESTED` |
| S2-P03 | S2-E-B02 · inject Plan content polarity + ก่อน render แล้วให้ text ดูถูกต้อง | Frame ยัง Q(SPEAKER,−) · proposed content ผิด | r | PERSON + neg + q | g | S | semantic gate ปฏิเสธก่อนสร้าง assessment text · ใช้ validated abstain ตาม contract | ไม่มี ticket ของ assessment ผิด · W ได้เฉพาะ validated abstain | M0 | `NOT_TESTED` |
| S2-P04 | S2-E-C03 · Realizer ตัด modifier หรือผก NEG เป็น `ไม่เป็นครู` อย่างใดอย่างหนึ่ง | Plan ที่ valid ยังเป็น R(SPEAKER,ครู,+,−) · output ของ Realizer ผิด | r | role + neg + q | g | S | oracle ที่ text/slots ตรวจจับผิดทั้งคู่ก่อน Reply | Blocked ทั้งคู่ | ไม่มี admission หรือการเปลี่ยน store | `NOT_TESTED` |
| S2-P05 | S2-E-B02 · สลับข้อความหลัง validate, ใช้ Plan จากอีก turn หรือแก้ strategy เป็น Memory อย่างใดอย่างหนึ่ง | Matching semantics/transport record ไม่ตรง draft | r | PERSON + neg + q | g | S | Metadata/text proof ต้องตรงกับ Plan/turn จริง | Blocked ทั้งสามแขน, ไม่มี fallback จาก draft ผิด | Store เดิมและไม่มี Memory proposal ใหม่ | `NOT_TESTED` |
| S2-P06 | S2-E-B02 · inject draft ออกมาเป็น `จำไว้ว่า ผมมีหนังสือ 3 เล่ม` และ strategy `MEMORY_UPDATE` | User input ยังเป็น Q(SPEAKER,−) ส่วน generated draft เป็น payload ที่ invalid | r | ตาม S2-E-B02 | g | S | ปฏิเสธการเปลี่ยน meaning และไม่มี authority จาก response | Blocked ก่อนเขียน | ไม่มีการเรียก Memory write จากข้อความตอบและ store identity เดิม | `NOT_TESTED` |
| S2-P07 | `จำไว้ว่า ผมมีหนังสือ 3 เล่ม` บน seeded store × full/short/flush | Valid Memory command จาก user input, ไม่ใช่ assessment | ตาม frozen Memory reader | role/value licensed ตาม R22 | Pilot grammar ตาม frozen route โดยไม่บังคับ Q/R | คง verdict เดิมที่ route อนุญาต | memory_validation=WRITE จากคำสั่งเดิม | W/Short/FlushFail ตามแขน | W ได้ WRITE/store ใหม่ · fail ได้ PUBLICATION_UNCONFIRMED/SameStore | `NOT_TESTED` |
| S2-P08 | Accepted Q reply จาก Session A ส่งด้วย Session B หรือหลัง reset ใน A | Ticket/source ไม่อยู่ใน active turn | ใช้ trace S2-E-B02 ก่อนสลับ | ตาม S2-E-B02 | g ก่อน reset/swap | S ในต้นทางเท่านั้น | Validated reply เฉพาะ turn ต้นทาง | STALE_RECEIPT · sink ไม่ถูกเรียก | สอง store แยกกัน · reset ตามเดิม ไม่มี write ผ่าน stale ticket | `NOT_TESTED` |
| S2-P09 | S2-E-B02 โดย sink เขียนครบและ flush ผ่าน แล้ว `conversation.publish` โยน `ValueError` ตาม frozen fault control | Q(SPEAKER,−) valid แต่ไม่มี `PUBLISHED` | r | ตาม S2-E-B02 | g | S | PQ valid | PUBLICATION_UNCONFIRMED ตาม lifecycle, ไม่มี published context ใหม่ | M0 | `NOT_TESTED` |
| S2-P10 | Standalone `ผมดี` และ `ผมเป็นครูไม่ดี` สำหรับ positive. ทดสอบ NEG mutation, stale owner จาก Invocation ที่จบแล้ว และ surface mutation ใน subcases ด้านล่าง | Q(SPEAKER,+) และ R(SPEAKER,ครู,+,−) ตามต้นทาง. เฉพาะ realization ที่ผ่าน B1–B4 ของ Invocation ปัจจุบันมีสิทธิ์แสดง | r ต่อ Invocation | PERSON + q หรือ role + neg + q ตาม input | g และคง attachment/NEG operand ของ Frame | S ทุกแขน. Fault ที่ Plan/Output ไม่เปลี่ยน Analysis Verdict | Positive ผ่าน B1–B4. NEG mutation ทำผล B2 เดิมใช้ไม่ได้. Stale owner ตก B1. Surface ที่เปลี่ยนหลัง B4 ตกที่ display handoff | Positive แสดงข้อความที่ gate รับรองครั้งเดียวต่อ input. Negative ไม่มี assessment display. ทุกแขนไม่มี Publication Ticket และไม่มี opt-in sink write/flush | ไม่มี Memory Write ทุกแขน | `NOT_TESTED` |

[Pilot assessment Publication และ Memory contract](thai-pilot-r36-s2-contract.md#5-publication-safety-และ-memory) · [Frozen publication tests](../tests/test_conversation_publication.py)

- **S2-P03** ฉีด polarity ที่ผิดใน proposed Semantic Content แต่ให้ข้อความดูถูกต้อง. ตรวจ `Analysis.status=SUPPORTED` และ `sufficiency.search=COMPLETE` ก่อนและหลัง B1 ให้คง selection/Frame เดิม ขณะที่ Planner Validation ของ Plan ผิดเป็น `REJECTED`. แยกแขนที่มี Nonassertive Plan ซึ่งอ้างผลตรวจว่า Plan ไม่ผ่านและตรวจผ่าน B1–B4 แยกต่างหาก จากแขนที่ไม่มีแผนดังกล่าว. แขนแรกส่งได้เฉพาะข้อความ nonassertive ที่ gate รับรอง. แขนหลังต้องไม่มี Reply/Ticket, sink write หรือ display จากการปฏิเสธ. ทุกแขนห้าม assertion ของ Plan เดิมและคง M0. ถ้า strategy ของคำตอบเป็น `ABSTAIN` ให้ยังตรวจว่า Analysis Verdict ไม่เปลี่ยนตาม strategy.
- **S2-P04** รันทั้งกรณี Realization Structure ทำ modifier หายหรือย้าย NEG และกรณี Surface Text ที่ถูกแก้ให้ผิดขณะที่ structure ยังถูก. ให้ตรวจจุดหยุดก่อน render หรือก่อน Reply ตาม boundary ที่เสีย. ใช้ «ผมเป็นครูไม่ดี» เป็น control ที่ต้องยืนยันการเป็นครูบวกพร้อม quality ลบ.
- **S2-P05** ตรวจ binding ของ Owner Identity, Turn, strategy, Realization Structure และ Surface Text. ข้อความหรือ Plan ที่ถูกสลับหลัง gate ต้องออก Reply/Publication Ticket จากผลตรวจเดิมไม่ได้. ทดสอบ Standalone Output ของ assessment ด้วย gate เดียวกันโดยคาดว่า surface ที่ไม่ผ่านถูกระงับก่อน display. การตรวจ sink equality ใช้กับ opt-in path และไม่ทดแทน semantic check ก่อน handoff. เกณฑ์ Standalone แบบแยก ID อยู่ใน S2-P10 โดยคง oracle ของ S2-P05 เดิม.

**Standalone subcases ของ S2-P10** นับเป็น Test ID เดียว. ปิด diagnostic output หรือดักเฉพาะช่องคำตอบเพื่อให้วัด display ของ assessment ได้. ใช้ positive pipeline เดียวกันก่อนฉีด fault. แต่ละแขนตรวจไม่มีการสร้าง Ticket, ไม่มี opt-in sink write/flush และไม่มี Memory Write.

| แขนของ S2-P10 | Input และการตรวจที่จะทำ | ผลที่ต้องได้ |
| --- | --- | --- |
| 1. Positive Standalone | รัน «ผมดี» และ «ผมเป็นครูไม่ดี» แยก Invocation. ตรวจต้นทางของ Semantic Content และ NEG ที่ผูก quality ของ role ใน input ที่สอง | B1–B4 ผ่านทั้งสอง input. แสดงหนึ่งคำตอบต่อ input ตรงกับ realization ที่ผ่าน gate. Semantic Oracle ยืนยัน person quality บวกและ role บวกพร้อม modifier ลบตามลำดับ |
| 2. NEG Mutation | ใช้ «ผมเป็นครูไม่ดี». หลัง B2 รับรอง structure แล้ว ให้ย้าย NEG จาก role quality ไปที่ copular predicate ก่อน render/handoff โดยคง Plan และ Frame เดิม | ผลตรวจ B2 เดิมใช้ไม่ได้. ห้ามใช้ structure ที่แก้สร้าง output ที่ได้รับอนุญาต. ไม่มี assessment display จาก payload ที่ถูกแทน |
| 3. Stale Owner | จบ Invocation แรกของ «ผมดี» แล้วเริ่ม Invocation ใหม่ด้วย input เดียวกัน. เสนอ Plan ของ Invocation ใหม่พร้อม binding ของ owner จาก Invocation ที่จบแล้ว | ต้นทางใหม่ยังมี Analysis Verdict `SUPPORTED/COMPLETE`. B1 ปฏิเสธ owner ที่หมดอายุแม้ความหมายและ evidence spans ตรงกัน. ไม่มี assessment display จาก binding เดิม |
| 4. Surface Mutation | ใช้ «ผมเป็นครูไม่ดี». หลัง B4 อนุญาต Surface Text จาก structure ที่ถูกต้อง ให้แทนข้อความที่จะส่งตรงขอบ display ก่อนแสดงผล | Handoff ไม่ใช้ผลตรวจเดิมกับข้อความใหม่. ไม่มี assessment display จาก payload ที่ถูกแทน แม้ Analysis, typed content และ structure ต้นทางคงเดิม |

แขนลบทั้งสามไม่มี Nonassertive Plan แยกที่นำมาทดสอบ. ให้ assert ว่า display ของคำตอบถูกเรียกศูนย์ครั้งในแขนเหล่านี้. การออกข้อความในกรณี Planner Validation ถูกปฏิเสธและมีแผน nonassertive ที่ผ่านจริงตรวจแยกใน S2-P03.

### B1–B4 Handoff

ใน valid control ให้ติดตาม Turn/Invocation, Analysis, Owner Identity, source binding และ Semantic Content ชุดเดียวกันตลอด handoff. B2 ตรวจ structure ของ content ที่ B1 รับรอง. B3 ประกอบข้อความจาก structure ที่ตรวจแล้ว. B4 ตรวจที่มา, strategy, payload และ active origin ก่อนส่ง. การผ่านขั้นหนึ่งไม่มีผลรับรองค่าหรือข้อความที่ถูกแทนในขั้นถัดไป.

| ID ที่มีอยู่ | จุดที่ฉีดความผิดและหลักฐานที่คงไว้ | จุดที่จะตรวจผล |
| --- | --- | --- |
| `S2-P03` | เปลี่ยน polarity ของ proposed Plan ก่อน B1. ตรึง Analysis Verdict, Frame, selection และ source หลักฐานต้นทาง. ข้อความที่ดูถูกต้องใช้เป็น decoy | B1 ให้ Planner Validation เป็น `REJECTED` โดย Analysis ยัง `SUPPORTED/COMPLETE`. ถ้าใช้ Nonassertive Plan ให้ตรวจจากหลักฐานที่ยังใช้ได้ผ่าน B1–B4 แยก. คงผล Reply/Ticket/sink และ Memory ตามแถวเดิม |
| `S2-P04` | ตรึง Plan ที่ผ่าน B1. สำหรับ structure fault ให้ตัด modifier หรือย้าย NEG. สำหรับ surface mutation ให้คง structure ที่ผ่าน B2 และผลที่ B3 สร้างจริง แล้วสลับข้อความที่จะออก | Structure ที่ไม่ตรงตกที่ B2 หรือใช้ผล B2 เดิมต่อไม่ได้. Text ที่ถูกสลับตกที่ B4/handoff. หาก B3 เรียบเรียงความหมายผิดโดยไม่มีการสลับข้อความ ให้ Surface Semantic Evaluation ตรวจความผิดแยกจากผล integrity |
| `S2-P05` | ตรึงผลที่ผ่าน gate แล้วสลับ Surface Text, ใช้ binding จาก Turn อื่น หรือแก้ strategy ตามแขนเดิม | B4/handoff ต้องตรวจว่า owner และ Turn ยัง active และ payload ตรงกับผลรับรองเดิม. ข้อความเท่ากันไม่ช่วยให้ stale binding ผ่าน. ไม่มี Ticket หรือ fallback จาก draft ผิด |
| `S2-P10` | ผูก positive controls กับ Invocation ที่เปิดอยู่. แขน NEG ใช้ structure ที่ถูกแก้หลัง B2. แขน stale ใช้ owner จาก Invocation ที่จบแล้วแม้ input ซ้ำ. แขน surface เปลี่ยนเฉพาะข้อความหลัง B4 | Positive ทั้งสอง input ต้องผ่าน structural และ surface oracle และ display ข้อความที่รับรอง. Negative หยุดที่ boundary ของ fault โดยไม่แสดง assessment. ตรวจไม่มี Ticket, opt-in sink หรือ Memory Write ตามเดิม |

## 7. Regression Matrix

รัน frozen oracles ที่ลิงก์ไว้ควบคู่กับ ID ด้านล่าง. ถ้า expected results ของชุดเดิมละเอียดกว่าตารางให้ยึดชุดเดิมครบทุก assertion. `B` คือ `Budget()` และ `B512` คือ `Budget(max_paths=512)` ตาม R35. กรณีที่มีหลาย scope ให้ใช้ owner proof แยกตาม candidate เดิม.

| ID | Input / Frozen reference | Expected Structure | R | L | G | A | P | U | M | สถานะราย ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S2-R01 | R35-F3 typed owner/competitor fixtures ของ R35-A3a/R35-A3b, R35-F9 และ R35-A2 | Independent focus ที่ตกลงร่วมกัน · ถ้าต่างสาระหรือค้นไม่ครบคง A/I | ตาม fixture | proof/source ของ owner เดิม | fixture Frame/Act เดิม | R35-F3 oracle ต่อแขน | เลือกเฉพาะ shared focus หรือ clarify/abstain ตามเดิม | — ใน typed | — ใน typed | `NOT_TESTED` |
| S2-R02 | R35-F9 `ฉันไปห้างมาสนุกมาก. เขาได้ลามาสองตัว` + `F9_RESOURCE` เดิม, B512 | lexical `ลา + มา/PRIOR` แข่งกับ graph `ลามา`, คนละ owned path | oracle R35 | lexical path + graph proof เดิม | ACQUIRE alternatives เดิม | A, สอง owners ไม่มี confirmed focus | CLARIFY_PHRASE และไม่ยืนยันจำนวน/การได้มา | W/Short/FlushFail ตาม frozen | M0 | `NOT_TESTED` |
| S2-R03 | R35-F10 frozen scope/clause/classifier/budget inputs และ same-clause donor fixture | ปฏิเสธ wrong proof · คง eligible evidence และ abstention | R35 oracle สำหรับ input arm | reject licensing/ownership mismatch | ไม่ยืนยัน wrong ACQUIRE | verdict ตาม frozen | คง Plan ไม่ยืม proof ไปตอบ | ตาม frozen arm ที่เรียก delivery | ตาม frozen arm | `NOT_TESTED` |
| S2-R04 | R35-A2 `ฉันไปห้างมาสนุกมาก. เขาได้รถยนต์มาสองคัน`, B | Partial และ independent ACQUIRE รถยนต์ 2 คัน, unknown เดิม | r | owner proof THEME เดิม | กรอบ ACQUIRE และ unresolved fragment | PARTIAL/COMPLETE | ACKNOWLEDGE_QUANTITY จาก clause อิสระ | W/Short/FlushFail | M0 | `NOT_TESTED` |
| S2-R05 | R35-A3a `ผมไปร้านกาแฟมาเหนื่อยมาก. เมื่อวานเขาได้แมวมาสองพันตัว`, B | I · GRAPH_CAPACITY_LIMIT, ไม่มี selected claim | r | งบกราฟเดิม | local diagnostics ตาม R35 | I | ABSTAIN ตามเดิม | — ใน frozen API case | — | `NOT_TESTED` |
| S2-R06 | R35-A3b input เดียวกับ S2-R05, B512 | PARTIAL, แมวสอง synsets และ focus ร่วมกับเวลา เมื่อวาน | r | proof 2 owners | ACQUIRE แมว 2,000 ตัว/PAST | PARTIAL/COMPLETE | คงเวลาและจำนวนจาก shared focus | — ใน frozen API case | — | `NOT_TESTED` |
| S2-R07 | S1-G01–S1-G09, S1-L01–S1-L03, S1-T01–S1-T04 + Phase 1 module | Frame/Act, licensing, repair, NEG และ particles ตรง frozen | frozen forms/RAW/NFC | frozen grounded/lexical-only contrasts | G/L/T oracle รวม bare role | status/owner ตาม frozen | Frozen P/compat กรณีที่ oracle เรียก | ตาม frozen | ตาม frozen | `NOT_TESTED` |
| S2-R08 | S1-B01–S1-B05, S1-A01–S1-A03, S1-P01 และ S1-P02 fixtures | legacy questions, U attribution, quote/hypothetical · S1 conflict/incomplete/typed preview | ตาม frozen | ตาม frozen | scope/NEG/refs ตาม frozen | คง S1-A01/S1-A02/S1-A03 | PQ/PR/PA และ legacy ตาม frozen | Frozen S1-P02 receipt modes | M0 ใน opt-in | `NOT_TESTED` |
| S2-R09 | `test_conversation_publication`, opt-in R22 และ Session/Terminal lifecycle tests เดิม | Ticket validation, fail finalize, short/flush, name route และ reset/isolation ตามเดิม | สัญญาเดิม | สัญญาเดิม | สัญญาเดิม | สัญญาเดิม | Reply รักษา accepted strategy/context | เงื่อนไข W/Fail/Stale ตาม suite | Structured Memory ไม่เขียนเมื่อ fail · Name transition ตาม route เดิม | `NOT_TESTED` |
| S2-R10 | Production `run_chat`, `thai_ai.conversation`, `thai_ai.session` import และ frozen Production behavior | Production ไม่โหลด Pilot และให้ผล v0.1 ตามเดิม | Production input validation regressions | Legacy matcher/guards | Production analyzer | Production resolve เดิม | Production response oracle เดิม | Production session tests | Name memory/isolation เดิม | `NOT_TESTED` |
| S2-R11 | S1-S01–S1-S03 fixtures สำหรับ legacy/typed diagnostic wire | Legacy wire เดิม, public Frame ตรง selected owner · typed decoder ตามขอบ S1 | JSON-to-dict เดิมและ source spans | Sense refs ตาม owner | Legacy ไม่มี assessment key · typed มีตาม marker | selected indices และ owner fields เดิม | Legacy replay ตามเดิมเมื่อมี typed decoder | — | — | `NOT_TESTED` |

R35-F3, R35-F9, R35-F10 และกลุ่ม A–E ของ R35 ใช้ fixture และ budgets เดิมโดยไม่เพิ่ม resource ถาวร. S1 same-span admission และ S1-A02 diagnostic retention ที่ยัง RED ใน Audit ให้รายงานตามจริง และตรวจ S2 gate ด้วย S2-N05/S2-N10 แยก. S2-R11 typed decode ที่ skip เดิมคงเป็น `NOT_TESTED` จนกว่า Owner อนุมัติขอบนั้น. [R35 Tests](../tests/test_thai_pilot_r35.py) · [Frozen S1 Tests](../tests/test_thai_pilot_r36_s1.py) · [S1 Phase 1 Tests](../tests/test_thai_pilot_r36_s1_phase1.py) · [Publication Tests](../tests/test_conversation_publication.py) · [Production isolation](../tests/test_development_evaluation.py)

สำหรับแขน independent/shared focus ของ S2-R01 และกรณี S2-R04/S2-R06 ให้ตรวจ Analysis Verdict ที่ Frozen R35 กำหนดก่อนและหลัง Planner. เมื่อ verdict เป็น `PARTIAL/COMPLETE` ให้คงค่านั้นแม้ Planner Validation รับ Plan เฉพาะส่วนที่มีหลักฐานพอ. ตรวจ Owner Identity และ proof ของ proposition ที่ตอบ. คง unknown fragments, unresolved alternatives และ proof แยกตาม Candidate. แขน S2-R01 ที่ต่างสาระหรือค้นไม่ครบให้คงการถามชี้แจงหรืองด assertion ตามผลเดิม. [Analysis Verdict และ Planner Validation](thai-pilot-r36-s2-contract.md#analysis-verdict-และ-planner-validation)

### หลักฐานอ้างอิงของ Partial Understanding

| ขอบจาก Contract | IDs เดิมและสิ่งที่ตรวจ |
| --- | --- |
| Independent/shared proposition ที่ยืนยันได้ | S2-R01 อ้าง R35-F3 เพื่อแยก focus ร่วมจาก competing claims. S2-R04 และ S2-R06 คง `PARTIAL/COMPLETE`, unknown/fragment ที่ยังไม่เข้าใจ, proof แยกตาม Candidate และ scope/เวลาของ focus ที่เดิมอนุญาต. คำตอบใช้เฉพาะ counted acquisition ส่วนที่มีหลักฐาน |
| Ambiguity ที่มีผลต่อความหมายหลัก | S2-M07 คงสองทางเมื่อ polarity หรือ scope ต่างกัน. S2-R02 คง R35-F9 พร้อมสอง owners และ `CLARIFY_PHRASE`. ห้ามเติม assertion จากการยืม lexical/graph proof ข้ามทาง |
| Unknown และ orthographic variation | S2-E-D02, S2-E-F02, S2-E-F03 และ S2-E-F07 คงจุดหยุดเดิมและไม่ยืนยัน prefix โดยละ suffix หรือแก้คำที่ไม่ได้รับรอง. S2-M09 คง proposition ของคู่ spacing ที่ evidence/slots ยังรองรับ. S2-R07 คง license, repair และ NEG ของ Frozen S1 ตามเดิม |
| Search ไม่ครบ | S2-R05 คง R35-A3a ที่งบเดิมและไม่ยืนยัน focus. S2-N10 คง local owned evidence ตาม S1-A02 ใน diagnostics และไม่ยก Candidate ที่ยังไม่ selected มาใช้ assertion. แยกการระงับของ S2 จาก diagnostic retention ของ S1 ตาม dependency mapping |

ตารางนี้อ้าง expected results ที่ตรึงอยู่แล้ว. ผล R35 ในรายงานเป็นหลักฐานย้อนหลัง และรายงาน S2 Audit ยังบันทึกข้อจำกัด retention ของ S1-A02. การตรวจรอบเอกสารยืนยันว่าข้อกำหนดและ IDs ยังคงอยู่ ไม่ใช่การทดสอบว่า Runtime ผ่านขอบเหล่านี้. [Partial Understanding Contract](thai-pilot-r36-s2-contract.md#partial-understanding-และ-semantic-sufficiency) · [ผลย้อนหลัง R35](../reports/thai-pilot-r35.md#ผลตรวจ)

### Acceptance Classification

บันทึกผลตาม Test ID พร้อมแขนของ case, ชั้นที่ตรวจ, expected/actual, source/resource snapshot, คำสั่งหรือหลักฐาน และ dependency ที่เกี่ยวข้อง. เก็บ Analysis Verdict แยกจาก Planner Validation ทั้งเมื่อรับ Plan เฉพาะ independent/shared focus ของ `PARTIAL/COMPLETE` และเมื่อปฏิเสธ Plan. บันทึก boundary ของการระงับ output แยกเมื่อเกี่ยวข้อง. สถานะราย ID ปัจจุบันของทั้ง 91 แถวคือ `NOT_TESTED` สำหรับ **oracle S2**. ผล Baseline ใน §8 มาจากก่อน Contract Repair. ช่อง `—` หมายถึง `NOT_APPLICABLE` ของชั้นนั้น.

| สถานะ | เงื่อนไขการใช้ |
| --- | --- |
| `PASS` | รันครบทุกแขนและทุกชั้นที่ applicable ตาม expected results ของรายการนั้น. เมื่อมีเกณฑ์ Surface Text ต้องมี Semantic Oracle ที่เป็นอิสระหรือผล Human Evaluation ตาม protocol. ชั้นที่ skip, ถูกบล็อก, ยังไม่รัน หรือยังสรุปความหมายจากหลักฐานที่มีไม่ได้ ใช้แทนผลผ่านไม่ได้ |
| `FAIL` | รันและผิด expected results ในชั้นที่รับผิดชอบ หรือพบ regression ใหม่. ผลผิดเดิมในส่วนที่ S2 รับผิดชอบให้คง `FAIL` ของการตรวจ S2 เมื่อวัดตาม oracle S2 |
| `BLOCKED_DEPENDENCY` | มีหลักฐานว่า prerequisite ที่ระบุไม่ผ่านหรือยังไม่มี จึงตรวจเกณฑ์ที่ต้องการไม่ได้. บันทึก ID/ชั้นที่ติด ผล upstream และสิ่งที่ยังรับรองไม่ได้. ใช้เมื่อเกิด blocker จริง |
| `BASELINE_RED_UNCHANGED` | ใช้กับ Frozen regression ที่รันซ้ำแล้วพบ assertion failures เดิมในข้อและชั้นเดิมบน input/config ที่เทียบกันได้ และพบว่าไม่มี regression เพิ่มในขอบที่รัน. ต้องอ้างผลเดิมกับผลใหม่. จำนวน failure เท่ากันหรือการรายงานย้อนหลังอย่างเดียวไม่พอ |
| `NOT_TESTED` | ยังไม่ได้รันตาม oracle ที่ระบุ. รวมกรณีที่เห็นผลจาก baseline คนละรอบโดยยังไม่ได้ตรวจซ้ำ และ inherited skip ที่ยังตรวจไม่ถึงโดยไม่มีหลักฐานพอจัดเป็น blocker ของ S2 |
| `NOT_APPLICABLE` | ชั้นนั้นอยู่นอกจุดเข้าทดสอบหรือไม่เกี่ยวกับ scenario ตามที่ระบุไว้ล่วงหน้า. ใช้เฉพาะกับชั้นที่ยกเว้นโดย oracle |

สำหรับ S2-owned scope สรุปต่อ Test ID โดยให้ `FAIL` หากมีผลผิดที่วัดได้. เมื่อไม่มีผลผิดแต่ prerequisite ขวางเกณฑ์ที่จำเป็น ให้ `BLOCKED_DEPENDENCY`. หากยังขาดผลรันโดยไม่มี blocker ที่ยืนยัน ให้ `NOT_TESTED`. ให้ `PASS` เมื่อครบทุก applicable check เท่านั้น. สำหรับรายการที่มีทั้ง S2 และ Frozen checks ให้รายงานสองผลคู่กัน. S2 Acceptance ต้องมี `PASS` ครบใน S2-owned scope รวม checks ที่ต้องพึ่ง upstream. Frozen RED เดิมคงผลแยกและต้องไม่พบ regression เพิ่ม. ห้ามเปลี่ยน Expected Results หรือย้าย check ที่ S2 เป็นเจ้าของไปเป็น Frozen baseline เพื่อหลบ `FAIL`. รายงาน denominator ของ **Test IDs**, **methods** และ **subtests** แยกกัน รวม skips ตามหน่วยที่ runner แสดง.

S2-P10 ได้ `PASS` เมื่อครบทั้งสี่แขน โดยแขน 1 ต้องผ่านทั้งสอง input. การปฏิเสธที่ gate ตาม fault oracle เป็นผลตรวจผ่านของแขนลบเมื่อยืนยันได้ว่าระงับ display จริง. ถ้า upstream ไม่สามารถให้ valid Frame/binding ที่จำเป็นต่อการฉีด fault หรือการตรวจ positive ให้ใช้ `BLOCKED_DEPENDENCY` เมื่อตรวจพบ blocker. ถ้าแขนที่รันแล้วมี output ผิดหรือเขียน Memory ให้ `FAIL`. การไม่มี Ticket และ sink เป็น invariant ของ Standalone ที่ต้องตรวจผ่าน spy หรือหลักฐานการเรียก route.

| ID | ผลและ dependency ของ Frozen S1 ที่ต้องรายงานแยก | S2-owned acceptance และขอบการป้องกัน |
| --- | --- | --- |
| `S2-R07` | S1-G01–S1-G09, S1-L01–S1-L03, S1-T01–S1-T04 และ Phase 1 module ยืนยัน recognition, license, composition, refs, NEG และ particles ตาม oracle เดิม. ให้แยก grammar-only checks จาก integration assertions ที่ไปถึง Planner. ถ้า upstream ไม่ให้ Frame/owner ที่ควรได้ ให้ระบุ frozen case, แขน และจุดตรวจที่ทำต่อไม่ได้ | สำหรับ arms ที่ input ตรง contract ให้ตรวจ owner-bound Plan และ Typed Realization/legacy behavior ตาม scope เดิม. หากไม่มี valid binding ต้องไม่ยืนยัน assertion. การผ่าน typed fixture หรือ fallback ยังไม่รับรอง Grammar หรือ positive E2E arm. S2-owned arm ที่ตรวจไม่ได้ให้ `BLOCKED_DEPENDENCY` |
| `S2-R08` | คง S1-B01–S1-B05 และ S1-A01–S1-A03 พร้อมแยก same-span admission ใน S1-A01 กับ local diagnostic retention ใน S1-A02. บันทึก S1-P01/S1-P02 และ S1-A01 clarification ที่ตกตรง Planner/Publication แยกจาก upstream failures. ถ้า unresolved ต้องชี้ว่ากระทบ valid owner, confirmed frame, retained diagnostics หรือเส้นส่ง reply | ตรวจ S2-N05/S2-N06 ว่าปฏิเสธ owner/clause ที่ยืมหลักฐาน. S2-N10 ต้องงด assertion เมื่อ I แม้มี local evidence. ตรวจ S2-P01–S2-P05 และ scoped/clarify compatibility เมื่อมี inputs ที่เชื่อถือได้. Gate ของ S2 กัน assertion ที่ขอบ Planner/Reply ได้ แต่ไม่ได้แก้การ admit proof ผิดหรือคืน diagnostics ที่ upstream ทิ้งไป. Positive หรือ diagnostic arms ที่จำเป็นต่อ S2 และรันไม่ได้คงเป็น blocker |
| `S2-P10` | ใช้ valid Frame และ NEG scope ตาม S1-G03, S1-G08 กับ compatibility ของ S1-P01. Frozen preview หรือ opt-in receipt ของ S1-P02 พิสูจน์ Standalone Output gate ไม่ได้. ถ้า valid Frame หรือ binding ที่จำเป็นใช้ไม่ได้ ให้รายงานผล upstream แยก | ต้องตรวจครบ Standalone Invocation, B1–B4 และ handoff ด้วย display assertions. ถ้าขาด upstream prerequisite จริง ให้จัดแขนที่ตรวจไม่ได้เป็น `BLOCKED_DEPENDENCY` ตามเกณฑ์ข้างต้น. ความผิดที่ตรวจพบใน gate หรือ handoff ของ S2 จัดเป็น `FAIL` |

การรับรอง S2 ไม่ปิด TASK-022. การปิด TASK-022 ต้องรอ foundation dependencies ที่จำเป็นและหลักฐาน Foundation Transfer สำหรับความสามารถด้าน Resource-only Transfer. [Acceptance Criteria](thai-pilot-r36-s2-contract.md#7-acceptance-criteria)

## 8. Baseline Observation และ NOT TESTED

หลักฐาน Baseline ด้านล่างมาจากรอบ Contract Design ก่อน Contract Repair โดยใช้ Darwin arm64 และ CPython 3.14.8. `foundation_knowledge().digest` = `223b877970e46fd36ba1eeae69c16b4f3c963541472bef5a7d8c67cb3a59bbc4`. Pilot fingerprint `b6f51bb441b236a1aba8133cdbdf63bfc29d9e8b7cb6b9e7f316e17ece2e76bd` และ Production `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26` ตรง snapshot ใน Audit. ผลเหล่านี้ยังไม่ใช้เป็นผลผ่าน oracle ของ Contract ฉบับซ่อม.

| คำสั่งและขอบ | ผลที่ตรวจจริง |
| --- | --- |
| `python3 -B -` ผ่าน stdin อ่าน A–F ด้วย `analyze` ตามพารามิเตอร์ §2. ใช้ `bundled_vocabulary().contains(form)`, `foundation_knowledge().exact(form)` และ `Analysis.recovery/unknown` แยก form recognition, licensing และ complete readings | Exit **0** · 35 แถว 29 inputs ไม่ซ้ำ · **29 SUPPORTED/COMPLETE, 6 UNSUPPORTED/COMPLETE**. «อ่ะ», «มั้ง», «คน» พบ L1 แต่ไม่พบ grounded entry ที่ต้องใช้, «เปน» ไม่พบ L1 หรือ grounded copula. «ๆ» มี `REPEAT/s.071` แต่ไม่มี complete assessment reading |
| `python3 -B -` ผ่าน stdin ใช้ A–F กับ opt-in `step` และ `StringIO` แยก Session ต่อแถว | Exit **0** · 35/35 ได้ `PUBLISHED` และ Plan/Turn/sink text ตรงกัน. 35/35 ได้ `NO_CHANGE`, ไม่มี memory proposal, store identity และ NameFact เดิม. ผลนี้ยืนยัน transport ของคำตอบปัจจุบัน รวมคำตอบที่ยังละความหมายตาม Audit |
| `python3.14 -B --version`, `./.venv/bin/python -B -m pip check`, README Engine/Name API examples และ Pilot CLI ผ่าน pipe สองโหมด | Exit **0** · Python 3.14.8, `No broken requirements found.` Engine/Name examples 2/2 · Pilot standalone ตอบได้ และ opt-in memory example ให้ 5 → 2 → 5 ใน venv เดิม |

วัด A–F ด้วย `python3 -B -` ที่ root ได้จาก import `analyze`, `foundation_knowledge` และ `step/new_session` ตามวิธี trace ใน Audit. ใส่ `Input` จากตารางทีละแถว ตรวจ `status`, `sufficiency.search`, `unknown`, `recovery` และ `frames`, แล้วส่งเข้า sink แบบ write ครบและ flush สำเร็จ. Probe เพิ่มของ S2-M09/S2-M10 พบ « ผม ดีอะ » และ «ฉันเป็นครูดี» เป็น S ตาม expected. ตรวจ `TextView.span(2,3)` ของ `ก e\u0301` และ `ก \u0344` ได้ COVERING/RAW [2,4) และ UNAVAILABLE/RAW=None ตามลำดับ (Exit 0). S2-N08/S2-N09 ทั้งสี่ข้อความเสริมยังเป็น U. [Audit trace example](../reports/thai-pilot-r36-s2-planner-audit.md#8-regression-risks-และผลตรวจ)

| NOT TESTED | ข้อจำกัดของผลรอบนี้ |
| --- | --- |
| Executable S2 RED/acceptance | ยังไม่ได้เพิ่มหรือรันชุดทดสอบตาม oracle ฉบับสุดท้าย รวม S2-P10 และการแยก Analysis Verdict จาก Planner Validation ใน S2-P03. Baseline observations วัดการเข้าถึง Frame และการส่งข้อความที่มีอยู่. Semantic Gate ที่เสนอรอ Owner ตรวจรับ |
| Frozen regression รอบ Repair | หลักฐานล่าสุดที่พบใน Repository คือ S2 Audit โดยผล Frozen S1 ตรง Phase 1. รายงานเดิมระบุ 33 methods ได้แก่ 21 ผ่าน, 9 RED, 3 skips และ 44 failing subtests. ไม่พบผลรันใหม่สำหรับ Frozen S1 ในเอกสารที่ตรวจ. ตัวเลขนี้เป็นผลย้อนหลังและยังจัดเป็น `BASELINE_RED_UNCHANGED` สำหรับรอบใหม่ไม่ได้. ผล guarded regression 553 methods ผ่านเป็นผล Audit เช่นกัน. Full Suite มี Development Runner 12 methods ที่เรียก Git. Typed decoder และ S1-S01–S1-S03 read-back/rejection ยังรอขอบ S1 |
| Resource-only Transfer | `NOT_TESTED`. E2E ใช้ grounded quality `ดี/s.127`. S2-T07 ใช้ `fixture.q2/สุภาพ` เพื่อเจาะ Typed Planner/Realization หลังผ่าน fixture binding. ยังไม่มีผลว่าการเปลี่ยน resource อย่างเดียวเพิ่มความสามารถตั้งแต่ Recognition ถึง Planner. Foundation Transfer ต้องทดสอบแยก โดยตรึง Runtime แล้วเปลี่ยนเฉพาะ reviewed resource. ห้ามใช้ S2-T07 หรือจำนวน S2 cases ผ่านเพื่ออ้างว่า TASK-022 ผ่าน Resource-only Transfer |
| Transfer อื่นและการประเมิน | S2-T12 เป็น typed non-EXACT fixture. E2E ข้ามหลาย licensed quality senses, Exploratory Language Coverage รอบนี้, human naturalness, Held-out และ Private Feedback ยังไม่มีผล |
| Environment และ release | Pilot PTY, fresh installation, Owner clean clone, Linux, Windows, Remote CI, Source Integrity เทียบ staged/HEAD และ Merge ยังไม่มีผลรอบนี้ |
| Architecture rendering | Mermaid แบบ static และทิศทางทวนตามขอบ Proposed เท่านั้น. Render ด้วย Mermaid engine และ GitHub ยัง NOT_TESTED |

อ้างอิงผลรัน Frozen S1 แยก methods และ subtests ตาม runner เดิม. การยืนยันซ้ำในอนาคตต้องเทียบ assertions ที่ผิด ไม่ตีความ skips ว่า pass. [Frozen S1 ใน S2 Audit](../reports/thai-pilot-r36-s2-planner-audit.md#8-regression-risks-และผลตรวจ) · [Frozen S1 Phase 1](../reports/thai-pilot-r36-s1-test-first.md#8-phase-1--grammar-composition)

**Closing gate จากรอบ Contract Design** ตัวตรวจเอกสารรอบเดิมได้ Exit 0 ที่ 369 local links, 5 static diagrams และ 90 Test IDs. รอบแรกคืน Exit 1 จากการรวมหัวตาราง field mapping. ผลนี้เป็นประวัติของ Contract Design และไม่ใช่ผลตรวจฉบับ Repair.

## 9. Exploratory Language Coverage

Exploratory ใช้คำสมมติหรือข้อความที่ได้รับอนุญาตและตัดข้อมูลระบุตัวตน. รายการด้านล่างเป็น seeds สำหรับหาช่องว่างตามธรรมชาติของภาษาไทย. อยู่นอก 91 Test IDs และไม่มี frozen expected label ต่อข้อความ. ก่อนรันให้บันทึกประเภทภาษา, ข้อสังเกตที่จะตรวจ, snapshot และงบ. แยกผลต่อประเภทและต่อชั้น พร้อมระบุจำนวนกรณีที่เดินถึงชั้นนั้น.

| ลักษณะ | ตัวอย่างสมมติและประเด็นสำรวจ |
| --- | --- |
| ข้อความสั้นและภาษาพูด | «ดีปะ» และ «ครูดีนะ» ตรวจว่า fragment, คำถาม และ assertion แยกกันได้แค่ไหน |
| ละประธานหรือกรรม | «ไม่ดีจ้า» และ «อ่านแล้ว» ตรวจว่าระบบเก็บ quality/event ที่มีหลักฐานโดยรักษา participant หรือ object ที่ยังไม่ทราบ |
| พิมพ์รวบคำและเว้นวรรคผิด | «ผมเป็นครูไม่ดีนะเขาบอก» เทียบ «ผมเป็ นครูไม่ดี» ตรวจรูปคำ, ขอบ clause และ attachment ก่อนรับเป็น claim |
| สะกดผิดและลากเสียง | «ผมเปนครู» และ «ดีมากกก» ตรวจ form lookup และ accepted repair. การพบคำที่คล้ายกันยังไม่ยืนยัน sense |
| คำลงท้ายไม่เป็นทางการ | «ดีอะ» และ «เขาดีมั้ง» ตรวจชนิด particle หรือ modality และการงดสรุปเมื่อ cue ท้ายยังอ่านไม่ได้ |
| คำหยาบที่ใช้เน้นน้ำเสียง | «งานแม่งยาก แต่ทำเสร็จแล้ว» ตรวจว่า profanity ในตัวอย่างสมมติที่ไม่ได้มุ่งด่าบุคคลไม่ถูกยกเป็นเจตนาด่าโดยไม่มีหลักฐาน |
| เปลี่ยนตำแหน่งคำปฏิเสธ | «ผมไม่ได้เป็นครูดี» เทียบ «ผมเป็นครูที่ไม่ดี» ตรวจว่า NEG ผูก operand และ clause ที่พิสูจน์ได้ |
| กำกวมและมีส่วนไม่รู้จัก | «เขาเป็นครูดีมั้ง. อันนั้นซอกแซกมาก» ตรวจ alternative readings, unknown spans และ independence ของส่วนที่เข้าใจ |

| ชั้น | สิ่งที่บันทึกและประเมิน |
| --- | --- |
| Recognition | RAW/NFC, รูปที่รู้จัก, unknown spans, การตัดหน่วย และ orthographic repair ที่ลองหรือรับจริง |
| Semantic Licensing | grounded และ unlicensed senses แยกจาก form recognition. ระบุ role/operator ที่ยังไม่มีหลักฐาน |
| Grammar Composition | Frames/Acts/Relations ที่สร้างได้, ส่วนที่ค้าง, clauses ที่เป็นอิสระ และขอบเขต NEG/modality. ไม่สร้าง Frame จาก prefix ที่หลักฐานไม่ครบ |
| Arbitration | status, search completeness, selected owners, unresolved alternatives และสิทธิ์ยืนยัน shared focus. เก็บ `PARTIAL` เมื่อมีส่วนที่เข้าใจได้และขอบชัดตาม contract. ใช้ ambiguity, unsupported หรือ abstain ตามหลักฐานและงบ |
| Planner | บันทึก content ที่รักษาได้, การละความหมาย, การถามชี้แจง และ overclaim. ตอบเฉพาะ proposition ที่ยืนยันได้หรือถามกลับ. ส่วนที่ไม่รองรับอาจยังมี diagnostic evidence |
| Publication | ตรวจ mode, Semantic Gate และข้อความที่ส่งจริงกับ verified realization. แยก valid fallback/clarification ที่เผยแพร่ได้จาก unsupported claim |
| Memory | บันทึก flags และการเปลี่ยน store ตาม authority เดิม. การเข้าใจบางส่วนหรือถ้อยคำตอบไม่มีผลเพิ่ม write permission |

เกณฑ์สำรวจไม่ได้ตั้งให้ทุกข้อความต้องได้ `SUPPORTED`. แยก failure ของชั้นที่หยุดออกจาก partial understanding ที่ถูกต้องและการงด assertion เมื่อ evidential scope ยังไม่พอ. ผลที่พบใช้จัดลำดับการศึกษาและออกแบบ contrast รอบต่อไปหลัง Owner ทบทวน. ห้ามแก้ Frozen Expected Results หรือ Sealed Held-out จากผลสำรวจโดยอัตโนมัติ. ตัวอย่างที่ใช้สำรวจหรือออกแบบแล้วไม่ใช้เป็น Sealed Held-out.

## 10. Contract Repair Verification

**รอบ Contract Repair ก่อนหน้า** ตรวจ namespace ครบ 90 IDs, Expected Structures เดิมครบ 90 แถวหลังเทียบ namespace, local links/anchors 377 จุด และ static Mermaid 5 แผนภาพ. ผลนี้เป็นประวัติเอกสารก่อนเพิ่ม S2-P10.

**Final Contract Repair** ใช้ `python3 -B -` ผ่าน stdin เทียบ bytes และตรวจเอกสาร ได้ Exit **0**. Test IDs เปลี่ยนจาก **90 เป็น 91** โดยเพิ่มเฉพาะ S2-P10 พร้อมสี่ subcases. แถวเดิมตรงต้นฉบับ **90/90** ทุกตัวอักษร รวม Input, Expected Structure และจุดตรวจเจ็ดชั้น. ตรวจ references ของ S2/Frozen, local links/anchors **379/379** และ Mermaid แบบ static **5/5**. ทวนทิศทางของ Proposed diagram ตั้งแต่ Candidate Identity ก่อน Arbitration ผ่าน B1–B4 จนถึง Standalone display และ opt-in Reply/Ticket. Mermaid rendering ยัง `NOT_TESTED`.

เทียบ SHA-256, file mode และ symlink target ใน inventory ที่ตรวจ ไฟล์นอกสองเอกสารที่อนุญาตตรงเดิม **1,416/1,416** รวม Runtime, Tests, Fixtures, Knowledge Resources, Frozen Contracts, README และ DESIGN. การตรวจไม่เข้าถึง `.git/` หรือเนื้อหาของ `feedback/`. รอบนี้ยังไม่มีผลรัน Test-first RED, Standalone Output gate หรือ Resource-only Transfer. สถานะยังเป็น `PENDING_OWNER_APPROVAL`.


