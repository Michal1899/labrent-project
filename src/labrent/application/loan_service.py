from enum import StrEnum
from typing import List, Optional
from dataclasses import replace
from datetime import date
from labrent.domain.loan import Loan, InvalidLoanData


class LoanResult(StrEnum):
    CREATED = "CREATED"
    UNAVAILABLE = "UNAVAILABLE"
    INVALID = "INVALID"
    RETURNED = "RETURNED"
    NOT_FOUND = "NOT_FOUND"


class loanService:
    def __init__(self, repository, history=[]):
        self.repository = repository
        self.history = history

    def find_active(self, loans, equipment_id: str) -> Optional[Loan]:
        for l in loans:
            if l.equipment_id == equipment_id and l.is_active == True:
                return l
        return None

    def RegisterLoan(
        self, equipment_id: str, borrower_id: str, loaned_at: date, due_at: date
    ) -> LoanResult:
        loans = self.repository.load_all()
        if self.find_active(loans, equipment_id) != None:
            return LoanResult.UNAVAILABLE
        try:
            loan = Loan(equipment_id, borrower_id, loaned_at, due_at)
        except:
            return LoanResult.INVALID
        self.repository.add(loan)
        self.history.append("registered " + equipment_id)
        return LoanResult.CREATED

    def return_loan(self, equipment_id: str) -> LoanResult:
        loans = self.repository.load_all()
        found = self.find_active(loans, equipment_id)
        if found == None:
            return LoanResult.NOT_FOUND
        updated = [replace(l, is_active=False) if l is found else l for l in loans]
        self.repository.save_all(updated)
        self.history.append("returned " + equipment_id)
        return LoanResult.RETURNED

    def active_loans(self) -> List[Loan]:
        result = []
        for l in self.repository.load_all():
            if l.is_active:
                result.append(l)
        return result

    def earliest_due(self) -> Optional[date]:
        dates = [l.due_at for l in self.active_loans()]
        if len(dates) == 0:
            return None
        return min(dates)
