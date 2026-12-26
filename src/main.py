from passwords.ControlPasswordManager import PasswordController
from database.database import PasswordDatabase
from cryptography.fernet import Fernet
from passwords.ViewPasswordManager import PasswordApp
from passwords.key_manager import load_or_create_key
from login.ViewLogin import LoginWindow
from login.ControlLogin import LoginController
from pathlib import Path

# this is a main function that will just run our application for us cleanly 
# before I had the view run everything and it doesn't look right or clean for my artictecture type Im going for
# so I made a main file that runs everything for us
def main():
    MAIN_FOLDER = Path(__file__).resolve().parent.parent
    KEY_PATH = MAIN_FOLDER / "secret.key"
    key = load_or_create_key(KEY_PATH)
    cipher = Fernet(key)
  
    DB_PATH = MAIN_FOLDER / "passwords.db"
    db = PasswordDatabase(DB_PATH)

    login_window = LoginWindow(LoginController(db))
    login_window.mainloop()

    if not login_window.logged_in:
        db.close()
        return

    app = PasswordApp(PasswordController(db, cipher))
    app.mainloop()
    db.close()  

if __name__ == "__main__":
    main()
