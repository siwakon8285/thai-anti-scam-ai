# TASK-022-R16 · WordNet Semantic Graph Integration

## Fresh exploratory oracle

ตรึง resource fingerprint `b78441d8921d9b36382f043a28dc87987ff46e2cf3e1879ba9d40a6c11dbb47c` ก่อนรันชุดนี้. ตัวอย่างสมมติของ Agent และ expected evidence ตามตาราง.

| ID | ข้อความ | ความหมายหรือการงดสรุปที่คาด |
| --- | --- | --- |
| F01 | เมื่อวานพ่อกินทุเรียน | EAT/ทุเรียน/PAST เลือกผลไม้ในช่องกรรม |
| F02 | แม่ใช้คอมพิวเตอร์ไหม | USE/คอมพิวเตอร์/CONFIRM และงดเดาการใช้ของบุคคลที่สาม |
| F03 | พี่จะไปสถานีตำรวจ | MOVE/สถานีตำรวจ และเก็บ modality ของแผน |
| F04 | เขาดื่มน้ำแร่แล้ว | รักษาสอง noun synsets และงดเลือก sense เฉพาะ |
| F05 | เขาดื่มน้ำมะนาว | รักษา association โดยงดเลือกกรรมที่ไม่มี DRINK anchor |
| F06 | เขาดื่มน้ำส้มไหม | รักษา orange juice กับ vinegar และงดสรุปว่าเป็นเครื่องดื่มชนิดใด |
| F07 | เสือกินแครอท | งดเลือก actor จาก association ว่าเป็นคนหรือสัตว์ |
| F08 | ผมดื่มโกโก้หรือกาแฟเย็น | งดเลือกเครื่องดื่มหาก grammar ยังรวมสอง inferred themes ไม่ได้ |
| F09 | แม่ชอบกาแฟเย็นไหม | งดใช้ DRINK anchor กับ PREFER โดยไม่มี slot policy |
| F10 | เรือข้ามฟาก | มี VEHICLE association ตาม taxonomy และไม่มี frame |
| F11 | ฉันไม่กินทุเรียนแล้ว | EAT/ทุเรียน/NEGATIVE โดยไม่สลับ scope |
| F12 | คุณกินข้าวหรือกล้วย | คำถามสองกรรม EAT และตอบตามขีดความสามารถโปรแกรม |
| F13 | เขาใช้กุญแจ | USE/กุญแจ เลือกอุปกรณ์แต่คง sense อื่นใน diagnostics |
| F14 | เธออ่านหนังสือและดื่มโกโก้ | งดเดา actor หรือเหตุการณ์จากกราฟเมื่อ clause composition ยังไม่ครบ |

## Post-index fresh oracle

หลังปรับ packed index ให้ traversal อ่านเฉพาะช่วง taxonomy ตรึง fingerprint `b717a8254ed9d9b1761d167187423a6abde9aac82dd15073d2e9801fc32f0f16`. ใช้ F01–F14 เป็น replay และตรึง G ก่อนรัน.

| ID | ข้อความ | ความหมายหรือการงดสรุปที่คาด |
| --- | --- | --- |
| G01 | น้องอยากดื่มโกโก้ | DRINK/โกโก้/DESIRED |
| G02 | พรุ่งนี้เราไปธนาคาร | MOVE/ธนาคาร/FUTURE เลือกอาคาร ไม่ยืนยันสถาบัน |
| G03 | คุณไม่ใช้กุญแจหรือเปล่า | USE/กุญแจ/QUESTIONED/NEGATIVE |
| G04 | ไฟ | หลาย noun senses และไม่มี frame; DEVICE เป็นเพียง association |
| G05 | เขากินแครอทและไปสถานีตำรวจ | งดสรุปเหตุการณ์เต็มเมื่อยังประกอบสอง inferred arguments ไม่ได้ |
| G06 | แม่ไปโรงพยาบาล | คง association และงดสรุป MOVE หากไม่มีทางเดินไป FACILITY anchor ที่เปิดใช้ |

## Provenance, License และ alignment

