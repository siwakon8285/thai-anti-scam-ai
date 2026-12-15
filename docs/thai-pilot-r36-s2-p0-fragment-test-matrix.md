# TASK-022 · P0 Fragment Authority & Source Coverage Test-first Matrix

Expected Behavior รอบเดิมคงอยู่. ตาราง Contract Repair ตรึงเพิ่มก่อนรันเทสต์ใหม่. A คือ Candidate ที่ถูกต้อง B คือ Candidate ที่แก้หลักฐานหนึ่งชุดต่อแขน. AB และ BA สลับลำดับ Candidate บน TextView เดียวกัน. การสลับอนุประโยคและลำดับ snapshot เป็นการตรวจคนละมิติ. [Behavioral Contract](thai-pilot-r36-s2-p0-fragment-contract.md) · [ผลเดิม](../reports/thai-pilot-r36-s2-p0-fragment-contract.md) · [ผล Contract Repair](../reports/thai-pilot-r36-s2-p0-contract-repair.md) · [unittest เดิม](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py) · [unittest Delta](../tests/test_thai_pilot_r36_s2_p0_contract_repair.py)

## Oracles

- **Accept A** · B1 คืน proof ของ Candidate, Frame, cue และ endpoint instances เจ้าของเดียวกัน. Pipeline เลือก A และคง `PARTIAL/COMPLETE`, unknown เต็มและ headless Reference. Realizer เรียกหนึ่งครั้งกับ direct negative assessment ของ third party ตาม typed oracle. ไม่มี Frame ที่สร้างจาก unknown. ตรวจ surface semantics กับ Human Evaluation แยก.
- **Reject B / AB / BA** · B1 ตรงคืน proof ว่าง. ถึง intake จริง B ไม่อยู่ใน registry ที่เข้าแข่งขันทั้งสองลำดับ และ A ให้ผลเดิมกับ Positive Control. ถ้ามีเพียง B ให้คง `UNSUPPORTED/COMPLETE` โดยไม่มี selected owner หรือ assertion และ Realizer 0 ครั้ง. ไม่ตรึงชื่อ reason code ใหม่.
- **Handoff** · ถ้า handoff สูญหลักฐาน assertion ให้ Plan `ABSTAIN`, basis ว่าง, Realizer 0 ครั้งโดยคง Analysis `PARTIAL/COMPLETE`. Positive คง Frame, unknown, owner และ proof ของ peer หากมี.

## New Cases and Evidence Provenance

