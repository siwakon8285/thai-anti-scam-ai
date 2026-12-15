# TASK-022-R30 · Foundation Gap Closure & Cross-capability Integrity

Thai Pilot เป็นเส้นทางทดลองที่เรียกแบบ Standalone และเปิด Session ได้ผ่าน `--multi-turn`. TASK-022 ยัง unchecked และ TASK-012 Manual Review Pending 32/32. ลำดับงานใช้ [Foundation Gap Register ของ R29](thai-pilot-r29.md#foundation-gap-register) และหลักฐานตั้งต้น [DESIGN H-117](../DESIGN.md#h-117--featv01-contextual-conversation--task-022-r29)

## หลักฐานเอกสาร R27

ตรวจพาธแล้วพบว่า `reports/thai-pilot-r27.md` ที่ H-115 อ้างถึงขาดที่ตำแหน่งนั้น ขณะที่ไฟล์ `thai-pilot-r27.md` อยู่ที่ Repository Root และมีชื่อ TASK-022-R27 ตรงกัน. เนื้อหาระบุ resource-only 2/2, fresh 9/9, cache reuse 146 และ p95 2.881 → 2.322 ms ตรงกับ H-115. ลิงก์สัญญาในไฟล์ที่พบเดิมใช้พาธ relative ที่สอดคล้องกับตำแหน่งใต้ `reports/`. หลักฐานยืนยันความคลาดเคลื่อนของพาธและการมีอยู่ของรายงาน เวลาหรือสาเหตุที่ไฟล์อยู่ที่ Root ยัง **Unverified**. ผลในรายงาน R27 เป็นหลักฐานจากรอบเดิม. [รายงานที่พบ](../thai-pilot-r27.md) · [สัญญา R27](../docs/thai-pilot-r27-contract.md) · [DESIGN H-115](../DESIGN.md#h-115--featv01-contextual-conversation--task-022-r27)

## ตรวจ Foundation Audit ของ R29

ตารางบันทึกผล audit ที่จุดเริ่ม R30 และระบุการแก้ graph ในรอบนี้. สถานะหลังแก้ใช้คอลัมน์ R30 ในทะเบียนเดิม. Probe แบบอ่านอย่างเดียวใช้ `python3 -B -` สองรอบกับ `analyze()` และ `foundation_knowledge()` (Exit 0 ทั้งคู่). ตัวตรวจรอบหนึ่งอ้างชื่อฟิลด์ `NounProof.lemma` ผิด จบ Exit 1 และตรวจซ้ำด้วย `NounProof.surface` และ `Evidence` ในชุด Graph. การอ้างอิง #1–#8 ใช้แถวทะเบียนเดิม. [Foundation Gap Register](thai-pilot-r29.md#foundation-gap-register)

| Subsystem จาก R29 | สถานะและหลักฐานจากซอร์สที่ตรวจ |
| --- | --- |
| Unicode and orthography | **Implemented and verified** ในขอบ RAW/NFC. `orthography.view` เก็บ alignment และ `TextView.span` แยก EXACT/COVERING/UNAVAILABLE. `lexicon._protect` รักษา OPAQUE และขอบ name payload. |
| Thai character clusters | **Implemented with limitations**. `orthography._clusters` ให้ขอบสำหรับ lattice และ spelling ตามสระกับเครื่องหมายไทย. การตัดสินบทบาทของคำประสมอยู่ใน construction (#3). |
| Lexical search and lattice | **Implemented with limitations**. `KnowledgeBase.matches` และ `build_lattice` เก็บ grounded edges ที่แข่งขันได้. UNKNOWN ถูกสร้างเมื่อไม่มี edge ที่ตำแหน่งนั้น เหตุนี้คำขึ้นต้นแบบ «ห้า» เคยเปลี่ยนช่องทางไป PARTIAL (#3). |
| Vocabulary and linguistic knowledge | **Knowledge available but unusable** สำหรับบาง sense. `_bindings` คง provenance และ `build_lattice` เก็บ LEXICAL_ONLY เพื่อการตรวจ. «กิโลกรัม» มี UNIT แต่ไม่มี grammatical edge ใน R29. PyThaiNLP ให้ข้อมูลรูปคำและ diagnostics (#1). |
| Grounding and semantic graph | **Implemented and verified** สำหรับ role-scoped proofs ที่ตรวจ. `infer_edges` ส่ง noun proof เข้า shared Grammar และเก็บ source synsets. R30 แก้การที่ LEXICAL_ONLY ปิด proof สำหรับ exact lemma. การตรวจ POS, anchor, slot, scope, grounded precedence และ reviewed mapping ยังเป็นเงื่อนไข (#1, #3). [สัญญาตรวจ](../docs/thai-pilot-r30-graph-contract.md) |
| Spelling and informal recovery | **Implemented with limitations**. `spelling.Repairs` และ `_recover` ตรวจช่วง UNKNOWN ด้วยงบ แยก accepted และ competing. รูปแปร particle ผ่าน canonical sense. ชื่อและรหัสใช้ขอบที่ป้องกัน. |
| Grammar and predicate–argument | **Composition limitation**. `_event` และ `_nominal` ใช้ชนิดคำและ proof ร่วม แต่ READ ตรวจ `knowledge.complements` อีกชั้น. «สมุด» grounded และประกอบส่วนขยายได้ใน POSSESS. «อ่านสมุดเก่าของพี่ของฉันไหม» ไม่ผ่าน READ ขณะที่ «อ่านหนังสือเก่าของพี่ของฉันไหม» ผ่าน (#2, #4). |
| Hierarchical and recursive phrases | **Implemented with limitations**. `nominal_modifiers` ประกอบความสัมพันธ์ขวาและเก็บ marker เป็นหลักฐาน. «สมุดใหม่ของพี่ของฉันสองเล่ม» มี property, possession chain และ quantity ในกรอบการครอบครอง. การผูกคำขยายได้หลายตำแหน่งยังเปิด (#4, #5). |
| Multi-frame composition | **Composition limitation**. `_combine` คงความสัมพันธ์และ reindex act. `_sequence` ใช้ explicit cues และตรวจขั้ว/ขอบเขต. กรณีหนึ่งจุดแบ่งมีหลักฐานอิสระตาม R27. ขอบไร้ cue และ dependent clauses ที่ข้อมูลไม่ครบยังเปิด (#4). |
| Evidence and uncertainty | **Implemented with limitations**. `Candidate` เก็บ lexical path, cue spans, references, concept evidence และ proof. `_semantic_key` รวมความหมายที่เท่ากันและ `_shared_partial` ใช้ส่วนร่วมตาม guard. ทางแบ่งที่เท่ากันทุกมิติของ key อาจเหลือ representative เดียวในผลตีความ. |
| Partial understanding | **Implemented and verified** สำหรับรูปที่ตรึง. `unresolved_nominal` คง numeral prefix ที่ติด UNKNOWN ในช่องเดิม. «ห้าง», «สองแคว» และ «สามพราน» เก็บ FEEL/ENJOYMENT กับขอบเขต UNRESOLVED และถามจุดหมาย. «ผมไปสองมาสนุกมาก» และรูปสมมติไม่ได้ frame ยืนยัน (#3, #4). |
| Iterative re-analysis | **Implemented with limitations**. `_analyze` มี bounded paths และ `ClauseCache`. «วันนี้ฉันไปบ้านใหม่ของเพื่อนของคุณมาเหนื่อยมาก» ที่ต้น R30 ยังคง EXACT attempts 123, candidates 0 และ ABSTAIN/CAPACITY_LIMIT (#5). |
| Semantic sufficiency | **Implemented and verified** สำหรับ R27 independent focus. `independent_focus` ขอ act/frame ที่ตรงกันและหลักฐานที่ไม่ทับ unresolved span. «ผมไปร้านกาแฟมา. คุณทำอะไรได้» เป็น PARTIAL และใช้ CAPABILITY_LIMIT ตอบส่วนที่เพียงพอ (#4, #6). |
| Pragmatic interpretation | **Implemented with limitations**. `_social`, `_interaction` และ `_pragmatic_clause` ผูก register กับบทบาท. «ดีนะ» ได้ CLARIFY_ASSESSMENT ส่วน «หนังสือดีจ้า» มี ATTRIBUTE และหัวข้อ. Stance แบบอาศัยความสัมพันธ์หรือประชดยังขาดหลักฐาน (#6). |
| Dialogue context | **Integration limitation**. `experimental_context.step` ใช้ `project_context` และ pending question ที่ยืนยัน publication. เส้นทางที่ทำงานจริงครอบคลุม capability/cause และ memory referent บางรูป. Antecedent ทั่วไปที่หายไปยังไม่ถูกผูกจาก recency (#8). |
| Structured session memory | **Contract limitation**. `memory_language.read` ต้องได้กรอบคำสั่งชัดแจ้งและ ground entity. `structured_memory.prepare/commit` ตรวจ snapshot, owner และ publication. Typed operations บางชนิดยังไม่มีทางเข้าข้อความ. การสนทนาที่มี frame ปกติไม่มีสิทธิ์เขียน (#8). |
| Symbolic reasoning | **Implemented and verified** ในขอบ read/simulate. `_memory_response` ตรวจ owner/entity/unit และส่ง SIMULATE แบบ HYPOTHETICAL. `_arithmetic` ตัดหน่วยขัดกันและจำนวนไม่ทราบ. การจำลองคง state เดิม (#8). |
| Planning and realization | **Integration limitation**. `plan` กับ `nominal_label` ส่ง property, possession และ quantity ไปคำตอบเมื่อมีหลักฐาน. «เขาเหนื่อยมาก» มี actor/degree ถูกต้อง แต่แขนง third-party ให้ generic ACK. ความเป็นธรรมชาติทั่วไปยัง **Unverified** (#7). |

### หน้าที่ภาษา 17 รายการ

| หน้าที่ | การใช้หลักฐานและช่องว่าง |
| --- | --- |
| Pronouns and reference | **Implemented with limitations**. `_front` อ่านผู้พูดและผู้รับสาร. `_published_pending` จำกัดการใช้บริบทตามคำถามที่เผยแพร่. การอ้างข้ามหัวข้อยังเปิด. |
| Nouns and compounds | **Implemented with limitations**. รูปไม่ทราบหัวใน `unresolved_nominal` เก็บช่วงย่อย. คำประสมไม่มีการตีความจากองค์ประกอบโดยอัตโนมัติ. |
| Verbs and predicates | **Composition limitation**. `_event` และ `_nominal` ประกอบ grounded heads. บทบาทกรรม READ ยังขึ้นกับ valency ที่มีอยู่. |
| Adjectives and modifiers | **Composition limitation**. `nominal_modifiers` รับ property หน้าสายผู้ครอบครอง. Attachment หลายตำแหน่งต้องมีหลักฐานเพิ่ม. |
| Adverbs and intensifiers | **Implemented with limitations**. `_modifiers` และช่อง DEGREE คงระดับกับ phase. คู่ scope ที่ยังแข่งขันอาจต้องชี้แจง. |
| Numerals and quantities | **Composition limitation** ที่ต้น R30. `_count_value` และ graph seam จำกัดรูปจำนวนคำตาม R29. «ผมมีสมุด 100 เล่ม» มี quantity ขณะที่รูป «หนึ่งร้อย» เดิม UNSUPPORTED. |
| Classifiers and measurements | **Knowledge available but unusable** สำหรับ UNIT «กิโลกรัม» ที่ต้น R30. `quantity_part` ใช้ลักษณนามตาม lexeme หรือ class. «ได้ขวดมา ๒ ขวด» เก็บ NOUN และ CLASSIFIER ที่คนละตำแหน่ง. |
| Negation | **Implemented with limitations**. `_event` เก็บ «ยังไม่» เป็น NEGATIVE/NOT_YET. ลำดับ operator แบบซ้อนยังถูกจำกัดด้วย construction. |
| Modality and aspect | **Implemented with limitations**. `_operators` และ PRIOR สองตำแหน่งแยกเวลาหรือภาวะได้ตามกรอบ. Modal และ aspect นอกกรอบยังเปิด. |
| Temporal expressions | **Implemented with limitations**. `_front` อ่านวันนี้และอนาคตบางรูป. วันที่และเวลาที่เป็น OPAQUE ยังไม่เข้า event composition ทั่วไป. |
| Questions and interrogatives | **Implemented with limitations**. `_choice/_quantity_question/_interaction` ใช้ requested role. คำถามที่ละส่วนจำเป็นต้องพึ่งบริบทที่ได้รับอนุญาตหรือถามชี้แจง. |
| Requests and benefactive | **Implemented and verified** ในคู่ควบคุม «คุณช่วยอะไรให้ผมได้» / «คุณช่วยอะไรผมได้». `_interaction` ให้ SPEAKER beneficiary และ THEME ที่ถามในทั้งสองรูป. |
| Final and discourse particles | **Implemented with limitations**. `_tail` อ่าน «คับ» ในตำแหน่งคำลงท้ายของ «สวัสดีคับ». «รองเท้าคับ» ยัง UNSUPPORTED และ sense QUALITY เป็น lexical-only. |
| Connectives and clauses | **Composition limitation**. `_sequence` ใช้ cue ขอบชัด. Re-analysis รักษา scope เมื่อแยกกรอบได้. Clause chaining ทั่วไปยังเปิด. |
| Possession and association | **Implemented with limitations**. `nominal_modifiers` คง «ของ» และ semantic roles ของวลีย่อย. การระบุผู้ครอบครองใน frame ไม่ให้สิทธิ์แก้ fact. |
| Informal language, slang and profanity | **Implemented with limitations**. `_elongated` และ pragmatic markers ให้ register/หลักฐาน. ระดับแรงในหลายบริบทและนัยประชดทั่วไปยัง **Unverified**. |
| Ellipsis and omitted arguments | **Implemented with limitations**. `_event` คง actor ที่ละไว้. «มีสมุดใหม่ 2 เล่ม» เก็บส่วนขยายและจำนวน. General ellipsis ที่ต้องอ้างถึงเหตุการณ์เก่าหรือ actor กำกวมยัง **Unsupported**. |

## จากความรู้ถึงคำตอบ

`build_knowledge` รวมรูปคำ, sense, provenance, valency และ IS_A เป็น snapshot. `build_lattice` เปิด grounded readings ตามขอบ cluster. `parse` ประกอบวลีและกรอบพร้อม cue spans แล้ว `_analyze` ตรวจ scope, polarity, modality, roles และ search budget ก่อนเลือก act. Graph proof เข้า reparse เมื่อยังไม่มีทางอ่านครบและ anchor ตรง. Recognition, lexical-only rows และ WordNet associations มีข้อมูลสำหรับตรวจได้ แม้ไม่มีทางเข้า Grammar หรือไม่มี proof. วลีที่ยังขาดหัวอาจคงองค์ประกอบที่พอระบุได้ใน `UnresolvedReference`. การเก็บส่วนย่อยขึ้นกับช่องวลีและขอบเขตที่มีหลักฐาน. [Runtime inventory และแผนภาพ R29](thai-pilot-r29.md#runtime-inventory)

`plan` ใช้ frame/act กับ span และหลักฐานที่จำเป็น. วลีคลุมเครือที่ไม่มีกรอบภายนอกที่รองรับอาจสิ้นสุดที่ UNSUPPORTED และ generic fallback. กรอบที่ SUPPORTED อาจยังตอบแบบทั่วไปได้ เช่น third-party affect. กรณีงบหมดแจ้งข้อจำกัดเฉพาะและไม่เลือก frame. ส่วนที่มีหลักฐานอิสระใน PARTIAL ใช้ตอบได้โดยคงสถานะและ reference เดิม. เส้นทาง opt-in ใช้ publication receipt เพื่อผูกบริบท ส่วนคำสั่ง Memory ตรวจ grammar และ entity แยกจากผล Analyzer. [Planner](../experiments/thai_pilot/planner.py) · [Semantic sufficiency](../experiments/thai_pilot/sufficiency.py) · [Publication adapter](../experiments/thai_pilot/experimental_context.py)

## Graph integrity และ resource-only A/B

`infer_edges` ใช้สถานะ GROUNDED เป็นหลักฐานการมาก่อนของ project binding. LEXICAL_ONLY ยังตรวจได้โดยไม่มีสิทธิ์สร้าง semantic edge หรือระงับ noun proof เอง. Reviewed mapping, guard คำอ้าง/ชื่อ, role/class compatibility และการค้นหาแบบมีงบใช้เกณฑ์เดิม. [Transfer evidence และ oracle](../docs/thai-pilot-r30-graph-contract.md)

- RED `python3 -B -m unittest -v tests.test_thai_pilot_r30_graph` รัน 5 methods ใน 1.384 s, Exit 1, 6 failures, 0 errors, 0 skips. Resource-only B สูญเสียผลเต็ม 4 กรณี, สูญเสีย AMBIGUOUS 1 กรณี และเผยแพร่ fallback แทนคำตอบจำนวน 1 กรณี.
- GREEN `python3 -B -m unittest -v tests.test_thai_pilot_r30_graph tests.test_thai_pilot_r16 tests.test_thai_pilot_r28 tests.test_thai_pilot_r29` ผ่าน 27/27 methods ใน 1.504 s, Exit 0, 0 failures, 0 errors, 0 skips.
- หลังแก้ ใช้ Python เดียวกันเปลี่ยนเพียง snapshot. **4/4** frame, intent, proof และคำตอบตรงกันใน A/B ข้าม ACQUIRE, POSSESS และ DRINK กับสัตว์ ยานพาหนะและเครื่องดื่ม. **1/1** ambiguity คงหลักฐานอย่างน้อยสอง synsets และถามชี้แจง. **5/5** classifier, quote, Name และ figurative controls คง UNSUPPORTED ในทั้ง A/B. **1/1** budget control คง ABSTAIN. «ปลา» คงผลเดิม **1/1**. Grounded snapshot แยกยืนยัน project precedence **1/1** และ reviewed broader mapping คง PARTIAL **1/1**. Multi-turn A/B เผยแพร่คำตอบจำนวนและคง store เดิม **2/2 snapshots** ทั้งข้อความเล่าและคำสั่งที่ขาด grounded entity. [ชุดทดสอบ](../tests/test_thai_pilot_r30_graph.py)

## ช่องว่างที่ปิดตามสัญญา R30

- **#1–#2 ค่าประจำหลักและช่องจำนวน.** `_count_value` เดิมจำกัดที่สามคำ และ `_counted_anchors` จำกัดซ้ำก่อนที่จะหา graph proof. ตอนนี้ `_million_group` ประกอบค่าหลักจากมากไปน้อยแล้วสะสมกลุ่มล้าน. จำนวน ตัวอ่านแต่ละคำ และลักษณนามผ่าน `PhrasePart` ไปยัง Frame, Act และคำตอบ. กราฟนับงานที่ใช้ตรวจ suffix ภายใต้ budget เดิม. ผลทดสอบครอบคลุมเลข 56,000,000,000,001 และล้านซ้ำ. เลขแบบตัวเขียนยังรับตามสัญญาเดิม 1–10 หลัก ส่วนคำอ่านตรวจงบ input, lattice, path, graph และข้อจำกัดแปลง integer เป็นข้อความของ Python. ความเข้ากันได้ของลักษณนามยังอิง lexical license หรือ class proof. [สัญญา](../docs/thai-pilot-r30-contract.md) · [ชุดตรวจจำนวน](../tests/test_thai_pilot_r30.py)
- **#3 ชื่อกับจำนวน.** R29 เคยเสีย «ห้าง» เพราะขอบ «ห้า» แทน UNKNOWN. การเพิ่ม «ร้อย» ใน R30 ทำให้ «ร้อยเอ็ด» แบ่งเป็นคำจำนวนล้วนและเสีย PARTIAL แม้ไม่มี classifier. เพิ่ม sense ชื่อสถานที่ที่มีหลักฐานอิสระ ให้ `unresolved_nominal` เก็บเป็นองค์ประกอบในช่อง MOVE ที่อนุญาตอยู่เดิม. «ร้อยเอ็ด» และ «บ้านร้อยเอ็ด» คืน FEEL/UNRESOLVED และถามจุดหมาย พร้อมเก็บทางอ่านเลขใน lattice. «ร้อยเอ็ดเล่ม» ยังได้ 101. ชื่อที่ทราบไม่กลายเป็น destination frame, quantity หรือ entity ที่เขียน Memory ได้. [Oracle และที่มาชื่อ](../docs/thai-pilot-r30-contract.md#proper-name-readings-after-adding-scale-words)
- **#4 READ และวลีซ้อน.** «สมุด» อยู่ในเล็กซิคอนเดิม แต่ `knowledge.complements` ขาด license READ. เพิ่ม complement ใน snapshot แล้วใช้ `nominal_modifiers` เดิมและ inheritance ของ subtype. คำถาม «คุณอ่านสมุดเก่าของพี่ของฉันไหม» ได้ READ/CONFIRM พร้อมวลี depth 3. กรณี «อ่านแก้ว» และ WRITE ที่ไม่มีหลักฐานยังไม่ผ่าน. วลีที่ adjective เกาะได้หลายตำแหน่งและ clause chaining ยังเปิด.
- **#7 คำตอบยืนยัน.** Planner เดิมส่งเพียงชื่อกิจกรรมและกรรม จึงเสีย «ไม่อยาก», «อยากไม่», เวลา และ NOT_YET แม้ Frame ถูก. ใช้ nominal และ event realization กับประพจน์ที่อยู่ใต้คำถาม. คำตอบชี้ชัดว่ายังยืนยันไม่ได้และคง operator ตาม Frame. ทดสอบ Planner แยกด้วย Frame ประกอบเองและข้อความต้นทางที่ไม่มีนัยตรงกัน. Quote ใช้ข้อความรับฟังตาม scope เดิม. Third-party affect ที่ตอบทั่วไปและความเป็นธรรมชาติที่วัดโดยมนุษย์ยังเปิด.

## Cross-capability และการส่งต่อหลักฐาน

| คู่ควบคุมและการถ่ายทอด | ผลตรวจ |
| --- | --- |
| Numeral / proper name และ whole word / composition | «ห้าง», «สองแคว», «สามพราน», «พันทิป», «แสนสุข» คง scoped partial ในชุดเดิมและชุดใหม่. TOPONYM บน «ร้อยเอ็ด» เปิดการรักษาวลีใน MOVE โดยไม่เพิ่มผลในช่องจำนวน. Resource-only B เพิ่มชื่อสมมติ «สองพัน» ให้ PARTIAL 0/1 → 1/1 ใน MOVE ขณะที่ POSSESS 2,000 เล่มคงเดิม. ชื่อ OOV อื่นยังพึ่งหลักฐาน UNKNOWN ในช่องที่รองรับ. |
| Literal / pragmatic และ particle / lexical sense | «หนังสือดีจ้า» ได้ ATTRIBUTE, «ดีนะ» ถามหัวข้อ, «สวสดีค้าบ» ทักทาย, «รองเท้าคับ» ยัง UNSUPPORTED. «แกเป็นใคร» คงทั้ง ADDRESSEE และ THIRD_PARTY แล้วถามตัวอ้าง. |
| Classifier / ordinary noun และ grammatical marker / content word | «ขวด» เป็นลักษณนามใน count slot และคง NOUN ใน lexical evidence. «ไป» หลังกรรมจำนวนให้ QUANTIFIED_PROGRESS ส่วน MOVE ใช้บทบาทจุดหมาย. «ของ» มีหลักฐานใน possession chain และ grammar ไม่ใช้พิกัดนั้นยืนยัน owner fact. |
| Resource-only cardinal and complement | เปลี่ยนเฉพาะ resource บน Python ที่ตรึงไว้. Alias ของ scale กับ IS_A ของเครื่องดื่มให้ 0/3 → 3/3 และลักษณนามไม่เข้ากันยังถูกปฏิเสธ. Synthetic notebook subtype ให้ READ 0/1 → 1/1 มี IS_A และคำตอบคงผู้ครอบครอง. WRITE control คงผลเดิม. |
| Metamorphic, scope and publication | รูปเลขอารบิก เลขไทย และคำอ่านในช่วงที่เทียบได้มี semantic quantity ตรงกัน 4/4. Quote และ hypothetical controls ไม่มี asserted frame ที่ยกระดับ scope. PARTIAL ที่มี question clause อิสระตอบถึง capability ได้. Pending clarification «ทำอะไรได้ → ถามคุณครับ» ใช้คำถามที่เผยแพร่จริง. |
| Memory and reasoning | READ ก่อน SET ให้ UNKNOWN. SET 0 อ่านได้ 0. CORRECT 5 ผ่านเมื่อหน่วยตรง. คำบอกเล่า คำอ่านจำนวนในคำสั่ง SET ผู้ครอบครองอื่น และ TOPONYM ไม่เขียน fact. CORRECT หน่วยผิดตรวจได้เป็นคำขอและคืน NO_CHANGE. SIMULATE ผิด entity/หน่วยให้ UNKNOWN. SIMULATE หัก 3 จาก 5 ตอบ 2 และ READ ยังได้ 5. เส้นทางบอกชื่อและถามชื่อทำงานแยกจาก quantity store. |

LEXICAL_ONLY และ association ที่ไม่มี proof จบที่ diagnostics. UNIT «กิโลกรัม» มีหลักฐานรูปคำ แต่ `counted_part` ต้องการ CLASSIFIER ที่ใช้ได้ จึงไม่มี Frame สำหรับหน่วยวัดทั่วไป. ชื่อที่มี TOPONYM สร้าง constituent ได้แต่ยังขาดหลักฐานยืนยันจุดหมายของเหตุการณ์. ความหมายส่วนย่อยและความไม่แน่นอนถูกส่งต่อเมื่อช่อง argument, ขอบ clause และ scope รองรับ. Ellipsis ทั่วไป การผูกผู้ครอบครองข้ามหัวข้อ และการรวม modifier หลายตำแหน่งยังมีหลักฐานไม่พอ.

## ผลตาม frozen oracle

- **Counts RED.** `./.venv/bin/python -B -m unittest -q tests.test_thai_pilot_r30` รอบแรก 8 methods, Exit 1, 9 failures และ 4 errors จาก fixture ที่เรียก loader ผิดและ unpack frame ก่อนตรวจ. หลังแก้ fixture ให้ใช้ project snapshot พร้อมตรวจจำนวน frames ได้ RED ที่ตรึงก่อนแก้ Runtime 8 methods, Exit 1, 15 failures, 0 errors, 1.420 s. Counts + R29 ครั้งแรกหลังแก้ผ่าน 16/16, Exit 0, 1.440 s.
- **Integration RED.** `./.venv/bin/python -B -m unittest -q tests.test_thai_pilot_r30_integration` รอบแรก 6 methods, Exit 1, 10 failures, 1.378 s. หนึ่ง assertion สับสน parsed correction กับผลเขียนจริง. บันทึก amendment แล้วตรวจซ้ำก่อนแก้ Planner ได้ 9 failures, 0 errors, 1.399 s. หลังแก้ READ และ Planner ผ่าน 6/6, Exit 0, 1.394 s.
- **Scale/name interaction.** ทดสอบบน Runtime ที่เพิ่ม scale แล้ว ตรึง 2 กรณี replay และ 1 synthetic transfer. Integration 8 methods ได้ Exit 1, 3 failures, 0 errors, 1.381 s. หลังแก้ `./.venv/bin/python -B -m unittest -q tests.test_thai_pilot_r30_integration tests.test_thai_pilot_r30 tests.test_thai_pilot_r30_graph tests.test_thai_pilot_r29` ผ่าน 29/29, Exit 0, 1.604 s. Oracle ย้อนหลัง R29 คงเดิม.
- **Fresh Agent exploratory.** รัน `./.venv/bin/python -B -` อ่านข้อความจาก oracle ในสัญญาแล้วเรียก `analyze()` ภายใต้ Python และ snapshot ที่ตรึง (Exit 0). ตรงเกณฑ์ **16/16** ประกอบด้วย complete semantic success 8, safe partial success 3, correct clarification 2, appropriate abstention 1, expected unsupported 2, unexpected failure 0 และ false interpretation 0. Generic fallback พบ 2/2 ใน expected unsupported. Quote 1 กรณีคง scope ใน Frame และใช้ scoped acknowledgement. Accepted spelling edit 0/16. ผลนี้วัดเฉพาะตัวอย่างสาธารณะที่ Agent สร้าง. Human Evaluation และ Owner-held-out ยัง **Unverified**. [Oracle](../docs/thai-pilot-r30-contract.md#fresh-agent-exploratory-oracle-after-runtime-freeze)

## Performance และ Computational bounds

macOS 27.2.1 arm64 โดยใช้ venv Python 3.14.8. `./.venv/bin/python -B -` ใช้ `perf_counter_ns` วัด 40 warm calls ต่อข้อความและ nearest-rank p95. Traced peak วัดหนึ่ง batch และ RSS เป็น high-water mark ของ process. Candidate/attempt เป็นผลรวมหนึ่ง batch. วิเคราะห์ซ้ำ 4 ครั้งต่อข้อความเท่ากันทุกฟิลด์ที่เปรียบเทียบในทั้งสองรอบ. Exit 0 ทั้งสองรอบ.

| ชุดข้อความ | p50 / p95 ms R29 → R30 | Traced peak bytes | RSS bytes | Candidates / attempts |
| --- | --- | --- | --- | --- |
| Existing 6 | 0.479 / 1.631 → 0.486 / 1.631 | 26,214 → 26,167 | 103,809,024 → 104,071,168 | 6 / 82 → 6 / 82 |
| Interaction 8 | 1.284 / 4.757 → 0.960 / 4.723 | 76,774 → 78,008 | 103,940,096 → 104,169,472 | 2 / 186 → 6 / 173 |

Existing ใช้ «สวสดี», «ทำอะไรได้», «ผมไปห้างมาสนุกมาก», «ฉันมีสมุดใหม่ 2 เล่ม», «ผมอ่านหนังสือของเขา», «ฉันไปบ้านเก่ามาเหนื่อยมาก». Interaction ใช้ «ผมดื่มน้ำไปร้อยยี่สิบเอ็ดขวด», «ผมมีขนมหนึ่งร้อยเอ็ดชิ้น», «เขาได้รถยนต์มาสองแสนสามหมื่นสี่พันคัน», «ฉันมีสมุดหนึ่งล้านล้านเล่ม», «ผมไปสองแควมาเหนื่อยมาก», «หนังสือดีจ้า», «เขาพูดว่า“เขาได้รถยนต์มาสองแสนคัน”» และ «วันนี้ฉันไปบ้านใหม่ของเพื่อนของคุณมาเหนื่อยมาก». สี่กรณีจำนวนได้ frame เพิ่มและกรณีวลีซ้อนยังหมดงบทั้งคู่. ผลเวลาเป็นตัวอย่างบนเครื่องนี้ ภาระเครื่องระหว่างการวัดต่างกัน จึงยังใช้ยืนยัน speedup ทั่วไปไม่ได้.

ทดสอบ exhaustion ของ input, edges, paths, graph และ decimal conversion อย่างละหนึ่งกรณี ได้ ABSTAIN โดยไม่มี frame/candidate **5/5** (Exit 0). เมื่อเพิ่ม `max_chars` เพื่อทดสอบขอบการ serialize เท่านั้น ผลคำอ่าน 4,297 หลักยังส่งออกได้ ส่วน 4,303 หลักให้ ABSTAIN. การตรวจค่าใหญ่ใน Runtime ยึดขีดจำกัดการแปลงจริงของ interpreter และงบเดิม.

## Verification และสถานะก่อนส่ง Owner

| การตรวจ | คำสั่งและผล |
| --- | --- |
| Regression และ Pilot | `./.venv/bin/python -B -` ทำ guarded unittest discovery ตัดเฉพาะ `tests.test_development_runner` 12 methods. Audit hook บล็อกการเข้าถึง metadata และ process launches นอก CLI Python ที่ตรวจแล้ว. **519/519** รวม Pilot **197/197**, Fail 0 / Error 0 / Skip 0, Exit 0, 9.095 s. Full Suite inventory **531 methods**. |
| Live | `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` **4/4**, Exit 0, 1.777 s. |
| CLI Pilot | `./.venv/bin/python -B -m experiments.thai_pilot` และคำสั่งเดียวกันพร้อม `--multi-turn` ผ่าน pipe และตรวจ debug, trace และ JSON, Exit 0 ทั้งคู่. ทดสอบ natural 201, SET 201, SIMULATE 198, READ 201, reset คืน unknown และ published capability clarification. |
| Environment และ Production | `./.venv/bin/python -B -m pip check` Exit 0. Python import check พร้อม Pilot blocker ผ่าน GREETING และ LEGACY, Exit 0. Production fingerprint ตรง H-117. |
| Protected artifacts และ Feedback | SHA-256 เทียบ `scripts.development_runner._PINNED` ผ่าน **6/6**, Exit 0. Ajv 8.20.0 Draft 2020-12 compile **3/3**, รับ synthetic valid 4/4 และปฏิเสธ invalid 3/3, Exit 0. มี strictTypes warning เดิมจาก v2. |
| Documentation Consistency | Markdown links/anchors **413/413** ใน README, DESIGN, รายงาน R27/R29/R30 และสัญญา R30. สัญญา Graph ผ่านอีก **2/2**. ตรวจช่องว่างท้ายบรรทัดและ newline ท้ายไฟล์. README Python blocks **4/4**, Bash syntax **8/8** และ AST ของ Pilot/R30 tests **37/37**, Exit 0. `./.venv/bin/python -B -m experiments.thai_pilot.noun_graph_import` Exit 0, 82,115 nodes, 213,228 pointers และ 57,043 aligned nouns. |
| Architecture Diagram Review | Mermaid 11.12.0 parse **27/27** รวมไฟล์ R27 ที่ Root โดยใช้ `node --input-type=module` กับ plain-label DOM adapter, Exit 0. เทียบชื่อ ขอบเขต และทิศทางลูกศรกับ analyzer, graph reparse, post-plan sufficiency และ publication receipt. ป้าย Standalone และ Opt-in ใช้ตามการเรียกจริง. |
| Source Integrity และ Full Suite | Owner ดำเนินการตาม candidate worktree gate. ผล Full Suite ล่าสุดที่ยืนยันจาก Owner คือ R16 **FAILED** 9 failures / 2 errors. Remote CI, Commit, Push และ Merge ยังไม่มีหลักฐานรอบนี้. |

**Freeze.** Pilot เริ่มรอบ `e26700734422f823fb559b920a504b0ef0f2005327c84b79b97558c9cfc8adee` ต่างจาก fingerprint ที่ H-117 รายงาน สาเหตุยัง **Unverified**. Matched baseline ใช้ไฟล์ที่พบจริงเมื่อเริ่มงานและ Regression 498/498 รวม Pilot 176/176 (Exit 0, 9.208 s). Pilot R30 `b72cd421e9bdfbfc379c4be59c178b750f5a1abe050e0656bec4b960846d186e`. Python-only R30 `0673ac5be06d110b814f39f6a00af95c65b63bb6210882cc7c91726838649e66`. Resource R30 `9a1c824ef9410d37eee1d932b6dd18f13b0831c943c9e2119447225eb07e0444`. Production `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`. Evaluator ใช้ wire protocols 2/3 และรวม resource R30 ใน fingerprint.

**Inventory.** Pilot `__init__.py`, `evaluate.py`, `grammar.py`, `knowledge_r17.py`, `noun_inference.py`, `phrases.py`, `planner.py` และ project-authored `semantic_r30.jsonl`. เพิ่ม 21 test methods ในสาม modules และสัญญา R30 สองไฟล์. อัปเดต README, Foundation Gap Register เดิม, DESIGN H-118 และแก้พาธลิงก์ของ R27.

**ข้อจำกัดการตรวจ.** macOS arm64 / Python 3.14.8 ตรวจจริง. Linux, Windows, Clean Clone โดย Owner, GitHub rendering, Remote CI, Merge, Human Evaluation และ Owner-held-out เป็น `NOT_TESTED` รอบนี้. ขั้นสำรวจไฟล์ครั้งหนึ่งใช้ตัวเลือก `ls` ที่ macOS ตีความพาธ metadata เป็นเป้าหมายและคืนเฉพาะรายชื่อไฟล์ภายใน. ไม่มีการเปิดไฟล์เหล่านั้นหรือใช้ผลจัดทำหลักฐาน. การตรวจ suite ใช้ guard ตามตาราง.
