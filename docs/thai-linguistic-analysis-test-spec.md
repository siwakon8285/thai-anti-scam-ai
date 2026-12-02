# ผลคาดหวังก่อน Implement ตัววิเคราะห์ภาษาไทย

**TASK-021-R2 · Proposed Test-first specification**

ใช้ผลคาดหวังในหน้านี้เป็น oracle เมื่อ Owner อนุมัติ ตรึงก่อนเขียน analyzer และ planner กรณีเป็นข้อความสมมติและ context ที่สร้างด้วยมือ [สัญญา R2](thai-linguistic-analysis-contract.md)

## 1. วิธีอ่านและตรวจผล

- คอลัมน์ผลระบุ assertions ขั้นต่ำ ให้ตรวจฟิลด์ที่ระบุแบบตรงค่า ชุด acts ต้องเรียงตามตำแหน่ง NFC และตาม semantic key เมื่ออยู่ในช่วงเดียว เครื่องหมาย `→` ในคอลัมน์ผลแสดง scope หรือ target ตามที่ระบุ
- สถานะย่อ `C/P/N` คือ `COVERED/PARTIAL/NO_ANALYSIS` ทุกกรณีต้องได้ `write_authorized=False` ไม่มี delta, ไม่มีการเรียก Session transition/Engine จาก analyzer และ snapshot เดิมเท่ากันหลังเรียก ค่าว่าง `None` ใน oracle ห้ามแทนด้วยข้อมูลที่เดาเอง
- หากไม่ระบุ context ให้ใช้ `None` ผลข้าม Turn ใช้ fixtures ใน §2 และเปรียบเทียบ refs ตาม ID ไม่จับคู่จากถ้อยคำตอบ รหัส A/B ใน fixtures เป็น ID สมมติ และรูป `[a,b)` เป็น code-point span ตามสัญญา
- Assert plan สำหรับแถวที่ระบุ strategy เท่านั้น ใช้ catalog จำลองที่ให้คำตอบเรื่องความสามารถของบอต และให้ `available_answers` จาก fact สีของ fixture โดยระบุ `target_id` กับ origin ทุกค่า ต้อง match target ที่ผ่าน guard ก่อนให้ `DIRECT_ANSWER` ไม่มีข้อมูลสดหรือการอ้างความสามารถทางกาย คำตอบเชิงคุณภาพใช้ rubric §6

## 2. บริบทสมมติ

| Fixture | ชุดข้อมูลที่กำหนดก่อนรัน |
| --- | --- |
| `POLAR` | Session `a`, gen 0, คำขอ index 5 Turn `t5` PendingQuestion จาก `PUBLISHED_ASSISTANT t4` index 4, shape YES_NO, proposition `p_name` ว่า «หมายถึงชื่อที่ใช้เรียกคุณใช่ไหม» ไม่ให้สิทธิ์แก้ชื่อ |
| `CHOICE` | เหมือน POLAR แต่ pending เป็น CHOICE ว่าให้เลือก `obj1` หรือ `obj2` |
| `STATUS` | เหมือน POLAR แต่เป็น ACTIVITY_STATUS ของ event `attach_file` จาก «แนบไฟล์เสร็จหรือยัง» |
| `ONE` | Session `a`, gen 0, req index 5/t5 Topic `cards` จาก USER t4/index 4 มี referent OBJECT `card_forest` จาก t4 ใต้ topic นี้ พร้อม fact สีเขียวของ card_forest จาก t4 |
| `TWO` | เหมือน ONE แต่เพิ่ม OBJECT `card_sea` ที่เข้ากรอบเดียวกันจาก USER t4 และมี fact สีฟ้า ไม่มีหลักฐานให้เรียงความเด่นต่างกัน |
| `SWITCHED` | คำขอเดียวกับ ONE Topic ปัจจุบัน `homework` จาก USER t4/index 4 เก็บ candidate referent และ fact ของ `cards` ไว้ทดสอบ scope ทั้งสองยังมี origin t4 |
| `EXPIRED` | เหมือน ONE แต่คำขอ index 6/t6 ให้ทั้ง topic และ referent เดิมอายุสอง Turn |
| `SWAP` | Session `a`, gen 0, req index 5/t5 Topic `capabilities` และ previous act จาก USER t4 เป็น STATE ว่า «ผมวาดรูปได้» มี frame CAPABILITY ของผู้พูด ผู้ถามปัจจุบันยังเป็นคนเดิม |
| `APOLOGY` / `OFFER` | Session `a`, gen 0, req index 5/t5 previous act จากผู้ช่วย t4 ที่แสดงแล้ว เป็น APOLOGIZE (`apology4`) หรือ REQUEST_INFO เชิงข้อเสนอความช่วยเหลือ (`offer4`) โดยกำกับ topic คนละชนิด |
| `RESET` / `FOREIGN` | RESET คือ Session `a`, gen 1, index 0/turn `r0` พร้อมทุก contextual field ว่าง FOREIGN เหมือน ONE แต่ origin ของ referent เป็น Session `b` ทดสอบ invariant ก่อนเอา fact ไปใช้ |

