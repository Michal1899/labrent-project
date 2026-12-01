import argparse
from datetime import date
from pathlib import Path

from labrent.application.loan_service import LoanService
from labrent.infrastructure.json_repository import DataFileCorrupted, JsonLoanRepository
from labrent.reports import format_report, summarize


def build_parser():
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


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    repo = JsonLoanRepository(Path(args.data))
    service = LoanService(repo)
    today = date.today() if args.today is None else date.fromisoformat(args.today)

    try:
        if args.command == "add":
            try:
                loaned = date.fromisoformat(args.loaned_at)
                due = date.fromisoformat(args.due_at)
            except ValueError:
                print("Bledna data, uzyj formatu RRRR-MM-DD")
                return 2
            result = service.register_loan(
                args.equipment_id, args.borrower_id, loaned, due
            )
            if result == "CREATED":
                print("Zarejestrowano wypozyczenie " + args.equipment_id)
                return 0
            elif result == "UNAVAILABLE":
                print("Sprzet jest niedostepny")
                return 1
            else:
                print("Niepoprawne dane wypozyczenia")
                return 2
        elif args.command == "return":
            result = service.return_loan(args.equipment_id)
            if result == "RETURNED":
                print("Zarejestrowano zwrot " + args.equipment_id)
                return 0
            else:
                print("Nie znaleziono aktywnego wypozyczenia")
                return 1
        elif args.command == "list":
            loans = service.active_loans()
            if len(loans) == 0:
                print("Brak aktywnych wypozyczen")
            else:
                for loan in loans:
                    if loan.due_at < today:
                        marker = "!"
                    else:
                        marker = " "
                    print(
                        f"{marker} {loan.equipment_id} -> {loan.borrower_id} (do {loan.due_at.isoformat()})"
                    )
            return 0
        elif args.command == "overdue":
            count = 0
            for loan in service.active_loans():
                if loan.is_overdue(today):
                    count = count + 1
                    print(
                        f"{loan.equipment_id} {loan.borrower_id} {(today - loan.due_at).days} dni po terminie"
                    )
            if count == 0:
                print("Brak przeterminowanych wypozyczen")
            return 0
        elif args.command == "next-due":
            print("Najblizszy termin zwrotu: " + service.earliest_due().isoformat())
            return 0
        elif args.command == "report":
            loans = repo.load_all()
            summary = summarize(loans, today)
            print(format_report(loans, today))
            return 0
        else:
            return 2
    except DataFileCorrupted:
        print("Uszkodzony plik danych")
        return 3
