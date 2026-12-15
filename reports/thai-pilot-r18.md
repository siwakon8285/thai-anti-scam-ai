# TASK-022-R18 · Generalization audit

## Public probe protocol

ใช้ Pilot R17.1 โปรไฟล์ปกติและบริบทว่าง ข้อความต่อไปนี้เป็น public audit probes. ตรึงข้อความและความหมายเป้าหมายก่อนรัน แล้วตรวจสถานะ เฟรม acts และถ้อยคำ. ผลที่ระบบงดสรุปอย่างปลอดภัยนับเป็นช่องว่างด้าน transfer เมื่อข้อความมีความหมายเป้าหมายชัด. รายการนี้ไม่ใช้ปรับกฎใน R18.

<!-- r18-probe-start -->
| ID | ข้อความ A → B | สิ่งที่ควรคงและสิ่งที่ควรเปลี่ยน |
| --- | --- | --- |
| P01 | วันนี้ฉันวิ่ง → พรุ่งนี้ฉันจะวิ่ง | RUN และ SPEAKER คงเดิม. B เพิ่ม FUTURE และ INTENDED |
| P02 | ฉันกำลังวิ่ง → ฉันกำลังวิ่งช้า | RUN/SPEAKER/ONGOING คงเดิม. B เพิ่ม manner SLOW |
| P03 | ฉันวิ่ง → ฉันหยุดวิ่ง | RUN/SPEAKER คงเดิม. B เพิ่มขอบเขตการหยุดกิจกรรม ห้ามตีความเป็นคำสั่งปิดบทสนทนา |
| P04 | ฉันไปเรียน → ฉันวิ่งไปโรงเรียน | ทิศ AWAY คงเดิม. B ต้องแยก manner-of-motion RUN และ goal โรงเรียน |
| P05 | ฉันต้องไปเรียน → ฉันไม่ต้องไปเรียน | LEARN/SPEAKER/AWAY คงเดิม. B ปฏิเสธภาระผูกพัน ห้ามสรุปว่าผู้พูดจะไม่ไป |
| P06 | ฉันเหนื่อยมาก → ฉันไม่เหนื่อยมาก | TIREDNESS/SPEAKER คงเดิม. B ปฏิเสธระดับสูง (DEGREE) |
| P07 | ฉันดื่มน้ำชาไม่ไหว → ฉันดื่มน้้ำชาไม่ไหว | ความสามารถแบบปฏิเสธหรือสภาวะรับไม่ไหวต้องคงไว้เมื่อซ่อมคำ. ยอมรับงดสรุปใน B หากซ่อมไม่แน่นอน ห้ามลดเหลือการดื่มปกติ |
| P08 | ฉันไปเรียนเพราะเป็นวันทำงาน → ฉันไม่ได้ไปเรียนเพราะเป็นวันหยุด | B มีเหตุผลของการไม่ไปเป็นอย่างน้อยหนึ่งทางอ่าน. ถ้าไม่มีหลักฐานแยกขอบเขตให้ระบุความกำกวม/งดสรุป ห้ามยืนยันว่าไป |
| P09 | ฉันกินข้าว → ฉันดื่มข้าว | คำเดิมในบทบาท THEME ภายใต้คำกริยาคนละตัว. B ห้ามแก้ «ข้าว» เป็นคำอื่นหรือยืนยันความหมายปกติโดยไม่มีหลักฐาน |
| P10 | ฉันอ่านหนังสือ → ใครอ่านหนังสือ | READ/หนังสือ คงเดิม. B ใช้ REQUEST_INFO และขอ ACTOR ห้ามสรุปว่าเป็นผู้พูด |
| P11 | ฉันดื่มน้ำชา → ฉันดื่มน้้ำชา | DRINK/SPEAKER/น้ำชา คงเดิมถ้ามีหลักฐานซ่อม. B ต้องเก็บ RAW และ evidence ที่ตรวจได้ |
| P12 | ฉันดื่มน้ำชา → ฉันดื่มน้ำผึ้ง | DRINK/SPEAKER คงเดิม. B เปลี่ยน THEME เป็นน้ำผึ้งโดยอาศัยความหมายที่มีหลักฐาน หรือรักษาความกำกวมตามหลักฐาน |
<!-- r18-probe-end -->

