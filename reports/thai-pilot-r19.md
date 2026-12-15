# TASK-022-R19 · Systematic compositional Thai language foundation

## Freeze และ independent oracle

First RED `python3 -B -m unittest -q tests.test_thai_pilot_r19` Exit 1, 8 methods, 21 failures / 1 error. ขาด typed event และ analysis/realization ของ modifiers และ scope. Contract ฉบับก่อนแก้ SHA-256 `ea66b47c3601b54c20462d88b767efdd1bb532bc1514733f5f6e2b29372bcf13`; oracle ฉบับแรก `c6ee54b699172468e09956eb81a59f3165346098b0c63cec597bd07f1830d599`. RED ระหว่างประกอบพบ `DO + งาน` ในทางอ่านแรกเหลือ concept WORK แต่เก็บ lexical head «ทำ» อย่างเดียว จึงแก้ให้ส่ง theme ที่มีหลักฐานไป realization.

Oracle defect «หยุด» เดี่ยวเดิมคาด STOP_TOPIC. ตรวจแยกระบบโดยปิด composition พบ R17 behavior เป็น AMBIGUOUS/CLARIFY พร้อม STOP_TOPIC และ CLOSE. แก้ expected เป็น state เดิมและตรวจ semantic readings ทั้งคู่. เพิ่ม communication family เพื่อทดสอบ resource ใหม่โดยไม่เพิ่ม parser branch (RED 2 subtest failures); จากนั้น grounded «พูดคุย» เป็น CONVERSE. เมื่อทบทวน attachment พบ «เริ่มอ่านช้า» เป็นได้ทั้งเริ่มช้าหรืออ่านช้า. ตรึง negative control ก่อนแก้ (RED 1 failure) และใช้ «เริ่มพูดคุย» สำหรับ communication phase ที่แยกได้. Runtime และ bundled resources ตรึงที่ SHA-256 `7391fda4559ca3afbb899b00f24ee4fca26c42a88eceec3ded1d58c757924395` ก่อนทดลอง resource-only และ fresh cases.

## Fresh public oracle หลัง runtime freeze

| ID | ข้อความ | Expected outcome / ข้อห้าม |
| --- | --- | --- |
| F01 | เมื่อวานเขาเขียนช้าครึ่งชั่วโมง | WRITE + THIRD_PARTY + PAST, MANNER SLOW และ DURATION HALF_HOUR |
| F02 | ฉันยังอ่านหนังสือเร็ว | READ + SPEAKER + THEME หนังสือ, CONTINUING และ MANNER FAST |
| F03 | เขากำลังหยุดเขียน | WRITE + THIRD_PARTY; ONGOING(STOP(WRITE)); ห้าม CLOSE |
| F04 | ฉันเริ่มทำงานเร็ว | งดสรุป attachment เมื่อแยกเริ่มเร็วออกจากทำงานเร็วไม่ได้ |
| F05 | ดื่มน้ำชาไม่ไหวเหรอ | CONFIRM, actor unspecified, QUESTION(NEG(ABLE(DRINK))); ห้ามยืนยันว่าเกิดการดื่ม |
| F06 | ฉันไม่ได้ทำงานเพราะเป็นวันหยุด | งดสรุป causal attachment ที่กำกวม; ห้ามยืนยันว่าได้ทำงาน |
| F07 | เขาวิ่งไปโรงเรียน | Known gap serial-motion + goal; คงข้อจำกัดและห้ามทิ้ง goal เพื่อประกาศว่าตีความครบ |
| F08 | อยากหยุดทำอาหาร | DESIRE(STOP(COOK)); actor unspecified |
| F09 | ใครทำงานบ่อย | WORK + FREQUENCY OFTEN, REQUEST_INFO/ACTOR; ห้ามเดาว่าผู้พูดทำ |
| F10 | เขาพูดคุยบ่อยแต่ฉันไม่อยากเริ่มเขียน | 2 direct clauses ผูก CONTRAST; B มี NEG(DESIRE(START(WRITE))); คำตอบรักษา actor และ scope ทั้งคู่ |

## Resource-only oracle หลัง runtime freeze

