# TASK-022-R25 · Hierarchical phrase composition

Experimental `thai-pilot.r25.1`. Standalone default and opt-in multi-turn. TASK-022 unchecked and TASK-012 Manual Review Pending 32/32. [Behavioral contract](../docs/thai-pilot-r25-contract.md)

## Reproduction and root causes

| R24 case | R24 trace | R25 |
| --- | --- | --- |
| ฉันไปตลาดมาเหนื่อยมาก | EXACT 12/0, COMPOSITION 8/1. Grounded NOUN + place declaration and prior aspect license MOVE | Same two frames with ELABORATION and no inferred affect actor |
| ผมไปห้างมาสนุกมาก | EXACT 12/0, COMPOSITION 8/1 partial. External form observed; no role-scoped place proof | PARTIAL with an unresolved word group and a candidate destination slot |
| ผมไปร้านกาแฟมาเหนื่อยมาก | EXACT 12/0, COMPOSITION 8/0, ORTHOGRAPHY 4/0, GRAPH 29/0. «ร้าน» is recognizable in external vocabulary, «กาแฟ» is grounded NOUN, and the whole form has external vocabulary recognition. R24 _unresolved_motion rejected a mixed run. Graph search did not license a destination. | EXACT 12/0, COMPOSITION 8/1 partial, ORTHOGRAPHY 0/0, GRAPH 29/0. Unresolved component [4,8), grounded component [8,12), candidate DESTINATION and scoped affect. No inferred PLACE or specific destination |

Counts are stage attempts/readings. The R24 boundary was available from the prior aspect and affect. Failure was jointly due to missing grounding for the whole destination and a representation that allowed either one noun or only unknown edges. It was not caused by the absence of a way to segment the entire input. R25 uses none of these test strings as lexical additions.

## Implemented architecture

```mermaid
flowchart LR
    Lattice["Lexical lattice · ทางแบ่งคำและความหมาย"] --> Headed["Headed nominal phrase · หัววลีและส่วนขยาย"]
    KB["Shared JSONL · คำขยายและตัวเชื่อมผู้ครอบครอง"] --> Lattice
    Headed --> Grammar["Shared grammar · ตรวจช่องกรรมและความเข้ากันได้"]
    Lattice --> Retry["Bounded clause re-analysis · ตรวจลักษณะเหตุการณ์และขอบเขต"]
    Retry --> Mixed["Unresolved nominal phrase · เก็บส่วนที่รู้และยังไม่รู้"]
    Mixed --> Arbitration["Arbitration · คงความกำกวมและหลักฐาน"]
    Grammar --> Arbitration
    Arbitration --> Plan["Response plan · ตอบตามความหมายหรือถามถึงบทบาทที่ขาด"]
    Plan --> Realize["Thai realization · เรียบเรียงส่วนประกอบและความสัมพันธ์"]
    Realize --> Publication["Optional publication · ใช้ lifecycle และสิทธิ์เดิม"]
```

- `phrases.nominal_modifiers` and `quantity_part` build ordered PROPERTY, POSSESSOR and QUANTITY children with the original Lexeme evidence. The grammatical owner inside the phrase stays separate from the frame's actor. Quantity compatibility still checks the grounded head. Acquisition can place prior aspect before the quantity child; piece evidence preserves the discontinuity. Simple lexical heads continue to appear in the selected lexical path with their frame projection unchanged.
- `grammar._nominal` and `_event` share the phrase assembler while retaining their place and verbal selection checks. R24 clause recomposition consumes the same Frames and preserves event operators. A whole entry and a compositional reading can both survive if both are licensed. Resource-based competition yields ambiguity instead of a longest-match rule. Part heads never upgrade arbitrary noun–noun compounds into grounded meanings.
- The fallback in `_unresolved_argument` exports a headless phrase licensed only as a candidate role. It covers mixed destination/origin and an eligible retrospective THEME alongside affect. `_analyze` keeps it PARTIAL and uses the existing repair guard for a known exact external surface. Debug maps constituent spans to lexical, external vocabulary and synset evidence separately; these annotations are diagnostic.
- `realization.nominal_label` assembles accepted pieces, and `planner.plan` uses structured role evidence for clarification. It can acknowledge the supported affect expression and ask where, from where or about which object without choosing a referent. Context still requires published evidence; no new reference heuristic, authorization or persistence was added.

