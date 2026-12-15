"""Owner-review behavioral oracles for TASK-022-R2, independent of Runtime."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Step:
    text: str
    route: str | None = None
    name_status: str | None = None
    exact: str | None = None
    intent: str | None = None
    rule: str | None = None
    question: tuple[str, str, str] | None = None
    no_question: bool = False
    resolution: str | None = None
    reason: str | None = None
    answers: int | None = None  # One-based step index of the published question.
    value: str | None = None
    acts: tuple[str, ...] = ()
    predicate: str | None = None
    frame_scope: tuple[str, str, str, str] | None = None  # predicate, mode, polarity, source
    strategy: str | None = None
    includes: tuple[str, ...] = ()
    excludes: tuple[str, ...] = ()


GREETING = Step("สวัสดีครับ", route="LEGACY", exact="สวัสดีครับ ยินดีที่ได้คุยด้วยครับ",
                intent="GREETING", rule="greeting.direct", no_question=True)
AFFIRM_CLARIFY = Step("ใช่", route="NAME", name_status="AFFIRMATION_CLARIFICATION",
                      exact="ขอรายละเอียดอีกนิดครับ คุณหมายถึงเรื่องไหน",
                      rule="conversation.affirmation", no_question=True)
SET_NAME = Step("ผมชื่อเมฆครับ", route="NAME", name_status="SET",
                exact="ยินดีที่ได้รู้จักครับ คุณเมฆ", rule="name.introduce", no_question=True)
CONFLICT = Step("ผมชื่อฟ้าครับ", route="NAME", name_status="CONFLICT",
                exact="ถ้าต้องการแก้ชื่อ กรุณาบอกให้ครบประโยคครับ เช่น เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อฟ้า",
                no_question=True)
BLANK = Step("", route="LEGACY", intent="EMPTY_INPUT", exact="กรุณาพิมพ์ข้อความก่อนครับ",
             no_question=True)
FORMAT_ONLY = Step("\u200b", route="LEGACY", intent="UNKNOWN",
                   exact="ข้อความนี้ยังตีความไม่ได้ครับ กรุณาพิมพ์รายละเอียดเพิ่มเติมครับ", no_question=True)

BOX = Step("ผมวางกล่องไว้")
BOX_COLOR = Step("ผมวางกล่องสีฟ้าไว้")
ASK_CONFIRM = Step("อันนั้นแหละที่ผมหมายถึง", question=("YES_NO", "TRUTH", "IS_REFERENT"),
                   includes=("กล่อง",))
ASK_EAT = Step("วันนี้ยุ่งมากช่วงมื้อเที่ยง อยากเล่าให้ฟัง",
               question=("ACTIVITY_STATUS", "COMPLETION", "EAT_MEAL"), includes=("กิน",))
ASK_WORK = Step("ผมทำงานอยู่ อยากเล่าให้ฟัง",
                question=("ACTIVITY_STATUS", "COMPLETION", "FINISH_WORK"), includes=("เสร็จ",))
ASK_CAUSE = Step("เหนื่อยอะ", question=("OPEN", "CAUSE", "EXPERIENCE_CAUSE"))
ASK_DEGREE = Step("ผมเบื่อจัง อยากคุยเรื่องนี้ต่อ", question=("OPEN", "DEGREE", "AFFECT_DEGREE"),
                  includes=("เบื่อ",))
WORK_REST = Step("ทำงานทั้งวันเลย", question=("ACTIVITY_STATUS", "COMPLETION", "REST"),
                 answers=1, includes=("งาน", "พัก"))
TRAVEL_REST = Step("เดินทางทั้งวันเลย", question=("ACTIVITY_STATUS", "COMPLETION", "REST"),
                   answers=1, includes=("เดินทาง", "พัก"))
TWO_OBJECTS = Step("ผมวางกล่องสีฟ้ากับแก้วสีเขียวไว้")
ASK_OBJECT = Step("อันนั้นสีอะไร", resolution="AMBIGUOUS",
                  question=("CHOICE", "REFERENT", "SELECT_REFERENT"), includes=("กล่อง", "แก้ว"))
STALE_OBJECT = Step("อันนั้นสีอะไร", resolution="UNRESOLVED", reason="CONTEXT_EXPIRED")


def status_answer(text, asked_at, value):
    return Step(text, route="CONTEXTUAL", resolution="RESOLVED", answers=asked_at,
                value=value, acts=("ANSWER",), predicate="ACTIVITY_STATUS", no_question=True)


DIALOGUES = (
    ("D01 legacy", (GREETING,
                    Step("คุณคือใคร", route="LEGACY", intent="BOT_IDENTITY", rule="identity.direct",
                         exact="ผมคือ thai-anti-scam-ai เป็นต้นแบบบอตภาษาไทยที่พัฒนาขึ้นเพื่อช่วยตรวจจับการหลอกลวงครับ",
                         no_question=True),
                    Step("คุณทำอะไรได้บ้าง", route="LEGACY", intent="BOT_CAPABILITIES", rule="capabilities.direct",
                         exact="ตอนนี้ผมรองรับการทักทาย แนะนำตัว และพูดคุยภาษาไทยพื้นฐานได้ครับ "
                               "แต่ยังไม่สามารถตรวจจับการหลอกลวงได้", no_question=True))),
    ("D02 affirmation", (AFFIRM_CLARIFY,)),
    ("D02 denial", (Step("ไม่ใช่", resolution="UNRESOLVED", acts=("DENY",), strategy="CONTEXT_CLARIFY"),)),
    ("D03 affirm", (BOX, ASK_CONFIRM, Step("ใช่", route="CONTEXTUAL", answers=2, value="AFFIRMED",
                                          acts=("AFFIRM",), no_question=True))),
    ("D03 deny", (BOX, ASK_CONFIRM, Step("ไม่ใช่", answers=2, value="DENIED", acts=("DENY",), no_question=True))),
    ("D04 conflict", (SET_NAME, CONFLICT, AFFIRM_CLARIFY,
                      Step("ผมชื่ออะไรนะ", route="NAME", name_status="RECALLED",
                           exact="คุณบอกให้ผมเรียกคุณว่า เมฆ ครับ"),
                      Step("เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อฟ้า", route="NAME", name_status="CORRECTED",
                           exact="รับทราบครับ จากนี้ผมจะเรียกคุณว่า ฟ้า"))),
    ("D05 eating", (ASK_EAT, status_answer("ยังเลย", 1, "NOT_YET"))),
    ("D05 work", (ASK_WORK, status_answer("ยังเลย", 1, "NOT_YET"))),
    ("D05 no question", (Step("ยังเลย", resolution="UNRESOLVED", reason="MISSING_TARGET",
                              strategy="CONTEXT_CLARIFY"),)),
    ("D05 known status", (Step("ยังไม่ได้กินข้าวเลย", no_question=True),
                          Step("ยังเลย", resolution="UNRESOLVED"))),
    ("D06 short", (ASK_WORK, status_answer("ยัง", 1, "NOT_YET"))),
    ("D06 complete", (ASK_EAT, status_answer("แล้ว", 1, "COMPLETE"))),
    ("D06 wrong shape", (ASK_WORK, Step("ไม่ใช่", resolution="UNRESOLVED", reason="INCOMPATIBLE_TARGET",
                                       strategy="CONTEXT_CLARIFY"))),
    ("D07 single referent", (BOX_COLOR, Step("อันนั้นสีอะไร", resolution="RESOLVED", strategy="DIRECT_ANSWER",
                                           predicate="COLOR", includes=("สีฟ้า",)))),
    ("D07 ambiguity", (TWO_OBJECTS, ASK_OBJECT)),
    ("D07 no referent", (Step("อันนั้นสีอะไร", resolution="UNRESOLVED", reason="MISSING_TARGET"),)),
    ("D08 renew referent only", (BOX_COLOR, Step("กล่องยังอยู่ตรงนี้"),
                                 Step("อันนั้นสีอะไร", resolution="RESOLVED", excludes=("สีฟ้า",)))),
    ("D08 expire", (BOX_COLOR, Step("อ๋อ"), STALE_OBJECT)),
    ("D08 switch", (BOX_COLOR, Step("เปลี่ยนเรื่องนะ อันนั้นสีอะไร", resolution="UNRESOLVED",
                                    reason="TOPIC_CHANGED", acts=("SWITCH_TOPIC",)))),
    ("D09 re-entry", (BOX_COLOR, Step("เปลี่ยนเรื่องนะ"), Step("กลับมาเรื่องกล่อง"),
                      Step("อันนั้นสีอะไร", resolution="RESOLVED", excludes=("สีฟ้า",)))),
    ("D09 no archive", (BOX_COLOR, Step("เปลี่ยนเรื่องนะ"), Step("กลับมาเรื่องเดิม",
                                                                resolution="UNRESOLVED"))),
    ("D10 omitted owner", (SET_NAME, Step("ชื่ออะไรนะ", resolution="UNRESOLVED", includes=("ชื่อ",)))),
    ("D10 third party", (Step("เพื่อนผมชื่อฟ้าครับ", route="NAME", name_status="THIRD_PARTY_ACKNOWLEDGED"),
                         Step("เขาชื่ออะไรนะ", excludes=("ฟ้า",)))),
    ("D11 role switch", (Step("ผมกำลังทำงานอยู่"),
                         Step("แล้วคุณล่ะ", resolution="RESOLVED", acts=("REQUEST_INFO",),
                              excludes=("ผมก็ทำงาน",)))),
    ("D11 no prior act", (Step("แล้วคุณล่ะ", resolution="UNRESOLVED", reason="MISSING_TARGET"),)),
    ("D12 why", (Step("ผมส่งไฟล์ไม่ได้เพราะไฟล์ใหญ่"),
                 Step("ทำไม", resolution="RESOLVED", predicate="WHY", includes=("ไฟล์ใหญ่",)))),
    ("D12 bare why", (Step("ทำไม", resolution="UNRESOLVED", reason="MISSING_TARGET"),)),
    ("D13 prior topic", (Step("ผมส่งงานทันแล้ว"), Step("เรื่องเมื่อกี้", resolution="RESOLVED"))),
    ("D13 same", (Step("ปกติผมนั่งรถไฟไปทำงาน วันนี้อยากเล่าเรื่องเดินทาง",
                       question=("YES_NO", "TRUTH", "SAME_TRAVEL_MODE"), includes=("รถไฟ",)),
                  Step("เหมือนเดิม", answers=1, value="AFFIRMED"))),
    ("D14 low degree", (ASK_DEGREE, Step("นิดหน่อย", answers=1, value="LOW", no_question=True))),
    ("D14 high degree", (ASK_DEGREE, Step("มากเลย", answers=1, value="HIGH", no_question=True))),
    ("D14 incompatible", (ASK_WORK, Step("มากเลย", resolution="UNRESOLVED",
                                         reason="INCOMPATIBLE_TARGET"))),
    ("D14 no degree antecedent", (Step("นิดหน่อย", resolution="UNRESOLVED", reason="MISSING_TARGET"),)),
    ("D15 work and rest", (ASK_CAUSE, WORK_REST, status_answer("ยังเลย", 2, "NOT_YET"))),
    ("D16 travel and rest", (ASK_CAUSE, TRAVEL_REST, status_answer("ยังเลย", 2, "NOT_YET"))),
    ("D16 rest known", (Step("ผมทำงานทั้งวันแต่ได้พักแล้วครับ", no_question=True),)),
    ("D17 mixed affect", (Step("ผมดีใจที่สอบผ่าน", predicate="FEEL"),
                          Step("แต่เมื่อวานผมเสียใจที่พลาดนัด", predicate="FEEL"),
                          Step("ตอนนี้ไม่เสียใจแล้ว", frame_scope=("FEEL", "ASSERTED", "NEGATIVE", "DIRECT")))),
    ("D17 hypothetical", (Step("ถ้าสอบผ่านคงดีใจ", frame_scope=("FEEL", "HYPOTHETICAL", "POSITIVE", "DIRECT"),
                                excludes=("ยินดีด้วยที่สอบผ่าน",)),)),
    ("D18 quoted affect", (Step('เพื่อนพูดว่า "ผมดีใจมาก"', predicate="REPORT",
                                excludes=("คุณดีใจ",)),)),
    ("D18 emoji conflict", (Step("ดีมากเลย 😅 ไฟล์หายอีกแล้ว", includes=("ไฟล์",), excludes=("คุณดีใจ",)),)),
    ("D19 future", (Step("วันนี้ผมจะส่งไฟล์"), Step("เหมือนเดิม", resolution="UNRESOLVED",
                                                   excludes=("ส่งเสร็จแล้ว",)))),
    ("D19 no cause", (Step("เมื่อวานผมส่งไฟล์แล้ว"), Step("ทำไม", predicate="WHY", strategy="CONTEXT_CLARIFY"))),
    ("L02 expires on greeting", (ASK_CAUSE, WORK_REST, GREETING, Step("ยังเลย", resolution="UNRESOLVED",
                                                                    reason="CONTEXT_EXPIRED"))),
    ("L03 survives non-content", (ASK_WORK, BLANK, FORMAT_ONLY, status_answer("ยังเลย", 1, "NOT_YET"))),
    ("R06 unknown yes/no", (BOX, ASK_CONFIRM, Step("ไม่รู้", answers=2, value="UNKNOWN", no_question=True))),
    ("R06 unknown status", (ASK_EAT, Step("ไม่รู้", answers=1, value="UNKNOWN", no_question=True))),
    ("R06 unknown degree", (ASK_DEGREE, Step("ไม่รู้", answers=1, value="UNKNOWN", no_question=True))),
    ("R06 unknown choice", (TWO_OBJECTS, ASK_OBJECT, Step("ไม่รู้", answers=2, value="UNKNOWN", no_question=True))),
    ("R06 unknown free", (Step("ไม่รู้", no_question=True),)),
    ("R08 over-capacity", (Step("ผมวางแก้วหนึ่ง แก้วสอง แก้วสาม แก้วสี่ แก้วห้า แก้วหก แก้วเจ็ด แก้วแปด แก้วเก้าไว้"),
                            Step("อันนั้นสีอะไร", resolution="UNRESOLVED", reason="CONTEXT_CAPACITY"))),
)
