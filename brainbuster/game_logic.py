import sqlite3
from pathlib import Path


DB_PFAD = Path(__file__).resolve().parent / "Questions" / "questions.db"
TABELLENNAME = "questions"  # Falls eure Tabelle anders heißt: hier ändern


def fragen_laden():
    with sqlite3.connect(DB_PFAD) as verbindung:
        verbindung.row_factory = sqlite3.Row

        zeilen = verbindung.execute(f"""
            SELECT id, category, question,
                   answer_a, answer_b, answer_c, answer_d,
                   correct_answer, points
            FROM {TABELLENNAME}
            ORDER BY RANDOM()
            LIMIT 20
        """).fetchall()

    fragen = []

    for zeile in zeilen:
        buchstabe = zeile["correct_answer"].strip().upper()

        if buchstabe not in ("A", "B", "C", "D"):
            raise ValueError(
                f"Ungültige richtige Antwort bei Frage {zeile['id']}: {buchstabe}"
            )

        fragen.append({
            "id": zeile["id"],
            "category": zeile["category"],
            "question": zeile["question"],
            "answers": [
                zeile["answer_a"],
                zeile["answer_b"],
                zeile["answer_c"],
                zeile["answer_d"]
            ],
            "correct_index": ord(buchstabe) - ord("A"),
            "points": zeile["points"]
        })

    return fragen


class QuizGame:
    def __init__(self):
        self.fragen = fragen_laden()
        self.frage_index = 0
        self.punkte = 0
        self.richtige_antworten = 0

    def aktuelle_frage(self):
        if self.frage_index >= len(self.fragen):
            return None

        return self.fragen[self.frage_index]

    def antwort_pruefen(self, auswahl):
        frage = self.aktuelle_frage()

        if frage is None:
            return None

        richtig = auswahl == frage["correct_index"]
        punkte_dazu = int(frage["points"]) if richtig else 0
        self.punkte += punkte_dazu
        if richtig:
            self.richtige_antworten += 1
        self.frage_index += 1
        fertig = self.aktuelle_frage() is None

        return {
            "richtig": richtig,
            "punkte_dazu": punkte_dazu,
            "punkte": self.punkte,
            "fertig": fertig,
            "zusammenfassung": self.zusammenfassung() if fertig else None
        }

    def zusammenfassung(self):
        if self.aktuelle_frage() is not None:
            return None

        return {
            "fragen": len(self.fragen),
            "beantwortet": self.frage_index,
            "richtig": self.richtige_antworten,
            "punkte": self.punkte
        }