"""Automatisierte Tests für Accounts/datenbank.py (Konten-Verwaltung).

Gleiche Testfälle wie in Accounts/Test_create.py und Accounts/Test_Login.py,
aber als echte pytest-Tests mit assert statt print. Dadurch prüft der Rechner
das Ergebnis und die CI kann sie ausführen.

Getestet werden init_db(), create_user() und login(). Die Hash-Funktionen aus
Accounts/auth.py (compute_hash, check_password) werden dabei indirekt
mitgeprüft, aber nicht direkt aufgerufen.

Jeder Test bekommt über die Fixture `db` eine eigene, leere Datenbank, die nach
dem Test wieder geschlossen wird. Das Schema wird mit absolutem Pfad übergeben,
weil init_db() sonst relativ zum Arbeitsverzeichnis sucht (und in der CI auf
Ubuntu nicht fündig würde).
"""

import os
import sys

import pytest #Maxi

# Accounts/-Ordner importierbar machen: datenbank.py importiert `auth` flach.
ACCOUNTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Accounts")
sys.path.insert(0, ACCOUNTS)

from datenbank import init_db, create_user, login

pytestmark = pytest.mark.integration  #Maxi

SCHEMA = os.path.join(ACCOUNTS, "schema.sql")


# Fixture statt Hilfsfunktion: Verbindung nach jedem Test schließen. # Salem
@pytest.fixture
def db(tmp_path):
    """Frische Testdatenbank mit angelegtem Schema."""
    verbindung = init_db(str(tmp_path / "test.db"), SCHEMA)
    yield verbindung
    verbindung.close()


# 1: create_user() legt einen neuen Benutzer an und meldet Erfolg.
def test_create_user_legt_benutzer_an(db):
    assert create_user(db, "TestUser1", "Insecure123") is True


# 2: create_user() lehnt einen bereits vergebenen Benutzernamen ab.
def test_create_user_doppelt_wird_abgelehnt(db):
    create_user(db, "TestUser1", "Insecure123")
    assert create_user(db, "TestUser1", "Anderes123") is False


# 3: login() liefert bei richtigem Passwort die Benutzer-ID.
def test_login_richtiges_passwort(db):
    create_user(db, "TestUser1", "Insecure123")
    assert isinstance(login(db, "TestUser1", "Insecure123"), int)


# 4: login() liefert bei falschem Passwort None.
def test_login_falsches_passwort(db):
    create_user(db, "TestUser1", "Insecure123")
    assert login(db, "TestUser1", "WrongPassword") is None


# 5: login() liefert bei unbekanntem Benutzer None.
def test_login_unbekannter_benutzer(db):
    assert login(db, "Niemand", "Insecure123") is None


# 6: login() ist gegen SQL-Injection im Benutzernamen geschützt.
def test_login_sql_injection(db):
    create_user(db, "TestUser1", "Insecure123")
    assert login(db, "' OR '1'='1", "x") is None


# 7: Das Passwort wird nicht im Klartext gespeichert.
def test_passwort_nicht_im_klartext(db):
    create_user(db, "TestUser1", "Insecure123")
    gespeichert = db.execute(
        "SELECT password_hash FROM accounts WHERE username = ?", ("TestUser1",)
    ).fetchone()[0]
    # password_hash ist ein Hex-String (seit dem Umbau auf .hex()), kann aber
    # je nach Stand auch als bytes gespeichert sein - beide Fälle abdecken.
    if isinstance(gespeichert, bytes):
        assert b"Insecure123" not in gespeichert
    else:
        assert "Insecure123" not in gespeichert
    # Zusätzlich: Der Hash ist lang genug, um ein echter Hash zu sein.
    assert len(gespeichert) >= 32

# 8: create_user() lehnt ein zu kurzes Passwort ab (Eingabeprüfung).  #KI
def test_create_user_zu_kurzes_passwort(db):
    assert create_user(db, "TestUser1", "kurz") is False
