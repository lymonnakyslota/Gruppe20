"""Automatisierte Tests für das Modul rangliste.py.

Jeder Test prüft eine Eigenschaft von save_score(), get_top() oder
format_ranking(). Über die Fixture tmp_path bekommt jeder Test eine eigene
temporäre Datenbank (Parameter db_file=), damit sich die Tests nicht
gegenseitig beeinflussen.
"""

import os
import sqlite3
import sys

import pytest

# brainbuster/-Ordner importierbar machen (Tests liegen in brainbuster/tests/).
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rangliste import save_score, get_top, format_ranking, _auszeichnung


# 1: save_score() legt einen Eintrag an und gibt True zurück.
def test_save_score_speichert(tmp_path):
    db = str(tmp_path / "test.db")
    assert save_score("Anna", 100, db_file=db) is True
    assert get_top(10, db_file=db) == [("Anna", 100)]


# 2: get_top() sortiert absteigend; bei Gleichstand entscheidet der Name.
def test_get_top_sortiert_absteigend(tmp_path):
    db = str(tmp_path / "test.db")
    save_score("Ben", 80, db_file=db)
    save_score("Anna", 100, db_file=db)
    save_score("Clara", 100, db_file=db)
    assert get_top(10, db_file=db) == [("Anna", 100), ("Clara", 100), ("Ben", 80)]


# 3: format_ranking() zeigt Gleichstände als Wettkampf-Ranking (1, 1, 3).
def test_format_ranking_wettkampf():
    zeilen = [("Anna", 100), ("Clara", 100), ("Ben", 80)]
    erwartet = (
        "\u265b 1. Anna: 100 Punkte\n"
        "\u265b 1. Clara: 100 Punkte\n"
        "3. Ben: 80 Punkte\n"
    )
    assert format_ranking(zeilen) == erwartet


# 3a: Die Krone hängt am Platz, nicht an der Zeile.
def test_auszeichnung_nur_platz_eins():
    assert _auszeichnung(1) == "\u265b"
    assert _auszeichnung(2) == ""
    assert _auszeichnung(4) == ""
    assert _auszeichnung(0) == ""


# 3b: Gleichstand auf Platz 1 bedeutet zwei Kronen (Wettkampf-Ranking 1, 1, 3).
def test_format_ranking_gleichstand_beide_krone():
    zeilen = [("Anna", 100), ("Clara", 100), ("Ben", 80)]
    assert format_ranking(zeilen).count("\u265b") == 2


# 3c: Ab Platz 2 steht kein Symbol vor der Nummer.
def test_format_ranking_ohne_krone_ab_platz_zwei():
    zeilen = [("Anna", 100), ("Ben", 90)]
    assert format_ranking(zeilen).splitlines()[1] == "2. Ben: 90 Punkte"


# 3d: Umlaute und Gleichstand zusammen: sortiert nach Grundbuchstaben, beide mit Krone.
def test_format_ranking_umlaute_mit_krone():
    zeilen = [("\u00c4rger", 90), ("\u00d6l", 90)]
    erwartet = (
        "\u265b 1. \u00c4rger: 90 Punkte\n"
        "\u265b 1. \u00d6l: 90 Punkte\n"
    )
    assert format_ranking(zeilen) == erwartet


# 4: get_top() auf noch nicht angelegter DB liefert [] statt "no such table".
def test_get_top_leere_datenbank(tmp_path):
    db = str(tmp_path / "leer.db")
    assert get_top(10, db_file=db) == []


# 5: get_top(n) liefert höchstens n Einträge, und zwar die besten.
def test_get_top_beachtet_limit(tmp_path):
    db = str(tmp_path / "test.db")
    for name, score in [("A", 10), ("B", 50), ("C", 30), ("D", 40), ("E", 20)]:
        save_score(name, score, db_file=db)
    assert get_top(2, db_file=db) == [("B", 50), ("D", 40)]


# 6: format_ranking() gibt bei leerer Liste einen leeren String zurück.
def test_format_ranking_leer():
    assert format_ranking([]) == ""


# ---------------------------------------------------------------------------
# Punktzahl-Prüfung in save_score() (Punkt 1)
# ---------------------------------------------------------------------------

# 7: Text als Punktzahl wird abgelehnt, statt als typeof='text' zu landen.
def test_save_score_lehnt_text_ab(tmp_path):
    db = str(tmp_path / "test.db")
    with pytest.raises(ValueError):
        save_score("Anna", "abc", db_file=db)


# 8: "100" wird nicht stillschweigend zu 100 umgewandelt.
def test_save_score_lehnt_zahl_als_text_ab(tmp_path):
    db = str(tmp_path / "test.db")
    with pytest.raises(ValueError):
        save_score("Anna", "100", db_file=db)


# 9: Kommazahlen werden abgelehnt (Spalte ist INTEGER).
def test_save_score_lehnt_kommazahl_ab(tmp_path):
    db = str(tmp_path / "test.db")
    with pytest.raises(ValueError):
        save_score("Anna", 99.9, db_file=db)


# 10: Negative Punkte gibt es im Quiz nicht.
def test_save_score_lehnt_negativen_wert_ab(tmp_path):
    db = str(tmp_path / "test.db")
    with pytest.raises(ValueError):
        save_score("Anna", -50, db_file=db)


# 11: bool muss vor int geprüft werden - isinstance(True, int) ist True.
def test_save_score_lehnt_bool_ab(tmp_path):
    db = str(tmp_path / "test.db")
    with pytest.raises(ValueError):
        save_score("Anna", True, db_file=db)
    with pytest.raises(ValueError):
        save_score("Anna", False, db_file=db)


