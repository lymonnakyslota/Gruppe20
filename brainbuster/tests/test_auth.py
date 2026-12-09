"""Unit-Tests für Accounts/auth.py (Hashing und Eingabeprüfung).

Jede Funktion wird einzeln getestet, ohne Datenbank.
"""

import os
import sys

import pytest

ACCOUNTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Accounts")
sys.path.insert(0, ACCOUNTS)

from auth import (  # noqa: E402
    compute_hash, create_secure_hash, check_password, min_requirements,
)

pytestmark = pytest.mark.unit  #KI


def test_compute_hash_ist_gleich_bei_gleichen_eingaben():
    assert compute_hash("Passwort123", "salt", 1000) == compute_hash("Passwort123", "salt", 1000)


def test_compute_hash_anderer_salt_anderer_hash():
    assert compute_hash("Passwort123", "salt1", 1000) != compute_hash("Passwort123", "salt2", 1000)


def test_create_secure_hash_salt_ist_zufaellig():
    salt1, _ = create_secure_hash("Passwort123")
    salt2, _ = create_secure_hash("Passwort123")
    assert salt1 != salt2


def test_check_password_richtig_und_falsch():
    salt, key = create_secure_hash("Passwort123")
    assert check_password("Passwort123", salt, key) is True
    assert check_password("Falsch1234", salt, key) is False


@pytest.mark.parametrize("name, pw, erwartet", [
    ("anna", "12345678", True),       # gültig
    ("", "12345678", False),          # Name leer
    ("a" * 21, "12345678", False),    # Name zu lang
    ("a" * 20, "12345678", True),     # Name genau 20 -> ok
    ("anna", "1234567", False),       # Passwort zu kurz
])
def test_min_requirements(name, pw, erwartet):
    assert min_requirements(name, pw) is erwartet