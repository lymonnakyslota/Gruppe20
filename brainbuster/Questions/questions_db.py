
import sqlite3
import random
from pathlib import Path
from questions import questions

# Pfad zur Datenbank
DB_FILE = Path(__file__).resolve().parent / "questions.db"


# Alle Fragen laden, wenn die Datenbank leer ist, werden die Fragen aus der questions.py Datei geladen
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
                f["category"],
                f["question"],
                f["answers"]["A"],
                f["answers"]["B"],
                f["answers"]["C"],
                f["answers"]["D"],
                f["correct_answer"],
                f["points"]
            ))

# # Änderungen in der Datenbank speichern
    verbindung.commit()

    cursor.execute("SELECT * FROM questions")
    fragen = cursor.fetchall()

    verbindung.close()

    return fragen


# Fragen nach Kategorie laden
def get_questions_by_category(category):
    verbindung = sqlite3.connect(DB_FILE)
    cursor = verbindung.cursor()
# fragen nach Kategorie abrufen
    cursor.execute(
        "SELECT * FROM questions WHERE category = ?",
        (category,)
    )

    fragen = cursor.fetchall()
    verbindung.close()

    return fragen


# Alle Kategorien und ihre Anzahl anzeigen
def get_all_categories():
    verbindung = sqlite3.connect(DB_FILE)
    cursor = verbindung.cursor()

    cursor.execute("""
        SELECT category, COUNT(*)
        FROM questions
        GROUP BY category
        ORDER BY category
    """)

    kategorien = cursor.fetchall()
    verbindung.close()

    return kategorien


# Zufällige Fragen aus allen Kategorien auswählen
def get_random_questions(amount=10):
    fragen = get_questions()

    return random.sample(
        fragen,
        min(amount, len(fragen))
    )


# Zufällige Fragen aus einer bestimmten Kategorie auswählen
def get_random_questions_by_category(category, amount=20):
    fragen = get_questions_by_category(category)

    return random.sample(
        fragen,
        min(amount, len(fragen))
    )


# Kategorien zusammenführen und Namen korrigieren
def fix_categories():
    verbindung = sqlite3.connect(DB_FILE)
    cursor = verbindung.cursor()

    cursor.execute("""
        UPDATE questions
        SET category = 'Geographie'
        WHERE category = 'Geografie'
    """)

    cursor.execute("""
        UPDATE questions
        SET category = 'Wissenschaft & Natur'
        WHERE category = 'Wissenschaft & amp;Natur'
    """)

    cursor.execute("""
        UPDATE questions
        SET category = 'Technik'
        WHERE category = 'Fahrzeuge'
    """)

    cursor.execute("""
        UPDATE questions
        SET category = 'Wissenschaft'
        WHERE category IN ('Natur', 'Tiere')
    """)

    verbindung.commit()
    verbindung.close()

    print("Kategorien wurden zusammengeführt!")

# Datenbankübersicht anzeigen
if __name__ == "__main__":
    fragen = get_questions()
    kategorien = get_all_categories()

    print(f"\nGesamtzahl der Fragen: {len(fragen)}")
    print(f"Anzahl der Kategorien: {len(kategorien)}")

    print("\nFragen pro Kategorie:")

    for kategorie, anzahl in kategorien:
        print(f"{kategorie}: {anzahl} Fragen")

