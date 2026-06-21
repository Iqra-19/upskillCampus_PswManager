"""
ui.py
-----
Tkinter user interface, upgraded with customtkinter:
- LoginWindow:      register (first run) or log in.
- DashboardWindow:  add / view / search / delete credentials, generate passwords.

Industry Upgrades:
- CustomTkinter for modern, dark-mode design.
- Auto-Lock feature (5 minutes of inactivity).
- Secure clipboard management (clears after 30 seconds).
- Zero-Knowledge architecture support (decrypts metadata in memory).
"""

import customtkinter as ctk
import tkinter.messagebox as messagebox
import pyperclip

from database import add_credential, get_all_credentials, delete_credential, user_exists
from auth import register, login
from encryption import encrypt_data, decrypt_data
from generator import generate_password

AUTO_LOCK_MS = 300_000 # 5 minutes inactivity timeout
CLIPBOARD_CLEAR_MS = 30_000 # 30 seconds to clear password

class LoginWindow:
    def __init__(self, root: ctk.CTk):
        self.root = root
        self.root.title("🔐 Secure Vault — Access")
        self.root.geometry("900x600")

        # Tabview for switching between Login and Register, centered on the large screen
        self.tabview = ctk.CTkTabview(root, width=400, height=350)
        self.tabview.place(relx=0.5, rely=0.5, anchor="center")

        self.tabview.add("Login")
        self.tabview.add("Register")

        # --- Login Tab ---
        ctk.CTkLabel(self.tabview.tab("Login"), text="Welcome Back", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(10, 20))
        
        self.login_pwd_entry = ctk.CTkEntry(self.tabview.tab("Login"), show="*", width=250, placeholder_text="Master Password")
        self.login_pwd_entry.pack(pady=10)
        self.login_pwd_entry.focus()
        
        login_btn = ctk.CTkButton(self.tabview.tab("Login"), text="Login", command=self.do_login)
        login_btn.pack(pady=20)
        
        self.login_pwd_entry.bind("<Return>", lambda e: self.do_login())

        # --- Register Tab ---
        ctk.CTkLabel(self.tabview.tab("Register"), text="Create Vault", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(10, 20))

        self.reg_pwd_entry = ctk.CTkEntry(self.tabview.tab("Register"), show="*", width=250, placeholder_text="New Master Password")
        self.reg_pwd_entry.pack(pady=10)

        self.reg_confirm_entry = ctk.CTkEntry(self.tabview.tab("Register"), show="*", width=250, placeholder_text="Confirm Password")
        self.reg_confirm_entry.pack(pady=10)

        reg_btn = ctk.CTkButton(self.tabview.tab("Register"), text="Register", command=self.do_register)
        reg_btn.pack(pady=20)

        # Select appropriate tab by default
        if not user_exists():
            self.tabview.set("Register")
        else:
            self.tabview.set("Login")

    def do_register(self):
        pwd = self.reg_pwd_entry.get()
        confirm = self.reg_confirm_entry.get()

        if len(pwd) < 8:
            messagebox.showerror("Weak password", "Master password must be at least 8 characters.")
            return
        if pwd != confirm:
            messagebox.showerror("Mismatch", "Passwords do not match.")
            return

        if register(pwd):
            messagebox.showinfo("Success", "Master account created. You can now login.")
            self.reg_pwd_entry.delete(0, 'end')
            self.reg_confirm_entry.delete(0, 'end')
            self.tabview.set("Login")
            self.login_pwd_entry.focus()
        else:
            messagebox.showerror("Error", "A master account already exists. Please login instead.")

    def do_login(self):
        pwd = self.login_pwd_entry.get()
        key = login(pwd)
        
        # Immediate memory cleanup attempt
        self.login_pwd_entry.delete(0, 'end')
        
        if key is None:
            messagebox.showerror("Login failed", "Incorrect master password.")
            return

        # Close login window, open dashboard
        self.root.destroy()
        dash_root = ctk.CTk()
        DashboardWindow(dash_root, key)
        dash_root.mainloop()


