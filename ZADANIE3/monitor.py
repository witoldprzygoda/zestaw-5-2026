"""
Zadanie 3 - zbieranie danych Traficar: odczyty dostepnych aut zapisywane w bazie SQLite.

Uruchomienie z glownego katalogu repozytorium:
    python -m ZADANIE3.monitor                       # jeden odczyt do ZADANIE3/dane/proba.db
    python -m ZADANIE3.monitor --baza PLIK.db        # inny plik bazy
    python -m ZADANIE3.monitor --petla 60            # odczyt co 60 minut (biblioteka schedule)
GitHub Actions uruchamia: python -m ZADANIE3.monitor --baza ZADANIE3/dane/traficar.db
"""

import argparse
import sqlite3
import time
from pathlib import Path

import requests

API = "https://fioletowe.live/api/v1"
STREFA = 1  # 1 = Krakow
BAZA = Path(__file__).resolve().parent / "dane" / "proba.db"

SQL_TABELE = """
CREATE TABLE IF NOT EXISTS modele (
    id          INTEGER PRIMARY KEY,
    nazwa       TEXT NOT NULL,
    typ         INTEGER,
    pojemnosc   REAL,
    elektryczny INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS auta (
    id          INTEGER PRIMARY KEY,
    model_id    INTEGER REFERENCES modele(id),
    rejestracja TEXT,
    nr_boczny   INTEGER
);
CREATE TABLE IF NOT EXISTS odczyty (
    czas    TEXT NOT NULL,
    auto_id INTEGER NOT NULL REFERENCES auta(id),
    lat     REAL,
    lng     REAL,
    adres   TEXT,
    paliwo  REAL,
    zasieg  INTEGER,
    PRIMARY KEY (czas, auto_id)
) WITHOUT ROWID;
"""


def utworz_tabele(baza):
    Path(baza).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(baza) as conn:
        conn.executescript(SQL_TABELE)


def pobierz(sciezka, **parametry):
    """Zapytanie GET do API (adres API + sciezka, parametry, limit czasu 30 s); zwraca odpowiedz JSON."""
    # TODO: requests.get(API + sciezka, params=..., timeout=30), raise_for_status(), json()
    pass


def pobierz_modele():
    """Lista slownikow z modelami aut (pole "carModels" odpowiedzi)."""
    # TODO: pobierz(...) i pole "carModels"
    pass


def pobierz_auta(strefa=STREFA):
    """Zwraca slownik z kluczami 'cars' (lista aut) i 'lastUpdate' (czas serwera)."""
    # TODO: pobierz(...) z parametrem zoneId
    pass


def zapisz_modele(baza, modele):
    """Zapis (lub nadpisanie) modeli: id, nazwa, typ, pojemnosc (pole maxFuel), elektryczny (0 albo 1)."""
    # TODO: INSERT OR REPLACE INTO modele ... (executemany)
    pass


def zapisz_odczyt(baza, dane):
    """
    Zapisuje jeden odczyt: dane stale aut do tabeli auta (INSERT OR IGNORE), a polozenie, adres,
    paliwo i zasieg do tabeli odczyty z czasem dane["lastUpdate"] (lat i lng jako liczby).
    Zwraca liczbe nowych wierszy w tabeli odczyty (0, gdy ten odczyt juz byl w bazie).
    Serwer czasem zwraca pusta odpowiedz (brak aut, lastUpdate None): wtedy baza sie nie zmienia.
    """
    # TODO: INSERT OR IGNORE do tabel auta i odczyty, liczba nowych wierszy (conn.total_changes)
    pass


def odczyt(baza=BAZA, strefa=STREFA):
    """Jeden pelny odczyt (gotowe): tabele, modele, auta; zwraca liczbe nowych wierszy."""
    utworz_tabele(baza)
    zapisz_modele(baza, pobierz_modele())
    dane = pobierz_auta(strefa)
    nowe = zapisz_odczyt(baza, dane)
    print(f"{dane['lastUpdate']}: aut {len(dane['cars'])}, nowych wierszy {nowe}")
    return nowe


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baza", default=str(BAZA))
    parser.add_argument("--strefa", type=int, default=STREFA)
    parser.add_argument("--petla", type=float, metavar="MINUTY",
                        help="powtarzaj odczyt co podana liczbe minut")
    args = parser.parse_args(argv)
    odczyt(args.baza, args.strefa)
    if args.petla:
        import schedule
        schedule.every(args.petla).minutes.do(odczyt, args.baza, args.strefa)
        while True:
            schedule.run_pending()
            time.sleep(1)


if __name__ == "__main__":
    main()
