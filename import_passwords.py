import hashlib
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
GYAKORI_FAJL = DATA_DIR / "gyakori_jelszavak.txt"
INSTANCE_DB = BASE_DIR / "instance" / "database.db"

ALAP_JELSZAVAK = [
    "123456",
    "123456789",
    "12345678",
    "12345",
    "1234",
    "111111",
    "000000",
    "password",
    "Password1",
    "password123",
    "qwerty",
    "qwerty123",
    "abc123",
    "admin",
    "admin123",
    "letmein",
    "welcome",
    "monkey",
    "dragon",
    "master",
    "sunshine",
    "princess",
    "football",
    "iloveyou",
    "alma",
    "alma123",
    "jelszo",
    "jelszo123",
    "titok",
]


def jelszo_hash_keszites(jelszo: str) -> str:
    """Egységes SHA-256 hash a tiltólistás kereséshez és tároláshoz."""
    normalizalt = jelszo.strip().lower()
    return hashlib.sha256(normalizalt.encode("utf-8")).hexdigest()


def alap_tiltolista_fajl_letrehozasa(fajl_utvonal: Path = GYAKORI_FAJL) -> Path:
    """Létrehozza a gyakori_jelszavak.txt fájlt, ha még nem létezik."""
    fajl_utvonal.parent.mkdir(parents=True, exist_ok=True)
    if not fajl_utvonal.exists():
        fajl_utvonal.write_text("\n".join(ALAP_JELSZAVAK) + "\n", encoding="utf-8")
    return fajl_utvonal


def tiltolista_beolvasasa(fajl_utvonal: Path = GYAKORI_FAJL) -> list[str]:
    """Beolvassa a nem üres, nem komment sorokat a tiltólista fájlból."""
    alap_tiltolista_fajl_letrehozasa(fajl_utvonal)
    sorok = []
    for sor in fajl_utvonal.read_text(encoding="utf-8").splitlines():
        tisztitott = sor.strip()
        if not tisztitott or tisztitott.startswith("#"):
            continue
        sorok.append(tisztitott)
    # Duplikátumok kiszűrése sorrendtartással
    return list(dict.fromkeys(sorok))


def importalas_sqlite_tablaba(
    jelszavak: list[str],
    db_utvonal: Path = INSTANCE_DB,
    forras: str = "gyakori_jelszavak.txt",
    kategoria: str = "gyakori",
) -> dict:
    """Beimportálja a jelszavak hash-ét a tiltott_jelszavak SQLite táblába, ha létezik."""
    if not db_utvonal.exists():
        return {"sikeres": False, "ok": "Nincs még instance/database.db", "uj_db": 0}

    conn = sqlite3.connect(db_utvonal)
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='tiltott_jelszavak'"
        )
        if cur.fetchone() is None:
            return {
                "sikeres": False,
                "ok": "A tiltott_jelszavak tábla még nem létezik a database.db-ben",
                "uj_db": 0,
            }

        uj_db = 0
        for jelszo in jelszavak:
            h = jelszo_hash_keszites(jelszo)
            cur.execute(
                """
                INSERT OR IGNORE INTO tiltott_jelszavak (jelszo_hash, forras, kategoria)
                VALUES (?, ?, ?)
                """,
                (h, forras, kategoria),
            )
            if cur.rowcount > 0:
                uj_db += 1

        conn.commit()
        return {"sikeres": True, "ok": "OK", "uj_db": uj_db}
    finally:
        conn.close()


class TiltolistaEllenorzo:
    def __init__(self, fajl_utvonal: Path = GYAKORI_FAJL, db_utvonal: Path = INSTANCE_DB) -> None:
        self.fajl_utvonal = fajl_utvonal
        self.db_utvonal = db_utvonal
        self._hash_halmaz: set[str] | None = None
        self._darabszam: int = 0

    def betoltes(self) -> None:
        jelszavak = tiltolista_beolvasasa(self.fajl_utvonal)
        self._hash_halmaz = {jelszo_hash_keszites(j) for j in jelszavak}
        self._darabszam = len(self._hash_halmaz)

        # Ha van SQLite tiltott_jelszavak tábla, onnan is beolvassuk a hash-eket
        if self.db_utvonal.exists():
            conn = sqlite3.connect(self.db_utvonal)
            try:
                cur = conn.cursor()
                cur.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='tiltott_jelszavak'"
                )
                if cur.fetchone() is not None:
                    cur.execute("SELECT jelszo_hash FROM tiltott_jelszavak")
                    db_hashek = {row[0] for row in cur.fetchall() if row[0]}
                    self._hash_halmaz.update(db_hashek)
                    self._darabszam = len(self._hash_halmaz)
            finally:
                conn.close()

    def tiltott_e(self, jelszo: str) -> bool:
        if not isinstance(jelszo, str) or not jelszo.strip():
            return False
        if self._hash_halmaz is None:
            self.betoltes()
        return jelszo_hash_keszites(jelszo) in self._hash_halmaz

    @property
    def darabszam(self) -> int:
        if self._hash_halmaz is None:
            self.betoltes()
        return self._darabszam


_alap_tiltolista = TiltolistaEllenorzo()


def tiltott_jelszo_e(jelszo: str) -> bool:
    return _alap_tiltolista.tiltott_e(jelszo)


if __name__ == "__main__":
    jelszavak = tiltolista_beolvasasa()
    print(f"Betöltött tiltólistás minták száma: {len(jelszavak)}")

    db_eredmeny = importalas_sqlite_tablaba(jelszavak)
    print("SQLite import eredmény:", db_eredmeny)

    for teszt in ["123456", "Admin123", "R7#mP2!vQ9$xL4"]:
        print(f"{teszt!r} tiltott? -> {tiltott_jelszo_e(teszt)}")