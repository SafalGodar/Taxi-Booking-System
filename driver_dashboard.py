import tkinter as tk
from tkinter import messagebox
from mysql.connector import Error

import styles as st
import database


class DriverDashboard(tk.Frame):
    def __init__(self, parent, controller, user):
        super().__init__(parent, bg=st.BG)
        self.controller = controller
        self.user = user

        st.dashboard_header(
            self, f"Welcome, {user['full_name']}",
            f"Driver Dashboard  |  {user['vehicle_model']} ({user['vehicle_number']})",
            controller.show_login)

        body = tk.Frame(self, bg=st.BG)
        body.pack(fill="both", expand=True, padx=20, pady=20)

        # ---- New requests ----
        top = tk.Frame(body, bg=st.WHITE, padx=18, pady=14)
        top.pack(fill="both", expand=True, pady=(0, 14))
        head = tk.Frame(top, bg=st.WHITE)
        head.pack(fill="x", pady=(0, 8))
        tk.Label(head, text="New Ride Requests", bg=st.WHITE, fg=st.TEXT,
                 font=("Segoe UI", 14, "bold")).pack(side="left")
        tk.Button(head, text="Refresh", command=self.refresh, relief="flat", bg="#e6f1fb",
                  fg=st.NAVY, cursor="hand2", padx=10).pack(side="right")
        tk.Button(head, text="Accept selected", command=self.accept, relief="flat",
                  bg=st.BLUE, fg="white", cursor="hand2", padx=10).pack(side="right", padx=6)
        self.pending = st.make_table(top, [("ID", 40), ("Customer", 130), ("Phone", 100),
                                           ("Pickup", 150), ("Destination", 150), ("Fare (Rs)", 80)])

        # ---- My rides ----
        bottom = tk.Frame(body, bg=st.WHITE, padx=18, pady=14)
        bottom.pack(fill="both", expand=True)
        head2 = tk.Frame(bottom, bg=st.WHITE)
        head2.pack(fill="x", pady=(0, 8))
        tk.Label(head2, text="My Rides", bg=st.WHITE, fg=st.TEXT,
                 font=("Segoe UI", 14, "bold")).pack(side="left")
        tk.Button(head2, text="Mark completed", command=self.complete, relief="flat",
                  bg="#e4f4ea", fg="#1d6b3a", cursor="hand2", padx=10).pack(side="right")
        self.mine = st.make_table(bottom, [("ID", 40), ("Customer", 130), ("Pickup", 150),
                                           ("Destination", 150), ("Fare (Rs)", 80), ("Status", 90)])
        self.refresh()

    def accept(self):
        booking_id = st.selected_id(self.pending)
        if booking_id is None:
            messagebox.showwarning("No selection", "Select a request first")
            return
        try:
            if database.accept_booking(booking_id, self.user["id"]) == 0:
                messagebox.showinfo("Too late", "Another driver already accepted this ride")
            else:
                messagebox.showinfo("Accepted", "Ride accepted")
        except Error as e:
            messagebox.showerror("Database error", str(e))
        self.refresh()

    def complete(self):
        booking_id = st.selected_id(self.mine)
        if booking_id is None:
            messagebox.showwarning("No selection", "Select one of your rides first")
            return
        if database.complete_booking(booking_id, self.user["id"]) == 0:
            messagebox.showinfo("Cannot complete", "Only accepted rides can be completed")
        self.refresh()

    def refresh(self):
        try:
            st.fill_table(self.pending, database.get_pending_bookings())
            st.fill_table(self.mine, database.get_driver_bookings(self.user["id"]))
        except Error as e:
            messagebox.showerror("Database error", str(e))
