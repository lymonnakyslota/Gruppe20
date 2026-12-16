
from flask import Flask, request
import json

from questions_db import (
    get_questions,
    get_random_questions,
    get_questions_by_category,
    get_all_categories
)
# Flask-Anwendung erstellen
app = Flask(__name__)


# Daten in das JSON-Format umwandeln und als Antwort zurückgeben
def json_response(data):
    return app.response_class(
        response=json.dumps(data, ensure_ascii=False),
        status=200,
        mimetype="application/json"
    )


# Startseite der API; prüft, ob die API läuft
@app.route("/")
def home():
    return "BrainBusters API is running!"


# Alle Fragen anzeigen
@app.route("/questions")
def show_questions():
    fragen = get_questions()
    return json_response(fragen)


# Zufällige Fragen anzeigen
@app.route("/random")
def random_questions():
    amount = request.args.get("amount", default=10, type=int)
    amount = max(1, min(amount, 100))

    fragen = get_random_questions(amount)
    return json_response(fragen)


# Fragen nach Kategorie anzeigen
@app.route("/category")
def category_questions():
    category = request.args.get("name")

    if not category:
        return json_response({"error": "Kategorie fehlt!"}), 400

    fragen = get_questions_by_category(category)
    return json_response(fragen)


# Alle verfügbaren Kategorien anzeigen
@app.route("/categories")
def show_categories():
    kategorien = get_all_categories()
    return json_response(kategorien)

# Die Anwendung starten, wenn das Skript direkt ausgeführt wird
if __name__ == "__main__":
    app.run(debug=True)