ใช้ fixtures เหล่านี้สองระดับ ระดับ unit สร้าง record ตามตารางแล้วเรียกทีละกรณี ระดับหลาย Turn ให้ caller ทดสอบเพิ่ม origin จากสตริงคู่สนทนาที่กำหนดด้วยมือและเลื่อน index ตาม Contract โดยกติกา Expected Results ไม่ดึงจากผล analyzer ให้ทดสอบวงลำดับ ROLE ด้านล่างเพื่อยืนยัน behavior ที่ขึ้นกับ Turn และไม่ผูกกับความสามารถของ Terminal ปัจจุบัน

## 3. Mandatory contract cases

### A. รูปคำ โครงสร้าง และขอบเขต

| ID | ข้อความ | ผลขั้นต่ำที่ต้องตรง |
| --- | --- | --- |
| M01 | «ทำไร» | C REQUEST_INFO, DO_ACTIVITY, requested THEME, ADDRESSEE, QUESTIONED, `ask.activity` |
| M02 | «ทำอารัย» | เท่าความหมาย M01 `WH_THING` จาก อารัย NFC [2,7) มี transform ID และไม่มีการแก้ input |
| M03 | «ทำไรได้» | C REQUEST_INFO, CAPABILITY, ADDRESSEE, QUESTIONED, `ask.capability` ไม่มี DO_ACTIVITY ที่ SELECTED |
| M04 | «คุณทำอารัยได้บ้าง» | C เหมือน M03 ในหน้าที่และ frame แต่เจ้าของจาก «คุณ» และมี variant เฉพาะ WH slot |
| M05 | «มองเห็นไรฝุ่น» | N UNSUPPORTED_FORM ไม่มี WH_THING และไม่มี REQUEST_INFO |
| M06 | «ดีคับ» | C GREET, `greet.form`, SOCIAL_ACK, cue คับ อยู่ในช่องคำลงท้าย NFC [2,5) |
| M07 | «เสื้อคับ» | N UNSUPPORTED_FORM ไม่มี GREET และไม่มี particle จาก คับ |
| M08 | «หวัดดีจ้าา» | C GREET ด้วย cue ลากเสียงที่ได้รับอนุมัติ «จ้าา» NFC [6,10) |
| M09 | «กินยัง» | C REQUEST_INFO, EAT, QUESTIONED, ACTOR เป็น ADDRESSEE ตามกรอบถามคู่สนทนา; ไม่ assert ว่ากินแล้ว |
| M10 | «กินแล้ว» | P STATE, EAT, ASSERTED, COMPLETED, ACTOR UNRESOLVED และ time=None |
| M11 | «ผมยังไม่ได้กิน» | C STATE, EAT, SPEAKER, NEGATIVE, NOT_YET ปฏิเสธ EAT ด้วย NFC [2,11) ของ «ยังไม่ได้» |
| M12 | «ผมกล่าวลาแล้ว! ขอบคุณครับ» | P THANK ในช่วงหลัง ส่วนแรกเป็น UNCOVERED_SEGMENT ไม่มี act CLOSE จากคำ «ลา» ใน clause ที่อยู่นอกกรอบ |
| M13 | «สวัสดี ขอบคุณครับ» | C [GREET, THANK] NFC [0,6) และ [7,17); primary SOCIAL_ACK รองรับทั้งสองโดยไม่เพิ่มคำถาม |
| M14 | «สวัสดี คุณทำอารัยได้บ้าง» | C [GREET, REQUEST_INFO], CAPABILITY, DIRECT_ANSWER เมื่อมีคำตอบใน catalog, GREET เป็น secondary |
| M15 | «เพื่อนบอกว่า “สวัสดี แต่ผมชื่อเมฆ”» | C STATE ระดับบน Quote NFC [13,34) เป็น child ของ reporting clause ขอบ «แต่» อยู่ข้างใน quote ไม่มี GREET ที่สื่อจากผู้พูดปัจจุบัน และ NAME ใน quote มี owner ผู้ถูกอ้าง |
| M16 | «เพื่อนบอกว่า “ผมชื่อเมฆ» | P STATE เฉพาะ reporting cue, AMBIGUOUS_PARSE ที่ quote เปิดไม่ครบ ไม่มี direct NAME จากข้อความส่วนเปิดค้าง |
| M17 | «ผมไม่ได้ขอให้ลบรูป» | C STATE, REQUEST NEGATIVE มี DELETE embedded polarity POSITIVE mode REQUESTED, `REQUEST.negates=REQUEST` ไม่มี REQUEST_ACTION ระดับบน |
| M18 | «ขอให้ไม่ลบรูป» | C REQUEST_ACTION, REQUEST POSITIVE มี DELETE embedded NEGATIVE mode REQUESTED, `DELETE.negates=DELETE` actor ของกรอบคำขอเป็น ADDRESSEE |
| M19 | «เมื่อวานผมส่งรูปให้เพื่อนสองรูป แต่วันนี้ผมยังไม่ได้ส่งอีกชุด» | C [STATE, STATE]; SEND แรก PAST, SPEAKER, RECIPIENT THIRD_PARTY, QUANTITY 2 รูป SEND หลัง NEGATIVE, NOT_YET, PRESENT และไม่มีจำนวนที่ยืมจาก clause แรก |
| M20 | «พรุ่งนี้ผมจะส่งรูป» | C STATE, SEND, FUTURE, INTENDED, aspect=None และไม่มี assertion ว่าส่งแล้ว |
| M21 | «อยากส่งรูป» | P STATE, SEND, DESIRED, ACTOR UNRESOLVED, time=None |
| M22 | «ถ้าผมส่งรูปแล้ว คุณจะลบไหม» | C REQUEST_INFO ที่ consequent; SEND HYPOTHETICAL/COMPLETED ของ SPEAKER, DELETE QUESTIONED ของ ADDRESSEE ไม่มีหลักฐานว่าส่งหรือลบเกิดแล้ว |
| M23 | «ผมชื่อเมฆ» | C STATE, NAME, OWNER SPEAKER, value «เมฆ» เป็น NFC slice, analyzer คง no-write |
| M24 | «เพื่อนผมชื่อเมฆ» | C STATE, NAME, OWNER THIRD_PARTY, relation เพื่อนของผู้พูด, no-write |
| M25 | «ผมไม่ได้ชื่อเมฆ» | C STATE, NAME NEGATIVE, OWNER SPEAKER, กำกับ negates ของ NAME และไม่อนุญาตถอนชื่อ |
| M26 | «ผมชื่อเมฆใช่ไหม» | C REQUEST_INFO, NAME QUESTIONED, OWNER SPEAKER; ไม่ส่งเป็น STATE หรือ AFFIRM |
| M27 | «ถ้าผมชื่อเมฆ» | P NAME อยู่ใน CONDITION, HYPOTHETICAL มี consequent ขาด, ไม่เลือก STATE ของ fact ชื่อ |
| M28 | «เพื่อนบอกว่าผมชื่อเมฆ» | P STATE ของการรายงาน มี NAME REPORTED และ evidence attribution; «ผม» แบบ indirect report ใช้ OWNER UNRESOLVED เมื่อยังยืนยันมุมผู้กล่าวไม่ได้ |

