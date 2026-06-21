"""
encryption.py
-------------
Handles all cryptography:
- Deriving a strong encryption key from the user's master password (PBKDF2).
- Encrypting and decrypting stored data using Fernet (AES-128 in CBC + HMAC).

Industry Upgrade:
- Increased PBKDF2 iterations to 600,000 (OWASP recommended standard).
- Generalized encrypt/decrypt to handle any data (website, username, password) for Zero-Knowledge.
"""

import base64
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# Industry standard for PBKDF2 is now 600k+ iterations.
PBKDF2_ITERATIONS = 600_000


def generate_salt() -> bytes:
    """Generate a fresh random 16-byte salt (used once per user)."""
    return os.urandom(16)


def derive_key(master_password: str, salt: bytes) -> bytes:
    """
    Turn the master password + salt into a 32-byte key,
    then base64-encode it so Fernet can use it.
    """
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    raw_key = kdf.derive(master_password.encode("utf-8"))
    return base64.urlsafe_b64encode(raw_key)


def encrypt_data(plain_text: str, key: bytes) -> str:
    """Encrypt plain text and return it as a string for DB storage."""
    f = Fernet(key)
    token = f.encrypt(plain_text.encode("utf-8"))
    return token.decode("utf-8")


def decrypt_data(encrypted_text: str, key: bytes) -> str:
    """Decrypt a previously encrypted string back to plain text."""
    f = Fernet(key)
    plain = f.decrypt(encrypted_text.encode("utf-8"))
    return plain.decode("utf-8")
