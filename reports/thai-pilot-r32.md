# TASK-022-R32 · Semantic evidence preservation and generalization

**Experimental Pilot** แบบ Standalone และ opt-in Session. ใช้ Branch และ Working Tree ที่ Owner ยืนยันล่าสุดใน R31 เป็นฐาน. TASK-022 ยัง unchecked และ TASK-012 Manual Review ยัง Pending 32/32. [Dependency map และ frozen oracle](../docs/thai-pilot-r32-contract.md) · [Gap Register](thai-pilot-r29.md#foundation-gap-register)

## Root causes

- **COMPOSITION_FAILURE** ใน `grammar._sequence` ขอบจุดเดิมรับเพียง PARTIAL_ARGUMENT ประกบ clause ที่ปิดแล้ว. ผล «ผมไปร้านกาแฟมาเหนื่อยมาก» มี a scoped FEEL และ unresolved DESTINATION อยู่แล้ว แต่เมื่อต่อคำถามอิสระที่เป็น QUESTIONED มันตกจาก branch เดิมทั้งสอง. ตอนนี้เมื่อมีจุดเดียวและ fragment ที่ผ่าน Grammar อยู่แล้ว จะเก็บ PARTIAL_AFFECT คู่กับ clause อิสระ. เมื่อทั้งสองด้านเป็น PARTIAL_ARGUMENT ที่มี reference ของตัวเอง จะเก็บทั้งสองช่องพร้อมขอบและ qualifier ที่ระบุ dependency ยังไม่ทราบ.
- **EVIDENCE_LOSS** ใน `sufficiency.independent_clause` เดิมกำหนดให้กรอบทั้งหมดเป็นของ focus. R32 ตรวจ Act span แยกทั้งสองด้าน. อนุญาตเฉพาะ period evidence และ lexical tail ที่มีหลักฐานชนิด PARTICLE/POLAR/PUNCTUATION ในขอบที่ตรง. ให้กรอบ FEEL ของ fragment อยู่ UNRESOLVED และงดตอบจากกรอบนั้น. ทุกทางอ่านที่เลือกยังต้องเห็นตรงกันเพื่อให้ Planner ใช้ focus ได้.
- **RESPONSE PLANNING** สำหรับสอง argument gaps เลือกบทบาทที่มีหลักฐานในช่องแรกเพื่อถามชี้แจง. คำตอบของ clause ปิดใช้ `plan/_reported_clause` และ Realizer เดิมจาก R31. กรณีต่าง actor ได้ AMBIGUOUS. `_participant_only_ambiguity` ตรวจเฉพาะ independent focus เมื่อมี frame อื่นที่ยังไม่ปิด แล้วใช้ CLARIFY_REFERENT.

## Evidence trace

| ขั้น | พฤติกรรมที่ตรวจและเหตุผลที่ปฏิเสธ |
| --- | --- |
| RAW → Orthography → lattice | «ผมไปร้านกาแฟมาเหนื่อยมาก. คุณทำอะไรได้» เก็บ aligned RAW/NFC และ lexical path. DESTINATION spans [4,7), [7,8), [8,12) เก็บส่วน UNKNOWN และ «กาแฟ». จุด [24,25) เป็น boundary ที่เห็นจริง. ไม่มี accepted spelling edit. |
| Phrase → Clause → Frames | EXACT 72/0 → COMPOSITION 48/1. PARTIAL_AFFECT [14,24) มี FEEL/HIGH/UNRESOLVED, actor/time ว่าง. REQUEST_INFO [26,38) มี CAPABILITY/DIRECT/ADDRESSEE. Relation เป็น DISCOURSE_BOUNDARY/INDEPENDENT. ต้นฉบับ «ผม» ยังเป็น lexical evidence แต่ไม่ถูกถ่ายมาเป็นผู้รู้สึก. ORTHOGRAPHY 0/0 และ GRAPH 29/0. |
| Candidate → Context/Reasoning | Selected result PARTIAL และ gap [0,14) ยังอยู่. ไม่มี antecedent หรือ fact ที่ถูกเสนอ. `independent_focus` เลือกเฉพาะ REQUEST_INFO; เมื่อคู่ควบคุม «แกเป็นใคร» ได้ 2 candidates ที่ actor ต่างกัน ตัวเลือกทั้งคู่คงอยู่และ status เป็น AMBIGUOUS. ถ้าเกิน budget ได้ ABSTAIN โดยไม่มี selected frame. |
| Planner → Realization | PARTIAL/OPTIONAL ให้ CAPABILITY_LIMIT จาก clause ปิด. Modal contrast «เมื่อวานเขาคงเหนื่อยมาก» ส่ง «อาจ» พร้อมเวลาและระดับ แม้ข้างอื่นยัง scoped. «ฉันมีสมุดใหม่ของพี่สองเล่ม» เก็บ 2 เล่มและ «ของพี่» ในข้อความ โดย owner และ quantity ของวลีนั้นไม่ย้ายไปยัง fragment. |
| Publication | `step` ส่งจริงผ่าน sink ข้อความตรงกับ plan และเป็น PUBLISHED. ไม่มี proposal เขียนและ store identity คงเดิม. การทดสอบ SET ต่อด้วย short write ให้ PUBLICATION_UNCONFIRMED และ store เดิม. |
| สอง fragment | «ผมไปร้อยเอ็ดมา. ฉันไปห้างมา» มี PARTIAL_ARGUMENT [0,15) และ [16,27), reference สองตำแหน่งและไม่มี frame. EXACT 32/0 → COMPOSITION 24/1. ถามจุดหมายช่วงแรก. ไม่ยืนยันว่าชื่อทั้งสองหมายถึงสถานที่เดียวกันหรือเชื่อม actor. |

ขอบเขตการใช้คลังความรู้ยังแยกเป็นการรู้จักรูปคำ, grounded sense, role license, partial construction และ answer sufficiency. `orthography.view` → `build_lattice` ใช้ project sense ที่ผ่าน validation. PyThaiNLP recognition และ Thai WordNet association ใช้เป็น diagnostic; exact Princeton proof และ IS_A เข้า Grammar ได้เมื่อ role/class รองรับ. `ClauseCache` ยังใช้ภายใน turn; A → B → A ให้ผลจาก A เท่ากัน. B เพิ่ม subtype เครื่องดื่มในหน่วยความจำเท่านั้น. ใน POSSESS และ DRINK ใช้ count/class proof ส่งจำนวนถึงคำตอบแม้ด้านตรงข้ามเป็น unresolved FEEL. [ชุดตรวจ R32](../tests/test_thai_pilot_r32.py)

## Verification

| ชุด | ผลตรวจจริง |
| --- | --- |
| RED / GREEN | `./.venv/bin/python -B -m unittest -q tests.test_thai_pilot_r32` RED 7 methods, **15 failed assertions**, 0 errors/skips, Exit 1, 0.750 s. ระหว่างรวม Runtime พบกรอบที่มีจุดและ particle tail อยู่นอก Act span. Guarded suite พบ frozen R27 1 failure ที่ «คับ» (Exit 1). คง Expected เดิมแล้วตรวจซ้ำ R27 + R32 **15/15** Exit 0. ต่อมาทดสอบ Planner พบ RED 1 failure จาก CLARIFY_PHRASE แทน CLARIFY_REFERENT. หลังแก้ทดสอบร่วม R21/R27/R32 **21/21**, Exit 0, 0.837 s. |
| R32 Development/controlled evaluation | **7/7 methods, 16/16 subtests**. Closed focus 6/6 ข้าม 3 families × 2 ลำดับ. 2/2 dual fragments. Spacing/elongation 2/2, boundary/scope controls 4/4, actor ambiguity และ budget exhaustion อย่างละ 1/1. Independent Planner fixture ใช้ source คนละความหมายกับ typed frames. |
| Resource-only | **0/2 → 2/2** POSSESS/DRINK. Wrong classifier + quote 4/4 ไม่ได้ projected response. ตาม trace ORTHOGRAPHY เกินงบ default 2/2 จึงทดสอบทั้งสอง snapshots ด้วย max_paths=1024 และ max_spelling_steps=65536 เท่ากัน. รักษา default ABSTAIN ใน oracle. |
| Guarded regression | `./.venv/bin/python -B -` โหลด `test_*.py` เว้น Development Runner และบล็อก metadata/access กับ process launches นอก CLI Python ตามวิธี R31. **534/534 methods และ 2,560/2,560 subtests**. Pilot **212 methods / 649 subtests**. Non-Pilot **322 methods / 1,911 subtests**. Exit 0, 4.389 s, Fail/Error/Skip 0. R31 baseline 527 methods / 2,544 subtests. |
| Production and integrity | `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` **4/4**, Exit 0, 0.763 s. Protected SHA-256 ตรง `scripts.development_runner._PINNED` **6/6**, Exit 0. Full Suite inventory **546 methods** มี 12 รอ Owner. ผล Full Suite ล่าสุดของ Owner ยัง R16 **FAILED 9 failures / 2 errors**. |
| Documentation gate | `node --input-type=module` ตรวจ links/anchors **418/418**, whitespace **5/5** และ Mermaid 11.12.0 parse **6/6**, Exit 0. ตรวจชื่อ ขอบ และลูกศรใน README/DESIGN เทียบกับ Runtime. `./.venv/bin/python -B -` รัน README Python **4/4**, Bash syntax **8/8** และ Pilot CLI สองโหมด **2/2**, Exit 0. |

Fresh Agent exploratory ตาม oracle ที่ตรึง **8/8**. กรณี 1–3 เป็น safe partial ที่คำตอบคง negation/time, time/affect และ quantity/ownership ตามลำดับ. กรณี 4 เก็บ 2 references และถามชี้แจง. กรณี 5–7 expected unsupported และ generic fallback. กรณี 8 appropriate abstention. Unexpected failure และ false interpretation **0/8** ในชุดนี้. Human Naturalness และ sealed held-out เป็น **Not Tested**. [ตัวอย่างและตัวหาร](../docs/thai-pilot-r32-contract.md#fresh-exploratory-oracle-หลังตรึง-runtime)

## Performance

วัดบน macOS 27.2.1 arm64 / Python 3.14.8 ใช้ 40 warm calls ต่อ input, nearest-rank p95, traced peak ของหนึ่ง batch และ high-water RSS. ชุด Existing 6 และ Interaction 8 จาก R30/R31 เดิม. `./.venv/bin/python -B -` Exit 0 ทั้งสองรอบ. Determinism ตรง 4/4 ต่อ prompt ทั้งก่อนและหลัง. Warm snapshot คืน instance เดิม. Cold import + load วัดครั้งเดียว 161.55 → 166.66 ms. สภาพโหลดของเครื่องต่างกันระหว่างการวัด. [Workload](thai-pilot-r30.md#performance-และ-computational-bounds)

| Workload | p50 / p95 ms R31 → R32 | Traced bytes | RSS bytes | Candidates / attempts |
| --- | --- | --- | --- | --- |
| Existing 6 | 0.236 / 0.832 → 0.257 / 0.864 | 83,515 → 83,515 | 102,973,440 → 103,251,968 | 6 / 82 ทั้งคู่ |
| Interaction 8 | 0.459 / 2.444 → 0.511 / 2.460 | 206,448 → 206,495 | 103,137,280 → 103,448,576 | 6 / 173 ทั้งคู่ |

Pilot `thai-pilot.r32.1` fingerprint `01c369ed40d631945ab287c0cb2bb57591c76e423ea8f2804620fed494ff7723`. Production ตรง R31 `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`. เปลี่ยนเฉพาะ Pilot version, `grammar.py`, `sufficiency.py` และ `planner.py` พร้อม test และเอกสาร R32.

## Remaining gaps

- **ขอบไม่ explicit และ affect OOV** «ผมไปร้อยเอ็ดมา เมื่อวานเขาเศร้ามาก» ขาดทั้งขอบที่มี license และ grounded sense ของ «เศร้า» ตาม R31. ต้องประเมินแยกสองต้นเหตุ.
- **Temporal fragment** «ผมไปร้านกาแฟมาแล้วเหนื่อยมาก» ยังไม่ประกอบ. «แล้ว» มีทางอ่าน LINK/TEMPORAL และ `_argument_fragment` ใน local clause retry ใช้เงื่อนไข explicit period. การอนุมาน temporal relation ต้องทดสอบ scope/attachment แยก.
- **Ownership clause ยังไม่ปิด** «ผมมีหนังสือใหม่ 2 เล่ม» เดี่ยว SUPPORTED แต่ «จำไม่ได้ว่าเล่มไหนเป็นของใคร» เดี่ยว UNSUPPORTED. `_sequence` ไม่สร้าง relation เมื่อด้านขวาไม่มี typed clause. ไม่ยืนยันเจ้าของจากประโยคนี้.
- **ข้อเสนอถัดไป** ใช้ขอบ temporal ที่มี cue กับ retrospective fragments เป็นชุดทดสอบแยกก่อนพิจารณาขยาย construction. ประเมิน ownership และ affect resource ภายใต้สัญญาแยก. Human Evaluation, Linux, Windows, Owner clean clone, GitHub rendering, Remote CI และ Merge ยังไม่มีผล R32.
