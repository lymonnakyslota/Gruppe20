import secrets
import hashlib
#KI
import hmac
#import os
#KI

#KI PEPPER = os.environ.get("PEPPER", "nur-zum-testen")
# nur bei Server relevant PEPPER = "GeheimerPepperWert"
ALGO = "sha256"
ITERATIONS = 100_000

def compute_hash(password, salt, iterations=ITERATIONS):
    hash_value = hashlib.pbkdf2_hmac(
        ALGO,
        password.encode('utf-8'), # + PEPPER.encode('utf-8'),
#       salt_bytes.fromhex(salt),
        salt.encode('utf-8'), # https://www.geeksforgeeks.org/python/python-strings-encode-method/
        iterations
    )
#   https://docs.python.org/3/builtins/stdtypes.html#bytes.hex
#   new_hash = b'\xf0\xf1\xf2'.hex()
    return hash_value.hex()

def create_secure_hash(password):
    salt = secrets.token_hex(16)
    return salt, compute_hash(password, salt)

#KI
def check_password(password, salt, stored_hash, iterations=ITERATIONS):
    hash_value = compute_hash(password, salt, iterations)   # neu berechnen
    return hmac.compare_digest(hash_value, stored_hash)     # vergleichen
#KI

print(create_secure_hash("insecure"))