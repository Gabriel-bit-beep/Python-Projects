import tkinter as tk
from tkinter import ttk
from ControlPasswordManager import PasswordController, generate_password
from tkinter import messagebox

class PasswordApp(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.title("Password Manager")
        ttk.Label(self, text="Welcome to your Password Manager\n").pack()
        self.menu_combo_box = ttk.Combobox(
            self,
            state="readonly",
            values=["Generate New Password", "Create New Password", "View Passwords", "Change Passwords", "Quit"]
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
            self.generatePassUI()

    def show_view(self):
        self.clear_content()
        passwords = self.controller.get_all()

        if not passwords:
            tk.Label(self.content, text="Currently Nothing Saved").pack()
            return

        for key, value, in passwords.items():
            tk.Label(self.content, text=f"Site: {key}, Password: {value}").pack()

    def generatePassUI(self):
        tk.Label(self.content, text="how long would you like your password to be \n EX: 8 characters long or 24 characters long?").pack()
        entry = tk.Entry(self.content)
        entry.pack(pady=5)

        tk.Label(self.content, text="Enter the site you would like to save the password to").pack()
        entry2 = tk.Entry(self.content)
        entry2.pack(pady=5)

        status = ttk.Label(self.content, text="")
        status.pack(pady=5)

        def generate():
            try:
                length = int(entry.get())
            except ValueError:
                status.config(text="ERROR: PLEASE ENTER A WHOLE NUMBER")
                return
                
            
            site = entry2.get().strip()
            new_password = generate_password(length)

            if site == "":
                status.config(text="Please Enter a Site")
                return
            
            if site in self.controller.get_all():
                if not messagebox.askyesno("Overwrite?", f"{site} already has a password. Replace it?"):
                    status.config(text="Existing Site password has not been overwritten!")
                    return
                else:
                    ok = self.controller.change_password(site, new_password)
            else:
                ok = self.controller.add_password(site, new_password)

            if ok:
                status.config(text="Successfully saved password to site")
            else:
                status.config(text="ERROR: INVALID LENGTH TRY AGAIN")
            
        tk.Button(self.content, text="Generate", command=generate).pack()
        


if __name__ == "__main__":
    app = PasswordApp(PasswordController())
    app.mainloop()
