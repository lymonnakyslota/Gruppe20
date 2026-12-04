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
    │   ├── test_rangliste.py  # Tests für rangliste.py
    │   └── test_datenbank.py  # Tests für Accounts/datenbank.py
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

### Testdateien und Zuordnung

| Testdatei | Getestetes Modul | Inhalt |
|:---|:---|:---|
| `tests/test_rangliste.py` | `rangliste.py` | `save_score()` schreibt, `get_top()` sortiert absteigend und beachtet das Limit, `format_ranking()` erzeugt Wettkampf-Ranking (1, 1, 3), leere DB und leere Liste |
| `tests/test_datenbank.py` | `Accounts/datenbank.py` | `init_db()`, `create_user()` (Anlegen, doppelter Name), `login()` (richtig, falsch, unbekannt, SQL-Injection), Passwort nicht im Klartext |

Die Tests arbeiten über die pytest-Fixture `tmp_path` mit einer eigenen
temporären Datenbank, damit sich die Tests nicht gegenseitig beeinflussen und
keine `.db`-Dateien im Repository entstehen.

Nur prüfen, welche Tests gefunden werden (ohne sie auszuführen):

```bash
python -m pytest --collect-only -q
```

### Nicht abgedeckt

`game.py`, `main.py` und `app.py` sind noch nicht fertig und haben deshalb
noch keine Tests. `game.py` ruft `start_game()` direkt beim Import auf und
`main.py` startet beim Import die GUI – beide müssten dafür erst in
`if __name__ == "__main__":` gekapselt werden.

Auch `questions.py` und `questions_db.py` sind derzeit nicht getestet.
`questions_db.py` ist noch nicht importierbar (Code auf Modulebene), und
`questions.py` enthält nur eine statische Datenliste, die von `game.py` und
`main.py` direkt genutzt wird.

