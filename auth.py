from flask import Blueprint, render_template, flash
from flask import redirect, url_for
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length
from sqlalchemy.exc import IntegrityError
from database import db, Felhasznalo
from flask_login import (login_user, logout_user, login_required,current_user)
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

class BejelentkezesiUrlap(FlaskForm):
    email = StringField(
        "E-mail-cím",
        validators=[ DataRequired(message="Az e-mail-cím megadása kötelező!"),Email(message="Érvénytelen e-mail-cím!"),Length(max=255)]
    )
    jelszo = PasswordField( "Jelszó",validators=[DataRequired(message="A jelszó megadása kötelező!"),Length(max=128)]
    )
    submit = SubmitField("Bejelentkezés")

class KijelentkezesiUrlap(FlaskForm):
    submit = SubmitField("Kijelentkezés")


@auth.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("home"))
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
        return redirect(url_for("auth.login"))
    return render_template("register.html", form=form)

@auth.route("/login", methods=["GET", "POST"])
def login():

    # Bejelentkezett felhasználó átirányítása
    if current_user.is_authenticated:
        return redirect(url_for("home"))
    form = BejelentkezesiUrlap()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        jelszo = form.jelszo.data

        # Felhasználó keresése az adatbázisban
        felhasznalo = Felhasznalo.query.filter_by(
            email=email
        ).first()

        # E-mail és jelszó ellenőrzése
        if felhasznalo and felhasznalo.jelszo_ellenorzese(jelszo):
            login_user(felhasznalo)
            flash("Sikeres bejelentkezés!", "success")
            return redirect(url_for("home"))
        flash("Hibás e-mail-cím vagy jelszó!", "error")
    return render_template("login.html", form=form)

@auth.route("/logout", methods=["POST"])
@login_required
def logout():
    form = KijelentkezesiUrlap()
    if not form.validate_on_submit():
        return "Érvénytelen kérés!", 400
    logout_user()
    flash("Sikeres kijelentkezés!", "success")
    return redirect(url_for("auth.login"))