from datetime import date

from labrent.application.loan_service import LoanResult, LoanService
from labrent.domain.loan import Loan


class InMemoryRepository:
    def __init__(self, loans=None):
        self.loans = list(loans or [])

    def load_all(self):
        return list(self.loans)

    def save_all(self, loans):
        self.loans = list(loans)

    def add(self, loan):
        self.loans.append(loan)


D1, D2 = date(2026, 11, 20), date(2026, 11, 27)


def test_registers_loan_for_available_equipment():
    repo = InMemoryRepository()
    result = LoanService(repo).register_loan("EQ-001", "S-101", D1, D2)
    assert result == LoanResult.CREATED
    assert len(repo.loans) == 1


def test_rejects_second_active_loan_for_same_equipment():
    repo = InMemoryRepository([Loan("EQ-001", "S-101", D1, D2)])
    result = LoanService(repo).register_loan("EQ-001", "S-102", D1, D2)
    assert result == LoanResult.UNAVAILABLE
    assert len(repo.loans) == 1


def test_invalid_dates_are_reported_as_invalid():
    repo = InMemoryRepository()
    assert (
        LoanService(repo).register_loan("EQ-001", "S-101", D2, D1) == LoanResult.INVALID
    )
    assert repo.loans == []


def test_return_closes_active_loan():
    repo = InMemoryRepository([Loan("EQ-001", "S-101", D1, D2)])
    assert LoanService(repo).return_loan("EQ-001") == LoanResult.RETURNED
    assert repo.loans[0].is_active is False


def test_return_unknown_equipment_is_not_found():
    assert (
        LoanService(InMemoryRepository()).return_loan("EQ-404") == LoanResult.NOT_FOUND
    )


def test_earliest_due_returns_minimum_of_active_loans():
    repo = InMemoryRepository(
        [Loan("A", "S", D1, D2), Loan("B", "S", D1, date(2026, 11, 25))]
    )
    assert LoanService(repo).earliest_due() == date(2026, 11, 25)


def test_history_is_not_shared_between_services():
    first = LoanService(InMemoryRepository())
    second = LoanService(InMemoryRepository())
    first.register_loan("EQ-001", "S-101", D1, D2)
    assert second.history == []
