import tkinter as tk
from tkinter import ttk, messagebox
from mysql.connector import Error

import styles as st
import database


class AdminDashboard(tk.Frame):
    def __init__(self, parent, controller, user):
        super().__init__(parent, bg=st.BG)
        self.controller = controller
        self.user = user

        st.dashboard_header(self, f"Welcome, {user['full_name']}", "Admin Dashboard",
                            controller.show_login)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=20, pady=20)

        self.customers = self.build_tab(notebook, "Customers", [
            ("ID", 40), ("Name", 150), ("Email", 200), ("Phone", 110), ("Joined", 150)],
            delete_role="customer")
        self.drivers = self.build_tab(notebook, "Drivers", [
            ("ID", 40), ("Name", 130), ("Email", 170), ("Phone", 100),
            ("License", 100), ("Vehicle No.", 100), ("Model", 100)],
            delete_role="driver")
        self.bookings = self.build_tab(notebook, "All Bookings", [
            ("ID", 40), ("Customer", 120), ("Driver", 120), ("Pickup", 130),
            ("Destination", 130), ("Fare (Rs)", 80), ("Status", 90)])
        self.refresh()

    def build_tab(self, notebook, title, columns, delete_role=None):
        tab = tk.Frame(notebook, bg=st.WHITE, padx=14, pady=14)
        notebook.add(tab, text=f"  {title}  ")

        bar = tk.Frame(tab, bg=st.WHITE)
        bar.pack(fill="x", pady=(0, 8))
        tk.Button(bar, text="Refresh", command=self.refresh, relief="flat", bg="#e6f1fb",
                  fg=st.NAVY, cursor="hand2", padx=10).pack(side="left")

        table = st.make_table(tab, columns)
        if delete_role:
            tk.Button(bar, text=f"Delete selected {delete_role}",
                      command=lambda: self.delete(table, delete_role), relief="flat",
                      bg="#fce8e8", fg="#a32d2d", cursor="hand2", padx=10).pack(side="right")
        return table

    def delete(self, table, role):
        user_id = st.selected_id(table)
        if user_id is None:
            messagebox.showwarning("No selection", f"Select a {role} first")
            return
        if not messagebox.askyesno("Confirm", f"Delete this {role}? This cannot be undone."):
            return
        try:
            database.delete_user(role, user_id)
        except Error as e:
            messagebox.showerror("Database error", str(e))
        self.refresh()

    def refresh(self):
        try:
            st.fill_table(self.customers, database.get_all_customers())
            st.fill_table(self.drivers, database.get_all_drivers())
            st.fill_table(self.bookings, database.get_all_bookings())
        except Error as e:
            messagebox.showerror("Database error", str(e))
