# TASK-022 · Snapshot Authority & Candidate Provenance Contract

**Proposed · สำหรับ Owner และ ChatGPT ตรวจรับ**

ขอบเขตคือ Experimental Thai Pilot ตั้งแต่ Knowledge Compiler จนถึง assessment Realizer. สัญญานี้เติมรายละเอียดด้าน snapshot ให้ [Independent Proof Contract](thai-pilot-independent-proof-contract.md) และ [P0 Snapshot Trace](thai-pilot-r36-s2-p0-fragment-contract.md#knowledge-snapshot-binding). การนำไปใช้กับ Frozen และ P0-F02 ต้องผ่านการตัดสินใน [Frozen Compatibility](#frozen-compatibility). ผล Runtime ปัจจุบันอยู่ใน [รายงานตรวจ](../reports/thai-pilot-snapshot-authority-contract-review.md).

## Snapshot Authority

| ข้อมูล | ความหมายและข้อผูกพัน |
| --- | --- |
| **Resource Digest** | SHA-256 ของ canonical source resource bundle ตามกลไกเดิม. ใช้ติดตามแหล่งข้อมูลและตรวจย้อน revisions. Bundle เดิมอาจถูกประกอบกับ overlay ต่างกัน. |
| **Graph Fingerprint** | SHA-256 ของ canonical effective graph manifest ที่ finalize หลังรวม overlays, inheritance และ permissions. แสดงว่า graph มีความหมายเชิงโครงสร้างและ policy ฉบับใด. ต่าง graph instance สามารถมี fingerprint เดียวกัน. |
| **Snapshot Identity** | Immutable handle ที่ trusted compiler/finalizer ออกครั้งเดียวให้ effective snapshot ที่ validate สำเร็จ. Registry resolve handle นี้กลับ exact finalized instance และ fingerprint ได้. Compile ใหม่ออก identity ใหม่แม้ manifest bytes ตรงกัน. Candidate ที่คัดลอก handle หรือ fingerprint ใส่ wrapper ไม่ได้รับการออก snapshot ใหม่. |
| **Authority** | ต้องผ่านพร้อมกันทั้ง trusted finalized instance/identity, effective fingerprint ที่ผูกกับ instance, current origin กับ view/turn/policy, exact issued evidence และ permission ที่ตรง scope ของ claim. Entry membership, graph equality, Resource Digest หรือ object identity แต่ละอย่างพิสูจน์เพียงส่วนของเงื่อนไขนี้. |

### Canonical Graph Fingerprint

Finalizer สร้าง manifest **`thai-pilot-effective-graph/v1`** จาก **effective data ที่ runtime ใช้จริง** ก่อนออก Snapshot Identity. Manifest มีฟิลด์บังคับดังนี้.

| ฟิลด์ canonical manifest | เนื้อหา |
| --- | --- |
| `schema` | `thai-pilot-effective-graph/v1`. การเปลี่ยนฟิลด์หรือ serialization rules ที่มีผลต่อ identity ต้องใช้ schema revision ใหม่. |
| `bindings` | Effective records ของ form, variant/register, word/sense IDs, canonical form, kind, grounding status, concept, valency/argument metadata และ source/derivation anchors ที่ใช้ตัดสิน. ตรึง effective lookup order เมื่อมีผลต่อ ambiguity หรือ search. |
| `graph` | Effective nodes/edges, type/direction, class/place membership, effective ancestry/selection precedence และ provenance ที่ใช้เป็น witness. |
| `permissions` | Effective explicit/inherited complement และ valency permissions พร้อม predicate, slot/role, allowed restriction และ exact record หรือ ordered ancestry path ที่ใช้ออก license. รวมผล overlay และลำดับชั้นที่ใช้เมื่อ policy ให้ผลต่างกัน. |
| `constructions` | Stable construction IDs และ semantic revisions ของ rule/evaluator, scoped variants, argument licensing, clause/boundary constraints และ precedence ที่ compiler graph รองรับ. ถ้ากลไกอยู่ใน Python ให้ bind กับ versioned semantic policy ที่ Runtime ใช้จริงและ bump revision เมื่อ behavior เปลี่ยน. |
| `policies` | Resolved **snapshot-wide** effective policy/version สำหรับ normalization และ Unicode, matching, derived/spelling/graph routes, scope และ permission-affecting defaults. Bind effective dataset/index revisions เมื่อเป็น dependency ของ route. Invocation-specific modes, context และ budget อยู่ที่ AnalysisOrigin/Cache scope. ถ้า option เปลี่ยน effective graph/permission set ของ snapshot ต้อง finalize snapshot ใหม่. |

กำหนด projection ของ schema v1 ดังนี้. `bindings` เป็น ordered rows รูป `[surface, variant, entry]` โดย `entry` เป็น object ที่ใช้ชื่อ field ของ compiler `Entry` และบันทึก `arguments` ตามลำดับ. `graph` เป็น object คีย์ `nodes`, `edges`, `places`, `class_paths` และ `adjacency`. Edge row ใช้ `[layer, concept, relation, target, provenance]` และ adjacency/path เก็บลำดับ edge keys ที่ evaluator ใช้จริง. `permissions` เป็น rows รูป `[kind, predicate, slot, restriction, result, witnesses]` โดย witness ใช้ typed record key ที่ resolve ได้ เช่น sense ID กับ argument metadata หรือ explicit complement key กับ ordered ancestry. `constructions` เป็น rows รูป `[construction_id, revision, evaluator_id, effective_parameters]` ตาม effective precedence. `policies` เป็น object ที่ใช้ stable policy IDs เป็นคีย์ แต่ละ value มี `revision`, `effective_parameters` และ `dependency_revisions`. Registry ต้องประกาศครบทุก rule/policy ที่เปลี่ยน permission ในขอบนี้ และกำกับ type ของ parameters ใน semantic schema ของ revision นั้น. Resource locations ที่เครื่องต่างกันและ runtime identities ไม่ใช้เป็น record keys.

Canonical bytes คือ JSON object ของ schema นี้แบบ UTF-8, `ensure_ascii=False`, `sort_keys=True`, `separators=(",", ":")`, `allow_nan=False` และไม่มี BOM หรือ final newline. ใช้ keys เป็น string ไม่ซ้ำและเรียงตาม Unicode code-point order. Values ใช้ string, integer, boolean, null, array และ object ตาม schema. Version 1 ใช้ integer สำหรับ numeric policy และไม่รับ float. Set-like rows ที่ไม่มี precedence เรียงตาม canonical UTF-8 bytes ของ row และปฏิเสธ duplicate semantic keys. Ordered lists ที่ interpreter ใช้ เช่น construction precedence, selected ancestry witness และ effective lexical order รักษาลำดับเดิม. Encode effective strings หลัง validation ของ schema โดยคง code points ตามจริง. Source tags หรือ input forms ที่มีผลต่อการอ่านยังต้องคงอยู่ใน typed records. อย่าใช้ global NFC pass บน manifest เพื่อกลบความต่างที่ rule รองรับ. Identity tokens, addresses, timestamps และ ephemeral source/turn fields อยู่นอก manifest. Resource Digest ถูกเก็บคู่กันสำหรับ diagnostics.

เปรียบเทียบ canonical bytes หรือ fingerprint ที่ผูกใน trusted immutable instance เมื่อตรวจ content agreement. Permission, construction หรือ structural meaning เปลี่ยนต้องเปลี่ยน canonical bytes และ fingerprint. เปลี่ยนเพียง insertion order ของ unordered records ยังได้ bytes เดิม. Recompile graph เดิมสองรอบทดสอบ bytes/fingerprint เท่ากันและ identity ต่างกัน. ออก authority เฉพาะหลัง manifest สอดคล้องกับ finalized permission indexes. Builder aliases ที่ยังแก้ไขได้ต้องไม่เปลี่ยน published graph. การปรับ overlay ออก instance ใหม่และ historical proof ยังชี้ snapshot เดิม. การแก้ process memory โดยฝืน Python object internals อยู่นอก scope. [JSON encoder](https://docs.python.org/3.14/library/json.html#json.dumps) · [Python read-only proxy](https://docs.python.org/3.14/library/types.html#types.MappingProxyType)

| Contrast | Expected authority |
| --- | --- |
| Resource Digest เดิม + overlay เปลี่ยน license | Graph Fingerprint และ Snapshot Identity ต่าง. Recheck role ใน effective graph ของ owner. |
| Graph Fingerprint เดิม + recompile | Snapshot Identity ต่าง. Proof A ยังชี้ A. Entry/edge ของ A ต้องไม่ถูก re-register ใน B ด้วยเหตุว่า graph content เท่ากัน. |
| Entry object เดียวกันในสอง snapshots | แต่ละ snapshot ใช้ Entry นั้นได้เมื่อ compiler รับรอง membership และ Analysis ออก edge ของตัวเอง. License และ claim binding ตรวจแยกตาม effective graph. |
| Entry ค่าเท่ากัน + complement license ต่าง | Snapshot ที่ถอน license ต้องไม่รับ role เดิม แม้สร้าง lexical path จาก snapshot นั้นใหม่แล้ว. |
| Snapshot เก่าและใหม่ใน Session เดียว | Analysis/Turn เก็บ Snapshot Identity และ fingerprint ที่ใช้ตอนออก evidence. การสลับ snapshot มีผลกับ invocation ใหม่. Fresh analysis ออก owner/proof ใหม่. Historical proof ยังอ่านย้อน snapshot เดิมแต่ส่งเข้า selection ใหม่ไม่ได้. |

## Analysis Ownership และ Candidate Registration

1. Analyzer ตรวจ effective snapshot แล้วตรึง exact Snapshot Identity, Graph Fingerprint, `TextView`, invocation identity, `TurnKey` หรือ standalone scope และ construction/search/normalization policy ที่ใช้จริงใน trusted `AnalysisOrigin` ก่อนสร้าง lattice. การ reload knowledge มีผลกับ invocation ถัดไป. Origin เดิมยัง resolve ชุดเดิมเพื่ออธิบายผลย้อนหลังได้.
2. Lattice และ approved derived paths ออกหลักฐานที่ registry ของ Analysis เดียวกันตรวจได้. Direct grounded edge ต้องย้อนถึง exact `Binding`/Entry และ form/sense ที่ snapshot อนุญาต รวม whole edge/path และ RAW/NFC evidence. Entry ที่ปรากฏใน snapshot ร่วมกันเป็นเพียงเงื่อนไข membership. Edge ที่ออกใน Analysis อื่นยังใช้ไม่ได้.
3. Structural edges เช่น UNKNOWN, punctuation และ whitespace ย้อนถึง source, mapping และ issuer ของเส้นทางนั้น ใช้รักษา coverage หรือทำ boundary proof ตาม scope. `LEXICAL_ONLY` ใช้เป็น diagnostic. Spelling/resegmentation, expressive forms และ graph-based noun evidence ต้องมี derivation ต้นทางที่ออกให้ใน Analysis เดิมและกติกาของ route นั้น. กรณี derived evidence ไม่ใช้ direct Binding ทดแทนหลักฐานการ derivation.
4. Candidate เสนอ Frame, Relation, references และ path. Trusted registry ตรวจ ledger ของ Analyzer/Compiler แล้วออก exact `CandidateOwner`. Candidate, Proposal, public diagnostic payload, สำเนา owner หรือ `AnalysisSources.capture` ที่ผู้เรียกประกอบเองไม่สถาปนา authority. Analysis อื่นแม้ text, snapshot และค่า `TurnKey` เท่ากันยังใช้ proof เดิมไม่ได้. ต่าง session, generation, turn หรือ attempt ต้องรักษาการปฏิเสธตาม isolation เดิม.
5. Registration ใช้ข้อกำหนดเดียวกับ B1 preflight ก่อนเข้า grouping, ranking หรือเลือกตัวแทน. Candidate ที่อาศัย foreign หรือ unlicensed evidence ใน semantic dependency ตกจากการแข่งขันของ assertion นั้น. ถ้ายังมี material ที่เก็บได้ ใช้เป็น diagnostic. Independent assessment ที่จะเข้าแข่งต้องมาจาก lawful reading ของ Analysis เดิมพร้อม source coverage และ boundary ที่ตรวจได้. ห้ามถอด Role จาก Candidate ที่เสียแล้วส่งกลับเข้าแข่งในนาม owner เดิม.

## B1 Admission

| หลักฐาน | สิ่งที่ต้องตรวจพร้อมกัน |
| --- | --- |
| **Snapshot และ origin** | Resolve exact snapshot และ Graph Fingerprint ผ่าน trusted origin และ issuer registry. CandidateOwner ต้องเป็น exact registered owner ใน current analysis/session/view และอยู่ใน authorized selection เมื่อใช้ B1 จาก Planner. ห้ามติด snapshot ใหม่ให้ proof เก่า. |
| **Lexical Evidence และ Entry membership** | ตรวจ exact issued edge, exact accepted Entry/Form สำหรับ surface/sense/transform และ source component mapping. Object ที่ค่าเท่ากัน, สำเนาที่สร้างเอง และ edge ที่ออกใน invocation อื่นตก แม้มี lexical metadata และพิกัดตรงกัน. |
| **Predicate และ complement** | ตรวจ grounded head, construction, actor/aspect/cue ตาม route, valency หรือ effective complement record/ancestry ที่มีผลจริง และ argument slice ของ owner. Observe role ได้หลังกลไกนี้ให้สิทธิ์. ตรวจ Reference ย้อนถึง license ของ role โดยใช้ Entry membership เป็นหนึ่งในเงื่อนไข. |
| **Relation และ boundary** | Exact Relation, cue, endpoints และ authority ของ lexical cue อยู่ใน path เดียวกัน. Structural delimiter ใช้กติกา boundary และ mapping. Grounded lexical LINK ต้องผ่าน issuer/sense ด้วย. Boundary และ full Source Coverage gate คงข้อกำหนดเดิม. |

ผลแยกเป็น **S** สำหรับ clause-local assessment, **R** สำหรับ licensed fragment role, **B** สำหรับ independent boundary และ **C** สำหรับ whole-TextView source coverage. S ไม่พึ่ง Role ที่ Candidate ประกาศเอง. R ต้องใช้ predicate และ argument evidence คนละหน้าที่ใน construction เดียวกัน. B ยืนยัน cue/Relation/endpoints และ scope ตาม Grammar จริง. C ตรวจ source และ component mapping ทั้งข้อความจาก ledger. Independent assessment ต้องมี S+B+C บน owner/snapshot/origin เดียวกัน. Claim ที่พึ่ง fragment slot ต้องมี R เพิ่ม. Direct assessment ใช้ S+C และ direct scope/Relation guards. B ใช้กับ claim ที่อาศัย independent focus.

Failed R ไม่มีสิทธิ์เปลี่ยน semantic key, rank, recovery, shared focus, role-specific clarification หรือ output. C ที่ตกกัน Candidate ออกจากการแข่งขันของ assertion แม้ช่วง Unknown ที่เหลือสั้นลง. B/C ที่ตกยังเก็บ clause-local S ได้เมื่อหลักฐานของ S เองครบ. Independent reading ที่ไม่อาศัย R ต้องมาจาก trusted structural ingress พร้อม own B/C. ห้ามแปลง Candidate ที่ตกเป็น opaque projection โดยติด owner/identity เดิมย้อนหลัง. [Revised Proof และ Exact Wire Contract](thai-pilot-independent-proof-contract.md#exact-wire-contract--final-adjudication)

Proof resolve Snapshot Identity และ Graph Fingerprint ผ่าน trusted owner/origin และคืน exact license witnesses ของ claim. Trace `fragment.authority.snapshot` เดิมคง oracle ของ `KnowledgeBase.digest` ตาม P0-R03. Graph Fingerprint และ exact Snapshot Identity แสดงแยกใน Proposed diagnostics เมื่อ Owner ตรวจรับ. Diagnostics และ `Plan.basis` ใช้ trace ผลเดิม. การอนุญาตใช้ exact in-memory owner/issuer และ proofs ที่ตรวจแล้ว. [P0 Snapshot Trace เดิม](thai-pilot-r36-s2-p0-fragment-contract.md#knowledge-snapshot-binding)

## Planner และ Realizer

- ก่อน render ทวน exact owner, snapshot, view, turn, Frame และ dependency ของ **แต่ละ assertion** กับ trusted selection. Foreign owner, changed selection, missing binding และ invalid projection ต้องไม่ถูกส่งถึง Realizer. เมื่อเปิดใช้กลไกนี้ห้ามใช้ constructor, metadata หรือการติด role แทนหลักฐาน provenance.
- คง Analysis Verdict, Unknown และ evidence ของทุก valid proof ตาม scope แม้บาง claim ใช้ไม่ได้. เมื่อ Boundary หรือ Source Coverage ของ assertion ที่จะตอบตก ให้ใช้ `ABSTAIN` และ Realizer 0. Valid S ที่เหลือเก็บเพื่ออธิบายผลหรือรองรับ route ที่มีสิทธิ์อยู่แล้ว. Claim ที่พึ่ง failed R ตก. Independent focus ที่มี S+B+C จริงยังตอบได้โดยไม่ใส่ fragment assertion. ห้ามสลับไป peer, ข้าม clause หรือ recombine proofs ข้าม owner เพื่อกู้คำตอบ.
- Shared PARTIAL เก็บ proof แยกตาม owner ที่ใช้สนับสนุน claim. เมื่อ AB/BA ใช้ exact projection เดิม ต้องคง owner, semantics และ basis. Multi-frame เก็บ valid per-frame proofs. ถ้า composition หรือ scope ที่จะ render พิสูจน์ไม่ได้คง `ABSTAIN` และ Realizer 0.
- เฉพาะ assertion ที่ผ่าน gate ถึง Realizer ด้วย exact Frame ของ proof. Preserve `Plan.basis` และ observable diagnostic wire ที่ Frozen ตรึง. Receipt ของ Session เป็นกติกาการส่งข้อความเดิม. งานต่อถึง Realizer โดยใช้ Experimental Pilot และไม่เปลี่ยน Production Session/Delivery. [Current handoff and Frozen wire](../reports/thai-pilot-snapshot-authority-contract-review.md#current-contract-and-root-cause)

## Cache

- คง native `ClauseCache` ที่มีอายุหนึ่ง Analysis. บริบทที่อนุญาตให้ใช้ค่าซ้ำคือ exact AnalysisOrigin/Turn, finalized Snapshot Identity กับ Graph Fingerprint และ interpretation/parent construction policy เดิม ร่วมกับ ordered lexical edge identities, scope, cue, reattach และ assessment mode. Cache เก็บ exact edges และ readings. ภายใน scope เดิม cold/warm ต้องคง semantics, owner evidence และ native hits.
- ที่ seam ซึ่งรับ cache ผู้เรียก ให้ scope mismatch ตัด computed cache value ทุกกรณี รวม empty readings. หากได้รับ path ที่ snapshot/origin ใหม่ออกให้ ประเมินใหม่ด้วย cache ที่ตรง scope. หากมีเพียง foreign path ให้ปฏิเสธ path แม้ cache จะ miss. ตรวจทั้ง allowed→denied และ denied→allowed รวมคู่ที่ digest และ exact Entry เหมือนกัน. ห้ามล้าง cache หรือปิด hit เพื่อให้ผลผ่าน.
- CandidateOwner proof และ projection ถูกตรวจใหม่แม้สอง Candidates ใช้ clause evaluation ร่วมใน Analysis เดียว. การ reuse semantic structure ข้าม analysis/session/snapshot พิจารณาได้เฉพาะ abstract structure ที่ไม่ถือ Frame, Evidence, owner หรือ license. ต้อง bind และทวนทุก record กับ issuer/permission ปัจจุบันก่อน admission. ขอบนี้เป็นเงื่อนไขสำหรับกลไกในอนาคต.
- Separate indexes ที่มีอายุระดับ snapshot เช่น Spelling Index อาจ reuse เมื่อ exact finalized snapshot และ policy ของ index ตรงกัน. Index เก็บ lookup data ส่วน proof และ Candidate ownership ยังจำกัดใน Analysis เดิม. ความจุและ search budget คงตามสัญญาเดิม.

## Frozen Compatibility

- **Frozen 13 ไฟล์และ Expected Results คงไว้.** รันชุดเดิมเป็น preservation oracle และแยกผล native, injected และ synthetic. การผ่านบน Runtime เดิมยืนยัน baseline ของ assertions.
- **Q2 หลัง migration** ใช้ exact Entries จาก compiler snapshot และ lattice เดียวกันแล้ว. ต้องรักษา exact compiler Entries ทั้งห้า slots (`subject`, `copula`, `role_head`, `negation`, `quality`), Frame, modifier polarity, `Plan.basis` และ Realizer handoff เดิม. Q2 `planner_input` ยังใช้ snapshotless capture. การเปิด strict gate ต้องมี trusted path ที่นำ compiler-issued context จริงเข้า registry โดยใช้กติกาเดียวกับ public Analyzer ของ Experimental Pilot. การย้าย setup เพิ่มเติมต้องตรวจรับก่อนและคง assertions ตามเดิม. [Q2 current migration](../reports/thai-pilot-q2-fixture-provenance-migration.md)
- **14 Frozen independent-assessment methods กับ P0-F02** ยังมี exact outcome conflict บน bare-fragment fixture. S/B/R ชี้ dependency ได้ แต่ strict issuance และ lawful role-free boundary ยังไม่ผ่าน native acceptance. ต้องตัดสินว่า oracle เดิมจะใช้ trusted setup และแยก coordinate/ownership/role-free proof อย่างไร รวมถึงทวน Frozen overlap ที่คาด `CLARIFY` กับข้อกำหนด `ABSTAIN` เมื่อ B/coverage ตก. ชุด replay ปัจจุบันใช้เป็น compatibility gate ที่รอคำตัดสิน. สถานะ `CONTRACT_CONFLICT_REQUIRES_OWNER_DECISION` คงอยู่แม้เอกสารพร้อมส่งตรวจ. [Frozen dependencies](../reports/thai-pilot-independent-proof-frozen-mapping.md) · [ผล adjudication เดิม](../reports/thai-pilot-r36-s2-p0-semantic-admission-adjudication.md#p0-compatibility-and-contract-conflict)
- Gate ต้องใช้กติกาเดียวกับทั้ง native และ trusted test ingress. Fixture, Test ID, คำเฉพาะ หรือห่อ Candidate เดิมด้วย identity ใหม่ใช้เป็นเหตุอนุญาตไม่ได้. ยืนยันกับ Owner ก่อนเปิด gate หรือปรับ setup ที่ตรึงอยู่.

## Proposed Evidence Flow

```mermaid
flowchart LR
    Resources["Resources and overlays · ข้อมูลและสิทธิ์ต้นทาง"] --> Compiler["Knowledge Compiler · validate และ finalize"]
    Compiler --> Snapshot["Effective Snapshot · fingerprint และ instance identity"]
    Snapshot --> Origin["AnalysisOrigin · snapshot, view, invocation และ turn"]
    Origin --> Lattice["Lattice and derivation · ออก lexical evidence"]
    Origin --> Cache["Clause Cache · snapshot, invocation และ parent policy"]
    Cache -->|exact path และ policy เดิม| Grammar["Grammar · สร้าง Frame, Relation และ role claims"]
    Lattice --> Grammar
    Grammar --> Registry["Candidate Registration · ตรวจ issuer และ CandidateOwner"]
    Lattice --> Registry
    Origin --> Registry
    Registry --> Admission["B1 Admission · S, R, B และ full TextView C"]
    Admission -->|eligible claims| Arbitration["Arbitration · ใช้เฉพาะหลักฐานที่มีสิทธิ์"]
    Arbitration --> Selection["SourceSelection · exact owner และ projection"]
    Selection --> Planner["Planner · ทวน S, B, C และ R ตาม claim"]
    Origin --> Planner
    Planner -->|assertion ผ่านและ exact Frame| Realizer["Realizer · สร้างข้อความ"]
    Planner -->|assertion ไม่ผ่าน| Abstain["Nonassertive Plan · คง verdict และ valid proofs"]
```

แผนภาพนี้เป็น **Proposed**. [Test-first Matrix](thai-pilot-snapshot-authority-test-matrix.md) ตรึง expected behavior ก่อนเขียนเทสต์หรือเริ่ม Runtime Implementation.

