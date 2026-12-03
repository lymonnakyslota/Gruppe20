import secrets
import hashlib
#KI
import hmac
#KI

PEPPER = "GeheimerPepperWert"
ALGO = "sha256"
ITERATIONS = 100_000

def compute_hash(password, salt, iterations=ITERATIONS):
    iterations = ITERATIONS
    hash_value = hashlib.pbkdf2_hmac(
        ALGO,
        password.encode('utf-8') + PEPPER.encode('utf-8'),  
        salt,
        iterations
    )
    new_hash = salt + hash_value
    return salt, new_hash

def create_secure_hash(password):
    salt = secrets.token_bytes(16)
    return salt, compute_hash(password, salt)

#KI
def check_password(password, salt, stored_hash, iterations=ITERATIONS):
    new_hash = compute_hash(password, salt, iterations)   # neu berechnen
    return hmac.compare_digest(new_hash, stored_hash)     # vergleichen
#KI