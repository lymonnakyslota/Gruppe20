
import sqlite3
import random
from pathlib import Path
from questions import questions

# Pfad zur Datenbank festlegen
DB_FILE = Path(__file__).resolve().parent / "questions.db"


def get_questions():
    verbindung = sqlite3.connect(DB_FILE)
    cursor = verbindung.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT,
        question TEXT,
        answer_a TEXT,
        answer_b TEXT,
        answer_c TEXT,
        answer_d TEXT,
        correct_answer TEXT,
        points INTEGER
    )
    """)

    cursor.execute("SELECT COUNT(*) FROM questions")

    if cursor.fetchone()[0] == 0:
        for f in questions:
            cursor.execute("""
            INSERT INTO questions
            (category, question, answer_a, answer_b,
             answer_c, answer_d, correct_answer, points)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                f["category"], f["question"],
                f["answers"]["A"], f["answers"]["B"],
                f["answers"]["C"], f["answers"]["D"],
                f["correct_answer"], f["points"]
            ))

    verbindung.commit()
    cursor.execute("SELECT * FROM questions")
    fragen = cursor.fetchall()
    verbindung.close()
    return fragen


def get_questions_by_category(category):
    verbindung = sqlite3.connect(DB_FILE)
    cursor = verbindung.cursor()

    cursor.execute(
        "SELECT * FROM questions WHERE category = ?", (category,)
    )

    fragen = cursor.fetchall()
    verbindung.close()
    return fragen


def get_random_questions():
    fragen = get_questions()
    return random.sample(fragen, min(10, len(fragen)))


if __name__ == "__main__":
    print("Alle Fragen:", len(get_questions()))
    print("IT-Fragen:", len(get_questions_by_category("IT")))
    print("Fragen für das Spiel:", len(get_random_questions()))
