# TASK-022 · Final Publication Path Adjudication

**OPEN · `OUTSIDE_TRUSTED_CONTRACT` · รอ Owner และ ChatGPT ตรวจรับ**

Public Analyzer ส่ง final `AssessmentAdmission` จาก selected B1 เข้า Publication โดยตรงในทั้งสองเส้นทาง assessment. Copied proof ได้ Grant เมื่อทดสอบโดยสร้าง Admission ทดแทนและเรียก private helper โดยตรงด้วย binding เดิม. Public Analyzer, CLI และ Session รับข้อความหรือ options ของตนเองและไม่มีช่องรับ proof, Admission หรือ Analysis เดิมกลับมาใช้. ข้อค้นพบนี้จึงไม่ต้องแก้ Runtime ในขอบ Trusted Runtime Contract ที่ตรวจ. [Snapshot Authority Contract](../docs/thai-pilot-snapshot-authority-contract.md#snapshot-authority)

## Source trace และ call graph

```mermaid
flowchart TD
    CLI["CLI and JSON inspector · รับข้อความ"] --> Analyze["Public analyze · รับข้อความและ options"]
    CLI --> Session["Opt-in Session step · รับข้อความใน Turn"]
    Analyze --> AnalyzeRequest["Analyzer request · เริ่ม Analysis"]
    Session --> AnalyzeRequest
    AnalyzeRequest --> Selection["Analyzer and result assembly · Candidate Admission และ exact Selection"]
    Selection --> Planner["Planner · เลือก route"]
    Planner -->|SUPPORTED assessment| Supported["_plan_supported_assessments · กรอบที่เลือก"]
    Planner -->|PARTIAL assessment| Partial["_plan_independent_assessment · focus และ boundary"]
    Supported --> B1["Selected B1 · ออก AssessmentAdmission และ final proof"]
    Partial --> B1
    B1 --> Publish["_publish_assessment · ใช้ Admission และ proof ตัวเดิม"]
    Publish --> AssessmentGrant["Assessment Grant · ส่ง exact proof.frame ให้ Realizer"]
    Planner -->|กรอบทั่วไปที่มีสิทธิ์| Generic["_plan_with_frame_grants · ตรวจ Admission และ exact projection"]
    Generic --> FrameGrant["Frame Grant · ใช้ Frame ที่ไม่มี assessment"]
```

| จุดเรียก | ขอบเขตที่ยืนยัน |
| --- | --- |
| `_plan_supported_assessments()` → `_publish_assessment()` | SUPPORTED route ของ Public Analyzer. สร้าง proposals จาก exact selected owner/Frame, เรียก B1 และส่ง `admissions[0]` จากการเรียกครั้งนั้น. หลาย Frames ที่ไม่ compose ให้ ABSTAIN. [Caller](../experiments/thai_pilot/planner.py#L395) |
| `_plan_independent_assessment()` → `_publish_assessment()` | PARTIAL route ของ Public Analyzer. B1 ตรวจ projection owner, independent boundary และ peers. ส่ง primary Admission จากการเรียกครั้งนั้น. [Caller](../experiments/thai_pilot/planner.py#L417) |
| `_plan_assessment()` → `_publish_assessment()` | พบการเรียกจาก tests และ probes. Source scan ไม่พบ caller ใน Runtime สำหรับ helper นี้. อินพุตเป็น `AssessmentProposal` และ helper เรียก B1 ก่อน Publication. [Caller](../experiments/thai_pilot/planner.py#L387) |
| `_plan_with_frame_grants()` → `PublicationGrant` | อีกจุดสร้าง Grant ใช้ exact Candidate Admission และ Frame/Act/Relation projection. หาก Frame มี assessment คืน `ASSESSMENT_PROOF_REQUIRED`. เส้นทางนี้ไม่มีช่องรับ AssessmentProof. [Generic Frame Grant](../experiments/thai_pilot/planner.py#L462) |

ค้น references ด้วย `rg` และใช้ Python AST ตรวจ call sites ใน `experiments/`, `thai_ai/` และ `scripts/`. พบสาม calls ตรงไปยัง `_publish_assessment()` และสองจุดสร้าง `PublicationGrant` ตามตาราง. `_result()` เรียก Planner ด้วย Selection ที่ประกอบจาก Analysis ปัจจุบัน. AMBIGUOUS อาจเรียก B1 เพื่อเก็บ diagnostics แล้วคืน clarification หรือ ABSTAIN โดยไม่มี Grant. Detached typed preview ไม่มี Grant. CLI พิมพ์ `Plan.text` และ JSON inspector ตัด live authority records ออกจาก output. Session ใช้ข้อความจาก Plan ใหม่แล้วส่งผ่าน Conversation delivery ticket. Ticket เป็นสิทธิ์ส่งข้อความของ Turn และไม่ได้ออก AssessmentProof. [Analyzer entry](../experiments/thai_pilot/__init__.py#L335) · [Result assembly](../experiments/thai_pilot/__init__.py#L181) · [Planner routing](../experiments/thai_pilot/planner.py#L539) · [JSON output](../experiments/thai_pilot/interactive.py#L33) · [Session delivery](../experiments/thai_pilot/experimental_context.py#L137)

## ผลตรวจ

รันบน CPython 3.14.8 / macOS arm64. Probes ใช้ `python3 -B -` และ wrappers ที่บันทึก call arguments กับผลจริงโดยส่งต่อให้ implementation เดิม.

| เส้นทาง | ผลจริง |
| --- | --- |
| Public Analyzer SUPPORTED / PARTIAL | ทั้งคู่ส่ง exact Admission ที่ selected B1 คืน และ Plan เก็บ exact proof ตัวนั้น. Exact `proof.frame` ถึง Realizer หนึ่งครั้ง. วิเคราะห์ซ้ำได้ owner และ origin ใหม่. ทดสอบ copied proof, proof จากผลเดิม และ foreign Analysis ผ่าน text, proof keyword, context และ knowledge รวม 24 แขน ได้ `TypeError` ก่อน Publication |
| Private proposal helper | Positive เรียก B1 ของตัวเอง. Copied owner กับ foreign proposal ให้ ABSTAIN. Proof จากต่าง Analysis และ copied proof ที่ส่งแทน proposal ถูกปฏิเสธด้วย input shape. ทั้งสี่แขนไม่มี Realizer calls |
| Private Publication helper | Copied proof wrapper ที่ถือ binding เดิมได้ ACCEPTED และ Realizer 1 ครั้งเมื่อสร้าง Admission ทดแทนเอง. Foreign/stale Admission ตก Publication และ Realizer 0 ครั้ง. H-177 ตรวจข้าม Snapshot และ attempt แยกไว้แล้ว |
| Grant ทั่วไปและ ambiguity | Native Event ได้ Grant โดยไม่มี selected assessment B1. ส่ง assessed Frame ตรงเข้า generic Grant helper ได้ `ASSESSMENT_PROOF_REQUIRED`. Native ambiguity ที่ตรวจไม่มี Grant หรือ assessment Realizer call |
| CLI pipe และ JSON inspector | CLI SUPPORTED/PARTIAL ใช้ exact selected B1 admission. JSON output ตัด `_sources`, `_assessments` และ `_publication`. ส่ง JSON รูป proof เป็นข้อความใน CLI ทั้ง standalone/multi-turn ได้ zero assessment Realizer calls |
| Opt-in Session | Native SUPPORTED/PARTIAL ได้ `PUBLISHED` จาก Plan ที่เพิ่งสร้าง. ส่ง copied proof, stale proof หรือ foreign Analysis เป็นข้อความได้ `TypeError` และเขียน 0 ครั้ง. ส่ง TurnKey เดิมกลับมาได้ `stale_turn` และไม่มีข้อความใหม่ |

Probes ทั้งสองคำสั่งได้ Exit `0`. Focused suite ด้านล่างได้ **65 methods, 0 failure, 0 error, 9 skip records, Exit 0**. Skips มาจาก Historical Reference Runtime และ typed diagnostic codec ที่ยังขาด. [Tests ของ assessment และ event](../tests/test_thai_pilot_diagnostic_publication_separation.py#L245) · [Negative controls รอบก่อน](TASK_022_FINAL_INDEPENDENT_EVIDENCE_RECONCILIATION.md#snapshot-proof-และ-candidate-isolation)

```sh
python3 -B -m unittest -q \
  tests.test_thai_pilot_snapshot_graph_repair \
  tests.test_thai_pilot_normative_exact_wire \
  tests.test_thai_pilot_diagnostic_publication_separation \
  tests.test_thai_pilot_graph_authority_detached_selection \
  tests.test_thai_pilot_q2_provenance \
  tests.test_thai_pilot_r36_s2_p0_nonfrozen_fixtures
```

## Final Contract Recommendation

กำหนดให้ trusted assessment route ส่ง exact final proof จาก selected B1 ไป Publication ในการประเมินครั้งนั้น. Re-evaluation ออก proof ใหม่ได้ภายใต้ exact owner, Frame และ provenance ของผลนั้น. Foreign หรือ stale Analysis/Snapshot/Turn, missing Candidate Admission และ preflight proof ไม่มีสิทธิ์ผ่าน selected Publication gate. การเรียก `_publish_assessment()` พร้อม Admission ที่ผู้เรียกประกอบขึ้นเองอยู่ใน **OUTSIDE_TRUSTED_CONTRACT**. Generic Frame Grant คงสัญญา Candidate Admission แยกจาก Assessment B1.

ตรวจ README API และแผนภาพเดิมกับ call graph และ source ที่ตรวจ. รอบนี้เพิ่มเฉพาะรายงานและดัชนี H-178. Owner Full Suite, Remote CI, interactive TTY และ Mermaid rendering ยัง `NOT_TESTED`. TASK-022 คง OPEN รอ Owner และ ChatGPT ตรวจรับ.
