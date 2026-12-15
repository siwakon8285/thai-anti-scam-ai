# TASK-022-R17 · Experimental context and answer knowledge proposal

## Standalone behavior

Pilot analyzes one input with an empty context. «ทำไรได้» has an unresolved actor. The clarification suggests a complete question the caller can enter in one turn. «ถามคุณครับ» addresses the program and leaves the question topic open. It supplies neither a Capability frame nor a reference to a previous reply in standalone mode.

## Proposed experimental multi-turn route

Requires Owner approval and a versioned conversation-contract amendment. Reuse the existing Session Memory, Context Adapter and Publication Lifecycle rather than inventing a second state machine.

- A caller opts into a distinct experimental route and supplies the current immutable ConversationState and TurnKey. Route eligibility and Name Memory authorization remain governed by the existing adapter.
- Use the checked read projection from `project_context`. Extend the existing typed question descriptor only after a new kind such as CAPABILITY_RECIPIENT and its allowed answer roles are agreed. The actual published clarification must identify the pending predicate, requested role, and supported referents. A response such as «ถามคุณครับ» may fill ADDRESSEE only when its pending origin is fresh and its meaning is compatible with that descriptor. A fresh complete question can stand on current-turn evidence.
- Keep prepare/accept and publication as separate transitions. The adapter owns response ticket validation. Publish a pending cue only through `record_publication` with a receipt for the accepted ticket and actual sink outcome. Failed or unconfirmed output provides no authority for a continuation. Require current session, generation, sequence and turn match; a stale or duplicate receipt leaves the snapshot unchanged.
- Reuse the existing one-content-turn freshness policy as the initial bound, with consumption, reset and invalidation through the adapter. Store typed evidence only in RAM under the existing retention rules. No automatic transcript retention or new NameFact writer.
- Before implementation, lock fixture outcomes for success, absent/stale pending, topic switch, receipt failure, cross-session injection, generation reset, duplicate receipt and a fully specified standalone question. Measure R17 standalone and the proposed route on the same prompts before changing any default. [Existing Context Adapter and Publication Contract](v0.1-context-adapter-r2-contract.md)

## Answer knowledge boundaries

| Layer | Current Pilot and proposed extension |
| --- | --- |
| Lexical | Surface and sense resources retain provenance, variants and typed roles. |
| Semantic | Grammar yields candidate and selected frames with scope and relations. WordNet contributes evidence where allowed. |
| Answer/Domain | R17 implements a narrow reviewed example table keyed by goal, concept, requested role, and scope. It gives possible options with a source ID. |
| Dialogue context | Standalone has no stored turn context. The proposed route receives a read-only checked projection. |
| Realization | Selects verbal content from frames, then realizes time, actor, direction, aspect, polarity and modality as Thai. |

For a future factual answer resource, propose stable record and source IDs, schema version, answer kind, typed subject/predicate/object, qualifiers such as time and applicability, provenance, review status, and allowed answer roles/scopes. Keep examples distinct from factual claims. The selector should expose a specific answer availability status when scope or evidence is missing. The production adapter and evaluator schemas are outside this proposed amendment.
