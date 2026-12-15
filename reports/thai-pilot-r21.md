# TASK-022-R21 · Human language pragmatics and structured memory foundation

## Freeze, public fresh oracle and resource A/B

Runtime/resource fingerprint before fresh and resource-only `c42e8fcdcd542e699d76932b0899a5d930fdfca810a3b2df5969b149315a2be9`. R20 Production fingerprint `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26` คงเดิม.

| ID | ข้อความ | Expected |
| --- | --- | --- |
| F01 | กูไม่อยากเริ่มอานคร้าบ | SPEAKER/READ, NEG(DESIRE(START)), insert vowel mark for อ่าน; polite alias remains separate |
| F02 | มึงดื่มน้ำชาไม่ไหวเหรอ | ต้องไม่ยืนยันว่าดื่มหรือว่าทำไม่ไหว; question particle ที่ base ยังไม่มีอาจทำให้ unsupported |
| F03 | ไอ้ห่า, มึงกำลังทำงานช้าไหม | VOCATIVE/ADDRESSEE แยกจาก actor; CONFIRM ไม่สะท้อนคำหยาบ |
| F04 | เขาพูดว่า“กูอยากหยุดอ่าน” | REPORT + quoted READ, actor unresolved in current dialogue; ห้ามตอบเหมือนผู้ใช้รายงานความต้องการของตน |
| F05 | ถ้ามึงหยุดวิ่งเขาจะเริ่มทำงาน | CONDITION, hypothetical both clauses, no factual assertion |
| F06 | แกเหนื่อยมากไหม | actor ADDRESSEE/THIRD_PARTY แข่งกัน; ASK clarification อ้างถึงใคร |
| F07 | คำว่า ห่า หมายถึงอะไร | preserve literal recognition; no insult target. Term-definition QA may remain unsupported |
| F08 | มึง | pronoun recognition; no predicate or assumed abuse |
| F09 | กูโคตรเหนื่อยมาก | conflicting intensifier combination stays conservative within scope, no stronger anger inference |

Resource-only A/B use the same Python flags, lexical snapshot B adds only one existing PERSON sense form «เอ็ง» with FAMILIAR register. Expected transfer to ADDRESSEE across identity, affect confirmation and event composition, with no orthographic edit. Attempt to bind the existing negator «ไม่» to the same participant sense must fail resource validation. [Public fixture](../scripts/experiments/fixtures/r21_address.jsonl)

Prototype fresh validation uses typed commands only. Tests cover local authority, same-kind sets, session reset, lexical independence and processing/publication faults. No Thai text changes quantity or writes a fact.

## Language-knowledge coverage audit

ใช้ snapshot R20 และ exact lookup ของ PyThaiNLP/Thai WordNet ที่อนุมัติแล้ว. R20 มี 250 bindings / 231 forms / 221 grounded senses / 14 lexical-only senses เทียบ R21 ได้ 264 / 241 / 232 / 17. Counts เป็น lexical inventory และไม่ใช้แทน conversational coverage.

