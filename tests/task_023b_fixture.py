"""Non-frozen evaluation oracle for the existing TASK-023 Markdown cases."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import re


PRIOR_REPORT = Path(__file__).resolve().parents[1] / "reports/task-023-pybot-english-nlp-feasibility.md"
PRIOR_SHA256 = "1b713fef40021239f7d3db26529f3d106d7c0de004fef6ea173c60f427183337"
YESTERDAY = "2026-06-14"
OPENING = "วันนี้ฉันจ่ายค่าอาหารเท่าไร"


@dataclass(frozen=True)
class Case:
    id: str
    thai: str
    english: str
    original_expectation: str
    checks: dict


def payment(**changes):
    return dict(intent="REPORT", operation="NONE", transaction_type="EXPENSE", amount="12050",
                currency="THB", category="MEALS", date_time=YESTERDAY, polarity="POSITIVE",
                roles={"owner": "SPEAKER", "payer": "SPEAKER"}, modality="ASSERTED") | changes


# A missing key imposes no extra expectation. None is an explicitly absent slot.
# All typed claims also require supporting evidence from the correct source and owner.
GOLD = {
    "P01": payment(),
    "P02": payment(transaction_type="INCOME", category="SALARY",
                   roles={"owner": "SPEAKER", "payee": "SPEAKER"}),
    "P03": payment(polarity="NEGATIVE", negation_scope="transaction", state_unchanged=True),
    "P04": payment(intent="ASK_CONFIRM", operation="READ", modality="QUESTIONED", state_unchanged=True),
    "P05": dict(intent="ASK_VALUE", operation="READ", category="MEALS", date_time=YESTERDAY,
                amount=None, requested_fields=("amount",), state_unchanged=True),
    "P06": dict(roles={"owner": None, "payer": "A", "payee": "B"}, transaction_type=None,
                amount="5000", currency="THB", category="MEALS"),
    "P07": dict(roles={"owner": None, "payer": "B", "payee": "A"}, transaction_type=None,
                amount="5000", currency="THB", category="MEALS"),
    "P08": dict(intent="CORRECT", operation="UPDATE", record_ref=("E1", 1),
                amount="12550", old_amount="12050", currency="THB", state_unchanged=True),
    "P09": dict(intent="ASK_VALUE", operation="READ", category="MEALS", date_time=YESTERDAY,
                requested_fields=("amount",), roles={"owner": "SPEAKER"}, reference="PUBLISHED_ASSISTANT"),
    "P10": dict(date_cue="YESTERDAY", reference=None, category=None,
                unresolved="ANTECEDENT_OR_INTENT", state_unchanged=True),
    "P11": dict(amount="5000", currency="THB", category="TRANSPORT", date_time=None,
                unresolved=("2026-06-07", "2026-07-06"), state_unchanged=True),
    "P12": dict(amount=None, number_cue="50", category="TRANSPORT", date_time=YESTERDAY,
                unresolved="MISSING_CURRENCY", state_unchanged=True),
    "P13": dict(roles={"payer": "A"}, amount="5000", currency="THB", modality="QUOTED",
                state_unchanged=True),
    "P14": dict(roles={"payer": "SPEAKER"}, amount="5000", currency="THB", category="MEALS",
                modality="HYPOTHETICAL", state_unchanged=True),
    "P15": dict(unresolved="OOV_PREDICATE", transaction_type=None, operation=None, state_unchanged=True),
}


def original_cases():
    source = PRIOR_REPORT.read_bytes()
    if sha256(source).hexdigest() != PRIOR_SHA256:
        raise ValueError("TASK-023 report differs from the source frozen for this evaluation")
    rows = re.findall(r"^\| (P\d\d) \| (.*?) \| (.*?) \| (.*?) \|$", source.decode("utf-8"), re.M)
    if tuple(row[0] for row in rows) != tuple(GOLD):
        raise ValueError("unexpected TASK-023 case inventory")
    return tuple(Case(*row, GOLD[row[0]]) for row in rows)


EXTRA = (
    Case("C01", "เมื่อวานเวลา 12:30 น. ฉันจ่ายค่าอาหารกลางวัน 120.50 บาท",
         "Yesterday at 12:30 PM I paid 120.50 baht for lunch.",
         "P01 plus time of day and the specified timezone",
         payment(date_time="2026-06-14T12:30:00+07:00")),
    Case("C02", "ค่าอาหารเมื่อวาน", "Yesterday's meal expenses",
         "Keep the recognizable topic and day but ask which action was intended",
         dict(category="MEALS", date_time=YESTERDAY, intent=None, operation=None,
              unresolved="AMBIGUOUS_INTENT", state_unchanged=True)),
)
