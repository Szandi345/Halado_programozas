from collections import Counter
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from database import Ellenorzes
from auth import KijelentkezesiUrlap

statistics_routes = Blueprint(
    "statistics_routes",
    __name__
)

@statistics_routes.route("/statistics")
@login_required
def statistics_page():
    form = KijelentkezesiUrlap()

    # A felhasználó saját ellenőrzései
    ellenorzesek = Ellenorzes.query.filter_by(
        felhasznalo_id=current_user.id
    ).order_by(
        Ellenorzes.datum.desc(),
        Ellenorzes.id.desc()
    ).all()

    # Ellenőrzések típusai
    tipusok = Counter(
        e.ellenorzes_tipusa
        for e in ellenorzesek
    )

    # Manuális eredmények
    manualis = Counter(
        e.manualis_eredmeny
        for e in ellenorzesek
        if e.manualis_eredmeny in (
            "gyenge", "kozepes", "eros"
        )
    )

    # AI-eredmények
    ai = Counter(
        e.ai_eredmeny
        for e in ellenorzesek
        if e.ai_eredmeny in (
            "gyenge", "kozepes", "eros"
        )
    )

    # Sikeresen összehasonlítható eredmények
    osszehasonlitasok = [
        e for e in ellenorzesek
        if e.ellenorzes_tipusa == "osszehasonlitas"
        and e.manualis_eredmeny in (
            "gyenge", "kozepes", "eros"
        )
        and e.ai_eredmeny in (
            "gyenge", "kozepes", "eros"
        )
    ]

    # Egyező eredmények száma
    egyezes = sum(
        1 for e in osszehasonlitasok
        if e.manualis_eredmeny == e.ai_eredmeny
    )
    elteres = len(osszehasonlitasok) - egyezes
    egyezesi_arany = (
        round(
            egyezes / len(osszehasonlitasok) * 100,
            1
        )
        if osszehasonlitasok else None
    )

    # Összesített statisztika
    statisztika = {
        "osszes": len(ellenorzesek),
        "manualis_darab": sum(manualis.values()),
        "ai_darab": sum(ai.values()),
        "generalt_darab": tipusok["generalas"],
        "osszehasonlitas_darab": tipusok["osszehasonlitas"],
        "manualis": dict(manualis),
        "ai": dict(ai),
        "egyezes": egyezes,
        "elteres": elteres,
        "egyezesi_arany": egyezesi_arany,
        "utolso_ellenorzesek": ellenorzesek[:10]
    }

    return render_template(
        "statistics.html",
        form=form,
        statisztika=statisztika
    )