from flask import jsonify, request
from integracio import teljes_jelszo_kiertekeles


def regisztral_ai_api(app):
    @app.post("/api/ai-check")
    def api_ai_check():
        adat = request.get_json(silent=True) or {}
        jelszo = adat.get("jelszo", "")

        eredmeny = teljes_jelszo_kiertekeles(jelszo)
        ai = eredmeny.get("ai") or {}
        manualis = eredmeny.get("manualis") or {}
        valoszinusegek = ai.get("valoszinusegek") or {}

        cimke = (ai.get("cimke") or "gyenge").lower()
        magabiztossag = max(valoszinusegek.values()) if valoszinusegek else None

        szazalek_terkep = {
            "gyenge": 25,
            "kozepes": 65,
            "eros": 100,
        }
        szazalek = szazalek_terkep.get(cimke, 25)

        return jsonify({
            "elerheto": bool(ai.get("elerheto", False)),
            "erosseg": cimke.capitalize(),
            "cimke": cimke,
            "tiltott": bool(eredmeny.get("tiltott", False)),
            "szigorubb_erosseg": eredmeny.get("szigorubb_cimke", "gyenge"),
            "magabiztossag": magabiztossag,
            "szazalek": szazalek,
            "valoszinusegek": valoszinusegek,
            "javaslatok": manualis.get("javaslatok", []),
        })