### B. Context resolution, scope และความกำกวม

| ID | ข้อความ / fixture | ผลขั้นต่ำที่ต้องตรง |
| --- | --- | --- |
| M29 | «ใช่» / POLAR | C AFFIRM, RESOLVED `p_name`, origin t4, READ_CONTEXT, SOCIAL_ACK, no-write |
| M30 | «ใช่» / ว่าง | P AFFIRM, UNRESOLVED/MISSING_TARGET, CONTEXT_CLARIFY |
| M31 | «ใช่» / CHOICE | P AFFIRM, UNRESOLVED/INCOMPATIBLE_TARGET, CONTEXT_CLARIFY ให้เลือกชิ้นโดยไม่ถือว่าชิ้นใดถูกเลือก |
| M32 | «ไม่ใช่» / POLAR | C DENY, RESOLVED `p_name`, origin t4, SOCIAL_ACK และไม่มีสิทธิ์ถอนชื่อ |
| M33 | «ใช่ไหม» / ว่าง | P REQUEST_INFO, QUESTIONED proposition ขาด, UNRESOLVED/MISSING_TARGET, CONTEXT_CLARIFY |
| M34 | «ยัง» / STATUS | C ANSWER, `attach_file` RESOLVED, NOT_YET, NEGATIVE, origin t4, SOCIAL_ACK |
| M35 | «ยัง» / ว่าง | P ANSWER, NOT_YET, target UNRESOLVED, CONTEXT_CLARIFY ถามกิจกรรม |
| M36 | «อันนั้นสีอะไร» / ONE | C REQUEST_INFO COLOR, THEME RESOLVED `card_forest`, origin t4, DIRECT_ANSWER จำกัดสีเขียว |
| M37 | «อันนั้นสีอะไร» / TWO | P REQUEST_INFO COLOR, THEME AMBIGUOUS [`card_forest`, `card_sea`], MULTIPLE_TARGETS, REFERENCE_CLARIFY ไม่คืน fact สี |
| M38 | «อันนั้นสีอะไร» / SWITCHED | P REQUEST_INFO COLOR, THEME UNRESOLVED/TOPIC_CHANGED, REFERENCE_CLARIFY ไม่อ้าง cards |
| M39 | «อันนั้นสีอะไร» / EXPIRED | P REQUEST_INFO COLOR, THEME UNRESOLVED/CONTEXT_EXPIRED, REFERENCE_CLARIFY |
| M40 | «เปลี่ยนเรื่องนะ อันนั้นสีอะไร» / ONE | P [SWITCH_TOPIC, REQUEST_INFO] THEME UNRESOLVED/TOPIC_CHANGED แม้ origin ยังใหม่ |
| M41 | «แล้วคุณล่ะ» / SWAP | C REQUEST_INFO CAPABILITY, ACTOR ADDRESSEE, THEME «วาดรูป», ELLIPSIS ผูก previous frame/topic t4 และ CAPABILITY_LIMIT เมื่อ catalog ไม่มีข้อมูลว่าบอตวาดรูปได้ |
| M42 | «แล้วคุณล่ะ» / ว่าง | P REQUEST_INFO, predicate ไม่มีข้อมูลพอให้สร้าง frame, UNRESOLVED/MISSING_TARGET, CONTEXT_CLARIFY |
| M43 | «อันนั้นสีอะไร» / RESET | P REQUEST_INFO, THEME UNRESOLVED/MISSING_TARGET, ไม่มี origin gen 0 และไม่คืนสี |
| M44 | «อันนั้นสีอะไร» / FOREIGN | InvalidAnalysisContextError และไม่คืน Analysis |
| M45 | «ไม่เป็นไร» / APOLOGY | C ACKNOWLEDGE, RESOLVED `apology4`, SOCIAL_ACK ไม่ถามต่อ |
| M46 | «ไม่เป็นไร» / OFFER | C DENY, RESOLVED `offer4`, SOCIAL_ACK ไม่เสนอเรื่องเดิมซ้ำ |
| M47 | «ไม่เป็นไร» / ว่าง | N AMBIGUOUS_PARSE มี ACKNOWLEDGE/DENY แบบ COMPETING ทั้งคู่ ไม่มี act ที่ selected และใช้ CONTEXT_CLARIFY |

