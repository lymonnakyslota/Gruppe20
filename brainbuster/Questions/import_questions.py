
import requests
import sqlite3
import random
import html
import time
from pathlib import Path

# Pfad zur Datenbank und zum Token
DB_FILE = Path(__file__).resolve().parent / "questions.db"
TOKEN_FILE = Path(__file__).resolve().parent / "token.txt"

# Kategorien der Open Trivia DB und ihre IDs 
CATEGORIES = {
    "Mythologie": 20,
    "Politik": 24,
    "Sport": 21,
    "Technik": 18,
    "Wissenschaft": 17,
    "Wissenschaft & Natur": 17
}


# HTML Zeichen und Leerzeichen aus den Fragen entfernen
def clean_text(text):
    text = html.unescape(text)
    text = " ".join(text.split())
    return text.strip()


# Vorhandenen Token laden oder neuen von OpenTDB anfordern
def get_token():
    if TOKEN_FILE.exists():
        return TOKEN_FILE.read_text().strip()

    response = requests.get(
        "https://opentdb.com/api_token.php",
        params={"command": "request"},
        timeout=15
    )
    response.raise_for_status()

    token = response.json()["token"]
    TOKEN_FILE.write_text(token)

    return token


# Neue Fragen von der API OpenTDB laden
def import_questions(category, category_id, token, amount=50):

    try:
    # Getragene Anfrage an die Open Trivia DB API, um Fragen zu erhalten
        response = requests.get(
            "https://opentdb.com/api.php",
            params={
                "amount": amount,
                "category": category_id,
                "type": "multiple",
                "token": token
            },
            timeout=15
        )
# Prüfen, ob die Anfrage erfolgreich war und die Antwortdaten im JSON-Format vorliegen
        if hasattr(response, "raise_for_status"):
            response.raise_for_status()

        data = response.json()

    except requests.RequestException as error:
        print(f"API-Fehler: {error}")
        return token

    # Neuen Token erstellen, wenn der alte ungültig ist
    if data.get("response_code", 0) in [3, 4]:
        TOKEN_FILE.unlink(missing_ok=True)
        token = get_token()
        return import_questions(category, category_id, token, amount)
    # Prüfen ob die API erfolgreich Fragenzurückgegeben hat
    if data.get("response_code", 0) != 0:
        print(f"Keine Fragen für {category} verfügbar.")
        return token

    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()

    new_count = 0

    # Fragen speichern und Duplikate vermeiden
    for frage in data.get("results", []):

        question = clean_text(frage["question"])

        cursor.execute(
            "SELECT id FROM questions WHERE question = ?",
            (question,)
        )

        if cursor.fetchone():
            continue

        correct = clean_text(frage["correct_answer"])

        answers = [correct] + [
            clean_text(a)
            for a in frage["incorrect_answers"]
        ]
    # Nur Fragen mit genau 4 Antwortmöglichkeiten speichern
        if len(answers) != 4:
            continue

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
            "ABCD"[answers.index(correct)],
            10
        ))

        new_count += 1

    connection.commit()
    connection.close()

    print(f"{category}: {new_count} neue Fragen gespeichert!")

    return token


# Alten Funktionsnamen für Tests unterstützen
def get_questions_from_api(category="Mythologie", amount=50):
    category_id = CATEGORIES.get(category)

    if category_id is None:
        return []

    token = get_token()
    import_questions(category, category_id, token, amount)

    return []


if __name__ == "__main__":

    # Datenbank initialisieren
    from questions_db import get_questions
    get_questions()

    print("Starte Fragenimport...\n")

    token = get_token()

    for category, category_id in CATEGORIES.items():
        token = import_questions(category, category_id, token)
        time.sleep(10)

    print("\nImport abgeschlossen!")
