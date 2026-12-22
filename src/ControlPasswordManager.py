import secrets
import string
from database import PasswordDatabase

# this is a global Variable that we'll reuse in multiple functions that just give's all the characters in the alph, plus
# letters and special characters that make a password strong and safe
SPECIAL_CHARS = "!@#$%^&*()_=+;:<,>./?~`"
ALLOWED_CHOICES = string.ascii_letters + string.digits + SPECIAL_CHARS

# this function uses a default length of 24 if the user doesn't speifcy a certain length for a password 
# we use Python's built in library's such as secreats to safely and randomly choice characters and then return the newly generated password
def generate_password(length=24) -> str:
    guaranteed_chars = [secrets.choice(string.ascii_uppercase), secrets.choice(string.digits), secrets.choice(SPECIAL_CHARS)]
    for _ in range(length - len(guaranteed_chars)):
        guaranteed_chars.append(secrets.choice(ALLOWED_CHOICES))

    secrets.SystemRandom().shuffle(guaranteed_chars)

    new_password = "".join(guaranteed_chars)

    return new_password

# this function takes a password string and checks to ensure that it's a good password to save for the user
def is_valid_password(password: str) -> bool:
    has_uppercase = any(ch.isupper() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    has_special_char = any(ch in SPECIAL_CHARS for ch in password)
    
    if len(password) > 24 or len(password) < 8:
        return False
    elif not all(ch in ALLOWED_CHOICES for ch in password):
        return False

    if not has_uppercase:
        return False
    elif not has_digit:
        return False
    elif not has_special_char:
        return False
    
    return True

# this is the class for the password that allows us to add passwords, retrieve all the passwords, change passwords, and define a dict
class PasswordController:
    # stores the database object that we were given (a real file in app, in memory in tests) 
    def __init__(self, db, cipher):
        self.db = db
        self.cipher = cipher

    # this first checks if the password is safe to save and then saves it to the passwords database
    def add_password(self, site: str, password: str) -> bool:
        # checks if there is a site slected, if not return false
        if site == "":
            return False
        # this checks to see if the password we want to save is not valid, if its not we return false
        if not is_valid_password(password):
            return False

        # before we save the password in the database, we'll encrypt it first then save it, so no one can read it in the database
        encrypt_password = self.cipher.encrypt(password.encode()).decode()

        # if it passes all these checks, then we insert the password in our database and see if there's a duplicate or not
        # if there is we return false, if not we return true
        return self.db.insert(site, encrypt_password)
        
    # returns a dict of passwords to sites 
    def get_all(self) -> dict:
        decrypt_password_dict = {}
        encrypted_passwords = self.db.get_all()
        for site, value in encrypted_passwords.items():
            decrypt_password_dict[site] = self.cipher.decrypt(value).decode()

        return decrypt_password_dict


    # this is allows us to update the database so that we can successfully change a site's password 
    def change_password(self, site: str, new_password: str) -> bool:
        # check to see if the password is not valid, if not we return false
        if not is_valid_password(new_password):
            return False

        # after we verify that the password is correctly verified, we'll encrypt it and then save it to our database
        encrypt_password = self.cipher.encrypt(new_password.encode()).decode()
        
        # otherwise we update the database and return true if it successfully saved in the database.
        # if it returns false then we know that the site is not in the database
        return self.db.update(site, encrypt_password)

    # this just delete the site that the user wants
    def delete_site(self, site: str) -> bool:
        # it will pass the site onto the database and will return true if the site is there
        # if the site is not in the database then we will return false
        return self.db.delete(site)

        

