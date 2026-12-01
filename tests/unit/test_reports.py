from datetime import date

from labrent.domain.loan import Loan
from labrent.reports import format_report, summarize

TODAY = date(2026, 11, 30)


def sample():
    return [
        Loan("EQ-001", "S-101", date(2026, 11, 20), date(2026, 11, 25)),
        Loan("EQ-002", "S-102", date(2026, 11, 20), date(2026, 12, 5), is_active=False),
    ]


def test_summarize_counts_active_closed_and_overdue():
    result = summarize(sample(), TODAY)
    assert (result["active"], result["closed"], result["overdue"]) == (1, 1, 1)


def test_summarize_ratio_is_share_of_active_loans():
    assert summarize(sample(), TODAY)["ratio"] == 0.5


def test_summarize_of_empty_register_has_zero_ratio():
    assert summarize([], TODAY)["ratio"] == 0


def test_report_mentions_each_loan():
    text = format_report(sample(), TODAY)
    assert "EQ-001 S-101 AKTYWNE" in text
    assert "EQ-002 S-102 ZWROCONE" in text


def test_report_does_not_accumulate_lines_between_calls():
    first = format_report(sample(), TODAY)
    second = format_report(sample(), TODAY)
    assert first == second
