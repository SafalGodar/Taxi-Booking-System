import tkinter as tk
from tkinter import messagebox
from mysql.connector import Error

import styles as st
import database

BASE_FARE = 100   # Rs
PER_KM = 50       # Rs


class CustomerDashboard(tk.Frame):
    def __init__(self, parent, controller, user):
        super().__init__(parent, bg=st.BG)
        self.controller = controller
        self.user = user

        st.dashboard_header(self, f"Welcome, {user['full_name']}", "Customer Dashboard",
                            controller.show_login)

        body = tk.Frame(self, bg=st.BG)
        body.pack(fill="both", expand=True, padx=20, pady=20)

        # ---- Booking form ----
        form = tk.Frame(body, bg=st.WHITE, padx=18, pady=18)
        form.pack(side="left", fill="y", padx=(0, 16))
        tk.Label(form, text="Book a Ride", bg=st.WHITE, fg=st.TEXT,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 8))

        box, self.pickup = st.labeled_entry(form, "Pickup Location")
        box.pack(fill="x", pady=4)
        box, self.destination = st.labeled_entry(form, "Destination")
        box.pack(fill="x", pady=4)
        box, self.distance = st.labeled_entry(form, "Distance (km)")
        box.pack(fill="x", pady=4)
        self.distance.bind("<KeyRelease>", lambda e: self.update_fare())

        self.fare_label = tk.Label(form, text="Estimated fare: Rs 0", bg=st.WHITE,
                                   fg=st.BLUE, font=("Segoe UI", 12, "bold"))
        self.fare_label.pack(anchor="w", pady=10)
        st.primary_button(form, "Book Taxi", self.book).pack(fill="x")

        # ---- My bookings ----
        right = tk.Frame(body, bg=st.WHITE, padx=18, pady=18)
        right.pack(side="left", fill="both", expand=True)
        top = tk.Frame(right, bg=st.WHITE)
        top.pack(fill="x", pady=(0, 8))
        tk.Label(top, text="My Bookings", bg=st.WHITE, fg=st.TEXT,
                 font=("Segoe UI", 14, "bold")).pack(side="left")
        tk.Button(top, text="Cancel selected", command=self.cancel, relief="flat",
                  bg="#fce8e8", fg="#a32d2d", cursor="hand2", padx=10).pack(side="right")
        tk.Button(top, text="Refresh", command=self.refresh, relief="flat",
                  bg="#e6f1fb", fg=st.NAVY, cursor="hand2", padx=10).pack(side="right", padx=6)

        self.table = st.make_table(right, [("ID", 40), ("Pickup", 120), ("Destination", 120),
                                           ("Fare (Rs)", 80), ("Status", 80), ("Driver", 110)])
        self.refresh()

    def get_distance(self):
        try:
            value = float(self.distance.get())
            return value if value > 0 else None
        except ValueError:
            return None

    def update_fare(self):
        km = self.get_distance()
        fare = BASE_FARE + PER_KM * km if km else 0
        self.fare_label.config(text=f"Estimated fare: Rs {fare:.0f}")

    def book(self):
        pickup = self.pickup.get().strip()
        destination = self.destination.get().strip()
        km = self.get_distance()
        if len(pickup) < 3 or len(destination) < 3:
            messagebox.showwarning("Invalid input", "Enter a valid pickup and destination")
            return
        if pickup.lower() == destination.lower():
            messagebox.showwarning("Invalid input", "Pickup and destination cannot be the same")
            return
        if km is None:
            messagebox.showwarning("Invalid input", "Distance must be a number greater than 0")
            return

        fare = BASE_FARE + PER_KM * km
        try:
            database.create_booking(self.user["id"], pickup, destination, km, fare)
        except Error as e:
            messagebox.showerror("Database error", str(e))
            return
        messagebox.showinfo("Booked", f"Ride requested. Estimated fare: Rs {fare:.0f}")
        for e in (self.pickup, self.destination, self.distance):
            e.delete(0, "end")
        self.update_fare()
        self.refresh()

    def cancel(self):
        booking_id = st.selected_id(self.table)
        if booking_id is None:
            messagebox.showwarning("No selection", "Select a booking first")
            return
        if database.cancel_booking(booking_id, self.user["id"]) == 0:
            messagebox.showinfo("Cannot cancel", "Only pending bookings can be cancelled")
        self.refresh()

    def refresh(self):
        try:
            st.fill_table(self.table, database.get_customer_bookings(self.user["id"]))
        except Error as e:
            messagebox.showerror("Database error", str(e))
