# TASK-022-R17 · Semantic-to-response behavioral contract

## Frozen expectations

Pilots are standalone. Compare R16 using the same text with `conversation_foundation=False` and explicit graph profile E. No previous turn or implicit pending question may supply the actor or reason. Production authorization stays at the existing boundary.

| Owner text | R16 | R17 expected meaning and reply |
| --- | --- | --- |
| ดีครับ | Unsupported | Recognize a polite social opening and respond neutrally. Bare «ดี» or a quality clause does not become a greeting. |
| สวสดี | GREET | Keep accepted INSERT, GREET and authentic RAW. |
| ทำไรได้ | Actor null, capability clarification | Preserve ambiguity and give an example of a complete standalone follow-up question. |
| ถามคุณครับ | Unsupported | ASK directed at ADDRESSEE, open floor for a question. Topic remains missing. |
| ถามคุณ | Unsupported | Same as polite form; no inferred earlier topic. |
| วันนี้ไม่ได้ไปเรียน | Negative LEARN, PRESENT, AWAY | Acknowledge the reported event preserving «วันนี้», negation and «ไปเรียน». |
| เพราะเป็นวันหยุด | Unsupported | Calendar-state reason fragment; acknowledge the stated reason without binding it to an earlier event. |
| ผมหิวข้าวมาก | Unsupported | FEEL/HUNGER/SPEAKER/HIGH; «หิวข้าว» conveys hunger without specifying rice as the desired object. |
| ไม่รู้จะกินอะไรดีช่วยแนะนำหน่อย | Unsupported | Scoped epistemic uncertainty plus EAT advice request for THEME. Give optional examples from scoped project answer knowledge. |

- Independent frames test Thai content selection and realization across speaker/third-person/missing actor, negative/positive, present/past, direction, aspect and modal scope. An addressee assertion is acknowledged as the user's report, not a physical activity claim by the bot.
- Class-based rules cover other appetite states, addressed/reported questions, standalone reasons and advice with different activity themes. Only a grounded speech act can open the floor. A verified suggestion record must match the communicative act and requested role. Generic advice without a topic asks for that topic. Scope mismatches and unknown content fail closed.
- Source rules remain untouched. Owner Full Suite status remains FAILED pending a verified rerun. Protocol 2/3 inputs, corpus licenses, protected files and frozen oracles stay unchanged.