**ลำดับ ROLE** เริ่มจาก ONE รัน M36 แล้วจำลอง Turn คำบอกเปลี่ยนเรื่อง «เปลี่ยนเรื่องนะ ตอนนี้ผมจะส่งงาน» จากผู้ใช้ ยืนยัน SWITCH_TOPIC และ frame SEND จากนั้นสร้าง SWITCHED โดยให้ index เดินต่อจริงตาม fixture และกำหนด topic จาก Turn ล่าสุด ยืนยันผลแบบ M38 ต่อด้วย RESET แล้วต้องได้ผลแบบ M43 ใช้ Session อื่นที่มี referent เหมือนกันเปลี่ยน ID ตาม FOREIGN แล้วต้องปฏิเสธ context การทดสอบนี้ใช้ ID/index สัมพัทธ์จาก fixture ตามลำดับ ไม่ merge origin ของ Session สองตัว

### C. Social และ Emotional scope

| ID | ข้อความ | ผลขั้นต่ำที่ต้องตรง |
| --- | --- | --- |
| M48 | «เศร้า» | P FEEL, SADNESS/EXPLICIT owner UNRESOLVED, time=None, CONTEXT_CLARIFY แบบเป็นกลาง |
| M49 | «ไม่เศร้า» | P FEEL NEGATIVE, SADNESS/EXPLICIT owner UNRESOLVED, ไม่เลือก EMPATHETIC_ACK |
| M50 | «เพื่อนเศร้า» | C STATE, SADNESS/EXPLICIT ของ THIRD_PARTY, SOCIAL_ACK และไม่กล่าวว่าผู้ใช้เศร้า |
| M51 | «ถ้าแพ้คงเศร้า» | P LOSE ใน CONDITION และ FEEL/SADNESS ใน CONSEQUENT เป็น HYPOTHETICAL มี evidence ของ «คง» ไม่ยืนยันเหตุการณ์หรืออารมณ์ปัจจุบัน |
| M52 | «เมื่อวานผมเศร้า» | C FEEL SADNESS/EXPLICIT ของ SPEAKER, PAST, SOCIAL_ACK โดยคงอดีต |
| M53 | «ตอนนี้ผมเศร้า» | C FEEL SADNESS/EXPLICIT ของ SPEAKER, PRESENT, EMPATHETIC_ACK โดยไม่วินิจฉัย |
| M54 | «พรุ่งนี้ผมคงเศร้า» | C FEEL SADNESS/EXPLICIT ของ SPEAKER, FUTURE, POSSIBLE, ไม่เลือก EMPATHETIC_ACK ที่อ้างสภาพปัจจุบัน |
| M55 | «เพื่อนบอกว่า “ผมเศร้า”» | C รายงาน มี FEEL/SADNESS แขนง QUOTED, experiencer เป็นผู้ถูกอ้าง THIRD_PARTY ไม่เลือก empathy ที่กล่าวถึงอารมณ์ผู้ใช้ |
| M56 | «ผมดีใจ แต่ผมก็เหนื่อย» | C Affect สองรายการ JOY และ TIREDNESS ในคนละ segment ของ SPEAKER ไม่มีการแทนรายการแรกด้วยรายการหลัง |
| M57 | «วันนี้ผมสอบผ่านแล้ว ดีใจจัง» | C SHARE จากเหตุ PASS_EXAM ผู้พูด COMPLETED และ FEEL/JOY ในช่วงที่ผูกเจ้าของเดียวกัน เลือก CONGRATULATE |
| M58 | «เก่งมาก ทำไฟล์ผมหายอีกแล้ว 🙃» | P เลือกกรอบ STATE ของเหตุไฟล์หาย คง AMBIGUOUS_PARSE ของท่าที มี qualifier INFERRED, kind=None, ยังไม่ตั้ง owner อารมณ์ ไม่มี CONGRATULATE หรือยืนยันว่าประชด |
| M59 | «ขอโทษครับ ช่วยสรุปเรื่องแรกได้ไหม» | P [APOLOGIZE, REQUEST_ACTION] target ของคำขอ UNRESOLVED และ REFERENCE_CLARIFY ขอระบุเรื่องแรก โดยคง APOLOGIZE เป็น secondary |

