
# Flask-App und Funktionen importieren
from api import app
from questions_db import get_questions, get_questions_by_category
import import_questions
import sqlite3


# Test 1: Prüft, ob die API 15 zufällige Fragen zurückgibt
def test_random_questions():
    client = app.test_client()
    response = client.get("/random")

    assert response.status_code == 200
    assert len(response.json) == 15


# Test 2: Prüft, ob alle Fragen geladen werden
def test_get_questions():
    fragen = get_questions()

    assert isinstance(fragen, list)
    assert len(fragen) > 0


# Test 3: Prüft, ob Fragen aus der Kategorie IT gefunden werden
def test_get_questions_by_category():
    fragen = get_questions_by_category("IT")

    assert isinstance(fragen, list)
    assert len(fragen) > 0

    for frage in fragen:
        assert frage[1] == "IT"


# Test 4: Prüft, ob alle Fragen die richtigen Daten enthalten
def test_question_structure():
    fragen = get_questions()

    for frage in fragen:
        assert len(frage) == 9
        assert frage[1] is not None
        assert frage[2] is not None
        assert frage[7] in ["A", "B", "C", "D"]


# Test 5: Prüft, ob Fragen aus der API in der Datenbank gespeichert werden
def test_import_questions(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)

    get_questions()  # Erstellt die Datenbank und die Tabelle

    # Beispielantwort der externen API
    test_data = {
        "results": [{
            "category": "IT",
            "question": "Was bedeutet CPU?",
            "correct_answer": "Central Processing Unit",
            "incorrect_answers": [
                "Computer Personal Unit",
                "Central Program Utility",
                "Control Processing User"
            ]
        }]
    }

    # Simuliert die Antwort der API
    class FakeResponse:
        def json(self):
            return test_data

    monkeypatch.setattr(
        import_questions.requests,
        "get",
        lambda *args, **kwargs: FakeResponse()
    )

    import_questions.get_questions_from_api()

    # Prüft, ob die Frage gespeichert wurde
    verbindung = sqlite3.connect("questions.db")
    cursor = verbindung.cursor()

    cursor.execute(
        "SELECT * FROM questions WHERE question = ?",
        ("Was bedeutet CPU?",)
    )
    frage = cursor.fetchone()

    verbindung.close()

    assert frage is not None
    assert frage[1] == "IT"
    assert frage[7] in ["A", "B", "C", "D"]
