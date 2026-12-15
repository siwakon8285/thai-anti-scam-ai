# TASK-022-R33 · Deep Thai foundation verification

ผลตรวจแบบอ่านอย่างเดียวบน snapshot ที่ Owner ให้ทำงานต่อจาก R32. Pilot `thai-pilot.r32.1` fingerprint `01c369ed40d631945ab287c0cb2bb57591c76e423ea8f2804620fed494ff7723`. Production `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`. ทั้งคู่ตรงกับ R32. TASK-022 ยัง unchecked และ TASK-012 Manual Review Pending 32/32.

## ข้อสรุปสำหรับ Owner

เส้นทางที่มีหลักฐานครบสามารถนำ JSONL, lexical senses, phrase roles และ relation proofs ไปถึงคำตอบจริงได้. Exact/JSONL-backed clauses ให้ผล PARTIAL ที่ตอบได้ในขอบจุดเดียวของ R32. ความสามารถนี้ถ่ายทอดข้ามคำถาม รายงานอารมณ์ และจำนวนพร้อมผู้ครอบครองตามกรณีที่ตรวจ. พบข้อจำกัดข้าม subsystem ที่สำคัญที่สุดเมื่อ clause ปิดอาศัย graph proof: Grammar สร้างกรอบพร้อมหลักฐานได้แล้ว แต่ทางรับผลของ graph reparse ทิ้งทั้ง candidate เพราะอีก clause ยังไม่สมบูรณ์. ภายใต้งบ default บางกรณียังหยุดก่อนถึงจุดนั้น.

