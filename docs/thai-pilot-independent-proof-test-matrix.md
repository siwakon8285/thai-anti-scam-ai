# TASK-022 · Independent Proof Test-first Matrix

**Proposed · Development และ controlled contrasts**

S = Assessment Semantic Proof, B = Independent Boundary Proof, R = Fragment Role Authority. Frozen tests และ Expected Results เดิมยังเป็น oracle ของตนเอง. `IPS-*` เป็น IDs ใหม่. `PUBLIC` เรียก Grammar จริง. `INJECTED` ใช้ seams เดิมและปล่อย validation/arbitration/Planner จริง. `UNICODE` ใช้ synthetic literals ตามที่ระบุ. TEST RED หมายถึงผล Runtime เดิมต่างจาก oracle ที่ตรึงไว้ตรง assertion. ยังไม่มีผล GREEN จากการเปลี่ยน Runtime.

## Transfer Evidence ก่อนรัน

| ต้นเหตุ | หลักที่ขาดและกลไกที่เสนอ | ขอบและ invariants |
| --- | --- | --- |
| `assessment_binding.admit_assessment` รวม clause semantics และ `sufficiency.independent_reading` ที่ต้องมี Reference | แยก S จาก B; direct asserted compositional quality และ independent endpoint มีหลักฐานคนละชุด | เมื่อผิดเฉพาะ boundary ให้งด Realizer, คง S และ frame scope. ถอน predicate ของ focus ต้องตกแม้มี fragment predicate. |
| `grammar._argument_fragment`, `_semantic_key`, `_shared_partial`, rank และ role hints ใน `analyze` | ตรวจ valency และ argument licensing จาก path ก่อนให้ role เปลี่ยนการเลือก. Grammar สร้าง opaque endpoint จาก explicit paragraph cue | ทดสอบ READ/THEME, MOVE/ORIGIN, native destination, สองทิศของ assessment และ A/B/BA. Licensed ambiguity และ explicit owner ต้องคงอยู่. |
| `model.candidate_structure_issue`, `assessment_binding._clause_relations`, `orthography.TextView.span` | Source partition ตลอด view, exact component origin จาก original TextView | Natural `COVERING/UNAVAILABLE` ตาม Unicode; focus/cue ไม่ถูก unknown กลืน, layout และ punctuation คงประเภท. |
| `source_binding.AnalysisOrigin`, `CandidateOwner`, `ClauseCache`, `planner._plan_assessment` | trusted snapshot handle ผูก usage, slot license และ invocation | Compile resource ใน RAM; lexical entry equality ไม่ให้สิทธิ์. Cache, shared projection, stale plan, publication receipt และ multi-frame งดสรุปตามสัญญาเดิม. |

## Oracles ที่ตรึงก่อน Test-first

