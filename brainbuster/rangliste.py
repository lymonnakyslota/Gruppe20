"""Rangliste (Leaderboard) für BrainBusters.

Speichert Spielergebnisse und liefert die Top-Liste absteigend nach Punkten.
Gleichstände werden als Wettkampf-Ranking dargestellt (1, 1, 3).
"""

import sqlite3
import unicodedata
from pathlib import Path

# Salem: fester Pfad neben diesem Modul, damit die Rangliste unabhaengig vom
# Startverzeichnis immer dieselbe Datei nutzt.
DB_FILE = str(Path(__file__).resolve().parent / "scores.db")


def _name_key(name):
    """Sortierschlüssel für Namen: Groß/Klein und Akzente egal.

    "Ärger" und "arger" ergeben denselben Schlüssel, ebenso "Bea" und "bea".
    """
    zerlegt = unicodedata.normalize("NFKD", name)
    ohne_akzente = "".join(c for c in zerlegt if not unicodedata.combining(c))
    return ohne_akzente.casefold()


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
    if isinstance(score, bool) or not isinstance(score, int) or score < 0:
        raise ValueError(f"score muss eine ganze Zahl >= 0 sein, war {score!r}")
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
    Pro Spieler erscheint nur der Bestwert; die Datenbank behält alle
    Spiele. "Anna" und "anna" gelten dabei als derselbe Spieler.
    Bei gleicher Punktzahl entscheidet der Name alphabetisch, wobei
    Groß/Klein und Umlaute keine Rolle spielen ("Ärger" kommt vor "Bea").
    Legt die Tabelle bei Bedarf an, damit der Aufruf vor dem ersten
    Spiel nicht mit "no such table" abbricht.
    """
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
        raise ValueError(f"limit muss eine ganze Zahl >= 0 sein, war {limit!r}")
    init_scores(db_file)
    db = _verbindung(db_file)
    try:
        rows = db.execute("SELECT username, score FROM scores").fetchall()
    finally:
        db.close()
    # Bestwert je normalisiertem Namen: "Anna", "anna" und "Ärger", "Arger"
    # gelten als derselbe Spieler. Die Datenbank behält alle Spiele.
    beste = {}
    for username, score in rows:
        schluessel = _name_key(username)
        if schluessel not in beste or score > beste[schluessel][1]:
            beste[schluessel] = (username, score)
    rows = list(beste.values())
    # In Python sortieren: SQLite vergleicht Text Byte für Byte, dabei
    # landen alle Großbuchstaben vor allen Kleinbuchstaben und "Ä" hinter "z".
    rows.sort(key=lambda r: (-r[1], _name_key(r[0]), r[0]))
    return rows[:limit]


_AUSZEICHNUNG = {1: "\u265b"}  # Krone fuer Platz 1


def _auszeichnung(platz):
    """Liefert das Symbol fuer einen Platz, sonst einen Leerstring.

    Salem: Die Auszeichnung haengt am Wettkampf-Platz, nicht an der Zeile.
    Bei Gleichstand (1, 1, 3) bekommen also beide Erstplatzierten die Krone.
    """
    return _AUSZEICHNUNG.get(platz, "")


def format_ranking(rows):
    """Formatiert die Rangliste als Text mit Wettkampf-Ranking (1, 1, 3).

    Platz 1 erhaelt eine Krone als Praefix. Das Symbol steht nur in dieser
    Funktion, damit GUI und Konsole dieselbe Ausgabe zeigen.
    """
    output = ""
    previous_score = None
    previous_place = 0
    for i, (username, score) in enumerate(rows, start=1):
        if score == previous_score:
            place = previous_place
        else:
            place = i
        zeichen = _auszeichnung(place)
        prefix = f"{zeichen} " if zeichen else ""
        output += f"{prefix}{place}. {username}: {score} Punkte\n"
        previous_score, previous_place = score, place
    return output


if __name__ == "__main__":
    save_score("Anna", 100)
    save_score("Ben", 80)
    save_score("Clara", 100)
    print(format_ranking(get_top(10)))
