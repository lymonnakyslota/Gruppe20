from flask import Flask, jsonify
from questions_db import get_questions, get_random_questions

app = Flask(__name__)

@app.route("/questions")
def show_questions():
    fragen = get_questions()
    return jsonify(fragen)

@app.route("/random")
def random_questions():
    fragen = get_random_questions()
    return jsonify(fragen)


if __name__ == "__main__":
    app.run(debug=True)