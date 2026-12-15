# TASK-022-R26 · Recursive phrase composition and evidence

Experimental `thai-pilot.r26.1`. Standalone and opt-in multi-turn retain their existing commands. TASK-022 unchecked and TASK-012 Manual Review Pending 32/32. [Behavioral contract](../docs/thai-pilot-r26-contract.md)

## Root causes and implementation

| Probe | R25 reproduction | R26 outcome |
| --- | --- | --- |
| วันนี้ผมไปร้านน้ำชามาเหนื่อยมาก | AMBIGUOUS. Exact lattice contains two partial parses at the same unresolved destination: «ร้าน» + «น้ำ» + «ชา» or «ร้าน» + «น้ำชา». Both identify the same scoped affect. | PARTIAL with COMPETING_CONSTITUENTS. Both lexical paths remain inspectable. Shared affect and unresolved role determine the reply |
| ผมไปโรงเรียนอนุบาลใหม่มาเหนื่อยมาก | UNSUPPORTED. The base is recognized as a full surface. Its lattice contains `เรียน/VERB`, and R25 `unresolved_nominal` accepted only NOUN and UNKNOWN. The trailing property also caused rejection | The existing vocabulary licenses a bounded headless base, with a property attached above it. The base retains component evidence and the candidate remains PARTIAL |
| ฉันมีแก้วเก่าของพี่ 2 ใบ | SUPPORTED. The lexical role is RELATION/THIRD_PARTY. The old `nominal_label` used the participant category to print a generic third person | The phrase preserves the relation marker, participant and canonical relation label. Reply uses «ของพี่» |
| ผมอ่านหนังสือของพี่ของเขา | UNSUPPORTED after a single possessor slot was consumed | A right-branching relation chain composes into the same object argument. It also transfers through the preference projection without losing the argument |

R26 extends the existing `NominalPhrase` with an indexed constituent table. It folds explicit association links bottom-up: a RELATION head may introduce another overt dependent, and a PERSON may terminate the chain. Nodes point backward to existing nodes, making the structure acyclic. A property can also attach above a headless phrase without providing a head or semantic class. Grammar charges nominal attachments to the existing composition budget; lexical path and graph budgets still apply. The implementation uses an iterative walk for realization and a flat table for JSON and semantic keys, avoiding a Python stack depth limit in these paths.

The lattice continues to hold whole-word and compositional alternatives. `_shared_partial` compares the supported frames with their evidence, acts, clause relations, remaining spans, candidate roles and outer property evidence. When all match, alternatives are exported together with the common PARTIAL result. A disagreement in supported content keeps the ambiguity. Recognized base lookups use the existing vocabulary and are cached per source span within one analysis. Arbitrary chart expansion is unnecessary for this licensed right-branching construction; the existing lattice remains the main source of combinatorial growth. No lexical exception was added for the Owner examples.

```mermaid
flowchart LR
    Lex["Lexical lattice · candidate surfaces และหลักฐาน"] --> Phrase["Recursive nominal composition · หัววลีและวลีย่อย"]
    Lex --> Headless["Bounded headless base · ขอบเขตที่ยังไม่ทราบหัว"]
    Existing["Existing vocabulary · หลักฐานการรู้จักรูป"] --> Headless
    Headless --> Phrase
    Phrase --> Event["Typed argument and event frame · ช่องกรรมและขอบเขต"]
    Event --> Relations["Clause composition · ความสัมพันธ์ระหว่างกรอบ"]
    Relations --> Decision["Candidate arbitration · คงทางเลือกและส่วนที่เข้าใจร่วมกัน"]
    Decision --> Planner["Planner · เลือกคำตอบตามหลักฐาน"]
    Planner --> Surface["Thai realization · วลีซ้อนและคำถามชี้แจง"]
    Surface --> Display["Standalone or opt-in publication · เส้นทางเดิม"]
```

`ของ` expresses multiple nominal relations in Thai corpus research, including interpersonal and part–whole relations. R26 stores the overt association and the head's lexical role, with no semantic promotion to verified ownership. Clause arbitration adopts the general principle of protecting an established reading when inspecting smaller components. Static PyBot `bot/compose/clause.py` at `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` protects established question types before applying local analysis. The Pilot uses its own lexical evidence and structural rules. [The Semantics of the Preposition khɔ̌ɔŋ in Thai](https://so03.tci-thaijo.org/index.php/jletters/article/view/110555) · [Pinned PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py)

## Evaluation

- **RED → GREEN.** Five initial methods gave seven failed assertions. A further small RED confirmed that projecting a nested theme into a preference lost its phrase, then the projection was fixed. Final R26 **9/9**. Tests cover activity, motion, counted possession, preference, property scope, two competing boundaries and four scope controls. Independently built Planner input retains the attachment without using the input text. Three publication controls leave RAM memory unchanged.
- **Resource-only:** **0/3 → 3/3** for a new compound location with elaboration, a new counted object and a new location inside a purpose construction. Accepted frames keep depth ≥3 and the reply uses the nested relation; an incompatible classifier remains unsupported. Same Python and base resources for A/B; only test JSONL changes.
- **Before/after:** Six new-workload probes go from **1 supported / 1 ambiguous / 4 unsupported** to **4 supported / 2 partial**. The existing graph and spelling gates retain unchanged authority. No accepted edit in these probes.
- **Fresh Agent evaluation:** Frozen status and reply-oracle checks matched **6/9**. «สนามกีฬาใหม่» reached SUPPORTED instead of expected PARTIAL through verified FACILITY inference over «สนามกีฬา» and the accepted property phrase. Review found evidence for this interpretation. «วันนี้ฉันไปบ้านใหม่ของเพื่อนของคุณมาเหนื่อยมาก» hit the lexical path budget and safely abstained. «คุณอ่านสมุดเก่าของพี่ของฉันไหม» remained unsupported because the grounded READ complement licensing does not include «สมุด». All four separate scope/classifier controls remained unsupported and there were no accepted orthographic edits in the 13 exploratory inputs. These are public Agent probes.
- **Integrated Pilot:** Actual opt-in pipe publication displayed the part-to-constituent index and depth 4. The shared partial remained inspectable, and «ทำอะไรได้ → ถามคุณ» used a published antecedent. No new inference from recency or implicit memory write.

