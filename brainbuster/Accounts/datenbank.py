import sqlite3
import os
from auth_v2 import check_password, create_secure_hash, ALGO, ITERATIONS
 
def check_db(filename):
    return os.path.exists(filename)
 
db_file = 'database.db'
schema_file = 'schema.sql'
 
if check_db(db_file):
    print('Database already exists. Exiting...')
    exit(0)
 
with open(schema_file, 'r') as rf:
    # Read the schema from the file
    schema = rf.read()
 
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