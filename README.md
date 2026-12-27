# Password Manager

A desktop password manager written in Python. It locks your saved passwords behind one master password, encrypts every password before saving it to a local SQLite database, and can generate strong random passwords for you.

I built it to learn Python, SQL, encryption, and how to structure an app with a separate UI, logic, and data layer.

## Features

- **Master password login.** The first time you run the app, you create a master password (15 to 72 characters). After that, you need it to get in.
- **Encrypted storage.** Every saved password is encrypted with Fernet before it goes into the database, so the database file alone doesn't reveal anything.
- **Password generator.** Creates random passwords with Python's `secrets` module. Each one is guaranteed to have an uppercase letter, a digit, and a special character.
- **Add, view, change, and delete** passwords for each site.
- **Password rules.** Saved passwords must be 8 to 24 characters and include an uppercase letter, a digit, and a special character.

## Tech used

- **Python 3**
- **tkinter** for the desktop UI
- **SQLite** (`sqlite3`) for storage
- **cryptography**: Fernet encryption and the Scrypt key derivation function
- **bcrypt** for hashing the master password
- **pytest** for testing

## How it works (security)

1. **The master password is hashed, never stored.** It's hashed with bcrypt, and only the hash is saved. At login, bcrypt checks the password you type against that hash.
2. **The encryption key comes from the master password.** After you log in, Scrypt turns your master password plus a random salt (16 bytes, stored in the database) into a 32-byte key. The key is rebuilt at every login and never written to disk.
3. **Saved passwords are encrypted with that key** using Fernet. They're decrypted only when the app needs to show them.
4. **SQL queries use `?` placeholders**, which protects against SQL injection.
5. **The database file is never committed.** `.gitignore` excludes `*.db`.

> If you forget the master password, your saved passwords can't be recovered. That's on purpose.

## Getting started

Requires Python 3.10 or newer.

```bash
git clone https://github.com/Gabriel-bit-beep/Python-Projects.git
cd Python-Projects
python3 -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

On first launch, you'll be asked to create a master password. Your passwords are saved to `passwords.db` in the project folder.

## Running the tests

From the project folder:

```bash
pytest
```

`pytest.ini` points pytest at `src/` and `tests/`. Tests that need a database use SQLite's `":memory:"` option, so they never touch your real data.

## Project structure

```
src/
  main.py                      # Starts the app: login window first, then the password manager
  login/
    ViewLogin.py               # Login and create-master-password screens (tkinter)
    ControlLogin.py            # Login logic: checks the master password and builds the key
    master_password.py         # bcrypt hashing and checking
  passwords/
    ViewPasswordManager.py     # Main app screens (tkinter)
    ControlPasswordManager.py  # Password rules, generator, and encrypt/decrypt
    key_derivation.py          # Turns the master password and salt into a Fernet key (Scrypt)
  database/
    database.py                # All SQL: passwords, master hash, and salt tables
tests/                         # pytest tests for each part
```

The app follows a **Model-View-Controller** style. The views only handle the UI, the controllers hold the rules, and `database.py` is the only file that talks to SQL. That separation is what makes the logic easy to test without opening any windows.

## What's next

- [ ] Change master password (re-encrypt every saved password with the new key)
- [ ] Copy a password to the clipboard instead of showing it on screen
- [ ] Search for sites

## What I learned

- Why `secrets` should be used instead of `random` for anything security-related
- The difference between **hashing** (one way, for checking a password) and **encryption** (two way, for getting a password back)
- How to design SQLite tables and write parameterized queries
- How to structure an app so the UI, logic, and data can be changed and tested separately
- Writing tests with pytest fixtures and `parametrize`
