import os
from flask import Flask, redirect, url_for, render_template
from flask_login import LoginManager, login_required, current_user
from dotenv import load_dotenv
from database import db, Felhasznalo
from auth import auth, KijelentkezesiUrlap
from password_routes import password_routes
from ai_api import regisztral_ai_api

load_dotenv()
app = Flask(__name__)

regisztral_ai_api(app)

# Titkos kulcs
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

# Adatbázis konfigurációja
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Adatbázis inicializálása
db.init_app(app)

# Flask-Login inicializálása
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "auth.login"
login_manager.login_message = "Először jelentkezz be!"
login_manager.login_message_category = "error"

# Bejelentkezett felhasználó betöltése
@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(Felhasznalo, int(user_id))
    except (ValueError, TypeError):
        return None

# Autentikációs útvonalak
app.register_blueprint(auth)
app.register_blueprint(password_routes)

# Adatbázistáblák létrehozása
with app.app_context():
    db.create_all()

# Kezdőoldal
@app.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("home"))

    return redirect(url_for("auth.login"))

# Védett főoldal
@app.route("/home")
@login_required
def home():
    form = KijelentkezesiUrlap()
    return render_template("home.html", form=form)
@app.route("/manual-check")
@login_required
def manual_check_page():

    form = KijelentkezesiUrlap()

    return render_template(
        "manual_check.html",
        form=form
    )
@app.route("/password-generator")
@login_required
def password_generator_page():

    form = KijelentkezesiUrlap()

    return render_template(
        "password_generator.html",
        form=form
    )
if __name__ == "__main__":
    app.run(debug=True)