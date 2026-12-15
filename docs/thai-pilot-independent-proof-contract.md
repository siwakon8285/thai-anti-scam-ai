# TASK-022 · Independent Proof Separation & Authority Reconciliation

**Proposed · Experimental Thai Pilot · `CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION`**

Knowledge Snapshot ให้ sense และ license ที่ตรวจย้อนกลับได้. Grammar ใช้ข้อมูลนั้นประกอบ proposition และ fragment candidates. การตีความเจตนาและ Arbitration ใช้เฉพาะความหมายที่ proof อนุญาต. Planner ประเมินว่าหลักฐานพอให้ตอบหรือควรงด ส่วน Realizer และ Publication ส่งข้อความเท่าที่ Plan ได้รับสิทธิ์. การเพิ่ม resource ต้องใช้กลไก composition และ guards เดิมตาม construction โดยไม่ผูกเงื่อนไขกับคำหรือประโยคทดสอบ.

## Proof Separation Contract

| ผลพิสูจน์ | สิ่งที่ต้องตรวจ | สิทธิ์ที่ได้ |
| --- | --- | --- |
| **Assessment Semantic Proof (S)** | เลือก exact CandidateOwner และ clause เดิม. ตรวจ Subject/Referent, ผู้กระทำหรือผู้ถือบทบาทเมื่อ construction มี slot นี้, Predicate และ grounded sense, semantic roles ภายใน clause, Quality, Negation operand, Polarity, Attachment, Scope และ Modality ด้วย ordered lexical path และ snapshot ที่ออกหลักฐาน. Typed `ATTRIBUTE` ที่เป็น adjectival predicate รองรับรูปละ copula ตาม construction. สำหรับ ROLE_COMPLEMENT ให้ตรวจ subject/copula/role-head กับ quality/NEG modifier แยกกัน. | เก็บ proposition และหลักฐานเฉพาะ clause ไว้ใน semantic analysis. ถอด fragment role หรือทำ cue เสียแล้ว S เดิมยังอยู่ถ้า dependencies ของ clause ยังครบ. ถอด predicate/license ของ clause แล้ว S ไม่ผ่าน แม้ fragment มี verb ที่ได้รับสิทธิ์. |
| **Independent Boundary Proof (B)** | ผูก cue, Relation, endpoint Acts หรือ opaque endpoint ที่อนุญาต กับ exact owner, Original TextView, component origins ของ cue/endpoints จาก source ledger. ยืนยันลำดับ endpoints, scope, attribution, modality และอิสระของ focus ตาม Grammar. | อนุญาตให้ขอเผยแพร่เฉพาะ focus ที่มี S. B ตรวจ syntax/discourse และการไม่ทับ operand/unknown ตาม source ledger. การไม่มี R อย่างเดียวไม่ทำให้ B ตก. |
| **Fragment Role Authority (R)** | ใน fragment เดียวกัน ตรวจ exact predicate edge, construction, ตำแหน่ง argument, valency/complement หรือ origin cue ที่เกี่ยวข้อง และ owned lexical/nested evidence จาก snapshot เดิม. License อาจยืนยัน slot ขณะที่ค่าของ argument ยังเป็น unknown. | อนุญาต semantic role เท่าที่ license รองรับในการจัดทางอ่านและถามเพิ่ม. R ไม่มีสิทธิ์แทน S หรือ B. |
| **Source Coverage Invariant (C)** | ตรวจ classification และ tagged component origins ของ RAW/NFC ทั้ง TextView ตาม exact origin และ path. รวม pre/post layout, neutral punctuation, lexical/structural content, boundary และ unresolved leafs. | Candidate ที่ C ตกลงแข่งเพื่อ assertion ไม่ได้. Local S ที่ proof ของตนครบยังเก็บเป็นหลักฐานภายใน. |

