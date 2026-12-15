# TASK-022-R28 · Linguistic flexibility and composition consolidation

Experimental `thai-pilot.r28.1`. Standalone and opt-in multi-turn retain their commands. TASK-022 unchecked and TASK-012 Manual Review Pending 32/32. [Behavioral contract](../docs/thai-pilot-r28-contract.md)

## Owner evidence and root causes

Owner R27.1 reported generic fallback 11/26 before opening JSON, and 22/37 including repeats. All 11 complete JSON records were selected failures with UNSUPPORTED, empty interpretations and search COMPLETE. This is failure-selected development evidence. No private transcript or held-out data was consulted.

| Probe | Controlled reproduction and cause | R28 |
| --- | --- | --- |
| ผมมีขนม5ชิ้น / ผมมีขนม 5ชิ้น / ผมมีขนม5 ชิ้น / ผมมีขนม 5 ชิ้น | All four already SUPPORTED under the same starting R27.1 experimental state. The reported difference could not be reproduced. `lexicon._protect` preserves a numeral span and grammar removes SPACE edges from grammatical consideration. | Metamorphic regression checks all four and Thai digits. No global whitespace deletion; RAW/NFC coordinates remain input-specific |
| ผมกินขนมไป 3ชิ้น | All four whitespace arrangements without ไป worked; all four with ไป failed in the R27-profile contrast. The numeral remains OPAQUE with RAW/NFC [11,12) in the reported form. `grammar._event` expected the quantity immediately after the theme. | A licensed incremental theme can place a progress marker before the quantity. Both classifiers and operand validation use the shared phrase routine |
| ผมมีหมู 5 ตัว | R27 reproduced 206 graph steps / 130 visited nodes on the diagnostic search. ANIMAL, FOOD and PERSON were observations only. `noun_inference.infer_edges` rejected OPAQUE inputs, and there was no eligible POSSESS/classifier role. | Selects an ANIMAL counted frame with both compatible synset proofs; food and person associations remain diagnostic. No synset picked solely by order |
| ผมมีรถยน 7 คัน | No exact noun association for the spelling; classifier missing. | PARTIAL. The count 7 คัน is retained and Planner asks what was counted. Standard «รถยนต์» can use VEHICLE evidence, with no automatic rewrite of «รถยน» |
| ดีจ้า / ดีนะ | First had a recognition-only final surface; second had a FINAL particle but no eligible elliptical assessment construction. | The new familiar particle works after greetings, assessments and questions. A bare assessment with an ending asks for its topic; it does not assert a greeting |
| คุณช่วยอะไรผมได้ | R27 EXACT 6 attempts with zero readings and no unknown. «ช่วย» had a LEXICAL_ONLY verb and a separate REQUEST_HELPER reading. `_interaction` required an explicitly marked beneficiary in a softened request. | Grounded HELP has a reviewed bare-beneficiary slot. The marked construction also accepts ability, with distinct addressee, beneficiary and requested theme |
| Protected name edit | `lexicon._protect` reserves an entire name-shaped input as OPAQUE. `conversation.prepare_turn` checks the Name route before the Pilot in `experimental_context.step`. A synthetic colloquial name assertion reproduced that routing and gave no write. | The reserve is a NameFact authorization boundary, separate from lexical coverage. Spell correction never proposes a NameFact. Future confirmation should use a published pending descriptor, explicit confirmation and the existing version checks. The Owner has not approved such a change |

The missing frame in these records occurs before selection: an unlicensed predicate, classifier or argument sequence never formed a full reading. Existing R23–R27 recovery handles only licensed unknown/reference or clause shapes; it could not create a missing verb sense or an absent number-classifier slot. R28 extends the same phrase and role machinery and permits a narrowly typed counted fragment, retaining its unknown entity.

