# TASK-022-R31 · Foundation integration and report realization

Owner confirmed `feat/v0.1-contextual-conversation` with a dirty working tree, ten unstaged files, no staged files, and existing untracked work. The audit uses the observed R30 snapshot as its baseline. Apply targeted changes on top of the existing files.

## Plan before Runtime changes

1. Trace current Production, Standalone and Experimental routes. Recheck the 18 subsystems and 17 language functions from R29/R30 against code and tests. Keep Full Suite, development, regression, exploratory and human evidence separate.
2. Freeze the expected transfer below and run it against the current Runtime. Verify both the point of information loss and unchanged scoped controls.
3. Reuse the report realizer for the selected direct frames. Rerun the same assertions, including resource-only transfer, publication and unconfirmed sink controls. Compare candidate counts, work, determinism, latency and allocation with the R30 workload.
4. Update the original Gap Register, current diagrams, README, H-119 and the R31 report with the measured scope and remaining gaps.

## Transfer evidence and oracle

`grammar._event` and candidate arbitration retain the time cue, actor, polarity, degree and modality in the selected Frame. `planner.plan` discards that detail in the generic FEEL branches or in the simple SHARE activity fallback. The same direct frame also reaches the Planner through `sufficiency.independent_focus` for a closed clause in a partial turn. `experimental_context.step` publishes the Planner output unchanged for ordinary reports. The corresponding FEEL and activity realizers already exist and work in composed clauses.

- A single selected direct FEEL/STATE with a known affect concept should use its actor, time, degree, polarity and modality when the subject is someone else, the state is past or future, or it is scoped by negation or modality. Treat the response as reported content. For an addressee, use the assistant's perspective. The current affirmative self/omitted-subject empathy and its existing published follow-up retain their role. A past speaker report may retain the empathetic strategy and its follow-up while including the time.
- A single direct SHARE activity with an explicit time and an existing report realizer should retain its actor, time and theme even without a modified or counted nominal. Existing event and nominal-specific branches take precedence. The direct and independently supported partial routes should use the same realization. The overall PARTIAL result and unresolved reference stay inspectable.
- No actor may be inferred from an unclosed affect fragment. Questions retain their question route. Quoted, hypothetical, competing, unsupported and exhausted cases retain their scope and outcome. No report authorizes a new fact or a new pending question about someone else's experience.
- Transfer across affect concepts, negative degree scope and modality, and across READ/DRINK activities. Test the Planner with a typed Frame and unrelated source text. With Python fixed, change only an in-memory JSONL affect alias and a complementary noun subtype. Compare frame semantics, provenance and response across both snapshots, then rerun the original snapshot. Test the same output through the opt-in publication adapter.

Integration controls added after the first GREEN, before correcting realization. The report route exposes three existing realization defaults. Use a composable affect stem for polarity and degree, a bare action stem where `frame.object` is absent, and neutral «จะ» for the typed INTENDED operator in the shared event realizer. Assertions require «ไม่ขี้เกียจมาก», no invented «หนังสือ» for an omitted theme, and «จะไม่เหนื่อย» without the stronger «ตั้งใจ». These controls extend the oracle without changing its earlier expectations.

## Post-freeze public exploratory oracle

| Input | Expected status, strategy and content |
| --- | --- |
| เมื่อเช้าเขาเสียใจมาก | SUPPORTED · ACKNOWLEDGE_STATE · เมื่อเช้าคนที่พูดถึงเสียใจมาก |
| เมื่อกี้คุณเบื่อมาก | SUPPORTED · ACKNOWLEDGE_STATE · เมื่อกี้ผมเบื่อมาก |
| เมื่อวานเขาไม่ได้ดื่มน้ำชา | SUPPORTED · ACKNOWLEDGE_EVENT · เมื่อวานคนที่พูดถึงไม่ได้ดื่มน้ำชา |
| เมื่อเช้าเขาอ่าน | SUPPORTED · ACKNOWLEDGE_EVENT · เมื่อเช้าคนที่พูดถึงอ่าน และไม่มีกรรมที่ระบบเติม |
| ผมไปร้อยเอ็ดมา. เมื่อวานเขาเศร้ามาก | PARTIAL · ACKNOWLEDGE_STATE · เมื่อวานคนที่พูดถึงเสียใจมาก |
| ช่วยแนะนำสมุดสีแดงหน่อย | PARTIAL · ASK_ADVICE_TOPIC · ขอหัวข้อ |
| เขาพูดว่า“เมื่อวานเขาเบื่อมาก” | SUPPORTED · ACKNOWLEDGE_SCOPED · QUOTED FEEL |
| เขาได้แมวมาสองพันตัว | ABSTAIN at max_graph_steps=1 · no selected frame |

Reusing typed realization addresses the observed handoff with no new lexical rule or public data shape. Adding surface patterns would leave the Planner defect intact. Globally turning every acknowledgment into a restatement would change requests and scoped utterances with insufficient evidence. Clark and Brennan define grounding relative to the current communicative purpose. The pinned PyBot module independently shows a last-resort response driven by established answer shape with explicit guards. This project uses selected semantic frames and independent clause evidence for its own narrow Thai realization. [Clark and Brennan](https://web.stanford.edu/~clark/1990s/Clark%2C%20H.H.%20_%20Brennan%2C%20S.E.%20_Grounding%20in%20communication_%201991.pdf) · [PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/the_shape_of_the_answer.py)
