import tkinter as tk
from tkinter import messagebox
from mysql.connector import Error

import database
from login_page import LoginPage
from register_page import RegisterPage
from customer_dashboard import CustomerDashboard
from driver_dashboard import DriverDashboard
from admin_dashboard import AdminDashboard


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Taxi Booking System")
        self.geometry("1100x700")
        self.minsize(950, 640)      # smallest size so the form never gets cut off

        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)
        self.current = None
        self.show_login()

    def _show(self, page_class, **kwargs):
        if self.current:
            self.current.destroy()
        self.current = page_class(self.container, self, **kwargs)
        self.current.pack(fill="both", expand=True)

    def show_login(self):
        self._show(LoginPage)

    def show_register(self):
        self._show(RegisterPage)

    def show_dashboard(self, role, user):
        pages = {"customer": CustomerDashboard,
                 "driver": DriverDashboard,
                 "admin": AdminDashboard}
        self._show(pages[role], user=user)


if __name__ == "__main__":
    try:
        database.ensure_default_admin()
    except Error as e:
        messagebox.showerror(
            "Database error",
            f"Could not connect to MySQL.\nCheck your password in database.py "
            f"and that the SQL script has been run.\n\n{e}")
        raise SystemExit

    App().mainloop()
