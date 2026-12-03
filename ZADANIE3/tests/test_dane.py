"""
Dane zebrane przez GitHub Actions (osobna czesc oceny): baza ZADANIE3/dane/traficar.db w repozytorium
z ciagla seria odczytow obejmujaca co najmniej dobe. Liczba aut w odczycie nie jest sprawdzana
(zalezy od pory roku, a serwer czasem zwraca niepelna liste).
"""
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path

import pytest

BAZA = Path(__file__).resolve().parents[1] / "dane" / "traficar.db"
GODZINY = 24
MIN_ODCZYTOW = 20
PRZERWA = timedelta(hours=6)  # dluzsza przerwa przerywa serie


@pytest.fixture(scope="module")
def odczyty():
    assert BAZA.exists(), "brak bazy ZADANIE3/dane/traficar.db (zbieranie przez GitHub Actions)"
    with closing(sqlite3.connect(BAZA)) as conn:
        wiersze = conn.execute("SELECT czas, COUNT(*) FROM odczyty GROUP BY czas ORDER BY czas").fetchall()
    return [(datetime.fromisoformat(c.replace("Z", "+00:00")), n) for c, n in wiersze]


def najdluzsza_seria(odczyty):
    """Najdluzsza seria odczytow bez przerw dluzszych niz PRZERWA: lista par (czas, liczba aut)."""
    najlepsza, biezaca = [], []
    for para in odczyty:
        if biezaca and para[0] - biezaca[-1][0] > PRZERWA:
            biezaca = []
        biezaca.append(para)
        if biezaca[-1][0] - biezaca[0][0] > (najlepsza[-1][0] - najlepsza[0][0] if najlepsza else timedelta(-1)):
            najlepsza = list(biezaca)
    return najlepsza


def test_seria_obejmuje_dobe(odczyty):
    seria = najdluzsza_seria(odczyty)
    godziny = (seria[-1][0] - seria[0][0]).total_seconds() / 3600 if seria else 0
    assert godziny >= GODZINY, f"najdluzsza ciagla seria: {godziny:.1f} h, wymagane {GODZINY} h"


def test_liczba_odczytow(odczyty):
    seria = najdluzsza_seria(odczyty)
    assert len(seria) >= MIN_ODCZYTOW, f"w serii {len(seria)} odczytow, wymagane {MIN_ODCZYTOW}"
