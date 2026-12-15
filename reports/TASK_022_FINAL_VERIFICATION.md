# TASK-022 · Final Verification

**READY_FOR_OWNER_VERIFICATION · TASK-022 OPEN**

ตรวจจาก repository root บน macOS 27.2.1 (26B131), Darwin arm64 ด้วย CPython 3.14.8 จาก `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14`. Focused replay ตรงกับหลักฐานเดิมทั้ง method และ subtest. ไม่พบข้อบ่งชี้ว่าต้องซ่อม Runtime เพิ่มในขอบนี้. Owner Full Suite ยังรอผลจริงจาก Owner.

## 1. Contract Adjudication

- **Cross-run.** Analysis หรือการประเมิน B1 ครั้งใหม่ออก `AssessmentProof` ใหม่ได้. Probe A/B และ B/A ได้ proof เท่ากันเชิงค่าและคนละออบเจ็กต์ โดยคง owner, Frame, clause, Relation, lexical evidence, Snapshot และ origin ที่อ้างถึง. ข้อความตอบ, basis และสิทธิ์ Publication ตรงกัน. Index ชี้ Candidate เดิมที่ตำแหน่ง 0 และ 1 ตามลำดับ. [Snapshot contract](../docs/thai-pilot-snapshot-authority-contract.md#analysis-ownership-และ-candidate-registration) · [Candidate isolation test](../tests/test_thai_pilot_snapshot_graph_repair.py#L98)
- **Within-run.** Trace ใน native SUPPORTED และ PARTIAL ยืนยันว่า Planner ส่ง final `AssessmentAdmission` ที่ selected B1 เพิ่งคืนไปยัง Publication. `Plan._assessments` ถือ proof ตัวเดิม และ Grant ส่ง exact `proof.frame` ถึง Realizer. [B1 construction](../experiments/thai_pilot/assessment_binding.py#L568) · [Publication](../experiments/thai_pilot/planner.py#L360)
- **Negative controls.** Copied owner และ equal-but-foreign Frame ตก B1. Stale attempt, new Analysis และ recompiled Snapshot ไม่รับ proof เดิม. เปลี่ยน instance หรือ authority token ใน Snapshot envelope ก็ตก Publication. Realizer ถูกเรียก 0 ครั้งในกรณีปฏิเสธ. [Session and snapshot controls](../tests/test_thai_pilot_normative_exact_wire.py#L650)
- **Trusted boundary.** เรียก private helper โดยประกอบ copied proof wrapper ที่มี binding เดิมยังให้ ACCEPTED ใน probe. จัดเป็น `OUTSIDE_TRUSTED_CONTRACT` ตาม H-178. Public Analyzer, CLI และ Session ไม่มี proof ingress. Event Grant ใช้ Candidate Admission และปฏิเสธ Frame ที่มี assessment. [Publication call graph](TASK_022_FINAL_PUBLICATION_PATH_ADJUDICATION.md#source-trace-และ-call-graph)

รัน in-memory probes ของ proof isolation และ Publication Path แยกกันด้วย absolute interpreter และ `-B -`. ทั้งสอง Exit `0` และได้ผล control ตามข้างต้น. ไม่มี Cross-run object identity requirement.

## 2. Focused Replay Results

ถอดคำสั่งจากผลตรวจ H-178 และเปลี่ยนเฉพาะ interpreter เป็น absolute path. [คำสั่งเดิมและขอบเขต](TASK_022_FINAL_PUBLICATION_PATH_ADJUDICATION.md#ผลตรวจ)

```sh
/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -B -m unittest -q \
  tests.test_thai_pilot_snapshot_graph_repair \
  tests.test_thai_pilot_normative_exact_wire \
  tests.test_thai_pilot_diagnostic_publication_separation \
  tests.test_thai_pilot_graph_authority_detached_selection \
  tests.test_thai_pilot_q2_provenance \
  tests.test_thai_pilot_r36_s2_p0_nonfrozen_fixtures
```

รันตรงได้ `Ran 65 tests`, `OK (skipped=9)`, Exit `0`. รันซ้ำด้วย `PYTHONHASHSEED=0` และ `scripts.run_tests.TestResult` ใน RAM เพื่อบันทึก IDs โดยใช้รายชื่อโมดูลในคำสั่งเดิมและปิด subprocess. ได้ 65 methods, 62 successes, 332 subtest records, 323 passing subtest records, 0 failures, 0 errors, 9 skip records, Exit `0`. เทียบ ID, occurrence และ outcome กับ H-177 lane หลังแก้ โดยจำกัดหกโมดูลเดิม ได้ removed 0 และ added 0. [Focused IDs และ raw skip reasons](TASK_022_FINAL_VERIFICATION_FOCUSED_IDS.json) · [H-177 Broad ledger](TASK_022_INDEPENDENT_REGRESSION_IDS.json)

`NEW_REGRESSION=0` ใน Focused replay นี้. Broad ก่อน/หลังใน H-177 ยัง Exit `1` และมี 82 methods ที่เป็น `BASELINE_RED` เดิม. รอบนี้ไม่ได้รัน Broad ซ้ำ. [Broad reconciliation](TASK_022_FINAL_INDEPENDENT_EVIDENCE_RECONCILIATION.md#regression-reconciliation)

## 3. Skip Adjudication

ทุก ID อยู่ใน `tests.test_thai_pilot_normative_exact_wire.NormativeExactWireTests`. ชื่อ arm ในตารางตรงกับ suffix ของ Subtest ID. ตรวจ `importlib.util.find_spec("experiments.thai_pilot.wire")` ได้ `None`. สำหรับ historical lane ไม่มี isolated Reference Runtime ที่ Owner ระบุในหลักฐานที่ตรวจรอบนี้. B-01 current-source isolation และ B-18 normative safety controls ยังมี passing subtests.

| Test / Arm | Classification | Dependency ที่ขาด |
| --- | --- | --- |
| B-01 · `authenticated historical execution` | `BLOCKED_DEPENDENCY` | Owner-designated isolated Historical Reference Runtime |
| B-02 · `proposed codec round trip` | `BLOCKED_DEPENDENCY` | Diagnostic v1 encoder/decoder |
| B-02 · `invalid UTF-8` | `BLOCKED_DEPENDENCY` | Diagnostic v1 decoder |
| B-02 · `unknown schema` | `BLOCKED_DEPENDENCY` | Diagnostic v1 decoder |
| B-02 · `duplicate key` | `BLOCKED_DEPENDENCY` | Diagnostic v1 decoder |
| B-02 · `unknown state` | `BLOCKED_DEPENDENCY` | Diagnostic v1 decoder |
| B-02 · `accepted without witness` | `BLOCKED_DEPENDENCY` | Diagnostic v1 decoder |
| B-02 · `exported authority` | `BLOCKED_DEPENDENCY` | Diagnostic v1 decoder |
| B-18 · `historical reference lane` | `BLOCKED_DEPENDENCY` | Owner-designated artifact สำหรับ Frozen historical replay |

`BLOCKED_DEPENDENCY=9`, `NOT_APPLICABLE=0`, `INTENTIONAL_SKIP=0`, `UNJUSTIFIED_SKIP=0`. ตรวจ source ของ `require_codec()` และ subtests ตรงกับเหตุผลที่บันทึก. Historical lanes ระบุ dependency ด้วย skip ตรงใน test code. การรันซ้ำเมื่อมี artifact ต้องใช้ isolated historical procedure ที่ Owner ระบุ. [B-01 และ B-02](../tests/test_thai_pilot_normative_exact_wire.py#L137) · [B-18](../tests/test_thai_pilot_normative_exact_wire.py#L711) · [Historical isolation evidence](HISTORICAL_BASELINE_ISOLATION_AND_EXACT_WIRE_CLOSURE.md)

## 4. Change Integrity Results

ใช้ SHA-256 snapshot ที่วัดไว้ก่อน H-178 ชุด 420 ไฟล์เป็นฐานเนื้อหาล่าสุดสำหรับ source. H-178 เพิ่ม report และ append ประวัติใน DESIGN จึงมี 421 ไฟล์ก่อนเริ่ม final verification. ตัดเฉพาะ H-178 appendix ใน RAM แล้ว SHA-256 ของ DESIGN prefix ตรงกับ H-177. ใช้ manifest H-175 เป็นฐาน file modes, kinds และ symlink targets รวม 436 records. ต่างด้านเนื้อหาจาก H-175 เฉพาะสี่ไฟล์ที่บันทึกใน H-176/H-178. [H-175 manifest](TASK_022_FINAL_EVIDENCE_SHA256.json) · [H-176 changes](TASK_022_SNAPSHOT_GRAPH_STRUCTURE_REPAIR.md#change-integrity) · [H-177 reconciliation](TASK_022_FINAL_INDEPENDENT_EVIDENCE_RECONCILIATION.md#change-integrity)

| ขอบเขต | สิ่งที่ตรวจได้ |
| --- | --- |
| Production Runtime | `thai_ai/` และ `run_chat.py` ตรง SHA-256 23/23 กับฐานก่อน H-178 |
| Experimental Thai Pilot | Python files ใน `experiments/thai_pilot/` ตรง 38/38 กับฐานก่อน H-178. SHA-256 ของสองไฟล์ที่แก้ใน H-176 ตรงตาราง H-176 |
| Knowledge Resources | ไฟล์ข้อมูลของ Pilot และ modules `knowledge*`, `resources`, `lexicon` ตรง 34/34 |
| Frozen Tests | Frozen S2 ที่ระบุชื่อ 11 test files และ 2 contract/oracle docs ตรง SHA-256 และ mode 13/13 กับ H-175. ไฟล์เดิมใต้ `tests/` รวมชุด Frozen อื่น ตรง 106/106 กับฐานก่อน H-178 |
| Frozen Expected Results | Expected Results ใน Frozen files ตรงทั้งไฟล์. Dataset/fixture และเอกสาร contract, test matrix, regression ที่อยู่ในขอบ inventory ตรง 56/56 |
| Development Tests | `test_development_evaluation.py`, `test_development_runner.py`, `test_run_tests.py` ตรง 3/3. Development harness ใน `scripts/` ตรง 19/19 |
| Documentation | `AGENTS.md`, `README.md` และ `docs/` ตรง 84/84. `DESIGN.md` เพิ่มเฉพาะประวัติที่ระบุ. รายงาน H-178 และรายงานตรวจรอบนี้แยกจาก source |

`lstat()` ตรง mode ทั้ง 436 records ของ H-175. `.venv/bin/python` และ `.venv/bin/python3` ชี้ `python3.14` เดิม. `.venv/bin/python3.14` ชี้ `/opt/homebrew/opt/python@3.14/bin/python3.14` เดิม. ทั้งสามมี mode `120755` และ target chain ยัง resolve ไม่ได้. จึงใช้ Python Framework สำหรับทุกคำสั่งในรอบนี้. การตรวจเป็น filesystem comparison และยังไม่มีหลักฐาน integrity ของ staged tree หรือ HEAD จาก Owner.

| หลักฐาน H-179 | SHA-256 |
| --- | --- |
| `DESIGN.md` ก่อนรอบนี้ | `a331ccde4b47ab908ba2baa4b64efdac72e6e699b451101b70f64905026b825f` |
| `DESIGN.md` หลังเพิ่ม H-179 | `0d00d9456bdc0e64ca7df6de3b4d9b835fada8cf9f522e660698a34279fb5a20` |
| `TASK_022_FINAL_VERIFICATION_FOCUSED_IDS.json` | `de7bd6cd78b34929fdf83ceec384a93500be9f2af6e8a039926d4e273a7cd1d8` |

## 5. Owner Full Suite Command

จาก repository root ของ checkout ที่ Owner ตรวจ staged inventory และ Source Integrity แล้ว ให้รันคำสั่งนี้. หาก runtime inventory ต่างจาก HEAD ให้ทำ staged candidate commit object และ detached worktree ตาม AGENTS. หลังตรวจรับและ commit ให้ทวน integrity และรันซ้ำใน committed checkout ก่อน push. Runner ตรวจ pinned hashes, exact inventory และ blob SHA-256 เทียบ HEAD. [Source Integrity Owner workflow](../AGENTS.md#source-integrity-ก่อน-commit-และ-push) · [Integrity implementation](../scripts/development_runner.py#L84) · [Suite launcher](../scripts/run_tests.py#L20)

```sh
task022_python=/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14
"$task022_python" -B -c 'import sys; print(sys.executable, sys.version); assert sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 14, 8)' &&
  "$task022_python" -B -m scripts.run_tests
```

เก็บ Exit Status และ method/subtest IDs ของ failure, error และ skip. Full Suite ครอบคลุม Development Runner และมีขอบต่างจาก Focused replay. Codex ไม่รัน Full Suite เพราะ Development Runner tests เรียก Git.

## 6. Remaining Gap Register และ Documentation Closing Gate

- `BLOCKED_DEPENDENCY` 9 subtests ตามตาราง. Historical Reference Runtime และ diagnostic v1 codec ยังไม่มีหลักฐานจากการรันจริง.
- `BASELINE_RED` ใน Broad และ Frozen compatibility สืบทอดจาก H-177. Owner พิจารณาตาม ledger เมื่อมี Full Suite output. `NEW_REGRESSION=0` เฉพาะขอบ Focused ที่ replay.
- `NOT_TESTED` Owner clean checkout Full Suite, Remote CI, Linux, Windows, live Terminal/TTY, Mermaid rendering, Held-out และ Human Evaluation. Commit/Push readiness และ Merge รอหลักฐาน Owner.
- ตรวจ AGENTS, README, DESIGN และเอกสาร TASK-022 ล่าสุด. ทวน static Mermaid structure และเส้นทาง Producer/Analyzer, Candidate Admission, selected B1, Frame Grant และ delivery เทียบกับซอร์ส. README smoke จาก absolute interpreter ผ่าน Production Engine, Name Memory, Pilot multi-frame, independent PARTIAL และ OOV denials. `python3.14 -B -m experiments.thai_pilot --help` ยืนยัน CLI options. การติดตั้งใน venv และ live Terminal คง `NOT_TESTED`. Runtime data flow เดิมจึงคงแผนภาพ README และ DESIGN.

## 7. Final Recommendation

**READY_FOR_OWNER_VERIFICATION.** ผล Focused ตรงหลักฐานเดิม, ไม่มี unjustified skip และ exact selected B1 proof handoff ตรงสัญญาในขอบที่ตรวจ. ส่ง Owner รัน clean-checkout Full Suite และส่ง ChatGPT ตรวจรับ. TASK-022 คง OPEN และคง unchecked ระหว่างรอหลักฐาน. รอบนี้เพิ่มเฉพาะรายงาน, Focused ID evidence และ Development History.
