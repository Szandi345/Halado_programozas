from flask import Blueprint, render_template, flash
from flask import redirect, url_for
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length
from sqlalchemy.exc import IntegrityError
from database import db, Felhasznalo

auth = Blueprint("auth", __name__)

class RegisztraciosUrlap(FlaskForm):
    email = StringField(
        "E-mail-cím",
        validators=[
            DataRequired(message="Az e-mail-cím megadása kötelező!"),
            Email(message="Érvénytelen e-mail-cím!"),
            Length(max=255)
        ]
    )
    jelszo = PasswordField(
        "Jelszó",
        validators=[
            DataRequired(message="A jelszó megadása kötelező!"),
            Length(
                min=15,
                max=128,
                message="A jelszó 15-128 karakter hosszú legyen!"
            )
        ]
    )
    submit = SubmitField("Regisztráció")

@auth.route("/register", methods=["GET", "POST"])
def register():
    form = RegisztraciosUrlap()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        jelszo = form.jelszo.data

        # Ellenőrizzük, hogy létezik-e már a felhasználó
        letezo_felhasznalo = Felhasznalo.query.filter_by(
            email=email
        ).first()
        if letezo_felhasznalo:
            flash("Ez az e-mail-cím már regisztrálva van!", "error")

            return render_template(
                "register.html",
                form=form
            )

        # Új felhasználó létrehozása
        felhasznalo = Felhasznalo(email=email)

        # Jelszó biztonságos hashelése
        felhasznalo.jelszo_beallitasa(jelszo)

        # Mentés az adatbázisba
        try:
            db.session.add(felhasznalo)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("A regisztráció nem sikerült!", "error")
            return render_template(
                "register.html",
                form=form
            )
        flash("Sikeres regisztráció!", "success")
        return redirect(url_for("auth.register"))
    return render_template("register.html", form=form)