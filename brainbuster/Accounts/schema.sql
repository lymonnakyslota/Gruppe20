CREATE TABLE IF NOT EXISTS accounts (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT UNIQUE NOT NULL,
    password_hash BLOB NOT NULL,
    salt          BLOB NOT NULL,
    hash_algo     TEXT NOT NULL,
    iterations    INTEGER NOT NULL
    );