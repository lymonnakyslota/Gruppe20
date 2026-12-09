
import sqlite3
import html
from pathlib import Path

# Pfad zur Datenbank
DB_FILE = Path(__file__).resolve().parent / "questions.db"


# HTML-Zeichen und Leerzeichen bereinigen
def clean_text(text):
    if not isinstance(text, str):
        return text

    text = html.unescape(text)
    text = " ".join(text.split())

    return text.strip()


# Fragen und Antworten bereinigen
connection = sqlite3.connect(DB_FILE)
cursor = connection.cursor()

cursor.execute("""
    SELECT id, question, answer_a, answer_b, answer_c, answer_d
    FROM questions
""")

fragen = cursor.fetchall()

for frage in fragen:
    question_id = frage[0]

    cursor.execute("""
        UPDATE questions
        SET question = ?,
            answer_a = ?,
            answer_b = ?,
            answer_c = ?,
            answer_d = ?
        WHERE id = ?
    """, (
        clean_text(frage[1]),
        clean_text(frage[2]),
        clean_text(frage[3]),
        clean_text(frage[4]),
        clean_text(frage[5]),
        question_id
    ))

connection.commit()
connection.close()

print(f"{len(fragen)} Fragen wurden bereinigt!")
