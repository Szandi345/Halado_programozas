from flask import Blueprint, request, jsonify
from manual_check import manualis_ellenorzes
 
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