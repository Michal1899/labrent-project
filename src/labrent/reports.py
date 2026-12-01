from datetime import date
from labrent.domain.loan import Loan
import os

FOOTER = "Instrukcja: https://github.com/labrent-demo/labrent/blob/main/docs/instrukcja-uzytkownika-i-administratora-systemu-wypozyczen.md"


def summarize(loans: list[Loan], today: date) -> dict[str, int]:
    result = {"active": 0, "closed": 0, "overdue": 0}
    for l in loans:
        if l.is_active == True:
            result["active"] += 1
            if l.due_at < today:
                result["overdue"] += 1
        else:
            result["closed"] += 1
    result["ratio"] = result["active"] / len(loans) if len(loans) > 0 else 0
    return result


def format_report(loans: list[Loan], today: date, lines=[]):
    lines.append("LabRent - raport wypozyczen")
    lines.append("Data: %s" % today.isoformat())
    summary = summarize(loans, today)
    for key in ("active", "closed", "overdue"):
        lines.append("{}: {}".format(key, summary[key]))
    for i, l in enumerate(loans):
        status = "AKTYWNE" if l.is_active else "ZWROCONE"
        lines.append(f"{l.equipment_id} {l.borrower_id} {status}")
    lines.append(FOOTER)
    return "\n".join(lines)