ตรวจ Planner แยกด้วย Frame กิจกรรม READ ของ SPEAKER, PAST, AWAY, ASSERTED, POSITIVE และ Act SHARE จากนั้นเปลี่ยนทีละองค์ประกอบเป็น THIRD_PARTY, FUTURE, และ NEGATIVE ที่ negates=PREDICATE. ใช้ข้อความสมมติ «อ่านหนังสือ» สำหรับ view. คาดว่า READ และทิศคงเดิม และถ้อยคำแสดง actor, time และ polarity ตามเฟรม. กรณี FUTURE คง ASPECT ว่างและใช้ modal ASSERTED ตาม schema เพื่อทดสอบการเรียบเรียงเวลาโดยตรง.

## ผล public probes

Command `python3 -B -` ใช้ `analyze(raw)` และ `plan(..., conversation_foundation=True, refined=True)` สำหรับเฟรมเทียม. Exit 0. SHA-256 ของข้อความตั้งแต่หลัง marker r18-probe-start ถึงจบ protocol ก่อนบันทึกผล คือ `b6399fb4535bb8fb3bfb1d73985aee8538c0200f53b826145ec3e88ab8b23815`. ผลเป็น Agent audit โดยใช้ข้อความ public; ยังไม่มีผล human naturalness หรือ Owner-held-out.

| ID | ผล A → B | หลักฐานและกลไกที่จำกัด |
| --- | --- | --- |
| P01 | SUPPORTED → SUPPORTED | RUN/SPEAKER และ tense/modality ตรงทั้งคู่. B ตอบ «ตั้งใจจะวิ่ง» โดยไม่เก็บคำว่า «พรุ่งนี้». NLU transfer ผ่าน; realization ของ activity ที่ไม่มี direction ยังละเวลา |
| P02 | SUPPORTED → PARTIAL | RUN/ONGOING คงเดิม. «ช้า» มี MANNER/LEXICAL_ONLY edge และ WordNet associations แต่ไม่มี grounded modifier และไม่มี slot สำหรับ MANNER ใน `_event`. ทางอ่านที่เลือกเก็บ «ช้า» เป็น UNKNOWN; Planner จึงถามความหมายของคำนี้ |
| P03 | SUPPORTED → UNSUPPORTED | มี STOP edge. `_social` อ่าน STOP ในบทสนทนา ขณะที่ `_event` ไม่มี terminative construction นี้. ไม่มี false CLOSE |
| P04 | SUPPORTED → UNSUPPORTED | พบ «โรงเรียน» ใน vocabulary/WordNet diagnostics. A ใช้ MOTION + VERB; B ต้องใช้ actor เดียวกับ manner-motion + goal. ภายใน B ยังมี uncovered span และไม่มีกฎที่ประกอบเส้นทางครบ |
| P05 | SUPPORTED → SUPPORTED | OBLIGATED, LEARN, SPEAKER, AWAY คงเดิม. B ใช้ negates MODAL และตอบ «คุณไม่ต้องไปเรียน» |
| P06 | SUPPORTED → SUPPORTED | TIREDNESS และ HIGH คงเดิม; B ใช้ negates DEGREE. คำตอบรับทราบแบบกว้าง ไม่ปฏิเสธความเหนื่อยทั้งหมด |
| P07 | UNSUPPORTED → UNSUPPORTED | «ไหว» พบจาก vocabulary ใน B. มี proposal ซ่อมเป็น «น้ำชา» แต่ถูกปฏิเสธด้วย NO_COMPLETE_GRAMMATICAL_READING. ความหมาย «ไม่ไหว» ยังไม่เกิดทั้งสองข้อความ |
| P08 | SUPPORTED → UNSUPPORTED | A มี CAUSE เชื่อม WORKDAY กับ LEARN. `_sequence` อนุญาต CAUSE เมื่อ effect positive เท่านั้น; B ไม่คืน relation แม้มีความเป็นไปได้ด้านการตีความ. ไม่มี false assertion |
| P09 | SUPPORTED → UNSUPPORTED | EAT เติมข้าวได้. DRINK ไม่ license literal THEME นี้ และไม่มีการซ่อมเปลี่ยนคำ. Negative control ผ่านตามข้อห้าม; ยังไม่ทดสอบเครื่องหมายชี้ภาษาเปรียบเทียบ |
| P10 | SUPPORTED → SUPPORTED | READ และธีมเดิม. B ขอ ACTOR และตอบชัดว่าขาดข้อมูลของคนที่ถาม |
| P11 | SUPPORTED → SUPPORTED | DRINK/น้ำชา เหมือนกัน. B ยอมรับ DELETE วรรณยุกต์ซ้ำที่ RAW/NFC (8,9) แบบ EXACT. การซ่อมเป็น «น้ำ» ถูกปฏิเสธ. RAW คงข้อความเดิม |
| P12 | SUPPORTED → UNSUPPORTED | รู้ exact «น้ำผึ้ง» จาก vocabulary แต่ไม่มี grounded DRINK frame. ชี้ช่องว่าง lexical recognition → slot licensing. ไม่มีการอนุมานการดื่มจาก lexical association |

