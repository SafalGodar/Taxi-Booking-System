import re


def validate_name(name):
    if not name.strip():
        return "Full name is required"
    if not re.fullmatch(r"[A-Za-z ]{3,}", name.strip()):
        return "Name must be letters only (at least 3 characters)"
    return None


def validate_email(email):
    if not email:
        return "Email is required"
    if not re.fullmatch(r"[\w.+-]+@[\w-]+\.[\w.-]+", email):
        return "Enter a valid email address"
    return None


def validate_phone(phone):
    if not re.fullmatch(r"\d{10}", phone):
        return "Phone number must be exactly 10 digits"
    return None


def validate_password(password):
    if not password:
        return "Password is required"
    if len(password) < 6:
        return "Password must be at least 6 characters"
    return None


def validate_required(value, label, min_len=2):
    if len(value.strip()) < min_len:
        return f"{label} is required"
    return None
