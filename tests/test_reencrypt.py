from cryptography.fernet import Fernet, InvalidToken
import pytest
from passwords.reencrypt import reencrypt_all

# this function tests to see that if we encryp two passwrds with a old cipher from Fernet, add them into a dictionary
# and pass them into the function reencrypt_all, that we should get back a function with our old passwords encrypted with the 
# new cipher, but we should be able to decrypt the new passwords to the new_cipher and get our passwords back
def test_reencrypt_all_returns_passwords():
    # first we get our key and make our cipher to encrypt our passwords
    key = Fernet.generate_key()
    old_cipher = Fernet(key)
    # we encrypt two fake passwords as strings and not bytes
    encrypted_password1 = old_cipher.encrypt(b"first_password").decode()
    encrypted_password2 = old_cipher.encrypt(b"second_password").decode()

    # then we make our new_cipher that we want to encrypt our fake passwords with
    key2 = Fernet.generate_key()
    new_cipher = Fernet(key2)

    # here we make a dictionary that we are going to pass it with random sites
    passwords = {"netflix": encrypted_password1, "google": encrypted_password2}

    # we call our function and save our new encrypted passwords in a variable 
    new_encrypted_passwords = reencrypt_all(passwords, old_cipher, new_cipher)

    # then we try to decrypt our new encrypted passwords with the new cipher to make sure we can get our passwords back
    decrypted_password1 = new_cipher.decrypt(new_encrypted_passwords["netflix"]).decode()
    decrypted_password2 = new_cipher.decrypt(new_encrypted_passwords["google"]).decode()

    # then we check to make sure that first their a string
    assert isinstance(new_encrypted_passwords["netflix"], str)
    assert isinstance(new_encrypted_passwords["google"], str)
    # then we check that the passwords we just decrypted with the new_cipher is the same passwords we decrypted with the old cipher 
    # from the beggining 
    assert decrypted_password1 == "first_password"
    assert decrypted_password2 == "second_password"


# this function will test that once we decrypt the passwords, we will then make our new_cipher, pass it into the function, and save it into our variable
# then we will try to decrypt our new encrypted passwords with our old cipher, when we do this we should get an error message 
# not allowing us to decrypt our passwords with the old cipher
def test_old_cipher_cant_decrypt_new_encrypted_passwords():
    # first we get our key and make our cipher to encrypt our passwords
    key = Fernet.generate_key()
    old_cipher = Fernet(key)
    # we encrypt two fake passwords as strings and not bytes
    encrypted_password1 = old_cipher.encrypt(b"first_password").decode()
    encrypted_password2 = old_cipher.encrypt(b"second_password").decode()  

    # then we make our new_cipher that we want to encrypt our fake passwords with
    key2 = Fernet.generate_key()
    new_cipher = Fernet(key2)

    # here we make a dictionary that we are going to pass it with random sites
    passwords = {"netflix": encrypted_password1, "google": encrypted_password2}

    # we call our function and save our new encrypted passwords in a variable 
    new_encrypted_passwords = reencrypt_all(passwords, old_cipher, new_cipher)  

    # then we will test to see that if we try to decrypt our new encrypted passwords with our old cipher, that we get an error message
    with pytest.raises(InvalidToken):
        old_cipher.decrypt(new_encrypted_passwords["netflix"])
    with pytest.raises(InvalidToken):
        old_cipher.decrypt(new_encrypted_passwords["google"])


# this test checks that once we call the reencrypt function, that our old dict of passwords before the function is still the same
# and it doesn't change. 
def test_original_dict_doesnt_change():
    #first we get our key and make our cipher to encrypt our passwords
    key = Fernet.generate_key()
    old_cipher = Fernet(key)
    # we encrypt two fake passwords as strings and not bytes
    encrypted_password1 = old_cipher.encrypt(b"first_password").decode()
    encrypted_password2 = old_cipher.encrypt(b"second_password").decode()  

    # then we make our new_cipher that we want to encrypt our fake passwords with
    key2 = Fernet.generate_key()
    new_cipher = Fernet(key2)

    # here we make a dictionary that we are going to pass it with random sites
    passwords = {"netflix": encrypted_password1, "google": encrypted_password2}

    # before we call the function, we make another dictionary with a copy to the original passwords
    original = dict(passwords)

    # then we call our function  
    reencrypt_all(passwords, old_cipher, new_cipher)    

    # then we check to see that after we call our function, the original and passwords dict should be the same and not have changed
    assert original == passwords