ตรวจ S, R, B และ C แยก dependency และเหตุที่ตก. Independent publication ใช้ **S+B+C** ของ exact owner/snapshot/analysis/turn/projection เดียวกัน และใช้ **R** เพิ่มเฉพาะ claim ที่พึ่ง fragment role. Direct assessment ใช้ **S+C** พร้อม direct scope, owned relations และ selection guards. Whole-source C ใช้ทั้งสอง routes. B เป็น independent relation proof และใช้เมื่อ assertion พึ่งการแยก focus. Source defect ภายใน operand หรือ ownership ของ S ทำให้ S ตกด้วย. การตกเฉพาะ C นอก clause หรือ B ไม่ทำลาย local S ที่พิสูจน์ได้.

### ผลตัดสินเมื่อ Proof ผ่านต่างกัน

| สภาพหลักฐาน | Semantic analysis / Arbitration | Planner และ Publication |
| --- | --- | --- |
| S, B, C ผ่านและ R ตกหรือไม่เกี่ยวข้อง | เก็บ assessment และเก็บ opaque endpoint เมื่อมี trusted structural witness แยก. ตัด role ที่ตกจาก key, rank, recovery และ question hints. | อนุญาต scoped independent assessment เมื่อ selection/ambiguity guards ผ่าน. Realizer รับ exact assessment Frame เดิม. |
| S, B, C, R ผ่าน | เก็บ assessment และ role claim แยก scope. R อาจยืนยันชนิด slot ที่ argument ยัง unknown. | ใช้ S+B+C สำหรับ assessment และเพิ่ม R ตาม dependent clause/role claim. การยืนยัน R ไม่ยืนยันค่าของ unknown. |
| S ผ่าน แต่ B หรือ C ตก | เก็บ S ภายในและคง Analysis Verdict ที่ handoff. Scope ที่ตกไม่มีสิทธิ์แข่งขันเพื่อ assertion. | งดเผยแพร่ assertion และ Realizer 0. Forced assertion ที่ B/C ตกใช้ `ABSTAIN` ตาม Proposed oracle. Exact strategy ของ Frozen overlap รอคำตัดสิน. |
| S ตก แม้ B, C หรือ R ผ่าน | เก็บผลอื่นตาม scope ที่ตรวจได้. | งด assertion ของ assessment และ Realizer 0. |
| หลาย Frames ที่ compose หรือ resolve scope ไม่ได้ | คง exact per-frame proofs, owners และ verdict ตามการวิเคราะห์. Licensed alternatives ที่ต่างสาระคง ambiguity. | คง `ABSTAIN` ของ composition route และ Realizer 0. |

