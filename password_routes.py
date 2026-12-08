from flask import Blueprint, request, jsonify
from flask_login import current_user
from manual_check import manualis_ellenorzes
from password_generator import jelszo_generalas
from integracio import (
    teljes_jelszo_kiertekeles,
    ellenorzes_naplozasa_ha_lehet
)

password_routes = Blueprint(
    "password_routes",
    __name__
)

@password_routes.after_request
def cache_tiltasa(valasz):
    valasz.headers["Cache-Control"] = "no-store"
    return valasz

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
    if current_user.is_authenticated and jelszo:
        ellenorzes_naplozasa_ha_lehet(
            felhasznalo_id=current_user.id,
            ellenorzes_tipusa="manualis",
            manualis_eredmeny=eredmeny["cimke"],
            ai_eredmeny=None
        )
    return jsonify(eredmeny)

@password_routes.route("/api/generate-password", methods=["POST"])
def generate_password():
    adatok = request.get_json(silent=True)
    if not isinstance(adatok, dict):
        return jsonify({"error": "Érvénytelen kérés!"}), 400
    manualis = adatok.get("manualis", False)
    ai = adatok.get("ai", False)
    hossz = adatok.get("hossz", 20)
    if type(manualis) is not bool or type(ai) is not bool:
        return jsonify({
            "error": "Érvénytelen ellenőrzési módszer!"
        }), 400
    if type(hossz) is not int or not 15 <= hossz <= 128:
        return jsonify({
            "error": "A jelszó hossza 15 és 128 között lehet!"
        }), 400
    if not manualis and not ai:
        return jsonify({
            "error": "Válassz ellenőrzési módszert!"
        }), 400
    try:
        jelszo = jelszo_generalas(
            hossz=hossz,
            manualis=manualis,
            ai=ai
        )
        eredmeny = teljes_jelszo_kiertekeles(
            jelszo,
            manualis=manualis,
            ai=ai
        )
        if eredmeny["hiba"]:
            raise RuntimeError(eredmeny["hiba"])
        if (
            eredmeny["tiltott"]
            or eredmeny["szigorubb_szint"] != 2
        ):
            raise RuntimeError(
                "A generált jelszó ellenőrzése sikertelen!"
            )

        # Csak bejelentkezett felhasználóknál naplózunk
        if current_user.is_authenticated:
            ellenorzes_naplozasa_ha_lehet(
                felhasznalo_id=current_user.id,
                ellenorzes_tipusa="generalas",
                manualis_eredmeny=(
                    eredmeny["manualis"]["cimke"]
                    if eredmeny["manualis"]
                    else None
                ),
                ai_eredmeny=(
                    eredmeny["ai"]["cimke"]
                    if eredmeny["ai"]
                    and eredmeny["ai"].get("elerheto")
                    else None
                )
            )
        return jsonify({
            "jelszo": jelszo,
            "eredmeny": eredmeny
        })
    except ValueError as hiba:
        return jsonify({"error": str(hiba)}), 400
    except RuntimeError as hiba:
        return jsonify({"error": str(hiba)}), 503