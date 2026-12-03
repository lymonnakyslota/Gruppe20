import sqlite3
from questions import questions

verbindung = sqlite3.connect("questions.db")
cursor = verbindung.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT, question TEXT,
    answer_a TEXT, answer_b TEXT,
    answer_c TEXT, answer_d TEXT,
    correct_answer TEXT, points INTEGER
)
""")

for f in questions:
    cursor.execute("""
    INSERT INTO questions VALUES (NULL, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (f["category"], f["question"], f["answers"]["A"],
          f["answers"]["B"], f["answers"]["C"], f["answers"]["D"],
          f["correct_answer"], f["points"]))

verbindung.commit()
print(cursor.execute("SELECT COUNT(*) FROM questions").fetchone())
verbindung.close()