# TASK-022-R13 · External recognition and semantic authority

## Frozen behavior

- Vendor only the owner-approved PyThaiNLP words_th.txt at 0172179933e854d47be62068131fc612ca4501ec. Verify the pinned license and published bytes before installation. The byte-exact source and manifest are authoritative. The runtime generates a sorted immutable index. It never downloads resources.
- The approved list provides L1 (surface recognition) only. L0 is absence of knowledge, L2 is a project lexical classification without grounded meaning, L3 is a reviewed sense, and L4 is observed successful composition in a named workload. No POS, sense, register or semantic role is inferred from the file.
- Preserve R12's grammatical graph, spelling candidates, protections and outcome when adding L1. Return separate evidence-bearing vocabulary alternatives and single-edit diagnostic hints. These do not enter syntax, replace text or authorize a correction. Match all TCC-aligned spans within budget and preserve project precedence for identical spans. Protect opaque names, numbers and codes. Offer hints only for an unsupported, wholly unresolved standalone word with no exact external recognition.
- Keep semantic budget failures as ABSTAIN. If external diagnostic work is cut short, discard that pass and set vocabulary_limited while preserving the already-computed semantic result.
- A/B uses identical text, budget and explicit R12 project snapshot, with external recognition disabled/enabled using analyze(..., external_vocabulary=False/True). Keep additions to reviewed project senses orthogonal. The default CLI and evaluator use R13's reviewed project additions and external list. Aggregate evaluator schema stays unchanged and its resource digest covers the new assets and policy.
- Frozen development comparison covers unknown words, overlaps, protected tokens, supported or ambiguous text, R9/R10 spelling and combinations below. Lexical improvement is measured as a reference span appearing in the observation lattice. It does not imply that the selected semantic segmentation or response improves. Use new exploratory cases only after freezing runtime and resources.

| Text | External measurement | Semantic expectation both A/B |
| --- | --- | --- |
| จักรยาน | exact L1 [0,7) | UNSUPPORTED, no accepted edit |
| เขามีโทรศัพท์ | exact L1 โทรศัพท์ | UNSUPPORTED, no possession assertion |
| นาฬิกา | exact L1 [0,6) | UNSUPPORTED; no correction |
| จักรยานต์ | L1 one-deletion hint จักรยาน | UNSUPPORTED; hint cannot authorize a frame |
| เขาล้างจาน | project uses ล้าง + จาน | SUPPORTED/WASH |
| สวสดี | existing INSERT candidate | SUPPORTED/GREET |
| ทำไรอได้ | existing boundary DELETE [4,5) | SUPPORTED/DO |
| ไปสอปมา | existing substitution to สอบ | SUPPORTED/EXAM |
| วันนี้กังวลซั่บบรึ๊บ | external recognition does not force a reading | PARTIAL/WORRY |
| อ่านข่าวได้ไหม | keep competing interpretations | AMBIGUOUS |
| ผมชื่อจักรยาน ๑๒๓ | opaque, no vocabulary evidence in the payload | UNSUPPORTED |
| พรุ่งนี้เขากินข้าว | existing TCC/roles | SUPPORTED/EAT/FUTURE |
