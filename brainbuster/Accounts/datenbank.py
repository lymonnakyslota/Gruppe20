import sqlite3
from auth import check_password, create_secure_hash, ALGO, ITERATIONS

DB_FILE = 'users.db'
SCHEMA_FILE = 'schema.sql'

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
        "SELECT id, password_hash, salt, iterations FROM accounts WHERE username = ?",
        (username,),
    ).fetchone()
    if row is None:
        return None
    user_id, key, salt, iterations = row
    if check_password(password, salt, key, iterations):
        return user_id
    return None
    #KI

if __name__ == "__main__":
    db = init_db()
    print(create_user(db, "max", "geheim123"))   # True
    print(create_user(db, "max", "x"))           # False (Name schon vergeben)
    print(login(db, "max", "geheim123"))         # True
    print(login(db, "max", "falsch"))            # False