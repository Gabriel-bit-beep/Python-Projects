# importing the necessary libraries to begin testing
import pytest
from passwords.ControlPasswordManager import PasswordController, is_valid_password, generate_password
from database.database import PasswordDatabase
from cryptography.fernet import Fernet

# add a fixed controller function that allows us to test the class seperatly without any left over from other tests
@pytest.fixture
def controller():
    key = Fernet.generate_key()
    cipher = Fernet(key)
    db = PasswordDatabase(":memory:")
    control = PasswordController(db, cipher)
    yield control
    db.close()

# checking to make sure that the tests are actually empty when we don't add anything
def test_get_all_starts_empty(controller):
    assert controller.get_all() == {}

# making sure that the randomly generated password function actually makes valid passwords, so we check 100 times
def test_generate_password_are_always_valid():
    for _ in range(100):
        assert is_valid_password(generate_password())

# we check to make sure that if we add a valid password, such as 8 a's and a site, we know that it should show up in our dict
def test_valid_add_password(controller):
    assert controller.add_password("Arby's", "aBc1ef1!")
    assert controller.get_all() == {"Arby's": "aBc1ef1!"}

# we check to make sure that once we added a valid password to a site in our dict, that we try to override 
# the site with a different password, the function should check to see that the site already has a password and return false
# also we check to make sure that the old password doesn't get overwritten 
def test_same_site_twice_is_false(controller):
    controller.add_password("Chrome", "aBc1ef1!")
    assert not controller.add_password("Chrome", "BB12#ccd")
    assert controller.get_all() == {"Chrome" : "aBc1ef1!"}

# this test just checks that a site isn't added to the dictonary yet so we can't change a password for a site that isn't added
# then we check to see that the overall dictionary isn't changed at all
def test_change_password_on_missing_site_is_false(controller):
    assert not controller.change_password("Netflix", "aBc1ef1!")
    assert controller.get_all() == {}

# we check to see that once there is a valid password and site added to the dictonary
# that when we try to change the password with an invalid password
# we should get a return value of False because it's not valid
# then we go back and check to make sure that the original site and password aren't changed
def test_change_password_with_invalid_password_is_false(controller):
    controller.add_password("Apple", "aBc1efs!")
    assert not controller.change_password("Apple", "aaab")
    assert controller.get_all() == {"Apple": "aBc1efs!"}

# this test we just make sure that a valid password and site can be succesfully changed with a valid original site and a 
# valid password
# then we check to make sure that the new password is saved in the dictonary 
def test_change_password_is_valid(controller):
    controller.add_password("Best_Buy", "mm!@1Gggd")
    assert controller.change_password("Best_Buy", "aBc1ef1!")
    assert controller.get_all() == {"Best_Buy": "aBc1ef1!"}

# this is a built in tool in the pytest library
# what this does is just allows us to make a tuple with a password and expected value
# which makes it easier for us to test multiple passwords and check that they return true or false
@pytest.mark.parametrize("password, expected", [
    ("a" * 7, False),
    ("1111 555", False),
    ("aBc21efs!", True),
    ("BBBllk@#!asfCDs@weghty1h", True),
    ("a" * 25, False),
    ("\"" + "a" * 7, False),
    ("aaaaaA!@#1$", True),
    ("Abfrggrt%l", False),
    ("12cveDefgKl", False),
    ("980&*cdvrgth", False)
])
def test_valid_passwords(password, expected):
    assert is_valid_password(password) == expected

# this is testing to make sure that the original dictionary isn't changed when we call it and mess with it by adding stuff 
def test_get_all_function_change_doesnt_affect_original(controller):
    controller.add_password("Walmart", "aBc1efs!")
    test = controller.get_all()
    test["canes"] = "1" * 8
    assert len(controller.get_all()) == 1

def test_empty_site_is_invalid(controller):
    assert not controller.add_password("", "aBc1ef1!")
    assert not controller.get_all()

def test_delete_is_working(controller):
    controller.add_password("Netflix", "SoniBoo1!")
    assert controller.delete_site("Netflix")
    assert controller.get_all() == {}

def test_delete_missing_site_returns_false(controller):
    assert not controller.delete_site("Walmart")
    assert controller.get_all() == {}

def test_add_password_stores_encrypted_value(controller):
    controller.add_password("Hulu", "CMPsci#4")
    value = controller.db.get_all()
    assert value["Hulu"] != "CMPsci#4"

def test_change_password_stores_encrypted_value(controller):
    controller.add_password("Hulu", "CMPsci#4")
    assert controller.change_password("Hulu", "SoNiboom!4")
    value = controller.db.get_all()
    assert value["Hulu"] != "SoNiboom!4"

def test_add_password_with_invalid_string_returns_false(controller):
    assert not controller.add_password("Best", "aaab")
    assert controller.get_all() == {}

