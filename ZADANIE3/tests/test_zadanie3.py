import json
import math
import os
import sqlite3
import statistics
from contextlib import closing

import matplotlib

matplotlib.use("Agg")

import pytest  # noqa: E402

from ZADANIE3 import analiza, monitor  # noqa: E402

API = os.path.join(os.path.dirname(__file__), "api")
# prawdziwe odpowiedzi API (Krakow, 16.11.2026 23:33): 309 dostepnych aut i 12 modeli
AUTA = json.load(open(os.path.join(API, "cars_krakow.json"), encoding="utf-8"))
MODELE = json.load(open(os.path.join(API, "car_models.json"), encoding="utf-8"))


class FalszywaOdpowiedz:
    def __init__(self, dane):
        self.dane = dane

    def json(self):
        return self.dane

    def raise_for_status(self):
        pass


@pytest.fixture
def zapytania(monkeypatch):
    """Atrapa requests.get: odpowiedzi z plikow w tests/api, lista wykonanych zapytan."""
    wykonane = []

    def falszywe_get(url, params=None, timeout=None, **kwargs):
        wykonane.append({"url": url, "params": params or {}, "timeout": timeout})
        if url.endswith("/car-models"):
            return FalszywaOdpowiedz(MODELE)
        if url.endswith("/cars"):
            return FalszywaOdpowiedz(AUTA)
        raise AssertionError(f"nieoczekiwany adres: {url}")

    monkeypatch.setattr(monitor.requests, "get", falszywe_get)
    return wykonane


@pytest.fixture
def baza(tmp_path):
    plik = str(tmp_path / "traficar.db")
    monitor.utworz_tabele(plik)
    return plik


def zapytanie(plik, sql, *parametry):
    with closing(sqlite3.connect(plik)) as conn:
        return conn.execute(sql, parametry).fetchall()


# ---------------------------------------------------------------- zbieranie (monitor.py)

def test_pobierz_modele(zapytania):
    modele = monitor.pobierz_modele()
    assert len(modele) == 12 and {"id", "name", "maxFuel"} <= set(modele[0])
    assert zapytania[0]["url"] == monitor.API + "/car-models"
    assert zapytania[0]["timeout"], "zapytanie musi miec limit czasu (timeout)"


def test_pobierz_auta(zapytania):
    dane = monitor.pobierz_auta(1)
    assert len(dane["cars"]) == 309 and dane["lastUpdate"] == "2026-11-16T22:33:24Z"
    assert zapytania[0]["url"] == monitor.API + "/cars"
    assert str(zapytania[0]["params"].get("zoneId")) == "1"
    assert zapytania[0]["timeout"]


def test_zapisz_modele(baza):
    monitor.zapisz_modele(baza, MODELE["carModels"])
    monitor.zapisz_modele(baza, MODELE["carModels"])  # ponowny zapis nie dubluje
    wiersze = {w[0]: w[1:] for w in zapytanie(baza, "SELECT id, nazwa, typ, pojemnosc, elektryczny FROM modele")}
    assert len(wiersze) == 12
    assert wiersze[17] == ("RENAULT Clio V", 1, 42, 0)
    assert wiersze[5][3] == 1  # RENAULT Zoe jest elektryczny


def test_zapisz_odczyt(baza):
    assert monitor.zapisz_odczyt(baza, AUTA) == 309
    assert monitor.zapisz_odczyt(baza, AUTA) == 0, "ten sam odczyt nie moze tworzyc duplikatow"
    assert zapytanie(baza, "SELECT COUNT(*) FROM auta") == [(309,)]
    assert zapytanie(baza, "SELECT COUNT(*), COUNT(DISTINCT czas) FROM odczyty") == [(309, 1)]
    auto = AUTA["cars"][5]
    assert zapytanie(baza, "SELECT model_id, rejestracja, nr_boczny FROM auta WHERE id = ?", auto["id"]) == [
        (auto["modelId"], auto["regPlate"], auto["sideNumber"])]
    czas, lat, lng, adres, paliwo, zasieg = zapytanie(
        baza, "SELECT czas, lat, lng, adres, paliwo, zasieg FROM odczyty WHERE auto_id = ?", auto["id"])[0]
    assert czas == AUTA["lastUpdate"]
    assert isinstance(lat, float) and math.isclose(lat, float(auto["lat"]))
    assert math.isclose(lng, float(auto["lng"]))
    assert (adres, paliwo, zasieg) == (auto["location"], auto["fuel"], auto["range"])


