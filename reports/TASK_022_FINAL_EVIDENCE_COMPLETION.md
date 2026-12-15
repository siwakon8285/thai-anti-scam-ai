# TASK-022 · Final Evidence Completion

**OPEN / NEEDS_REVISION · รอ Owner verification และ independent review**

## Change Integrity

ค่า SHA-256 ของ `tests/test_thai_pilot_independent_findings.py` ตรวจจากไฟล์จริงและตรงกับค่าเดิมที่มี 64 ตัวอักษร. ตารางแสดงค่าเต็มและเพิ่ม SHA-256 ของ DESIGN ที่ขาดใน H-174. เครื่องหมาย `—` หมายถึงไฟล์เพิ่งเพิ่มใน transition นั้น. [รายงาน H-174 ที่ตรวจแก้](TASK_022_GRAPH_SEMANTIC_CONSISTENCY_REPAIR.md) · [Manifest ฉบับเต็ม](TASK_022_FINAL_EVIDENCE_SHA256.json)

| ไฟล์ / ช่วง | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `experiments/thai_pilot/noun_inference.py` · H-174 | `1511e8a1fb09165a745dcb6e2f14756befc91f502445feffa64dfbd01051252b` | `9bab6c3b12e427241f6c05b0665957b22fd3c6603e3347c804c5e200d5991e7d` |
| `tests/test_thai_pilot_independent_findings.py` · H-174 | `f14ee20ea2b1b48c07994c2211b3c49fab3e45b13e7d6cf111b240466f956353` | `5bf4632bf56290bc785cec514a87215ea4e35bc19aeae4a5845448bd2f15fcc0` |
| `DESIGN.md` · H-174 | `fdeb60093ffff0bed0bf628d17f4860e749489a009161796cdfd3e541828243b` | `d014825c92e431605769394019e14c1c1ef4474145ec95751c367de96c7b1d34` |
| `DESIGN.md` · H-175 | `d014825c92e431605769394019e14c1c1ef4474145ec95751c367de96c7b1d34` | `8166d8e22c0469f63f075ce382d9a88035522308f1523140fab2b469f35c29f6` |
| `reports/TASK_022_GRAPH_SEMANTIC_CONSISTENCY.diff` · H-174 | — | `534147a52ac83f9b4282356b9db509586d34d87b1cfb23fa21080cfbb1659a76` |
| `reports/TASK_022_GRAPH_SEMANTIC_CONSISTENCY_REPAIR.md` · H-175 | `f4ac19a0d1f182dcc4e22c8e2dfeb351c46ec5e3f5707787a3ee32f9ad9ce85a` | `2851ccf757ba8c748a4233b89b719ebc548b5838aab4283f531f1696cf155588` |

Manifest เก็บ path, `st_mode` จาก `lstat()`, kind และ content SHA-256 หรือ symlink target. ค่า hash ของรายงานฉบับนี้อยู่ใน manifest. Manifest เว้นรายการตัวเองเพื่อหลีกเลี่ยง self-reference. Inventory ครอบคลุม source, tests, datasets, docs, reports, CI และ symlinks ของ interpreter ตาม baseline. ไฟล์ที่แก้มี permission `0644`. Symlinks ของ `.venv/bin/python` และ `.venv/bin/python3` ชี้ `python3.14`; `.venv/bin/python3.14` ชี้ `/opt/homebrew/opt/python@3.14/bin/python3.14`. ทั้งสาม targets ตรง baseline. ไฟล์ปลายทางของ interpreter ยังไม่มีบนเครื่องนี้.

## Lexical Path Ownership

