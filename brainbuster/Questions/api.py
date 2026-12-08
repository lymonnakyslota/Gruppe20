
from flask import Flask, jsonify, request
import requests
from questions_db import get_questions, get_random_questions
from import_questions import get_questions_from_api

app = Flask(__name__)


@app.route("/questions")
def show_questions():
    use_api = request.args.get("use_api", "false").lower() == "true"

    if not use_api:
        print("Keine Internetverbindung. Fragen können nicht abgerufen werden.")
        results = get_questions()

    else:
        data = requests.get("https://api.opentrivia.de?amount=50").json()
        results = data.get("results", [])

    return jsonify(results)


@app.route("/random")
def random_questions():
    fragen = get_random_questions()
    return jsonify(fragen)


if __name__ == "__main__":
    app.run(debug=True)