def test_kolejny_odczyt_dopisuje_wiersze(baza):
    monitor.zapisz_odczyt(baza, AUTA)
    nowy = {"cars": AUTA["cars"][:100], "lastUpdate": "2026-11-16T23:33:24Z"}
    assert monitor.zapisz_odczyt(baza, nowy) == 100
    assert zapytanie(baza, "SELECT COUNT(*) FROM auta") == [(309,)]
    assert zapytanie(baza, "SELECT COUNT(DISTINCT czas) FROM odczyty") == [(2,)]


def test_pusta_odpowiedz_serwera(baza):
    # serwer czasem zwraca {"cars": [], "lastUpdate": null}
    assert monitor.zapisz_odczyt(baza, {"cars": [], "lastUpdate": None}) == 0
    assert zapytanie(baza, "SELECT COUNT(*) FROM odczyty") == [(0,)]


def test_pelny_odczyt(zapytania, tmp_path):
    plik = str(tmp_path / "nowa" / "baza.db")
    assert monitor.odczyt(plik) == 309
    monitor.main(["--baza", plik])
    assert zapytanie(plik, "SELECT COUNT(*) FROM odczyty") == [(309,)]
    assert zapytanie(plik, "SELECT COUNT(*) FROM modele") == [(12,)]


# ---------------------------------------------------------------- analiza (analiza.py)

T = ["2026-11-20T08:00:00Z", "2026-11-20T08:30:00Z", "2026-11-20T09:00:00Z",
     "2026-11-20T09:30:00Z", "2026-11-20T10:00:00Z"]
RYNEK, DLUGA, ZAKOPIANSKA, NOWA_HUTA = (50.0617, 19.9373), (50.0700, 19.9420), (50.0300, 19.9300), (50.0720, 20.0370)


@pytest.fixture
def baza_analizy(baza):
    """
    Siedem aut, piec odczytow co 30 minut:
      1 (Clio V, 42 l): t0 Rynek 80% -> znika -> t3 Dluga 70% (90 min, 4.2 l), jest t4,
      2 (Zoe, elektryczny): t0 Rynek 50% -> znika -> t2 Dluga 40% (60 min, 0 l),
      3 (Clio V): t0 Zakopianska 30% -> znika -> t2 Rynek 60% (tankowanie), potem znika do konca,
      4 (Clio V): stoi przez caly czas,
      5 (Clio V): znika na chwile i wraca w to samo miejsce z tym samym paliwem (to nie przejazd),
      6 (Clio V): t0 Rynek 60% -> znika -> t2 Nowa Huta 58% z adresem bez ulicy (0.84 l),
      7 (Clio V): t3 Rynek 50% -> t4 Dluga 48%, najem miedzy odczytami bez znikniecia (30 min, 0.84 l).
    """
    monitor.zapisz_modele(baza, MODELE["carModels"])

    def auto(i, model, miejsce, paliwo, adres):
        return {"id": i, "modelId": model, "regPlate": f"KR{i}", "sideNumber": i,
                "lat": str(miejsce[0]), "lng": str(miejsce[1]), "location": adres,
                "fuel": paliwo, "range": int(paliwo * 8)}

    rynek, dluga, zakop = "Kraków, Rynek Główny", "Kraków, ul. Długa", "Kraków, ul. Zakopiańska"
    stoi = auto(4, 17, ZAKOPIANSKA, 55.0, zakop)
    rezerwacja = auto(5, 17, ZAKOPIANSKA, 45.0, zakop)
    odczyty = [
        [auto(1, 17, RYNEK, 80.0, rynek), auto(2, 5, RYNEK, 50.0, rynek), auto(3, 17, ZAKOPIANSKA, 30.0, zakop), stoi,
         rezerwacja, auto(6, 17, RYNEK, 60.0, rynek)],
        [stoi],
        [auto(2, 5, DLUGA, 40.0, dluga), auto(3, 17, RYNEK, 60.0, rynek), stoi, rezerwacja,
         auto(6, 17, NOWA_HUTA, 58.0, "Kraków")],
        [auto(1, 17, DLUGA, 70.0, dluga), auto(2, 5, DLUGA, 40.0, dluga), stoi, rezerwacja,
         auto(7, 17, RYNEK, 50.0, rynek)],
        [auto(1, 17, DLUGA, 70.0, dluga), auto(2, 5, DLUGA, 40.0, dluga), stoi, rezerwacja,
         auto(7, 17, DLUGA, 48.0, dluga)],
    ]
    for czas, auta in zip(T, odczyty):
        monitor.zapisz_odczyt(baza, {"cars": auta, "lastUpdate": czas})
    return baza


