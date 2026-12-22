from pathlib import Path
from cryptography.fernet import Fernet

# we only have this function so we can keey track of the same key
# if not, we would generate different key's and wouldn't be able to decrypt our passwords, 
# it would give an error message, locking the user out of the passwords
def load_or_create_key(path):
    # we get the file that has our key
    file = Path(path)

    # then we check to see if the file exists, if it does, then we get our key from the file
    if file.exists():
        return file.read_bytes()

    # if not then we generate our own key, write to the file, and then return the key
    key = Fernet.generate_key()
    file.write_bytes(key)
    return key
