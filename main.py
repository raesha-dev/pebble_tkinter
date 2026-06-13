"""Pebble — entry point."""
import tkinter as tk
from database.db import init_schema
from views.login_view import LoginView
from views.dashboard_view import DashboardApp

def launch():
    init_schema()
    root = tk.Tk(); root.withdraw()
    def on_login(user):
        root.destroy()
        DashboardApp(user).mainloop()
    LoginView(root, on_login)
    root.mainloop()

if __name__ == "__main__":
    launch()
