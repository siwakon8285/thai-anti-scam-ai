# TASK-022-R14 · Semantic association and grounded composition

## Frozen contract

- Approve the Thai lemma table, its license and citation at OMW repository release v2.0, revision `f75be19ec590da12a7a5665e361690b5badb7a25`. Table IDs are namespaced under Princeton WordNet **3.0**, not the distribution release number. Archive the exact bytes with notices. The manifest pins each input and the normalized digest. No other language tables, Princeton graph or definitions are imported.
- `read_wordnet(stream, *, wordnet_version="3.0")` validates original OMW lemma rows. Preserve NFC lemma plus synset identity and suffix POS; do not infer a lexeme, definition, argument or relation pointer. Reject malformed format or version, count duplicates after NFC, and quarantine Unicode Other characters while keeping raw data intact. The same data yields a sorted immutable snapshot. Surface and co-member lookup have deterministic order and a bounded complete-or-fail contract. Co-membership is one synset lookup only.
- `analyze(..., external_semantics=False)` uses the bundled R13 project snapshot and R13 spelling policy, for paired comparison. With the default enabled, load R14 project grounding and expose external associations separately in `semantic_associations`. They are lookup results, not frames. Probe original known spans, uncovered spans and visible lexical alternatives, without surfacing protected payload. If association enumeration exceeds its budget, return no partial association list and mark `semantic_limited`. Existing semantic capacity decisions stay ABSTAIN.
- Mapping uses an explicitly reviewed tuple of external lemma, PWN 3.0 synset, project sense and EXACT or BROADER. Unmapped readings stay UNRESOLVED. Only an EXACT mapping to a selected grounded sense can show `SELECTED_PROJECT_SENSE`. No synset order, co-member or broader mapping selects a frame or correction.
- Project `IS_A` relations connect grounded nouns. Validate references and cycles before publishing. Follow only directed IS_A transitively, with a budgeted ancestor API. Explicit predicate–theme compatibility wins; inherit only identity-compatible predicates. In particular, the superclass rule `DO + อาหาร → COOK` remains explicit-only. PLACE eligibility can inherit from a reviewed place concept. Preserve the original object and selected sense. This compatibility is a property of supported readings, not a judgment about possible figurative usage or truth about the user.
- In R14, a duplicate tone/mark can be removed in an unknown portion of a grounded compound ending in a known contiguous NOUN. Preserve the suffix as written. Require a complete winning grammar reading before accepting. Example `พี่ดื่มน้้ำชาแล้ว`, expected complete DRINK / น้ำชา / COMPLETED, DELETE at NFC [8,9); RAW unchanged. The same mechanism applies to other grounded compounds. No edit is licensed by an external-only association.
- Aggregate-only protocol 2/3 retains its published fields. The resource fingerprint covers WordNet bytes, notices, mappings and both project supplements. Experimental CLI displays external lookup, selected project sense, provenance and applicable IS_A paths on demand.

## Paired development oracle

A is R13 and B is R14. `—` denotes unchanged at the recorded conclusion.

| Input | A status | B expected |
| --- | --- | --- |
| พี่ดื่มชาเย็นแล้ว | UNSUPPORTED | SUPPORTED DRINK / ชาเย็น / COMPLETED |
| แม่ไม่ดื่มน้ำผลไม้ | UNSUPPORTED | SUPPORTED DRINK / น้ำผลไม้ / NEGATIVE |
| เขากินก๋วยเตี๋ยว | PARTIAL | SUPPORTED EAT / ก๋วยเตี๋ยว |
| คุณมีชาเย็นไหม | UNSUPPORTED | SUPPORTED POSSESS / ชาเย็น / CONFIRM |
| ฉันอยากได้ชาเย็น | UNSUPPORTED | SUPPORTED DESIRE / ชาเย็น / DESIRED |
| ชาเย็นดีไหม | UNSUPPORTED | SUPPORTED ATTRIBUTE / ชาเย็น / CONFIRM |
| พรุ่งนี้พ่อไปพิพิธภัณฑ์ | UNSUPPORTED | SUPPORTED MOVE / พิพิธภัณฑ์ / FUTURE |
| เขากินชาเย็น | UNSUPPORTED | No EAT frame from a drink class |
| เขาทำก๋วยเตี๋ยว | PARTIAL | No inherited COOK frame or forced object inference |
| เขาดื่มเบียร์ | PARTIAL | DRINK partial; broader mapping gives no object |
| โทรศัพท์ | UNSUPPORTED | Preserve competing nominal and verbal associations; no frame |
| ตา | UNSUPPORTED | Preserve three Thai WordNet noun senses; no frame |
| เขาอ่านข่าว | SUPPORTED | Keep READ / ข่าว and zero accepted edits |
| เขาเหงาหรือป่าว | SUPPORTED | QUESTIONED / LONELINESS |
| หนูชื่อชาเย็น ๒ | UNSUPPORTED | No association on protected payload and no fact |
| พี่ดื่มน้้ำชาแล้ว | UNSUPPORTED | DRINK / น้ำชา / COMPLETED and duplicate-tone edit |