### D. Unicode, errors และการเลือกผล

| ID | Fixture / JSON string | Assertions |
| --- | --- | --- |
| M60 | `"  ทำไรได้\t"` | C CAPABILITY; WH NFC [2,4) และ raw [4,6) slice «ไร» ตรงทั้งสอง view |
| M61 | `"\u00a0ผมชื่อก\u0e49\u0e38งครับ\t"` | C NAME; value NFC กุ้ง ช่วง [6,10), raw_span=None เพราะลำดับ marks เปลี่ยน ตรวจ raw [7,11) แยกอิสระจากผล |
| M62 | `"ผมชื่อ\"Cafe\u0301\""` | C NAME; surface เพื่อวิเคราะห์เป็น NFC «Café» ช่วง [7,11), raw_span=None ของ NFC เพราะ contraction; ไม่อ้างว่าชื่อนี้ผ่าน Name Memory V0.1 |
| M63 | `" \t"` และ `"\u200b"` | N โดยชนิด EMPTY/FORMAT_ONLY และ reason EMPTY_INPUT/FORMAT_ONLY ตามลำดับ |
| M64 | `"ก\u202e\u0000"` และ `"😀\ud800"` | ValueError เดิมที่ raw offset 1 สำหรับ bidi และ surrogate ตามลำดับ ใช้ code point ของอักขระแรกที่ผิด |
| M65 | built-in `bytes` และ subclass ของ `str` | ทั้งสองเป็น TypeError เดิมก่อนตรวจ context แม้ context เป็น FOREIGN |
| M66 | candidate เดี่ยวจำลองเสนอ NAME ของผู้ใช้จาก payload ใน quote | REJECTED/SCOPE_BLOCKED, ไม่ selected และไม่มีการเขียน |
| M67 | candidates จำลองที่ specialization เดียวกันต่างแค่ evidence และ ID | SELECTED หนึ่งตัว, EQUIVALENT อีกตัว รวม evidence และสลับ input order แล้ว trace เท่ากัน |
| M68 | parse จำลองสองแบบที่มี owner ต่างกันและทั้งคู่มีหลักฐานเท่ากัน | COMPETING ทั้งคู่/AMBIGUOUS_PARSE โดยไม่มี owner ที่ถูกเลือก; stable ID และลำดับ rules ไม่ใช้ชี้ขาด |
| M69 | dependency จำลองภายใน grammar ล้มด้วย exception ที่มีค่า payload | AnalysisProcessingError ข้อความคงที่ ไม่มี partial result, payload และ mutable side effect |
| M70 | ถาม «คุณทำอะไรได้» กับ catalog ว่าง / กับ catalog ผลตรง | C CAPABILITY ทั้งสอง กรณีแรก CAPABILITY_LIMIT ส่วนหลัง DIRECT_ANSWER แสดงว่าความสมบูรณ์ของ analysis แยกจากคำตอบ |
| M71 | variants `a,b,c` ความหมายเท่ากัน และ `d` เนื้อหาไม่ตรง | ประวัติว่างเลือก a/FIRST_ELIGIBLE, [a] เลือก b/AVOID_RECENT, [b,a,c] เก่า→ใหม่เลือก b/LEAST_RECENT และ `d` ไม่ผ่าน preconditions ทุกกรณี replay และสลับลำดับ catalog แล้วได้ ID เดิม |
| M72 | variant เหมาะเพียง `a` หรือผู้ใช้ขอคำตอบเดิมและ `a` ยังเหมาะ | ยอมซ้ำ a กรณีหลัง trace EXACT_REPEAT_REQUEST ห้ามสลับ strategy ไปข้อความทั่วไปเพื่อลดความซ้ำ |