Fresh targets were «เขาได้หนังสือใหม่ของแม่ของผมมา ๒ เล่ม», «วันนี้ฉันไปบ้านใหม่ของเพื่อนของคุณมาเหนื่อยมาก», «ผมอยากได้หนังสือใหม่ของน้องของเขา», «ผมอ่านหนังสือของเพื่อนของเขาได้ไหม», «ผมไม่ได้อ่านหนังสือของพี่ของเขา», «วันนี้ผมไปสนามกีฬาใหม่มาเหนื่อยมาก», «ผมไปโรงอาหารของเพื่อนมาเหนื่อยมาก», «เขามีหนังสือเก่าของแม่ของฉัน ๓ เล่มแต่ฉันเบื่อมาก», «คุณอ่านสมุดเก่าของพี่ของฉันไหม». The controls were conditional and polar variants of the sports-ground case, «ผมมีสมุดใหม่ของพี่ของเขา 2 ใบ» and «ฉันมีสมุดของคุณของเขา 2 เล่ม».

## Performance and scope

macOS, venv Python 3.14.8. Each row uses 240 warm runs (six prompts × 40), a traced batch of six results and process high-water RSS. Candidate counts and stage attempts describe one pass. Complete serialized results and trace equality matched **48/48**.

| Workload | R25 → R26 p50 / p95 ms | Peak Python KiB | Max process RSS MB | Candidates | Attempts |
| --- | --- | --- | --- | --- | --- |
| Prior greeting, capability, mixed phrase, basic count, possessor and movement | 0.222 / 0.843 → 0.229 / 0.860 | 93.5 → 93.9 | 100.43 → 100.06 | 6 → 6 | 101 → 101 |
| Competing boundaries, headless modifier, relational label and three nested phrases | 1.289 / 1.642 → 0.744 / 1.670 | 371.9 → 173.1 | 100.83 → 100.12 | 3 → 7 | 243 → 227 |

Prior workload: «สวสดี», «ทำอะไรได้», «ผมไปร้านกาแฟมาเหนื่อยมาก», «ฉันมีสมุดใหม่ 2 เล่ม», «ผมอ่านหนังสือของเขา», «ฉันไปบ้านเก่ามาเหนื่อยมาก». Nested workload: the three first audit rows, «ผมอ่านหนังสือของพี่ของเขา», «ฉันไปบ้านเก่าของแม่ของผมมา», «ฉันมีสมุดใหม่ของพี่ของเพื่อนของเขา 2 เล่ม». In a repeated-relational-head stress probe, depths 3, 4, 6 and 8 used 4, 8, 32 and 128 path attempts. The default rejected the searches for depths 10 and 12 without selecting a frame. A separate stress run with an 8192-path budget serialized depths 10 and 12 after 512 and 2048 attempts. This measures search cost, not a linguistic depth limit.

Arbitrary relative clauses, cross-turn reference from nominal evidence, recursive headless possessors, omitted association markers and unknown attachment of a classifier remain outside this implementation. Partial results cannot authorize Memory. No external resource or dependency was added. Protocol 2/3 retain their existing wire contract; extraction of nested fields for aggregate scoring would require a separate contract.

## Verification and file inventory

- Guarded unittest discovery without Git **474/474** (Exit 0, 4.003 s), including **152/152 Pilot**. Full Suite inventory **486 methods**, with 12 for Owner's candidate worktree. The latest Owner Full Suite remains R16 **FAILED, 9 failures / 2 errors**. Source Integrity and its assertions remain applicable.
- Live **4/4** (Exit 0, 0.778 s), pip check Exit 0, protected artifact SHA-256 **6/6**, and Feedback schemas **3/3** via Ajv (four valid and three invalid fixtures; existing v2 strictTypes warning). Production imports with the Pilot import blocker active.
- Documentation Consistency and Architecture Diagram Review verified the implemented paths, scope labels and commands. Mermaid 10.9.3 parsed **24/24** checked Markdown diagrams. Linux, Windows, clean clone, GitHub rendering, Remote CI, Merge and independent Owner evaluation remain unverified.
- Freeze fingerprints: Pilot `b51ab175bf99bb08587919aed314eb7fb1ab75c98d783eb9125eddfe342c4075`, Production `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`.
- R26 Pilot files: `__init__.py`, `grammar.py`, `interactive.py`, `phrases.py` and `realization.py`. Tests/documents: `tests/test_thai_pilot_r26.py`, AGENTS, README, DESIGN H-114, R26 contract and report.
