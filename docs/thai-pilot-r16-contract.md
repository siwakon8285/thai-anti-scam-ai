# TASK-022-R16 · Princeton noun graph and bounded role inference

## Frozen behavior

- Import the byte-exact Princeton WordNet 3.0 `dict/data.noun` and `LICENSE` only. Verify the archive and both member hashes against R15 before writing either. Keep original copyright, license and disclaimer beside the data. Generated graph indexes are in memory and have a canonical digest. Match Thai offsets only for noun POS and PWN 3.0.
- Import original semantic noun taxonomy, instance and part/member/substance pointers in their declared direction. Preserve nodes without Thai lemmas. Lexical pointers have word-level scope and do not become synset relations. Hierarchy traversal follows hypernyms (or hyponyms for a descendant query), permits instance as the first upward edge by explicit opt-in, and never follows part or membership edges transitively. Invalid in-scope references and hierarchy cycles reject the graph.
- R16 profile A is R15 E. B adds graph lookup diagnostics alone. C adds inference for exact Thai noun spans in a single direct clause with an independently grounded predicate and permitted argument slot. D additionally composes grammatically complete two-theme alternatives of the same event. E refines the answer to that construction. Existing R15 profile arguments retain their behavior. Existing full project readings and spelling repairs retain priority.
- A verified anchor licenses a scoped argument, never a new standalone frame or a user fact. Reviewed project senses and mapped alternatives take priority. New candidates require exact Thai lemma, noun POS, unchanged surface span, graph proof and parse success. No graph noun participates in spelling repair, name/number payload, quoted reading or unbound context. Distinct compatible offsets compete regardless of graph depth. If more than one survives, keep AMBIGUOUS and omit a confirmed frame. Graph decision-budget exhaustion returns ABSTAIN and marks incompleteness; inspection-only exhaustion leaves an independently resolved reading intact and marks the inspection incomplete.
- Preserve evidence in RAW/NFC and report graph lookup records separately from selected proof. The output must identify the noun synset, anchor, reviewed role and original relation path. Counts for imported associations, inferred classes, verified project senses and composed frames remain distinct. Owner protocol 3 stays aggregate-only and retains its existing expected fields.

## Paired development oracle

A and B keep R15 semantics. C/D/E agree unless stated. The nominal categories ANIMAL / PLANT / PERSON / VEHICLE are lookup evidence on bare forms without an asserted frame.

| Text | A/B status | Expected C/D/E |
| --- | --- | --- |
| เขาดื่มโกโก้ | PARTIAL | DRINK/โกโก้ via DRINK anchor |
| แม่ไม่ดื่มกาแฟเย็น | UNSUPPORTED | DRINK/กาแฟเย็น/NEGATIVE |
| พี่กินแครอท | PARTIAL | EAT/แครอท; select the edible sense |
| เขากินทุเรียน | UNSUPPORTED | EAT/ทุเรียน; select fruit, retain tree association |
| ฉันใช้คอมพิวเตอร์ | UNSUPPORTED | USE/คอมพิวเตอร์ |
| พรุ่งนี้เขาไปสถานีตำรวจ | UNSUPPORTED | MOVE/สถานีตำรวจ/FUTURE |
| เขาดื่มน้ำอัดลม | UNSUPPORTED | AMBIGUOUS between two compatible noun senses |
| เขาดื่มเบียร์ | PARTIAL | Original partial and reviewed BROADER association only |
| เขากินกำไร | UNSUPPORTED | No literal EAT frame |
| เขาดื่มชาเย็นหรือน้ำชา | UNSUPPORTED | C unchanged; D/E question about both themes, E gives targeted limit |
| คุณดื่มชาเย็นหรือน้ำชา | UNSUPPORTED | C unchanged; D/E same question shape, E answers about the program |
| เสือ | UNSUPPORTED | ANIMAL and PERSON as associations |
| กล้วยไม้ | UNSUPPORTED | PLANT association |
| นักบิน | UNSUPPORTED | PERSON association |
| แท็กซี่ | UNSUPPORTED | VEHICLE association |
| หนูชื่อแครอท ๓ | UNSUPPORTED | Preserve protected payload |

Negative controls cover intact R15 spelling, no noun edge from verb offset, an unsupported figurative construction, protected names/numbers, part pointers excluded from ancestor paths and budget exhaustion.
