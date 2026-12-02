# ผลประเมิน Analyzer–Planner แบบ Standalone

**TASK-021-R4 · ชุดสำรวจ R1 · เกณฑ์ก่อนรัน**

ใช้ข้อความและความหมายเดิม **63 Turn / 38 Sessions** จาก [Baseline R1](thai-conversation-exploratory-r1.md#ข้อคาดหวังที่กำหนดก่อนรัน) อ่านเฉพาะส่วนที่ตรึง SHA-256 ไว้ ชั้นทดสอบนี้ส่งผลจริงจาก `analyze()` เข้า `plan_response()` พร้อมรายการคำตอบที่ caller อนุญาตและ ID คำตอบล่าสุด ชุด A–E รีเซ็ต history เมื่อเปลี่ยน Session ทุกการประเมินรอบหลักใช้ `context=None` เพื่อวัดหลักฐานในข้อความ

## เกณฑ์ก่อนรัน

- **Interpretation** ต้องมี main act ที่คาดและ main frame เมื่อระบุ ตรวจเงื่อนไขของ frame สำหรับกรณีที่ negation, mode หรือช่วงเวลาต่างกัน คำตอบในรหัส A05, S13, S14 เก็บความกำกวมได้หากมี evidence ของการไม่ตัดสินหรือขอถามเฉพาะจุด
- **Dialogue Act** ตรวจชุดหน้าที่ระดับ Turn แยกจาก acts ภายในคำอ้าง ชุดที่เขียนเป็นหลายหน้าที่ต้องครบ รูปที่กำกวมใช้ `?` เมื่อไม่มี act ที่เลือกและมี trace การแข่งขัน
- **Ownership** ตรวจ role ของชื่อ 9 กรณี `[U/T]` ตาม R1 คะแนนนี้วัดการวิเคราะห์เจ้าของเท่านั้น อีกชุดตรวจ NameFact ผ่าน Session API เดิมทั้ง 63 Turn
- **Context** ยึด 18 กรณี `[C]` จาก R1 แยกการขอรายละเอียดที่เหมาะเมื่อบริบทขาดจากการอ้างก่อนหน้าจริง รอบ synthetic context ใช้เพียง B02/B04/C02/D02 เป็นการทดลองแยกและบันทึก fixture ล่วงหน้า
- **Strategy** ตรวจชนิดกลยุทธ์ตามตาราง **Appropriateness** ตรวจถ้อยคำจริงเพิ่มว่าบรรลุเป้าหมายรายการโดยไม่เพิ่มข้ออ้างและไม่อาศัยคำถามทั่วไปแทนคำถามเฉพาะจุด ใช้ผู้ตรวจหนึ่งคน ระบุกรณีที่ชนิดกลยุทธ์ตรงแต่เนื้อหายังไม่ถึงเป้าหมายแยก
- **Repetition** นับข้อความซ้ำติดกันภายใน Session และนับ `UNRESOLVED_FALLBACK` แยกจาก `NO_ANALYSIS` เพราะการตีความกำกวมอาจนำไปสู่การถามชี้แจงได้ ผลนี้ไม่ใช่ benchmark ความแม่นยำของ Terminal หรือการประเมินโดยมนุษย์

### เป้าหมายจาก R1 สำหรับการอ่านผล

คอลัมน์ main เป็น predicate เฉพาะกรณีใช้ frame เครื่องหมาย – หมายถึงดูจาก acts เพียงอย่างเดียว

| ID | Main | Acts | Strategy |
| --- | --- | --- | --- |
| S01–S05 | – | GREET | SOCIAL_ACK |
| S06 | DO_ACTIVITY · QUESTIONED | REQUEST_INFO | DIRECT_ANSWER |
| S07–S08 | CAPABILITY · QUESTIONED | REQUEST_INFO | DIRECT_ANSWER |
| S09 | EAT · QUESTIONED | REQUEST_INFO | DIRECT_ANSWER |
| S10 | EAT · ASSERTED · COMPLETED | STATE | SOCIAL_ACK |
| S11 | ACTIVITY_STATUS · NOT_YET | ANSWER | CONTEXT_CLARIFY |
| S12 | WHY | REQUEST_INFO | CONTEXT_CLARIFY |
| S13 | CONFIRM_PROPOSITION | REQUEST_INFO | CONTEXT_CLARIFY |
| S14 | – | ? | CONTEXT_CLARIFY |
| S15 | SEND · PAST แล้ว SEND · PRESENT · NEGATIVE | STATE + STATE | SOCIAL_ACK |
| S16 | PASS_EXAM · ASSERTED · COMPLETED | SHARE + STATE | CONGRATULATE |
| S17 | FEEL · SADNESS | SHARE | EMPATHETIC_ACK |
| S18 | FEEL · NEGATIVE | STATE | SOCIAL_ACK |
| S19 | REPORT + FEEL · REPORTED | STATE | SOCIAL_ACK |
| S20 | FEEL · CONFUSION | SHARE | RELEVANT_FOLLOW_UP |
| S21 | FEEL · TIREDNESS + FEEL · BOREDOM | SHARE + REQUEST_INFO | RELEVANT_FOLLOW_UP |
| S22 | FEEL · FRUSTRATION | SHARE | RELEVANT_FOLLOW_UP |
| S23 | LOSE พร้อม inferred affect ที่ไม่ฟันธง | STATE | SOCIAL_ACK |
| S24 | – | SHARE | SOCIAL_ACK |
| S25 | NAME · HYPOTHETICAL | REQUEST_INFO | DIRECT_ANSWER |
| S26 | REPORT + NAME · QUOTED | STATE | SOCIAL_ACK |
| S27 | NAME · QUESTIONED พร้อมประเด็นกำกวม | REQUEST_INFO | CONTEXT_CLARIFY |
| S28 | IDENTITY | GREET + REQUEST_INFO | DIRECT_ANSWER |
| S29 | WEATHER | REQUEST_ACTION | CAPABILITY_LIMIT |
| S30 | BUY · DESIRED แล้ว BUY · NEGATIVE | STATE + STATE | SOCIAL_ACK |
| S31 | DO_ACTIVITY · COMPLETED | STATE | CONTEXT_CLARIFY |
| S32 | – | CLOSE | SOCIAL_ACK |
| S33 | – | APOLOGIZE + STATE | SOCIAL_ACK |
| A01 · A04 | NAME · QUESTIONED | REQUEST_INFO | DIRECT_ANSWER |
| A02 · A03 · A06 · E02 | NAME · ASSERTED | STATE | SOCIAL_ACK |
| A05 | NAME · QUESTIONED · owner unresolved | REQUEST_INFO | CONTEXT_CLARIFY |
| A07 · E01 | – | AFFIRM | CONTEXT_CLARIFY |
| A08 · E04 | NAME · QUESTIONED | REQUEST_INFO | DIRECT_ANSWER |
| A09 | NAME · ASSERTED | CORRECT | SOCIAL_ACK |
| A10 | REPORT + NAME · REPORTED | STATE | SOCIAL_ACK |
| B01 · C01 | EXIST | STATE | SOCIAL_ACK |
| B02 | STORE · QUESTIONED | REQUEST_INFO | DIRECT_ANSWER |
| B03 | SEND · INTENDED | SWITCH_TOPIC + STATE | RELEVANT_FOLLOW_UP |
| B04 · C02 | STORE · QUESTIONED | REQUEST_INFO | REFERENCE_CLARIFY |
| B05 | SEND · NOT_YET · NEGATIVE | STATE | RELEVANT_FOLLOW_UP |
| C03 | STORE · QUESTIONED | ANSWER | SOCIAL_ACK |
| C04 | STORE · NEGATIVE | DENY | SOCIAL_ACK |
| C05 | – | REQUEST_INFO | CONTEXT_CLARIFY |
| D01 | SEND · INTENDED + ATTACH · NOT_YET | STATE + STATE | SOCIAL_ACK |
| D02 | ACTIVITY_STATUS · NOT_YET | ANSWER | CONTEXT_CLARIFY |
| D03 | ATTACH · COMPLETED + SEND · QUESTIONED | STATE + STATE | SOCIAL_ACK |
| D04 | SEND · HYPOTHETICAL | REQUEST_INFO | CAPABILITY_LIMIT |
| D05 | – | DENY + STATE + THANK | SOCIAL_ACK |
| E03 | NAME · HYPOTHETICAL + NAME · NEGATIVE | STATE | SOCIAL_ACK |
| E05 | CAPABILITY | DENY + SWITCH_TOPIC + REQUEST_INFO | DIRECT_ANSWER |

ในรอบหลัก caller อนุญาตเฉพาะคำตอบเรื่องตัวตน ความสามารถทั่วไป การประมวลผลข้อความ และการกินของโปรแกรม ไม่ป้อน NameFact ให้ Analyzer หรือ Planner

| Oracle-context probe | Fixture | Expected |
| --- | --- | --- |
| B02 | topic การ์ดและการ์ดป่าหนึ่งใบจาก index ก่อนหน้า พร้อม caller answer สำหรับ ID นั้น | ผูกการ์ดป่าและตอบเฉพาะตัวนั้น |
| B04 | active topic เป็นงานกลุ่มและการ์ดเก่าอยู่คนละ topic | TOPIC_CHANGED และถามให้ระบุ โดยไม่กล่าวถึงการ์ดเก่า |
| C02 | การ์ดป่าและการ์ดทะเลใน topic/Turn เดียวกัน | MULTIPLE_TARGETS และถามว่าหมายถึงใบใด โดยไม่เลือกเอง |
| D02 | caller จำลองคำถามที่เผยแพร่แล้วว่าการแนบไฟล์เสร็จหรือยัง | NOT_YET ผูก event แนบไฟล์ และรับผลตอบ |

ทั้งสี่ snapshot สร้างจากคำอธิบายที่ตรึงไว้ ความสามารถสร้างและอัปเดต context จากผลวิเคราะห์ของ Turn ก่อนหน้าเองยังประเมินไม่ได้ใน R4

## การทำซ้ำ

จากโฟลเดอร์โครงการ รันคำสั่งนี้เพื่อดูผลทั้ง 63 Turn และ probe สี่กรณี

```bash
python3 -B - <<'PY'
from collections import Counter
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import re

from thai_ai.linguistic_analyzer import AnalysisContext, ContextStamp, ContextTopic, Origin, PendingQuestion, Target, analyze
from thai_ai.response_planner import Answer, plan_response

root = Path("reports")
r1 = (root / "thai-conversation-exploratory-r1.md").read_bytes()
r1_lock = r1.split(b"<!-- expectation-lock-start -->\n", 1)[1].split(b"<!-- expectation-lock-end -->", 1)[0]
assert sha256(r1_lock).hexdigest() == "3d0ee31e1fd5dba0ba17a742b9b93af8dffc9d928a418aecbd77c35e7f7da62e"
criteria = (root / "thai-conversation-standalone-r4.md").read_bytes().split("\n## การทำซ้ำ".encode(), 1)[0]
assert sha256(criteria).hexdigest() == "5d36a4cf070a7dd7746715efd3f3956c26ed2f3b246640327b854e145a6585f1"

source = dict((code, (json.loads(value), meaning)) for code, value, meaning in re.findall(
    r"^\| ([SABCDE]\d\d) \| \x60(.*?)\x60 \| (.+) \|$", r1_lock.decode(), re.M))
expected = {}
for group, main, acts, strategy in re.findall(r"^\| ([SABCDE]\d\d.*?) \| (.*?) \| (.*?) \| ([A-Z_]+) \|$",
                                              criteria.decode(), re.M):
    for code in group.split(" · "):
        if "–" in code:
            first, last = code.split("–")
            for index in range(int(first[1:]), int(last[1:]) + 1):
                expected[f"{first[0]}{index:02}"] = (main, set(acts.split(" + ")), strategy)
        else:
            expected[code] = (main, set(acts.split(" + ")), strategy)
assert set(expected) == set(source) and len(source) == 63
options = (
    Answer("CAPABILITY", None, "VALUE", "ผมวิเคราะห์ข้อความภาษาไทยตามกรอบที่รองรับและอธิบายผลได้ครับ"),
    Answer("IDENTITY", None, "VALUE", "ผมเป็นระบบสนทนาภาษาไทยแบบใช้กฎครับ"),
    Answer("DO_ACTIVITY", None, "THEME", "ผมกำลังประมวลผลข้อความนี้ครับ"),
    Answer("EAT", None, "VALUE", "ผมเป็นโปรแกรม จึงไม่ได้กินอาหารครับ"),
)

def inspect(result):
    segments = {segment.id: segment for segment in result.segments}
    def public(key):
        while key is not None:
            segment = segments[key]
            if segment.kind in ("QUOTE", "EMBEDDED", "CONDITION"):
                return False
            key = segment.parent_id
        return True
    selected = [item.interpretation for item in result.candidates if item.id in result.selected]
    acts = {act.function for item in selected for act in item.acts if public(act.segment_id)}
    if not acts and any(item.disposition == "COMPETING" for item in result.candidates):
        acts = {"?"}
    frames = {frame.id: frame for item in selected for frame in item.frames}
    moods = [mood for item in selected for mood in item.affects]
    return acts, frames, moods

def evaluate():
    history = ()
    previous = None
    rows = {}
    for code, (text, _) in source.items():
        sid = code if code.startswith("S") else code[0]
        if sid != previous:
            history = ()
        result = analyze(text)
        plan = plan_response(result, available_answers=options, recent_variants=history)
        assert result.write_authorized is False and plan.text is not None
        acts, frames, moods = inspect(result)
        rows[code] = (sid, result, plan, acts, frames, moods)
        previous = sid
        history = (*history, plan.variant_id)[-3:]
    return rows

rows = evaluate()
assert rows == evaluate()
for code, (sid, result, plan, acts, frames, moods) in rows.items():
    owners = tuple(target.role for frame in frames.values() for arg in frame.arguments if arg.role == "OWNER"
                   for target in arg.value.targets)
    print(code, result.status, "+".join(sorted(acts)), [frame.predicate for frame in frames.values()],
          owners, plan.strategy, plan.text)
print("ACTS", sum(acts == expected[code][1] for code, (_, _, _, acts, _, _) in rows.items()))
print("STRATEGY", sum(plan.strategy == expected[code][2] for code, (_, _, plan, _, _, _) in rows.items()))
print("STATS", Counter(result.status for _, result, *_ in rows.values()),
      Counter(plan.strategy for _, _, plan, *_ in rows.values()))
print("OWNERSHIP", sum(
    any(target.role == ("THIRD_PARTY" if "[T]" in meaning else "SPEAKER")
        for frame in rows[code][4].values() for arg in frame.arguments if arg.role == "OWNER"
        for target in arg.value.targets)
    for code, (_, meaning) in source.items() if "[U]" in meaning or "[T]" in meaning
))
print("LONGEST", max(sum(1 for _ in run) for _, run in groupby(rows.values(), key=lambda row: (row[0], row[2].text))))

def cards(sid, topic, *, two=False):
    origin = Origin(sid, 0, 1, "previous", "USER", "cards")
    active = ContextTopic(topic, Origin(sid, 0, 1, "previous", "USER", topic))
    objects = (Target("forest", "OBJECT", origin, label="โปสการ์ดรูปป่า"),)
    if two:
        objects += (Target("sea", "OBJECT", origin, label="โปสการ์ดรูปทะเล"),)
    return AnalysisContext(ContextStamp(sid, 0, 2, "current"), topic=active, referents=objects)

asker = Origin("d", 0, 1, "previous", "PUBLISHED_ASSISTANT")
status = PendingQuestion("ACTIVITY_STATUS", asker, Target("attachment", "EVENT", asker))
for code, context, answers in (
    ("B02", cards("b", "cards"), (Answer("STORE", "forest", "VALUE", "ถ้าหมายถึงโปสการ์ดรูปป่า เก็บในซองได้ครับ"),)),
    ("B04", cards("b", "homework"), ()),
    ("C02", cards("c", "cards", two=True), ()),
    ("D02", AnalysisContext(ContextStamp("d", 0, 2, "current"), pending_question=status), ()),
):
    plan = plan_response(analyze(source[code][0], context=context), available_answers=answers)
    print("ORACLE", code, plan.target.status, [target.id for target in plan.target.targets], plan.target.reason,
          plan.strategy, plan.text)
PY
```

## ผลที่รันจริง

`python3 -B -` บน macOS arm64 / CPython 3.14.8 ได้ Exit 0 รัน 63 Turn ใน 38 Sessions ซ้ำสองครั้งได้ผลเท่ากันทั้ง Analysis, Plan และ variant IDs ผลรอบหลักมี `COVERED` 18, `PARTIAL` 15 และ `NO_ANALYSIS` 30 กรณี ใน 30 กรณีนั้น 29 เป็น `UNSUPPORTED_FORM` และ S14 มีหลักฐานการอ่านได้สองแบบจึงขอชี้แจง

| มิติ | ผล | ขอบเขต |
| --- | --- | --- |
| Interpretation | 32/63 | S01, S06–S11, S14, S15, S18, S23, S26–S28, S32, A01–A08, B02, B04, C02, C05, D02, E01–E04 ตรงสารหลักตามตาราง กรณีมีหน้าที่ซ้ำเก็บแยกตาม frame |
| Dialogue Act | 32/63 | เทียบชุด function ระดับ Turn รวม trace ของ S14 ที่ไม่เลือกทั้งสองแบบ |
| Name ownership | 8/9 | A09 ไม่อ่านรูปแก้ข้อมูลทั้งข้อความ การจำชื่อผ่าน Production Session API ประเมินแยกตามหลักฐานเดิม |
| Context ในรอบหลัก | 4/18 | A07, B04, C05, E01 ขอรายละเอียดที่เข้ากับเป้าหมายโดยไม่มี snapshot รอบนี้ไม่มีการผูกตัวอ้างย้อนหลัง |
| Response strategy | 26/63 | เทียบ strategy ที่ตรึงก่อนรัน กลยุทธ์แจ้งข้อจำกัดเรื่องชื่อจึงต่างจากเป้าหมายตอบชื่อ แม้ถ้อยคำบางกรณีเหมาะกับข้อมูลที่มี |
| Appropriateness | 17/63 | S01, S06–S11, S14, S26–S28, S32, A01, A07, B04, C05 และ E01 ผู้ตรวจหนึ่งคนอ่านถ้อยคำจริง นับ A01 ที่ระบุว่ายังไม่มีข้อมูลชื่อ และไม่นับการรับทราบทั่วไปเมื่อโจทย์ต้องรับเรื่องหรือระบุเจ้าของให้ชัด |
| Repetition | fallback 29/63 · ติดกันสูงสุด 3 Turn | นับข้อความแบบตรงตัวและตัดขอบ Session ใช้เพียง variant IDs ที่ caller ส่งกลับ |

รอบ synthetic context ทำได้ **4/4** ตาม fixture B02 ผูก `forest` และใช้คำตอบที่ caller อนุญาต B04 ให้ `TOPIC_CHANGED` โดยไม่ทวนการ์ดเก่า C02 แสดงสองตัวเลือกและให้ `MULTIPLE_TARGETS` ส่วน D02 ผูก `attachment` กับคำถามที่สมมติว่าเผยแพร่แล้ว และเลือกตอบรับ การสร้าง snapshot ต่อเนื่องจากผลจริงยังรอการประเมินหลังมี adapter

«ทำอารัยอยู่» และ «ทำอารัยได้» ใช้ WH slot เดียวกันแล้วให้ modal แยกหน้าที่ คำขอซ้อนแยกการปฏิเสธคำขอออกจากการขอให้ทำสิ่งที่อยู่ในขอบปฏิเสธ ผลวิเคราะห์เปิดหลักฐาน owner, scope และเวลาให้ตรวจเทียบคำพูดตรง คำอ้าง และข้อความสมมติ Planner เลือก strategy ก่อนใช้ history เลี่ยงซ้ำ

ข้อจำกัดที่พบ ได้แก่ คำทักตัดคำ S02, การเล่าด้วยประธานละและ emoji S16, กรอบความสับสน S20 และการแก้ชื่อเต็ม A09 ใน S15 ระบบเห็นสองช่วงเวลาและตำแหน่งปฏิเสธได้ แต่เลือกถามต่อทั้งที่ R1 คาดการรับเรื่อง รูปคำถาม A05 ก็ยังถามยืนยัน/บอกชื่อ แทนถามเจ้าของชื่อ การเพิ่ม variant เพียงอย่างเดียวไม่แก้สองกรณีนี้ ส่วนความเป็นธรรมชาติยังไม่ได้วัดด้วยผู้ประเมินหลายคน และ Linux/Windows เป็น `NOT_TESTED` สำหรับ R4

### Engineering review

Runtime ใช้ Standard Library และอาศัย code-point offsets ของ Python การพอร์ตต้องตรึงพฤติกรรม regex กับ Unicode normalization ให้ตรงกัน แยก records, grammar, การอ่าน context, arbitration และการวางคำตอบออกเป็นโมดูลเพื่อให้ตรวจ trace และเปลี่ยนทรัพยากรภาษาทีละส่วนได้ ขนาดผลวิเคราะห์เพิ่มตามจำนวน segment และ candidate ส่วน weak boundaries ใช้การตรวจกรอบซ้ำเมื่อช่องว่างอ่านได้ทั้งในและระหว่าง clause

บนเครื่องทดสอบจับเวลาด้วย `perf_counter()` สามครั้งต่อ input แล้วใช้ median รวม Analyzer กับ Planner ข้อความ «คำ » ซ้ำ 2,500 ครั้งมี 7,500 code points ใช้ 15.3 ms ส่วน «สวัสดี » ซ้ำ 2,500 ครั้งมี 17,500 code points คืน 2,500 segments และใช้ 291.6 ms ค่านี้แสดงต้นทุนในสองรูปที่วัด ยังไม่ครอบคลุม quote ซ้อน การแบ่งคำที่กำกวมหลายทาง หรือหน่วยความจำสูงสุด ข้อจำกัดด้านภาษาข้างต้นใช้ผลประเมิน 63 Turn แยกจากการทดลองเวลา