class DashboardWindow:
    def __init__(self, root: ctk.CTk, key: bytes):
        self.root = root
        self.key = key  # in-memory only
        self.root.title("🔐 Secure Vault — Dashboard")
        self.root.geometry("900x600")
        
        # Setup Auto-Lock
        self.lock_timer = None
        self.reset_timer()
        # Bind events to reset the timer
        self.root.bind("<Any-KeyPress>", lambda e: self.reset_timer())
        self.root.bind("<Any-Button>", lambda e: self.reset_timer())
        self.root.bind("<Motion>", lambda e: self.reset_timer())

        # Grid Layout: Sidebar and Main Area
        self.root.grid_columnconfigure(0, weight=0)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main_area()
        self.refresh_table()

    def reset_timer(self):
        if self.lock_timer is not None:
            self.root.after_cancel(self.lock_timer)
        self.lock_timer = self.root.after(AUTO_LOCK_MS, self.lock)

    def lock(self):
        self.key = b"" # Erase key from memory
        messagebox.showinfo("Auto-Lock", "Vault locked due to inactivity.")
        self.logout()

    def logout(self):
        self.key = b""
        if self.lock_timer:
            self.root.after_cancel(self.lock_timer)
        self.root.destroy()
        new_root = ctk.CTk()
        LoginWindow(new_root)
        new_root.mainloop()

    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self.root, width=280, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        ctk.CTkLabel(self.sidebar, text="Add Credential", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(20, 15))

        self.website_entry = ctk.CTkEntry(self.sidebar, placeholder_text="Website / App", width=220)
        self.website_entry.pack(pady=10)

        self.username_entry = ctk.CTkEntry(self.sidebar, placeholder_text="Username / Email", width=220)
        self.username_entry.pack(pady=10)

        self.password_entry = ctk.CTkEntry(self.sidebar, placeholder_text="Password", width=220)
        self.password_entry.pack(pady=10)

        # Generator settings
        self.len_var = ctk.IntVar(value=16)
        len_slider = ctk.CTkSlider(self.sidebar, from_=8, to=32, variable=self.len_var, width=220)
        len_slider.pack(pady=(15, 0))
        self.len_label = ctk.CTkLabel(self.sidebar, text="Length: 16")
        self.len_label.pack()
        len_slider.configure(command=lambda val: self.len_label.configure(text=f"Length: {int(val)}"))

        gen_btn = ctk.CTkButton(self.sidebar, text="Generate Strong Password", command=self.fill_generated, width=220)
        gen_btn.pack(pady=10)

        save_btn = ctk.CTkButton(self.sidebar, text="Save Credential", fg_color="#2ecc71", hover_color="#27ae60", command=self.save_credential, width=220)
        save_btn.pack(pady=20)
        
        logout_btn = ctk.CTkButton(self.sidebar, text="Lock Vault", fg_color="#e74c3c", hover_color="#c0392b", command=self.logout, width=220)
        logout_btn.pack(side="bottom", pady=20)

    def _build_main_area(self):
        self.main_area = ctk.CTkFrame(self.root, fg_color="transparent")
        self.main_area.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_area.grid_rowconfigure(1, weight=1)
        self.main_area.grid_columnconfigure(0, weight=1)

        # Search bar
        search_frame = ctk.CTkFrame(self.main_area, fg_color="transparent")
        search_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        search_frame.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Search Website or Username...")
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self.do_search())

        # Scrollable list of credentials
        self.scroll_frame = ctk.CTkScrollableFrame(self.main_area, label_text="Saved Credentials", label_font=ctk.CTkFont(size=16, weight="bold"))
        self.scroll_frame.grid(row=1, column=0, sticky="nsew")

    def fill_generated(self):
        length = int(self.len_var.get())
        new_pwd = generate_password(length=length)
        self.password_entry.delete(0, 'end')
        self.password_entry.insert(0, new_pwd)

    def save_credential(self):
        site = self.website_entry.get().strip()
        user = self.username_entry.get().strip()
        pwd = self.password_entry.get()

        if not site or not user or not pwd:
            messagebox.showwarning("Missing data", "All fields are required.")
            return

        # Zero Knowledge: Encrypt EVERYTHING before it hits the DB
        enc_site = encrypt_data(site, self.key)
        enc_user = encrypt_data(user, self.key)
        enc_pwd = encrypt_data(pwd, self.key)

        add_credential(enc_site, enc_user, enc_pwd)

        self.website_entry.delete(0, 'end')
        self.username_entry.delete(0, 'end')
        self.password_entry.delete(0, 'end')
        self.refresh_table()

    def _decrypt_all(self):
        decrypted_rows = []
        for cid, enc_site, enc_user, enc_pwd in get_all_credentials():
            try:
                site = decrypt_data(enc_site, self.key)
                user = decrypt_data(enc_user, self.key)
                pwd = decrypt_data(enc_pwd, self.key)
                decrypted_rows.append((cid, site, user, pwd))
            except Exception:
                # If a row fails decryption (e.g. key changed, db corrupted), skip it.
                # In a real app we might want to flag it.
                pass
        # Sort by website name alphabetically
        return sorted(decrypted_rows, key=lambda x: x[1].lower())

    def refresh_table(self, query=""):
        # Clear existing rows
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        rows = self._decrypt_all()
        query = query.lower()
        
        row_idx = 0
        for cid, site, user, pwd in rows:
            # In-memory search (since data in DB is encrypted)
            if query and query not in site.lower() and query not in user.lower():
                continue
            
            frame = ctk.CTkFrame(self.scroll_frame)
            frame.pack(fill="x", pady=4, padx=4)
            
            frame.grid_columnconfigure(0, weight=2)
            frame.grid_columnconfigure(1, weight=2)
            frame.grid_columnconfigure(2, weight=0)
            frame.grid_columnconfigure(3, weight=0)
            frame.grid_columnconfigure(4, weight=0)

            ctk.CTkLabel(frame, text=site, font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, sticky="w", padx=10, pady=10)
            ctk.CTkLabel(frame, text=user).grid(row=0, column=1, sticky="w", padx=10, pady=10)
            
            btn_user = ctk.CTkButton(frame, text="Copy User", width=80, command=lambda u=user: self.copy_to_clipboard(u))
            btn_user.grid(row=0, column=2, padx=5)

            btn_pwd = ctk.CTkButton(frame, text="Copy Pass", width=80, fg_color="#f39c12", hover_color="#d35400", text_color="black", command=lambda p=pwd: self.copy_to_clipboard(p, True))
            btn_pwd.grid(row=0, column=3, padx=5)
            
            btn_del = ctk.CTkButton(frame, text="X", width=30, fg_color="#e74c3c", hover_color="#c0392b", command=lambda c=cid, s=site: self.delete_entry(c, s))
            btn_del.grid(row=0, column=4, padx=5)
            
            row_idx += 1

    def do_search(self):
        q = self.search_entry.get().strip()
        self.refresh_table(q)

    def copy_to_clipboard(self, text, is_password=False):
        pyperclip.copy(text)
        if is_password:
            # Clear clipboard after configured time
            self.root.after(CLIPBOARD_CLEAR_MS, self.clear_clipboard)
            # We don't use messagebox here because it steals focus and stops the auto-lock timer event flows
            
    def clear_clipboard(self):
        try:
            pyperclip.copy("")
        except Exception:
            pass

    def delete_entry(self, cid, site):
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete '{site}'?"):
            delete_credential(cid)
            self.refresh_table()
