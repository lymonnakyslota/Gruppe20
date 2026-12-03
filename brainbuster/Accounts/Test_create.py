from datenbank import init_db, create_user

db = init_db()

print(create_user(db, "TestUser1", "Insecure"))