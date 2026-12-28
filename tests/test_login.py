import pytest
from database.database import PasswordDatabase
from login.ControlLogin import LoginController
from passwords.key_derivation import derive_key
from cryptography.fernet import Fernet, InvalidToken
from passwords.ControlPasswordManager import PasswordController

@pytest.fixture
def db():
    db = PasswordDatabase(":memory:")
    yield db
    db.close()

# this test will just call the login function and return true since we do not have anything stored in the database for the master password 
def test_is_first_time_returns_true(db):
    login = LoginController(db)
    assert login.is_first_time()

# for this test we will test that after we create a master password, it passes the checks, and it saves into the database
# that once we try to call the login first time function it should return false because it's checking to see if there is anything saved in the database. 
def test_is_first_time_returns_false(db):
    login = LoginController(db)
    assert login.create_master_password("fake_hash_password")
    assert not login.is_first_time()

# for this test we will try to save a master_password into the database, then we will try to login in with a different password then the one we saved in the database
# so the test should return the result of false
def test_login_with_wrong_password_retuns_false(db):
    login = LoginController(db)
    assert login.create_master_password("password_is_different")
    assert not login.login("different_password")

# for this test we will try to create a master_password, but this time we will fall short of the requirment to save a master password into the database 
def test_create_hash_password_14_character_retuns_false(db):
    login = LoginController(db)
    assert not login.create_master_password("should_fail123")

# for this test we will create a master password, save it into the database, then try to login in with the password that we just created and saved
# and the result should come back true and allow us to login
def test_login_password_returns_true(db):
    login = LoginController(db)
    assert login.create_master_password("hashed_password_should_pass")
    assert login.login("hashed_password_should_pass")

# for this test we will try to login but without creating a master password first and just giving a random one
# the result should be that the login will return false
def test_login_with_no_saved_master_password_retuns_false(db):
    login = LoginController(db)
    assert not login.login("no_saved_password")

# for this test, we will try to login in but without creating a master password and making it so that we try to login with over the maximum amount of character allowed
def test_login_over_max_characters_returns_false(db):
    login = LoginController(db)
    assert login.create_master_password("a_valid_password")
    assert not login.login("a" * 73)

# this test will check that once we store a hashed master password, that once we call the get master hash password and try to compare it with the password we just asked the program to save
# it should return false because the saved password in the database is hashed so it is random bytes and should not contain the actual string of the password
def test_create_master_password_stores_hash_not_password(db):
    login = LoginController(db)
    assert login.create_master_password("saved_hash_password")
    assert db.get_master_hash() != "saved_hash_password"

# this test will check that when we try to create a minimum required password, that the result should return true
def test_create_master_password_with_minimum_requried_character_returns_true(db):
    login = LoginController(db)
    assert login.create_master_password("minimumamount15")

# this test will check that when we try to create a password over the max allowed character
# the result should return false
def test_create_master_password_with_more_than_the_max_allowed_returns_false(db):
    login = LoginController(db)
    assert not login.create_master_password("a" * 73)

# for this test, we will call the get_key function but with nothing in the database.
# then we will check to see that the salt actually saved in the database 
def test_get_key_saves_salt_in_database(db):
    login = LoginController(db)
    login.get_key("valid_password")
    assert len(db.get_salt()) == 16

# for this test, if we give it the same master password, then we should get the same key's back 
# this is to ensure no matter how many times the user logs in, we get the same key back so we can decipher the passwords
def test_get_key_twice_with_same_password_returns_same_key(db):
    login = LoginController(db)
    key1 = login.get_key("ssame_passwordd")
    key2 = login.get_key("ssame_passwordd")
    assert key1 == key2

# for this test we will first save the salt in the database
# then from here we will get the key with a master password and check that the key we got is equal to the key we would get
# if we just called derive_key function with our master password and salt. From here we check that the database still has our salt
# and doesn't replace it with a new salt just because we called the get_key function
def test_save_salt_then_get_key_is_still_in_database(db):
    assert db.save_salt(b"123456789")
    login = LoginController(db)
    key = login.get_key("a_valid_password")
    assert key == derive_key("a_valid_password", b"123456789")
    assert db.get_salt() == b"123456789"

