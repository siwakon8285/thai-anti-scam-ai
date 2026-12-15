# TASK-022G · Neutral Source Coverage Repair

**NEUTRAL_SOURCE_COVERAGE_REPAIR_READY_FOR_INDEPENDENT_REVIEW**

Experimental Pilot รับ SPACE ที่เป็น layout ใน significant lexical path โดยคงบัญชีทั้ง TextView. Frozen S2 ที่เสียจาก SPACE กลับมาผ่านครบ 4 methods และ 8 subtests. Broad Regression ผ่าน 383/460 methods จากเดิม 379/460. รายการ non-PASS ที่เหลือตรวจเทียบกับผลก่อนแก้ทีละ method และ subtest. TASK-022 ยังอยู่ระหว่างตรวจ.

## Transfer Evidence และ Expected Results ก่อนแก้ Runtime

จุดแตกต่างแรกคือ `evidence_validation.source_coverage` → `cover_repair_gap`. เมื่อ exact lexical path ข้าม SPACE ตัวตรวจยอมรับเฉพาะ deletion witness และคืน `SOURCE_GAP`. กรณีที่ SPACE อยู่ใน STATE โดยตรงมี guard เรื่องความต่อเนื่องใน `assessment_binding._assessment_clause` อีกชั้น. ขอบเขตงานคือ Experimental Pilot ตาม §5.1. [TASK-022F](POST_REPAIR_REGRESSION_ATTRIBUTION_AND_COMPATIBILITY_AUDIT.md#regression-ที่พิสูจน์แล้ว--space-บน-detached-b1) · [Source Coverage Contract](../docs/thai-pilot-independent-proof-contract.md#source-coverage-contract)

เทียบวิธีเก็บ SPACE edges ทุกเส้นทางกับการตรวจ layout จาก TextView ที่ยืนยันแล้ว. วิธีแรกทำให้ผลขึ้นกับรูป projection ของ lexical path. วิธีหลังเก็บประเภทตำแหน่งใน ledger กลาง ซึ่ง Admission และ Planner ตรวจซ้ำได้จากข้อมูลเดิม. ห้ามเติมช่องที่มีเนื้อหา ควบ boundary ที่ตก หรือซ่อม provenance ด้วย bounds. รักษา unknown envelope แยกจาก leaf และเก็บการจำแนกแต่ละตำแหน่ง.

ตรึง oracle ใน `tests/test_thai_pilot_neutral_source_coverage.py`. เทียบ full กับ significant path ข้าม direct STATE, licensed READ/THEME และ MOVE/ORIGIN โดยคง view, owner lineage, Frame, cue และ argument เดิม. Expected delta คือช่องว่างที่ยืนยันว่าเป็น layout ผ่าน C และ assertion ที่มีหลักฐานครบได้ grant. Invariants คือ partition ครบ NFC, RAW mapping ราย component, unknown และ polarity เดิม, scope เดิม และไม่มี Realizer call เมื่อ prerequisite ตก. Negative controls ครอบ content/cue/lexical tail ที่ถูกตัด, claimed operand, malformed origins, foreign evidence และทั้งสอง Candidate orders. [Normative Exact Wire B-07–B-09](../docs/thai-pilot-normative-exact-wire-test-contract.md)

ตรวจ PyBot revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ผ่าน HTTPS เฉพาะ normalization. ซอร์สแยกข้อความที่เก็บตำแหน่งจากรูปที่ผ่านการปรับ และคง punctuation ในเส้นทางที่ต้องใช้. ใช้หลักการแยกชั้นใน Pilot. กติกา coverage ใช้ TextView และ authority ของโครงการเอง. อ้าง UAX #15 สำหรับ canonical ordering และใช้ผล Unicode ที่ Python ในเครื่องรายงานเป็นเกณฑ์ของ replay. [PyBot normalization](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py) · [Unicode UAX #15](https://www.unicode.org/reports/tr15/tr15-58.html#Description_Norm)

## RED ก่อนแก้ Experimental Pilot

Guarded `python3 -B - new` (named `unittest` loader) ได้ 2 PASS / 6 FAIL methods, 9 PASS / 12 FAIL subtests, 0 ERROR/SKIP, exit 1. SHA-256 ของ oracle ที่ตรึงคือ `4139142d4dc09fe591decb01d8fd0b49981de9b44069f9abb49378d2e184b338`. รอบตรวจ harness ก่อนหน้านี้มี 9 Errors เพราะอ่าน reason string ผ่าน `.code`. แก้ accessor ก่อนเก็บ RED โดยคง expected reason codes.

| Method / arm | ผล RED ที่ตรวจจริง | Oracle |
| --- | --- | --- |
| `test_layout_between_lexical_spans` · single, multiple, leading, trailing (4) | `S=REJECTED, C=REJECTED, INCOMPLETE_LEXICAL_PATH` | S/C และ combined admission ACCEPTED |
| Method เดียวกัน · internal fragment, both sides reverse, neutral punctuation (3) | `S=ACCEPTED, C=REJECTED, SOURCE_GAP` | S/C และ combined admission ACCEPTED |
| `test_component_origins_with_layout_and_reordering` | C REJECTED บน control ก่อนถึง mutation | C ACCEPTED บน control และ INVALID_COMPONENT_ORIGIN เมื่อสลับ RAW origins |
| `test_shared_raw_group_can_be_closed_by_unresolved_leaves` | SOURCE_GAP ก่อนถึง shared-group assertions | C ACCEPTED พร้อม UNAVAILABLE ราย leaf ใน closed group |
| `test_content_and_boundary_cannot_disappear` · boundary overlap | C REJECTED ด้วย SOURCE_GAP ที่ space ก่อนถึง cue | C REJECTED ด้วย SOURCE_CLASSIFICATION_CONFLICT |
| `test_space_owned_as_operand_is_not_neutral` · retained / omitted (2) | C ACCEPTED / SOURCE_GAP | C REJECTED ด้วย SOURCE_CLASSIFICATION_CONFLICT ทั้งคู่ |
| `test_arbitration_keeps_covered_owner_in_both_orders` · AB / BA (2) | UNSUPPORTED, unknown `[8,12)`, plan UNSUPPORTED | PARTIAL, unknown `[0,16)`, ACKNOWLEDGE_SCOPED |

Frozen targeted RED 0/4 methods, 10 PASS / 8 FAIL subtests, exit 1. Report C เป็น SOURCE_GAP ทั้ง 8 แขน. Frozen S2 43/91 และ Broad 379/460 methods ตรงกับ TASK-022F. [Exact method และ subtest mapping](POST_REPAIR_FAILURE_MAPPING.md#frozen-s2--48-methods)

## Source Coverage ก่อนและหลัง

**ก่อน TASK-022G · Experimental Pilot บน checkout ที่ใช้รัน RED**

```mermaid
flowchart LR
    Use["Issued path · หลักฐานและเจ้าของเดิม"] --> C["Source Coverage · เดิน offset บน NFC"]
    Text["TextView · ข้อความต้นฉบับและ RAW/NFC"] --> C
    C -->|มีช่วงที่ path เว้น| Repair["Deletion witness · หาหลักฐานการลบ"]
    Repair -->|ไม่มี deletion witness| Gap["SOURCE_GAP · ปฏิเสธ coverage"]
    Repair -->|ตรวจ deletion ผ่าน| C
    C -->|ลงบัญชีครบ| Gate["Admission · ตัดสินสิทธิ์ก่อน Arbitration"]
```

**หลัง TASK-022G · Implemented and integrated ใน Experimental Pilot**

```mermaid
flowchart LR
    Use["Issued path · หลักฐานและเจ้าของเดิม"] --> Validate["Source validation · ตรวจ TextView และ components"]
    Text["TextView · ข้อความต้นฉบับและ RAW/NFC"] --> Validate
    Validate --> C["Coverage ledger · จำแนก lexical, unknown, cue, whitespace และ punctuation"]
    C -->|coverage ผ่าน| Gate["Admission · ตัดสินสิทธิ์ก่อน Arbitration"]
    C -->|coverage ตก| Reject["Rejected check · คง local S ที่ผ่าน"]
    Gate --> Arb["Arbitration · จัดกลุ่มและเลือกเจ้าของ"]
    Arb --> B1["Selected admission · ทวนหลักฐานและ ledger ของเจ้าของที่เลือก"]
    Text -.-> B1
    B1 -->|ผ่าน prerequisites| Grant["Publication Grant · ส่ง exact Frame ให้ Realizer"]
    B1 -->|prerequisite ตก| Deny["ABSTAIN · คง verdict, unknown และหลักฐานที่ผ่าน"]
```

`source_coverage()` เทียบ view กับ canonical recomputation ก่อนจำแนก. เดินจาก NFC offset 0 ถึงท้ายข้อความ. ช่องว่างแนวนอนต้องอยู่ระหว่างตำแหน่งที่ path คงไว้และไม่ทับ component ที่ใช้เป็น operand หรือ cue. Deletion witness ของ spelling ใช้ได้ตามขอบเดิมเมื่อพิกัด, surface และ RAW mapping ตรง. `_assessment_clause()` ใช้เงื่อนไข layout เดียวกันสำหรับรอยต่อภายใน STATE แล้วตรวจ exact lexical identity และ slots. B ยังคงทดสอบ cue, endpoints และ boundary license. Planner ใช้ known owner, verdict และ grant ตาม Exact Wire เดิม. [Coverage](../experiments/thai_pilot/evidence_validation.py) · [B1 Admission](../experiments/thai_pilot/assessment_binding.py) · [Planner](../experiments/thai_pilot/planner.py)

## ตารางจำแนก Neutral และ Unknown

| ตำแหน่งใน TextView | Coverage | เงื่อนไข |
| --- | --- | --- |
| Leading/trailing whitespace ที่ normalization trim | RAW layout | ลงบัญชีช่วง RAW จากข้อความจริง. NFC offsets ของส่วนที่เหลืออิง RAW เดิม. |
| ช่องว่างแนวนอนระหว่าง lexical spans ภายใน STATE หรือ fragment หรือรอบ cue | `WHITESPACE` | Neutral เมื่อ source slice เป็น whitespace แนวนอนและไม่มี component อ้างทับ. ลงบัญชีได้ทั้งเมื่อคง SPACE edge และเมื่อ path เว้น. |
| Line separator ที่มี edge | `STRUCTURAL_CUE` | คงใน ledger. ช่องที่ตัดออกแล้วไม่มี witness ตก `SOURCE_GAP`. ความเป็น boundary ยังต้องได้ B license. |
| Punctuation ที่ construction คงเป็นท้ายวลี | `PUNCTUATION` | คง edge และพิกัด. การละ punctuation ทำให้ coverage ตก. เครื่องหมายคำถามอยู่ในกลุ่ม cue ตามกติกาเดิม. |
| Cue ของ independent assessment | `BOUNDARY` | ใช้ exact Relation และ edge ของ owner. การทับกับ unknown ใน typed assessment fragment ตก `SOURCE_CLASSIFICATION_CONFLICT`. |
| Unknown/OOV และส่วนที่ยังตีความไม่ครบใน fragment | `UNKNOWN` | ต้องคง content edges ใน unknown inventory. ภายใน envelope อาจมี layout และ punctuation leaf ตามโครงสร้าง. การตัด lexical content ยังตกแม้ span ที่เหลือถูกต้อง. |
| Grounded lexical content และ spelling deletion ที่มี witness | `GROUNDED_LEXICAL` | ต้อง resolve กับ path หรือ edit ที่ออกให้ path เดิม. |
| พื้นที่ที่อ้างเป็น operand แต่มีเฉพาะ whitespace | ปฏิเสธ | `SOURCE_CLASSIFICATION_CONFLICT` สำหรับทั้ง retained และ omitted SPACE. |

## RAW/NFC Verification และ Partial Understanding

- Ledger oracle เดิน leaf intervals ต่อกันจนสุด NFC และรวม `raw_layout` กับ `raw_origins` ของทุก leaf จนครบ RAW. เปรียบเทียบ classification และ origin ต่อ code point ของ full กับ significant path ข้าม STATE, THEME, ORIGIN, punctuated tail และสองทิศ clause. Unicode canonical reorder ใน «ปุ้ม» ให้ NFC «ปุ้ม» โดย origins ใน probe เป็น (26), (28), (27) และ mapping `COVERING`. ช่วง SPACE สองตำแหน่งให้ `EXACT` ที่ RAW (5), (6). สลับ origins ของ SPACE สองตัวแล้ว bounds และ mapping ของช่วงรวมเท่าเดิม แต่ C คืน `INVALID_COMPONENT_ORIGIN`. [Tests](../tests/test_thai_pilot_neutral_source_coverage.py)
- Synthetic geometry จาก RAW `U+0344` มีสอง NFC leaves ผูก RAW index 2 ร่วมกัน. Mapping ราย leaf เป็น `UNAVAILABLE` ตามธรรมชาติ. Closed group เป็น `COVERING` และ ledger ยังเก็บ leaf ทั้งสองเป็น unresolved. ตัดหนึ่ง leaf แล้ว C คืน `SOURCE_GAP`. B และ assessment slots ใช้ component ที่มี mapping สำหรับ scope ที่ยืนยัน. [TextView mapping](../experiments/thai_pilot/orthography.py) · [RAW/NFC Contract](../docs/thai-pilot-independent-proof-contract.md#rawnfc-contract)
- ใน AB และ BA ของ valid stripped owner กับ owner ที่ตัด lexical tail ตัว valid ถูกเลือกและคง unknown เดิม. Planner ทวน C และเรียก Realizer ครั้งเดียวด้วย Frame ของ owner ที่เลือก. Forced projection ที่ตัด content หรือมี foreign evidence คง verdict `PARTIAL` และไม่เรียก Realizer. กรณี C ตกหลัง provenance ผ่านยังอ่าน local S ที่ยืนยัน Frame เดิมได้. [Tests](../tests/test_thai_pilot_neutral_source_coverage.py)

## Frozen S2 Compatibility

ทั้งสี่ methods ผ่านหลังซ่อม. Positive arms ที่หายเพราะ SPACE กลับเป็น `ACCEPTED`. Negative overlap และ foreign-cue arms ผ่าน oracle เดิม.

| Frozen method | Exact subtest arms ที่ฟื้น | RED → GREEN |
| --- | --- | ---: |
| [`CacheNestedGrammarTests.test_gcx_b01_partial_boundaries_keep_unknown_contents_in_both_directions`](../tests/test_thai_pilot_r36_s2_cache_nested.py#L250) | `route='isolated parent sequence'` สำหรับ «เขาไม่ดี. ผมไปร้านกาแฟมา» และ «ผมไปร้านกาแฟมา. เขาไม่ดี» ทั้ง variant เว้น 1 SPACE และ variant มี 2 SPACE ที่ขอบ RAW กับหลังจุด | 4 FAIL → 4 PASS |
| [`CacheNestedGrammarTests.test_gcx_b02_reverse_boundary_b1_rejects_overlap_and_equal_span_foreign_cue`](../tests/test_thai_pilot_r36_s2_cache_nested.py#L292) | `fault='control'` | 1 FAIL → 1 PASS |
| [`GrammarCompositionTests.test_gc_c01_public_and_isolated_argument_composition`](../tests/test_thai_pilot_r36_s2_grammar_composition.py#L390) | `route='sequence probe before B1'`, `reverse=False` และ `reverse=True` | 2 FAIL → 2 PASS |
| [`Milestone3Tests.test_m3_b01_b1_rejects_cue_used_as_unresolved_reference_evidence`](../tests/test_thai_pilot_r36_s2_milestone3.py#L96) | `admission='ACCEPTED'` | 1 FAIL → 1 PASS |

[Frozen-01 และ Frozen-02 พร้อม exact inputs](POST_REPAIR_FAILURE_MAPPING.md#frozen-01) · [ผล Audit TASK-022F](POST_REPAIR_REGRESSION_ATTRIBUTION_AND_COMPATIBILITY_AUDIT.md)

## GREEN และ Broad Regression

CPython 3.14.8, Unicode 16.0.0, macOS 27.2.1 (26B131), Darwin arm64. รันแต่ละกลุ่มใน fresh process ด้วย `python3 -B - <suite>` และ `unittest.TestLoader.loadTestsFromNames()`. Final replay ใช้ `PYTHONHASHSEED=0`. Audit hook กัน file writes, restricted paths, subprocess และ socket connection. นับ method ที่มีทั้ง FAIL กับ ERROR เป็น ERROR และแยก method/subtest. Suites ทับกันจึงใช้ denominator รายแถว.

| Suite / selection | Methods PASS / FAIL / ERROR / SKIP | Subtests PASS / FAIL / ERROR | Failure / Error / Skip records | Exit |
| --- | ---: | ---: | ---: | ---: |
| TASK-022G · `tests.test_thai_pilot_neutral_source_coverage` | 8 / 0 / 0 / 0 | 21 / 0 / 0 | 0 / 0 / 0 | 0 |
| Frozen targets · สี่ methods ในตาราง | 4 / 0 / 0 / 0 | 18 / 0 / 0 | 0 / 0 / 0 | 0 |
| Frozen S2 · current checkout replay 9 modules | 47 / 33 / 11 / 0 | 295 / 58 / 30 | 67 / 34 / 0 | 1 |
| Normative Exact Wire · `tests.test_thai_pilot_normative_exact_wire` | 18 / 0 / 0 / 0 | 97 / 0 / 0 และ 9 BLOCKED_DEPENDENCY | 0 / 0 / 0 general | 0 |
| [P0-F02](../tests/test_thai_pilot_r36_s2_p0_contract_closure.py#L30) · exact bare route | 1 / 0 / 0 / 0 | 6 / 0 / 0 | 0 / 0 / 0 | 0 |
| [SAP-K02](../tests/thai_pilot_semantic_admission_audit.py#L200) · complement permission | 1 / 0 / 0 / 0 | 4 / 0 / 0 | 0 / 0 / 0 | 0 |
| Grammar Composition · `test_thai_pilot_r36_s2_grammar_composition` | 18 / 9 / 0 / 0 | 101 / 14 / 0 | 15 / 0 / 0 | 1 |
| Cache Provenance · `test_thai_pilot_r36_s2_cache_nested` + GC-I01 | 8 / 1 / 0 / 0 | 46 / 2 / 0 | 2 / 0 / 0 | 1 |
| Shared PARTIAL · `test_thai_pilot_r36_s2_shared_partial_ownership` | 3 / 3 / 1 / 0 | 5 / 4 / 0 | 5 / 1 / 0 | 1 |
| R35 · `test_thai_pilot_r35` | 10 / 0 / 0 / 0 | 45 / 0 / 0 | 0 / 0 / 0 | 0 |
| Publication และ Session Isolation · `PublicationRecoveryTests` + `test_session_foundation` | 20 / 0 / 0 / 0 | 81 / 0 / 0 | 0 / 0 / 0 | 0 |
| S1-A02 · 3 methods ที่ขึ้นต้น `test_a02_` | 2 / 0 / 1 / 0 | 2 / 0 / 0 | 0 / 1 / 0 | 1 |
| Broad Regression without Git · 460-method replay | 383 / 46 / 28 / 3 | 1,771 / 94 / 60 | 104 / 65 / 3 | 1 |

Broad ตรง selection TASK-022F. ใช้ modules `tests/test_thai_pilot*.py` ยกเว้น Normative, TASK-022G และสอง subprocess methods คือ `R10Tests.test_cli_default_and_toggles` กับ `R12Tests.test_cli_import_and_local_supplement`. เพิ่ม `tests.thai_pilot_semantic_admission_audit`, `tests.test_conversation_publication.PublicationRecoveryTests` และ `tests.test_session_foundation`. Frozen S2 ใช้ modules ท้ายชื่อ `cache_nested`, `evidence_repair`, `final_integrity`, `grammar_composition`, `milestone2`, `milestone3`, `partial_multiframe`, `phase1`, `shared_partial_ownership` ภายใต้ `tests.test_thai_pilot_r36_s2_`. SHA-256 ของ sorted method IDs ที่คั่นด้วย LF ตรงกับ TASK-022F ทั้ง Frozen (`f8db17bbc3243029706f7f1225ecbb11c8a927863b3f27344f52f09cd58f60dc`) และ Broad (`b6cb056a203e47243290cdf7358894c637e67ee79565a846cebacaca2cdc1dcf`). [Baseline และผลราย record](POST_REPAIR_REGRESSION_ATTRIBUTION_AND_COMPATIBILITY_AUDIT.md#1-scope-และผล-replay)

เทียบ method ID, subtest ID และ outcome กับ pre-change replay. Frozen และ Broad มีผลต่างเพียง 8 failure records ที่ฟื้น. Frozen เหลือ 44 non-PASS methods ในแผนที่เดิมเมื่อหัก 4 methods ที่ซ่อม. Broad เหลือ 77 non-PASS methods และ 172 records รวม 3 historical S1 skips. Frozen incompatibilities นอกมติเดิมและ Broad-only records ยังใช้ attribution ใน TASK-022F. [Failure mapping](POST_REPAIR_FAILURE_MAPPING.md)

### Unexpected failures ระหว่างพัฒนา

Final replay มี **0 new failure/error/skip records**. การลองขยาย guard เรื่อง boundary/unknown overlap ไปทุก legacy route ทำให้ Broad ชั่วคราวเหลือ 378/460 methods และมี 9 failure records ใหม่ (exit 1). ยกเลิกการขยาย guard แล้วรันชุดเดิมซ้ำ. ทั้ง 9 records กลับมาผ่าน. รายการเหล่านี้เป็น regression ของ trial ระหว่าง TASK-022G.

| Trial method | Failure records |
| --- | ---: |
| R27 `test_optional_unknown_does_not_block_independent_goal` | 4 |
| R27 `test_resource_only_complete_partial_and_ambiguous` | 2 |
| R27 `test_same_unresolved_place_with_different_intents` | 1 |
| R30 integration `test_competing_readings_and_scope_controls` | 1 |
| R31 `test_independent_partial_reuses_direct_report` | 1 |

S1-A02 baseline มี `ValueError: not enough values to unpack (expected 1, got 0)` เมื่อ fixture ไปไม่ถึง semantic-key call ตรงกับ TASK-022F. Probe แยกด้วย `python3 -B -` สองรอบแรกเลือก path แรกที่ lexer enumerate แต่ path นั้นไม่ถึง registration จึง assert ตก (exit 1, semantic keys 0). รอบที่ยืนยันเลือกทางอ่านที่ตรงกับ native positive control จาก lattice รอบใหม่แล้วจำลอง required limit หลัง path นั้น. ได้ semantic key 1, `EXACT`, limit true, attempts 1, `ABSTAIN/INCOMPLETE`, selected 0, Realizer 0, diagnostic Lexemes 0 และ Candidates 0 (exit 0 ตาม oracle ตรวจยืนยัน defect). Search-budget diagnostic retention ยังเป็นช่องว่างเดิม.

## Remaining Foundation Gap Register

| Gap | สถานะหลัง TASK-022G |
| --- | --- |
| Frozen compatibility | 14 methods ในกลุ่ม historical/normative conflict เดิมยังรายงาน non-PASS. มติ Owner ครอบคลุม exact bare F02 arms และการแยก lane. อีก 2 nonbare arms ในกลุ่มดังกล่าวกับอีก 30 methods จากกลุ่ม provenance ต้องการ adjudication ตามแผนที่. |
| Typed diagnostic codec และ historical artifact | 7 codec cases กับ 2 historical cases คง `BLOCKED_DEPENDENCY` ใน Normative. Historical artifact คง `HISTORICAL_BASELINE_NOT_REPRODUCIBLE`. |
| S1-A02 search-limit retention | งดสรุปได้ตามสัญญาและยังทำ diagnostic evidence ที่รับแล้วหาย. |
| Native role-free opaque endpoint และ paragraph | `NOT_VERIFIED`. ต้องมีหลักฐาน grammar/endpoint และ Owner policy. Layout repair ใช้กับ construction ที่ได้รับอนุญาตแล้ว. |
| Legacy fragment envelopes | บาง non-assessment routes ยังใช้งาน historical unknown envelope ที่ครอบ cue. งานนี้คงพฤติกรรมตาม oracle เดิม. การเปลี่ยน schema/semantics ของ legacy routes ต้องอยู่ในขอบที่อนุมัติแยก. |
| Owner checks | Owner Full Suite, remote CI, clean clone, cross-platform replay, concurrency และ held-out/human evaluation ยัง `NOT_TESTED` ในรอบนี้. |

## SHA-256, File Mode และ Symlink Integrity

รัน `python3 -B -` ใช้ `lstat` กับรายการใน `thai_ai/`, `experiments/`, `tests/`, `scripts/`, `datasets/`, `docs/`, `reports/`, `.github/` และไฟล์โครงการที่ root. Inventory เก็บพาธ, permission mode แบบ octal, ชนิดไฟล์ และ SHA-256 ของ bytes หรือ target สำหรับ symlink. ข้าม caches และพื้นที่ส่วนตัว. ตรวจ 371 → 373 paths, ไฟล์เดิมตรง 367 paths, แก้ 4, เพิ่ม 2, ลบ 0, เปลี่ยน mode 0 และพบ symlink 0 ทั้งสองรอบ. ไฟล์ที่แก้และเพิ่มเป็น `0644`. ย้อนเฉพาะรายการแก้ที่ตั้งใจใน DESIGN.md ในหน่วยความจำแล้วได้ SHA-256 ของไฟล์ก่อนเริ่มงานตรงทุกไบต์.

| ไฟล์ที่เปลี่ยนหรือเพิ่ม | SHA-256 ก่อน | SHA-256 หลัง |
| --- | --- | --- |
| `experiments/thai_pilot/evidence_validation.py` | `1bfa5c37f474546ca9e14c4de18056c8a0182574b2840e8ca0772fc0484cb6d5` | `80d10e3b3add5211bb7a99da6ea0af09b8bb498e8783be7fa57021bc6c99516b` |
| `experiments/thai_pilot/assessment_binding.py` | `f21289ef43a8f82352b3f4bb86d68afbaff95ecf71ced793aa92a4b51dff375f` | `0bc25a9fe5811f93f9718eb6d069655a47b850cf91f7faf479cfc44fb3e2c138` |
| `README.md` | `19b369aeed0ee4edc14b5c1cc4801c3105b2f9c14a62ac801960d6f20b8b7b52` | `f779595115c8e0637b100cf8b207c583b8964c890dd9d548e923516e03403c6d` |
| `DESIGN.md` | `12b48067ae95768b1b646ca8ee6736055f530b8d2e0eea8fd86f10cef5ffdaa7` | `013171b524f717a97aa7c8d53644a2723399e026b6c3c660a4c3b878698ec0d9` |
| `tests/test_thai_pilot_neutral_source_coverage.py` | เพิ่ม | `4139142d4dc09fe591decb01d8fd0b49981de9b44069f9abb49378d2e184b338` ตรงกับ RED |
| รายงานฉบับนี้ | เพิ่ม | แยกจาก digest ของ inventory เพื่อเลี่ยง self-reference |

SHA-256 สำหรับกลุ่มด้านล่างใช้ compact sorted UTF-8 JSON รูป `{path: [mode, kind, sha256_or_target]}`. protected paths มีค่าเท่ากันทุก field ก่อนและหลัง. Digest รวม 372 paths โดยแยกรายงานฉบับนี้คือ `6557816b3b2aa92ba964976955005cf99c9c8b6fe9600f5909e0f63106c57941`.

| Protected group | Paths | SHA-256 manifest |
| --- | ---: | --- |
| Production Runtime | 24 | `f44c106afb00f41d433a4f22b522fdfb320842ec29ebeb026bd3c8b38b448463` |
| Knowledge Resources | 28 | `70bcacedbc2e4c80a330576858496f3d5528076b262a9cd265e808feee8c01dd` |
| Frozen S2 | 13 | `a109926f02ecc571813ebe38fddcff0b098192bda97e5371820f96074c3219bc` |
| Frozen S1 | 4 | `df9fd34efa3691a987ca476e3ff4fff6d29098d064fafdba42347bede65ecc49` |
| Existing test modules และ oracles | 93 | `5cd10b92c5c809e00f7fbee0a2d73fd30b36b97b7ed85d608a21f35928be26a2` |
| Normative Exact Wire และ Source Coverage | 4 | `83e73ed1d60d2e312e16ec4b0741f6b8cade78940a6e553b7bf25e608ed01443` |
| Datasets และ dependency pins | 7 | `d56603bb5dda012d3669f9f5726bcae6f09d64ca2fb6651d547c1f474cb9a795` |

## Documentation Closing Gate

- Static review ด้วย `python3 -B -` ผ่าน 7 เอกสาร, 834 local links/anchors, 6 Mermaid flowcharts / 90 edges, README shell syntax 3 blocks ด้วย `bash -n` และ compile README Python examples 3 blocks กับไฟล์ Python ที่เปลี่ยนหรือเพิ่ม 3 ไฟล์. Exit 0, documentation issues 0. ตรวจทิศทางและขอบเขตของเส้นทาง Mermaid กับ code สำหรับ preflight, selected admission และ publication. การ render จริงยัง `NOT_TESTED`.
- ตัวอย่าง README Python API ทั้งสามและ native PARTIAL สองทิศผ่านด้วย `python3 -B -` (exit 0). `python3.14 --version` และ `./.venv/bin/python -B --version` ให้ 3.14.8 (exit 0). `./.venv/bin/python -B -m pip check` คืน exit 0 และ `No broken requirements found.` พร้อมคำเตือนว่า pip cache ใช้ไม่ได้. Pilot CLI standalone และ `--multi-turn` เริ่มได้และออกผ่าน `/exit` (exit 0 ทั้งคู่). ใช้ venv ที่มีอยู่. Fresh installation, Production interactive PTY, Linux และ Windows ยัง `NOT_TESTED`.
- Full Suite ของ Owner มี tests ที่ถึง Git จึงใช้ verified named suites สำหรับ agent gate. ผล commit/push, Remote CI และ Merge รอหลักฐาน Owner. ขั้นถัดไปคือ independent review ของ repair รอบนี้.
