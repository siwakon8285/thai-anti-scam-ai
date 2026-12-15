"""Public expected results fixed before R9 runtime changes."""

# Surface words, intended lexical candidate, NFC edit class, semantic core.
RECOVERY = (
    ("สวสดี", "สวัสดี", "INSERT", None, "GREET"),
    ("เหนื่ย", "เหนื่อย", "INSERT", "TIREDNESS", "STATE"),
    ("วันนี้เหนื่ออย", "เหนื่อย", "DELETE", "TIREDNESS", "STATE"),
    ("ไปสอปมา", "สอบ", "SUBSTITUTE", "EXAM", "SHARE"),
    ("เมื่อวานสเออ", None, None, None, None),
    ("วันนี้สนกุ", "สนุก", "TRANSPOSE", "ENJOYMENT", "STATE"),
    # Initial RED oracle labeled this SUBSTITUTE. The NFC source contains both
    # MAI EK and an extra MAI TRI, so the action is deletion. Keep both contrasts.
    ("ฉันเหนื่อ๊ย", "เหนื่อย", "DELETE", "TIREDNESS", "STATE"),
    ("ฉันเหนื๊อย", "เหนื่อย", "SUBSTITUTE", "TIREDNESS", "STATE"),
    ("เขาอ่านหนัง สือ", "หนังสือ", "DELETE_SPACE", "READ", "SHARE"),
)
INFORMAL = (
    ("หวัดดีคับ", "SUPPORTED", ("GREET",)),
    ("วันนี๊เหนื่อยมากกก", "SUPPORTED", ("STATE",)),
    ("ผ่านแร้ว", "SUPPORTED", ("SHARE",)),
    ("ทำไรอะ", "SUPPORTED", ("REQUEST_INFO",)),
    ("โอเคปะ", "SUPPORTED", ("CONFIRM",)),
    ("เออๆเจอกัน", "AMBIGUOUS", ("ACKNOWLEDGE",)),
    ("พอละ", "AMBIGUOUS", ()),
    ("ขี้เกียจว่ะ", "SUPPORTED", ("STATE",)),
)
PRESERVE = (
    ("อ่านข่าว", "SUPPORTED", "ข่าว"),
    ("กินข้าว", "SUPPORTED", "ข้าว"),
    ("กินข่าว", "UNSUPPORTED", None),
    ("อ่านข้าว", "UNSUPPORTED", None),
    ("วันนี้เหงื่อ", "UNSUPPORTED", None),
    ("เขาไปไกล", "UNSUPPORTED", None),
    ("เขาอยู่ใกล้", "UNSUPPORTED", None),
    ("ไม่เหงา", "SUPPORTED", None),
    ("เหงาไหม", "SUPPORTED", None),
    ("ฉันชื่อสวสดี", "UNSUPPORTED", None),
    ("สวสดี ๑๒๓", "UNSUPPORTED", None),
    ("อ่านซุ้บแซ่ก", "PARTIAL", None),
)