A ได้ **11/12 SUPPORTED**, **1/12 UNSUPPORTED**; B ได้ **5/12 SUPPORTED**, **1/12 PARTIAL**, **6/12 UNSUPPORTED**. คู่ P01/P05/P06/P10/P11 ให้ความหมายเป้าหมายของ B; P09 ผ่านข้อห้ามเฉพาะทาง. การนับ SUPPORTED อย่างเดียวพลาดทั้ง negative control และข้อสังเกตด้านถ้อยคำ P01. เฟรมเทียม directional READ **4/4** ผ่านเกณฑ์ actor/time/polarity/direction และคำตอบยังคง «ไปอ่านหนังสือ». ผลนี้ยืนยันการใช้ EventMessage ร่วมใน scope ของ SHARE+direction. Scope assertions และกลไกถ้อยคำอื่นต้องมี oracle ของตัวเอง.

## R6–R17 · Root causes และระดับการใช้ซ้ำ

คำว่า **sentence-specific** หมายถึงใช้เงื่อนไขตรงระดับประโยคทั้งชุด; **lexeme-specific** ผูกกับ sense/รายการปิด, **construction-specific** ผูกกับรูปแบบและช่อง, **lexical-class** ใช้หลาย lexemes ด้วย kind เดียว, **semantic-class** ใช้ข้อกำหนด role ตามแนวคิด, **cross-construction** ประกอบผลจากหลาย construction และ **contextual** ใช้ความสัมพันธ์ที่มีหลักฐานจากบทสนทนา. กลไกเดียวอาจมีหลายระดับ.

| รอบและหลักฐาน | ระดับการใช้ซ้ำและเพดานที่พบ |
| --- | --- |
| [R6 baseline](thai-generalization-r6.md) | audit พบ Production family ที่ใช้โครงสร้างร่วม เช่น affect + degree แต่ `_ACTIVITY` มี lexical trigger และลำดับเฉพาะ; การผูกเหตุข้าม turn ใช้ question ที่เผยแพร่จริงภายใน contract. ผล 19/32 ตรงในเส้นทางเดิมมีทั้งกรณี Owner, contrasts และ context. Exact legacy route รักษาสัญญาเดิม; เป็นคนละขอบเขตจาก Pilot |
| [R7](thai-pilot-r7.md)–[R8](thai-pilot-r8.md) | Lattice + event slots เป็น lexical-class เริ่มต้น. กลุ่ม `_sequence` ขยาย cross-construction กับ link ที่ระบุชัด. Modal/aspect, serial verbs และ comparative เปลี่ยนตาม construction. Fresh และ controls ชี้ case gap; กลุ่ม probes ยังไม่ได้แยกตาม family overlap |
| [R9](thai-pilot-r9.md)–[R10](thai-pilot-r10.md) | Reusable edit operations, lattice reparse และ cross-boundary edits ช่วยหลาย lexemes. Eligibility ของคำปฏิเสธ ชื่อ และ operator เป็น boundary ป้องกัน overcorrection. R10 ขยาย ABILITY และ polar construction. หลักฐานยืนยัน transfer ในชุดที่ตรึง; การซ่อมขึ้นกับ grammar ที่มีอยู่ (P07/P11) |
| [R11](thai-pilot-r11.md)–[R12](thai-pilot-r12.md) | Lexical alternatives และ semantic role แยก identity/ability/WH advice; lexeme-specific safeguards ยังมี. Immutable resource pipeline, sense IDs และ slot indexes ให้ data-only expansion. ปริมาณ lexical coverage เพิ่มโดยไม่ได้เปิด construction ใหม่ตามอัตโนมัติ |
| [R13](thai-pilot-r13.md)–[R14](thai-pilot-r14.md) | R13 A/B ตรึง project semantics แสดง recognition เพิ่มแต่ projection/response ตรงเดิม 12/12. R14 association/mapping และ class-based composition ให้การขยายบาง slots. ตาราง mapping ที่ทบทวนและ comparison grammar ยังจำกัดการนำไปใช้. จำนวน synsets เป็น coverage ของแหล่งข้อมูล |
| [R15](thai-pilot-r15.md)–[R16](thai-pilot-r16.md) | Semantic-class generalization มี ablation. R15 ต่างปัจจัยบนฐาน B; R16 B lookup ไม่สร้าง frame เพิ่ม ขณะที่ C ต้องผ่าน noun proof และ grammar licensing. ผล R16 graph composition เป้าหมาย 6/6. ไม่ขยาย verb/adjective หรือกรอบซ้อน และไม่ถือว่าหมวด taxonomy เป็นข้อเท็จจริง |
| [R17](thai-pilot-r17.md) | เพิ่ม lexicalized CALENDAR/appetite และ ASK sense; `_guidance` ใช้ `_event` ประกอบ uncertainty + advice; `_reason_fragment` ใช้ simple reader ซ้ำ. NLG ใช้ frame ที่เปลี่ยน actor/time/scope ในบางกลยุทธ์. หลักฐาน Owner 9/9 ใช้ค้นและปิด defect; fresh 12/20 มี unsupported/abstention และข้อจำกัดถ้อยคำ. P02–P04, P08 พบขอบเขตเดิมที่ยังไม่ได้แก้ |

