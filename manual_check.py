import re
from import_passwords import tiltott_jelszo_e

def manualis_ellenorzes(jelszo):
    pontszam = 0
    javaslatok = []
    hossz = len(jelszo)

    # Jelszó hosszúsága
    if hossz >= 8:
        pontszam += 1
    if hossz >= 10:
        pontszam += 1
    if hossz >= 12:
        pontszam += 1
    else:
        javaslatok.append("Használj legalább 12 karaktert!")

    # Karaktertípusok
    if any(c.islower() for c in jelszo):
        pontszam += 1
    else:
        javaslatok.append("Használj kisbetűket!")

    if any(c.isupper() for c in jelszo):
        pontszam += 1
    else:
        javaslatok.append("Használj nagybetűket!")

    if any(c.isdigit() for c in jelszo):
        pontszam += 1
    else:
        javaslatok.append("Használj számokat!")

    if any(not c.isalnum() and not c.isspace() for c in jelszo):
        pontszam += 1
    else:
        javaslatok.append("Használj speciális karaktereket!")

    # Ismétlődő karakterek
    if re.search(r"(.)\1{3,}", jelszo):
        pontszam -= 2
        javaslatok.append(
            "Kerüld az ismétlődő karaktereket!"
        )

    # Gyakori minták
    gyakori_mintak = [
        "1234", "4321", "abcd", "qwerty",
        "asdf", "password", "jelszo", "jelszó"
    ]

    if any(minta in jelszo.lower() for minta in gyakori_mintak):
        pontszam -= 2
        javaslatok.append(
            "Kerüld a könnyen kitalálható karaktersorozatokat!"
        )

    # Tiltólista ellenőrzése
    tiltott = tiltott_jelszo_e(jelszo)

    if tiltott:
        pontszam = 0
        javaslatok.insert(
            0,
            "A megadott jelszó szerepel a tiltólistán!"
        )

    pontszam = max(0, min(pontszam, 7))

    # Kategorizálás
    if tiltott or hossz < 8 or pontszam <= 3:
        erosseg = "Gyenge"
        cimke = "gyenge"
        szint = 0

    elif pontszam <= 5 or hossz < 12:
        erosseg = "Közepes"
        cimke = "kozepes"
        szint = 1

    else:
        erosseg = "Erős"
        cimke = "eros"
        szint = 2

    return {
        "pontszam": pontszam,
        "max_pontszam": 7,
        "erosseg": erosseg,
        "cimke": cimke,
        "szint": szint,
        "tiltott": tiltott,
        "szazalek": round(pontszam / 7 * 100),
        "javaslatok": javaslatok
    }