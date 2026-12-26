# must import the library that allows us to connect to a database and make sql queriey's as well
import sqlite3

# make a class so it's easier to call to 
class PasswordDatabase:
    # we use path because in one file we will call it with :memory: to do some tests
    def __init__(self, path):
        # connect to the file that has all of our data 
        self.conn = sqlite3.connect(path)
        # check to see if the table already exist, if it does we connect to it, if it doesn't then we just make a new table
        self.conn.execute("""CREATE TABLE IF NOT EXISTS passwords (
            site TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL)
        """)
        # at the end of every sql INSERT UPDATE OR DELETE query we must always commit our change
        self.conn.commit()

        # we will create a new table, but this time this will just be for the hash passwords
        # we have an id integer of only one because there can't be a second row with another password
        self.conn.execute(""" CREATE TABLE IF NOT EXISTS master_password(
            id INTEGER PRIMARY KEY CHECK (id = 1),
            master_hash TEXT NOT NULL)
        """)

        self.conn.commit()

    # this is a function that will allow us to enter data into our table of passwords
    def insert(self, site: str, password: str) -> bool:
        try:
            # we use "?" as placeholder because it helps prevent sql injections, learned this in CSE 365 class. 
            self.conn.execute("INSERT INTO passwords (site, password) VALUES (?, ?)", (site, password))
            self.conn.commit()
        # we have this except block to just check to see if the site already exist and doesn't make a duplicate
        except sqlite3.IntegrityError:
            return False
        else:
            return True

    # this function is to return all of our data for our database 
    def get_all(self) -> dict:
        res = self.conn.execute("SELECT site, password FROM passwords")
        # we return it as a dict since that is what our controller is doing and what our view is showing
        return dict(res.fetchall())

    # this function is to update something in our current database
    def update(self, site: str, password: str) -> bool:
        res = self.conn.execute("UPDATE passwords SET password = ? WHERE site = ?", (password, site))
        self.conn.commit()

        # this check is to see if this site is missing, if it is we return false
        if res.rowcount == 0:
            return False
        # we return true if we had no issues and have successfully updated the database
        return True

    #add a delete so the user can delete a password and site altogether
    def delete(self, site: str) -> bool:
        res = self.conn.execute("DELETE FROM passwords WHERE site = ?", (site,))
        self.conn.commit()

        if res.rowcount == 0:
            return False
        
        return True

    # this function will use the master_password table and insert the master password with an id of 1
    def save_master_hash(self, master_hash: str) -> bool:
        # we will try to execute the sql query and see if there isn't already a password inside
        try:
            self.conn.execute("INSERT INTO master_password (id, master_hash) VALUES (?,?)", (1, master_hash))
            self.conn.commit()
        # if there already is a password, we will raise an error and return false
        except sqlite3.IntegrityError:
            return False
        # if there isn't a password we will return True and save the master password inside the table
        else:
            return True

    # this function will retrieve the master password
    def get_master_hash(self):
        res = self.conn.execute("SELECT master_hash FROM master_password")
        row = res.fetchone()

        # this checks to see if there even is a row with a master password already saved
        # if not we will return None, meaning there is not a master password saved in the database
        if row is None:
            return None
        # if there is, we will return the password, but as a string and not as a tuple
        return row[0]

    #close the database safely
    def close(self):
        self.conn.close()
        