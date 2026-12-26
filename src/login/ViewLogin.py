import tkinter as tk
from tkinter import ttk

# first we will make a class for the login screen so someone can login with there master password or create one if its there first time
class LoginWindow(tk.Tk):
    def __init__(self, login_control):
        super().__init__()
        self.login_control = login_control
        self.logged_in = False
        self.title("Login Page")
        self.show_login()

    # this class will just make the label and input box, with the button. then whatever the user types into the input box then clicks login 
    def show_login(self):
        ttk.Label(self, text="Please enter your password").pack()
        entry = tk.Entry(self, show="*")
        entry.pack()
        status = tk.Label(self, text="")
        status.pack()

        # the function login will get the input from the userr, then pass it through the control login checker function, and we will save the return bool value in a varaible
        # then we will check to see if it's false, if it is then we will tell the user to try again.
        def login():   
            user_password = entry.get()
            success = self.login_control.login(user_password)

            if not success:
                status.config(text="Error: Incorrect password, please try again")
                return
            # if it passes the login checker then we will set logged_in to true and then destroy the window 
            self.logged_in = True
            self.destroy()

        tk.Button(self, text="Login", command=login).pack()
    