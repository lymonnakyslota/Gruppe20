# BrainBusters

Quizspiel-Prototyp im Lernfeld 08 (ITECH Hamburg).

## Projektstruktur

```
Gruppe23/
├── README.md
├── .gitignore
├── Lernziele.md
├── requirements.txt
├── pytest.ini
├── .github/
│   └── workflows/
│       └── ci.yml         # CI-Pipeline (automatische Tests)
├── Pyhton/                # Tippfehler-Ordner, noch zu bereinigen
│   └── README.md
└── brainbuster/
    ├── main.py            # GUI (tkinter)
    ├── game.py            # Konsole
    ├── questions.py       # Fragen als statische Liste
    ├── questions_db.py    # Import der Fragen in SQLite
    ├── questions.db       # SQLite-Datenbank (Fragen)
    ├── rangliste.py       # Rangliste (save_score, get_top, format_ranking)
    ├── app.py             # Flask-Webserver (Prototyp)
    ├── tests/
    │   └── test_rangliste.py  # automatisierte Tests
    └── Accounts/
        ├── auth.py        # Passwort-Hashing (PBKDF2)
        ├── datenbank.py   # SQLite-Anbindung (users.db)
        └── schema.sql     # Tabellen-Schema (accounts)
```

## Starten

| Variante | Befehl |
|:---|:---|
| GUI (tkinter) | `python brainbuster/main.py` |
| Konsole | `python brainbuster/game.py` |
| Web (Flask) | `python brainbuster/app.py` |

## Tests

```bash
pip install -r requirements.txt
python -m pytest
```
