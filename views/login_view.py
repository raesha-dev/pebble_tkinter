import tkinter as tk
from tkinter import ttk, messagebox
import config
from services import auth_service
from views.widgets import apply_style

class LoginView(tk.Toplevel):
    def __init__(self, master, on_login):
        super().__init__(master)
        self.title(f"{config.APP_NAME} — Sign In")
        self.geometry("900x560"); self.configure(bg=config.COLOR_BG)
        self.on_login = on_login
        apply_style(self)

        wrap = ttk.Frame(self, padding=0); wrap.pack(fill="both", expand=True)
        # left brand panel
        left = tk.Frame(wrap, bg=config.COLOR_PRIMARY, width=420); left.pack(side="left", fill="y")
        tk.Label(left, text="Pebble", bg=config.COLOR_PRIMARY, fg="white", font=("Segoe UI Bold", 38)).pack(pady=(140,8), padx=30)
        tk.Label(left, text=config.APP_TAGLINE, bg=config.COLOR_PRIMARY, fg="#D8E6FF", font=("Segoe UI", 12), wraplength=320, justify="left").pack(padx=30, anchor="w")
        tk.Label(left, text="Track  •  Protect  •  Nurture", bg=config.COLOR_PRIMARY, fg="#B7CDF2", font=("Segoe UI", 11)).pack(padx=30, pady=18, anchor="w")

        # right form
        right = ttk.Frame(wrap, padding=40); right.pack(side="left", fill="both", expand=True)
        ttk.Label(right, text="Welcome back", style="Header.TLabel").pack(anchor="w", pady=(60,4))
        ttk.Label(right, text="Sign in to continue to your dashboard", style="SubHeader.TLabel").pack(anchor="w")

        ttk.Label(right, text="Username", background=config.COLOR_BG).pack(anchor="w", pady=(28,4))
        self.user = ttk.Entry(right, width=40); self.user.pack(anchor="w", ipady=4)

        ttk.Label(right, text="Password", background=config.COLOR_BG).pack(anchor="w", pady=(14,4))
        self.pw = ttk.Entry(right, width=40, show="•"); self.pw.pack(anchor="w", ipady=4)

        btns = ttk.Frame(right); btns.pack(anchor="w", pady=24)
        ttk.Button(btns, text="Login", style="Primary.TButton", command=self._login).pack(side="left", padx=(0,8))
        ttk.Button(btns, text="Register", style="Accent.TButton", command=self._register).pack(side="left")

        ttk.Label(right, text="Default admin → admin / admin123",
                  style="SubHeader.TLabel").pack(anchor="w", pady=(40,0))

        self.protocol("WM_DELETE_WINDOW", master.destroy)
        self.user.focus_set()
        self.bind("<Return>", lambda e: self._login())

    def _login(self):
        u = self.user.get().strip(); p = self.pw.get().strip()
        if not u or not p: return messagebox.showwarning("Pebble","Enter username & password")
        user = auth_service.login(u, p)
        if not user: return messagebox.showerror("Pebble","Invalid credentials")
        self.on_login(user)
        self.destroy()

    def _register(self):
        RegisterDialog(self)


class RegisterDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master); self.title("Register"); self.configure(bg=config.COLOR_BG)
        self.geometry("420x460"); apply_style(self)
        ttk.Label(self, text="Create account", style="Header.TLabel").pack(anchor="w", padx=20, pady=(20,10))

        self.entries = {}
        for label in ("Name","Username","Password","Contact"):
            ttk.Label(self, text=label, background=config.COLOR_BG).pack(anchor="w", padx=20)
            e = ttk.Entry(self, width=40, show="•" if label=="Password" else "")
            e.pack(padx=20, pady=(2,8), ipady=3); self.entries[label]=e
        ttk.Label(self, text="Role", background=config.COLOR_BG).pack(anchor="w", padx=20)
        self.role = ttk.Combobox(self, values=["Parent","ASHA","Anganwadi","Orphanage"], state="readonly")
        self.role.current(0); self.role.pack(padx=20, pady=(2,16), fill="x")

        ttk.Button(self, text="Create Account", style="Primary.TButton", command=self._save).pack(padx=20, pady=8, fill="x")

    def _save(self):
        d = {k:e.get().strip() for k,e in self.entries.items()}
        if not d["Username"] or not d["Password"]:
            return messagebox.showwarning("Pebble","Username & password required")
        try:
            auth_service.register(d["Username"], d["Password"], self.role.get(),
                                  name=d["Name"], contact=d["Contact"])
            messagebox.showinfo("Pebble","Account created. You can now log in.")
            self.destroy()
        except Exception as ex:
            messagebox.showerror("Pebble", str(ex))
