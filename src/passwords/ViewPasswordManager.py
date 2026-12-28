import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from cryptography.fernet import Fernet
from passwords.ControlPasswordManager import generate_password

class PasswordApp(tk.Tk):
    def __init__(self, controller, login_control):
        super().__init__()
        self.controller = controller
        self.login_control = login_control
        self.title("Password Manager")
        ttk.Label(self, text="Welcome to your Password Manager\n").pack()
        self.menu_combo_box = ttk.Combobox(
            self,
            state="readonly",
            values=["Generate New Password", "Create New Password", "View Passwords", "Change Password", "Change Master Password", "Delete", "Quit"]
        )
        self.menu_combo_box.pack(pady=5)
        self.menu_combo_box.bind('<<ComboboxSelected>>', self.on_menu_select)
        self.content = ttk.Frame(self)
        self.content.pack(fill="both", expand=True)

    def clear_content(self):
        for widgets in self.content.winfo_children():
            widgets.destroy()

    def on_menu_select(self, event):
        self.clear_content()
        selected_item = self.menu_combo_box.get()

        if selected_item == "Quit":
            self.destroy()
        elif selected_item == "View Passwords":
            self.show_view()
        elif selected_item == "Generate New Password":
            self.show_generate()
        elif selected_item == "Create New Password":
            self.show_create()
        elif selected_item == "Change Password":
            self.show_change()
        elif selected_item == "Delete":
            self.show_delete()
        elif selected_item == "Change Master Password":
            self.show_change_master_password()

    def show_view(self):
        self.clear_content()
        passwords = self.controller.get_all()

        if not passwords:
            tk.Label(self.content, text="Currently Nothing Saved").pack()
            return

        for key, value, in passwords.items():
            tk.Label(self.content, text=f"Site: {key}, Password: {value}").pack()

    def show_create(self):
        self.clear_content()

        tk.Label(self.content, text="Please enter the site you would like to save your password to").pack()
        entry = tk.Entry(self.content)
        entry.pack(pady=5)

        tk.Label(self.content, text="Enter your password? It needs to be between 8 and 24 characters, one Uppercase letter, a spcial characer, and a digit").pack()
        entry2 = tk.Entry(self.content, show="*")
        entry2.pack(pady=5)

        status = ttk.Label(self.content, text="")
        status.pack(pady=5)


        def save():
            site = entry.get().strip()
            password = entry2.get()

            self.save_to_site(site, password, status)           
        

        tk.Button(self.content, text="Save", command=save).pack()



    def show_change(self):
        self.clear_content()
        passwords = list(self.controller.get_all())

        if not passwords:
            tk.Label(self.content, text="ERROR: NO SITES SAVED IN SYSTEM").pack()
            return

        tk.Label(self.content, text="Select the site you would like to change you password").pack()
        site_combo = ttk.Combobox(self.content, state="readonly", values=sorted(passwords))
        site_combo.pack(pady=5)

        tk.Label(self.content, text="Enter your new Password").pack()
        entry2 = tk.Entry(self.content, show="*")
        entry2.pack(pady=5)

        status = ttk.Label(self.content, text="")
        status.pack(pady=5)


        def change():
            site = site_combo.get()
            password = entry2.get()

            if site == "":
                status.config(text="please select a site")
                return
            
            if self.controller.change_password(site, password):
                status.config(text="Successfully changed password")
            else:
                status.config(text="Error, Please ensure password is between 8 or 24 characters, has a special character, a digit, and a uppercase letter")


        tk.Button(self.content, text="Change", command=change).pack()



    def show_generate(self):
        self.clear_content()
        
        tk.Label(self.content, text="how long would you like your password to be \n EX: 8 characters long or 24 characters long?").pack()
        site_length = tk.Entry(self.content)
        site_length.pack(pady=5)

        tk.Label(self.content, text="Enter the site you would like to save the password to").pack()
        site_entry = tk.Entry(self.content)
        site_entry.pack(pady=5)

        status = ttk.Label(self.content, text="")
        status.pack(pady=5)

        

        def generate():
            try:
                length = int(site_length.get())
            except ValueError:
                status.config(text="ERROR: PLEASE ENTER A WHOLE NUMBER")
                return
            
            site = site_entry.get().strip()
            new_password = generate_password(length)
            
            self.save_to_site(site, new_password, status)
            
        tk.Button(self.content, text="Generate", command=generate).pack()

    def show_delete(self):
        self.clear_content()
        sites = list(self.controller.get_all())

        if not sites:
            tk.Label(self.content, text="Nothing currently Saved").pack()
            return
        

        tk.Label(self.content, text="Please Select the Site you would like to Delete: ").pack()
        sites_combo = ttk.Combobox(
            self.content,
            state = "readonly",
            values=sorted(sites)
        )
        sites_combo.pack(pady=5)

        status = ttk.Label(self.content, text="")
        status.pack(pady=5)

        def delete():
            site = sites_combo.get()
            if site == "":
                status.config(text="ERROR PLEASE SELECT A SITE")
                return

            if self.controller.delete_site(site):
                status.config(text="Successfully deleted Site off your list")
                self.show_delete()
                return
            
            status.config(text="ERROR SITE NOT FOUND")


        tk.Button(self.content, text="Delete", command=delete).pack()

    def show_change_master_password(self):
        self.clear_content()
        tk.Label(self.content, text="Please enter Your current password!").pack()
        entry = tk.Entry(self.content, show="*")
        entry.pack(pady=5)
        tk.Label(self.content, text="Please Enter your New Master Password, it must be between 15 and 72 characters long").pack()
        entry2 = tk.Entry(self.content, show="*")
        entry2.pack()
        tk.Label(self.content, text="Confirm your new Master Password").pack()
        entry3 = tk.Entry(self.content, show="*")
        entry3.pack(pady=5)

        status = tk.Label(self.content, text="")
        status.pack()

        def change():
            old_master_password = entry.get()
            new_master_password = entry2.get()
            confirm_master_password = entry3.get()

            if new_master_password != confirm_master_password:
                status.config(text="Error, New Master Passwords don't match, Please try again")
                return

            if old_master_password == "" or new_master_password == "":  
                status.config(text="Error, Please enter current master Password and Enter your New master password")
                return

            if not self.login_control.login(old_master_password):
                status.config(text="Error, Current Master Password is wrong, Please try again")
                return

            success = self.login_control.change_master_password(old_master_password, new_master_password)

            if not success:
                status.config(text="Error, Length of the new Master Password must be between 15 and 72 character long")
                return

            self.controller.cipher = Fernet(self.login_control.get_key(new_master_password))
            status.config(text="Successfully saved your new Master Password")


        tk.Button(self.content, text="Change", command=change).pack()


    def save_to_site(self, site, password, status):
        if site == "":
            status.config(text="ERROR: PLEASE ENTER A SITE")
            return
        
        if site in self.controller.get_all():
            if not messagebox.askyesno("Overwrite?", f"{site} already has a password. Replace it?"):
                status.config(text="Existing Site password has not been overwritten!")
                return
            else:
                ok = self.controller.change_password(site, password)
        else:
            ok = self.controller.add_password(site, password)

        if ok:
            status.config(text="Successfully saved password to site")
        else:
            status.config(text="ERROR: Password must be between 8 or 24 characters long, have a special character, a number, and a uppercase character")  
        