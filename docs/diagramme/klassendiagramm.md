# Klassendiagramm

UML-Klassendiagramm für das Quizspiel BrainBusters (Lernfeld 08).
Erfüllt das Must-Kriterium „Klassendiagramm oder Verteilungsdiagramm" (Szenario C, Teil 2).

Das Diagramm beschreibt die geplante objektorientierte Zielstruktur des Projekts
und die Beziehungen der fünf Kernkomponenten zueinander.

```mermaid
classDiagram
    class Question {
        +category
        +question
        +answers
        +correct_answer
        +points
    }
    class Player {
        +username
        +password_hash
        +salt
    }
    class Game {
        +score
        +start_game()
        +check_answer(answer)
    }
    class Ranking {
        +save_score(username, score)
        +get_top(limit)
        +format_ranking(rows)
    }
    class Database {
        +init_db()
        +create_user(username, password)
        +login(username, password)
    }

    Game --> Question : stellt
    Game --> Ranking : speichert Ergebnis
    Ranking --> Database : liest/schreibt scores
    Player --> Database : Accounts
```

Die Bilder `klassendiagramm.svg` und `klassendiagramm.png` entstehen aus diesem Block:

```powershell
python scripts/diagramme-rendern.py docs/diagramme/klassendiagramm.md
```

## Zuordnung zu den Modulen

| Klasse | Quelle im Code | Beschreibung |
|:---|:---|:---|
| `Question` | `Questions/questions_db.py` / `questions.py` | Datenstruktur für Fragen (`category`, `question`, `answers`, `correct_answer`, `points`) |
| `Player` | `Accounts/datenbank.py` + `auth.py` | Benutzerdaten und Authentifizierung (Tabelle `accounts`, PBKDF2-Hashing) |
| `Game` | `game_logic.py` / `Konsole.py` / `gui.py` | Spiellogik, Punktezählung und Antwortprüfung |
| `Ranking` | `rangliste.py` | Highscore-Verwaltung (`save_score`, `get_top`, `format_ranking`) |
| `Database` | `Accounts/datenbank.py` + `scores.db` | Datenbankzugriffsschicht für Accounts und Spielstände |

> Hinweis: Die Klassen stellen die geplante OOP-Zielstruktur dar — der aktuelle Prototyp ist modular und funktionsbasiert aufgebaut.
