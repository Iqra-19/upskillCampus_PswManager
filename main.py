"""
main.py
-------
Entry point. Initializes the database and launches the login window.
"""

import customtkinter as ctk

from database import init_db
from ui import LoginWindow

# Set the appearance mode and color theme for CustomTkinter
ctk.set_appearance_mode("Dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

def main():
    init_db()                 # Make sure tables exist
    root = ctk.CTk()
    LoginWindow(root)
    root.mainloop()

if __name__ == "__main__":
    main()
