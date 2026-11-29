import secrets
import string
from manual_check import manualis_ellenorzes

def jelszo_generalas(hossz=20):

    if not isinstance(hossz, int) or not 15 <= hossz <= 128:
        raise ValueError("A jelszó hossza 15 és 128 között lehet!")

    kisbetuk = string.ascii_lowercase
    nagybetuk = string.ascii_uppercase
    szamok = string.digits
    specialis = "!@#$%&*+-_?"
    karakterek = kisbetuk + nagybetuk + szamok + specialis
    for _ in range(100):

        # Minden karaktertípusból legalább egy
        jelszo = [
            secrets.choice(kisbetuk),
            secrets.choice(nagybetuk),
            secrets.choice(szamok),
            secrets.choice(specialis)
        ]

        # A fennmaradó karakterek generálása
        for _ in range(hossz - 4):
            jelszo.append(secrets.choice(karakterek))

        # Karakterek véletlenszerű összekeverése
        secrets.SystemRandom().shuffle(jelszo)

        # Lista átalakítása szöveggé
        jelszo = "".join(jelszo)

        # Jelszóerősség ellenőrzése
        eredmeny = manualis_ellenorzes(jelszo)
        if eredmeny["erosseg"] == "Erős":
            return jelszo

    raise RuntimeError("Nem sikerült erős jelszót generálni!")