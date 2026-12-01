"""Testy charakteryzujace: zapisuja obecne zachowanie CLI przed refaktoryzacja."""

import pytest

from labrent.cli import main

TODAY = "2026-11-30"


@pytest.fixture
def run(tmp_path, capsys):
    data = str(tmp_path / "loans.json")

    def _run(*args):
        code = main(["--data", data, "--today", TODAY, *args])
        return code, capsys.readouterr().out

    return _run


def test_add_and_list_active_loan(run):
    assert run("add", "EQ-001", "S-101", "2026-11-20", "2026-12-05") == (
        0,
        "Zarejestrowano wypozyczenie EQ-001\n",
    )
    code, out = run("list")
    assert code == 0 and "  EQ-001 -> S-101 (do 2026-12-05)" in out


def test_add_same_equipment_twice_is_rejected(run):
    run("add", "EQ-001", "S-101", "2026-11-20", "2026-12-05")
    assert run("add", "EQ-001", "S-102", "2026-11-20", "2026-12-05") == (
        1,
        "Sprzet jest niedostepny\n",
    )


def test_add_with_bad_date_returns_2(run):
    assert run("add", "EQ-001", "S-101", "20-11-2026", "2026-12-05") == (
        2,
        "Bledna data, uzyj formatu RRRR-MM-DD\n",
    )


def test_add_with_due_before_loan_returns_2(run):
    assert run("add", "EQ-001", "S-101", "2026-12-05", "2026-11-20") == (
        2,
        "Niepoprawne dane wypozyczenia\n",
    )


def test_return_and_return_again(run):
    run("add", "EQ-001", "S-101", "2026-11-20", "2026-12-05")
    assert run("return", "EQ-001") == (0, "Zarejestrowano zwrot EQ-001\n")
    assert run("return", "EQ-001") == (1, "Nie znaleziono aktywnego wypozyczenia\n")


def test_list_empty_register(run):
    assert run("list") == (0, "Brak aktywnych wypozyczen\n")


def test_list_marks_overdue_with_exclamation_mark(run):
    run("add", "EQ-001", "S-101", "2026-11-01", "2026-11-10")
    assert "! EQ-001 -> S-101 (do 2026-11-10)" in run("list")[1]


def test_overdue_lists_days_after_due_date(run):
    run("add", "EQ-001", "S-101", "2026-11-01", "2026-11-10")
    assert run("overdue") == (0, "EQ-001 S-101 20 dni po terminie\n")


def test_overdue_when_nothing_is_late(run):
    assert run("overdue") == (0, "Brak przeterminowanych wypozyczen\n")


def test_next_due_prints_earliest_date(run):
    run("add", "EQ-001", "S-101", "2026-11-01", "2026-12-10")
    run("add", "EQ-002", "S-102", "2026-11-01", "2026-12-03")
    assert run("next-due") == (0, "Najblizszy termin zwrotu: 2026-12-03\n")


def test_next_due_on_empty_register_reports_no_loans(run):
    assert run("next-due") == (0, "Brak aktywnych wypozyczen\n")


def test_next_due_after_all_loans_returned_reports_no_loans(run):
    run("add", "EQ-001", "S-101", "2026-11-01", "2026-12-10")
    run("return", "EQ-001")
    assert run("next-due") == (0, "Brak aktywnych wypozyczen\n")


def test_report_contains_summary_lines(run):
    run("add", "EQ-001", "S-101", "2026-11-01", "2026-11-10")
    code, out = run("report")
    assert code == 0 and "active: 1" in out and "overdue: 1" in out


def test_corrupted_data_file_returns_3(tmp_path, capsys):
    path = tmp_path / "loans.json"
    path.write_text("not-json", encoding="utf-8")
    assert main(["--data", str(path), "list"]) == 3
    assert capsys.readouterr().out == "Uszkodzony plik danych\n"
