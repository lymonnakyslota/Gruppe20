"""Automatisierte Tests für das Modul rangliste.py.

Jeder Test prüft eine Eigenschaft von save_score(), get_top() oder
format_ranking(). Über die Fixture tmp_path bekommt jeder Test eine eigene
temporäre Datenbank (Parameter db_file=), damit sich die Tests nicht
gegenseitig beeinflussen.
"""

import os
import sys

# brainbuster/-Ordner importierbar machen (Tests liegen in brainbuster/tests/).
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rangliste import save_score, get_top, format_ranking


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
    erwartet = "1. Anna: 100 Punkte\n1. Clara: 100 Punkte\n3. Ben: 80 Punkte\n"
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
