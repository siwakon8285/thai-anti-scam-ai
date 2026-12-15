# TASK-022 · P0 Fragment Authority & Source Coverage Contract

**Proposed · `P0_NONFROZEN_AUTHORITY_FIXTURES_READY_FOR_OWNER_REVIEW`**

ขอบ assertion คือ Pilot typed independent assessment ที่จับคู่ `PARTIAL_ARGUMENT` กับ direct `STATE` ด้วยจุด. ตรวจ Source Coverage ต่อ Candidate ทั้งข้อความที่ส่งเข้า Arbitration ในขอบ P0 รวมทางอ่านคู่ unresolved fragments ที่มีอยู่. คู่ที่เป็น `UNRESOLVED_DEPENDENCY` คงการงด assertion แม้ครอบคลุมต้นฉบับครบ. การใช้ authority กับ `PARTIAL_AFFECT`, counted graph acquisition และ legacy constructions อื่นต้องทบทวน proof และผลเดิมของแต่ละเส้นทางแยกกัน. [Grammar Composition Contract](thai-pilot-r36-s2-grammar-composition-contract.md#partial-understanding-and-boundaries) · [Test-first Matrix](thai-pilot-r36-s2-p0-fragment-test-matrix.md)

## Role Authority Mapping

| Role ที่อนุญาต | Predicate ที่มีใน lexical path ของเจ้าของ | Construction และหลักฐานบังคับ |
| --- | --- | --- |
| `DESTINATION` | grounded `MOVE/DESTINATION` เช่น «ไป» | มี actor, ไม่มี cue `ORIGIN` ในช่องนั้น, มี unresolved nominal หลังหัวกริยาและก่อน `ASPECT/PRIOR` หรือ `ASPECT/COMPLETED` |
| `ORIGIN` | grounded `MOVE/ORIGIN` เช่น «มา» | มี actor, มี cue `ORIGIN` ที่ผูกกับ predicate เช่น «จาก», มี unresolved nominal ก่อน retrospective aspect |
| `THEME` | grounded `VERB` ที่มี complement license ใน snapshot หรือ `THEME_REQUIRED` เช่น `อ่าน/READ` | parent อนุญาต theme และ hierarchical nominal, มี actor, มี unresolved nominal object ก่อน retrospective aspect |

- ขอบ `PARTIAL_ARGUMENT` เดิมต้องเป็น declarative และไม่เป็น future construction. หัวกริยา cue และ aspect ต้องอยู่ใน construction และ fragment เดียวกันตามลำดับ lexical เดิม ใช้ sense/valency ของ snapshot เจ้าของ ตรวจการใช้คำกำกวมตามหน้าที่จริง เช่น «มา» ท้ายในฐานะ aspect ให้สิทธิ์ด้านเวลาเท่านั้น
- `UnresolvedReference.role` และ `UNRESOLVED_NOMINAL_ARGUMENT` เป็นผลที่ต้องทวนกับหลักฐาน. ผลที่ยืนยันได้คือ slot ยังไม่ทราบค่า `UNRESOLVED` และ nominal head ยังไม่ grounded ใน reading นี้.
- `DISCOURSE_BOUNDARY/INDEPENDENT` ต้องมีจุดที่เป็น lexical evidence ของเจ้าของจริง และ endpoints `0→1` ตามลำดับข้อความ โดยมี `PARTIAL_ARGUMENT` และ direct asserted `STATE` อย่างละหนึ่ง. ตรวจ identity ของ Relation, cue และ endpoint Acts กับ Candidate ที่ได้รับสิทธิ์ใน Analysis/Turn นี้. Relation ให้สิทธิ์แยก focus ส่วน predicate กับ construction ให้สิทธิ์ slot. การขาดสิทธิ์ใดสิทธิ์หนึ่งทำให้ Candidate นี้ไม่มีสิทธิ์แข่งขันในขอบ typed independent
- เปลี่ยน valency ผ่าน resource schema และ snapshot ได้ด้วย predicate family เดิม. ถ้าลบ license เพียงตัวเดียว slot ต้องหมดสิทธิ์ และเมื่อคืน license ต้องได้ slot ตาม construction โดยไม่มีการเปลี่ยน Python หรือเพิ่มความหมายให้ nominal ที่ยัง unresolved

### Predicate Authority และ Argument Evidence

| หลักฐาน | สิ่งที่ B1 ต้องย้อนตรวจ |
| --- | --- |
| **Predicate Authority** | Grounded lexical sense ใน path ที่ลงทะเบียนกับ Candidate/Analysis/Turn นี้, construction และ parent policy, actor, cue, aspect, scope และ valency ตาม Knowledge Snapshot ที่ใช้ตอนวิเคราะห์. `THEME_REQUIRED` ใน sense กับ complement relation ใน snapshot เป็นแหล่งสิทธิ์คนละทาง. หลักฐานหนึ่งทางที่ตรวจได้พอสำหรับ construction นี้ |
| **Argument Evidence** | Argument slice หลัง predicate และ cue ที่จำเป็นและก่อน aspect ตาม construction, owned lexical instances และ unresolved constituents ในลำดับต้นฉบับ. Reference ผูกกลับไปยัง slot ของ predicate นั้น. ตรวจว่าช่วงและชิ้นจริงครอบคลุม argument โดยไม่เอา actor, predicate, aspect หรือ boundary มาสวมเป็น operand |
| **Relation และ endpoints** | `DISCOURSE_BOUNDARY/INDEPENDENT` กับ cue และ Acts ของ Candidate เดียวกันให้สิทธิ์แยก focus. Relation ที่ผูก clause กับ fragment ต้องสอดคล้องกับ argument license ที่ตรวจแล้ว. จุดหรือ Relation เพียงอย่างเดียวให้สิทธิ์ Semantic Role ไม่ได้ |

B1 ตรวจคู่ authority/argument ที่ตรงกันทั้ง owner, construction, role และตำแหน่งจริง. การแทน predicate หรือ valency ต้องประเมิน Role ใหม่ แม้ Reference, span และ Entry ของ argument ยังเหมือนเดิม. หลักฐานจาก Candidate อื่นใช้แทน owned predicate, Argument Evidence หรือ Relation ไม่ได้แม้มีค่าเท่ากัน. ถ้าสอง reading ได้สิทธิ์คนละทาง ให้เก็บ proof แยกตามเจ้าของ.

### Knowledge Snapshot Binding

**Reconciliation · Proposed.** R03 ตรึงค่าของ `fragment.authority.snapshot` เทียบ `KnowledgeBase.digest` เพื่อวินิจฉัยชุด resource เดิม. Graph Fingerprint ของ effective permissions และ exact Snapshot Identity เป็นข้อมูลแยกที่ authority verifier ต้องทวนกับ owner. ข้อเสนอ S/R/B/C แยก local assessment ออกจากสิทธิ์เผยแพร่. F02 ยังใช้ exact oracle เดิมและยังมี `CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION` กับ Frozen intake/B1/handoff. [Canonical Graph Fingerprint](thai-pilot-snapshot-authority-contract.md#canonical-graph-fingerprint) · [Exact Wire](thai-pilot-independent-proof-contract.md#exact-wire-contract--final-adjudication)

- ผูก authority กับ snapshot ที่สร้าง lexical path และใช้ตัดสิน construction ณ เวลาวิเคราะห์. ตรวจทั้ง provenance ของ sense และ record ที่ให้ valency จริง. Entry ที่มีค่าตรงกันใน snapshot สองชุดอาจมี complement license ต่างกัน. Digest ใช้ระบุชุดความรู้ที่ตรวจย้อนกลับได้ และยังต้องตรวจ owner กับ proof context เดิม.
- Source Selection และ Planner ต้องใช้ snapshot ของ selected owner. การประเมินข้อความเดิมด้วย snapshot อื่นหรือสลับ order ห้ามเปลี่ยน owner/proof ของผลก่อนหน้า. ทดสอบ predicate license และ complement-only license แยกกันที่ Public Analyzer และทดสอบการส่ง reading ที่เคยมีสิทธิ์เข้าสู่ snapshot ที่ถอนสิทธิ์ที่จุด intake.
- ใช้ `AssessmentProof.resolve()` สำหรับ diagnostic trace ด้านล่าง. เก็บ trace แยกจาก public `Plan.basis` และผูกกับ proof ของ selected owner. Trace ต้องคงค่าเดิมหลังวิเคราะห์ source เดิมด้วย snapshot อื่น. R03 ต้องคืน digest ของ snapshot เจ้าของ. หาก Runtime ยัง resolve ไม่ได้ ให้นับเป็น Expected RED ของ Contract Closure. ผล behavior และ resource controls แยกจากผล trace.

| สิ่งที่ย้อนตรวจ | ข้อผูกพันของ diagnostic proof |
| --- | --- |
| `fragment.authority.snapshot` | SHA-256 ของ immutable Knowledge Snapshot ที่ Candidate ใช้จริง. Intake และ B1 ต้องตรวจ snapshot context ที่ผูกกับ owner เดิมด้วย เพราะ digest เท่ากันยืนยันความเท่าของชุดข้อมูลและให้สิทธิ์ย้าย proof ข้าม Analysis ไม่ได้ |
| `fragment.authority.predicate` | Lexeme instance ของ predicate ที่ลงทะเบียนกับ owner. Entry, sense, licensing status และ source provenance ย้อนถึง snapshot เดียวกัน |
| `fragment.authority.license` | แหล่งสิทธิ์ที่ใช้จริง ได้แก่ `MOVE` ตาม construction, `THEME_REQUIRED` จาก sense หรือ `COMPLEMENT` จาก resource. ค่านี้ใช้ร่วมกับ cue/endpoint proof และ scope เดิม |
| `fragment.authority.valency` | Immutable argument metadata ของ predicate sense ที่ใช้จริง. การมี `THEME_REQUIRED` ให้สิทธิ์ slot ตาม grammar ซึ่งยังต้องมี argument slice ที่ตรวจได้ |
| `fragment.authority.complements` | Tuple ของ owned complement resource records ที่ใช้ให้สิทธิ์. ว่างเมื่อเลือก license จาก sense หรือ MOVE. สำหรับ derived complement ให้ย้อนหลักฐานถึง resource และการสืบทอดที่ใช้จริง. Complement อนุญาตชนิด slot โดยยังไม่ยืนยันค่าของ nominal ที่ unresolved |
| `fragment.argument.reference` | Reference instance ของ owner ที่ผูก role กับ predicate/construction ที่ตรวจแล้ว. Evidence ภายในย้อนถึง argument path เดิม |

ตรวจ `proof.owner`, source/turn และ Relation/Act bindings ตามสัญญาเดิมร่วมกับ trace. ถ้า resource A/B เปลี่ยนเพียง license ให้ trace ของ A คงของ A และ trace ของ B คงของ B แม้ข้อความ, spans และความหมายของ independent assessment ตรงกัน.

## Source Coverage Model

ตรวจต่อ Candidate ก่อนใช้ coverage จัดอันดับ โดยเริ่มจาก `TextView.raw` ทั้งฉบับและ NFC view ที่ตรวจย้อนกลับได้. ตรวจช่วงก่อน Act แรก ระหว่าง Acts หลัง Act สุดท้าย และ gaps ระหว่าง unknown spans รวมถึงช่วงที่ไม่มี lexical edge. span ทั้งหมดนับ Unicode code points แบบครึ่งเปิด.

| การจัดประเภท | สิทธิ์และ invariant |
| --- | --- |
| `GROUNDED_LEXICAL` | ช่วงที่อธิบายด้วย owned grounded sense และหน้าที่จาก construction. Lexical constituent ที่รู้จักภายใน unresolved phrase ยังเก็บเป็นหลักฐานประกอบโดยไม่กำหนดค่าให้ทั้งวลี |
| `UNKNOWN / UNRESOLVED` | เนื้อหาที่ยังไม่ได้อธิบาย รวม OOV, opaque, lexical-only หรือช่วงที่วลีหรือ attachment ยังไม่ตกลง. ต้องรักษาข้อความและขอบจริง แม้ไม่มี lexical match. ช่วงที่เหลือค้างใน path และยังไม่ได้จัดประเภทไม่ทำให้ Candidate มี coverage ครบ |
| `BOUNDARY` | Cue ที่มีพิกัดของตนและได้รับสิทธิ์จาก Relation/endpoints. ห้ามใช้เป็น unresolved operand. ตรวจว่า typed independent unknown ไม่ทับ cue ทั้ง RAW และ NFC |
| `WHITESPACE` | ย้อนถึงช่องว่างจริงทั้งภายในและระหว่าง Acts รวมส่วน RAW ที่ `strip()` ตัดจาก NFC view. ช่องว่างที่อยู่ใน envelope ของ fragment ยังคงอยู่ในต้นฉบับและไม่แทนเนื้อหาข้างเคียง |
| `PUNCTUATION` | Punctuation ที่ไม่ได้จัดเป็น boundary คงตำแหน่งและหน้าที่จริง. Cue ที่เปลี่ยน modality หรือ scope ต้องเก็บผลทางความหมาย. Non-operand punctuation เช่น tail ที่ construction อนุญาตอธิบายได้โดยไม่ต้องเพิ่ม grounding |

ทุกตำแหน่งมีประเภทหลักหนึ่งประเภทใน inventory ของ Candidate. `Candidate.unknown` เป็น envelope เดิมสำหรับ diagnostics และอาจครอบ grounded scaffolding กับ whitespace ภายใน. ใช้ขอบจาก content slice ของ fragment และตรวจรายการย่อยโดยนับเนื้อหาแต่ละตำแหน่งครั้งเดียว. Legacy projection ที่เก็บจุดใน envelope เดิมยังคงพิกัดเดิมในผลส่งออก โดย inventory นับจุดเป็น `BOUNDARY` แยกต่างหาก. Act span หรือ bounding envelope อย่างเดียวใช้ยืนยัน coverage ของ content ภายในหรือภายนอกไม่ได้.

ตรวจทุก fragment แยกกันในแต่ละ Candidate และ Source เดียวกัน. Reference ต้องมี Act และ unknown สอดคล้อง. Candidate ที่ตัด unknown, ทิ้ง tail หรือทิ้ง gap ต้องถูกตัดก่อนจัดอันดับหรือ coalesce. Candidate ที่รักษา source ได้ครบยังแข่งขันได้. ถ้า unknown อาจเปลี่ยน target, polarity, modality, attachment หรือ scope ของ focus ให้คง uncertainty. สำหรับ source ที่ไม่มี eligible Candidate เพราะ unsupported construction ให้คง `UNSUPPORTED/COMPLETE` ตามเดิม.

### RAW/NFC และ Boundary Invariants

- ตรวจ canonical relationship ของ **แต่ละ NFC component กับ RAW origins ของ component นั้น** จาก `TextView.raw` และนโยบาย normalization ที่ Analysis ใช้. Bounding span, union ของ positions และ shared RAW identity เป็น checks ประกอบ. การสลับ origins ระหว่างสอง components โดยคงทั้งสามค่าเดิมยังเป็น mapping ผิด. การเทียบกับ `TextView.span()` เพียงอย่างเดียวทวนความถูกต้องของ mapping ใน view ไม่ได้.
- `EXACT` ต้องได้ทั้งพิกัด ข้อความ และ component relationship ตรงกัน. `COVERING` ใช้กับ canonical composition/reordering เมื่อ grouped origins ตรงต้นฉบับและย้อนกลุ่มร่วมได้ครบ. `UNAVAILABLE` ตามธรรมชาติเกิดได้เมื่อ subspan แยกจาก shared group ไม่ได้. เก็บเป็น uncertainty ในกลุ่มที่ย้อนกลับได้ และห้ามใช้ subspan นั้นเป็น proof ของ operand/cue. รักษา independent focus ที่มี proof ครบเมื่อ uncertainty อยู่นอก dependency และ coverage ของกลุ่มเดิมครบ.
- Mapping ที่ขาดหรือสลับ origins ผิดเป็น integrity failure. ถ้าเสียเฉพาะ Candidate ให้ตัด Candidate นั้น. ถ้า TextView ต้นทางเสีย ให้ปฏิเสธทุก Candidate ที่พึ่ง mapping นั้น. กรณีธรรมชาติที่หลักฐานไม่พอเฉพาะ assertion ใช้ `ABSTAIN` ที่ Planner โดยคง Analysis Verdict.
- จุดที่เป็น boundary ต้องแยกจาก unknown และ reference evidence; trailing whitespace ก่อนจุดและช่องว่างหลังจุดยังต้องอธิบายได้. เมื่อสลับทิศ fragment/focus หรือเปลี่ยน spacing ให้เลื่อน offsets ตาม RAW/NFC จริงและคง Role และข้อยืนยันเดิม

## Cross-layer Consistency

| ชั้น | ข้อผูกพัน |
| --- | --- |
| Candidate Registration และ B1 Admission | ใช้ Role Authority และ Source Coverage ของ owner/view เดียวกัน. Candidate ที่ขาดสิทธิ์หรือ coverage ไม่สร้าง proof และไม่เข้าสู่กลุ่มที่แข่งขัน. การเรียก B1 โดยตรงต้องปฏิเสธ record เดียวกันแม้ไม่ผ่าน intake |
| Arbitration | จัดอันดับเฉพาะ Candidate ที่ผ่าน และคง Candidate ที่ถูกต้องทั้ง A/B และ B/A. กรณี Shared PARTIAL รักษา proof แยกราย owner. เมื่อสลับลำดับ identities ของผลข้าม Analysis เทียบจาก Candidate และจุดที่เป็นเจ้าของภายใน Analysis ของตน |
| Source Selection | Resolve เฉพาะทะเบียน origin/turn เดิมและ selected owner ที่มีสิทธิ์. ห้ามย้าย authority ไป peer ด้วย equality หรือทดแทน authority/coverage ที่ขาดด้วย record ของอีก owner. อาจใช้ proof ที่ตรวจแล้วหรือทวนเกณฑ์เดิม |
| Planner Handoff | คง Analysis Verdict, search completeness, evidence และ unknown ของ projection owner. หาก handoff ละหรือสับเปลี่ยน Relation, endpoint, unknown, Frame, owner หรือ proof ของ fragment ให้ปฏิเสธเฉพาะแผนที่พึ่งหลักฐานนั้น. แผนยังตอบ independent focus ได้เมื่อ dependency ครบ; `PARTIAL/COMPLETE` คงเดิม |
| Realizer | เรียก assessment realization เฉพาะ Frame ที่ผ่าน admission. ถ้าไม่มีหลักฐานพอสำหรับ assertion ที่เสนอ ใช้ `ABSTAIN` ที่ระดับ Plan และเรียก Realizer 0 ครั้งในขอบนี้. กรณีวิเคราะห์จบแล้วแต่ไม่มี Candidate ที่ใช้ได้ คง `UNSUPPORTED/COMPLETE` และงด assertion ตาม API เดิม. Analysis `ABSTAIN` จาก search budget เดิมยังใช้ตาม Frozen Contract |

เกณฑ์นี้อธิบาย observable behavior โดยไม่กำหนดจำนวน validators, รูปแบบ proof ใหม่ หรือ reason code ใหม่. การอ้าง owner-bound proof ที่ตรวจได้จากแหล่งเดียวช่วยให้เช็กซ้ำที่ B1 และ handoff โดยไม่เกิดกติกาคู่ขนาน

## Semantic Oracle

| มิติ | หลักฐานตรวจอัตโนมัติ |
| --- | --- |
| Speaker, target และ attribution | Assessment target ย้อนถึง owned subject และ person. ใน control ผู้ใช้เป็นผู้ให้ assessment ของ third party. ตรวจ source ของ proposition แยกจากถ้อยคำที่ Realizer ใช้ระบุผู้พูดหรือผู้ถูกพูดถึง |
| Semantic Role, quality และ negation | ตรวจ Role ที่ fragment อ้างและสถานะ `UNRESOLVED` โดยไม่ส่งค่าให้ Realizer. ตรวจ grounded quality sense, polarity และ operand ของ NEG ใน typed Frame. ตรวจ `negates=PREDICATE` ของ clause predicate และ modifier polarity ของ `ROLE_COMPLEMENT` ตาม construction |
| Clause scope และ modality | ตรวจว่ามีเพียง direct asserted independent Frame ที่ได้รับสิทธิ์เข้าการเรียบเรียง และ proof ย้อนถึง Frame, Act และ Relation เดียวกับ owner. เก็บการปฏิเสธ quote, question และ dependent clauses ตาม Frozen controls |
| Unsupported assertion | ไม่มี Frame หรือ payload ที่ยืนยันความหมายของ unknown. เมื่อ proof ไม่ครบ Plan งด assertion และ Realizer 0 ครั้ง. ตรวจ identity ของ Evidence และ records ที่เป็นเจ้าของ โดยไม่ผูก identity ของ tuple ที่ใช้บรรจุ |

**Human Evaluation · Surface semantics** ผู้ประเมินตรวจว่า text ถอดความ proposition เดิม, ระบุผู้ให้ assessment และเป้าหมายถูก, คง quality/negation และไม่เพิ่ม assertion. ยอมรับการสลับลำดับคำและการถอดความ. ประโยคที่ใช้คำตรงแต่กลับ polarity หรือโยก attribution ต้องตก rubric. หากไม่มีการประเมินให้บันทึก `NOT_TESTED` สำหรับ surface meaning แยกจาก automated structural PASS.

## Transfer Evidence ก่อนแก้ Runtime

| ช่องว่างและ symbol | กลไกที่เสนอ | หลักฐานที่ตรึง |
| --- | --- | --- |
| `grammar._unresolved_argument` ใช้ predicate/valency ตอน parse แต่คืน Reference ที่มีหลักฐานเฉพาะ argument. `assessment_binding._clause_relations` ตรวจตำแหน่ง, cue และ Reference identity โดยยังไม่ทวน construction กับ declared Role | ใช้ authority ราย fragment จาก grounded head + cues + construction + owned argument. เก็บ proof หรือทวนหลักฐานเดียวกันเมื่อรับและส่งต่อ. คง headless slot และห้าม cross-owner | P0-A01–A07, R01 ครอบ MOVE สองบทบาท/VERB และ A/B ที่เปลี่ยน valency |
| `model.candidate_structure_issue` ตรวจรูปพิกัด. `assessment_binding._clause_relations` ตรวจ containment กับ overlap. `_analyze` ใช้ผลรวมความยาว unknown | ตรวจ source inventory/assignment เทียบ boundary และ envelope ก่อน arbitration. ทวน RAW source positions เมื่อ mapping ยุบหรือสลับลำดับ | P0-C01–C08 ครอบ gap, deletion, interior spacing, cue, canonical mapping และ trimmed whitespace |
| `source_binding.SourceSelection` และ `planner._plan_independent_assessment` ผูก projection จริงและเรียก B1 ซ้ำ. ช่องว่างที่ B1 ยอมรับจึงไปถึง realization ได้ | ยืนยัน proof ราย owner ณ จุดใช้ และเก็บ Analysis Verdict เมื่อ Plan ไม่รับ. คง owner หลักและ proof ของ peer | P0-H01–H03 ครอบ missing handoff และ shared/reordered positives |
| Contract Repair พบ owned predicate ที่ถูกใช้ผิดหน้าที่, source tail ที่อยู่นอกทุก Act, RAW origin transposition และ complement ที่ต่างแม้ Entry เท่ากัน | ผูก authority กับ argument และ snapshot ที่ใช้จริง. ตรวจ inventory ทั้งต้นฉบับและ mapping ราย component ก่อน ranking. ใช้ typed semantic oracle แยกจาก Surface Evaluation | P0-A08–A10, C09–C13 และ R02–R04 ตรึง owner, boundary, unknown และ independent focus; verification ของ snapshot diagnostic path รอ Runtime |
| Contract Closure ตรวจว่า `AnalysisOrigin` และ `AssessmentProof` ยังไม่มี fragment snapshot provenance; Frozen S2 ใช้ช่วงสาม code points กับ oracle ด้าน ownership ที่ต้องมีสี่องค์ประกอบใน grammar ปัจจุบัน | แยก coordinate/ownership assertions และตรึง diagnostic trace ที่ตรวจจาก owner/snapshot เดิม; เลื่อนการย้าย Frozen Fixture จนกว่า Owner ตรวจรับ | F01–F03 ตรวจพิกัดและ lawful projection; C14 ตรวจ gap สองทิศ; R03/R05 ตรึง trace RED; S01 ตรวจ typed attribution และ negation |

PyBot snapshot `7d63c7f` แสดงใน `_clauses()` ว่าการใช้ discourse marker ขึ้นกับบริบทของ clause และตัวแบ่งบางชนิดมีนโยบายเฉพาะ. ใช้แนวคิดเรื่องขอบที่มีเงื่อนไข. UD อธิบาย nominal dependents กับ predicate และความต่างของ core object กับ oblique เป็นกรอบเปรียบเทียบ โดย Role mapping ภาษาไทยด้านบนอ้างจาก construction และทรัพยากรของ Pilot เอง. UAX #15 อธิบาย canonical equivalence และ NFC การกำหนด RAW source position เป็น invariant เพิ่มของ Pilot [PyBot snapshot](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L5359) · [UD object](https://universaldependencies.org/u/dep/obj.html) · [UD oblique](https://universaldependencies.org/u/dep/obl.html) · [UAX #15 rev. 58](https://www.unicode.org/reports/tr15/tr15-58.html#Norm_Forms)

การตรวจ shape/span อย่างเดียวมีต้นทุนต่ำและรักษา wire เดิม แต่แยก permission, role spoofing และ coverage gap ไม่ได้. การ parse ซ้ำทั้ง input ทุกชั้นทำให้ตรวจที่มาง่ายขึ้นบางส่วน แต่เพิ่มต้นทุนและความเสี่ยงเรื่อง lexical ambiguity/cache. แนวทางให้ owner ถือหลักฐานที่ตรวจซ้ำได้เฉพาะ fragment ช่วยจำกัดงานและอธิบายข้อปฏิเสธได้ ใช้ข้อมูลใน RAM และพิกัดจาก Standard Library เดิม. การวัดต้นทุนและ portability ของกลไกจริงรอ Implementation ที่ได้รับอนุมัติ

## Frozen S2 Coordinate และ Ownership Oracles

- **Coordinate Oracle** ใช้ RAW/NFC เดิม «เขาไม่ดี.ซซซ» และพิกัด `[9,12)` ของ «ซซซ» เท่าเดิม. ช่วงนี้เก็บเป็น UNKNOWN ที่ย้อนต้นฉบับได้. สัญญา coordinate ไม่ให้สิทธิ์แก่ THEME หรือ ORIGIN. P0-F01 ตรวจพิกัดโดยตรง และ P0-F02 กำหนดให้ B1 ปฏิเสธทั้งสอง Role เมื่อฉีด record เดิมที่ไม่มี predicate.
- **Ownership Oracle** ใช้ Source คู่ใหม่ที่มี THEME และ ORIGIN ที่ได้ authority จาก construction และ snapshot จริง. พิกัดของแต่ละหลักฐานยืนยันกับต้นฉบับของคู่ใหม่นั้น และไม่ถูกนำไปแทน `[9,12)` ใน Coordinate Oracle. ตรวจ A/B และ B/A โดยตรึง projection owner ทีละ Role. คง `PARTIAL/COMPLETE`, proof ราย owner และ Realizer หนึ่งครั้งสำหรับ focus ที่ผ่านการตรวจ. Public arbitration ของทางอ่านที่ต่าง Role ยังมีสิทธิ์คง ambiguity.
- **Frozen S2 Preservation** คง fixture, IDs, assertions และ expected coordinates ทุกไบต์. Proposed Diff รอบ Closure อยู่ในประวัติ. งานรอบนี้แยก ownership controls เป็น non-Frozen tests และเก็บ Frozen suite เป็นหลักฐานของพฤติกรรมเดิม. การที่ Frozen legacy fixture ผ่าน B1 ปัจจุบันไม่ได้ให้สิทธิ์ Role และ P0 gate ต้องใช้หลักฐานชนิดเดียวกันทุก caller ในขอบที่อนุมัติ. [Before/After เดิม](../reports/thai-pilot-r36-s2-p0-contract-closure.md#frozen-s2-beforeafter) · [Frozen Integrity](../reports/thai-pilot-r36-s2-p0-nonfrozen-fixtures.md#frozen-s2-integrity)

## Non-Frozen Authority Fixtures

| Provenance | ขอบการตรวจ |
| --- | --- |
| `PUBLIC_PIPELINE` | เรียก Analyzer ด้วย foundation snapshot จริง. ใช้ `ไป/s.129` สำหรับ DESTINATION, `มา/s.130` และ `จาก/s.131` สำหรับ ORIGIN, `อ่าน/s.025` และ READ complement records สำหรับ THEME. ตรวจ actor, retrospective aspect, unresolved argument, construction, snapshot และ selected owner จากหลักฐานที่เกิดจริง |
| `REAL_LEXICAL_INJECTED` | ใช้ records หรือ lexical paths จาก public parse ทดสอบ intake, direct B1 และ handoff. Shared PARTIAL ใช้สอง records ที่ Grammar และ registration สร้างบน Analysis เดียวกัน แล้วจัด selected set ใน test seam เพื่อสลับ owner. การทดสอบนี้ตรวจการใช้ proof ร่วมโดยยังคงความหมายของ focus |
| `SYNTHETIC_TYPED_FIXTURE` | ใช้ TextView known-answer «เขาไม่ดี.ซซซ» เพื่อยืนยัน `[9,12)` โดยไม่มี Role, Candidate, B1 หรือ Realizer. แยกจาก ownership และ public coverage |
| `MUTATED_EVIDENCE` | ระบุจุดที่เปลี่ยนจาก lawful record ทีละเงื่อนไข. รวม foreign predicate/argument/Relation, missing argument, mismatched Role, และ owner context ที่ถูกจับใหม่โดยไม่มี trusted snapshot. ตรวจคู่กับ source เดียวกันทั้ง AB และ BA เมื่อมี A ที่มีสิทธิ์ |

Predicate Authority ต้องอาศัย head instance ที่มาจาก path และ snapshot ที่ใช้ parse. Argument Evidence ต้องตรวจทั้งลำดับและความครบของ direct spans และ identity ของ Lexeme ภายใน nominal constituents. ถ้าเปลี่ยนเพียง `AnalysisOrigin` แล้วจับ record เดิมเข้าทะเบียนที่ไม่มี snapshot context ต้องไม่เพิ่มสิทธิ์ให้ record นั้น แม้ `TextView`, spans และค่า `Entry` เท่ากัน. การ replay ด้วย licensed snapshot ต้องพึ่งผลของ Runtime จริงและเก็บ R03 เป็น Expected RED จนกว่าจะ trace ได้.

Resource-only contrast ใช้ foundation snapshot หนึ่งชุด และสำเนาที่ถอนเฉพาะ READ complement records ในหน่วยความจำ. ตรวจ equal-valued `Entry`, owner และ digest โดยไม่อาศัยชื่อคำในกฎ Python. กลไกใช้กับ predicate class และ construction เดิม. การเพิ่มคำในขอบนี้ต้องมาจาก resource หรือ knowledge representation ที่ตรวจได้. [Fixture design และหลักฐาน](../reports/thai-pilot-r36-s2-p0-nonfrozen-fixtures.md#non-frozen-fixture-design)
