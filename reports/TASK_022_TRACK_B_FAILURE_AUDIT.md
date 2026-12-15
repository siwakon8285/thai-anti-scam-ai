# TASK-022 · Track B Failure Analysis & Conversational Foundation Audit

**OPEN · Independent Root Cause Audit · Implementation NOT AUTHORIZED**

`feat/v0.1-contextual-conversation` · Experimental Thai Pilot

## ข้อวินิจฉัยและขอบหลักฐาน

กรณีคำศัพท์เดี่ยวทั้งหกและประโยคในกลุ่ม Semantic Composition ทั้งแปดคืน `UNSUPPORTED` โดยไม่มี Semantic Candidate ให้จัดอันดับ. ทางแบ่งที่เห็นมาจากขอบที่เข้า lattice ได้และทางที่ใช้รายงานช่วงไม่รู้จัก. ความรู้ว่ารูปคำเต็มมีอยู่ใน Word List หรือ WordNet ยังไม่ให้สิทธิ์กับ Grammar. อีกสามกลไกเกิดคนละจุด ได้แก่ ไวยากรณ์ปฏิเสธความสามารถแบบท้ายกริยา, การส่งต่อเหตุการณ์และผู้ถูกถามระหว่าง Turn และกรอบอนุญาตแก้ชื่อ. หลักฐานไม่มีกรณีที่ Candidate Rank เลือกความหมายผิดในชุดคำศัพท์เป้าหมาย. [Trace L/S/D/A/B และ controls](TASK_022_TRACK_B_AUDIT_TRACE.json)

