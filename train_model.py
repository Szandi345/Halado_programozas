from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "feldolgozott_adatok.csv"
MODELS_DIR = BASE_DIR / "models"
MODEL_PATH = MODELS_DIR / "password_model.joblib"

JELLEMZO_OSZLOPOK = [
    "hossz",
    "kisbetuk",
    "nagybetuk",
    "szamok",
    "specialis",
    "kulonbozo",
    "ismetlodes",
    "szekvencia",
]


def modell_tanitasa() -> None:
    if not DATA_PATH.exists():
        print(f"HIBA: Nem található a {DATA_PATH} fájl! Előbb futtasd a prepare_data.py-t.")
        return

    df = pd.read_csv(DATA_PATH)

    szukseges_oszlopok = set(JELLEMZO_OSZLOPOK + ["kategoria"])
    if not szukseges_oszlopok.issubset(df.columns):
        print("HIBA: Hiányoznak a szükséges oszlopok a feldolgozott_adatok.csv fájlból!")
        print("Meglévő oszlopok:", list(df.columns))
        return

    df = df.dropna(subset=JELLEMZO_OSZLOPOK + ["kategoria"]).copy()
    X = df[JELLEMZO_OSZLOPOK]
    y = df["kategoria"].astype(int)

    # Kis mintaszám mellett (pl. 24 sor) a teszthalmazt óvatosan választjuk meg
    teszt_meret = 0.25 if len(df) >= 16 else 0.2
    stratifikalas = y if y.value_counts().min() >= 2 else None

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=teszt_meret,
        random_state=42,
        stratify=stratifikalas,
    )

    modell = RandomForestClassifier(
        n_estimators=150,
        random_state=42,
        class_weight="balanced",
    )
    modell.fit(X_train, y_train)

    y_pred = modell.predict(X_test)
    pontossag = accuracy_score(y_test, y_pred)

    print("Random Forest modell sikeresen betanítva!")
    print(f"Minták száma: {len(df)} (tanító: {len(X_train)}, teszt: {len(X_test)})")
    print(f"Teszt pontosság (accuracy): {pontossag:.2%}")
    print("\nKonfúziós mátrix (sorok: valós, oszlopok: predikált):")
    print(confusion_matrix(y_test, y_pred))
    print("\nRészletes osztályozási jelentés:")
    print(classification_report(y_test, y_pred, zero_division=0))

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    csomag = {
        "modell": modell,
        "jellemzo_oszlopok": JELLEMZO_OSZLOPOK,
        "kategoria_nevek": {
            0: "gyenge",
            1: "kozepes",
            2: "eros",
        },
    }
    joblib.dump(csomag, MODEL_PATH)
    print(f"\nModell elmentve ide: {MODEL_PATH}")


if __name__ == "__main__":
    modell_tanitasa()