def test_statystyki(baza_analizy):
    s = analiza.statystyki(baza_analizy)
    assert (s["odczyty"], s["auta"], s["wiersze"]) == (5, 7, 22)
    assert (s["pierwszy"], s["ostatni"]) == (T[0], T[-1])
    assert s["godziny"] == pytest.approx(2.0)


def test_wypozyczenia(baza_analizy):
    lista = analiza.wypozyczenia(baza_analizy)
    assert [(w["auto_id"], w["start"], w["koniec"]) for w in lista] == [
        (1, T[0], T[3]), (2, T[0], T[2]), (3, T[0], T[2]), (6, T[0], T[2]), (7, T[3], T[4])]  # auto 5 to nie przejazd
    w1, w2, w3, w6, w7 = lista
    assert w1["minuty"] == pytest.approx(90) and w2["minuty"] == pytest.approx(60)
    assert w1["litry"] == pytest.approx(4.2)
    assert w2["litry"] == 0 and w3["litry"] == 0
    assert w6["litry"] == pytest.approx(0.84)
    assert w7["minuty"] == pytest.approx(30) and w7["litry"] == pytest.approx(0.84)
    assert (w1["tankowanie"], w2["tankowanie"], w3["tankowanie"]) == (False, False, True)
    assert w1["km"] == pytest.approx(analiza.odleglosc_km(*RYNEK, *DLUGA))
    assert w1["adres"] == "Kraków, ul. Długa"


def test_podsumowanie(baza_analizy):
    p = analiza.podsumowanie(baza_analizy)
    assert (p["auta"], p["auta_w_ruchu"], p["wypozyczenia"], p["tankowania"]) == (7, 5, 5, 1)
    assert p["litry"] == pytest.approx(5.88)
    assert p["litry_na_dobe"] == pytest.approx(5.88 / 2 * 24)
    assert p["sredni_czas_min"] == pytest.approx(60)
    odleglosci = [analiza.odleglosc_km(*RYNEK, *DLUGA), analiza.odleglosc_km(*RYNEK, *DLUGA),
                  analiza.odleglosc_km(*ZAKOPIANSKA, *RYNEK), analiza.odleglosc_km(*RYNEK, *NOWA_HUTA),
                  analiza.odleglosc_km(*RYNEK, *DLUGA)]
    assert p["mediana_km"] == pytest.approx(statistics.median(odleglosci))
    # adres bez ulicy ("Kraków") nie trafia do zestawienia
    assert p["ulice"] == [("Kraków, ul. Długa", 3), ("Kraków, Rynek Główny", 1)]


def test_raport_i_wykres(baza_analizy, tmp_path):
    tekst = analiza.raport(baza_analizy)
    assert "Wypożyczenia: 5" in tekst and "Kraków, ul. Długa" in tekst
    plik = tmp_path / "dostepnosc.png"
    analiza.rysuj_dostepnosc(baza_analizy, plik)
    assert plik.stat().st_size > 5000


# ---------------------------------------------------------------- baza wzorcowa (prawdziwe dane)

# Krakow, 17.11.2026, odczyty co 20 minut zebrane przez prowadzacego
WZORZEC = os.path.join(os.path.dirname(__file__), "traficar_wzorzec.db")


def test_wzorzec_statystyki():
    s = analiza.statystyki(WZORZEC)
    assert (s["odczyty"], s["auta"], s["wiersze"]) == (63, 355, 16777)
    assert (s["pierwszy"], s["ostatni"]) == ("2026-11-17T00:16:30Z", "2026-11-18T00:03:18Z")
    assert s["godziny"] == pytest.approx(23.78)


def test_wzorzec_podsumowanie():
    p = analiza.podsumowanie(WZORZEC)
    assert (p["auta"], p["auta_w_ruchu"], p["wypozyczenia"], p["tankowania"]) == (355, 229, 441, 29)
    assert p["litry"] == pytest.approx(645.78)
    assert p["litry_na_dobe"] == pytest.approx(651.754, abs=1e-3)
    assert p["sredni_czas_min"] == pytest.approx(134.945, abs=1e-3)
    assert p["mediana_km"] == pytest.approx(2.2187, abs=1e-4)
    assert p["ulice"] == [("Kraków, ul. Młyńska", 15), ("Kraków, ul. Josepha Conrada", 7),
                          ("Kraków, ul. Nowohucka", 7), ("Kraków, ul. Sosnowiecka", 7),
                          ("Kraków, ul. Zakopiańska", 7)]
