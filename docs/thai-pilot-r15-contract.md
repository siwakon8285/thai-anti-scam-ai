# TASK-022-R15 · Typed concept graph and controlled composition

## Frozen behavior

- Keep approved PyThaiNLP and Thai WordNet artifacts byte-exact. Princeton WordNet 3.0 is research-only until Owner approval. An external synset association, co-member or BROADER mapping never provides argument compatibility or spelling authority by itself.
- Put R15 concept edges and explicit frame-slot policies in a project-owned versioned JSON resource. The immutable directed graph returns typed direct edges (including incoming edges) with provenance. IS_A alone may repeat. INSTANCE_OF may appear as the first edge when the caller authorizes it. RELATED, SYNONYM, ANTONYM, MERONYM and ENTAILS are direct evidence. Reject dangling endpoints, duplicates, self-links and hierarchical cycles. Traversal budget exhaustion fails the entire lookup. Published slot indices only include reviewed grounded senses of the expected POS and a declared predicate/role. Exact R14 compatibility remains authoritative.
- Keep lexeme, sense and concept IDs distinct. The external join still uses a versioned synset pointer and reviewed EXACT/BROADER/UNRESOLVED states. EXACT can explain the matching selected grounded sense. Other associations remain visible as competing evidence. Grammatical and role requirements adjudicate interpretations before selection. In a tied interpretation, preserve distinct sense paths.
- Permit activity classes for DRINK, EAT, WASH, USE and BOARD, and allow only explicit destination policies. New transitive verb readings require an overt theme or a THEME question. Declared class licensing supports literal constructions and does not reinterpret idioms as factual events. External graphs have no route into runtime slot compilation.
- Spelling adds a grounded compound path that keeps a known NOUN prefix byte-for-byte in the NFC window and deletes one duplicate Thai combining mark only in a contiguous unknown suffix. Victory still requires a complete unique semantic reading. Preserve cross-boundary R9–R14 behavior and RAW/NFC evidence. Never admit lexical external associations as spelling changes.
- Nominal MOVE can compose modal + destination, retaining question, negative scope and embedded modality. Planner uses its own capabilities for direct EAT/DRINK questions, distinguishes denied desire from possession, and requests clarification about actually competing senses. Reply planning may not use graphs to invent world facts. Aggregate evaluator schemas 2/3 remain frozen. New lexical and response dimensions, if needed for sealed review, require a separate versioned protocol.

## Ablation oracle

All profiles use the same approved WordNet/PyThaiNLP, context and budgets. A is R14. B adds R15 project lexemes/senses. C adds graph/slot compilation on B. D adds Grammar/Spelling on B without R15 graph. E combines C+D and the Planner improvements. A separate planner comparison holds the E parse fixed (E with R14 planner). R14 ability and repair policies remain active in all five.

| Input | A | B | C | D | E |
| --- | --- | --- | --- | --- | --- |
| ฉันมีจักรยาน | UNSUPPORTED | POSSESS/จักรยาน | same as B | same as B | same as B |
| เขาดื่มน้ำขิง | UNSUPPORTED | UNSUPPORTED | DRINK/น้ำขิง | UNSUPPORTED | DRINK/น้ำขิง |
| พี่กินโยเกิร์ต | PARTIAL | UNSUPPORTED | EAT/โยเกิร์ต | UNSUPPORTED | EAT/โยเกิร์ต |
| ฉันใช้โทรศัพท์ | UNSUPPORTED | UNSUPPORTED | USE/โทรศัพท์ | UNSUPPORTED | USE/โทรศัพท์ |
| เขาล้างขัน | PARTIAL | UNSUPPORTED | WASH/ขัน | UNSUPPORTED | WASH/ขัน |
| เขาขึ้นรถราง | UNSUPPORTED | UNSUPPORTED | BOARD/รถราง | UNSUPPORTED | BOARD/รถราง |
| คุณอยากไปสนามบินไหม | UNSUPPORTED | UNSUPPORTED | UNSUPPORTED | MOVE/สนามบิน, question about desire | same as D |
| ฉันไม่อยากไปพิพิธภัณฑ์ | UNSUPPORTED | UNSUPPORTED | UNSUPPORTED | MOVE/พิพิธภัณฑ์, negated desire | same as D |
| พี่ดื่มชาเย็็นแล้ว | UNSUPPORTED | UNSUPPORTED | UNSUPPORTED | DRINK/ชาเย็น with accepted DELETE | same as D |
| คุณดื่มน้ำผลไม้ไหม | DRINK/น้ำผลไม้, generic confirmation limit | same as A | same as A | same as A | same frame; direct grounded capability limit |
| ฉันไม่อยากได้ก๋วยเตี๋ยว | DESIRE/NEGATIVE, generic denial | same as A | same as A | same as A | same frame; acknowledge lack of desire |
| เขามีตาไหม | UNSUPPORTED | AMBIGUOUS | AMBIGUOUS | AMBIGUOUS | AMBIGUOUS; clarify sense, not social act |
| โทรศัพท์ | UNSUPPORTED | UNSUPPORTED | UNSUPPORTED | UNSUPPORTED | UNSUPPORTED; keep n/v alternatives |
| เขากินน้ำขิง | UNSUPPORTED | UNSUPPORTED | UNSUPPORTED | UNSUPPORTED | no literal EAT frame from drinks |
| พ่อดื่มน้้ำชาแล้ว | DRINK/น้ำชา | same as A | same as A | same as A | same as A |
| หนูชื่อจักรยาน ๓ | UNSUPPORTED | same as A | same as A | same as A | no name frame, lookup or accepted edit |
