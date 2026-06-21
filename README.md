# 🔐 Python Password Manager

A clean, beginner-friendly but **secure** password manager built with Python + Tkinter + SQLite.
Perfect as a course / portfolio project.

## ✨ Features
- Master password (register on first run, login after)
- Add, view, search, delete saved credentials
- Strong password generator (16 chars, mixed character set)
- AES-grade encryption via **Fernet**
- **PBKDF2-HMAC-SHA256** (200,000 iterations) for key derivation & master password hashing
- Master password never stored in plain text
- Stored credentials never stored in plain text

## 📁 Project Structure
```
password_manager/
├── main.py          # Entry point
├── auth.py          # Register & login (PBKDF2 hashing)
├── encryption.py    # Fernet + PBKDF2 key derivation
├── database.py      # SQLite tables + CRUD
├── generator.py     # Strong password generator (uses `secrets`)
├── ui.py            # Tkinter UI (LoginWindow + DashboardWindow)
├── requirements.txt
└── README.md
```

## ▶️ How to Run

1. **Install Python 3.9+**
2. Open a terminal in the `password_manager/` folder.
3. (Recommended) create a virtual env:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```
4. Install the one dependency:
   ```bash
   pip install -r requirements.txt
   ```
5. Run the app:
   ```bash
   python main.py
   ```
6. First launch → set a master password.
   Next launches → log in with it.

A `vault.db` file will be created automatically next to the code.

## 🧠 Security Explained (Interview-Ready)

| Concept | Why it matters |
|---|---|
| **PBKDF2** | Turns a weak human password into a strong key by hashing it 200,000 times with a salt. Slows down brute force attacks massively. |
| **Salt** | A random per-user value mixed into the hash so two users with the same password get different hashes — defeats rainbow tables. |
| **Fernet** | A safe, authenticated encryption recipe (AES-128-CBC + HMAC-SHA256). It prevents tampering and handles IVs for you. |
| **Hashing the master password** | We never store the master password itself — only its PBKDF2 hash. Even if `vault.db` leaks, the master password isn’t exposed. |
| **In-memory key** | The encryption key is derived **only after** a successful login and lives only in RAM. Logout = key gone. |
| **`secrets` module** | Cryptographically secure randomness for the password generator (NOT `random`, which is predictable). |
| **`hmac.compare_digest`** | Constant-time string compare, defends against timing attacks during login. |

## ⚠️ Common Mistakes to Avoid
- ❌ Storing the master password in plain text or with plain SHA-256 (too fast = brute-forceable).
- ❌ Reusing the same salt for every user.
- ❌ Using `random` instead of `secrets` for password generation.
- ❌ Writing the encryption key to disk — defeats the whole point.
- ❌ Comparing hashes with `==` (vulnerable to timing attacks).
- ❌ Logging or printing decrypted passwords to the console.

## 🚀 Possible Extensions (great talking points!)
- Auto-lock after N minutes of inactivity
- Copy-to-clipboard with auto-clear
- Export / import encrypted backup
- Password strength meter
- Optional 2FA on the master account
