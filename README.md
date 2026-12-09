# BrainBusters

[![CI](https://github.com/lymonnakyslota/Gruppe20/actions/workflows/ci.yml/badge.svg)](https://github.com/lymonnakyslota/Gruppe20/actions/workflows/ci.yml)

Quizspiel-Prototyp im Lernfeld 08 (ITECH Hamburg). Das Spiel stellt Fragen aus
einer lokalen SQLite-Datenbank (1092 Fragen in 12 Kategorien) und bietet zwei
Oberflächen auf derselben Spiellogik: eine tkinter-GUI und eine
Konsolen-Version. Konten werden mit PBKDF2 gehasht verwaltet, die Ergebnisse
landen in einer Rangliste.

## Installation

Voraussetzung: Python 3.13.

```bash
pip install -r requirements.txt
```

## Starten

Alle Befehle aus dem Wurzelverzeichnis des Repositories ausführen.

| Variante | Befehl |
|:---|:---|
| GUI (tkinter) | `python brainbuster/gui.py` |
| Konsole | `python brainbuster/Konsole.py` |
| Flask-API | `python brainbuster/Questions/api.py` |

## Projektstruktur

```
brainbuster/
├── gui.py            # GUI (tkinter)
├── Konsole.py        # Konsolen-Version
├── game_logic.py     # QuizGame: Fragen laden, Antworten, Punkte
├── rangliste.py      # save_score, get_top, format_ranking
├── Accounts/         # auth.py (PBKDF2), datenbank.py, schema.sql, users.db
├── Questions/        # questions.db, Import, Bereinigung, api.py (Flask)
├── Assets/           # Hintergrundbild der GUI
└── tests/            # pytest-Tests
```

## Tests

```bash
python -m pytest
```

43 Tests in fünf Dateien (Stand 09.12.2026). Der aktuelle Stand steht im Badge
oben und im CI-Log.

| Testdatei | Getestetes Modul | Inhalt |
|:---|:---|:---|
| `tests/test_auth.py` | `Accounts/auth.py` | Hash-Gleichheit bei gleichen Eingaben, zufälliges Salt, `check_password()` richtig und falsch, Mindestanforderungen an Name und Passwort |
| `tests/test_datenbank.py` | `Accounts/datenbank.py` | `init_db()`, `create_user()` (Anlegen, doppelter Name, zu kurzes Passwort), `login()` (richtig, falsch, unbekannt, SQL-Injection), Passwort nicht im Klartext |
| `tests/test_rangliste.py` | `rangliste.py` | `save_score()` schreibt und validiert (Text, Kommazahl, negativ, `None`), `get_top()` sortiert absteigend, beachtet `limit`, Umlaute und Groß-/Kleinschreibung, `format_ranking()` erzeugt Wettkampf-Ranking (1, 1, 3) |
| `tests/test_questions.py` | `Questions/questions_db.py` | Fragen laden, Zufallsauswahl, Kategoriefilter, Spaltenstruktur |
| `tests/test_api.py` | `Questions/api.py` | fünf Routen über den Flask-Testclient |

Weitere Aufrufe:

```bash
python -m pytest --collect-only -q   # nur sammeln, nicht ausführen
python -m pytest -W error            # Warnungen als Fehler behandeln
```

Die Pipeline (`.github/workflows/ci.yml`) läuft bei jedem Push auf
`ubuntu-latest` und `windows-latest` mit `python -m pytest -W error`. Die
Anforderungen sind in `requirements.txt` exakt gepinnt, damit die Ergebnisse
reproduzierbar bleiben.

Nicht automatisiert getestet sind GUI und Konsole: `gui.py` öffnet beim Import
ein Fenster, `Konsole.py` arbeitet mit `input()`.
