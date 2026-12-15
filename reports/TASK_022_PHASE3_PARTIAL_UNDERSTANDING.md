# TASK-022 Phase 3 · Partial Understanding & Natural Clarification

**OPEN · Local verification completed · รอ Owner Verification และ Independent Review**

CPython 3.14.8 · macOS arm64 · Experimental Pilot

## 1. Root cause และ Runtime changes

| เส้นทาง | จุดแรกที่ผลเปลี่ยน | การแก้ |
| --- | --- | --- |
| Known clause กับ bare OOV | `_sequence` ต้องอ่านได้ทั้งสองฝั่งจึงส่ง parent Candidate. เมื่อ OOV อยู่ฝั่งแรกจะหยุดก่อนอ่านฝั่งถัดไป. `_analyze` ไม่เข้า clausal retry เดิมสำหรับคู่นี้ | เมื่อค้นครบแล้วได้ UNSUPPORTED และยังมี unknown ให้ Clause Evaluator ตรวจ endpoint ทั้งสองฝั่งบน exact lexical path ภายในงบ. คืน `Analysis.clause_diagnostics` จาก Frame และ Act ที่ Grammar ออกจริง หลังเสร็จสิ้นการวางคำตอบ |
| Same-clause unknown กับผู้ถูกอ้างถึงกำกวม | `_participant_only_ambiguity` ต้องมี independent focus เมื่อมี unknown. ถ้าเป็น suffix ใน clause เดียวจึงตกไปที่คำถาม STOP/CLOSE | เทียบ admitted owners ทุกทาง. ถามผู้ถูกอ้างถึงเมื่อมี person marker ใน Frame และ semantic claim, Act กับพิกัดตรงกันโดยต่างที่ Actor. คำถาม STOP/CLOSE ต้องมี Act ของทั้งสองทางจริง |
| Semantic Sufficiency | Typed Frame ใน local clause ยังไม่พิสูจน์ขอบและข้อสรุประดับ turn | จุดใน diagnostic เป็น lexical cue. การยืนยัน licensed partial ยังใช้ Candidate Admission, SourceSelection, B1 S/B/C และ R ตาม dependency. ClauseDiagnostic คนละ type กับ Candidate และอยู่ภายนอกทะเบียนและ Planner. JSON แสดงรายการเมื่อมี diagnostic |

Diagnostic pass รับคู่ endpoint ที่มีจุด ASCII หนึ่งตัวบน exact path, มีเนื้อหาทั้งสองด้าน และมี UNKNOWN. Quote, conditional, protected opaque content, จุดหลายจุด และเครื่องหมายอื่นไม่เริ่ม route นี้. สิทธิ์เผยแพร่จาก role-free fragment ยังรอ Owner. UNKNOWN ไม่สร้าง Actor, Theme, Predicate หรือ Relation.

### Test-first และ Transfer Evidence

- ตรึงความต่างที่ `grammar._sequence`, การจัด diagnostic pass ใน `_analyze` และ `planner._participant_only_ambiguity` จาก Discovery และ before replay. เลือกใช้ Clause Evaluator และ exact record ใน Analysis เดิม เพื่อรักษา identity โดยไม่ต้องเพิ่มทรัพยากร.
- Oracle กำหนดให้ bare OOV มี diagnostic และไม่มี assertion, licensed fragment มี B1 และ Grant เดิม, Actor ambiguity ที่มี unknown เดียวกันถามผู้ถูกอ้างถึง, และ STOP/CLOSE ที่มี Act รองรับยังได้คำถามหรือคำตอบเดิม. สลับลำดับอนุประโยคหรือ lexical paths แล้ว claim set คงเท่าเดิมและพิกัดอ้างถึงต้นฉบับได้.
- **RED** `python3 -B -m unittest tests.test_thai_pilot_partial_diagnostics` · Exit 1 · 8 methods, 16 failing subtests, 0 errors ในรอบที่ตรึงแล้ว. แก้ syntax และตำแหน่ง capture ใน test harness ก่อนบันทึก RED นี้. Runtime ยังเดิมในรอบดังกล่าว.
- **GREEN** คำสั่งเดิม Exit 0 · **8 methods / 35 subtests**. Transfer จาก assessment ระดับ predicate ไปยัง role complement, จาก READ ไปยัง WRITE และจาก FEEL ไปยัง READ ที่มี Actor กำกวม. เทียบทั้งสองลำดับของ bare OOV, unknown suffix และ licensed THEME/ORIGIN รวมการกลับลำดับ lexical paths ที่ Runtime ออกจริง.
- **Negative controls** Unknown กลาง negation, comma, ellipsis, quote, OPAQUE decimal/URL, จุดเปิดต้นข้อความ, สามช่วง และหมด lexical budget. Probe ที่ปฏิเสธข้อสรุปในขอบที่ตรวจมี formatter เชิงยืนยัน 0 ครั้ง. `หยุด` คง STOP_TOPIC/CLOSE; `หยุดเรื่องนี้` คง STOP_TOPIC และ `ลาก่อน` คง CLOSE.

