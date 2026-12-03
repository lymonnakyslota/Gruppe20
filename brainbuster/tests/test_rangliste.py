"""Automatisierte Tests für das Modul rangliste.py."""

import os
import sys

# brainbuster/-Ordner in den Suchpfad aufnehmen, damit `import rangliste` klappt.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rangliste import save_score, get_top, format_ranking


def test_save_score_speichert(tmp_path):
    """save_score() legt einen Eintrag an und gibt True zurück."""
    db = str(tmp_path / "test.db")
    assert save_score("Anna", 100, db_file=db) is True
    assert get_top(10, db_file=db) == [("Anna", 100)]


def test_get_top_sortiert_absteigend(tmp_path):
    """get_top() liefert absteigend, bei Gleichstand alphabetisch nach Name."""
    db = str(tmp_path / "test.db")
    save_score("Ben", 80, db_file=db)
    save_score("Anna", 100, db_file=db)
    save_score("Clara", 100, db_file=db)
    assert get_top(10, db_file=db) == [("Anna", 100), ("Clara", 100), ("Ben", 80)]


def test_format_ranking_wettkampf():
    """format_ranking() zeigt Gleichstände als Wettkampf-Ranking (1, 1, 3)."""
    zeilen = [("Anna", 100), ("Clara", 100), ("Ben", 80)]
    erwartet = "1. Anna: 100 Punkte\n1. Clara: 100 Punkte\n3. Ben: 80 Punkte\n"
    assert format_ranking(zeilen) == erwartet