# 12: None wird abgelehnt, bevor SQLite einen IntegrityError wirft.
def test_save_score_lehnt_none_ab(tmp_path):
    db = str(tmp_path / "test.db")
    with pytest.raises(ValueError):
        save_score("Anna", None, db_file=db)


# 13: Bei abgelehntem Wert wird die Datenbank gar nicht erst angelegt.
def test_save_score_legt_bei_fehler_keine_db_an(tmp_path):
    db = str(tmp_path / "test.db")
    with pytest.raises(ValueError):
        save_score("Anna", "abc", db_file=db)
    assert not os.path.exists(db)


# ---------------------------------------------------------------------------
# limit-Prüfung in get_top() (Punkt 3)
# ---------------------------------------------------------------------------

# 14: Negatives limit liefert nicht "alle außer den letzten n", sondern Fehler.
def test_get_top_lehnt_negatives_limit_ab(tmp_path):
    db = str(tmp_path / "test.db")
    with pytest.raises(ValueError):
        get_top(-1, db_file=db)


# 15: Kommazahl als limit wird abgelehnt statt TypeError aus dem Slice.
def test_get_top_lehnt_kommazahl_als_limit_ab(tmp_path):
    db = str(tmp_path / "test.db")
    with pytest.raises(ValueError):
        get_top(2.7, db_file=db)


# 16: True würde sonst als 1 durchgehen (rows[:True] == rows[:1]).
def test_get_top_lehnt_bool_als_limit_ab(tmp_path):
    db = str(tmp_path / "test.db")
    with pytest.raises(ValueError):
        get_top(True, db_file=db)


# 17: limit=0 bleibt gültig und liefert eine leere Liste.
def test_get_top_null_limit_liefert_leere_liste(tmp_path):
    db = str(tmp_path / "test.db")
    save_score("Anna", 100, db_file=db)
    assert get_top(0, db_file=db) == []


# ---------------------------------------------------------------------------
# Sortierung (Punkt 2)
# ---------------------------------------------------------------------------

# 18: Klein- und Großschreibung darf die Reihenfolge nicht bestimmen.
#     Vor der Änderung kam "Bea, Zoe, anna, clara" heraus (Großbuchstaben
#     haben kleinere Codepoints als Kleinbuchstaben).
def test_get_top_sortiert_ohne_gross_klein_unterschied(tmp_path):
    db = str(tmp_path / "test.db")
    for name in ["anna", "Bea", "Zoe", "clara"]:
        save_score(name, 100, db_file=db)
    assert [name for name, _ in get_top(10, db_file=db)] == [
        "anna", "Bea", "clara", "Zoe"
    ]


# 19: Umlaute sortieren wie ihr Grundbuchstabe, nicht hinter "z".
#     Vor der Änderung kam "Zoe, anna, bea, Ärger, Öl" heraus.
def test_get_top_sortiert_umlaute_wie_grundbuchstaben(tmp_path):
    db = str(tmp_path / "test.db")
    for name in ["Zoe", "anna", "Ärger", "bea", "Öl"]:
        save_score(name, 100, db_file=db)
    assert [name for name, _ in get_top(10, db_file=db)] == [
        "anna", "Ärger", "bea", "Öl", "Zoe"
    ]


# 20: Die Punkte bleiben das erste Sortierkriterium.
def test_get_top_punkte_gehen_vor_namen(tmp_path):
    db = str(tmp_path / "test.db")
    save_score("Zoe", 50, db_file=db)
    save_score("anna", 300, db_file=db)
    save_score("Bea", 100, db_file=db)
    assert get_top(10, db_file=db) == [
        ("anna", 300), ("Bea", 100), ("Zoe", 50)
    ]


# ---------------------------------------------------------------------------
# Bestwert pro Spieler (Duplikat-Politik, Variante B)
# ---------------------------------------------------------------------------

# 21: Derselbe Spieler erscheint nur einmal, und zwar mit seinem Bestwert.
def test_get_top_bestwert_pro_spieler(tmp_path):
    db = str(tmp_path / "test.db")
    for punkte in (50, 90, 30):
        save_score("1234", punkte, db_file=db)
    assert get_top(10, db_file=db) == [("1234", 90)]


# 22: Die Anzeige gruppiert nur - die Datenbank behält jedes Spiel.
def test_get_top_behaelt_alle_spiele_in_db(tmp_path):
    db = str(tmp_path / "test.db")
    for punkte in (50, 90, 30):
        save_score("1234", punkte, db_file=db)
    get_top(10, db_file=db)
    verbindung = sqlite3.connect(db)
    try:
        anzahl = verbindung.execute("SELECT COUNT(*) FROM scores").fetchone()[0]
    finally:
        verbindung.close()
    assert anzahl == 3


# 23: Schreibweisen desselben Namens werden gruppiert ("Anna" und "anna").
def test_get_top_fasst_gross_klein_zusammen(tmp_path):
    db = str(tmp_path / "test.db")
    save_score("Anna", 80, db_file=db)
    save_score("anna", 100, db_file=db)
    assert get_top(10, db_file=db) == [("anna", 100)]


# 24: Auch Umlaute gehören zum selben Spieler ("Ärger" und "Arger").
def test_get_top_fasst_umlaute_zusammen(tmp_path):
    db = str(tmp_path / "test.db")
    save_score("Ärger", 80, db_file=db)
    save_score("Arger", 100, db_file=db)
    assert get_top(10, db_file=db) == [("Arger", 100)]
