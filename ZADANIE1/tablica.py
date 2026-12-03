"""
Zadanie 1 - tablica liczb zapamietujaca kazdy odczyt i zapis (do analizy i animacji sortowania).
"""

import numpy as np

TRYBY = {
    "R": "losowa kolejność",
    "S": "posortowana rosnąco",
    "A": "posortowana malejąco",
    "T": "trzy posortowane fragmenty",
}


class MonitorowanaTablica:
    """Opakowanie tablicy NumPy: kazde a[i] i a[i] = x zostaje zapisane w historii."""

    def __init__(self, od=0, do=1000, elem=50, tryb="R"):
        if tryb == "R":
            self.tablica = np.linspace(od, do, elem, dtype=np.int64)
            np.random.default_rng(0).shuffle(self.tablica)  # zawsze ta sama kolejnosc
        elif tryb == "S":
            self.tablica = np.linspace(od, do, elem, dtype=np.int64)
        elif tryb == "A":
            self.tablica = np.linspace(do, od, elem, dtype=np.int64)
        elif tryb == "T":
            dlugosci = [len(c) for c in np.array_split(np.arange(elem), 3)]
            gora = od + (do - od) // 3
            self.tablica = np.concatenate(
                [np.linspace(od, gora, n, dtype=np.int64) for n in dlugosci])
        else:
            raise ValueError(f"nieznany tryb: {tryb!r}, dostepne: {', '.join(TRYBY)}")
        self.poczatek = np.copy(self.tablica)
        self.reset()

    def reset(self):
        self.indeksy = []      # ktory element
        self.typ_dostepu = []  # "get" (odczyt) albo "set" (zapis)
        self.pelne_kopie = []  # stan calej tablicy po kazdej operacji

    def _sledzenie(self, indeks, typ_dostepu):
        self.indeksy.append(indeks)
        self.typ_dostepu.append(typ_dostepu)
        self.pelne_kopie.append(np.copy(self.tablica))

    @staticmethod
    def _sprawdz(indeks):
        if not isinstance(indeks, (int, np.integer)):
            raise TypeError("MonitorowanaTablica przyjmuje tylko pojedyncze indeksy "
                            f"calkowite, a nie {type(indeks).__name__}")

    def __getitem__(self, indeks):
        self._sprawdz(indeks)
        wartosc = self.tablica[indeks]  # najpierw odczyt: zly indeks nie trafi do historii
        self._sledzenie(indeks, "get")
        return wartosc

    def __setitem__(self, indeks, wartosc):
        self._sprawdz(indeks)
        self.tablica[indeks] = wartosc
        self._sledzenie(indeks, "set")

    def __len__(self):
        return len(self.tablica)

    def aktywnosc(self, k=None):
        """Para (indeks, typ dostepu) operacji k albo lista wszystkich par."""
        if k is None:
            return list(zip(self.indeksy, self.typ_dostepu))
        return self.indeksy[k], self.typ_dostepu[k]

    @property
    def liczba_operacji(self):
        return len(self.typ_dostepu)

    @property
    def liczba_odczytow(self):
        return self.typ_dostepu.count("get")

    @property
    def liczba_zapisow(self):
        return self.typ_dostepu.count("set")
