from flask import Blueprint, request, jsonify
from manual_check import manualis_ellenorzes
from password_generator import jelszo_generalas
password_routes = Blueprint("password_routes", __name__)

@password_routes.route("/api/manual-check", methods=["POST"])
def manual_check():
    adatok = request.get_json(silent=True)

    if not isinstance(adatok, dict):
        return jsonify({"error": "Érvénytelen kérés!"}), 400
    jelszo = adatok.get("jelszo", "")

    if not isinstance(jelszo, str):
        return jsonify({"error": "Érvénytelen jelszó!"}), 400

    if len(jelszo) > 128:
        return jsonify({"error": "Túl hosszú jelszó!"}), 400
    eredmeny = manualis_ellenorzes(jelszo)
    valasz = jsonify(eredmeny)
    valasz.headers["Cache-Control"] = "no-store"
    return valasz

@password_routes.route("/api/generate-password", methods=["POST"])
def generate_password():
    adatok = request.get_json(silent=True)
    if not isinstance(adatok, dict):
        return jsonify({"error": "Érvénytelen kérés!"}), 400

    manualis = adatok.get("manualis", False)
    ai = adatok.get("ai", False)

    if ai is not False:
        return jsonify({
            "error": "Az AI-ellenőrzés még nem elérhető!"
        }), 400

    if manualis is not True:
        return jsonify({
            "error": "Válassz ellenőrzési módszert!"
        }), 400

    try:
        jelszo = jelszo_generalas()
        valasz = jsonify({"jelszo": jelszo})
        valasz.headers["Cache-Control"] = "no-store"
        return valasz

    except RuntimeError:
        return jsonify({
            "error": "Nem sikerült jelszót generálni!"
        }), 500