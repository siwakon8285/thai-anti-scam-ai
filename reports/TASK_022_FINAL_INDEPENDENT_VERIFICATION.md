# TASK-022 · Final Independent Verification

**`NEEDS_REVISION` · TASK-022 OPEN**

ผล regression ตรง H-172 ทุก Test ID/Subtest ID. พบช่องว่างเพิ่มที่ Admission ของ complete Graph-backed Assessment เมื่อ exact Graph witness ยังอยู่ แต่ค่า `ACQUIRE.quantity` หรือ `ACQUIRE.object` ใน Frame ขัดกับหลักฐาน. ข้อเสนอคือรับรองผลซ่อมเฉพาะขอบที่ผ่าน และคง Graph-backed Admission ไว้รอตรวจแก้.

## Semantic Evidence Mapping

Evidence object เดียวกันอาจปรากฏซ้ำได้ใน Candidate ที่เสนอ เช่น ส่ง issued edge เดิมสองครั้ง. Edge ที่ใช้ Evidence เดียวกันมี NFC span เดียวกัน ซึ่งเป็นช่วงไม่ว่างตาม structural validation. `source_coverage()` ปฏิเสธ path ที่ overlap ก่อนให้ Admission. สำหรับ mixed Assessment/Event เส้นทาง Event component อาจอ่าน dictionary ก่อน Coverage ของ Assessment แต่ Candidate ยังต้องผ่าน Coverage ก่อนรับ receipt. Negative control ที่ส่ง issued edge เดิมซ้ำกับ native Event ถูกปฏิเสธด้วย `SOURCE_GAP`. Native path มี 5 edges และ 5 distinct Evidence identities. จึงไม่มีหลักฐานว่า `id(evidence)` กลืนความหมายใน Candidate ที่ได้รับ Admission. [Source Coverage](../experiments/thai_pilot/evidence_validation.py#L33) · [Event validation](../experiments/thai_pilot/assessment_binding.py#L274)

## Graph-backed Admission

Native public positives «เขาไม่ดี. เขาได้รถยนต์มาสองคัน» และลำดับกลับผ่านทั้งสองแขน. ตรวจ exact producer witness, Snapshot, TextView, inferred edge, CandidateOwner และ `witness.supports(exact_frame)` แล้วผ่าน. Head ของ nominal phrase เป็น inferred edge เดิม และ Frame กับ QUANTITY part ต่างให้ `(2, 'คัน')`. Planner คง `ABSTAIN` สำหรับ composition หลาย Frame.

Negative control ใช้ Candidate และ witness ที่ออกจริงจากแต่ละลำดับ. เปลี่ยนเฉพาะ `ACQUIRE.quantity` จาก 2 เป็น 3 โดยคง QUANTITY part เดิม หรือเปลี่ยนเฉพาะ `ACQUIRE.object` เป็น «สมุด» โดยคง graph-backed phrase เดิม. `_registered_reading()` รับทั้ง **4/4 แขน** และคืน owner โดยไม่มี rejection reason. ผลนี้เป็น internal fault injection ที่ Admission. Public input ปกติทั้งสองลำดับให้ข้อมูลถูกต้อง และไม่มีหลักฐานว่าข้อความผู้ใช้ทั่วไปทำให้เกิดค่าที่แทนในการทดสอบ.

`_direct_statement()` เป็น Grammar eligibility check. `_graph_path_issue()` ตรวจ exact witness และใช้ `supports()` ตรวจ predicate, scope และ Evidence objects แต่ยังไม่ตรวจความสอดคล้องของ object กับ inferred THEME หรือจำนวนกับ licensed QUANTITY part. `_valid_graph_acquisition()` มีการตรวจสองส่วนนี้ใน partial recovery แต่ complete graph reading ผ่านอีกเส้นทาง. Proposed Test-first ให้ตรึง 4 negative arms ข้างต้นและรักษา native positives ก่อนพิจารณานำ check ที่ใช้ร่วมกันเข้าสู่ Admission. [Graph witness](../experiments/thai_pilot/noun_inference.py#L75) · [Graph Registration](../experiments/thai_pilot/source_binding.py#L157) · [Partial quantity validation](../experiments/thai_pilot/__init__.py#L420)

## Exact Frame, Answer Grounding และ Regression

`AUD-PUB-01/02` ผ่านทั้ง `meaning` และ `exact-realizer-frame`. `AUD-GRD-01` ผ่าน 10/10 แขน รวม object ที่ละไว้. เทียบ outcome และ failure/skip message ราย ID กับ H-172 โดยเก็บ occurrence ของ subtest ตามลำดับ.

| ชุด | ผลรอบนี้ | Exit | Exact records ตรง baseline |
| --- | --- | ---: | ---: |
| Independent Findings | 8/8 methods · 32 PASS subtests | 0 | 40 |
| Frozen S1 | 36/42 methods · 7 failure records, 1 error, 3 skips เดิม | 1 | 249 |
| Frozen S2 | 50/91 methods · 60 failure records, 34 errors เดิม | 1 | 446 |
| Normative Exact Wire | 97 PASS / 9 BLOCKED subtests | 0 | 121 |
| Broad | 442/529 methods · 115 failure records, 65 errors, 3 skips เดิม | 1 | 2,528 |

`NEW_REGRESSION=0` ในชุดเดิม. Frozen/Broad failure และ error records จัดเป็น `BASELINE_RED`. Decoder และ historical artifact arms คง `BLOCKED_DEPENDENCY`. Graph Admission negative control เป็นข้อค้นพบใหม่จาก probe เสริม. [H-172 regression baseline และ scope](TASK_022_FOUNDATION_REPAIR_CONSOLIDATION.md#regression-comparison)

## Environment และ Change Integrity

รันด้วย `PYTHONHASHSEED=0 python3.12 -B -`, CPython 3.12.13 บน Darwin arm64 และ deferred annotations ใน RAM. Guard กัน subprocess และ socket. **CPython 3.14.8 ยัง `NOT_TESTED`** เพราะ symlink ของ `.venv/bin/python3.14` ชี้ไปยังไฟล์ที่ไม่มี. **Owner Full Suite ยัง `NOT_TESTED`** เพราะมีส่วน Source Integrity ที่เรียก Git.

Inventory ก่อนเพิ่มรายงานมี 432 entries รวม 410 ไฟล์, 19 directories และ 3 interpreter symlinks. Manifest SHA-256 `d607cf8d49c3b2255d334dd3eb2a94d1c9fb91d05f9f0f3e6ccde376f49b5fc2`. Audit เปรียบเทียบ content SHA-256, modes และ symlink targets. การเปลี่ยนแปลงอยู่ที่รายงานนี้และ Development History. Runtime, Knowledge Resources และ Frozen Tests/Expected Results มีค่าเดิม.
