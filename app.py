from flask import Flask
from database import db, Felhasznalo

app = Flask(__name__)

# Adatbázis konfigurációja
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Adatbázis összekapcsolása a Flask alkalmazással
db.init_app(app)

# Adatbázistáblák létrehozása
with app.app_context():
    db.create_all()

@app.route("/")
def index():
    return "AI Password Security - Az alkalmazás működik!"

if __name__ == "__main__":
    app.run(debug=True)