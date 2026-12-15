# TASK-022 · Final Independent Evidence Reconciliation

**OPEN / NEEDS INDEPENDENT REVIEW**

ยืนยัน Change Integrity, ผลเทียบ Broad ราย ID, Snapshot authority, Candidate Isolation และ adjacency ในขอบที่ตรวจบน CPython 3.14.8, macOS 27.2.1 arm64. เงื่อนไขให้ `AssessmentProof` เป็นออบเจ็กต์ตัวเดียวข้ามการประเมิน A/B กับ B/A **ไม่ผ่าน**. แต่ละการประเมินสร้าง proof ใหม่พร้อม exact owner, Frame และหลักฐานชุดเดิม. การส่งต่อ proof ใน B1-to-Publication ครั้งเดียวรักษาออบเจ็กต์เดิม. หยุดที่การตรวจรับเพื่อให้ Owner และ ChatGPT ตัดสินเกณฑ์นี้.

## Change Integrity

ตัวเลข **412/416** หมายถึง 412 ไฟล์เดิมที่ SHA-256 ตรงกัน จาก inventory ก่อน H-176 จำนวน 416 ไฟล์. อีก 4 ไฟล์เดิมเปลี่ยนเนื้อหา. H-176 เพิ่ม 2 ไฟล์ จึงมี 418 ไฟล์หลังซ่อมและ 6 changed paths. รอบ H-177 เพิ่มเฉพาะหลักฐาน 2 ไฟล์และบันทึก Development History ใน `DESIGN.md`. เมื่อรวม H-177 มี 420 ไฟล์ใน inventory เดียวกันและ 8 changed paths จากก่อน H-176. ไม่มีไฟล์หาย. [รายงาน H-176](TASK_022_SNAPSHOT_GRAPH_STRUCTURE_REPAIR.md#change-integrity)

| Path | SHA-256 ก่อน H-176 | SHA-256 หลัง H-176 | Mode ก่อน → หลัง |
| --- | --- | --- | --- |
| `DESIGN.md` | `8166d8e22c0469f63f075ce382d9a88035522308f1523140fab2b469f35c29f6` | `153d9cb41679a3617bc057bb2ff10764d32af785969208d2970aa0f7b017366d` | `100644 → 100644` |
| `README.md` | `58caab44a85a2512ee401465fa197ea85ae437763edd8143a0ef9b87830da123` | `68ce6661fbd39b7852767248c1c6e3c1ea1592dd3b787cdc1677ff8816b800f5` | `100644 → 100644` |
| `experiments/thai_pilot/__init__.py` | `fbf5c0c41a62c7b78a533db73cefc413fdabe23c046d19403796026650337c2d` | `106e736e07c39fd3dc5ef476640d2fd96bd5a05d407d1cbacffd30c1062351d0` | `100644 → 100644` |
| `experiments/thai_pilot/source_binding.py` | `89682a59bb0fb39f4823324bacac7d49816465d91fff16379924f2de08ace748` | `5f016af5774d43cb3597f4f4a588786327c1f7b6e8a6481c0f505761c1dd4cd7` | `100644 → 100644` |
| `tests/test_thai_pilot_snapshot_graph_repair.py` | เพิ่มใหม่ | `6466c091132a98a88e02a226f693245b1dae6e35ebf1dace0c317464bb8c5929` | `— → 100644` |
| `reports/TASK_022_SNAPSHOT_GRAPH_STRUCTURE_REPAIR.md` | เพิ่มใหม่ | `4d39824f28f5e59bcda1a9e1e418bdeac79a5b840b6277bc8c825618cde0c515` | `— → 100644` |

| Path ที่เปลี่ยนใน H-177 | SHA-256 ก่อน H-177 | SHA-256 หลัง H-177 | Mode ก่อน → หลัง |
| --- | --- | --- | --- |
| `DESIGN.md` | `153d9cb41679a3617bc057bb2ff10764d32af785969208d2970aa0f7b017366d` | `91636614870c56519da828ad95c6d2b32b24a2c3a38b44f7ada6e172c40c4f07` | `100644 → 100644` |
| `reports/TASK_022_INDEPENDENT_REGRESSION_IDS.json` | เพิ่มใหม่ | `96ccda83335daac5d6ca86139a1f4774b1ece825f94311d1eb1ff1589145780a` | `— → 100644` |
| `reports/TASK_022_FINAL_INDEPENDENT_EVIDENCE_RECONCILIATION.md` | เพิ่มใหม่ | เว้น checksum ของไฟล์ที่บรรจุตาราง | `— → 100644` |

เทียบ `Path.lstat().st_mode` กับ H-175 manifest ครบ 436 records ตรงกันทั้งหมด. `.venv/bin/python` และ `.venv/bin/python3` ยังชี้ `python3.14`. `.venv/bin/python3.14` ยังชี้ `/opt/homebrew/opt/python@3.14/bin/python3.14`. ทั้งสามมี mode `120755` เดิมและปลายทางยัง resolve ไม่ได้ใน checkout นี้. ใช้ system CPython 3.14.8 ที่ตรวจเวอร์ชันแล้ว. [H-175 metadata manifest](TASK_022_FINAL_EVIDENCE_SHA256.json)

เทียบ SHA-256 กับ filesystem inventory ก่อน H-176 จากการตรวจครั้งก่อน. ไฟล์เดิมใต้ `tests/` ตรง 105/105 รวม Frozen Tests และ Expected Results ที่อยู่ใน test code. Dataset, fixture และเอกสาร contract, test matrix และ regression ที่เลือกเทียบเพิ่มตรง 56/56. ตรวจด้วย `python3 -B -` และ `hashlib.sha256` ได้ Exit `0`. ขอบ inventory นี้ยืนยันเนื้อหาไฟล์ใน workspace. สถานะ tracked/staged และ Source Integrity เทียบ HEAD ยังรอ Owner.

## Regression Reconciliation

เปรียบเทียบ Test ID, Subtest ID และลำดับ occurrence เดียวกันใน fresh processes ด้วย `PYTHONHASHSEED=0 python3 -B -`. Baseline สร้าง source ก่อนซ่อมของทั้งสองโมดูลใน RAM และยืนยัน SHA-256 เต็มไฟล์กับค่าก่อน H-176 ก่อนโหลด function เดิม. รอบหลังใช้ source ปัจจุบัน. ค้น `test_*.py` ด้วย `unittest` และตัด Development Runner tests ที่เรียก Git ออกจากทั้งสองรอบ. Lane ก่อนซ่อมตัดโมดูลใหม่ 5 methods ตาม inventory เดิม. Wrapper อนุญาตเฉพาะ Python subprocess ที่ชุดตรวจใช้. [Ledger ราย ID ทั้ง 4,917 records](TASK_022_INDEPENDENT_REGRESSION_IDS.json)

| กลุ่ม | Test methods | Subtest records | รายละเอียด |
| --- | ---: | ---: | --- |
| Existing PASS | 765 | 3,854 | PASS เดิมครบทุก ID |
| Recovered PASS | 0 | 0 | ไม่มี existing RED เปลี่ยนเป็น PASS |
| Existing BASELINE_RED | 82 | 152 | มี 25 direct failure/error records เพิ่มในระดับ method รวม 177 records. 27 IDs เปลี่ยนจาก `KeyError: 0` เป็น `ValueError: invalid_lexical_lattice: missing adjacency at offset 0` และคงสถานะ ERROR |
| NEW_REGRESSION | 0 | 0 | ผล method, subtest, failure/error และ skip เทียบแล้วไม่มี ID เก่าตกใหม่หรือหายไป |
| Newly Added Tests | 5 | 16 | ทุก ID ใน `tests.test_thai_pilot_snapshot_graph_repair` ผ่านใน lane หลัง |
| Existing SKIP | 6 | 9 | 3 direct skip records และ 9 subtest skip records |

Broad จริงในรอบนี้ก่อนแก้ **853 methods, 112 failures, 65 errors, 12 skip records, Exit 1** และหลังแก้ **858 methods, 112 failures, 65 errors, 12 skip records, Exit 1**. ตัวเปรียบเทียบ ledger ได้ Exit `0` เพราะไม่พบ NEW_REGRESSION. `RED → GREEN` ของเทสต์ใหม่ใน H-176 มาจาก test-first replay แยก จึงอยู่ใน Newly Added Tests ของ Broad.

## Snapshot, Proof และ Candidate Isolation

| Control | ผลตรวจซ้ำ |
| --- | --- |
| P0-C14 | Positive 6/6 จาก 3 roles × fragment ก่อน/หลัง focus ใช้ owner ต้นทางและคง OOV. OOV gap 6/6 คืน `SOURCE_GAP` และไม่มี receipt. Intake A/B และ B/A 12/12 คง exact Frame และ OOV ของ valid reading |
| P0-A08 | Predicate จาก snapshot ที่ digest เท่ากันและ authority คนละ instance ตก `FOREIGN_LEXICAL_PATH` 6/6. Intake A/B และ B/A 12/12 คง valid Frame |
| Missing binding | สร้าง origin ใหม่จาก view เดิมซ้ำ 6/6 ได้ `SNAPSHOT_BINDING_MISSING`, ไม่มี proof และไม่มี receipt |
| FGI-P01 | Native positive ใช้ทะเบียนต้นทาง. Relabeled role, invalid coverage และ copied Relation คืน `ROLE_NOT_LICENSED`, `SOURCE_GAP` และ `FOREIGN_RELATION` ตามลำดับ. Foreign peer จากอีก Analysis คืน `STALE_INVOCATION`, ไม่มี proof สำหรับ selection ของ A |
| Legacy fixtures | P0-C14 มี 2 B1 errors, P0-A08 มี 3 B1 errors และ FGI-P01 positive เดิมมี 1 failure. ทั้งหก subtest IDs เป็น Existing BASELINE_RED |

ใช้ `is` ตรวจ `Analysis._sources.origin`, exact TextView, compiler snapshot และ authority token เทียบกับ `SnapshotEnvelope` และ `AssessmentProof.resolve("knowledge.snapshot")`. ตรวจ exact CandidateOwner ใน invocation และ Frame/Relation/cue ย้อนถึง lexical path ที่ issuer รับรอง. Admission receipt ใช้ membership ของ exact CandidateOwner ใน `_Invocation.admitted` ซึ่งเป็น `WeakSet`. สำเนา owner ตก membership check. [Receipt และ owner lookup](../experiments/thai_pilot/source_binding.py#L190) · [B1 provenance](../experiments/thai_pilot/assessment_binding.py#L504)

FGI-P01 A/B และ B/A ส่ง Candidate เดิมใน exact AnalysisOrigin. Index ชี้ A ที่ตำแหน่ง **0** และ **1** ตามลำดับ. Exact Frame ถึง Realizer ครั้งเดียวต่อ order และ Grant ใช้ owner เดิม. Proof ทั้งสองเท่ากันเชิงค่า และอ้าง Frame, Act, Relation, cue, lexical slots และ owner ต้นทางเดียวกัน. ผล `proof_ab is proof_ba` เป็น `False` เพราะ B1 สร้าง `AssessmentProof` ต่อการเรียก. ตรวจแยกใน handoff เดียวแล้ว `Plan._assessments[0].proof is admission.proof` เป็น `True`. ผล probe ทั้งสองคำสั่ง `python3 -B -` ได้ Exit `0` โดย assert invariant ตามขอบนี้. หาก acceptance ต้องการ identity ข้ามการประเมิน เงื่อนไขข้อนั้นยังไม่ผ่าน. [Proof creation](../experiments/thai_pilot/assessment_binding.py#L573) · [Publication handoff](../experiments/thai_pilot/planner.py#L360)

## Graph Structure

`build_lattice()` ออก dictionary ของ NFC offsets ไปยัง tuple ของ Lexeme. Protected token ข้าม interior offsets. ตรวจ valid sparse adjacency และ list compatibility. สำหรับ `"  XYZซซ ผมไม่ดี. ABC  "` ได้ NFC OOV runs `((0, 5), (15, 18))`. เคารพ protected span, known-word interior และช่องว่าง. Empty source กับ `{}` ให้ `()`. Nonempty source กับ adjacency ว่าง, empty bucket, edge เข้า protected interior, self-loop และ missing successor คืน explicit `ValueError` ทั้ง 5 controls ของ probe. Frozen `({}, path)` stubs จึงยังเป็น structural errors ที่เห็นใน ledger. `_uncovered()` ตรวจ topology ก่อนคำนวณ coverage โดยไม่มี broad exception handler หรือเติม OOV ทดแทน graph ที่เสีย. ข้อสรุปนี้ครอบคลุม consumer สำหรับ coverage. `paths()` ยังใช้สัญญาว่า Producer ให้ edge ที่เดินหน้า. [Producer](../experiments/thai_pilot/lexicon.py#L98) · [Coverage consumer](../experiments/thai_pilot/__init__.py#L194)

Focused replay ของ repair, Non-Frozen P0 และ Normative Exact Wire ตามคำสั่งด้านล่างได้ **34 methods, 31 successes, 0 failure, 0 error, 9 skip records, Exit 0**. Skips อยู่ในสาม methods และมาจาก Historical Reference Runtime และ diagnostic codec. README usage/scope และแผนภาพ architecture ที่เกี่ยวข้องตรง source path ที่ตรวจ. Mermaid rendering, Production live Terminal, Linux และ Windows ยัง `NOT_TESTED` ในรอบนี้.

## Owner Clean-Checkout Verification

ใน checkout ที่ Owner ทวน staged inventory และ Source Integrity ตาม AGENTS แล้ว ให้รันจาก repository root. หาก Runtime inventory ต่างจาก HEAD ให้ตรวจ candidate tree ใน detached worktree ตามขั้นตอน Owner ก่อน แล้วรันซ้ำใน committed checkout เมื่อได้รับอนุมัติ. [Owner Source Integrity](../AGENTS.md#source-integrity-ก่อน-commit-และ-push)

```sh
python3 -B -c 'import sys; print(sys.version); assert sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 14, 8)'
python3 -B -m unittest -v tests.test_thai_pilot_snapshot_graph_repair tests.test_thai_pilot_r36_s2_p0_nonfrozen_fixtures tests.test_thai_pilot_normative_exact_wire
python3 -B -m scripts.run_tests
```

เก็บ Exit Status และ method/subtest IDs ของ failure, error และ skip เพื่อเทียบรายการ H-177. Full Suite รวม Development Runner และมี inventory ต่างจาก Broad. หากต้องตรวจ identity ให้ใช้ผล B1 ภายในการประเมินครั้งเดียวแยกจากการเรียกซ้ำ A/B และ B/A. หยุดตรวจรับหากผลขัดกับ ledger หรือเกณฑ์ identity ที่ Owner อนุมัติ. Owner Full Suite, Remote CI, Commit/Push readiness และ Merge ยังรอหลักฐานจริง. TASK-022 คง OPEN.
