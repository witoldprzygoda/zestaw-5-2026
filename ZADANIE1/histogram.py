"""
Zadanie 1 - animacja sortowania: slupki tablicy, ostatnie odczyty i zapisy wyroznione kolorem.
"""

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Patch

from ZADANIE1.tablica import MonitorowanaTablica

KOLOR_TLA = "#c9d6e8"
KOLOR_ODCZYTU = "#2a78d6"
KOLOR_ZAPISU = "#eb6834"
SLAD = 4  # tyle ostatnich operacji jest wyroznionych


def animuj(tablica: MonitorowanaTablica, nazwa, opis="", fps=60, krok=1, plik=None):
    """Animacja historii tablicy; klatka k to stan po operacji k.

    krok: co ktora operacja powstaje klatka (krok=5 przyspiesza piec razy),
    plik: nazwa pliku .gif; bez niej animacja pojawia sie w oknie.
    """
    n = tablica.liczba_operacji
    odczyty_do = []  # odczyty_do[k] = liczba odczytow w operacjach 0..k
    licz = 0
    for typ in tablica.typ_dostepu:
        licz += typ == "get"
        odczyty_do.append(licz)

    fig, ax = plt.subplots(figsize=(12, 5.5))
    slupki = ax.bar(range(len(tablica)), tablica.poczatek, align="edge", width=0.8,
                    color=KOLOR_TLA)
    ax.set(xlabel="indeks", ylabel="wartość", xlim=(0, len(tablica)),
           ylim=(0, 1.15 * max(tablica.poczatek)))
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title(f"{nazwa}  ·  {opis}" if opis else nazwa, loc="left")
    ax.legend(handles=[Patch(color=KOLOR_ODCZYTU, label="odczyt"),
                       Patch(color=KOLOR_ZAPISU, label="zapis")],
              loc="upper right", frameon=False, ncols=2)
    licznik = ax.text(0.01, 0.98, "", transform=ax.transAxes, ha="left", va="top")

    def rysuj_klatke(k):
        for slupek, wysokosc in zip(slupki, tablica.pelne_kopie[k]):
            slupek.set_height(wysokosc)
            slupek.set_color(KOLOR_TLA)
        for j in range(max(0, k - SLAD + 1), k + 1):  # slad ostatnich operacji
            indeks, typ = tablica.aktywnosc(j)
            slupki[indeks].set_color(KOLOR_ODCZYTU if typ == "get" else KOLOR_ZAPISU)
        licznik.set_text(f"operacja {k + 1} z {n}   odczyty: {odczyty_do[k]}   "
                         f"zapisy: {k + 1 - odczyty_do[k]}")
        return (licznik, *slupki)

    klatki = list(range(0, n, krok))
    if klatki and klatki[-1] != n - 1:
        klatki.append(n - 1)  # ostatnia klatka zawsze pokazuje wynik
    animacja = FuncAnimation(fig, rysuj_klatke, frames=klatki, blit=True,
                             interval=1000 / fps, repeat=False)
    if plik:
        animacja.save(plik, writer=PillowWriter(fps=fps))
        plt.close(fig)
    else:
        plt.show()
    return animacja
