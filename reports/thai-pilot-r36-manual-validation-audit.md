# R36 — Manual Validation Root-Cause Audit

**Audit complete · รอ Owner และ ChatGPT ตรวจรับ** ผลในเครื่องยืนยันว่า API กับ Multi-turn CLI ใช้ Grammar และ resource snapshot เดียวกันเมื่อกำหนด checkout และ option ตรงกัน. R35 ให้ `readings=0` ในห้ากรณี assessment ที่ตรวจ ส่วน Phase 1 ได้ typed Frame ครบทั้งห้าและ Planner ยังแสดงสาระจาก Frame ไม่ครบ. พบช่องว่างแยกใน Memory ที่รับลักษณนามต่างจากที่ Counted Possession ยอมรับ. [หลักฐาน Phase 1](thai-pilot-r36-s1-test-first.md#8-phase-1--grammar-composition)

## 1. Runtime Parity Findings

| สิ่งที่ตรวจ | R35 Candidate | Phase 1 Owner checkout |
| --- | --- | --- |
| ตำแหน่ง | `/private/var/folders/6p/8cx8_9294s10q4v934jqdn9h0000gn/T/task-022-r35-candidate.5QE25YBG` | `/Users/siwakornbundi/Project/thai-anti-scam-ai` |
| Pilot fingerprint | `ddc1806a8a8f69c2600a4026d710412ee68ca387305cd5ca4d62e78e0bd6e6bb` | `b6f51bb441b236a1aba8133cdbdf63bfc29d9e8b7cb6b9e7f316e17ece2e76bd` |
| SHA-256 ของ Grammar ที่ import | `4f3d31f99181038cc531187be9ad4a3e712e2f40af46f9c215a17525c4038235` | `7f85d127bfbad84a67c8036675ab2a7915fc966ea7fdc5940100c97a3ddeeb6b` |
| Banner | `thai-pilot.r32.1` | `thai-pilot.r32.1` |
| Foundation snapshot digest | `223b877970e46fd36ba1eeae69c16b4f3c963541472bef5a7d8c67cb3a59bbc4` | ตรง R35 |
| CLI pipe เทียบ explicit API + `step()` | Diagnostic JSON ตรง 27/27 · Exit 0 | Diagnostic JSON ตรง 27/27 · Exit 0 |
| CLI PTY ทดลองจริงด้วย project venv และ Prompt Toolkit 3.0.53 | 6/6 เทียบ status, EXACT readings และ reply ตรง pipe · Exit 0 | 6/6 ตรง pipe · Exit 0 |

ใช้ macOS arm64 และ CPython 3.14.8. รัน `python3 -B -m experiments.thai_pilot --multi-turn` พร้อม `/debug`, `/json` และ reset แยกกรณีใน pipe. PTY ใช้ venv เดิมและ `--multi-turn` โดยวนหก input ใน session เดียว. ตรวจ origin ของ package, Grammar, Lexicon, Planner, CLI และ Session adapter จาก checkout ของแต่ละ process. ตรวจ SHA-256 และ modes ของ Candidate 213 paths ตรง Manifest รวม ledger `53a334e571d44193fd8f83c9aac56f847ab218ac88a263115efd31ef8a6d2d22`. Production fingerprint ตรงกันทั้งสองชุด. [R35 Manifest](thai-pilot-r35-candidate-manifest.json)

Entrypoint `__main__ → interactive.main → _chat → experimental_context.step` ใช้ `foundation_knowledge()` และเรียก `analyze(…, knowledge=snapshot, graph_profile="E", conversation_foundation=True)` ใน content route. API probe ใช้ option เดียวกัน. Lattice, Grammar, Arbitration และ Planner จึงเป็นเส้นทางเดียวกัน. `step()` ตรวจ Name route แยก ประเมิน Memory command หลังผลวิเคราะห์ แล้วส่งผ่าน accept/deliver. Banner อ่านค่าคงที่ `VERSION` จาก package และแสดงค่าเดียวกันสอง checkout. Foundation snapshot มี project resources 14 ชุดที่ version `project.r12/13/14/15/17/19/20/21/23/24/25/28/29/30` ทั้งสองชุด. Loader ใช้ PyThaiNLP ที่ pin revision, Thai WordNet OMW v2.0 และ Princeton WordNet 3.0 ตาม manifest ในเครื่อง. [CLI](../experiments/thai_pilot/interactive.py#L307) · [Session](../experiments/thai_pilot/experimental_context.py#L138) · [Analyzer และ VERSION](../experiments/thai_pilot/__init__.py#L27) · [PyThaiNLP](../experiments/thai_pilot/third_party/manifest.json) · [Thai WordNet](../experiments/thai_pilot/third_party/thai_wordnet/manifest.json) · [Princeton](../experiments/thai_pilot/third_party/princeton_wordnet/manifest.json)

| P0 input | R35 API และ CLI | Phase 1 API และ CLI | จุดต่างที่ตรวจได้ |
| --- | --- | --- | --- |
| หนังสือไม่ดี | UNSUPPORTED, EXACT 0 | SUPPORTED, EXACT 1 | negative quality Frame มีแล้ว. Planner ตอบปฏิเสธเรื่องหนังสือโดยละคุณสมบัติ |
| ผมดี | UNSUPPORTED, EXACT 0 | SUPPORTED, EXACT 1 | assessment.person=SPEAKER มีแล้ว. Planner ใช้ «เรื่องที่ถามถึง» |
| ผมไม่เป็นครู | SUPPORTED, EXACT 1 | SUPPORTED, EXACT 1 | legacy role-negative ทั้งคู่ |
| หนังสือ ดี | SUPPORTED, EXACT 1 | SUPPORTED, EXACT 1 | legacy noun quality ทั้งคู่ |
| ผมมีขนม 5ชิ้น | SUPPORTED, EXACT 1 | SUPPORTED, EXACT 1 | POSSESS ขนม (5, ชิ้น) ทั้งคู่ |
| ผมมีขนม 5 ชิ้น | SUPPORTED, EXACT 1 | SUPPORTED, EXACT 1 | Frame เท่ากรณีติดกัน ยกเว้นพิกัด classifier |

`analyze(text)` แบบ default ให้ status, Frame และ Plan เหมือน explicit API ในชุดนี้. ความต่างของ payload ที่พบในบางกรณีอยู่ที่ graph observations และ counters เพราะ explicit graph profile เปิด diagnostic lookup แม้มี complete reading. บน Phase 1 การปิด `compositional` หรือเรียก `analyze(text, graph_profile="E")` โดยไม่เปิด foundation ทำให้สามตัวควบคุม assessment กลับเป็น EXACT 0 ซึ่งเป็นผลจาก option ตามซอร์ส. CLI ในเครื่องตั้ง option เปิดทั้งคู่. [Option resolution และ diagnostics](../experiments/thai_pilot/__init__.py#L213)

## 2. Candidate Path Failure Analysis

ตารางครอบคลุม edges ที่ `build_lattice()` ส่งออกทั้งหมด 39 edges ในห้ากรณี. `E` เป็น ID เฉพาะแถว. ทุกพิกัดใช้ RAW=NFC แบบครึ่งเปิดและ mapping `EXACT`. Edge ที่มี sense ID เป็น project `GROUNDED` และไม่มี graph inference หรือ transform. Sense `s.008/010/043/053/055/081` มาจาก R7, `s.120/121/127/133` จาก R11 และ `r28.familiar.sense` จาก R28. `UNKNOWN` เป็น placeholder ภายใน lattice และไม่มี sense แม้ Entry default ส่งค่า status `GROUNDED` ออกใน JSON. Edges แต่ละแถวตรงกันทั้งสอง checkout.

| Input | Exported edges ทั้งหมด | ทางเดินจาก offset 0 ถึงจบ · ✓ = Phase 1 compose ได้ | EXACT attempts/readings R35 → Phase 1 |
| --- | --- | --- | --- |
| ผมดี | E1 ผม [0,2) PERSON/s.008 · E2 ม [1,2) UNKNOWN · E3 ดี [2,4) ADVICE/s.053 · E4 ดี [2,4) QUALITY/s.127 | E1→E3 / E1→E4 ✓ | 2/0 → 2/1 |
| เขาไม่ดี | E1 เขา [0,3) PERSON/s.010 · E2 ไม่ [3,6) NEG/s.055 · E3 ดี [6,8) ADVICE/s.053 · E4 ดี [6,8) QUALITY/s.127 | E1→E2→E3 / E1→E2→E4 ✓ | 2/0 → 2/1 |
| หนังสือไม่ดี | E1 หนังสือ [0,7) NOUN/s.043 · E2 นั [1,3) UNKNOWN · E3 ง [3,4) UNKNOWN · E4 สื [4,6) UNKNOWN · E5 อ [6,7) UNKNOWN · E6 ไม่ [7,10) NEG/s.055 · E7 ดี [10,12) ADVICE/s.053 · E8 ดี [10,12) QUALITY/s.127 | E1→E6→E7 / E1→E6→E8 ✓ | 2/0 → 2/1 |
| ผมเป็นครูดีครับ | E1 ผม [0,2) PERSON/s.008 · E2 ม [1,2) UNKNOWN · E3 เป็น [2,6) COPULA/s.120 · E4 เป็น [2,6) SKILL/s.121 · E5 น [5,6) UNKNOWN · E6 ครู [6,9) ROLE_NOUN/s.133 · E7 รู [7,9) UNKNOWN · E8 ดี [9,11) ADVICE/s.053 · E9 ดี [9,11) QUALITY/s.127 · E10 ครับ [11,15) PARTICLE/s.081 · E11 รั [12,14) UNKNOWN · E12 บ [14,15) UNKNOWN | E1→E3→E6→E8→E10 / E1→E3→E6→E9→E10 ✓ / E1→E4→E6→E8→E10 / E1→E4→E6→E9→E10 | 4/0 → 4/1 |
| ผมเป็นครูไม่ดีจ้า | E1 ผม [0,2) PERSON/s.008 · E2 ม [1,2) UNKNOWN · E3 เป็น [2,6) COPULA/s.120 · E4 เป็น [2,6) SKILL/s.121 · E5 น [5,6) UNKNOWN · E6 ครู [6,9) ROLE_NOUN/s.133 · E7 รู [7,9) UNKNOWN · E8 ไม่ [9,12) NEG/s.055 · E9 ดี [12,14) ADVICE/s.053 · E10 ดี [12,14) QUALITY/s.127 · E11 จ้า [14,17) PARTICLE/r28.familiar.sense | E1→E3→E6→E8→E9→E11 / E1→E3→E6→E8→E10→E11 ✓ / E1→E4→E6→E8→E9→E11 / E1→E4→E6→E8→E10→E11 | 4/0 → 4/1 |

เส้นที่เริ่มภายในคำ เช่น E2 ของ «ผมดี» และ E2–E5 ของ «หนังสือไม่ดี» ไม่มีเส้นจากจุดเริ่มมาถึง offset นั้น. จึงไม่เป็น Unknown ใน Candidate ที่ครอบข้อความ. Sense ที่ช่วงเท่ากัน เช่น QUALITY/ADVICE และ COPULA/SKILL ได้เข้าการประกอบทุกทาง. ADVICE ไม่เข้าช่อง QUALITY และ SKILL ไม่เข้าช่อง role copula. Phase 1 อ่านได้เฉพาะทางที่มี slot และ scope ครบ. Selected Candidate ทั้งห้ากรณีเก็บ path ที่ระบุ ✓ และ Frame evidence ตรงกับ edges ของ path นั้น. ใน R35 ทั้งห้ามี connected paths แต่ไม่พบ complete Frame ที่ผ่าน Grammar. [Lattice export และ path traversal](../experiments/thai_pilot/lexicon.py#L72) · [Phase 1 composition](../experiments/thai_pilot/grammar.py#L451)

| Phase 1 Frame | Clause polarity/scope | Subject และ quality attachment |
| --- | --- | --- |
| ผมดี | POSITIVE, DIRECT/ASSERTED | `SPEAKER`, CLAUSE_PREDICATE, ดี `s.127`, modifier polarity `None` |
| เขาไม่ดี | NEGATIVE/PREDICATE, DIRECT/ASSERTED | `THIRD_PARTY`, CLAUSE_PREDICATE, NEG [3,6), modifier polarity `None` |
| หนังสือไม่ดี | NEGATIVE/PREDICATE, DIRECT/ASSERTED | object หนังสือ, CLAUSE_PREDICATE, NEG [7,10), modifier polarity `None` |
| ผมเป็นครูดีครับ | POSITIVE, DIRECT/ASSERTED | actor SPEAKER, role ครู, ROLE_COMPLEMENT, modifier POSITIVE |
| ผมเป็นครูไม่ดีจ้า | POSITIVE, DIRECT/ASSERTED | actor SPEAKER, role ครู, ROLE_COMPLEMENT, modifier NEGATIVE [9,12) |
| ผมไม่เป็นครู | NEGATIVE/PREDICATE, DIRECT/ASSERTED | legacy role ครู, NEG [2,5), ไม่มี assessment |

## 3. Confirmed Root Causes

1. **R35 zero readings** · `_nominal()` มีทางตรงของ `NOUN QUALITY` แต่ `_front()` รับ PERSON เป็น actor และ `ENTITY_SLOTS` ไม่มี QUALITY เป็น predicate head. `COPULA/ROLE` เดิมรับ `ROLE_NOUN` แบบ bare และปฏิเสธ modifier ที่เหลือใน cursor. Phase 1 เพิ่มการประกอบ typed assessment ที่ top-level clause แล้ว. [Grammar](../experiments/thai_pilot/grammar.py#L451) · [ENTITY_SLOTS](../experiments/thai_pilot/resources.py#L21)
2. **Phase 1 ตอบไม่ครบแม้มี Frame** · `_entity_reply()` ใช้ object หรือป้ายทั่วไป และทางลบใช้ข้อความปฏิเสธทั่วไป. ดังนั้น person referent และ role modifier ไม่ถูก Realizer ใช้ตาม PQ/PR. P0 ยืนยัน publication ของข้อความที่ Planner ผลิตจริง. [Planner](../experiments/thai_pilot/planner.py#L50)
3. **ช่องว่างที่ขอบ Memory** · `step()` คำนวณ Analysis/Sufficiency ก่อนอ่านคำสั่งและข้าม Memory เมื่อ `ABSTAIN`. คำสั่ง opt-in ที่ตรง typed memory grammar ยังทำงานเมื่อ Pilot analysis เป็น `UNSUPPORTED` ตามขอบ R22. `memory_language.read()` ตรวจ grounded noun และ unit แยกกัน จึงไม่มี compatibility check แบบ `quantity_part()`. ตรวจพบผลต่างนี้ทั้ง R35 และ Phase 1. [R22 contract](../docs/thai-pilot-r22-contract.md) · [Memory admission](../experiments/thai_pilot/memory_language.py#L46) · [Classifier compatibility](../experiments/thai_pilot/phrases.py#L167)

## 4. Unconfirmed Hypotheses

ผล Manual เดิมมีเพียงกลุ่มกรณีอ้างอิงในคำสั่ง โดยยังไม่มี transcript, absolute module origins, exact input code points, cwd, snapshot digest และ option ของ run เดิม. การโหลด R35 แทน Phase 1 และการปิด feature gate ทำให้เกิดอาการ EXACT 0 ซ้ำได้. สาเหตุที่ run เดิมเลือก source หรือ option ใดยังยืนยันไม่ได้. Banner อย่างเดียวให้ค่าเดียวกันทั้งสองชุด. สำหรับ numeric spacing ไม่พบความต่างระหว่างสอง literal ที่ขอทดสอบ. U+200B ทำให้ zero readings ได้จริง แต่การปรากฏใน Manual เดิมยังไม่มีหลักฐาน.

## 5. Resource Licensing Gaps

ตรวจ `foundation_knowledge().exact()` ของทั้งห้ารูปได้ 0 project entries. ทั้งหมดมี PyThaiNLP L1. `สูง` พบ 8 Thai OMW associations, `คน` 4 และ `คุย` 2 เป็น `ASSOCIATED_ONLY` ทั้งหมด. `กี่` และ `ไหน` ไม่พบ associations ใน probe นี้. ไม่มี held-out data หรือการเลื่อนสถานะจาก WordNet.

| รูป | ข้อเสนอใน schema `thai-lexical-kb.1` เดิม หลัง Owner ตรวจ sense | ขอบที่ต้องทดสอบ |
| --- | --- | --- |
| สูง | Reviewed `QUALITY` sense ของคุณสมบัติความสูง ผ่าน `source/lexeme/sense/form` และทวนคำจำกัดความไทย | บุคคลหรือวัตถุที่เหมาะสม เทียบความหมายระดับ/ราคา. รักษาส่วนต่างของ sense และ NEG |
| คน | Reviewed nominal sense ของมนุษย์ใน `NOUN` และแยก sense อื่นหากมีหลักฐาน | ห้ามแทนเป็น pronoun/actor อัตโนมัติ. ตรวจ noun predication กับ `COPULA ROLE_NOUN` ซึ่งเป็นคนละ slot รวมคำประสมและตัวนับ |
| กี่ | Reviewed interrogative quantity sense โดยพิจารณา `WH_QUANTITY` ที่มีอยู่ | Grammar เดิมอ่าน WH_QUANTITY ใน REMAIN ที่มี theme. POSSESS + ASPECT + count question และ omitted referent ต้องมีสัญญาแยก |
| ไหน | Reviewed `WH` sense ที่จำกัด selection หรือ location ตามคำจำกัดความ พร้อมแยก sense ถ้าจำเป็น | ตรึง target role, question range และ scope. รูปคำเพียงอย่างเดียวไม่ให้คำตอบสถานที่หรือเจ้าของ |
| คุย | Reviewed `VERB` sense ของการสนทนา พร้อม argument classes ใน schema เดิม | `เป็นเพื่อนกัน` ต้องมี construction ที่ผูก relation, reciprocal และ modality. การ license verb อย่างเดียวไม่อนุญาตให้ประกาศความสัมพันธ์ |

ให้ทดสอบแบบ resource A/B ต่อคำที่อนุมัติ โดยคง Runtime เดิมและใช้ records ที่มี project review/provenance. สำหรับ «อยู่บ้าน» ให้พิจารณา stative locative sense ของ «อยู่» แยกจาก ASPECT ที่ licensed อยู่แล้ว พร้อมตรวจช่องสถานที่ใน Grammar ก่อนเสนอเพิ่ม. ห้ามใช้ synonym ของ `ไป` เพื่อยืนยันว่าผู้ใช้เคลื่อนที่. [Resource schema](../experiments/thai_pilot/knowledge.py#L117) · [WH_QUANTITY grammar](../experiments/thai_pilot/grammar.py#L688)

## 6. Cross-layer Failure Mapping

| กรณี | ผล และชั้นแรกที่หยุด |
| --- | --- |
| 5ชิ้น เทียบ 5 ชิ้น | ทั้งคู่ครบทาง `OPAQUE` cardinal [8,9) → `CLASSIFIER/PIECE` [9,13) หรือ [10,14). `SPACE` ถูกตัดก่อน Grammar จึงได้ `POSSESS(ขนม, 5 ชิ้น)` และคำตอบเท่ากัน. เลขไทย ๕ และ NBSP ผ่าน. U+200B, decimal, alphanumeric และ classifier ผิดไม่ยืนยันจำนวน |
| พรุ่งนี้ผมไม่อยู่บ้าน | `TIME/FUTURE → PERSON → NEG → ASPECT/ONGOING → NOUN` มี full path แต่ไม่มี locative predicate ที่ license. รูปบวกและรูปตัดเวลาก็ไม่ผ่าน. คู่ `พรุ่งนี้ผมไม่ไปบ้าน` ผ่าน MOVE/DIRECT/FUTURE/NEGATIVE จึงไม่ใช่ NEG failure ทั่วไป |
| คุยเป็นเพื่อนกันได้ไหมครับ | «คุย» [0,3) ยัง unknown. ส่วนที่เหลือมี `COPULA/SKILL`, `RELATION`, `RECIPROCAL`, `ABILITY/ACQUIRE`, `POLAR`, `PARTICLE`, และทาง `LINK/PURPOSE` ที่ซ้อนกับ «เพื่อน». ไม่มี complete social-relation/permission Frame. R35 เดิมเป็นเช่นเดียวกัน |
| ผมมีอยู่กี่ตัว | «กี่» [8,11) เป็น L1 แต่ไม่มี typed edge. มี POSSESS, ASPECT และ CLASSIFIER. ไม่ผ่านทั้ง Grammar และ Memory reader. Reader อาจ match «อยู่» ในช่องคำนาม แต่ `entity_id()` ปฏิเสธ ASPECT. ผลเดิมแม้มี fact ขนมใน store |
| ผมมีหมู 6 ตัว | Base lattice มี unknown «หมู» [4,7). Graph reparse ส่ง counted `POSSESS(หมู,6 ตัว)` ให้ Planner. เป็นคำบอกเล่าและไม่มี memory command. แม้ใส่ «จำไว้ว่า» ก็ยังเขียนไม่ผ่าน เพราะ Memory ใช้ exact grounded NOUN และ «หมู» มีเฉพาะ proof ใน graph สำหรับทางอ่านที่ตรวจ |
| ข้อความแก้ชื่อไม่สมบูรณ์ | Seed `ผมชื่อเมฆ` และ explicit SET ขนมเดียวกัน. «เมื่อกี้บอกชื่อผิด» ได้ fallback ส่วน «เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อ» เข้า Name route และขอชื่อเพิ่ม ทั้ง NameFact และ Structured Memory store คง object เดิม. ถามชื่อและจำนวนที่จำไว้ภายหลังได้ค่าเดิม |

**Memory trace** · ordinary pig assertion เรียก Analysis แล้วตรวจ authority-bearing grammar แต่ไม่เข้า store operation. Positive control «จำไว้ว่า ผมมีขนม 5 ชิ้น» ได้ Pilot `UNSUPPORTED` แต่ memory grammar ตรวจ `SET`, validate, publish, commit ตามลำดับ. READ «ผมมีขนมกี่ชิ้น» อ่าน fact ที่จำไว้พร้อมข้อความระบุแหล่ง. Short write และ flush error ให้ `PUBLICATION_UNCONFIRMED`, store เดิม. Input ยาวที่ให้ `ABSTAIN` เรียก memory reader 0 ครั้ง. Negative control «จำไว้ว่า ผมมีขนม 5 ตัว» ได้ `WRITE` เก็บ `item-animal` ทั้งสอง checkout แม้ ordinary counted grammar ปฏิเสธ classifier เดียวกัน. เป็นหลักฐานของความต่างทาง validation ของสองเส้นทาง. [Session](../experiments/thai_pilot/experimental_context.py#L138) · [Memory receipt](../experiments/thai_pilot/structured_memory.py#L206)

## 7. Regression Risks

- การใช้ banner เป็นตัวบอก revision จะรวมผลจากคนละ Grammar. การเทียบทั้ง JSON โดยละเลย profile อาจตีความ diagnostics ต่างเป็น semantics ต่าง.
- การเปลี่ยน token boundary เพื่อแก้ช่องว่างที่ทำงานอยู่แล้วอาจกลืน classifier, decimal, opaque IDs หรือ evidence spans.
- การ license รูปคำจาก association โดยไม่แยก sense อาจสร้าง PERSON ผิดบทบาท, กลืน `ASPECT` ของ «อยู่», หรือเอา capability ไปยืนยันความสัมพันธ์. NEG ต้องคง operand จาก scoped Frame.
- การใช้ Pilot `SUPPORTED` เป็น gate เดียวสำหรับทุก Memory operation จะตัด exact SET/READ ที่ R22 อนุมัติ. การคง gate เดิมโดยไม่ตรวจ noun–classifier compatibility จะยังเก็บ typed unit ที่ขัดกับ Grammar. การเพิ่ม authority จาก graph-only noun ต้องตัดสินแยก.
- รัน `python3 -B -m unittest -q tests.test_thai_pilot_r36_s1_phase1 tests.test_thai_pilot_r35` ผ่าน 19 methods, Exit 0. ตรวจ SHA-256 ของ Runtime, frozen tests, docs/oracles และทรัพยากรใน inventory ก่อนและหลัง. ผลนี้ครอบคลุมขอบของชุดที่รัน. ไม่มีการเปลี่ยน expected results.

## 8. Proposed Test-first Contracts

| Test contract | Positive และ negative controls |
| --- | --- |
| Provenance และ parity | ตรึง absolute origin, source/resource digest และ options ของ API, pipe และ PTY. R35 และ Phase 1 ต้องแยกด้วย fingerprint. Compare Frame, evidence, selected owner, Plan และ publication ใน snapshot เดียวกัน |
| Assessment lineage | สอง subject roles, noun quality negation, role modifier negation และ bare role NEG. Assert subject, sense, attachment, polarity และ provenance ใน Plan แยกจาก sink. สลับ lexical candidates โดยห้ามยืม proof แม้ span เท่ากัน |
| Count spacing | ติด/เว้นวรรค, NBSP, Thai digits ภายใต้ classifier เดิม ให้ proposition เท่ากันและ spans ตรงตาม RAW. คง negative controls สำหรับ classifier ผิด, decimal, malformed/opaque และ U+200B ตามหลักฐานก่อนรอบ |
| Licensing และ semantic gaps | A/B แยก `สูง/คน/กี่/ไหน/คุย` และ `อยู่`. ก่อนให้ license ต้องคง no confirmed reading. หลัง approve sense ตรวจ resource transfer แยกจาก Grammar, Scope, answer availability และ unknown referent |
| Memory authority | แยก ordinary assertion, explicit SET/READ, graph-only noun, missing referent, quote/hypothetical, classifier ผิดและ search incomplete. คง authorized R22 route. ตรึง unit–noun compatibility ก่อนเปลี่ยนผล `WRITE` ของ negative control. ตรวจ publication fail และ NameFact+Store preservation แยกกัน |

## 9. Remaining NOT TESTED

Owner manual process จริงและข้อมูล option/module/hash ของ run เดิม, อักขระจริงนอก literals ที่ให้, full suite ที่เรียก Git, cross-platform terminal, resource transfer หลัง Owner อนุมัติ license, S1 typed decoder และความถูกต้องของ PQ/PR/PA หลังแก้ Planner. Audit นี้ใช้ข้อมูลทดสอบใน RAM และไม่เริ่ม implementation.

## 10. Recommended Minimal Implementation Order

1. ทำให้ผล replay บอก checkout/source fingerprint, resource digest, options และ code points ได้ในช่องตรวจที่มีอยู่ และเทียบกับ manual run เดิมเมื่อมีหลักฐาน.
2. ปิดช่องว่าง S1 Candidate ownership และ incomplete diagnostics ที่ค้างจาก Phase 1 แล้วต่อ typed assessment เข้า Planner พร้อมทดสอบ PQ/PR/PA. ไม่มีหลักฐานให้แก้ segmentation สำหรับห้ากรณี assessment หรือตัวเลขสองรูปที่ทดสอบ.
3. ให้ Owner ตรึงสัญญา Memory เรื่อง noun–classifier compatibility และสิทธิ์ของ typed command lane แยกจาก Planner. ใช้ผล compatibility ที่ตรวจได้ร่วมกันก่อนขยายการเขียนหรือ retrieval.
4. พิจารณา resource licensing ทีละ semantic family ตามข้อเสนอเดิม. เพิ่ม construction สำหรับ locative state, social/reciprocal modality และ WH count/context เฉพาะเมื่อ reviewed sense และ Test Contract พร้อม. รอ Owner/ChatGPT ตรวจรับก่อนเปลี่ยน Runtime.
