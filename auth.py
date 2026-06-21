"""
auth.py
-------
Master password registration + login.

Important security points:
- We NEVER store the master password in plain text.
- We hash it with PBKDF2-HMAC-SHA256 + a random salt.
- Login = re-hash the typed password with the SAME salt and compare.
- After successful login we ALSO derive an encryption key from the master
  password. That key lives in memory only (never written to disk) and is
  used to encrypt/decrypt saved credentials.
"""

import hashlib
import hmac

from database import user_exists, create_user, get_user
from encryption import derive_key, generate_salt, PBKDF2_ITERATIONS


def _hash_password(password: str, salt: bytes) -> str:
    """Hash the master password with PBKDF2 and return hex string."""
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS,
    )
    return digest.hex()


def register(master_password: str) -> bool:
    """
    Create the master account.
    Returns False if a user already exists.
    """
    if user_exists():
        return False

    salt = generate_salt()
    pwd_hash = _hash_password(master_password, salt)
    create_user(pwd_hash, salt)
    return True


def login(master_password: str):
    """
    Verify the master password.
    On success: returns the in-memory Fernet key (bytes).
    On failure: returns None.
    """
    user = get_user()
    if user is None:
        return None

    stored_hash, salt = user
    candidate_hash = _hash_password(master_password, salt)

    # hmac.compare_digest = constant-time comparison, prevents timing attacks.
    if not hmac.compare_digest(stored_hash, candidate_hash):
        return None

    # Password correct -> derive the encryption key for this session.
    return derive_key(master_password, salt)
