# TASK-022-R31 · System-wide Thai linguistic foundation audit

Owner ยืนยัน Branch `feat/v0.1-contextual-conversation` และ Working Tree `DIRTY` มี 10 modified unstaged, ไม่มี staged และมี untracked เดิมหลายไฟล์. ใช้เนื้อหาที่พบเป็น baseline รักษางานเดิมและแก้เฉพาะจุด. TASK-022 ยัง unchecked. TASK-012 Manual Review Pending 32/32. [แผนและ oracle](../docs/thai-pilot-r31-contract.md) · [Gap Register](thai-pilot-r29.md#foundation-gap-register)

## เส้นทางที่ตรวจ

- **Implemented and integrated · Production** `run_chat` ใช้ `thai_ai.conversation.prepare_turn` จัดลำดับ Name route, Legacy Engine และ Context Adapter/Analyzer/Planner. `accept_turn` ตรวจ TurnKey/version แล้ว `deliver_reply` ยืนยันการส่งด้วย write ครบและ flush สำเร็จ. Context ถัดไปและ Feedback History อาศัยผลการเผยแพร่. การทดลอง production pipe/Session ใช้ข้อมูลสมมติ และ route ถามจำนวนแบบ Pilot ไม่ได้อ่าน experimental store. [Architecture](../README.md#system-architecture) · [Contract](../docs/v0.1-context-adapter-r2-contract.md)
- **Standalone · Production APIs** `thai_ai.engine.process_text`, `linguistic_analyzer.analyze` และ `response_planner.plan_response` เรียกแยกได้. บริบท Analyzer มาจาก caller และการเรียกเดี่ยวไม่เผยแพร่หรือตัดสินการเขียน Pilot Memory.
- **Experimental · Standalone และ opt-in multi-turn** `experiments.thai_pilot.analyze` คืน analysis และ plan. `experimental_context.step` ใช้ Name precedence และ lifecycle เดิม จากนั้นเลือก Pilot plan, บริบทที่เผยแพร่แล้ว หรือคำสั่ง Memory ที่มีสิทธิ์. ส่งคำตอบสุดท้ายผ่าน ticket. Structured Memory มี store แยกและ commit ตามผล sink. [Pilot architecture](../README.md#experimental-thai-pilot)

## Audit matrix · 18 subsystems เดิม

เลขในคอลัมน์ช่องว่างอ้างแถวเดิมของ R29. ตารางเทียบ implementation กับ probe รอบนี้และ regression ที่รันซ้ำ ไม่ได้ใช้จำนวน module เป็นหลักฐานความเข้าใจทั่วไป.

| Subsystem | Source และหลักฐานที่ตรวจ | ข้อจำกัด |
| --- | --- | --- |
| 1 Unicode and orthography | `orthography.view/TextView.span` เก็บ RAW, NFC และ mapping. Regression R12/R19 ตรวจ canonical evidence. TRACE ของ replay ให้พิกัดตรงทุกคำ. | สระและเครื่องหมายที่ NFC แก้ไม่ได้ต้องผ่าน recovery. |
| 2 Thai character clusters | `orthography._clusters` ให้ขอบแก่ `lexicon.build_lattice` และ spelling edit. R19/R23 ตรวจ span และเครื่องหมายลอย. | cluster เป็นขอบตัวอักษร ส่วนขอบคำต้องอาศัย lexicon/Grammar. |
| 3 Lexical search and lattice | `KnowledgeBase.matches` ให้ทุก grounded match ที่ขอบรองรับ. `paths` เดินทางอ่านภายใต้ budget. «ร้อยเอ็ด» มีชื่อและทางจำนวน. | UNKNOWN ถูกสร้างที่ตำแหน่งไร้ grounded edge. คำ OOV ที่ทับขอบรู้จักยังต้องมีเงื่อนไข #3. |
| 4 Vocabulary and linguistic knowledge | `read_resource/_bindings/_semantic_indexes` ตรวจ schema, source, sense, form, valency และ IS_A. `vocabulary.inspect_vocabulary` ให้ recognition/hints. A/B R31 คง snapshot A หลังใช้ B. | Lexical-only และ UNIT ยังใช้ได้เฉพาะระดับที่มีผู้บริโภครองรับ #1. |
| 5 Grounding and semantic graph | `wordnet.verified_wordnet` ให้ Thai lemma/synset. `noun_graph.bundled_noun_graph` ตรวจ Princeton links. `infer_edges/_graph_readings` ให้ exact noun proof ตาม anchor. «แมว…ตัว» ได้ 2 proofs ส่วน «แมว…คัน» ไม่ได้. | Association เพื่อการตรวจและ proof เพื่อ Grammar เป็นคนละเส้นทาง. Reparse รับหนึ่ง inferred edge ต่อ path #2/#4. |
| 6 Spelling and informal recovery | `Repairs/_recover` ตรวจ edits กับ grammar และ guards. «สวสดีครับ» accepted ด้วย UNIQUE_COMPLETE_SUPPORT. คำลงท้ายแปรใช้ canonical sense. «รองเท้าคับ» ไม่มี accepted edit. | หลายการแก้คำยังคง competing. ชื่อและ opaque span มีข้อจำกัดเฉพาะ. |
| 7 Grammar and predicate–argument | `parse/_event/_nominal/_interaction` ผูก actor, theme, recipient และ valency. สัญญา READ + สมุด R30 และ classifier contrast ผ่าน. | หลาย verb sequences และผู้รับประโยชน์นอกลำดับที่อนุญาตยังเปิด #2/#4. |
| 8 Hierarchical and recursive phrases | `nominal_modifiers/quantity_part` ส่ง part, head, child และ count. «สมุดใหม่ 2 เล่ม» และ «หนังสือเก่าของเขา» ถึงคำตอบ. | การผูก modifier ได้หลายตำแหน่งและการจับหน่วยวัดยังเปิด #1/#4. |
| 9 Multi-frame composition | `_sequence/_combine/_implicit_elaboration` ตรวจขอบ clause และ typed relation. ตลาด + อารมณ์ได้ MOVE และ FEEL. | ไม่เติม experiencer ให้ FEEL จาก actor ของ MOVE. Clause chaining ยังจำกัด #4. |
| 10 Evidence and uncertainty | `Candidate` เก็บ spans, lexical path, proof, reference และ Act/Relation. `_semantic_key` รวม semantic equivalent paths. R26/R30 คง ambiguity ที่ต่างกันจริง. | การรวมผลเท่ากันอาจเก็บ path ตัวแทน และ diagnostics บางส่วนมี budget ของตนเอง. |
| 11 Partial understanding | `_unresolved_argument/_shared_partial` เก็บ nominal fragment และ scope. «ร้านกาแฟ» กับ «ห้าง» ให้ scoped FEEL และถามเฉพาะจุดหมาย. | ถ้า Grammar ไม่มี candidate ที่รองรับ ผลย่อยอาจหยุดที่ lexical data เช่น «เศร้า» ใน fresh oracle #3/#4. |
| 12 Iterative re-analysis | `_analyze` ใช้ EXACT, ATTACHMENT/COMPOSITION, ORTHOGRAPHY และ GRAPH ตาม guards. `ClauseCache` ใช้ซ้ำภายใน turn. ชุดเดิมเท่ากันทุกฟิลด์เมื่อรันซ้ำ. | วลีผู้ครอบครองซ้อนยัง ABSTAIN เมื่อเกินงบ #5. |
| 13 Semantic sufficiency | `independent_focus` ใช้ส่วนปิดที่ผู้สมัครที่เลือกเห็นตรงกัน. `assess` สรุปหลัง plan. «ผมไปร้านกาแฟมา. คุณทำอะไรได้» ตอบได้และคง PARTIAL. | Sufficiency เป็นผลตาม evidence และ strategy. ไม่ได้ตรวจคุณภาพข้อความภาษาไทยโดยมนุษย์. |
| 14 Pragmatic interpretation | `pragmatics.clause_markers/_pragmatic_clause` คง register, person และ quote. คำหยาบเดี่ยวถามเจตนา และคำอ้างใช้ REPORT. | ความประชดและผู้ถูกกล่าวถึงทั่วไปยังต้องมีหลักฐานเพิ่ม #6. |
| 15 Dialogue context | `project_context/_published_pending` ผูก TurnKey กับ cue ที่เผยแพร่แล้ว. เผยแพร่สำเร็จจึงผูก «ถามคุณครับ». เมื่อ short write หรือคนละ Session ไม่มี origin. | General antecedent, topic continuity และ ellipsis ยังเปิด #8. |
| 16 Structured session memory | `memory_language.read` แยก intent ที่มีสิทธิ์. `structured_memory.prepare/commit` ตรวจ owner, revision และ receipt. Production Name route กับ Pilot quantity store ทดสอบแยก. | รูปพูดธรรมชาติและ facts ที่ยังไม่ยืนยันถือเป็นข้อมูลสนทนา #8. |
| 17 Symbolic reasoning | `_memory_response/_arithmetic` ตรวจ entity/unit แล้วจำลองแบบ read-only. Replay SET 5, SIMULATE 3 ได้ 2, READ ได้ 5. Regression R22/R30 ตรวจ correction และ unknown/zero. | ยังไม่มีการแปลงหน่วยหรืออัปเดตตามเหตุการณ์ที่เล่า #1/#8. |
| 18 Planning and realization | `plan/_conversation_reply/_reported_clause` และ `realization` รับ selected Frames. R31 ส่ง actor/time/degree/operators ใน FEEL และ timed activity ทั้ง direct/partial. | Generic responses และคำยืนยันบางชนิดยังย่อเนื้อหา. Naturalness ยัง **Not Tested** โดยผู้ประเมิน #7. |

## หน้าที่ภาษา · 17 รายการเดิม

| หน้าที่ | ผลจาก implementation และตัวควบคุม |
| --- | --- |
| Pronouns and reference | `_front/clause_markers` ผูก person; «แกเป็นใคร» คงสองตัวอ้าง. |
| Nouns and compounds | `unresolved_nominal` คงส่วนย่อยของร้านกาแฟและชื่อร้อยเอ็ดโดยยังไม่ยืนยันจุดหมาย. |
| Verbs and predicates | `_event` ใช้ complements. A/B อ่าน subtype ของสมุดผ่าน IS_A ขณะที่ขาด relation ใน A. |
| Adjectives and modifiers | property และ possessors ผ่าน NominalPhrase ถึง `nominal_label`. การเกาะหลายตำแหน่งยังเปิด. |
| Adverbs and intensifiers | `DEGREE` กับ expressive edge ผ่าน FEEL; R31 ส่ง HIGH เป็น «มาก». |
| Numerals and quantities | จำนวนเขียน เว้นวรรค และคำอ่านที่เท่ากันผ่าน count slot เดิม. กลุ่มล้านผ่าน regression. |
| Classifiers and measurements | แมว + ตัว ผ่าน anchor, + คัน ไม่ผ่าน. UNIT ยัง lexical-only ในกรณี «กิโลกรัม». |
| Negation | «ไม่มีขนม 5 ชิ้น» เปลี่ยน polarity โดย count คงเดิม. FEEL «ไม่กังวลมาก» คง negation ที่อยู่ใน Frame. |
| Modality and aspect | «ไม่อยากไป» กับ «อยากไม่ไป» ให้คนละ scope. R31 modal report คง «อาจ» และ «จะ»; quantity progress คง «ไป» หลังกรรม. |
| Temporal expressions | TIME edge ส่งถึง `_time_label` ใน response. วันที่และเวลาจากรหัสไม่อยู่ในขอบเขตทั่วไป. |
| Questions and interrogatives | «โอเคปะ» ขอหัวข้อยืนยัน. «คุณเหนื่อยมากไหม» คง CONFIRM_LIMIT. |
| Requests and benefactive | R28 ตรวจ THEME และ beneficiary ใน «คุณช่วยผมอะไรได้». รูป advisory ที่ขาดหัวข้อแยกจากมีหัวข้อแต่ขาดข้อมูลตอบ. |
| Final and discourse particles | «ครับ/คับ/ค้าบ/คร้าบ» ในคำทักทายให้ GREET. «ดีจ้า» ถามหัวข้อ แต่ «ดีคับ» เป็น greeting ใน construction เดิม. ความเทียบเท่าใช้ตาม slot. |
| Connectives and clauses | ขอบจุดของ R27 ให้ act อิสระ ส่วน quote/condition ไม่สร้างข้อยืนยัน. |
| Possession and association | วลีของพี่/ของเขาเก็บ relation; `memory_language.read` ตรวจสิทธิ์อีกชั้น. |
| Informal language, slang and profanity | «มึงเป็นใคร» ถามตัวตน; «ไอ้บ้า», «ไอ้ห่า», «ควย», «สัส» ขอเจตนาโดยไม่กำหนดเป้าหมายการด่า; «เออๆ เจอกัน» เก็บนัด/ลา. |
| Ellipsis and omitted arguments | «เมื่อวานผมอ่าน» คงกรรมว่างถึงถ้อยคำ. การเติม actor หรือ theme ข้ามหัวข้อต้องมี cue ที่สัญญารองรับ. |

## Evidence trace และ root cause

| Input และผลที่ต้องรักษา | Actual ก่อนแก้ → หลังแก้ | จุดหยุดและการแก้ |
| --- | --- | --- |
| «เมื่อวานเขาเหนื่อยมาก» รับฟังรายงานผู้ถูกกล่าวถึงในอดีตและระดับ HIGH | บน RAW/NFC เดียวกัน selected path มี TIME [0,8), PERSON [8,11), AFFECT [11,18), DEGREE [18,21). EXACT 3 attempts / 1 reading. DIRECT/ASSERTED/FEEL, STATE [0,21). เดิม ACKNOWLEDGE ทั่วไป → ACKNOWLEDGE_STATE «เมื่อวานคนที่พูดถึงเหนื่อยมาก». Sink รับข้อความเดียวกับ plan และคืน PUBLISHED. | **PLANNER_FAILURE** ใน FEEL fallback ละ fields หลัง arbitration. ใช้ report realizer เดิมและคงรายงานในมุมมองผู้ตอบ. การแก้ทำงานใน opt-in โดยไม่มี proposal/antecedent เพิ่ม. |
| «ผมไปร้านกาแฟมา. เมื่อวานเขาเหนื่อยมาก» คง gap จุดหมาย และตอบจาก STATE อิสระ | EXACT 12/0 → COMPOSITION 8/1, PARTIAL_ARGUMENT [0,15), STATE [16,37), DISCOURSE_BOUNDARY/INDEPENDENT. เดิม focus ถูกแต่ตอบ generic → ข้อความเดียวกับ direct, สถานะ PARTIAL/OPTIONAL และ reference คงอยู่. | **EVIDENCE_LOSS** ที่ Planner เดียวกันหลัง `independent_focus`. การแก้ไม่เพิ่มสิทธิ์ให้ FEEL ที่ยัง UNRESOLVED. |
| «เมื่อวานเขาดื่มน้ำ» / «เมื่อเช้าเขาอ่านหนังสือ» คง time, actor และ theme | Frame/Act ถูกครบ. เดิมตอบชื่อกิจกรรม → ใช้ reported clause ที่มีเวลาและผู้ถูกกล่าวถึง. | **PLANNER_FAILURE** ใน SHARE ทั่วไปที่ไม่มีวลีขยาย. ใช้กลไกเดียวกับ report ของวลีประกอบ. |
| Scoped operators และ ellipsis | หลัง GREEN แรก พบ «ไม่ยังไม่อยากลงมือมาก», «อ่านหนังสือ» ทั้งที่กรรมว่าง และ «ตั้งใจจะ» สำหรับ «จะ». หลังแก้เป็น «ไม่ขี้เกียจมาก», «อ่าน» และ «จะไม่เหนื่อย». | **RESPONSE_REALIZATION_FAILURE** จาก paraphrase ที่มี operator ในตัวและการเติม default themes. ตรึง 3 controls เพิ่มก่อนแก้ เลือกฐานกริยา/ภาวะที่ประกอบกับ operator ได้และไม่สร้างกรรม. |
| «เมื่อวานเขาได้แมวมาสองพันตัว» คง exact proof และจำนวน | EXACT 4/0, GRAPH 30/1, inferred NOUN [14,17) และ classifier [25,28). Frame ACQUIRE/PRIOR พร้อมคำตอบ 2,000 ตัว. เปลี่ยนเป็น «คัน» แล้วไม่สร้าง quantity frame. | ผล graph-backed transfer ที่ยืนยันตาม role/class เดิม. Bound max_graph_steps=1 งดสรุปได้. |
| «ผมไปร้อยเอ็ดมา. เมื่อวานเขาเศร้ามาก» fresh คาดว่าคงสองส่วน | ได้ UNSUPPORTED. «เมื่อวานเขาเศร้ามาก» เดี่ยวมี UNKNOWN [11,16) ตรง «เศร้า» แม้ส่วน TIME/PERSON/DEGREE ใช้ได้. «เสียใจ» แทนใน probe วินิจฉัยให้ PARTIAL, COMPOSITION 16/1 และคำตอบตรง scope. | **RESOURCE_GAP** ที่ grounded affect sense และ **COMPOSITION_FAILURE** สำหรับสอง fragment ที่ปิดไม่ได้. คงผล oracle เดิมเป็น unexpected failure. ประเมิน source และสัญญาของ lexical relation ก่อนเสนอการเพิ่มข้อมูล. |

## การอ่านสถานะคำตอบ

ชื่อด้านซ้ายเป็นหมวดรายงานจากฟิลด์ Runtime ด้านขวา.

| หมวด | ฟิลด์ที่ตรวจและตัวอย่าง |
| --- | --- |
| UNDERSTOOD_AND_ANSWERABLE | SUPPORTED + SUFFICIENT และ AVAILABLE สำหรับ «คุณทำอะไรได้». รายงาน FEEL ใช้ NOT_REQUIRED เพราะไม่มีคำถามข้อเท็จจริง. |
| UNDERSTOOD_BUT_NO_KNOWLEDGE | SUPPORTED + LIMIT/UNAVAILABLE สำหรับ «ช่วยแนะนำสมุดเก่าของพี่หน่อย». |
| PARTIAL_AND_ANSWERABLE | PARTIAL + OPTIONAL + SUFFICIENT เมื่อ clause ที่ถามความสามารถเป็นอิสระ. Report อิสระใช้ NOT_REQUIRED เช่นเดียวกับ report เต็ม. |
| NEEDS_CLARIFICATION | `sufficiency.response == "CLARIFY"` เช่น PARTIAL/NEEDS_TOPIC หรือ AMBIGUOUS/REFERENT_UNRESOLVED. |
| UNSUPPORTED | `analysis.status == "UNSUPPORTED"` เช่น «รองเท้าคับ». |
| ABSTAIN | `analysis.status == "ABSTAIN"` และ `sufficiency.search == "INCOMPLETE"` เมื่อเกินงบ. |

## Test-first, regression และ generalization

macOS 27.2.1 arm64, CPython 3.14.8. `./.venv/bin/python -B -m unittest -q tests.test_thai_pilot_r31` ครั้งแรก 7 methods, **11 failed assertions** (8 failed subtests และ 3 methods ที่ fail นอก subtest), 0 errors/skips, Exit 1, 0.734 s. GREEN แรก 7/7, Exit 0, 0.688 s. เพิ่ม 3 realization controls หลังพบผลข้างเคียง แล้วรัน RED 8 methods, 3 failed subtests, Exit 1, 0.680 s. GREEN สุดท้าย **8/8 และ 18/18 subtests**, Exit 0, 0.696 s. Expected Results เดิมคงอยู่.

| Guarded discovery | R30 ที่วัดตอนเริ่ม | R31 | ผล |
| --- | --- | --- | --- |
| Non-Pilot | 322 methods / 1,911 subtests | 322 / 1,911 | Fail/Error/Skip 0 |
| Experimental Pilot | 197 methods / 615 subtests | 205 / 633 | Fail/Error/Skip 0 |
| รวมที่รัน | 519 methods / 2,526 subtests | 527 / 2,544 | Exit 0 ทั้งคู่, 4.147 → 4.241 s |
| Full Suite inventory | 531 methods | 539 methods | รอ Owner 12 methods ในแต่ละรอบ |

`./.venv/bin/python -B -` รัน `unittest` จากรายชื่อ `tests/test_*.py` โดยเว้น `test_development_runner.py` เท่านั้น. Audit hook ปฏิเสธ metadata paths และ process launches นอก Python CLI ที่ตรวจ. นับ method ผ่านด้วย `addSuccess` และ subtest ด้วย `addSubTest`. การรัน baseline ครั้งแรกหยุดก่อนเทสต์เพราะ `platform.platform()` เรียก `uname -p` ซึ่ง guard บล็อก. ย้ายการอ่าน environment ก่อนติด guard และรันซ้ำ. อีกสอง exploratory invocations ให้ Exit 1 จากชื่อ field/import ของ harness ผิด เมื่อแก้ harness แล้วรัน Exit 0. ผลเหล่านี้ไม่ใช่ข้อผิดพลาด Runtime.

- **Cross-family controlled transfer.** Direct FEEL 4/4 ข้าม actor, polarity และ modality. Timed activities 2/2 ข้าม READ/DRINK. Planner fixture และ independent partial อย่างละ 1/1. Cross-scope และ search controls 8/8 รวม quote, hypothetical, uncertainty, protected lexical sense และ exhaustion. Metamorphic smoke 5/5 greetings ใน slot เดียวกัน โดย «สวสดี» มี accepted edit ส่วนคำลงท้ายแปรใช้ lexical variants. การเติม «นะ» และเปลี่ยน spacing คง quantity ในสาม positive cases ส่วนการเติม negation เปลี่ยน polarity. «คับ» ใน «รองเท้าคับ» ไม่มีการแก้เป็น particle.
- **Resource-only A/B.** Python เดียวกัน ใช้ snapshot A → B → A ด้วย JSONL ในหน่วยความจำ. Affect sense และ inherited READ complement ให้ frame/provenance/response ครบ **0/2 → 2/2**. ผล A สองกรณีก่อนและหลัง B ตรงกัน. Graph regression R30 ยังยืนยัน lexical-only coexistence และ grounded precedence. ไม่มี resource ภายนอกเพิ่ม.
- **Published response.** Production route อิสระเผยแพร่ LEGACY และ Name write/read. Pilot direct report เหมือนข้อความที่ sink รับและมี NO_CHANGE. Short write ของ SET จบ PUBLICATION_UNCONFIRMED และ READ ยัง UNKNOWN. SET ที่เผยแพร่สำเร็จจึงเขียน, SIMULATE ไม่แก้ store. Published context ใช้ origin ของคำถามจริงและไม่ข้าม Session.
- **Fresh Agent exploratory.** หลังตรึง Runtime ได้ **7/8** ตาม oracle. ครบตามขอบที่ทดสอบ 5, ขอชี้แจง 1, งดสรุป 1 และ unexpected unsupported 1. กรณี «เศร้า» ให้ generic fallback ตามตาราง trace. เก็บ expected เดิมและใช้ «เสียใจ» เป็น probe วินิจฉัย. ไม่มี Human Evaluation หรือ independent held-out ในผลนี้. [Fresh oracle](../docs/thai-pilot-r31-contract.md#post-freeze-public-exploratory-oracle)

## Matched performance และ resource integrity

`./.venv/bin/python -B -` ใช้ 6 Existing และ 8 Interaction prompts จาก R30 ทั้งก่อนและหลัง. ใช้ 40 warm calls ต่อ prompt, `perf_counter_ns`, nearest-rank p95, tracemalloc หนึ่ง batch และ process high-water RSS. ทั้งสองรอบ deterministic 4/4 repeats ต่อ prompt และ batch ที่ trace ให้ผลเท่าเดิม. Import + cold snapshot build 145.57 → 166.03 ms ในการวัดครั้งเดียว. Warm lookup คืน snapshot instance เดิม. ผลเป็น local measurements. [Workload เดิม](thai-pilot-r30.md#performance-และ-computational-bounds)

| Workload | p50/p95 ms R30 → R31 | Traced peak bytes | RSS bytes | Candidates / attempts | ABSTAIN |
| --- | --- | --- | --- | --- | --- |
| Existing 6 | 0.235/0.823 → 0.242/0.838 | 83,468 → 83,515 | 103,268,352 → 102,907,904 | 6/82 ทั้งคู่ | 0 |
| Interaction 8 | 0.468/2.438 → 0.476/2.412 | 206,495 → 206,589 | 103,383,040 → 103,055,360 | 6/173 ทั้งคู่ | 1 |

Traced memory เก็บผลทั้ง batch จึงเทียบใน harness รอบนี้. ตัวเลข RSS และเวลาไม่ได้แยกผลของ OS load. Production fingerprint ตรง R30 `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`. Pilot R30 `b72cd421e9bdfbfc379c4be59c178b750f5a1abe050e0656bec4b960846d186e` → R31 `1f6b1d719b8c3b1c53a02fd8f9aaedc92da9166410f335eb2ba8a9b06dfc5f74`. Protected hashes 6/6 และ pip check Exit 0.

## Documentation and architecture gate

- `node --input-type=module` ใช้ Marked/GitHub Slugger ตรวจ Markdown ใน README, DESIGN, R29 Register, R31 contract/report. Local links/anchors **412/412**, whitespace และ EOF ผ่าน, Exit 0.
- Mermaid 11.12.0 parse **6/6** ในเอกสารที่ตรวจรอบนี้, Exit 0. การลองรันใน Node ตรง ๆ ไม่พบ DOM APIs จึงใช้ adapter ในหน่วยความจำสำหรับ syntax check. ตรวจลูกศรเทียบกับ analyzer, independent focus, sufficiency หลัง plan, opt-in delivery และ Memory commit. GitHub rendering ยัง Not Tested.
- `./.venv/bin/python -B -` รัน README Python examples **4/4** และตรวจ Bash blocks ด้วย `bash -n` **8/8**. เปิดทั้ง Pilot standalone และ `--multi-turn` ผ่าน pipe ตรวจข้อความ R31 และคำสั่ง debug/reset/exit, Exit 0. คำสั่งติดตั้งตรวจ syntax และ pins ใน environment ปัจจุบัน.
- `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` **4/4**, Fail/Error/Skip 0, Exit 0, 0.786 s. ไม่มีผล Full Suite, Remote CI หรือ Merge สำหรับ R31.

## Open gaps และข้อเสนอ Owner

1. **Priority สูง · COMPOSITION_FAILURE / RESOURCE_GAP** พิสูจน์ว่าควรเก็บ fragment แยกได้เพียงใดเมื่อทั้งสอง clause ยังไม่สมบูรณ์. เริ่มจาก role, scope และ negative controls ก่อนเพิ่ม sense ที่มีหลักฐาน. Graph reparse ที่จำกัดหนึ่ง inferred edge ต่อ path เป็นอีกช่องว่างที่ต้องวัดร่วมกับ budget.
2. **Priority สูง · SEARCH_BUDGET_FAILURE** วลีผู้ครอบครองซ้อนยังหมดงบ. ศึกษาการใช้ผลร่วมโดยคงหลักฐานและ competing meanings ก่อนเสนอปรับ search.
3. **Priority กลาง · PLANNER_FAILURE และ CONTEXT_FAILURE** คำยืนยัน MOVE/คุณสมบัติบางรูปยังตอบจำกัดแบบกว้าง. General ellipsis และ stance ต้องมี antecedent/scope ในสัญญา. หน่วยวัดต้องมี semantic unit และ compatibility แยกจากการนับ.
4. **Not Tested** Human Naturalness, sealed held-out, Linux, Windows, Owner Clean Clone, GitHub rendering และ Remote CI ใน R31. ให้ Owner ตรวจความพร้อมจาก Full Suite และประเมินแยกก่อนอนุมัติขอบเขตต่อไป. ผล Owner Full Suite ล่าสุดที่มีหลักฐานยัง R16 FAILED 9 failures / 2 errors.

เปลี่ยนเฉพาะ `experiments/thai_pilot/{__init__,planner,realization}.py`, เพิ่ม R31 tests และสัญญา อัปเดต README, DESIGN H-119 และทะเบียนเดิม. การค้นหา, Memory language, publication และ Production ใช้เส้นทางเดิม.
