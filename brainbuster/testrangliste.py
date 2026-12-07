"""Rangliste (Leaderboard) für BrainBusters.

Speichert Spielergebnisse und liefert die Top-Liste absteigend nach Punkten.
Gleichstände werden als Wettkampf-Ranking dargestellt (1, 1, 3).
"""

import sqlite3

DB_FILE = "scores.db"


def _verbindung(db_file=DB_FILE):
    """Öffnet die Verbindung zur Datenbank."""
    return sqlite3.connect(db_file)


def init_scores(db_file=DB_FILE):
    """Legt die Tabelle `scores` an, falls sie noch nicht existiert."""
    db = _verbindung(db_file)
    try:
        db.execute(
            "CREATE TABLE IF NOT EXISTS scores ("
            "username TEXT NOT NULL, "
            "score INTEGER NOT NULL)"
        )
        db.commit()
    finally:
        db.close()


def save_score(username, score, db_file=DB_FILE):
    """Speichert die Punktzahl eines Spiels. Gibt True zurück bei Erfolg."""
    init_scores(db_file)
    db = _verbindung(db_file)
    try:
        db.execute(
            "INSERT INTO scores (username, score) VALUES (?, ?)",
            (username, score),
        )
        db.commit()
        return True
    finally:
        db.close()


def get_top(limit=10, db_file=DB_FILE):
    """Liefert die Top-`limit` Ergebnisse, absteigend nach Punkten.

    Rückgabe: Liste von (username, score)-Tupeln.
    Bei gleicher Punktzahl entscheidet der Name alphabetisch.
    Legt die Tabelle bei Bedarf an, damit der Aufruf vor dem ersten
    Spiel nicht mit "no such table" abbricht.
    """
    init_scores(db_file)
    db = _verbindung(db_file)
    try:
        rows = db.execute(
            "SELECT username, score FROM scores "
            "ORDER BY score DESC, username ASC LIMIT ?",
            (limit,),
        ).fetchall()
        return rows
    finally:
        db.close()


def format_ranking(rows):
    """Formatiert die Rangliste als Text mit Wettkampf-Ranking (1, 1, 3)."""
    output = ""
    previous_score = None
    previous_place = 0
    for i, (username, score) in enumerate(rows, start=1):
        if score == previous_score:
            place = previous_place
        else:
            place = i
        output += f"{place}. {username}: {score} Punkte\n"
        previous_score, previous_place = score, place
    return output


if __name__ == "__main__":
    save_score("Anna", 100)
    save_score("Ben", 80)
    save_score("Clara", 100)
    print(format_ranking(get_top(10)))
