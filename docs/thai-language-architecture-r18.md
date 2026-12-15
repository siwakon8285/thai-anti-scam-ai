# TASK-022-R18 · Thai language architecture

## Implemented Pilot data flow

Pilot r17.1 เป็น Experimental / Standalone. CLI เริ่มจากบริบทว่าง. Production Terminal อยู่ใน [เส้นทางเดิมใน README](../README.md#system-architecture). แผนภาพใช้เส้นประแสดงเส้นทางที่เกิดตามเงื่อนไข.

```mermaid
flowchart LR
    Input["Interactive CLI / Analyze API · รับข้อความ"] --> View["TextView · RAW/NFC และพิกัด"]
    View --> Lattice["Lexical lattice · ทางอ่านคำและช่วง"]
    Lex["Knowledge snapshot · คำ ความหมาย และ slot"] --> Lattice
    Lattice --> Grammar["Grammar.parse · อ่านทีละ lexical path"]
    Grammar -. "ยังไม่มีกรอบครบ" .-> Repair["Spelling recovery · ซ่อมและอ่านซ้ำ"]
    Repair --> Arbitration["Candidate arbitration · เลือกหรือคงความกำกวม"]
    Grammar -. "ยังไม่มีกรอบครบหลังพิจารณาการซ่อม" .-> Graph["Bounded noun inference · อ่านซ้ำด้วยหลักฐานกราฟ"]
    Graph --> Arbitration
    Grammar --> Arbitration
    Arbitration --> Plan["Planner · กลยุทธ์และคำตอบ"]
    Answer["Answer examples · ตัวเลือกที่ตรวจแล้ว"] --> Plan
    Plan --> Realize["Event realization · บางกรอบเหตุการณ์"]
    Plan --> Result["Analysis · หลักฐานและข้อความตอบ"]
    Realize --> Result
    Result -.-> Inspect["Vocabulary and WordNet diagnostics · รายงานการรู้จักรูปและความสัมพันธ์"]
    Inspect -.-> Display["CLI / API result · แสดงผล"]
    Result --> Display
```

### Inventory จากซอร์ส

| ชั้นและสถานะ | Interface / ผู้รับผิดชอบ | ขอบเขตจากการตรวจ |
| --- | --- | --- |
| Orthography · Implemented | [orthography.py](../experiments/thai_pilot/orthography.py#L35) `TextView / view`; [spelling.py](../experiments/thai_pilot/spelling.py#L122) `Repairs` | Raw/NFC spans และ cluster heuristic; edit แบบมีขอบเขตทั้งในคำและข้ามขอบคำ. `_recover` ทดลอง parse ใหม่เมื่อไม่มีกรอบครบและมี unknown path. เคสที่ grammar ไม่รองรับยังคงไม่รองรับแม้มี proposal |
| Morphology · Partial | [lexicon.py](../experiments/thai_pilot/lexicon.py#L50) `_elongated / build_lattice`, [project_lexicon.jsonl](../experiments/thai_pilot/project_lexicon.jsonl) | Variant, register, การลากเสียงบางกลุ่ม และ lexicalized compounds. ไม่มีตัววิเคราะห์หรือกฎสร้างคำประสม/ซ้ำคำแบบทั่วไป. ต้องคงทั้ง compound sense และส่วนประกอบเมื่อทั้งคู่มีหลักฐาน |
| Lexical knowledge · Implemented snapshot, partial use | [knowledge.py](../experiments/thai_pilot/knowledge.py#L287) `KnowledgeBase`; [resources.py](../experiments/thai_pilot/resources.py) `Entry`; `knowledge_r15/r17`, `vocabulary`, `wordnet` และ import/validator modules | Versioned JSONL, senses, forms, provenance, slot maps และ trie ใช้ซ้ำ. PyThaiNLP ให้ surface observation แยกจาก grounded paths. Thai WordNet ให้ association หลาย POS. Lexical kind อยู่ระดับ lexeme และ lexical feature contract สำหรับ modifier/valency ยังจำกัด |
| Syntax · Partial | [grammar.py](../experiments/thai_pilot/grammar.py#L91) `Cursor / _event / _nominal / parse` | แบ่ง _front/_tail และใช้ slot ต่อ construction. `parse.simple` ใช้ short-circuit ตามลำดับฟังก์ชัน จึงรักษาทางเลือกข้าม lexical paths ได้มากกว่าทางเลือกจากหลาย rules บน path เดียว. ไม่มี parse forest หรือ general attachment |
| Compositional semantics · Partial | [model.py](../experiments/thai_pilot/model.py#L46) `Frame / Act / Relation`; [grammar.py](../experiments/thai_pilot/grammar.py#L611) `_combine / _sequence` | actor, object, time, aspect, modality, negates และ relations มีหลักฐาน. Modifier ซ้อนและ operator หลายชั้นใช้โครงสร้างเฉพาะกรณี. Relation index อ้างถึง acts. CAUSE ต้องเป็น asserted ทั้งคู่และ effect เป็น positive; quotation/condition มีขอบเขตจำกัด |
| Pragmatics · Partial | [grammar.py](../experiments/thai_pilot/grammar.py#L484) `_dialogue_statement / _guidance`; `_social`; [planner.py](../experiments/thai_pilot/planner.py#L279) `plan` | รวม mood, particle และรูปแบบการพูดเพื่อสร้าง speech acts บางชนิด. หลักฐานท้ายประโยคและเงื่อนไขของ construction กำหนดส่วนใหญ่. ไม่มี dialogue goal resolution ทั่วไป |
| Discourse/context · Partial API; Pilot multi-turn route missing | [Pilot `context_from_turn`](../experiments/thai_pilot/__init__.py#L29), [Production `project_context / prepare_turn / accept_turn / record_publication`](../thai_ai/conversation.py#L189), [`DialogueSnapshot`](../thai_ai/_conversation_context.py) | Pilot รองรับ cue ของคำถามเหตุจาก projection ที่ผ่านการตรวจใน API/shadow. Interactive ไม่มี SessionState ข้ามบรรทัด. Name Memory อยู่กับ authority เดิม. [R17 Context proposal](thai-pilot-r17-context-proposal.md) |
| Reasoning · Partial | [concept_graph.py](../experiments/thai_pilot/concept_graph.py), [noun_graph.py](../experiments/thai_pilot/noun_graph.py), [noun_inference.py](../experiments/thai_pilot/noun_inference.py#L103), [semantics.py](../experiments/thai_pilot/semantics.py) | Compiled project-class slot licensing และ bounded noun hypernym paths ตาม anchors. กรอบเดิมที่ครบมีสิทธิ์ก่อน. Noun proof ต้องผ่าน head, role และ scope; `_graph_readings` จำกัดหนึ่ง inferred edge และหนึ่ง frame. Verb/adjective taxonomy inference และ world reasoning ยังไม่มี |
| Answer knowledge · Partial | [answer_knowledge.py](../experiments/thai_pilot/answer_knowledge.py), [answer_knowledge_r17.json](../experiments/thai_pilot/answer_knowledge_r17.json), [planner.py](../experiments/thai_pilot/planner.py#L188) | แยก curated advice examples ด้วย goal/concept/role/scope. Self identity และบาง capability ยังอยู่ใน Planner. ไม่มีคลังข้อเท็จจริงทั่วไป |
| NLG · Partial | [planner.py](../experiments/thai_pilot/planner.py#L202) `_reported_clause / _conversation_reply / _compose`; [realization.py](../experiments/thai_pilot/realization.py) `EventMessage / event_message / event_clause` | Directional SHARE และ CAUSE บางแบบใช้ Thai realization. กรอบอื่นเลือก templates/กลยุทธ์ โดยอาจเก็บ semantic features เพียงบางส่วน. ยังไม่มี representation กลางสำหรับ response content ทุกแบบ |
| Interfaces · Implemented | [Pilot API](../experiments/thai_pilot/__init__.py#L182), [interactive.py](../experiments/thai_pilot/interactive.py), [evaluate.py](../experiments/thai_pilot/evaluate.py) | Frozen `Analysis` แยก lexemes, candidates, selected indices, frames, acts, plan และ optional diagnostics. แยก mandatory parse budget ที่คืน ABSTAIN จาก diagnostic search flags ที่อาจแนบกับผลเดิม. CLI เดิมและ aggregate evaluator ใช้ API นี้ |

### ความรู้ใหม่ไปได้ไกลแค่ไหน

- รูปใหม่ที่ผูก sense เดิมสามารถเข้า trie และ heuristic spelling ตาม eligibility โดยไม่แก้ Analyzer. คำนาม grounded ใน semantic class ที่มี complement/anchor สำหรับ role เดิมใช้ Grammar ได้ผ่าน `_inherit_classes`, `_event` หรือ `infer_edges`. ความสัมพันธ์จาก noun graph ช่วยเมื่อมี predicate ที่รองรับอยู่แล้ว. [R13 A/B](../reports/thai-pilot-r13.md#ab-และ-fresh-results) · [R16 inference](../reports/thai-pilot-r16.md#inference-และ-coverage)
- คำใหม่ที่ต้องใช้ valency หรือ operator ใหม่มักต้องเปลี่ยน `resources.py` หรือ grammar dispatch. ตัวอย่าง `MANNER` อยู่ใน R14 resource แล้ว แต่ `_event` ไม่มี slot ใช้. `STOP` อยู่ใน `_social` จึงยังใช้แทนตัวดำเนินการจบกิจกรรมไม่ได้. Concept ใหม่ที่ parse ได้อาจยังได้คำกลาง «ทำกิจกรรม» จาก `_activity_label` หากขาด realization. R17 advice ใช้ records ร่วมได้เมื่อเข้าถึง goal เดิม.
- ข้อยกเว้นที่มีประโยชน์ ได้แก่ «ไปเลย» ใน degree construction, `MEET` ที่ส่งต่อให้ reciprocal construction และการปกป้องชื่อตามขอบเขต. การเทียบชนิด quote และ punctuation ตรงตัวเป็นหลักฐานขอบเขต. `QUALITY + POLITE` ใน R17 เป็น lexical-slot pattern ขนาดเล็กที่ให้ SOCIAL_OPEN เมื่อไม่มี proposition. Legacy Production มี `fullmatch` แบบ lexical trigger เช่น `_ACTIVITY_STATUS` เฉพาะ กิน/ข้าว และใช้สัญญาที่ตรึงไว้. การตรวจครั้งนี้ไม่พบ full-sentence Owner lookup ในเส้นทางที่ไล่ `analyze → parse → plan`; ข้อสรุปจำกัดที่เส้นทางนี้.
- จุดซ้ำที่กระทบ transfer คือ `_event`, `_nominal`, `_dialogue_statement` และ `_guidance` อ่าน prefix/ขั้วแล้วส่งขอบเขตด้วยวิธีต่างกัน. `_modal_phrase` และ `event_clause` เรียบเรียง modal ต่างเส้นทาง. `Frame` แยก `embedded_modality` สำหรับคำถาม แต่ยังไม่มี operator target กลางสำหรับเหตุการณ์หลายระดับ. `_sequence` ลองขอบเขตตาม link ที่รู้จักและ fold ตามลำดับ โดยไม่มีตัวแทนทางอ่าน attachment ทั่วไป. [ผลที่ทำซ้ำได้](../reports/thai-pilot-r18.md#ผล-public-probes)

## Linguistic and reference evidence

| ประเด็นที่ศึกษา | สิ่งที่พบและผลต่อ design |
| --- | --- |
| โครงคำ คำประสม ขอบเขต | งาน Thai segmentation ตรวจการกู้คำประสมด้วย dictionary merge ร่วมกับ POS และชี้ว่าการตัดผิดทำให้ความหมายหาย ส่วนคู่มือ LST20 แยก word, POS, clause และ sentence annotations. ข้อเสนอ R18 ให้ทดสอบ compound/phrase แข่งกันและแบ่ง evidence ตามชั้น. ผลในงาน segmentation ใช้ประกอบการเลือก primitive; คลังข่าวและ metric ขอบคำไม่ได้วัดเจตนาสนทนา. [2018 Thai segmentation study](https://www.jstage.jst.go.jp/article/transinf/E101.D/12/E101.D_2018EDP7016/_article) · [LST20 annotation guideline](https://arxiv.org/abs/2008.05055) |
| คำหลายหน้าที่ ลำดับ ชนิดเหตุการณ์ | Iwasaki–Ingkaphirom (2005) แยก chapter ตาม word class, clause orders, aspect, linking particles, copula, negation และ serial verbs. ใช้ frontmatter เป็นแผนประเด็น. บท Verbal complexes ของ Takahashi ตรวจ SVC แบบ V1 NP1 V2 (NP2) และแยก head–modifier ออกจาก resultative. ให้แยก motion เป็น predicate, direction เป็น operator/role และการวางกริยาเพื่อจุดประสงค์ตาม construction พร้อมเก็บ alternative. [Reference Grammar contents](https://assets.cambridge.org/97805216/50854/frontmatter/9780521650854_frontmatter.pdf) · [Verbal complexes in Thai](https://academic.oup.com/book/39569/chapter-abstract/339464518) |
| เวลา aspect polarity degree | Continuous, continuative, anterior และ terminative มีหน้าที่ต่างกันตามหมวดใน reference grammar. งานวิจัยไทยเรื่อง «ไม่/เปล่า» พบ «ไม่» หลายตำแหน่งรวมกับ auxiliary/adverbial และ serial verbs. งานนั้นกัน question particles ออกจากขอบเขต. จึงแยกเวลา, aspect และ operator ของ modal/predicate/degree แล้วให้คำปฏิเสธอ้าง operand. [Reference Grammar](https://assets.cambridge.org/97805216/50854/frontmatter/9780521650854_frontmatter.pdf) · [งานวิจัย ไม่ และ เปล่า](https://harrt.in.th/entities/publication/e28c96fb-4b39-47b9-a393-4a8d238a80f9) |
| คำถาม คำลงท้าย และการละ | Yaisomanang (2012) แยกหน้าที่และโครงสร้างของ question particles. Phimsawat (2011) อธิบาย null subject/object ผ่าน syntax–discourse interface. นัยทางวิศวกรรมคือมีช่อง unresolved พร้อม evidence, แยก grammatical mood, requested role, speech act และ register. สมมติฐาน default speaker ในวิทยานิพนธ์ขึ้นกับ analysis; runtime ควรรอหลักฐานเมื่อการเลือก actor เปลี่ยนคำตอบ. [Yes-no questions](https://theses.ncl.ac.uk/jspui/bitstream/10443/1700/1/Yaisomenang%2012.pdf) · [Thai pro-drop](https://theses.ncl.ac.uk/jspui/handle/10443/1281) |
| Feature composition และ NLG | Sag et al. ใช้ feature structures และ unification เพื่อรวมข้อมูลที่เข้ากัน. Reiter–Dale แยก microplanning จาก content และ realization. นำเฉพาะ typed constraints, monotonic merge ภายใน candidate และ message specification มาเสนอ. Precedence ของ operator และ discourse authority ยังต้องตรวจแยก. [Unification and Grammatical Theory](https://www.eecs.harvard.edu/~shieber/Biblio/Papers/Sag-1986-UGT.pdf) · [Microplanning](https://www.cambridge.org/core/books/abs/building-natural-language-generation-systems/microplanning/FEB90C3A816AD6A873A1BE85B69A9D0B) |

**PyBot source review** อ่านเฉพาะ static snapshot revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e`. `normalize._opens_clause / _clauses` ตรวจการเริ่ม clause หลัง marker และแยก punctuation. `compose.clause._focus / the_clause_ask / shape` ยึดส่วนที่ถามและรักษา answer shape ที่วิเคราะห์ได้แล้ว. ใช้หลักแยก clause focus และ goal ก่อนตอบ. Heuristic ภาษาอังกฤษ เช่น comma, subject token และ word prefix ต้องมีหลักฐานไทยของโครงการก่อนนำแนวคิดมาใช้. ไม่มีการ execute หรือคัดลอกซอร์ส. [Normalize pinned source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py) · [Clause pinned source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py) · [บันทึก provenance เดิม](pybot-repository-architecture.md)

## Proposed architecture for Owner review

```mermaid
flowchart LR
    View["TextView and lattice · คงทางอ่านพร้อมช่วง"] --> Construct["Bounded constructions · ประกอบ predicate และ argument"]
    Lex["Typed lexical features · sense, valency, register"] --> Construct
    Class["Reviewed semantic classes · หลักฐานสำหรับ role"] --> Construct
    Construct --> Compose["Attachment and scope · ตัวขยายและ operator"]
    Compose --> Clauses["Clause graph · เหตุการณ์และความสัมพันธ์"]
    Clauses --> Interpret["Pragmatics and arbitration · เจตนาและทางอ่านแข่ง"]
    Session["Checked context projection · สิทธิ์และที่มา"] -. "future opt-in" .-> Interpret
    Interpret --> Goal["Response goal · สิ่งที่ผู้ใช้กำลังสื่อหรือถาม"]
    Knowledge["Answer knowledge · ข้อเท็จจริงและตัวอย่างที่ตรวจแล้ว"] --> Select["Content selection · เนื้อหากับระดับความพร้อม"]
    Goal --> Select
    Select --> Message["Message specification · referent, role, scope"]
    Message --> Thai["Thai realization · เรียงคำและคำลงท้าย"]
    Thai -. "future opt-in" .-> Publish["Publication lifecycle · ยืนยันก่อนใช้บริบท"]
```

| Boundary | Proposed contract |
| --- | --- |
| Lattice → construction | คืน candidate ที่มี sense, valency, token span และ provenance. รวม feature ที่เข้ากันภายใน candidate, เก็บทางเลือกเมื่อแตกต่างกัน. Closed-class exact aliases และ lexicalized compounds ใช้ได้เมื่อมีหลักฐาน. Selectional preference ให้คะแนนหรือเก็บความกำกวมสำหรับภาษาอุปมา ส่วน polarity/role authority ใช้ hard constraints |
| Construction → clause graph | สร้าง stable node IDs สำหรับ event, entity, argument และ operator. Modifier ระบุชนิด, host, span. ระบุ operand ของ NEG, MODAL, ASPECT, QUESTION; แยก missing role, unresolved referent และ unlicensed attachment. Relation ผูก node เช่น CAUSE/CONDITION/QUOTE/COORDINATION ตามหลักฐาน. เก็บ proof/budget และคืน partial/ambiguous/abstain ตามผลที่ตรวจได้ |
| Clause graph → discourse action | แยก proposition, requested roles, speech act และ evidence ของ pragmatic reading. Cue มาจาก checked projection ตาม session/generation/turn. รีดิวซ์ state ผ่าน authority เดิมเมื่อเปิด opt-in ในอนาคต. ห้าม candidate, graph, repair หรือ context เสนอสถานะเขียนชื่อเอง |
| Intent → message → reply | Response goal + supported content/availability → MessageSpec ที่มี speaker perspective, role, time, aspect, polarity, modal, scope และ source → Thai realization ตามโครงสร้าง. ตอบเฉพาะ role ที่ถาม, ขอข้อมูลเมื่อจำเป็น. ใช้ OFFICIAL/REVIEWED source ให้ตรวจได้ก่อนสร้าง factual claim และแยก EXAMPLE. Unknown/ambiguous ให้จำกัดคำตอบตามหลักฐาน |

ให้ทดลอง feature merge ขนาดเล็กใน construction ที่ทับซ้อนก่อน. วิธีนี้ใช้ standard library และตรวจ path ได้. แก้ cursor ต่อกรณีมีต้นทุนเริ่มต้นต่ำแต่ทำให้ scope/valency ซ้ำ. Parser แบบ chart หรือการเขียน grammar ใหม่มีต้นทุน migration และ candidate budget สูงกว่า ให้ประเมินเมื่อการวัดแสดงว่าต้องรักษาทางอ่าน joint segmentation/attachment ที่วิธีเดิมไม่ไหว. การ reuse frame เดิมผ่าน projection ที่ตรึง schema ช่วยรักษา frozen tests และ evaluator. ใช้ fixture สาธารณะใน RAM; portability ของแนวทางยังไม่ได้วัด. [แผนและเกณฑ์](thai-generalization-evaluation-r18.md)
