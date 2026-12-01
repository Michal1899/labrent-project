from typing import Protocol

from labrent.domain.loan import Loan


class LoanRepository(Protocol):
    """Kontrakt repozytorium wypozyczen, ktorego potrzebuje warstwa aplikacji."""

    def load_all(self) -> list[Loan]: ...

    def save_all(self, loans: list[Loan]) -> None: ...

    def add(self, loan: Loan) -> None: ...