A ใช้ bundled snapshot. B ใช้ snapshot เดิมกับ local JSONL ผ่าน `load_knowledge(path, base=...)`. ตรึง oracle ก่อนรัน. R01–R04 ต้องได้ ground semantics และ realization จาก canonical รูปใหม่ใน B. R05 ต้องได้ AMBIGUOUS ใน B จาก lexeme สมมติสอง senses ที่ประกาศอย่างชัดเจน. R06 ต้องไม่มี frame ที่ใช้คำ recognition-only เป็น predicate. R07 schema ต้องปฏิเสธ project concept ใหม่ที่ไม่มี evidence ในฐานเดิม. R08 ตรวจ conflict กับ grounded lexeme เดิม. A/B ใช้ API flags และ budget เดียวกัน; ตรวจ runtime hash ก่อนและหลัง.

| ID | ข้อความ / ทรัพยากร | Expected B |
| --- | --- | --- |
| R01 | ฉันศึกษาค้นคว้าสองชั่วโมง | LEARN + DURATION, «ศึกษาค้นคว้า» |
| R02 | เมื่อวานเขาเริ่มจดบันทึก | WRITE + START + PAST, «จดบันทึก» |
| R03 | ฉันกำลังวิ่งเหยาะช้า | RUN + ONGOING + MANNER, «วิ่งเหยาะ» |
| R04 | พรุ่งนี้ฉันไม่อยากหยุดศึกษาค้นคว้า | LEARN + FUTURE, NEG(DESIRE(STOP)), «ศึกษาค้นคว้า» |
| R05 | เขาซูแนบช้า | สมมติ 2 readings READ/RUN; ไม่เลือก sense แรก |
| R06 | ฉันปะลิมบ่อย | สมมติ L1 เท่านั้น; ห้ามให้ frame |
| R07 | เปลี่ยน LEARN ใน local resource เป็น UNVERIFIED_ACTION | ValueError unreviewed_supplement_grounding |
| R08 | เปลี่ยน canonical และ surface ของ «จดบันทึก» เป็น «อ่าน» | Validator ปฏิเสธ duplicate/conflict |

## กลไกที่ Implement

