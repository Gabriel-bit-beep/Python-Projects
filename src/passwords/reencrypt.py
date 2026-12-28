
# this function takes all the old passwords that have been locked, decrypt them with the old_cipher,
# then once they decypt the passwords we will save them into a new dict with encryption of the new cipher.
# it doesn't save to the database, so if it fails to unlock one password, nothing get's saved
def reencrypt_all(passwords, old_cipher, new_cipher):
    results = {}

    for site, old_password in passwords.items():
        decrypted_password = old_cipher.decrypt(old_password).decode()
        results[site] = new_cipher.encrypt(decrypted_password.encode()).decode()

    return results
