"""
Zadanie 1 - algorytmy sortowania dzialajace w miejscu na tablicy MonitorowanaTablica.
Kazdy odczyt a[i] i zapis a[i] = x jest liczony i zapamietywany do animacji.
"""

from ZADANIE1.tablica import MonitorowanaTablica

MIN_RUN = 8  # dlugosc fragmentow sortowanych przez wstawianie w Tim sort


def insertion_sort(array: MonitorowanaTablica, left=0, right=None):
    if right is None:
        right = len(array) - 1

    i = left + 1
    while i <= right:
        j = i
        while j > left and array[j - 1] > array[j]:
            array[j - 1], array[j] = array[j], array[j - 1]
            j -= 1
        i += 1


def bubble_sort(array: MonitorowanaTablica):
    n = len(array)

    for i in range(n):
        swapped = False

        for j in range(0, n - i - 1):
            if array[j] > array[j + 1]:
                array[j], array[j + 1] = array[j + 1], array[j]
                swapped = True

        if not swapped:
            break


def shell_sort(array: MonitorowanaTablica):
    left = 0
    right = len(array) - 1

    h = 1
    while h <= (right - left) // 9:
        h = 3 * h + 1

    while h > 0:
        for i in range(left + h, right + 1):
            j = i
            item = array[i]
            while j >= left + h and item < array[j - h]:
                array[j] = array[j - h]
                j = j - h
            array[j] = item

        h = h // 3


def merge(array: MonitorowanaTablica, left, middle, right):
    """Scala posortowane fragmenty [left, middle] i [middle + 1, right]."""
    # TODO: scalanie dwoch posortowanych fragmentow (pomocnicza lista Pythona jest dozwolona)
    pass


def merge_sort(array: MonitorowanaTablica, left=None, right=None):
    """Sortowanie przez scalanie fragmentu [left, right] (domyslnie calej tablicy)."""
    # TODO: podzial na polowy, rekurencja, merge(...)
    pass


def partition(array: MonitorowanaTablica, left, right):
    """Dzieli fragment wzgledem elementu podzialu (np. srodkowego); zwraca jego nowa pozycje."""
    # TODO: element podzialu, przestawienie mniejszych przed niego; zwraca jego pozycje
    pass


def quick_sort(array: MonitorowanaTablica, left=None, right=None):
    """Sortowanie szybkie fragmentu [left, right] (domyslnie calej tablicy)."""
    # TODO: partition(...) i rekurencja dla obu czesci
    pass


def tim_sort(array: MonitorowanaTablica):
    """Uproszczony Tim sort: wstawianie we fragmentach dlugosci MIN_RUN, potem scalanie parami."""
    # TODO: insertion_sort(array, left, right) we fragmentach MIN_RUN, potem merge(...) parami
    pass


algorytmy = [
    (insertion_sort, "Insertion Sort"),
    (bubble_sort, "Bubble Sort"),
    (shell_sort, "Shell Sort"),
    # (merge_sort, "Merge Sort"),
    # (quick_sort, "Quick Sort"),
    # (tim_sort, "Tim Sort"),
]