ใช้ผล Discovery ที่ให้พิจารณา cue ร่วมกับขอบที่ Grammar ยืนยันและแยกข้อสรุปตาม proof. การเพิ่มรายการเครื่องหมายโดยลำพังยังแก้การสูญหายของ local reading ไม่ได้. กลไกนี้ใช้โครงสร้างหลักฐานเดิมภายใน turn. [PyBot clause construction](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L5359) · [Thai Sentence Boundary Detection](https://aclanthology.org/C16-1031/) · [Unicode UAX #29](https://www.unicode.org/reports/tr29/#Sentence_Boundaries)

## 2. Semantic Sufficiency และ Ownership

- **Actor / Predicate / Theme** เก็บ local Frame ที่มีหลักฐานพร้อม unknown. การถามแบบ Actor-only ต้องมี Predicate, Theme, Act และขอบร่วมกัน. ถ้า suffix ยังอาจเป็น role ให้คงช่องว่างไว้และถามเจาะจงเท่าที่ claims อนุญาต.
- **Polarity / Modality / Negation Scope / Temporal Meaning** การเปรียบเทียบใช้ Frame กับ Event จริง รวมลำดับ operators, evidence, scope และ attachment. Unknown ที่อาจกระทบ claim ยังต้องผ่านกติกาเดิมก่อนเผยแพร่. `เขาไม่ฬฬฬดี` ไม่สร้าง Frame และ `แกไม่อ่านซซซ` ถามผู้ถูกอ้างถึงโดยไม่ยืนยันผู้กระทำ.
- **Diagnostic trace** `เขาไม่ดี.ฬฬฬ` มี exact issued จุด `[8,9)`, local Frame span `[0,8)` และ global unknown `[9,12)`. เทสต์ตรวจ `is` ของ Frame/Act tuples จาก Grammar output, exact owner path ของ Snapshot และ AnalysisOrigin เดิม. Selection ที่ Planner ได้ไม่มี owner; published projection, candidates และ selected indices ว่าง.
- **Licensed comparator** `เขาไม่ดี. ฉันอ่านฬฬฬแล้ว` มี fragment envelope `[10,24)` กับ THEME operand `[17,20)`. Grant กับ AssessmentProof ใช้ owner เดียวกันและ Grant ถือ exact selected Frame. `Plan.basis` มี `owner.relations` และ snapshot paths. สิ่งที่อ่านยัง unresolved.
- **Ambiguity trace** `แกอ่านฬฬฬ` มี admitted owners สองราย, unknown `[6,9)` และ Act ร่วมกัน. `Plan.basis` คือ `competing actors`, ไม่มี Grant และ content formatter ทำงาน 0 ครั้ง.

## 3. Actual Public Conversation Results

ทุกแถวใช้ Public Session กับ sink ใน RAM. ตรวจ issued edges, CandidateOwner identity, ความตรงกันของ sink กับคำตอบ และ Memory object เดิม. ตารางแสดง **คำตอบจริงหลังแก้** ถ้อยคำก่อนแก้ตรงกันทุกแถวเว้น D07–D09. D01–D04 และ D26–D27 ได้ diagnostic เพิ่ม โดย verdict และสิทธิ์เผยแพร่คงเดิม.

Frame เรียง `predicate/concept/actor/object/polarity/modality/scope/time/aspect` และ `@person` เมื่อมีผู้ถูกประเมิน. `∅` หมายถึงไม่มีค่า. C/O คือจำนวน Candidates/admitted owners. Grant `+` หมายถึงผ่าน. ช่วง U เป็น NFC และแสดง RAW เพิ่มเมื่อพิกัดต่างกัน. Formatter เป็นจุดเรียกจริงใน Planner โดยเส้นทางเดียวอาจเรียกมากกว่าหนึ่งตัว.

| Probe · Input | Analysis / Planner | Frame และ unknown | C/O / Grant / Formatter | Actual response และเหตุผล |
| --- | --- | --- | --- | --- |
| D01 `เขาไม่ดี.ฬฬฬ` | `UNSUPPORTED / UNSUPPORTED` | ∅ · U `[9,12)` · Diagnostics `[0,8)` `ATTRIBUTE/QUALITY/∅/∅/NEGATIVE/ASSERTED/DIRECT/∅/∅@THIRD_PARTY` | 0/0 / - / 0 | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · UNKNOWN_OR_OPAQUE_SPAN · local diagnostics |
| D02 `ฬฬฬ.  เขาไม่ดีนะ` | `UNSUPPORTED / UNSUPPORTED` | ∅ · U `[0,3)` · Diagnostics `[6,16)` `ATTRIBUTE/QUALITY/∅/∅/NEGATIVE/ASSERTED/DIRECT/∅/∅@THIRD_PARTY` | 0/0 / - / 0 | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · UNKNOWN_OR_OPAQUE_SPAN · local diagnostics |
| D03 `เขาไม่ดี. เขาอ่านฬฬฬ` | `UNSUPPORTED / UNSUPPORTED` | ∅ · U `[17,20)` · Diagnostics `[10,20)` `DO_ACTIVITY/READ/THIRD_PARTY/∅/POSITIVE/ASSERTED/DIRECT/∅/∅` · local U `[17,20)` · `[0,8)` `ATTRIBUTE/QUALITY/∅/∅/NEGATIVE/ASSERTED/DIRECT/∅/∅@THIRD_PARTY` | 0/0 / - / 0 | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · UNKNOWN_OR_OPAQUE_SPAN · local diagnostics |
| D04 `เขาอ่านฬฬฬ.เขาไม่ดี` | `UNSUPPORTED / UNSUPPORTED` | ∅ · U `[7,10)` · Diagnostics `[0,10)` `DO_ACTIVITY/READ/THIRD_PARTY/∅/POSITIVE/ASSERTED/DIRECT/∅/∅` · local U `[7,10)` · `[11,19)` `ATTRIBUTE/QUALITY/∅/∅/NEGATIVE/ASSERTED/DIRECT/∅/∅@THIRD_PARTY` | 0/0 / - / 0 | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · UNKNOWN_OR_OPAQUE_SPAN · local diagnostics |
| D05 `เขาไม่ดี. ฉันอ่านฬฬฬแล้ว` | `PARTIAL / ACKNOWLEDGE_SCOPED` | `ATTRIBUTE/QUALITY/∅/∅/NEGATIVE/ASSERTED/DIRECT/∅/∅@THIRD_PARTY` · U `[10,24)` | 1/1 / + / `assessment_clause` ×1 | «เข้าใจครับ คุณกำลังประเมินคนที่พูดถึงว่า«ไม่ดี»» · UNRESOLVED_ARGUMENT · B1 ACCEPTED |
| D06 `ฉันอ่านฬฬฬแล้ว. เขาไม่ดี` | `PARTIAL / ACKNOWLEDGE_SCOPED` | `ATTRIBUTE/QUALITY/∅/∅/NEGATIVE/ASSERTED/DIRECT/∅/∅@THIRD_PARTY` · U `[0,14)` | 1/1 / + / `assessment_clause` ×1 | «เข้าใจครับ คุณกำลังประเมินคนที่พูดถึงว่า«ไม่ดี»» · UNRESOLVED_ARGUMENT · B1 ACCEPTED |
| D07 `แกเหนื่อยมากฬฬฬ` | `AMBIGUOUS / CLARIFY_REFERENT` | owner projections `FEEL/TIREDNESS/ADDRESSEE/∅/POSITIVE/ASSERTED/DIRECT/∅/∅` · `FEEL/TIREDNESS/THIRD_PARTY/∅/POSITIVE/ASSERTED/DIRECT/∅/∅` · U `[12,15)` | 2/2 / - / 0 | «หมายถึงผมหรือคนอื่นที่คุณพูดถึงครับ?» ก่อนแก้ «อยากหยุดเรื่องนี้ หรือจะจบบทสนทนาครับ?». · competing actors |
| D08 `แกอ่านฬฬฬ` | `AMBIGUOUS / CLARIFY_REFERENT` | owner projections `DO_ACTIVITY/READ/ADDRESSEE/∅/POSITIVE/ASSERTED/DIRECT/∅/∅` · `DO_ACTIVITY/READ/THIRD_PARTY/∅/POSITIVE/ASSERTED/DIRECT/∅/∅` · U `[6,9)` | 2/2 / - / 0 | «หมายถึงผมหรือคนอื่นที่คุณพูดถึงครับ?» ก่อนแก้ «อยากหยุดเรื่องนี้ หรือจะจบบทสนทนาครับ?». · competing actors |
| D09 `แกไม่อ่านซซซ` | `AMBIGUOUS / CLARIFY_REFERENT` | owner projections `DO_ACTIVITY/READ/ADDRESSEE/∅/NEGATIVE/ASSERTED/DIRECT/∅/∅` · `DO_ACTIVITY/READ/THIRD_PARTY/∅/NEGATIVE/ASSERTED/DIRECT/∅/∅` · U `[9,12)` | 2/2 / - / 0 | «หมายถึงผมหรือคนอื่นที่คุณพูดถึงครับ?» ก่อนแก้ «อยากหยุดเรื่องนี้ หรือจะจบบทสนทนาครับ?». · competing actors |
| D10 `แกไม่ชอบฬฬฬ` | `UNSUPPORTED / UNSUPPORTED` | ∅ · U `[8,11)` | 0/0 / - / 0 | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · UNKNOWN_OR_OPAQUE_SPAN |
| D11 `เขาบอกว่าแกเหนื่อยมากฬฬฬ` | `UNSUPPORTED / UNSUPPORTED` | ∅ · U `[21,24)` | 0/0 / - / 0 | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · UNKNOWN_OR_OPAQUE_SPAN |
| D12 `ทำไรอได้` | `SUPPORTED / CLARIFY_CAPABILITY` | `DO_ACTIVITY/DO/∅/∅/POSITIVE/QUESTIONED/DIRECT/∅/∅` · U ∅ | 1/1 / + / 0 | «กำลังถามว่าผมทำอะไรได้ หรือถามถึงคนอื่นครับ?» · คำถามความสามารถที่ยังละผู้ถูกถามหลัง spelling recovery |
| D13 `กินยัง` | `UNSUPPORTED / UNSUPPORTED` | ∅ · U ∅ | 0/0 / - / 0 | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · UNSUPPORTED_CONSTRUCTION |
| D14 `อ่านแล้ว` | `SUPPORTED / ACKNOWLEDGE_EVENT` | `DO_ACTIVITY/READ/∅/∅/POSITIVE/ASSERTED/DIRECT/∅/COMPLETED` · U ∅ | 1/1 / + / `_reported_clause` ×1 · `event_message` ×1 | «เข้าใจครับ ที่เล่าคืออ่านแล้ว» · ตอบรับ COMPLETED โดยคง Actor และ Theme ที่ละไว้ |
| D15 `เขาไม่ดีนะ.  ฉันมาจากฬฬฬแล้ว` | `PARTIAL / ACKNOWLEDGE_SCOPED` | `ATTRIBUTE/QUALITY/∅/∅/NEGATIVE/ASSERTED/DIRECT/∅/∅@THIRD_PARTY` · U `[13,28)` | 1/1 / + / `assessment_clause` ×1 | «เข้าใจครับ คุณกำลังประเมินคนที่พูดถึงว่า«ไม่ดี»» · UNRESOLVED_ARGUMENT · B1 ACCEPTED |
| D16 `ฉันอ่านฬฬฬหนังสือ` | `UNSUPPORTED / UNSUPPORTED` | ∅ · U `[7,10)` | 0/0 / - / 0 | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · UNKNOWN_OR_OPAQUE_SPAN |
| D17 `แกอ่านไหม` | `AMBIGUOUS / CLARIFY_REFERENT` | owner projections `DO_ACTIVITY/READ/ADDRESSEE/∅/POSITIVE/QUESTIONED/DIRECT/∅/∅` · `DO_ACTIVITY/READ/THIRD_PARTY/∅/POSITIVE/QUESTIONED/DIRECT/∅/∅` · U ∅ | 2/2 / - / 0 | «หมายถึงผมหรือคนอื่นที่คุณพูดถึงครับ?» · competing actors |
| D18 `หยุด` | `AMBIGUOUS / CLARIFY` | owner projections  ·  · U ∅ | 2/2 / - / 0 | «อยากหยุดเรื่องนี้ หรือจะจบบทสนทนาครับ?» · STOP_TOPIC / CLOSE |
| D19 `หยุดเรื่องนี้` | `SUPPORTED / STOP_TOPIC` | ∅ · U ∅ | 1/1 / - / 0 | «ได้ครับ พักเรื่องนี้ไว้ก่อน» · Act STOP_TOPIC ที่อ่านได้โดยตรง |
| D20 `จบแค่นี้ก่อน` | `UNSUPPORTED / UNSUPPORTED` | ∅ · U `[0,2)`, `[5,8)` | 0/0 / - / 0 | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · UNKNOWN_OR_OPAQUE_SPAN |
| D21 `เขาไม่ฬฬฬดี` | `UNSUPPORTED / UNSUPPORTED` | ∅ · U `[6,9)` | 0/0 / - / 0 | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · UNKNOWN_OR_OPAQUE_SPAN |
| D22 `เขาไม่ดี.ฬฬฬ.ฉันอ่าน` | `UNSUPPORTED / UNSUPPORTED` | ∅ · U `[9,12)` | 0/0 / - / 0 | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · UNKNOWN_OR_OPAQUE_SPAN |
| D23 `  เหนื่อยมากฬฬฬ  ` | `PARTIAL / CLARIFY` | `FEEL/TIREDNESS/∅/∅/POSITIVE/ASSERTED/DIRECT/∅/∅` · U `[10,13)` RAW `[12,15)` | 1/1 / + / 0 | «คำว่า «ฬฬฬ» ตรงนี้หมายถึงอะไรครับ?» · UNKNOWN_MODIFIER |
| D24 `เมื่อวานฉันเริ่มอ่านช้า` | `AMBIGUOUS / CLARIFY_EVENT` | owner projections `DO_ACTIVITY/READ/SPEAKER/∅/POSITIVE/ASSERTED/DIRECT/PAST/∅` · `DO_ACTIVITY/READ/SPEAKER/∅/POSITIVE/ASSERTED/DIRECT/PAST/∅` · U ∅ | 2/2 / - / 0 | «ข้อความนี้อ่านเป็นกิจกรรมได้หลายแบบครับ ช่วยขยายความอีกนิดได้ไหมครับ?» · MANNER เกาะ EVENT หรือ PHASE คนละทาง |
| D25 `แกเหนื่อยมาก. ฉันไปฬฬฬมา` | `AMBIGUOUS / CLARIFY_REFERENT` | owner projections `FEEL/TIREDNESS/ADDRESSEE/∅/POSITIVE/ASSERTED/DIRECT/∅/∅` · `FEEL/TIREDNESS/THIRD_PARTY/∅/POSITIVE/ASSERTED/DIRECT/∅/∅` · U `[14,24)` | 2/2 / - / 0 | «หมายถึงผมหรือคนอื่นที่คุณพูดถึงครับ?» · competing actors |
| D26 `ผมเป็นครูไม่ดี.ซซซ` | `UNSUPPORTED / UNSUPPORTED` | ∅ · U `[15,18)` · Diagnostics `[0,14)` `ATTRIBUTE/ROLE/SPEAKER/ครู/POSITIVE/ASSERTED/DIRECT/∅/∅` | 0/0 / - / 0 | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · UNKNOWN_OR_OPAQUE_SPAN · local diagnostics |
| D27 `ฬฬฬ. เขาไม่ดี` | `UNSUPPORTED / UNSUPPORTED` | ∅ · U `[0,3)` · Diagnostics `[5,13)` `ATTRIBUTE/QUALITY/∅/∅/NEGATIVE/ASSERTED/DIRECT/∅/∅@THIRD_PARTY` | 0/0 / - / 0 | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» · UNKNOWN_OR_OPAQUE_SPAN · local diagnostics |

D23 มี ASCII space สองตัวที่ต้นและท้ายตาม input จริง. การแสดง diagnostic อาจมีเพียงส่วนที่ Producer อ่านได้ภายในงบและขอบที่ตรวจ.

### Session ต่อเนื่อง

| Turn | ข้อความ | ผลจริง |
| --- | --- | --- |
| 1 | `แกอ่านฬฬฬ` | `PUBLISHED / CLARIFY_REFERENT` · «หมายถึงผมหรือคนอื่นที่คุณพูดถึงครับ?» ไม่มี Grant เชิงยืนยัน |
| 2 | `เขาอ่านแล้ว` | `PUBLISHED / ACKNOWLEDGE_EVENT` · «เข้าใจครับ ที่เล่าคือคนที่พูดถึงอ่านแล้ว» ใช้หลักฐานที่ระบุใน turn นี้ |
| 3 | `เขาไม่ดี.ฬฬฬ` และ sink คืน 0 | `PUBLICATION_UNCONFIRMED` · เก็บ diagnostic assessment และไม่มี Grant |
| 4 | `เขาไม่ดี. ฉันไปฬฬฬมา` | `PUBLISHED / ACKNOWLEDGE_SCOPED` · «เข้าใจครับ คุณกำลังประเมินคนที่พูดถึงว่า«ไม่ดี»» ใช้ B1 ของ turn นี้ |

ใช้ Session เดียวตามลำดับ Memory object คงเดิมและไม่มี memory proposal. ยังไม่ได้เพิ่มการผูกคำตอบสั้นของผู้ใช้กลับไปแก้ Actor ใน turn ก่อน.

## 4. Regression

ใช้ CPython 3.14.8 กับ guarded unittest collector ผ่าน `python3 -B` จาก Repository Root และเทียบ exact IDs. ตัด Development Runner ที่เรียก Git และ Companion Phase 3 ก่อนเทียบ. ก่อนและหลัง **Exit 1** ด้วยผลเดิม **5,197 records**. JSON sorted records ตรงกันโดย SHA-256 `a643d827fba392b36a760a5472c0105510a1297dd21e716ffbffece12fa42a70`.

| Classification | Methods | Subtests |
| --- | ---: | ---: |
| EXISTING_PASS | 904 | 4,209 |
| RESOLVED_FAILURE | 0 | 0 |
| BASELINE_RED | 19 | 41 |
| NEW_REGRESSION | 0 | 0 |
| BASELINE_SKIP | 3 | 9 |
| NOT_COMPARABLE · guard ปฏิเสธ subprocess ก่อน CLI probes ทำงาน | 6 | 6 |

| Scope | Methods PASS / FAIL / SKIP | Subtests PASS / FAIL / SKIP |
| --- | ---: | ---: |
| R19/R31 | 15 / 2 / 0 | 44 / 2 / 0 |
| R36 S1/S2 | 164 / 15 / 3 | 970 / 33 / 0 |
| Shared Partial | 9 / 0 / 0 | 16 / 0 / 0 |
| Quantity/Project Graph | 67 / 0 / 0 | 142 / 0 / 0 |
| HELP Admission และ Composition | 12 / 0 / 0 | 46 / 0 / 0 |
| Thai Foundation | 31 / 1 / 0 | 171 / 4 / 9 |
| Public Conversation | 68 / 0 / 0 | 353 / 0 / 0 |
| Phase 2 temporal | 13 / 0 / 0 | 28 / 0 / 0 |

กลุ่มอาจทับซ้อนกัน. Exact red/skip ชุดเดิมมีใน [Phase 2 Appendix B](TASK_022_PHASE2_TEMPORAL_SOURCE_CONTINUITY.md#appendix-b--exact-regression-ids-ที่ไม่-pass-ใน-guarded-replay). `RESOLVED_FAILURE` ในตารางนับเฉพาะ Regression เดิม. Phase 3 Companion RED/GREEN แยกต่างหาก. Public replay 27 probes ก่อนและหลัง, Session walkthrough และ JSON checks ผ่าน Exit 0. ตัวอย่างบทสนทนาเป็น Exploratory ที่ Agent เห็นแล้ว.

## 5. ข้อจำกัดและ verification gate

- «แกไม่ชอบฬฬฬ», «เขาบอกว่าแกเหนื่อยมากฬฬฬ», «กินยัง» และ «จบแค่นี้ก่อน» ยัง UNSUPPORTED ใน probes. เส้นทาง diagnostics รอบนี้ไม่ครอบคลุม newline-only, OOV คั่นกลางสามช่วง หรือ phase ambiguity ที่ยังขาด Producer เมื่อผสมกับ partial clause. Role-free assertion รอมติ Owner.
- ตรวจ README และ DESIGN กับ Public Analyzer, JSON inspector และ Session route ที่รันจริง. ทวน Mermaid flowchart แบบ static สำหรับเส้นทาง fallback coverage → Clause Diagnostics → Analysis inspection. Mermaid renderer, Windows, Linux, Held-out, Human Evaluation, Owner Full Suite, Remote CI และ Merge เป็น NOT_TESTED.
- รอ Independent Review ของ implementation ฉบับนี้และ Owner Verification ก่อนเปลี่ยนสถานะ. Owner Full Suite ต้องใช้ Source Integrity gate เพราะมี suite ที่เรียก Git.

## 6. Changed Files และ SHA-256

| ไฟล์ | SHA-256 |
| --- | --- |
| [DESIGN.md](../DESIGN.md) | `533aafff8badf40da4a0cd8378cb5ac7e9204df09473738e8863a984e6bc8754` |
| [README.md](../README.md) | `ea24e96908878400776e0757dbf795e7d2fc77605cf6820e4c469cee6fd564b1` |
| [experiments/thai_pilot/__init__.py](../experiments/thai_pilot/__init__.py) | `af8c74d9f1b03aaeac3e55d9fc4ac16abb297d3547d63f3b07aa23383f9a413f` |
| [experiments/thai_pilot/grammar.py](../experiments/thai_pilot/grammar.py) | `a291e2acd43cc270be365c7859ead95d7efc9e9b5e001300989d2eb84d68a57f` |
| [experiments/thai_pilot/interactive.py](../experiments/thai_pilot/interactive.py) | `126b268c294f34573b05ff17eef620be70d0ec40b2eb8106bae7d1565032c4f9` |
| [experiments/thai_pilot/model.py](../experiments/thai_pilot/model.py) | `a43fbbfd9e6a663c69c39974fb862faf754a3a17a7aeeefab1cab453eccd2414` |
| [experiments/thai_pilot/planner.py](../experiments/thai_pilot/planner.py) | `1e01d2a3068a1955696fcce928249384f4fc8ff65b9a117b7c087da4df92bf02` |
| [tests/test_thai_pilot_partial_diagnostics.py](../tests/test_thai_pilot_partial_diagnostics.py) | `182749e19fdeffb8eb49ad390521c3316185b3e311047326a6797c81454c1115` |

รายงานนี้เป็นหลักฐาน Phase 3. Runtime source inventory เดิม, Frozen Expected Results และ resource snapshots บนดิสก์คงเดิม.
