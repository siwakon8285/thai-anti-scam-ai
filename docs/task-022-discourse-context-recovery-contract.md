# TASK-022 — Discourse Context Recovery & Session Memory Consolidation

**Proposed · Independent Review: Conditional Approval · Implementation Authorization: Not Granted · TASK-022 OPEN**\
Experimental Thai Pilot Track B · Python Reference

## 1. Change Summary

ฉบับนี้ปรับสัญญาที่ส่งในรายงานก่อนหน้าตามข้อของ Independent Review โดยแยกจุดตัดสิน Retry, Contextual Interpretation, Semantic Authorization และ Publication Authorization กำหนดหลักฐานสำหรับ zero subject และ discourse link แยกจาก causal claim เพิ่มสัญญา Resource Transfer และปรับ oracle ของ A/B/C ให้ทดสอบ claim และความกำกวมได้ทีละชั้น การอนุมัติแบบมีเงื่อนไขยังไม่ให้สิทธิ์ตรึงสัญญาหรือเริ่ม Implementation

Final Independent Review Amendment ระบุเกณฑ์ Retry แยกจาก Planner `ABSTAIN` แยกสถานะของขอบคำจากหลักฐานรูปคำและ sense ระบุ identity ของแต่ละ Analysis invocation และ Budget profile ให้ตรวจซ้ำได้ และเปิดสองทางอ่านของ «เป็นฝูง» ใน B จนกว่าจะมีหลักฐานตัดสิน

Final Contract Consistency Amendment ทวนค่าที่ Analyzer ส่งจริงและจำกัด retry ไว้ที่ published `EXPERIENCE_CAUSE/CAUSE` ระบุ cue และคู่ควบคุมให้ตรวจซ้ำได้ ปรับ oracle C ให้แยก event unit ออกจาก actuality และกำหนดหลักฐานที่ใช้ยืนยันว่า first pass กับ retry ใช้ Snapshot เดียวกัน

Final Review Micro-Amendment กำหนดการเลือก Pending เมื่อมีหลายคำถามในข้อ 4 และการใช้ Semantic Type / Relation จาก Resource ในข้อ 5 พร้อมผลคาดหวังของทั้งสองกลุ่มในข้อ 6

Final Multiple-Pending & C-Cue Consistency Amendment แยก Schema ปัจจุบันออกจากข้อเสนอขยาย DialogueSnapshot ในข้อ 4 และแยกหลักฐานเริ่มค้นของ C ออกจากการเลือก Clause Relation ในข้อ 5–6 สถานะยังเป็น Conditional Approval และยังไม่ได้รับอนุญาตให้ Implement

## 2. Root Cause Mapping