### E. Combinations สำหรับตรวจการนำกฎกลับมาใช้

| ID | ข้อความ | ผลขั้นต่ำที่ต้องตรง |
| --- | --- | --- |
| M73 | «คุณทำอารัยครับ» | C REQUEST_INFO, DO_ACTIVITY, explicit ADDRESSEE และ variant ใช้ได้กับคำท้ายเดิม เมื่อถอด «ครับ» แล้วยังคง semantics |
| M74 | «ผมยังไม่ได้ส่งรูป ขอบคุณครับ» | C [STATE, THANK], SEND/NEGATIVE/NOT_YET ของ SPEAKER ใช้ negation/aspect construction เดียวกับ M11 จบ scope ก่อน THANK |
| M75 | «เมื่อวานเพื่อนผมเหนื่อย แต่ตอนนี้ผมดีใจ» | C สอง Affect แยก owner, time และ kind เป็น THIRD_PARTY/PAST/TIREDNESS กับ SPEAKER/PRESENT/JOY ไม่ข้าม clause และไม่มี achievement ที่ใช้แสดงความยินดี |
| M76 | «เพื่อนบอกว่า “ผมชื่อกุ้ง” แต่ผมชื่อเมฆ» | C สอง NAME frame ต่าง source, segment และ owner กุ้งเป็น QUOTED/THIRD_PARTY ส่วนเมฆเป็น DIRECT/SPEAKER ทั้งคู่ยัง no-write |
| M77 | «ตอนนี้อันนั้นสีอะไร» / TWO โดยสลับลำดับ referents | P REQUEST_INFO COLOR, PRESENT, AMBIGUOUS target IDs เดิม Trace ไม่เปลี่ยนเมื่อสลับ tuple |
| M78 | «เปลี่ยนเรื่องนะ ผมยังไม่ได้ส่งรูป» / STATUS | C [SWITCH_TOPIC, STATE], SEND ของ SPEAKER และ NOT_YET จากคำปัจจุบัน ไม่มี target `attach_file` จาก pending เดิม |

