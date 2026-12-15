# TASK-022-R29 · Foundation audit and knowledge utilization

Experimental `thai-pilot.r29.1`. Standalone เริ่มด้วยบริบทว่าง ส่วน `--multi-turn` ใช้ Session ใน RAM. TASK-022 ยัง unchecked และ TASK-012 Manual Review Pending 32/32. [สัญญา R29](../docs/thai-pilot-r29-contract.md) · [แผนสถาปัตยกรรม R18](thai-pilot-r18.md) · [หลักฐาน Owner และ R28](thai-pilot-r28.md)

## Runtime inventory

ชื่อโมดูลอยู่ใต้ `experiments/thai_pilot` ยกเว้นพาธที่ระบุ. ✓ หมายถึงเรียกใช้จริง ส่วน ~ ระบุเงื่อนไขและขอบเขตที่ยังจำกัด.

| Subsystem | Interface และ dependency ที่ใช้งาน | สถานะและขอบเขต |
| --- | --- | --- |
| Unicode and orthography | `orthography.view(str)` → TextView, RAW/NFC map, issue spans | ✓ รักษาพิกัดและตรวจเครื่องหมายลอย. `lexicon._protect` แยก OPAQUE |
| Thai character clusters | `orthography._clusters` → cluster ends → `lexicon.build_lattice` และ Spelling | ~ ให้ขอบสำหรับค้นคำและแก้อักขระ. การเลือกขอบคำยังขึ้นกับ construction |
| Lexical search and lattice | `KnowledgeBase.matches` ใช้ trie → `lexicon.build_lattice/paths` → Lexeme และ lexical path | ✓ เก็บขอบและหลาย sense. LEXICAL_ONLY แสดงในการตรวจโดยไม่มีขอบให้ Grammar |
| Vocabulary and linguistic knowledge | `knowledge.build_knowledge` และ `knowledge_r17.foundation_knowledge` → bindings, complements, classes. `vocabulary.inspect_vocabulary` → recognition/hints | ~ JSONL แยกชนิดและบทบาท. PyThaiNLP ใช้ตรวจรูปและวินิจฉัยช่วงที่ยังไม่ทราบ |
| Grounding and semantic graph | `semantics.inspect_associations` → WordNet observations. `noun_inference.infer_edges` → NounProof ผูก exact surface, head, role และ synset path | ~ กราฟช่วยเลือกจุดหมาย กรรมบางกริยา และจำนวนใน POSSESS/ACQUIRE ตาม anchor ที่ตรวจแล้ว |
| Spelling and informal recovery | `spelling.index_for/Repairs` รับช่วง UNKNOWN → edits → `__init__._recover`. Lexicon อ่าน variants/expressive forms | ~ มี insert/delete/substitute/swap, cross-boundary และชุดซ่อมแบบจำกัด. ชื่อ รหัส และรูปแปรมี guards |
| Grammar and predicate–argument | `grammar.parse` แจก path เข้า `_event/_nominal/_interaction` → Candidate | ~ ใช้ lexical types และช่อง argument ในลำดับที่มีหลักฐานรองรับ |
| Hierarchical and recursive phrases | `phrases.nominal_modifiers/quantity_part/unresolved_nominal` → NominalPhrase และ PhrasePart → argument | ~ มีคุณสมบัติ จำนวน และสายแสดงความสัมพันธ์ขวา. ยังขาด modifier attachment ทั่วไป |
| Multi-frame composition | `grammar._combine/_sequence/_implicit_elaboration/_purpose` → frames และ typed relations | ~ เชื่อม cause, contrast, purpose, sequence และ elaboration ตาม cue และ scope |
| Evidence and uncertainty | `Candidate.lexical_path`, `UnresolvedReference`, `PhrasePart.class_evidence`, `semantics.used_class_relations` | ✓ เก็บ RAW/NFC, class paths และ unresolved span เมื่อมี candidate ผ่าน |
| Partial understanding | `grammar._unresolved_argument/_argument_fragment` → Candidate. `__init__._shared_partial` ตรวจความหมายร่วม | ~ คงบทบาทที่เป็นไปได้และ scope. ยังต้องมีโครงสร้างที่สร้าง candidate ได้ |
| Iterative re-analysis | `__init__._analyze` → EXACT, ATTACHMENT, COMPOSITION, ORTHOGRAPHY, GRAPH. `grammar.ClauseCache` ใช้ผล parse ย่อยซ้ำ | ~ เลือกตาม cue และหยุดตาม budget. การค้นหาไม่ครบคืน ABSTAIN |
| Semantic sufficiency | `sufficiency.independent_focus/assess` รับ Candidate และ Plan → เจตนา ความเพียงพอ และ search status | ~ ใช้ clause อิสระหรือเจตนาที่ทางอ่านเห็นตรงกัน. PARTIAL คงสถานะเดิม |
| Pragmatic interpretation | `pragmatics.clause_markers`, `grammar._social/_pragmatic_clause/_interaction` → Act/register/evidence | ~ มี attention, vocative, คำขอ และคำประเมิน. น้ำเสียงตามบริบทและนัยประชดยังจำกัด |
| Dialogue context | `experimental_context.step` → `thai_ai.conversation.project_context` และ `context_from_turn` → published pending cue | ~ opt-in รองรับการชี้แจงความสามารถและเหตุแห่งอารมณ์บางแบบ. referent ทั่วไปยังต้องมีหลักฐานเพิ่ม |
| Structured session memory | `memory_language.read` → Command → `structured_memory.prepare/commit` ตาม Session version และ publication | ✓ typed prototype มี text route ที่จำกัด. คำสั่งชัดแจ้งและการเผยแพร่สำเร็จกำกับการเขียน |
| Symbolic reasoning | `structured_memory._arithmetic` และ `experimental_context._memory_response` ตรวจ owner/entity/unit | ~ อ่านหรือจำลองยอดจาก fact ที่อนุญาต. Unknown ต่างจากศูนย์ และสมมติฐานต่างจากข้อมูลจริง |
| Planning and realization | `planner.plan/_reported_clause` → Plan. `realization.nominal_label/event_clause` และ `answer_knowledge.reviewed_examples` | ~ ใช้ frame/act/relations. แยกคำตอบที่ระบบไม่มีข้อมูลและใช้คำถามชี้แจง. Session เก็บ final publication/provenance |

