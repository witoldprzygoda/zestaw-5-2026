"""
Zadanie 3 - analiza zebranych odczytow: wypozyczenia aut Traficar.

Lista z API zawiera tylko auta dostepne, wiec wypozyczone auto znika z odczytow
i wraca po zakonczeniu najmu, zwykle w innym miejscu i z mniejsza iloscia paliwa.

Uruchomienie z glownego katalogu repozytorium:
    python -m ZADANIE3.analiza [plik_bazy]
"""

import math
import sqlite3
import statistics
import sys
from collections import Counter
from contextlib import closing
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt

BAZA = Path(__file__).resolve().parent / "dane" / "traficar.db"
PLIK_WYKRESU = Path(__file__).resolve().parent / "dostepnosc.png"
PROMIEN_ZIEMI_KM = 6371.0
MIN_KM = 0.1  # krotsze przemieszczenie to postoj, chyba ze auto zniknelo i ubylo mu paliwa


def odleglosc_km(lat1, lng1, lat2, lng2):
    """Odleglosc po powierzchni Ziemi (wzor haversine, jak w Zestawie 3)."""
    f1, f2 = math.radians(lat1), math.radians(lat2)
    df, dl = f2 - f1, math.radians(lng2 - lng1)
    h = math.sin(df / 2) ** 2 + math.cos(f1) * math.cos(f2) * math.sin(dl / 2) ** 2
    return 2 * PROMIEN_ZIEMI_KM * math.asin(math.sqrt(h))


def czas(tekst):
    """Czas z bazy (np. "2026-11-16T22:33:24Z") jako datetime."""
    return datetime.fromisoformat(tekst.replace("Z", "+00:00"))


def statystyki(baza):
    """
    Slownik: odczyty (liczba roznych czasow), auta (liczba roznych aut), wiersze,
    pierwszy i ostatni (czas jako tekst z bazy), godziny (od pierwszego do ostatniego odczytu).
    """
    # TODO: jedno zapytanie SQL (COUNT, COUNT DISTINCT, MIN, MAX)
    pass


def wypozyczenia(baza):
    """
    Lista wypozyczen (slownikow), uporzadkowana wedlug auta i czasu. Porownujemy kolejne pojawienia sie
    auta: jest w odczycie o czasie start i nastepnym razem w odczycie o czasie koniec (kolejnym albo
    pozniejszym, gdy w miedzyczasie zniknelo). Wypozyczenie: auto przemiescilo sie o co najmniej MIN_KM
    albo zniknelo i wrocilo z mniejsza iloscia paliwa; pozostale pary pomijamy. Klucze:
    auto_id, start, koniec (tekst z bazy), minuty, km (w linii prostej), paliwo_przed, paliwo_po,
    litry (spadek procentowy razy pojemnosc baku / 100; 0 dla aut elektrycznych i przy wzroscie),
    tankowanie (True, gdy poziom wzrosl), adres (miejsce powrotu).
    """
    # TODO: czasy odczytow, wiersze odczytow z pojemnoscia modelu (JOIN), porownanie kolejnych wierszy auta
    pass


def podsumowanie(baza):
    """
    Slownik: auta, auta_w_ruchu (z co najmniej jednym wypozyczeniem), wypozyczenia, tankowania,
    litry (suma), litry_na_dobe (suma przeliczona na 24 godziny), sredni_czas_min,
    mediana_km i ulice (5 najczestszych adresow powrotu z nazwa ulicy, czyli z przecinkiem,
    np. "Krakow, ul. Dluga": lista par (adres, liczba), malejaco, przy rownej liczbie alfabetycznie).
    """
    # TODO: statystyki(), wypozyczenia(), collections.Counter, statistics
    pass


def raport(baza):
    """Tekst raportu (gotowy): statystyki i podsumowanie wypozyczen."""
    stat, pod = statystyki(baza), podsumowanie(baza)
    linie = [
        f"Odczyty: {stat['odczyty']} ({stat['pierwszy']} - {stat['ostatni']}, {stat['godziny']:.1f} h)",
        f"Auta: {pod['auta']}, w ruchu: {pod['auta_w_ruchu']}",
        f"Wypożyczenia: {pod['wypozyczenia']}, tankowania w trakcie: {pod['tankowania']}",
        f"Paliwo: {pod['litry']:.0f} l, czyli {pod['litry_na_dobe']:.0f} l na dobę",
        f"Średni czas wypożyczenia: {pod['sredni_czas_min']:.0f} min, "
        f"mediana odległości: {pod['mediana_km']:.1f} km",
        "Najczęstsze miejsca powrotu:",
    ]
    linie += [f"  {liczba:3d}  {adres}" for adres, liczba in pod["ulice"]]
    return "\n".join(linie)


def rysuj_dostepnosc(baza, plik_png):
    """Wykres liczby dostepnych aut w kolejnych odczytach (os x: czas UTC), zapis do pliku PNG."""
    # TODO: zapytanie SQL (GROUP BY czas), wykres liniowy matplotlib, savefig()
    pass


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    baza = argv[0] if argv else BAZA
    print(raport(baza))
    rysuj_dostepnosc(baza, PLIK_WYKRESU)
    print(f"Wykres: {PLIK_WYKRESU}")


if __name__ == "__main__":
    main()
