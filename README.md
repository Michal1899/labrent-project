# LabRent – kod startowy do spotkania 8

Działająca i przetestowana, ale **niedopracowana jakościowo** wersja LabRent po spotkaniu 7.
Celem zajęć nie jest dopisywanie funkcji, tylko wprowadzenie automatycznej kontroli jakości
**bez zmiany zachowania programu**.

```bash
git init -b main
git add -A
git commit -m "chore: kod startowy do spotkania 8"
git switch -c chore/code-quality
uv sync                    # pytest, ruff i mypy w ustalonych wersjach (uv.lock)
uv run pytest -q           # 36 testów, wszystkie przechodzą
uv run python -m labrent --data data/loans.json list
```

Polecenia CLI: `add`, `return`, `list`, `overdue`, `next-due`, `report`
(opcje globalne: `--data PLIK`, `--today RRRR-MM-DD`).

Aby `git blame` pomijał commit formatujący, włącz plik: `git config blame.ignoreRevsFile .git-blame-ignore-revs`.

Zadania i punktacja: `io_08_zadania_student.html`. Notatki o jakości kodu zapisuj w `docs/quality.md`.