ให้แยก **assertion permission** ใน Planner, การสร้างถ้อยคำใน Realizer และ **delivery receipt**. Receipt ออกหลังเขียนข้อความครบและ flush สำเร็จ. Fallback หรือ clarification มี receipt ของข้อความนั้นได้โดยไม่มี assertion. เส้นทาง publish ที่เสนอใช้ admission basis ที่อ้าง owner และ proof จริงตั้งแต่สร้าง Reply ถึง ticket. Snapshot handle และ source ledger ใช้ใน RAM ภายใน invocation/turn. Diagnostic wire เดิมอ่านค่าแสดงผลได้โดยไม่ใช้สร้าง authority ย้อนหลัง. Source-less preview ที่ Frozen S1 เรียกตรงต้องแยกจาก public assertion และส่งเข้า publication ไม่ได้. การแยก preview interface/formatter ที่ยังรักษา Frozen wire เป็นข้อพิจารณาของ Owner. [S1 preview oracle](../tests/test_thai_pilot_r36_s1.py#L784) · [Delivery lifecycle](../thai_ai/conversation.py#L393)

**Proposed · Independent PARTIAL ใน Experimental Thai Pilot**

```mermaid
flowchart LR
    T["TextView · ต้นฉบับและ Unicode origins"] --> L["Lexical Lattice · ทางอ่านจาก snapshot"]
    K["Knowledge Snapshot · sense และ license"] --> L
    L --> G["Grammar · ประกอบ clause และ endpoint"]
    G --> C["Candidate Owner · เจ้าของและ snapshot"]
    T --> B["Independent Boundary Proof · พิสูจน์ขอบและ scope"]
    T --> Cov["Source Coverage · ตรวจ RAW และ NFC ทั้งข้อความ"]
    Cov --> A
    C --> S["Assessment Semantic Proof · พิสูจน์ความหมายใน clause"]
    C --> B
    C --> R["Fragment Role Authority · พิสูจน์สิทธิ์ของ role"]
    R -->|เฉพาะข้อสรุปที่พึ่ง licensed slot| S
    S --> D["Semantic Analysis · เก็บความหมายที่พิสูจน์ได้"]
    S --> A["Arbitration · ใช้เฉพาะทางอ่านที่ผ่านสิทธิ์"]
    B --> A
    R -->|เฉพาะ role ที่ผ่าน| A
    A --> P["Planner · ตรวจ selected owner และ S, B, C และ R ตาม claim"]
    P -->|อนุญาต assertion| E["Realizer · เรียบเรียง assessment"]
    E --> H["Output admission · ผูก Reply กับ proof และ selected turn"]
    H --> D2["Publication · ส่ง ticket และตรวจ receipt"]
    P -->|งด assertion| W["Nonassertive Plan · คง Analysis Verdict"]
```

## Role-free Fragment Contract

| สภาพของ input record | การใช้ใน projection |
| --- | --- |
| Reference พร้อม R ที่ผ่าน | เก็บ Role และ argument evidence ที่ตรวจแล้ว |
| Reference ประกาศ Role แต่ R ตก | เก็บฉลากเป็น diagnostic และตัดออกจากการคำนวณ semantic ทั้งหมด. ถ้า source มี opaque endpoint ที่มีหลักฐานอิสระ เก็บ endpoint นั้นได้. |
| Reference ไม่มี Role | สถานะ unassigned ของการ resolve. ตรวจ provenance ของ reference เอง และใช้ endpoint ที่ผ่าน B แยกต่างหาก. |
| Opaque unresolved fragment | โครงสร้าง source-only ที่ผูก original TextView, candidate owner, full fragment extent, RAW/NFC origins, unknown content และ side ของ boundary. ไม่มี semantic reference payload. |
| ไม่มี fragment record | ไม่มี endpoint ให้ B ใช้ใน independent PARTIAL. พิกัด unknown ที่เหลืออย่างเดียวใช้แทน endpoint ไม่ได้. |

ใช้ discriminated cases ในสัญญา โดยให้การแทนใน Python รอ review. `role=""` ไม่ใช่ constructor หรือ sentinel ของกรณีเหล่านี้. Legacy reference coordinates ที่ตรวจแล้วเก็บเป็น diagnostic ได้ โดยต้องพิสูจน์โครงสร้าง endpoint จากหลักฐานที่แยกจาก label, มีที่มาจาก ingress ที่เชื่อถือได้ และคง original record identity. การ capture ซ้ำจาก record ที่ขาด provenance ยังขาด provenance เหมือนเดิม.

**Native Public Grammar · `OWNER_DECISION_REQUIRED`**. คง dot + licensed endpoint ของ Milestone 3. Candidate construction ที่เสนอสำหรับ role-free ต้องสร้าง source-only endpoint witness ทั้งสองทิศ จาก structural segmentation ระดับบนสุดที่ผูก TextView และ selected lexical path. พิจารณาจุด, CRLF/LF และช่องว่างเป็นตำแหน่งให้ตรวจ. CRLF นับเป็น line ending เดียว. การขึ้นบรรทัดเดียวหรือเว้นบรรทัดว่างยังต้องตรวจ delimiter, scope/quotation, protected units และความเป็น clause/paragraph ของสอง endpoint. ลำดับอักขระเพียงอย่างเดียวไม่มีสิทธิ์เป็น B. ต้องตรวจการใช้จุดใน abbreviation, decimal และ quote, แยก comma และ ellipsis และงด independent admission หากยังมี plausible dependency หรือ competing segmentation. Opaque endpoint ที่ผ่านต้องมี non-layout content จริง, full coverage และ no attached role. ข้อเสนอ period + blank line จากรอบก่อนคงเป็น exploratory probe. เกณฑ์ที่เพียงพอสำหรับ native opaque ingress รอ Owner ตัดสินร่วมกับ Frozen GC-G01 และทดสอบ human/held-out หลังตรึง contract. [Native test matrix](thai-pilot-independent-proof-test-matrix.md#native-role-free-fragment-test-matrix) · [UAX #29 sentence boundaries](https://www.unicode.org/reports/tr29/#Sentence_Boundaries)

## Arbitration Contract

1. แยก shape/current-origin guards, component/coverage validation, S/B/R, การจัดกลุ่ม และการเลือก. Candidate ที่มี coverage หรือ boundary เสียคงการวิเคราะห์เฉพาะส่วนที่พิสูจน์ได้ แต่ลงแข่ง independent assertion ไม่ได้.
2. สร้าง semantic key จาก validated propositions, licensed arguments, affirmed scope/modalities และขอบที่ตรวจแล้ว. ใส่ positional coverage ที่ canonical ในการเทียบขอบและวัด unknown. Unauthorized labels, unassigned/missing role และ diagnostic-only phrase properties ไม่มีผลต่อ key, ranking, recovery hints, shared projections และ role-specific clarification. ถ้า coverage/claims ร่วมกันจริง ให้คงทุก owner ในทะเบียนและเลือก exact owner จาก projection ที่ตรวจแล้ว.
3. Authorized THEME/ORIGIN ที่เปลี่ยนสาระและมีหลักฐานครบทั้งคู่ ต้องคงเป็นทางเลือก `AMBIGUOUS` เมื่อไม่มีหลักฐานตัดสิน. ในทางอ่านที่ focus และ coverage เท่ากัน เก็บทางอ่านที่ยืนยัน role ได้เหนือ opaque projection ซึ่งไม่มี claim เพิ่ม. ไม่มีการใช้ invalid role เป็นคะแนน. หากเป็นทางอ่านต่าง scope หรือแข่งขันจริงให้คงกลไก abstention เดิม. Permutation ต้องคง status, supported claim set, rejection class และ owner binding ของ explicit projection. ตัวแทนของกลุ่ม equivalent อาจเปลี่ยนตามลำดับถ้าไม่มี explicit projection แต่ห้ามใช้ proof ของสมาชิกอื่น.
4. ตรวจ fail-closed เมื่อ projection ขาด, Frame ร่วมหลาย owner, stale origin, snapshot ผิด หรือหลักฐานอ่านได้เพียงค่าเท่ากัน. รักษา existing exact negative reasons เมื่อ guard เดิมตัดสินได้ (เช่น stale/foreign owner, missing/foreign Relation, malformed nested record). เหตุใหม่ต้องไม่กลบ guard เดิมใน oracle ที่ตรึง.

## Source Coverage Contract

สร้าง interval partition ของ **ทั้ง** original view จาก exact path และ parser classification ก่อน ranking และทวนตอน handoff. ทุก NFC code point เป็น grounded operand/lexical content ที่ construction อนุญาต, retained opaque/unknown content, boundary component, หรือ layout/punctuation ที่มีหน้าที่ชัดเจน. บัญชี RAW รวมส่วน trim และ normalized origins ตลอด input. มี leaf classification เดียวต่อ code point ใน view เดียว. Act, phrase, legacy fragment envelope และ cluster เป็นช่วงครอบหรือ annotation ซึ่งอาจทับ leaf ได้ตามโครงสร้าง. ช่องว่างใน fragment ที่เป็น layout คงอยู่ใน envelope และไม่กลายเป็น lexical operand. Cue ที่เป็น boundary ต้องแยกจาก unknown แม้ Act เก่ามี envelope ครอบ cue.

เทียบ emitted unknown content กับ unknown inventory ที่ derive จาก path และ endpoint parse. ช่วงที่สั้นลง, gap ภายใน, dropped range, lexical tail นอก Act และ dropped endpoint ต้องตรวจพบแม้ spans ที่เหลืออยู่ใน bounds. Unknown ไม่ต้อง match พจนานุกรม. Content ที่จำแนกไม่ได้หรือภายนอก endpoints ต้องคงเป็น source diagnostics และงด assertion ที่ต้องอาศัย B. ห้ามทิ้ง tail, จัด punctuation ทุกตัวเป็น ignorable หรือแปลง '?' ที่เปลี่ยน modality ให้เป็น layout.

ก่อน Arbitration ให้ตรวจตามลำดับว่า lexical path จาก invocation เดิมต่อกันเต็ม `[0,len(NFC))`, แต่ละ edge มี leaf classification ตามหน้าที่ที่พิสูจน์ได้, `unknown content` ตรง union ที่ derive และ layout ภายใน envelope คงพิกัด, boundary ไม่ทับ unknown leaf และองค์ประกอบทั้งหมด resolve กลับ RAW. Path ที่วิ่งครบแต่มี unassigned lexical tail ยังไม่ผ่าน. การแบ่ง unknown เป็นหลาย spans ภายใต้ structural envelope เดียวกันไม่เปลี่ยน amount of understood content. Rank ใช้ coverage ที่ตรวจแล้วและคง policy เดิมของ equal/competing claims. Ledger ใช้รวม shared RAW origins เป็น group โดยห้ามแบ่ง group ข้าม cue/operand ที่ต้องอาศัย exact scope โดยไม่มีหลักฐานรองรับ.

## RAW/NFC Contract

Source witness ผูก exact view, NFC span, **ordered per-component RAW origins** และ shared groups. เริ่มจาก RAW input เดิมก่อน trim และเก็บ offset/layout. Decompose ตาม canonical normalization โดย tag RAW code-point index และ decomposition occurrence ของแต่ละ component. ใช้ canonical order ที่รักษาลำดับ occurrences เมื่อ combining class เท่ากัน แล้วผูกแต่ละ normalized component จาก tags ตาม composition ที่ตรวจได้. ตรวจ witnesses กับ source/normalization policy/Unicode version ที่ trusted origin ตรึง แยกจาก mapping ที่ Candidate ส่งมา. ห้ามจับคู่ repeated characters ด้วย string value อย่างเดียว. การ transposition ที่ยังคง union และ bounding span ต้องถูกตรวจพบเมื่อเปรียบลำดับและ origins ราย component. ตรวจ lexical predicate, subject และ nominal constituent แต่ละชิ้น รวม fragment reference และ cue. [UAX #15 การ normalize](https://www.unicode.org/reports/tr15/tr15-58.html#Description_Norm)

| Mapping | เกณฑ์ใช้ |
| --- | --- |
| `EXACT` | ยืนยันพิกัดและลำดับ origins ที่ตรงกับ source. Bounds, string equality และการสร้างสำเนา Evidence ให้ค่าเท่ากันไม่พอ. |
| `COVERING` | รับ canonical reordering, many-to-one หรือ shared groups ที่พิสูจน์ครบตามขอบที่ claim ใช้. ห้ามสมมติว่าลำดับ RAW ต้องเพิ่มทีละหนึ่ง. |
| `UNAVAILABLE` ตามธรรมชาติ | เก็บสาเหตุ เช่น single-component slice แยก shared RAW group ไม่ได้. C ยังรับ whole closed group ที่ยืนยันและจัดประเภทครบได้. หาก claim ต้องแยก scope/cue/operand ที่ทำ mapping ไม่ได้ ให้งด assertion ส่วนที่พึ่งพา. |
| **Invalid mapping** | Origins สลับ, ตกหล่น, สร้างใหม่หรือ mapping class ไม่ตรง trusted recomputation. C หรือ proof ที่ใช้ชิ้นนั้นตก. ผลนี้แยกจาก natural `UNAVAILABLE` และให้เป็น `EXACT` โดยปริยายไม่ได้. |

## Knowledge Snapshot Contract

หนึ่ง invocation ยึด exact finalized Snapshot Identity และ Graph Fingerprint ที่ compiler ออก. Trusted origin ผูกทั้งสองค่าเข้ากับ TextView, TurnKey, analysis และ resolved parent/interpretation policy. CandidateOwner, lexical issuance, permission และ selection ต้อง resolve ที่ registry เดียวกัน. Resource Digest ใช้วินิจฉัย revision. Cache scope ใช้ snapshot + analysis + policy + issued evidence. เริ่ม analysis ใหม่ด้วย snapshot B ต้องออก evidence/owner ใหม่ แม้บาง Entry หรือ Graph Fingerprint ใช้ร่วมในเชิงค่าได้. Proof ของ A ยังอ้าง historical snapshot ของตน. [Snapshot Authority และ canonical manifest](thai-pilot-snapshot-authority-contract.md#canonical-graph-fingerprint)

Resource-only transfer ใช้ Runtime เดียวและเปลี่ยน resource ที่ compile ใน RAM เท่านั้น. Positive คง lexical Entry ของ READ แต่มี complement license. Negative ถอน complement หรือ predicate license ทีละตัว. ตรวจทั้ง native Grammar และ injected replay ที่สร้าง path จาก B เอง. จุดตรวจ A/B ได้แก่ grammar, intake/arbitration, exact selected owner, snapshot/license trace, Plan และ Realizer. Transfer แยกตาม predicate/lexical family และกติกาที่เปลี่ยน.

## หลักฐานที่ใช้เลือกแนวทาง

- อ่าน `turn`, `choose` และ `normalise` ใน PyBot revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ผ่าน HTTPS ในหน่วยความจำ. Upstream แยก normalized views, candidates และตัวเลือกคำตอบ. ใช้แนวคิดแยกชั้นและคง provenance ในงานไทย. การเลือกจาก reply strings, exception fallback และ transcript history ของ upstream ไม่ให้หลักฐาน argument/snapshot แบบที่ TASK นี้ต้องการ. ใช้ทะเบียนใน invocation เดียวเพื่อลดข้อมูลส่วนตัวและพอร์ตด้วย conformance fixtures. [Reference inventory](pybot-repository-architecture.md) · [PyBot runtime](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/runtime.py#L82) · [PyBot arbiter](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py#L204) · [PyBot normalise](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L6687)
- UD อธิบาย core object และ oblique โดยผูกกับ predication. ใช้แยก predicate/slot จาก OOV referent. UD ไม่ได้กำหนด THEME/ORIGIN ของ Pilot. UAX #15 อธิบาย canonical equivalence/reordering. ข้อกำหนด component lineage เป็นสัญญาของโครงการ. ใช้ Python Unicode version ที่รายงานตอนรันเพื่อรองรับการตรวจเทียบข้ามแพลตฟอร์ม. [UD obj](https://universaldependencies.org/u/dep/obj.html) · [UD obl](https://universaldependencies.org/u/dep/obl.html) · [UAX #15](https://www.unicode.org/reports/tr15/)
- การ reject assessment ทั้งก้อนเมื่อ R ตกทำให้ independent clause ที่มี S/B หายและชน Frozen. การใช้ Reference geometry เป็นใบอนุญาตให้ role คงช่อง ranking/clarification ปลอม. กลไกกลาง S/B/R เพิ่ม validation และข้อมูล trace แต่แยก fault ได้และใช้ซ้ำข้าม clause/lexical family. ค่า latency/RAM และผลภาษาไทยนอกกรณีที่ทดสอบยังรอตรวจ.

[Behavioral Matrix และ Transfer Evidence](thai-pilot-independent-proof-test-matrix.md) · [Compatibility และหลักฐาน TASK-022](../reports/thai-pilot-independent-proof-reconciliation.md)

## Exact Wire Contract · Final Adjudication

ตารางแยก wire ที่ตรวจได้จริงจาก Proposed wire ที่จะใช้ตัดสินการอนุญาต. คง names และ payload ของ Frozen oracle เป็นหลักฐาน. การเปลี่ยน contract หลังตัดสินจึงตรวจได้ว่ากำลังเพิ่ม authority ที่ชั้นใด.

| ขอบ | Wire ปัจจุบันและข้อเท็จจริง | Proposed invariant |
| --- | --- | --- |
| Ingress | `AnalysisOrigin(view, turn)`. `CandidateOwner` ถือ record แต่ไม่มี snapshot/fingerprint. Snapshot อยู่ใน Lattice/Grammar invocation. Capture ที่ใช้ใน Frozen handoff สร้างเจ้าของ object ได้. | Origin ต้องมาจาก finalized compiler context และ exact issuance ของ Analysis. Registry ตรวจ snapshot/fingerprint, invocation/turn/view, lexical/derived records และ Graph permission. Candidate สถาปนา owner/authority เองไม่ได้. |
| B1 assessment | `AssessmentProposal(owner, frame, acts, relations, independent_boundary)` → `AssessmentAdmission(reason, proof)`. Current positive คืน `AssessmentProof(owner, frame, clause, relation_bindings, slots)` เมื่อ combined clause/Relation gate ผ่าน. | S แยกจาก assertion eligibility. Owner/Frame/Act และ local slots exact. Denied assertion อาจยังมี S proof ภายใน. Legacy `ACCEPTED` ใช้แทน proof ของ R, B หรือ C ไม่ได้. |
| Fragment Role | Reference อยู่ใน Candidate. B1 ใช้การมี Reference และ geometry ใน independent focus. ไม่มี R proof payload. | R ตรวจ predicate, construction, own argument และ exact effective license. Failed R ไม่เข้าคีย์, rank, Role clarification หรือ assertion. Role-free endpoint ต้องมี witness ของ B/C เอง. |
| Boundary และ Coverage | `RelationProof(relation, source, target, cue)` อยู่ใน proof เดิม. Span checks และ cue equality ตรวจได้บางส่วน. Wire นี้ไม่มี C partition หรือผล verify origins ราย component. | B ผูก exact cue, Grammar และ endpoints. C แยก whole-TextView classification กับ RAW/NFC component witnesses. Cue, Unknown, operand และ layouts ตรวจตามหน้าที่จริง. |
| Planner → Realizer | `_assessment_reply` ส่ง `proof.frame` จริง, เก็บ `proof.paths` ใน `Plan.basis` และ admissions ใน `Plan._assessments`. `assessment_clause` เรียบเรียงจาก Frame. JSON แสดง basis. Receipt ยืนยัน delivery ของ Reply ที่มีอยู่. | Planner ทวน exact selection และ dependency decision ก่อนส่ง Frame เดิมของ proof. Independent ใช้ S+B+C และ R เฉพาะ dependent claim. Direct ใช้ S+C และ route guards. Diagnostic basis ตรงกับ claim ที่ render. Transport ไม่ออก semantic authority. |

ใช้ outcome ของ S, R, B, C และ assertion decision แยกกัน พร้อม reason/evidence ที่ trace ได้. สถานะในสัญญา `VERIFIED`, `DENIED`, `UNRESOLVED` และ `NOT_REQUIRED` ใช้ตาม dependency จริง. S1 source-less preview เส้นทางเดิมเป็น formatting/diagnostic compatibility ที่รอทวนขอบ publication แยก. Candidate public semantics ไม่สามารถใช้ preview หรือ synthetic capture ที่ไม่มี origin แทน trusted proof.

**Exact conflict · `CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION`.** Frozen intact direct proposal สำหรับ «เขาไม่ดี.ซซซ» ต้องมี assessment proof ของ exact owner. `P0-F02` ใช้ bare THEME fixture และตรวจ B1 operation เดียวกันโดยคาด `proof is None`. ใน replay รอบนี้ Frozen proposal ที่จับจาก actual B1 ถูกยื่นซ้ำด้วย exact objects และ P0 rejection helper ปฏิเสธ payload `ACCEPTED` ที่คืนจริง. ที่ handoff Frozen ใช้ `PARTIAL/ACKNOWLEDGE_SCOPED`, owned basis และ Realizer 1. F02 ต้อง `PARTIAL/ABSTAIN`, basis ว่างและ Realizer 0. ORIGIN negative, intake AB/BA และ S2-N06 overlap เป็น controls แยก. การแยก S/R/B/C ไม่เปลี่ยน exact oracle เหล่านี้เอง. [Exact replay และ 14 methods](../reports/thai-pilot-independent-proof-frozen-mapping.md#snapshot-authority-reconciliation--exact-wire-replay) · [Frozen intact B1](../tests/test_thai_pilot_r36_s2_partial_multiframe.py#L29) · [P0-F02](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L30)

**Q2 หลัง H-148.** Fixture ปัจจุบันออก exact Entries ทั้งห้าชิ้นจาก compiler snapshot และ lattice เดียวกัน. คง exact Frame/Proof, subject/copula/role-head/NEG/quality, modifier polarity, basis และ Frozen response. ผล 3/3 ของ Q2 suite ยืนยัน owning entries และ exact Realizer input. Negative สลับ snapshot ถูก reject ที่ fixture ก่อน Runtime handoff. `planner_input` ยัง capture origin แบบไม่มี snapshot จึงต้องตัดสิน trusted ingress ที่ใช้ issuer context จริงก่อน strict gate. ปัญหา Entry สร้างมือเป็นข้อค้นพบก่อน migration ที่ H-147. [Current migration](../reports/thai-pilot-q2-fixture-provenance-migration.md) · [Q2 checks](../tests/test_thai_pilot_q2_provenance.py)

## Semantic Admission and Publication Gate

1. Compiler และ Analyzer ออก exact snapshot/context และ issued records. Registration ตรวจ shape/ownership, C และ per-claim semantics ตาม scope ก่อน semantic grouping. Discard invalid Candidate จาก eligibility. เก็บ unknown/source diagnostics และ valid local S เมื่อเหมาะสม.
2. Arbitration ใช้เฉพาะ claims ที่ผ่าน authority และ required boundaries. A/B และ B/A ไม่เปลี่ยน valid claim set. Licensed alternatives ที่ต่างสาระยัง `AMBIGUOUS`. Shared PARTIAL และ multi-frame เก็บ proof ต่อ exact owner ตามการเลือก.
3. SourceSelection ผูก owner และ Frame/Relation/coverage references กับ origin เดิม. Planner ทวน claim, dependency และ projection ก่อนเรียก Realizer. ห้ามใช้ diagnostic digest, serialized proof, borrowed Relation หรือ role label เพิ่มสิทธิ์. คง Analysis Verdict เมื่อ assertion ถูกปฏิเสธ.
4. `ABSTAIN` เมื่อ assertion ที่เสนอใช้ B/C ที่ไม่ผ่าน. Clarification ที่มาจาก route ซึ่งไม่มี assertion เป็นอีกผลหนึ่งและ Realizer สำหรับ assessment เป็น 0. Frozen S2-N06 ตรึง `CLARIFY*` สำหรับ overlapping Unknown ที่ forced `PARTIAL` handoff. จะใช้ strategy ใดเมื่อเปิด strict gate สำหรับ exact overlap ต้องตรวจรับใน Owner Decision Register. Legacy scope, delivery receipt และ preview ใช้ contract ของมัน.
5. ส่ง exact Frame ของ authorized proof ให้ Realizer. Scope ของงานนี้จบที่ Pilot. Proposed publish boundary ใช้ผล decision ของ selected turn เดิมเมื่อส่ง Reply ตาม route ที่อนุญาต และ production delivery ไม่อยู่ใน implementation รอบนี้.

### Role-dependent assessments

S ของ clause แยกจากข้อสรุปที่ resolve target หรือ argument ผ่าน R. ถ้า local slots มีหลักฐานครบให้เก็บ S แม้ R ตก. ถ้า claim จะกล่าวว่า argument ใน fragment คือ target หรือ role ที่ระบุ ต้องใช้ exact R และ S/B/C ตาม dependency ของ claim. เก็บ unresolved role แยกจาก claim ที่ได้สิทธิ์. Proof ของ peer หรือ snapshot อื่น, predicate edge ที่ถูกใช้แทน argument และ independent cue อย่างเดียวไม่มีสิทธิ์ resolve target.

### Evidence binding ระหว่างจุดรับและจุดเผยแพร่

Wire ใช้ exact owner/snapshot/fingerprint/view/turn, permission และ all-source ledger ของ invocation เดียวกัน. Verify source mapping และ C ที่ intake และตรวจซ้ำก่อน assertion. Graph-wide policy อยู่ใน fingerprint ที่ finalize แล้ว ส่วน invocation policy ใช้ scope ของ Analysis/Cache. การ reload snapshot ไม่ย้ายสิทธิ์ proof เก่ามา turn ใหม่. เก็บ Frozen `Plan.basis`, exact Frame และ established semantic effects ตาม oracle ที่แยกไว้. [Snapshot Authority](thai-pilot-snapshot-authority-contract.md) · [Owner Decision Register](../reports/thai-pilot-snapshot-authority-contract-reconciliation.md#owner-decision-register)
