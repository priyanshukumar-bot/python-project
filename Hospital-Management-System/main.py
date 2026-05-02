"""
MediCare — Hospital Management System
Entry point.
"""

import tkinter as tk
from tkinter import messagebox
import db
from config import APP_TITLE, CONTENT_BG
from gui.ui_helpers import set_appwide_style


def _configure_window(root):
    """Configure the root window — resizable, sensible sizing, centered."""
    root.title(APP_TITLE)
    root.configure(bg=CONTENT_BG)

    # Minimum size — won't let the user shrink below this
    root.minsize(1000, 620)

    # Fully resizable (like a real desktop app)
    root.resizable(True, True)

    # Start centred and reasonably sized — NOT maximised by default.
    # Users can maximise manually; this gives them a proper window
    # that they can resize to any size like VS Code / Chrome / Notion.
    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()

    # Use ~85% of screen, capped to keep window comfortable
    win_w = min(1400, int(screen_w * 0.85))
    win_h = min(850,  int(screen_h * 0.85))

    # Center on screen
    x = (screen_w - win_w) // 2
    y = (screen_h - win_h) // 2
    root.geometry(f"{win_w}x{win_h}+{x}+{y}")


def launch_app():
    from gui.login import LoginWindow

    root = tk.Tk()
    _configure_window(root)
    set_appwide_style()

    LoginWindow(root)
    root.mainloop()


if __name__ == "__main__":
    print("=" * 55)
    print(f"   {APP_TITLE}")
    print("=" * 55)

    connected = db.connect()
    if not connected:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Database Connection Error",
            "Could not connect to MongoDB.\n\n"
            "Please make sure MongoDB is running on your machine, "
            "and check MONGO_URI in config.py."
        )
        root.destroy()
        raise SystemExit(1)

    # Guard against an un-seeded database. The app needs at least an
    # admin user and the doctor/bed data to function at all. Seeding
    # is handled by the standalone seed_demo_data.py script, so that
    # db.py stays focused on data access.
    if not db.is_seeded():
        msg = ("The database has no admin user yet.\n\n"
               "Please run the seeder first:\n\n"
               "    python seed_demo_data.py\n\n"
               "This creates the default admin, receptionist, 24 doctors,\n"
               "60 beds, and (optionally) demo patients/appointments.")
        print("\n[SETUP NEEDED] " + msg.replace("\n", "\n               "))
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Database Not Seeded", msg)
        root.destroy()
        raise SystemExit(1)

    print("[APP] Launching GUI...")
    launch_app()
