# Jakość kodu LabRent

Uzupełniaj w trakcie spotkania 8. Każda sekcja odpowiada zadaniom z arkusza.

## 1. Baseline (zadanie 1)

Dane z narzędzi uruchomionych **przed** zmianami. Polecenia: `uv run ruff check --statistics`,
`uv run ruff format --check`, `uv run mypy src`, `uv run pytest -q`.

| Narzędzie | Wynik początkowy |
|---|---|
| pytest | 36 passed w 0,32 s |
| ruff check (reguły domyślne) | 64 błędy (21 naprawialnych przez `--fix`, 5 dodatkowych przez `--unsafe-fixes`). Najczęstsze: E902 (18), EXE002 (18), I001 (11), F401 (4). |
| ruff format --check | 10 plików do przeformatowania, 11 już poprawnych |
| mypy | 1 błąd w 1 pliku (sprawdzono 10 plików): `reports.py:16`, niezgodne typy przypisania (`float \| int` do `int`) |

Wersje narzędzi: Ruff 0.17.6, mypy 2.4.1.

Uwaga: 36 z 64 naruszeń ruff (E902 i EXE002) pochodzi z plików systemowych `._*`, które macOS tworzy na dysku zewnętrznym i które trafiły do commita startowego. Po ich usunięciu z repozytorium zostają prawdziwe naruszenia kodu.

## 2. Konfiguracja (zadanie 2)

| Decyzja | Wartość | Uzasadnienie |
|---|---|---|
| line-length | 88 | Domyślna długość Ruffa i Blacka. Kod mieści się w dwóch oknach obok siebie, a diffy są czytelne. |
| target-version | `py311` | Zgodna z `requires-python = ">=3.11"`, więc Ruff nie sugeruje składni nowszej niż wspierana. |
| src | `["src"]` | Pakiet `labrent` leży w `src/`, więc `I001` poprawnie odróżnia importy własne od zewnętrznych. |
| rodziny reguł (`select`) | E, F, W, I, N, UP, B, SIM, C90 | Jawna lista zamiast domyślnej: styl (E, W), błędy (F, B), importy (I), nazwy (N), modernizacja (UP), uproszczenia (SIM) i złożoność (C90). |
| max-complexity | 8 | Wartość z zadania. Funkcja z 8 ścieżkami nadal mieści się w głowie, a domyślne 10 przepuszcza zbyt dużo. |
| ignore | `["N818"]` | Świadomy wyjątek opisany w sekcji 4 (rejestr długu technicznego). |

Liczba naruszeń po włączeniu konfiguracji: **84** (`Found 84 errors.`; najwięcej: E501 – 18, E702 – 14, I001 – 11, E741 – 8).

## 2a. Poprawki automatyczne (zadanie 4)

- Naruszeń przed: 49, naprawiono: 20, pozostało: 29.
- Użyto `ruff check --fix` bez `--unsafe-fixes`.

Przykłady zmian z `git diff`:
1. W `loan_service.py` ruff zamienił `Optional[Loan]` na `Loan | None` i `List[Loan]` na `list[Loan]` oraz usunął import `List, Optional` z `typing`. To ta sama informacja o typach w składni dostępnej od Pythona 3.10, więc zachowanie programu się nie zmienia.
2. W `cli.py` zapis `except DataFileCorrupted as e:` zmienił się na `except DataFileCorrupted:`, bo zmienna `e` nigdzie nie była użyta. W `json_repository.py` zniknął nieużywany `import sys`. To usunięcie martwego kodu, które nie wpływa na działanie.

## 3. Zmiany niebezpieczne i ręczne (zadania 5–6)

| Reguła | Miejsce | Ryzyko, jeśli zostawimy | Co zrobiono |
|---|---|---|---|
| B006 | `reports.py` (`format_report`), `loan_service.py` (`LoanService.__init__`) | Lista domyślna jest wspólna dla wszystkich wywołań: kolejne raporty dopisywały się do poprzednich, a serwisy dzieliły jedną historię. | Domyślna wartość `None` i nowa lista tworzona w funkcji. Dwa testy, najpierw czerwone, w osobnym commicie. |
| E722 | `loan_service.py` (`register_loan`) | Gołe `except:` łapało też błędy programisty i przerwanie programu, ukrywając je jako wynik INVALID. | `except InvalidLoanData`. To zmiana zachowania: nieoczekiwane wyjątki są teraz propagowane. |
| B904 | `json_repository.py` (`load_all`) | Ślad błędu gubi pierwotną przyczynę (OSError lub JSONDecodeError). | `raise ... from exc`. |
| E711, E712 | `loan_service.py`, `json_repository.py`, `reports.py` | Poprawka uznawana za niebezpieczną: dla typów z własnym `__eq__` porównanie `== True` lub `== None` może dać inny wynik niż warunek. | Zamieniono na `is None`, `is not None` i zwykły warunek. Zmiany przejrzane ręcznie, bo `is_active` jest typu `bool`. |
| F841 | `cli.py` (`cmd_report`) | Martwy kod: wynik `summarize` nigdzie nie był użyty, a `format_report` i tak liczy podsumowanie sam. | Usunięto zmienną i nieużywany import `summarize`. |
| SIM103, UP031, B007 | `loan.py` (`is_overdue`), `reports.py` | Zbędna rozbudowa warunku, formatowanie `%` i nieużywany licznik pętli: gorsza czytelność, ryzyko błędów przy zmianach. | `return self.is_active and today > self.due_at`, f-string zamiast `%`, pętla bez `enumerate`. Zachowanie bez zmian, testy zielone. |