ใช้ข้อความที่ Owner ระบุใน TASK และข้อความควบคุมสมมติ. ผล Owner ที่ยืนยันตรงจากข้อความที่ให้มาคือคำตอบของ «ทำอะไรได้บ้าง» ซึ่ง replay ได้ตรงทุกอักขระ. ลำดับทั้งหมดและ state ของการสนทนาต้นฉบับนอกสิ่งที่ให้มาเป็น `UNKNOWN`. ผล Turn อื่นในรายงานเป็นผล replay. ชุด L/S, ชุดแก้ชื่อ A และชุดต่อแผน B เปิด Session แยกกัน. ตัวเรียกคือ Public `experimental_context.new_session()` และ `step()` ที่ Track B ใช้. Pass ที่มี instrumentation กับ pass ปกติตรงกันทั้ง 46 Turn ในส่วนผลและ state ที่เปรียบเทียบ. [คำสั่งและตัวเก็บ trace](TASK_022_TRACK_B_AUDIT_REPLAY.md) · [Track B entry point](../scripts/experiments/owner_human_evaluation_r2.py#L199)

## 1. Lexical Candidate Trace

ค่าช่วงเป็น **RAW/NFC code-point offsets แบบ end-exclusive**. Raw และ Matching Text เท่ากันในทั้งหกกรณี. JSON เก็บทุก adjacency bucket, ขอบที่ออกมาเป็นเพียง observation, exact paths ที่เดินถึงท้ายข้อความ, path ที่ส่งให้ `parse`, ผลที่ producer สร้าง, admission และ selected indices. ขอบที่อยู่ใน bucket แต่ไม่มีทางเข้าจาก offset 0 แยกได้จาก exact path. `UNKNOWN` ที่ใช้แทนช่วงว่างมี Entry default metadata. ใช้ kind และ sense ID ประกอบการตรวจสิทธิ์ของความหมาย.

| Raw = NFC | Exact path ที่ส่งให้ Grammar | Recognition/association ที่ใช้แทน token ไม่ได้ | ผลและหลักฐานที่ไม่เข้าสู่ Grammar |
| --- | --- | --- | --- |
| L1 «หมา» | `ห[0,1) UNKNOWN → มา[1,3) ASPECT/PRIOR หรือ MOVE/ORIGIN` | L1 «หมา» [0,3), L2 dog `02084071-n` แบบ `ASSOCIATED_ONLY` | 2 paths, 0 candidates, diagnostic unknown [0,1). ไม่มี edge «หมา» เต็มช่วง |
| L2 «หมาผม» | `ห[0,1) → มา[1,3) ASPECT หรือ MOVE → ผม[3,5) PERSON/SPEAKER`. ม [4,5) เป็น bucket ที่เข้าไม่ถึง | L1 และ L2 ของ «หมา» [0,3) | 2 paths, 0 candidates. ไม่มี nominal head ของสัตว์หรือความสัมพันธ์เจ้าของ |
| L3 «พาหมา» | `พา[0,2) UNKNOWN → ห[2,3) UNKNOWN → มา[3,5) ASPECT หรือ MOVE` | L1 «พา» และ «หมา» ครบสองช่วง. Trace นี้ไม่แสดง L2 ของสองช่วงนั้น | 2 paths, 0 candidates. ไม่มี verb/theme reading. Diagnostic รวม [0,3) |
| L4 «โรงเรียน» | `โร[0,2) UNKNOWN → ง[2,3) UNKNOWN → เรียน[3,8) VERB/LEARN`. ย [6,7) กับ น [7,8) เป็น buckets ที่เข้าไม่ถึง | L1 «โรงเรียน» [0,8), «โร», «โรง». L2 คำเต็ม 5 noun senses แบบ association | 1 path, 0 candidates. Diagnostic รายงาน [0,3) ส่วนคำเต็มยังไม่มี place edge |
| L5 «ห้าง» | `ห้า[0,3) CARDINAL_WORD/5 → ง[3,4) UNKNOWN` | L1 «ห้าง» [0,4), L2 noun `03176763-n` | 1 path, 0 candidates. ไม่มีการสร้าง Quantity Frame. Diagnostic รายงาน [3,4) |
| L6 «ขนมหวาน» | `ขนม[0,3) NOUN → ห[3,4) UNKNOWN → วา[4,6) UNKNOWN → น[6,7) UNKNOWN`. `นม[1,3)` และ ม [2,3) อยู่ใน buckets ที่เข้าไม่ถึง | L1 «ขนมหวาน» [0,7) และ «หวาน» [3,7). L2 คำเต็ม 2 noun senses. ไม่มี edge modifier «หวาน» | 1 path, 0 candidates. Diagnostic รายงาน [3,7) |

**จุดสูญเสีย** `build_lattice` ใช้ matches จาก Knowledge Snapshot และขอบของ written units. เมื่อ offset ไม่มีทางอ่านที่ใช้ได้จะเพิ่ม UNKNOWN ขนาดหนึ่ง cluster. L1/L2 เข้ามาในขั้นตรวจผลหลัง `_analyze` จึงมองเห็นคำเต็มได้แม้ `parse` ไม่เคยรับ edge นั้น. Recognition บางส่วนถูกเรียกจาก grammar เฉพาะ construction ที่รองรับเพื่ออธิบายช่องที่ยังไม่รู้. L2 L3 «พาหมา» เป็นตัวอย่างที่ทั้งสอง spans อยู่ใน L1 แต่การเลือก spans สำหรับ L2 เริ่มจาก unknown ที่รวมแล้ว, exact edges หรือ whole input จึงไม่มีการส่งต่อทุก L1 span ให้ lookup L2 โดยอัตโนมัติ. ทั้งหกกรณี Exact Lattice มี observed-only rows 0. [Lattice](../experiments/thai_pilot/lexicon.py#L98) · [L1](../experiments/thai_pilot/vocabulary.py#L148) · [L2 spans](../experiments/thai_pilot/semantics.py#L98) · [Call order](../experiments/thai_pilot/__init__.py#L403)

**คะแนน** `paths` เดินทางได้หลายทาง. `_uncovered` ใช้ขอบยาวสุดในแต่ละ offset เพื่อรายงาน diagnostic เมื่อไม่มี alternatives. Semantic rank วัดจำนวน code points ในช่วง unknown ของ admitted candidates หลัง parse. ทั้งหกกรณีไม่มี candidate score และไม่มี selected semantic path. Exact และ Graph stages ของกรณีที่ตรวจไม่ได้หยุดเพราะเพดาน และ Orthography ไม่สร้าง accepted spelling repair ใน L/S. [Exact enumeration](../experiments/thai_pilot/lexicon.py#L166) · [Diagnostic path](../experiments/thai_pilot/__init__.py#L196) · [Semantic ranking](../experiments/thai_pilot/__init__.py#L813)

**Graph gate** ใน S6 «ผมไปโรงเรียนไม่ได้» พบทั้ง 5 noun senses เมื่อมี head `MOVE/DESTINATION` แต่ `classified` ไม่มี `FACILITY` ที่ใช้ได้แม้แต่ sense เดียวใน snapshot นี้. C4 ตัด «ไม่ได้» แล้วให้ผลเหมือนกันด้าน destination. ใน S8 head `EAT` พบทั้ง 2 senses ของ «ขนมหวาน» แต่ไม่ผ่าน `FOOD` anchor. แยก taxonomy witness ที่ขาดจากการมี lexical association. `หา` กับ `ที่ห้า` ถูกลองโดย Graph ใน B2 แต่ไม่มี witness สำหรับ «ห้าง». การเปลี่ยน anchor แบบใดจะเพิ่ม coverage โดยไม่เพิ่ม false positive ยัง `UNKNOWN`. [Graph search และ scope gates](../experiments/thai_pilot/noun_inference.py#L209) · [Anchor inventory](../experiments/thai_pilot/noun_anchors_r16.json)

## 2. Semantic Composition Trace

ทั้งแปดแถวได้ fallback เดียวกัน. Path ที่ส่งเข้า Grammar มีหลักฐานย่อยตามตาราง แต่ trace มี 0 candidate admissions, 0 Frames และ 0 Relations ในผลของทุกแถว. Actor/Modality ที่เห็นใน local producer หรือตัว token จึงยังใช้เป็นผลอ่านเชิงความหมายไม่ได้. [Public trace กลุ่ม S และ C](TASK_022_TRACK_B_AUDIT_TRACE.json)

| Turn | หลักฐานที่ตรวจได้ | กลไกที่หยุดและผลต่อผู้ใช้ |
| --- | --- | --- |
| S1 «ผมชอบหมา» | `PERSON/SPEAKER + PREFER`. คำเต็ม «หมา» มี L1/L2 แต่ไม่มี head NOUN | `_nominal` ขาด complement ที่ใช้ได้. C1 «ผมชอบชา» ให้ `PREFER/SPEAKER/ชา/PREFERRED`. Actor กับ preference cue อ่านได้ในระดับคำ |
| S2 «ผมชอบเลี้ยงหมา» | มี SPEAKER/PREFER. «เลี้ยง» เป็น L1. «หมา» ยังไม่เข้า lattice เป็น NOUN | ขาด lexical verb/theme ก่อนเข้า `_preferred_activity`. จึงยังบอกไม่ได้ว่า construction ที่ครบจะรองรับกรณีเลี้ยงสัตว์ได้หรือไม่ |
| S3 «วันนี้หมาผมป่วย» | TIME/PRESENT และ PERSON/SPEAKER ที่ตำแหน่งหลัง «หมา». L1/L2 ให้ร่องรอยของหัวสัตว์และ «ป่วย» | ขาดหัวนามและ grounded predicate สภาวะ. ไม่มี subject possessor binding. «ผม» ที่อยู่หลังนามยังใช้แทน actor ของสภาวะไม่ได้ |
| S4 «ผมต้องไปพาหมาไปหาหมอ» | SPEAKER, MODAL/OBLIGATED, ไปแบบ MOTION/MOVE และ «หมอ» แบบ ROLE_NOUN | 8 exact paths และ 3 composition retries ได้ 0. «พา», «หมา», «หา» ขาดใน active lattice และ ROLE_NOUN ยังไม่เป็นหลักฐานบทบาทของการไปพบ. Scope ของ «ต้อง» ต่อ chain และ purpose ยัง UNKNOWN |
| S5 «วันนี้ฝนตกแรงมากครับ» | TIME/PRESENT, DEGREE/HIGH, PARTICLE/FINAL. L1 «ฝนตก» และ «แรง» | ไม่มี predicate/degree host ที่ licensed. «มาก» จึงไม่พอสร้าง weather Frame |
| S6 «ผมไปโรงเรียนไม่ได้» | SPEAKER, MOTION/MOVE, NEG/NEGATIVE หรือ NEG+ABILITY. Place มี association แต่ Graph ไม่ออก witness | มีสองชั้น. C4 «ผมไปโรงเรียน» ยังขาด destination. C6/C7/C8 แสดงว่า postverbal «ไม่ได้» ยังเหลือเป็น tail แม้ path มี grounded words. C10 «ผมอ่านหนังสือไม่ไหว» มี `ABILITY_NEG` และอ่าน negative ability ได้ |
| S7 «ผมเลยนอนต่อครับ» | SPEAKER; «เลย» ออกเป็น EMPHASIS; «นอน» และ «ต่อ» พบเป็น L1 | ขาด event/aspect ที่ใช้ได้ และไม่มี consequent LINK หรือ antecedent จาก S6 ที่ผ่าน admission. จึงไม่มี cause/sequence relation |
| S8 «ผมชอบกินขนมหวาน» | SPEAKER, PREFER, VERB/EAT และ NOUN «ขนม». L1/L2 คำเต็มอยู่หลังกราฟ lexical | เมื่อ `_event` มี theme แล้ว tail UNKNOWN «หวาน» ไม่ให้คืน reading. `_preferred_activity` ต้องการ event ที่ประกอบครบ. C2 «ผมชอบกินขนม» และ C3 «ผมชอบกินข้าว» ให้ `PREFER/EAT/SPEAKER/PREFERRED` |

กรณี **มีหลักฐานแต่ประกอบไม่ได้** ที่แยกจาก coverage ได้ชัดคือ C6/C7/C8. ไม่มี unknown diagnostic แต่ไม่มี admissible Frame. ใน `_event` การปฏิเสธหน้า modal, คำถามด้วย ABILITY และ suffix `ABILITY_NEG` เป็นคนละ construction. «ไม่ได้» ใน path ที่ตรวจเป็น NEG หรือ NEG+ABILITY และยังอยู่ใน `cursor.rest`; guard ท้าย event ปฏิเสธ rest นั้น. การแปลทุก «ไม่ได้» เป็น inability เสี่ยงผิด scope เมื่อเป็นการปฏิเสธเหตุการณ์หรือผลลัพธ์. [Event producer](../experiments/thai_pilot/grammar.py#L148) · [Suffix & rest](../experiments/thai_pilot/grammar.py#L266) · [Preferred activity](../experiments/thai_pilot/grammar.py#L684) · [Typed sequence gate](../experiments/thai_pilot/grammar.py#L1331)

กรณี **ประกอบแล้วและไม่ถูกส่งต่อ** ที่ยืนยันได้คือ B1 และ E ใน §4. สำหรับ **ประกอบแล้วเลือกความหมายผิด** ชุด S ให้ `UNKNOWN` เพราะไม่มี Candidate. กรณี D เป็นการเลือก dialogue strategy บน reading ที่ยืนยันเฉพาะ capability intent และเว้น Actor.

## 3. Dialogue Decision Trace

| Turn | ผลที่ตรวจได้ |
| --- | --- |
| D1 «ทำอะไรได้บ้าง» | Ingress เดิมได้ `BOT_CAPABILITIES / capabilities.direct`. Pilot มี 1 admitted candidate `DO_ACTIVITY/DO`, `REQUEST_INFO`, `QUESTIONED`, `ability=True`, `OPEN_SET` และ Actor ว่าง. Planner เลือก `CLARIFY_CAPABILITY`. Adapter ส่ง «ถามถึงผมหรือคนอื่นครับ? ถ้าถึงผม ตอบว่า «ถามคุณ» ได้ครับ» และเผยแพร่ pending `r22-capability-actor`. Grant ยืนยันขอบที่ Frame ระบุ |
| D2 «ถามคุณ» | Exact parse เป็น `ASK_TOPIC` ที่มี object `ADDRESSEE`. Adapter ใช้ pending t1 สร้าง resolved capability Frame แล้วตอบ «ผมช่วยอ่านและตอบภาษาไทยบางรูปแบบได้ในแชตนี้ครับ». Turn นี้มี `context_origin=t1` |
| D3→D4 | «คุณทำอะไรได้บ้าง» มี Actor `ADDRESSEE` และตอบได้ตรง. เมื่อผู้ใช้ละ «คุณ» ใน Turn ถัดไป Adapter กลับถามเดิม โดย `context_origin=null` |
| D5→D6 | «ผมทำอะไรได้บ้าง» มี Actor `SPEAKER` และตอบข้อจำกัดเกี่ยวกับกิจกรรมผู้ใช้. ข้อความละประธานใน Turn ถัดไปยังถามกลับ. Contrast นี้แสดงความเสี่ยงของการกำหนด `ADDRESSEE` ให้ทุกข้อความละประธาน |

ใน `step` ผล `prepare_turn` ที่ไม่ได้ผ่าน Name route ยังเข้าสู่ Pilot analysis ใหม่โดยไม่ส่ง legacy intent หรือ Discourse Cue ให้ initial call. ทาง context-dependent ที่ตรวจได้คือ reply ที่ผ่าน `_capability_answer` ภายใต้คำถามที่เพิ่งเผยแพร่. C12 «สอบมา» ใช้ published cause question t11 ได้ผ่านกลไกอีกทาง. ความตั้งใจของ Owner ในข้อความละประธานจริงเป็น `UNKNOWN` หากไม่มีบันทึกความตั้งใจ. สำหรับ prompt เปิดแชตและ D3→D4 การขอให้ผู้ใช้พิมพ์ «ถามคุณ» เพิ่มเป็น friction ที่ทำซ้ำได้. Frozen Pilot oracle ระบุการ clarification สำหรับรูปละ Actor อยู่แล้ว จึงต้องให้ Owner อนุมัติหากจะเปลี่ยน policy. [Pilot ingress](../experiments/thai_pilot/experimental_context.py#L296) · [Capability branches](../experiments/thai_pilot/experimental_context.py#L115) · [Planner](../experiments/thai_pilot/planner.py#L130) · [Pilot oracle](../tests/test_thai_pilot_r23.py#L32) · [Legacy capability oracle](../datasets/regression/v0.1-task-014-amendment.json#L75)

**Fallback ซ้ำ** 21 จาก 46 replay turns ออก `UNSUPPORTED` และได้ template «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?». L/S เห็นเพียงหลักฐานย่อยที่ยังประกอบไม่สำเร็จ. P1 «เขาไม่ดี. ผมไปร้านกาแฟมา» ได้ `PARTIAL` พร้อม Grant และตอบเฉพาะการประเมินที่มีสิทธิ์. P2 «เขาไม่ดี. ซซซ» มี `ATTRIBUTE` ใน `clause_diagnostics` แต่ไม่มี selected Frame หรือ Grant. P2 มีหลักฐานให้ตรวจว่าระบบเข้าใจบางส่วน. สิทธิ์เผยแพร่เนื้อหาจาก diagnostics ยังไม่ผ่าน gate. Planner ออกจากฟังก์ชันสำหรับ `UNSUPPORTED` ก่อนพิจารณา Frames. [Clause diagnostics](../experiments/thai_pilot/__init__.py#L784) · [Planner entry](../experiments/thai_pilot/planner.py#L682)

## 4. Memory Admission และ Correction Trace

### A · Name route

| Turn/Input | การอ่านชื่อ / การตัดสิน | Actual Response และ provenance |
| --- | --- | --- |
| A1 «ผมชื่อผา» | `INTRODUCE / SET / WRITE` | «ยินดีที่ได้รู้จักครับ คุณผา». NameFact ผา @t1, revision 1, span [6,8), `name.introduce` |
| A2 «จริง ๆ ผมชื่อเติ้น» | `DELEGATE / LEGACY_PATH / KEEP`. Correction cue ไม่ครบตาม `_CORRECTION` และ opener ไม่อยู่ offset ที่รับได้ | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?». Pilot ป้องกัน Name payload ด้วย OPAQUE [0,18). NameFact ผา @t1 คงเดิม |
| A3 «ผมชื่อต้น» | `INTRODUCE / CONFLICT / EXPLICIT_CORRECTION_REQUIRED` | «ถ้าต้องการแก้ชื่อ กรุณาบอกให้ครบประโยคครับ เช่น เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อฟ้า». ค่าที่เสนอ [6,9), prior t1, `KEEP` |
| A4 «เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อต้น» | `CORRECT / CORRECTED / WRITE` | «รับทราบครับ จากนี้ผมจะเรียกคุณว่า ต้น». NameFact ต้น @t4, revision 2, span [32,35), `name.correct`, prior t1 |
| A5 «ผมชื่ออะไร» | `RECALL / RECALLED / KEEP` | «คุณบอกให้ผมเรียกคุณว่า ต้น ครับ». Prior t4, revision 2 |

Name route มี typed interpretation และ decision evidence ก่อน Pilot Frame. `Turn.memory_status=NO_CHANGE` อยู่ในเส้นทาง Semantic Store และสอดคล้องกับ Store revision 0 ในชุด A. ชื่อมี revision และ provenance ของ NameFact ใน Conversation state. A2/A3/A4 ตรงขอบ Frozen Name Contract. ช่องว่างเชิงภาษาคือ A2 ไม่สามารถรับรู้หรือขอชี้แจงความตั้งใจแก้ชื่อในรูปสั้นได้. Trace ไม่พบความผิดพลาดในการ supersede หรือ recall ของกรอบที่อนุญาต. [Name cue](../thai_ai/session.py#L258) · [Interpretation](../thai_ai/session.py#L354) · [Decision/provenance](../thai_ai/session.py#L423) · [Name Contract N07b/N13](../docs/v0.1-name-memory-contract.md) · [Name payload protection](../experiments/thai_pilot/lexicon.py#L67)

### B · การต่อเติมแผน

| Turn/Input | Actual Response | หลักฐานที่ผ่านและจุดที่หาย |
| --- | --- | --- |
| B1 «พรุ่งนี้ผมอยากไปเที่ยว» | «เข้าใจครับ พรุ่งนี้คุณอยากไปเที่ยว» | Accepted Frame `DO_ACTIVITY/OUTING`, Actor `SPEAKER`, `DESIRED`, `FUTURE`, motion AWAY และ time cue «พรุ่งนี้». `memory_language.read` คืน None. ไม่มี Focus, event ที่ส่งต่อได้, pending หรือ active fact หลัง Turn |
| B2 «ไปหาอะไรกินที่ห้างด้วย» | «ผมยังจับใจความไม่ได้ครับ ลองเล่าอีกแบบได้ไหมครับ?» | «หา», «ห้าง», «ด้วย» ขาดใน path ที่ใช้ได้. `ที่` มี LOCATIVE. ไม่มี admitted Addition/Elaboration, ไม่มี antecedent หรือ Relation. Memory reader คืน None และ Store revision 0 |

B2 หยุดก่อน semantic admission. B1 มี Frame ที่เผยแพร่ได้ แต่ `_checked_reply` เก็บ `proposal.reply.analysis` จาก Production Conversation เพื่อให้ `reduce_user` ใช้. Pilot Frame ที่ผ่าน Grant ไม่ถูกแปลงเป็น event context สำหรับ desire ที่จะสืบต่อ. Production event reducer รับ direct asserted frames ตามเงื่อนไขของตัวเอง. Bridge ที่เพิ่มในอนาคตจึงต้องรักษา `DESIRED` แยกจาก assertion. `_next_session` อัปเดต Focus จาก typed Memory outcome. B1 เป็น ordinary desire จึงไม่ได้เสนอ memory write. กฎเก็บ `PLAN` ต้องมีคำขอจำและ admitted future Frame แบบ `INTENDED`. การไม่มี Memory delta สอดคล้องกับขอบนี้. [Reply/context bridge](../experiments/thai_pilot/experimental_context.py#L93) · [Reducer](../thai_ai/_conversation_context.py#L127) · [Session update](../experiments/thai_pilot/experimental_context.py#L257) · [Plan admission](../experiments/thai_pilot/memory_language.py#L210)

E2 «ไปกินข้าว» ประกอบได้หลัง E1 «พรุ่งนี้ผมอยากไปเที่ยว» แต่ Actor/Time ยังว่างและไม่มี `context_origin`. จึงยืนยันช่องว่างการสืบ scope แม้แก้ lexical coverage ของ B2 ได้. E4 «จำไว้ว่า พรุ่งนี้ผมจะเขียน» เขียน PLAN จาก scoped payload ที่ผ่าน grant และ E5 คืน fact t4:r1. C12 สืบ published cause question ได้ใน route ที่รองรับ. ยังไม่มีหลักฐานว่าความต้องการไปเที่ยวเป็นแผนที่ตกลงแล้วหรือการไปหาของกินเกิดขึ้นจริง. [Trace B/E/C](TASK_022_TRACK_B_AUDIT_TRACE.json)

## 5. Architecture Impact Matrix

| Subsystem | Existing Capability | Observed Failure | Root Cause | Downstream Impact |
| --- | --- | --- | --- | --- |
| Normalization | TextView เก็บ code-point mapping | Raw และ NFC ตรงกันในกรณีเป้าหมาย | ไม่พบความเสียหายที่ขั้นนี้ | รักษา offsets เดิมเมื่อยกระดับการส่งต่อขอบ. [Lattice trace](TASK_022_TRACK_B_AUDIT_TRACE.json) |
| Lexical Analysis | Bounded exact lattice, alternatives, recovery และ diagnostic OOV | L1–L6 แตกเป็น known substring กับ UNKNOWN | Grounded paths มาจาก compiled snapshot. L1/L2 ไม่สร้าง edge ในขั้นนี้ | Grammar ไม่เห็น lexical unit เต็ม. [Lattice](../experiments/thai_pilot/lexicon.py#L98) |
| Grammar | Nominal, preference activity, typed modal และ links ที่รองรับ | S1–S8 ไม่มี candidate. C6/C7/C8 มีคำครบแต่ tail ไม่ผ่าน | ขาด semantic operands และ construction ของ postverbal «ไม่ได้» ใน path ที่เห็น | เกิด no-candidate ก่อน rank. [Event parser](../experiments/thai_pilot/grammar.py#L266) |
| Semantic Frame | เก็บ actor, scope, roles, modality และเวลา | ไม่มี Frame ใน S. D มี Actor ว่าง. B1 มี Frame | S มาจาก lexical/grammar. D เป็น slot ที่ละไว้. B1 เป็น handoff | ต้องแยกหลักฐานย่อย, unresolved role และ admissible proposition. [Frame model](../experiments/thai_pilot/model.py#L80) |
| Knowledge Resources | Compiled project senses, external associations และ reviewed role anchors | «โรงเรียน»/«ขนมหวาน» มี senses แต่ role witness เป็นศูนย์ | Association และ taxonomy anchor ใช้ license คนละระดับ | เพิ่มคะแนนอย่างเดียวไม่ทำให้ destination/theme ใช้ได้. [Anchors](../experiments/thai_pilot/noun_anchors_r16.json) |
| Semantic Relations | Typed intra-turn composition และ cause reply ที่รองรับ | S4/S7/B2 ไม่มี Purpose, Consequence หรือ Addition | ไม่มี endpoints ที่ตรวจได้ครบ และไม่มี bridge ของ event intent สำหรับ B | ต้องรักษาทางเลือก scope ก่อนอ้างเหตุหรือลำดับ. [Sequence](../experiments/thai_pilot/grammar.py#L1331) |
| Discourse Context | Published pending, production projection, project Focus | B1 ไม่ส่ง desire frame เข้า context ที่ B2 ใช้ | `_checked_reply` ส่ง production analysis ต่อและ `_next_session` ใช้ผล Memory route | แม้ต่อด้วย E2 ที่ parse ได้ก็ไม่มี inherited actor/time. [Bridge](../experiments/thai_pilot/experimental_context.py#L93) |
| Session Memory | Explicit authorization, receipt, revision และ Name route | B ไม่มี event ที่สืบต่อได้. A2 ไม่เข้า correction | Ordinary desire ไม่มีสิทธิ์เขียน PLAN. Name cue แคบตามสัญญา | Context carryover และ Name interpretation เป็นคนละงานกับ Store reducer. [Memory reader](../experiments/thai_pilot/memory_language.py#L344) |
| Reference Resolution | Pending clarification, exact Focus/Topic และ scoped binder | D4 ไม่ใช้หลักฐาน addressee จากคำถามก่อน. B ไม่มี Event antecedent | Capability route ตอบเฉพาะ pending ตรงกรอบ. Event bridge ยังไม่ส่ง previous desire | ถามซ้ำหรือไม่เชื่อมประโยคที่ละ actor. [Session resolution](../experiments/thai_pilot/experimental_context.py#L332) |
| Dialogue Planner | Plan สำหรับ capability, partial และ unsupported | D สร้างคำถามเมตาแม้ legacy มี capability cue. P2 มี diagnostics แต่ไม่มี Grant | Pilot initial analysis ไม่ใช้ legacy intent. Planner early-exit ตาม verdict | เกิด friction. การปรับ policy ต้องรักษา Actor negative controls และ publication grants. [Planner](../experiments/thai_pilot/planner.py#L682) |
| Response Realizer | ส่งถ้อยคำตาม Plan และ receipt จริง | Unsupported template เดียวซ้ำ | ไม่มี typed reason สู่ path ที่ตัดสิน `UNSUPPORTED` | คำตอบกว้างแม้แยก stage failure ได้ภายใน. [Fallback](../experiments/thai_pilot/planner.py#L685) |

## 6. Shared Root Causes และ Proposed Development Priority

ต้นเหตุร่วมที่อธิบาย L1–L6 และส่วนใหญ่ของ S คือ **lexical evidence handoff**. รูปคำเต็มอยู่ใน recognition/association แต่ไม่อยู่ใน lattice ด้วย license ที่ทำให้ Grammar ใช้ได้. Diagnostic การรายงาน unknown แสดงเพียงส่วนที่เหลือหลังขอบ known substring จึงทำให้ดูคล้ายระบบเลือกความหมายผิด. กรณี postverbal «ไม่ได้» เป็น **construction gap** ที่ทำซ้ำได้แม้ไม่มี OOV. B1/E2 กับ D3→D4 เป็น **context/projection gap** คนละจุดกับการสร้าง Frame. A2 เป็น **Name interpretation contract** แคบและไม่มี route ถามเจตนาแก้ชื่อแบบสั้น. A3/A4 ยืนยันว่า conflict guard และ write/recall ที่มีสิทธิ์ยังทำงาน.

| ลำดับและ Root Cause | กลไกกลางที่เสนอและผลที่ผู้ใช้จะสัมผัสได้ | Subsystems และ Regression Risks | Generalization ที่คาดหวังและวิธีพิสูจน์ |
| --- | --- | --- | --- |
| **1 · รักษาขอบ lexical และส่งหลักฐานให้ Grammar** | สร้างสัญญาให้ full-span recognition และ semantic association เป็น alternative ที่มีขอบและ provenance ใน budget เดิม. แยกสิทธิ์ระหว่าง boundary hypothesis, typed role witness และ grounded sense. ผู้ใช้ควรเห็นระบบรักษาคำเต็มหรือถามเจาะจงช่วงที่ยังพิสูจน์ไม่ได้ | Lattice, recovery, Knowledge Resources, Graph proof และ Candidate Admission. เสี่ยง suppress เส้นทาง exact ที่มีความหมายจริง, promote dictionary-only forms, เปลี่ยน OOV spans หรือใช้หมดงบ. คง opaque/name protections และ exact owner checks | ทดสอบ public contrasts ชื่อสัตว์/คำเคลื่อนที่, สถานที่/จำนวน และ compound food/nominal modifiers ด้วย lexical families ที่แยกจากโจทย์แก้. ตรึง selected spans, alternatives, role witness, negative controls และ ABSTAIN ก่อนแก้. ถ้าจะอ้างการเพิ่มความรู้จาก resource ให้เทียบ A/B โดยตรึง Runtime |
| **2 · ประกอบ Argument และ Scope จากหลักฐานที่ใช้ได้** | ใช้ typed nominal/verb operators และ clause composition เดิมขยายความสัมพันธ์ possessor, predicate complement และ postverbal modality. เปิด partial response เมื่อ publication proof อนุญาต. ผู้ใช้ควรได้คำตอบที่แยก «ไปไม่ได้» จากการเล่าว่าไม่ได้ไป และได้คำถามเฉพาะส่วนที่ยังขาด | Grammar, Frame, Relations, sufficiency, Planner/Realizer. เสี่ยงผูก «ผม» ผิดบทบาท, ตีความ scope ของ «ต้อง» หรือ «ไม่ได้» เกินหลักฐาน และเผยแพร่ diagnostic frames | ใช้ public pairs ที่ operands grounded ก่อนเพื่อแยก grammar จาก lexical issue. เทียบหน้ากริยา/ท้ายกริยา, assertion/question, control/intent, possessive/actor และ serial-verb boundaries. ทวน positive/negative controls และ exact Frame/Grant ทุกผลตอบ |
| **3 · ส่งผลอ่านที่ยืนยันแล้วเข้า Discourse และปรับการถามยืนยัน** | ส่ง typed event และ addressee evidence จาก approved Pilot outcome เข้าสู่ projection เดิม โดยแยก desire/intention จาก assertion และคง explicit Memory admission. ให้ dialogue policy ใช้บริบทก่อนถาม และใช้คำถามเจาะจงเมื่อหลักฐานแข่งกัน. พิจารณารูปแก้ชื่อสั้นใน Name contract เดิมด้วยหลักเดียวกันเรื่อง authorization | Session adapter, Context Projection, Reference Resolution, Planner และ Name route. เสี่ยงสืบ actor/time ข้ามหัวข้อหรือ Session, เลื่อน desire เป็น fact, reuse pending ที่ส่งไม่สำเร็จ หรือเปลี่ยนชื่อจากประโยคอ้าง/บุรุษที่สาม | ใช้ public multi-turn replays แบบ same-topic, interruption, competing referents, failed delivery, reset และ Actor contrasts D3–D6. พิสูจน์ว่า B มี grounded antecedent และ policy เก็บ modality เดิม. ทวน Name replay A และ guard สำหรับชื่อขัดกันก่อนขอ Owner อนุมัติ oracle ใหม่ |

ลำดับนี้ให้เริ่มจากจุดที่ทำให้ S ทั้งแปดไม่ถึงขั้นเลือกความหมาย แล้วใช้ grounded controls ยืนยันขอบ Grammar แยกอีกครั้ง. Context projection ไม่สามารถเติมความหมายให้ B2 โดยอาศัย B1 อย่างเดียว. ทางเลือกที่เขียน special case ให้แต่ละประโยคอธิบาย coverage, ranking และ provenance ของกรณีอื่นไม่ได้.

งาน Thai lexical-semantic segmentation ให้เหตุผลที่ควรเปรียบเทียบทางแบ่งพร้อมหลักฐานเชิงความหมาย. งาน Thai serial verb constructions อธิบายความสำคัญของการผูก argument ในหลายกริยา. งาน corpus การอ้างไทยและ discourse focus ให้กรอบดูความเด่นและตัวอ้างแข่งกัน. จาก PyBot reference snapshot เดิม `resolve` เริ่มตัวอ้างว่างและใช้หลักฐานก่อนหน้า. ใช้เป็นหลักคิดสำหรับข้อเสนอโดยให้ exact projection และ authorization ของโครงการตัดสินเอง. [Thai Word Segmentation](https://aclanthology.org/2005.mtsummit-posters.2/) · [Verbal complexes in Thai](https://academic.oup.com/book/39569/chapter-abstract/339464518) · [Thai anaphoric expressions](https://www.sciencedirect.com/org/science/article/pii/S0859992024000010) · [Discourse focus](https://aclanthology.org/J86-3001/) · [PyBot resolver ที่ revision อ้างอิง](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py#L391)

## 7. Evaluation Integrity และ Closing Gate

| การตรวจ | ผลจริง |
| --- | --- |
| Replay ตามคำสั่งใน [replay method](TASK_022_TRACK_B_AUDIT_REPLAY.md) | CPython 3.14.8, Darwin arm64, Exit 0. ผล instrumentation ตรงกับ replay ปกติ 46/46 และทุก sink ตรงกับ API response. ไม่ใช่การประเมินความเป็นธรรมชาติโดยมนุษย์ |
| Broad non-Git `python3 -B -` ใช้ `unittest` กับ `tests/test_*.py` เรียงพาธ ยกเว้น `test_development_runner` และชุด multi-topic ที่ H-198 วัดแยก | Exit 1. 950 methods, 45 failure callbacks และ 12 skip callbacks. สถานะตรง H-198 ทุก method/subtest ID. ตัวรันมี audit hook กันการเรียก Git. [Regression IDs และ deltas](TASK_022_TRACK_B_AUDIT_REGRESSION.json) |
| Runtime/resources/frozen integrity | SHA-256 218 paths ตรงก่อน–หลัง replay และตรง H-198 ทั้ง 218 paths. รวม Pilot, Core, regression datasets, tests, CI และ Owner Track B source. [Manifest ใน trace](TASK_022_TRACK_B_AUDIT_TRACE.json) · [H-198 baseline SHA-256](TASK_022_MULTI_TOPIC_SHA256.json) |

| หมวด Regression เทียบ H-198 | ผล |
| --- | --- |
| Existing PASS | 928 methods ไม่มี failure หรือ full-method skip |
| BASELINE_RED | 19 methods ซึ่งมี 4 direct failures และ 15 methods ที่มี subtest failures. รวม 45 failure callbacks |
| RESOLVED_FAILURE | 0 |
| NEW_REGRESSION | 0 ในชุด non-Git ที่รัน |
| Skips | 3 full-method skips และ 9 subtest skips เท่าฐาน |

กรณี failure ใหม่ที่ Owner ส่งมาเป็น audit replay cases มีช่องว่างที่ทำซ้ำได้ตาม §1–4 และยังไม่มี Frozen Expected Results ฉบับใหม่. Owner Full Suite, Clean Clone, Remote CI, Linux/Windows, Human Naturalness และ Mermaid rendering ในรอบนี้เป็น `NOT_TESTED`. การรันครั้งแรกที่ดึงคอลัมน์ association จาก JSON ใช้ชื่อ field ผิด. รอบที่บันทึกใช้ field จาก object จริงและจบ Exit 0.

Documentation Consistency ตรวจ README, DESIGN และสัญญา Track B เทียบกับ API และ CLI เดิม. ตรวจ 590 links/anchors ในเอกสาร 6 ไฟล์, trailing whitespace 0 และ README Mermaid แบบ static 40 declarations, 62 arcs. ทวนทิศทางจาก Discourse/Retrieval ไป Planner/Delivery กับซอร์ส. Track B ยังอยู่ใน CLI help ที่ CPython 3.14.8. การตรวจจบ Exit 0.

งานถัดไปใน Branch ปัจจุบันคือ Owner และ Independent Reviewer ตรวจขอบ lexical handoff ในข้อ 1 และตัดสินว่าจะอนุมัติ Test-first สำหรับ scope ใด. TASK-022 คง OPEN.
