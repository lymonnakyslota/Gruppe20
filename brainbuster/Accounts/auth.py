import secrets
import hashlib
#KI
import hmac
#KI

ALGO = "sha256"
ITERATIONS = 600_000  #https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html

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