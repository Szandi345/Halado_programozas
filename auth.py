from flask import (
    Blueprint,
    render_template,
    flash,
    redirect,
    url_for
)

from flask_wtf import FlaskForm

from wtforms import (
    StringField,
    PasswordField,
    SubmitField,
    BooleanField
)

from wtforms.validators import (
    DataRequired,
    Email,
    Length,
    EqualTo
)

from sqlalchemy.exc import SQLAlchemyError
from database import db, Felhasznalo

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from integracio import teljes_jelszo_kiertekeles

auth = Blueprint("auth", __name__)

# Regisztrációs űrlap
class RegisztraciosUrlap(FlaskForm):

    email = StringField(
        "E-mail-cím",
        validators=[
            DataRequired(
                message="Az e-mail-cím megadása kötelező!"
            ),
            Email(message="Érvénytelen e-mail-cím!"),
            Length(max=255)
        ]
    )

    jelszo = PasswordField(
        "Jelszó",
        validators=[
            DataRequired(
                message="A jelszó megadása kötelező!"
            ),
            Length(
                min=12,
                max=128,
                message="A jelszó 12-128 karakter hosszú legyen!"
            )
        ]
    )

    manualis = BooleanField(
        "Manuális ellenőrzés",
        default=True
    )

    ai = BooleanField(
        "AI-alapú ellenőrzés",
        default=False
    )

    submit = SubmitField("Regisztráció")

# Bejelentkezési űrlap
class BejelentkezesiUrlap(FlaskForm):

    email = StringField(
        "E-mail-cím",
        validators=[
            DataRequired(
                message="Az e-mail-cím megadása kötelező!"
            ),
            Email(message="Érvénytelen e-mail-cím!"),
            Length(max=255)
        ]
    )

    jelszo = PasswordField(
        "Jelszó",
        validators=[
            DataRequired(
                message="A jelszó megadása kötelező!"
            ),
            Length(max=128)
        ]
    )

    submit = SubmitField("Bejelentkezés")

# Kijelentkezési űrlap
class KijelentkezesiUrlap(FlaskForm):

    submit = SubmitField("Kijelentkezés")

# Jelszómódosítási űrlap
class JelszomodositasiUrlap(FlaskForm):

    jelenlegi_jelszo = PasswordField(
        "Jelenlegi jelszó",
        validators=[
            DataRequired(),
            Length(max=128)
        ]
    )

    uj_jelszo = PasswordField(
        "Új jelszó",
        validators=[
            DataRequired(),
            Length(
                min=12,
                max=128,
                message="A jelszó 12-128 karakter hosszú legyen!"
            )
        ]
    )

    uj_jelszo_megerositese = PasswordField(
        "Új jelszó megerősítése",
        validators=[
            DataRequired(),
            EqualTo(
                "uj_jelszo",
                message="A két új jelszó nem egyezik!"
            )
        ]
    )
    submit = SubmitField("Jelszó módosítása")

# Regisztráció
@auth.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("home"))
    form = RegisztraciosUrlap()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        jelszo = form.jelszo.data

        # Ellenőrzési módszer kiválasztása
        if not form.manualis.data and not form.ai.data:
            flash(
                "Válassz legalább egy ellenőrzési módszert!",
                "error"
            )
            return render_template("register.html", form=form)

        # Integrált jelszóellenőrzés
        eredmeny = teljes_jelszo_kiertekeles(
            jelszo,
            manualis=form.manualis.data,
            ai=form.ai.data
        )

        # Tiltólista ellenőrzése
        if eredmeny["tiltott"]:

            flash(
                "A megadott jelszó szerepel a tiltólistán!",
                "error"
            )
            return render_template("register.html", form=form)

        # Ellenőrzési hiba
        if eredmeny["hiba"]:
            flash(eredmeny["hiba"], "error")
            return render_template("register.html", form=form)

        # Jelszóerősség ellenőrzése
        if not eredmeny["elfogadhato"]:

            flash(
                "Legalább közepes erősségű jelszó szükséges!",
                "error"
            )
            return render_template("register.html", form=form)

        # Létező felhasználó ellenőrzése
        letezo_felhasznalo = Felhasznalo.query.filter_by(
            email=email
        ).first()

        if letezo_felhasznalo:
            flash(
                "Ez az e-mail-cím már regisztrálva van!",
                "error"
            )
            return render_template("register.html", form=form)

        # Új felhasználó létrehozása
        felhasznalo = Felhasznalo(email=email)

        # Jelszó hashelése
        felhasznalo.jelszo_beallitasa(jelszo)

        # Mentés az adatbázisba
        try:
            db.session.add(felhasznalo)
            db.session.commit()

        except SQLAlchemyError:
            db.session.rollback()
            flash(
                "A regisztráció nem sikerült!",
                "error"
            )
            return render_template("register.html", form=form)
        flash("Sikeres regisztráció!", "success")
        return redirect(url_for("auth.login"))
    return render_template("register.html", form=form)


# Bejelentkezés
@auth.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("home"))
    form = BejelentkezesiUrlap()

    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        jelszo = form.jelszo.data
        felhasznalo = Felhasznalo.query.filter_by(
            email=email
        ).first()

        if (
            felhasznalo
            and felhasznalo.jelszo_ellenorzese(jelszo)
        ):
            login_user(felhasznalo)
            flash(
                "Sikeres bejelentkezés!",
                "success"
            )
            return redirect(url_for("home"))

        flash(
            "Hibás e-mail-cím vagy jelszó!",
            "error"
        )
    return render_template("login.html", form=form)

# Kijelentkezés
@auth.route("/logout", methods=["POST"])
@login_required
def logout():

    form = KijelentkezesiUrlap()
    if not form.validate_on_submit():
        return "Érvénytelen kérés!", 400

    logout_user()
    flash(
        "Sikeres kijelentkezés!",
        "success"
    )
    return redirect(url_for("auth.login"))

# Profil és jelszómódosítás
@auth.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    profil_form = JelszomodositasiUrlap()
    form = KijelentkezesiUrlap()
    if profil_form.validate_on_submit():
        jelenlegi = profil_form.jelenlegi_jelszo.data
        uj = profil_form.uj_jelszo.data

        # Jelenlegi jelszó ellenőrzése
        if not current_user.jelszo_ellenorzese(jelenlegi):
            flash(
                "A jelenlegi jelszó helytelen!",
                "error"
            )

        # Az új jelszó különbözzön a régitől
        elif current_user.jelszo_ellenorzese(uj):
            flash(
                "Az új jelszó nem egyezhet a jelenlegivel!",
                "error"
            )

        else:
            # Manuális jelszóellenőrzés
            eredmeny = teljes_jelszo_kiertekeles(
                uj,
                manualis=True,
                ai=False
            )

            if eredmeny["tiltott"]:
                flash(
                    "Az új jelszó szerepel a tiltólistán!",
                    "error"
                )

            elif not eredmeny["elfogadhato"]:
                flash(
                    "Legalább közepes erősségű jelszó szükséges!",
                    "error"
                )

            else:
                # Új jelszó mentése
                try:
                    current_user.jelszo_beallitasa(uj)
                    db.session.commit()

                except SQLAlchemyError:
                    db.session.rollback()
                    flash(
                        "A jelszó módosítása nem sikerült!",
                        "error"
                    )
                    return redirect(url_for("auth.profile"))

                flash(
                    "A jelszó sikeresen módosítva!",
                    "success"
                )
                return redirect(url_for("auth.profile"))

    return render_template(
        "profile.html",
        form=form,
        profil_form=profil_form
    )