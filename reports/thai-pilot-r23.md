# TASK-022-R23 · Partial meaning and knowledge utilization

Runtime `thai-pilot.r23.1` · Experimental · Standalone default / opt-in multi-turn. TASK-022 unchecked. TASK-012 Manual Review Pending 32/32. [Behavioral contract](../docs/thai-pilot-r23-contract.md)

## Failure routing and Owner replay

Owner R22.1 reported 15/23 generic fallbacks, 8/23 non-generic replies, and eight JSON records (2 supported / 6 unsupported). Repetitions are included. These counts describe the interaction; this report uses disclosed and reproduced development cases and has no access to the full Owner transcript or sealed evaluation.

| Public probe | R22 reproduction and root cause | R23 result |
| --- | --- | --- |
| คุณ / คุณครับ | Exact addressee and optional particle; `grammar._pragmatic_clause` lacked the attention act | Exact `GET_ATTENTION`; reply invites the user to continue |
| ทำไีรได้ | NFC code points U+0E17 U+0E33 U+0E44 U+0E35 U+0E23 U+0E44 U+0E14 U+0E49. EXACT 2/0 and ORTHOGRAPHY 0/0 (attempts/readings). `spelling.Repairs.paths` had no licensed WH path | ORTHOGRAPHY 4/1. Delete U+0E35 at RAW/NFC [3,4). Both MITE and the WH variant are proposed. The ability question licenses WH and retains the missing actor. The reconstructed form is «ไร»; the selected sense has canonical «อะไร» |
| ทำอะไรได้บ้าง | `บ้าง` available as external surface only; exact fragmented readings could not compose | Grounded `QUESTION_RANGE` is licensed by the WH construction; actor remains missing |
| ผมไปห้างมาสนุกมาก, including leading space | `ห้าง` has WordNet and vocabulary recognition without a licensed destination reading in this construction. EXACT 12/0, ORTHOGRAPHY 4/0, GRAPH 38/0 | EXACT 12/1 (partial), ORTHOGRAPHY 4/0, GRAPH 38/0. «ห้าง → ล้าง» remains rejected. Affect and degree carry evidence with uncertain scope and actor |
| วันนี้ผมไปเที่ยวมา → สนุกมาก | Standalone semantic readings already existed. `experimental_context.step` appended a publication question but did not bind the two turns | Same context boundary when no published question licenses a relation. `publication.text` and `PUBLISHED_FOLLOW_UP` identify the extra text |
| ผมได้ขนมมา5ชิ้น / ผมมีขนม5ชิ้น | Reproduced separately. EXACT 4/0 and 1/0. Numerals were protected as OPAQUE; the nominal parser had no amount/classifier slot | Exact acquisition/POSSESS, SPEAKER, 5 ชิ้น. Both publish with memory `NO_CHANGE` |
| ทำอะไรให้ผมหน่อย | Ungrounded benefactive and no incomplete-request construction; EXACT 3/0, ORTHOGRAPHY 3/0 | Beneficiary SPEAKER and REQUESTED modality. Planner asks for the requested action |
| ทำอะไรได้ → ถามคุณ | Published pending question identified an addressee | Binding preserved with resolved CAPABILITY/ADDRESSEE and antecedent ID. JSON keeps initial ASK separate |
| เพราะผมขี้เกรียจครั / เพราะผมขี้เกรียจครับ | First could not form a complete repaired path. Second had one repair and was supported | Both supported. The first deletes the extra consonant at [12,13) and inserts the final particle consonant at NFC [19,19); insertion has no fabricated RAW span |
| Name assertions ending in นะ | Existing Name authorization does not treat every colloquial assertion as a write | Preserved; an opt-in confirmation proposal is documented separately |

UNKNOWN routes to bounded repair only when there is no complete exact interpretation. Recognized vocabulary and external synsets are observations unless a grounded sense or graph proof licenses a grammatical role. `ORPHAN_COMBINING_MARK` remains visible even after repair. Grammar alone cannot promote a recognized destination to an action; during development, allowing edited clauses into implicit elaboration wrongly accepted «ห้าง → ล้าง». The rule now requires unedited lexical paths. Quoted and conditional branches bypass top-level implicit elaboration. A partial affect suffix has `scope=UNRESOLVED`, `modality=UNRESOLVED`, no assigned actor, and no memory authority. Its unresolved span denotes the unfinished interpretation, including any known words within it.

## Implementation and evidence flow