1. Grammar รับ lexical operands ที่ cursor เลือกจาก path. `quantity_part()` ส่ง cardinal edges และ classifier edge ชุดเดิมให้ `counted_part()` สร้าง `PhrasePart.lexemes` และคำนวณจำนวน. [Phrase construction](../experiments/thai_pilot/phrases.py#L161)
2. `issue_candidate()` ตรวจทุก lexical edge ว่า issuer ออกให้ exact TextView และ Snapshot ของ invocation. `_graph_path_issue()` ทวน exact inferred edge, witness, anchored predicate edge และ graph ก่อนตรวจว่า witness รองรับ Frame. [Registration](../experiments/thai_pilot/source_binding.py#L157)
3. `GraphEdgeWitness.supports()` ผูก THEME head กับ exact inferred edge, ตรวจ Evidence ของจำนวนกับ Frame, ทวน classifier และคำนวณค่าจำนวนใหม่. การตรวจนี้ใช้ identity ของ Evidence. Exact lexical-edge ownership ของ Quantity Part ตรวจต่อใน `validate_candidate_evidence()`. [Graph witness](../experiments/thai_pilot/noun_inference.py#L75)
4. `validate_candidate_evidence()` สร้างชุด `id(edge)` จาก `CandidateOwner.candidate.lexical_path`. `phrase_is_owned()` ตรวจ head, ทุก edge ใน `part.lexemes` และ constituents แบบ recursive. `admit_candidate()` เพิ่ม Admission receipt หลังผ่านการตรวจดังกล่าว. [Candidate evidence](../experiments/thai_pilot/assessment_binding.py#L306) · [Recursive ownership](../experiments/thai_pilot/evidence_validation.py#L171) · [Admission](../experiments/thai_pilot/source_binding.py#L224)

In-memory probe ใช้ native counted Graph-backed Assessment สองลำดับ. Positive path มี exact cardinal และ classifier edges. จากนั้นแทน edge ทีละตัวด้วย object ใหม่ที่ถือ Evidence เดิม โดยคง Candidate lexical path และ Graph witness. Registration ปฏิเสธ **4/4 แขน** ด้วย `FOREIGN_NOMINAL_EVIDENCE` (cardinal/classifier × A/B และ B/A), Exit `0` ของคำสั่ง probe. ผลยืนยัน ownership invariant ในขอบนี้. ไม่มีการเปลี่ยน executable files และใช้ Broad เดิม **442/529**, `NEW_REGRESSION=0` ตาม H-174.

## Owner Verification Instructions

รันจาก repository root ของ checkout ที่ Owner ตรวจรับ. คำสั่งเหล่านี้เป็น Owner Gate.

```bash
PY=./.venv/bin/python
"$PY" -B -c 'import sys; print(sys.version); assert sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 14, 8)'
"$PY" -B -m unittest -v tests.test_thai_pilot_independent_findings
"$PY" -B -m scripts.run_tests
```

- ตรวจ path และ SHA-256 ของ changed files เทียบ manifest ก่อน stage/commit. ตรวจ `thai_ai/` เทียบ HEAD ตาม Source Integrity เดิม ถ้า runtime source inventory ต่างจาก HEAD ให้ใช้ staged candidate commit และ detached worktree ตามขั้นตอนใน AGENTS. จากนั้นตรวจ committed checkout ซ้ำก่อน push. [Owner Source Integrity Gate](../AGENTS.md#source-integrity-ก่อน-commit-และ-push)
- ตรวจว่า Full Suite รันมากกว่าศูนย์ tests และเก็บ Exit Status, Test IDs และเหตุผลของ failure/error/skip. เทียบ `BASELINE_RED` กับรายงาน H-172/H-174 ราย ID. Full Suite ที่รันจริงอาจครอบคลุมมากกว่า Broad baseline 529 methods.
- หากแก้ interpreter หรือสร้าง `.venv` ใหม่ ให้บันทึก symlink targets ที่เปลี่ยนตามสภาพเครื่อง และทวน code/content hashes แยกจาก metadata ของเครื่อง. [Full Suite usage](../README.md#ตรวจการทำงาน)

## Remaining Gap Register

- CPython 3.14.8, Owner Full Suite, Remote CI และ cross-platform replay ยัง `NOT_TESTED`. Frozen/Broad baseline failures และ codec/historical dependencies คงสถานะเดิม.
- หลักฐาน Graph semantic consistency และ exact lexical ownership ครอบคลุม counted ACQUIRE ที่ตรวจทั้งสองลำดับ. Exact membership checks ครอบคลุม nominal constituents ใน Admission ตามซอร์ส. ผล probe รอบนี้เน้น cardinal/classifier ใน native fixture เดิม.
- TASK-022 คง OPEN ตลอด Owner และ ChatGPT independent review.
