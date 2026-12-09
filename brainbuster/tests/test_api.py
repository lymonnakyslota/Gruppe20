
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "Questions"))

from api import app


# Testet alle API-Routen
def test_api():
    client = app.test_client()

    # Prüft, ob die Startseite erreichbar ist
    assert client.get("/").status_code == 200

    # Prüft, ob alle Fragen geladen werden
    assert client.get("/questions").status_code == 200

    # Prüft, ob zufällige Fragen geladen werden
    assert client.get("/random").status_code == 200

    # Prüft, ob Fragen nach Kategorie geladen werden
    assert client.get("/category?name=IT").status_code == 200

    # Prüft, ob alle Kategorien angezeigt werden
    assert client.get("/categories").status_code == 200
