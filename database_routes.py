from flask import Blueprint, render_template
from flask_login import login_required
from auth import KijelentkezesiUrlap
from analytics import tanitoadatok_statisztika
from import_passwords import TiltolistaEllenorzo

database_routes = Blueprint(
    "database_routes",
    __name__
)

@database_routes.route("/databases")
@login_required
def databases_page():
    form = KijelentkezesiUrlap()

    # Tiltólista adatainak lekérése
    try:
        tiltolista = TiltolistaEllenorzo()
        tiltolista_adatok = {
            "elerheto": True,
            "darabszam": tiltolista.darabszam,
            "hiba": None
        }
    except Exception:
        tiltolista_adatok = {
            "elerheto": False,
            "darabszam": None,
            "hiba": "A tiltólista nem tölthető be!"
        }

    # AI tanítóadatok statisztikái
    try:
        statisztika = tanitoadatok_statisztika()
    except Exception:
        statisztika = {
            "elerheto": False,
            "hiba": "A tanítóadatok nem dolgozhatók fel!"
        }
    return render_template(
        "databases.html",
        form=form,
        tiltolista=tiltolista_adatok,
        statisztika=statisztika
    )