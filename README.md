# AI Password Security

**Készítették:** Sztroka Alexandra (`G34R4F`) – Csík Miklós (`BBOT0G`)  
**GitHub:** https://github.com/Szandi345/Halado_programozas

---

## 1. A projekt célja

A projekt célja egy olyan webalkalmazás létrehozása, amely támogatja a biztonságos jelszóhasználatot, valamint lehetőséget biztosít a hagyományos, szabályalapú és a mesterséges intelligencián alapuló jelszóellenőrzési módszerek összehasonlítására.

Az alkalmazás képes a jelszavak erősségének meghatározására, a gyakran használt jelszavak felismerésére, erős jelszavak generálására és az ellenőrzési eredmények statisztikai feldolgozására.

## 2. Felhasznált technológiák

| Technológia | Felhasználási terület |
| :--- | :--- |
| Python, Flask | Szerveroldali működés |
| HTML, CSS, JavaScript | Felhasználói felület |
| SQLite, SQLAlchemy | Adatbázis-kezelés |
| Flask-Login, Flask-WTF | Hitelesítés és űrlapkezelés |
| Scikit-learn | Gépi tanulás |
| Pandas, Joblib | Adatfeldolgozás és modellbetöltés |
| Werkzeug, Secrets | Jelszavak hash-elése és generálása |

## 3. A rendszer felépítése

Az alkalmazás kliens-szerver architektúrát követ. A szerveroldali funkciók különálló Python-modulokban kerültek megvalósításra, elősegítve a rendszer karbantarthatóságát és bővíthetőségét.

**A fontosabb modulok:**
- `app.py`: az alkalmazás inicializálása.
- `auth.py`: felhasználói fiókok kezelése.
- `database.py`: adatbázismodellek.
- `manual_check.py`: szabályalapú jelszóellenőrzés.
- `ai_check.py`: AI-alapú jelszóellenőrzés.
- `integracio.py`: ellenőrzési módszerek összehangolása.
- `comparison.py`: eredmények összehasonlítása.
- `password_generator.py`: jelszavak generálása.
- `import_passwords.py`: tiltólistás jelszavak kezelése.
- `analytics.py`: tanítóadatok statisztikai feldolgozása.

A `templates` könyvtár a HTML-sablonokat, a `static` könyvtár pedig a CSS- és JavaScript-fájlokat tartalmazza. A kliens és a szerver közötti kommunikáció részben JSON-alapú API-végpontokon keresztül történik.

## 4. Az alkalmazás funkciói

- **Regisztráció és bejelentkezés:** A felhasználók saját fiókot hozhatnak létre. A regisztráció során kiválasztható a jelszóellenőrzés módja, a rendszer pedig kizárja a nem megfelelő erősségű és tiltólistás jelszavakat.
- **Manuális jelszóellenőrzés:** Előre meghatározott szabályok alapján vizsgálja a jelszó hosszát, karaktertípusait és változatosságát. Az eredmény gyenge, közepes vagy erős minősítés, amelyhez javítási javaslatok is tartozhatnak.
- **AI-alapú jelszóellenőrzés:** Egy előzetesen betanított Random Forest modell segítségével értékeli a jelszavakból kinyert jellemzőket. Megjeleníti a becsült erősségi kategóriát és az egyes kategóriákhoz tartozó valószínűségeket.
- **Jelszógenerátor:** A felhasználó által meghatározott hosszúságú jelszavakat állít elő a Python `secrets` moduljának segítségével. A generált jelszó erősségét a kiválasztott ellenőrzési módszerekkel vizsgálja.
- **Összehasonlítás:** Egymás mellett jeleníti meg a manuális és az AI-alapú ellenőrzés eredményeit. Eltérés esetén a szigorúbb minősítést veszi figyelembe.
- **Adatbázisok:** Bemutatja a tiltólistás jelszavakhoz és az AI-modell tanítóadataihoz kapcsolódó összesített információkat.
- **Statisztikák és profilkezelés:** Lehetővé teszi a korábbi ellenőrzések eredményeinek megtekintését, az ellenőrzési módszerek egyezési arányának vizsgálatát és a felhasználói fiók kezelését.

## 5. Adatbázis-kezelés és biztonság

Az alkalmazás SQLite adatbázist használ, amelyben a felhasználói fiókok és az ellenőrzési eredmények külön táblákban kerülnek tárolásra. A felhasználói jelszavak `scrypt` alapú hash formájában kerülnek mentésre. A tiltólistás ellenőrzés `SHA-256` hash-értékek segítségével történik.

Az ellenőrzési statisztikák kizárólag az ellenőrzés típusát, eredményét, időpontját és a felhasználói azonosítót tartalmazzák, a vizsgált jelszavakat nem. A rendszer szerveroldali bemeneti validációt és felhasználói hitelesítést alkalmaz.

## 6. Telepítés és futtatás

A projekt könyvtárában a következő parancsok végrehajtása szükséges Windows PowerShell használatával:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

A szükséges környezeti változók és modellállományok biztosítása után az alkalmazás indítása:

```powershell
python app.py
```

A webalkalmazás a `http://127.0.0.1:5000` címen érhető el.

## 7. Tesztelés és összegzés

A fejlesztés során funkcionális tesztelés történt, amely kiterjedt a regisztrációra, a bejelentkezésre, a jelszóellenőrzési módszerekre, a jelszógenerálásra, az adatbázis-kezelésre és a statisztikai funkciókra. A feltárt működési hibák javításra kerültek, a végső funkcionális tesztelés sikeresen lezárult.

Az elkészült alkalmazás teljesíti a projekt fő célkitűzéseit, és szemlélteti a hagyományos algoritmusok, valamint a gépi tanulás együttes alkalmazásának lehetőségeit a jelszóbiztonság területén.