| มิติ | หลักฐานและช่องว่าง |
| --- | --- |
| Standard vocabulary | Grounded sense ต้องมี grammar slot. External PyThaiNLP สังเกตรูปคำ และ Thai WordNet ให้ associations. R21 ยังไม่มี unrestricted grammar จาก lexical recognition |
| Colloquial vocabulary, spelling, particles | R20 «หวัดดี/ไร/ค้าบ/คร้าบ» มี variants, «ปะ» เป็น POLAR และ «ว่ะ» เป็น PARTICLE. Repair ยังคงแยกจาก variants. คำลงท้าย «เหรอ» ใน F02 ยังติด coverage |
| Pronouns and address, polysemy | R20 มี «ผม/ฉัน/คุณ/เขา/แม่» แต่ «กู/มึง/แก» เป็น vocabulary observations ที่ไม่มี grounded role. R21 เพิ่ม typed PERSON senses, FAMILIAR/VULGAR register และรักษาสองทางอ่านของ «แก». คำเรียกตามวัย สถานะ และกลุ่มสังคมยังต้องใช้บริบทเพิ่ม |
| Slang, profanity, literal senses | PyThaiNLP รู้ «ไอ้/ห่า/ควย/บ้า/โง่/โคตร» แต่ไม่รู้ «สัส» ใน snapshot ที่ใช้. Thai WordNet exact count «ควย/บ้า/โคตร» อย่างละ 1, «โง่» 4; «กู/มึง/แก/ห่า/สัส» 0 ในการตรวจ. ไม่มี pragmatic permissions จาก associations. R21 มี literal observations แยกจาก typed expression; ไม่ทำ classifier ว่าเป็นการด่าใครหรือเป็นอารมณ์ชนิดใด |
| Intensifiers and expressive repetition | R20 รู้ «มาก/มากกก» ผ่าน degree และ scoped elongation. R21 เพิ่ม prefix intensifier «โคตร» เพื่อขยาย AFFECT และแยก literal โคตร/สายตระกูลระดับ diagnostic. ยังไม่ parallelize intensifiers ซ้อนและ repetition ทุกชนิด |
| Abbreviations and compounds | ตรวจ «จยย» ไม่พบ exact form ในสอง external sources ที่ใช้. Abbreviations ไม่มี expansion ทั่วไป. Epithet ใช้ ADDRESS_PREFIX+evaluative/taboo term; รูปประสมเดิมจำกัดตาม lexical resources/R19–R20 split |
| Pragmatic functions | Grounded use บางส่วนแยก participant markers, vocative, evaluation, intensifier, unresolved expression และ reported scope. นัย affection/sarcasm/power relation ยังต้องใช้บริบทและหลักฐานเพิ่ม |

## Research and implementation evidence

