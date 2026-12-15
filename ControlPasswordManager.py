import secrets
import string

# this is a global Variable that we'll reuse in multiple functions that just give's all the characters in the alph, plus
# letters and special characters that make a password strong and safe
ALLOWED_CHOICES = string.ascii_letters + string.digits + "!@#$%^&*()_=+;:<,>./?~`"

# this function uses a default length of 24 if the user doesn't speifcy a certain length for a password 
# we use Python's built in library's such as secreats to safely and randomly choice characters and then return the newly generated password
def generate_password(length=24) -> str:
    new_password = "" 
    for _ in range(length):
        new_password += secrets.choice(ALLOWED_CHOICES)

    return new_password

# this function takes a password string and checks to ensure that it's a good password to save for the user
def is_valid_password(password: str) -> bool:
    if len(password) > 24 or len(password) < 8:
        return False
    elif not all(ch in ALLOWED_CHOICES for ch in password):
        return False
    return True

# this is the class for the password that allows us to add passwords, retrieve all the passwords, change passwords, and define a dict
class PasswordController:
    # define our dict that we will use and add into
    def __init__(self):
        self.passwords = {}

    # this first checks if the password is safe to save and then saves it to the dictionary
    def add_password(self, site: str, password: str) -> bool:
        if site in self.passwords:
            return False
        
        if is_valid_password(password):
            self.passwords[site] = password
            return True
        return False
        
    # returns a reference to the real password dictionary, so that it doesn't accidentaly mess with the real dict
    def get_all(self) -> dict:
        return dict(self.passwords)

    # I know this is the same as the add_password but once we impliment a dql database this will help distiguish adding a 
    # new password and changing an already exisiting password in the database 
    def change_password(self, site: str, new_password: str) -> bool:
        if site not in self.passwords:
            return False

        if is_valid_password(new_password):
            self.passwords[site] = new_password
            return True
        return False
        

