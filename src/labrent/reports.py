from datetime import date
from typing import TypedDict

from labrent.domain.loan import Loan

FOOTER = "Instrukcja: https://github.com/labrent-demo/labrent/blob/main/docs/instrukcja-uzytkownika-i-administratora-systemu-wypozyczen.md"


class Summary(TypedDict):
    active: int
    closed: int
    overdue: int
    ratio: float


def summarize(loans: list[Loan], today: date) -> Summary:
    active = 0
    closed = 0
    overdue = 0
    for loan in loans:
        if loan.is_active == True:
            active += 1
            if loan.due_at < today:
                overdue += 1
        else:
            closed += 1
    ratio = active / len(loans) if len(loans) > 0 else 0
    return {"active": active, "closed": closed, "overdue": overdue, "ratio": ratio}


def format_report(
    loans: list[Loan], today: date, lines: list[str] | None = None
) -> str:
    if lines is None:
        lines = []
    lines.append("LabRent - raport wypozyczen")
    lines.append("Data: %s" % today.isoformat())
    summary = summarize(loans, today)
    for key in ("active", "closed", "overdue"):
        lines.append(f"{key}: {summary[key]}")
    for i, loan in enumerate(loans):
        status = "AKTYWNE" if loan.is_active else "ZWROCONE"
        lines.append(f"{loan.equipment_id} {loan.borrower_id} {status}")
    lines.append(FOOTER)
    return "\n".join(lines)
