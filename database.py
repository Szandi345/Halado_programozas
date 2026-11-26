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