import re
from ai_check import ai_jelszo_ellenorzes
from import_passwords import tiltott_jelszo_e
from prepare_data import jelszo_jellemzok

SZINT_SORREND = {
    "gyenge": 0,
    "kozepes": 1,
    "eros": 2,
}

SZINT_NEVEK = {
    0: "gyenge",
    1: "kozepes",
    2: "eros",
}


def alap_manualis_ellenorzes(jelszo: str) -> dict:
    """
    Önállóan is működő szabályalapú ellenőrző a 2. csapattag funkcióihoz.
    Később a csapattárs manual_check.py moduljával könnyen kiváltható/kiegészíthető.
    """
    if not isinstance(jelszo, str):
        jelszo = ""

    jellemzok = jelszo_jellemzok(jelszo)
    tiltott = tiltott_jelszo_e(jelszo)

    pont = 0
    javaslatok = []

    if jellemzok["hossz"] >= 12:
        pont += 2
    elif jellemzok["hossz"] >= 8:
        pont += 1
    else:
        javaslatok.append("Legyen legalább 8–12 karakter hosszú.")

    if jellemzok["kisbetuk"] > 0 and jellemzok["nagybetuk"] > 0:
        pont += 1
    else:
        javaslatok.append("Használj kis- és nagybetűket is.")

    if jellemzok["szamok"] > 0:
        pont += 1
    else:
        javaslatok.append("Tartalmazzon legalább egy számjegyet.")

    if jellemzok["specialis"] > 0:
        pont += 1
    else:
        javaslatok.append("Adj hozzá speciális karaktert (pl. !, @, #, $).")

    if jellemzok["ismetlodes"] >= 3 or jellemzok["szekvencia"] == 1 or re.search(r"(.)\1{2,}", jelszo):
        pont -= 2
        javaslatok.append("Kerüld az ismétlődő vagy sorozatos mintákat (pl. 1234, abc, aaa).")

    if tiltott:
        szint = 0
        cimke = "gyenge"
        javaslatok.insert(0, "A jelszó szerepel a tiltólistán (gyakori/gyenge jelszó).")
    elif pont >= 4 and jellemzok["hossz"] >= 12:
        szint = 2
        cimke = "eros"
    elif pont >= 2:
        szint = 1
        cimke = "kozepes"
    else:
        szint = 0
        cimke = "gyenge"

    return {
        "szint": szint,
        "cimke": cimke,
        "pontszam": pont,
        "tiltott": tiltott,
        "javaslatok": javaslatok,
        "jellemzok": jellemzok,
    }


def jelszo_osszehasonlitas(jelszo: str) -> dict:
    """Egyszerre futtatja a tiltólista-, manuális és AI-ellenőrzést."""
    manualis = alap_manualis_ellenorzes(jelszo)
    ai = ai_jelszo_ellenorzes(jelszo)

    ai_szint = ai["szint"] if ai.get("elerheto") and ai.get("szint") is not None else manualis["szint"]
    szigorubb_szint = min(manualis["szint"], ai_szint)

    return {
        "tiltott": manualis["tiltott"],
        "manualis": manualis,
        "ai": ai,
        "szigorubb_szint": szigorubb_szint,
        "szigorubb_cimke": SZINT_NEVEK.get(szigorubb_szint, "gyenge"),
        "megfelel_kozpepes_feltetelnek": (not manualis["tiltott"]) and (szigorubb_szint >= 1),
    }


if __name__ == "__main__":
    tesztek = ["123456", "TesztJelszo12", "R7#mP2!vQ9$xL4"]
    for t in tesztek:
        res = jelszo_osszehasonlitas(t)
        print(
            f"{t!r} -> tiltott={res['tiltott']} | "
            f"manuális={res['manualis']['cimke']} | "
            f"AI={res['ai']['cimke']} | "
            f"szigorúbb={res['szigorubb_cimke']}"
        )