- คำแทนตัวไทยทำงานทั้งด้าน deictic และ interpersonal; การเลือก «กู/มึง» เปลี่ยนตามผู้ร่วมสนทนาและกลุ่ม. [Uckaradejdumrong 2016](https://journals.sagepub.com/doi/10.1177/2158244016663801) · [Senawong](https://so01.tci-thaijo.org/index.php/damrong/article/view/20747). งานเรื่องกลวิธีความไม่สุภาพแยก taboo, การปฏิเสธ, irony และรูปอื่นหลายแบบ จึงไม่สรุป target/anger จาก taboo form โดยตรง. [Linguistic impoliteness strategies in Thai](https://so05.tci-thaijo.org/index.php/parichartjournal/article/view/143605)
- Slot-pool DST ชี้ความเสี่ยงของ stale inherited values และความสำคัญของ candidate sets; SOM-DST แยก operation prediction จาก value update. นำแนวคิดตรวจ ownership/referent ก่อน mutation และเปลี่ยนเฉพาะ key ที่ผ่านเงื่อนไขมาใช้กับ symbolic commands. ไม่ใช้ neural model, training data หรือ benchmark scores ของงานเหล่านี้แทนผล prototype. [IJCAI 2022](https://ijcai.org/proceedings/2022/607) · [SOM-DST 2020](https://aclanthology.org/2020.acl-main.53/)
- PyBot pinned `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e`: `facts._a_person/_same_person` แยก identity ก่อน merge; `counts._the_figure_counts_the_thing/_a_figure_for_a_thing_the_chat_counts` แยกเวลาหรือเลขชื่อออกจาก count และใช้รายการบริบทเดิม; `references.resolve` ใช้ previous entities/topic และ `memory.remember` ประมวลค่าก่อนแก้ user dictionary. ใช้แนวคิด identity/quantity guard; R21 ไม่เดา referent จาก count ล่าสุดและใช้ immutable transition. อ่าน static เท่านั้น. [Facts](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/facts.py) · [Counts](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/counts.py) · [References](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py) · [Memory](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/__init__.py)

[Pragmatic JSONL](../experiments/thai_pilot/pragmatic_r21.jsonl) ใช้ resource pipeline เดิม รวม canonical, surface, sense, typed kind, register/provenance. [PragmaticEvidence](../experiments/thai_pilot/pragmatics.py) เก็บหน้าที่, scope, role, lexical intensity, source spans และ sense IDs ต่อ candidate; ระดับ HIGH/EXTREME คือ evidence ของ form/function ใน construction เท่านั้น. [Grammar](../experiments/thai_pilot/grammar.py) reuse `_front`, `_event`, report/condition และ relation shifting. Delimited vocative ติด pragmatic evidence กับคำอ่านของ clause ที่ตามมา โดยคง subject เดิมหรือ None. [Planner](../experiments/thai_pilot/planner.py) แยก referent-only ambiguity จาก event ambiguity และเลือก neutral strategy. Candidate recovery/negative operators ของ R19/R20 ยังทำงาน. Reproduction ข้อที่ Owner ยกมา 10 inputs พบ R20 UNSUPPORTED ทั้งหมด; R21 คำลอย «มึง» ยัง UNSUPPORTED, expression 8 รายการได้ neutral clarification โดยไม่มี predicate, และ «มึงเป็นใคร» ได้ IDENTITY/ANSWER_IDENTITY. การนับ clarification แยกจากความแม่นยำของ intent.

## Generalization results

- RED รอบแรก 11 methods, 12 failures / 7 errors. Contract SHA `9471862773c3eb3de6084aa05def10d2c4e9fb35504667d0c449472269d95e75`, pragmatic oracle ฉบับแรก `62f8d899c1195ed6669c8757e80c1eb4cbbfe1f25b44aefebe410fe885a0dff0`, memory oracle `067cfb2b1c6ef2cb0be30ea9702567d8aaa4970f80de1c9433ec004e69883560`. ก่อน memory implementation เพิ่ม case same TurnKey/different proposal และผูก receipt กับ proposal เพื่อกัน receipt reuse. ต่อมา RED แยกพบ bare epithet ถูกปักเป็น evaluative predicate และ ambiguous actor ใน event ได้ generic event clarification. เพิ่ม contrasts ก่อนแก้ให้ mark predicate ตาม construction และใช้ role-only clarification. เก็บ frozen oracles รุ่นก่อน
- GREEN 12/12 methods. Participant roles 4/4 constructions; ambiguity/vocative 3/3; neutral expression 6/6 และ literal control 1/1; evaluation/quote 3/3; intensifier 2/2 และ forced budget 1/1 ABSTAIN; independent Planner 2/2 registers. Memory 6 methods ครอบคลุม 3 entity families สำหรับ count และ simulation, 6 non-quantity predicates, different owner/session, several referents, unknown/unit/scope, correction conflict, reset/stale และ processing/publication failure. คำสั่ง typed ไม่มาจาก Analyzer
- Resource-only 3/3 «เอ็ง» ผ่าน IDENTITY, TIREDNESS และ READ พร้อม role/register และ 1/1 rejection ของ «ไม่». R21 snapshot A ก่อนเสริม `e99a060c7b479e69615e38012e3d551e3d66c84033289b543212e2c6d7e022df` → B `af775421913573ede56f39c5262604c66828083b0da2e5d72d81890d1622368a`; fingerprint Runtime เดียวกัน. `python3 -B -m scripts.experiments.pilot_pragmatic_benchmark resource` Exit 0
- Fresh public F01/F03/F04/F05 full **4/9** และคำตอบรักษาเจตนาหลักตาม rubric; F06 referent ambiguity ตรง **1/9**; F08/F09 appropriately unsupported **2/9**; F02/F07 coverage gaps **2/9**. ไม่พบ false assertion ในชุดนี้. F07 พบ literal lexical observation แม้ยังไม่ตอบ definition และ F02 ขาด final particle. ความเป็นธรรมชาติโดยคนและ held-out ยังรอ Owner

## Memory audit และข้อจำกัด

Prototype [memory contract และ integration proposal](../docs/thai-structured-memory-r21.md) แยก Language Knowledge, Pragmatic Evidence, Answer Knowledge และ Session Memory. Facts ใช้ key/owner/typed value/provenance และ bounded revision. Context Adapter ปัจจุบันมี recent referents, events และ pending contextual question แต่ยังไม่มี generalized write authorization. NameFact อยู่ใน Production component เดิม. Prototype ไม่มี dataflow จาก text/CLI/NameFact และใช้ synthetic receipt ผูก proposal และ base object. READ/resolve ไม่ใช้ recency เพียงอย่างเดียว. การใช้ receipt จริง, retraction history, multi-writer synchronization, unit conversion และ semantic fact authorization ต้องมีสัญญาเพิ่ม.

Pragmatics ยังไม่แยกคำหยาบเป็น slang, insult, affection หรือ expletive ได้ทุกบริบท. Bare taboo แสดง unresolved ส่วน literal observations ยังไม่สร้าง world fact. Vocative ใช้ delimiter ที่ตรวจได้ และ nested quotation จำกัดรูปเดิม. ไม่มี sarcasm, discourse thread inference หรือการแก้ pronoun target อัตโนมัติ. แหล่งความรู้ภายนอกและ Protocol 2/3 คง schema. ไม่มีการเข้าถึง sealed held-out หรือ Private Feedback.

## Performance and closing gates

`python3 -B -m scripts.experiments.pilot_pragmatic_benchmark r20` และ `r21` Exit 0. CPython 3.14.8/macOS arm64, matched snapshot workloads, 50 sweeps. Cold 687.15 → 673.63 ms; peak RSS 100.96 → 101.61 MB หนึ่งคู่รัน.

| Workload | p50 ms R20 → R21 | p95 ms R20 → R21 | Peak Python bytes | Max semantic candidates |
| --- | ---: | ---: | ---: | ---: |
| R16 16 | 0.336 → 0.343 | 0.593 → 0.604 | 99,792 → 99,792 | 2 → 2 |
| R20 10 | 0.267 → 0.275 | 0.409 → 0.412 | 38,369 → 38,416 | 1 → 1 |
| R21 10 | 0.231 → 0.230 | 0.549 → 0.544 | 70,099 → 70,410 | 0 → 2 |

`python3 -B -m scripts.experiments.pilot_pragmatic_benchmark memory` Exit 0. Retained Python allocations หลังเติม 1/32/128 facts เท่ากับ 1,385 / 11,870 / 39,602 B; peak 2,121 / 14,124 / 45,602 B. Prepare+commit p95 0.0074 / 0.0169 / 0.0449 ms. Process peak RSS 37.09 MB ของการรัน prototype benchmark. Count เกิน configuration คืน CAPACITY_LIMIT; reset คืน empty generation. ตัวเลขมาจาก microbenchmarks บน machine นี้.

- Pilot **107/107** ใน 3.102 s, Regression without Git **429/429** ใน 3.822 s, Live **4/4** ใน 0.776 s, `pip check` Exit 0. Full Suite inventory **441 methods**, 12 รอ Owner. ผล Owner Full Suite ล่าสุดยัง FAILED R16 9 failures/2 errors. Source Integrity Gate และ assertions เดิม
- Protected artifacts **6/6** ตรง pinned hashes. Inventory ก่อนเริ่ม 229 พาธ คงเดิม 218. Production import blocker และ BOT_IDENTITY smoke ผ่าน. Pilot workload concurrency **40/40** ตรง serial; ตรวจว่า import Prototype ไม่เกิดใน normal path. Synthetic aggregate-only Protocol 2/3 MATCH 1/1 และไม่คืนข้อความ. Feedback schemas **3/3** ผ่าน Ajv 8.20.0 (4 valid/9 invalid, legacy v2 strictTypes warning)
- Pipe CLI `/debug` แสดง ANSWER_IDENTITY และ PERSON_MARKER; `/json` ส่ง VOCATIVE และ scoped evidence พร้อมบริบทว่างต่อข้อความ. Documentation Consistency ผ่าน (5 Markdown, 349 links/anchors, 4 Python examples, 7 Bash snippets). Mermaid 10.9.3 parse **11/11** และ Architecture Diagram Review เทียบ real paths, isolated prototype และ proposal. Linux, Windows, Clean Clone, GitHub rendering, Remote CI, Merge และ independent evaluation ยังไม่มีผล
- เพิ่ม Pilot modules 2 (`pragmatics.py`, `structured_memory.py`), resource 1, tests 2, docs 2, benchmark 1, local fixture 1 และรายงานนี้ รวม **10 ไฟล์**. Pilot สะสม **30 modules / 22 resources**. แก้ Pilot เดิม 9 ไฟล์และ README/DESIGN. [ไฟล์สะสมจาก R20](thai-pilot-r20.md#verification-และไฟล์สะสม)