### จากรูปคำถึงคำตอบที่เผยแพร่

| ขั้น | หลักฐานที่ส่งต่อและจุดที่หยุด |
| --- | --- |
| 1 · Surface recognition | PyThaiNLP 60,965 รูปคำช่วยตรวจและแบ่งช่วงวินิจฉัย. คลังโครงการ 269 surfaces / 296 form–sense bindings. แหล่งข้อมูลมีรูปซ้ำข้ามคลัง |
| 2 · Sense availability | โครงการมี grounded 263 และ lexical-only 17 senses. Thai WordNet มี 82,499 lemmas / 95,512 lemma–synset pairs. Association ที่ mapping ยังไม่ทราบอาจแสดงในการตรวจ |
| 3 · Grammatical usability | Grounded sense มีชนิดให้ Grammar ใช้. «ขวด» เดิม lexical-only จึงไม่มี classifier edge. R29 เพิ่ม sense ตามหน้าที่และรักษา sense เดิม |
| 4 · Role compatibility | 9 reviewed noun anchors อ้างกราฟ 82,115 nodes / 213,228 original pointers. WordNet proof ต้องติดกับ head/slot. ลักษณนามคัด class และ project relations ส่งต่อ ancestry ที่ใช้จริง |
| 5 · Phrase composition | ช่องจำนวนเดียวกันรับเลขอารบิก เลขไทย และคำอ่าน 0–99. วลีคงหัว ส่วนขยาย ผู้ครอบครอง พิกัด และลักษณนาม |
| 6 · Frame composition | `_event` และ `_nominal` รับผลจากวลีร่วมกัน. `_nominal` ผูก PRIOR ก่อนหรือหลังจำนวนแล้วตรวจ polarity/modality/scope |
| 7 · Intent resolution | Exact และ recovery paths ผ่าน arbitration. ทางอ่านไม่ครบอาจให้ partial ที่มีหลักฐาน. งบค้นหาไม่ครบคืน ABSTAIN. diagnostics ที่หมดงบภายหลังมีธงแยก |
| 8 · Response utilization | Planner เลือกจาก frame/act. Nominal realization คงคำขยายเมื่อ actor ถูกละ. Opt-in ผูกคำตอบกับ publication ticket และแสดง provenance |

