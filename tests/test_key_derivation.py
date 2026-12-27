from passwords.key_derivation import derive_key
from cryptography.fernet import Fernet, InvalidToken
import pytest

# make sure that the same salt returns the same key twice 
def test_same_salt_returns_same_key():
    key = derive_key("purple-giraffe", b"1234567890123456")
    key2 = derive_key("purple-giraffe", b"1234567890123456")
    assert key == key2

# making sure a different salt returns a different key
def test_different_salt_returns_different_keys():
    key = derive_key("purple-giraffe", b"ACDEIII22")
    key2 = derive_key("purple-giraffe", b"1234567890123456")
    assert key != key2

# try with a fake master_password and with a fake salt, it should give us a key, then we should be able to encrypt anything, then we should be able to decrypt afterwards
def test_wrong_password_cannot_unlock():
    cipher = Fernet(derive_key("secreat_password", b"key_123456789"))
    locked = cipher.encrypt(b"yo_mama")
    assert cipher.decrypt(locked) == b"yo_mama"

    # now trying to decrypt but with the wrong master password would give us this erorr message saying invalid token
    wrong_cipher = Fernet(derive_key("wrong_password", b"key_123456789"))
    with pytest.raises(InvalidToken):
        wrong_cipher.decrypt(locked)
