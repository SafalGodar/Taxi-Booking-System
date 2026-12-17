import os
from PIL import Image, ImageOps, ImageTk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


def load_image(filename, size):
    """Loads an image from the assets folder, crops it to `size`.
    Returns a PhotoImage. The caller must keep a reference to it."""
    path = os.path.join(ASSETS_DIR, filename)
    if os.path.exists(path):
        img = Image.open(path).convert("RGB")
        img = ImageOps.fit(img, size, Image.LANCZOS)
    else:
        img = Image.new("RGB", size, "#0a3a8a")  # fallback if image is missing
    return ImageTk.PhotoImage(img)
