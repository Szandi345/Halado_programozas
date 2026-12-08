from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

db = SQLAlchemy()

class Felhasznalo(UserMixin, db.Model):

    __tablename__ = "felhasznalok"

    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(
        db.String(255),
        unique=True,
        nullable=False
    )

    jelszo_hash = db.Column(
        db.String(255),
        nullable=False
    )

    regisztracio_datuma = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    szerepkor = db.Column(
        db.String(20),
        default="user",
        nullable=False
    )

    def jelszo_beallitasa(self, jelszo):

        self.jelszo_hash = generate_password_hash(
            jelszo,
            method="scrypt"
        )

    def jelszo_ellenorzese(self, jelszo):

        return check_password_hash(
            self.jelszo_hash,
            jelszo
        )

class Ellenorzes(db.Model):

    __tablename__ = "ellenorzesek"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    felhasznalo_id = db.Column(
        db.Integer,
        db.ForeignKey("felhasznalok.id"),
        nullable=False,
        index=True
    )

    ellenorzes_tipusa = db.Column(
        db.String(30),
        nullable=False
    )

    manualis_eredmeny = db.Column(
        db.String(20),
        nullable=True
    )

    ai_eredmeny = db.Column(
        db.String(20),
        nullable=True
    )

    datum = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )