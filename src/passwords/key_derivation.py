from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
import base64

# this function turns the master password into the key that locks and unlocks our saved passwords
# we build the key at every login instead of saving it in a file, so someone who steals our files doesn't get the key
def derive_key(master_password, salt):
    # Scrypt is slow on purpose, so a thief who is guessing master passwords can only try a few at a time
    # the salt is random bytes from the database. it isn't secret, but it has to be the same one every time
    # length=32 because Fernet needs a 32 byte key
    # n and r set how much time and memory it uses (about 128 MB), and p is how many times the work is repeated
    # WARNING: never change n, r, p or the salt once real passwords are saved
    # a different value makes a different key, and we would be locked out of our old passwords
    # we make a new Scrypt every time because each one can only be used once
    kdf = Scrypt(salt=salt, length=32, n=2**17, r=8, p=1)

     # Scrypt only works with bytes, so we encode the password first, then we get 32 raw bytes back
    raw = kdf.derive(master_password.encode())

    # Fernet wants the key as base64 text, so this only changes the format and doesn't add any security
    return base64.urlsafe_b64encode(raw)