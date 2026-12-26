from login.master_password import hash_master_password, check_master_password

# this test just checks that if we call the function to hash our password
# if we try to call the checkers with the original password, will it pass, and it will
def test_hash_password_with_real_password_returns_true():
    hashed_password = hash_master_password("SoniBo1@$")
    assert check_master_password("SoniBo1@$", hashed_password)

# this test will call the function and salt and hash a password 
# from here we will call the checker with the hashed password, with a different password and it should return false
def test_hash_password_with_fake_password_returns_false():
    hashed_password = hash_master_password("ComPSI1@#")
    assert not check_master_password("SoniBO#112@", hashed_password)

# this test just checks that if we hash and salt the same password twice,
# the hashes should be different and not be the same and the check returns false
def test_two_different_hashes_return_false():
    hash_password1 = hash_master_password("ComPSI1@#")
    hash_password2 = hash_master_password("ComPSI1@#")
    assert not hash_password1 == hash_password2