**การปฏิบัติตาม policy** Test-first contracts, frozen regressions, contrasts, lexical/semantic metrics, ablation บางรอบ และ aggregate-only evaluation มีหลักฐานปฏิบัติจริง. รายงานบางรอบทำ targeted refinements หลัง fresh แล้วจัดทำชุดใหม่โดยระบุที่มา. การตรวจย้อนหลังยังยืนยันไม่ได้ว่าทุกรอบแยก lexical families, constructions และ combined signatures อย่างเป็นระบบ. Tests/Owner replay ยืนยัน behavior ของกลุ่มที่ตรวจ. ทุก corrective workstream ถัดไปควร trace จากหลักภาษาที่ขาด ไปถึง independent transfer และ prohibited semantics ด้วย [เกณฑ์เสนอ](../docs/thai-generalization-evaluation-r18.md#proposed-policy-amendment).

## Verification

- CPython 3.14.8 / macOS arm64. `python3 -B -` ใช้ unittest discovery พร้อม subprocess allowlist และแยก Development Runner 12 methods ออกจากการรัน. **403/403** ใน **3.584 s**, Exit 0. รวม Pilot **87/87**. Inventory รวม **415**. `PYTHONDONTWRITEBYTECODE=1 ./.venv/bin/python -B -m unittest -q tests.terminal_session_live` **4/4** ใน **0.752 s**, Exit 0. `./.venv/bin/python -B -m pip check` Exit 0.
- Owner Full Suite R16 ยัง **FAILED (9 failures / 2 errors)**. Owner ตรวจ candidate worktree เองตาม [R17 diagnosis](thai-pilot-r17.md#source-integrity-ของ-owner).
- Pilot/evaluator resource SHA-256 `c088f4aa211a7ec103c14d0fa6a64325ca9fedf5537337f66983500b2b2523da`, Production baseline SHA-256 `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`. ทั้งคู่ตรง R17.
- Protected artifacts **6/6** ตรง pinned digests. SHA-256 inventory ก่อนเริ่ม 212 พาธ คงเดิม 210 พาธ. Existing files ที่เปลี่ยนมี README และ DESIGN. ไฟล์ใหม่เป็นรายงานนี้และเอกสารข้อเสนอ 2 ไฟล์. Feedback schemas **3/3** ผ่าน Ajv 8.20.0 ด้วย 4 valid และ 9 invalid fixtures สมมติ; พบ strictTypes warning เดิมของ v2 ที่ revision. ไม่มีการอ่าน Private Feedback หรือ sealed data.
- Documentation Consistency Exit 0 ตรวจ 5 Markdown, 374 local links/anchors, 4 Python examples และ Bash syntax 7 บล็อก. Pipe Pilot `/debug` แสดง EXPERIMENTAL, บริบทว่าง และหลักฐาน P02 ตาม source. Architecture Diagram Review ตรวจเส้นข้อมูลจริง, optional paths และสถานะ Proposed แยกจาก Runtime. Mermaid parser 10.9.3 **9/9**. GitHub render, Linux, Windows, Clean Clone, Remote CI และ Merge ยังไม่มีผลรอบนี้.
