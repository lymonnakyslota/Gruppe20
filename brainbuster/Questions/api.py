from flask import Flask, jsonify
from questions_db import get_questions, get_random_questions
from import_questions import get_questions_from_api

app = Flask(__name__)

# http://localhost:5000/questions?use_api=true

@app.route("/questions")
def show_questions():
    
    use_api = request.args.get('use_api', 'false').lower() == 'true'

    if use_api:
        fragen = get_questions_from_api()
    else:
        fragen = get_questions()

    return jsonify(fragen)

@app.route("/random")
def random_questions():
    fragen = get_random_questions()
    return jsonify(fragen)


if __name__ == "__main__":
    app.run(debug=True)