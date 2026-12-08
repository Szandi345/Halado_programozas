from flask import (
    Blueprint,
    render_template,
    request,
    jsonify
)
from flask_login import login_required, current_user
from auth import KijelentkezesiUrlap
from comparison import jelszo_osszehasonlitas
from integracio import ellenorzes_naplozasa_ha_lehet

comparison_routes = Blueprint(
    "comparison_routes",
    __name__
)

@comparison_routes.after_request
def cache_tiltasa(valasz):
    valasz.headers["Cache-Control"] = "no-store"
    return valasz

# Összehasonlító oldal
@comparison_routes.route("/comparison")
@login_required
def comparison_page():
    form = KijelentkezesiUrlap()
    return render_template(
        "comparison.html",
        form=form
    )

# Összehasonlítás API
@comparison_routes.route(
    "/api/comparison",
    methods=["POST"]
)
def comparison_api():
    if not current_user.is_authenticated:
        return jsonify({
            "error": "Bejelentkezés szükséges!"
        }), 401
    adatok = request.get_json(silent=True)

    if not isinstance(adatok, dict):
        return jsonify({
            "error": "Érvénytelen kérés!"
        }), 400

    jelszo = adatok.get("jelszo", "")
    if not isinstance(jelszo, str):
        return jsonify({
            "error": "Érvénytelen jelszó!"
        }), 400
    if not 1 <= len(jelszo) <= 128:
        return jsonify({
            "error": "Érvénytelen jelszóhossz!"
        }), 400
    try:
        eredmeny = jelszo_osszehasonlitas(jelszo)
    except Exception:
        return jsonify({
            "error": "Az összehasonlítás nem sikerült!"
        }), 500
    manualis = eredmeny["manualis"]
    ai = eredmeny["ai"]

    # Csak az értékelési kategóriákat naplózzuk
    ellenorzes_naplozasa_ha_lehet(
        felhasznalo_id=current_user.id,
        ellenorzes_tipusa="osszehasonlitas",
        manualis_eredmeny=manualis["cimke"],
        ai_eredmeny=(
            ai["cimke"]
            if ai and ai.get("elerheto")
            else None
        )
    )

    return jsonify(eredmeny)