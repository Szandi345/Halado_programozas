from pathlib import Path
import joblib
import pandas as pd
from prepare_data import jelszo_jellemzok

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "password_model.joblib"

ALAP_KATEGORIA_NEVEK = {
    0: "gyenge",
    1: "kozepes",
    2: "eros",
}


class AiJelszoEllenorzo:
    def __init__(self, modell_utvonal: Path = MODEL_PATH) -> None:
        self.modell_utvonal = modell_utvonal
        self._csomag = None
        self._modell = None
        self._oszlopok = None
        self._kategoria_nevek = ALAP_KATEGORIA_NEVEK.copy()

    def betoltes(self) -> bool:
        """Betölti a mentett modellt, ha még nincs betöltve."""
        if self._modell is not None:
            return True

        if not self.modell_utvonal.exists():
            return False

        adat = joblib.load(self.modell_utvonal)
        if isinstance(adat, dict):
            self._csomag = adat
            self._modell = adat.get("modell")
            self._oszlopok = adat.get("jellemzo_oszlopok")
            if adat.get("kategoria_nevek"):
                self._kategoria_nevek = {
                    int(k): v for k, v in adat["kategoria_nevek"].items()
                }
        else:
            # Tartalék ág, ha valaki közvetlenül csak a modellt mentette el
            self._modell = adat

        if self._oszlopok is None:
            self._oszlopok = [
                "hossz",
                "kisbetuk",
                "nagybetuk",
                "szamok",
                "specialis",
                "kulonbozo",
                "ismetlodes",
                "szekvencia",
            ]

        return self._modell is not None

    def ellenoriz(self, jelszo: str) -> dict:
        """Kiértékeli a jelszót a Random Forest modell segítségével."""
        if not isinstance(jelszo, str):
            jelszo = "" if jelszo is None else str(jelszo)

        if not self.betoltes():
            return {
                "elerheto": False,
                "hiba": "A betanított AI-modell nem található. Futtasd előbb a train_model.py fájlt.",
                "szint": None,
                "cimke": "ismeretlen",
                "valoszinusegek": {},
                "jellemzok": jelszo_jellemzok(jelszo),
            }

        jellemzok = jelszo_jellemzok(jelszo)
        bemenet_df = pd.DataFrame([[jellemzok[col] for col in self._oszlopok]], columns=self._oszlopok)

        predikcio = int(self._modell.predict(bemenet_df)[0])
        cimke = self._kategoria_nevek.get(predikcio, ALAP_KATEGORIA_NEVEK.get(predikcio, "ismeretlen"))

        valoszinusegek = {}
        if hasattr(self._modell, "predict_proba"):
            proba = self._modell.predict_proba(bemenet_df)[0]
            for osztaly, val in zip(self._modell.classes_, proba):
                osztaly_int = int(osztaly)
                nev = self._kategoria_nevek.get(osztaly_int, str(osztaly_int))
                valoszinusegek[nev] = round(float(val) * 100, 1)

        return {
            "elerheto": True,
            "hiba": None,
            "szint": predikcio,
            "cimke": cimke,
            "valoszinusegek": valoszinusegek,
            "jellemzok": jellemzok,
        }


_alap_ellenorzo = AiJelszoEllenorzo()


def ai_jelszo_ellenorzes(jelszo: str) -> dict:
    """Egyszerű modulszintű függvény a későbbi Flask-útvonalakhoz és összehasonlításhoz."""
    return _alap_ellenorzo.ellenoriz(jelszo)


if __name__ == "__main__":
    teszt_jelszavak = ["123456", "TesztJelszo12", "R7#mP2!vQ9$xL4"]
    for j in teszt_jelszavak:
        eredmeny = ai_jelszo_ellenorzes(j)
        print(f"{j!r} -> {eredmeny['cimke']} (szint: {eredmeny['szint']}), %: {eredmeny['valoszinusegek']}")