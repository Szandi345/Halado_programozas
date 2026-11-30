import importlib
from typing import Any
from ai_check import ai_jelszo_ellenorzes
from analytics import tanitoadatok_jellemzo_mintak, tanitoadatok_statisztika
from comparison import SZINT_NEVEK, SZINT_SORREND, alap_manualis_ellenorzes
from import_passwords import (
    TiltolistaEllenorzo,
    importalas_sqlite_tablaba,
    tiltolista_beolvasasa,
)


def _normalizal_szint(ertek: Any) -> int:
    """Szöveges vagy numerikus erősségi értéket 0..2 szintre alakít."""
    if isinstance(ertek, int):
        return max(0, min(2, ertek))
    if isinstance(ertek, str):
        tisztitott = ertek.strip().lower()
        if tisztitott in SZINT_SORREND:
            return SZINT_SORREND[tisztitott]
        if tisztitott in {"0", "1", "2"}:
            return int(tisztitott)
    return 0


def kulso_manualis_ellenorzes(jelszo: str) -> dict:
    """
    Megpróbálja meghívni a csapattárs manual_check.py modulját, ha az elérhető.
    Ha még nincs kész vagy eltérő formátumot ad, a saját alap_manualis_ellenorzes()-t használja.
    """
    alap = alap_manualis_ellenorzes(jelszo)
    try:
        modul = importlib.import_module("manual_check")
    except ImportError:
        alap["forras"] = "alap_manualis"
        return alap

    fuggveny_nevek = [
        "manualis_jelszo_ellenorzes",
        "manualis_ellenorzes",
        "ellenoriz_jelszot",
        "check_password",
    ]
    for nev in fuggveny_nevek:
        fn = getattr(modul, nev, None)
        if callable(fn):
            try:
                nyers_eredmeny = fn(jelszo)
            except Exception:
                continue

            if isinstance(nyers_eredmeny, dict):
                szint = _normalizal_szint(
                    nyers_eredmeny.get("szint", nyers_eredmeny.get("cimke", alap["szint"]))
                )
                return {
                    "szint": szint,
                    "cimke": SZINT_NEVEK.get(szint, alap["cimke"]),
                    "pontszam": nyers_eredmeny.get("pontszam", alap["pontszam"]),
                    "tiltott": bool(nyers_eredmeny.get("tiltott", alap["tiltott"])),
                    "javaslatok": nyers_eredmeny.get("javaslatok", alap["javaslatok"]),
                    "jellemzok": nyers_eredmeny.get("jellemzok", alap["jellemzok"]),
                    "forras": f"manual_check.{nev}",
                }

            if isinstance(nyers_eredmeny, (int, str)):
                szint = _normalizal_szint(nyers_eredmeny)
                return {
                    **alap,
                    "szint": szint,
                    "cimke": SZINT_NEVEK.get(szint, "gyenge"),
                    "forras": f"manual_check.{nev}",
                }

    alap["forras"] = "alap_manualis"
    return alap


def teljes_jelszo_kiertekeles(jelszo: str) -> dict:
    """
    Egységes belépési pont a regisztrációs feltételekhez és az összehasonlító nézethez.
    Mindig a szigorúbb (gyengébb) eredményt veszi figyelembe, és ellenőrzi a tiltólistát.
    """
    manualis = kulso_manualis_ellenorzes(jelszo)
    ai = ai_jelszo_ellenorzes(jelszo)

    ai_szint = ai["szint"] if ai.get("elerheto") and ai.get("szint") is not None else manualis["szint"]
    szigorubb_szint = min(manualis["szint"], ai_szint)

    return {
        "tiltott": manualis["tiltott"],
        "manualis": manualis,
        "ai": ai,
        "szigorubb_szint": szigorubb_szint,
        "szigorubb_cimke": SZINT_NEVEK.get(szigorubb_szint, "gyenge"),
        "elfogadhato": (not manualis["tiltott"]) and (szigorubb_szint >= 1),
    }


def ellenorzes_naplozasa_ha_lehet(
    felhasznalo_id: int | None,
    ellenorzes_tipusa: str,
    manualis_eredmeny: str | None,
    ai_eredmeny: str | None,
) -> bool:
    """
    Elmenti az ellenőrzés eredményét az Ellenorzes SQLite táblába, ha a database.py
    és a Flask alkalmazás-kontextus már elérhető. A vizsgált jelszót sosem menti.
    """
    if not felhasznalo_id:
        return False

    try:
        from flask import current_app
        from database import Ellenorzes, db

        _ = current_app.name
    except Exception:
        return False

    try:
        uj_rekord = Ellenorzes(
            felhasznalo_id=felhasznalo_id,
            ellenorzes_tipusa=ellenorzes_tipusa,
            manualis_eredmeny=manualis_eredmeny,
            ai_eredmeny=ai_eredmeny,
        )
        db.session.add(uj_rekord)
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        return False


def tiltolista_es_tanitoadatok_csomag(minta_limit: int = 25) -> dict:
    """Összegyűjti a tiltólistás és tanítóadat-nézetekhez szükséges adatokat."""
    tiltolista = TiltolistaEllenorzo()
    tiltolista.betoltes()
    nyers_mintak = tiltolista_beolvasasa()

    return {
        "tiltolista_darab": tiltolista.darabszam,
        "tiltolista_mintak": nyers_mintak[:minta_limit],
        "statisztika": tanitoadatok_statisztika(),
        "tanitoadatok_mintak": tanitoadatok_jellemzo_mintak(limit=minta_limit),
    }


if __name__ == "__main__":
    eredmeny = teljes_jelszo_kiertekeles("TesztJelszo12")
    print("Integrált kiértékelés ('TesztJelszo12'):", eredmeny)
    print("SQLite tiltólista import próba:", importalas_sqlite_tablaba(tiltolista_beolvasasa()))
    csomag = tiltolista_es_tanitoadatok_csomag(5)
    print("Tiltólista darab:", csomag["tiltolista_darab"], "| Statisztika elérhető:", csomag["statisztika"]["elerheto"])