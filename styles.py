import tkinter as tk
from tkinter import ttk

NAVY = "#0a3a8a"
BLUE = "#0a4fc2"
YELLOW = "#fbbf24"
BG = "#eef3fb"
WHITE = "#ffffff"
TEXT = "#0f1f3d"
MUTED = "#5b6b86"
BORDER = "#b9c6de"


def primary_button(parent, text, command, color=BLUE):
    return tk.Button(parent, text=text, command=command, bg=color, fg="white",
                     activebackground=NAVY, activeforeground="white",
                     font=("Segoe UI", 11, "bold"), relief="flat", bd=0,
                     cursor="hand2", padx=14, pady=8)


def labeled_entry(parent, label, show=None):
    """Returns (container_frame, entry). Pack or grid the container yourself."""
    box = tk.Frame(parent, bg=WHITE)
    tk.Label(box, text=label, bg=WHITE, fg=MUTED,
             font=("Segoe UI", 9, "bold")).pack(anchor="w")
    border = tk.Frame(box, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
    border.pack(fill="x", pady=(2, 0))
    entry = tk.Entry(border, show=show or "", font=("Segoe UI", 11), bd=0,
                     relief="flat", bg=WHITE, fg=TEXT, insertbackground=TEXT)
    entry.pack(fill="x", padx=8, pady=6)
    return box, entry


def dashboard_header(parent, title, subtitle, on_logout):
    bar = tk.Frame(parent, bg=NAVY)
    bar.pack(fill="x")
    left = tk.Frame(bar, bg=NAVY)
    left.pack(side="left", padx=20, pady=12)
    tk.Label(left, text=title, bg=NAVY, fg="white",
             font=("Segoe UI", 16, "bold")).pack(anchor="w")
    tk.Label(left, text=subtitle, bg=NAVY, fg=YELLOW,
             font=("Segoe UI", 10)).pack(anchor="w")
    tk.Button(bar, text="Logout", command=on_logout, bg=YELLOW, fg=TEXT,
              font=("Segoe UI", 10, "bold"), relief="flat", bd=0, cursor="hand2",
              padx=14, pady=6).pack(side="right", padx=20)


def make_table(parent, columns):
    """columns = [(heading, width), ...]. Returns the Treeview."""
    style = ttk.Style()
    style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
    style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
    frame = tk.Frame(parent, bg=WHITE)
    frame.pack(fill="both", expand=True)
    tree = ttk.Treeview(frame, columns=[c[0] for c in columns], show="headings")
    for name, width in columns:
        tree.heading(name, text=name)
        tree.column(name, width=width, anchor="w")
    scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    return tree


def fill_table(tree, rows):
    tree.delete(*tree.get_children())
    for row in rows:
        tree.insert("", "end", values=tuple(row.values()))


def selected_id(tree):
    """Returns the ID (first column) of the selected row, or None."""
    sel = tree.selection()
    if not sel:
        return None
    return int(tree.item(sel[0], "values")[0])