| ID | Provenance · สิ่งที่ทดสอบ | Frozen Expected Behavior |
| --- | --- | --- |
| P0-A01 | `PUBLIC_PIPELINE` · DESTINATION «ผมไปปุ้ม มา», ORIGIN «ผมมาจากปุ้มแล้ว» และ THEME «ผมอ่านปุ้มมา» คู่กับ «เขาไม่ดี» ทั้ง fragment-first/focus-first | Accept A. ตรวจ grounded head, role, actual sense, owned reference/cue/endpoints และ unknown ที่ยังไม่กลายเป็น assertion |
| P0-A02 | `MUTATED_EVIDENCE` · เปลี่ยน edge «ไป» เป็น UNKNOWN คง surface และพิกัด. A มาจาก Public Pipeline | Reject B / AB / BA. Unknown หรือชื่อ Role ทดแทน predicate ไม่ได้ |
| P0-A03 | `MUTATED_EVIDENCE` · ลบ lexical edge ของ predicate คงข้อความและ Reference เดิม | Reject B / AB / BA. ห้ามใช้ predicate จาก source string หรือ path อื่นมาเติม |
| P0-A04 | `MUTATED_EVIDENCE` · ตัด fragment Act, boundary และ unknown ออก แต่คง Reference กับ lexical path จริง | Reject B / AB / BA. Direct assessment ที่ถูกต้องยังตอบได้จาก A |
| P0-A05 | `MUTATED_EVIDENCE` · เปลี่ยน `UnresolvedReference.role` เป็นอีกสอง Role สำหรับ grounded predicate ทั้งสาม คงหลักฐานเดิม | Reject B / AB / BA ทั้งหก substitution pairs |
| P0-A06 | `MUTATED_EVIDENCE` · เพิ่ม predicate Evidence จาก parse อีกครั้งใน Reference หรือแทน Relation ด้วย peer record ค่าตรงกันโดยไม่ย้าย cue ของ A | Reject B / AB / BA แม้ span/sense/shape เท่ากัน |
| P0-A07 | `MUTATED_EVIDENCE` · คง predicate แต่เปลี่ยน retrospective aspect หรือ ORIGIN cue เป็น UNKNOWN บนพิกัดเดิม | Reject B / AB / BA. Grounded head อย่างเดียวยังให้สิทธิ์ไม่พอ |
| P0-R01 | `PUBLIC_PIPELINE` กับ synthetic **resource** ใน RAM · compile form และ GROUNDED VERB sense เดียวกัน พร้อมและปราศจาก `THEME_REQUIRED`. รัน A/B และ B/A ของ snapshots | มี license ได้ owned THEME และ Accept A ทั้งสองทิศ clause. ไม่มี license ได้ `UNSUPPORTED/COMPLETE` และ Realizer 0. เทียบ resource row และ snapshot digest |
| P0-C01 | `MUTATED_EVIDENCE` · ลด unknown เหลือ prefix ที่ตัด argument/aspect | Reject B / AB / BA แม้ unknown สั้นกว่า |
| P0-C02 | `PUBLIC_PIPELINE` · whitespace ภายใน unknown, ก่อน/หลังจุดและ RAW trim. `MUTATED_EVIDENCE` · ตัด suffix หลังช่องว่างภายในออก | Accept A รักษา RAW ครบ. Reject B / AB / BA |
| P0-C03 | `MUTATED_EVIDENCE` · (ก) ลบ unknown record ทั้งหมด คง Act/Reference (ข) ลบ coverage กลางช่วงโดยเหลือ unknown สองข้าง | Reject B / AB / BA ทั้งสองแขน |
| P0-C04 | `MUTATED_EVIDENCE` · ขยาย unknown ให้ทับจุดจริง | Reject B / AB / BA |
| P0-C05 | `MUTATED_EVIDENCE` · ละ fragment Act, Reference, unknown และ Relation. ใส่ Role เดิมใน `Frame.requested_role` ของ assessment โดยตรง | Reject B / AB / BA. Field ที่ประกาศ Role ทดแทน fragment หรือ coverage ไม่ได้ |
| P0-C06 | `MUTATED_EVIDENCE` · ย่อ RAW span ของ fragment actor edge คง NFC span | Reject B / AB / BA |
| P0-C07 | `PUBLIC_PIPELINE` มี canonical reorder และ `MUTATED_EVIDENCE` · ลบตำแหน่ง RAW กลางกลุ่มของ unknown จาก TextView โดยคง bounding span. เสนอ Candidate จากสอง public parses ในทั้งสองลำดับบน view ที่เสีย | Public control เป็น COVERING และคืน raw text เดิม. View ที่เสียต้องปฏิเสธทุก Candidate แม้ bounding span เท่าเดิม. B1 proof ว่าง, Realizer 0. Handoff คง verdict และ ABSTAIN. กรณี candidate-local ที่ A ยัง valid อยู่ใน C06 |
| P0-C08 | `SYNTHETIC_TYPED_FIXTURE` · ตัวอักษรตรวจ TextView โดยตรง ไม่มี Thai lexical proof. ใช้ `e\u0301` และ `\u0344` | ทั้ง canonical group map ได้. การเลือกครึ่งของ shared RAW group ต้อง UNAVAILABLE. Trimmed spaces ยังอยู่ใน RAW |
| P0-H01 | `REAL_LEXICAL_INJECTED` · ส่ง record จริงกลับที่ parse/paths seam. `MUTATED_EVIDENCE` · ละ Relation, endpoint Act หรือ unknown ใน handoff โดยคง registry | Positive เลือก A และ Realizer 1. ทุก missing-evidence arm คง PARTIAL/COMPLETE ตาม Handoff oracle |
| P0-H02 | `MUTATED_EVIDENCE` · ส่ง owner ที่ถือ Role สลับ, unknown สั้น หรือ predicate หายเข้าทะเบียนทดสอบเพื่อเรียก B1/Planner โดยตรง | Handoff oracle. การข้าม intake ไม่เพิ่มสิทธิ์. Realizer 0 เมื่อ A ถูกเลือกและ B ที่ไม่ผ่านถูกใส่เป็น selected peer ของ Shared PARTIAL |
| P0-H03 | `REAL_LEXICAL_INJECTED` · Candidate สองตัวจาก parse แยกกันที่มี meaning เดียวกัน. ตรึง projected A และสลับ candidate order/selected order A/B และ B/A | proof หลักและ Frame คง A, proof ของ peer ย้อน B, unknown ครบ. Realizer 1 |

