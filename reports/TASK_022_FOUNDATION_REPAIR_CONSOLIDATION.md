# TASK-022 · Foundation Repair Consolidation

**`FOUNDATION_REPAIR_CONSOLIDATION_READY_FOR_INDEPENDENT_REVIEW` · TASK-022 OPEN**

ผลชุด Independent Findings คือ **32 PASS / 0 RED / 0 ERROR / 0 BLOCKED** ในระดับ subtest จาก 8 methods, Exit `0`. ทั้ง 12 RED เดิมและ 2 native Graph-backed Assessment arms เปลี่ยนเป็น PASS. Focused regression คง **95/96 methods** และ Broad เพิ่มจาก **441/529 เป็น 442/529**. พบ `NEW_REGRESSION=0` ในชุดที่เทียบ. [Expected Results เดิม](../docs/task-022-independent-findings-test-contract.md) · [H-171 Test-first RED](TASK_022_INDEPENDENT_FINDINGS_TEST_FIRST_RED.md) · [Unified Runtime Diff](TASK_022_FOUNDATION_REPAIR_CONSOLIDATION.diff)

## Consolidated Root Causes

| ขอบ | สาเหตุ | การซ่อม |
| --- | --- | --- |
| Exact Frame Authorization | CONFIRM และ PURPOSE สร้าง Frame ใหม่หลัง Gate แล้วส่งสำเนาเข้า Realizer | ใช้ exact Frame ที่ Grant ถืออยู่ตลอดเส้นทาง. เปลี่ยนเฉพาะค่าของ `EventMessage` สำหรับ modal surface และ actor ของ purpose clause. `composed_event_clause()` อ่าน scope เดิมเมื่อต้องเว้น actor ที่ปรากฏแล้วใน main clause. [Planner](../experiments/thai_pilot/planner.py) · [Realization](../experiments/thai_pilot/realization.py) |
| Event Evidence และ Semantic Role | Admission ตรวจ identity ของ nested Evidence แต่ยังยอมรับ semantic value ที่ขัดกับ lexical class หรือ concept | ทวน verb, theme, Operator และ Modifier กับ exact Evidence ภายใน Frame ของ issued path. ตรวจ lexical class และ concept รวมทั้ง semantics ของ phase, aspect, modality, negation และ modifier. คง grammar normalization สำหรับ `ABILITY_NEG` และ negation ที่ครอบ modal. Foreign evidence กับ Event component ที่ lexical entry ไม่อนุญาตมีเหตุปฏิเสธคนละรายการ. [Admission validation](../experiments/thai_pilot/assessment_binding.py#L274) · [Operator licensing](../experiments/thai_pilot/features.py) |
| Candidate Isolation | `_result()` กรอง Candidate ได้แล้ว แต่ใช้ rejected projection ล้าง selected indices อีกครั้ง | เก็บ index เดิมหลังกรอง admitted owners. ใช้ exact surviving Frame ต่อเมื่อเป็น single-frame/single-act ที่ถือ Act เดิมและไม่มี Relation หรือ unknown ที่ต้องประกอบใหม่. เมื่อเหลือหลักฐานไม่พอสำหรับ projection ให้งดตอบและเก็บ admitted selection. [Result filtering](../experiments/thai_pilot/__init__.py#L150) |
| Answer Grounding | Activity fallback ใช้ label ที่รวมกรรมไว้ แม้ Frame ไม่มี object | ใช้ bare activity label และเพิ่ม Theme ผ่าน nominal rendering เมื่อ Frame มีกรรม. Answer Grounding controls ตรวจ actor, object, amount, time และ relation แยกกัน. [Activity label](../experiments/thai_pilot/planner.py#L22) |
| Native Graph-backed Assessment | Graph reparse ไม่ได้รับ conversation foundation mode. หลังส่ง mode แล้ว grammar ยังตัดคู่ที่มี counted `ACQUIRE/SHARE` เพราะ statement endpoint รับเฉพาะ `STATE` | ส่ง foundation/compositional policy, Analysis origin และ Clause Cache เข้าสู่ graph reparse. ใช้ producer-issued evidence และ Admission เดิม. ขยาย direct statement ในขอบเดียวที่มี counted Graph-backed `ACQUIRE/SHARE/DIRECT/ASSERTED`. Graph reparse ยังไม่รับ ContextCue ของ turn ก่อนโดยอัตโนมัติ. [Graph reparse](../experiments/thai_pilot/__init__.py) · [Clause eligibility](../experiments/thai_pilot/grammar.py#L1168) |

ตรวจแนวทางกับหลักฐานท้องถิ่นใน H-170/H-171 และ Policy ของโครงการ. ใช้ความแตกต่างของ object identity กับ semantic values ตามการวิจัยที่บันทึกใน H-170. การแก้แบบสร้าง derived Frame พร้อม Grant ใหม่เพิ่ม scope ที่ต้องตรวจสำหรับการจัดถ้อยคำที่ไม่เปลี่ยนข้อกล่าวอ้าง จึงใช้ existing Frame และแยก surface formatting. รอบนี้ไม่เข้าถึง reference ภายนอกตามข้อกำหนด Offline. [Reference และ tradeoffs เดิม](TASK_022_EVENT_PUBLICATION_FOUNDATION_REPAIR.md#root-cause-และการแก้)

## RED/GREEN และ Controls ราย ID

| ID | Subtest parameters | ก่อน → หลัง |
| --- | --- | --- |
| `AUD-PUB-01` / `AUD-PUB-02` | `check=exact-realizer-frame` | 2 RED → 2 PASS |
| `AUD-PUB-01` / `AUD-PUB-02` | `check=meaning` | 2 PASS → 2 PASS |
| `AUD-ISO-01` | `order=A/B,B/A × projection=A+B,B-only` | 4 RED → 4 PASS. A+B เผยแพร่ exact A และ B-only งดเผยแพร่พร้อมคง index ของ A |
| `AUD-ISO-01` | `order=A/B,B/A × projection=capture,A-only` | 4 PASS → 4 PASS |
| `AUD-SEM-01` | `handoff=registration,capture,planner,public-intake,public-publication` | 5 RED → 5 PASS. ปฏิเสธ phase ที่ขัดกับ Evidence และไม่ได้ Grant |
| `AUD-SEM-01` | `handoff=grammar-seam` | PASS → PASS. ยังคงเปลี่ยนเฉพาะ typed phase ใน fault injection |
| `AUD-SEM-02` | `phase=START,STOP` | 2 PASS → 2 PASS จาก native Public Analyzer |
| `AUD-GRD-01` | `field=object,case=omitted` | RED → PASS. «ฉันอ่านแล้ว» ไม่เติม «หนังสือ» หรือ «สมุด» |
| `AUD-GRD-01` | object present และ `field=actor,amount,time,relation × case=present,omitted` | 9 PASS → 9 PASS |
| `AUD-GBA-01` | `order=A/B,B/A` | 2 BLOCKED → 2 PASS พร้อม exact native producer witness, Edge, Evidence, Owner และ Snapshot |
| `AUD-GBA-02` | method | PASS → PASS. Native Graph Event control |
| `GBA-03` ใน Non-Frozen เดิม | `order=A/B,B/A` | 2 BLOCKED → 2 PASS. Method success เพิ่ม 1 |

### Native Graph-backed Assessment

ทั้ง «เขาไม่ดี. เขาได้รถยนต์มาสองคัน» และลำดับกลับคืน `SUPPORTED`, `selected_indices=(0,)`, native witness 1 รายการ และ 15 graph-reparse calls ต่อแขน. Selected Candidate ถือ typed Assessment และ counted ACQUIRE (2 คัน) ใน owner เดียว. Assessment report คืน provenance, S และ Coverage เป็น `ACCEPTED`. Publication ของ composition หลาย Frame คืน `ABSTAIN / UNSAFE_FRAME_COMPOSITION` ตาม policy เดิม. «เขาไม่ดี. เขาดื่มโกโก้» ยังคง `UNSUPPORTED` แม้มี graph witness. ขอบที่พิสูจน์ได้คือ counted acquisition สองลำดับ.

## Regression Comparison

| ชุด | Methods PASS/run ก่อน → หลัง | Exit ก่อน → หลัง |
| --- | --- | --- |
| Non-Frozen เดิม | 8/9 → 9/9 · 39 → 41 PASS subtests | 0 → 0 |
| Independent Findings | 2/8 → 8/8 · 18 → 32 PASS subtests | 1 → 0 |
| DAP / Graph Authority / Graph Ownership | 14/14, 14/14, 9/9 → คงผล | 0 → 0 |
| Graph Budget/Search Budget / Cache-Session-Publication / R35 | 15/15, 26/26, 10/10 → คงผล | 0 → 0 |
| Frozen S1/S2 focused | 7/8 → 7/8 · unpack error เดิมที่ S1-A02 | 1 → 1 |
| Frozen S1 ครบ 42 methods | 36/42 → 36/42 · 7 failure records, 1 error, 3 skips เดิม | 1 → 1 |
| Frozen S2 ครบ 91 methods ตามขอบ H-170 | 50/91 → 50/91 · 60 failure records และ 34 errors เดิม | 1 → 1 |
| Normative Exact Wire | 15/18 → 15/18 · 97 PASS / 9 BLOCKED subtests | 0 → 0 |
| Broad | 441/529 → 442/529 · 1,901 → 1,903 PASS subtests | 1 → 1 |

เทียบ Test ID/Subtest ID และลำดับ occurrence แยกผล method-level จาก subtests. Focused มี **336 records** ตรงกันทั้งหมด. Frozen S1 **249**, Frozen S2 **446** และ Normative **121 records** ตรงกันทั้ง outcome และ failure/skip message. Broad เทียบ **2,527 → 2,528 records** ต่างเพียงสองแขน `GBA-03` จาก BLOCKED เป็น PASS และ method success ที่ตามมา. Broad คง **115 failure records และ 65 error records** เดิมเป็น `BASELINE_RED` และเหลือ 3 decoder skips เดิมเป็น `BLOCKED_DEPENDENCY`. Normative B-01/B-18 historical arms และ B-02 codec 7 arms ยัง `BLOCKED_DEPENDENCY`. [Focused Test ID Mapping](TASK_022_EVENT_EVIDENCE_LINEAGE_AND_CANDIDATE_ISOLATION.md#regression-mapping-ราย-test-id-และ-subtest-id) · [Frozen/Broad baseline context](DIAGNOSTIC_ADMISSION_PUBLICATION_RUNTIME_REPAIR.md#4-regression-matrix)

รันด้วย `PYTHONHASHSEED=0 python3.12 -B -` จาก repository root บน CPython 3.12.13 / Darwin arm64. ใช้ in-memory deferred annotations, ปิด external subprocess/socket และบันทึก `unittest.TestResult.addSubTest`. รันชุดเดิมก่อนแก้ จากนั้นรัน focused ROOT cases ตามลำดับ CONFIRM/PURPOSE, Candidate Isolation, Semantic/Answer Grounding และ Graph. หลังส่ง Graph flags อย่างเดียว 12 RED หาย แต่ทั้งสอง Graph arms ยัง BLOCKED เพราะ counted ACQUIRE ใช้ Act `SHARE`. หลังซ่อม statement eligibility รัน Non-Frozen และ regression ครบอีกครั้ง. Broad เลือก `test_thai_pilot*.py` ใน checkout ปัจจุบันโดยแยก Independent Findings กับ Normative ออก, รวม semantic admission audit, `PublicationRecoveryTests` และ `test_session_foundation`. งดสอง CLI tests ที่เรียก subprocess ใน R10/R12. ดังนั้น 529 methods เป็น baseline ที่รันก่อนซ่อมรอบนี้และมี inventory ต่างจาก Broad 460 methods ในรายงานเก่า. [Replay wrapper](TASK_022_EVENT_EVIDENCE_LINEAGE_AND_CANDIDATE_ISOLATION.md#การรันซ้ำ)

## SHA-256 และ Change Integrity

Manifest ก่อนงาน **430 entries**. เปรียบเทียบ path, SHA-256 ของไฟล์, file mode และ symlink target. Existing entries **423/430** ตรงทั้งหมด. เปลี่ยนเฉพาะ Pilot Runtime 6 ไฟล์และ DESIGN. เพิ่มรายงานและ Runtime Diff รวม **432 entries** หลังงาน. Tests ทุกไฟล์, Expected Results, Frozen, Production Runtime, Knowledge Resources, Dataset และ dependencies คง SHA เดิม.

| ไฟล์ | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `DESIGN.md` | `f847dccfd9f79e22584e084199d0c1daade5803417ed76e5c562c948d8cd332a` | `71321d755e8f6b57b8fd38e6adff9ddd16061001667e59b42f19bad536706d2b` |
| `experiments/thai_pilot/__init__.py` | `d5cc79f320316c18994a68e00c9b580fe09e9f0979556001ba843871715508bd` | `fbf5c0c41a62c7b78a533db73cefc413fdabe23c046d19403796026650337c2d` |
| `experiments/thai_pilot/assessment_binding.py` | `89988c512fa6a67785e4aa0b8fffb59942dee625ce5eaf0189e53148a0a2fa63` | `bda60f9fa4a006a1374c7b4c2deb6c8e7040b2d3c14f00f147377d78b9daf840` |
| `experiments/thai_pilot/features.py` | `777e6d2d0349b78bbf621c780d3772c4eee28d5cdaac2bf26334b1e923512785` | `fdbba3a513fdf67a0d8a9526403083cd17736b052a4a73d99acf5791c9a790ed` |
| `experiments/thai_pilot/grammar.py` | `84c73baaf1f151b31e0d79b232c66c3619164e669fcc30e0b32a81b758f1766a` | `d7a996b9bbdad9edf98b4b6c0fe702c4cb2493cd392db3ec3dc7c0f8e5db269f` |
| `experiments/thai_pilot/planner.py` | `69e52f453f9ffda40b07cf536f33834ae99409410b7d54a3221d3322984dc1d6` | `ba16d51feb29d68b80b3b526e2f310fa2aeb63e6b02a8bc5020980c28baa6505` |
| `experiments/thai_pilot/realization.py` | `b3205d69cb953cbdd689481f3094d474e99fb358ef465f60288bdb75afa61403` | `39fe2cd81f4db4ddf09a6353eb2751db634af9d2deefdaadff9f57ac657f0ec8` |

Runtime Diff สร้างด้วย Python `difflib.unified_diff` จาก snapshot ก่อนซ่อม. SHA-256 ของ diff คือ `f0ddce95aed9740dd088c2f36602dcb245308d6bb7b251755ed77057e60fac65`. Reverse dry-run ผ่าน 6/6 ไฟล์ด้วย `patch --dry-run --batch -R -p1`, Exit `0`.

ตรวจ Documentation Consistency และ Architecture Diagram Review แบบ static, Exit `0`. README Python examples ผ่าน 3/3, Pilot syntax ผ่าน AST parse, relative links/anchors ผ่าน 19 จุด และ Markdown/Python ที่ตรวจไม่มี trailing whitespace. README มี 1 flowchart / 36 arrows และ DESIGN 3 / 51. ปรับ DESIGN ให้แสดง context ของ Graph reparse, Event validation และ exact Frame จาก Grant ตาม Runtime. Mermaid rendering, interactive Terminal และคำสั่งติดตั้งไม่ได้รันในรอบนี้.

## Remaining Gap Register และข้อเสนอให้ Owner

- **Native coverage** ยืนยัน publication authority ใน CONFIRM/PURPOSE และ Graph-backed Assessment แบบ counted acquisition สองลำดับตาม Contract. Graph-backed coordination แบบอื่น, absolute-date grounding และ unlicensed Event payloads นอกชุด controlled contrasts ยังมีหลักฐานจำกัด. Time adjunct ท้ายประโยคยังอยู่นอก approved Behavioral RED.
- **Historical gaps** คง Frozen baseline non-PASS, decoder และ historical artifact dependency ตามรายงานเดิม. Owner Full Suite, CPython 3.14.8, Remote CI, Linux และ Windows ยัง `NOT_TESTED`.
- **Owner recommendation** ตรวจ Runtime Diff คู่กับ exact Frame trace และ Graph ownership จาก Public Pipeline. หลังตรวจอิสระให้ Owner รัน CPython 3.14.8 และ Full Suite ตาม Quality Gate. TASK-022 คง OPEN ระหว่างรอ Owner และ ChatGPT ตรวจรับ. [Development History](../DESIGN.md#h-172--featv01-contextual-conversation--task-022-foundation-repair-consolidation)
