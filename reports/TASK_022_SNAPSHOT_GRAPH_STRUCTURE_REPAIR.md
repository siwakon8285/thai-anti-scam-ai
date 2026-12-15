# TASK-022 · Consolidated Snapshot Authority & Graph Structure Repair

**OPEN · รอ Owner และ ChatGPT ตรวจรับ**

## Root cause และขอบเขตการซ่อม

1. **Snapshot และ proof.** Compiler finalize และออก authority ต่อ exact snapshot. Analyzer ผูก TextView และ Turn ใน `begin_analysis()` แล้วออก Lexeme ให้ TextView กับ snapshot นั้น. Registration ตรวจ exact path และลงทะเบียน CandidateOwner. Preflight ตรวจโครงสร้างและ evidence แล้วเพิ่ม Admission receipt. B1 สร้าง AssessmentProof และ Planner ทวน exact owner, snapshot, Frame และ S/R/B/C ก่อนให้ Publication Grant. [Snapshot issuance](../experiments/thai_pilot/knowledge.py#L503) · [Registration](../experiments/thai_pilot/source_binding.py#L177) · [Assessment admission](../experiments/thai_pilot/assessment_binding.py#L504) · [Publication](../experiments/thai_pilot/planner.py#L360)
2. **Fixture สูญ authority.** P0-C14 และ P0-A08 เก็บเพียง view และ candidate จากผลจริง จากนั้นลอง B1 ผ่าน `AnalysisOrigin(source, None)` ที่สร้างใหม่. FGI-P01 positive ก็ capture ด้วย origin ใหม่แม้ยังถือผลเดิม. `AnalysisSources.capture()` เก็บ assessment เพื่อ diagnostics ได้ แต่ไม่ bind origin ใหม่ให้ view ที่เคย bind แล้ว. Frozen multi-frame, independent boundary, shared PARTIAL และ stale registration หลายกรณีใช้ Lexeme ที่สร้างเอง อีกทั้ง fragment แบบ OOV ล้วนไม่มี role license. `NoneType.owner` ใน stale-registration และ positive checks จึงเกิดหลัง Admission คืน `proof=None`. การ dereference ใน Fixture เป็นอาการปลายทาง. [P0 fixture](../tests/test_thai_pilot_r36_s2_p0_fragment_contract.py#L106) · [FGI-P01](../tests/test_thai_pilot_foundation_integrity.py#L231) · [Frozen evidence fixtures](../tests/test_thai_pilot_r36_s2_evidence_repair.py#L21)
3. **Selection ปฏิเสธ valid owner ทั้งชุด.** `AnalysisSources.select()` เทียบจำนวนทะเบียนทั้งหมดกับจำนวนที่ index ได้เฉพาะ origin ปัจจุบัน. Foreign registration เพียงรายการเดียวทำให้ selection ว่างทั้ง A/B และ B/A แม้ valid Candidate มี receipt ของตัวเอง. ซ่อมให้ตรวจต่อ Candidate ด้วย exact origin และ object identity. ทะเบียนซ้ำยังทำให้ Candidate รายที่ขัดกันไม่มีสิทธิ์เลือก. `_result()` คง original index ของ valid Candidate และ Planner ยังคงตรวจ Admission และ Publication ตามเดิม. [Selection](../experiments/thai_pilot/source_binding.py#L329)
4. **Graph contract.** `build_lattice()` ส่ง `dict[int, tuple[Lexeme, ...]]` ที่มี bucket ตาม NFC lexical boundaries และข้าม offset ภายใน protected spans. Frozen fixtures บางชุดแทนผล Producer ด้วย `({}, path)` แล้ว patch `paths()` ให้เดินได้. เมื่อ candidate ทั้งหมดตก Registration จึงไปถึง `_uncovered()` และพบ `KeyError: 0`. Consumer ตรวจ bucket ที่ 0 สำหรับข้อความไม่ว่าง ตรวจ nonempty ordered buckets, ตำแหน่งเริ่ม, การเดินหน้า และ successor ของทุก edge. รองรับ tuple จาก Producer และ list จาก consumer contract เดิม. Graph ผิดโครงสร้างให้ `ValueError: invalid_lexical_lattice` ที่ระบุ offset. Graph ถูกต้องยังเดิน longest path และรวมเฉพาะ UNKNOWN/OPAQUE ที่ติดกัน โดยคงพรมแดน lexical/spacing. [Producer](../experiments/thai_pilot/lexicon.py#L98) · [Consumer](../experiments/thai_pilot/__init__.py#L194) · [Frozen graph stub](../tests/test_thai_pilot_r36_s2_final_integrity.py#L22)

การซ่อมเป็น structural transfer ระหว่าง role families และคนละลำดับ Candidate. ใช้การยืนยันจาก exact origin กับ issuer ledger ที่มีอยู่แล้ว. การอนุมาน authority จาก digest หรือ rebind จาก view จะเปิดให้ proof จากต่าง Analysis เข้า Selection ได้. การเติม bucket ด้วย default UNKNOWN จะกลบปัญหาของ Producer และเปลี่ยนความหมายของ coverage. ไม่มีการปรับกฎภาษา lexicon, search budget หรือ source of evidence. PyBot revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ให้ตัวอย่างตัดสิทธิ์ proposal เป็นรายรายการใน routing ส่วน exact Snapshot/RAW-NFC evidence เป็นสัญญาของโครงการ. เอกสาร Python ยืนยัน semantics ของ weak registry และ object identity. [PyBot arbiter source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py) · [Python weak references](https://docs.python.org/3.14/library/weakref.html) · [Python identity comparisons](https://docs.python.org/3.14/builtins/stdtypes.html#comparisons)

## Positive, negative และ RED → GREEN

| Test ID / Control | ก่อน → หลัง | หลักฐานที่ตรวจ |
| --- | --- | --- |
| `test_fgi_p01_foreign_registration_cannot_veto_valid_projection` | 2 RED → 2 GREEN | Exact proof owner และ Frame เดิมถึง Realizer ครั้งเดียวทั้ง A/B และ B/A. Original index คือ 0 หรือ 1 ตามตำแหน่ง A. Stale B คืน `STALE_INVOCATION` และไม่มี proof. |
| `test_graph_invalid_adjacency_is_rejected` | 8 RED → 8 GREEN | Missing start/successor, empty/wrong-type bucket, wrong edge start, protected interior, invalid alternate branch และ end เกินข้อความ. |
| `test_graph_valid_sparse_lattice_keeps_unknown_runs_and_boundaries` | PASS → PASS | Native Producer, protected interior, unknown run, whitespace, known lexical boundary, list compatibility และ empty source. |
| `test_p0_c14_and_a08_use_the_issued_owner_and_reject_mutations` | 6 PASS → 6 PASS | 3 roles × fragment ก่อน/หลัง focus. B1 ใช้ snapshot และ owner เดิม. แยก OOV gap และ borrowed predicate จาก snapshot ที่ digest เท่ากัน. ตรวจ 24 intake arms (3 roles × 2 ตำแหน่ง × 2 mutations × 2 ลำดับ). |
| `test_duplicate_registration_for_the_same_record_remains_ineligible` | PASS → PASS | Candidate ที่ทะเบียนซ้ำไม่มีสิทธิ์เลือก. |
| NF-A06, NF-H01, B-10, B-11, B-12, B-16, B-17 | PASS → PASS | Snapshotless/missing/stale controls, licensed independent boundary, exact shared PARTIAL owners, multi-frame proof พร้อม ABSTAIN และ publication ของ exact Frame. |
| Frozen/legacy P0-C14, P0-A08, FGI-P01, independent boundary, shared PARTIAL, multi-frame, missing/stale registration | BASELINE_RED → BASELINE_RED | C14 มี 2 และ A08 มี 3 B1 fixture errors เดิม. FGI-P01 positive เดิมยังตก ส่วน native positive ใช้ทะเบียนจริง. ไม่มีการแทนที่หรือแก้ expected results เดิม. |

รัน `python3 -B -m unittest -v tests.test_thai_pilot_snapshot_graph_repair` ก่อนแก้ Runtime ได้ Exit `1`, 5 methods และ RED ตามที่บันทึกไว้. รอบแรกของ Broad พบว่า strict tuple-only เพิ่ม error ใน Fixture S2-M07 ที่ใช้ list adjacency. ตรวจโครงสร้างแล้วรองรับ list ใน contract และเปลี่ยน wrong-bucket-type ของ **เทสต์ใหม่** ไปใช้ dictionary. Replay ของ oracle สุดท้ายด้วย bodies เดิมใน RAM ได้ Exit `1`, 6 failure records + 4 error records. Runtime ฉบับสุดท้ายผ่าน 5/5, Exit `0`. การทดลองแรกที่ใส่ self-loop ใน malformed graph ค้างที่ consumer เดิมและยุติเฉพาะ process ของการทดลอง. ใช้ edge เริ่มผิดแต่เดินหน้าใน RED replay เพื่อวัดผลได้โดยไม่ค้าง. [New controls](../tests/test_thai_pilot_snapshot_graph_repair.py)

## Regression บน CPython 3.14.8

ทดสอบจาก repository root บน CPython 3.14.8, macOS 27.2.1 (26B131), Darwin arm64.

| ชุดตรวจ | Methods / Success | Failure / Error / Skip records | Exit |
| --- | --- | --- | --- |
| Focused สุดท้าย | 81 / 78 | 0 / 0 / 9 | 0 |
| Broad ก่อนแก้ | 853 / 765 | 112 / 65 / 12 | 1 |
| Broad หลังแก้ | 858 / 770 | 112 / 65 / 12 | 1 |
| Development Runner และ report tests แบบจำลอง transport | 12 / 12 | 0 / 0 / 0 | 0 |

Focused ใช้ `python3 -B -m unittest -v` กับ modules ด้านล่าง. นับ methods ที่เข้า `addSuccess` โดยตรง. Focused มี 9 skip records ภายใน 3 methods. ตัวเลข 72 ใน progress เป็นการหักจำนวน skip records จาก methods. ค่าที่นับจากผลจริงคือ **78**.

```text
tests.test_thai_pilot_snapshot_graph_repair
tests.test_thai_pilot_r36_s2_p0_nonfrozen_fixtures
tests.test_thai_pilot_normative_exact_wire
tests.test_thai_pilot_graph_proof_ownership
tests.test_thai_pilot_graph_authority_detached_selection
tests.test_thai_pilot_event_evidence_isolation
tests.test_thai_pilot_independent_findings
tests.test_run_tests
```

Broad ใช้ `python3 -B -` กับ `unittest.defaultTestLoader.discover("tests", top_level_dir=".")` โดยตัด `tests.test_development_runner` ออกทั้งหมด. Wrapper อนุญาตเฉพาะ subprocess ของ Python จาก tests ที่ตรวจแล้ว. มีรอบก่อนแก้จากไฟล์จริง และ deterministic replay ด้วย `PYTHONHASHSEED=0 python3 -B -` ที่ใส่ bodies เดิมของสองจุดซ่อมใน RAM สำหรับ baseline และใช้ Runtime จริงสำหรับหลังแก้. เทียบ method และ subtest IDs จาก `addSuccess`, `addSubTest` รวม failure/error/skip records. มี PASS เดิมครบทุก ID, เพิ่ม 5 methods และ 16 passing subtest IDs. `NEW_REGRESSION=0` ในชุดที่เทียบ. 27 error records เดิมเปลี่ยนจาก `KeyError: 0` เป็น explicit invalid-lattice error เนื่องจาก Fixture ส่ง adjacency ว่าง. จำนวนและ IDs ของ failure/error/skip เดิมตรงกัน. Broad ยัง Exit `1`.

## Development Runner และ Owner Gate

`_check_snapshot()` ตรวจ pinned inputs, inventory และ blob SHA-256 ก่อน Engine. `tests.test_development_runner` mock เฉพาะ blob reads เป็นค่าเริ่มต้น จึงยังใช้ inventory ของ HEAD จริง. ใน checkout ที่ Owner แจ้งว่ามี Runtime files ต่างจาก HEAD, inventory mismatch ทำให้ Runner หยุดก่อนทดสอบ Engine. ทวนแยกด้วย `python3 -B -` และ `unittest.mock.patch` ที่คืน synthetic HEAD/inventory และกัน external subprocess ทุกตัว. กรณี inventory ไม่ตรงคืน `Runtime source file list differs from HEAD`. เมื่อ model ตรงกัน Runner/Report tests ผ่าน 12/12 รวม negative controls ของ pinned hash และ blob mismatch. ผลจำลองใช้ยืนยัน fail-closed behavior. Actual HEAD inventory และ blob diff ยังรอ Owner. [Source Integrity](../scripts/development_runner.py#L85) · [Runner fixture](../tests/test_development_runner.py#L19)

Owner ตรวจ staged inventory และ integrity แล้วใช้ candidate commit object และ detached worktree ตาม AGENTS เมื่อ Runtime inventory ต่างจาก HEAD. รัน `python3 -V` และ `python3 -B -m scripts.run_tests` จากราก candidate checkout. เก็บ exit และ IDs เทียบ baseline ในรายงานนี้. เมื่อ Owner ตรวจรับและ commit แล้ว ให้ทวน Source Integrity และ Full Suite ใน committed checkout ก่อน push. [Owner workflow](../AGENTS.md#source-integrity-ก่อน-commit-และ-push)

## Change Integrity

เทียบ SHA-256 ระหว่างเริ่มและจบงานจาก filesystem. ขอบครอบคลุม 416 ไฟล์เดิมใน project root ที่ระบุ และใน `experiments/`, `thai_ai/`, `tests/`, `scripts/`, `docs/`, `reports/` และ `datasets/` รวม path ที่มีใน `fixtures/` หรือ `regression/`. ตรงเดิม 412 ไฟล์. เพิ่ม test และรายงานฉบับนี้. Frozen tests, existing oracles, Runner, Production Runtime และ datasets มี SHA-256 เดิม. ตารางเว้น hash ของรายงานฉบับนี้เพราะเป็นไฟล์ที่บรรจุตาราง.

| ไฟล์ | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| [README.md](../README.md) | `58caab44a85a2512ee401465fa197ea85ae437763edd8143a0ef9b87830da123` | `68ce6661fbd39b7852767248c1c6e3c1ea1592dd3b787cdc1677ff8816b800f5` |
| [DESIGN.md](../DESIGN.md) | `8166d8e22c0469f63f075ce382d9a88035522308f1523140fab2b469f35c29f6` | `153d9cb41679a3617bc057bb2ff10764d32af785969208d2970aa0f7b017366d` |
| [experiments/thai_pilot/__init__.py](../experiments/thai_pilot/__init__.py) | `fbf5c0c41a62c7b78a533db73cefc413fdabe23c046d19403796026650337c2d` | `106e736e07c39fd3dc5ef476640d2fd96bd5a05d407d1cbacffd30c1062351d0` |
| [experiments/thai_pilot/source_binding.py](../experiments/thai_pilot/source_binding.py) | `89682a59bb0fb39f4823324bacac7d49816465d91fff16379924f2de08ace748` | `5f016af5774d43cb3597f4f4a588786327c1f7b6e8a6481c0f505761c1dd4cd7` |
| [tests/test_thai_pilot_snapshot_graph_repair.py](../tests/test_thai_pilot_snapshot_graph_repair.py) | — | `6466c091132a98a88e02a226f693245b1dae6e35ebf1dace0c317464bb8c5929` |

## Documentation Consistency และสถานะค้าง

- ตรวจ README กับ source และรัน Python API smoke ของ Production Engine, Pilot, Name Memory และ OOV limitation. Exit `0`. `python3 -B -m experiments.thai_pilot --help` ยืนยัน option ของ Pilot ได้ Exit `0`. `python3.14 --version` ยืนยัน CPython ที่ใช้. Production interactive Terminal และขั้นติดตั้งใน venv เป็น `NOT_TESTED` รอบนี้ เพราะ interpreter ของ venv เป็น symlink ที่ปลายทางไม่พร้อม และ system interpreter ไม่มี dependencies ของ Terminal.
- ทวน Mermaid flowchart ของ README และ DESIGN แบบ static ทั้ง node, edge, syntax, direction และขอบเขต runtime. เส้นทางที่อัปเดตเชื่อม snapshot/origin, Admission ราย owner, Selection และ OOV coverage ตามซอร์ส. Mermaid rendering เป็น `NOT_TESTED`. [README overview](../README.md#system-architecture) · [Pilot architecture](../DESIGN.md#57-thai-pilot-report-integration--การส่งหลักฐานถึงคำตอบ)
- **BLOCKED** Historical Reference Runtime, typed diagnostic codec และ Frozen fixtures ที่รอ Owner adjudication/migration. Normative denies สำหรับ OOV ล้วนและ missing/stale authority ยังทำงานตามสัญญา. [Frozen compatibility](../docs/thai-pilot-snapshot-authority-contract.md#frozen-compatibility)
- **NOT_TESTED** Owner Full Suite ใน clean staged candidate/committed checkout, Remote CI, Linux, Windows, Human Evaluation และ Held-out ที่ Owner เก็บ. ความพร้อมก่อน Commit/Push, SHA ของ commit, PR และ Merge ยังรอ Owner. งานถัดไปที่เสนอคือ Owner และ ChatGPT ตรวจรับผลรอบนี้แล้วเทียบ clean-checkout replay กับ baseline.
