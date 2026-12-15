# TASK-022-R36-S2 — Milestone 1 Cache Evidence Integrity

## Root cause และ Contract ก่อนแก้

ใน Experimental Pilot หนึ่ง Analysis สร้าง `ClauseCache` หนึ่งตัว. `simple()` เคยใช้ tuple ของ lexical edges เป็นส่วนของ cache key. Lexeme และ Evidence เทียบค่าได้ จึงทำให้ path B ที่มีค่าและพิกัดเท่ากับ path A hit แล้วรับ Candidate readings ที่ถือ Frame evidence ของ A. Registration ผูก Candidate ใหม่กับ path B แต่เก็บ Frame เดิมไว้. จุดที่หลักฐานเปลี่ยนเจ้าของเกิดระหว่าง cache lookup ก่อน Candidate registration. [Independent RED report](thai-pilot-r36-s2-cache-nested-test-first.md) · [Cache และ Ownership contract](../docs/thai-pilot-r36-s2-grammar-composition-contract.md#ownership-arbitration-cache-and-budget)

```mermaid
flowchart LR
    A["Lexical path A · Evidence A"] --> E["Clause evaluator · สร้าง Frame จาก A"]
    E --> C["Clause cache · คีย์เทียบค่า Lexeme"]
    B["Lexical path B · ค่าเท่ากัน แต่ Evidence คนละ object"] --> C
    C -->|"คืน Frame ของ A ให้ B"| R["Candidate registration · ผูก path B"]
    R --> D["Admission · ตรวจ Candidate ที่ได้รับ"]
```

สัญญาสำหรับ Milestone 1 ให้ reuse reading พร้อม evidence ได้ภายใน Analysis เดียวเมื่อ clause ใช้ lexical edge instances ชุดเดิมตามลำดับเดียวกัน และ scope, cue กับ reattach mode ตรงกัน. หาก lexical edge instance ต่างกันให้สร้าง reading จาก path ปัจจุบัน. Cache ที่ใช้คีย์จาก object identity ต้องถือ lexical edges ไว้ตลอดอายุ entry. การแชร์ edge instance ที่มาจาก lattice เดียวกันในสอง paths เป็น reuse ที่มีหลักฐานร่วมจริง. การเทียบ semantic key และการออก Candidate Owner Identity ยังคงอยู่หลังการประกอบ.

เลือกจำกัดขอบของ cache ที่เก็บ evidence โดยคง Scope และ Analysis lifetime เดิม. การแยก semantic template แล้ว rebind ทุก field จะเพิ่มเส้นทางตรวจ Frame, Act, reference และ lexical evidence ในรอบนี้. กลไกเลือกคีย์ใหม่รักษาการใช้ผลที่ประกอบแล้วซ้ำได้บน lexical slice เดิมโดยไม่มีการสร้างหรือย้าย Evidence.

## เส้นทางหลังแก้

```mermaid
flowchart LR
    P["Lexical path ปัจจุบัน · ordered edge instances"] --> K["Clause lookup · identity, scope, cue และ reattach"]
    K -->|พบ entry ของ edges ชุดเดิม| H["Cached reading · ใช้ Frame evidence เดิม"]
    K -->|ค้นไม่พบ| E["Clause evaluator · สร้าง reading จาก edges ปัจจุบัน"]
    E -->|เมื่อยังมีพื้นที่| C["Cache entry · เก็บ reading และถือ lexical edges"]
    H --> R["Candidate registration · ผูก path และออก Owner Identity"]
    C --> R
    E -->|เมื่อ cache เต็ม| R
    R --> D["Admission · ตรวจโครงสร้างและหลักฐานก่อน Arbitration"]
```

`simple()` ใช้ tuple ของ Lexeme object IDs ตามลำดับร่วมกับ scope, cue และ reattach mode เดิม. แต่ละ entry เก็บ lexical slice ที่สร้างคีย์ไว้ด้วยเพื่อคงอายุ objects และป้องกันการใช้ ID เดิมซ้ำหลัง object ถูกเก็บคืน. Hit ส่งคืน immutable reading ที่อ้าง Evidence ของ edges ชุดนั้น. Miss ใช้ evaluator เดิม. ขนาด cache ยังคุมด้วย limit เดิม และ Public Analyzer สร้าง cache ใหม่ทุก Analysis. [Implementation](../experiments/thai_pilot/grammar.py#L1228) · [Analysis boundary](../experiments/thai_pilot/__init__.py#L489) · [Candidate registration](../experiments/thai_pilot/source_binding.py#L15)

## Test-first RED/GREEN และ Regression

รันบน macOS arm64 และ CPython 3.14.8 ด้วย `python3 -B` และ `unittest`. ใช้ process guard ปิด subprocess, network, file writes และ private paths. นับ method, subtest และ ID แยกกัน.

| ชุด | ก่อนแก้ | หลังแก้ |
| --- | --- | --- |
| Focused `GCX-K01/K02` + R27 | 10 methods. ผ่าน 8, RED 2. Subtests ผ่าน 9 และ fail 4. Exit 1 | **PASS** 10/10 methods และ 13/13 subtests. Exit 0 |
| Supplemental Matrix | 8 IDs. ผ่าน 4, RED 4. Subtests ผ่าน 19 และ fail 14. Exit 1 | ผ่าน 6, `BASELINE_RED` 2. Subtests ผ่าน 23 และ fail 10. Exit 1 |
| Grammar Composition Matrix เดิม | 27 IDs. ผ่าน 19, RED 6, blocked 2. Subtests ผ่าน 104, fail 11, blocked 5. มี failure ระดับ method เพิ่มอีก 1. Exit 1 | ผ่าน 19, `BASELINE_RED` 6, `BLOCKED_DEPENDENCY` 2. Subtests ผ่าน 105, fail 10, blocked 5. Failure ระดับ method เดิม 1. Exit 1 |
| Guarded Pilot และ Session regression | 372 methods. ผ่าน 368, baseline RED 1, skips 3. ผ่าน 1,554 subtests. Exit 1 | ผลราย method และ subtest ตรงกับก่อนแก้ทุกชุด. Exit 1 |

- `GCX-K01/K02` ผ่านทั้ง A/B และ B/A. Same-path warm hit ยังเกิด และ Candidate ต่างเจ้าของมี Frame evidence ที่ resolve ถึง lexical path ของตน. `GCX-K03` ผ่านการสลับ Analysis และ Session. `GCX-R02` ผ่าน licensing contrasts ทั้งสองลำดับและ mixed snapshot.
- `GC-I01` ผ่านแขน equal-value lexical paths ที่เคยคืน evidence ต่างเจ้าของ. สองแขน eligible nested direct ยัง `BASELINE_RED`. `GCX-G01/B01` ยังค้าง Nested Grammar และ Partial Boundary ตามหลักฐานก่อนแก้. `GC-J01/J03` ยังติด prerequisite ของ Public Grammar. Expected Results ของทุกชุดตรงเดิม. Errors 0 และไม่มี failure ใหม่ในขอบ Milestone 1.
- ภายใน 372 methods มี Frozen S2 ownership/integrity 51/51 methods และ 177 subtests, R35 10/10 และ 45 subtests, S1 Grammar Phase 1 9/9 และ 32 subtests, Publication/Contextual/Session isolation 59/59 และ 474 subtests, รวม R27 ที่ยืนยัน native cache hits. Frozen S1-A02 คง `BASELINE_RED_UNCHANGED` และ S01–S03 คง decoder skips สามรายการ. Public CAUSE/REASON_FRAGMENT คงผลเดิมครบหกแขนใน `GC-C03`.

การรัน broad regression ใช้ modules `tests.test_thai_pilot*` ยกเว้นสอง Matrix modules ที่รันแยก. เพิ่ม `tests.test_conversation_publication.PublicationRecoveryTests`, `tests.test_contextual_conversation`, `tests.test_session_foundation` และ `tests.test_session_name`. Direct guarded suite เว้นสาม methods ที่สร้าง temporary directory หรือเรียก subprocess ได้แก่ `test_cli_default_and_toggles`, `test_cli_import_and_local_supplement` และ `test_context_preview_cancel_reset_and_reply_flush_failure`. ตรวจ CLI help ด้วย `python3 -B -m experiments.thai_pilot --help` ได้ exit 0 และทดสอบ standalone กับ `--multi-turn` ผ่าน in-memory input โดยเปิด `/debug` ก่อนวิเคราะห์ พบ native cache hits 2 ต่อ route.

## Public Lexical Lattice Collision

ใช้ Public `analyze()` และ lexical lattice จริง. ใน probe ผูก wrapper กับ `parse()` เพื่อบันทึก Lexeme instances ที่ Parser รับ และตรวจ cache lookup จาก objects ชุดนั้น. เปรียบเทียบคีย์เดิมตามค่า Lexeme กับลำดับ identity ภายในแต่ละ Analysis. ไม่มีการแทน lattice, paths หรือผล Grammar และไม่มี instrumentation ใน Runtime.

| Public inputs | Lookups | Hits ก่อน / หลัง | คีย์ตามค่าเดิมชนคนละ edge identity |
| --- | ---: | ---: | ---: |
| 30 กรณีหลักและ controls ของ scope, NEG, partial และรูปภาษาพูด | 433 | 317 / 317 | 0 |
| 48 ชุดผสมจาก 4 clause ซ้าย × 3 separators × 4 clause ขวา | 306 | 162 / 162 | 0 |
| **78 invocations** | **739** | **479 / 479** | **0** |

65 invocations เกิด native hits ทั้งก่อนและหลัง. SHA-256 ของ verdict, selected indices, Frame/Relation semantics, RAW/NFC, unknown, Plan และ search stages ตรงเดิมในแต่ละกลุ่ม. Hit vector ราย input ตรงเดิมด้วย. Controlled fixtures ยังคงยืนยันว่าเมื่อจงใจป้อน equal-value lexical paths คนละ Evidence จะไม่ reuse Frame ข้าม path หลังแก้. ตัวอย่าง 78 invocations ไม่พอสรุปอัตรา collision สำหรับอินพุตทั่วไป และรอบนี้ไม่ได้วัด latency แยก.

## Change Integrity และขอบตรวจรับ

ตรวจก่อนและหลังด้วย SHA-256, file modes และ symlink target ของ 1,432 รายการนอกขอบ. Production, Knowledge Resources, Frozen contracts, Tests และ Expected Results ตรงเดิม. อัปเดต README และ DESIGN เฉพาะสถาปัตยกรรม cache ที่ยืนยันแล้ว. TASK-022 ยัง unchecked.

| ไฟล์ที่เปลี่ยน | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `experiments/thai_pilot/grammar.py` | `ec14580ef1e7d12d8e311049aee5b78f02e97fb3d99bd75195cbd160c2af46e3` | `e48aaa2f118a7d8a8f1141fd8573018d10b5f2610e8141ed2362d7f595b2f5c0` |
| `README.md` | `d24842117658861f9c519edfa91bbae01cbe04736399ac429567b60bd7f720e7` | `a7234cfb8e8ab39a29014d2ef447408fd8defe3e084f9ca91912442b09a6f627` |
| `DESIGN.md` | `240d789ad9dcdeeb3f80037829d7f2d6847b97febcea9f425199aa170311856c` | `a6627ba6d950fa7667ab315fcf57c9a7bff229b6a0d9183e82a4ac660265a5c4` |
| รายงานนี้ | ไฟล์ใหม่ | คำนวณแยกเมื่อส่งมอบ |

**NOT TESTED** Full Suite ที่รวม Development Runner ซึ่งเรียก Git, Remote CI, Linux/Windows, independent Surface Text evaluation และ latency benchmark. การตรวจรับ Milestone 1 ใช้ผล Cache Evidence Integrity และข้อคุม regression ข้างต้น. Nested Grammar Composition และ Partial Boundary ยังรอการอนุมัติ Milestone แยก. ส่งให้ Owner และ ChatGPT ตรวจสอบอิสระ.
