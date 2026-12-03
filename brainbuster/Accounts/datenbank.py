import sqlite3
import os
from auth import check_password, create_secure_hash, ALGO, ITERATIONS

DB_FILE = 'users.db'
SCHEMA_FILE = 'schema.sql'
 
def check_db(db_file):
    return os.path.exists(db_file)
 
if check_db(DB_FILE):
    print('Database already exists. Exiting...')
    exit(0)

#KI
def init_db(db_file=DB_FILE, schema_file=SCHEMA_FILE):
#   Öffnet die Datenbank und legt die Tabellen an (falls noch nicht vorhanden).
    db = sqlite3.connect(db_file)
    with open(schema_file, 'r', encoding='utf-8') as rf:
        db.executescript(rf.read())
    return db
#KI
 
def create_user(db, username, password):
    #KI
    salt, key = create_secure_hash(password)
    try:
        db.execute(
            "INSERT INTO accounts (username, password_hash, salt, hash_algo, iterations) "
            "VALUES (?, ?, ?, ?, ?)",
            (username, key, salt, ALGO, ITERATIONS),
        )
        db.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    #KI

def login(db, username, password):
    #KI
    row = db.execute(
        "SELECT password_hash, salt, iterations FROM accounts WHERE username = ?",
        (username,),
    ).fetchone()
    if row is None:
        return False
    key, salt, iterations = row
    return check_password(password, salt, key, iterations)
    #KI