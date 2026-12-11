#Gibt Funktionen für die erstellung von Hashwerten und und validierung von Passwörtern.
#


import secrets
import hashlib
#KI
import hmac
#KI

ALGO = "sha256"
ITERATIONS = 2_100_000  #https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html, https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html#using-work-factors
MIN_PASSWORD_LENGTH = 8
MAX_USERNAME_LENGTH = 20

def compute_hash(password, salt, iterations=ITERATIONS):
    hash_value = hashlib.pbkdf2_hmac(
        ALGO,
        password.encode('utf-8'),
        salt.encode('utf-8'), # https://www.geeksforgeeks.org/python/python-strings-encode-method/
        iterations
    )
    return hash_value.hex()     # https://docs.python.org/3/builtins/stdtypes.html#bytes.hex

def create_secure_hash(password):
    salt = secrets.token_hex(16)
    return salt, compute_hash(password, salt)

#KI
def check_password(password, salt, stored_hash, iterations=ITERATIONS):
    hash_value = compute_hash(password, salt, iterations)   # neu berechnen
    return hmac.compare_digest(hash_value, stored_hash)     # vergleichen
#KI

def min_requirements(username, password):
    if len(username) > MAX_USERNAME_LENGTH:
        return False
    if len(password) < MIN_PASSWORD_LENGTH:
        return False
    if len(username) == 0:
        return False
    return True

# Test part wird später entfernt oder auskommentiert

import time

if __name__ == "__main__":
    start = time.perf_counter()
    print(create_secure_hash("Insecure123"))
    dauer = time.perf_counter() - start
    print(f"Dauer: {dauer:.4f} Sekunden")