from dataclasses import asdict, dataclass
from datetime import date
from typing import Optional


class InvalidLoanData(ValueError):
    pass


@dataclass(frozen=True)
class Loan:
    equipment_id: str
    borrower_id: str
    loaned_at: date
    due_at: date
    is_active: bool = True

    def __post_init__(self):
        if not self.equipment_id.strip():
            raise InvalidLoanData("equipment_id cannot be blank")
        if not self.borrower_id.strip():
            raise InvalidLoanData("borrower_id cannot be blank")
        if self.due_at < self.loaned_at:
            raise InvalidLoanData("due_at cannot be before loaned_at")

    def is_overdue(self, today: date) -> bool:
        if self.is_active:
            if today > self.due_at:
                return True
            else:
                return False
        else:
            return False

    def to_dict(self) -> dict:
        data = asdict(self)
        data["loaned_at"] = self.loaned_at.isoformat()
        data["due_at"] = self.due_at.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Loan":
        required = {"equipment_id", "borrower_id", "loaned_at", "due_at", "is_active"}
        missing = required - data.keys()
        if missing:
            raise InvalidLoanData(f"missing fields: {', '.join(sorted(missing))}")
        if not isinstance(data["is_active"], bool):
            raise InvalidLoanData("is_active must be boolean")
        try:
            loaned_at = date.fromisoformat(data["loaned_at"])
            due_at = date.fromisoformat(data["due_at"])
        except (TypeError, ValueError) as exc:
            raise InvalidLoanData("dates must use ISO format YYYY-MM-DD") from exc
        return cls(
            str(data["equipment_id"]),
            str(data["borrower_id"]),
            loaned_at,
            due_at,
            data["is_active"],
        )