# for this test we will test to see if the user makes a master_password, saves some passwords in the database, then we can change the master password successfully and encrypt our old passwords with the new master_password
def test_change_master_password_retuns_true(db):
    # first we will make a login class, passing through a memory database
    login = LoginController(db)
    # we will check that when we make our first master_password, it works fine and saves it into the database as a bcrypt
    assert login.create_master_password("master_hash_saving12")
    # then we will call the get key functin so we can make our new cipher to be able to encrypt and decrypt our new passwords to check that they can't be decrypted anymore
    cipher = Fernet(login.get_key("master_hash_saving12"))
    # we will then make a password class that takes in our old cipher and our memory database
    passwords = PasswordController(db, cipher)
    # we will insert two random sites and passwords into the database 
    assert passwords.add_password("Netflix", "SonIcBkk@3")
    assert passwords.add_password("frys", "CmPSci$5")
    # then we will call the change_master_password function, to change our master_hash, and salt, reencrypt our old passwords with the new cipher and save everything in the database
    assert login.change_master_password("master_hash_saving12", "new_password_is_valid")

    # we will test that our new master_password successfully allows us to login in and that the old one rejects
    assert login.login("new_password_is_valid")
    assert not login.login("master_hash_saving12")

    # then we will call get_all and it'll return a dict of our newly encrypted passwords
    new_passwords = db.get_all()
    # but we first check to see that our old cipher cannot encrypt our newly encrypted passwords, for this we will raise an error and make sure that the error raises with trying to decrypt with our old cipher
    with pytest.raises(InvalidToken):
        cipher.decrypt(new_passwords["Netflix"])

    # we do the same for this test, we just check both passwords to be sure
    with pytest.raises(InvalidToken):
        cipher.decrypt(new_passwords["frys"])

    # then for this test we will check that the new_cipher we get calling get_key with our new master_password and wrapping it around the Fernet calll. 
    new_cipher = Fernet(login.get_key("new_password_is_valid"))
    # then we make a new controller class variable with the new cipher and our current database 
    new_pass = PasswordController(db, new_cipher)
    # next we will get all our new encrypted passwords as a dict and save it to a variable 
    new_passwords2 = new_pass.get_all()

    # lastly we will check to see that new decryption works and we will the same passwords as before when we decrypted with the old master_password
    assert new_passwords2["Netflix"] == "SonIcBkk@3"
    assert new_passwords2["frys"] == "CmPSci$5"


# for this test we will check to see that once we make our master_password and try to change it, that if we give it a wrong current master_password it should return false
# also we check to make sure that we still are able to log in with the right current password and aren't able to log in with the new master_password
# we also check to make sure that the passwords weren't affected at all
def test_change_master_password_with_wrong_current_master_password_returns_false(db):
   # first we will make a login class, passing through a memory database
    login = LoginController(db)
    # we will check that when we make our first master_password, it works fine and saves it into the database as a bcrypt
    assert login.create_master_password("master_hash_saving12")
    # then we will call the get key functin so we can make our new cipher to be able to encrypt and decrypt our new passwords to check that they can't be decrypted anymore
    cipher = Fernet(login.get_key("master_hash_saving12"))
    # we will then make a password class that takes in our old cipher and our memory database
    passwords = PasswordController(db, cipher)
    # we will insert two random sites and passwords into the database 
    assert passwords.add_password("Netflix", "SonIcBkk@3")
    assert passwords.add_password("frys", "CmPSci$5")
    # then we will call the change_master_password function, but this time, we will pass in the wrong master_password and we should get a return false
    assert not login.change_master_password("wrong_master_password", "new_password_is_valid")
    # test that the right current master_password still allows the user to log in and that the new master_password doesn't
    assert login.login("master_hash_saving12")
    assert not login.login("new_password_is_valid")
    # also test that the passwords weren't tocuhed or changed in anyway
    assert passwords.get_all() == {"Netflix": "SonIcBkk@3", "frys": "CmPSci$5"}


# for this test we will check that when we call the change_master_password, with the right current master_password but with a invalid new master_password, we should get a return of false
# then we will check to see that we can still login with the current master_password and aren't able to log in with the new_master_password
# we also check to make sure that the passwords in the database weren't affected or changed in any way
def test_change_master_password_with_less_than_15_character_for_new_password_returns_false(db):
       # first we will make a login class, passing through a memory database
    login = LoginController(db)
    # we will check that when we make our first master_password, it works fine and saves it into the database as a bcrypt
    assert login.create_master_password("master_hash_saving12")
    # then we will call the get key functin so we can make our new cipher to be able to encrypt and decrypt our new passwords to check that they can't be decrypted anymore
    cipher = Fernet(login.get_key("master_hash_saving12"))
    # we will then make a password class that takes in our old cipher and our memory database
    passwords = PasswordController(db, cipher)
    # we will insert two random sites and passwords into the database 
    assert passwords.add_password("Netflix", "SonIcBkk@3")
    assert passwords.add_password("frys", "CmPSci$5")
    # then we will call the change_master_password function, but we will pass the right current master_password, but with the wrong new password being under 15 characters
    assert not login.change_master_password("master_hash_saving12", "invalid_pass")
    # we wil test that the new master_password will not let us log in and that the old master_password still allows us to log in
    assert not login.login("invalid_pass")
    assert login.login("master_hash_saving12")
    # also check that the passwords were not affected in any way
    assert passwords.get_all() == {"Netflix": "SonIcBkk@3", "frys": "CmPSci$5"}

    