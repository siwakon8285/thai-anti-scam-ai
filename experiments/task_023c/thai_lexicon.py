"""Thai lexical classes for the isolated transaction grammar."""

LEXEMES = {
    ("PERSON", "SPEAKER"): ("ฉัน", "ผม", "ดิฉัน"),
    ("PAY", "PAY"): ("จ่าย", "เสีย"),
    ("RECEIVE", "RECEIVE"): ("ได้รับ", "รับ"),
    ("CATEGORY", "MEALS"): ("ค่าอาหารกลางวัน", "ค่าอาหาร", "ค่าอาหารเที่ยง"),
    ("CATEGORY", "SALARY"): ("เงินเดือน", "ค่าจ้าง"),
    ("CATEGORY", "TRANSPORT"): ("ค่าเดินทาง", "ค่ารถ"),
    ("DATE_CUE", "YESTERDAY"): ("เมื่อวาน", "เมื่อวานนี้"),
    ("DATE_CUE", "TODAY"): ("วันนี้",),
    ("CURRENCY", "THB"): ("บาท", "฿"),
    ("NEG", "NEG"): ("ไม่ได้", "ไม่"),
    ("NEG_AMOUNT", "NEG"): ("ไม่ใช่",),
    ("ASK_VALUE", "AMOUNT"): ("เท่าไร", "เท่าไหร่", "กี่บาท"),
    ("CONFIRM", "TRUTH"): ("ใช่ไหม", "หรือเปล่า"),
    ("CORRECT", "CORRECT"): ("แก้", "แก้ไข"),
    ("REQUEST", "REQUEST"): ("ขอ",),
    ("FROM", "FROM"): ("จาก",),
    ("TO", "TO"): ("ให้",),
    ("REPLACE_WITH", "TO"): ("เป็น",),
    ("MONEY_WORD", "MONEY"): ("เงิน",),
    ("SAY", "SAY"): ("พูดว่า", "บอกว่า"),
    ("IF", "IF"): ("ถ้า", "หาก"),
    ("FOLLOW", "FOLLOW"): ("แล้ว",),
    ("TAIL", "TAIL"): ("ล่ะ", "ครับ", "ค่ะ"),
    ("DATE_PREFIX", "DATE"): ("วันที่",),
    ("CLOCK_PREFIX", "TIME"): ("เวลา",),
    ("CLOCK_SUFFIX", "TIME"): ("น.",),
    ("BUT", "BUT"): ("แต่",),
} | {
    ("MONTH", str(index)): (month,)
    for index, month in enumerate(("มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน",
                                   "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"), 1)
}
