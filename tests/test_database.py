import pytest
from database.database import PasswordDatabase
import sqlite3

@pytest.fixture
def db():
    db = PasswordDatabase(":memory:")
    yield db
    db.close()

# basic test to see that the start of the table doesn't have any data saved already
def test_get_all_is_valid(db):
    assert db.get_all() == {}

# checking to see that the insert and get_all fuctions work and we see a site with a password in the database
def test_insert_is_valid(db):
    assert db.insert("Netflix", "aBc!1234")
    assert db.get_all() == {"Netflix" : "aBc!1234"}

# we are checking that the unique site works as intented, there cannot be two site's with the same name
# so this should return false and the password shouldn't update
def test_insert_duplicate_site_returns_false(db):
    db.insert("Netflix", "abC!1234")
    assert not db.insert("Netflix", "abC!!!234")
    assert db.get_all() == {"Netflix" : "abC!1234"}

# this is checking to make sure that the update function is working in the database
# so we insert a valid site and password and then change the password, then check to see that the database changed the sites password
def test_update_is_valid(db):
    db.insert("Target", "12345%Bx")
    assert db.update("Target", "SonBooz!2")
    assert db.get_all() == {"Target" : "SonBooz!2"}

# this is testing to see that if we update one site, it works correctly but it doesn't change any other sites by accident
def test_update_changes_only_one_site(db):
    db.insert("Walmart", "SonBooz!2")
    db.insert("Target", "12345%Bx")
    assert db.update("Target", "BoomSooo!2")
    assert db.get_all()["Target"] == "BoomSooo!2"
    assert db.get_all()["Walmart"] == "SonBooz!2"

# this checks to see that if there isn't a site in the database, that the database class returns false 
# meaning nothing got updated
def test_missing_site_returns_false(db):
    assert not db.update("TjMax", "1234567!QB")
    assert db.get_all() == {}

# we check to see that if there is a valid site and password in the database
# once the user choices to delete it, the site is no longer saved in the database 
def test_delete_is_valid(db):
    db.insert("Fry's", "CompSi!2")
    assert db.delete("Fry's")
    assert db.get_all() == {}

# this is testing that if we try to delete a site that's not in the database, it should return false
# and anything that is already in the database should be left alone and not change. 
def test_delete_is_invalid(db):
    db.insert("WingStop", "Nooo!@344")
    assert not db.delete("ToyRUS")
    assert db.get_all() == {"WingStop" : "Nooo!@344"}

# this test just checks that if we delete one site, the other sites are still in the table unchanged 
def test_delete_one_site_check_other_still_there(db):
    db.insert("Chiptole", "CHI!234F")
    db.insert("Best_buy", "BBF2br56(")
    assert db.delete("Best_buy")
    assert db.get_all() == {"Chiptole" : "CHI!234F"}

# this test checks that after we successfully deleted a site, 
# we reinsert it back to the table and we don't get an error message or a return of false
def test_delete_site_then_reinsert_same_site(db):
    db.insert("Chiptole", "CHI!234F")
    assert db.delete("Chiptole")
    assert db.get_all() == {}
    assert db.insert("Chiptole", "CHI!234F")
    assert db.get_all() == {"Chiptole": "CHI!234F"}

# this test will just test that the database master password table returns empty if we haven't put anything in
def test_master_password_table_get_master_hash_return_None(db):
    assert db.get_master_hash() is None

# this test will test to ensure that the password we save in the database, will return the same string when we call the function get_master_hash
def test_master_password_table_saved_hash_comes_back_same(db):
    db.save_master_hash("fake_master_password")
    assert db.get_master_hash() == "fake_master_password"

# this function will test that if we try to insert two different passwords in the master_password database, that it should return false
# and also it shouldn't replace the old hash master password already in the database
def test_master_password_table_save_two_master_password_returns_false(db):
    db.save_master_hash("fake_master_password")
    assert not db.save_master_hash("second_master_password")
    assert db.get_master_hash() == "fake_master_password"

# for this test we are just checking that the table we made doesn't have anything saved
def test_get_salt_returns_None(db):
    assert db.get_salt() is None

# this test is checking that if we save raw bytes to the table, it'll actually save these raw bytes and then when we call get_salt, it returns those exact bytes that we saved 
def test_save_salt_then_get_salt_returns_true(db):
    assert db.save_salt(b"123456789")
    assert db.get_salt() == b"123456789"

# for this test, we randomn bytes into the table, then we trying saving another random bytes, which should return false and not allow us to do this since we already have something
# saved in the table. next thing that we should do is test that the original bytes didnt get overwritten. 
def test_save_second_salt_returns_false_and_doesnt_override_already_saved_salt(db):
    db.save_salt(b"abcdefghijkl")
    assert db.save_salt(b"123456789") is False
    assert db.get_salt() == b"abcdefghijkl"

# this test just checks that if we have passwords, sites, master_hash, and salt in the database and then call the change_master
# that it should be able to save the new passwords, but also change the salt and master_hash tables with new values and check that
# they saved correctly
def test_change_master_changes_master_hash_salt_and_saves_new_passwords(db):
    assert db.insert("Netflix", "valid_password")
    assert db.insert("best_buy", "second_valid_password")
    assert db.save_master_hash("hash_123456789")
    assert db.save_salt(b"abcdefghijk")

    passwords = {"Netflix": "new_password", "best_buy": "new_second_valid_password"}

    db.change_master(passwords, "new_hash_34456", b"new_salt44523")
    assert db.get_salt() == b"new_salt44523"
    assert db.get_master_hash() == "new_hash_34456"
    assert db.get_all()["Netflix"] == "new_password"
    assert db.get_all()["best_buy"] == "new_second_valid_password"

# for this function, it will test that once we have passwords, salt, and saved hash already in the database,
# that when we try to call the function with new passwords and salt but with no master_hash, we should get an error and nothing
# in the database should change
def test_change_master_fails_halfway_and_nothing_saves_in_database(db):
    assert db.insert("Netflix", "valid_password")
    assert db.insert("best_buy", "second_valid_password")
    assert db.save_master_hash("hash_123456789")
    assert db.save_salt(b"abcdefghijk")

    passwords = {"Netflix": "new_password", "best_buy": "new_second_valid_password"}
    with pytest.raises(sqlite3.IntegrityError):
        db.change_master(passwords, None, b"new_salt12345")

    assert db.get_salt() == b"abcdefghijk"
    assert db.get_master_hash() == "hash_123456789"
    assert db.get_all()["Netflix"] == "valid_password"
    assert db.get_all()["best_buy"] == "second_valid_password"

