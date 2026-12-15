"""Public development expectations, written before the experimental analyzer."""

# Only fields relevant to the language contrast are specified.
GROUPS = {
    "A": (
        ("ทำไร", "SUPPORTED", {"predicate": "DO_ACTIVITY", "requested_role": "THEME"}, ("REQUEST_INFO",)),
        ("ทำอารัยคับ", "SUPPORTED", {"predicate": "DO_ACTIVITY", "requested_role": "THEME"}, ("REQUEST_INFO",)),
        ("วันนี้เหนื่อยมากกกก", "SUPPORTED", {"concept": "TIREDNESS", "degree": "HIGH"}, ("STATE",)),
        ("เหนื่อยสุด ๆ ไปเลย", "SUPPORTED", {"concept": "TIREDNESS", "degree": "EXTREME"}, ("STATE",)),
        ("เหนื่อยสุดๆ", "SUPPORTED", {"concept": "TIREDNESS", "degree": "EXTREME"}, ("STATE",)),
        ("วันนี้เหนื่อยว่ะ", "SUPPORTED", {"concept": "TIREDNESS", "degree": None}, ("STATE",)),
    ),
    "B": (
        ("พรุ่งนี้ทำไร", "SUPPORTED", {"predicate": "DO_ACTIVITY", "time": "FUTURE"}, ("REQUEST_INFO",)),
        ("เมื่อวานทำไร", "SUPPORTED", {"predicate": "DO_ACTIVITY", "time": "PAST"}, ("REQUEST_INFO",)),
        ("กินไร", "SUPPORTED", {"predicate": "EAT", "requested_role": "THEME"}, ("REQUEST_INFO",)),
        ("พรุ่งนี้กินไร", "SUPPORTED", {"predicate": "EAT", "time": "FUTURE"}, ("REQUEST_INFO",)),
        ("เพื่อนคุณกินอะไร", "SUPPORTED", {"predicate": "EAT", "actor": "THIRD_PARTY"}, ("REQUEST_INFO",)),
        ("ฉันเมื่อวานไปเรียนมา", "SUPPORTED", {"concept": "LEARN", "actor": "SPEAKER", "time": "PAST",
                                             "aspect": "PRIOR"}, ("SHARE",)),
        ("คุณกำลังเดินทางมา", "SUPPORTED", {"concept": "TRAVEL", "aspect": "ONGOING"}, ("SHARE",)),
        ("พรุ่งนี้เจอกันที่สถานี", "SUPPORTED", {"predicate": "MEET", "object": "สถานี", "time": "FUTURE"},
         ("STATE",)),
    ),
    "C": (
        ("วันนี้เหนื่อย", "SUPPORTED", {"concept": "TIREDNESS", "actor": None, "time": "PRESENT"}, ("STATE",)),
        ("วันนี้เพื่อนผมเหนื่อยมาก", "SUPPORTED", {"actor": "THIRD_PARTY", "degree": "HIGH"}, ("STATE",)),
        ("วันนี้ไม่เหนื่อยมาก", "SUPPORTED", {"polarity": "NEGATIVE", "negates": "DEGREE"}, ("STATE",)),
        ("วันนี้ไม่เหนื่อย", "SUPPORTED", {"polarity": "NEGATIVE", "negates": "PREDICATE"}, ("STATE",)),
        ("พรุ่งนี้คงเหนื่อยมาก", "SUPPORTED", {"modality": "POSSIBLE", "time": "FUTURE"}, ("STATE",)),
        ("วันนี้ท้อมาก", "SUPPORTED", {"concept": "DISCOURAGEMENT", "degree": "HIGH"}, ("STATE",)),
        ("ขี้เกียจว่ะ", "SUPPORTED", {"concept": "LOW_MOTIVATION"}, ("STATE",)),
        ("เมื่อวานไม่ได้ไปสอบ", "SUPPORTED", {"concept": "EXAM", "polarity": "NEGATIVE"}, ("SHARE",)),
        ("กินไรดี", "SUPPORTED", {"predicate": "EAT", "modality": "QUESTIONED"}, ("REQUEST_ADVICE",)),
        ("โอเค", "SUPPORTED", {}, ("ACKNOWLEDGE",)),
        ("โอเค?", "SUPPORTED", {}, ("CONFIRM",)),
        ("โอเคปะ", "SUPPORTED", {}, ("CONFIRM",)),
        ("โอเค บ๊ายบาย", "SUPPORTED", {}, ("ACKNOWLEDGE", "CLOSE")),
    ),
    "D": (
        ("วันนี้เหนื่อยซุ้บแซ่ก", "PARTIAL", {"concept": "TIREDNESS", "degree": None}, ("STATE",)),
        ("ซุ้บแซ่ก", "UNSUPPORTED", {}, ()),
        ("กินน้ำใจ", "UNSUPPORTED", {}, ()),
        ("ผมชื่อมากกก ๑๒๓", "UNSUPPORTED", {}, ()),
        ("เหนื่อยป่า", "PARTIAL", {"concept": "TIREDNESS", "degree": None}, ("STATE",)),
    ),
    "E": (
        ("เจอกัน", "AMBIGUOUS", {}, ()),
        ("เออ ๆ เจอกัน", "AMBIGUOUS", {}, ("ACKNOWLEDGE",)),
        ("พอละ", "AMBIGUOUS", {}, ()),
    ),
}
