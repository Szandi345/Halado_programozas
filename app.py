import os
from flask import Flask, redirect, url_for
from dotenv import load_dotenv
from database import db, Felhasznalo
from auth import auth

load_dotenv()
app = Flask(__name__)

# Titkos kulcs
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

# Adatbázis konfigurációja
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Adatbázis inicializálása
db.init_app(app)

# Autentikációs útvonalak regisztrálása
app.register_blueprint(auth)

# Adatbázistáblák létrehozása
with app.app_context():
    db.create_all()

@app.route("/")
def index():
    return redirect(url_for("auth.register"))

if __name__ == "__main__":
    app.run(debug=True)