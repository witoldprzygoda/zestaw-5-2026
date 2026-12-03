import os
import subprocess
import sys
from fractions import Fraction
from itertools import product as kombinacje

import pytest

from ZADANIE2.maximize_it import maximize_expression
from ZADANIE2.reduce_function import product

KATALOG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def uruchom(plik, wejscie):
    """Uruchamia plik tak jak HackerRank: dane na standardowe wejscie, wynik ze standardowego wyjscia."""
    wynik = subprocess.run([sys.executable, os.path.join(KATALOG, plik)], input=wejscie,
                           capture_output=True, text=True, timeout=30)
    assert wynik.returncode == 0, wynik.stderr
    return wynik.stdout.strip()


# ---------------------------------------------------------------- Reduce Function

@pytest.mark.parametrize("ulamki, oczekiwane", [
    ([(1, 2), (2, 3), (3, 4)], (1, 4)),
    ([(2, 1), (3, 1), (4, 1)], (24, 1)),
    ([(-1, 2), (3, 4), (-4, 5)], (3, 10)),
    ([(10**6, 10**5), (10**5, 10**4), (10**4, 10**3)], (1000, 1)),
    ([(1, 2), (0, 1), (3, 4)], (0, 1)),
    ([(2, 4), (3, 9), (4, 16)], (1, 24)),
    ([(7, 3)], (7, 3)),
    ([(1, 2)] * 50, (1, 2**50)),
])
def test_product(ulamki, oczekiwane):
    assert product([Fraction(*u) for u in ulamki]) == oczekiwane


def test_reduce_function_jak_hackerrank():
    assert uruchom("reduce_function.py", "3\n1 2\n3 4\n10 6\n") == "5 8"


# ---------------------------------------------------------------- Maximize It!

@pytest.mark.parametrize("m, listy, oczekiwane", [
    (1000, [[5, 4], [7, 8, 9], [5, 7, 8, 9, 10]], 206),
    (10, [[1, 2, 3]], 9),
    (100, [[5, 5, 5], [5, 5, 5]], 50),
    (5, [[1, 2], [1, 2], [1, 2]], 4),
    (6, [[1, 2, 3], [4, 5, 6]], 5),
])
def test_maximize_expression(m, listy, oczekiwane):
    assert maximize_expression(len(listy), m, listy) == oczekiwane


@pytest.mark.parametrize("m, listy", [
    (1000, [[10**9, 10**9 - 1], [10**9 - 2, 10**9 - 3], [10**9 - 4, 10**9 - 5]]),
    (1000, [list(range(1, 8)) for _ in range(7)]),
    (997, [[3, 41, 59], [26, 53], [58, 97, 93, 23], [84]]),
])
def test_maximize_expression_jak_przeglad_wszystkich(m, listy):
    oczekiwane = max(sum(x * x for x in k) % m for k in kombinacje(*listy))
    assert maximize_expression(len(listy), m, listy) == oczekiwane


def test_maximize_it_jak_hackerrank():
    assert uruchom("maximize_it.py", "3 1000\n2 5 4\n3 7 8 9\n5 5 7 8 9 10\n") == "206"