```mermaid
flowchart LR
    Input["Text view · RAW NFC และพิกัด"] --> Lattice["Lexical lattice · รูปคำและ sense"]
    Lexical["Project lexicon · คำอ่านจำนวนและลักษณนาม"] --> Lattice
    Lattice --> Phrase["Shared nominal composition · หัววลี จำนวน และคำขยาย"]
    Lattice -->|เมื่อยังไม่มีทางอ่านครบ| Proof["Scoped noun proof · ตรวจคำตรงรูปและบทบาท"]
    Graph["Reviewed anchors and graph · หมวดและเส้นทางที่ยืนยัน"] --> Proof
    Proof --> Phrase
    Phrase --> Frames["Frame grammar · บทบาท เวลา ขั้ว และขอบเขต"]
    Frames --> Sufficiency["Arbitration and sufficiency · เลือกตามหลักฐานและความไม่แน่นอน"]
    Sufficiency --> Planner["Planner and realization · เลือกเนื้อหาและเรียบเรียง"]
    Planner --> Standalone["Standalone display · แสดงคำตอบ"]
    Planner --> Session["Opt-in Session · ใช้บริบทที่เผยแพร่แล้ว"]
    Input --> Command["Authorized memory grammar · ตรวจคำสั่งและ fact"]
    Command --> Session
    Session --> Publish["Publication lifecycle · ยืนยันผลการแสดง"]
    Publish -->|คำสั่งเขียนที่อนุญาตและเผยแพร่สำเร็จ| RAM["Session state · อัปเดต RAM"]
```

### Foundational coverage matrix

หลักฐานตัวอย่างจาก R19–R29 ยืนยันเฉพาะ sense และรูปสร้างที่ระบุ.

| หน้าที่ภาษา | กลไกและหลักฐาน | ขอบเขตที่ยังขาด |
| --- | --- | --- |
| Pronouns and reference | `_front` และ PERSON แยก ผม/ฉัน/คุณ/เขา. context ชี้แจง «ถามคุณ» | antecedent ไกลและสรรพนามกำกวมต้องมี cue |
| Nouns and compounds | `nominal_modifiers/unresolved_nominal` แยกส่วนที่รู้และไม่รู้ใน «ร้านกาแฟ» | คำประสมและสำนวนอาจไม่อนุมานจากส่วนประกอบ |
| Verbs and predicates | `_event/_nominal` ใช้ grounded action, motion, acquire, possess | verb association ที่ไม่มี usable mapping ทำ frame ไม่ได้ทั่วไป |
| Adjectives and modifiers | NOMINAL_PROPERTY «สมุดใหม่» และ affect «เหนื่อย» ใช้คนละ slot | การผูกคำขยายซ้อนหลายตำแหน่งยังจำกัด |
| Adverbs and intensifiers | `event_modifier/compatible_modifier` และ degree «สนุกมาก» | scope ที่แข่งขันและ manner/frequency หลายชั้น |
| Numerals and quantities | `_count_value` ใช้คำอ่าน 0–99 และเลขสองระบบ | หลักร้อย เศษส่วน รหัส และเลขผสมยังนอกช่องนี้ |
| Classifiers and measurements | `quantity_part` ตรวจ ใบ เล่ม ชิ้น ตัว คัน ขวด กับคำหรือ class | หน่วยวัดและลักษณนามหลายหน้าที่ตามบริบท |
| Negation | `_operators` แยกขั้วและ operator. ป้องกันการยืนยันเศษข้อความ | ขอบเขตซ้อนและการปฏิเสธหลายอนุประโยค |
| Modality and aspect | `_ability_or_permission/_event` รับความสามารถและ phase. `_nominal` ผูก PRIOR | modal และ phase ซ้อนนอก construction เดิม |
| Temporal expressions | `_front` และ `EventComposition` เก็บ «วันนี้» และช่วงเวลาบางรูป | วันที่และช่วงเวลาอิสระยัง OPAQUE หรือ unresolved |
| Questions and interrogatives | `_interaction/_choice/_quantity_question` รองรับ theme, ability, alternatives และจำนวนคงเหลือ | คำถามละส่วนสำคัญต้องพึ่ง cue หรือชี้แจง |
| Requests and benefactive | `_interaction` ใช้ผู้รับประโยชน์แบบมี/ไม่มี marker | ลำดับอื่นต้องมีหลักฐานและ construction รองรับ |
| Final and discourse particles | `_tail/_pragmatic_clause` ใช้หลังคำทักทาย คำถาม และคำประเมิน. «ดีนะ» ถามหัวข้อ | ยังไม่มี contextual stance resolution ทั่วไป |
| Connectives and clauses | `_combine/_sequence` เก็บเงื่อนไข จุดประสงค์ เหตุ และลำดับตาม cue | clause chaining หลายช่วงและขอบไร้ cue |
| Possession and association | `nominal_modifiers` เก็บ «ของพี่». `_nominal` ประกอบ POSSESS/ACQUIRE | การเขียน fact ต้องผ่าน authorization แยก |
| Informal language, slang and profanity | `_elongated`, variants, pragmatic role ใน «คร้าบ» / «มึงเป็นใคร» | ระดับแรง ความสัมพันธ์ สำนวนและนัยประชด |
| Ellipsis and omitted arguments | `_event`, `independent_focus` และ published pending รองรับละผู้กระทำ/กรรมบางแบบ | ยังไม่ผูก actor หรือกรรมจาก recency อย่างเดียว |

