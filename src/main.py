from passwords.ControlPasswordManager import PasswordController
from database.database import PasswordDatabase
from cryptography.fernet import Fernet
from passwords.ViewPasswordManager import PasswordApp
from login.ViewLogin import LoginWindow
from login.ControlLogin import LoginController
from pathlib import Path

# this is a main function that will just run our application for us cleanly 
# before I had the view run everything and it doesn't look right or clean for my artictecture type Im going for
# so I made a main file that runs everything for us
def main():
    MAIN_FOLDER = Path(__file__).resolve().parent.parent
    DB_PATH = MAIN_FOLDER / "passwords.db"
    db = PasswordDatabase(DB_PATH)

    login_control = LoginController(db)

    # this will load up the login window so the user has to login with a master password already saved, or make a new one
    login_window = LoginWindow(login_control)
    login_window.mainloop()

    # then check to see if the app is not running, if its not we close the database and leave the if statement
    if not login_window.logged_in:
        db.close()
        return

    # then here we will get the cipher we need to be able to encrypt and decrypt our passwords in our database
    cipher = Fernet(login_window.key)

    # then we will run the app, and then pass in our database and cipher we will be user
    app = PasswordApp(PasswordController(db, cipher), login_control)
    app.mainloop()
    db.close()  

if __name__ == "__main__":
    main()