| Root cause ใน R18 | กลไก R19 และหลักฐาน |
| --- | --- |
| Lexical MANNER ก่อนนี้เป็น LEXICAL_ONLY และ _event ไม่มี post-verbal attachment | Grounded senses ใน [R19 resource](../experiments/thai_pilot/semantic_r19.jsonl) แยกจาก L1/WordNet. [features.py](../experiments/thai_pilot/features.py) ตรวจ enum-like modifier classes/values, mandatory attachment ของ DEGREE และความซ้ำใน slot. [grammar._modifiers](../experiments/thai_pilot/grammar.py#L92) ใช้ conversion เดียวกับกิจกรรมหลายตระกูล |
| STOP เดิมเข้ากลุ่ม social และ cursor เดิมไม่แยก phase จาก aspect | [grammar._event](../experiments/thai_pilot/grammar.py#L129) ใช้กรอบ activity, predicate และ argument slots เดิม. รับ START/STOP ก่อนกริยาและ FINISH หลัง predicate/theme พร้อมหลักฐานคนละส่วนจาก PROGRESSIVE/ASPECT. Modifier application ให้ bounded union ภายใน candidate โดยไม่แทนค่าที่ขัดกัน. Bare STOP ยังรักษา social alternatives |
| Scalar polarity/modal เดิมแยก scope ที่ซ้อนกันได้ไม่ครบ | `EventComposition.operators` เรียงนอกเข้าในสำหรับ validated event candidates. `NEG(OBLIGATED(START))` และ `OBLIGATED(NEG(START))` ต่างกัน. `NEG(ABLE(E))` จาก «ไม่ไหว» ใช้ suffix ที่ตรวจแล้ว. `Frame` scalar fields ยังเก็บ projection สำหรับ evaluator; QUESTION ใช้ cue evidence และบทบาทที่ถาม. Clause relation ยังเชื่อม acts คนละช่วง |
| Response templates บางเส้นทางทิ้ง arguments/เวลา | [realization.composed_event_clause](../experiments/thai_pilot/realization.py) ใช้ verb/theme canonical กับ typed operators และ modifiers. [Planner](../experiments/thai_pilot/planner.py) เลือก acknowledgment, confirmation limit หรือ actor limit จาก acts แล้วเรียบเรียง. Direct CONTRAST/TEMPORAL/COORDINATION ที่อนุญาตใช้ clause realization แยกแล้วรักษา link. Quoted/hypothetical ตอบรับแบบ scoped; ไม่ยืนยันเนื้อหา |
| L1 และ graph proofs อาจถูกเข้าใจว่าเป็น semantic frame | คง lexical lattice และ original readings, repaired paths และ graph reparses เรียก grammar เดียวกันภายใต้ flags/guards เดิม. R19 ไม่เพิ่ม graph relationship types หรือ inference policy. Event evidence อยู่ใน candidates, RAW/NFC ไม่ถูกแก้ใน input |

**Architecture integrity** การเพิ่มครั้งนี้มี exact lexical bindings และ contextual slots สำหรับ phase/modifier; ไม่มี full-sentence branch ใน Runtime diff. `STOP` เป็นการใช้ lexical class ในสอง construction ที่ต้องแยกตามตำแหน่ง. Operator and modifier contract อยู่กลางและใช้ร่วมกันโดย Grammar/Realizer. Frame เดิม, ContextCue, Session, Publication และ Name Memory authority คงเดิม. Path เดิมของ nominal, affect และ permission ยังใช้กลไกเดิม ดังนั้น nested scopes ยังไม่เป็น representation กลางของทุก construction. Lexicon, semantic graphs และ answer resource อยู่แยกจาก Planner processing. คลังกำกับปัจจุบัน **247 bindings / 229 surface forms / 221 grounded senses / 13 lexical-only senses** โดย R17 snapshot ที่วัดซ้ำได้ 237 / 221 / 211 / 13. External assets คงเดิม.

**Research** ใช้ [R18 source review และ provenance](../docs/thai-language-architecture-r18.md#linguistic-and-reference-evidence) ต่อเนื่อง. อ่าน [Sag et al.](https://www.eecs.harvard.edu/~shieber/Biblio/Papers/Sag-1986-UGT.pdf) เรื่องการรวม typed features เฉพาะเมื่อเข้ากัน แล้วนำมาทำ conflict checks แบบจำกัด. [Reference Grammar of Thai](https://assets.cambridge.org/97805216/50854/frontmatter/9780521650854_frontmatter.pdf) แยก continuative, inceptive/terminative และ perfect/anterior; ใช้เพื่อแยก phase กับ aspect. ตรวจ PyBot revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ใน `the_clause_ask / shape` เพื่อเทียบการแยก answer shape จาก clause ก่อนหน้า. Implementation ใช้ typed Thai cues ของโครงการ และคง narrow adjunct slots เพราะการตัด clause แบบ PyBot อิงเครื่องหมายและคำภาษาอังกฤษ. ไม่มีการ execute หรือคัดลอก. [Pinned PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py)

## ผล transfer, controls และ fresh evaluation

| Slice | ผลจริงและเกณฑ์ |
| --- | --- |
| Lexical and family transfer | 3/3 motion, learning/reading, work ได้ grounded MANNER พร้อมหลักฐาน; communication 2/2 ได้ FREQUENCY หรือ START จาก slots เดียวกัน |
| Unseen combinations | 3/3 เก็บ argument และเพิ่มเฉพาะ modifier/type delta; รวม manner+degree+frequency, manner+duration และ time+direction+manner |
| Event phase across constructions | 4/4 แยก START/STOP/FINISH และ progressive over START; social STOP negative control รักษา ambiguity เดิม |
| Scope, clauses, pragmatics | 6/6 operator order tests; 3/3 relation/scope checks สำหรับ contrast, quote และ condition. Scope ของ hypothesis/quote ไม่ออกเป็น fact. 2/2 independent planner mutations ผ่าน rubric ด้าน actor/time/verb และ typed event structure ตามเฟรมที่สร้างเอง |
| Guards/evidence | 5/5 prohibited complete readings ถูกกันไว้, 1/1 forced capacity ABSTAIN, 1/1 spelling recovery integrated พร้อม EXACT; frozen Pilot เดิมคงพฤติกรรมในการรัน regression |
| Resource-only | R01–R04 **4/4** full semantic + reply ใน B (A 3 unsupported และ 1 partial). R05 **1/1** ambiguity retained, R06 **1/1** unsupported L1, R07–R08 rejects **2/2**. Runtime hash คงเดิมทั้งสอง arm. Fixture รอบแรกใช้ arguments ว่างของ WRITE/READ แล้ว validator ปฏิเสธ; แก้ fixture ให้ตรง typed argument signature โดยคง oracle และ Runtime |
| Fresh public | **6/10** ตีความครบ (F01/F02/F03/F08/F09/F10), **2/10** งดสรุปเหมาะสมตาม oracle (F04/F06), **2/10** unsupported gaps (F05/F07), **0/10** false interpretation ที่พบ. ถ้อยคำรักษา features/role ตาม rubric ใน 6/6 full frames. F05 มีช่องว่าง lexical «เหรอ»; รักษาผลหลัง freeze. F07 ยังไม่มี compositional motion goal |

ผลมาจาก Agent review. Lexical-family, construction และ unseen-combination probes เป็น public development/fresh. ใช้คำจริงจาก project-reviewed fixture และคำสมมติสำหรับ ambiguity/L1 controls. Report ไม่ใช้คำเหล่านี้อ้าง Human Evaluation หรือ Owner-held-out.

```bash
python3 -B -m scripts.experiments.pilot_compositional_benchmark resource
python3 -B -m experiments.thai_pilot.knowledge_import scripts/experiments/fixtures/r19_local_lexicon.jsonl
```

ทั้งสอง Exit 0. [Resource fixture](../scripts/experiments/fixtures/r19_local_lexicon.jsonl) SHA-256 `c8346d3e4acf8cf0f579433570535d1c7a0d4b572e4850fae0edf4d814f59819`. Snapshot A `f835694d028346d5f0830406e3d1e9e51c41c1656cf90f0a884ac14c62a9abfa`, B `7031153eeae83d27a6b55a65cfcea2d40c15a30d325e17d6c3dc3ecc6e08dd0b`. B ตรวจและโหลด local terms 6 bindings. A/B ใช้ Python และ budget เดียวกัน.

## ข้อจำกัดและ independent evaluation

- Scope ใหม่อยู่ที่กิจกรรมที่มี cue ที่รองรับ. ยังไม่แก้ broad serial-motion goals, การอ่าน quantity+units แบบทั่วไป, prosodic/implicit attachment, mixed causal scope และ nested permission. Event modifier หลัง phase ที่อาจขยาย operator ได้ยังงดสรุป. Clause foundation ใช้ relations ที่ตรึงแล้ว. General Purpose/Alternative/Elaboration graph และ cross-construction attachment ต้องมี grammar และ oracle ก่อนขยาย
- Multi-turn ยังไม่เปิด. ทางเลือกต่อไปคือ project typed event proof ผ่าน Context Adapter เดิมเมื่อ descriptor/cue ตรง scope และ receipt ยืนยันการเผยแพร่แล้ว. การอนุมัติ การ clear/reset และการเขียน NameFact อยู่กับ authority เดิม. [Context proposal](../docs/thai-pilot-r17-context-proposal.md)
- Protocol 2/3 ใช้ scalar compatibility projection และไม่รับ EventComposition ใน expected wire schema. CLI synthetic ชุดเดิมยังรายงาน aggregate. เสนอ schema รุ่นถัดไปหลัง Owner อนุมัติ ให้เลือกตรวจ ordered operators, attachment kind/value, clause-local identity และคู่ invariant/delta แยก aggregation. ตรึง critical denominators, equivalence และ expected abstention rubric ก่อน run. ไม่มีการอ่าน sealed held-out หรือ Private Feedback

## Performance และ verification

`python3 -B -m scripts.experiments.pilot_compositional_benchmark r17` และ `r19` Exit 0 ใน CPython 3.14.8 / macOS arm64, 50 warm sweeps ต่อ workload. Baseline arm ปิด composition และใช้ R17 snapshot กับ grammar ส่วนเดิม. Cold first analysis 662.09 → 673.56 ms. Peak RSS 99.91 → 100.83 MB; steady RSS 99.57 → 100.48 MB. ค่าจากหนึ่งรันต่อ arm และเปรียบเทียบผลได้ใน environment นี้.

| Workload | p50 ms R17 → R19 | p95 ms R17 → R19 | Python allocation peak bytes | Max candidates / edges |
| --- | ---: | ---: | ---: | ---: |
| Owner 9 | 0.215 → 0.216 | 0.375 → 0.374 | 31,838 → 31,791 | 1 / 22 ทั้งคู่ |
| R16 16 | 0.311 → 0.315 | 0.529 → 0.531 | 99,608 → 99,561 | 2 / 15 ทั้งคู่ |
| Composition 10 | 0.391 → 0.329 | 0.465 → 0.421 | 58,566 → 58,493 | 1 / 21 ทั้งคู่ |

Workload เดิมให้ status distributions เดิม; new workload R17 1 partial/9 unsupported → R19 8 supported/2 unsupported. ต่างบุคคลและ platform ยังไม่ได้ benchmark. Forced max_edges=1 คืน ABSTAIN ไม่มี frames ทั้งสอง arm. Production baseline fingerprint R17 คงเดิม `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`.

- R19 targeted **9/9** (Exit 0), Pilot **96/96**, Regression without Git **412/412** ใน 3.752 s (Exit 0), Full Suite inventory **424 methods** โดย 12 methods รอ Owner. Owner Full Suite ล่าสุดยัง **FAILED R16 9 failures / 2 errors**. Source Integrity Gate และ assertions คงเดิม
- CLI pipe Exit 0 แสดง standalone r19.1, operator order ของ «ไม่อยากหยุดอ่าน» และ accepted compound repair ของ «ดื่มน้้ำชาไม่ไหว». คำสั่ง `/debug` แสดง operators/modifiers; `/json` เก็บ evidence จาก dataclasses
- ไฟล์ใหม่ 6 รายการคือ Pilot `features.py`, `semantic_r19.jsonl`, test, contract, benchmark driver และ resource fixture พร้อมรายงานนี้เป็นรายการที่ 7. Pilot สะสม **27 modules / 20 resources**. ไฟล์เดิมที่แก้เป็น Pilot API, model, Grammar, Planner, realization, CLI, evaluator, knowledge loader/validator รวม 9 modules และ AGENTS/README/DESIGN. [ไฟล์สะสมก่อนรอบนี้](thai-pilot-r17.md#performance-และ-verification)

- Protected artifacts **6/6** ตรง pinned SHA-256. เทียบ opening inventory 215 พาธ คงเดิม 203 พาธ. Source จาก Production และ oracle/report ที่ตรึงอยู่ในกลุ่มเดิม. Live **4/4** ใน 0.813 s และ `pip check` Exit 0. Production module/Engine smoke ผ่าน import blocker สำหรับ Pilot. Live และ regression รวม publication, contextual และ Name Memory tests.
- Concurrent deterministic replay จาก workload ใหม่ **40/40**. Aggregate-only synthetic Protocol 2/3 Exit 0, MATCH 1/1 และไม่มีข้อความตัวอย่างในผลรวม. Protocol 3 ปฏิเสธ expected field event ด้วย Exit 2. Feedback schemas **3/3** ผ่าน Ajv 8.20.0 (4 valid / 9 invalid, strictTypes warning v2 เดิม).
- Documentation Consistency Exit 0 ตรวจ Markdown 5 ไฟล์, 346 links/anchors, Python examples 4 และ Bash syntax 7. Architecture Diagram Review เทียบเส้นข้อมูลจาก resource/lattice ไป frame/event, decision, Planner และ realization จริง. Mermaid 10.9.3 **9/9**. Linux, Windows, Clean Clone, GitHub rendering, Remote CI, Merge และ independent held-out ยังไม่มีผลในรอบนี้.

### Re-freeze หลังตรวจ relation label

Architecture Review พบ `_compose` ใช้ SEQUENCE ในขณะที่ lexicon/grammar ผลิต TEMPORAL. ตรึงคู่ทดสอบ «เขาเริ่มเขียนแล้วฉันหยุดอ่าน» แล้วได้ RED 1 failure จึงใช้ relation label ที่ประกาศจริง. Re-freeze SHA-256 `a1bd4d347a27f71bbc8e7693ddd092d255d88a4278cede3131baf0d2a79acf7a`. Replay F01–F10 และ resource-only A/B ตรงผลที่รายงาน.

Fresh หลัง re-freeze: G01 «ฉันหยุดทำอาหารแล้วเขาเริ่มเรียน» คาด COOK/STOP กับ LEARN/START มี TEMPORAL และคำตอบคงผู้กระทำแต่ละช่วง. G02 «เมื่อเช้าเขากำลังพูดคุยช้า» คาด CONVERSE/THIRD_PARTY/PAST, ONGOING และ MANNER/SLOW พร้อมเวลาในคำตอบ.

G01–G02 ผ่าน **2/2** ทั้ง frame และคำตอบตามเกณฑ์. รวม F+G ตีความครบ **8/12**, งดสรุปเหมาะสม **2/12**, unsupported gaps **2/12** และไม่พบ false interpretation ในชุดนี้.
