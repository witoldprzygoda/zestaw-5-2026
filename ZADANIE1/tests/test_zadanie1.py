import os

import matplotlib

matplotlib.use("Agg")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from ZADANIE1 import main as program  # noqa: E402
from ZADANIE1.algorytmy import (  # noqa: E402
    algorytmy, insertion_sort, merge_sort, quick_sort, tim_sort,
)
from ZADANIE1.histogram import animuj  # noqa: E402
from ZADANIE1.tablica import TRYBY, MonitorowanaTablica  # noqa: E402

NOWE = [merge_sort, quick_sort, tim_sort]
ROZMIARY = [0, 1, 2, 3, 17, 50]


def operacje(algorytm, n, tryb):
    tablica = MonitorowanaTablica(0, 1000, n, tryb)
    algorytm(tablica)
    return tablica.liczba_operacji


# ---------------------------------------------------------------- MonitorowanaTablica

@pytest.mark.parametrize("tryb", list(TRYBY))
@pytest.mark.parametrize("n", [1, 2, 17, 50])
def test_tablica_ma_n_elementow(tryb, n):
    assert len(MonitorowanaTablica(0, 1000, n, tryb)) == n


def test_tryby_tablicy():
    s = MonitorowanaTablica(0, 1000, 50, "S").tablica
    a = MonitorowanaTablica(0, 1000, 50, "A").tablica
    r = MonitorowanaTablica(0, 1000, 50, "R").tablica
    t = MonitorowanaTablica(0, 1000, 50, "T").tablica
    assert list(s) == sorted(s) and s[0] == 0 and s[-1] == 1000
    assert list(a) == sorted(a, reverse=True)
    assert sorted(r) == list(s) and list(r) != list(s)
    assert list(r) == list(MonitorowanaTablica(0, 1000, 50, "R").tablica)  # zawsze ta sama kolejnosc
    spadki = sum(1 for x, y in zip(t, t[1:]) if y < x)
    assert spadki == 2  # trzy posortowane fragmenty


def test_tablica_liczy_odczyty_i_zapisy():
    a = MonitorowanaTablica(0, 1000, 5, "A")
    a[0], a[4] = a[4], a[0]
    assert a.aktywnosc() == [(4, "get"), (0, "get"), (0, "set"), (4, "set")]
    assert (a.liczba_operacji, a.liczba_odczytow, a.liczba_zapisow) == (4, 2, 2)
    assert list(a.tablica) == [0, 750, 500, 250, 1000]
    assert list(a.pelne_kopie[2]) == [0, 750, 500, 250, 0]  # stan po trzeciej operacji


def test_tablica_odrzuca_wycinki_i_zle_indeksy():
    a = MonitorowanaTablica(0, 1000, 5, "R")
    with pytest.raises(TypeError):
        a[1:3]
    with pytest.raises(TypeError):
        a[0:2] = [1, 2]
    with pytest.raises(IndexError):
        a[5]
    assert a.liczba_operacji == 0  # nieudane proby nie trafiaja do historii


# ---------------------------------------------------------------- algorytmy

def test_nowe_algorytmy_na_liscie():
    nazwy = [nazwa for _, nazwa in algorytmy]
    for nazwa in ("Merge Sort", "Quick Sort", "Tim Sort"):
        assert nazwa in nazwy, f"brak {nazwa} na liscie algorytmy"
    assert len(nazwy) == 6


@pytest.mark.parametrize("algorytm", NOWE, ids=lambda f: f.__name__)
@pytest.mark.parametrize("tryb", list(TRYBY))
@pytest.mark.parametrize("n", ROZMIARY)
def test_sortowanie_poprawne(algorytm, tryb, n):
    tablica = MonitorowanaTablica(0, 1000, n, tryb)
    oczekiwane = sorted(tablica.poczatek)
    algorytm(tablica)
    assert list(tablica.tablica) == oczekiwane
    if n >= 2:
        assert tablica.liczba_operacji > 0, "sortowanie ma korzystac z a[i] i a[i] = x"


@pytest.mark.parametrize("algorytm", NOWE, ids=lambda f: f.__name__)
def test_sortowanie_przez_odczyty_i_zapisy(algorytm):
    tablica = MonitorowanaTablica(0, 1000, 50, "R")
    algorytm(tablica)
    assert tablica.liczba_zapisow > 0 and tablica.liczba_odczytow > 0
    # historia jest spojna: ostatnia kopia to wynik
    assert list(tablica.pelne_kopie[-1]) == list(tablica.tablica)


@pytest.mark.parametrize("algorytm", NOWE, ids=lambda f: f.__name__)
def test_sortowanie_z_powtorzeniami(algorytm):
    tablica = MonitorowanaTablica(0, 1000, 40, "T")
    for i, x in enumerate([5, 1, 5, 3, 1, 5, 0, 3] * 5):
        tablica.tablica[i] = x
    tablica.poczatek = np.copy(tablica.tablica)
    algorytm(tablica)
    assert list(tablica.tablica) == sorted(tablica.poczatek)


@pytest.mark.parametrize("algorytm", [merge_sort, quick_sort], ids=lambda f: f.__name__)
def test_zlozonosc_n_log_n(algorytm):
    # dla tablicy losowej 256 elementow co najmniej trzy razy mniej operacji niz wstawianie (n^2)
    assert 3 * operacje(algorytm, 256, "R") <= operacje(insertion_sort, 256, "R")


def test_tim_sort_korzysta_z_uporzadkowania():
    assert operacje(tim_sort, 256, "S") < operacje(merge_sort, 256, "S")


# ---------------------------------------------------------------- pomiary i animacja

def test_wykonaj_pomiar():
    wyniki = program.wykonaj_pomiar()
    assert [w["nazwa"] for w in wyniki] == [nazwa for _, nazwa in algorytmy]
    for w in wyniki:
        assert [p["tryb"] for p in w["pomiary"]] == list(TRYBY)
        for p in w["pomiary"]:
            assert p["operacje"] == p["odczyty"] + p["zapisy"] > 0
            assert p["czas"] >= 0


def test_zapisz(tmp_path):
    plik = tmp_path / "pomiary.txt"
    program.zapisz(program.wykonaj_pomiar(), plik)
    tekst = plik.read_text(encoding="utf-8")
    for nazwa in ("Insertion Sort", "Merge Sort", "Quick Sort", "Tim Sort"):
        assert nazwa in tekst
    assert tekst.count("operacje") == 24


def test_pomiary_w_repozytorium():
    assert os.path.exists(program.PLIK_POMIAROW), "brak pliku ZADANIE1/pomiary.txt w repozytorium"
    tekst = open(program.PLIK_POMIAROW, encoding="utf-8").read()
    for nazwa in ("Merge Sort", "Quick Sort", "Tim Sort"):
        assert nazwa in tekst, f"w pomiary.txt brak wynikow {nazwa}"


def test_animacja_do_pliku_gif(tmp_path):
    tablica = MonitorowanaTablica(0, 1000, 8, "A")
    insertion_sort(tablica)
    plik = tmp_path / "animacja.gif"
    animuj(tablica, "Insertion Sort", TRYBY["A"], fps=20, krok=10, plik=str(plik))
    assert plik.stat().st_size > 1000
