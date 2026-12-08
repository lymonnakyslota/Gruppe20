from datenbank import init_db, create_user

db = init_db()

print(create_user(db, "TestUser1", "Insecure")) #False, Benutzer existiert schon
print(create_user(db, "12345674234238901234567890", "Insecure")) #False, Benutzername zu lang
print(create_user(db, "TestUser3", "Short")) #False, Passwort zu kurz
print(create_user(db, "", "Insecure")) #False, Benutzername zu kurz
print(create_user(db, "TestUser4", "Insecure")) #True, Benutzer erfolgreich