`PUBLIC_PIPELINE` ใช้ `analyze()` โดยไม่แทน structural stages. `REAL_LEXICAL_INJECTED` ใช้ Candidate จาก public reading จริงและแทนจุดส่งข้อมูลเฉพาะชั้นที่จะตรวจ. `MUTATED_EVIDENCE` ระบุสิ่งที่เปลี่ยนจาก anchor จริง. `SYNTHETIC_TYPED_FIXTURE` ใช้พิกัดที่กำหนดได้ด้วยมือ. ทุกรายการใช้ข้อความสมมติ.

## Contract Repair Delta

| ID | Provenance และ contrast | Expected Behavior |
| --- | --- | --- |
| P0-A08 | `MUTATED_EVIDENCE` · แทน lexical predicate ของ `DESTINATION/ORIGIN/THEME` ด้วย edge ค่าเท่ากันจากอีก Analysis และ snapshot ที่ compile แยกกันแต่ digest เท่ากัน. Argument/Relation ของ A คงเดิม | B1 ต้องปฏิเสธ predicate ที่ยืมมา. AB/BA เลือก A และ B เดี่ยวไม่มี assertion. A01 และ A06 คง controls ของ grounded role, missing predicate และ foreign Relation ตามแถวเดิม |
| P0-A09 | `MUTATED_EVIDENCE` · ใช้ predicate ของ owner เดิมเป็น argument evidence เพียงชิ้นเดียว โดยคง Role และ phrase | Reject B / AB / BA สำหรับทั้งสาม Role. A คง argument และ focus |
| P0-A10 | `PUBLIC_PIPELINE` และ `MUTATED_EVIDENCE` · ใช้ resource สมมติให้รูปคำเดียวมี grounded `MOVE/DESTINATION` และ `VERB/THEME` ใน construction เดิม. ส่ง B ของ THEME ที่ประกาศ Role เดิมของ A โดยคง predicate/argument ของ B | แต่ละ path มีสิทธิ์ role ของตนและทั้งคู่ทำให้ผลรวมกำกวมได้ก่อน mutation. หลัง mutation ปฏิเสธ B และเลือก A ใน AB/BA |
| P0-C09 | `MUTATED_EVIDENCE` · เพิ่ม lexical tail SPACE + UNKNOWN นอกทุก Act โดยคง Role, Reference, fragment envelope และ lexical coverage ของ path. ใช้สอง records จาก parses แยกกันบน source ที่มี tail เดียวกัน | ทั้งสอง records ไม่ครบใน source นี้. B1 ปฏิเสธและ intake งด assertion ทั้งสองลำดับ. Source คู่ควบคุมที่ท้ายเป็น whitespace ล้วนคง A |
| P0-C10 | `PUBLIC_PIPELINE` และ `MUTATED_EVIDENCE` · source มี two unresolved fragments. คู่แข่งทำเนื้อหาของ fragment ที่สองหายโดยไม่แตะ fragment แรก | เก็บ A ที่มีสอง fragment records และคง `PARTIAL/COMPLETE` กับ `UNRESOLVED_DEPENDENCY` ใน AB/BA. ไม่มี assertion. คง legacy diagnostic span ตามผลควบคุม |
| P0-C11 | `PUBLIC_PIPELINE` · internal/trim whitespace กับจุดที่เป็น boundary และช่อง tail ของ assessment ที่ใช้ `!` เทียบกับ `?` | Non-operand tail คง typed focus และ classification ของ boundary แยกต่างหาก. เมื่อ tail เปลี่ยน clause เป็นคำถาม ห้าม Realizer สรุปเป็น direct asserted assessment |
| P0-C12 | `MUTATED_EVIDENCE` · canonical reorder control จาก C07. สลับ NFC-to-RAW origins สองตำแหน่งที่มีค่า distinct โดยคง span, union และ shared group metadata | B1 และ intake ปฏิเสธ view ที่ mapping ผิด. สลับสอง record บน view เดียวกันเป็น AB/BA. Handoff คง verdict และ ABSTAIN; view ไม่เสียยังรักษา focus |
| P0-C13 | `SYNTHETIC_TYPED_FIXTURE` · TextView จริงที่มี shared canonical group `\u0344` นอก assessment. `PUBLIC_PIPELINE` · เทียบ canonical Thai fragment สองรูปที่ construction เดิมอนุญาต | subspan ธรรมชาติได้ UNAVAILABLE และทั้งกลุ่มได้ COVERING ครบ โดย assessment coordinates ยัง EXACT. Thai control ทั้งสองรูปคง independent Frame และ Realizer 1 ครั้ง. การประกอบ fragment ที่มี `\u0344` โดย Public Grammar เป็น `NOT_TESTED` สำหรับเส้นทาง assertion นี้ |
| P0-R02 | `PUBLIC_PIPELINE` และ `MUTATED_EVIDENCE` · เทียบ complement-only snapshots ที่ Entry เท่ากันและไม่มี THEME_REQUIRED. รันทั้งสองทิศ clause และสองลำดับ snapshots. ส่ง licensed reference กลับเข้า inactive intake ที่ใช้ Entry จริงจาก inactive snapshot | มี complement ได้ THEME; ไม่มีได้ UNSUPPORTED ทั้ง Public และ injected. Licensed replay คง owner และหลักฐานจาก snapshot เดิมหลังรัน inactive. R01 แยก contrast ที่เปลี่ยน sense arguments |
| P0-R03 | `PUBLIC_PIPELINE` · resolve digest ของ authority จาก proof เดิมหลังวิเคราะห์ข้อความเดียวกันด้วย snapshot อื่น | Digest คง snapshot ของ owner เดิม. Contract Repair เคยรายงาน `BLOCKED_DEPENDENCY`; Closure ตรึงการขาด diagnostic path เป็น Expected RED ระดับ method. ผล behavior ของ R02 แยกจาก trace |
| P0-R04 | `PUBLIC_PIPELINE` · เพิ่ม predicate form สมมติใน RAM โดยเปลี่ยนเพียง `MOVE/DESTINATION` ↔ `MOVE/ORIGIN` แล้วเทียบ construction ที่มีและไม่มี «จาก» | Role ถูกต้องตาม resource และ cue ทั้งสองทิศ clause และสองลำดับ snapshots. แขนที่ license ไม่ตรงงด assertion |

