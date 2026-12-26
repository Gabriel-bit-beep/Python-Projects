import pytest
from database.database import PasswordDatabase
from login.ControlLogin import LoginController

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