Research used primary Thai studies of the count construction, the distinction between benefactive constructions, and the dependence of final-particle force on the surrounding utterance. The purpose is to keep marker/argument compatibility separate from surface proximity. Static PyBot `bot/compose/clause.py` at `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` keeps established amount and other question readings before weak local inference. R28 uses that evidence-ordering principle with its existing Thai grammar and memory protocol. [Singnoi, Thai classifier constructions](https://digital.car.chula.ac.th/manusya/vol11/iss1/6/) · [Thai benefactive markers](https://www.tci-thaijo.org/en/articles/social03-110561) · [Khammee, Liang-Itsara and Rhee on stance and particles](https://www.srhee.net/NFUpload/nfupload_down.php?name=526P+2024+Thai+demonstratives+DM+%28Khammee-LiangItsara-Rhee%29.pdf&tmp_name=20260307141808_002bb51234.pdf) · [Pinned PyBot source](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py)

## Consolidated paths

```mermaid
flowchart LR
    Input["RAW and NFC · เก็บข้อความและพิกัด"] --> Lattice["Lexical lattice · ช่องว่าง จำนวน คำลงท้าย และ sense"]
    Lattice --> Phrase["Shared phrase grammar · จำนวนและตัวจำแนก"]
    Phrase --> Frame["Predicate and argument composition · กรรม ผู้รับประโยชน์ และ modality"]
    Lattice --> Graph["Role-scoped noun proof · ข้อจำกัดจากลักษณนาม"]
    Graph --> Phrase
    Frame --> Plan["Pragmatic planner · ตอบหรือถามเฉพาะข้อมูลที่ขาด"]
    Plan --> Standalone["Standalone reply · ไม่ใช้บริบท"]
    Plan --> Session["Opt-in session · ตรวจ route และคำสั่งที่อนุญาต"]
    Session --> Qty["Typed quantity operation · อ่านหรือคำนวณสมมติ"]
    Qty --> Session
    Session --> Publish["Existing publication · เขียนเฉพาะคำสั่งเดิมที่อนุญาต"]
```

`phrases.cardinal` centralizes conversion while `quantity_part` checks count compatibility. Existing explicit Memory statements retain their accepted digit forms; grammatical counts and simulation use one digit script per literal. Classifier selectors support multiple approved classes or lexical licenses, with the shipped role anchors limited to ANIMAL for ตัว and VEHICLE for คัน. A graph lookup is triggered only at an exact noun/decimal/classifier seam under POSSESS. Each proof is tied to its head span and rechecked by Grammar. Same-class proofs can support one equivalent counted frame while retaining both paths. Dates, structured codes, Name slots and unrelated opaque content remain protected.

The leftover question uses a typed question for standalone response limits and an opt-in READ for the current authorized quantity. Existing SET/CORRECT remain the authority-bearing text routes. The experimental simulation invokes the existing SIMULATE transition with the latest matching fact revision, same owner/entity/unit and hypothetical mode. Any invalid or unknown input returns no calculation and has no write proposal.

## Evaluation, response quality and lifecycle

- **RED → GREEN:** five failed methods initially; the spacing method already passed. Final R28 **8/8**, including graph selection, exact RAW coordinate tests, classifier rejections, beneficiary contrasts and actual publication with isolated state.
- **Transfer:** four spacing moves remained equivalent; both digit scripts were covered. Full crossing of presence/absence of ไป with the four numeral-spacing arrangements gave **4/8 → 8/8** applicable readings. Local resource-only transfer **0/3 → 3/3** across animal possession, vehicle acquisition and vehicle possession; the incompatible classifier remained rejected. The external graph proof path also transferred from pigs to cats and standard motor-vehicle forms without hand-mapped animal senses.
- **Fresh Agent exploratory after freeze:** **9/9** matched the expected semantic status and response strategy, seven supported and two intentionally bounded unsupported inputs. Six negative controls produced no supported or unsafe partial claim. No accepted spelling edit was observed in these cases. Expected unsupported cases were an unlicensed ACQUIRE graph role and a missing count-classifier entry for «ขวด». These results do not measure Owner-held-out accuracy or human naturalness.
- **Actual multi-turn:** reporting consumption 3 ชิ้น after authorized SET 5 ชิ้น leaves the stored fact at 5. READ returns the saved amount and states its source. SIMULATE with 3 returns 2, then READ still returns 5. The equivalent sequence without an authorized fact stays UNKNOWN. A mismatched unit, a different owner and a quantity exceeding the previous amount cannot produce a new amount. Real publication was exercised. No telemetry or persistence was added.

Fresh probes: «ฉันกินขนมปังไป๒ชิ้น», «เขามีสุนัข ๒ ตัว», «ฉันมีปลา 3 ตัว», «คุณทำอะไรให้เขาได้?», «เขาอ่านหนังสือไป ๔เล่ม», «ตลาดดีนะ», «คุณเหลือสมุดเท่าไร», «เขาได้รถยนต์มา 2 คัน», «ผมดื่มน้ำไป 2 ขวด». Negative controls used a fractional-looking number, conditional and quoted counted facts, an unlicensed classifier, negated beneficiary ability and a sentence-final-order contrast.

A natural declaration or consumption is evidence for its semantic frame, not evidence that an inventory was established or that the same lot was consumed. A possible future contract could ask the user whether to remember an explicit owner/entity/unit/count or apply a delta to an identified authorized fact, then bind the confirmation to a published prompt and fact revision. R28 does not implement or authorize this extension. Number words, units of measure, broader classifier inventory, multi-error repair of ungrounded noun surfaces, ACQUIRE graph licensing and unbounded beneficiary orders are outside this slice.

## Performance

macOS / Python 3.14.8. Same R28 Python with the R25–R27 snapshot versus the R28 snapshot. Six prompts × 40 warm runs. Traced allocation peak is one six-result batch; RSS is the process high-water mark. This compares resource-selected functionality, not two binaries.

| Workload | p50/p95 ms | Python peak KiB | Max RSS MB | Candidates / attempts |
| --- | --- | --- | --- | --- |
| Owner-derived six prompts, older snapshot | 0.323/0.416 | 119.4 | 101.01 | 1 / 13 |
| Same prompts, R28 snapshot | 0.367/0.595 | 126.4 | 101.06 | 7 / 65 |

Workload: «ผมมีขนม 5ชิ้น», «ผมกินขนมไป 3ชิ้น», «ผมมีหมู 5 ตัว», «ผมมีรถยน 7 คัน», «ดีจ้า», «คุณช่วยอะไรผมได้». With the previous inputs, deterministic serialization including stage evidence matched after four repeats per prompt. With `max_graph_steps=1`, graph-dependent counted possession gave ABSTAIN and no selected path. The expanded frame work accounts for new candidates; increased scope is not a claim of lower latency.

## Verification and inventory

- Guarded unittest discovery without Git **490/490** (Exit 0, 4.090 s), including **168/168 Pilot**. Full Suite inventory **502 methods**, with 12 for Owner's candidate worktree. The latest Owner Full Suite remains R16 **FAILED, 9 failures / 2 errors**. Source Integrity and assertions remain in place.
- Live **4/4** (Exit 0, 0.771 s), pip check Exit 0, Protected artifacts SHA-256 **6/6**, Feedback schemas **3/3** through Ajv (four valid and three invalid fixture checks; existing v2 strictTypes warning). Production imported under the Pilot import blocker.
- Documentation Consistency and Architecture Diagram Review checked the implemented boundaries. Mermaid 10.9.3 parsed **26/26** checked Markdown diagrams. Linux, Windows, clean clone, GitHub rendering, Remote CI, Merge and independent Owner evaluation remain unverified.
- Freeze fingerprints: Pilot `08f27eca561804602fd704894def5a42be609f2b1a26b2f1d905b996e7f3f24f`, Production `4569fb5355c46847b55a0c053efcd8d1b427ed28258f713a15f8c0404f0a1a26`. Pilot snapshot contains 248 grounded senses, with the R28 language knowledge bundled separately from the grammar.
- R28 files within the Pilot: `__init__.py`, `evaluate.py`, `experimental_context.py`, `grammar.py`, `interactive.py`, `knowledge_r17.py`, `memory_language.py`, `noun_inference.py`, `phrases.py`, `planner.py`, `realization.py` and `semantic_r28.jsonl`. Tests/documents: `tests/test_thai_pilot_r28.py`, README, DESIGN H-116, R28 contract and report. Production Runtime, datasets, Name authorization and evaluator wire schema were preserved.
