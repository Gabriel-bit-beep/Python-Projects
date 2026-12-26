from passwords.key_manager import load_or_create_key
from cryptography.fernet import Fernet


def test_key_returns_the_same_twice(tmp_path):
    file = tmp_path / "test.key"
    key = load_or_create_key(file)
    key2 = load_or_create_key(file)

    assert key == key2

def test_key_can_encrypt_and_decrypt(tmp_path):
    file = tmp_path / "test.key"
    key = load_or_create_key(file)
    password = b"SoniBoom1#"
    cipher = Fernet(key)
    encrypt = cipher.encrypt(password)
    decrypt = cipher.decrypt(encrypt)

    assert password == decrypt

def test_key_saved(tmp_path):
    file = tmp_path / "test.key"

    assert not file.exists()
    key = load_or_create_key(file)
    assert file.exists()
    assert file.read_bytes() == key