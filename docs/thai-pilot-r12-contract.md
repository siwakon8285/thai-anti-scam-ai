# TASK-022-R12 · Lexical Knowledge Base

## Test-first contract

- The UTF-8 JSONL schema `thai-lexical-kb.1` has one manifest first, followed by typed records. Dedicated source, lexeme, sense and form records preserve distinct identities. A semantic concept is optional for lexical-only senses and mandatory for grounded senses. Relations and valency link explicitly grounded concepts. Source IDs trace each recorded sense/form through its lexical source, version, origin, license and review reference.
- Public `knowledge.read_resource(stream)`, `build_knowledge(resource, *, base=None)`, `load_knowledge(path, *, base=None)` and `default_knowledge()` return normalized immutable resource or lookup objects. Lookup methods are `exact(surface)`, `canonical(word)`, `prefix(text, *, limit=None)`, `lexical_class(kind)`, `sense(id)`, `semantic_concept(id)`, `related_concepts(id)` and `orthographic_alternatives(surface)`. All return tuples of matches in deterministic order, with prefix strings in code-point order and ties in resource order. Positional matching feeds the Pilot trie/lattice.
- Loading verifies manifest shape, source review/rights metadata, references, duplicate identifiers/normalized forms, sense identity, canonical forms and compatible targets. Distinct senses of identical spellings survive. Form and word fields are normalized to NFC. Reject the whole resource on invalid rows. Normalization and serialization are deterministic given the same resource order. Source review metadata is an attestation provided by a human reviewer. The tool performs structural checks on that attestation.
- Runtime spelling proposals use grounded lexical classes only, without writing names or guessing semantics for numbers or lexical-only candidates. Lexical-only forms remain visible and protect their exact spans from fuzzy reinterpretation. They do not add competing grammar paths or grant an interpretation. A partial parse may not split a recognized lexical-only form into an asserted predicate plus an unknown suffix. Segmentation, spelling and cross-boundary generators use one shared snapshot. Grammar uses the same snapshot for valency and place membership.
- `analyze(..., knowledge=None)` uses a lazily initialized bundled project snapshot. An explicit compiled snapshot can be reused across calls and threads. The Pilot accepts `--lexicon PATH` to load a local supplement once. Supplements can add lexical-only data, grounded nouns and compatible aliases of reviewed existing meanings. They cannot replace exact base forms with a new grounded sense, introduce an operator or mutate name behavior. Project-authored built-in resources can define grounded grammar mappings reviewed with the code.
- `python3 -B -m experiments.thai_pilot.knowledge_import PATH [--emit]` validates and indexes a local JSONL supplement against the bundled resource. Echoes a normalized copy to stdout only with `--emit`; otherwise emits aggregate counts/digest. No downloader or automatic semantic enrichment. External source approvals and mapping to this schema precede loading. See the field inventory to be completed with implementation.
- Tests check default contextual behavior, exact polysemy, deterministic build and loading, negative resource validation, preservation of lexical-only forms, contextual noun compatibility, legacy spelling and budget exhaustion. Benchmarks use synthetic records beyond native vocabulary counts and remain separate from semantic checks. Pilot CLI /debug and /json expose source and sense; aggregate Owner evaluation keeps protocol 2/3 and uses the bundled resource unless a future scoped version is agreed.

## Resource schema และตัวอย่างไฟล์เสริม

ไฟล์ UTF-8 หนึ่ง object ต่อบรรทัด ข้ามบรรทัดว่างได้ ตารางเรียงชนิดให้ตรวจง่ายและ records อ้างถึงข้อมูลที่ resolve ได้ใน snapshot เดียวกัน

| Record | Required fields หลัง `type` | Optional fields และการใช้ |
| --- | --- | --- |
| manifest | `schema`, `version` | รายการแรกของทุกไฟล์ |
| source | `id`, `version`, `license`, `origin`, `review` | `review_ref` และ `sha256` ของ upstream artifact ต้องมีเมื่อ `OWNER_APPROVED` และ origin ต้องเป็น HTTPS. `PROJECT_REVIEWED` สำหรับงานโครงการ, `SYNTHETIC` สำหรับ benchmark/fixture |
| lexeme | `id`, `canonical`, `kind`, `source` | Canonical และ form เป็น token NFC ไม่มีช่องว่าง |
| sense | `id`, `lexeme`, `status` | `definition`, `arguments` เป็นลำดับชื่อ role, `concept` ต้องมีสำหรับ GROUNDED. LEXICAL_ONLY เก็บนิยามได้ |
| form | `surface`, `sense`, `register` | `variant` ต้องมีเมื่อ surface ต่างจาก canonical, `source` ใช้ระบุที่มาของ alias หรือ canonical binding ที่มี provenance ต่างจาก lexeme |
| relation | `concept`, `relation`, `target` | ความสัมพันธ์มีทิศและเป็นข้อมูล lookup |
| complement | `predicate`, `theme`, `result` | อนุญาตคู่ verb concept–noun concept ที่ตรวจแล้ว การ map เป็นอีกกิจกรรมรองรับในกรอบ DO |
| place | `concept` | อ้าง grounded noun concept ที่เข้าช่องสถานที่ |

คัดลอก JSONL ต่อไปนี้ลงไฟล์ `local-lexicon.jsonl` ภายในเครื่อง ตัวอย่างเป็นข้อมูลโครงการที่เขียนเพื่อสาธิต

```jsonl
{"type":"manifest","schema":"thai-lexical-kb.1","version":"owner-demo.1"}
{"type":"source","id":"owner.demo","version":"1","license":"Project-authored","origin":"ตัวอย่างที่โครงการเขียน","review":"PROJECT_REVIEWED"}
{"type":"lexeme","id":"demo.watermelon","canonical":"แตงโม","kind":"NOUN","source":"owner.demo"}
{"type":"sense","id":"demo.watermelon.food","lexeme":"demo.watermelon","status":"GROUNDED","concept":"แตงโม","definition":"ผลไม้ชนิดหนึ่ง"}
{"type":"form","surface":"แตงโม","sense":"demo.watermelon.food","register":"UNMARKED"}
{"type":"complement","predicate":"EAT","theme":"แตงโม","result":"EAT"}
```

```bash
python3 -B -m experiments.thai_pilot.knowledge_import local-lexicon.jsonl
python3 -B -m experiments.thai_pilot --lexicon local-lexicon.jsonl
```

พิมพ์ `/debug` แล้วลอง «เขากินแตงโม», «ฉันชอบแตงโม» หรือ «เขากินแตงม». `--emit` ของตัวตรวจส่งออก JSONL ที่ normalize แล้วทาง stdout หลังผ่าน validation. เปิด Pilot ใหม่หลังแก้ไฟล์เพื่อโหลด snapshot ใหม่. ตั้ง review attestation หลัง Owner อนุมัติสิทธิ์และ mapping แล้ว. ตัวตรวจใช้ checksum ที่ระบุเป็น provenance และไม่ดึง upstream เพื่อยืนยันสิทธิ์หรือความหมาย