| ID | Entry และ contrast | Expected Behavior | ขอบ |
| --- | --- | --- | --- |
| IPS-S01 | INJECTED; ตัด references ออกจาก native licensed independent Candidate คง owned clause และ Relation | S resolve Subject, Quality, NEG, polarity และ owner เดิมทั้งก่อน/หลัง. เมื่อ endpoint structure ยังพิสูจน์ได้ B ไม่ต้องพึ่ง Role. | Delta ใช้ B1 ที่มีจริงเทียบ typed assessment slots; contracted split trace รอตรวจเมื่อมี API |
| IPS-S02 | INJECTED; ถอนเฉพาะ Quality predicate ของ assessment จาก path แต่คง fragment predicate | S ปฏิเสธและไม่มี proof ให้ assertion; native control เดิมผ่าน | Delta |
| IPS-B01 | INJECTED; ถอด owned Relation จาก planning handoff คง original selected owner และ clause | B ไม่ผ่าน คง PARTIAL, S และ frame เดิม, assertion 0 | Delta ตรวจ retained semantic proof ผ่าน admission diagnostic; ชื่อ diagnostic เป็นข้อเสนอ |
| IPS-F01 | PUBLIC; `เขาไม่ดี.\n\nซซซ`, `ฬฬฬ.\r\n\r\nฉันไม่ดี` | Owner-bound role-free endpoint อยู่ใน PARTIAL/COMPLETE, unknown ถูกช่วง, 1 scoped assertion จาก focus เท่านั้น. RAW/NFC view, ownership และ boundary trace resolve ได้ | Delta; native ไม่ patch Grammar |
| IPS-F02 | PUBLIC; คู่ OOV เดิมใช้จุดเดี่ยว, ไม่มี cue, single newline, dependent LINK | ไม่เพิ่ม assertion และ Realizer 0 | Delta; GC-G01 เดิมคงใช้กับ inputs เดิม |
| IPS-A01 | INJECTED; re-label READ/THEME เป็น ORIGIN โดยคง path. เปรียบ baseline กับ valid+invalid ทั้ง AB/BA | verdict และ scoped focus คงเดิม, ไม่มี role ambiguity จาก label, exact selected proof ของ native licensed claim | Delta |
| IPS-A02 | PUBLIC; dual licensed THEME/ORIGIN จาก compiled controls และ native Grammar | AMBIGUOUS พร้อมสอง licensed candidates; Realizer 0 | Delta; ใช้ resource helper ใน RAM |
| IPS-A03 | INJECTED; explicit owner ของ Candidate A ที่ใช้ Frame instance ร่วมกับ B เปรียบ AB/BA, omit projection | คง exact A proof ทั้งสองลำดับ. ถ้าขาด binding งด Realizer. | Delta ที่ handoff; native path ร่วม Frame ยังรอตรวจ |
| IPS-A04 | INJECTED; unassigned role เทียบ structural record เทียบ no endpoint และ diagnostic empty string | สองแบบแรกใช้ S/B ได้เมื่อ endpoint มีหลักฐาน. No endpoint ตกเฉพาะ B. Empty string ไม่ใช่ semantic authority. | Matrix proposal; รอ representation จริง |
| IPS-K01 | PUBLIC และ INJECTED; ถอน READ complements บน snapshot B โดยคง Entry เท่ากับ A | Native A ตอบ; B ไม่ออก R; replay บน path ของ B เองไม่ให้ role และใน dot-only route ที่เสีย endpoint license ต้องไม่ publish; S ของ assessment ยังคงได้เมื่อพิสูจน์ได้แยก | Delta ใช้ native A/B และ injected matcher เดิม |
| IPS-K02 | INJECTED; equal Entry/evidence จาก snapshot อื่น รวม same digest คนละ handle | Reject authority แม้ Entry/value เท่า; good owner ชนะใน AB/BA | Delta |
| IPS-K03 | PUBLIC; read back exact snapshot handle และ digest จาก proof | exact handle ที่วิเคราะห์จริง และ digest ตรง snapshot | Delta |
| IPS-K04 | PUBLIC; ถอน predicate license โดยคง complement index; proposed INJECTED old candidate A ไป planner B | B-owned rerun ไม่มี R; stale replay ไม่เผยแพร่ และห้าม attach snapshot B ย้อนหลัง | Delta สำหรับ native predicate; seam ข้าม snapshot จริงรอ API |
| IPS-U01 | INJECTED; span ผิดแต่ bounds ถูก, NFC ถูกแต่ RAW ผิด, สลับตำแหน่งของสอง components | ไม่มี assertion; authentic original control ผ่าน | Delta |
| IPS-U02 | UNICODE; `a\\u0315\\u0300` reorder+compose และ `\\u0344` split shared RAW | exact origins ตาม component, whole shared group `COVERING`, split group `UNAVAILABLE`, ไม่มีการปฏิเสธ Unicode ที่ถูกต้อง | Delta ใช้ `TextView`; การยืนยันผ่าน full independent handoff ยังรอ |
| IPS-U03 | INJECTED; truncate component origins หรือ swap เฉพาะ origins ภายใน bounding envelope เดิม | Bounds/envelope เท่าแต่ provenance เสีย ต้องไม่มี assertion; partial shared group ที่ unavailable จริงไม่ถูกวินิจฉัยเป็น forgery | Delta ใช้ mutation ของ TextView ในหน่วยความจำ |
| IPS-C01 | INJECTED; unknown ถูกตัดให้สั้น, มี gap, ถูกลบช่วงล่าง, ทับ boundary หรือรวม cue | B ปฏิเสธ; valid intact control แข่งขันได้; no Realizer เมื่อ mutant อยู่ลำพัง | Delta |
| IPS-C02 | INJECTED/PUBLIC; ท้าย input หลุดนอกทุก Act, ละ endpoint, layout/trim และ question punctuation | ท้าย input หรือ endpoint หายตก B. Whitespace ที่ทำหน้าที่ layout ไม่ทำให้ S เสีย. Question คง question/unsupported | Delta |
| IPS-X01 | Frozen S2 executable replay | 91 methods และ 14 typed-B1 positive oracles คงเดิมใน baseline; ทวน strict snapshot conflict และ GC-G01 แยกจาก P0-F02 | Regression replay และ static mapping |
| IPS-P01 | INJECTED; ยื่น Relation เท่ากันที่ copy แยกหรือมาจาก owner อื่น เทียบ exact original | งด Realizer แม้คง PARTIAL; original 1 call, exact Frame | Delta |
| IPS-P02 | PUBLIC/Session; proof-bound opaque focus ผ่าน prepare/accept/deliver และสลับ receipt/Session | เผยแพร่เมื่อครบ S+B และถูก Session/turn/receipt; ไม่มี fact write จากคำบอกเล่า; เมื่อ B เสียคง S และงด assertion | Matrix proposal; regress native licensed receipt เดิม |
| IPS-N01 | PUBLIC; ค่า budget ทำให้ค้นไม่ครบ; complete multi-frame contrast | ไม่ใช้ incomplete search เป็น assertion. Complete multi-frame คง analysis/proofs ตามเดิมและ abstain | Delta |

