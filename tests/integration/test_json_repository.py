import json
from datetime import date

import pytest

from labrent.domain.loan import Loan
from labrent.infrastructure.json_repository import DataFileCorrupted, JsonLoanRepository


def sample_loan():
    return Loan("EQ-001", "S-101", date(2026, 11, 20), date(2026, 11, 21))


def test_missing_file_represents_empty_repository(tmp_path):
    assert JsonLoanRepository(tmp_path / "loans.json").load_all() == []


def test_round_trip_preserves_loan(tmp_path):
    repository = JsonLoanRepository(tmp_path / "loans.json")
    expected = sample_loan()
    repository.save_all([expected])
    assert repository.load_all() == [expected]


def test_add_preserves_existing_records(tmp_path):
    repository = JsonLoanRepository(tmp_path / "loans.json")
    first = sample_loan()
    second = Loan("EQ-002", "S-102", date(2026, 11, 21), date(2026, 11, 23))
    repository.save_all([first])
    repository.add(second)
    assert repository.load_all() == [first, second]


def test_saved_file_uses_expected_shape(tmp_path):
    path = tmp_path / "loans.json"
    JsonLoanRepository(path).save_all([sample_loan()])
    assert json.loads(path.read_text(encoding="utf-8"))[0]["loaned_at"] == "2026-11-20"


@pytest.mark.parametrize("content", ["{", "not-json", '{"equipment_id": "EQ-001"}'])
def test_invalid_json_or_root_shape_raises_domain_error(tmp_path, content):
    path = tmp_path / "loans.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(DataFileCorrupted):
        JsonLoanRepository(path).load_all()


def test_missing_required_field_raises_domain_error(tmp_path):
    path = tmp_path / "loans.json"
    path.write_text(
        json.dumps(
            [
                {
                    "equipment_id": "EQ-001",
                    "borrower_id": "S-101",
                    "loaned_at": "2026-11-20",
                    "is_active": True,
                }
            ]
        ),
        encoding="utf-8",
    )
    with pytest.raises(DataFileCorrupted):
        JsonLoanRepository(path).load_all()


def test_invalid_date_raises_domain_error(tmp_path):
    path = tmp_path / "loans.json"
    path.write_text(
        json.dumps(
            [
                {
                    "equipment_id": "EQ-001",
                    "borrower_id": "S-101",
                    "loaned_at": "20-11-2026",
                    "due_at": "2026-11-21",
                    "is_active": True,
                }
            ]
        ),
        encoding="utf-8",
    )
    with pytest.raises(DataFileCorrupted):
        JsonLoanRepository(path).load_all()


def test_failed_read_does_not_modify_file(tmp_path):
    path = tmp_path / "loans.json"
    path.write_text("not-json", encoding="utf-8")
    with pytest.raises(DataFileCorrupted):
        JsonLoanRepository(path).load_all()
    assert path.read_text(encoding="utf-8") == "not-json"
