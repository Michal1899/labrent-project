# Jakość kodu LabRent

Uzupełniaj w trakcie spotkania 8. Każda sekcja odpowiada zadaniom z arkusza.

## 1. Baseline (zadanie 1)

Dane z narzędzi uruchomionych **przed** zmianami. Polecenia: `uv run ruff check --statistics`,
`uv run ruff format --check`, `uv run mypy src`, `uv run pytest -q`.

| Narzędzie | Wynik początkowy |
|---|---|
| pytest | |
| ruff check (reguły domyślne) | |
| ruff format --check | |
| mypy | |

## 2. Konfiguracja (zadanie 2)

| Decyzja | Wartość | Uzasadnienie |
|---|---|---|
| line-length | | |
| target-version | | |
| rodziny reguł (`select`) | | |
| max-complexity | | |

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

## 5. Definition of Done (zadanie 12)

- [ ] 

## 2. Konfiguracja Ruff

| Decyzja          | Wartość                                      | Uzasadnienie                                                                                           |
|------------------|----------------------------------------------|--------------------------------------------------------------------------------------------------------|
| line-length      | 88                                           | Domyślna długość Ruffa i Blacka. Kod mieści się w dwóch oknach obok siebie, a diffy są czytelne.       |
| target-version   | py311                                        | Zgodna z `requires-python = ">=3.11"`, więc Ruff nie sugeruje składni nowszej niż wspierana.           |
| src              | ["src"]                                      | Pakiet `labrent` leży w `src/`, więc `I001` poprawnie odróżnia importy własne od zewnętrznych.         |
| select           | E, F, W, I, N, UP, B, SIM, C90               | Jawna lista: styl (E, W), błędy (F, B), importy (I), nazwy (N), modernizacja (UP), uproszczenia (SIM), złożoność (C90). |
| max-complexity   | 8                                            | Wartość z zadania. Funkcja z 8 ścieżkami nadal mieści się w głowie, a domyślne 10 przepuszcza zbyt dużo. |

Liczba naruszeń po włączeniu konfiguracji: **<wpisz N z `Found N errors.`>**

## 2a. Poprawki automatyczne (zadanie 4)

- Naruszeń przed: <N>, naprawiono: <N − M>, pozostało: <M>.
- Użyto `ruff check --fix` bez `--unsafe-fixes`.

Przykłady zmian z `git diff`:
1. <opis pierwszej zmiany własnymi słowami, z nazwą pliku>
2. <opis drugiej zmiany własnymi słowami, z nazwą pliku>