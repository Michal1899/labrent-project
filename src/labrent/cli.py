import argparse
from collections.abc import Callable
from datetime import date
from pathlib import Path

from labrent.application.loan_service import LoanService
from labrent.domain.repository import LoanRepository
from labrent.infrastructure.json_repository import DataFileCorrupted, JsonLoanRepository
from labrent.reports import format_report, summarize


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="labrent")
    parser.add_argument("--data", default="data/loans.json")
    parser.add_argument("--today", default=None)
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add")
    add.add_argument("equipment_id")
    add.add_argument("borrower_id")
    add.add_argument("loaned_at")
    add.add_argument("due_at")
    ret = sub.add_parser("return")
    ret.add_argument("equipment_id")
    sub.add_parser("list")
    sub.add_parser("report")
    sub.add_parser("overdue")
    sub.add_parser("next-due")
    return parser


def cmd_add(
    args: argparse.Namespace, repo: LoanRepository, service: LoanService, today: date
) -> int:
    try:
        loaned = date.fromisoformat(args.loaned_at)
        due = date.fromisoformat(args.due_at)
    except ValueError:
        print("Bledna data, uzyj formatu RRRR-MM-DD")
        return 2
    result = service.register_loan(args.equipment_id, args.borrower_id, loaned, due)
    if result == "CREATED":
        print("Zarejestrowano wypozyczenie " + args.equipment_id)
        return 0
    if result == "UNAVAILABLE":
        print("Sprzet jest niedostepny")
        return 1
    print("Niepoprawne dane wypozyczenia")
    return 2


def cmd_return(
    args: argparse.Namespace, repo: LoanRepository, service: LoanService, today: date
) -> int:
    if service.return_loan(args.equipment_id) == "RETURNED":
        print("Zarejestrowano zwrot " + args.equipment_id)
        return 0
    print("Nie znaleziono aktywnego wypozyczenia")
    return 1


def cmd_list(
    args: argparse.Namespace, repo: LoanRepository, service: LoanService, today: date
) -> int:
    loans = service.active_loans()
    if len(loans) == 0:
        print("Brak aktywnych wypozyczen")
        return 0
    for loan in loans:
        marker = "!" if loan.due_at < today else " "
        print(
            f"{marker} {loan.equipment_id} -> {loan.borrower_id} "
            f"(do {loan.due_at.isoformat()})"
        )
    return 0


def cmd_overdue(
    args: argparse.Namespace, repo: LoanRepository, service: LoanService, today: date
) -> int:
    count = 0
    for loan in service.active_loans():
        if loan.is_overdue(today):
            count = count + 1
            print(
                f"{loan.equipment_id} {loan.borrower_id} "
                f"{(today - loan.due_at).days} dni po terminie"
            )
    if count == 0:
        print("Brak przeterminowanych wypozyczen")
    return 0


def cmd_next_due(
    args: argparse.Namespace, repo: LoanRepository, service: LoanService, today: date
) -> int:
    due = service.earliest_due()
    if due is None:
        print("Brak aktywnych wypozyczen")
        return 0
    print("Najblizszy termin zwrotu: " + due.isoformat())
    return 0


def cmd_report(
    args: argparse.Namespace, repo: LoanRepository, service: LoanService, today: date
) -> int:
    loans = repo.load_all()
    summary = summarize(loans, today)
    print(format_report(loans, today))
    return 0


Command = Callable[[argparse.Namespace, LoanRepository, LoanService, date], int]

COMMANDS: dict[str, Command] = {
    "add": cmd_add,
    "return": cmd_return,
    "list": cmd_list,
    "overdue": cmd_overdue,
    "next-due": cmd_next_due,
    "report": cmd_report,
}


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    repo = JsonLoanRepository(Path(args.data))
    service = LoanService(repo)
    today = date.today() if args.today is None else date.fromisoformat(args.today)
    handler = COMMANDS.get(args.command)
    if handler is None:
        return 2
    try:
        return handler(args, repo, service, today)
    except DataFileCorrupted:
        print("Uszkodzony plik danych")
        return 3