## 4. Rejestr długu technicznego (zadanie 10)

| Co świadomie nie zostało naprawione | Dlaczego | Koszt zaniechania | Właściciel | Rewizja |
|---|---|---|---|---|
| Nazwy wyjątków `InvalidLoanData` i `DataFileCorrupted` (reguła N818: brak przyrostka `Error`) | To publiczne nazwy domenowe używane w CLI, repozytorium i testach. Zmiana nazw nie poprawia zachowania programu, więc ignorujemy regułę z komentarzem w `pyproject.toml` (`ignore = ["N818"]`). | Niezgodność z konwencją PEP 8: nowy kod może kopiować nazwy bez `Error`, a koszt późniejszej zmiany nazw rośnie z każdym nowym użyciem. | Michał Karaś | 2027-01-31 (koniec semestru, przed oddaniem projektu) |

## 4a. Refaktoryzacja `main` (zadanie 7)

Wydzieliłem każdą komendę do osobnej funkcji `cmd_*` i zastąpiłem długi łańcuch `if/elif` tablicą `COMMANDS`, a budowę parsera przeniosłem do `build_parser`, więc `main` tylko parsuje argumenty, wybiera funkcję i obsługuje błąd uszkodzonego pliku. Wybrałem tablicę zamiast kilku mniejszych instrukcji `if`, bo złożoność `main` nie rośnie z liczbą komend, a nowa komenda to jedna funkcja i jeden wpis.

## 4b. mypy: konfiguracja i baseline (zadanie 8)

Konfiguracja `[tool.mypy]`: `python_version = "3.11"`, `files = ["src"]`, `disallow_untyped_defs`, `warn_return_any`, `warn_unused_ignores`. Po jej włączeniu `uv run mypy` zgłosił **15 błędów w 4 plikach**:

| Rodzaj błędu | Liczba | Gdzie |
|---|---|---|
| `no-untyped-def` (brak adnotacji typów funkcji) | 13 | `cli.py` (8), `reports.py` (2), `loan_service.py` (2), `loan.py` (1) |
| `assignment` (niezgodne typy przypisania) | 1 | `reports.py:17` |
| `no-any-return` (zwrot `Any` z funkcji o typie `Loan \| None`) | 1 | `loan_service.py:24` |

## 4c. Naprawa błędów typów (zadanie 9)

Doprowadziłem `uv run mypy` do zera błędów bez `# type: ignore`. Kontrakt repozytorium opisałem protokołem `LoanRepository`, a wynik `summarize` typem `Summary` (`TypedDict`, w którym `ratio` jest typu `float`). Po otypowaniu `main` mypy wskazał jedyne miejsce, w którym `earliest_due()` może zwrócić `None`, i okazało się to realnym błędem: `labrent next-due` dla pustego rejestru kończył się wyjątkiem. Dodałem testy (najpierw czerwone, w osobnym commicie `test:`), a potem poprawkę (`fix:`): komunikat „Brak aktywnych wypozyczen" i kod wyjścia 0.

## 5. Definition of Done (zadanie 12)

Zmiana jest gotowa do scalenia, gdy spełnia wszystkie punkty:

- [ ] `uv run python scripts/check.py` przechodzi (kod wyjścia 0).
- [ ] `uv run ruff check` i `uv run ruff format --check` nie zgłaszają uwag.
- [ ] `uv run mypy` kończy się bez błędów i w kodzie nie ma `# type: ignore`.
- [ ] `uv run pytest -q` przechodzi, a każda zmiana zachowania ma test, który wcześniej był czerwony.
- [ ] Formatowanie jest w osobnym commicie `style:` zawierającym wyłącznie wynik `ruff format` (`git show --stat`), a jego SHA jest w `.git-blame-ignore-revs`.
- [ ] Każdy wyjątek od reguły ma komentarz w konfiguracji i wpis w rejestrze długu technicznego (sekcja 4).

