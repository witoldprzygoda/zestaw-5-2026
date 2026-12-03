# Zestaw 5 - Język Python

Trzy zadania laboratoryjne. Pełna treść zadań znajduje się w dokumencie PDF zestawu.

## Zawartość repozytorium

| Katalog    | Pliki do uzupełnienia                                     | Testy                                       | Punkty |
|------------|-----------------------------------------------------------|---------------------------------------------|--------|
| `ZADANIE1` | `algorytmy.py`, wynik `pomiary.txt`                        | `tests/test_zadanie1.py`                    | 2      |
| `ZADANIE2` | `reduce_function.py`, `maximize_it.py`                     | `tests/test_zadanie2.py`                    | 1      |
| `ZADANIE3` | `monitor.py`, `analiza.py`, dane `dane/traficar.db`         | `tests/test_zadanie3.py`, `tests/test_dane.py` | 2   |

Programy uruchamiamy z głównego katalogu repozytorium:

```
python -m ZADANIE1.main                                    # pomiary, zapis do ZADANIE1/pomiary.txt
python -m ZADANIE1.main --animacja "Merge Sort" --tryb R   # animacja wybranego algorytmu
python -m ZADANIE3.monitor                                 # jeden odczyt danych Traficar
python -m ZADANIE3.analiza                                 # raport z zebranych danych
```

Dane do zadania 3 zbiera GitHub Actions: plik `.github/workflows/traficar.yml` (zakładka Actions,
przepływ „Zbieranie danych Traficar”). Zbieranie zaczyna się po odkomentowaniu harmonogramu w tym pliku
i kończy samo po 25 godzinach ciągłej serii odczytów. Ponieważ bot dopisuje do repozytorium własne commity,
przed wysłaniem swoich zmian trzeba wykonać `git pull`.

## Przygotowanie

```
python -m pip install -r requirements.txt
```

## Uruchamianie testów

```
python -m pytest            # wszystkie zadania
python -m pytest ZADANIE1   # jedno zadanie
python -m pytest -v         # z listą poszczególnych testów
```

Testy nie korzystają z sieci. Nie zmieniaj plików z testami ani nazw funkcji w kodzie początkowym.
