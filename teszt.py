from pathlib import Path
from prepare_data import jelszo_jellemzok
from ai_check import ai_jelszo_ellenorzes, MODEL_PATH
from import_passwords import tiltolista_beolvasasa, tiltott_jelszo_e, GYAKORI_FAJL
from comparison import alap_manualis_ellenorzes, jelszo_osszehasonlitas
from analytics import tanitoadatok_statisztika, tanitoadatok_jellemzo_mintak, FELDOLGOZOTT_CSV
from integracio import teljes_jelszo_kiertekeles, tiltolista_es_tanitoadatok_csomag


def teszt_jellemzok() -> None:
    res = jelszo_jellemzok("Abc1234!")
    assert res["hossz"] == 8
    assert res["kisbetuk"] == 2
    assert res["nagybetuk"] == 1
    assert res["szamok"] == 4
    assert res["specialis"] == 1
    assert res["szekvencia"] == 1
    print("[OK] Jelszó-jellemzők számítása")


def teszt_tiltolista() -> None:
    assert GYAKORI_FAJL.exists(), "Hiányzik a gyakori_jelszavak.txt"
    mintak = tiltolista_beolvasasa()
    assert len(mintak) > 0, "Üres a tiltólista"
    assert tiltott_jelszo_e("123456") is True
    assert tiltott_jelszo_e("R7#mP2!vQ9$xL4") is False
    print(f"[OK] Tiltólista működik ({len(mintak)} minta)")


def teszt_ai_modell() -> None:
    assert MODEL_PATH.exists(), "Hiányzik a models/password_model.joblib"
    gyenge = ai_jelszo_ellenorzes("123456")
    eros = ai_jelszo_ellenorzes("R7#mP2!vQ9$xL4")
    assert gyenge["elerheto"] is True
    assert eros["elerheto"] is True
    assert gyenge["cimke"] in {"gyenge", "kozepes", "eros"}
    assert eros["cimke"] in {"gyenge", "kozepes", "eros"}
    print(f"[OK] AI-modell működik ('123456' -> {gyenge['cimke']}, 'R7#mP2!vQ9$xL4' -> {eros['cimke']})")


def teszt_osszehasonlitas() -> None:
    man = alap_manualis_ellenorzes("TesztJelszo12")
    comp = jelszo_osszehasonlitas("TesztJelszo12")
    assert man["cimke"] in {"gyenge", "kozepes", "eros"}
    assert "manualis" in comp and "ai" in comp and "szigorubb_cimke" in comp
    print(f"[OK] Összehasonlítás működik (szigorúbb: {comp['szigorubb_cimke']})")


def teszt_analitika() -> None:
    assert Path(FELDOLGOZOTT_CSV).exists(), "Hiányzik a feldolgozott_adatok.csv"
    stat = tanitoadatok_statisztika()
    mintak = tanitoadatok_jellemzo_mintak(5)
    assert stat["elerheto"] is True
    assert stat["osszes_minta"] > 0
    assert len(mintak) > 0
    print(f"[OK] Analitika működik (összes minta: {stat['osszes_minta']})")


def teszt_integracio() -> None:
    res = teljes_jelszo_kiertekeles("TesztJelszo12")
    assert "manualis" in res and "ai" in res and "elfogadhato" in res
    csomag = tiltolista_es_tanitoadatok_csomag(5)
    assert csomag["tiltolista_darab"] > 0
    assert len(csomag["tanitoadatok_mintak"]) > 0
    print("[OK] Integrációs réteg működik")


def osszes_teszt_futtatasa() -> None:
    teszt_jellemzok()
    teszt_tiltolista()
    teszt_ai_modell()
    teszt_osszehasonlitas()
    teszt_analitika()
    teszt_integracio()
    print("\nMinden teszt sikeresen lefutott!")


if __name__ == "__main__":
    osszes_teszt_futtatasa()