| ข้อค้นพบจาก Runtime ปัจจุบัน | ผลต่อสัญญา |
| --- | --- |
| `experimental_context.step` เรียกสาขา `EXPERIENCE_CAUSE` หลังได้ `SUPPORTED` และ retry เดิมส่งตัวเลือกการวิเคราะห์ไม่ครบเท่า first pass | การเปิด retry ต้องพิจารณา relevance และคง policy ที่เทียบได้ โดยรักษาลำดับสิทธิ์เส้นทาง Name, Memory และ continuity เดิม [`step`, L300–349, L366–390](../experiments/thai_pilot/experimental_context.py#L300) |
| Probe ก่อนหน้าพบว่า Candidate ของ «สอบมา» เปลี่ยน `SHARE` เป็น `ANSWER` เมื่อมี Cue ส่วน C ยังเป็น `UNSUPPORTED`, Grammar Readings `0` แม้เรียก Analyzer ด้วย Cue โดยคง first-pass policy | ต้องมี oracle ตรวจ routing และ oracle ตรวจ construction คนละชุด `_event` เข้าเงื่อนไข `ANSWER` หลังประกอบ event และตรวจ scope/actor/aspect แล้ว [`_event`, L370–418](../experiments/thai_pilot/grammar.py#L370) |
| A/B/C มีขอบคำจาก Overlay แต่ไม่มี Grammar Reading ใน baseline ขอบ Resource เป็น `UNKNOWN / LEXICAL_ONLY` ส่วน role retry ของ Overlay ในขอบที่ตรวจใช้ reviewed ANIMAL anchor กับ `PREFER:THEME` | การมี boundary หรือ synset ไม่อนุญาตให้ถ่าย role ไปยัง Actor, Path, Manner หรือกริยาของ A/B/C [`resource_boundaries`, L168–212](../experiments/thai_pilot/lexicon.py#L168) · [`_analyze`, L780–880](../experiments/thai_pilot/__init__.py#L780) · [`infer_edges`, L211–235](../experiments/thai_pilot/noun_inference.py#L211) |
| `ContextCue` ถือ predicate, role และ turn ID สาขา cause คืน bound plan/frames แต่คง `initial` เป็น Analysis ที่ Runner ใช้แสดง และไม่ได้สร้าง `Link` ของ cause branch | ต้องเก็บ provenance ของแผนที่เลือกและผลทั้งสอง invocation พร้อมแยก pending-question identity จากหลักฐาน Actor/เหตุการณ์ของผู้ใช้ [`ContextCue`, L47–55](../experiments/thai_pilot/model.py#L47) · [`context_from_turn`, L43–49](../experiments/thai_pilot/__init__.py#L43) · [`step`, L383–430](../experiments/thai_pilot/experimental_context.py#L383) |

## 3. Revised Semantic Contracts

### Zero subject และ antecedent

การสืบทอด Actor ต้องผ่านเงื่อนไขทั้งหมดต่อไปนี้

1. **Ownership.** Current Turn, Pending ที่เผยแพร่ และ antecedent ต้องเป็นของ live Session instance และ generation เดียวกัน ตรวจด้วย state binding และ Turn provenance ค่า `speaker` ใน Store, ผู้ส่งข้อความ และ semantic Actor เป็นข้อมูลคนละชนิด
2. **Construction licensing.** Current clause ต้องมี predicate ที่ยืนยันได้และมีช่อง Actor ที่ construction อนุญาตให้ละไว้ ใช้หลักเดียวกันเมื่อเชื่อมสอง clause ภายใน Turn โดยตรวจหลักฐานการร่วมประธานของ construction นั้น
3. **Role compatibility.** Antecedent ต้องระบุ entity identity และบทบาทที่นำมาผูกได้ พร้อมหลักฐานแหล่งต้นทาง การเป็นหัวข้อ ผู้ถูกกล่าวถึง เจ้าของสิ่งของ หรือผู้มีความรู้สึก ยังไม่ให้สิทธิ์เป็น Actor ของทุกเหตุการณ์
4. **Explicit override.** Actor explicit ที่ผ่านการตรวจใน clause ปัจจุบันมีสิทธิ์ก่อน Actor ที่เสนอจากบริบท หากคนละคนให้ยกเลิกการสืบทอดใน clause นั้น Event ของบุคคลที่สามยังอาจเป็นคำตอบได้เมื่อมี evidence ของ discourse link แยกต่างหาก
5. **Ambiguity.** ถ้าตัวอ้างที่เข้าเงื่อนไขมากกว่าหนึ่งรายและยังแยกไม่ได้ ให้คง Actor เป็น Unknown หรือถามระบุ Switching, denial และ actor conflict ยกเลิกเฉพาะ link ที่พึ่งสมมติฐานนั้น ลำดับการค้นหรือความใหม่เพียงอย่างเดียวไม่ตัดสิน Actor
6. **Scope.** คง Actor แยกตาม clause และรักษา scope ของ Negation, Modality, การรายงานและสมมติฐาน สิ่งที่ถูกปฏิเสธหรือเพียงตั้งใจยังไม่มีสิทธิ์ยืนยันว่าเกิดแล้ว และข้อมูล explicit ในส่วนที่ quoted ไม่มีสิทธิ์ข้ามออกมาผูก Actor ของผู้พูด

จุดอ้างอิงซอร์สคือ [`_front` และ `_event`, L77–91 และ L370–418](../experiments/thai_pilot/grammar.py#L77) · [`_check_session`, L87–94](../experiments/thai_pilot/experimental_context.py#L87) · [`_check_key` และ `project_context`, L172–191](../thai_ai/conversation.py#L172)

### ANSWER และ ELABORATION เทียบกับเหตุและผลของเหตุการณ์

ข้อสรุปว่า Turn ตอบหรือเล่าต่ออาศัย published question identity, antecedent source, relevance และขอบของส่วนที่ตอบ เก็บเป็น **Discourse Link** ส่วน **Semantic Claims** ของแต่ละเหตุการณ์ต้องมี predicate, roles, scope, polarity และ modality จากหลักฐานของเหตุการณ์นั้น การเพิ่ม causal relation ต้องมี construction และ scope ที่ยืนยันเหตุและผลทั้งสองฝั่งโดยเฉพาะ

หลัง «วันนี้เหนื่อยมากอะ» และคำถาม «อยากเล่าว่าเกิดอะไรขึ้นไหมครับ?» อาจผูก C เป็น `ANSWER` เมื่อมีหลักฐานว่าตอบช่องที่ถาม หรือเป็นการเล่าต่อเมื่อยืนยันได้เพียงความต่อเนื่อง ทั้งสองผลยังไม่อนุญาตให้ตอบว่ากลับบ้านจึงเหนื่อย กลับบ้านเพราะเหนื่อย หรือได้นอนแล้ว หากหลักฐานของ link ยังไม่พอ ให้ใช้การอ่าน standalone ที่ผ่านตรวจได้ [`_event`, การผูก Act และ antecedent, L384–415](../experiments/thai_pilot/grammar.py#L384) · [`Link` และ `resolve_choice`, L83–92 และ L124–139](../experiments/thai_pilot/continuity.py#L83)

### A/B/C semantic oracles ที่เสนอ

**Mandatory** คือ claims ที่ต้องตรวจได้ก่อนนับว่าการประกอบความหมายเป้าหมายสำเร็จ **Optional** ใช้ตอบได้เมื่อมีหลักฐานและ grant ครบ หากไม่มี ให้ละไว้ การตอบเฉพาะส่วนที่พิสูจน์ได้ยังเป็นผล Partial ตามสัญญาที่รองรับ

| กรณี | Mandatory claims | Optional claims | Competing interpretations ที่ต้องตรวจ | Unknown โดยปริยาย |
| --- | --- | --- | --- | --- |
| **A** «เมื่อกี้มีหมาวิ่งผ่านหน้าบ้าน» | Presentational/existential `มี` แนะนำ Actor `หมา` ของเหตุการณ์ `วิ่ง` คง `เมื่อกี้` เป็นเวลาอ้างอิงใกล้ก่อนพูด และ `ผ่านหน้าบ้าน` เป็นทางผ่านสัมพันธ์กับบ้าน | ผูกบ้านกับ antecedent ที่ระบุได้เมื่อข้อความหรือ discourse ให้ referent ที่เข้าเงื่อนไข | `มี` แบบครอบครองใน construction อื่น `ผ่าน` แบบ outcome หรือการเคลื่อนผ่าน ตรวจตำแหน่งและ role license ก่อนเลือก | เจ้าของบ้าน ตัวตนและจำนวนหมา จุดเริ่ม จุดหมาย พิกัดและทิศทางจริง |
| **B** «วิ่งมาเป็นฝูงเลย» | เหตุการณ์ `วิ่ง` และหลักฐานว่า `เป็นฝูง` เชื่อมความเป็นกลุ่มกับเหตุการณ์นั้น เมื่อการผูก role ยังกำกวม ให้คงเฉพาะส่วนร่วมที่ผ่านตรวจ คง claims หลักในคู่มีและไม่มี `เลย` เมื่อคำนี้ทำหน้าที่เสริมตาม construction | ผูกกลุ่มกับช่อง Actor หรือ Manner เมื่อมีหลักฐานตัดสินเพียงพอ การผูก identity ของ Actor หลัง A ต้องผ่าน zero-subject contract Deictic motion ของ `มา` และคำเน้นหรือความฉับพลันของ `เลย` ใช้ได้เมื่อ sense และ attachment ผ่านตรวจ | **Collective Actor / Group Entity** กลุ่มเป็นผู้วิ่งได้หากมีหลักฐานของช่อง Actor ส่วน **Group Manner / Motion Configuration** วลีบอกการจัดกลุ่มขณะวิ่งโดยปล่อย Actor ไว้ตามหลักฐาน เก็บทั้งสองทางเมื่อยังแยกไม่ได้ รวมทางอ่าน `มา` แบบ aspect หรือ motion และ `เลย` แบบ emphasis, immediacy หรือหน้าที่อื่นตาม construction | Actor และ identity ของกลุ่มใน standalone ชนิดและจำนวนสมาชิก จุดอ้างอิง ตำแหน่งและจุดหมายเฉพาะ |
| **C** «กลับบ้านมาก็อยากนอนเลย» | แยก **Event Unit** `กลับบ้าน` และ **Desire Unit** `อยากนอน` โดย `อยาก` ครอบ `นอน` ใน clause หลัง เก็บ `ก็` เป็นหลักฐานที่ใช้ตรวจ **Clause Relation** โดยไม่บังคับเลือกชนิดของ relation การระบุ event unit ยังไม่ยืนยันว่าเกิดจริง | ระบุ **Event Actuality**, เวลา หรือ relation ที่เจาะจงได้เมื่อ construction และหลักฐานแยกได้ ระบุ Actor ร่วม, emphasis/immediacy หรือ discourse link ได้ตามสิทธิ์ของหลักฐานแต่ละประเภท | เก็บทางอ่านเหตุการณ์เฉพาะครั้งตามลำดับเวลา ทางอ่านแบบเงื่อนไข และทางอ่านเชิงกิจวัตรที่มีหลักฐานรองรับ ตรวจ `มา` แบบ aspect หรือ motion, ขอบของ `ก็` และหน้าที่ของ `เลย` รักษา modality ในแต่ละ Candidate รวม scope ของเงื่อนไขหรือกิจวัตรที่อาจครอบทั้งสองหน่วย เมื่อยังตัดสินไม่ได้ ให้เก็บ Candidates และงด claims ที่ต่างกัน | การกลับบ้านเกิดจริงหรือเสร็จแล้วหรือไม่ ชนิด relation ที่ยังแข่งขันกัน ผู้กระทำที่ละไว้ เจ้าของบ้าน เวลาแน่นอน การนอนจริง และความเป็นเหตุเป็นผลกับความเหนื่อย |

ทดสอบ A แบบเริ่มเรื่องและแบบต่อจากหัวข้อเกี่ยวกับสถานที่ที่เข้ากันหรือขัดกัน B แบบ standalone และตาม A รวมกรณีที่มีหลาย Actor และ C แบบ standalone และหลัง Pending ที่เกี่ยวข้อง ไม่เกี่ยวข้อง หรือส่งไม่สำเร็จ รูปคำและ clauses ที่แข่งขันกันในตารางเป็น hypotheses ที่ต้องตรวจจากหลักฐาน แต่ละรูปยังต้องมี sense และ construction license ของตน [`project_lexicon.jsonl`, lexical classes](../experiments/thai_pilot/project_lexicon.jsonl#L65) · [`_situated_roles` และ `_event`, L149–186 และ L189–423](../experiments/thai_pilot/grammar.py#L149) · [`_sequence` และ conditional dispatch, L1399–1418 และ L1598–1650](../experiments/thai_pilot/grammar.py#L1399)

## 4. Revised Context Routing Contract

### การตัดสินใจสี่ขั้น

**Initial supported scope ที่เสนอ** คือ content turn ของ Track B ที่มาถึงเส้นทางเดิมสำหรับ Pending ที่เผยแพร่แล้ว โดยมี predicate `EXPERIENCE_CAUSE` และ role `CAUSE` เท่านั้น Pending รูปอื่นคงการจัดเส้นทางเดิมตามสัญญาของตน ขอบนี้ใช้ลำดับสิทธิ์ของ Name, Memory และ continuity ที่มีอยู่ก่อน [`_checked_reply` และ `_published_pending`, L97–115](../experiments/thai_pilot/experimental_context.py#L97) · [`step`, L321–390](../experiments/thai_pilot/experimental_context.py#L321)

**Implemented and integrated · เส้นทางปัจจุบันของ Track B** [`DialogueSnapshot`](../thai_ai/_conversation_context.py#L58) มี `pending` และ `pending_origin` อย่างละหนึ่งช่อง พร้อม `choices` ของคำถามเดียว [`project`](../thai_ai/_conversation_context.py#L95) ส่ง [`AnalysisContext.pending_question`](../thai_ai/_linguistic_types.py#L214) ได้ไม่เกินหนึ่งรายการเมื่อ `origin.index == index - 1` ทั้ง [`_published_pending`](../experiments/thai_pilot/experimental_context.py#L112) และ [`context_from_turn`](../experiments/thai_pilot/__init__.py#L43) อ่านจากช่องนี้ จึงยังเปรียบเทียบหลาย Pending ไม่ได้

เมื่อ [รับ content turn](../thai_ai/conversation.py#L352) ระบบเพิ่ม index และ [`reduce_user`](../thai_ai/_conversation_context.py#L188) สร้าง Snapshot ที่ไม่พา Pending เก่าต่อ ก่อนทราบผลส่ง [`_finalize`](../thai_ai/conversation.py#L363) เรียก [`publish`](../thai_ai/_conversation_context.py#L197) เมื่อผลเป็น `PUBLISHED` เพื่อบันทึกคำถามของ content turn พร้อม Origin หากส่ง content ไม่สำเร็จจะล้างช่องคำถาม การหายไปตามวงจรนี้จึงใช้เป็นหลักฐานการแทนที่ไม่ได้ [Reset และ Close](../thai_ai/conversation.py#L412) เริ่ม DialogueSnapshot ว่าง โดย Reset เปลี่ยน generation และ Close ปิด state พร้อมล้าง ticket [Track B Session](../experiments/thai_pilot/experimental_context.py#L76) ผูกสถานะกับ Conversation และขอบเขตของ Session

**Proposed Contract Change · ยังไม่ได้ Implement** ขยาย `DialogueSnapshot` เดิมด้วย bounded collection สำหรับคำถามในขอบข้างต้นเท่านั้น เก็บใน dialogue state โดยคง Session Semantic Memory, Store และนโยบายความจุของ Facts เดิม ไม่สร้าง Memory Engine ใหม่

| ข้อมูลขั้นต่ำต่อรายการ | หลักฐานที่ต้องตรวจ |
| --- | --- |
| Session Instance และ Generation | binding ของ live instance และ generation ต้องตรงทั้งตอนรับเข้าและตอนอ่าน |
| Question ID และ Source Turn | ID ของคำถามใน reply พร้อม Turn ID, content index และ Origin `PUBLISHED_ASSISTANT` |
| Predicate / Role และ Target Descriptor | ตรวจ predicate, role, target ID, ชนิดและ Origin ของเป้าหมายกับคำถามต้นทาง เก็บ choices แยกตามคำถามเมื่อมี |
| Publication Receipt | อ้าง ticket ของ reply และผล `PUBLISHED` ที่ตรวจตรงกับ state และ Source Turn แล้ว |
| Status | `ACTIVE` หรือ `SUPERSEDED` โดยรายการที่ถูกแทนต้องอ้างคำถามใหม่และหลักฐานการแทนที่ |

**Lifecycle ที่เสนอ**

1. ส่งต่อรายการที่ยังอยู่ในอายุผ่านการรับ content turn เปิดใช้คำถามใหม่หลังเขียนครบ flush สำเร็จ และ [รับ receipt ตรง ticket](../thai_ai/conversation.py#L376) เท่านั้น ผลไม่ยืนยันหรือ receipt เก่าไม่เพิ่มรายการและไม่แทนที่รายการเดิม
2. ให้คำถามอิสระอยู่ร่วมกันได้ เปลี่ยนรายการเดิมเป็น `SUPERSEDED` พร้อมการเปิดใช้คำถามใหม่เฉพาะเมื่อมีหลักฐานการถามแทนหรือแก้คำถามที่ชี้ Question ID, Source Turn และ Target เดิมโดยตรงใน Session เดียวกัน ความใหม่หรือ role เดียวกันไม่พอ
3. กำหนดอายุเป็นจำนวน content turns ถัดไปที่แน่นอนและจำกัด ให้รองรับอย่างน้อยสอง Turn เพื่อให้ P1 และ P2 อยู่ร่วมกันได้ เมื่อพ้นอายุให้ตัดออกพร้อมเหตุหมดอายุ แยกจากการแทนที่ กำหนดเพดานจำนวนรายการอย่างน้อยสองรายการและตรึงทั้งสองค่าก่อนทดสอบ โดยไม่เปลี่ยน Budget ของ Analyzer
4. เมื่อเต็ม ให้คืนพื้นที่จากรายการหมดอายุหรือถูกแทนที่พร้อมระบุเหตุ หากยังเต็มด้วย Active ให้ปฏิเสธการเพิ่มคำถามอิสระก่อนส่งและรายงานเหตุความจุเต็ม ห้ามทิ้ง Active โดยเงียบหรือส่งคำถามที่ติดตามไม่ได้
5. ส่งทุกรายการที่ Active ในขอบให้ขั้น A ตรวจจาก Snapshot เดียวกันก่อนลดเหลือ Context Target เดียว ห้ามใช้ `pending_question` เดี่ยวคัดล่วงหน้า ถ้ายังแข่งขันกันให้คงความกำกวมตาม Multiple Pending Resolution ด้านล่าง ห้ามเรียก Analyzer แยกต่อคำถาม
6. Reset ล้าง collection และการอ้างอิงเดิมก่อนใช้งาน generation ใหม่ Close ล้าง collection และ ticket พร้อมปิดการใช้ state ห้ามรับ Link หรือ receipt เดิมกลับเข้ามาแม้ใช้ Session ID ซ้ำ

| ขั้น | หลักฐานขั้นต่ำและผลที่อนุญาต |
| --- | --- |
| **A. Retry Eligibility** | ตรวจ published `EXPERIENCE_CAUSE/CAUSE` ว่ายัง active ตาม Lifecycle ที่เสนอสำหรับ collection ตรวจ origin/question/target กับ live Session และตรวจ current cue ตามตารางด้านล่าง เมื่อพบ topic shift, explicit rejection หรือ scope ที่ปิดการผูก ให้ข้ามเส้นทางที่ขัดกับหลักฐาน |
| **B. Contextual Interpretation** | สร้าง hypotheses เฉพาะ slot/sense ที่ตรวจได้ เก็บคำอ่านอิสระและคู่แข่ง ตรวจ ownership และ provenance ของ role ที่เสนอ แล้วส่งผ่าน Grammar, Admission และ Arbitration ผลอาจเป็น no reading, rejected, competing, partial หรือ selected reading การเกิด Act ที่มี turn ID ตรงกันยังต้องตรวจ identity และ evidence ของ link |
| **C. Semantic Authorization** | ใช้ Semantic Sufficiency และกลไก grant เดิมอนุญาตเฉพาะ claims ที่มี construction และ evidence ครบในขอบค้นที่พึ่งพา ถ้าทางเลือกต่างกันในส่วนที่คำตอบจะยืนยัน ให้งด claim นั้นหรือใช้การถามเจาะจงตามขอบที่อนุญาต `CLARIFY_ONLY` ให้สิทธิ์ถามจาก evidence ที่ตรวจได้ ส่วน fallback ไม่มีสิทธิ์ยืนยันความหมาย |
| **D. Publication Authorization** | ตรวจ existing publication decision และ exact selected projection ของคำตอบ รวม dependency ที่มาจาก prior turn เมื่อใช้ จากนั้นผูก reply กับ Turn proposal และ ticket ตาม lifecycle เดิม `PUBLISHED` เกิดหลังเขียนครบและ flush สำเร็จ Receipt ยืนยันผลส่งข้อความ สิทธิ์ใช้ semantic claim ต้องผ่านขั้น C และการตรวจ projection ก่อนส่ง |

**Multiple Pending Resolution ในขั้น A** ตรวจ Published Active Pending ทุกตัวใน Initial Supported Scope ก่อนเลือก ห้ามหยุดที่ตัวแรกที่ผ่าน ตรวจแยกรายการดังนี้

1. **Session Ownership** ตรวจ state binding, live Session instance, generation และ Origin ตรงกับ Session ปัจจุบัน แม้ Session ID คล้ายหรือเหมือนกันก็ใช้แทน binding ไม่ได้
2. **Question Identity** ตรวจ question ID กับ Turn และคำถามที่เผยแพร่สำเร็จจริง ตัดคำถามที่หมดอายุหรือถูกแทนที่แล้ว
3. **Target** ตรวจว่าปลายทางที่อ้างตรงกับ descriptor ของคำถามนั้นทั้ง target, predicate และ role
4. **Relevance** ตรวจ cue ของ Current Turn กับช่องที่ถามเป็นรายเป้าหมาย รวม scope และข้อห้ามในขั้น A

เลือก Context Target ได้เมื่อยืนยันได้เพียงหนึ่งรายการที่ผ่านครบและไม่กำกวม ถ้าไม่มีให้ข้าม Contextual Retry ถ้ายังมีหลายเป้าหมายแข่งขันกัน ห้ามตัดสินจากลำดับหรือความใหม่เพียงอย่างเดียว ให้คง Competing Links เมื่อ Schema เดิมรองรับ มิฉะนั้นข้าม Contextual Retry ห้ามออก Semantic Grant จาก Link ที่ยังระบุ Target ไม่ได้ แม้เลือกได้แล้วก็ต้องผ่านขั้น B–D ตามเดิม

**Grounded cue สำหรับเริ่มค้น** ใช้ได้เมื่อเห็นหลักฐานตามแถวใดแถวหนึ่งบน path ของ Current Turn ที่ตรวจที่มาได้ ห้ามประกอบ cue ด้วยการหยิบ edges จากคนละ path ถ้า path ที่แข่งขันกันยังเปลี่ยน scope ให้เก็บเป็น hypotheses และงดใช้ cue ที่ scope ปิดการผูก

| ชนิด cue | Source Evidence และ Construction Constraint | ความสัมพันธ์กับ Pending Slot และ positive control |
| --- | --- | --- |
| **Prior activity ที่มีหัวกริยา** | ใช้ producer-issued `GROUNDED` verb/event head ที่มี sense ID และ prior/completed aspect จาก Snapshot เดียวกัน เก็บ path และ RAW/NFC spans อนุญาตกรอบกิจกรรมตรงที่ aspect อยู่กับหัวกริยาเดียวกัน ใช้ scope, เวลาและ Actor guards ของสาขา cause เดิม | เสนอเหตุการณ์ที่ผ่านมาให้ตรวจว่าเป็นส่วนที่ผู้พูดเล่าเพื่อตอบ `CAUSE` ได้ เคสเดิม «สอบมา» หลังคำถามที่เผยแพร่แล้วเป็น positive control ของ link |
| **ขอบ prior-event + clause ต่อด้วยความต้องการ** | ใช้ edges ที่ออกจาก Snapshot เดียวกันสำหรับ `ASPECT:PRIOR` ตามหลังช่วง event ที่ยังอ่านไม่ครบ, `CONSEQUENT` ที่ขอบ clause และ `MODAL:DESIRED` เปิดส่วนถัดมา เก็บ sense IDs `s.065`, `s.101`, `s.062` และ spans เป็นหลักฐานอ้างอิงของ C ใน path เดียวกัน ต้องมีช่วงเนื้อหาก่อน aspect และหลัง modal แม้หัวกริยายัง unresolved | เสนอให้ค้นว่า clause แรกเป็นส่วนของเรื่องที่ผู้ใช้กำลังตอบหรือเล่าต่อใต้ `CAUSE` ได้หรือไม่ C หลัง Pending นี้เป็น positive control สำหรับ **เริ่มค้น** และเป็น Negative Control สำหรับ Semantic Composition เมื่อ Grammar Reading ยังเป็นศูนย์ |

Sense IDs ทั้งสามในแถวที่สองเป็น **Provenance References** ของ Resource ปัจจุบันเท่านั้น ใช้เกณฑ์ Semantic Type / Relation ในข้อ 5 สำหรับตัดสิน cue

**Negative controls สำหรับ eligibility** ใช้ «สอบมา» แบบ standalone หรือหลัง Pending ประเภทอื่นหรือส่งไม่สำเร็จ ใช้ «พรุ่งนี้จะสอบ» เพื่อแยกอนาคตจาก prior activity และ «เขาสอบมา» ที่ไม่มีหลักฐานเชื่อม Actor บุคคลที่สามกับช่องที่ถาม ทดสอบ `มา` ที่มีหลักฐานเพียง sense แบบ motion, `อยากนอน` ที่ไม่มีกรอบ prior-event และ path ที่มีเพียง Word List/WordNet boundary ผลที่คาดคือไม่เริ่ม retry ตาม cue ทั้งสองแถว เว้นแต่มีหลักฐานอื่นที่ผ่านเกณฑ์ของสาขานี้

หลักฐานข้างต้นอนุญาตให้เริ่มค้นเท่านั้น Boundary หรือ synset ใช้จัดขอบค้นภายใต้ cue ที่ผ่านเกณฑ์ ส่วน claim ที่จะตอบต้องใช้ issued sense หรือ role witness ที่ผูกกับ Candidate จริงและผ่าน Admission, Selection และ Grant การมี question ID หรือ antecedent ยังไม่มีสิทธิ์ยืนยัน Actor, actuality หรือ causality [`project_lexicon.jsonl`, modal/aspect/consequent senses](../experiments/thai_pilot/project_lexicon.jsonl#L249) · [`_event`, L384–389](../experiments/thai_pilot/grammar.py#L384) · [R22 cause control](../tests/test_thai_pilot_r22.py#L86)

ใช้ฟิลด์ string เดิมตาม domain ของซอร์ส โดยคง Enum และรูปแบบสถานะเดิม

| Domain | Schema และค่าที่ตรวจจาก Runtime |
| --- | --- |
| **Analysis Verdict** | `Analysis.status: str` มีค่าที่ analyzer ส่งในเส้นทาง Pilot ได้แก่ `SUPPORTED`, `PARTIAL`, `AMBIGUOUS`, `UNSUPPORTED`, `ABSTAIN` กรณี `ABSTAIN` มาจาก `_analyze.incomplete` เมื่อการค้นที่จำเป็นหยุดด้วยข้อจำกัด เช่น input/lexical budget หรือ graph capacity โดยเก็บ diagnostics และระบุ `truncated=True` ผ่าน `_result` |
| **Planner Disposition** | `Plan.strategy: str` ระบุกลยุทธ์ตอบ `ABSTAIN` ใน field นี้หมายถึงงดตอบเชิงความหมาย โดยอาจส่งข้อความอธิบายข้อจำกัดได้ Planner ออกค่านี้ได้เมื่อ Analysis ยังเป็น `PARTIAL` แต่ projection หรือหลักฐานไม่พอให้ Grant |
| **Publication Status** | `PublicationResult.status: str` มี `PUBLISHED` เมื่อ ticket ผ่านและเขียนครบพร้อม flush สำเร็จ `PUBLICATION_UNCONFIRMED` เมื่อยืนยันการส่งไม่ได้ และ `STALE_RECEIPT` เมื่อ ticket หรือ receipt ใช้กับ state นี้ไม่ได้ ผลส่งสำเร็จรวมกรณีส่งข้อความแจ้งว่าระบบงดตอบ |

Planner `ABSTAIN` เพราะไม่มี Semantic Grant เพียงอย่างเดียวยังต้องประเมิน Retry Eligibility ตามขั้น A ตามปกติ เมื่อข้าม Retry ให้ใช้เหตุจาก Analysis Eligibility, Ownership, Scope, Invalid State หรือ Policy ของสาขานี้ใน trace เดิม [`Analysis` และ `Plan`](../experiments/thai_pilot/model.py#L269) · [`_result`, L189–207 และ `_analyze.incomplete`, L616–636](../experiments/thai_pilot/__init__.py#L616) · [Analyzer Arbitration, L978–1009](../experiments/thai_pilot/__init__.py#L978) · [`plan_resource_partial`, L630–646](../experiments/thai_pilot/planner.py#L630) · [`record_publication` และ `deliver_reply`, L376–409](../thai_ai/conversation.py#L376)

| First-pass verdict หรือ coverage | สิทธิ์ในสาขา Context ใหม่ |
| --- | --- |
| `SUPPORTED` | คงผลและเส้นทางเดิมเมื่อไม่มี relevance ถ้ามี eligible Pending ให้ตรวจ link หรือบทบาทที่ละไว้ได้ โดยรักษา claims ของ reading เดิมและทวน grant ของคำตอบที่เลือก |
| `PARTIAL` | Retry ได้เมื่อเข้าเกณฑ์ รักษา semantic core ที่ยืนยันแล้ว และเก็บ Unknown ที่ยังอาจเปลี่ยน role หรือ scope จนกว่าจะมีหลักฐานตัดสิน |
| `UNSUPPORTED` | Retry ได้เมื่อมี cue ขั้นต่ำตาม A แม้ไม่มี Frame กรณี C ให้ใช้ grounded clues ของ aspect และขอบ clause/desire ตาม construction hypothesis เพื่อวางขอบการค้น Candidate หากยังได้ Grammar Reading ศูนย์ ให้จบด้วยไม่มี contextual claim grant |
| Incomplete Search ในส่วนที่ claim หรือ relevance ต้องใช้ | หยุดการออก context grant สำหรับส่วนที่พึ่ง domain นั้น คงเหตุ cutoff และใช้ผล fallback ตาม policy เดิม การหมดงบของ optional domain ปล่อยให้เส้นทางเดิมที่มีหลักฐานครบและเป็นอิสระดำเนินได้ โดยไม่ให้ domain ที่ค้นไม่ครบใช้รับรอง claim ใหม่ |
| `Analysis.status=ABSTAIN` | งด contextual retry ตาม analysis eligibility policy ของสาขานี้ และบันทึกเหตุที่ทำให้ Analysis งดสรุป ถ้า retry ที่เริ่มได้คืน verdict นี้ ให้ปิดเส้นทาง context และใช้เฉพาะแผนเดิมที่ยังมี authorization อิสระ |
| `Plan.strategy=ABSTAIN` จากการไม่มี Semantic Grant | ประเมิน eligibility จาก `Analysis.status`, search coverage, ownership, scope, state และ policy ข้างต้น หากผ่านให้ retry ได้ ผลการเรียก retry ยังไม่มีผลต่อ grant |

[`step`, L321–390](../experiments/thai_pilot/experimental_context.py#L321) · [`project` และ `publish`, L95–107 และ L197–211](../thai_ai/_conversation_context.py#L95) · [`SourceSelection`, L484–522](../experiments/thai_pilot/source_binding.py#L484) · [`plan_resource_partial`, L630–646](../experiments/thai_pilot/planner.py#L630) · [Stage 2 optional-domain policy](../reports/TASK_022_R2B_STAGE2_SEMANTIC_TRANSFER.md#contract-และ-source-compatibility)

### Retry integrity และ provenance

- **คู่เปรียบเทียบที่ควบคุมได้** ใช้ RAW input, RAW/NFC mapping, `TurnKey`, live Session snapshot และ exact Knowledge Snapshot เดียวกับ unbound Analysis ที่ใช้เทียบ คง Track B graph/foundation/composition policy, lexical evidence preservation และการตั้ง Planner ที่เกี่ยวกับการเลือก ตัวแปรที่เพิ่มคือ validated Context Constraint หลักฐานยืนยัน Snapshot และขอบของ overlay กำหนดด้านล่าง
- **Budget และจุดจบ** หนึ่ง contextual retry สูงสุดต่อ `TurnKey` หลัง first-pass pipeline จบ ใช้ effective Budget profile เดียวกันในคู่เทียบ และบันทึก limits, consumption, frontier และ optional-domain cutoffs ของแต่ละ invocation ขอบเพิ่มคือหนึ่ง Analyzer invocation แบบ bounded ห้าม retry เรียก retry, ขอ Pending ใหม่เพื่อวนกลับใน Turn เดียว, หรือเพิ่มรอบ resource completion ภายในสาขา retry
- **Origin และการเลือก** `AnalysisOrigin` ปัจจุบันมี `view` และ `turn` ใช้ object identity (`eq=False`) และ `begin_analysis` สร้าง Origin ใหม่ทุก invocation พร้อมผูก Snapshot ใน registry เดิม First pass และ retry จึงมี Origin คนละตัวแม้ใช้ `TurnKey` และ Knowledge Snapshot เดียวกัน ให้ trace อ้าง Origin ที่ออก Candidate จริง พร้อม View, lexical path และผล Admission เมื่อมี ผลที่เลือกต้องเป็น projection ที่ producer เดียวมีสิทธิ์ครบ ส่วนบทบาทที่สืบทอดต้องมีหลักฐานก่อนหน้าที่ตรวจแยกได้ [`AnalysisOrigin` และ `CandidateOwner`, L23–37](../experiments/thai_pilot/source_binding.py#L23) · [`_bind_origin` และ `begin_analysis`, L90–111](../experiments/thai_pilot/source_binding.py#L90)

หาก trace เดิมต้องเพิ่มข้อมูล ให้ใช้เฉพาะ metadata ต่อไปนี้บน provenance เดิม ค่าที่มีอยู่แล้วใน record เดิมให้ใช้ซ้ำ

| ฟิลด์ | ความหมาย |
| --- | --- |
| `analysis_invocation_id` | metadata ที่เสนอสำหรับ trace โดยจัดเลขลำดับใหม่เมื่อ `begin_analysis` สร้าง `AnalysisOrigin` แต่ละตัวในขอบการรันเดียวกัน ผูกหนึ่งต่อหนึ่งกับ Origin จริง Candidate จาก Origin เดียวกันใช้เลขเดิม First pass และ retry ใช้คนละเลขแม้ input, turn และ snapshot ตรงกัน ค่านี้ใช้ตรวจย้อนกลับใน trace และไม่มีสิทธิ์แทน Origin จริง |
| `retry_attempt_id` | ว่างสำหรับ first pass และมีค่าเดียวสำหรับ contextual retry ที่เริ่มจริงใน Turn นั้น |
| `context_constraint_id` | อ้างข้อจำกัดบริบทที่ตรวจแล้วใน retry และว่างสำหรับ unbound first pass |
| `snapshot_digest` | ใช้ `KnowledgeBase.digest` จาก Snapshot ที่ผูกอยู่กับ Origin จริง `_build_snapshot` คำนวณ SHA-256 จาก UTF-8 ของบรรทัดที่ `part.iter_jsonl()` ส่งออกตามลำดับของ resources ที่ compile ใช้ค่าเดียวกับ `SearchDomain.snapshot_digest` เมื่อมี |
| `budget_profile_id` | Digest ของ effective Budget profile ครบเก้าฟิลด์ ใช้ค่าเดียวกันเมื่อค่าทุกฟิลด์ตรงกัน ตามวิธีด้านล่าง |

**Snapshot equality และ Resource Overlay**

1. **Runtime pair.** ตรวจจาก registry ว่า `_Invocation.snapshot` ของ first pass และ retry อ้าง `KnowledgeBase` instance เดียวกันด้วย identity และผูกกับ `SnapshotAuthority` เดียวกัน ตรวจ candidate-to-origin จาก `CandidateOwner.origin` และ `issue_candidate` ซึ่งทวน exact View กับ Snapshot ของ lexical edges ทุกตัว การใช้ TurnKey เดียวกันหรือพิมพ์ชื่อ Resource ตรงกันยังไม่ยืนยัน equality
2. **Trace และ Before/After.** ประกบ `snapshot_digest` กับ `snapshot_fingerprint` เดิมของ Search Domain ซึ่งมาจาก `SnapshotAuthority.graph_fingerprint` ฝั่ง compiler คำนวณ fingerprint จาก effective entries, complements, places, class paths, relations และ project graph ที่ serialize แบบ canonical JSON ต้องตรวจทั้ง digest และ fingerprint พร้อม manifest ของ resource inputs, policy และ Budget profile ให้ตรงกันสำหรับคู่เทียบข้ามการรัน ใช้ค่า authority ที่ผูกจริงแม้ invocation ไม่มี Resource Search Domain ความตรงกันของ fingerprints ใช้เทียบเนื้อหาและ policy ข้ามการรัน โดย ownership ของ Candidate ยังตรวจตาม identity ในแต่ละ invocation
3. **Overlay ที่ compile เพิ่ม.** `continuity._overlay` ต่อ `continuity.jsonl` ท้าย `knowledge.resources` แล้ว compile และ attach project graph ใหม่ ลำดับ Resource ที่เพิ่มจึงอยู่ใน digest ของ Snapshot ใหม่ เก็บผลของ base และ compiled overlay เป็นคนละ controlled comparison ถ้าจะเทียบ Context ให้จับคู่ unbound กับ bound ที่ใช้ exact Snapshot เดียวกันภายในกลุ่มนั้น
4. **Overlay ในการค้น.** `resource_boundaries` และ `incorporate_boundaries` เพิ่ม lexical edges ใน invocation โดยไม่ compile KnowledgeBase ใหม่ Word List, Thai WordNet และ noun graph จึงบันทึกผ่าน manifest ของ Search Domain ที่มี source ID, revision/version และ index digest ตรวจว่าคู่เทียบเปิดใช้แหล่งเดียวกันด้วย policy เดียวกัน หาก compiled Snapshot หรือ resource inputs ต่างกัน ให้ทำเป็นคนละ controlled comparison และระบุสิ่งที่ต่างก่อนอ่านผล

[`_Invocation`, `begin_analysis` และ `issue_candidate`](../experiments/thai_pilot/source_binding.py#L65) · [`_finalize_snapshot` และ `_build_snapshot`, L503–536](../experiments/thai_pilot/knowledge.py#L503) · [`_overlay`, L19–27](../experiments/thai_pilot/continuity.py#L19) · [`_resource_manifest` และ Search Domain, L587–590 และ L790–813](../experiments/thai_pilot/__init__.py#L790)

**Budget profile ที่ตรวจซ้ำได้** ใช้ค่า effective ทั้งเก้าฟิลด์จาก `Budget` โปรไฟล์เดิมบน Python Reference มีค่าดังนี้

| ขอบ | ฟิลด์และค่าเดิม |
| --- | --- |
| Input และ lexical search | `max_chars=2048`, `max_edges=8192`, `max_paths=128`, `max_vocabulary_steps=4096` |
| Graph และ semantic search | `max_graph_steps=4096`, `max_semantic_steps=4096` |
| Composition | `max_composition_steps=256` |
| Reattachment | `max_reattach=128` |
| Spelling recovery | `max_spelling_steps=4096` |

คำนวณ `budget_profile_id` เป็น SHA-256 ของ JSON object ทั้งเก้าฟิลด์ เข้ารหัส UTF-8 เรียง key ตามชื่อ ใช้ค่าจำนวนเต็ม และไม่มีช่องว่างรอบตัวคั่น ผล First pass/Retry และ Before/After ที่อ้างว่าใช้ budget เดียวกันต้องแสดง ID ตรงกัน และให้ตรวจค่าจริงจาก profile ประกอบด้วย Budget เดิมคงค่าตามตาราง การเปลี่ยนค่าต้องมีหลักฐาน เหตุผล และรายงานผลเทียบแยกจากผลของ Context Routing

Digest อ้างอิงจากค่า default ในซอร์สปัจจุบันคือ `87861d89bb4e75dad1ba40dc55c765bd2035b7ef16ef5a018ee1ae0694dad81f`

[`Budget`, L27–44](../experiments/thai_pilot/model.py#L27) · [`_analyze_request`, L364–422](../experiments/thai_pilot/__init__.py#L364) · [`complete_reading`, L60–73](../experiments/thai_pilot/continuity.py#L60) · [`AnalysisOrigin` และ `CandidateOwner`, L23–37](../experiments/thai_pilot/source_binding.py#L23)

| สิ่งที่ต้องทวน | Schema/Trace ปัจจุบัน | การขยาย Contract ขั้นต่ำที่เสนอ |
| --- | --- | --- |
| **Current evidence และ Selected Claims** | Frame Evidence กับ owner/origin ใน `PublicationGrant` ตรวจ exact projection ได้ `SemanticAuthorization` ถือ claim names หรือ question span ส่วน Runner แสดง selected lexical proof และ semantic authorization ใน branch ของ Search Domain | คง grant และ dependency checks เดิม ให้ trace ของ contextual route อ้าง invocation, owner, selected projection และ claim dependencies ของแผนที่เลือกจริง แม้ไม่มี Resource Domain |
| **Prior evidence, Question ID, Antecedent Source** | `Link` ถือ spans, rules, source turn และ question ID ใน routes ที่สร้าง Link อยู่แล้ว `EXPERIENCE_CAUSE` ส่ง Cue ที่ไม่มี evidence payload และไม่มี Link ประเภทนี้โดยตรง | ให้ cause link มี reference ไปยัง published question ID/target และ Origin ที่ตรวจ Session, generation และ source ได้ เก็บ user-source evidence แยกจาก assistant-question provenance ใช้ bounded prior evidence ที่มีอยู่ หากจำเป็นต้องขยาย ให้เก็บเพียง projection ที่จำเป็นต่อ Pending ใน dialogue/discourse state ตามอายุของ collection ที่เสนอในข้อ 4 สำหรับขอบนี้ |
| **Role Ownership และสองผลวิเคราะห์** | Candidate Owner ผูกการอ่านกับ Analysis เดียว Runner ปัจจุบันคืน `initial` พร้อม `resolved_frames` และแผนที่อาจมาจาก `bound` | ให้ selected claim ที่รับ role จากบริบทชี้ช่องบทบาทใน current Frame และ evidence ของ antecedent ที่ตรวจแล้ว พร้อมแสดง first-pass และ retry เป็นคนละ record การขาด prior proof ปิดเฉพาะ claim ที่พึ่ง role นั้น |

ส่วนขยายนี้อยู่ที่ handoff และการแสดงผลของกลไก Admission, Selection, Grant, Link และ Ticket เดิม ไม่เพิ่ม Authorization Engine หรือเก็บ transcript เพิ่ม [`PublicationGrant` และ `PublicationDecision`, L71–84](../experiments/thai_pilot/admission.py#L71) · [`SemanticAuthorization` และ `Plan`, L262–283](../experiments/thai_pilot/model.py#L262) · [`_plan_with_frame_grants`, L586–627](../experiments/thai_pilot/planner.py#L586) · [Runner `_pilot_result` และ `_submit_with_delivery`, L94–160 และ L291–317](../scripts/experiments/owner_human_evaluation_r2.py#L94)

## 5. Resource Transfer Contract

| ขั้น | Resource หรือกลไกที่มีอำนาจ และ Provenance ที่ต้องเก็บ |
| --- | --- |
| **Lexical Form Evidence** | PyThaiNLP Word List membership หรือ Thai WordNet entry ยืนยันว่ารูปที่ตรวจพบอยู่ใน resource เก็บ manifest/revision/digest, RAW/NFC span และ producer stage พร้อมรายการ synset hypotheses เมื่อมี |
| **Candidate Boundary** | ใช้การพบรูปใน Word List หรือ WordNet เสนอขอบบน TextView ได้ แต่ membership หรือ entry เพียงอย่างเดียวยังไม่มีสิทธิ์ยืนยันขอบ เก็บทางแบ่งที่แข่งขันกันพร้อมที่มาไว้จนผ่าน Arbitration |
| **Resolved Boundary** | ยืนยันขอบเฉพาะส่วนที่มีหลักฐานใน path ที่ Grammar ตรวจ, Candidate Admission รับ และ Arbitration เลือกได้ หากทางที่ยังมีสิทธิ์ต่างกัน ให้คงความกำกวมในส่วนนั้น อาจรายงานเฉพาะขอบที่ทุกทางที่เกี่ยวข้องยืนยันตรงกันเมื่อขอบค้นที่จำเป็นครบ |
| **Lexical Sense** | ใช้ form → sense ของ Project Snapshot ที่ compiled จาก resource ที่ตรวจแล้ว เช่น project lexical resources และ `everyday.jsonl` หรือ exact Thai WordNet sense ที่ตรวจซ้ำและผ่านกระบวนการ Graph witness โดยอาศัยหลักฐานที่เป็นอิสระจาก boundary เก็บ exact entry/sense ID, source, transform และ Snapshot identity ผล exact ที่มีหลาย sense ต้องเก็บและตรวจทางเลือก |
| **Semantic Type** | ใช้ project concept/class paths หรือ exact WordNet sense ที่ผ่าน reviewed anchors และ typed graph path ตามกรณี เก็บ class path หรือ anchor/relation path การมี noun class เช่น ANIMAL ให้ข้อมูลชนิด entity ในขอบ proof ที่ถืออยู่ |
| **Role Compatibility** | ใช้ predicate/slot/scope license, typed restrictions, complements หรือ places ที่ Snapshot อนุญาต สำหรับ Graph proof ตรวจ head span, role และ predicate ที่ witness ระบุ ประเภท noun เดียวกันจึงยังต้องได้รับสิทธิ์ใหม่เมื่อข้ามจาก preference THEME ไปยัง event Actor หรือ role อื่น |
| **Grammar Construction** | ใช้ shared evaluator ประกอบ lexical path ที่ออกจริงกับ cue, clause boundaries, scope และ candidate roles เก็บ construction ID, exact producer edges และหลักฐานแต่ละส่วน รวม alternative readings ที่เปลี่ยน claim |
| **Candidate Admission** | ใช้ `admit_candidate` ตรวจ owner, coverage, lexical/graph authority, construction และ temporal proof บน Analysis Origin เดียวกัน เก็บเหตุ reject และความครบของ domain การพบทางอ่านยังไม่ให้สิทธิ์เลือก |
| **Semantic Frame** | ส่งเฉพาะ projection ที่ผ่าน selection ต่อให้ Sufficiency และ Planner พร้อม claim-to-evidence linkage บทบาทที่ไม่มี semantic license คง Unknown และไม่ถูกเติมจากชื่อขอบคำหรือจากความต้องการของ Planner |

ตรวจ sense และ construction บน Candidate Boundary ที่แข่งขันกันตั้งแต่ระหว่างค้น การยืนยัน Resolved Boundary เป็นผลหลัง Arbitration ในขอบที่ตรวจครบ

**Context Cue** ใช้ Semantic Type / Relation ที่ตรวจจาก Resource และผูกกับหลักฐานของ path ตามข้อ 4 สำหรับ C ตรวจลำดับ `ASPECT:PRIOR` → `CONSEQUENT` → `MODAL:DESIRED` ตามตำแหน่งและ scope ใน construction เดิม เก็บ Sense ID จริงของแต่ละ Snapshot เพื่อย้อนตรวจ ห้ามใช้ค่า ID เป็น trigger หรือเขียนกฎ Python ราย Sense ID หรือรายคำ Cue ให้สิทธิ์เสนอการค้นในขั้น A เท่านั้น ห้ามใช้ยืนยัน Semantic Claim โดยอัตโนมัติ

**ขอบเริ่มต้นของ C** รับเฉพาะ path ที่มีช่วงเนื้อหาและตำแหน่งครบตามแถวที่สองในข้อ 4 [Resource](../experiments/thai_pilot/project_lexicon.jsonl#L108) ระบุ kind `CONSEQUENT` และ [sense](../experiments/thai_pilot/project_lexicon.jsonl#L288) ระบุ concept `CONDITION` ที่ระดับศัพท์ ใน cue นี้ `CONSEQUENT` เป็น **Candidate Structural / Relation Evidence สำหรับ Retry Eligibility เท่านั้น** ไม่มีสิทธิ์ออก Semantic Grant หรือยืนยันว่า Clause Relation เป็น CONDITION ต้องเก็บ Temporal, Conditional และ Habitual ที่ยังแข่งขันกันตาม Oracle C จนมีหลักฐานอิสระตัดสิน

[Grammar สาขาเงื่อนไข](../experiments/thai_pilot/grammar.py#L1605) ตรวจ kind `CONDITION` ที่ต้น path แล้วจึงตรวจจุดแบ่งและการอ่านทั้งสอง clause ในขอบ hypothetical การพบ `CONSEQUENT` ลำพังจึงไม่พอ ขอบนี้ยังไม่ยืนยันการรองรับ construction อื่นหรือการเลือก relation ทั้งสามจาก Resource ปัจจุบัน ถ้าไม่มี typed path ครบ ห้ามเริ่ม retry ด้วย cue นี้

ห้าม promote boundary-only evidence เป็น Sense หรือ Role ห้ามสร้างกฎ Python รายคำหรือ exact-sentence matching การพิสูจน์ transfer ต้องมี **cross-construction** และ **cross-verb** แยก denominator กัน ใช้ Runtime, policy และ budget เดียวกันในการเปรียบเทียบ A/B ที่เปลี่ยนเฉพาะ Resource ในอนาคต ตรึงก่อนรันทดสอบว่าถอด license แล้ว claim ใดต้องหาย, เติมเพียง boundary แล้ว claim ใดต้องยัง Unknown และใส่ license ผิด role แล้วระบบต้องไม่ยืม proof ข้าม construction

[`resource_boundaries`, L168–222](../experiments/thai_pilot/lexicon.py#L168) · [Track B Snapshot compiler, L158–180](../experiments/thai_pilot/knowledge_r17.py#L158) · [Project class/role indexes, L429–472](../experiments/thai_pilot/knowledge.py#L429) · [`NounProof.licenses`, `reviewed_anchors` และ `infer_edges`, L39–50, L115–152 และ L211–288](../experiments/thai_pilot/noun_inference.py#L39) · [`record_construction_readings` และ `admit_candidate`, L223–272 และ L331–347](../experiments/thai_pilot/source_binding.py#L223)

## 6. Test Matrix

ทุก Turn ใน oracle ใหม่ต้องบันทึกผล **ตามลำดับและแยกฟิลด์** สำหรับ Context Retry Attempt, Context Re-analysis Result พร้อม Origin, Grammar Reading, Candidate Admission, Semantic Sufficiency, Semantic Grant, Planner Response และ Delivered Response พร้อมสถานะ publication ใช้ `NOT_ATTEMPTED` หรือเหตุที่ข้ามเมื่อขั้นนั้นไม่ได้ทำงาน คำว่า retry สำเร็จในสถิติการเรียกหมายถึง Analyzer คืนผล ส่วนสถิติแก้ความหมายใช้ผล Grammar/Admission/Grant และ claims ที่กำหนดไว้เท่านั้น

| กลุ่มที่ประเมินแยก | Controls | Expected Results |
| --- | --- | --- |
| **Context-only · eligibility และ termination** | Published relevant Pending กับ `SUPPORTED`, `PARTIAL` และ `UNSUPPORTED` ที่มี cue ขั้นต่ำ รวม `PARTIAL` ที่ Planner `ABSTAIN` เพราะไม่มี Grant เทียบกับ `Analysis.status=ABSTAIN`, boundary-only, irrelevant turn, topic shift, denial และ required-domain cutoff | เคส eligible มี attempt เดียวแม้ Planner งดตอบ Controls ไม่มี context grant และระบุเหตุข้ามจาก Analysis/policy หรือ guard ที่เกี่ยวข้อง Retry ที่จบด้วย cutoff หรือ Analysis `ABSTAIN` ไม่วนซ้ำ |
| **Context-only · invocation และ budget** | ใช้ input/TurnKey เดียวกันและตรวจ identity ของ Snapshot/Authority จริงในคู่ first pass กับ retry เทียบกับคู่ที่ใช้ compiled overlay คนละ Snapshot และคู่ที่ปรับค่า Budget หนึ่งฟิลด์ใน fixture | Invocation IDs แยกกันและ Candidate ชี้ Origin ของตน `retry_attempt_id` กับ `context_constraint_id` ผูกเฉพาะ retry ตรวจ digest, fingerprint, manifest และ Budget ID ของคู่ที่เทียบได้ Snapshot/overlay หรือ Budget ต่างกันต้องบันทึกเป็นคนละคู่เทียบ |
| **Context-only · identity และ actor** | Same Session กับ foreign instance ที่มี ID เหมือนกัน, reset, stale Pending, failed delivery และคำถามแทนที่ ใช้ explicit Actor คนเดิม/คนละคน, Actor สองรายที่เข้า role และหนึ่งรายที่เข้า role รวม negation และ modality contrast | ผูกได้เฉพาะ published origin ที่ยัง active Actor คนละคนคงจากข้อความปัจจุบัน เมื่อมีสอง antecedents ที่ยังแยกไม่ได้ให้คง Unknown/clarification ไม่ยืนยันจากลำดับค้น และไม่ส่ง polarity/modality ข้าม scope |
| **Context-only · C baseline control** | C กับ prior Cue โดยเทียบ input และ policy เดียวกัน ใช้ Runtime baseline หรือ seam ที่คืน Grammar Readings `0` เพื่อแยกจากงาน Grammar | อาจมี retry attempt และ re-analysis result โดย Reading และ Admission เป็นศูนย์ ไม่มี contextual claim grant และ **ไม่นับว่าแก้ Semantic Composition ของ C** |
| **Semantic Composition · A/B/C** | A/B/C standalone และ contextual ตาม oracle ในข้อ 3 เทียบ event structures อื่น, B มี/ไม่มี «เลย» และสองทางอ่านของ `เป็นฝูง`, C มี/ไม่มี published question เทียบ «เมื่อกี้กลับบ้านมา…», «ถ้ากลับบ้านก็…» และ «ทุกครั้งที่กลับบ้านก็…» รวม explicit Actor, zero subject, คนละ Actor, negation และ quoted scope | Mandatory claims ผ่านตาม construction Optional claims ต้องมี proof จึงใช้ตอบ B คง Actor เป็น Unknown ใน standalone C แยก event/desire units, actuality, relation และ scope คง Candidates เมื่อ temporal/conditional/habitual ยังตัดสินไม่ได้ และงด claim ว่ากลับบ้านจริง เป็นเหตุให้เหนื่อย หรือได้นอนแล้วหากหลักฐานไม่อนุญาต |
| **Resource Transfer · cross-construction** | Runtime เดียวกันเทียบ Resource baseline, เพิ่มเฉพาะ boundary, เพิ่ม reviewed sense/type พร้อม role license และถอดหรือสลับ license ใช้ lexical family เดียวกันข้าม construction ที่มี/ไม่มีสิทธิ์ และทดสอบรูปซ้อนที่เสนอ Candidate Boundary ได้มากกว่าหนึ่งทาง | Membership/entry เพิ่มได้เพียงขอบเสนอ เก็บ Competing Paths จนผ่าน Arbitration และรายงานขอบที่ยังไม่ resolved เมื่อหลักฐานไม่พอ Boundary-only ไม่ให้ sense หรือ role grant การถ่ายโอนสำเร็จเฉพาะ construction ที่มี role license และ producer proof ตรงกัน |
| **Resource Transfer · cross-verb** | ทดสอบอีกตระกูลกริยาที่ใช้ Event/Motion/Path หรือ Manner schema เดียวกัน เก็บกริยาที่ valency ต่างและ sense คู่แข่งเป็น negative controls | Claims ถ่ายโอนตาม type และ role compatibility ตรวจผลและ denominator แยกจาก cross-construction และจาก A/B/C replay |
| **Memory และ Publication regressions** | ใช้ Frozen Tests เดิมสำหรับ Write/Read, Correction, Capacity, Eviction, Close และ Isolation เพิ่มกรณี contextual-only ที่ Store มี Fact ก่อน Turn ครอบคลุม retry สำเร็จ กำกวม short write และ failed flush | ไม่มี Write Proposal จาก retry Store, revision และ Source คงเดิม และ explicit read ถัดไปคืนค่าเดิมตามหลักฐาน Pending ที่ส่งไม่สำเร็จไม่มีสิทธิ์ใช้ต่อ |

**Controlled Tests · Multiple Pending Resolution (Proposed)** ใช้ Current Turn ที่ผ่านเกณฑ์อื่นของขั้น A และมี cue เดียวกันทุกกรณี P1 และ P2 แทนคำถาม `EXPERIENCE_CAUSE/CAUSE` คนละ identity และ target ที่เผยแพร่สำเร็จ กรณีหลายรายการเป็นข้อมูลควบคุมระดับสัญญา ปัจจุบัน [`_published_pending`](../experiments/thai_pilot/experimental_context.py#L112) อ่าน `pending_question` เดียว

**Fixture ที่เสนอ · ยังไม่ได้รัน** ใช้ collection ในข้อ 4 จำลองอายุสอง content turns ถัดไปและความจุสองรายการ ตรวจที่ index 3 โดย P1 มาจาก index 1 และ P2 จาก index 2 ผูก receipt และ descriptor แยกกัน A ใส่ P1 เท่านั้น B/C ใส่ทั้งสองเป็น ACTIVE และสลับลำดับจัดเก็บ D ระบุหลักฐานว่า P2 แทน P1 และตรวจสถานะ SUPERSEDED ของ P1 ส่วน E ส่ง P1 จาก fixture ของอีก instance เข้าจุดตรวจ Ownership โดยไม่มี Pending ใน Session ปัจจุบัน ทั้งห้ากรณีเป็น Expected Results สำหรับสัญญาที่เสนอเท่านั้น

| กรณี | เงื่อนไข | Expected Results |
| --- | --- | --- |
| Pending A | P1 active และเกี่ยวข้องเพียงรายการเดียว | เลือก P1 และ retry หนึ่งครั้งโดยอ้าง question ID และ target ของ P1 |
| Pending B | P1 และ P2 active แต่เกี่ยวข้องเฉพาะ P1 ซึ่งเก่ากว่า | เลือก P1 และ retry หนึ่งครั้ง ผลเหมือนเดิมเมื่อสลับลำดับตรวจ |
| Pending C | P1 และ P2 active และเกี่ยวข้องทั้งคู่โดยยังแยกไม่ได้ | ไม่เลือกแม้สลับลำดับ คงทั้งสอง Link หากรองรับ มิฉะนั้น `NOT_ATTEMPTED` ไม่มี Grant จาก Link ทั้งสอง |
| Pending D | P2 แทนที่ P1 แล้ว ข้อความเกี่ยวข้องเฉพาะ P1 | ตัด P1 และไม่ผูกกับ P2 จึงไม่ retry และไม่มี Grant จากคำถามเดิม |
| Pending E | มีเพียง P1 ที่เกี่ยวข้องและ active ใน Session อื่นที่มี ID คล้ายกัน | ปฏิเสธด้วยเหตุ Ownership ไม่ retry และไม่ส่งต่อ Link, หลักฐานหรือ Grant ข้าม Session |

**Controlled Contrasts · Oracle C (Proposed)** ใช้ Pending A และตรึงช่วง «กลับบ้านมาก็อยากนอนเลย» พร้อม typed cue เดียวกันใน fixture เปลี่ยนเฉพาะกรอบที่ครอบช่วงนี้ ตรวจ Retry Eligibility แยกจาก Clause Relation โดยคง scope guards เดิม

| กรอบทดสอบ | Expected Results |
| --- | --- |
| ไม่มีส่วนขยาย | เมื่อยังแยกไม่ได้ให้คง Temporal, Conditional และ Habitual งด Grant ของ relation เฉพาะ |
| «เมื่อกี้» นำหน้า | คง Temporal เป็นทางเลือก ตรวจขอบเวลาของเหตุการณ์ ห้ามเลือก Conditional จาก cue |
| «ถ้า» นำหน้า | เลือก Conditional ได้เมื่อมีหลักฐานของเงื่อนไขและ scope ครบทั้งสอง clause คง hypothetical และงดยืนยันว่าเกิดขึ้นจริง |
| «ทุกครั้งที่» นำหน้า | คง Habitual เป็นทางเลือก ตรวจขอบของการเกิดซ้ำ ห้ามบังคับ Conditional หรือสรุปเป็นเหตุการณ์ครั้งเดียวจาก cue |

ถ้าทดสอบจากข้อความแล้ว Resource หรือ Grammar ไม่ให้หลักฐานครบ ให้บันทึกส่วนที่ขาดและงด claim นั้น แยกผลจาก fixture ที่กำหนดหลักฐานไว้ ห้ามนับการพบ cue เป็นการเลือก relation สำเร็จ

**Cross-resource Cue Transfer Test (Proposed)** ใช้ข้อความ C ในข้อ 3 กับ Pending A ตรึง Runtime, policy, Budget และเงื่อนไขอื่น เปลี่ยนเฉพาะ Resource ระหว่างชุด แต่ละชุดใช้ Snapshot เดียวกันภายในคู่ first pass/retry และควบคุมให้ไม่มี cue อื่น ใช้กรณี Grammar Reading ศูนย์เพื่อแยกผลการค้นจากการให้สิทธิ์ตอบ

| Resource | Expected Results |
| --- | --- |
| Resource ปัจจุบัน | ตรวจพบ cue ตามข้อ 4 และ retry หนึ่งครั้ง เก็บ ID ทั้งสามตามหลักฐานเดิม |
| Resource ที่คงหน้าที่ทางความหมายและ construction เดิม แต่เปลี่ยน Sense ID ทั้งสามพร้อม references ที่เกี่ยวข้อง | ตรวจพบ cue และ retry หนึ่งครั้งผ่านกลไกเดียวกัน เก็บ ID ใหม่ตาม Snapshot โดยไม่แก้ Python |
| Negative Control ที่เหลือเพียง Candidate Boundary หรือเพียง Lexical Membership ทดสอบแยกกัน | ทั้งสองกรณีไม่มี typed cue และไม่ retry |

ทุกชุดต้องไม่มี Semantic Grant จาก cue เมื่อไม่มี Reading รายงานผลการถ่ายโอน cue แยกจาก cross-construction และ cross-verb

ตัวอย่างคู่ควบคุมสำหรับตรึงก่อนรัน

- **Actor scope.** เทียบ «ฉันกลับบ้านมาก็อยากนอนเลย» กับ «เขากลับบ้านมา ฉันก็อยากนอนเลย» แบบหลังต้องเก็บผู้กลับบ้านกับผู้มีความต้องการแยกกัน สำหรับ follow-up «วิ่งมาเป็นฝูงเลย» หลังมีผู้กระทำชนิดเข้ากันได้สองราย ต้องคง Actor เป็น Unknown จนมีหลักฐานชี้รายเดียว
- **Cross-construction.** ใช้คำนามทดสอบตัวเดียวกันใน preference THEME และ presentational event ACTOR โดยให้ Resource A อนุญาตเฉพาะ THEME ผลใน event ต้องเว้น ACTOR ไว้ Resource B เพิ่ม role license ที่ตรวจได้สำหรับ ACTOR แล้วตรวจว่าเกิด Actor claim ผ่าน construction และ Admission ของ event เอง กรณีที่ explicit Actor มาจากหลักฐานอื่นอยู่แล้วใช้เป็น negative control ของการอ้าง transfer
- **Cross-verb.** ใช้คู่ `วิ่งผ่าน` / `เดินผ่าน` กับ Path complement ชนิดเดียวกัน และเทียบกริยาที่ไม่รับ Path ใน construction นั้น ตรึง Resource, profile และ polarity ระหว่างคู่ ตรวจ relation ของ Path และ producer proof ของกริยาแต่ละตัว เมื่อถอดสิทธิ์ Path เฉพาะกริยาหนึ่ง claim ต้องหายจากกริยานั้นและคงอยู่กับตัวที่ยังมีสิทธิ์

Baseline ที่ใช้อ้างก่อนตรึง oracle ใหม่ [R22 cause และ short write tests](../tests/test_thai_pilot_r22.py#L86) · [Stage 2 transfer, cutoff และ receipt tests](../tests/test_task_022_r2b_semantic_transfer.py#L73) · [Session Memory tests](../tests/test_task_022_session_memory.py#L131) · [Multi-topic eviction test](../tests/test_task_022_multi_topic.py#L189)

## 7. Regression Risks และ Session Memory Invariants

| ความเสี่ยง | เกณฑ์ป้องกัน |
| --- | --- |
| `UNSUPPORTED` หรือ boundary กลายเป็น trigger ที่กว้าง | ใช้ cue ขั้นต่ำและ Active Pending ตรวจ false bindings และรายงาน skip reason ใช้ zero-reading C เป็น control ประจำเส้นทาง |
| Lost evidence หรือ forged projection เมื่อเปลี่ยน Analysis | บันทึก Origin ทุก Candidate คงคู่เทียบ Snapshot/policy และตรวจ selected projection ที่ Planner ใช้จริง |
| ตอบผิดคนหรือเปลี่ยน continuation เป็น causal claim | ใช้ Actor override, role compatibility, multiple-antecedent control และตรวจ claims ของ discourse กับเหตุการณ์แยกกัน |
| วิ่งซ้ำหรือ optional cutoff ทำให้เส้นทางเดิมถดถอย | จำกัด contextual retry หนึ่ง invocation ต่อ Turn ตรวจ budget, frontier และเหตุหมดงบ คง independent routing และ Frozen Expected Results ราย method/subtest |
| Context route เปลี่ยน state ข้ามขอบ Publication | คง `Store.facts` แยกจาก `DialogueSnapshot` และ `Evaluation.rows` คงเป็นประวัติใน Runner เท่านั้น Retry ไม่มีสิทธิ์เขียน Store, failed publication ไม่ Commit, Session isolation และ close/reset policy เดิม |
| Historical read ยืมค่าเมื่อหลักฐานถูกตัด | คง active capacity เริ่มต้น 128 ปรับได้ 1–4096 ปฏิเสธการเพิ่ม key เมื่อเต็ม เก็บ superseded ตามเพดานเดิม คืน immediate predecessor เมื่อหลักฐานยังอยู่ ถ้าถูก evict ให้ `UNKNOWN` พร้อม retrieved ว่าง |

รักษา RAM-only lifecycle เดิมตลอดขอบนี้ โดยไม่มี persistence, TTL, telemetry หรือ dependencies เพิ่ม [`Session`, L22–45 และ `_check_session`, L87–94](../experiments/thai_pilot/experimental_context.py#L22) · [`DialogueSnapshot`, L57–71](../thai_ai/_conversation_context.py#L57) · [`Evaluation`, L208–262](../scripts/experiments/owner_human_evaluation_r2.py#L208) · [`structured_memory`, L138–147, L176–191 และ L223–266](../experiments/thai_pilot/structured_memory.py#L138) · [`_memory_decision`, L214–235 และ `step`, L411–430](../experiments/thai_pilot/experimental_context.py#L214)

## 8. Owner Verification Plan

รันจาก Repository Root ด้วย CPython 3.14.8

```bash
python3.14 -B -m scripts.experiments.owner_human_evaluation_r2 B
```

ทำ Stage 1 ตามลำดับเดิมครบ 13 ขั้นตอน เก็บ `SESSION`, `TURN`, `MEMORY`, `CONTEXT`, `PLAN_TRACE`, `PUBLICATION` และ `DELIVERED` เทียบ Source Turn/Revision ของขั้น 7 และ 10 และยืนยันว่า Session ใหม่ในขั้น 12 ไม่คืน Source จาก Session ก่อน [Expected Results เดิมทั้ง 13 ขั้น](../reports/TASK_022_R2B_STAGE2_SEMANTIC_TRANSFER.md#L48)

| ขั้น | คำสั่งหรือข้อความ | ผลคาดหวังเดิม |
| --- | --- | --- |
| 1 | `:new` | เริ่ม Session ใหม่ |
| 2 | ฉันกำลังทำโครงการห้องสมุด | `WRITE`, `PUBLISHED` |
| 3 | ผมอยากให้หมูกินเยอะๆ | `NO_CHANGE`, Reading/Write Proposal ว่าง, ใช้แผน Pilot |
| 4 | กลับมาเรื่องโครงการห้องสมุด | `TOPIC`, ส่งสำเร็จ |
| 5 | อยากให้หาเล่มง่าย | `WRITE` สำหรับ `INTENT`, อ้าง Focus จากข้อ 4 |
| 6 | จำไว้ว่า เป้าหมายโครงการห้องสมุดคือเปิดวันเสาร์ | `PREPARED`, `PUBLISHED` |
| 7 | เป้าหมายโครงการห้องสมุดที่ฉันฝากจำไว้คืออะไร | `FOUND`, เปิดวันเสาร์, เก็บ Source Turn และ Revision |
| 8 | `:fail-next` | จำลองการส่ง Turn ถัดไปไม่ครบ |
| 9 | แก้เป้าหมายโครงการห้องสมุดเป็นเปิดวันอาทิตย์ | เตรียม `WRITE`, `PUBLICATION_UNCONFIRMED`, `DELIVERED=EMPTY` |
| 10 | เป้าหมายโครงการห้องสมุดที่ฉันฝากจำไว้คืออะไร | `FOUND`, เปิดวันเสาร์, Source Turn/Revision ตรงข้อ 7 |
| 11 | `:new` | Session ID เปลี่ยน |
| 12 | เป้าหมายโครงการห้องสมุดที่ฉันฝากจำไว้คืออะไร | `UNKNOWN`, ไม่มี Source จาก Session ก่อน |
| 13 | `:quit` | ออกจาก Runner |

**Owner Verification ยัง NOT VERIFIED** หลักฐาน Public Runtime ที่มีเป็น Codex replay เดิม เมื่อ Independent Review รับสัญญาและ Owner อนุมัติ Implementation แล้ว ให้ประเมิน context และ A/B/C ตาม matrix เป็นชุดแยกจาก Stage 1 และระบุว่าอาการเปลี่ยนที่ routing, Grammar, grant หรือ delivery [Public Runner เดิม](../reports/TASK_022_R2B_STAGE2_PUBLIC_AFTER.txt)
