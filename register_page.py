import tkinter as tk
from tkinter import messagebox
from mysql.connector import Error

import styles as st
import database
from image_handler import load_image
from validators import (validate_name, validate_email, validate_phone,
                        validate_password, validate_required)


class RegisterPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=st.BG)
        self.controller = controller
        self.role = tk.StringVar(value="customer")
        self.entries = {}

        # ---- Left column: image ----
        self.banner = load_image("taxi_banner.png", (420, 640))
        tk.Label(self, image=self.banner, bd=0).pack(side="left", fill="y")

        # ---- Right column ----
        right = tk.Frame(self, bg=st.BG)
        right.pack(side="left", fill="both", expand=True)
        card = tk.Frame(right, bg=st.WHITE, highlightbackground="#d5dff0", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=520, height=580)

        tabs = tk.Frame(card, bg=st.WHITE)
        tabs.pack(fill="x")
        tk.Button(tabs, text="Login", bg=st.WHITE, fg=st.TEXT, relief="flat", bd=0,
                  font=("Segoe UI", 12, "bold"), pady=12, cursor="hand2",
                  command=controller.show_login).pack(side="left", fill="x", expand=True)
        tk.Button(tabs, text="Register", bg=st.NAVY, fg="white", relief="flat", bd=0,
                  font=("Segoe UI", 12, "bold"), pady=12).pack(side="left", fill="x", expand=True)
        tk.Frame(card, bg=st.BLUE, height=3).pack(fill="x")

        body = tk.Frame(card, bg=st.WHITE)
        body.pack(fill="both", expand=True, padx=28, pady=12)

        tk.Label(body, text="Create Your Account", bg=st.WHITE, fg=st.TEXT,
                 font=("Segoe UI", 20, "bold")).pack()
        tk.Label(body, text="Register as a customer or a driver", bg=st.WHITE,
                 fg=st.MUTED, font=("Segoe UI", 10)).pack(pady=(0, 8))

        role_row = tk.Frame(body, bg=st.WHITE)
        role_row.pack(fill="x", pady=4)
        self.role_buttons = {}
        for key, label in (("customer", "Customer"), ("driver", "Driver")):
            b = tk.Button(role_row, text=label, font=("Segoe UI", 10, "bold"), relief="solid",
                          bd=1, cursor="hand2", pady=8,
                          command=lambda k=key: self.select_role(k))
            b.pack(side="left", fill="x", expand=True, padx=3)
            self.role_buttons[key] = b

        self.fields_frame = tk.Frame(body, bg=st.WHITE)
        self.fields_frame.pack(fill="x", pady=6)

        st.primary_button(body, "Create Account", self.do_register).pack(fill="x", pady=(8, 4))

        bottom = tk.Frame(body, bg=st.WHITE)
        bottom.pack(pady=4)
        tk.Label(bottom, text="Already have an account?", bg=st.WHITE,
                 font=("Segoe UI", 10)).pack(side="left")
        link = tk.Label(bottom, text=" Login", bg=st.WHITE, fg=st.BLUE,
                        font=("Segoe UI", 10, "bold"), cursor="hand2")
        link.pack(side="left")
        link.bind("<Button-1>", lambda e: controller.show_login())

        self.select_role("customer")

    def select_role(self, key):
        self.role.set(key)
        for k, b in self.role_buttons.items():
            b.config(bg="#dbe9ff" if k == key else st.WHITE,
                     fg=st.BLUE if k == key else st.TEXT)
        self.build_fields()

    def build_fields(self):
        for w in self.fields_frame.winfo_children():
            w.destroy()
        self.entries = {}

        fields = [("name", "Full Name", None), ("email", "Email Address", None),
                  ("phone", "Phone Number", None), ("password", "Password", "*"),
                  ("confirm", "Confirm Password", "*")]
        if self.role.get() == "driver":
            fields += [("license", "License Number", None),
                       ("vehicle_no", "Vehicle Number", None),
                       ("vehicle_model", "Vehicle Model", None)]

        self.fields_frame.columnconfigure((0, 1), weight=1)
        for i, (key, label, show) in enumerate(fields):
            box, entry = st.labeled_entry(self.fields_frame, label, show)
            box.grid(row=i // 2, column=i % 2, sticky="ew", padx=5, pady=4)
            self.entries[key] = entry

    def get(self, key):
        return self.entries[key].get().strip()

    def do_register(self):
        name, email, phone = self.get("name"), self.get("email").lower(), self.get("phone")
        password = self.entries["password"].get()
        confirm = self.entries["confirm"].get()
        role = self.role.get()

        error = (validate_name(name) or validate_email(email) or validate_phone(phone)
                 or validate_password(password))
        if not error and password != confirm:
            error = "Passwords do not match"
        if not error and role == "driver":
            error = (validate_required(self.get("license"), "License number", 5)
                     or validate_required(self.get("vehicle_no"), "Vehicle number", 3)
                     or validate_required(self.get("vehicle_model"), "Vehicle model", 2))
        if error:
            messagebox.showwarning("Invalid input", error)
            return

        try:
            if role == "customer":
                ok, msg = database.register_customer(name, email, phone, password)
            else:
                ok, msg = database.register_driver(
                    name, email, phone, self.get("license"), self.get("vehicle_no"),
                    self.get("vehicle_model"), password)
        except Error as e:
            messagebox.showerror("Database error", str(e))
            return

        if ok:
            messagebox.showinfo("Registered", msg + ". You can log in now.")
            self.controller.show_login()
        else:
            messagebox.showerror("Registration failed", msg)
