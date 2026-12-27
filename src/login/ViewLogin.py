import tkinter as tk
from tkinter import ttk
from login.ControlLogin import LoginController

# first we will make a class for the login screen so someone can login with there master password or create one if its there first time
class LoginWindow(tk.Tk):
    def __init__(self, login_control):
        super().__init__()
        self.login_control = login_control
        self.logged_in = False
        self.key = None
        self.title("Login Page")
        if self.login_control.is_first_time():
            self.show_create_master_password()
        else:
            self.show_login()

    # this function will just make the label and input box, with the button. then whatever the user types into the input box then clicks login 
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
                entry.delete(0, tk.END)
                return

            # this is used to save the key we get from our master password and our randomly generated salt
            self.key = self.login_control.get_key(user_password)
            # if it passes the login checker then we will set logged_in to true and then destroy the window 
            self.logged_in = True
            self.destroy()

        tk.Button(self, text="Login", command=login).pack()

    # this function will allow the user to create their master password, first we will add a label telling them the requirments, and then make trwo entrys so that the password they choice 
    # is correct and not something they mistyped by accident 
    def show_create_master_password(self):
        tk.Label(self, text="Welcome, Please Create a Master Password. It must be between 15 and 72 characters").pack()
        entry = tk.Entry(self, show="*")
        entry.pack()
        tk.Label(self, text="Confirm your password").pack()
        entry2 = tk.Entry(self, show="*")
        entry2.pack()

        status = tk.Label(self, text="")
        status.pack()

        # this helped function will check the that the user typed the correct password, then we wil pass it to the controller to check that its the correct length
        # then if it returns false, we show the user an error message and then return. if its true then we will set logged in to true and destroy the window 
        def create():
            password = entry.get()
            confirm_password = entry2.get()

            if password != confirm_password:
                status.config(text="Error: Passwords do not match")
                return
            
            success = self.login_control.create_master_password(password)

            if not success:
                status.config(text="Error, password must be between 15 and 72 characters")
                return

            # this is used to save the key we get from our master password and our randomly generated salt
            self.key = self.login_control.get_key(password)
            self.logged_in = True
            self.destroy()

        tk.Button(self, text="Create", command=create).pack()
    