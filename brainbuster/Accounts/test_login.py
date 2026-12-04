#Basiscode von KI, aber angepasst
from datenbank import init_db, login

db = init_db()

print(login(db, "TestUser1", "Insecure"))   #True
print(login(db, "TestUser1", "WrongPassword"))  # False
print(login(db, "' OR '1'='1", "x"))    # False  (SQL-Injection-Versuch)
