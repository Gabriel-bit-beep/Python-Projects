from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
import base64

# this is a function that will help create our key, so we can use it to securly encrypt our passwords 
def derive_key(master_password, salt):
    kdf = Scrypt(salt=salt, length=32, n=2**17, r=8, p=1)
    raw = kdf.derive(master_password.encode())
    return base64.urlsafe_b64encode(raw)