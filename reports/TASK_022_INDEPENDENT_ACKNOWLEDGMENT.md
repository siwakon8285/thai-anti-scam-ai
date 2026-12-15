# TASK-022 · Evidence-grounded Multi-frame Conversation

**OPEN / NEEDS INDEPENDENT REVIEW**

Pilot profile ปัจจุบันรับรู้ assessment และ ROLE หรือ counted acquisition ที่อยู่คนละอนุประโยคได้ โดยใช้ Grant ราย Frame. เมื่ออีก clause กำกวม ระบบรับรู้ได้เฉพาะ Frame ที่ทุกทางอ่านที่ผ่าน Admission เห็นตรงกัน และถามชี้แจงส่วนที่เหลือ. Grammar, Candidate Admission, quantity validation, WordNet witness และ Analysis Verdict คงเดิม.

## Root Cause และกลไก

ก่อนแก้ A2 «เขาไม่ดี. ผมเป็นครู» และ G6 «เขาไม่ดี. เขาได้รถยนต์มาสองคัน» รวมทั้งลำดับกลับ ได้ `SUPPORTED`, selected owner เดียวและ B1 `ACCEPTED`. G6 มี exact WordNet THEME proof. `_plan_supported_assessments()` คืน `UNSAFE_FRAME_COMPOSITION` เมื่อมีมากกว่าหนึ่ง Frame แม้ B1 ของ assessment จะผ่าน. Guard เดิมจึงครอบทั้งความพยายามสร้างความหมายเชื่อมกันและงานรับรู้ราย clause. [Planner](../experiments/thai_pilot/planner.py#L415)

กลไกใหม่จำกัดที่ exact period cue, หนึ่ง admitted pair, สอง Act และ direct asserted Frame ต่อ Act. ตรวจตำแหน่งหลักฐานคนละฝั่งและไม่มี antecedent turn. สำหรับ assessment ใช้ `_assessment_grant()` ซึ่งยังตรวจ exact selected proof, authority และเงื่อนไข S/R/B/C เดิม. สำหรับ Frame ทั่วไปต้องพบ exact Frame ใน admitted owner. ตรวจทุก Grant ก่อนเรียบเรียงและคง analysis relations เดิม. ใน `AMBIGUOUS` ต้องมี period stop เดียวกันในทุกทางอ่านที่ผ่าน และมีหนึ่ง Frame ที่ตรงทั้งค่าและ exact evidence. Grant ให้เฉพาะ common Frame ของ owner หนึ่งรายที่ยังถือ Frame ต้นฉบับ. [Period and grant checks](../experiments/thai_pilot/planner.py#L446) · [Ambiguous projection](../experiments/thai_pilot/planner.py#L511)

| ขอบ | Policy ที่รัน |
| --- | --- |
| Safe independent acknowledgment | สองประโยคจาก exact Frame Grants ตามลำดับ source. |
| Unsafe semantic composition | การเชื่อมที่ไม่มี period ที่กำหนด, relation/cue ที่หายไป, projected Frame ต่าง owner และ unresolved search ไม่เข้า route ใหม่. |
| Partial understanding | Licensed independent fragment คง unknown และรับรู้เฉพาะ assessment เดิม. |
| Ambiguous companion | เก็บ Analysis Verdict และคู่แข่งเดิม. รับรู้เฉพาะ common Frame ที่ผ่านเงื่อนไข unanimity แล้วถามชี้แจงอีกส่วน. |
| Unsupported | ไม่มี authorized frame ที่เข้าเงื่อนไข ใช้ผลเดิมและไม่สร้างข้อสรุป. |

แยกการรับรู้ราย clause จาก relation composition เพราะ Thai discourse connectives อาจมีหลาย semantic readings และต้องมีหลักฐานเฉพาะ. PyBot pinned revision ที่ดูใน `find()` แยก admissible reading จากการเลือกผลตอบ. Pilot ใช้ typed Grants ของตนเองและไม่ได้ใช้ corpus หรือ implementation จากสองแหล่ง. [Thai Discourse Treebank](https://aclanthology.org/2024.tacl-1.34/) · [Pinned PyBot lookup](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L4692)

## Behavioral Contract และ RED/GREEN

ตรึงผล M1–M4 และ N1–N3 ก่อนแก้. Focused RED บน CPython 3.14.8 พบ 8 behavioral failures ของ A2/G6 และ ambiguous peers ทั้งสองลำดับ. Negative direct planner controls สองรายการได้ TypeError เพราะ keyword ยังไม่มี. หลังแก้และเพิ่ม controls สำหรับ session กับ frozen profile ได้ 6 PASS methods ใน suite ใหม่. รวม quantity/Graph suites แล้วได้ 18 PASS methods, 0 failure/error/skip, Exit 0. Native OOV/partial และ non-period controls คงผลเดิม. Foreign Frame copy และ missing boundary ไม่ได้ Grant. [Oracle](../docs/task-022-independent-frame-acknowledgment.md) · [Test source](../tests/test_thai_pilot_independent_acknowledgment.py)

Frozen profile behavior คงไว้. ปัจจุบันเปิดอัตโนมัติเมื่อ joint recovery ใช้ bundled current snapshot ใน profile E. Python API ยอมรับ `acknowledge_independent=True` สำหรับ caller ที่ระบุ snapshot หรือ policy อื่น. Detached planner คงค่าเริ่มต้นเดิม. Default experimental CLI และ Session ใช้ current snapshot เดียวกัน. [Profile selection](../experiments/thai_pilot/__init__.py#L345)

## Actual Public Results และ Transfer

| Input | Actual result |
| --- | --- |
| เขาไม่ดี. ผมเป็นครู | SUPPORTED / ACKNOWLEDGE_INDEPENDENT. «เข้าใจครับ คุณกำลังประเมินคนที่พูดถึงว่า‹ไม่ดี›. ที่บอกคือคุณเป็นครู». ลำดับกลับส่ง ROLE ก่อน assessment. |
| เขาไม่ดี. เขาได้รถยนต์มาสองคัน | SUPPORTED / ACKNOWLEDGE_INDEPENDENT. รับรู้ assessment และได้รับรถยนต์ 2 คันแยกประโยค. ลำดับกลับคง exact owner และจำนวนของ acquisition. |
| ฉันไม่ดี. เขาได้ช้างมาสามตัว | SUPPORTED / ACKNOWLEDGE_INDEPENDENT. ประเมินตัวเองว่า «ไม่ดี». ผู้ถูกกล่าวถึงได้รับช้าง 3 ตัว. Transfer เปลี่ยน actor, noun และ cardinal ในกลไกเดิม. |
| ผมดี. เขาไม่เป็นครู | SUPPORTED / ACKNOWLEDGE_INDEPENDENT. ประเมินตัวเองว่า «ดี». คนที่พูดถึงไม่ได้เป็นครู. รูปสลับ polarity คงเครื่องหมายปฏิเสธใน ROLE. |
| เขาไม่ดี. ผมไปร้านกาแฟมา และลำดับกลับ | PARTIAL / ACKNOWLEDGE_SCOPED. คงช่วง unknown ของ destination และ assessment Grant เดียว. |
| เขาได้ลามาสองตัว. เขาไม่ดี | AMBIGUOUS / CLARIFY_INDEPENDENT. «เข้าใจครับ คุณกำลังประเมินคนที่พูดถึงว่า‹ไม่ดี›. ส่วนที่ยังอ่านได้หลายแบบ ช่วยขยายความอีกนิดได้ไหมครับ?». งด mention จำนวน/กรรมของ acquisition. คู่ที่ใช้ classification «นี่ไม่ใช่สมุด» ผ่านการตรวจร่วมในทั้งสองลำดับ. |
| เขาไม่ดี และผมเป็นครู | SUPPORTED / ABSTAIN ตาม policy รอบนี้สำหรับ cue ที่ไม่ใช่ period. |
| เขาไม่ดี เพราะผมเป็นครู หรือ เขาไม่ดี. ซซซ | UNSUPPORTED คงขอบ Grammar เดิม. ไม่มี Publication Grant. |

CLI pipe ให้ข้อความ A2 แบบสองประโยคและ Exit 0. Session สอง turn ได้ `PUBLISHED` และ `NO_CHANGE` ทั้งคู่. ไม่สืบทอด Grant, context origin หรือข้อกล่าวถึงครูไปยัง turn หลัง. A/B กับ B/A ในชุด M1/M2 เก็บ exact Frame Grants ตามลำดับจริง. Ambiguous controls ออก Grant เดียวกับ common Frame จาก owner ที่อยู่ใน Selection. รายการเหล่านี้เป็น development/transfer probes ที่เปิดเผย.

## Regression Attribution และ Runtime Diff

ใช้ `PYTHONHASHSEED=0` และ CPython 3.14.8 จาก Python Framework. Targeted ledger มี **209 methods, 184 PASS methods, 38 failure records, 4 errors, 3 skips, Exit 1**. เทียบตรง H-186 จำนวน 506 records และ historical baseline ที่เลือกเพิ่ม 349 records. เพิ่ม 22 PASS records และ **NEW_REGRESSION=0**. 38 failures และ 4 errors คง `BASELINE_RED` ตาม test/subtest ID. สาม skips เป็น `BLOCKED_DEPENDENCY` ของ S1 typed diagnostic reader/binding ใน R35 reference lane. [Targeted IDs](TASK_022_INDEPENDENT_ACKNOWLEDGMENT_REGRESSION.json)

Runtime เปลี่ยนสองไฟล์. ยืนยัน pre-image SHA-256 ของทั้งสองตรง baseline ก่อนสร้าง unified diff. `__init__.py` ส่ง response policy ให้ Planner. `planner.py` ใช้ admission checks เดิมและเพิ่มการเลือก independent acknowledgment พร้อม rendering จาก approved grants.

| Runtime path | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `experiments/thai_pilot/__init__.py` | `1a6e360a92150958f7cf0b7f9a15226a562bf63e1529e6665321f5923a1d472a` | `20b5b55560e90686a4c9d7f1fe50971561dfc09970bf58fcd75c90927ccc1c98` |
| `experiments/thai_pilot/planner.py` | `3bdaaf72328aeb219a37f2affc60e1c7da8bb4a7a56d8b28d06a545a04c7f30f` | `29976763dd9881dca7ee1b6a5dd75c44a31d1ab56408fa3bab029e98284b676d` |

[Exact Runtime diff](TASK_022_INDEPENDENT_ACKNOWLEDGMENT_RUNTIME.diff)

## Remaining Limitations

- Supported mixed pair ต้องมี period boundary และ Clause Admission ที่ตรวจได้. Evidence ของคู่ assessment กับ Project Graph acquisition เช่น «เขาไม่ดี. เขาได้จักรยานมาสองคัน» ยังไม่เข้า grammar ของกรณีนี้. Bare unknown clause เช่น «ซซซ» และคู่ที่มี dependency อื่นคงผลเดิม.
- Ambiguous acknowledgment จำกัดที่สอง clauses ซึ่งทุก selected admitted owner ตรงกัน exactly สำหรับหนึ่ง Frame. ไม่มีการรวม semantic facts จาก Fragment ที่ไม่ผ่าน Admission หรือใช้เฉพาะความหมายคล้ายกันแทน exact evidence.
- ทวน README, DESIGN และ Mermaid diagram แบบ static. Broad Suite, Owner Full Suite, Remote CI, Mermaid rendering, Human Evaluation และ held-out ยัง `NOT_TESTED`. TASK-022 คง OPEN.
