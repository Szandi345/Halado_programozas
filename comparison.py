from integracio import (
    SZINT_NEVEK,
    SZINT_SORREND,
    kulso_manualis_ellenorzes,
    teljes_jelszo_kiertekeles
)

# Manuális ellenőrzés
def alap_manualis_ellenorzes(jelszo: str) -> dict:
    return kulso_manualis_ellenorzes(jelszo)

# Manuális és AI-ellenőrzés összehasonlítása
def jelszo_osszehasonlitas(jelszo: str) -> dict:

    eredmeny = teljes_jelszo_kiertekeles(
        jelszo,
        manualis=True,
        ai=True
    )

    eredmeny["megfelel_kozpepes_feltetelnek"] = (
        eredmeny["elfogadhato"]
    )

    return eredmeny