import secrets
import string
from integracio import teljes_jelszo_kiertekeles

def jelszo_generalas(hossz=20, manualis=True, ai=False):

    if type(hossz) is not int or not 15 <= hossz <= 128:
        raise ValueError(
            "A jelszó hossza 15 és 128 között lehet!"
        )
    if not manualis and not ai:
        raise ValueError(
            "Válassz legalább egy ellenőrzési módszert!"
        )

    kisbetuk = string.ascii_lowercase
    nagybetuk = string.ascii_uppercase
    szamok = string.digits
    specialis = "!@#$%&*+-_?"
    karakterek = (kisbetuk + nagybetuk + szamok + specialis)

    for _ in range(100):

        # Minden karaktertípusból legalább egy
        jelszo = [
            secrets.choice(kisbetuk),
            secrets.choice(nagybetuk),
            secrets.choice(szamok),
            secrets.choice(specialis)
        ]

        # Fennmaradó karakterek generálása
        for _ in range(hossz - 4):
            jelszo.append(secrets.choice(karakterek))

        # Véletlenszerű összekeverés
        secrets.SystemRandom().shuffle(jelszo)
        jelszo = "".join(jelszo)

        # Kiválasztott módszerek szerinti ellenőrzés
        eredmeny = teljes_jelszo_kiertekeles(
            jelszo,
            manualis=manualis,
            ai=ai
        )
        if eredmeny["hiba"]:
            raise RuntimeError(eredmeny["hiba"])

        # Csak erős, nem tiltott jelszó fogadható el
        if (
            not eredmeny["tiltott"]
            and eredmeny["szigorubb_szint"] == 2
        ):
            return jelszo

    raise RuntimeError(
        "Nem sikerült a kiválasztott módszerek "
        "szerint erős jelszót generálni!"
    )