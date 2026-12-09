
import requests
import sqlite3
import random
from pathlib import Path

# Pfad zur Datenbank festlegen
DB_FILE = Path(__file__).resolve().parent / "questions.db"


def get_questions_from_api():
    data = requests.get(
        "https://api.opentrivia.de?amount=500"
    ).json()

    verbindung = sqlite3.connect(DB_FILE)
    cursor = verbindung.cursor()

    results = data.get("results", [])

    for frage in results:
        cursor.execute(
            "SELECT id FROM questions WHERE question = ?",
            (frage["question"],)
        )

        if cursor.fetchone():
            continue

        answers = [frage["correct_answer"]] + frage["incorrect_answers"]
        random.shuffle(answers)

        cursor.execute("""
        INSERT INTO questions
        (category, question, answer_a, answer_b, answer_c,
         answer_d, correct_answer, points)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            frage["category"], frage["question"],
            answers[0], answers[1], answers[2], answers[3],
            "ABCD"[answers.index(frage["correct_answer"])], 10
        ))

    verbindung.commit()
    verbindung.close()

    print("Fragen gespeichert!")

    return results
