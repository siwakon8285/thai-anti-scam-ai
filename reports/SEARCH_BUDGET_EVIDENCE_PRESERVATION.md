# TASK-022H · Search Budget Evidence Preservation

**SEARCH_BUDGET_EVIDENCE_PRESERVATION_READY_FOR_INDEPENDENT_REVIEW**

เมื่อ required search หมดงบ Experimental Pilot คืน Lexemes และหลักฐานของ exact CandidateOwner ที่สะสมไว้. R1 ทั้ง 9 Behavioral RED เปลี่ยนเป็น GREEN. Lexical และ Grammar replay คง **8 Lexemes / 1 registered Candidate / 1 validated reading** จากก่อนหยุดถึงผลที่คืน. ผลยังเป็น `ABSTAIN/INCOMPLETE`, selected Frames ว่าง และ Realizer 0 calls. Broad Regression คง **383/460 methods** กับ 172 non-PASS records เดิม.

## Transfer Evidence และ Expected Results ก่อนแก้ Runtime

`lexicon.paths()` หยุดเมื่อ frontier เกินงบ path. Grammar หยุดจาก `parse().spend()` หรือจาก traversal ของ readings. ทั้งสองไหลผ่าน outer `except CapacityLimit` ของ `_analyze()` หลังเริ่มสะสมผล. ตัว handler ส่ง `finish()` เฉพาะ verdict และ issue จึงทิ้ง lexemes, registered owner และ validated readings. Preflight เดิมตรวจ proof แล้วเก็บเฉพาะรายงานของกรณีที่ถูกปฏิเสธ. `build_lattice()` มีจุดสูญหายก่อนหน้าเมื่อชน edge budget เพราะยังไม่ส่ง Lexemes ที่รวบรวมไว้ออกจาก producer. Orthography และ Graph มีขั้นสร้าง derived edges และ reparse ของตนใน invocation เดียวกัน. [R1 RED และ trace](SEARCH_BUDGET_AUTHORITATIVE_REPLAY.md#evidence-preservation-matrix-และ-test-first-red)

หลักที่ใช้คือแยกการสะสมหลักฐานออกจากการยืนยันว่าค้นครบ. การคืนผลบางส่วนจาก owner เดิมใช้หน่วยความจำตามจำนวนหลักฐานที่สร้างใน invocation และอธิบายได้ถึงขั้นที่หยุด. การวิเคราะห์ซ้ำหลังหมดงบเพิ่มงานและอาจออก identity ใหม่. การ fallback ไป Candidate แรกทำให้ incomplete alternatives ไม่มีสิทธิ์คัดค้าน. PyBot แยกการรับ proposals จากการเลือก แต่ fallback ของ arbiter ใช้รายการแรก และไม่มีหลักฐาน typed แบบ Pilot. AIMA แยก cutoff จาก failure ที่สำรวจครบ. ใช้หลักแบ่งสถานะของ search โดยคงข้อกำหนด freeze, ภาษากับ budget ของโครงการ. [PyBot Runtime ที่ revision ตรึง](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/runtime.py) · [AIMA §3.4](https://aima.eecs.berkeley.edu/4th-ed/pdfs/newchap03.pdf#page=19)

| Control | Oracle ที่ตรึง |
| --- | --- |
| Input cap ก่อน lexical work | Lexemes, registered Candidates และ validated readings ว่าง, `INPUT_BUDGET` และ ABSTAIN/INCOMPLETE. |
| Edge cap ระหว่างสร้าง lattice | คง Lexemes ภายในงบจาก issuer เดิม. Candidate ว่างและ reason แยกจาก path cap. |
| Grammar cap จริงหลังได้ lexical path | คง lattice Lexemes และไม่มี Candidate ที่ Grammar ยังส่งไม่ถึง registration. |
| Registration สำเร็จก่อน semantic grouping | คง exact owner และ Candidate ใน diagnostics, validated readings ยังเป็นศูนย์. ไม่มีสิทธิ์เลือก owner. |
| A/B และ B/A ก่อนตรวจคู่แข่ง | เจ้าของที่ตรวจแล้วคงตามลำดับจริง. เมื่อทั้งสอง readings ตรวจแล้วก่อน lexical cutoff ให้คงทั้งสอง. ทั้งสองสถานะยัง ABSTAIN/INCOMPLETE. |
| Composition cutoff แบบ cold/warm | คง exact Candidate/Frame/Act/Relation, unresolved spans, snapshot binding และ preflight proof. ทวน B1/Planner ด้วย diagnostic owner โดยตรงแล้ว denial. Search ปกติคงผล R1. |
| ทุก cutoff | Selected Frames, selected/projection owner และ publication grant ว่าง, รักษา issue และ limit marker, Realizer 0. |

## Before/After Data Flow

**ก่อน TASK-022H · เส้นทางที่รัน RED**

```mermaid
flowchart LR
    L["Lexical lattice · ออก Lexemes"] --> P["Path traversal · เดินทางแบ่งที่เป็นไปได้"]
    P --> G["Grammar · สร้าง Candidate"]
    G --> R["Registration and grouping · สะสม owner และ reading"]
    L -->|edge limit| E["CapacityLimit · ไม่มี lexical prefix ในผล"]
    P -->|path limit| D["CapacityLimit handler · ส่ง verdict กับ issue"]
    G -->|grammar limit| D
    E --> D
    D --> A["Analysis · หลักฐานว่างและ readings เป็นศูนย์"]
    A --> U["Planner · ABSTAIN"]
```

**หลัง TASK-022H · Implemented and integrated ใน Experimental Pilot**

```mermaid
flowchart LR
    O["AnalysisOrigin · ผูก TextView, Snapshot และ Turn"] --> L["Lexical lattice · ออก Lexemes"]
    L --> P["Path traversal · ส่ง path เข้า Grammar"]
    P --> G["Grammar · สร้าง Candidate"]
    G --> R["Registration · ตรวจ provenance และเก็บ preflight proof"]
    R --> V["Semantic grouping · เก็บ validated reading"]
    L -->|ค้นเจอ Lexemes| S["Search evidence · รักษาหลักฐานตามที่พบ"]
    R --> S
    V --> S
    V -->|ค้นครบตามสัญญา| A["Arbitration and Selection · ใช้เกณฑ์เดิม"]
    L -->|edge limit พร้อม issued prefix| C["Incomplete result · ระบุ stage, reason และปิดสิทธิ์เลือก"]
    P -->|path limit| C
    G -->|grammar limit| C
    S --> C
    C --> D["Analysis diagnostics · คง owner, Frame และ evidence"]
    C --> U["Planner · ABSTAIN กับ selection ว่าง"]
```

Lexical traversal กับ Grammar traversal เข้า handler กลางเดียวกันหลัง lattice สำเร็จ. การสร้าง lattice ที่หยุดกลางคันคืน issued prefix ผ่าน `CapacityLimit.partial_lattice` และใช้ reason `LEXICAL_EDGES`. `SearchEvidence` อยู่กับ invocation ที่กำลังรัน. Registry เก็บ weak reference ถึง accumulator เพื่อให้หมดอายุพร้อม analysis call. เก็บ proof ที่ validator สร้างจริงไว้กับ owner เมื่อผ่านทุก guard ของ registration และแยกการนับ semantic groups ที่ผ่านใน stage ปัจจุบัน. ตอนคืนผลเลือกเฉพาะ Lexemes ที่ issuer รับรองบน exact TextView และ snapshot. Derived edges ที่ออกแล้วจาก spelling และ graph ใช้ ledger เดียวกัน. [Lexical producer](../experiments/thai_pilot/lexicon.py#L98) · [Registration](../experiments/thai_pilot/__init__.py#L67) · [Preflight validator](../experiments/thai_pilot/assessment_binding.py#L274) · [Result assembly](../experiments/thai_pilot/__init__.py#L539)

## CapacityLimit State Transition

```mermaid
flowchart LR
    W["Searching · อยู่ระหว่างค้นและตรวจ"] -->|สำรวจครบ| C["COMPLETE · ใช้ SUPPORTED, PARTIAL, AMBIGUOUS หรือ UNSUPPORTED ตามหลักฐาน"]
    W -->|required limit| I["INCOMPLETE · คงรายการที่ตรวจพบและระบุ stage limit"]
    I --> S["Selection · ปิดสิทธิ์ของ invocation เดิม"]
    S --> B["ABSTAIN · ไม่มี selected Frame และไม่มี assertion grant"]
    I --> D["Diagnostics · อ่านหลักฐานและ owner เดิมได้"]
```

Candidate ที่ผ่าน registration แต่ยังไม่เข้ากลุ่มมีได้ใน diagnostics ขณะที่ `readings=0`. Scope ที่ตรวจครบแต่ยังมี unknown คง `PARTIAL/COMPLETE` และยังตอบ Independent Focus ได้ตามสัญญาเดิม. Required cutoff แสดง Unknown จาก spans ของ retained Candidates และเปิดดู Act, Frame, Relation และ proof ภายใต้ owner รายตัว. [Behavioral Contract](../docs/thai-pilot-r36-s2-contract.md#partial-understanding-และ-semantic-sufficiency)

## Evidence Preservation Matrix และ Publication

| Control ที่รัน | การตรวจหลักฐาน | ผลด้าน selection |
| --- | --- | --- |
| Input cap ก่อน lattice | Lexemes/Candidates/Unknown ว่าง และ `INPUT_BUDGET` | ABSTAIN/INCOMPLETE |
| Edge cap จริง | เก็บ 1/1 และ 4/4 issued Lexemes ภายในงบและ `LEXICAL_EDGES` | ไม่มี Candidate |
| R1 lexical / grammar cutoff | คง 8/1/1 ทั้งสองกรณีด้วย exact identities. ก่อน registration คง 8/0/0 | selected 0, Realizer 0 ทั้งสาม arms |
| Grammar spend cap จริง | EXACT diagnostics เดิม 4 attempts และ COMPOSITION limit หลัง 2 attempts. คง lexical inventory เดิม | selected 0 และ Realizer 0 |
| หลัง registration ก่อน grouping | คง Candidate/owner และ CoverageProof เดิม, validated readings 0 | ปฏิเสธ selection จาก diagnostic registry |
| A/B และ B/A | ทั้งสองลำดับคง reading แรกเมื่อ cutoff ก่อน alternative. เมื่อ cutoff หลังตรวจทั้งคู่คงทั้งสองตามลำดับ | ABSTAIN/INCOMPLETE ทั้ง 4 arms |
| Cold / warm composition | คง exact preflight Admission, Frame, Act, Relation, cue Evidence, snapshot identity และ unknown `[10,23)`. Warm probe มี cache hit จริง | บังคับเลือก owner ของ cutoff ก็ได้ `SEARCH_INCOMPLETE`. ข้าม Session ได้ `FOREIGN_SESSION`. Fresh complete peer ยังคง `PARTIAL/COMPLETE` |
| Late Graph cap จริง | คง lexical Candidate จาก COMPOSITION พร้อม unresolved span และ stage counts เดิม | ไม่เลือก graph assertion |
| Foreign Candidate, foreign path / Evidence | Native donor negative controls คง `STALE_INVOCATION`, `FOREIGN_LEXICAL_PATH` และ `FOREIGN_LEXICAL_EVIDENCE` | Valid complete peer ยังใช้ exact Frame ของตน |

`AnalysisSources.select()` คืน selection ว่างสำหรับ invocation ที่หยุดเพราะ required budget. B1 ทวน flag บน origin แม้ผู้เรียกประกอบ SourceSelection ด้วย exact diagnostic owner. Planner ใช้ guard ของ invocation และ status ก่อนเรียบเรียงคำตอบ. JSON diagnostics แสดง lexical/candidate records กับ stage limit โดยเก็บ registry และ authority objects อยู่ใน RAM. [Selection](../experiments/thai_pilot/source_binding.py#L201) · [Planner](../experiments/thai_pilot/planner.py#L455)

รัน `python3 -B -` ด้วย profiler ใน R1 สาม cutoff arms ได้ Realizer 0 และ exit 0. JSON round trip ยังแสดง 8/1 และ 8/0 records ตามกรณี พร้อม selected indices และ public Frames ว่าง. Opt-in Session probe ผ่าน `step()` กับ memory sink โดยหยุดหลัง native QUALITY path. ได้ `ABSTAIN PUBLISHED INCOMPLETE 4 1 0 True` (exit 0). `PUBLISHED` คือ receipt ของข้อความงดสรุป. ไม่มี assertion grant, resolved Frames, pending context หรือการเปลี่ยน Structured Memory.

Probe เพิ่มด้วย `python3 -B -` ใช้ native derived paths และหยุดหลังอ่านสำเร็จ. Orthography คืน 7 Lexemes / 1 Candidate / 1 validated reading ของ stage. Graph แบบ full reading คืน 14 Lexemes / 2 Candidates / 1 validated reading ของ stage. F9 Graph partial คืน 29 Lexemes / 2 Candidates / 2 validated owners รวมจากทุก stage และ Graph readings 1. ทั้งสามคืน ABSTAIN/INCOMPLETE และคง exact owner กับ derived edges (exit 0).

## RED/GREEN ราย Test ID

ตารางใช้ชื่อ method และ `evidence=` subtest label จาก `SearchBudgetEvidenceTests`. Replay และ expected assertions ตรงกับ SHA-256 ของ TASK-022H-R1.

| Method | Evidence subtest | RED ก่อนแก้ | GREEN หลังแก้ |
| --- | --- | --- | --- |
| `test_lexical_cutoff_retains_issued_evidence_and_registered_owner` | `lattice Lexemes` | 0 แทน 8 | PASS · exact objects 8 |
| method เดียวกัน | `registered Candidate` | 0 แทน 1 | PASS · Candidate เดิม |
| method เดียวกัน | `registry owner and exact Frame` | registry ว่าง | PASS · owner และ Frame เดิม และ selection ว่าง |
| method เดียวกัน | `validated readings at cutoff` | 0 แทน 1 | PASS · stage readings 1 |
| `test_grammar_cutoff_keeps_unvalidated_alternative_out_of_the_plan` | `lattice Lexemes` | 0 แทน 8 | PASS · exact objects 8 |
| method เดียวกัน | `validated readings at cutoff` | 0 แทน 1 | PASS · stage readings 1 |
| method เดียวกัน | `first owner retained as diagnostic only` | 0 แทน 1 | PASS · Candidate เดิมและอีกทางยังไม่ได้ตรวจ |
| method เดียวกัน | `registry owner and exact Frame` | registry ว่าง | PASS · owner และ Frame เดิม และ selection ว่าง |
| `test_cutoff_before_registration_retains_only_discovered_evidence` | `lattice Lexemes without a validated reading` | 0 แทน 8 | PASS · 8 Lexemes กับ 0 Candidates |

Supplemental controls ก่อนแก้ผ่าน 1/7 methods, FAIL 6 methods และ FAIL 8 subtests, exit 1. ครอบคลุม edge-cap สองแขน, Grammar spend จริง, หลัง registration ก่อน grouping, A/B และ B/A สี่แขน, cold/warm สองแขน และ late Graph cap. หลังแก้ผ่านทั้ง 7 methods และ 8 subtests. [R1 oracle](../tests/test_thai_pilot_search_budget_evidence.py) · [Additional controls](../tests/test_thai_pilot_search_budget_preservation.py)

### ผลร่างและการจัดประเภท

- ก่อน Runtime change เทสต์เสริมแขนก่อน grouping รอบแรกเกิด `IndexError` เพราะอ่าน Candidate ตำแหน่งแรกจากผลว่าง. เพิ่ม assertion จำนวน Candidates ก่อนอ่าน identity เพื่อให้บันทึกเป็น Behavioral FAIL ที่เงื่อนไขเดิม.
- Graph partial probe รอบแรกติด `ValueError` เพราะ spy ที่ `_remember_reading` ไม่ครอบการเพิ่ม graph partial ลงใน collection ของ Graph. Probe ที่แก้แล้วสังเกต `SearchEvidence.record_reading()` ตามเส้นทางจริงและยืนยัน F9 partial แยกจาก full graph reading.
- Final replay ไม่มี new failure, error หรือ skip ใน regression suites เดิม. Frozen fixture error ของ A02 ยังอยู่เดิมก่อนจุดวัด preservation. [การจำแนกก่อนแก้](SEARCH_BUDGET_AUTHORITATIVE_REPLAY.md#regression-mapping)

## Regression Mapping

CPython 3.14.8, Unicode 16.0.0, macOS 27.2.1 (26B131), Darwin arm64. รัน `PYTHONHASHSEED=0 python3 -B - <suite>` ผ่าน named `unittest` loaders กับ audit hook กัน file writes, restricted paths, subprocess และ network. Frozen และ Broad ใช้ selection เดิม. ชุดใหม่, R1, TASK-022G และ Normative แยกรันเพื่อให้ denominator ของ Broad เทียบเดิม. [Selection เดิม](NEUTRAL_SOURCE_COVERAGE_REPAIR.md#green-และ-broad-regression)

| Suite | Methods PASS / FAIL / ERROR / SKIP | Subtests PASS / FAIL / ERROR | Failure / Error / Skip records | Exit |
| --- | ---: | ---: | ---: | ---: |
| TASK-022H-R1 Replay | 5 / 0 / 0 / 0 | 11 / 0 / 0 | 0 / 0 / 0 | 0 |
| TASK-022H additional controls | 7 / 0 / 0 / 0 | 8 / 0 / 0 | 0 / 0 / 0 | 0 |
| TASK-022G | 8 / 0 / 0 / 0 | 21 / 0 / 0 | 0 / 0 / 0 | 0 |
| TASK-022G Frozen targets | 4 / 0 / 0 / 0 | 18 / 0 / 0 | 0 / 0 / 0 | 0 |
| Frozen S1-A02 | 2 / 0 / 1 / 0 | 2 / 0 / 0 | 0 / 1 / 0 | 1 |
| Frozen S1 | 36 / 2 / 1 / 3 | 202 / 7 / 0 | 7 / 1 / 3 | 1 |
| Frozen S2 | 47 / 33 / 11 / 0 | 295 / 58 / 30 | 67 / 34 / 0 | 1 |
| Normative Exact Wire | 18 / 0 / 0 / 0 | 97 / 0 / 0 และ 9 BLOCKED_DEPENDENCY | 0 / 0 / 0 general | 0 |
| Snapshot / Cache / Session provenance · B-04/05/06/14/15/16 | 6 / 0 / 0 / 0 | 27 / 0 / 0 | 0 / 0 / 0 | 0 |
| Q2 Provenance | 3 / 0 / 0 / 0 | 10 / 0 / 0 | 0 / 0 / 0 | 0 |
| P0-F02 | 1 / 0 / 0 / 0 | 6 / 0 / 0 | 0 / 0 / 0 | 0 |
| SAP-K02 | 1 / 0 / 0 / 0 | 4 / 0 / 0 | 0 / 0 / 0 | 0 |
| Grammar Composition | 18 / 9 / 0 / 0 | 101 / 14 / 0 | 15 / 0 / 0 | 1 |
| Cache Provenance | 8 / 1 / 0 / 0 | 46 / 2 / 0 | 2 / 0 / 0 | 1 |
| Shared PARTIAL | 3 / 3 / 1 / 0 | 5 / 4 / 0 | 5 / 1 / 0 | 1 |
| R35 | 10 / 0 / 0 / 0 | 45 / 0 / 0 | 0 / 0 / 0 | 0 |
| Publication และ Session Isolation | 20 / 0 / 0 / 0 | 81 / 0 / 0 | 0 / 0 / 0 | 0 |
| Broad Regression without Git | 383 / 46 / 28 / 3 | 1,771 / 94 / 60 | 104 / 65 / 3 | 1 |

เทียบ exact method/subtest IDs และ outcome. Broad ทั้ง 172 records, Frozen S1 11 records และ Frozen S2 101 records ตรง baseline. A02 fixture ยังคง `FOREIGN_LEXICAL_PATH` และ `ValueError: not enough values to unpack (expected 1, got 0)` ที่ unpack local reading. Broad errors เดิม 65 records แยก 29 FixtureError, 1 A02 ValueError, 8 AttributeError และ 27 KeyError. S1-A01/P02 กับ historical conflict routes คงการจัดประเภทเดิม. [Existing Failure Mapping](POST_REPAIR_FAILURE_MAPPING.md) · [A02 แยกจาก behavioral RED](SEARCH_BUDGET_AUTHORITATIVE_REPLAY.md#regression-mapping)

`python3 -B -m unittest -q tests.test_thai_pilot_search_budget_evidence tests.test_thai_pilot_search_budget_preservation` รันซ้ำได้ `Ran 12 tests`, `OK`, exit 0. SHA-256 ของ sorted method IDs จาก guarded runner ของ Broad คือ `b6cb056a203e47243290cdf7358894c637e67ee79565a846cebacaca2cdc1dcf` ตรงกับ baseline.

## Remaining Foundation Gap Register

| Gap | สถานะ |
| --- | --- |
| Frozen S1-A02 fixture ingress | ต้องตรวจแยกกับ Owner ตามสัญญา lexical provenance. Non-Frozen authoritative replay ครอบ oracle คงหลักฐานและงดสรุป. |
| Frozen S2 compatibility และ Broad RED | Exact bare P0-F02 และ historical provenance conflicts ยังอยู่ตามแผนที่เดิม. Native fixture migration หรือ adjudication ต้องอยู่ในขอบที่ได้รับอนุมัติ. |
| Native role-free opaque endpoint และ paragraph | `NOT_VERIFIED` ตาม TASK-022F. Budget repair ใช้ authority ของ construction ที่รองรับอยู่แล้ว. |
| Typed diagnostic codec และ historical artifact | Normative คง 9 `BLOCKED_DEPENDENCY`. Frozen S1 คง decoder skips 3. Historical artifact ยัง `HISTORICAL_BASELINE_NOT_REPRODUCIBLE`. |
| ขอบการทดสอบจำเพาะ | Attachment cutoff หลังรับ reading ยัง `NOT_TESTED` แยก. Orthography และ Graph ตรวจการเก็บหลักฐานที่ออกแล้วตาม probes ด้านบน. |
| Owner gates และแพลตฟอร์ม | Owner Full Suite, Remote CI, clean clone, Linux, Windows, concurrency และ held-out/human evaluation ยัง `NOT_TESTED` ในรอบนี้. |

## SHA-256, File Mode และ Symlink Integrity

รัน inventory ด้วย `python3 -B -` ใน `thai_ai/`, `experiments/`, `tests/`, `scripts/`, `datasets/`, `docs/`, `reports/`, `.github/` และไฟล์โครงการที่ root. ใช้ `lstat`, ข้าม cache และพื้นที่ส่วนตัว, บันทึก mode, ชนิด และ SHA-256 หรือ symlink target. Inventory มี **375 → 377** paths. ไฟล์เดิมตรง 368 paths, เปลี่ยน 7, เพิ่ม 2, ลบ 0, file mode เปลี่ยน 0 และ symlink 0. ทุกไฟล์ใน inventory เป็น `0644`. Runtime inventory มี 62 Python files ทั้งสองรอบ.

| ไฟล์ที่เปลี่ยนหรือเพิ่ม | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `experiments/thai_pilot/__init__.py` | `2fa756afc53238f20cb71b683fae2e0695545bfe0150d9c1a7ac534567a71a71` | `4078cd1e22f9adb0cbced1b85e0ebfae3727b82a09ded8578a12ee96ee49ce4f` |
| `experiments/thai_pilot/assessment_binding.py` | `0bc25a9fe5811f93f9718eb6d069655a47b850cf91f7faf479cfc44fb3e2c138` | `55b985122d067e10baaa08ba2e7f995b5f47ebf6bb49a14ba5499e8cdecb06a8` |
| `experiments/thai_pilot/lexicon.py` | `31cf7a55ff165ef2d12f46542b03d4405df11ba84b46c843fdbe753467f085aa` | `df4c4b2fc0d2b9c06591564ed1fe843023b088460c1f54530068a97f67cd705c` |
| `experiments/thai_pilot/planner.py` | `a31e83869f7e2e89c3e58491966a429132ca88975bc59449b2ba0648614702bd` | `678b863745a7c0dbfbd29b8aace9b0e59280bae12f2115cf2c726f2483064b35` |
| `experiments/thai_pilot/source_binding.py` | `022b5708110f88124103228f964b84efa543fc37d9b741b57501a4353ce66164` | `e17f644ce08a979cbe8a2b3bfcd0855103df8ef7bb47b2c4f1dc95b21c7d122b` |
| `README.md` | `f779595115c8e0637b100cf8b207c583b8964c890dd9d548e923516e03403c6d` | `1c10d414abf1fa9328a19b7437be7eaaa3d36300859b23f6b2e0470ec88a24ec` |
| `DESIGN.md` | `57cffa9f2471e2ace80e2262311ab43cda025eff74a1c731c4fccb39aca12307` | `59236ff7238d21ebb8384e8d3ec884bad51f7e0ae981335389bea9e9fdebc735` |
| `tests/test_thai_pilot_search_budget_preservation.py` | เพิ่ม | `ebc84c1bb192050c5475d3140697835e770dafc0448aa2cb229feafb78a7361e` |
| รายงานฉบับนี้ | เพิ่ม | แยกจาก aggregate digest เพื่อเลี่ยง self-reference |

SHA-256 ของ compact sorted UTF-8 JSON รูป `{path:[mode,kind,sha256_or_target]}` มี digest รวม 376 paths โดยแยกรายงานเป็น `f7a38579f7e7ec9bee9cc7c66a8535a2e1a448eedfbed658e9b7d97d69d9f1e7`. R1 oracle คง SHA-256 `3c81d488dc04c7fe1d2d35b33d5172c495c177f70a46c989f0fa67577e1d2688`.

| Protected group | Paths | SHA-256 manifest ก่อนและหลังตรงกัน |
| --- | ---: | --- |
| Production Runtime | 24 | `f44c106afb00f41d433a4f22b522fdfb320842ec29ebeb026bd3c8b38b448463` |
| Knowledge Resources | 28 | `70bcacedbc2e4c80a330576858496f3d5528076b262a9cd265e808feee8c01dd` |
| Frozen S1 | 4 | `df9fd34efa3691a987ca476e3ff4fff6d29098d064fafdba42347bede65ecc49` |
| Frozen S2 | 13 | `a109926f02ecc571813ebe38fddcff0b098192bda97e5371820f96074c3219bc` |
| Existing test modules และ oracles | 95 | `5da814da385935d2b7ddaa96d2c54916a74e0557653484cc9f459f7453788f9f` |
| Normative และ Source Coverage Contracts | 4 | `83e73ed1d60d2e312e16ec4b0741f6b8cade78940a6e553b7bf25e608ed01443` |
| Datasets และ dependency pins | 7 | `d56603bb5dda012d3669f9f5726bcae6f09d64ca2fb6651d547c1f474cb9a795` |

## Documentation Closing Gate

- Documentation Consistency และ Architecture Diagram Review แบบ static ผ่าน 8 เอกสาร, 530 local links/anchors, 7 Mermaid flowcharts / 111 edges, README shell blocks 3 ด้วย `bash -n` และ compile Python 7 ไฟล์กับ README Python examples 3 blocks. Exit 0, documentation issues 0. ตรวจเส้นทางและป้ายสถานะเทียบกับ Runtime. Mermaid render ยัง `NOT_TESTED`.
- README Python examples ทั้งสามรันผ่าน `./.venv/bin/python -B -` (exit 0). ตัวอย่าง Pilot ได้ `SUPPORTED COORDINATION ABSTAIN`. Python ใน venv เป็น 3.14.8 และ `./.venv/bin/python -B -m pip --no-cache-dir check` คืน `No broken requirements found.`. Pilot CLI standalone กับ `--multi-turn` เริ่มและออกด้วย `/exit` (exit 0 ทั้งคู่). Fresh install และ Production interactive PTY ยัง `NOT_TESTED`.
- TASK-022 ยัง unchecked. ขอบงานรอบนี้พร้อมส่งตรวจอิสระ. Owner Full Suite, Commit, Remote CI และ Merge รอหลักฐานแยกกัน.
