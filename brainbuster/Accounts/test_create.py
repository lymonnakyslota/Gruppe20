from datenbank import init_db, create_user

db = init_db()

print(create_user(db, "TestUser1", "Insecure")) #False, Benutzer existiert schon
print(create_user(db, "TestUser2", "Insecure")) #True, Benutzer wurde erstellt
