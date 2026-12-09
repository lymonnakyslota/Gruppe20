
import requests
import sqlite3
import random
import html
import time
from pathlib import Path

# Pfad zur Datenbank
DB_FILE = Path(__file__).resolve().parent / "questions.db"

# Kategorien der Open Trivia DB
CATEGORIES = {
    "IT": 18,
    "Mathematik": 19,
    "Geschichte": 23,
    "Geographie": 22,
    "Allgemeinwissen": 9
}


def get_questions_from_api(category="IT", amount=50):

    category_id = CATEGORIES.get(category)

    if category_id is None:
        print("Kategorie nicht gefunden!")
        return []

    try:
        response = requests.get(
            "https://opentdb.com/api.php",
            params={
                "amount": amount,
                "category": category_id,
                "type": "multiple"
            },
            timeout=10
        )

        response.raise_for_status()
        data = response.json()

    except requests.RequestException as error:
        print(f"API-Fehler: {error}")
        return []

    if data.get("response_code") != 0:
        print(f"Keine Fragen für {category} verfügbar!")
        return []

    results = data.get("results", [])

    verbindung = sqlite3.connect(DB_FILE)
    cursor = verbindung.cursor()

    neue_fragen = 0

    for frage in results:

        question = html.unescape(frage["question"])

        # Prüfen, ob die Frage bereits existiert
        cursor.execute(
            "SELECT id FROM questions WHERE question = ?",
            (question,)
        )

        if cursor.fetchone():
            continue

        correct_answer = html.unescape(
            frage["correct_answer"]
        )

        answers = [correct_answer] + [
            html.unescape(answer)
            for answer in frage["incorrect_answers"]
        ]

        random.shuffle(answers)

        cursor.execute("""
            INSERT INTO questions
            (category, question, answer_a, answer_b,
             answer_c, answer_d, correct_answer, points)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            category,
            question,
            answers[0],
            answers[1],
            answers[2],
            answers[3],
            "ABCD"[answers.index(correct_answer)],
            10
        ))

        neue_fragen += 1

    verbindung.commit()
    verbindung.close()

    print(
        f"{category}: {neue_fragen} neue Fragen gespeichert!"
    )

    return results


if __name__ == "__main__":

    # Datenbank und Tabelle erstellen
    from questions_db import get_questions
    get_questions()

    print("Starte Fragenimport...\n")

    for category in CATEGORIES:
        get_questions_from_api(category, 50)
        print("Warte 6 Sekunden...")
        time.sleep(6)

    print("\nImport abgeschlossen!")