## 4. Exploratory linguistic cases

แต่ละชุดเก็บ candidate ที่พบและคำอธิบายข้อผิดพลาดแยกจากผล mandatory ใช้ศึกษาก่อนเพิ่มกรอบ

| Probe | ความหมายที่ตั้งไว้และสิ่งที่ต้องสังเกต |
| --- | --- |
| «หวัดดีค้าบ ✨», «hi ครับ», «ดีจัง» | สองรูปแรกทักได้ตามบริบท รูปหลังอาจตอบรับเรื่องเดิม วัดผลของ code switching, emoji และการลากเสียงต่อ guard |
| «จริงดิ» หลังข่าว / หลังคำกล่าวที่ยังสงสัย | ประหลาดใจหรือขอยืนยัน เก็บความกำกวมและไม่ใช้ ดิ เป็นอารมณ์ตายตัว |
| «ชื่อเขาเหรอ» หลัง quote ซ้อนและหลังเปลี่ยนเรื่อง | ตรวจขอบเสียงผู้พูดและ referent แข่งขัน ไม่อ่านชื่อผู้ใช้แทน |
| «กินข้าวยัง» หลังทัก / ในการถามสถานะงานเลี้ยง | คำถามกิจกรรมอาจแฝงการเริ่มคุย ทดลอง goal ทางสังคมโดยรักษาความหมายที่ตรวจได้ |
| «ผมเหงา» กับ «ห้องนี้เหงาจัง» | แนวทดลองเรื่อง experiencer และการใช้ affect ในการบรรยายบรรยากาศ |
| «มุกนี้ขำดีนะ» กับ «ดีมากเลย ไฟล์หายอีกแล้ว» | คำชมและเหตุการณ์ขัดกันได้ ต้องคงความไม่แน่ชัดเรื่องอารมณ์และเจตนา |

