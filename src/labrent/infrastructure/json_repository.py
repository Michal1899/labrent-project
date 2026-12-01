import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from labrent.domain.loan import InvalidLoanData, Loan


class DataFileCorrupted(RuntimeError):
    pass


class JsonLoanRepository:
    def __init__(self, path: Path):
        self.path = Path(path)

    def load_all(self) -> list[Loan]:
        if self.path.exists() == False:
            return []
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise DataFileCorrupted(f"cannot read {self.path.name}") from exc
        if not isinstance(raw, list):
            raise DataFileCorrupted("root value must be a list")
        try:
            return [Loan.from_dict(item) for item in raw]
        except (TypeError, InvalidLoanData) as exc:
            raise DataFileCorrupted(
                "loan data does not match expected structure"
            ) from exc

    def save_all(self, loans: list[Loan]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = [loan.to_dict() for loan in loans]
        with NamedTemporaryFile(
            "w", encoding="utf-8", dir=self.path.parent, delete=False
        ) as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
            temporary = Path(handle.name)
        os.replace(temporary, self.path)

    def add(self, loan: Loan) -> None:
        loans = self.load_all()
        loans.append(loan)
        self.save_all(loans)
