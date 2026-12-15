# TASK-022C · Normative Exact Wire Test Contract

**Test-first · P0-F02 ใช้เป็น normative denial ของ bare fragment.** ตารางนี้ตรึง outcomes ก่อนรัน. Frozen S2 เป็น historical suite แยก. Current checkout replay แสดงผลขอบนั้น. Reference artifact ยัง `HISTORICAL_BASELINE_NOT_REPRODUCIBLE`. [TASK-022B Contract และ Matrix](../reports/HISTORICAL_BASELINE_ISOLATION_AND_EXACT_WIRE_CLOSURE.md#10-test-matrix)

## Observable Wire

ชุดทดสอบใช้ actual analyzer, lattice, registration, B1, selection, planner และ assessment Realizer ตาม operation. ความเป็นเจ้าของอ่านจาก exact objects. Diagnostic value/equality ใช้สำหรับ comparison ของ records. Test-side accessors อ่านผลจริงโดยไม่สร้าง proof, scope หรือ snapshot authority ทดแทน.

| การตรวจ | ผลที่ต้องสังเกต |
| --- | --- |
| Assessment admission report | อ่าน `AssessmentAdmission.report` เมื่อใช้ carrier ร่วมกับ legacy wire หรือจาก report ที่ผล B1 คืนโดยตรง. Field `provenance`, `S`, `R`, `B`, `C` แยกชัด. R มี `checks` และ `dependency` ตาม TASK-022B. การขาด discriminated wire บน operation ที่รันจริงเป็น Behavioral RED ของผลลัพธ์. |
| States | `ACCEPTED` มี `witness`. `REJECTED` มี `reason` และ `at`. `MISSING` มี `required` และ `at`. `NOT_EVALUATED` มี `blocked_by` หรือ `not_requested`. `NOT_APPLICABLE` มี `route_reason`. Witness ของ accepted S ย้อนถึง exact Frame และ owner. |
| Role และ Boundary witnesses | B อ้าง `relation` ที่มีสิทธิ์และ owner เดิม. R ของ licensed fragment อ้าง exact `reference`, `owner`, `predicate` Lexeme และ `argument_evidence` records ของ reference แยกกัน. การสลับ label แล้ว R ตกยังรักษา S/B/C ที่ตรวจผ่านอิสระได้. |
| Snapshot Provenance | Accepted witness ใช้ exact `snapshot`, `owner` และ `origin`, ระบุ `resource_digest`, `graph_fingerprint` และ immutable `snapshot_identity` ที่ใช้ claim นั้น. Fingerprint เป็น SHA-256 ของ effective graph ตาม schema เดิม. Equal fingerprint/recompile แยก identity. |
| Publication | `Plan.publication_decision.result` เป็น discriminated decision แยกจาก admission/checks. Accepted grant ถือ exact `owner` และ `frame` ของ claim ที่ Planner ส่งต่อ. Negative render checks นับ calls ของ actual assessment Realizer. |
| Diagnostic codec seam | Proposed `experiments.thai_pilot.wire.encode_diagnostic` และ `decode_diagnostic` ใช้ redacted JSON diagnostics v1. Codec เมื่อมีต้อง round-trip statuses/reasons แยกและ reject malformed input. Diagnostics ไม่มี essential live witnesses. ถ้ายังไม่มี callable codec ให้รายงาน codec subtests เป็น BLOCKED_DEPENDENCY. Existing diagnostic output และ attempted replay ยังทดสอบได้. |
| Coverage witness | `C.witness.view` อ้าง exact original `TextView` ทั้ง RAW/NFC. Closure ของ ledger ตรวจผ่านช่วงที่ยังคงอยู่และ variants ที่ลบ unknown, ตัด unknown, แทรกช่องว่างที่ไม่มีผู้จัดประเภท หรือละ lexical/source tail. Force-selected wire ต้องให้ผล C ที่แยกจาก B และ S. |

S, B, C และ trusted provenance จำเป็นสำหรับ independent assessment. R จำเป็นเฉพาะ claim ที่ใช้ fragment role. การปฏิเสธ role ที่เสนอแยกจาก `R.dependency` ของ independent focus. เมื่อ boundary หรือ coverage ของ attempted assertion ตก ให้ `ABSTAIN` และ 0 calls โดยคง verdict และ valid per-frame S. [Proof contract](../docs/thai-pilot-independent-proof-contract.md#exact-wire-contract--final-adjudication)

## Test IDs and Expected Results

| Matrix ID | Positive control | Negative control |
| --- | --- | --- |
| B-01 | Resolve actual project package from checkout and verify separate normative suite. | Reject unmounted origin in probe. Historical reference run explicitly BLOCKED_DEPENDENCY. |
| B-02 | Round-trip actual diagnostic JSON and verify no live proof exported. Proposed codec round-trips the diagnostic v1 record. | Diagnostic data without registry has no authority and no Realizer. Proposed codec rejects invalid UTF-8, unknown schema/version, duplicate keys, unknown states, accepted state without a redacted witness, and exported authority fields. |
| B-03 | Genuine licensed independent focus. `S/B/C/provenance` accepted, R dependency not applicable. A valid peer still publishes the independent assertion when a competing label is rejected. | Independent local S with exact owner/Frame is retained when a Role label is rejected. Wrong quality sense denies S. Missing boundary separates B state and blocks render. Ownerless provenance is missing. Predicate evidence cannot serve as argument. |
| B-04 | Native allowed WASH overlay and bare comparison on same input. | Same resource digest/Entry table must not imply equal effective fingerprints. Recompiled graph keeps fingerprint and issues distinct snapshot identity. Foreign snapshot proof cannot publish. |
| B-05 | Native ROLE_COMPLEMENT uses five exact compiler-issued Entries and passes the exact Frame to Realizer. | Substituted quality Entry or cloned Lexeme wrapper has no eligible claim and does not render. |
| B-06 | Valid owner wins AB/BA with exact own Frame. | Equal-valued foreign owner/quality evidence/Relation cannot take projection or win with a valid peer. |
| B-07 | Genuine licensed source with Unknown, whitespace and neutral punctuation keeps independent focus and C is bound to the whole original TextView. | Shortened/deleted Unknown, a gap between Unknown spans, and dropped source tail/outside-Act text fail C. Invalid candidate cannot win; forced handoff abstains with 0 calls. |
| B-08 | Native mapping and repeated character coordinate control preserve the same RAW witness. | Transposed component origins with unchanged bounds/union deny dependent assertion. |
| B-09 | Natural canonical reorder still produces licensed focus. Closed shared group covering and split UNAVAILABLE are genuine mapping states. | Forged origins after reorder are rejected even when aggregate evidence still compares equal. |
| B-10 | Native licensed clause before/after fragment stays PARTIAL and renders the assessment alone. | Native bare OOV creates no assertion, and a moved boundary cannot authorize the selected focus. |
| B-11 | Two owners derived from genuine grammar preserve exact projection when AB/BA swapped. Distinct licensed roles keep ambiguity. | Copied projection owner or unauthorized labelled peer cannot redirect selection or render an unsupported claim. |
| B-12 | Native two assessment Frames keep per-Frame proof and abstain, with separate supported single-focus control. | Foreign Frame is denied while valid peer proof and verdict remain. Zero Realizer calls for the multi-frame case. |
| B-13 | Resource-only valency/complement 2×2 with both clause orders changes licensing in the same Runtime. | A reading replayed on an actually reissued denied-snapshot lexical path cannot use the old role license. Prior licensed witness remains stable. |
| B-14 | Warm cache reuses nested Frame/Evidence on exact path and policy with a hit; current native focus still answers. | Equal-value copied path or changed reattachment policy does not obtain an old cache hit. |
| B-15 | Fresh/warm controls across allowed/denied policies include same- and different-digest pairs. | No stale positive or stale empty across snapshot scope, even when exact path is reused in the Grammar seam. |
| B-16 | Selected proof in its own session/turn produces one assessment. | Foreign session, stale generation/attempt and same-tag different invocation produce ABSTAIN and no Realizer. |
| B-17 | PublicationDecision grants the exact eligible Frame and Realizer receives that Frame once. | Equal-valued foreign Frame, missing source owner or missing boundary cannot render. Rejected publication produces no grant. |
| B-18 | Coordinate-only bare fixture and separate genuine licensed controls. Historical suite replay remains separate from this case. | Bare THEME/ORIGIN deny at B1 and handoff, both candidate orders remain UNSUPPORTED. Historical reference arm stays BLOCKED_DEPENDENCY. |

## Classification and Stop Gate

Use `PUBLIC_PIPELINE` for unpatched analyzer input, `REAL_LEXICAL_INJECTED` for genuine records offered at a controlled seam, `MUTATED_EVIDENCE` for targeted variations and `SYNTHETIC_TYPED_FIXTURE` for coordinate or other synthetic controls. A fixture setup that cannot produce the requested contrast is a Fixture Error. Failed behavioral assertions are RED. Missing explicitly required infrastructure is BLOCKED_DEPENDENCY and distinct from ordinary SKIP. Historical, normative and regression counts stay separate.

Runtime Implementation remains outside TASK-022C. [Thai evidence report](../reports/NORMATIVE_EXACT_WIRE_TEST_FIRST_RED.md)

