"""Bramka jakosci: uruchamia kontrole kolejno i konczy sie kodem 0 albo 1.

Uzycie: uv run python scripts/check.py
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PYTHON = sys.executable

# Decyzja: uruchamiamy WSZYSTKIE kontrole i dopiero na koncu podsumowujemy,
# ktore nie przeszly. Zatrzymanie sie na pierwszej porazce kazaloby poprawiac
# po jednej kontroli na raz i uruchamiac bramke wielokrotnie; pelna lista
# porazek pozwala naprawic wszystko w jednym przebiegu.
CHECKS: list[tuple[str, list[str]]] = [
    ("format", [PYTHON, "-m", "ruff", "format", "--check"]),
    ("lint", [PYTHON, "-m", "ruff", "check"]),
    ("mypy", [PYTHON, "-m", "mypy"]),
    ("pytest", [PYTHON, "-m", "pytest", "-q"]),
]


def run_check(name: str, command: list[str]) -> bool:
    """Uruchamia jedna kontrole i zwraca True, gdy sie powiodla."""
    print(f"\n==> {name}: {' '.join(command[2:])}", flush=True)
    result = subprocess.run(command, cwd=ROOT, check=False)
    return result.returncode == 0


def main() -> int:
    failed = [name for name, command in CHECKS if not run_check(name, command)]
    if failed:
        print(f"\nNIE PRZESZLY: {', '.join(failed)}")
        return 1
    print("\nWszystkie kontrole przeszly.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
