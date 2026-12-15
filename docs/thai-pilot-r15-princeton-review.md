# Princeton WordNet 3.0 · Resource approval brief

**Proposed.** ขอ Owner อนุมัติขอบเขตนำเข้า `WordNet-3.0/dict/data.noun` และ `WordNet-3.0/LICENSE` จาก archive ทางการเท่านั้นสำหรับ noun taxonomy ของ Experimental Pilot. ให้เก็บ copyright notices, statements, disclaimer, URL, SHA-256 และ version กับต้นฉบับและ derived index. ใช้ชื่อสถาบันเพื่อระบุที่มาและรักษาข้อจำกัดด้าน publicity ตาม license. Princeton อนุญาตใช้ คัดลอก แก้ไข และแจกจ่ายตามเงื่อนไขดังกล่าว. ตรวจไฟล์ใน RAM เพื่อทำรายงานนี้. [หน้า license ทางการ](https://wordnet.princeton.edu/license-and-commercial-use) · [Archive ทางการ](https://wordnetcode.princeton.edu/3.0/WordNet-3.0.tar.gz)

| Artifact ที่ตรวจ | Bytes | SHA-256 |
| --- | ---: | --- |
| `WordNet-3.0.tar.gz` | 11,537,239 | `640db279c949a88f61f851dd54ebbb22d003f8b90b85267042ef85a3781d3a52` |
| `LICENSE` | 1,625 | `7731175a77952e259390b496fab905e57118b8d19ad3a8383c67eee724ff443f` |
| `dict/data.noun` | 15,300,280 | `489f145e0f68877c0be5bd0eb4117adaaac52f38f6204eb8d85dbe2158b614cc` |
| `dict/data.verb` | 2,772,517 | `7fff397e93b4fb152fdaee116747cf1c40d7badedccb4b63f5503e8e962d9102` |
| `dict/data.adj` | 3,155,426 | `f24b635368be441501c9b8001e9271fd3b30b203f00d91e332979e6f8fe35646` |
| `dict/data.adv` | 516,696 | `e66dbbda0e0359e41b7f225bff71dd0c263dc7c66c1b61abc9ba334973d92979` |

ตรวจ ASCII record offsets เทียบตำแหน่งไบต์จริงในทั้ง 4 ไฟล์. พบ 117,659 synsets และ 377,592 pointers รวม semantic และ lexical. Thai WordNet bundle เป็น OMW repository release v2.0 ส่วนโครงสร้าง offset อ้าง Princeton WordNet **3.0**. Raw Thai IDs จับคู่ `offset–POS` ได้ **73,350/73,350** ซึ่งครอบคลุม 73,346 IDs หลัง quarantine. การตรวจ adjective namespace รวม satellite `s` อยู่ในไฟล์ `data.adj` ที่ OMW อ้างผ่าน `a`. Release อื่นต้องมี versioned crosswalk แยก. [OMW v1](https://omwn.org/omw1.html) · [Format ของฐาน WordNet](https://wordnet.princeton.edu/documentation/wndb5wn)

| Relation | ทิศทางและขอบเขตการใช้ที่เสนอ |
| --- | --- |
| Hypernym / hyponym `@` / `~` | ลูกไปคลาสแม่และทิศกลับ. เลือก canonical direction สำหรับ noun hierarchy แล้วเก็บ reverse lookup |
| Instance `@i` / `~i` | instance ไปคลาสและทิศกลับ. ต้องมีนโยบาย role อนุญาตขึ้นชั้นแรก |
| Synonymy | co-membership ภายใน synset ใช้เสนอทางเลือก. การแทนคำต้องใช้ usage และ context เพิ่ม |
| Meronym / holonym `%p/%m/%s`, `#p/#m/#s` | part/member/substance และทิศกลับ. แยกชนิดและใช้ direct evidence |
| Antonym `!` | ตรวจ source/target word slots. pointers ที่วัดได้ 7,979 เส้นเป็น lexical scope |
| Entailment `*` | directed verb relation. ตรวจได้ 408 เส้น และอยู่นอก scope การนำเข้า noun ที่เสนอ |

Topology และ POS join ยืนยันตัวชี้ภายนอกได้เพียงระดับฐานข้อมูล. Thai–English sense granularity, การแปลหลายความหมาย, register และคู่อาร์กิวเมนต์ต้องตรวจด้วยภาษาไทย. เสนอเริ่มจาก noun hypernym/instance และเก็บที่มาของ edge เพื่อ review. สัญญา Pilot ให้ frame ผ่านเฉพาะ lexical sense, grammar และ slot policy ที่โครงการตรวจ. [WordNet input และ pointer types](https://wordnet.princeton.edu/documentation/wninput5wn) · [Thai WordNet Construction](https://aclanthology.org/W09-3420/)
