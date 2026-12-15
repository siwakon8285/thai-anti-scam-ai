# TASK-022-R25 · Hierarchical nominal phrase contract

Expected results are fixed before Runtime edits. Evaluation follows R18 family, construction and combination transfer. R24 contracts remain regression oracles.

| Gap | Acceptance and scope |
| --- | --- |
| `_unresolved_motion` requires exactly one noun or an all-UNKNOWN run | A bounded retrospective MOVE with mixed noun/unknown lexical units gets a candidate destination/origin phrase, retaining known and unknown constituents. The unknown portion does not inherit the noun's type and the phrase does not become a grounded place. Preserve affect with unresolved scope if available. Ask for the missing role. Same predicate/negation/question/hypothesis/quotation controls apply |
| `_nominal` and `_event` consume one noun edge, with quantity special-cased | Assemble a headed noun phrase with typed postnominal quality, explicit possessor marker plus participant, and cardinal/classifier. Reuse the same assembler for place arguments, possession/acquisition and licensed verbal themes. A classifier must match the head; hierarchy augments existing frames. The possessor role stays separate from the clause actor and does not authorize Memory |
| Reading arbitration | Whole and composition alternatives are both considered by lattice/grammar. A trusted whole compound remains a lexical unit. A partial phrase carries component boundaries/coverage without classifying the whole. Hold distinct complete meanings as ambiguous; no longest match or accepting an edit solely for semantic convenience |
| Planner | Use accepted phrase children to preserve modifier, reference and count. For unresolved roles produce a focused question without asserting the event, place or uncertain participant. Test with separately constructed frames and role evidence |
| Safety and transfer | Keep the Runtime fixed during resource-only experiments using a new place inside a modified phrase, another noun inside a quantified phrase, and an independently licensed whole reading that competes with a compositional reading. Reject incompatible classifiers and prevent new Memory proposals from partial or complex ordinary declarations. Scope of this round is a nominal-argument layer and reuse of the existing hierarchical event/clause structures. Arbitrary recursive genitives, coordinated nouns and relative clauses remain outside the accepted slice |


ส่วนขยายของสัญญาที่ตรึงก่อนเพิ่มกฎรอบที่สองครอบคลุม THEME ของกริยาที่มีหลักฐานเลือกกรรม ในประโยคที่มีอนุประโยคอารมณ์และตัวบอกลักษณะเหตุการณ์ก่อนหน้า. ถ้ากรรมยังตีความไม่ครบ ให้เก็บวลีเป็น candidate และถามถึงกรรม. การตีความคำประสมเต็มที่มี sense รองรับใช้วลีเดี่ยวตาม lattice; กรอบอย่างง่ายยังเก็บหลักฐานหัวคำผ่าน selected lexical path. โปรโตคอลประเมินเดิมไม่เพิ่ม fields จากวลี.
