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

    #close the database safely
    def close(self):
        self.conn.close()
        