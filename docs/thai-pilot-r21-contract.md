# TASK-022-R21 · Pragmatic composition and structured memory prototype

## Transfer evidence

R20 uses PERSON and surface register but has no data-backed readings for several informal pronouns, no targeted interpretation of address forms, and no scoped representation of taboo use. Extend the Pilot lexical snapshot and grammar, reusing the same actor, argument, quoted-clause and response machinery. Retain case locality and evidence, with no inference of anger, affection, familiarity, or abuse target from lexical register alone. Keep immutable Session/Conversation APIs and authorized NameFact transitions unchanged.

### A · Pilot pragmatics

- PERSON forms use grounded participant role plus register. «มึง» is addressee in direct grammatical subject position and «กู» is speaker. «แก» has competing direct addressee and third-person readings. An isolated pronoun has no predicate. PARTICLE/expressive behavior and spelling safeguards remain in place.
- A typed prefix + addressable epithet creates address evidence. A delimited initial vocative can supply an address channel to a following complete clause without filling its subject. An isolated epithet/expletive/literal-possible token yields a neutral clarification with no grounded target or emotion. A literal lexical-only sense stays diagnostic. «โง่/บ้า» in a licensed explicit-subject evaluative clause produces a reported evaluation with polarity, not an assistant endorsement.
- A grounded pre-affect intensifier adds degree EXTREME and separate register evidence. Quoted and hypothetical evidence preserves scope; quoted speaker/addressee does not resolve to current participants. Copula + human WH in a direct subject question uses IDENTITY, and addresses the assistant only when ADDRESSEE is supported.
- Pragmatic notes explain register, grammatical roles and target where licensed. Planner prioritizes selected content and uses neutral responses. No automatic mirroring of coarse forms, moral judgment, sentiment classification or new writes.
- Test family transfer through identity, report, phase/activity, affect, negation, desire, standalone fragments and competing roles. Local PERSON aliases must link to existing grounded sense and pass conflict validation. Preserve RAW/NFC, specificity and budget; keep frozen evaluator schema.

### B · Standalone typed memory prototype

No text parser, CLI route, persistence, transcript, Production dependency on the prototype, or new authority to change NameFact. Use application-issued typed Command with a scoped TurnKey; SessionVersion represents prototype revision only. Key identifies exact owner, stable entity ID, and predicate. Owner and session identity differ. Caller selects explicit owner and scopes available ownership to the prototype principal. Never transfer facts across sessions. A reference lookup over committed keys requires a predicate and owner, plus optional explicit entity; multiple results are ambiguous.

| Operation | Preconditions and effect |
| --- | --- |
| SET | Explicit-owned, direct, positive, ASSERTED claim; insert typed key/value when absent. Same value returns NO_CHANGE. Different value returns CONFLICT without overwrite. Facts separate temporal/provenance fields from current quantity; EVENT and PLAN use separately typed keys. Identity name remains reserved. |
| READ | Exact owned key and fresh turn. Return FOUND / UNKNOWN without mutation. |
| INCREASE, DECREASE | Direct authorized claim, matching key, expected prior fact revision, same unit, known nonnegative bounded counts. No underflow, default zero, negative amounts or unit coercion. |
| CORRECT | Direct positive authorizing claim against expected fact revision; keep type and unit. Correct across supported key types using common machinery. |
| CONFIRM | Explicit confirmation of matching pending key, exact value and expected revision via caller's confirmation evidence. Generic ACK grants no write. |
| RETRACT | Explicit claim at expected revision; remove precisely that key. |
| SIMULATE | Preview valid arithmetic for an owned exact key; hypothetical operand allowed on this path; never commits. |
| NO_CHANGE | Return unchanged snapshot for idempotence, malformed, stale, scoped or unconfirmed mutations as appropriate. |

Preparation returns immutable preview/proposal bound to exact snapshot and turn. Commit recomputes transition and requires matching synthetic publication receipt and successful outcome. Failure, stale or cross-session proposal leaves original snapshot intact; reset increments generation and clears prototype facts. Production NameFact commit already occurs at turn acceptance, while Production pending reply context requires actual publication. Prototype waits for simulated success for transactional experiments. Future route must explicitly decide whether/how to bind typed grants to the existing checked acceptance, publication and reset mechanisms. No default route change until Owner approves this integration contract.

Oracle: [pragmatics](../tests/test_thai_pilot_r21.py) and [memory](../tests/test_structured_memory_r21.py), created before runtime changes. Public suites and predeclared resource-only comparisons do not replace sealed Owner evaluation.
