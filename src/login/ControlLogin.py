from login.master_password import hash_master_password, check_master_password

class LoginController:
    def __init__(self, db):
        self.db = db

    # this function tests to see if there's a password in the database already, if not we return true, if there is we return false
    def is_first_time(self) -> bool:
        return self.db.get_master_hash() is None

    # this checks to see if the password is first valid, if any of these tests fail we return false. if they pass then we save it to the master_hash
    def create_master_password(self, password: str) -> bool:
        if len(password) < 15 or len(password.encode()) > 72:
            return False

        hashed_password = hash_master_password(password)

        return self.db.save_master_hash(hashed_password)

    # this function checks to see if the password given to us is the same as the one that is hashed. if it is the same, then we return true, if not then we return false
    def login(self, password: str) -> bool:
        if len(password.encode()) > 72:
            return False
        
        hashed_password = self.db.get_master_hash()

        if hashed_password is None:
            return False

        return check_master_password(password, hashed_password)
