
import sqlite3
from questions import questions

verbindung = sqlite3.connect("questions.db")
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

cursor.execute("DELETE FROM questions")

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

verbindung.commit()

print("Fragen gespeichert!")

verbindung.close()
verbindung = sqlite3.connect("questions.db")
cursor = verbindung.cursor()

cursor.execute("SELECT * FROM questions")
fragen = cursor.fetchall()

for frage in fragen:
    print(frage)

verbindung.close()

