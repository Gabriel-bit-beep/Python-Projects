# this is the logic for the login oage, checking the username and password to ensure it's correct

# this is where we will store the username and password for the different users in the website
users = {}

# will have a function to go through the users string and check to ensure it is a valid email.
def checkEmail(userEmail):
    # check to make sure that the user's email contains at least one @ symbol
    if userEmail.count('@') != 1:
        return False
    
    # we will split the users string into two different parts, the string before the @ and after the @
    local, domain = userEmail.split('@')

    # check to make sure that there is at least some characters after the @ and before the @
    if len(local) == 0 or len(domain) == 0:
        return False
    # checks to ensure that the gmail as a domain 
    if '.' not in userEmail:
        return False;

    # we have a list of valid special characters that counts an email to still be valid
    validExtras = ['_', '-', '.', '+']
    for i in range(len(userEmail)):
        if not ((userEmail[i] >= 'A' and userEmail[i] <= 'Z') or
                (userEmail[i] >= 'a' and userEmail[i] <= 'z') or
                (userEmail[i] >= '0' and userEmail[i] <= '9') or
                (userEmail[i] == '@' or userEmail[i] in validExtras)): 
            return False
    # if it passes all these checks, then its a valid email and can return true
    return True


def checkUser(userName):
    if len(userName) == 0:
        return False
    
    if len(userName) < 8 and len(userName) > 30:
        return False
    
    invalidChar = ['@', '\'\'', '/', '.', '{', '}', '[', ']']
    for i in range(len(userName)):
        if userName[i] in invalidChar:
            return False
        
    return True


def checkPassword(saved, password):
    specialChar = '!@#$%^&*()'
    if len(password) < 8 or len(password) > 24:
        return False
    for i in range(len(password)):
        if password[i] in specialChar:
            return True
    return False

def addUser(userName, Password):
    global users
    users = [userName, Password]