```mermaid
flowchart LR
    Raw["RAW and NFC · รักษาข้อความและพิกัด"] --> Lattice["Lexical lattice · ทางแบ่งคำและ sense"]
    Resource["Grounded JSONL · หน้าที่คำและตัวจำแนกจำนวน"] --> Lattice
    Lattice --> Grammar["Shared grammar · question range, benefactive, quantity และ event"]
    Lattice -->|UNKNOWN and no complete reading| Recovery["Bounded repairs · เสนอ edits โดยไม่แก้ต้นฉบับ"]
    Recovery --> Grammar
    Lattice -->|no complete reading| Graph["Noun graph · ใช้หลักฐานเท่าที่ role อนุญาต"]
    Graph --> Grammar
    Grammar --> Decision["Arbitration · complete, partial, ambiguous และ unsupported"]
    Decision --> Planner["Response plan · ตอบหรือถามเฉพาะส่วนที่ขาด"]
    Planner --> Display["Standalone display · บริบทว่าง"]
    Planner --> Adapter["Opt-in adapter · published context และตรวจสิทธิ์ memory"]
    Adapter --> Publication["Existing publication · ส่งผลและแสดงที่มา"]
    Publication -->|เขียนเมื่อ proposal ได้รับอนุญาตและส่งสำเร็จ| State["RAM snapshot · revision และ generation"]
```

The five project senses use existing read-only snapshot APIs, including a new grounded reading on the existing «เล่ม» lexeme. The active snapshot has 269 bindings, 245 surface forms and 237 grounded senses. The noun graph and its anchors are reused. R23 introduces a grammatical role for «ให้» and «บ้าง», with no inference from unrestricted WordNet proximity. Research basis:

- Thai classifiers form a typed postnominal numeral slot. R23 uses restricted cardinals and compatibility data, keeping the numeral protected for spelling. The Thai reference grammar also separates benefactive and potential constructions; this supports keeping beneficiary, requested theme and ability as separate fields. [Royal Society of Thailand](https://www.orst.go.th/FILEROOM/CABROYINWEB/DRAWER004/GENERAL/DATA0000/00000654.FLP/html/68/) · [Cambridge reference grammar](https://assets.cambridge.org/97805216/50854/excerpt/9780521650854_excerpt.pdf)
- NECTEC's OCR study uses context to arbitrate corrections. Here exact Thai lexical evidence plus Grammar can reject a competing edit. OCR error rates and learned methods were not transferred. [NECTEC primary study](https://www.nectec.or.th/NTJ/No1/No1_full_3.html)
- Static PyBot reference at `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` uses `the_clause_ask` and `shape` to refine a weak reading while protecting an established time, amount, place or other question type. The transferable principle is to constrain a secondary reading by evidence and preserve a complete first reading. English marker patterns and focus heuristics were neither run nor copied. [Pinned PyBot clause source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py)

## Evaluation

- **RED → GREEN** Initial seven methods produced 4 failed assertions and 12 errors primarily from missing frames, edits and provenance. Two oracle symbols were corrected to the existing IDs (`LOW_MOTIVATION` and `THIRD_PARTY`); the RED evidence and behavioral requirements were kept. Final R23 group 9/9, including independent Planner and publication gates. A regression during development exposed the frozen second-person quantity negative control; the final grammar preserves it.
- **Cross-family transfer** New orthographic oracles 4/4, combining multi-window and malformed WH cases. Question range 2/2, benefactive 2/2, attention 4/4, acquisition/possession 4/4, and reported-scope negatives 4/4. Resource-only A/B changed the same runtime from 0/2 to 2/2 full quantity + response results with a local «ยางลบ» JSONL fixture; incompatible «เล่ม» remains rejected. All six publication controls in the state-preservation test leave structured memory unchanged; three exact no-overcorrection controls and one spelling-exhaustion control pass.
- **Agent exploratory after Runtime freeze** 7/8 target semantic interpretations correct (attention, orthographic WH, range, benefactive request, two counted noun families and event/affect composition). Four negative inputs were appropriately left unsupported; no false supported interpretation or accepted overcorrection in these 12 probes. «ฉันไปตลาดมาเหนื่อยมาก» was expected partial but is unsupported: «ตลาด» already has a grounded NOUN edge, and the motion destination plus trailing aspect has neither a complete reading nor the UNKNOWN-only partial gate. Within the seven successful interpretations all seven strategies matched the intended reply action on review; this is an Agent review of strategy and content, with naturalness still requiring Owner review. No results here are Human Evaluation.
- **Final text** In the interactive pipe run, the affect acknowledgment displayed `PILOT_PLAN + PUBLISHED_FOLLOW_UP` with no context origin; the explicit capability clarification published `PILOT_PLAN + CONTEXT_RESOLUTION` with a real antecedent. A standalone PARTIAL frame and a natural quantity statement produced no memory proposal. Existing explicit `จำไว้ว่า …` and corrections continue to use the R22 validation and publication path.

Fresh target cases: «คุณคับ», «อ่านไ่รดี», «ดื่มอะไรได้บ้าง», «กินอะไรให้ฉันหน่อย», «ฉันมีแก้ว ๖ ใบ», «เขาได้สมุดมา๗เล่ม», «ผมไปทำงานมาเหนื่อยมาก», «ฉันไปตลาดมาเหนื่อยมาก». Fresh negative cases: «คุณมีหนังสือ 2 เล่ม», «เขามีสมุด ๓ ใบ», «น่าจะไปตลาดมาเหนื่อยมาก», «มีขนมสองชิ้น».

## Performance and limitations

macOS / project venv, 240 warm analyses per row (six prompts × 40), p50/p95 in ms, one traced six-result batch with peak Python allocation, and process high-water RSS (decimal MB). Counts are totals for one pass across the six prompts. Stage attempts include graph work; denominator is six inputs. The small RSS difference is a process measurement, with no claim of improvement.

| Workload | R22 → R23 p50 / p95 ms | Traced peak KiB | Process max RSS MB | Candidates | Stage attempts |
| --- | --- | --- | --- | --- | --- |
| Comparable greeting, capability, clarification, outing, affect and phase ambiguity | 0.186 / 0.215 → 0.200 / 0.223 | 50.4 → 50.5 | 97.58 → 95.67 | 7 → 7 | 19 → 19 |
| R23 attention, malformed WH, range, unresolved destination, acquisition and double edit | 0.249 / 0.564 → 0.312 / 0.712 | 71.0 → 67.7 | 97.71 → 95.73 | 0 → 6 | 68 → 79 |

Two interacting errors inside a single segment remain outside the bounded one-edit windows. Classifier coverage is deliberately small, spoken numerals remain unresolved and the semantic grammar does not transfer ownership into Memory. Missing real-world answer knowledge is distinct from an unparsed request. Missing scope or a candidate budget limit cannot justify an assertion. The six prompts in each performance workload returned identical complete serialized analyses across four repeats each. Workload 1: «สวสดี», «ทำอะไรได้», «ถามคุณ», «วันนี้ผมไปเที่ยวมา», «สนุกมาก», «เริ่มวิ่งช้า». Workload 2: «คุณครับ», «ทำไีรได้», «ทำอะไรได้บ้าง», «ผมไปห้างมาสนุกมาก», «ผมได้ขนมมา5ชิ้น», «เพราะผมขี้เกรียจครั».

## Verification and inventory

- `unittest` discovery with subprocess and forbidden-path guard: **449/449** without Git (Exit 0, 3.896 s), including **127/127 Pilot**. Full Suite inventory **461 methods**, of which 12 remain for Owner's candidate worktree. The latest Owner Full Suite is still R16 **FAILED, 9 failures / 2 errors**. Source Integrity and assertions remain in place.
- `./.venv/bin/python -B -m unittest -q tests.terminal_session_live`: **4/4** (Exit 0). `pip check`: Exit 0. Protected artifacts **6/6** via SHA-256. Feedback schemas **3/3** via Ajv (4 valid accepted, 3 invalid rejected; existing v2 strictTypes warning). Production import blocker check passed. Regression includes Publication Lifecycle, contextual contracts and evaluator tests.
- Documentation Consistency and Architecture Diagram Review compared the Thai/English diagrams with source and checked four touched Markdown files, 28 scoped local links, one Python snippet and three shell snippets. Mermaid 10.9.3 parsed **21/21** repository documentation blocks in the checked Markdown scope. Linux, Windows, clean clone, GitHub rendering, Remote CI, Merge and independent evaluation remain unverified.
- Freeze fingerprints from the existing evaluator: Pilot `70adc4d1ed265473b7a03da3ee00e6bc1620360c04732ef012295b68df373ccc`, Production `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`. Verified on macOS with Python 3.14.8.
- R23 file inventory: Pilot runtime `__init__.py`, `evaluate.py`, `experimental_context.py`, `grammar.py`, `interactive.py`, `knowledge_r17.py`, `lexical_evidence.py`, `model.py`, `planner.py`, `spelling.py`; new `semantic_r23.jsonl` and `tests/test_thai_pilot_r23.py`; updated README and DESIGN; new R23 contract and report. Prior Owner R16 source-inventory evidence is preserved in DESIGN H-105.
