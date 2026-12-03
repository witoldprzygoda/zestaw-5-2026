"""
Zadanie 1 - program glowny: pomiary wszystkich algorytmow (zapis do pomiary.txt)
albo animacja wybranego algorytmu i trybu.

Uruchomienie z glownego katalogu repozytorium:
    python -m ZADANIE1.main
    python -m ZADANIE1.main --animacja "Merge Sort" --tryb R [--krok 5] [--gif plik.gif]
"""

import argparse
import time
from pathlib import Path

from ZADANIE1.algorytmy import algorytmy
from ZADANIE1.histogram import animuj
from ZADANIE1.tablica import TRYBY, MonitorowanaTablica

N = 50
FPS = 60
PLIK_POMIAROW = Path(__file__).resolve().parent / "pomiary.txt"


def wykonaj_pomiar(n=N):
    wszystkie_pomiary = []
    for algorytm, algo_nazwa in algorytmy:
        algo_pomiar = {"nazwa": algo_nazwa, "pomiary": []}
        for tryb in TRYBY:
            tablica = MonitorowanaTablica(0, 1000, n, tryb)
            t0 = time.perf_counter()
            algorytm(tablica)
            delta_t = time.perf_counter() - t0
            algo_pomiar["pomiary"].append({
                "tryb": tryb,
                "czas": delta_t * 1000,
                "operacje": tablica.liczba_operacji,
                "odczyty": tablica.liczba_odczytow,
                "zapisy": tablica.liczba_zapisow,
            })
        wszystkie_pomiary.append(algo_pomiar)
    return wszystkie_pomiary


def zapisz(pomiary, plik=PLIK_POMIAROW):
    with open(plik, "w", encoding="utf-8") as f:
        for pomiar in pomiary:
            f.write(f'{pomiar["nazwa"]}\n')
            for p in pomiar["pomiary"]:
                f.write(f'{p["tryb"]}: czas {p["czas"]:6.1f} ms, operacje {p["operacje"]:5d} '
                        f'(odczyty {p["odczyty"]:5d}, zapisy {p["zapisy"]:5d})\n')
            f.write("\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--animacja", metavar="ALGORYTM",
                        help='nazwa algorytmu z listy, np. "Merge Sort"')
    parser.add_argument("--tryb", default="R", choices=list(TRYBY))
    parser.add_argument("--krok", type=int, default=1, help="co ktora operacja jest klatka")
    parser.add_argument("--gif", metavar="PLIK", help="zapis animacji do pliku GIF")
    args = parser.parse_args(argv)

    if args.animacja:
        funkcje = {nazwa: funkcja for funkcja, nazwa in algorytmy}
        tablica = MonitorowanaTablica(0, 1000, N, args.tryb)
        funkcje[args.animacja](tablica)
        animuj(tablica, args.animacja, TRYBY[args.tryb], FPS, args.krok, args.gif)
    else:
        pomiary = wykonaj_pomiar()
        zapisz(pomiary)
        print(PLIK_POMIAROW.read_text(encoding="utf-8"), end="")


if __name__ == "__main__":
    main()
