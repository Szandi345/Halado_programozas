import os

from flask import (
    Flask,
    redirect,
    url_for,
    render_template
)

from flask_login import (
    LoginManager,
    login_required,
    current_user
)

from dotenv import load_dotenv
from database import db, Felhasznalo
from auth import auth, KijelentkezesiUrlap
from password_routes import password_routes
from comparison_routes import comparison_routes
from database_routes import database_routes
from statistics_routes import statistics_routes
from ai_api import regisztral_ai_api


load_dotenv()

app = Flask(__name__)


# Titkos kulcs
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]


# Adatbázis konfigurációja
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "sqlite:///database.db"
)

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

        return db.session.get(
            Felhasznalo,
            int(user_id)
        )

    except (ValueError, TypeError):

        return None


# Blueprint-ek regisztrálása
app.register_blueprint(auth)
app.register_blueprint(password_routes)
app.register_blueprint(comparison_routes)
app.register_blueprint(database_routes)
app.register_blueprint(statistics_routes)


# AI API regisztrálása
regisztral_ai_api(app)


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

    return render_template(
        "home.html",
        form=form
    )


# Manuális jelszóellenőrzés
@app.route("/manual-check")
@login_required
def manual_check_page():

    form = KijelentkezesiUrlap()

    return render_template(
        "manual_check.html",
        form=form
    )


# AI-alapú jelszóellenőrzés
@app.route("/ai-check")
@login_required
def ai_check_page():

    form = KijelentkezesiUrlap()

    return render_template(
        "ai_check.html",
        form=form
    )


# Jelszógenerátor
@app.route("/password-generator")
@login_required
def password_generator_page():

    form = KijelentkezesiUrlap()

    return render_template(
        "password_generator.html",
        form=form
    )


# Alkalmazás indítása
if __name__ == "__main__":

    app.run(debug=False)