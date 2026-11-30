from pathlib import Path
import pandas as pd
from import_passwords import TiltolistaEllenorzo

BASE_DIR = Path(__file__).resolve().parent
FELDOLGOZOTT_CSV = BASE_DIR / "data" / "feldolgozott_adatok.csv"
NYERS_CSV = BASE_DIR / "data" / "tanitoadatok.csv"

KATEGORIA_CIMKEK = {
    0: "Gyenge",
    1: "Közepes",
    2: "Erős",
}


def tanitoadatok_statisztika() -> dict:
    """Összesíti a feldolgozott tanítóadatok statisztikáit és kategóriánkénti bontását."""
    if not FELDOLGOZOTT_CSV.exists():
        return {
            "elerheto": False,
            "hiba": "Nem található a data/feldolgozott_adatok.csv fájl.",
            "osszes_minta": 0,
            "kategoria_darab": {},
            "atlag_hossz_kategoriankent": {},
            "jellemzo_atlagok": {},
        }

    df = pd.read_csv(FELDOLGOZOTT_CSV)
    if df.empty or "kategoria" not in df.columns:
        return {
            "elerheto": False,
            "hiba": "A feldolgozott_adatok.csv üres vagy hiányzik belőle a 'kategoria' oszlop.",
            "osszes_minta": 0,
            "kategoria_darab": {},
            "atlag_hossz_kategoriankent": {},
            "jellemzo_atlagok": {},
        }

    darab_sorozat = df["kategoria"].value_counts().sort_index()
    kategoria_darab = {
        KATEGORIA_CIMKEK.get(int(kat), str(kat)): int(db)
        for kat, db in darab_sorozat.items()
    }

    atlag_hossz = {}
    if "hossz" in df.columns:
        hossz_sorozat = df.groupby("kategoria")["hossz"].mean().round(1)
        atlag_hossz = {
            KATEGORIA_CIMKEK.get(int(kat), str(kat)): float(val)
            for kat, val in hossz_sorozat.items()
        }

    szam_oszlopok = [
        col for col in ["hossz", "kisbetuk", "nagybetuk", "szamok", "specialis", "kulonbozo", "ismetlodes"]
        if col in df.columns
    ]
    jellemzo_atlagok = {
        col: round(float(df[col].mean()), 2) for col in szam_oszlopok
    }

    tiltolista = TiltolistaEllenorzo()

    return {
        "elerheto": True,
        "hiba": None,
        "osszes_minta": int(len(df)),
        "tiltolista_darab": tiltolista.darabszam,
        "kategoria_darab": kategoria_darab,
        "atlag_hossz_kategoriankent": atlag_hossz,
        "jellemzo_atlagok": jellemzo_atlagok,
    }


def tanitoadatok_jellemzo_mintak(limit: int = 20) -> list[dict]:
    """Visszaadja a jellemző-alapú tanítósorokat (nyers jelszavak nélkül)."""
    if not FELDOLGOZOTT_CSV.exists():
        return []
    df = pd.read_csv(FELDOLGOZOTT_CSV).head(limit)
    return df.to_dict(orient="records")


if __name__ == "__main__":
    stat = tanitoadatok_statisztika()
    print("Tanítóadat statisztika:", stat)
    print("Első 3 jellemzősor:", tanitoadatok_jellemzo_mintak(3))