ควรตรวจสัญญาการรับ **graph-backed partial candidates** ก่อนเสนอเพิ่มคลังหรือรูปประโยค. รองลงมาคือการส่ง actor/time/degree และ proposition ที่ถามเข้า Planner ของ comparison, contrast และ nominal confirmation. การงดสรุปเมื่อหมดงบ การเก็บตัวอ้างที่แข่งขันกัน และการปฏิเสธ classifier ที่ไม่เข้ากันทำงานตามสัญญาที่ตรวจ. [ทะเบียนปัญหา](#root-cause-register)

## Architecture จากซอร์สจริง

```mermaid
flowchart LR
    subgraph Prod["Production Terminal · เส้นทางที่ใช้จริง"]
        T["run_chat · รับข้อความ"] --> C["Conversation prepare · ตรวจ input และ TurnKey"]
        C --> N["Name Memory · ตรวจสิทธิ์ชื่อ"]
        C --> L["Legacy or contextual route · Engine หรือ Analyzer/Planner ใน thai_ai"]
        N --> PA["Accept Turn · ยืนยัน snapshot และออก ticket"]
        L --> PA
        PA --> PS["Production sink · write และ flush"]
        PS --> PD["Publication · ใช้คำถามที่ส่งสำเร็จในบริบท"]
    end
    subgraph Pilot["Experimental Thai Pilot · Standalone และ opt-in"]
        R["RAW/NFC · clusters และพิกัด"] --> K["Lattice · ทางแบ่งและ sense"]
        J["Validated JSONL · grounded bindings, valency และ class"] --> K
        K --> G["Grammar · phrase, frame, act และ relation"]
        O["Recognition and OMW · รูปคำและ associations"] -.-> I["Inspection · หลักฐานตรวจสอบ"]
        X["Exact WordNet/Princeton proof · role และ anchor"] --> Y["Graph reparse · คัดผลที่มี proof"]
        G -->|ยังไม่มีทางอ่านครบ| Y
        G --> A["Arbitration · เลือกหรือเก็บทางอ่านที่แข่งขัน"]
        Y -->|ผลที่ไม่มี unknown| A
        Y -.->|partial proof ยังไม่เชื่อม| I
        A --> S["Sufficiency and Planner · ใช้ clause ที่ปิดได้"]
        S --> Z["Realization · ถ้อยคำจาก typed evidence"]
        Z --> D["Standalone output · แสดงคำตอบ"]
        Z --> M["Opt-in adapter · ตรวจคำสั่งและ published context"]
        M --> PT["Shared ticket API · ตรวจ write และ flush"]
        PT -->|receipt ยืนยันและได้รับอนุญาต| ST["Structured Memory · commit fact"]
        PT --> I
    end
    C -.->|แชร์ API ใน opt-in เท่านั้น| M
```

Production ใช้ `thai_ai.conversation.prepare_turn` → `accept_turn` → `deliver_reply`. Standalone Production API เรียก Engine หรือ Analyzer/Planner แยกได้. Opt-in Pilot เรียก `prepare_turn` เพื่อให้ Name route มี precedence แล้วใช้ `experimental_context.step` เลือก Pilot plan/บริบท/คำสั่ง Memory สำหรับ content ที่เหลือ. Pilot store คนละส่วนกับ Name state. การบันทึก NameFact เกิดที่ accept ตาม Production contract และอาจคงอยู่แม้ delivery ไม่สมบูรณ์. Structured Memory ของ Pilot จึงมีเกณฑ์ receipt แยก. [Production contract](../docs/v0.1-context-adapter-r2-contract.md) · [Pilot contract](../docs/thai-pilot-r22-contract.md)

## ตรวจจากซอร์ส · 18 subsystems

คอลัมน์ Input → Output บอกหน้าที่และผู้รับต่อ. คอลัมน์หลักฐานระบุ dependency, การคัด candidate และกรณีตรวจ. ข้อจำกัดและผลกระทบอยู่คอลัมน์สุดท้าย. รหัสกรณีอ้างตารางข้างล่าง ชื่อ Rxx คือกลุ่ม `tests/test_thai_pilot_rXX.py` เว้นมีชื่อไฟล์ระบุ.

| Subsystem / จุดตรวจ | Responsibility, Input → Output | Dependencies, หลักฐานและชุดตรวจ | Failure, ข้อจำกัด และความเสี่ยง downstream |
| --- | --- | --- | --- |
| 1 Unicode / `orthography.view, TextView.span` | ข้อความ → RAW/NFC, cluster spans, mapping เพื่อ lattice และ diagnostics | Unicode NFC และ decompose alignment. R12 ทดสอบ provenance/aliases; Trace L1 ยืนยันพิกัดตรง | เก็บ EXACT/COVERING/UNAVAILABLE ตาม mapping. NFC อย่างเดียวไม่แก้เครื่องหมายผิด. span ผิดจะกระทบ spelling และการตรวจขอบ |
| 2 Thai clusters / `orthography._clusters` | NFC → ช่วง base/mark สำหรับ lexical starts และ edits | `_class/_thai_base`; R19 และ R23 ตรวจพิกัดของ spelling/เครื่องหมายลอย | cluster เป็นหน่วยอักขระ. คำที่ไม่ลงขอบจะไม่เป็น edge; ช่วงพิมพ์ผิดบางรูปยังต้อง recovery |
| 3 Lattice / `lexicon.build_lattice, paths` | TextView + knowledge → lexical edges, exported observations และ paths | `KnowledgeBase.matches`, `_protect`, repetition และ lexical alternatives. R30 toponym contrast, C1/C2 | OPAQUE ป้องกันชื่อ/รหัส. UNKNOWN สร้างเมื่อไม่มี semantic edge. งบ paths/edges เกินให้ ABSTAIN; ขอบที่มีคำใหม่อาจกำจัด UNKNOWN ที่เคยช่วย partial |
| 4 Vocabulary / `knowledge.read_resource/_bindings/_semantic_indexes`, `vocabulary.inspect_vocabulary` | JSONL และ manifested word list → immutable indexes, relation/valency และ diagnostic recognition | ตรวจ schema, sense references, class inheritance และ hash; R12 ตรวจ snapshot และ aliases, R32 A/B ตรวจผลต่อ frame/response | Recognized-only «เศร้า/เดิน» ไม่มี semantic edge. UNIT lexical-only ไม่ทำหน้าที่ classifier. การผสมระดับหลักฐานจะเสี่ยงเดาความหมายจากรูปคำ |
| 5 Semantic graph / `semantics.inspect_associations`, `noun_inference.infer_edges`, `_graph_readings` | Thai OMW lemmas + Princeton noun taxonomy + anchor → observations หรือ NounProof และ reparsed candidates | ตรวจ exact lemma, head/role/class และ scope. R16 graph ablation, R30 graph precedence, G1 graph-backed count | ค้นหลังยังไม่มี full reading. ใช้หนึ่ง inferred edge ต่อ path และตัด reading ที่มี unknown. G1 แสดง downstream sufficiency ไม่เห็น proof ที่ Grammar ใช้ได้แล้ว |
| 6 Spelling / `spelling.Repairs`, `_recover` | เส้นทางที่ยังไม่ครบ + snapshot → edited paths, qualified proposals และ complete readings | Protected opaque/lexical-only/recognized role spans. R15/R20 ตรวจ accepted edit และ false correction; M1–M3 | ยืนยันเมื่อหลักฐานของทางอ่านรองรับ. เกินงบหรือไม่มี parse ไม่รับ edit. Recovery ปัจจุบันไม่ส่ง partial repaired candidate |
| 7 Predicate roles / `grammar.parse/_event/_nominal/_interaction` | lexical path + context cue → Candidate ที่มี typed roles และ operator | Lexical classes, complements, license และ NounProof. R19 operator tests, R28 beneficiary, K1/K2 | Sense ของคำนามที่มีอยู่ไม่อนุญาต verb/theme ทุกคู่. Grammar จำกัด sequence ที่รองรับ; บาง cue ถูกอ่านแต่ยังไม่สร้าง semantic role |
| 8 Phrases / `phrases.nominal_modifiers/quantity_part/unresolved_nominal` | Typed slots → phrase tree, modifier, classifier proof หรือ unresolved constituent | Grounded heads, compatible class หรือ lexical license. R26 nested possessors, R30 grouped cardinal; C5/C17 | Attachment หลายรูปและ measurement ยังจำกัด. การคง quantity ไม่ให้สิทธิ์เขียน owner fact |
| 9 Multi-frame composition / `_sequence/_combine/_implicit_elaboration` | Clause candidates + cue → frames, relations, acts พร้อม reindex | Part-local parsing, explicit links, per-turn cache. R24 clause scope, R32 independent/dual partial, U2–U4 | ถ้า side ไม่ให้ candidate การ combine อาจสูญทั้งผล. ไม่มี semantic relation จาก whitespace อย่างเดียว; scope ผูกผิดจะกระทบ Planner โดยตรง |
| 10 Evidence and arbitration / `_semantic_key/_valid_candidate/_shared_partial` | Candidates → selected indices, common frames หรือ competing outcomes | Span guards, unknown-width rank, compare semantic fields. R26 competing constituents, R32 actor ambiguity C16 | Dedup คง path ตัวแทนระหว่างทางอ่านที่ semantic key เท่ากัน. ทางเลือกที่ต่าง actor ยังอยู่; budget exhaustion ยกเลิก selected result |
| 11 Partial / `_unresolved_argument/_argument_fragment` | Retrospective cue + typed gap → reference และ scoped FEEL หรือ partial argument | Reuse nominal/affect licensing. C2/C3 และ R32 เก็บ references ของสองด้าน | Contract scope ยังไม่ปิดเมื่อมีแต่ fragment. U1/U3/U6 ไม่มี whole candidate แม้บาง spans/clauses มีหลักฐาน |
| 12 Re-analysis / `_analyze`, `ClauseCache` | Lattice + budgets → stages, attempts, alternate analyses | EXACT → attachment/composition → orthography → graph ตาม guards. R27 cache/budget และ G1 | Cache ภายใน turn. การหมดงบระหว่าง graph หรือ spelling ตัดผลทั้ง turn ตาม contract จึงแยกจาก unsupported หลังค้นครบ |
| 13 Sufficiency / `independent_clause/independent_focus/assess` | Selected candidates + spans → reply-relevant closed Act/Frames และ status | R32 เปรียบเทียบขอบหลักฐานและทุก selected reading. C2/C16 ตรวจ agree/disagree | PARTIAL ที่มีคำตอบคง PARTIAL. Graph admission จำกัด input ที่มาถึง; `assess` ไม่ตรวจ semantic fidelity ของประโยคตอบ |
| 14 Pragmatics / `pragmatics.clause_markers/_pragmatic_clause` | Person/particle/scope edges → register, referents และ Acts | R21 ทดสอบ partial vocative, quoted profanity และ participant ambiguity. C16 | คำลงท้ายและคำหยาบไม่ให้สิทธิ์ผูกผู้ถูกกล่าวถึงเอง. สำนวน/ประชดยังไม่ยืนยัน |
| 15 Context / `conversation.project_context`, `_published_pending/_capability_answer` | Snapshot/TurnKey + published question → bounded ContextCue หรือ resolved Frame | R22 pending/foreign-key/isolation, P2/P3 | Scope อายุและ publication จำกัด binding. คำถามติด short write ไม่มี origin; การแก้คำถามใน Session มี provenance แยก |
| 16 Structured Memory / `memory_language.read`, `structured_memory.prepare/commit` | Explicit reading, owner/entity, store version และ receipt → outcome/state | R22/R30/R31 และ P4/P5; `conversation.accept_turn` ดูแล Name แยก | Scope ธรรมชาติและคำพูดไม่ได้เป็นสิทธิ์เขียน; short write/flush error คง structured store. Production Name ยืนยันที่ accept ตามสัญญา |
| 17 Reasoning / `_memory_response/_arithmetic` | Authorized stored amount + what-if command → simulation preview หรือ UNKNOWN | Entity/unit matching และ reducer; R28/R30/P5 | Unit mismatch, unknown และ stale state ถูกกัน. Simulation ให้ค่าชั่วคราวโดยคง fact เดิม |
| 18 Planner/Realizer/Publication / `plan/_compose`, `_reported_clause`, `deliver_reply` | Frames/acts/relations → Plan → selected final reply → sink/receipt | R31 direct timed report, R32 partial closed focus, I1–I5 และ P1–P6 | Comparison/contrast และ generic confirmation ยังเสียรายละเอียด. Adapter ที่เปลี่ยน plan โดยมีเหตุ trace ได้. Actual delivery ต้องตรวจ count, flush และ receipt แยกจากข้อความที่ตั้งใจส่ง |

## หน้าที่ภาษา · 17 รายการเดิม

| Function | สิ่งที่ตรวจได้จาก Runtime และข้อจำกัด |
| --- | --- |
| Person/reference | C16 เก็บ ADDRESSEE/THIRD_PARTY. การถอดคำเรียกไม่ทำให้ผูกเจ้าของหรือ actor ข้าม clause |
| Nouns/compounds | C2 เก็บ «กาแฟ» กับส่วน UNKNOWN; R30 ชื่อ «ร้อยเอ็ด» และเลขใช้คนละช่อง |
| Verbs/predicates | READ/DRINK ใช้ complement license; K2 แสดง grounded theme ที่ใช้กับ DRINK ไม่ได้ |
| Adjectives/modifiers | C17 คง «ใหม่» + «ของพี่» ใน phrase และคำตอบ; attachment ทั่วไปยังจำกัด |
| Degree/adverbs | M1–M3 คง HIGH; U6/C8 repetition ของ manner ยังไม่ประกอบแม้ «วิ่งช้า» ผ่าน |
| Numerals/quantities | C15/C17 คง 2,000 ตัว และ 2 เล่ม. R30 เทียบเลขไทย อารบิก และคำอ่าน |
| Classifiers/measurement | C15/K1 รับ classifier ที่ตรง role; K2 และ «กิโลกรัม» คงคนละประเภทหลักฐาน |
| Negation | K3/K4 แยก MODAL และ PREDICATE. U4 คง «ไม่อยาก» ไม่กลับ scope |
| Modality/aspect | I3 คง modal-negation ordering. การทำให้ PROGRESS ตกจาก negative frame ยังต้องศึกษาตาม S1 |
| Time | I1/C1/C17 แสดง time cue ที่มีจริง; C12 และ comparison C19 สูญ time จากข้อความตอบ |
| Interrogatives | C2 ตอบ capability; C12 มี intent และถามยืนยันแต่ข้อความตอบบอกข้อจำกัดแบบกว้าง |
| Requests/benefactive | R28 ใช้ recipient + theme slots; R27 แยก incomplete advice topic จากไม่มี answer knowledge |
| Particles/discourse | R27 «คับ» อยู่ใน frame tail ได้. R32 ตรวจหลักฐานคำลงท้ายโดยยังเก็บ focus. Literal «รองเท้าคับ» ไม่ถูกแก้เป็น greeting |
| Connectives/clauses | U4/C4 มี TEMPORAL จริง; C2 มีเพียง DISCOURSE_BOUNDARY และไม่มี cause/temporal inference |
| Possession/association | C5/C17 คงจำนวนและ possessive relation ที่วิเคราะห์ได้. U3 ไม่สรุป ownership ที่ไม่รู้ |
| Informal/register | R21/R23 คง quote, register, vocative. M2 ใช้ elongated degree จาก lexicon โดยไม่มี typo repair |
| Ellipsis | U4 actor ที่ละใน clause หลังคง None. C11 มี actor เมื่อระบุจริง. ไม่มี general context resolver สำหรับเติม actor/theme |

## Evidence lineage

**L1 · C2** «ผมไปร้านกาแฟมาเหนื่อยมาก. คุณทำอะไรได้» ใช้ทั้ง Standalone และ opt-in sink.

| Stage | Input evidence | Output evidence | Lost / changed evidence | Reason |
| --- | --- | --- | --- | --- |
| RAW/NFC → clusters | ข้อความสมมติ 38 code points | RAW=NFC. จุด [24,25). RAW/NFC spans ตรง | ไม่มีใน probe | NFC และ orthography mapping |
| Clusters → lexical path | ขอบอักษรและ snapshot | «ร้า» UNKNOWN [4,7), «น» UNKNOWN [7,8), «กาแฟ» NOUN [8,12), «เหนื่อย» AFFECT, «มาก» DEGREE, «คุณ» PERSON และ grammar cues ของ capability | ไม่มี accepted correction | UNKNOWN ไม่ยืนยัน destination. ส่วนที่รู้จักยังคง evidence |
| Path → phrase/clause | UNKNOWN + NOUN ในช่อง MOVE, retrospective cue, affect และคำถามอีกส่วน | Reference DESTINATION พร้อมสามช่วง. Act PARTIAL_AFFECT [14,24) และ REQUEST_INFO [26,38). FEEL HIGH/UNRESOLVED กับ CAPABILITY DIRECT/ADDRESSEE/QUESTIONED | ผู้พูดของส่วนแรกไม่ถูกใช้เป็น experiencer. time ยังไม่มี | Typed affect และจุดแบ่ง clause ที่ยืนยันได้ |
| Clause → arbitration | EXACT 72/0, COMPOSITION 48/1, ORTHOGRAPHY 0/0, GRAPH 29/0 | PARTIAL, unknown [0,14), DISCOURSE_BOUNDARY/INDEPENDENT, selected candidate 1 | ไม่มี relation เชิงเหตุ เวลา หรือ coreference | ไม่มี cue ยืนยัน dependency. Guard R32 ไม่ถ่ายโอนผู้กระทำ |
| Context/reasoning → Plan | Frames/Acts และ Session ใหม่ | OPTIONAL gap, CAPABILITY_LIMIT จาก closed focus. ไม่มี memory proposal | Unresolved affect ไม่ถูกใช้ตอบโดยตรง | Scope ยังไม่ปิด. คำถาม capability มีหลักฐานพอในขอบของตัวเอง |
| Realization → output/receipt | Plan text และ write count ทั้งหมด | «ผมช่วยอ่านและตอบภาษาไทยบางรูปแบบได้ในแชตนี้ครับ» เท่ากับข้อความที่ sink รับ. PUBLISHED/PILOT_PLAN. Store identity คงเดิม | ไม่มี | Actual write/flush ผ่าน. การตอบไม่อนุญาตเขียน fact |

**L2 · C17** «ผมมีสมุดใหม่ของพี่สองเล่ม. เขาไปห้างมาสนุกมาก» ให้ POSSESS/DIRECT/SPEAKER และ phrase tree ที่มี property «ใหม่», possessor «พี่», quantity (2, «เล่ม»). FEEL ฝั่งหลังยัง UNRESOLVED และไม่มี actor/time. ผลคือ «เข้าใจครับ ที่เล่าคือคุณมีสมุดใหม่ของพี่ 2 เล่ม». Owner ในวลีแรกไม่ถูกผูกกับฝั่งหลังและไม่มีข้อบ่งชี้การอนุญาต SET.

**L3 · G1** «ผมไปร้านกาแฟมาเหนื่อยมาก. เมื่อวานเขาได้แมวมาสองพันตัว». ที่งบ default ได้ `ABSTAIN/GRAPH_CAPACITY_LIMIT` หลัง GRAPH 59 visits. เปลี่ยนเฉพาะ `Budget(max_paths=512)` ให้ GRAPH จบที่ 59 visits แต่ได้ `UNSUPPORTED`. Lexemes ที่ส่งออกมี inferred NOUN «แมว» [40,43) สอง synsets. นำ edges เดิมกลับเข้าสู่ Grammar ในหน่วยความจำด้วย options เดียวกับ graph reparse พบ candidate ที่มี FEEL/UNRESOLVED และ ACQUIRE/DIRECT/(2000, «ตัว»), DISCOURSE_BOUNDARY/INDEPENDENT และ unknown [0,14). `_graph_readings` ปฏิเสธ candidate ที่มี `reading.unknown` ก่อน arbitration. คำสั่งแยก C15 «เขาได้แมวมาสองพันตัว» ให้ SUPPORTED พร้อม proof.

## Exploratory cases และ controlled contrasts

หก U cases เป็นรายการจาก Owner ที่รันโดยใช้ snapshot เดิม. ผลใน U set คือ **SUPPORTED 1/6, UNSUPPORTED 5/6, PARTIAL 0/6, AMBIGUOUS 0/6, ABSTAIN 0/6**. ตัวเลขเป็นสถานะที่สังเกตได้ในกลุ่มนี้.

| ID / Input | Actual → จุดหยุด | Contrast ที่รันจริง |
| --- | --- | --- |
| U1 «ผมไปร้อยเอ็ดมา เมื่อวานเขาเศร้ามาก» | UNSUPPORTED, EXACT 24/0, COMPOSITION 12/0, unknown [26,31). «เศร้า» recognition-only และไม่มีขอบ clause ที่อนุญาต | เติมจุดอย่างเดียวก็ UNSUPPORTED. C1 «ผมไปร้อยเอ็ดมา. เมื่อวานเขาเสียใจมาก» PARTIAL และตอบถึงอารมณ์ เวลา และ actor ของ clause หลัง |
| U2 «ผมไปร้านกาแฟมาแล้วเหนื่อยมาก» | UNSUPPORTED, COMPOSITION 20/0. Temporal LINK ไม่ได้รับ retrospective gap แบบที่ local retry ใช้ขอบจุด | C3 เอา «แล้ว» ออกได้ PARTIAL scoped FEEL. C4 ใช้ «ตลาด» แทน «ร้านกาแฟ» ได้ SUPPORTED MOVE+FEEL และ TEMPORAL |
| U3 «ผมมีหนังสือใหม่ 2 เล่ม แต่จำไม่ได้ว่าเล่มไหนเป็นของใคร» | UNSUPPORTED ทั้ง turn, EXACT 12/0. ด้านขวาไม่สร้าง candidate ที่ใช้ประกอบ contrast | C5 แยกด้านซ้ายได้ POSSESS/2 เล่ม. C6 «จำไม่ได้ว่าเล่มไหนเป็นของใคร» เดี่ยวยัง UNSUPPORTED. ไม่ยืนยันเจ้าของ |
| U4 «เขากินขนมแล้วไม่อยากไปทำงาน» | SUPPORTED. EAT/THIRD_PARTY แล้ว WORK/DESIRED/NEGATIVE/negates MODAL. Actor ของ WORK ว่าง. คำตอบคงลำดับและ «ไม่อยาก» | C10 «เขากินขนม» ให้ EAT. C11 «เขาไม่อยากไปทำงาน» ให้ WORK กับ THIRD_PARTY เมื่อมีประธานชัด |
| U5 «วันนี้ผมไม่เหนื่อยเหมือนเมื่อวาน» | UNSUPPORTED, EXACT 1/0. «เหมือน» อยู่ใน recognition list แต่ไม่มี project binding. `_comparison` ต้องการ COMPARATOR + TIME | C18 «วันนี้ผมไม่เหนื่อยเท่าเมื่อวาน» ให้ COMPARISON/LESS_THAN. C19 ตัด «ไม่» ให้ EQUAL. ทั้งคู่ใช้เพียง «ช่วงที่อ้างถึง» ในคำตอบและละ actor/สองเวลา |
| U6 «ผมกำลังเดินช้า ๆ แล้วหยุดพัก» | UNSUPPORTED, UNKNOWN [7,11), EXACT 2/0. «เดิน» recognition-only. อีกข้อจำกัดคือ repetition ของ manner | «ผมกำลังวิ่งช้า ๆ» และ «ผมกำลังวิ่งช้าๆ» ยัง UNSUPPORTED โดยไม่มี unknown. «ผมกำลังวิ่งช้าแล้วหยุดพัก» SUPPORTED และคง temporal relation. C9 «ผมหยุดพัก» เดี่ยว SUPPORTED |
| C12 «เมื่อวานเขาไปตลาดไหม» | SUPPORTED/CONFIRM, Frame MOVE, actor THIRD_PARTY, PAST. ENTITY_LIMIT ตอบ «ยังยืนยันข้อมูลเกี่ยวกับตลาด…» จึงเสีย predicate, actor, time | I2 typed Frame ที่มีเนื้อหาเดียวกันให้ response เดิมแม้ surface เป็น placeholder |
| C16 «ผมไปห้างมาสนุกมาก. แกเป็นใคร» | AMBIGUOUS, selected 2 actors, CLARIFY_REFERENT. FEEL ที่ทั้งสองทางเห็นตรงยัง UNRESOLVED | C2 ที่ระบุ «คุณ» ให้ closed question ที่ตอบได้ |

### Metamorphic, negative และ cross-frame probes

- **M1–M3.** «วันนี้เขาเสียใจมาก. ผมไปร้อยเอ็ดมาสนุกมาก», «วันนี้เขาเสียใจมากกก.ผมไปร้อยเอ็ดมาสนุกมาก» และรูปเดียวกับหลังแต่มีช่องว่างหลังจุด ให้ PARTIAL/ACKNOWLEDGE_STATE, FEEL/PRESENT/THIRD_PARTY/HIGH และคำตอบเดียวกัน **3/3**. U6 แสดงขอบเขตของการซ้ำ manner.
- **K1/K2.** «วันนี้เขาดื่มน้ำสองขวด» → 2 ขวดพร้อม actor/time. «วันนี้เขาดื่มสมุดสองเล่ม» → UNSUPPORTED. Quote ครอบ M1 ก็ UNSUPPORTED และไม่ตอบจากข้างใน. Guard **3/3** ในกรณีที่ตรวจ.
- **K3/K4.** «เมื่อวานเขาไม่อยากอ่านหนังสือสองเล่มไหม» เทียบ «เมื่อวานเขาอยากไม่อ่านหนังสือสองเล่มไหม». ทั้งสองเก็บ quantity/time และใช้ CONFIRM_LIMIT. Scope ต่าง MODAL กับ PREDICATE และคำตอบไม่สลับ **2/2**.
- **R32 resource-only replay.** รันชุด R30 graph + R32 รวม 12/12 methods. Fixtures ของ R32 ใช้ Python เดียวกันและ JSONL ในหน่วยความจำให้ frame/proof/response ข้าม POSSESS/DRINK **0/2 → 2/2** เมื่อใช้งบทดลอง. งบ default ยัง ABSTAIN ตาม oracle **2/2**. กลับ snapshot A ได้ผลเท่าเดิม.
- **การพิจารณาทางอ่านใหม่.** C16 เก็บสองทางอ่านเมื่อ actor ยังไม่ชัด. A/B/A วิเคราะห์ใหม่เมื่อ caller ให้ snapshot. P2 ใช้ published clarification สร้าง resolved Frame ของ turn ถัดไป. การแก้ selected candidate ย้อนหลังและการผูก referent ทั่วไปยังไม่ยืนยัน.

## Planner และ Realizer แยกจาก Analyzer

สร้าง `Frame/Act/Relation` ในหน่วยความจำ และใช้ `view` ที่มีตัวแทน A/B กับ cue เวลาเท่าที่ต้องใช้. ตรวจ semantic correctness และ relevance แยกกัน. คอลัมน์ถ้อยคำเป็นข้อสังเกตของ Agent และไม่ใช่ Human Naturalness score.

| Probe | Semantic correctness | Relevance และข้อสังเกตภาษา |
| --- | --- | --- |
| I1 FEEL/JOY, THIRD_PARTY, PAST, HIGH | คง «เมื่อวานคนที่พูดถึงดีใจมาก» | ตอบถึงเนื้อหาที่ระบุ. «คนที่พูดถึง» ประนีประนอมเรื่องตัวอ้างโดยไม่เติมชื่อ |
| I2 MOVE, THIRD_PARTY, PAST, QUESTIONED, ตลาด | คงหัวข้อ «ตลาด» และท่าทีไม่ยืนยัน แต่ละ event/actor/time | ข้อจำกัดเป็นจริงตามบทบาท แต่กว้างกว่าที่ถาม. ทำซ้ำจาก C12 และใน typed Planner |
| I3 READ/NEGATIVE/DESIRED, negates MODAL เทียบ PREDICATE | `event_clause` ใช้ «ไม่อยากอ่าน» เทียบ «อยากไม่อ่าน» และคงเวลา/actor ทั้งคู่ | ถ้อยคำทำให้ขอบ negation ต่างกัน. สอดคล้องกับ K3/K4 |
| I4 POSSESS/SPEAKER/PAST, 2 เล่ม | คง «เมื่อวานคุณมีสมุด 2 เล่ม» | ตอบตรงสาระ. C17 เพิ่มเจ้าของและ property ผ่าน phrase tree |
| I5 FEEL/PRESENT เทียบ REFERENCE/PAST และ LESS_THAN | «เหนื่อยน้อยกว่าช่วงที่อ้างถึง» คงทิศ comparison แต่ละทั้งสองเวลาและ actor | R31 report realization ใช้ได้กับ report เดี่ยว. `_compose` แขนง comparison เลือกวลีเปรียบเทียบทั่วไป |
| I6 ACQUIRE/PRIOR เทียบ aspect ว่าง | `nominal_clause` ให้ «คนที่พูดถึงได้รับสมุด 2 เล่ม» เหมือนกัน. `aspect` ถูกตัดโดยเจตนาใน ACQUIRE branch | «ได้รับ» สื่อการได้มา แต่ข้อความไม่แยก PRIOR ออกจาก input ที่ไม่ระบุ aspect. ผลกระทบต่อการสนทนาจริงยังต้องทดสอบ |

Cross-frame contrast เพิ่ม «วันนี้ผมดีใจมากแต่เหนื่อยมาก» ได้สอง FEEL/HIGH frames และ CONTRAST. คำตอบ «ฟังดูทั้งดีใจและเหนื่อยเลยนะครับ» ยังคงสองอารมณ์ แต่ไม่รักษาระดับและเวลา «วันนี้». นับเป็น **partial response fidelity** แยกจาก semantic support. ส่วน «เมื่อวานเขากินขนมสองชิ้นแต่วันนี้เขาไม่มีขนมสองชิ้น» ผ่าน report chain และรักษาสองเวลา สองจำนวน และ polarity. ถ้อยคำ «ไม่ได้มีขนม» มีจุดให้ทบทวนความเป็นธรรมชาติ.

## Session และ Publication

| Case | Plan → selected reply / receipt | State และข้อสรุป |
| --- | --- | --- |
| P1 C2 ใน Session ใหม่ | Plan = sink; PUBLISHED, PILOT_PLAN | Store เดิม อารมณ์ที่ยังไม่ปิดไม่กลายเป็น published cause prompt |
| P2 «ทำอะไรได้» → «ถามคุณครับ» | Adapter เปลี่ยน initial clarification เป็นคำถามที่มีตัวอย่าง. PUBLISHED/PENDING_QUESTION แล้ว CONTEXT_RESOLUTION อ้าง turn จริง | Reply ที่ส่งตรง final ticket ทั้งสอง turn. ความต่างกับ initial Plan มี provenance ตามสัญญา |
| P3 คำถาม P2 แต่ short write | PUBLICATION_UNCONFIRMED. «ถามคุณครับ» turn ถัดไปได้ ASK_TOPIC และ origin ว่าง | คำถามที่ไม่เผยแพร่ไม่สร้าง context binding |
| P4 SET 5 ที่ short write และ flush error | Preview WRITE แต่ทั้งสองเป็น PUBLICATION_UNCONFIRMED. Flush error รับข้อความครบก่อนแต่ยังไม่มี receipt | Pilot store identity คงเดิม **2/2**. การเขียนจนครบไม่พอสำหรับ memory commit |
| P5 SET → SIMULATE → READ | PUBLISHED ทั้งสามขั้น. WRITE → SIMULATED 2 ชิ้น → FOUND 5 ชิ้น | Simulation คง fact และ state เดิม. หลักฐานจาก `memory_language`/reducer แยกจาก Frame |
| P6 Production «ผมชื่อเมฆครับ» แล้ว short write | Name route ACCEPTED ก่อน PUBLICATION_UNCONFIRMED. «ผมชื่ออะไรนะ» ครั้งถัดไปอ่าน «เมฆ» ได้ | ตรงกับ Production NameFact contract และ `test_failed_finalization_after_write_preserves_commit_without_publication`. สัญญาคนละจุดกับ structured quantity commit |

กรณีที่ตรวจไม่พบ **G: final ticket / sink mismatch** เมื่อ PUBLISHED. การเปลี่ยนจาก initial plan ใน P2 เป็นขั้นตอนที่ adapter มีสิทธิ์ทำและมี provenance. ค่า `Turn.text` ที่มีในกรณี unconfirmed คือข้อความที่ระบบตั้งใจส่ง. ต้องดู receipt และผล sink ก่อนนับว่าเผยแพร่แล้ว.

## Knowledge utilization และ failure classification

| Class | Finding และหลักฐาน |
| --- | --- |
| A · Recognition only | `bundled_vocabulary().contains` พบ «เศร้า», «เดิน», «เหมือน», «กิโลกรัม». สามคำแรกไม่มี project binding ใน snapshot. «กิโลกรัม» มี UNIT/LEXICAL_ONLY และไม่มี semantic graph role ที่ใช้วัดใน count slot |
| B · Sense/role competition | C16 คง 2 candidates ต่าง actor และใช้ CLARIFY_REFERENT. กรณี recognition มากกว่าหนึ่ง sense ยังต้องมี guard หรือหลักฐานเพิ่ม |
| C · Grounded sense, unsupported role | K2 ใช้ grounded THEME «สมุด» แต่ไม่ตรง DRINK complement. ความเข้ากันได้ของ «เล่ม» กับสมุดอย่างเดียวไม่อนุญาต role |
| D · Relation composition หรือ handoff | U2/U3 ทำ clause combination ไม่สำเร็จ. G1 ประกอบได้ด้วย lexical edge จากกราฟแต่ถูก graph-admission filter ทิ้งก่อนการเลือก |
| E · Planner does not use fields | C12, C18/C19, I2/I5 และ affect contrast เก็บ input semantics ใน Analyzer แต่คำตอบละรายละเอียดที่ยืนยันได้ |
| F · Realization changes representation | I6 ยืนยันว่า Realizer ตัด PRIOR ในการเลือกคำสำหรับ «ได้รับ». ความสามารถของผู้ฟังแยกความหมายสองแบบในบทสนทนา **Suspected** และยังไม่มีผู้ประเมิน |
| G · Delivery integrity | P1–P6 แยก initial Plan, selected final ticket, actual sink และ receipt. ไม่พบ mismatch ใน success ที่ตรวจ |

## Root cause register

| Priority / status | Responsible seam | ผลกระทบและงานที่เสนอ |
| --- | --- | --- |
| P1 · Confirmed | GRAPH_INTEGRATION_FAILURE, `_graph_readings` admission ของ `reading.unknown` | G1 proof ที่สร้างและ parse ได้ไม่ถึง arbitration. เสนอ Owner ทบทวนเงื่อนไขรับ graph-backed partial เมื่อ evidence ปิดเฉพาะ role และ downstream budget ยังครบ. ต้องรักษา synset competition, quote guards และ abstention. พิจารณาแยกกับ GRAPH_CAPACITY_LIMIT เพราะเพิ่มงบแล้วปัญหายังอยู่ |
| P2 · Confirmed | COMPOSITION_FAILURE, `_sequence` กับ temporal retrospective / unclosed ownership | U2/U3 ทำ scoped/closed sub-clause ที่แยกได้หายจาก whole-turn candidate. เสนอทดสอบ clause-local evidence ภายใต้ explicit cue. ยังไม่มีหลักฐานให้เติม owner หรือ infer dependency จาก whitespace |
| P3 · Confirmed | PLANNER_FAILURE, `_entity_reply` และ `_compose` | Clause ยืนยันสถานที่ไม่ได้ส่ง proposition ที่ครบ. Comparison และ affect contrast ละ time/degree. ใช้ typed proposition และ realization เดิมเป็นทางเลือกที่ควรประเมินหลัง Owner อนุมัติ |
| P4 · Confirmed | RESOURCE_GAP + GRAMMAR_FAILURE | U1/U5/U6 มี recognition-only forms. U6 ยังมี repetition limitation แม้แทน grounded verb. วัด grammar กับ known input ก่อนแก้ lexical resources |
| P5 · Suspected | Aspect retention และความชัดของถ้อยคำ | I6 มี colliding realization ที่วัดได้. «ผมไม่กำลังอ่านหนังสือ» มี PROGRESSIVE surface แต่ Frame เหลือ negative โดย aspect ว่าง. ยังต้องตรวจ typed operator contract, meaning contrast และผู้ประเมินก่อนตัดสินระดับผลกระทบ |
| Not Tested | Human naturalness, sealed held-out, cross-platform and Owner gates | ยังไม่มีผลใหม่จาก Owner/CI, Linux, Windows, clean clone หรือ GitHub rendering. ไม่มีคะแนนมนุษย์หรือ dataset ปิดในผล R33 |

## Reproduce จาก Repository Root

รันด้วย `./.venv/bin/python -B -` บน macOS arm64 / CPython 3.14.8. ใช้ข้อความ U/C/K ตามตารางและ public observables ด้านล่าง. Probe เฉพาะกราฟไม่เปลี่ยน runtime หรือ snapshot.

```python
from experiments.thai_pilot import Budget, analyze
from experiments.thai_pilot.grammar import parse
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import build_lattice, paths

text = "ผมไปร้านกาแฟมาเหนื่อยมาก. เมื่อวานเขาได้แมวมาสองพันตัว"
default = analyze(text)
expanded = analyze(text, budget=Budget(max_paths=512))
assert default.status == "ABSTAIN" and not default.frames
assert expanded.status == "UNSUPPORTED"
knowledge = foundation_knowledge()
lattice, _ = build_lattice(expanded.view, 8192, knowledge)
for edge in expanded.lexemes:
    if edge.inference is not None:
        lattice[edge.start] = (*lattice[edge.start], edge)
for path in paths(lattice, len(expanded.view.nfc), 512):
    if sum(edge.inference is not None for edge in path) != 1:
        continue
    for reading in parse(path, None, 256, knowledge, acquisition_desire=True,
                         modal_scopes=True, compositional=True, pragmatic=True,
                         clausal=True):
        if reading.graph_inferences and reading.unknown:
            print(reading.unknown, [(f.predicate, f.scope, f.quantity) for f in reading.frames])
```

สำหรับ L1 ตรวจ `analysis.view.raw/nfc`, `lexemes`, `selected_indices`, `candidates[i].references`, `frames`, `acts`, `relations`, `recovery`, `sufficiency` และ `plan`. P1–P5 ใช้ `new_session("audit33")` และ `step` กับ `StringIO.write/flush`. กรณี short write ใช้ `write=lambda _: 0`. กรณี flush ใช้ sink เดิมและให้ flush raise `OSError`. ตรวจข้อความที่ sink รับเทียบ `Turn.text`, `publication`, `memory_status`, `context_origin` และ store identity.

## Evaluation integrity และ verification

- **Development** ไม่มีการแก้ Dataset, resources หรือ expected results. Protected SHA-256 **6/6**, Exit 0. R33 ไม่รัน official Development Evaluator ที่ต้องผ่าน Source Integrity Gate.
- **Regression** `./.venv/bin/python -B -` โหลด `tests/test_*.py` เว้น Development Runner, audit hook บล็อก metadata paths และ process launch นอก Python CLI ที่ตรวจแล้ว. **534/534 methods และ 2,560/2,560 subtests** (Pilot 212/649, non-Pilot 322/1,911), fail/error/skip 0, Exit 0, 4.383 s. `./.venv/bin/python -B -m unittest -q tests.terminal_session_live` **4/4**, Exit 0, 0.784 s. `pip check` Exit 0.
- **Oracle review.** R32 ตรวจข้อความจริง, scoped frame, พิกัด RAW/NFC, roles, exact sink และ state identity จึงจับการหล่นของ actor/time หรือ write ที่ผิดเงื่อนไขได้ในกรอบที่ตรึง. Independent Planner fixture ใช้ `view` กับเนื้อหาคนละอย่าง ป้องกันการอ่าน input ซ้ำ. R30 graph ตรวจ frame/proof และ wrong classifier. จุดที่ยังขาดคือ graph-backed partial ที่ admission, comparative wording และ typed temporal/ownership recovery. การ assert สถานะ/field อย่างเดียวไม่พอสำหรับสามกลุ่มนี้.
- **Exploratory** U 6 กรณีและ controlled probes แยกตามตาราง. I2/I5 เป็น partial response fidelity และ G1 เป็น confirmed evidence loss. ไม่มีการปรับ Runtime ให้ผลผ่าน. Abstention ที่งบไม่พอไม่ถูกนับเป็น semantic success.
- **Sealed Held-out / Human Evaluation** **Not Tested** ใน R33. ผล Agent ทั้งหมดเป็น public runtime checks และไม่รวมเป็นคะแนน Owner.
- **Owner Full Suite** นับ static 12 test methods ใน `test_development_runner.py` และรวมเป็น inventory **546**. ผล historical R16 คือ 411 methods, **9 failures / 2 errors** ใน Development Runner ตามรายงาน Owner ที่เก็บใน R17. ไม่มีผล run Owner รอบ R33. การใช้ fingerprints และ protected hashes ยืนยันเนื้อหาที่ตรวจได้ ไม่แทนผลเทียบ candidate/committed tree. [หลักฐาน Owner R16](thai-pilot-r17.md#source-integrity-ของ-owner)

บนชุดเวลา Existing 6 และ Interaction 8 เดิม ใช้ 40 warm calls ต่อข้อความ, Exit 0. ผลเท่ากัน 4/4 repeats ต่อ prompt. Existing p50/p95 **0.271/1.028 ms**, traced peak 83,515 B, RSS 103,448,576 B, 6 candidates/82 attempts. Interaction **0.592/2.423 ms**, 206,495 B, RSS 103,628,800 B, 6/173 และ 1 ABSTAIN. Candidate/attempt totals ตรง R32. Cold import+snapshot 178.32 ms, warm lookup คืน instance เดิม. ผลเวลาแต่ละรอบขึ้นกับโหลดบนเครื่องเดียวกัน. [ชุดข้อความเดิม](thai-pilot-r30.md#performance-และ-computational-bounds)

**Documentation Consistency / Architecture Diagram Review.** `node --input-type=module` ตรวจ local links/anchors **423/423**, whitespace **4/4** และ Mermaid parse **7/7** ด้วย parser เดิมและ DOM adapter แบบ in-memory, Exit 0. เทียบ route, proof gate และ receipt กับซอร์ส. `./.venv/bin/python -B -` รัน README Python **4/4**, Bash syntax **8/8**, Pilot CLI สองโหมด **2/2** และ reproduction G1 ในรายงาน, Exit 0. Platform installs และ GitHub renderer ยัง Not Tested ในรอบนี้.

รอ Owner ทบทวน P1–P5 และอนุมัติขอบเขตก่อนเริ่มแก้. เอกสารสถาปัตยกรรมใน README ยังตรงกับ Production และ Pilot ที่ใช้จริงในขอบที่ตรวจ จึงอัปเดตเฉพาะรายงานนี้, Foundation Gap Register และ DESIGN.
