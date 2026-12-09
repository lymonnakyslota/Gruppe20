
import os
import sys
import sqlite3

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "Questions"))

from questions_db import (
    get_questions,
    get_questions_by_category,
    get_random_questions
)
import questions_db
import import_questions


# Test 1: Prüft 10 zufällige Fragen
def test_random_questions():
    fragen = get_random_questions()
    assert len(fragen) == 10


# Test 2: Prüft, ob Fragen geladen werden
def test_get_questions():
    assert len(get_questions()) > 0


# Test 3: Prüft Fragen aus der Kategorie IT
def test_get_questions_by_category():
    fragen = get_questions_by_category("IT")
    assert len(fragen) > 0
    assert all(frage[1] == "IT" for frage in fragen)


# Test 4: Prüft die Struktur der Fragen
def test_question_structure():
    for frage in get_questions():
        assert len(frage) == 9
        assert frage[1] is not None
        assert frage[2] is not None
        assert frage[7] in ["A", "B", "C", "D"]


# Test 5: Prüft den API-Import
def test_import_questions(monkeypatch, tmp_path):
    db_path = tmp_path / "questions.db"
    monkeypatch.setattr(questions_db, "DB_FILE", db_path)
    monkeypatch.setattr(import_questions, "DB_FILE", db_path)

    get_questions()

    data = {"results": [{
        "category": "IT",
        "question": "Was bedeutet CPU?",
        "correct_answer": "Central Processing Unit",
        "incorrect_answers": [
            "Computer Personal Unit",
            "Central Program Utility",
            "Control Processing User"
        ]
    }]}

    class FakeResponse:
        def json(self):
            return data

    monkeypatch.setattr(
        import_questions.requests,
        "get",
        lambda *args, **kwargs: FakeResponse()
    )

    import_questions.get_questions_from_api()

    db = sqlite3.connect(db_path)
    frage = db.execute(
        "SELECT * FROM questions WHERE question = ?",
        ("Was bedeutet CPU?",)
    ).fetchone()
    db.close()

    assert frage is not None
