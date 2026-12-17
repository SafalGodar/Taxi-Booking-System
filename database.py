import hashlib
import mysql.connector
from mysql.connector import Error, IntegrityError

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "2026",   
    "database": "taxi_booking_system",
}

TABLES = {"customer": "customers", "driver": "drivers", "admin": "admins"}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def run_query(query, params=None, fetch=False, one=False):
    """Runs one SQL query. Returns rows if fetch=True, else the affected row count."""
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(query, params or ())
        if fetch:
            return cur.fetchone() if one else cur.fetchall()
        conn.commit()
        return cur.rowcount
    finally:
        cur.close()
        conn.close()


# ---------- Setup ----------
def ensure_default_admin():
    exists = run_query("SELECT id FROM admins WHERE email=%s",
                       ("admin@taxi.com",), fetch=True, one=True)
    if not exists:
        run_query(
            "INSERT INTO admins (full_name, email, password_hash) VALUES (%s,%s,%s)",
            ("System Admin", "admin@taxi.com", hash_password("admin123")),
        )


# ---------- Login / Register ----------
def login_user(role, email, password):
    table = TABLES[role]
    return run_query(
        f"SELECT * FROM {table} WHERE email=%s AND password_hash=%s",
        (email, hash_password(password)), fetch=True, one=True,
    )


def register_customer(name, email, phone, password):
    try:
        run_query(
            "INSERT INTO customers (full_name,email,phone,password_hash) VALUES (%s,%s,%s,%s)",
            (name, email, phone, hash_password(password)),
        )
        return True, "Customer account created"
    except IntegrityError:
        return False, "That email is already registered"
    except Error as e:
        return False, f"Database error: {e}"


def register_driver(name, email, phone, license_no, vehicle_no, vehicle_model, password):
    try:
        run_query(
            """INSERT INTO drivers
               (full_name,email,phone,license_number,vehicle_number,vehicle_model,password_hash)
               VALUES (%s,%s,%s,%s,%s,%s,%s)""",
            (name, email, phone, license_no, vehicle_no, vehicle_model, hash_password(password)),
        )
        return True, "Driver account created"
    except IntegrityError:
        return False, "Email or license number is already registered"
    except Error as e:
        return False, f"Database error: {e}"


# ---------- Customer ----------
def create_booking(customer_id, pickup, destination, distance, fare):
    run_query(
        """INSERT INTO bookings (customer_id,pickup,destination,distance_km,fare)
           VALUES (%s,%s,%s,%s,%s)""",
        (customer_id, pickup, destination, distance, fare),
    )


def get_customer_bookings(customer_id):
    return run_query(
        """SELECT b.id, b.pickup, b.destination, b.fare, b.status,
                  COALESCE(d.full_name,'-') AS driver
           FROM bookings b LEFT JOIN drivers d ON b.driver_id=d.id
           WHERE b.customer_id=%s ORDER BY b.id DESC""",
        (customer_id,), fetch=True,
    )


def cancel_booking(booking_id, customer_id):
    return run_query(
        "UPDATE bookings SET status='Cancelled' WHERE id=%s AND customer_id=%s AND status='Pending'",
        (booking_id, customer_id),
    )


# ---------- Driver ----------
def get_pending_bookings():
    return run_query(
        """SELECT b.id, c.full_name AS customer, c.phone, b.pickup, b.destination, b.fare
           FROM bookings b JOIN customers c ON b.customer_id=c.id
           WHERE b.status='Pending' ORDER BY b.id""",
        fetch=True,
    )


def accept_booking(booking_id, driver_id):
    return run_query(
        "UPDATE bookings SET driver_id=%s, status='Accepted' WHERE id=%s AND status='Pending'",
        (driver_id, booking_id),
    )


def complete_booking(booking_id, driver_id):
    return run_query(
        "UPDATE bookings SET status='Completed' WHERE id=%s AND driver_id=%s AND status='Accepted'",
        (booking_id, driver_id),
    )


def get_driver_bookings(driver_id):
    return run_query(
        """SELECT b.id, c.full_name AS customer, b.pickup, b.destination, b.fare, b.status
           FROM bookings b JOIN customers c ON b.customer_id=c.id
           WHERE b.driver_id=%s ORDER BY b.id DESC""",
        (driver_id,), fetch=True,
    )


# ---------- Admin ----------
def get_all_customers():
    return run_query("SELECT id, full_name, email, phone, created_at FROM customers", fetch=True)


def get_all_drivers():
    return run_query(
        "SELECT id, full_name, email, phone, license_number, vehicle_number, vehicle_model FROM drivers",
        fetch=True,
    )


def get_all_bookings():
    return run_query(
        """SELECT b.id, c.full_name AS customer, COALESCE(d.full_name,'-') AS driver,
                  b.pickup, b.destination, b.fare, b.status
           FROM bookings b
           JOIN customers c ON b.customer_id=c.id
           LEFT JOIN drivers d ON b.driver_id=d.id
           ORDER BY b.id DESC""",
        fetch=True,
    )


def delete_user(role, user_id):
    return run_query(f"DELETE FROM {TABLES[role]} WHERE id=%s", (user_id,))
