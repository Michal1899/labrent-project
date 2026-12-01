from dataclasses import replace
from datetime import date
from enum import StrEnum

from labrent.domain.loan import InvalidLoanData, Loan
from labrent.domain.repository import LoanRepository


class LoanResult(StrEnum):
    CREATED = "CREATED"
    UNAVAILABLE = "UNAVAILABLE"
    INVALID = "INVALID"
    RETURNED = "RETURNED"
    NOT_FOUND = "NOT_FOUND"


class LoanService:
    def __init__(
        self, repository: LoanRepository, history: list[str] | None = None
    ) -> None:
        self.repository = repository
        self.history: list[str] = [] if history is None else history

    def find_active(self, loans: list[Loan], equipment_id: str) -> Loan | None:
        for loan in loans:
            if loan.equipment_id == equipment_id and loan.is_active == True:
                return loan
        return None

    def register_loan(
        self, equipment_id: str, borrower_id: str, loaned_at: date, due_at: date
    ) -> LoanResult:
        loans = self.repository.load_all()
        if self.find_active(loans, equipment_id) != None:
            return LoanResult.UNAVAILABLE
        try:
            loan = Loan(equipment_id, borrower_id, loaned_at, due_at)
        except InvalidLoanData:
            return LoanResult.INVALID
        self.repository.add(loan)
        self.history.append("registered " + equipment_id)
        return LoanResult.CREATED

    def return_loan(self, equipment_id: str) -> LoanResult:
        loans = self.repository.load_all()
        found = self.find_active(loans, equipment_id)
        if found == None:
            return LoanResult.NOT_FOUND
        updated = [
            replace(loan, is_active=False) if loan is found else loan for loan in loans
        ]
        self.repository.save_all(updated)
        self.history.append("returned " + equipment_id)
        return LoanResult.RETURNED

    def active_loans(self) -> list[Loan]:
        result: list[Loan] = []
        for loan in self.repository.load_all():
            if loan.is_active:
                result.append(loan)
        return result

    def earliest_due(self) -> date | None:
        dates = [loan.due_at for loan in self.active_loans()]
        if len(dates) == 0:
            return None
        return min(dates)