## Foundation gap register

เรียงตามผลต่อการประกอบความหมายและการสนทนาพื้นฐาน. คอลัมน์ R30 ใช้เลขแถวเดิมและผลเฉพาะขอบเขตที่ตรวจจริง. [หลักฐานและข้อจำกัด R30](thai-pilot-r30.md)

| Priority / subsystem | ต้นเหตุและหลักฐาน | กลไกกลางและสถานะ ณ R29 | สถานะ R30 | สถานะ R31 | สถานะ R32 |
| --- | --- | --- | --- | --- | --- |
| 1 · Lexical usability and count | «ผมมีขนมสองชิ้น» R28 EXACT 1/0. ตัวอ่านเดิมรับ OPAQUE digit. «ผมดื่มน้ำไป 2 ขวด» EXACT 2/0 และ classifier ยัง lexical-only | POSSESS, ACQUIRE และกิจกรรมใช้ช่องจำนวนเดียวกัน. แก้ในขอบเขตคำอ่าน 0–99 และ class ของขวด. เลขใหญ่และหน่วยวัดยังเปิด | **Implemented and verified** สำหรับค่าประจำหลัก กลุ่มล้าน และ graph proof ที่ไม่ถูก lexical-only บัง. **Knowledge available but unusable** สำหรับ UNIT. หน่วยวัดทั่วไปและเศษส่วนยัง **Unsupported**. | **Open** สำหรับ UNIT และ measurement. จำนวนและลักษณนามที่รองรับคงผล R30. | **Open** สำหรับ measurement. Synthetic beverage subtype ผ่าน POSSESS/DRINK + partial ภายใต้งบทดลอง. |
| 2 · Role and order | «เขาได้แมว 2 ตัวมา» และ «เขาได้รถยนต์มา 2 คัน» EXACT 4/0 ใน R28. `_counted_anchors` เดิมผูก POSSESS. `_nominal` ผูก PRIOR หน้า count | ใช้ count seam ร่วมกับ proof ของ ACQUIRE และ PRIOR สองตำแหน่ง. «คุณช่วยผมอะไรได้» ยังผ่าน. ลำดับ argument อื่นยังไม่เปิด | **Implemented and verified** สำหรับ PRIOR สองตำแหน่งร่วมกับจำนวนหลายหลักและ proofs ที่ทดสอบ. ลำดับ argument นอก construction ยังเป็น **Composition limitation**. | **Open** สำหรับหลาย inferred arguments และลำดับนอก construction. Exact graph กับลักษณนามที่เข้ากันผ่าน. | **Open** สำหรับลำดับที่ไม่ได้รองรับและหลาย inferred roles. Graph guards เดิมผ่าน regression. |
| 3 · Segmentation and lost partial | เพิ่ม «ห้า» แล้ว `build_lattice` วางขอบเลขแทน UNKNOWN ทำให้ R23/R24 เสียส่วนอารมณ์ของ «ผมไปห้างมาสนุกมาก» | `unresolved_nominal` คง numeral fragment ติดกับ UNKNOWN ในช่องวลีที่อนุญาต. ผล PARTIAL กลับมาในสามรูปที่ทดสอบ. หัววลียัง unresolved | **Implemented with limitations**. «ห้าง» กลุ่มชื่อที่มี UNKNOWN และ «ร้อยเอ็ด» ที่ใช้ TOPONYM เป็นหลักฐานแยกยังคง PARTIAL. ทางอ่านชื่อทั่วไปต้องมีหลักฐานของตัวเอง. | **Partially Fixed** ชื่อ/จำนวนที่ตรึงคงผล. คำอารมณ์ OOV และ partial หลายชั้นยังเปิด. | **Partially Fixed**. PARTIAL_AFFECT ไม่สูญเมื่ออยู่ข้าง clause อิสระที่มีจุดคั่น. OOV ยังขึ้นกับ grounded scope. |
| 4 · Construction and scope | «คุณอ่านสมุดเก่าของพี่ของฉันไหม» ขาด complement ที่ใช้ได้ใน `_event`. เงื่อนไข/quote ไม่มีสิทธิ์ยืนยันจากเศษข้อความ | เก็บ scoped partial R23–R27. «ผมไปร้านกาแฟมา. คุณทำอะไรได้» ตอบได้จาก clause อิสระ. Scope ที่ยังเปิดปิดกั้นการอนุมาน | **Implemented with limitations** สำหรับ READ + สมุดและการส่งต่อส่วนขยายที่ประกอบแล้ว. การผูก modifier หลายตำแหน่งและ clause chaining ยังเป็น **Composition limitation**. | **Partially Fixed** ส่วนอิสระส่งรายงานที่มีข้อมูลครบถึง Planner. สอง fragment ที่ยังปิดไม่ได้และ modifier attachment ยังเปิด. | **Partially Fixed**. เก็บสอง argument gaps หรือ scoped FEEL กับ clause ปิดได้. Temporal และ ownership clause ที่ไม่ปิดยังเปิด. |
| 5 · Search budget | «วันนี้ฉันไปบ้านใหม่ของเพื่อนของคุณมาเหนื่อยมาก» R28 EXACT 123/0 และหมดงบ. Taxonomy ไม่ช่วยตัดสิน modifier attachment | Fresh ยืนยัน ABSTAIN. ยังเปิดงานลด repeated states โดยรักษาหลักฐาน | **Implemented with limitations**. ค้นหาแบบมีงบและคืน ABSTAIN โดยไม่มี frame เมื่อหมดงบ. วลีซ้อนที่ R29 บันทึกยังหมดงบทั้งสองรอบ. | **Open** วลีซ้อนเดิมยัง ABSTAIN. Determinism และ candidate/attempt totals เท่าเดิมในชุดเทียบ. | **Open**. งบเดิมยังใช้. A/B ที่มีหลายทางแบ่งหมดงบ ORTHOGRAPHY ที่ default. |
| 6 · Pragmatics and answer knowledge | «ดีนะ» ได้ CLARIFY_ASSESSMENT. «หนังสือดีจ้า» มีหัวข้อและได้ ATTRIBUTE ทั้ง R28/R29. Answer examples ครอบคลุมโดเมนจำกัด | ใช้ cue แยกเจตนาคำประเมินจากคำทักทาย. Context ช่วยได้เฉพาะ published pending ที่รองรับ | **Integration limitation**. Mini-dialogues ยืนยันคำถามชี้แจงและการผูก published context ในกรอบเดิม. General ellipsis และ contextual stance ยังเปิด. | **Open** pragmatic stance ทั่วไป. ตรวจคำหยาบ คำอ้าง และ clarification ในขอบเดิม. | **Open** สำหรับ ellipsis และ contextual stance. ความกำกวมของ actor ในคำถามอิสระยังคงอยู่. |
| 7 · Response realization | «มีสมุดใหม่ 2 เล่ม» มี frame ถูกใน R28 แต่แขนง ownerless ของ `plan` ใส่เพียง `frame.object` | ใช้ `_reported_clause` เมื่อ actor มีหรือถูกละ. ทดสอบ Planner โดยตรงและคง «ใหม่» กับจำนวนในคำตอบ | **Implemented with limitations**. Confirm ของกิจกรรมแบบมีวลีประกอบคง polarity, modality, เวลาและจำนวน. Generic acknowledgement บางประเภทและ Human Naturalness ยัง **Unverified**. | **Fixed** สำหรับการส่ง actor/time/degree/polarity ใน direct FEEL และ timed activities ที่ทดสอบ รวม independent partial. Generic confirmation บางประเภทยัง **Open**. Human Naturalness **Not Tested**. | **Partially Fixed**. Planner ใช้ closed focus พร้อมคง scoped evidence ใน analysis และถามเฉพาะ gap เมื่อไม่มี focus. |
| 8 · Context, memory and fact provenance | «ผมมีขนม 5 ชิ้น» มี frame แต่ไม่มีคำสั่ง SET. Quote, เจ้าของกำกวม และ Name slot อยู่ภายใต้ guard. กิน 3 ชิ้นอาจอ้างถึงคนละชุดกับ fact | กติกาเดิมยังใช้. ข้อเสนอ R28 ให้ Published confirmation ผูก owner/entity/unit/quantity และ revision ต้องขอ Owner อนุมัติแยก. การยืนยันชื่อท้าย «นะ» ยังรอ Owner | **Contract limitation**. SET, READ, CORRECT, SIMULATE และ Name route ผ่านตัวควบคุม R30 สิทธิ์เขียนขึ้นกับคำสั่งและผล publication. ข้อเสนอ rebind fact และยืนยันชื่อท้าย «นะ» รอ Owner. | **Open** สำหรับ general ellipsis และการเชื่อม fact. ตรวจ authorization, session isolation และ unconfirmed publication ผ่านในขอบเดิม. | **Open** สำหรับ general antecedent. Publication และ authorization เดิมผ่าน replay. |