**การตีความผล** ระบุ denominator ของ executable methods, subtests และ fixture errors แยกกัน. Fixture/API ที่ยังสร้าง controlled contrast ไม่ได้ให้รายงาน `NOT TESTED` สำหรับชั้นนั้น. ผล native A/B ที่เกิดจาก resource, ผล replay ของ public Grammar, และผลจาก mutation ที่ seam ระบุแยก. ถือผล transfer เฉพาะ lexical families/constructions ที่รันและตรวจจริง.

## Contract Reconciliation · ชุดตรวจรอบปัจจุบัน

ตารางเดิมคง oracle และประวัติการทดลอง. รอบนี้ใช้ `OWNER_DECISION_REQUIRED` สำหรับ oracle ที่ยังขัดกันหรือมี semantic admission ที่ยังไม่ได้รับอนุมัติ. IPS-F01 คงเป็น probe จากข้อเสนอเดิมและไม่นับเป็น requirement หรือ RED ของรอบนี้. IPS-S01 ยังใช้พิสูจน์ผลต่อ B ไม่ได้เมื่อถอด Reference โดยไม่มี opaque endpoint witness. IPS-A03 ยังต้องชี้ว่า second owner ที่ capture จาก Frame ร่วมได้รับ authority อย่างไร. IPS-K01 แยก native license control จาก outcome ของ dot-only replay ที่ขึ้นกับว่ามี independent endpoint witness หรือไม่. ผลเดิมของทั้งสี่กรณีและ IPS-F02 คงอยู่ในรายงานเดิม. การแยกใช้ matrix และ explicit review selection. Discovery ของชุดเดิมยังเห็น IPS module ตามเดิม. GC-G01 และ P0-F02 รันต่อในฐานะ frozen regression และ conflict replay ตามลำดับ. [หลักฐานเดิม](../reports/thai-pilot-independent-proof-reconciliation.md#11-redgreen-results)

### ชุดข้อมูลและผลที่วัด

| ชุด | การใช้ในรอบนี้ | สิ่งที่รายงาน |
| --- | --- | --- |
| Development | `PSR-N01–N05`, `PSR-K01` และ Delta เดิมเฉพาะ cases ที่ไม่ติดคำตัดสิน. Synthetic inputs ที่เปิดเผย พร้อม contrasts ก่อนรัน | นับแยกตาม subsystem. เปรียบ assessment claim, role, source partition, boundary, ownership/snapshot, arbitration, Plan และ calls ของ Realizer/Publication |
| Regression | Frozen S1/S2, R35, Foundation, Session/Publication และ P0 replay | แยก prior RED, current regression, skips, errors, `NOT_TESTED` และ conflict replays |
| Exploratory | `PSR-E01–E04` ใช้ public pipeline และเก็บ observed values. การรับรอง role-free และภาพรวมภาษาไทยยังรอตรวจ | รายงาน verdict, search, spans, role, candidate count, published payload และ calls. ไม่แปลงผลที่พบเป็น Expected Results |
| Sealed Held-out | Owner จัดและประเมินนอก Repository/workspace หลังตรึงสัญญา | `NOT_TESTED`. รายงานผลรวมแยก claim ที่ถูกต้อง, false assertion, appropriately abstained, coverage และ risk ของ source mapping |
| Human Evaluation | ผู้ตรวจอิสระประเมิน attribution, polarity, ความเป็นธรรมชาติ และว่า unknown ยังไม่ถูกตีความเกินหลักฐาน ด้วย blinded rubrics | `NOT_TESTED`. แยก semantic/role correctness จากความลื่นไหลของข้อความ และบันทึกความเห็นต่างระหว่างผู้ตรวจ |

### Native Role-free Fragment Test Matrix

`PUBLIC` เรียก `analyze()` ก่อน registration ตามเส้นทางจริง. การวัด call count ใช้ wrapper ของ assessment Realizer ตัวจริง. `CONTROLLED` ระบุการส่ง mutation หลัง native Grammar และไม่นำมานับเป็น evidence ของ native role-free acceptance.

| ID | ชุดและชั้น | Contrast / Metamorphic Transform | Expected / สถานะ |
| --- | --- | --- | --- |
| PSR-N01 | Dev · PUBLIC · B / Realizer | ประกอบ «เขาไม่ดี» กับ «ซซซ» ทั้งสองทิศ โดยคั่น ASCII space, TAB, NBSP, LF หรือ CRLF หนึ่งบรรทัด. ไม่ใส่ sentence-ending cue | Realizer 0 และไม่มี Relation INDEPENDENT ที่เลือก. Layout ต้องไม่กลายเป็น paragraph proof โดยอัตโนมัติ |
| PSR-N02 | Dev · PUBLIC · Coordinate / Boundary / Realizer | ใช้ทั้งสองทิศและสลับ «ซซซ, ฬฬฬ», «ซซซ…ฬฬฬ», «abc. 12.5», «ม.ค. ๑๒.๕» เป็น fragment. คั่นด้วย whitespace ธรรมดา | Punctuation ภายใน fragment, abbreviation และ number ไม่อนุญาต independent assertion. สำหรับ protected decimal ใน Latin/Thai ต้องมี OPAQUE lexical edge ครอบ decimal จริงและไม่มี PUNCTUATION edge ที่จุดด้านใน |
| PSR-N03 | Dev · PUBLIC · S / R / Coverage / B / Ownership | Licensed DESTINATION และ THEME fragment ทั้งสองทิศ. ทำ NFC reorder ของ «ปุ้ม»/«ปุ้ม» และเพิ่ม leading/trailing/inter-clause space | เก็บ claim/role และ boundary direction. RAW slice ตรงข้อความที่ส่งจริง, NFC span ชี้ surface ที่พับ canonical, ไม่มี unknown ทับ cue. ตรวจ selected owner/Frame และ Realizer 1 ในแต่ละ arm. เป็น licensed positive control |
| PSR-N04 | Regression · PUBLIC · Coordinate / Realizer | «เขาไม่ดี. ซซซ» และ «ซซซ. เขาไม่ดี» จาก GC-G01 | Frozen oracle `UNSUPPORTED`, preserve OOV และ period lexical coordinates, Realizer 0. **ข้อเสนอทำให้ทั้งคู่เป็น accepted role-free คือ `OWNER_DECISION_REQUIRED`** |
| PSR-N05 | Dev · PUBLIC · Arbitration / Planner | synthetic resource ใน RAM ให้ predicate สอง construction ที่อนุญาต THEME/ORIGIN จริง และสลับ order ของ resource declarations | ทั้งสอง order คง `AMBIGUOUS`, selected role set ทั้งสอง, owner registry ตาม path และ Realizer 0. ความกำกวมที่มีหลักฐานไม่ถูกลดด้วย role-free projection |
| PSR-K01 | Dev · PUBLIC · Resource-only | เพิ่มใหม่ grounded MOVE surface สอง construction ของ DESTINATION/ORIGIN ผ่าน Resource API ใน RAM เทียบ snapshot เดิม. ทั้งสองทิศของ focus | Baseline ไม่อนุญาต assertion จาก surface ใหม่. Snapshot ที่เพิ่มเฉพาะ resource ใช้ Grammar เดิมได้ทั้งสอง roles ตาม construction. ตรวจ exact lexical head ของ path และ owner ส่งถึง Planner/Realizer. Snapshot binding ของ proof ยังตรวจด้วย IPS-K03 แยก |
| PSR-E01 | Exploratory · PUBLIC · Role-free ingress | Dot + LF, dot + CRLF, dot + blank line แต่ละทิศ, รวมกรณีคนละ focus และ OOV มี internal spaces | บันทึก observed result. Positive role-free admission และ paragraph policy เป็น `OWNER_DECISION_REQUIRED`. CRLF หนึ่งคู่คือ line ending เดียว. จำนวน newline อย่างเดียวไม่ให้ B |
| PSR-E02 | Exploratory · PUBLIC · Coverage / RAW/NFC | Bare OOV สองเกาะคั่น space/TAB, Thai mark reorder, protected Latin abbreviation/decimal และ Thai abbreviation | บันทึก unknown islands, spacing และ original coordinates. Outputs ของ native role-free ที่อาจเปลี่ยนตาม policy คงสถานะ disputed |
| PSR-E03 | Dev · CONTROLLED จาก native licensed positive · B / coverage | Exact cue เทียบ foreign/copy/wrong RAW position, unknown ถูกตัดหรือเว้นส่วนกลางโดยคง path เดิม | B หรือ eligibility ตก. ไม่ให้ untrusted position/coverage ถึง Realizer. ใช้ IPS-P01/U01/C01/C02; ไม่มี public mutation API จึงไม่อ้างผลว่ามี corruption เกิดใน native parser |
| PSR-E04 | Exploratory · PUBLIC / Session · Publication | Replay bare OOV ที่ disputed ใน Session เทียบ licensed positive ผ่าน receipt controls | บันทึก text route และ memory/receipt status. ไม่ตีความ `PUBLISHED` ของ fallback เป็น assessment admission. Target opaque proof handoff ยัง `NOT_TESTED` |

### เงื่อนไขกำกับการรัน

- Evidence จาก `regex` หรือ lattice `PUNCTUATION` เป็นเพียง cue observation. แยกการคงอยู่ของอักขระออกจาก structural admission. สำหรับ paragraph-aware ingress รอ Owner ตัดสินว่าจะใช้ boundary witness ที่ derive จากข้อความภายใต้ construction ใหม่ หรือจะรักษา legacy behavior ทั้งหมดก่อน.
- Positive role-free ที่ยืนยัน S+B แต่ไม่มี R ยังไม่มี native witness บน Runtime ปัจจุบัน. การทดสอบแบบ `CONTROLLED` ตรวจ provenance และ fault isolation โดยไม่นับเป็นผลของ native route.
- เมตริก diagnostics แยก lexical coverage จาก content ที่เข้าใจ. OOV กับ layout กินพื้นที่คนละประเภท. Rank เปรียบเทียบเฉพาะ coverage ที่ตรวจแล้ว. Unknown ที่ตัดออกจาก candidate ไม่ใช่ semantic improvement.
- Delta ที่รันซ้ำในรอบนี้ใช้ IPS-S02/B01/A01/A02/K02/K03/K04/U01/U02/U03/C01/C02/P01/N01. Older assertions ที่คงไว้ให้ replay ตาม gate ที่ระบุด้านบนอีกครั้งเมื่อ Owner ตัดสิน policy.

## Final Adjudication · Read-only contrasts

ใช้หลักฐานจาก actual return values, object identity และ calls ที่เกิดขึ้นจริง. กรณีที่ตรวจพบว่า Runtime ไม่ตรง target ให้บันทึกผลเดิมและแยกจากข้อเสนอ. การทำ mutation ใช้ objects ใน RAM เท่านั้น.

| ID | ตัวแปรที่เปลี่ยน | Invariant และเกณฑ์อ่านผล |
| --- | --- | --- |
| FPA-01 | เรียก Frozen B1, Analyst intake, Planner และ Realizer ตาม methods เดิม | Inspect fields ของ `AssessmentAdmission`, `AssessmentProof`, `RelationProof` และ `AnalysisOrigin`; ใช้ exact owner/Frame/slots/cue/endpoint และตาม payload ที่ถึง Plan. Presence ของ fragment label หรือเหตุ `ACCEPTED` ไม่ยืนยัน Role/Snapshot authority. |
| FPA-02 | ตรึง native licensed assessment แล้วสลับ Role label, ถอด Reference, ถอนเฉพาะ READ complement license และเปลี่ยนเฉพาะ offered Relation | บันทึก local assessment subcheck แยกจาก B1 และ Plan. Role สร้าง scope ของตนภายใต้ license. B1 ที่ปฏิเสธ combined proof อาจยังมี local S ผลบวก. Boundary ที่หายต้องให้ assessment Realizer 0. การถอด Reference อย่างเดียวไม่สร้าง opaque endpoint. |
| FPA-03 | ใช้ proposition เดิมแต่ยื่น foreign owner/view/cue, foreign same-digest head และ replay จาก snapshot ที่ถอน complement | Exact owner/view/cue ต้องถูกตรวจที่ handoff. ทดสอบ complement permission และ Entry equality แยก. ถ้า forged claim ไปถึง Realizer ให้บันทึกช่องว่างที่ stage นั้น. |
| FPA-04 | Native bare OOV ทั้ง order, native licensed unresolved slot ทั้ง order และ direct assessment controls | เรียก Public Pipeline จริง. แยก lattice, grammar, registered owners, selected indices และ Plan/Realizer; positive ของ licensed fragment ไม่ใช่ positive role-free. Native role-free ที่ยังไม่พบ positive บันทึก `NOT_VERIFIED`. |
| FPA-05 | Full path/control เทียบ unknown ถูกตัด, ตัดพื้นที่ภายใน, lexical tail, cue overlap และ wrong components | สังเกตครบทั้ง TextView และ RAW/NFC component groups. Candidate ที่ทำช่วงหล่นต้องไม่มีสิทธิ์เพิ่มจาก coverage ที่ดูสั้นลง. ทวน legitimate canonical equivalence และ natural shared-origin unavailability ตาม oracle เดิม. |
| FPA-06 | Complete multi-frame, different Session/current snapshot, full และ short sink | เก็บ per-frame admissions และงด composition. แยก scoped assertion จาก receipt และจาก memory. Regression เปรียบผลที่รันจริงกับ baseline/scope เดิม. |

## Semantic Admission and Publication Gate · Test-first

ตรึง oracles ชุด `SAP-*` ก่อนรัน. ใช้ native licensed READ เป็นฐานสำหรับ controlled mutations. Tests ที่ยื่น Candidate หลัง intake ใช้ seam จริงของ Planner เพื่อทวน gate โดยตรง. Synthetic resource ใช้ RAM และไม่ใช้เป็นหลักฐานรับรอง native role-free. Coverage loss, copied/moved cue และ cross-snapshot head ต้องตรวจที่จุดส่งต่อ แม้ caller ส่ง projection และ index ที่ดูถูกต้อง.

| ID | ตัวแปรและขอบตรวจ | Oracle |
| --- | --- | --- |
| SAP-S01 | คง exact path, licensed R, boundary และ Acts. เปลี่ยนเฉพาะ sense ที่ Frame อ้างใน assessment | Structural B evidence อยู่ครบและ lexical sense เดิมยังอยู่ใน path. S ต้องปฏิเสธ mismatched sense และ Realizer 0, แม้มี valid R และ cue. |
| SAP-S02 | เปลี่ยน ROLE label เป็น ORIGIN โดยคง READ path และถอนเฉพาะ offered Relation ที่ Planner. Frame/slots ของ S เป็นชุดเดิม | Local S ยังตรวจได้. R ไม่อนุญาต ORIGIN. B ไม่ผ่าน. ผลต้อง ABSTAIN, Realizer 0 และเก็บ exact `semantic_proof` ของ S ที่ผ่านไว้ใน admission. |
| SAP-B01 | ทั้งสองลำดับมีจุดคั่นจริงและจุดท้ายข้อความ. ย้าย Relation ไปอ้างจุดท้ายที่เป็น Lexeme ของ owner เดิมและมี mapping ถูกต้อง | Intact ผ่าน. Moved cue ไม่มีสิทธิ์เชื่อม endpoints, ถูกปฏิเสธด้วย geometry ที่ Planner และ Realizer 0. |
| SAP-C01 | คง path และ exact assessment ทั้งสองลำดับ. ใช้ whitespace ภายใน fragment เป็น layout split control แล้วทดสอบ short span, gap ที่ตัด OOV, ลบหนึ่งช่วงจาก partition และ lexical tail นอก Act | Layout-only split ที่รักษา lexical content ยังตอบด้วย original Frame. ทุก content-loss fault ต้องงด assertion และ Realizer 0 เมื่อถูกยื่นถึง Planner. OOV ใช้ geometry/coverage ได้โดยไม่ต้อง match lexicon. |
| SAP-U01 | สลับ origins ภายใน subject edge ของ assessment เองโดยคง RAW/NFC span และ aggregate `EXACT` | Authentic view ผ่าน. Forged per-component mapping ต้องงด assertion แม้ aggregate span เท่าเดิม. Canonical reorder และ shared-group positives ใช้ IPS-U02 และ PSR-N03. |
| SAP-K01 | Native A/B แบบ 2×2 คง lexical form/sense และ Python. สลับ `THEME_REQUIRED` และ explicit Complement ทีละอย่างใน compiled snapshots. รันทุก arm ทั้งสองลำดับ | Native slot ได้รับอนุญาตเมื่อมี valency license หรือ complement license. แขนไม่มีทั้งคู่ไม่เรียก Realizer. ตรวจ owned lattice edge, exact sense binding ใน snapshot, arguments และ complement row จาก resource ที่เพิ่มใน RAM. |
| SAP-K02 | ใช้ complement-only และ neither จาก SAP-K01. เปลี่ยนเฉพาะ fragment head เป็น equal-valued edge ที่ Snapshot อื่นออกให้. แยก cross-snapshot replay จาก rebuild ทั้ง path ใน target ที่ไม่มี license | Foreign head ไม่ให้สิทธิ์ แม้ value เท่ากัน. Target-owned rebuild ที่ไม่มี license ต้องไม่มี independent assertion. Live authorized control คง S/R/B positive. |

### ครอบคลุม truth table

| S / R / B | พยานที่จะใช้ตัดสิน |
| --- | --- |
| ผ่าน / ผ่าน / ผ่าน | Native licensed controls และ SAP-K01 positive. ยืนยัน assessment, licensed slot และ publication ในขอบเดิม โดยตรวจว่า wire ปัจจุบันมี combined proof แค่ไหน. |
| ผ่าน / ตก / ผ่าน | IPS-A01/FPA-02 relabel กับ exact cue/endpoint. ใช้แยก role poisoning จาก local S และ geometry. Target independent B และ strict snapshot proof ยังไม่มี executable wire. |
| ผ่าน / ตก / ตก | SAP-S02. ตรวจ semantic retention และการงด assertion แยกกัน. |
| ผ่าน / ไม่จำเป็น / ผ่าน | Native role-free สองทิศยัง `NOT_VERIFIED`. Positive แบบ synthetic จะไม่นับแทน. Boundary policy และ Frozen public oracle ยังรอ Owner. |
| ตก / ผ่าน / ผ่าน | SAP-S01 ตรวจ no assertion ขณะ R evidence และ cue เดิมอยู่ครบ. |
| หลาย Frame | IPS-N01 และ native multi-frame replay. คง per-typed-Frame admission และ ABSTAIN เมื่อประกอบไม่ได้. |

สำหรับข้อสรุปที่พึ่ง Fragment Role จริง ต้องมี dependency ที่ resolve ถึง licensed slot ของ R เดียวกันก่อนใช้ข้อสรุปนั้น. Test-design เพิ่มไว้ในสัญญา ส่วน native typed assessment ที่ต้องพึ่ง R ยังไม่มี positive/negative pair ที่ bind R ใน wire ปัจจุบัน จึง `NOT_TESTED`. Frozen/P0-F02 conflict และ IPS-F01/S01/A03/K01 ตามรอบก่อนคง `OWNER_DECISION_REQUIRED`.
