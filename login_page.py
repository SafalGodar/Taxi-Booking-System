import os
import tkinter as tk
from tkinter import messagebox
from mysql.connector import Error

import styles as st
import database
from image_handler import load_image
from validators import validate_email, validate_password

REMEMBER_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "remember.txt")


class LoginPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=st.BG)
        self.controller = controller
        self.role = tk.StringVar(value="customer")
        self.remember = tk.BooleanVar(value=False)

        # ---- Left column: image ----
        self.banner = load_image("taxi_banner.png", (420, 640))
        tk.Label(self, image=self.banner, bd=0).pack(side="left", fill="y")

        # ---- Right column: form ----
        right = tk.Frame(self, bg=st.BG)
        right.pack(side="left", fill="both", expand=True)
        card = tk.Frame(right, bg=st.WHITE, highlightbackground="#d5dff0", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=480, height=560)

        # Tabs
        tabs = tk.Frame(card, bg=st.WHITE)
        tabs.pack(fill="x")
        tk.Button(tabs, text="Login", bg=st.NAVY, fg="white", relief="flat", bd=0,
                  font=("Segoe UI", 12, "bold"), pady=12).pack(side="left", fill="x", expand=True)
        tk.Button(tabs, text="Register", bg=st.WHITE, fg=st.TEXT, relief="flat", bd=0,
                  font=("Segoe UI", 12, "bold"), pady=12, cursor="hand2",
                  command=controller.show_register).pack(side="left", fill="x", expand=True)
        tk.Frame(card, bg=st.BLUE, height=3).pack(fill="x")

        body = tk.Frame(card, bg=st.WHITE)
        body.pack(fill="both", expand=True, padx=30, pady=14)

        tk.Label(body, text="Welcome Back!", bg=st.WHITE, fg=st.TEXT,
                 font=("Segoe UI", 20, "bold")).pack()
        tk.Label(body, text="Login to continue with Taxi Booking System", bg=st.WHITE,
                 fg=st.MUTED, font=("Segoe UI", 10)).pack(pady=(0, 10))

        # Role selector
        tk.Label(body, text="Select Role:", bg=st.WHITE, fg=st.TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        role_row = tk.Frame(body, bg=st.WHITE)
        role_row.pack(fill="x", pady=6)
        self.role_buttons = {}
        for key, label in (("customer", "Customer"), ("driver", "Driver"), ("admin", "Admin")):
            b = tk.Button(role_row, text=label, font=("Segoe UI", 10, "bold"), relief="solid",
                          bd=1, cursor="hand2", pady=8,
                          command=lambda k=key: self.select_role(k))
            b.pack(side="left", fill="x", expand=True, padx=3)
            self.role_buttons[key] = b
        self.select_role("customer")

        # Fields
        box, self.email = st.labeled_entry(body, "Email Address")
        box.pack(fill="x", pady=4)
        box, self.password = st.labeled_entry(body, "Password", show="*")
        box.pack(fill="x", pady=4)

        options = tk.Frame(body, bg=st.WHITE)
        options.pack(fill="x", pady=2)
        tk.Checkbutton(options, text="Remember Me", variable=self.remember, bg=st.WHITE,
                       activebackground=st.WHITE, font=("Segoe UI", 10)).pack(side="left")
        tk.Checkbutton(options, text="Show password", bg=st.WHITE, activebackground=st.WHITE,
                       font=("Segoe UI", 10), command=self.toggle_password).pack(side="right")
        self.show_pw = False

        forgot = tk.Label(body, text="Forgot Password?", bg=st.WHITE, fg=st.BLUE,
                          font=("Segoe UI", 10, "bold"), cursor="hand2")
        forgot.pack(anchor="e")
        forgot.bind("<Button-1>", lambda e: messagebox.showinfo(
            "Forgot Password", "Please contact the admin to reset your password."))

        st.primary_button(body, "Login", self.do_login).pack(fill="x", pady=(10, 4))

        bottom = tk.Frame(body, bg=st.WHITE)
        bottom.pack(pady=6)
        tk.Label(bottom, text="Don't have an account?", bg=st.WHITE,
                 font=("Segoe UI", 10)).pack(side="left")
        link = tk.Label(bottom, text=" Register Now", bg=st.WHITE, fg=st.BLUE,
                        font=("Segoe UI", 10, "bold"), cursor="hand2")
        link.pack(side="left")
        link.bind("<Button-1>", lambda e: controller.show_register())

        self.load_remembered()

    # ---- helpers ----
    def select_role(self, key):
        self.role.set(key)
        for k, b in self.role_buttons.items():
            if k == key:
                b.config(bg="#dbe9ff", fg=st.BLUE)
            else:
                b.config(bg=st.WHITE, fg=st.TEXT)

    def toggle_password(self):
        self.show_pw = not self.show_pw
        self.password.config(show="" if self.show_pw else "*")

    def load_remembered(self):
        if os.path.exists(REMEMBER_FILE):
            with open(REMEMBER_FILE) as f:
                email = f.read().strip()
            if email:
                self.email.insert(0, email)
                self.remember.set(True)

    def save_remembered(self, email):
        if self.remember.get():
            with open(REMEMBER_FILE, "w") as f:
                f.write(email)
        elif os.path.exists(REMEMBER_FILE):
            os.remove(REMEMBER_FILE)

    # ---- login ----
    def do_login(self):
        email = self.email.get().strip().lower()
        password = self.password.get()

        error = validate_email(email) or validate_password(password)
        if error:
            messagebox.showwarning("Invalid input", error)
            return

        role = self.role.get()
        try:
            user = database.login_user(role, email, password)
        except Error as e:
            messagebox.showerror("Database error", f"Could not connect to MySQL.\n\n{e}")
            return

        if not user:
            messagebox.showerror("Login failed", f"Wrong email or password for {role}.")
            return

        self.save_remembered(email)
        self.controller.show_dashboard(role, user)
