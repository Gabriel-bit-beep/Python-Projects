from ControlPasswordManager import PasswordController
from database import PasswordDatabase
from cryptography.fernet import Fernet
from ViewPasswordManager import PasswordApp
from key_manager import load_or_create_key
from pathlib import Path

def main():
    MAIN_FOLDER = Path(__file__).resolve().parent.parent
    KEY_PATH = MAIN_FOLDER / "secret.key"
    key = load_or_create_key(KEY_PATH)
    cipher = Fernet(key)
  
    DB_PATH = MAIN_FOLDER / "passwords.db"
    db = PasswordDatabase(DB_PATH)
    app = PasswordApp(PasswordController(db, cipher))
    app.mainloop()
    db.close()  

if __name__ == "__main__":
    main()