เทสต์ assertion ในขอบ typed independent ใช้ [Semantic Oracle](thai-pilot-r36-s2-p0-fragment-contract.md#semantic-oracle). การตรวจ synthetic fixture ใน C13 ไม่ใช่หลักฐานว่า Public Grammar ประกอบ argument ที่มีเครื่องหมาย Unicode แปลกทุกชนิดได้.

## Contract Closure Delta

| ID | Provenance และ contrast | Expected Behavior |
| --- | --- | --- |
| P0-F01 | `SYNTHETIC_TYPED_FIXTURE` · «เขาไม่ดี.ซซซ» ตาม Frozen Coordinate Oracle | RAW/NFC เดิม, จุด `[8,9)` และ UNKNOWN «ซซซ» `[9,12)` ต้องเป็น EXACT. ตรวจพิกัดโดยตรงแยกจากการให้สิทธิ์ Role |
| P0-F02 | `SYNTHETIC_TYPED_FIXTURE` และ `MUTATED_EVIDENCE` · บังคับส่ง Frozen shape ที่ประกาศ THEME หรือ ORIGIN จาก bare OOV | B1 ปฏิเสธทั้งสอง Role. AB/BA ของสอง invalid records บน source เดียวกันคง UNSUPPORTED และ Realizer 0. Forced handoff ของแต่ละ Role คง PARTIAL และ Plan ABSTAIN |
| P0-F03 | `PUBLIC_PIPELINE` กับ compiled synthetic resource และ `REAL_LEXICAL_INJECTED` · สอง licensed paths ใช้ THEME และ ORIGIN บน source เดียวกัน | Public คง AMBIGUOUS และไม่เรียก assessment Realizer เมื่อทั้งคู่แข่งกัน. Forced shared handoff ตรึง projection ทีละ Role, คง PARTIAL พร้อม proofs แยกราย owner ใน AB/BA และ Realizer 1 ครั้งเฉพาะ assessment |
| P0-C14 | `PUBLIC_PIPELINE` และ `MUTATED_EVIDENCE` · ย้าย licensed fragment ที่มี OOV ไปก่อน/หลัง independent focus และตัด OOV หนึ่งช่วงจาก unknown envelope ของคู่แข่งบน source เดียวกัน | Canonical path คง grounded evidence, boundary, whitespace และ OOV. B1/AB/BA ปฏิเสธ record ที่มี gap และ A ยังคง PARTIAL พร้อม independent focus. C09 คงการปฏิเสธ OOV หลัง Act ท้ายสุด และ C03/C11 คง deleted unknown/punctuation controls |
| P0-R05 | `PUBLIC_PIPELINE` · Resource-only A/B ระหว่าง predicate valency และ complement-only license. ตรึงข้อความ, Runtime และรูปคำ; สลับลำดับ snapshots | สอง arms มี THEME ที่ถูกต้องและ retain headless Reference. Proof แต่ละชุดต้อง resolve snapshot digest, owned predicate, exact license, valency, complement records และ argument reference ของ owner เดิมหลังประเมินอีก snapshot. Trace ที่หายเป็น Expected RED |
| P0-S01 | `PUBLIC_PIPELINE` · สลับ target เป็น SPEAKER, ADDRESSEE และ THIRD_PARTY ใน direct negative independent assessment | ทวน input attribution จาก owner, target จาก owned subject, quality, predicate negation, DIRECT/ASSERTED และ Role ที่ยัง unresolved. Realizer รับ Frame ที่ผ่าน proof เพียงหนึ่ง. Surface Text แยก Human Evaluation |

C06–C08 และ C12–C13 คง oracle ของ RAW/NFC เดิม โดยเฉพาะการแยก mapping ผิดที่ยังคง span/union จาก natural UNAVAILABLE. Closure เพิ่ม tests ใน module แยกและเปลี่ยน R03 เฉพาะการจำแนก missing trace; P0 เดิม 19/120 และ Contract Repair 11/78 คง denominator เดิม. [Closure tests](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py) · [Before/After และผลตรวจ](../reports/thai-pilot-r36-s2-p0-contract-closure.md)

## Non-Frozen Fixture Delta

| ID | Provenance และ contrast | Frozen Expected Behavior ของ Delta |
| --- | --- | --- |
| NF-F01 | `SYNTHETIC_TYPED_FIXTURE` · TextView known answer เดิม งดสร้าง Candidate | «ซซซ» `[9,12)` EXACT ใน RAW/NFC และ boundary `[8,9)`. Scope ของเทสต์คือ coordinate oracle |
| NF-A01 | `PUBLIC_PIPELINE` · three grounded roles จาก foundation snapshot ในสองลำดับ clause | คง `PARTIAL/COMPLETE`, headless Reference และ independent negative assessment. Realizer 1. Predicate, actor, aspect, cue และ argument ย้อน source/selected owner ได้ |
| NF-A02 | `MUTATED_EVIDENCE` · Rotate Role ของ lawful records | B1 ปฏิเสธและ intake ตัด B ก่อน ranking ทั้ง AB/BA. B เดี่ยวงด assertion |
| NF-A03 | `MUTATED_EVIDENCE` · ละ predicate หรือแทนด้วย equal-valued head จากอีก Analysis ที่ใช้ snapshot เดียวกัน | Reject B ทั้งที่ remaining source และ Role ยังตรงเดิม. AB/BA คง A และ proof เจ้าของ |
| NF-A04 | `MUTATED_EVIDENCE` · Foreign direct argument evidence, foreign nested argument Lexemes, missing direct evidence และ incomplete direct argument | Reject B ใน B1/intake. AB/BA ใช้เฉพาะ owned Argument Evidence ของ A. Candidate เดี่ยวที่ argument ไม่ครบงด assertion |
| NF-A05 | `MUTATED_EVIDENCE` · Foreign Frame/endpoint Act ที่ handoff และ foreign Relation ที่ intake | B1 และ Planner งด assertion สำหรับ handoff ที่ยืม record. Foreign Relation ไม่แข่งขันทั้ง AB/BA |
| NF-A06 | `MUTATED_EVIDENCE` · Re-register lawful record กับ `AnalysisOrigin` ที่มีเฉพาะ view/turn โดยไม่ผูก snapshot | Origin ใหม่ไม่มีสิทธิ์. Intake และ B1 ปฏิเสธ; forced Planner คง PARTIAL และ Realizer 0. Public owner เดิมยังมี proof |
| NF-H01 | `REAL_LEXICAL_INJECTED` · duplicate การประเมิน path จริงโดย Grammar ใน analysis เดียวกัน ใช้ registration เดิม ทั้งสอง owner เก็บแยกด้วย identity | Normal arbitration เก็บ representative กับ equivalent owner. Controlled Shared PARTIAL เลือกสอง owner ที่ได้รับการตรวจและตรึง projection ทีละราย. AB/BA คง Realizer 1 และ proof แยกต่างหาก |
| NF-R06 | `PUBLIC_PIPELINE` · Real READ snapshot A/B ถอนเฉพาะ complement rows ใน RAM; Entry เท่ากัน. สลับ clause และ snapshot order | Active คง THEME, inactive UNSUPPORTED. Trace ของ active proof หลังรันอีก snapshot ต้องตรวจ digest, predicate, license, valency, used complement rows และ owned Reference ได้. Trace ที่หายเป็น Expected RED. R03 คงเดิม |
| NF-C15 | `PUBLIC_PIPELINE` และ `MUTATED_EVIDENCE` · Real THEME มี OOV ก่อน/หลัง focus; gap, truncation และ deletion โดยคง lexical path | Public coverage คง independent focus; B ผ่านไม่ได้ที่ B1/intake ทั้ง AB/BA. Source coverage ตรวจ aggregate และ owner record ของ A |
| NF-C16 | `PUBLIC_PIPELINE` และ `MUTATED_EVIDENCE` · Licensed punctuation/whitespace กับ OOV ที่ถูกทิ้งนอกทุก Act | Whitespace และ non-operand punctuation คง focus. คำถามงด assertion. OOV tail ที่ยังไม่มี coverage แม้มี edges ต้องทำให้ทั้งสอง incomplete records ไม่ได้สิทธิ์ใน AB/BA |

Delta อยู่ใน module ใหม่และไม่ import Frozen fixture helpers. ชุด P0 เดิม, Repair และ Closure รันซ้ำตามเดิม. [Executable Delta](../tests/test_thai_pilot_r36_s2_p0_nonfrozen_fixtures.py) · [ผลตรวจ](../reports/thai-pilot-r36-s2-p0-nonfrozen-fixtures.md)

## Existing Regression Oracles

| สัญญาหรือ Case เดิม | ขอบที่ตรวจร่วม |
| --- | --- |
| GC-C01/C02, GC-G01/G02/G04, GCX-B01/B02 และ M3-G01/B01 | ลำดับ clause, spacing, bare OOV, ownership และ boundary invariants |
| GC-H01/H02/H03 และ GC-J01/J02/J03, S2-N05, S2-R01/R04/R06 | Shared PARTIAL, stale/foreign/missing owner, Realizer, independent focus, publication/memory |
| GC-I03, M2-R01, M3-R01 | Resource-only QUALITY/LINK และ controls ของกลไกเดิม |
| FGI-L01/L02/C01/P01 | bare OOV จาก path จริง, role relabel, coverage gap และการเรียก Realizer หลังข้าม intake |
| FGI-M01/O01/A01/X01 | แยก RAW ของ reference, nested constituent ownership, legacy coordination endpoints และ resource control ของ audit เดิม |
| R35-A2/A3, S1-A02 และ S1 decoder S01–S03 | Independent counted acquisition, search limit baseline RED เดิม และ typed decoder ที่ยัง skip |
| Frozen S1-B05, legacy reverse control, CAUSE, quote, hypothetical และ question | construction เดิม รวม legacy unknown ที่ครอบจุดตามผลเดิม |

[Final GC Matrix](thai-pilot-r36-s2-grammar-composition-test-matrix.md) · [S2 Matrix](thai-pilot-r36-s2-test-matrix.md) · [Foundation Integrity Audit](../reports/thai-pilot-foundation-integrity-test-first.md) · [Milestone 3 regression](../reports/thai-pilot-r36-s2-milestone-3-partial-boundary-integrity.md#test-first-redgreen-และ-regression)
