"""US-14 : hachage des mots de passe (jamais stockes en clair)."""
import hashlib
import hmac
import secrets

ALGORITHME = "pbkdf2_sha256"
ITERATIONS = 200_000


def hash_password(password):
    sel = secrets.token_hex(16)
    empreinte = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(sel), ITERATIONS
    ).hex()
    return "%s$%d$%s$%s" % (ALGORITHME, ITERATIONS, sel, empreinte)


def verify_password(password, stored_hash):
    try:
        algorithme, iterations, sel, empreinte = stored_hash.split("$")
        iterations = int(iterations)
        sel_octets = bytes.fromhex(sel)
    except (AttributeError, ValueError):
        return False
    if algorithme != ALGORITHME:
        return False
    calcul = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), sel_octets, iterations
    ).hex()
    return hmac.compare_digest(calcul, empreinte)