ตรวจ archive ทางการและสอง member ที่ Owner อนุมัติตรง SHA-256 ใน R15 ก่อนบันทึก. Archive SHA-256 `640db279c949a88f61f851dd54ebbb22d003f8b90b85267042ef85a3781d3a52`, noun data `489f145e0f68877c0be5bd0eb4117adaaac52f38f6204eb8d85dbe2158b614cc`, LICENSE `7731175a77952e259390b496fab905e57118b8d19ad3a8383c67eee724ff443f`. เก็บทั้งสองไฟล์ byte-exact คู่กันตามเงื่อนไขการคง copyright, statements และ disclaimer ในสำเนา. ดัชนีอนุพันธ์อยู่ใน RAM และคงที่มาใน relation records. Manifest เก็บ exact URL, member names และ notices. สร้างดัชนีซ้ำโดยใช้ byte-exact members แล้วรัน `python3 -B -m experiments.thai_pilot.noun_graph_import` เพื่อตรวจ asset และ digest. [Archive](https://wordnetcode.princeton.edu/3.0/WordNet-3.0.tar.gz) · [Official license](https://wordnet.princeton.edu/license-and-commercial-use) · [Manifest](../experiments/thai_pilot/third_party/princeton_wordnet/manifest.json)

Thai WordNet ใน OMW repository release v2.0 ใช้ offset ของ **Princeton WordNet 3.0**. R16 join เฉพาะ version และ POS คำนาม. [OMW alignment](https://omwn.org/omw1.html) · [WordNet format](https://wordnet.princeton.edu/documentation/wndb5wn)

| POS | Raw Thai IDs | Filtered R14 | Quarantined | Matched R16 | Unmatched in scope | Excluded by POS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| n | 57,047 | 57,043 | 4 | 57,043 | 0 | 0 |
| v | 9,366 | 9,366 | 0 | 0 | 0 | 9,366 |
| a | 4,828 | 4,828 | 0 | 0 | 0 | 4,828 |
| r | 2,109 | 2,109 | 0 | 0 | 0 | 2,109 |
| **รวม** | **73,350** | **73,346** | **4** | **57,043** | **0** | **16,303** |

นำเข้า **82,115 noun nodes** รวม **25,072** ที่ไม่มี filtered Thai lemma และ **213,228 original directed pointers**. Hypernym/hyponym อย่างละ 75,850, instance อย่างละ 8,577, member อย่างละ 12,293, substance อย่างละ 797 และ part อย่างละ 9,097. ข้าม lexical pointers 40,260 และ semantic pointers นอกชนิดที่เลือก 15,773. Validator ตรวจ byte offsets, POS, word slots, duplicates, references และ cycles ทั้งสองทิศของ taxonomy. Gloss อยู่ในต้นฉบับ; Runtime อ่าน source lemma เพื่อ validate anchor. Index SHA-256 `1999384d0edb95464a4c2ef9c5791ce0416b0e456d025eb178e719939baa3a45`.

## Inference และ coverage

- Packed graph แยกทางเดิน ancestor, descendant และ direct pointers. เดิน hypernym สำหรับ inference, เปิด instance ทางหนึ่งเมื่อ caller เลือก และใช้ part/member/substance แบบ direct. ใช้ edges ต้นทางทั้งสองทิศโดยไม่สร้าง reciprocal edges เพิ่ม. Derived paths และ project relations มี provenance แยก.
- เมื่อ R15 exact grammar และ spelling ยังอ่านไม่ครบ ให้ลอง exact Thai noun span ถัดจาก grounded head. Anchor อนุญาต role และ grammar ตรวจว่าตรง head, scope, modality และ polarity. จำกัดหนึ่ง inferred argument ใน direct clause. Graph-only nouns ใช้แก้สะกดหรืออนุญาตชื่อและตัวเลขไม่ได้. Project senses และ reviewed mappings คงทางอ่านเดิมก่อน.
- «เขากินทุเรียน» เลือก sense ผลไม้และเก็บ sense ต้นไม้ใน lookup. «น้ำอัดลม» มีสอง senses ที่เข้าช่อง DRINK จึง AMBIGUOUS. ถ้า sense แข่งขันอยู่ใน nutrient domain แต่เข้า anchor ไม่เท่ากัน ระบบงดอนุมานกรรม เช่น «น้ำส้ม» ที่อาจเป็น orange juice หรือ vinegar. ข้อกำกับ role จำกัด graph-only hypothesis; ภาษาอุปมาต้องมี grammar รองรับแยก.
- Grammar ของ D ตรวจ event เดียวกับกรรมสองตัวแล้วสร้าง QUESTIONED frames กับ ALTERNATIVE relation. E ตอบตามตัวเลือกกับความรู้ที่มี. หลาย predicates, หลาย inferred themes และ co-reference ยังมีข้อจำกัด. G02 «พรุ่งนี้เราไปธนาคาร» มี facility proof แต่ «เรา» เป็น UNKNOWN จึงไม่ผ่าน parse.
- ศึกษา PyBot reference revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` แบบ static สำหรับ exact evidence ก่อน inference. Alignment ข้ามภาษาใช้เป็นหลักฐานเชื่อมฐานคำและตรวจ usage/valency ด้วยภาษาไทยแยก. [PyBot lookup](https://raw.githubusercontent.com/huggingface/pybot/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L4692) · [Thai WordNet Construction](https://aclanthology.org/W09-3420/)

PyThaiNLP **60,965 forms**, Thai WordNet **82,499 lemmas / 95,512 associations**, project **211 forms / 202 grounded senses / 166 concepts / 21 relations**. ส่วนซ้ำ exact NFC: PyThaiNLP–Thai WordNet **12,986**, project–Thai WordNet **144**, project–PyThaiNLP **191**, ซ้อนทั้งสาม **142**. มี 9 verified anchors. Reachability ของ filtered Thai noun IDs / lemmas ตาม hypernym แบบไม่รวม instance:

| Anchor | Synsets / lemmas | Scope |
| --- | ---: | --- |
| FOOD | 948 / 1,288 | EAT |
| DRINK | 334 / 435 | DRINK |
| DEVICE | 1,955 / 2,411 | USE |
| FACILITY | 92 / 134 | MOVE |
| NUTRIENT_DOMAIN | 1,391 / 1,606 | Competing-domain guard |
| ANIMAL | 2,696 / 2,921 | Lookup |
| PLANT | 3,228 / 3,315 | Lookup |
| PERSON | 4,877 / 6,549 | Lookup |
| VEHICLE | 368 / 447 | Lookup |

Union ของ role anchors **3,329 synsets / 4,258 lemmas**. Demonstrated graph compositions **6/6** บนกรณีเป้าหมายใน ablation. Reachability วัด taxonomy; grammar ต้องตรวจเป็นรายข้อความ.

## Ablation และ Fresh

A ใช้ R15 E, B เพิ่ม lookup, C เพิ่ม graph role inference, D เพิ่มไวยากรณ์สองกรรม และ E ปรับคำตอบของ D. R15 baseline 3/4/9/7/12 ใช้คนละ workload. [Oracle ที่ตรึง](../docs/thai-pilot-r16-contract.md#paired-development-oracle)

| Targeted workload 16 ข้อ | A | B | C | D | E |
| --- | ---: | ---: | ---: | ---: | ---: |
| Complete frame/act | 0 | 0 | 6 | 8 | 8 |
| Partial | 3 | 3 | 1 | 1 | 1 |
| Ambiguous | 0 | 0 | 1 | 1 | 1 |
| Unsupported | 13 | 13 | 8 | 6 | 6 |
| Selected graph proofs | 0 | 0 | 6 | 6 | 6 |
| มี graph observations | 0 | 15 | 15 | 15 | 15 |
| False interpretation / accepted overcorrection | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

Proof ถูก role และ anchor **6/6**. บน parse D/E เดียวกัน คำตอบตรงเกณฑ์ **6/8 → 8/8** โดยแก้สอง alternative questions. RED เริ่ม missing graph module. Fixture «กล้วยไม้» เดิมรวม FOOD ของ substring «กล้วย» จึงตรวจเฉพาะ span เป้าหมาย. Canonical ของ edit R10 คือ `ไรได้`. Frozen R14 พบว่ารอบแรกเลือก orange juice ของ «น้ำส้ม» เร็วเกิน จึงเพิ่ม nutrient-domain guard โดยคง oracle เดิม.

Final Fresh F+G ได้ **8/20 full**, **8/20 appropriate abstention** รวม ambiguity ของ F04, **4/20 unsupported gaps** (F08/F14/G02/G05) และ false frame **0/20**. Replay 192 ข้อจาก R6–R15 รักษา core/response **190/192**. «คุณอ่านข่าวหรือหนังสือ» เพิ่ม alternative question และ «เขาอยากดื่มน้ำอัดลม» เปลี่ยนเป็น AMBIGUOUS โดยไม่มี frame ยืนยัน. เป็นผล Agent evaluation.

## Performance

`python3 -B -m scripts.experiments.pilot_noun_graph_benchmark A` และ `E` Exit 0. CPython 3.14.8 / macOS arm64, 50 warm sweeps, empirical p95 และ tracemalloc แยกช่วง.

| Workload | p50 ms A → E | p95 ms A → E | Allocation peak A → E | Max probes / visits E |
| --- | ---: | ---: | ---: | ---: |
| R15 fixed 16 | 0.147 → 0.240 | 0.225 → 0.421 | 17,483 → 64,469 B | 293 / 131 |
| R16 paired 16 | 0.145 → 0.296 | 0.302 → 0.496 | 17,298 → 99,490 B | 481 / 157 |

Raw noun asset 15,300,280 bytes และ packed arrays 2,379,984 bytes. โหลด ตรวจ และสร้าง noun index/anchors **389.83 ms**. Warm ancestor lookup ทุเรียน **42.72 µs**. Steady RSS **77.35 → 99.47 MB**, max RSS **78.14 → 103.30 MB**. แบ่งช่วง taxonomy แล้ว «แม่ใช้คอมพิวเตอร์ไหม» ลดจาก diagnostic limit 4,096 probes เป็น 210 โดยคง proof เดิม. งบ inference ต่ำคืน ABSTAIN. Inspection-only exhaustion คงคำอ่านที่ประเมินครบและแสดง graph_limited. Broad descendant query ที่งบ 64 probes คืน NounLimit ทั้งคำขอ.

## Interactive และ Owner evaluation

```bash
python3 -B -m experiments.thai_pilot
python3 -B -m experiments.thai_pilot.evaluate /path/to/owner.jsonl --protocol 3
```

PTY Exit 0 ยืนยัน selected path ของ «เขากินทุเรียน», competing paths ของ «เขาดื่มน้ำอัดลม» และคำตอบสำหรับ «คุณดื่มชาเย็นหรือน้ำชา». เก็บ RAW/NFC และแสดง lookup แยกจาก used proofs. แต่ละข้อความเริ่มจากบริบทว่าง.

Owner รันกับชุดภายนอกและส่งผลรวมตาม protocol 3. Receipt ตรึง runtime, resources, indices และเกณฑ์. Protocol 3 ให้คะแนน semantic fields, critical drift, accepted spelling และ strategy ตามสัญญาเดิม. Lexical coverage, proof paths และถ้อยคำเหมาะกับ rubric แยกหรือ protocol version ใหม่. เสนอพักการขยาย Pilot ให้ Owner ทดลองและประเมินก่อนรอบถัดไป. [Owner evaluation receipt](thai-pilot-r16-manifest.json) · [Protocol](../docs/thai-pilot-r9-contract.md#inspection-และ-owner-evaluation)

## Verification และไฟล์สะสม

- Pilot R7–R16 **83/83** รวม R16 6 methods. Regression ที่ไม่ใช้ Git **399/399** (4.285 s ในการตรวจ local), failures/errors/skips 0/0/0. Mandatory 50 conversations / 108 turns, Publication Lifecycle และ Name Memory ผ่าน. Production import guard **29/29**; Live **4/4** และ pip check Exit 0.
- Full Suite inventory **411 methods** (405 + 6). Development Runner 12 methods รอ Owner. Protected Datasets **6/6** และ frozen reports/contracts/oracles ตรง opening integrity. Feedback schemas **3/3**. Protocols 2/3 ผ่าน synthetic CLI fixtures.
- เพิ่ม Python 3 ไฟล์, runtime resources 4 ไฟล์, benchmark, tests, contract, report และ receipt รวม 12 ไฟล์. Pilot สะสม **23 modules / 17 resource files**. README/DESIGN และ 9 Pilot modules อยู่ใน scope. [ไฟล์สะสมถึง R15](thai-pilot-r15.md#verification-และไฟล์สะสม)
- Documentation Consistency และ Architecture Diagram Review เทียบคำสั่งกับ data flow จริง. GitHub rendering, Linux, Windows, Embedded, Clean Clone, Remote CI และ Merge เป็น `NOT_TESTED`.
