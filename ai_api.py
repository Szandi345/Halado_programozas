from flask import jsonify, request
from flask_login import current_user
from integracio import (
    teljes_jelszo_kiertekeles,
    ellenorzes_naplozasa_ha_lehet
)

def regisztral_ai_api(app):
    @app.post("/api/ai-check")
    def api_ai_check():
        adat = request.get_json(silent=True)

        if not isinstance(adat, dict):
            return jsonify({
                "error": "Érvénytelen kérés!"
            }), 400
        jelszo = adat.get("jelszo", "")

        if not isinstance(jelszo, str):
            return jsonify({
                "error": "Érvénytelen jelszó!"
            }), 400

        if not 1 <= len(jelszo) <= 128:
            return jsonify({
                "error": "Érvénytelen jelszóhossz!"
            }), 400

        try:
            eredmeny = teljes_jelszo_kiertekeles(
                jelszo,
                manualis=True,
                ai=True
            )
            ai = eredmeny["ai"]
            manualis = eredmeny["manualis"]

        except Exception:
            return jsonify({
                "error": "Az AI-modell nem használható!"
            }), 503

        if not ai or not ai.get("elerheto"):
            return jsonify({
                "elerheto": False,
                "error": "Az AI-modell nem érhető el!"
            }), 503
        valoszinusegek = ai.get(
            "valoszinusegek", {}
        )
        tiltott = eredmeny["tiltott"]
        cimke = "gyenge" if tiltott else ai["cimke"]
        nevek = {
            "gyenge": "Gyenge",
            "kozepes": "Közepes",
            "eros": "Erős"
        }
        szazalekok = {
            "gyenge": 25,
            "kozepes": 65,
            "eros": 100
        }

        # AI-ellenőrzés naplózása
        if current_user.is_authenticated:
            ellenorzes_naplozasa_ha_lehet(
                felhasznalo_id=current_user.id,
                ellenorzes_tipusa="ai",
                manualis_eredmeny=None,
                ai_eredmeny=cimke
            )

        valasz = jsonify({
            "elerheto": True,
            "erosseg": nevek.get(cimke, "Ismeretlen"),
            "cimke": cimke,
            "tiltott": tiltott,
            "szigorubb_erosseg":
                eredmeny["szigorubb_cimke"],
            "magabiztossag": (
                max(valoszinusegek.values())
                if valoszinusegek else None
            ),
            "szazalek": szazalekok.get(cimke, 0),
            "valoszinusegek": valoszinusegek,
            "javaslatok": manualis["javaslatok"]
        })
        valasz.headers["Cache-Control"] = "no-store"
        return valasz