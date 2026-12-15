# TASK-022-R36-S2 — Grammar Composition Behavioral Contract

**DOCUMENT-ONLY · `PROPOSED_FOR_OWNER_REVIEW`**

## Scope and baseline

ข้อเสนอนี้ให้ Experimental Pilot ใช้ความสามารถ S1 ประกอบ assessment ภายใน clause ย่อยที่มีสิทธิ์ตามโครงสร้าง ขยายเฉพาะ Grammar และการส่ง proof ของกรอบที่ประกอบได้ เกณฑ์ Planner หลาย Frame, wire format, Publication, Structured Memory และ Production ใช้สัญญาเดิม งานรอบนี้มีเฉพาะเอกสารและรอ Owner กับ ChatGPT ตรวจรับก่อน Test-first RED. [Final Test Matrix](thai-pilot-r36-s2-grammar-composition-test-matrix.md) · [Frozen S1](thai-pilot-r36-s1-grammar-contract.md) · [Frozen S2](thai-pilot-r36-s2-contract.md)

ใช้ผล `PUBLIC_GRAMMAR_ASSESSMENT_COMPOSITION_AUDIT_READY_FOR_OWNER_REVIEW` ที่ส่งในบทสนทนาเป็นหลักฐานหลัก ตัวอย่าง `เขาไม่ดี` สร้าง typed `ATTRIBUTE/QUALITY` ผ่าน B1 ส่วน `เขาไม่ดีและผมดี` หยุดใน Grammar แม้ lexical path ครบ ทั้งสองทิศของคู่ assessment กับ `ผมไปร้านกาแฟมา` เข้า COMPOSITION แต่ยัง `UNSUPPORTED/COMPLETE` ใน Public Analyzer ผลสร้าง Candidate ได้จากการทดลองเรียก `_sequence()` กับตัวประเมิน direct clause แยกจาก Public Analyzer และไม่ใช่ผล end-to-end. [ขอบ Public Grammar ที่บันทึกไว้](../reports/thai-pilot-r36-s2-shared-partial-ownership.md#change-integrity-และขอบตรวจรับ) · [Public Analyzer](../experiments/thai_pilot/__init__.py#L489) · [Grammar dispatch](../experiments/thai_pilot/grammar.py#L1211)

| ขอบที่เสนอ | เงื่อนไขอนุญาต |
| --- | --- |
| Standalone clause | ใช้ policy และ feature switches เดิมสำหรับ top-level `DIRECT/ASSERTED/STATE` รวม grounded shape, optional licensed tail และข้อยกเว้น legacy ของ S1 |
| Complete coordinated clauses | รับสอง clause ระดับบนสุดเมื่อทาง `_sequence()` ประกอบ `COORDINATION` จาก grounded coordination link หรือ punctuation candidate แบบจุดที่ผ่านกติกาเดิม ทั้งสองด้านต้อง complete มี `DIRECT/ASSERTED`, หนึ่ง `STATE` กับหนึ่ง Frame ต่อด้าน และอย่างน้อยหนึ่ง typed assessment ตาม shape ของ S1 |
| Independent assessment กับ unresolved fragment | รับหนึ่ง assessment `DIRECT/ASSERTED/STATE` กับหนึ่ง `PARTIAL_ARGUMENT` ที่มี predicate ที่ license argument role, `UnresolvedReference` และช่วง unknown ของตน โดย argument ยังไม่มีค่าที่ยืนยันได้ ใช้ branch clausal ที่ให้ `DISCOURSE_BOUNDARY/INDEPENDENT` เมื่อสองด้านแยกได้จริง โดยจุดเป็น boundary cue ส่วนผลรวมยังเป็น `PARTIAL/COMPLETE` |
| Construction อื่น | คงเส้นทางเดิม รวม `PARTIAL_AFFECT`, R35 graph-backed partial, `SHARE`, question, dependency ข้าม clause และ chain เกินสอง clause ข้อเสนอนี้เพิ่ม typed assessment ให้เฉพาะสอง construction ด้านบนและคงสิทธิ์ของ standalone เดิม |

สิทธิ์ของสอง construction พิจารณาจากผล parse ของแต่ละด้าน `ผมไปตลาด` ได้ `SUPPORTED/COMPLETE`, `MOVE/DESTINATION` และ Act `SHARE` เมื่อจับคู่กับ `เขาดี` จึงคง Frozen S1-B05 `UNSUPPORTED/COMPLETE` ส่วน `ผมไปร้านกาแฟมา` ได้ `PARTIAL/COMPLETE`, Act `PARTIAL_ARGUMENT`, unresolved role `DESTINATION` และ Frame ว่าง จากทาง argument fragment เดิม Metadata นี้ทำให้ `GC-C01` เสนอทาง independent assessment ได้โดยคงนโยบายของ `SHARE` เดิม. [Frozen S1-B05](thai-pilot-r36-s1-grammar-contract.md#final-test-matrix) · [Unresolved argument และ role](../experiments/thai_pilot/grammar.py#L1019) · [Argument fragment](../experiments/thai_pilot/grammar.py#L1096)

## Clause context and evidence

Clause Evaluator ที่ใช้ร่วมกันรับ context ต่อ clause และประเมินสิทธิ์ก่อนสร้าง typed reading ทาง standalone และ nested ที่ได้รับอนุญาตใช้กลไก bind subject, predicate, complement และ NEG เดียวกัน Parent construction เป็นผู้ให้ขอบที่ Grammar ตรวจแล้ว การขาด policy หรือความกำกวมที่กระทบ assertion ใช้เส้นทางเดิมหรือหยุดการสร้าง assessment ตามหลักฐาน ชื่อในตารางระบุหน้าที่ของข้อมูลโดยเปิดให้ Owner ตรวจรูปแทนในรอบ implementation.

| ข้อมูลที่ต้องส่ง | Behavioral invariant |
| --- | --- |
| Clause boundary และ parent construction | ระบุช่วง clause บน lexical path จริง และ cue ที่แบ่ง endpoints ระบุ standalone, coordination, independence หรือ embedded construction ที่เกี่ยวข้อง แยก separator ออกจาก semantic slots แม้ Frame เดิมเก็บ punctuation เป็น tail evidence |
| Scope, modality และสิทธิ์ assert | ระบุ scope และ modality ของ clause พร้อมขอบจาก parent อนุญาต assessment ใหม่เฉพาะแถว direct ที่รับรองและ Act `STATE` ขอบของ parent มีผลทั้งตอนประกอบและตรวจ proof ห้ามทิ้ง marker เพื่อเปิดสิทธิ์ |
| Attribution และ proposition source | คงผู้ส่ง turn, ผู้กล่าวใน proposition และผู้ถูกประเมินแยกกัน สำหรับ direct assertion ในขอบนี้ source คือผู้กล่าวของ turn ส่วน `SPEAKER`, `ADDRESSEE`, `THIRD_PARTY` หรือ noun อ้างจาก subject edge ของ clause เดิม ห้ามยืม subject จากอีก clause หรือ ContextCue เพื่อช่วยให้ parse ผ่าน |
| Licensed meaning และ NEG | คง quality sense, lexical label, role binding และ assessment attachment `CLAUSE_PREDICATE` ที่ลบมี clause polarity ลบและ `negates=PREDICATE` ส่วน `ROLE_COMPLEMENT` ที่ modifier ลบคง clause polarity บวกและผูก NEG กับ quality หลัง role head การปฏิเสธก่อน copula ของ bare role คง legacy role predicate NEG |
| Relation และ endpoint Acts | ใช้ licensed link หรือ punctuation จาก path เจ้าของพร้อม kind, qualifier และ endpoints ที่ย้อนถึง Act instances ของ Candidate เดียวกัน การประกอบเก็บ Frame, Act, Relation, cue และหลักฐานเดิมไว้หรือปรับ locator ตามดัชนีของ Candidate โดยตรวจ identity หลังปรับ |
| Unknown และ fragment | เก็บช่วงและ role ของ fragment ตามหลักฐานอย่างครบถ้วน แยก boundary cue จากช่วง unresolved และตรวจ dependency ก่อนยืนยัน focus การรู้จักรูปคำหรือพบ lexical prefix ยังไม่อนุญาตให้ปิด clause |
| RAW/NFC mapping | อ้าง TextView เดียวกับ Analysis และใช้ half-open code-point spans ตาม S2 ตรวจ mapping ของ subject, NEG, copula, role head, quality, particle และ cue เมื่อมี ห้ามคัดลอกพิกัด RAW จาก NFC ในกรณีที่ mapping ต่างกัน คง `UNAVAILABLE` ตาม oracle เดิมเมื่อเหมาะสม |
| Candidate และ source ownership | Clause reading ใช้ evidence ของ path ปัจจุบัน Candidate ที่เสนอให้ Arbitration ได้ identity ภายใน Analysis และ Turn/Invocation ก่อน Admission และ semantic grouping การใช้ locator, semantic key หรือ span ต้องมี owner binding ก่อนทุกครั้ง |

[Frame และ Candidate schema](../experiments/thai_pilot/model.py#L53) · [S2 Field Mapping](thai-pilot-r36-s2-contract.md#2-frame-to-plan-field-mapping)

## Boundary and relation selection

1. เมื่อ `_sequence()` พบ punctuation `.` ที่ผ่าน guard ของตัวแบ่งและมีส่วนถัดไป ระบบเก็บจุดเป็น tail ของฝั่งซ้ายและตั้ง pending `COORDINATION` สำหรับ punctuation path จุดให้พิกัด boundary และสิทธิ์พิจารณา path นี้ การได้ Relation ยังขึ้นกับ readings และ parent branch. ตัวเชื่อม `และ` ใช้หลักฐานอีกชนิดคือ grounded `LINK/COORDINATION` (`s.096`) ระหว่างสอง Acts.
2. `_combine()` จึงสร้าง `COORDINATION` (ไม่มี qualifier, `0→1`) เมื่อ parent sequence ประกอบ readings ของทั้งสอง endpoints ได้ตามทางเดิม ชนิดนี้บันทึกการจัดคู่ clauses ตามโครงสร้างและลำดับข้อความ จึงใช้ได้กับคู่สมบูรณ์แบบมีหรือไม่มี conjunction และยังแยก cue สองชนิดได้จาก evidence เดิม Relation นี้ไม่มีสิทธิ์อนุมานเหตุ ผล ลำดับเวลา หรือ independent focus. เงื่อนไข complete `DIRECT/ASSERTED` หนึ่ง `STATE` และหนึ่ง Frame ต่อด้านใช้จำกัด **typed extension ที่เสนอ** ส่วน `clause_link_allowed()` ปัจจุบันไม่มี guard เฉพาะ `COORDINATION` แบบนั้นสำหรับ legacy paths.
3. Clausal branch ใช้จุดเดียวกับ fragment ที่มี unknown, `UnresolvedReference` และ `PARTIAL_ARGUMENT` คู่กับด้านที่มี Act เดียวและ direct Frame เพื่อประกอบ `DISCOURSE_BOUNDARY/INDEPENDENT` (`0→1` ตามลำดับข้อความ) การยืนยัน independent assessment ยังต้องผ่าน B1 โดยหน้าที่ของ endpoints และ proof กำหนดว่า `STATE` ฝั่งใดเป็น focus. ตรวจ `_relation_cue_matches()`, kind, qualifier, พิกัด RAW/NFC และ identity ของ cue และ Acts ใน Candidate เดียวกัน หากไม่มี licensed role หรือ Relation ยังเป็น `UNRESOLVED_DEPENDENCY` ให้คงการงดยืนยันตามขอบเดิม.

Public `analyze()` ให้ `UNSUPPORTED/COMPLETE` ทั้ง `เขาไม่ดี. ผมเป็นครู` และ `เขาไม่ดี และผมเป็นครู` โดยไม่มี Candidate, Act หรือ Relation. เมื่อใช้ `_sequence()` แยกชั้นกับ callback ที่ให้ direct clause readings ทั้งคู่เข้าสู่ parent sequence แบบ complete ได้สอง `STATE`, `COORDINATION 0→1` และ B1 รับ assessment ฝั่งซ้ายด้วย cue และ endpoints ของ owner เดียวกัน. Public controls `หนังสือดี. ผมเป็นครู` และ `หนังสือดี และผมเป็นครู` ให้ relation และ Acts โครงสร้างเดียวกันผ่าน legacy Frames. ส่วน Public control `เขาเป็นครู. ผมไปร้านกาแฟมา` และคู่สลับได้ `DISCOURSE_BOUNDARY/INDEPENDENT` กับ unresolved argument ตาม clausal branch. [พิกัดรายแขนใน Matrix](thai-pilot-r36-s2-grammar-composition-test-matrix.md#b-การประกอบ-assessment-ใน-clause-ย่อย) · [Sequence branches](../experiments/thai_pilot/grammar.py#L1120) · [สร้าง Relation](../experiments/thai_pilot/grammar.py#L895) · [Cue admission](../experiments/thai_pilot/assessment_binding.py#L266) · [Endpoint และ boundary admission](../experiments/thai_pilot/assessment_binding.py#L320)

## Scope policy

| Scope หรือ construction | เกณฑ์ในข้อเสนอนี้ | ผลที่ต้องรักษา |
| --- | --- | --- |
| `DIRECT/ASSERTED` | ใช้ทั้ง standalone และ clause ย่อยในแถวที่อนุญาตเมื่อ subject, licensed sense, operand, boundary และ source ตรวจได้ | Assessment เก็บ proposition และ attribution ตาม Frame ของ clause นั้น |
| `QUOTED` | คง rule และ scope ของ quote เดิม รวม `REPORT/SAY` กับ inner Frame ที่รองรับ | ผู้ส่ง turn และ quoted speaker แยกกัน `ผม` ใน quote ไม่อ้างผู้ส่ง turn โดยอัตโนมัติ |
| `HYPOTHETICAL` | คง antecedent และ consequent พร้อม modality ภายใน | `ASSERTED` ภายใน hypothetical เป็นข้อมูลที่ยังอยู่ใต้สมมติฐานและไม่มีสิทธิ์ direct assertion |
| `QUESTIONED` | คง marker เช่น `ไหม` หรือ `?` และ legacy question behavior | ไม่แปลง NEG ในคำถามเป็นคำประเมินที่ผู้ถามยืนยัน และไม่ทิ้ง marker เพื่อสร้าง `STATE` |
| Reported opinion | คง report/`CONTENT_LINK` ตามเดิม กลุ่มนี้เป็นขอบ construction เชิงตรรกะ ไม่มีการเพิ่มค่า enum ของ `Frame.scope` | `ผมว่าเขาดี` และ unquoted reporting ที่ยังไม่รองรับคง `UNSUPPORTED/COMPLETE` ไม่เปลี่ยนความเห็นที่รายงานให้เป็นคำยืนยันจากผู้ส่ง turn |
| Causal / reason | คง legacy CAUSE และ reason fragment ที่รองรับ สำหรับการประกอบ CAUSE ใน Pilot ปัจจุบัน `clause_link_allowed()` ต้องได้สอง Frames แบบ `DIRECT/ASSERTED` และผลฝั่งซ้ายบวก ส่วนฝั่งเหตุอาจเป็นลบ ให้รักษา guard นี้ในขอบงานและใน probe แยกชั้น | CAUSE ใช้ source ฝั่งเหตุ → target ฝั่งผล ส่วนคำอธิบายเหตุ standalone ที่รองรับเป็น `EXPLAIN_REASON`, `REASON_FRAGMENT` และไม่มี Relation สอง endpoint การที่ `simple()` รับ `DIRECT` ชั่วคราวไม่ได้ให้สิทธิ์ outer construction สร้าง direct assertion |

[Quote, condition และ reason callers](../experiments/thai_pilot/grammar.py#L1238) · [Reason fragment](../experiments/thai_pilot/grammar.py#L854) · [Relation semantics](../experiments/thai_pilot/grammar.py#L1104)

Frozen controls `เหนื่อยเพราะวิ่งมา` และ `วันนี้ไปกินข้าวเพราะเป็นวันหยุด` ยัง `SUPPORTED/COMPLETE` พร้อม `CAUSE 1→0` ส่วน `เพราะเหนื่อย` ยัง `SUPPORTED/COMPLETE` พร้อม `EXPLAIN_REASON` และ `FEEL/TIREDNESS/REASON_FRAGMENT`. `เขาดีเพราะผมไม่ดี` ยังไม่มี nested typed reading ใน Public Analyzer แต่เมื่อส่ง direct clause readings ให้ sequence แยกชั้นจะผ่าน guard และ B1 ด้วย CAUSE เดิม. `เขาไม่ดีเพราะผมดี` ยังตก guard แม้ probe ส่ง readings ครบเพราะผลฝั่งซ้ายลบ เงื่อนไขนี้กำหนดขอบเส้นทางของ Pilot ปัจจุบันเท่านั้น สัญญานี้ไม่สรุปความหมายทั่วไปของเหตุที่มีผลเป็นลบในภาษาไทย. `เพราะเขาไม่ดี` เข้าขอบ reason ที่หา inner reading ไม่ได้ จึงยังไม่มี `REASON_FRAGMENT` ใน Public baseline. [แขนของ GC-C03](thai-pilot-r36-s2-grammar-composition-test-matrix.md#c-coordination-และ-independent-boundary) · [Frozen R8 CAUSE endpoints](../tests/test_thai_pilot_r8.py#L91) · [Frozen R17 CAUSE และ reason](../tests/test_thai_pilot_r17.py#L86) · [Typed CAUSE regression](../tests/test_thai_pilot_r36_s2_final_integrity.py#L177)

การเปลี่ยน `QUALITY` เป็น grounded sense ให้สิทธิ์เฉพาะชั้น Licensing. `_tail()` เก็บผลว่ามี `POLAR`/`?` และตัวประกอบ assessment ใช้ผลนั้นกัน direct assertion ก่อนสร้าง Frame. Baseline `ฉันสุภาพไหม` พบ `สุภาพ` ใน vocabulary กับ grounded `ไหม` แต่ไม่มี Pilot quality sense สำหรับรูปนั้น `ฉันดีไหม` มี grounded quality ครบแล้วยัง `UNSUPPORTED/COMPLETE` ส่วน `หนังสือดีไหม` คง legacy noun quality `QUESTIONED`. ข้อเสนอ Resource-only A/B คง `ไหม`, question policy และ Planner เดิมทั้งสอง snapshot การรองรับ question construction ใหม่ต้องอาศัยหลักฐานและการอนุมัติแยก. [Question tail](../experiments/thai_pilot/grammar.py#L54) · [Assessment guard](../experiments/thai_pilot/grammar.py#L451) · [Legacy noun question](../experiments/thai_pilot/grammar.py#L518)

## Partial understanding and boundaries

1. ใช้ lexical cue ที่อยู่ใน path เจ้าของและ Relation ที่อนุญาตตาม construction ตรวจก่อนว่า `source` และ `target` resolve ไปยัง Act เจ้าของจริงและมีหน้าที่ตรงกับ relation เดิม จุดที่เกิดเป็นส่วนหนึ่งของ token อื่นหรือ punctuation ที่ไม่ได้รับอนุญาตใช้เป็น boundary ไม่ได้.
2. คำนวณ unresolved span จาก fragment โดยกันพิกัด cue ออกในทั้ง RAW และ NFC คงเนื้อหา unresolved ทั้งหมดไว้ การที่ Act หรือ Frame เดิมเก็บจุดเป็นหลักฐาน tail ทำได้เมื่อพิกัดและ kind ชัดเจน และจุดยังไม่ถูกนับเป็น unknown หรือ operand. B1 ต้องปฏิเสธกรณี unknown ทับ cue, กล่าวอ้าง relation ผิด endpoint หรือใช้ cue คนละ owner.
3. สร้าง `PARTIAL/COMPLETE` ที่อนุญาต independent focus เมื่อมี fragment role ที่รองรับ, ขอบ clause และ owned assessment ที่ยืนยันได้โดยอิสระ หาก unknown อาจเปลี่ยน target, predicate, NEG operand, modality หรือ scope ของ focus ให้หยุดยืนยันและคง uncertainty ของ Analysis. OOV ลอย ๆ ที่อยู่ข้าง clause ที่อ่านได้ยังคง unsupported ในขอบนี้.
4. กรณี shared focus ให้แต่ละ selected owner พิสูจน์ proposition เดียวกันจากหลักฐานของตน ตรวจ projected Frame และ relation กับ Projection Owner เดิมก่อนใช้ B1 ห้ามรวมหลักฐานคนละ owner เพื่อเติมเงื่อนไขที่ขาด ฝั่ง Planner อาจงดยืนยันเมื่อ proof ไม่ผ่านโดยคง Analysis Verdict, unknown และทางเลือกที่บันทึกไว้.

Public `เขาไม่ดี. ผมไปร้านกาแฟมา` ยัง `UNSUPPORTED/COMPLETE` รายงาน lexical unknown `[14,18)` โดยไม่มี composed Candidate หรือ Relation ส่งถึง B1. ใน probe แยกชั้น `_sequence()` ได้ `STATE [0,9)` กับ `PARTIAL_ARGUMENT [10,24)` และ Candidate unknown `[10,24)`. B1 รับ proof ของ assessment ฝั่งซ้ายร่วมกับ Relation `DISCOURSE_BOUNDARY/INDEPENDENT 0→1` ที่ใช้จุด `[8,9)` และ Act instances ของ owner เดียวกัน. พิกัดทั้งหมดใน trace นี้เป็น RAW=NFC. [Independent focus](../experiments/thai_pilot/sufficiency.py#L21) · [Boundary admission](../experiments/thai_pilot/assessment_binding.py#L352)

Predicate `ไป` ให้ role `DESTINATION` และ `มา` ให้หลักฐาน aspect แต่ `UnresolvedReference` ยังมี status `UNRESOLVED` และไม่มี nominal head. พบ `ร้านกาแฟ [14,22)` ใน vocabulary โดยที่ `ร้านกาแฟ` และ `ร้าน` ไม่มี exact entry ใน Pilot Knowledge ของ probe นั้น. ส่วนที่ owned proof เก็บเป็น unresolved `ร้า [14,17)` กับ `น [17,18)` และ grounded `กาแฟ/s.140 [18,22)` เป็น lexical constituent. การขาด lexical licensing สำหรับ nominal เต็มคือข้อจำกัดที่พบในการผูกค่าให้ `DESTINATION` บน path นี้ ส่วน Grammar gap ที่แยกกันคือ Public ยังไม่ประกอบ assessment ฝั่งที่มี evidence ครบเข้ากับ fragment. B1 รับเฉพาะ proof ของ assessment และขอบอิสระ ไม่มี MOVE Frame หรือค่าปลายทางที่ยืนยันจาก fragment. [การหา role ของ argument](../experiments/thai_pilot/grammar.py#L1019) · [การเก็บ unresolved constituents](../experiments/thai_pilot/phrases.py#L193)

ในทิศกลับ `ผมไปร้านกาแฟมา. เขาไม่ดี` probe เก็บ unknown `[0,15)` ทับจุด `[14,15)` และได้ `INVALID_INDEPENDENT_BOUNDARY`. รายงาน Audit เดิมบันทึกว่า B1 ผ่านเมื่อแยกเฉพาะ unknown เป็น `[0,14)` โดยคง cue เดิม ข้อเสนอกำหนดการแยกพิกัดก่อน admission ของ typed assessment ที่จะเพิ่มเท่านั้น ส่วน legacy control `ผมไปร้านกาแฟมา. เขาเป็นครู` ยังให้ unknown `[0,15)` และคง Expected Results เดิม. [Boundary admission](../experiments/thai_pilot/assessment_binding.py#L352)

## Ownership, arbitration, cache and budget

- **Candidate admission** ใช้ `CandidateOwner` ที่ผูกกับ Turn/Invocation และ Analysis จริงก่อน semantic grouping ตรวจ Frame, Act, Relation และ exact source path ก่อน Candidate มีสิทธิ์แข่งขัน Candidate Identity คงข้าม permutation ภายใน Analysis เดียวกัน รวมกรณีที่สอง Candidates มี semantic key และ spans เท่ากัน.
- **Semantic grouping** ความต่างของ target/holder, predicate, licensed sense, attachment, NEG operand, polarity, scope, modality, attribution หรือ relation ที่เปลี่ยน proposition ต้องคงเป็นความต่างทางความหมาย ถ้าเทียบเท่ากันให้คงทะเบียน proof ราย Candidate ตาม S2 proof ที่มาจากคนละ Candidate ยังใช้แทนกันไม่ได้. ตอนเย็บ Projection ให้ระบุ owner จาก Arbitration หรือ source binding ที่ resolve ได้อย่างเอกเทศ และตรวจว่าอยู่ใน selected set ก่อน B1.
- **Arbitration precedence** คง legacy routes และ frozen precedence เมื่อ path เข้า scope ที่อนุญาต ให้ทางอ่านที่มีสิทธิ์และต่างสาระได้แข่งขันภายในขอบ search เดียวกัน การพบหนึ่ง complete reading จะใช้จบการค้นได้เมื่อการตัด stage นั้นไม่ตัด required alternatives ตาม policy ที่อนุมัติ ห้ามใช้น้ำหนักจากการมาก่อนใน traversal หรือจากความยาวเพียงอย่างเดียว.
- **Cache** cold และ warm ต้องให้ชุด readings, proof authority และ verdict เท่ากันเมื่อ source และ context เหมือนกัน Cache isolation ต้องครอบคลุม Analysis/source path ที่ตรวจ identity ได้, scope, modality, parent policy, speaker/ContextCue ที่ใช้, resource snapshot และ mode ของการประกอบที่เปลี่ยนผล ห้าม reuse results คนละ lexical evidence object เพื่อรับ proof โดยไม่ rebind และตรวจใหม่ ห้ามใช้ cache hit แทนการตรวจว่า required search สำเร็จครบ การ compile snapshot ที่ต่างกันไม่ใช้ผลประเมิน cache ข้ามกัน.
- **Scheduler และ budget** candidate discovery ต้องพิจารณา paths ที่มี licensed boundary และ policy ของ coordination/independence ซึ่งอยู่ในขอบข้อเสนอนี้แม้ path ไม่มี `ASPECT` หรือ `PURPOSE` การพบ separator อย่างเดียวเปิดได้เพียงการตรวจความเป็นไปได้ ต้องรักษา guard ของทั้งสองด้านและลำดับ scope dispatch ใช้งบที่มีอยู่และระบุ stage ที่ limit ถ้าขั้นที่จำเป็นค้นไม่ครบ ผลคือ `ABSTAIN/INCOMPLETE` โดยไม่ยืนยัน local Frame การคง diagnostic retention ของ Frozen S1-A02 รายงานแยกจาก safety gate นี้.

[Owner registration และ grouping](../experiments/thai_pilot/__init__.py#L65) · [Scheduler ปัจจุบัน](../experiments/thai_pilot/__init__.py#L544) · [Shared PARTIAL ownership](../reports/thai-pilot-r36-s2-shared-partial-ownership.md)

## Planner and acceptance boundaries

| เกณฑ์ | หลักฐานที่ต้องมี |
| --- | --- |
| Grammar Acceptance | เส้นทาง Public Analyzer ได้ Candidate, Frame, Act, Relation, lexical evidence และ Analysis Verdict ตาม Matrix ผ่าน pre-Arbitration Admission และเก็บ alternatives ที่มีสิทธิ์ Typed fixtures ตรวจ fault isolation และ ownership เพิ่มเติมโดยไม่ใช้แทน Public positive cases |
| Planner Acceptance สำหรับขอบนี้ | Assessment ของ independent focus ที่ผ่าน B1 resolve `Plan.basis` ถึง owner เดิมและสื่อเฉพาะ proposition ที่อนุญาต ประเมิน semantic structure และ NEG scope โดยใช้ oracle อิสระจาก Realizer |
| Complete multi-frame | เมื่อทุก Frame ที่ต้องตรวจผ่าน B1 แล้วและยังไม่มี contract สำหรับ realization หลาย proposition ให้คง `ABSTAIN`, คง `SUPPORTED/COMPLETE` และเก็บ proof ราย Frame ห้ามเปลี่ยน verdict หรือตัด Frame ที่จำเป็นเพื่อสร้าง assertion เดียว |
| Invalid proof หรือ search incomplete | คงเหตุปฏิเสธและ verdict ต้นทางตามชั้นที่ตรวจ Pre-Arbitration อาจไม่มี eligible Candidate ส่วน Planner ที่ปฏิเสธ Projection คง verdict เดิมและงด assertion Positive B1 ของ frame หนึ่งไม่อนุญาตการใช้ proof ที่ผิดของอีก frame |
| Publication และ Memory | ตรวจ regression ตาม receipt lifecycle เดิมและไม่มีสิทธิ์เขียน Memory เพิ่ม การตรวจที่ขอบนี้ยังไม่ใช้แทน B4 หรือ Standalone Output Integrity ของ Phase 2 |

[Planner guards](../experiments/thai_pilot/planner.py#L359) · [S2 Semantic Oracle](thai-pilot-r36-s2-contract.md#independent-semantic-oracle) · [S2 Publication Safety](thai-pilot-r36-s2-contract.md#5-publication-safety-และ-memory)

## Root cause to contract mapping

| หลักฐาน Audit | Contract ที่ตอบต้นเหตุ | Test IDs |
| --- | --- | --- |
| Whole direct เปิด assessment แต่ `simple()` ทั้ง EXACT/COMPOSITION ใช้ default `False` | Shared evaluator ใช้ construction policy ตามขอบ clause โดยไม่เปิดทุก caller | `GC-A01`, `GC-B01`, `GC-B02`, `GC-F01`, `GC-I01` |
| `COMPOSITION` scheduler ยังเน้น ASPECT/PURPOSE | Licensed explicit boundary ที่เข้า policy เป็นเหตุพิจารณาทาง composition โดยคง precedence และงบร่วม | `GC-B01`, `GC-C01`, `GC-I02` |
| จุดเป็น cue ร่วมของ punctuation coordination และ branch independent ที่มี fragment | ใช้ parsed Clause/Act, parent branch, endpoint roles และ B1 เลือกและตรวจ Relation แยกจากตัวแบ่ง | `GC-B01`, `GC-B03`, `GC-C01`, `GC-C02` |
| `Candidate.unknown` ของ fragment ก่อนจุดทับ boundary cue | Separator evidence แยกจาก unresolved span และ B1 คงเงื่อนไขไม่ทับ cue | `GC-C01`, `GC-C02`, `GC-G02` |
| Bare OOV และ dependent relation ไม่มี sufficiency | ต้องมี licensed fragment role และ independent boundary ก่อนให้สิทธิ์ assert | `GC-G01`, `GC-G02` |
| Assessment constructor เดิมสมมติ direct assertion และ `_tail` guard รองรับบาง marker | Scope policy แยก report, quotation, hypothetical, question, reason และ NEG operand | `GC-C03`, `GC-D01`, `GC-D02`, `GC-E01`, `GC-E02`, `GC-F01`, `GC-F02`, `GC-G03` |
| Pre-B1 และ Planner รับ typed fixtures ได้ในขอบเดิม แต่ Public ไม่สร้าง typed nested Candidate | พิสูจน์ Public path แยกจาก typed fault isolation รักษา Projection Owner และ proof ราย Frame คง abstention ของ multi-frame | `GC-B02`, `GC-H01`, `GC-H02`, `GC-H03`, `GC-J01`, `GC-J02` |
| มี resource gaps บางรูป และ typed transfer เดิมไม่ได้ทดสอบ Recognition → Planner | คง Orthography/License gates และแยก Resource-only A/B จาก typed transfer | `GC-G03`, `GC-G04`, `GC-I03` |

## Proposed architecture

แผนภาพนี้แสดงเส้นทางที่เสนอใน Experimental Pilot ส่วนสถาปัตยกรรมที่ใช้งานอยู่ดูใน DESIGN. [Current Pilot flow](../DESIGN.md#57-thai-pilot-report-integration--การส่งหลักฐานถึงคำตอบ)

```mermaid
flowchart TD
    T["TextView and lexical paths · RAW/NFC และ licensed edges"] --> C["Clause context · ขอบ clause, parent, scope, speaker และงบ"]
    C --> E["Shared clause evaluator · ประเมินแต่ละทางอ่านด้วย policy"]
    E -->|standalone หรือ clause ย่อยที่มีสิทธิ์| F["Frame and Act · bind sense, attachment และ NEG operand"]
    E -->|construction เดิมหรือ scope อื่น| L["Legacy readings หรือ unsupported"]
    F -->|standalone| O["Candidate registration · จับคู่ owner กับ source path"]
    F -->|clause ย่อยใน parent ที่ให้สิทธิ์| R["Relation composition · เลือกจาก clause, Act และ endpoints พร้อม boundary cue"]
    L -->|เมื่อมี Candidate ตามเส้นทางเดิม| O
    R --> O
    O --> V["Admission · ตรวจ evidence และ independent boundary"]
    V --> A["Arbitration · คง alternatives และ verdict"]
    C -->|required search ไม่ครบ| I["ABSTAIN/INCOMPLETE · งด assertion"]
    A --> P["Planner gate · Projection Owner และ Plan.basis"]
    P -->|focus เดียวผ่าน B1| S["Realize owned proposition · ใช้ route เดิม"]
    P -->|หลาย Frame หรือ proof ไม่พอ| N["Clarify หรือ ABSTAIN · คง Analysis Verdict"]
```

## Regression risk register

| ความเสี่ยง | ขอบควบคุมและหลักฐานที่ต้องรันหลังอนุมัติ |
| --- | --- |
| Legacy route เปลี่ยนเพราะเปิด nested กว้างเกิน หรือเกิด typed Frame ใน quote/condition/question/reason | Frozen S1-G/B/T, S2 scope rows, CAUSE/reason controls และ complete `STATE` policy ตรวจ `GC-A02`, `GC-B03`, `GC-C03`, `GC-E01`, `GC-E02`, `GC-F01`, `GC-F02` |
| ตั้ง Relation จากจุดอย่างเดียว หรือ attachment/boundary เปลี่ยนเมื่อสลับทิศหรือ spacing | ตรวจ branches กับ Acts จริง ตรึง unknown, NEG operand, RAW/NFC, cue และ endpoint identity รัน `GC-B01`, `GC-C01`, `GC-C02`, `GC-D01`, `GC-D02`, `GC-G02`, `GC-G04` |
| ทางอ่านที่ต่างสาระถูกตัด หรือเก็บผิด owner | ตรวจ R35-F3/F9/F10, Shared PARTIAL Ownership Repair, stale/cross-owner controls และ `GC-H01` ถึง `GC-H03` |
| Scheduler กว้างขึ้นแล้วค้นไม่ครบ หรือ cache เปลี่ยน proof authority | วัด stage/budget และ cold–warm contrasts ใน `GC-I01`, `GC-I02` แยก S1-A02 baseline diagnostic retention จาก safety |
| Resource recognition ถูกนับเป็น semantic license หรือ A/B ถูกปนด้วย runtime flag | ตรึง profile, schema, snapshot บันทึก diff และตรวจแต่ละชั้นใน `GC-I03` คง frozen lexical/orthography rows |
| Multi-frame แผนกล่าวเกินหลักฐาน หรือมีผลข้างเคียงต่อ Published state | ตรวจ `GC-J01` ถึง `GC-J03` พร้อม Publication/Session Isolation เดิม รวม short write และ flush failure |

## Reference and test-first boundary

PyBot snapshot ที่อ้างในโครงการแยกการพิจารณาว่า clause เป็นคำถามและพึ่ง turn ก่อนหน้าหรือไม่ใน `references._asks_about()` ข้อเสนอนี้ใช้หลักให้ผู้เรียกระบุขอบและ dependency ของ clause โดยใช้ Thai Pilot Frame และ evidence ของโครงการเอง เอกสารอ้างอิงภาษาไทยแยกการอ้างคำพูด conditional และ polar questions เป็นคนละหัวข้อ ส่วน UAX #15 ระบุการทำ NFC ซึ่งแยกจากกติกา mapping กลับ RAW ของ Pilot. [PyBot references ณ revision ที่ตรึง](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py#L188) · [Iwasaki และ Ingkaphirom, สารบัญบท 21–23](https://assets.cambridge.org/97805216/50854/frontmatter/9780521650854_frontmatter.pdf#page=9) · [Unicode UAX #15](https://www.unicode.org/reports/tr15/#Norm_Forms)

ตรวจรับขอบ composition และ Expected Results ก่อน จากนั้นตรึง Test Matrix และ resource A/B parameters ในรอบที่อนุมัติ เริ่ม RED จาก Public nested positive, boundary สองทิศ, scope negatives และ owner permutation แล้วแยก Grammar acceptance จาก Planner/receipt checks ทุก ID ใหม่ยัง `NOT_TESTED` รวม Resource-only Transfer, cache/budget และเกณฑ์ Public typed PARTIAL ที่เสนอ Frozen S1-A02 baseline RED และ S01–S03 decoder skips ใช้หลักฐานย้อนหลังโดยยังไม่ได้รันซ้ำงานเอกสารนี้ ไม่มีการอนุมัติเริ่ม Runtime หรือ Test-first จากสถานะเอกสาร. [Matrix และเกณฑ์ลงผล](thai-pilot-r36-s2-grammar-composition-test-matrix.md#acceptance-and-not-tested)
