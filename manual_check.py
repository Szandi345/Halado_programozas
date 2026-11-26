import re

def manualis_ellenorzes(jelszo):
    pontszam = 0
    javaslatok = []

    # Jelszó hosszúságának ellenőrzése
    hossz = len(jelszo)
    if hossz >= 8:
        pontszam += 1
    if hossz >= 10:
        pontszam += 1
    if hossz >= 12:
        pontszam += 1
    else:
        javaslatok.append(
            "Használj legalább 12 karaktert!"
        )

    # Kisbetű ellenőrzése
    if any(karakter.islower() for karakter in jelszo):
        pontszam += 1
    else:
        javaslatok.append("Használj kisbetűket!")

    # Nagybetű ellenőrzése
    if any(karakter.isupper() for karakter in jelszo):
        pontszam += 1
    else:
        javaslatok.append("Használj nagybetűket!")

    # Szám ellenőrzése
    if any(karakter.isdigit() for karakter in jelszo):
        pontszam += 1
    else:
        javaslatok.append("Használj számokat!")

    # Speciális karakter ellenőrzése
    if any(
        not karakter.isalnum() and not karakter.isspace()
        for karakter in jelszo
    ):
        pontszam += 1
    else:
        javaslatok.append("Használj speciális karaktereket!")

    # Ismétlődő karakterek ellenőrzése
    if re.search(r"(.)\1{3,}", jelszo):
        pontszam -= 2
        javaslatok.append(
            "Kerüld az ismétlődő karaktereket!"
        )

    # Könnyen kitalálható karaktersorozatok
    gyakori_mintak = ["1234","4321","abcd","qwerty","asdf","password","jelszo","jelszó"
    ]

    if any(minta in jelszo.lower()for minta in gyakori_mintak):
        pontszam -= 2
        javaslatok.append(
            "Kerüld a könnyen kitalálható karaktersorozatokat!"
        )

    # Pontszám korlátozása
    pontszam = max(0, min(pontszam, 7))

    # Jelszó kategorizálása
    if hossz < 8:
        erosseg = "Gyenge"
    elif pontszam <= 3:
        erosseg = "Gyenge"
    elif pontszam <= 5:
         erosseg = "Közepes"
    else:
        erosseg = "Erős"

    # Százalékos érték kiszámítása
    szazalek = round(pontszam / 7 * 100)

    # Eredmény visszaadása
    return {
        "pontszam": pontszam,
        "max_pontszam": 7,
        "erosseg": erosseg,
        "szazalek": szazalek,
        "javaslatok": javaslatok
    }