## 5. Regression และการประเมิน Before/After

- คง exact `Result`/evidence และเส้นทาง error ของ [Legacy](v0.1-regression-spec.md) กับ [Name Memory](v0.1-name-memory-contract.md) รวม name templates และ revision, Reset/Close, isolation, stale checks, Feedback และ CLI ตามสัญญาของแต่ละชั้น เทียบ analyzer แบบแยกข้างทางเพื่อให้การอ่านผลใหม่ไม่เปลี่ยน production API
- Baseline [R1](../reports/thai-conversation-exploratory-r1.md) คง 63 Turn / 38 Sessions และ expected block SHA-256 `3d0ee31e1fd5dba0ba17a742b9b93af8dffc9d928a418aecbd77c35e7f7da62e` ใช้ข้อความและเกณฑ์ชุดเดิมเมื่อเทียบ Before/After รายงานผลแต่ละมิติและเก็บ amendments แยกก่อนรันเมื่อจำเป็น
- เทสต์ใช้พฤติกรรมและ fixtures ที่เขียนไว้ข้างต้นเป็น oracle แยกจาก rule table ของ implementation จัดกลุ่มเทียบสถานะ, semantics, NFC/raw spans, provenance, rank/disposition, immutability และ write authorization ก่อนรันเทสต์ครั้งแรก ใช้กรณีประกอบที่สลับ pronoun, variant และ modal ตาม M01–M04 กับ M14 และไม่สร้าง expected ด้วย analyzer ที่กำลังทดสอบ

## 6. Human response-quality evaluation

ใช้บทสนทนาปลายเปิดและ rubric จาก [ข้อเสนอ R1](thai-conversation-architecture-proposal.md#แผนประเมินโดยมนุษย์) ให้ผู้ประเมินให้คะแนนแยกความถูกต้องของเป้าหมาย คำชี้แจงที่ลงรายละเอียดพอ และความเป็นธรรมชาติ จากนั้นนับความซ้ำต่อ Session พร้อมอธิบายการซ้ำที่เหมาะ เช่น ผู้ใช้ขอทวนคำตอบ ทดสอบคู่ surface variants โดยซ่อนชื่อรุ่นและตรวจว่าเนื้อหาหลัก, ข้อจำกัดและความสุภาพคงที่ รายงานผู้ประเมินและตัวหารตามจริง แยก opt-in feedback ออกจากเครื่องชี้วัดอย่างเป็นทางการ งานประเมินมนุษย์ TASK-021 ยังไม่เริ่ม และ Manual Review TASK-012 ยัง Pending 32/32