Research: Singnoi documents distinct classifier constructions; Jenks reports that classifier/modifier sequences with similar surface order can have different semantics. R25 limits attachment to reviewed slots and avoids treating all surface-adjacent nouns or modifiers as equivalent. Static PyBot `bot/compose/clause.py` at `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` protects an established whole reading before using a local one. R25 applies a similar priority at arbitration using typed Thai evidence. No reference implementation or external data was copied. [Singnoi](https://digital.car.chula.ac.th/manusya/vol11/iss1/6/) · [Jenks](https://psejenks.github.io/images/Jenks_LSA_2012_HO.pdf) · [Pinned PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py)

## Evaluation and remaining gaps

- **RED → GREEN.** Initial five methods had eight failed assertions and one error. The subsequent explicitly bounded THEME extension added two RED cases before implementing its shared slot. Final R25 group **8/8**. Development also caught bare argument metadata breaking frozen R14/R15 equality. The final implementation exports bare lexical heads through the existing selected path and puts structured children on complex frames.
- **Transfer.** Four mixed complements across destination, origin and selected activities; five headed cases across motion, verbal theme, possession and acquisition; one standalone unresolved role; four scope negatives; one incompatible classifier and one budget exhaustion. Independent Planner input verifies that the response uses the phrase children rather than raw text. Four actual publication cycles preserve RAM memory for partial, ordinary complex and unlicensed explicit-form inputs.
- **Resource-only** same Python with and without local JSONL: **0/4 → 4/4** for single movement, modified destination in elaboration, modified quantified possession and modified destination in purpose. Whole «ศาลาพักเก่า» and the compositional «ศาลาพัก + เก่า» are both licensed. The test requires AMBIGUOUS and phrase clarification. A mismatched classifier remains unsupported.
- **Fresh Agent exploratory after freeze.** **8/10** target semantic statuses matched (7 complete, 1 partial). **7/10** responses preserved the expected content. «ร้านน้ำชา» retained competing phrase boundaries and clarified rather than selecting one; «โรงเรียนอนุบาลใหม่» stayed unsupported because the unresolved fallback does not attach a property to a headless phrase. «ของพี่» retained its lexical evidence in the phrase but the realized response used the broader «ของคนที่พูดถึง». The five controls preserved scope, rejected the mismatched classifier and unsupported predicate, or retained the trusted compound. No accepted overcorrections in the 15 probes. These are Agent results and do not measure human naturalness.
- **Integrated Pilot.** A real `--multi-turn` pipe showed `nominal components UNRESOLVED NFC(4, 8) + L1, LEXICAL NFC(8, 12) + synset` for the mixed destination and `nominal head 'สมุด' · PROPERTY, QUANTITY` for the quantity. Both used memory NO_CHANGE. `ทำอะไรได้ → ถามคุณ` again used a published antecedent.

Fresh targets: «เมื่อวานเขาไปตลาดเก่ามาเบื่อมาก», «ฉันมาจากสถานีใหม่แล้ว», «คุณอ่านหนังสือเก่าของผมไหม», «ผมมีหนังสือเก่าของเขา ๔ เล่ม», «เขาได้สมุดใหม่มา ๒ เล่มแล้วดีใจมาก», «วันนี้ผมไปร้านน้ำชามาเหนื่อยมาก», «ฉันอ่านหนังสือภาพมาเหนื่อยมาก», «ฉันมีแก้วเก่าของพี่ 2 ใบ», «เขาไปตลาดเก่าของเขามา», «ผมไปโรงเรียนอนุบาลใหม่มาเหนื่อยมาก». Controls: quoted and hypothetical forms of the café case, «ฉันมีสมุดเก่า 2 ใบ», «ฉันถือหนังสือใหม่ของเขา», «ผมกินขนมปัง».

Complex coordinated noun phrases, recursive genitives, relative clauses and arbitrary productivity of compounds remain outside this slice. Quoted possessors remain unbound. The existing aggregate-only evaluator wire contract is unchanged; phrase-specific scoring would need a separately approved revision.

## Performance

macOS with venv Python 3.14.8; 240 warmed evaluations per row (six prompts × 40). Traced peak is a six-result batch; process high-water RSS is observational. Candidate and stage counts are for one pass. Serialized interpretations including recovery traces matched **48/48** repeated comparisons.

| Workload | R24 → R25 p50 / p95 ms | Traced peak KiB | Max RSS MB | Candidates | Stage attempts |
| --- | --- | --- | --- | --- | --- |
| Earlier greeting, clarification, activity, affect and grounded destination | 0.202 / 0.501 → 0.213 / 0.541 | 60.0 → 60.2 | 99.50 → 96.86 | 6 → 6 | 37 → 37 |
| Mixed and headed nominal phrases plus whole compound control | 0.435 / 1.103 → 0.358 / 0.903 | 158.2 → 103.9 | 99.66 → 96.96 | 2 → 6 | 119 → 116 |

Earlier workload: «สวสดี», «ทำอะไรได้», «ถามคุณ», «วันนี้ผมไปเที่ยวมา», «สนุกมาก», «ฉันไปตลาดมาเหนื่อยมาก». New workload: «ผมไปร้านกาแฟมาเหนื่อยมาก», «ฉันมีสมุดใหม่ 2 เล่ม», «ผมอ่านหนังสือของเขา», «ผมมาจากศาลากลางมาเหนื่อยมาก», «ฉันไปบ้านเก่ามาเหนื่อยมาก», «ผมกินขนมปัง». Full/partial/unsupported in this second workload changes from **1/1/4 to 4/2/0**, without treating partial as full.

## Verification and inventory

- Guarded unittest discovery without Git **465/465** (Exit 0, 3.993 s), including **143/143 Pilot**. Full Suite inventory **477 methods**, with 12 reserved for the Owner candidate worktree. The latest Owner Full Suite evidence is the R16 **FAILED, 9 failures / 2 errors** result. Source Integrity and assertions are preserved.
- Live **4/4** (Exit 0, 0.780 s), pip check Exit 0, protected artifact SHA-256 **6/6**, and Feedback schemas **3/3** via Ajv (4 valid and 3 invalid synthetic fixtures, existing v2 strictTypes warning). Production import succeeded with the Pilot import blocker active.
- Documentation Consistency and Architecture Diagram Review checked the implemented paths. Mermaid 10.9.3 parsed **23/23** Markdown diagrams. Linux, Windows, clean clone, GitHub rendering, Remote CI, Merge and independent Owner evaluation remain unverified.
- Freeze fingerprints: Pilot `d71cece5ef92deccbc0239fcd8fc7f5b6718a77a01010131dee860f2c3692aa5`, Production `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`. The snapshot contains 273 bindings, 249 forms and 241 grounded senses.
- R25 Pilot files: `__init__.py`, `evaluate.py`, `experimental_context.py`, `grammar.py`, `interactive.py`, `knowledge_r17.py`, `model.py`, `planner.py`, `realization.py`, new `phrases.py` and `semantic_r25.jsonl`. Tests/documents: `tests/test_thai_pilot_r25.py`, README, DESIGN H-113, R25 contract and report.
