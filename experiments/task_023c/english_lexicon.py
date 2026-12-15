"""English lexical classes for the isolated transaction grammar."""

from calendar import month_name


LEXEMES = {
    ("PERSON", "SPEAKER"): ("i",),
    ("PAY", "PAY"): ("pay", "paid", "spend", "spent"),
    ("RECEIVE", "RECEIVE"): ("receive", "received", "earn", "earned"),
    ("CATEGORY", "MEALS"): ("lunch", "meal", "meals", "food"),
    ("CATEGORY", "SALARY"): ("salary", "wages"),
    ("CATEGORY", "TRANSPORT"): ("transport", "travel", "transit"),
    ("DATE_CUE", "YESTERDAY"): ("yesterday", "yesterday's"),
    ("DATE_CUE", "TODAY"): ("today", "today's"),
    ("CURRENCY", "THB"): ("baht", "thb", "฿"),
    ("NEG", "NEG"): ("didn't", "not"),
    ("AUX", "DID"): ("did",),
    ("ASK_VALUE", "AMOUNT"): ("how much",),
    ("CORRECT", "CORRECT"): ("correct", "change", "update"),
    ("FROM", "FROM"): ("from",),
    ("TO", "TO"): ("to",),
    ("SAY", "SAY"): ("said", "says"),
    ("IF", "IF"): ("what if", "if"),
    ("FOLLOW", "FOLLOW"): ("what about",),
    ("FOLLOW_PREFIX", "FOLLOW"): ("and",),
    ("CLOCK_PREFIX", "TIME"): ("at",),
    ("AMPM", "AM"): ("am",),
    ("AMPM", "PM"): ("pm",),
    ("TOPIC_MARK", "CATEGORY"): ("for", "in", "on"),
    ("ARTICLE", "ARTICLE"): ("a", "the", "my"),
    ("EXPENSE_WORD", "EXPENSE"): ("expense", "expenses"),
    ("BUT", "BUT"): ("but",),
} | {("MONTH", str(index)): (month_name[index].lower(),) for index in range(1, 13)}