[หลักฐาน R31](thai-pilot-r31.md#evidence-trace-และ-root-cause) และ [ช่องว่างที่เหลือ](thai-pilot-r31.md#open-gaps-และข้อเสนอ-owner)

[หลักฐาน R32](thai-pilot-r32.md#evidence-trace) และ [ช่องว่างที่เหลือ](thai-pilot-r32.md#remaining-gaps)

### R33 audit amendment

| ลำดับตามผลกระทบ | สถานะ | ผลตรวจ |
| --- | --- | --- |
| 1 · แถว 2, 4, 5 | **Confirmed** | Graph proof แยกแล้วใช้ได้. G1 ที่งบ default ได้ ABSTAIN และเมื่อค้นครบ Grammar ประกอบกรอบจำนวนได้ แต่ตัวรับผลทิ้ง candidate เพราะยังมี unknown อีกด้าน. |
| 2 · แถว 3, 4 | **Confirmed** | U2/U3 ยังเสีย scoped/closed sub-clause ใน whole-turn composition. U1/U5/U6 มีทั้งข้อจำกัดเชิง resource และ construction. |
| 3 · แถว 6, 7 | **Confirmed** | Planner อ่าน comparison, contrast และ nominal confirmation ได้บางส่วนในคำตอบ. Actor, time หรือ degree ตกจากถ้อยคำที่ตรวจ. |
| 4 · แถว 1, 7 | **Suspected** | ผลต่อผู้ฟังจากการยุบ PRIOR ให้ถ้อยคำเดียวกับ aspect ที่ไม่ระบุ และความแตกต่างของ negated ongoing ต้องทดสอบเพิ่ม. |
| 5 · แถว 8 | **Confirmed** | Receipt ของ quantity write และ published context ผ่าน P1–P5. Production NameFact commit ที่ accept ตามสัญญาเดิม. |
| 6 · ทุกแถว | **Not Tested** | Human Naturalness, sealed held-out, Owner candidate/committed tree, Remote CI และแพลตฟอร์มอื่นไม่มีผลรอบนี้. |

[หลักฐานและ Root Cause Register R33](thai-foundation-deep-audit-r33.md#root-cause-register)

Whitespace control ของ R27.1 ใน R28 ผ่านทั้งสี่รูปของ «ผมมีขนม5ชิ้น» เมื่อใช้ state เดียวกัน. R29 ทำ metamorphic check ซ้ำ 4/4. อาการที่ Owner แจ้งยัง reproduce ไม่ได้. [รายละเอียดหลักฐาน](thai-pilot-r28.md)

หลักภาษาคือช่อง noun–numeral–classifier และความเข้ากันได้ตามความหมาย. ใช้ digit span ที่มีอยู่ เก็บคำอ่านเป็น lexical features และส่งวลีเดิมเข้า Grammar. การแปลงเลขก่อน Grammar เสี่ยงแก้พิกัดและรหัส ส่วน alias ทั้งวลีใช้ซ้ำข้ามคำนามไม่ได้. Static PyBot `bot/compose/clause.py` ที่ revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` จัดทางอ่านจำนวนที่มีหลักฐานก่อน local fallback. การออกแบบ interfaces เป็นของโครงการ. [Singnoi](https://digital.car.chula.ac.th/manusya/vol11/iss1/6/) · [ราชบัณฑิตยสภา](https://www.orst.go.th/FILEROOM/CABROYINWEB/DRAWER004/GENERAL/DATA0000/00000654.FLP/html/68/) · [PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py)

## Transfer, evaluation and publication

- **RED → GREEN.** Oracle ชุดแรกให้ 12 failed assertions ก่อนปรับ Runtime. Regression รอบรวมพบ 1 failure / 1 error ใน R24/R23 จาก «ห้าง». ตรึงเงื่อนไขเสริมแล้ว reproduce เพิ่ม 3 failures. การแก้ครั้งแรกยังเสีย «สองแคว» ซึ่งไม่มีใน PyThaiNLP. เกณฑ์สุดท้ายเก็บ contiguous UNKNOWN evidence ในช่องวลีที่อนุญาต. R29 สุดท้าย 8/8. Fixture ของ Planner แรกขาด PhrasePart QUANTITY จึงแก้ fixture ให้ frame และ constituent ตรงกัน. ทดสอบเพิ่มว่าคลังที่มีเพียงเลขตัวเขียนยังใช้ proof ACQUIRE ได้. เทสต์ให้ RED ก่อนปลดเงื่อนไขที่ผูกกับการมี CARDINAL_WORD. เกณฑ์คำตอบและ oracle ย้อนหลังคงเดิม. [สัญญา](../docs/thai-pilot-r29-contract.md)
- **Controlled transfer.** คำอ่านจำนวน 5/5 ข้ามวัตถุและกิจกรรม. ขวด 3/3 ข้าม possession, consumption และ acquisition. graph ACQUIRE 4/4 ข้าม ANIMAL/VEHICLE และตำแหน่ง PRIOR. numeral-prefix compounds 3/3. คุมเลขผิดแบบ เลขผสม เศษส่วน ลักษณนามขัด class, quote และ hypothetical. `max_graph_steps=1` คืน ABSTAIN. [ชุดทดสอบ](../tests/test_thai_pilot_r29.py)
- **Resource-only A/B.** ตรึง Python เติม JSONL synthetic สอง lexemes/senses กับ IS_A ของเครื่องดื่มและยานพาหนะ. ผล **0/3 → 3/3** ตรวจ object, predicate, quantity, class relation และคำตอบ ใน POSSESS, DRINK และ ACQUIRE. ลักษณนาม «คัน» กับเครื่องดื่มยังถูกปฏิเสธ. เพิ่ม 15 grounded senses และ 13 รูปคำในคลังโครงการ. ยอดนี้แยกจากความครอบคลุมของ frame.
- **Fresh Agent exploratory หลัง freeze.** 15 probes มี 8 SUPPORTED, 2 PARTIAL, 4 UNSUPPORTED และ 1 budget ABSTAIN. **14/15** ตรงผลที่ระบุไว้ก่อนรัน. «หนังสือดีจ้า» คาด UNSUPPORTED ผิด เพราะมีหัวข้อชัดและ R28/R29 ให้ ATTRIBUTE ทั้งคู่เมื่อทดสอบ A/B. คำตอบกล่าวถึงหนังสือตรงหัวข้อ. ไม่เปลี่ยน Runtime หรือคะแนนคาดเดา. ไม่พบการยืนยันผิดใน strong-scope controls หรือ spelling edit ที่ ACCEPTED. 4 unsupported ให้ generic fallback และ budget แจ้งข้อจำกัดเฉพาะ. ชุดนี้เป็น Agent exploratory.
- **Context and reasoning.** CLI `--multi-turn` เผยแพร่จริง. คำอ่านจำนวนใน natural declaration ให้ frame และ NO_CHANGE. SET 5 ชิ้นด้วยคำสั่งเดิมให้ WRITE หลังเผยแพร่. SIMULATE หัก 3 ตอบ 2 และ READ ถัดไปยังได้ 5. Word-number SET ไม่สร้าง proposal. Regression เดิมครอบคลุม wrong owner/unit, unknown versus zero, stale state, failed publication, reset และ isolation.

Fresh positives ได้แก่ «ฉันมีแก้วสิบห้าใบ», «ผมอ่านหนังสือไปยี่สิบเล่ม», «เขาได้สุนัขมาสามตัว», «ฉันได้ปลา ๒ ตัวมา», «เขามีน้ำชาสิบเอ็ดขวด», «มีแก้วเก่าของเพื่อนของเขาสามใบ» และ «คุณช่วยผมอะไรได้». ส่วน PARTIAL คือ «ผมไปร้านกาแฟมา. คุณทำอะไรได้» และ «ผมไปสี่แยกมาเหนื่อยมาก». Controls คือ «ผมมีสมุดสิบหนึ่งเล่ม», «ผมมีสมุดหนึ่งร้อยเล่ม», «ผมได้แมวมา 2 คัน», «หนังสือดีจ้า», «เขาพูดว่า“เขาได้สุนัขมาสามตัว”» และประโยคบ้านซ้อนใน Gap Register. รอบนี้ไม่มี Human Evaluation หรือ Owner-held-out.

## Performance and verification

macOS / Python 3.14.8. หกข้อความ × 40 warm calls ต่อ workload. Traced peak วัดหนึ่ง batch และ RSS เป็น process high-water mark. Candidates/attempts เป็นผลรวมหนึ่ง batch. Analysis เท่ากันหลังรันซ้ำสี่รอบต่อข้อความ. ความลึกวลีที่เลือกสูงสุด 2 และ 1 ตามลำดับ. ไม่มี exhaustion บน workload วัด.

| Workload | R28 p50/p95 ms | R29 p50/p95 ms | R28 → R29 traced peak bytes | R28 → R29 RSS bytes | R28 → R29 candidates / attempts |
| --- | --- | --- | --- | --- | --- |
| Existing composition | 0.231 / 0.815 | 0.237 / 0.831 | 94,514 → 87,481 | 102,596,608 → 98,484,224 | 6 / 101 → 6 / 101 |
| Count and acquisition | 0.393 / 0.439 | 0.313 / 0.720 | 143,340 → 117,947 | 102,678,528 → 98,549,760 | 2 / 26 → 6 / 70 |

Existing prompts คือ «สวสดี», «ทำอะไรได้», «ผมไปร้านกาแฟมาเหนื่อยมาก», «ฉันมีสมุดใหม่ 2 เล่ม», «ผมอ่านหนังสือของเขา», «ฉันไปบ้านเก่ามาเหนื่อยมาก». Count prompts คือสี่ probes ที่มีค่า EXACT ใน Gap Register ตามด้วย «ดีนะ» และ «คุณช่วยผมอะไรได้». ชุดหลัง p95 เพิ่มพร้อมจำนวนทางอ่าน. ผล memory เป็นค่าที่วัดเฉพาะเครื่องนี้.

- **Freeze:** Pilot `9d3cc9625abb7cff01e4afda52be80fdb3ef3945272017f13e04d352644e1e68`. Production `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`. เพิ่ม JSONL R29 ใน fingerprint และใช้ evaluator wire format เดิม.
- **Inventory:** `__init__.py`, `evaluate.py`, `experimental_context.py`, `grammar.py`, `interactive.py`, `knowledge.py`, `knowledge_r17.py`, `noun_inference.py`, `phrases.py`, `planner.py` และ `semantic_r29.jsonl` ใน Pilot. เพิ่ม R29 test, contract และรายงานนี้. README และ DESIGN H-117 อ้างผลเดียวกัน.
- **Local verification:** R27 ใช้หลักฐานจาก contract และ DESIGN H-115 เนื่องจากไฟล์รายงานที่ H-115 อ้างถึงไม่มีใน checkout นี้. README ชี้ไป H-115 แล้ว. Guarded unittest discovery 498/498 รวม Pilot 176/176 (Exit 0, 4.127 s). Live ใช้ `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` 4/4 (Exit 0, 0.753 s). `pip check` Exit 0. Protected SHA-256 6/6 และ Ajv Feedback 3/3 schemas (4 valid/3 invalid โดยมี warning strictTypes เดิมใน v2). Production import ผ่านเมื่อบล็อก Pilot. Mermaid 10.9.3 parse 26/26 ใน checkout นี้. ลิงก์และ anchors 44 รายการ และ Python example ใน README ผ่าน. ตรวจเส้นทางทั้งสองแผนภาพเทียบกับ Analyzer และ publication จริง. Full Suite inventory 510 methods รวม 12 tests ของ Development Runner ที่รอ Owner. ผลล่าสุดของ Owner คือ R16 FAILED 9 failures / 2 errors. Linux, Windows, clean clone, GitHub rendering, Remote CI, Merge และ independent evaluation ยังไม่มีผลตรวจ.
