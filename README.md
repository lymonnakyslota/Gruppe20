# BrainBusters

Quizspiel-Prototyp im Lernfeld 08 (ITECH Hamburg).

## Projektstruktur

```
Gruppe23/
├── README.md
├── .gitignore
├── Lernziele.md
├── Pyhton/              # Tippfehler-Ordner, noch zu bereinigen
│   └── README.md
└── brainbuster/
    ├── main.py          # GUI (tkinter)
    ├── game.py          # Konsole
    ├── questions.py     # Fragen als statische Liste
    ├── questions_db.py  # Import der Fragen in SQLite
    ├── questions.db     # SQLite-Datenbank (Fragen)
    ├── app.py           # Flask-Webserver (Prototyp)
    └── Accounts/
        ├── auth.py      # Passwort-Hashing (PBKDF2)
        ├── datenbank.py # SQLite-Anbindung (users.db)
        └── schema.sql   # Tabellen-Schema (accounts)
```

## Starten

| Variante | Befehl |
|:---|:---|
| GUI (tkinter) | `python brainbuster/main.py` |
| Konsole | `python brainbuster/game.py` |
| Web (Flask) | `python brainbuster/app.py` |
