
import re
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


def jelszo_jellemzok(jelszo):

    hossz = len(jelszo)

    kisbetuk = sum(c.islower() for c in jelszo)
    nagybetuk = sum(c.isupper() for c in jelszo)
    szamok = sum(c.isdigit() for c in jelszo)

    specialis = sum(
        not c.isalnum() for c in jelszo
    )

    kulonbozo = len(set(jelszo))
    ismetlodes = hossz - kulonbozo

    szekvencia = int(
        bool(
            re.search(
                r"1234|abcd|qwerty",
                jelszo.lower()
            )
        )
    )

    return {
        "hossz": hossz,
        "kisbetuk": kisbetuk,
        "nagybetuk": nagybetuk,
        "szamok": szamok,
        "specialis": specialis,
        "kulonbozo": kulonbozo,
        "ismetlodes": ismetlodes,
        "szekvencia": szekvencia
    }


def tanitoadatok_feldolgozasa():

    fajl = DATA_DIR / "tanitoadatok.csv"

    if not fajl.exists():
        print("HIBA: Nem található a tanitoadatok.csv!")
        return

    df = pd.read_csv(fajl)

    if not {"jelszo", "kategoria"}.issubset(df.columns):
        print("HIBA: Hibás CSV oszlopok!")
        return

    eredmenyek = []

    for _, sor in df.iterrows():

        jelszo = str(sor["jelszo"])
        kategoria = int(sor["kategoria"])

        jellemzok = jelszo_jellemzok(jelszo)
        jellemzok["kategoria"] = kategoria

        eredmenyek.append(jellemzok)

    feldolgozott = pd.DataFrame(eredmenyek)

    kimenet = DATA_DIR / "feldolgozott_adatok.csv"

    feldolgozott.to_csv(
        kimenet,
        index=False
    )

    print("Tanítóadatok feldolgozva!")
    print("Adatok száma:", len(feldolgozott))
    print("\nKategóriák megoszlása:")
    print(feldolgozott["kategoria"].value_counts().sort_index())
    print("\nMentési hely:", kimenet)


if __name__ == "__main__":
    tanitoadatok_feldolgozasa()
