from datetime import date

import pytest

from labrent.domain.loan import InvalidLoanData, Loan


def test_rejects_due_date_before_loan_date():
    with pytest.raises(InvalidLoanData):
        Loan("EQ-001", "S-101", date(2026, 11, 20), date(2026, 11, 19))


def test_active_loan_is_overdue_after_due_date():
    loan = Loan("EQ-001", "S-101", date(2026, 11, 20), date(2026, 11, 21))
    assert loan.is_overdue(date(2026, 11, 22))


def test_active_loan_is_not_overdue_on_due_date():
    loan = Loan("EQ-001", "S-101", date(2026, 11, 20), date(2026, 11, 21))
    assert not loan.is_overdue(date(2026, 11, 21))


def test_closed_loan_is_never_overdue():
    loan = Loan(
        "EQ-001", "S-101", date(2026, 11, 20), date(2026, 11, 21), is_active=False
    )
    assert not loan.is_overdue(date(2027, 1, 1))
