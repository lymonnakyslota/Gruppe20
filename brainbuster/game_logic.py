#Spiel-Logik für das Quiz-Spiel "Brainbuster"

#Verknüpfung mit der SQLite-Datenbank, um Fragen zu laden und die Punktzahl zu verwalten.
import sqlite3
from pathlib import Path


DB_PFAD = Path(__file__).resolve().parent / "Questions" / "questions.db"
TABELLENNAME = "questions"  # Falls eure Tabelle anders heißt: hier ändern

#Alle vorhandenen Kategorien laden, damit sie in der Benutzeroberfläche ausgewählt werden können.
def kategorien_laden_aus_db():
    with sqlite3.connect(DB_PFAD) as verbindung:
        reihen = verbindung.execute(f"""
            SELECT DISTINCT TRIM(category)
            FROM {TABELLENNAME}
            WHERE category IS NOT NULL AND TRIM(category) <> ''
            ORDER BY TRIM(category)
        """).fetchall()

    return [reihe[0] for reihe in reihen]


#Definition der Funktion zum Laden von Fragen aus der Datenbank. Die Fragen werden zufällig ausgewählt und in einer Liste gespeichert.
def fragen_laden_aus_db(kategorie=None):
    with sqlite3.connect(DB_PFAD) as verbindung:
        verbindung.row_factory = sqlite3.Row

        # Wird eine Kategorie übergeben, werden daraus Fragen geladen.
        # Ohne Auswahl bleibt das zufällige Auswählen einer Kategorie möglich.
        if kategorie:
            zeilen = verbindung.execute(f"""
                SELECT id, category, question,
                       answer_a, answer_b, answer_c, answer_d,
                       correct_answer, points
                FROM {TABELLENNAME}
                WHERE TRIM(category) = TRIM(?)
                ORDER BY RANDOM()
                LIMIT 20
            """, (kategorie,)).fetchall()
        else:
            zeilen = verbindung.execute(f"""
                SELECT id, category, question,
                       answer_a, answer_b, answer_c, answer_d,
                       correct_answer, points
                FROM {TABELLENNAME}
                WHERE category = (
                    SELECT category
                    FROM {TABELLENNAME}
                    GROUP BY category
                    ORDER BY RANDOM()
                    LIMIT 1
                )
                ORDER BY RANDOM()
                LIMIT 20
            """).fetchall()

    fragen = []
#Die Funktion überprüft, ob die richtige Antwort in der Datenbank korrekt angegeben ist (A, B, C oder D). Wenn nicht, wird eine Fehlermeldung ausgegeben. Ansonsten werden die Fragen in einer Liste gespeichert und zurückgegeben.
    for zeile in zeilen:
        buchstabe = zeile["correct_answer"].strip().upper()

        if buchstabe not in ("A", "B", "C", "D"):
            raise ValueError(
                f"Ungültige richtige Antwort bei Frage {zeile['id']}: {buchstabe}"
            )
        #Die Fragen werden in einer Liste gespeichert, wobei jede Frage ein Dictionary mit den folgenden Schlüsseln enthält: "id", "category", "question", "answers" (Liste der Antwortmöglichkeiten), "correct_index" (Index der richtigen Antwort) und "points" (Punktzahl für die Frage).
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

#Die Klasse QuizGame verwaltet den Spielzustand, einschließlich der aktuellen Frage, der Punktzahl und der Anzahl der richtigen Antworten. Sie bietet Methoden zum Abrufen der aktuellen Frage, zum Überprüfen der Antwort und zum Erstellen einer Zusammenfassung des Spiels.
class QuizGame:
    #definieren der Attribute für das Quiz-Spiel, einschließlich der Liste der Fragen, des aktuellen Frage-Index, der Punktzahl und der Anzahl der richtigen Antworten.
    def __init__(self, kategorie=None):
        self.fragen = fragen_laden_aus_db(kategorie)
        self.frage_index = 0
        self.punkte = 0
        self.richtige_antworten = 0

    def aktuelle_frage(self):
        if self.frage_index >= len(self.fragen):
            return None

        return self.fragen[self.frage_index]

    def antwort_pruefen(self, auswahl, antwortzeit=None):
        frage = self.aktuelle_frage()

        if frage is None:
            return None
        #Die Methode antwort_pruefen überprüft, ob die ausgewählte Antwort korrekt ist, aktualisiert die Punktzahl und die Anzahl der richtigen Antworten und gibt ein Dictionary mit den Ergebnissen zurück. Wenn alle Fragen beantwortet wurden, wird eine Zusammenfassung des Spiels erstellt.
        richtig = auswahl == frage["correct_index"]
        grundpunkte = int(frage["points"]) if richtig else 0
        zeitbonus = 0
        if richtig and antwortzeit is not None:
            if antwortzeit < 5:
                bonus_prozent = 1.0
            elif antwortzeit < 10:
                bonus_prozent = 0.5
            elif antwortzeit < 15:
                bonus_prozent = 0.25
            else:
                bonus_prozent = 0
            zeitbonus = int(grundpunkte * bonus_prozent)

        punkte_dazu = grundpunkte + zeitbonus
        self.punkte += punkte_dazu
        if richtig:
            self.richtige_antworten += 1
        self.frage_index += 1
        fertig = self.aktuelle_frage() is None

        return {
            "richtig": richtig,
            "punkte_dazu": punkte_dazu,
            "zeitbonus": zeitbonus,
            "punkte": self.punkte,
            "fertig": fertig,
            "zusammenfassung": self.zusammenfassung() if fertig else None
        }
    #Die Methode zusammenfassung erstellt eine Zusammenfassung des Spiels, einschließlich der Gesamtzahl der Fragen, der Anzahl der beantworteten Fragen, der Anzahl der richtigen Antworten und der Gesamtpunktzahl. Wenn noch Fragen übrig sind, wird None zurückgegeben.
    def zusammenfassung(self):
        if self.aktuelle_frage() is not None:
            return None
        #Die Methode gibt ein Dictionary mit den folgenden Schlüsseln zurück: "fragen" (Gesamtzahl der Fragen), "beantwortet" (Anzahl der beantworteten Fragen), "richtig" (Anzahl der richtigen Antworten) und "punkte" (Gesamtpunktzahl).
        return {
            "fragen": len(self.fragen),
            "beantwortet": self.frage_index,
            "richtig": self.richtige_antworten,
            "punkte": self.punkte
        }