"""
generator.py
------------
Strong password generator.

Why `secrets` and not `random`?
    `random` is predictable (designed for simulations/games).
    `secrets` uses the OS's cryptographically-secure random source —
    the right choice for anything security related.
"""

import secrets
import string


def generate_password(
    length: int = 16,
    use_uppers: bool = True,
    use_lowers: bool = True,
    use_digits: bool = True,
    use_symbols: bool = True
) -> str:
    """
    Generate a strong password customized by user preferences.
    Guarantees at least 1 character of each selected category if length permits.
    """
    if length < 8:
        length = 8

    pool = ""
    guaranteed = []

    if use_lowers:
        pool += string.ascii_lowercase
        guaranteed.append(secrets.choice(string.ascii_lowercase))
    if use_uppers:
        pool += string.ascii_uppercase
        guaranteed.append(secrets.choice(string.ascii_uppercase))
    if use_digits:
        pool += string.digits
        guaranteed.append(secrets.choice(string.digits))
    if use_symbols:
        symbols = "!@#$%^&*()-_=+[]{};:,.<>?/"
        pool += symbols
        guaranteed.append(secrets.choice(symbols))

    # Fallback if the user unchecked everything (should not happen via UI but just in case)
    if not pool:
        pool = string.ascii_letters
        guaranteed.append(secrets.choice(string.ascii_lowercase))

    # Fill the rest
    remaining_length = length - len(guaranteed)
    rest = [secrets.choice(pool) for _ in range(max(0, remaining_length))]

    password_chars = guaranteed + rest
    secrets.SystemRandom().shuffle(password_chars)
    return "".join(password_chars)[:length]
