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
| | | | |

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