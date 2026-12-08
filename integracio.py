from manual_check import manualis_ellenorzes
from prepare_data import jelszo_jellemzok
from import_passwords import (
    TiltolistaEllenorzo,
    tiltolista_beolvasasa,
    tiltott_jelszo_e
)
SZINT_SORREND = {
    "gyenge": 0,
    "kozepes": 1,
    "eros": 2
}
SZINT_NEVEK = {
    0: "gyenge",
    1: "kozepes",
    2: "eros"
}

# Egységes manuális ellenőrzés
def kulso_manualis_ellenorzes(jelszo: str) -> dict:
    eredmeny = manualis_ellenorzes(jelszo)

    eredmeny["jellemzok"] = jelszo_jellemzok(jelszo)
    eredmeny["forras"] = "manual_check"

    return eredmeny

# AI-ellenőrzés biztonságos meghívása
def biztonsagos_ai_ellenorzes(jelszo: str) -> dict:
    try:
        from ai_check import ai_jelszo_ellenorzes

        eredmeny = ai_jelszo_ellenorzes(jelszo)

        if (
            eredmeny.get("elerheto")
            and eredmeny.get("szint") not in SZINT_NEVEK
        ):
            raise ValueError("Érvénytelen AI-eredmény!")

        return eredmeny
    except Exception:
        return {
            "elerheto": False,
            "hiba": "Az AI-modell nem használható!",
            "szint": None,
            "cimke": "ismeretlen",
            "valoszinusegek": {}
        }

# Integrált jelszóellenőrzés
def teljes_jelszo_kiertekeles(
    jelszo: str,
    manualis: bool = True,
    ai: bool = True
) -> dict:
    tiltott = tiltott_jelszo_e(jelszo)

    manualis_eredmeny = None
    ai_eredmeny = None

    szintek = []
    hiba = None

    if not manualis and not ai:
        hiba = "Válassz legalább egy ellenőrzési módszert!"

    # Manuális ellenőrzés
    if manualis:
        manualis_eredmeny = kulso_manualis_ellenorzes(jelszo)
        szintek.append(manualis_eredmeny["szint"])

    # AI-ellenőrzés
    if ai:
        ai_eredmeny = biztonsagos_ai_ellenorzes(jelszo)

        if ai_eredmeny.get("elerheto"):
            szintek.append(ai_eredmeny["szint"])
        else:
            hiba = "Az AI-modell nem érhető el!"

    # A szigorúbb eredmény meghatározása
    if tiltott:
        szigorubb_szint = 0
    elif hiba or not szintek:
        szigorubb_szint = None
    else:
        szigorubb_szint = min(szintek)

    elfogadhato = (
        hiba is None
        and not tiltott
        and szigorubb_szint is not None
        and szigorubb_szint >= 1
    )
    return {
        "tiltott": tiltott,
        "manualis": manualis_eredmeny,
        "ai": ai_eredmeny,
        "szigorubb_szint": szigorubb_szint,
        "szigorubb_cimke": SZINT_NEVEK.get(
            szigorubb_szint,
            "ismeretlen"
        ),
        "elfogadhato": elfogadhato,
        "hiba": hiba
    }

# Ellenőrzési eredmény naplózása
def ellenorzes_naplozasa_ha_lehet(
    felhasznalo_id: int | None,
    ellenorzes_tipusa: str,
    manualis_eredmeny: str | None,
    ai_eredmeny: str | None
) -> bool:

    if not felhasznalo_id:
        return False

    try:
        from flask import has_app_context
        from database import Ellenorzes, db
    except ImportError:
        return False

    if not has_app_context():
        return False

    try:
        uj_rekord = Ellenorzes(
            felhasznalo_id=felhasznalo_id,
            ellenorzes_tipusa=ellenorzes_tipusa,
            manualis_eredmeny=manualis_eredmeny,
            ai_eredmeny=ai_eredmeny
        )

        db.session.add(uj_rekord)
        db.session.commit()
        return True
    except Exception:
        db.session.rollback()
        return False

# Adatbázisok oldalához szükséges adatok
def tiltolista_es_tanitoadatok_csomag(
    minta_limit: int = 25
) -> dict:

    from analytics import (
        tanitoadatok_jellemzo_mintak,
        tanitoadatok_statisztika
    )

    tiltolista = TiltolistaEllenorzo()
    tiltolista.betoltes()

    nyers_mintak = tiltolista_beolvasasa()

    return {
        "tiltolista_darab": tiltolista.darabszam,
        "tiltolista_mintak": nyers_mintak[:minta_limit],
        "statisztika": tanitoadatok_statisztika(),
        "tanitoadatok_mintak": tanitoadatok_jellemzo_mintak(
            limit=minta_limit
        )
    }